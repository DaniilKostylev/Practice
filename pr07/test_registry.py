import pytest

from .people import Person
from .registry import Registry


@pytest.fixture
def registry(tmp_path):
    path = tmp_path / "anketa.txt"
    path.write_text(
        "s;сидорова анна;sidorova@example.com;80009998877;09с34\n"
        "t;петров пётр;petrov@example.com;80007654321;Кафедра И9\n"
        "\n"
        "s;иванов иван;ivanov@example.com;80001112233;09с34\n"
        "пропущены поля\n"
        "s;смирнова ольга;smirnova.example.com;80001234567;09с35\n"
        "t;орлов игорь;orlov@example.com;80009990011;\n",
        encoding="utf-8",
    )
    journal = Registry()
    assert journal.load(path)
    return journal


def test_pustoy_zhurnal():
    assert len(Registry()) == 0


def test_chislo_prinyatyh(registry):
    assert len(registry) == 3


def test_chislo_otklonennyh(registry):
    assert len(registry.rejected) == 3


def test_nomera_strok_braka(registry):
    assert [number for number, line, reason in registry.rejected] == [5, 6, 7]


def test_nesushchestvuyushchiy_fayl(tmp_path):
    assert Registry().load(tmp_path / "missing.txt") is False


def test_statistika_po_rolyam(registry):
    assert registry.roles() == {"студент": 2, "преподаватель": 1}


def test_statistika_po_gruppam(registry):
    assert registry.groups() == {"09с34": 2}


def test_perebor(registry):
    assert [person.fio for person in registry] == ["Сидорова Анна", "Петров Пётр", "Иванов Иван"]


def test_sortirovka(registry):
    assert [person.fio.split()[0] for person in sorted(registry)] == ["Иванов", "Петров", "Сидорова"]


def test_sohranenie_prinyatyh(registry, tmp_path):
    path = tmp_path / "ok.txt"
    registry.save_ok(path)
    lines = path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 3
    assert lines[0].startswith("Иванов Иван;")


def test_sohranenie_braka(registry, tmp_path):
    path = tmp_path / "errors.txt"
    registry.save_errors(path)
    assert "Строка 5: ожидалось 5 полей" in path.read_text(encoding="utf-8")


def test_sortirovka_s_yo():
    registry = Registry()
    for surname in ("Яковлев", "Ёлкин", "Абрамов"):
        registry.add(Person(f"{surname} Иван", "student@example.com", "70001112233"))
    assert [person.fio.split()[0] for person in sorted(registry)] == ["Абрамов", "Ёлкин", "Яковлев"]
