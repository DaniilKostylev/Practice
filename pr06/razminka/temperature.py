class Temperature:
    def __init__(self, celsius):
        self.celsius = celsius

    @property
    def fahrenheit(self):
        return self.celsius * 9 / 5 + 32

    def __str__(self):
        return f"{self.celsius:.1f} C = {self.fahrenheit:.1f} F"

    def __lt__(self, other):
        return self.celsius < other.celsius


if __name__ == "__main__":
    temperatures = [Temperature(21.5), Temperature(-3), Temperature(12)]
    print("По возрастанию:")
    for temperature in sorted(temperatures):
        print(temperature)
    print(f"Самый тёплый: {max(temperatures)}")
