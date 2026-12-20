"""Консольная игра «Симулятор фермера». Python 3, без зависимостей."""
from collections import Counter
from dataclasses import dataclass
import argparse

ACTIONS_PER_DAY = 3
TARGET = 100_000


@dataclass(frozen=True)
class CropType:
    seed_price: int
    watered_days: int
    yield_amount: int
    harvest_price: int


CROPS = {
    "пшеница": CropType(5, 2, 4, 8),
    "кукуруза": CropType(12, 3, 5, 13),
    "картофель": CropType(18, 4, 6, 18),
}


@dataclass(frozen=True)
class AnimalType:
    purchase_price: int
    adult_age: int
    feed_price: int
    product: str
    sale_price: int


ANIMALS = {
    "курица": AnimalType(25, 1, 2, "яйцо", 9),
    "корова": AnimalType(180, 3, 8, "молоко", 42),
    "овца": AnimalType(130, 2, 5, "шерсть", 28),
}
PRICES = {k: v.harvest_price for k, v in CROPS.items()}
PRICES.update({v.product: v.sale_price for v in ANIMALS.values()})


@dataclass
class Plant:
    name: str
    growth: int = 0
    watered: bool = False

    @property
    def ready(self):
        return self.growth >= CROPS[self.name].watered_days

    def next_day(self):
        if self.watered and not self.ready:
            self.growth += 1
        self.watered = False


@dataclass
class Animal:
    name: str
    age: int = 0
    fed: bool = False
    stock: int = 0

    @property
    def adult(self):
        return self.age >= ANIMALS[self.name].adult_age

    def next_day(self):
        if self.fed:
            self.age += 1
            if self.adult:
                self.stock += 1
        self.fed = False


class Farm:
    """Состояние фермы; меню не смешано с игровой логикой."""

    def __init__(self):
        self.balance = 100
        self.field_limit = 5
        self.animal_limit = 3
        self.fields: list[Plant] = []
        self.animals = [Animal("курица")]
        self.seeds = Counter({"пшеница": 2})
        self.inventory = Counter()
        self.day = 1
        self.actions = 0
        self.upgrades = 0

    @property
    def night(self):
        return self.actions >= ACTIONS_PER_DAY

    @property
    def won(self):
        return self.balance >= TARGET and self.upgrades > 0

    def _pay(self, total):
        if self.balance < total:
            raise ValueError(f"Недостаточно монет: нужно {total}.")
        self.balance -= total

    @staticmethod
    def _quantity(count):
        if type(count) is not int or count < 1:
            raise ValueError("Количество должно быть целым положительным числом.")

    def do(self, name, *args):
        commands = {
            "buy_seeds": self.buy_seeds, "buy_animal": self.buy_animal,
            "plant": self.plant, "water": self.water, "feed": self.feed,
            "harvest": self.harvest, "collect": self.collect, "sell": self.sell,
            "upgrade": self.upgrade, "sleep": self.sleep,
        }
        if name == "sleep":
            return self.sleep()
        if self.night:
            raise ValueError("Наступила ночь: сначала нужно поспать.")
        if name not in commands:
            raise ValueError("Неизвестное действие.")
        message = commands[name](*args)
        self.actions += 1
        return message

    def buy_seeds(self, crop, count=1):
        self._quantity(count)
        if crop not in CROPS:
            raise ValueError("Неизвестная культура.")
        self._pay(CROPS[crop].seed_price * count)
        self.seeds[crop] += count
        return f"Куплено семян: {crop}, {count} шт."

    def buy_animal(self, kind, count=1):
        self._quantity(count)
        if kind not in ANIMALS:
            raise ValueError("Неизвестное животное.")
        if len(self.animals) + count > self.animal_limit:
            raise ValueError("Не хватает мест для животных.")
        self._pay(ANIMALS[kind].purchase_price * count)
        self.animals.extend(Animal(kind) for _ in range(count))
        return f"Куплено животных: {kind}, {count} шт."

    def plant(self, crop, count=1):
        self._quantity(count)
        if crop not in CROPS:
            raise ValueError("Неизвестная культура.")
        if self.seeds[crop] < count:
            raise ValueError("Не хватает семян.")
        if len(self.fields) + count > self.field_limit:
            raise ValueError("Не хватает свободных полей.")
        self.seeds[crop] -= count
        self.fields.extend(Plant(crop) for _ in range(count))
        return f"Посажено: {crop}, {count} шт."

    def water(self):
        targets = [p for p in self.fields if not p.watered and not p.ready]
        if not targets:
            raise ValueError("Нет неполитых растений, которым нужен полив.")
        for p in targets:
            p.watered = True
        return f"Полито растений: {len(targets)}."

    def feed(self):
        targets = [a for a in self.animals if not a.fed]
        if not targets:
            raise ValueError("Нет некормленых животных.")
        self._pay(sum(ANIMALS[a.name].feed_price for a in targets))
        for a in targets:
            a.fed = True
        return f"Накормлено животных: {len(targets)}."

    def harvest(self):
        if not any(p.ready for p in self.fields):
            raise ValueError("Нет спелого урожая.")
        got = Counter()
        for p in self.fields:
            if p.ready:
                got[p.name] += CROPS[p.name].yield_amount
        self.inventory.update(got)
        self.fields = [p for p in self.fields if not p.ready]
        return f"Собрано: {dict(got)}."

    def collect(self):
        got = Counter()
        for a in self.animals:
            if a.stock:
                got[ANIMALS[a.name].product] += a.stock
                a.stock = 0
        if not got:
            raise ValueError("Нет готовых продуктов животных.")
        self.inventory.update(got)
        return f"Получены продукты: {dict(got)}."

    def sell(self, product=None, count=None):
        if product is None:
            sold = {k: n for k, n in self.inventory.items() if n > 0}
        else:
            if product not in PRICES:
                raise ValueError("Неизвестный продукт.")
            count = self.inventory[product] if count is None else count
            self._quantity(count)
            if count > self.inventory[product]:
                raise ValueError("Нет такого количества на складе.")
            sold = {product: count}
        if not sold:
            raise ValueError("Склад пуст.")
        revenue = sum(PRICES[p] * n for p, n in sold.items())
        self.balance += revenue
        self.inventory.subtract(sold)
        return f"Продано: {sold}. Выручка: {revenue} монет."

    def upgrade(self, kind):
        if kind == "поля":
            price = self.field_limit * 10
            self._pay(price)
            self.field_limit += 5
            text = f"Полей стало {self.field_limit}"
        elif kind == "стойла":
            price = self.animal_limit * 20
            self._pay(price)
            self.animal_limit += 3
            text = f"Мест для животных стало {self.animal_limit}"
        else:
            raise ValueError("Выберите «поля» или «стойла».")
        self.upgrades += 1
        return f"{text}. Цена: {price} монет."

    def sleep(self):
        if not self.night:
            raise ValueError("Сначала выполните три дневных действия.")
        for p in self.fields:
            p.next_day()
        for a in self.animals:
            a.next_day()
        self.day += 1
        self.actions = 0
        return f"День {self.day}."

    def status(self):
        stage = "ночь" if self.night else "день"
        field_info = [f"{p.name} {p.growth}/{CROPS[p.name].watered_days}"
                      + (" (созрело)" if p.ready else " (полито)" if p.watered else "")
                      for p in self.fields]
        animal_info = [f"{a.name}: {'взрослое' if a.adult else 'молодое'}, "
                       f"{'накормлено' if a.fed else 'голодно'}, продуктов {a.stock}"
                       for a in self.animals]
        return (f"День {self.day}, {stage}; баланс {self.balance} монет; "
                f"действий {self.actions}/{ACTIONS_PER_DAY}.\n"
                f"Поля {len(self.fields)}/{self.field_limit}: {', '.join(field_info) or 'пусто'}.\n"
                f"Животные {len(self.animals)}/{self.animal_limit}: {', '.join(animal_info)}.\n"
                f"Семена: {dict(+self.seeds)}. Склад: {dict(+self.inventory)}. Улучшений: {self.upgrades}.")


