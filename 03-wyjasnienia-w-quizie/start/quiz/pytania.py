"""Wczytywanie i sprawdzanie pytań z pliku JSON."""
import json

from quiz.bledy import BladPytania, BladQuizu
from quiz.pytanie import Pytanie

KLUCZE = ["pytanie", "odpowiedzi", "poprawna", "kategoria"]


def sprawdz_pytanie(pytanie, nr):
    """Sprawdza jedno pytanie; nr to jego numer w pliku (od 1). Zły format -> BladPytania."""
    if not isinstance(pytanie, dict):
        raise BladPytania(f"pytanie nr {nr} nie jest obiektem {{...}}")
    for klucz in KLUCZE:
        if klucz not in pytanie:
            raise BladPytania(f"pytanie nr {nr}: brakuje klucza „{klucz}”")
    if not isinstance(pytanie["pytanie"], str) or not pytanie["pytanie"].strip():
        raise BladPytania(f"pytanie nr {nr}: treść pytania ma być niepustym tekstem")
    odpowiedzi = pytanie["odpowiedzi"]
    if not isinstance(odpowiedzi, list) or len(odpowiedzi) != 4:
        raise BladPytania(f"pytanie nr {nr}: mają być 4 odpowiedzi w liście")
    poprawna = pytanie["poprawna"]
    if not isinstance(poprawna, int) or not 0 <= poprawna <= 3:
        raise BladPytania(f"pytanie nr {nr}: „poprawna” to indeks od 0 do 3, a jest {poprawna!r}")


def pytanie_ze_slownika(slownik):
    """Zamienia słownik z pliku JSON na obiekt Pytanie (w JSON treść ma klucz "pytanie")."""
    return Pytanie(slownik["pytanie"], slownik["odpowiedzi"], slownik["poprawna"], slownik["kategoria"])


def wczytaj_pytania(sciezka):
    """Wczytuje i sprawdza pytania z pliku JSON; zwraca listę obiektów Pytanie.

    Brak pliku albo zły format -> BladQuizu.
    """
    try:
        with open(sciezka, encoding="utf-8") as plik:
            pytania = json.load(plik)
    except FileNotFoundError:
        raise BladQuizu(f"nie znalazłem pliku z pytaniami: {sciezka}")
    except json.JSONDecodeError as blad:
        raise BladQuizu(f"plik {sciezka.name} jest uszkodzony: linia {blad.lineno}, kolumna {blad.colno} "
                        f"({blad.msg})")
    if not isinstance(pytania, list) or not pytania:
        raise BladQuizu(f"w pliku {sciezka.name} ma być niepusta lista pytań [...]")
    for nr, pytanie in enumerate(pytania, start=1):
        sprawdz_pytanie(pytanie, nr)
    return [pytanie_ze_slownika(pytanie) for pytanie in pytania]
