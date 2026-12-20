class AnketaError(Exception):
    """Анкета не прошла проверку."""


class Person:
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
        return " ".join(word.capitalize() for word in words)

    @staticmethod
    def normalize_mail(raw):
        mail = raw.strip().lower()
        local, separator, domain = mail.partition("@")
        if not (separator and local and "@" not in domain and "." in domain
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

    def __str__(self):
        return self.fio

    def __lt__(self, other):
        if not isinstance(other, Person):
            return NotImplemented
        return self.fio < other.fio
