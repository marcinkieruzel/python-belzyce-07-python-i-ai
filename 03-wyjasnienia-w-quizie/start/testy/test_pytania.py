"""Testy sprawdzania pytań. Uruchom z katalogu projektu: python3 -m unittest -v"""
import unittest

from quiz.bledy import BladPytania
from quiz.pytania import sprawdz_pytanie


def dobre_pytanie():
    """Nowa kopia poprawnego pytania - każdy test psuje swoją."""
    return {"pytanie": "Stolica Polski to:", "odpowiedzi": ["Kraków", "Warszawa", "Gniezno", "Poznań"],
            "poprawna": 1, "kategoria": "geografia"}


class TestSprawdzPytanie(unittest.TestCase):
    def test_dobre_pytanie_przechodzi(self):
        sprawdz_pytanie(dobre_pytanie(), 1)

    def test_poprawna_poza_zakresem(self):
        pytanie = dobre_pytanie()
        pytanie["poprawna"] = 7
        with self.assertRaises(BladPytania):
            sprawdz_pytanie(pytanie, 1)

    def test_trzy_odpowiedzi(self):
        pytanie = dobre_pytanie()
        pytanie["odpowiedzi"] = ["Kraków", "Warszawa", "Gniezno"]
        with self.assertRaises(BladPytania):
            sprawdz_pytanie(pytanie, 1)

    def test_brak_klucza(self):
        pytanie = dobre_pytanie()
        del pytanie["kategoria"]
        with self.assertRaises(BladPytania):
            sprawdz_pytanie(pytanie, 1)

    def test_numer_pytania_w_komunikacie(self):
        pytanie = dobre_pytanie()
        pytanie["poprawna"] = 7
        with self.assertRaises(BladPytania) as kontekst:
            sprawdz_pytanie(pytanie, 12)
        self.assertIn("12", str(kontekst.exception))
