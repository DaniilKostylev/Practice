from collections import Counter

from validators import masked_phone


def print_report(lines, accepted, rejected):
    print(f"{'№':>3}  {'ФИО':26}  {'Почта':26}  {'Телефон':18}  Группа")
    print("-" * 87)
    for number, person in enumerate(accepted, 1):
        print(f"{number:3}  {person['fio']:26.26}  {person['mail']:26.26}  "
              f"{masked_phone(person['phone']):18}  {person['group']}")

    print(f"\nОтклонено строк: {len(rejected)}")
    for number, line, reason in rejected:
        print(f"  строка {number}: {reason}\n      {line}")
    print(f"\nВсего строк в файле: {len(lines)}")
    print(f"Принято: {len(accepted)} | Отклонено: {len(rejected)}")
    print("\nПо группам:")
    for group, count in sorted(Counter(p["group"] for p in accepted).items()):
        print(f"  {group}: {count}")
