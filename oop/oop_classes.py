"""Практическая работа №1: восемь примеров ООП (Python 3)."""
from abc import ABC, abstractmethod
from collections import defaultdict
from dataclasses import asdict, dataclass, field
from datetime import date
from decimal import Decimal
import json
import math
from pathlib import Path
import re
import secrets
import string


def money(value):
    """Преобразование учебной денежной величины без двоичного округления."""
    number = Decimal(str(value))
    if not number.is_finite() or number < 0:
        raise ValueError("Ожидается конечное неотрицательное число")
    return number


# 1. Банковский счёт
@dataclass
class Account:
    surname: str = "Не указан"
    number: str = "000000"
    interest_rate: Decimal = Decimal("0")
    opened: date = field(default_factory=date.today)
    balance: Decimal = Decimal("0")

    def __post_init__(self):
        self.change_owner(self.surname)
        self.number = str(self.number)
        self.interest_rate = money(self.interest_rate)
        self.balance = money(self.balance)

    def change_owner(self, surname):
        if not isinstance(surname, str) or not surname.strip():
            raise ValueError("Введите фамилию")
        self.surname = surname.strip()

    def withdraw(self, amount):
        amount = money(amount)
        if amount > self.balance:
            raise ValueError("Недостаточно средств")
        self.balance -= amount
        return self.balance

    def deposit(self, amount):
        self.balance += money(amount)
        return self.balance

    def apply_interest(self):
        self.balance += (self.balance * self.interest_rate / 100).quantize(Decimal("0.01"))
        return self.balance

    def to_usd(self, rub_per_usd):
        rate = money(rub_per_usd)
        if rate == 0:
            raise ValueError("Курс должен быть больше нуля")
        return (self.balance / rate).quantize(Decimal("0.01"))


# 2. Квадратное уравнение
@dataclass
class QuadraticEquation:
    a: float
    b: float
    c: float

    def solve(self):
        """(Статус, действительные корни); обработаны также a=0 и D=0."""
        if self.a == 0:
            if self.b == 0:
                return ("бесконечно много" if self.c == 0 else "нет решений", ())
            return "линейное", (-self.c / self.b,)
        d = self.b**2 - 4 * self.a * self.c
        if d < 0:
            return "нет действительных корней", ()
        if d == 0:
            return "один (двукратный) корень", (-self.b / (2 * self.a),)
        q = -0.5 * (self.b + math.copysign(math.sqrt(d), self.b))
        return "два корня", tuple(sorted((q / self.a, self.c / q)))


# 3. Комплексные числа
@dataclass(frozen=True)
class ComplexNumber:
    real: float
    imag: float = 0

    def __add__(self, other):
        return ComplexNumber(self.real + other.real, self.imag + other.imag)

    def __sub__(self, other):
        return ComplexNumber(self.real - other.real, self.imag - other.imag)

    def __mul__(self, other):
        return ComplexNumber(self.real * other.real - self.imag * other.imag,
                             self.real * other.imag + self.imag * other.real)

    def __str__(self):
        return f"{self.real:g}{self.imag:+g}i"


# 4. Трёхмерные векторы, заданные началом и концом
@dataclass(frozen=True)
class Vector3D:
    start: tuple[float, float, float]
    end: tuple[float, float, float]

    def __post_init__(self):
        if len(self.start) != 3 or len(self.end) != 3:
            raise ValueError("У каждой точки должны быть три координаты")

    @classmethod
    def from_components(cls, x, y, z):
        return cls((0, 0, 0), (x, y, z))

    @property
    def xyz(self):
        return tuple(v - u for u, v in zip(self.start, self.end))

    def __add__(self, other):
        return self.from_components(*(a + b for a, b in zip(self.xyz, other.xyz)))

    def __sub__(self, other):
        return self.from_components(*(a - b for a, b in zip(self.xyz, other.xyz)))

    def dot(self, other):
        return sum(a * b for a, b in zip(self.xyz, other.xyz))

    def length(self):
        return math.hypot(*self.xyz)

    def angle(self, other):
        denominator = self.length() * other.length()
        if denominator == 0:
            raise ValueError("Угол с нулевым вектором не определён")
        cosine = self.dot(other) / denominator
        return math.degrees(math.acos(max(-1, min(1, cosine))))


