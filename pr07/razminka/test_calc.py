import pytest

from .calc import skidka, srednee, summa


def test_summa_dva_polozhitelnyh():
    assert summa(2, 3) == 5


def test_summa_s_nulem():
    assert summa(7, 0) == 7


def test_skidka_desyat_procentov():
    assert skidka(1000, 10) == 900


def test_skidka_slishkom_bolshaya():
    with pytest.raises(ValueError):
        skidka(1000, 95)


def test_srednee_pustogo_spiska():
    with pytest.raises(ValueError):
        srednee([])


@pytest.mark.parametrize(("values", "expected"), [([5], 5), ([2, 4], 3),
                                                  ([1, 2, 3, 4], 2.5), ([-2, 2], 0)])
def test_srednee(values, expected):
    assert srednee(values) == expected
