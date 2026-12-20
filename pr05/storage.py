def read_lines(filename):
    with open(filename, encoding="utf-8") as file:
        return file.read().splitlines()


def save_results(accepted, rejected, ok_file, errors_file):
    with open(ok_file, "w", encoding="utf-8") as file:
        for person in accepted:
            fields = (person["fio"], person["mail"], person["phone"], person["group"])
            file.write(";".join(fields) + "\n")

    with open(errors_file, "w", encoding="utf-8") as file:
        for number, line, reason in rejected:
            file.write(f"Строка {number}: {reason}\n{line}\n")
