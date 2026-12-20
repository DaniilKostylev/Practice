import pytest

from .wordcount import chastota


@pytest.fixture
def fayl_s_tekstom(tmp_path):
    path = tmp_path / "text.txt"
    path.write_text("Мама мыла раму. Рама, мама, рама!", encoding="utf-8")
    return path


def test_chastota_povtorov(fayl_s_tekstom):
    counts = chastota(fayl_s_tekstom)
    assert counts["мама"] == counts["рама"] == 2


def test_bez_znakov_prepinaniya(fayl_s_tekstom):
    counts = chastota(fayl_s_tekstom)
    assert "рама," not in counts and "раму." not in counts


def test_chislo_raznyh_slov(fayl_s_tekstom):
    assert len(chastota(fayl_s_tekstom)) == 4
