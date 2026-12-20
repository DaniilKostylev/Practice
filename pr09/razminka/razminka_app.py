from flask import Flask, jsonify, render_template, request
from markupsafe import escape

app = Flask(__name__)
app.json.ensure_ascii = False
SPISOK = ["Иванов", "Петров", "Сидорова"]


@app.get("/")
def index():
    return "Учебное приложение Flask"


@app.get("/privet/<imya>")
def privet(imya):
    return f"Здравствуйте, {escape(imya)}!"


@app.get("/kvadrat/<int:chislo>")
def kvadrat(chislo):
    return f"{chislo} в квадрате: {chislo ** 2}"


@app.get("/spisok")
def spisok():
    return jsonify(SPISOK)


@app.get("/spisok/dlina")
def dlina():
    return jsonify(dlina=len(SPISOK))


@app.get("/spisok/<int:nomer>")
def odin(nomer):
    if not 1 <= nomer <= len(SPISOK):
        return jsonify(oshibka="нет такого номера"), 404
    return jsonify(nomer=nomer, fio=SPISOK[nomer - 1])


@app.post("/dobavit")
def dobavit():
    data = request.get_json(silent=True)
    fio = data.get("fio") if isinstance(data, dict) else None
    if not isinstance(fio, str) or not fio.strip():
        return jsonify(oshibka="укажите поле fio"), 400
    SPISOK.append(fio.strip())
    return jsonify(fio=SPISOK[-1]), 201


@app.get("/stranica")
def stranica():
    return render_template("spisok.html", spisok=SPISOK)


if __name__ == "__main__":
    app.run()
