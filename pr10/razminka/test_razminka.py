import pytest

from . import razminka_app


@pytest.fixture
def klient(tmp_path, monkeypatch):
    file = tmp_path / "spisok.txt"
    monkeypatch.setattr(razminka_app, "FAYL", file)
    monkeypatch.setattr(razminka_app, "SPISOK", ["Иванов", "Петров", "Сидорова"])
    monkeypatch.setitem(razminka_app.app.config, "TESTING", True)
    return razminka_app.app.test_client()


def test_glavnaya(klient):
    response = klient.get("/")
    assert response.status_code == 200
    assert "Иванов" in response.get_data(as_text=True)


def test_get_udalenie_ne_menyaet_spisok(klient):
    assert klient.get("/udalit/1").status_code == 200
    assert len(razminka_app.SPISOK) == 3


def test_post_udalenie_perenapravlyaet(klient):
    response = klient.post("/udalit/1")
    assert response.status_code == 302
    assert len(razminka_app.SPISOK) == 2
