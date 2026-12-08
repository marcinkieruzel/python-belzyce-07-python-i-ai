"""Testy klasy Pytanie. Uruchom z katalogu projektu: python3 -m unittest -v"""
import unittest

from quiz.pytanie import Pytanie


def stolica():
    return Pytanie("Stolica Polski to:", ["Kraków", "Warszawa", "Gniezno", "Poznań"], 1, "geografia")


class TestPytanie(unittest.TestCase):
    def test_atrybuty(self):
        p = stolica()
        self.assertEqual(p.tresc, "Stolica Polski to:")
        self.assertEqual(len(p.odpowiedzi), 4)
        self.assertEqual(p.kategoria, "geografia")

    def test_czy_poprawna(self):
        self.assertTrue(stolica().czy_poprawna(1))
        self.assertFalse(stolica().czy_poprawna(0))

    def test_poprawna_odpowiedz(self):
        self.assertEqual(stolica().poprawna_odpowiedz(), "Warszawa")

    def test_str(self):
        self.assertEqual(str(stolica()), "[geografia] Stolica Polski to:")

    def test_repr_odtwarza_obiekt(self):
        kopia = eval(repr(stolica()))
        self.assertEqual(kopia.tresc, "Stolica Polski to:")
        self.assertEqual(kopia.poprawna, 1)
