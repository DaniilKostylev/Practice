import pytest

from .people import AnketaError, Person, Student, Teacher, parse_line

FIO = "Иванов Иван Петрович"
MAIL = "ivanov@example.com"
PHONE = "70001112233"


@pytest.mark.parametrize("fio", [FIO, "иванов иван петрович", "  иВАНОВ   Иван ПЕТРОВИЧ  ",
                                 "ИВАНОВ\tИВАН  ПЕТРОВИЧ"])
def test_normalize_fio(fio):
    assert Person(fio, MAIL, PHONE).fio == FIO


def test_fio_odnim_slovom():
    with pytest.raises(AnketaError, match="меньше двух слов"):
        Person("Иванов", MAIL, PHONE)


@pytest.mark.parametrize("mail", [MAIL.upper(), "  Ivanov@Example.com "])
def test_normalize_mail(mail):
    assert Person(FIO, mail, PHONE).mail == MAIL


@pytest.mark.parametrize("mail", ["ivanov.example.com", "ivanov@@example.com",
                                   "ivanov@example", "ivanov@.example.com"])
def test_nevernaya_pochta(mail):
    with pytest.raises(AnketaError, match="почта"):
        Person(FIO, mail, PHONE)


@pytest.mark.parametrize("phone", [PHONE, "+7 (000) 111-22-33", "80001112233",
                                    "8 000 111 22 33"])
def test_normalize_phone(phone):
    assert Person(FIO, MAIL, phone).phone == PHONE


@pytest.mark.parametrize("phone", ["0001112233", "90001112233", "не номер"])
def test_nevernyy_telefon(phone):
    with pytest.raises(AnketaError, match="телефоне"):
        Person(FIO, MAIL, phone)


def test_mask():
    assert Person(FIO, MAIL, PHONE).masked_phone() == "+7 (000) ***-**-33"


def test_inicialy():
    assert Person(FIO, MAIL, PHONE).short_fio() == "Иванов И. П."


def test_roli():
    assert Student(FIO, MAIL, PHONE, "09с33").role() == "студент"
    assert Teacher(FIO, MAIL, PHONE, "И9").role() == "преподаватель"


def test_student_bez_gruppy():
    with pytest.raises(AnketaError, match="группа"):
        Student(FIO, MAIL, PHONE, "  ")


def test_prepodavatel_bez_kafedry():
    with pytest.raises(AnketaError, match="кафедра"):
        Teacher(FIO, MAIL, PHONE, "  ")


def test_stroka_studenta():
    student = parse_line(f"s;{FIO};{MAIL};{PHONE}; 09С33 ")
    assert isinstance(student, Student)
    assert student.extra() == "09с33"


def test_stroka_prepodavatelya():
    teacher = parse_line(f"t;{FIO};{MAIL};{PHONE}; Кафедра И9 ")
    assert isinstance(teacher, Teacher)
    assert teacher.extra() == "Кафедра И9"


@pytest.mark.parametrize("line", [f"x;{FIO};{MAIL};{PHONE};И9", f"s;{FIO};{MAIL};{PHONE}", ""])
def test_nevernaya_stroka(line):
    with pytest.raises(AnketaError):
        parse_line(line)


def test_dvoynaya_familiya():
    person = Person("петров-водкин кузьма", MAIL, PHONE)
    assert person.fio == "Петров-Водкин Кузьма"


def test_probel_vnutri_pochty():
    with pytest.raises(AnketaError):
        Person(FIO, "iv anov@example.com", PHONE)
