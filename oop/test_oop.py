"""Дымовые и граничные проверки для обеих практических работ."""
from datetime import date
from decimal import Decimal
import io
import unittest

from farmer_sim import Farm, demo, play
from oop_classes import Account, ComplexNumber, Password, QuadraticEquation, StudentRegister, Vector3D


class OrdinaryOOPTests(unittest.TestCase):
    def test_account_boundaries(self):
        account = Account("Условная", "00001", 5, date(2026, 9, 1), 100)
        self.assertEqual(account.apply_interest(), Decimal("105.00"))
        with self.assertRaises(ValueError):
            account.to_usd(0)
        with self.assertRaises(ValueError):
            account.withdraw(106)
        self.assertEqual(account.balance, Decimal("105.00"))

    def test_math(self):
        self.assertEqual(QuadraticEquation(1, -3, 2).solve()[1], (1, 2))
        self.assertEqual(ComplexNumber(2, 3) * ComplexNumber(4, -1), ComplexNumber(11, 10))
        a, b = Vector3D.from_components(1, 0, 0), Vector3D.from_components(0, 1, 0)
        self.assertEqual(a.angle(b), 90)

    def test_password(self):
        for size in (10, 12, 20):
            password = Password.generate(size)
            self.assertEqual(len(password), size)
            self.assertTrue(Password.is_safe(password))
        self.assertFalse(Password.is_safe("ABCDEFGHIJ0"))
        with self.assertRaises(ValueError):
            Password.generate(9)

    def test_students(self):
        from pathlib import Path
        reg = StudentRegister.import_json(Path(__file__).with_name("students_sample.json"))
        self.assertEqual(len(reg.by_group("ИТ-31")), 2)
        self.assertEqual(len(reg.born_after(2005)), 1)


class FarmerTests(unittest.TestCase):
    def test_day_and_night_and_failed_action(self):
        farm = Farm()
        self.assertEqual((farm.balance, farm.field_limit, farm.animal_limit), (100, 5, 3))
        with self.assertRaises(ValueError):
            farm.do("buy_animal", "корова", 100)
        self.assertEqual(farm.actions, 0)
        for command in [("plant", "пшеница", 2), ("water",), ("feed",)]:
            farm.do(*command)
        self.assertTrue(farm.night)
        with self.assertRaises(ValueError):
            farm.do("buy_seeds", "пшеница")
        farm.do("sleep")
        self.assertEqual((farm.day, farm.actions), (2, 0))
        self.assertTrue(farm.animals[0].adult)

    def test_real_menu(self):
        actions = iter(["3", "пшеница", "2", "4", "5", "10", "0"])
        output = io.StringIO()
        farm = play(lambda _: next(actions), lambda text: output.write(text + "\n"))
        self.assertEqual((farm.day, farm.balance), (2, 98))
        self.assertIn("Посажено:", output.getvalue())

    def test_achievable_end(self):
        farm = demo(lambda _: None)
        for _ in range(6000):
            if farm.won:
                break
            if farm.night:
                farm.do("sleep")
            elif any(p.ready for p in farm.fields):
                farm.do("harvest")
            elif +farm.inventory:
                farm.do("sell")
            elif any(not p.watered for p in farm.fields):
                farm.do("water")
            elif not farm.fields and farm.seeds["пшеница"] >= farm.field_limit:
                farm.do("plant", "пшеница", farm.field_limit)
            elif not farm.fields:
                farm.do("buy_seeds", "пшеница", farm.field_limit)
            elif any(a.stock for a in farm.animals):
                farm.do("collect")
            elif any(not a.fed for a in farm.animals):
                farm.do("feed")
            else:
                farm.do("buy_seeds", "пшеница", 1)
        self.assertTrue(farm.won)
        self.assertGreaterEqual(farm.balance, 100000)


if __name__ == "__main__":
    unittest.main()
