"""Проверка полей, нормализация и разбор строк анкет."""

def normalize_fio(raw):
    words = raw.split()
    if len(words) < 2:
        raise ValueError("в ФИО меньше двух слов")
    return " ".join(word.capitalize() for word in words)


def normalize_mail(raw):
    mail = raw.strip().lower()
    local, separator, domain = mail.partition("@")
    if not (separator and local and "@" not in domain and "." in domain
            and not domain.startswith(".") and not domain.endswith(".")):
        raise ValueError(f"неверная почта: {raw.strip()}")
    return mail


def normalize_phone(raw):
    digits = "".join(symbol for symbol in raw if symbol in "0123456789")
    if len(digits) != 11 or digits[0] not in "78":
        raise ValueError("в телефоне должны быть 11 цифр с первой 7 или 8")
    return "7" + digits[1:]


def masked_phone(phone):
    return f"+7 ({phone[1:4]}) ***-**-{phone[-2:]}"


def parse_line(line):
    fields = line.split(";")
    if len(fields) != 4:
        return None, f"ожидалось 4 поля, получено {len(fields)}"
    fio, mail, phone, group = fields
    try:
        group = "".join(group.lower().split())
        if not group:
            raise ValueError("группа не указана")
        return {
            "fio": normalize_fio(fio),
            "mail": normalize_mail(mail),
            "phone": normalize_phone(phone),
            "group": group,
        }, None
    except ValueError as error:
        return None, str(error)
