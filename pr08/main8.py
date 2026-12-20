"""Загрузка анкет по HTTP с резервным чтением из файла."""

import json
from pathlib import Path

if __package__:
    from . import client
    from .main import print_report
    from .people import AnketaError, make_person
    from .registry import Registry
else:
    import client
    from main import print_report
    from people import AnketaError, make_person
    from registry import Registry

FOLDER = Path(__file__).resolve().parent
FALLBACK = FOLDER / "anketa.txt"
OUTPUT = FOLDER / "otchet.json"


def download_registry(records):
    registry = Registry()
    for position, data in enumerate(records, 1):
        try:
            if not isinstance(data, dict):
                raise AnketaError("ожидался словарь с анкетой")
            tip = data.get("tip")
            extra = data.get("gruppa" if tip == "s" else "kafedra", "")
            registry.add(make_person(tip, data.get("fio"), data.get("mail"), data.get("phone"), extra))
        except AnketaError as error:
            number = data.get("nomer", position) if isinstance(data, dict) else position
            registry.rejected.append((number, json.dumps(data, ensure_ascii=False), str(error)))
    return registry


def main():
    source = "сервер"
    server_stats = None
    mail_checks = []
    try:
        registry = download_registry(client.vse_anketi())
        stats = client.statistika()
        checks = [(person.mail, client.proverit_pochtu(person.mail)) for person in registry]
        server_stats, mail_checks = stats, checks
    except client.ServerNedostupen as error:
        print(f"Сервер недоступен: {error}")
        source = FALLBACK.name
        registry = Registry()
        if not registry.load(FALLBACK):
            print(f"Запасной файл {FALLBACK} не найден. Источники данных недоступны.")
            return

    print(f"Источник: {source}")
    print_report(registry)
    if server_stats is not None:
        print(f"\nСтатистика сервера (до проверки): {server_stats}")
        print(f"Статистика клиента (после проверки): {registry.roles()}")
        print("\nПроверка почты сервером:")
        for mail, accepted in mail_checks:
            result = "принята" if accepted else "отклонена"
            print(f"  {mail}: {result}")

    report = {
        "istochnik": source,
        "prinyato": len(registry),
        "otkloneno": len(registry.rejected),
        "po_rolyam": registry.roles(),
        "po_gruppam": registry.groups(),
        "anketi": [{"fio": person.fio, "rol": person.role(), "dopolnenie": person.extra(),
                    "mail": person.mail, "phone": person.masked_phone()} for person in registry],
        "brak": [{"nomer": number, "stroka": line, "prichina": reason}
                 for number, line, reason in registry.rejected],
        "statistika_servera": server_stats,
        "proverka_pochty": dict(mail_checks),
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Сохранено: {OUTPUT.name}")


if __name__ == "__main__":
    main()
