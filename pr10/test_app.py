import pytest

from .app import create_app
from .registry import Registry

BRAK = "  плохая строка без всего  "
STROKI = (
    "s;иванов иван петрович;ivanov@example.com;80001112233;09с33\n"
    "t;петров пётр сергеевич;petrov@example.com;80007654321;Кафедра И9\n"
    "s;сидорова анна;sidorova@example.com;80009998877;09с34\n"
    f"{BRAK}\n"
)
NOVAYA = {"tip": "s", "fio": "новиков иван", "mail": "novikov@example.com",
          "phone": "80003334455", "gruppa": "09с33"}


@pytest.fixture
def fayl(tmp_path):
    path = tmp_path / "anketa.txt"
    path.write_text(STROKI, encoding="utf-8")
    return path


@pytest.fixture
def klient(fayl):
    app = create_app(fayl)
    app.config["TESTING"] = True
    return app.test_client()


def test_glavnaya(klient):
    response = klient.get("/")
    assert response.status_code == 200
    for surname in ("Иванов", "Петров", "Сидорова"):
        assert surname in response.get_data(as_text=True)


def test_kartochka(klient):
    response = klient.get("/anketi/1")
    assert response.status_code == 200
    assert "Иванов Иван Петрович" in response.get_data(as_text=True)


@pytest.mark.parametrize("number", [0, -1, 99])
def test_nesushchestvuyushchaya_anketa(klient, number):
    assert klient.get(f"/anketi/{number}").status_code == 404


def test_forma_dobavleniya(klient):
    response = klient.get("/dobavit")
    assert response.status_code == 200
    assert 'name="fio"' in response.get_data(as_text=True)


def test_dobavlenie(klient):
    response = klient.post("/dobavit", data=NOVAYA)
    assert response.status_code == 302
    assert response.location == "/anketi/4"
    assert klient.get("/api/anketi/4").json["fio"] == "Новиков Иван"


def test_dobavlenie_s_oshibkoy(klient, fayl):
    response = klient.post("/dobavit", data=dict(NOVAYA, mail="novikov.example.com"))
    assert response.status_code == 400
    assert "novikov.example.com" in response.get_data(as_text=True)
    assert len(klient.get("/api/anketi").json) == 3
    assert fayl.read_text(encoding="utf-8") == STROKI


def test_forma_izmeneniya_zapolnena(klient):
    response = klient.get("/anketi/1/izmenit")
    assert response.status_code == 200
    assert 'value="Иванов Иван Петрович"' in response.get_data(as_text=True)


def test_izmenenie(klient):
    response = klient.post("/anketi/1/izmenit", data=NOVAYA)
    assert response.status_code == 302
    assert response.location == "/anketi/1"
    assert klient.get("/api/anketi/1").json["fio"] == "Новиков Иван"


def test_izmenenie_s_oshibkoy(klient, fayl):
    response = klient.post("/anketi/1/izmenit", data=dict(NOVAYA, mail="novikov.example.com"))
    assert response.status_code == 400
    assert "novikov.example.com" in response.get_data(as_text=True)
    assert klient.get("/api/anketi/1").json["fio"] == "Иванов Иван Петрович"
    assert len(klient.get("/api/anketi").json) == 3
    assert fayl.read_text(encoding="utf-8") == STROKI


def test_get_udalenie_bez_izmeneniy(klient, fayl):
    response = klient.get("/anketi/1/udalit")
    assert response.status_code == 200
    assert "Иванов Иван Петрович" in response.get_data(as_text=True)
    assert len(klient.get("/api/anketi").json) == 3
    assert fayl.read_text(encoding="utf-8") == STROKI


def test_post_udalenie(klient):
    response = klient.post("/anketi/1/udalit")
    assert response.status_code == 302
    assert response.location == "/"
    assert len(klient.get("/api/anketi").json) == 2


def test_posle_udalenia_nomer_sdvinulsya(klient):
    klient.post("/anketi/1/udalit")
    assert klient.get("/api/anketi/1").json["fio"] == "Петров Пётр Сергеевич"


