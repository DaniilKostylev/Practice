"""Сайт журнала анкет с редактированием и сохранением в файл."""

from contextlib import contextmanager
import os
from pathlib import Path
from threading import Lock

from flask import Flask, abort, flash, g, jsonify, redirect, render_template, request, url_for

if __package__:
    from .people import AnketaError, make_person
    from .registry import Registry
else:
    from people import AnketaError, make_person
    from registry import Registry

FAYL = Path(os.environ.get("ANKETA_FILE", Path(__file__).with_name("anketa.txt")))


def person_from_data(data):
    tip = data.get("tip")
    extra = data.get("gruppa" if tip == "s" else "kafedra", "")
    return make_person(tip, data.get("fio"), data.get("mail"), data.get("phone"), extra)


def person_data(nomer, person):
    field = "gruppa" if person.TIP == "s" else "kafedra"
    return {"nomer": nomer, "tip": person.TIP, "fio": person.fio, "mail": person.mail,
            "phone": person.phone, "rol": person.role(), field: person.extra()}


def create_app(filename=None):
    filename = FAYL if filename is None else Path(filename)
    app = Flask(__name__)
    app.secret_key = os.environ.get("FLASK_SECRET_KEY") or os.urandom(32)
    app.json.ensure_ascii = False
    zhurnal = Registry()
    if not zhurnal.load(filename):
        print("ВНИМАНИЕ: файл не найден, журнал пуст")
    write_lock = Lock()

    @app.before_request
    def registry_snapshot():
        g.zhurnal = zhurnal

    def sohranit(registry):
        try:
            registry.save_all(filename)
        except OSError:
            app.logger.exception("Ошибка сохранения журнала")
            abort(500, description="Не удалось сохранить анкету в файл.")

    @contextmanager
    def edit_registry():
        nonlocal zhurnal
        with write_lock:
            draft = Registry()
            draft.accepted = zhurnal.accepted.copy()
            draft.rejected = zhurnal.rejected.copy()
            yield draft
            draft.rejected = [(number, line, reason)
                              for number, (_, line, reason)
                              in enumerate(draft.rejected, len(draft) + 1)]
            sohranit(draft)
            zhurnal = draft

    def get_person(nomer, registry):
        person = registry.poluchit(nomer)
        if person is None:
            abort(404, description=f"Анкета №{nomer} не найдена.")
        return person

    def summary():
        registry = g.zhurnal
        return {"prinyato": len(registry), "otkloneno": len(registry.rejected),
                "po_rolyam": registry.roles(), "po_gruppam": registry.groups()}

    def list_page(group=None):
        rows = enumerate(g.zhurnal, 1)
        if group is not None:
            rows = ((number, person) for number, person in rows
                    if person.role() == "студент" and person.extra() == group)
        rows = sorted(rows, key=lambda row: row[1])
        return render_template("index.html", rows=rows, group=group, summary=summary())

    def form_page(title, action, values, cancel, error=None):
        return render_template("forma.html", zagolovok=title, deystvie=action,
                               bylo=values, otmena=cancel, oshibka=error)

    @app.get("/")
    def index():
        return list_page()

    @app.get("/anketi/<int:nomer>")
    def anketa(nomer):
        return render_template("anketa.html", nomer=nomer, person=get_person(nomer, g.zhurnal))

    @app.get("/gruppa/<nazvanie>")
    def gruppa(nazvanie):
        return list_page(nazvanie.lower())

    @app.get("/statistika")
    def statistika():
        return render_template("statistika.html", summary=summary(), rejected=g.zhurnal.rejected)

    @app.route("/dobavit", methods=["GET", "POST"])
    def dobavit():
        form = ("Добавить анкету", url_for("dobavit"))
        cancel = url_for("index")
        if request.method == "GET":
            return form_page(*form, {}, cancel)
        try:
            person = person_from_data(request.form)
        except AnketaError as error:
            return form_page(*form, request.form, cancel, str(error)), 400
        with edit_registry() as draft:
            draft.add(person)
            nomer = len(draft)
        flash(f"Анкета «{person.fio}» добавлена.")
        return redirect(url_for("anketa", nomer=nomer))

    @app.route("/anketi/<int:nomer>/izmenit", methods=["GET", "POST"])
    def izmenit(nomer):
        form = (f"Изменить анкету №{nomer}", url_for("izmenit", nomer=nomer))
        cancel = url_for("anketa", nomer=nomer)
        if request.method == "GET":
            person = get_person(nomer, g.zhurnal)
            return form_page(*form, person_data(nomer, person), cancel)
        try:
            with edit_registry() as draft:
                get_person(nomer, draft)
                draft.zamenit(nomer, person_from_data(request.form))
        except AnketaError as error:
            return form_page(*form, request.form, cancel, str(error)), 400
        flash(f"Анкета №{nomer} изменена.")
        return redirect(cancel)

    @app.route("/anketi/<int:nomer>/udalit", methods=["GET", "POST"])
    def udalit(nomer):
        if request.method == "GET":
            return render_template("udalit.html", nomer=nomer, person=get_person(nomer, g.zhurnal))
        with edit_registry() as draft:
            get_person(nomer, draft)
            removed = draft.udalit(nomer)
        flash(f"Анкета «{removed.fio}» удалена.")
        return redirect(url_for("index"))

    @app.get("/api/anketi")
    def api_anketi():
        role = request.args.get("rol")
        return jsonify([person_data(number, person) for number, person in enumerate(g.zhurnal, 1)
                        if role is None or person.role() == role])

    @app.post("/api/anketi")
    def api_dobavit():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify(oshibka="Ожидался JSON-объект с анкетой."), 400
        try:
            person = person_from_data(data)
        except AnketaError as error:
            return jsonify(oshibka=str(error)), 400
        with edit_registry() as draft:
            draft.add(person)
            nomer = len(draft)
        return jsonify(person_data(nomer, person)), 201

    @app.get("/api/anketi/<int:nomer>")
    def api_anketa(nomer):
        return jsonify(person_data(nomer, get_person(nomer, g.zhurnal)))

    @app.delete("/api/anketi/<int:nomer>")
    def api_udalit(nomer):
        with edit_registry() as draft:
            get_person(nomer, draft)
            removed = draft.udalit(nomer)
        return jsonify(udaleno=person_data(nomer, removed))

    @app.get("/api/statistika")
    def api_statistika():
        return jsonify(summary())

    @app.get("/api/brak")
    def api_brak():
        return jsonify([{"nomer": number, "stroka": line, "prichina": reason}
                        for number, line, reason in g.zhurnal.rejected])

    @app.errorhandler(404)
    @app.errorhandler(500)
    def error_page(error):
        reason = error.description if request.url_rule else "Такого адреса нет."
        if request.path.startswith("/api/"):
            return jsonify(oshibka=reason), error.code
        return render_template("oshibka.html", status=error.code, reason=reason), error.code

    return app


app = create_app()

if __name__ == "__main__":
    app.run()
