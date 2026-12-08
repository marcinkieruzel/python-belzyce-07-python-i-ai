"""Testy liczenia punktów. Uruchom z katalogu projektu: python3 -m unittest -v"""
import unittest

from quiz.punkty import policz_punkty
from quiz.pytanie import Pytanie

STOLICA = Pytanie("Stolica Polski to:", ["Kraków", "Warszawa", "Gniezno", "Poznań"], 1, "geografia")
ZELAZO = Pytanie("Jaki symbol chemiczny ma żelazo?", ["Fe", "Zn", "Ż", "Ir"], 0, "nauka")


class TestPunkty(unittest.TestCase):
    def test_wszystkie_dobre(self):
        self.assertEqual(policz_punkty([STOLICA, ZELAZO], [1, 0]), 2)

    def test_czesc_dobra(self):
        self.assertEqual(policz_punkty([STOLICA, ZELAZO], [1, 3]), 1)

    def test_pusta_gra(self):
        self.assertEqual(policz_punkty([], []), 0)

    def test_rozna_dlugosc(self):
        with self.assertRaises(ValueError):
            policz_punkty([STOLICA, ZELAZO], [1])
