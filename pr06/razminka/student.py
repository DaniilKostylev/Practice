class Student:
    def __init__(self, fio, gruppa):
        self.fio = fio
        self.gruppa = gruppa

    def short(self):
        surname, *names = self.fio.split()
        return " ".join([surname, *(f"{name[0]}." for name in names)])


if __name__ == "__main__":
    first = Student("Иванов Иван Петрович", "09с33")
    second = Student("Петрова Анна", "09с34")
    print(first.fio)
    print(first.gruppa)
    print(first.short())
    print(f"{second.short()} | {second.gruppa}")
