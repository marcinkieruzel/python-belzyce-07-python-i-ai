"""Testy klasy Quiz. Uruchom z katalogu projektu: python3 -m unittest -v"""
import random
import unittest

from quiz.gra import Quiz
from quiz.pytanie import Pytanie


def baza(ile):
    """Lista `ile` pytań, w każdym poprawna jest odpowiedź nr 0."""
    return [Pytanie(f"Pytanie {i}", ["a", "b", "c", "d"], 0, "test") for i in range(ile)]


class TestQuiz(unittest.TestCase):
    def setUp(self):
        random.seed(1)

    def test_losuje_bez_powtorzen(self):
        quiz = Quiz(baza(10), 5)
        wylosowane = quiz.losuj()
        self.assertEqual(len(wylosowane), 5)
        self.assertEqual(len(set(id(p) for p in wylosowane)), 5)

    def test_mniej_pytan_niz_liczba_pytan(self):
        quiz = Quiz(baza(3), 5)
        self.assertEqual(len(quiz.losuj()), 3)

    def test_punkty_i_koniec(self):
        quiz = Quiz(baza(4), 3)
        quiz.losuj()
        self.assertTrue(quiz.odpowiedz(0))
        self.assertFalse(quiz.odpowiedz(2))
        self.assertFalse(quiz.koniec())
        self.assertTrue(quiz.odpowiedz(0))
        self.assertTrue(quiz.koniec())
        self.assertEqual(quiz.punkty(), 2)

    def test_losuj_zaczyna_od_nowa(self):
        quiz = Quiz(baza(4), 2)
        quiz.losuj()
        quiz.odpowiedz(0)
        quiz.losuj()
        self.assertEqual(quiz.punkty(), 0)
        self.assertEqual(quiz.wybory, [])

    def test_str(self):
        quiz = Quiz(baza(4), 2)
        quiz.losuj()
        quiz.odpowiedz(0)
        self.assertEqual(str(quiz), "Quiz: pytanie 1/2, 1 pkt")
