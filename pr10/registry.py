from collections import Counter
from pathlib import Path
from tempfile import NamedTemporaryFile

if __package__:
    from .people import AnketaError, parse_line
else:
    from people import AnketaError, parse_line


class Registry:
    def __init__(self):
        self.accepted = []
        self.rejected = []

    def add(self, person):
        self.accepted.append(person)

    def load(self, filename):
        try:
            with open(filename, encoding="utf-8") as file:
                lines = file.read().split("\n")
        except FileNotFoundError:
            return False

        self.accepted.clear()
        self.rejected.clear()
        for number, line in enumerate(lines, 1):
            if line.strip():
                try:
                    self.add(parse_line(line))
                except AnketaError as error:
                    self.rejected.append((number, line, str(error)))
        return True

    def roles(self):
        return dict(Counter(person.role() for person in self))

    def groups(self):
        return dict(Counter(person.extra() for person in self if person.role() == "студент"))

    def save_ok(self, filename):
        with open(filename, "w", encoding="utf-8") as file:
            for person in sorted(self):
                fields = (person.fio, person.mail, person.phone, person.role(), person.extra())
                file.write(";".join(fields) + "\n")

    def save_errors(self, filename):
        with open(filename, "w", encoding="utf-8") as file:
            for number, line, reason in self.rejected:
                file.write(f"Строка {number}: {reason}\n{line}\n")

    def __len__(self):
        return len(self.accepted)

    def __iter__(self):
        return iter(self.accepted)

    def poluchit(self, nomer):
        if 1 <= nomer <= len(self):
            return self.accepted[nomer - 1]
        return None

    def zamenit(self, nomer, person):
        if self.poluchit(nomer) is None:
            return False
        self.accepted[nomer - 1] = person
        return True

    def udalit(self, nomer):
        if self.poluchit(nomer) is None:
            return None
        return self.accepted.pop(nomer - 1)

    def save_all(self, filename):
        """Переписать файл целиком после успешной записи всех строк."""
        path = Path(filename)
        temporary = None
        try:
            with NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n",
                                    dir=path.parent, delete=False) as file:
                temporary = Path(file.name)
                for person in self:
                    file.write(person.v_stroku() + "\n")
                for _, line, _ in self.rejected:
                    file.write(line + "\n")
            temporary.replace(path)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
