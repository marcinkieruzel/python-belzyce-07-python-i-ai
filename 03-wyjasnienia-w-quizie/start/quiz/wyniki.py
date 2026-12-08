"""Zapis i odczyt wyników graczy w pliku CSV (dane/wyniki.csv)."""
import csv
from datetime import datetime

NAGLOWEK_WYNIKOW = ["data", "imie", "punkty", "maks"]


def zapisz_wynik(sciezka, imie, punkty, maks):
    """Dopisuje wynik na końcu pliku CSV; nagłówek pisze tylko wtedy, gdy pliku jeszcze nie ma."""
    nowy_plik = not sciezka.exists()
    with open(sciezka, "a", encoding="utf-8", newline="") as plik:
        pisarz = csv.writer(plik)
        if nowy_plik:
            pisarz.writerow(NAGLOWEK_WYNIKOW)
        pisarz.writerow([datetime.now().isoformat(timespec="seconds"), imie, punkty, maks])


def wczytaj_ranking(sciezka):
    """Zwraca ranking z pliku CSV: listę słowników {"imie": ..., "punkty": ...}, punkty jako int.

    Uszkodzone wiersze pomija. Gdy pliku jeszcze nie ma, zwraca pustą listę.
    """
    if not sciezka.exists():
        return []
    ranking = []
    with open(sciezka, encoding="utf-8", newline="") as plik:
        for wiersz in csv.DictReader(plik):
            try:
                ranking.append({"imie": wiersz["imie"], "punkty": int(wiersz["punkty"])})
            except (ValueError, TypeError):      # TypeError: brakujące pole, DictReader daje None
                continue
    return ranking
