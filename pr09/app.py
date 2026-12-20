"""Сайт журнала анкет и JSON API на Flask."""

from pathlib import Path

from flask import Flask, abort, jsonify, redirect, render_template, request, url_for

if __package__:
    from .people import AnketaError, make_person
    from .registry import Registry
else:
    from people import AnketaError, make_person
    from registry import Registry

FAYL = Path(__file__).with_name("anketa.txt")


def person_from_data(data):
    tip = data.get("tip")
    extra = data.get("gruppa" if tip == "s" else "kafedra", "")
    return make_person(tip, data.get("fio"), data.get("mail"), data.get("phone"), extra)


def person_data(nomer, person):
    tip, field = ("s", "gruppa") if person.role() == "студент" else ("t", "kafedra")
    return {"nomer": nomer, "tip": tip, "fio": person.fio, "mail": person.mail,
            "phone": person.phone, "rol": person.role(), field: person.extra()}


def create_app(filename=None):
    app = Flask(__name__)
    app.json.ensure_ascii = False
    zhurnal = Registry()
    if not zhurnal.load(FAYL if filename is None else filename):
        print("ВНИМАНИЕ: файл не найден, журнал пуст")

    def get_person(nomer):
        if not 1 <= nomer <= len(zhurnal):
            abort(404, description=f"Анкета №{nomer} не найдена.")
        return zhurnal.accepted[nomer - 1]

    def summary():
        return {"prinyato": len(zhurnal), "otkloneno": len(zhurnal.rejected),
                "po_rolyam": zhurnal.roles(), "po_gruppam": zhurnal.groups()}

    def list_page(group=None):
        rows = enumerate(zhurnal, 1)
        if group is not None:
            rows = ((number, person) for number, person in rows
                    if person.role() == "студент" and person.extra() == group)
        rows = sorted(rows, key=lambda row: row[1])
        return render_template("index.html", rows=rows, group=group, summary=summary())

    @app.get("/")
    def index():
        return list_page()

    @app.get("/anketi/<int:nomer>")
    def anketa(nomer):
        return render_template("anketa.html", nomer=nomer, person=get_person(nomer))

    @app.get("/gruppa/<nazvanie>")
    def gruppa(nazvanie):
        return list_page(nazvanie.lower())

    @app.get("/statistika")
    def statistika():
        return render_template("statistika.html", summary=summary(), rejected=zhurnal.rejected)

    @app.route("/dobavit", methods=["GET", "POST"])
    def dobavit():
        if request.method == "GET":
            return render_template("dobavit.html", bylo={}, oshibka=None)
        bylo = request.form
        try:
            person = person_from_data(bylo)
        except AnketaError as error:
            return render_template("dobavit.html", bylo=bylo, oshibka=str(error)), 400
        zhurnal.add(person)
        return redirect(url_for("anketa", nomer=len(zhurnal)))

    @app.get("/api/anketi")
    def api_anketi():
        role = request.args.get("rol")
        return jsonify([person_data(number, person) for number, person in enumerate(zhurnal, 1)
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
        zhurnal.add(person)
        return jsonify(person_data(len(zhurnal), person)), 201

    @app.get("/api/anketi/<int:nomer>")
    def api_anketa(nomer):
        return jsonify(person_data(nomer, get_person(nomer)))

    @app.get("/api/statistika")
    def api_statistika():
        return jsonify(summary())

    @app.get("/api/brak")
    def api_brak():
        return jsonify([{"nomer": number, "stroka": line, "prichina": reason}
                        for number, line, reason in zhurnal.rejected])

    @app.errorhandler(404)
    def not_found(error):
        reason = error.description if request.url_rule else "Такого адреса нет."
        if request.path.startswith("/api/"):
            return jsonify(oshibka=reason), 404
        return render_template("oshibka.html", status=404, reason=reason), 404

    return app


app = create_app()

if __name__ == "__main__":
    app.run()
