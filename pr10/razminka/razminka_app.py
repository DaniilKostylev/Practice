import os
from pathlib import Path

from flask import Flask, abort, flash, redirect, render_template, request, url_for

app = Flask(__name__)
app.secret_key = os.urandom(32)
FAYL = Path(os.environ.get("SPISOK_FILE", Path(__file__).with_name("spisok.txt")))
SPISOK = ["Иванов", "Петров", "Сидорова"]


def poluchit(nomer):
    if 1 <= nomer <= len(SPISOK):
        return SPISOK[nomer - 1]
    return None


def zamenit(nomer, novaya):
    if poluchit(nomer) is None:
        return False
    SPISOK[nomer - 1] = novaya
    return True


def udalit(nomer):
    if poluchit(nomer) is None:
        return None
    return SPISOK.pop(nomer - 1)


def sohranit(imya):
    with open(imya, "w", encoding="utf-8") as file:
        for name in SPISOK:
            file.write(name + "\n")


def zagruzit(imya):
    with open(imya, encoding="utf-8") as file:
        SPISOK[:] = file.read().splitlines()
    return SPISOK.copy()


if FAYL.exists():
    zagruzit(FAYL)


@app.get("/")
def index():
    return render_template("index.html", names=SPISOK)


@app.route("/izmenit/<int:nomer>", methods=["GET", "POST"])
def izmenit(nomer):
    name = poluchit(nomer)
    if name is None:
        abort(404)
    if request.method == "GET":
        return render_template("izmenit.html", nomer=nomer, name=name)
    new_name = request.form.get("fio", "").strip()
    if not new_name or "\n" in new_name or "\r" in new_name:
        return render_template("izmenit.html", nomer=nomer, name=new_name,
                               error="Укажите фамилию одной строкой."), 400
    zamenit(nomer, new_name)
    sohranit(FAYL)
    flash("Фамилия изменена")
    return redirect(url_for("index"))


@app.route("/udalit/<int:nomer>", methods=["GET", "POST"])
def podtverdit_udalenie(nomer):
    name = poluchit(nomer)
    if name is None:
        abort(404)
    if request.method == "GET":
        return render_template("udalit.html", nomer=nomer, name=name)
    deleted = udalit(nomer)
    sohranit(FAYL)
    flash(f"Фамилия {deleted} удалена")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run()
