import argparse
from pathlib import Path

from report import print_report
from storage import read_lines, save_results
from validators import parse_line

FOLDER = Path(__file__).resolve().parent
INPUT = FOLDER / "anketa.txt"
OK = FOLDER / "ok.txt"
ERRORS = FOLDER / "errors.txt"


def main(filename=INPUT):
    try:
        lines = read_lines(filename)
    except FileNotFoundError:
        print(f"Файл {filename} не найден.")
        return

    accepted = []
    rejected = []
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        person, reason = parse_line(line)
        if person is None:
            rejected.append((number, line, reason))
        else:
            accepted.append(person)

    accepted.sort(key=lambda person: person["fio"])
    print_report(lines, accepted, rejected)
    save_results(accepted, rejected, OK, ERRORS)
    print(f"Сохранено: {OK.name} и {ERRORS.name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Проверка анкет из файла")
    parser.add_argument("file", type=Path, nargs="?", default=INPUT,
                        help="входной файл (по умолчанию anketa.txt рядом с программой)")
    main(parser.parse_args().file)
