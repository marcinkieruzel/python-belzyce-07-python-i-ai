"""Klasa Pytanie: jedno pytanie quizu z czterema odpowiedziami."""


class Pytanie:
    """Pytanie jednokrotnego wyboru: treść, 4 odpowiedzi, numer poprawnej (od 0) i kategoria."""

    def __init__(self, tresc, odpowiedzi, poprawna, kategoria):
        self.tresc = tresc
        self.odpowiedzi = odpowiedzi
        self.poprawna = poprawna
        self.kategoria = kategoria

    def czy_poprawna(self, wybor):
        """Zwraca True, gdy `wybor` (numer odpowiedzi od 0) jest poprawną odpowiedzią."""
        return wybor == self.poprawna

    def poprawna_odpowiedz(self):
        """Zwraca tekst poprawnej odpowiedzi, np. "Warszawa"."""
        return self.odpowiedzi[self.poprawna]

    def __str__(self):
        """Tekst dla gracza: [kategoria] treść."""
        return f"[{self.kategoria}] {self.tresc}"

    def __repr__(self):
        """Tekst dla programisty: wygląda jak wywołanie konstruktora."""
        return (f"Pytanie({self.tresc!r}, {self.odpowiedzi!r}, "
                f"{self.poprawna!r}, {self.kategoria!r})")
