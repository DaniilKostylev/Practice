import argparse
from pathlib import Path

if __package__:
    from .registry import Registry
else:
    from registry import Registry

FOLDER = Path(__file__).resolve().parent
INPUT = FOLDER / "anketa.txt"


def print_report(registry):
    print(f"{'№':>3}  {'ФИО':28}  {'Роль':14}  {'Группа/кафедра':18}  Телефон")
    print("-" * 88)
    for number, person in enumerate(sorted(registry), 1):
        print(f"{number:3}  {person.fio:28.28}  {person.role():14}  "
              f"{person.extra():18.18}  {person.masked_phone()}")

    print(f"\nОтклонено строк: {len(registry.rejected)}")
    for number, line, reason in registry.rejected:
        print(f"  строка {number}: {reason}\n      {line}")
    print(f"\nПринято: {len(registry)} | Отклонено: {len(registry.rejected)}")

    for title, counts in (("По ролям", registry.roles()), ("По группам", registry.groups())):
        print(f"\n{title}:")
        for key, count in sorted(counts.items()):
            print(f"  {key}: {count}")


def main(filename=INPUT, *, save_results=True):
    registry = Registry()
    if not registry.load(filename):
        print(f"Файл {filename} не найден.")
        return

    print_report(registry)
    if not save_results:
        return
    registry.save_ok(FOLDER / "ok.txt")
    registry.save_errors(FOLDER / "errors.txt")
    print("Сохранено: ok.txt и errors.txt")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Объектно-ориентированный обработчик анкет")
    parser.add_argument("--check-only", action="store_true",
                        help="вывести проверку без записи файлов")
    main(save_results=not parser.parse_args().check_only)
