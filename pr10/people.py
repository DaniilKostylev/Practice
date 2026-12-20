class AnketaError(Exception):
    """Анкета не прошла проверку."""


class Person:
    TIP = "?"

    def __init__(self, fio, mail, phone):
        self.fio = self.normalize_fio(self.field(fio, "ФИО"))
        self.mail = self.normalize_mail(self.field(mail, "почта"))
        self.phone = self.normalize_phone(self.field(phone, "телефон"))

    @staticmethod
    def field(raw, label):
        if not isinstance(raw, str) or any(symbol in raw for symbol in ";\r\n"):
            raise AnketaError(f"{label}: ожидался текст без точки с запятой и переноса строки")
        return raw.strip()

    @staticmethod
    def normalize_fio(raw):
        words = raw.split()
        if len(words) < 2:
            raise AnketaError("в ФИО меньше двух слов")
        return " ".join("-".join(part.capitalize() for part in word.split("-"))
                        for word in words)

    @staticmethod
    def normalize_mail(raw):
        mail = raw.strip().lower()
        local, separator, domain = mail.partition("@")
        if not (separator and local and "@" not in domain and "." in domain
                and not any(symbol.isspace() for symbol in mail)
                and not domain.startswith(".") and not domain.endswith(".")):
            raise AnketaError(f"неверная почта: {raw.strip()}")
        return mail

    @staticmethod
    def normalize_phone(raw):
        digits = "".join(symbol for symbol in raw if symbol in "0123456789")
        if len(digits) != 11 or digits[0] not in "78":
            raise AnketaError("в телефоне должны быть 11 цифр с первой 7 или 8")
        return "7" + digits[1:]

    def masked_phone(self):
        return f"+7 ({self.phone[1:4]}) ***-**-{self.phone[-2:]}"

    def short_fio(self):
        surname, *names = self.fio.split()
        initials = " ".join(f"{name[0]}." for name in names)
        return f"{surname} {initials}"

    def role(self):
        return "анкета"

    def extra(self):
        return ""

    def v_stroku(self):
        """Вернуть анкету в формате входного файла."""
        return ";".join([self.TIP, self.fio, self.mail, self.phone, self.extra()])

    def __str__(self):
        return self.fio

    def __lt__(self, other):
        if not isinstance(other, Person):
            return NotImplemented
        return self.fio.casefold().replace("ё", "е") < other.fio.casefold().replace("ё", "е")


class Student(Person):
    TIP = "s"

    def __init__(self, fio, mail, phone, gruppa):
        super().__init__(fio, mail, phone)
        self.gruppa = "".join(self.field(gruppa, "группа").lower().split())
        if not self.gruppa:
            raise AnketaError("группа не указана")

    def role(self):
        return "студент"

    def extra(self):
        return self.gruppa


class Teacher(Person):
    TIP = "t"

    def __init__(self, fio, mail, phone, kafedra):
        super().__init__(fio, mail, phone)
        self.kafedra = self.field(kafedra, "кафедра")
        if not self.kafedra:
            raise AnketaError("кафедра не указана")

    def role(self):
        return "преподаватель"

    def extra(self):
        return self.kafedra


def make_person(tip, fio, mail, phone, extra):
    if tip == "s":
        return Student(fio, mail, phone, extra)
    if tip == "t":
        return Teacher(fio, mail, phone, extra)
    raise AnketaError(f"неизвестный тип: {tip}")


def parse_line(line):
    fields = line.rstrip("\r\n").split(";")
    if len(fields) != 5:
        raise AnketaError(f"ожидалось 5 полей, получено {len(fields)}")
    tip, fio, mail, phone, extra = fields
    return make_person(tip.strip().lower(), fio, mail, phone, extra)
