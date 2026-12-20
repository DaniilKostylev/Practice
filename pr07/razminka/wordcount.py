from collections import Counter
import re


def chastota(filename):
    with open(filename, encoding="utf-8") as file:
        words = re.findall(r"[^\W_]+(?:[-’'][^\W_]+)*", file.read().lower())
    return dict(Counter(words))