# 5. Генератор и проверка пароля
class Password:
    groups = (string.ascii_lowercase, string.ascii_uppercase, string.digits)
    alphabet = "".join(groups) + "!@#%+-_"

    @staticmethod
    def is_safe(password):
        return (isinstance(password, str) and len(password) >= 10
                and all(re.search(pattern, password) for pattern in (r"[a-z]", r"[A-Z]", r"[0-9]")))

    @classmethod
    def generate(cls, length=12):
        if not isinstance(length, int) or length < 10:
            raise ValueError("Длина пароля не менее 10")
        chars = [secrets.choice(group) for group in cls.groups]
        chars.extend(secrets.choice(cls.alphabet) for _ in range(length - len(chars)))
        secrets.SystemRandom().shuffle(chars)
        return "".join(chars)


# 6. Плоские геометрические фигуры
@dataclass
class Shape(ABC):
    x: float = 0
    y: float = 0

    def move(self, dx, dy):
        self.x += dx
        self.y += dy

    @staticmethod
    def _positive(value):
        if not math.isfinite(value) or value <= 0:
            raise ValueError("Размер должен быть конечным и положительным")

    @abstractmethod
    def resize(self, *dimensions): ...

    @abstractmethod
    def area(self): ...


@dataclass
class Circle(Shape):
    radius: float = 1

    def __post_init__(self): self._positive(self.radius)
    def resize(self, radius):
        self._positive(radius)
        self.radius = radius
    def area(self): return math.pi * self.radius**2


@dataclass
class Square(Shape):
    side: float = 1

    def __post_init__(self): self._positive(self.side)
    def resize(self, side):
        self._positive(side)
        self.side = side
    def area(self): return self.side**2


@dataclass
class Rectangle(Shape):
    width: float = 1
    height: float = 1

    def __post_init__(self):
        self._positive(self.width)
        self._positive(self.height)
    def resize(self, width, height):
        self._positive(width)
        self._positive(height)
        self.width, self.height = width, height
    def area(self): return self.width * self.height


# 7. Иерархия товаров и группа товаров
@dataclass(frozen=True)
class Product:
    name: str
    price: Decimal

    def __post_init__(self):
        object.__setattr__(self, "price", money(self.price))


@dataclass(frozen=True)
class Food(Product):
    expiration: date | None = None


@dataclass(frozen=True)
class Appliance(Product):
    guarantee_months: int = 12


@dataclass
class ProductGroup:
    items: list = field(default_factory=list)

    def add(self, product, quantity=1):
        if not isinstance(product, Product) or type(quantity) is not int or quantity < 1:
            raise ValueError("Нужны товар и целое положительное количество")
        self.items.append((product, quantity))

    def total(self):
        return sum((p.price * n for p, n in self.items), Decimal("0"))


# 8. Студент, выборки и JSON
@dataclass
class Student:
    id: int
    surname: str
    name: str
    patronymic: str
    birth_date: date
    address: str
    phone: str
    faculty: str
    course: int
    group: str
    gpa: float

    def __post_init__(self):
        if not 0 <= self.gpa <= 5 or self.course < 1:
            raise ValueError("Средний балл 0–5, курс не ниже 1")

    def scholarship(self):
        # Условная шкала для примера: официальные правила не предполагаются.
        if self.gpa >= 4.75:
            return 5000
        if self.gpa >= 4:
            return 3000
        return 0

    def to_dict(self):
        record = asdict(self)
        record["birth_date"] = self.birth_date.isoformat()
        return record

    @classmethod
    def from_dict(cls, record):
        return cls(**{**record, "birth_date": date.fromisoformat(record["birth_date"])})


@dataclass
class StudentRegister:
    students: list[Student]

    def by_faculty(self, value):
        return [s for s in self.students if s.faculty.casefold() == value.casefold()]

    def by_faculty_and_course(self):
        groups = defaultdict(list)
        for s in self.students:
            groups[(s.faculty, s.course)].append(s)
        return dict(sorted(groups.items()))

    def born_after(self, year):
        return [s for s in self.students if s.birth_date.year > year]

    def by_group(self, value):
        return [s for s in self.students if s.group.casefold() == value.casefold()]

    def export_json(self, filename):
        Path(filename).write_text(json.dumps([s.to_dict() for s in self.students], ensure_ascii=False, indent=2),
                                  encoding="utf-8")

    @classmethod
    def import_json(cls, filename):
        return cls([Student.from_dict(s) for s in json.loads(Path(filename).read_text(encoding="utf-8"))])
