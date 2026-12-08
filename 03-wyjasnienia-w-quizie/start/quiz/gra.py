"""Klasa Quiz: jedna rozgrywka - losowanie pytań, odpowiedzi gracza i punkty."""
import random

from quiz.punkty import policz_punkty


class Quiz:
    """Jedna gra: losuje pytania z bazy, zbiera odpowiedzi gracza i liczy punkty.

    Quiz niczego nie wypisuje i o nic nie pyta - rozmową z graczem zajmuje się main.py.
    """

    def __init__(self, pytania, liczba_pytan=5):
        self.pytania = pytania
        self.liczba_pytan = min(liczba_pytan, len(pytania))
        self.wylosowane = []
        self.wybory = []

    def losuj(self):
        """Losuje `liczba_pytan` różnych pytań, zaczyna grę od nowa i zwraca listę wylosowanych."""
        self.wylosowane = random.sample(self.pytania, self.liczba_pytan)
        self.wybory = []
        return self.wylosowane

    def odpowiedz(self, wybor):
        """Zapisuje odpowiedź gracza na kolejne pytanie. Zwraca True, gdy była poprawna."""
        pytanie = self.wylosowane[len(self.wybory)]
        self.wybory.append(wybor)
        return pytanie.czy_poprawna(wybor)

    def koniec(self):
        """Zwraca True, gdy gracz odpowiedział na wszystkie wylosowane pytania."""
        return len(self.wybory) == len(self.wylosowane)

    def punkty(self):
        """Zwraca liczbę poprawnych odpowiedzi udzielonych do tej pory."""
        return policz_punkty(self.wylosowane[:len(self.wybory)], self.wybory)

    def __str__(self):
        return f"Quiz: pytanie {len(self.wybory)}/{self.liczba_pytan}, {self.punkty()} pkt"

    def __repr__(self):
        return f"Quiz(<{len(self.pytania)} pytań>, liczba_pytan={self.liczba_pytan})"
