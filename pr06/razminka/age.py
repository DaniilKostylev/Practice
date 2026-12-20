class AgeError(Exception):
    pass


class Person:
    def __init__(self, fio, age):
        if not 0 <= age <= 120:
            raise AgeError(f"возраст {age} вне границ 0..120")
        self.fio = fio
        self.age = age


if __name__ == "__main__":
    accepted = []
    for fio, age in [("Иванов Иван", 19), ("Петрова Анна", 200), ("Сидоров Пётр", -5)]:
        try:
            accepted.append(Person(fio, age))
        except AgeError as error:
            print(f"Не принято: {fio} — {error}")
    print(f"Принято: {len(accepted)}")
    for person in accepted:
        print(f"  {person.fio}, {person.age} лет")
