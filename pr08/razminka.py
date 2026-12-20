import requests

if __package__:
    from .client import BASE, TIMEOUT
else:
    from client import BASE, TIMEOUT


def main():
    print("H1. Первый запрос")
    response = requests.get(BASE + "/", timeout=TIMEOUT)
    response.raise_for_status()
    print(response.status_code, type(response.text), type(response.json()))
    print(response.json()["servis"])

    print("\nH2. Список анкет")
    response = requests.get(BASE + "/anketi", timeout=TIMEOUT)
    response.raise_for_status()
    records = response.json()
    print("Анкет:", len(records))
    if records:
        print("Первая анкета:", records[0]["fio"])

    print("\nH3. Анкеты нет")
    response = requests.get(BASE + "/anketi/99", timeout=TIMEOUT)
    print(response.status_code, response.ok, response.json()["oshibka"])

    print("\nH4. Только преподаватели")
    response = requests.get(BASE + "/anketi", params={"tip": "t"}, timeout=TIMEOUT)
    response.raise_for_status()
    print(response.url)
    for record in response.json():
        print(record["fio"], record["kafedra"])

    print("\nH5. Отправка на проверку")
    for mail in ("ivanov@mail.ru", "kuznetsov.mail.ru"):
        response = requests.post(BASE + "/proverka", json={"mail": mail}, timeout=TIMEOUT)
        response.raise_for_status()
        print(mail, response.status_code, response.json()["prinyato"])


if __name__ == "__main__":
    try:
        main()
    except requests.exceptions.RequestException as error:
        print(f"Запрос не выполнен: {error}")
