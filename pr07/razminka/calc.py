def summa(a, b):
    return a + b


def skidka(cena, procent):
    if not 0 <= procent <= 90:
        raise ValueError("скидка должна быть от 0 до 90 процентов")
    return round(cena * (100 - procent) / 100, 2)


def srednee(values):
    if not values:
        raise ValueError("список чисел пуст")
    return sum(values) / len(values)