MENU = """1 Купить семена · 2 Купить животных · 3 Посадить · 4 Полить
5 Покормить · 6 Собрать урожай · 7 Собрать продукты · 8 Продать склад
9 Улучшить ферму · 10 Спать · 0 Выход"""


def play(input_fn=input, output=print):
    farm = Farm()
    output("Симулятор фермера. Цель: улучшить ферму и накопить 100 000 монет.")
    while not farm.won:
        output(farm.status())
        output(MENU if not farm.night else "10 Спать · 0 Выход")
        try:
            choice = input_fn("Действие: ").strip()
            if choice == "0":
                return farm
            if farm.night and choice != "10":
                raise ValueError("Ночь: выберите сон или выход.")
            if choice in {"1", "3"}:
                crop = input_fn("Культура (пшеница/кукуруза/картофель): ").strip().lower()
                count = int(input_fn("Количество: "))
                message = farm.do({"1": "buy_seeds", "3": "plant"}[choice], crop, count)
            elif choice == "2":
                kind = input_fn("Животное (курица/корова/овца): ").strip().lower()
                count = int(input_fn("Количество: "))
                message = farm.do("buy_animal", kind, count)
            elif choice == "9":
                message = farm.do("upgrade", input_fn("Что улучшить (поля/стойла): ").strip().lower())
            elif choice in {"4", "5", "6", "7", "8", "10"}:
                message = farm.do({"4": "water", "5": "feed", "6": "harvest",
                                   "7": "collect", "8": "sell", "10": "sleep"}[choice])
            else:
                raise ValueError("Такого пункта нет в меню.")
            output(message)
        except (EOFError, KeyboardInterrupt):
            output("Игра завершена.")
            return farm
        except ValueError as exc:
            output(f"Действие не выполнено: {exc}")
    output(f"Победа! Баланс {farm.balance} монет, улучшений: {farm.upgrades}.")
    return farm


def demo(output=print):
    farm = Farm()
    output(farm.status())
    scenario = [
        ("plant", "пшеница", 2), ("water",), ("feed",), ("sleep",),
        ("water",), ("collect",), ("feed",), ("sleep",),
        ("harvest",), ("collect",), ("sell",), ("sleep",),
        ("upgrade", "поля"), ("buy_animal", "курица"), ("feed",), ("sleep",),
    ]
    for cmd in scenario:
        output(farm.do(*cmd))
    output(farm.status())
    assert farm.field_limit == 10 and farm.balance == 99 and farm.day == 5
    return farm


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", help="сценарий без ввода")
    if parser.parse_args().demo:
        demo()
    else:
        play()


if __name__ == "__main__":
    main()
