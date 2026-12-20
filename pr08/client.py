import requests

BASE = "http://127.0.0.1:5000"
TIMEOUT = 3


class ServerNedostupen(Exception):
    """Сервер не смог обработать запрос."""


def _zapros(method, path, **kwargs):
    try:
        response = requests.request(method, BASE + path, timeout=TIMEOUT, **kwargs)
    except requests.exceptions.Timeout as error:
        raise ServerNedostupen("истекло время ожидания ответа") from error
    except requests.exceptions.ConnectionError as error:
        raise ServerNedostupen("нет соединения с учебным сервером") from error

    if response.status_code >= 500:
        raise ServerNedostupen(f"сервер ответил кодом {response.status_code}")
    return response


def _json(response):
    if not response.ok:
        raise ServerNedostupen(f"сервер ответил кодом {response.status_code}")
    try:
        return response.json()
    except requests.exceptions.JSONDecodeError as error:
        raise ServerNedostupen("сервер вернул ответ без JSON") from error


def vse_anketi():
    return _json(_zapros("GET", "/anketi"))


def anketa(nomer):
    response = _zapros("GET", f"/anketi/{nomer}")
    if response.status_code == 404:
        return None
    return _json(response)


def proverit_pochtu(mail):
    result = _json(_zapros("POST", "/proverka", json={"mail": mail}))
    return result["prinyato"]


def statistika():
    return _json(_zapros("GET", "/statistika"))
