import argparse

import requests

BASE = "http://127.0.0.1:5000"


def check(path, status, data=None, params=None):
    if data is None:
        response = requests.get(BASE + path, params=params, timeout=3)
    else:
        response = requests.post(BASE + path, json=data, timeout=3)
    print(f"{response.request.method} {response.url} → {response.status_code}", response.json())
    if response.status_code != status:
        raise SystemExit(f"Ожидался код {status}, получен {response.status_code}")


def main():
    parser = argparse.ArgumentParser(description="Проверка JSON-маршрутов ПР9")
    parser.add_argument("--razminka", action="store_true", help="проверить POST разминки")
    if parser.parse_args().razminka:
        check("/dobavit", 201, {"fio": "Новиков"})
        check("/dobavit", 400, {})
        return

    check("/api/anketi", 200)
    check("/api/anketi", 200, params={"rol": "студент"})
    check("/api/anketi/1", 200)
    check("/api/anketi/99", 404)
    check("/api/statistika", 200)
    check("/api/brak", 200)
    student = {"tip": "s", "fio": "новиков иван", "mail": "nov@example.com",
               "phone": "80003334455", "gruppa": "09с33"}
    check("/api/anketi", 201, student)
    check("/api/anketi", 400, dict(student, mail="nov.example.com"))


if __name__ == "__main__":
    main()