def test_izmenenie_v_fayle(klient, fayl):
    klient.post("/anketi/1/izmenit", data=NOVAYA)
    assert "Новиков Иван" in fayl.read_text(encoding="utf-8")


def test_udalenie_v_fayle(klient, fayl):
    klient.post("/anketi/1/udalit")
    assert "иванов" not in fayl.read_text(encoding="utf-8").lower()


def test_brak_sohranilsya(klient, fayl):
    klient.post("/dobavit", data=NOVAYA)
    assert fayl.read_text(encoding="utf-8").splitlines()[-1] == BRAK
    other_client = create_app(fayl).test_client()
    assert other_client.get("/api/brak").json[0]["stroka"] == BRAK


def test_json_spisok_i_filtr(klient):
    response = klient.get("/api/anketi")
    assert response.is_json
    assert len(response.json) == 3
    teachers = klient.get("/api/anketi", query_string={"rol": "преподаватель"}).json
    assert [person["nomer"] for person in teachers] == [2]


def test_json_statistika(klient):
    assert klient.get("/api/statistika").json == {
        "prinyato": 3, "otkloneno": 1,
        "po_rolyam": {"студент": 2, "преподаватель": 1},
        "po_gruppam": {"09с33": 1, "09с34": 1},
    }


def test_flash_odnorazovyy(klient):
    url = "/anketi/1/udalit"
    response = klient.post(url, follow_redirects=True)
    message = "Анкета «Иванов Иван Петрович» удалена."
    assert message in response.get_data(as_text=True)
    assert message not in klient.get("/").get_data(as_text=True)


def test_pustoy_zhurnal(tmp_path):
    path = tmp_path / "anketa.txt"
    path.touch()
    client = create_app(path).test_client()
    assert "Журнал пока пуст." in client.get("/").get_data(as_text=True)
    assert client.get("/api/anketi").json == []


def test_delete_api(klient):
    response = klient.delete("/api/anketi/1")
    assert response.status_code == 200
    assert response.json["udaleno"]["fio"] == "Иванов Иван Петрович"
    assert klient.delete("/api/anketi/99").status_code == 404


def test_api_dobavlenie_sohranyaetsya(klient, fayl):
    assert klient.post("/api/anketi", json=NOVAYA).status_code == 201
    assert create_app(fayl).test_client().get("/api/anketi/4").json["fio"] == "Новиков Иван"


def test_izmenenie_nesushchestvuyushchey(klient):
    assert klient.post("/anketi/99/izmenit", data=NOVAYA).status_code == 404


def test_proverka_posle_perezapuska(klient, fayl):
    klient.post("/dobavit", data=NOVAYA)
    klient.post("/anketi/2/izmenit", data=dict(NOVAYA, fio="петров пётр"))
    klient.post("/anketi/1/udalit")
    other_client = create_app(fayl).test_client()
    names = [person["fio"] for person in other_client.get("/api/anketi").json]
    assert names == ["Петров Пётр", "Сидорова Анна", "Новиков Иван"]
    assert other_client.get("/api/statistika").json["otkloneno"] == 1


def test_oshibka_zapisi_ne_menyaet_zhurnal(klient, fayl, monkeypatch):
    def fail_to_save(self, filename):
        raise OSError("запись недоступна")

    monkeypatch.setattr(Registry, "save_all", fail_to_save)
    response = klient.post("/api/anketi", json=NOVAYA)
    assert response.status_code == 500
    assert len(klient.get("/api/anketi").json) == 3
    assert fayl.read_text(encoding="utf-8") == STROKI


def test_krugovoe_sohranenie(tmp_path, fayl):
    source = Registry()
    assert source.load(fayl)
    path = tmp_path / "roundtrip.txt"
    for _ in range(3):
        source.save_all(path)
        assert source.load(path)
        assert len(source) == 3
        assert [line for _, line, _ in source.rejected] == [BRAK]
