"""Menu i rozgrywka - jedyny moduł pakietu, który rozmawia z graczem (print i input).

Uruchom z katalogu projektu:  python3 -m quiz
"""
import sys
from pathlib import Path

from quiz.bledy import BladQuizu
from quiz.gra import Quiz
from quiz.pytania import wczytaj_pytania
from quiz.wyniki import wczytaj_ranking, zapisz_wynik

KATALOG = Path(__file__).parent.parent          # katalog projektu: ten nad pakietem quiz/
PLIK_PYTAN = KATALOG / "dane" / "pytania.json"
PLIK_WYNIKOW = KATALOG / "dane" / "wyniki.csv"
LICZBA_PYTAN = 5


def ramka(*linie, znak="#"):
    """Zwraca tekst: podane linie w ramce ze znaku `znak`. Niczego nie wypisuje — zwraca.

    Ramka jest tak szeroka, żeby zmieściła najdłuższą linię. Między znakiem ramki a tekstem jest
    jedna spacja z każdej strony. Linie ramki są połączone znakiem nowej linii, bez nowej linii na końcu.
    Przykłady (tak wyglądają po wypisaniu przez print):

    ramka("Quiz")                         ramka("QUIZ", "1) Graj", znak="=")
        ########                              ===========
        # Quiz #                              = QUIZ    =
        ########                              = 1) Graj =
                                              ===========
    """
    szerokosc = 0
    for linia in linie:
        if len(linia) > szerokosc:
            szerokosc = len(linia)
    brzeg = znak * (szerokosc + 4)
    wiersze = [brzeg]
    for linia in linie:
        wiersze.append(f"{znak} {linia:<{szerokosc}} {znak}")
    wiersze.append(brzeg)
    return "\n".join(wiersze)


def pokaz_menu():
    """Wypisuje menu główne w ramce (użyj funkcji ramka). Menu ma cztery opcje, w tej kolejności:

    1) Graj
    2) Ranking
    3) Zasady
    0) Wyjście
    """
    print()
    print(ramka("QUIZ WIEDZY", "", "1) Graj", "2) Ranking", "3) Zasady", "0) Wyjście"))


def wczytaj_wybor(dozwolone, komunikat="Twój wybór: "):
    """Pyta gracza, dopóki nie wpisze jednej z opcji z listy `dozwolone`, i zwraca tę opcję jako tekst.

    Pyta przez input(komunikat). Spacje na początku i na końcu odpowiedzi pomija (strip).
    Po złej odpowiedzi wypisuje, co można wpisać, i pyta jeszcze raz.
    Przykład: wczytaj_wybor(["1", "2", "0"]) — gracz wpisuje "x", potem "2" — funkcja zwraca "2".
    """
    while True:
        wybor = input(komunikat).strip()
        if wybor in dozwolone:
            return wybor
        print(f"Nie ma takiej opcji. Wpisz jedno z: {', '.join(dozwolone)}.")


def zadaj_pytanie(pytanie):
    """Wypisuje pytanie (obiekt Pytanie) z odpowiedziami i zwraca numer odpowiedzi gracza od 0.

    1. Wypisuje pytanie - print(pytanie) korzysta z Pytanie.__str__: [kategoria] treść.
    2. Wypisuje odpowiedzi ponumerowane od 1, każdą w osobnej linii: "1) pwd", "2) ls", ...
    3. Wczytuje numer odpowiedzi funkcją wczytaj_wybor i zwraca go liczony od 0
       (gracz wpisał "2" - funkcja zwraca 1). Nie ocenia odpowiedzi - to robi Quiz.
    """
    print(pytanie)
    dozwolone = []
    for nr, odpowiedz in enumerate(pytanie.odpowiedzi, start=1):
        print(f"  {nr}) {odpowiedz}")
        dozwolone.append(str(nr))
    return int(wczytaj_wybor(dozwolone, "Twoja odpowiedź: ")) - 1


def rozegraj(pytania, liczba_pytan=LICZBA_PYTAN):
    """Rozgrywa jedną grę obiektem Quiz i zwraca liczbę zdobytych punktów.

    Przed każdym pytaniem wypisuje numer, np. „Pytanie 2/5”, po odpowiedzi - „Dobrze!”
    albo „Źle. Poprawna odpowiedź: …”.
    """
    quiz = Quiz(pytania, liczba_pytan)
    wylosowane = quiz.losuj()
    for nr, pytanie in enumerate(wylosowane, start=1):
        print()
        print(f"Pytanie {nr}/{len(wylosowane)}")
        wybor = zadaj_pytanie(pytanie)
        if quiz.odpowiedz(wybor):
            print("Dobrze!")
        else:
            print(f"Źle. Poprawna odpowiedź: {pytanie.poprawna_odpowiedz()}")
    return quiz.punkty()


def pokaz_ranking(ranking, ile=5):
    """Wypisuje `ile` najlepszych wyników: miejsce, imię i punkty, od największej liczby punktów.

    Sortuj funkcją sorted z key=lambda ... Przy remisie wyżej jest ten, kto zagrał wcześniej
    (sorted tak działa sam z siebie). Gdy ranking jest pusty, wypisuje „Ranking jest pusty — zagraj pierwszy!”.
    """
    print()
    if len(ranking) == 0:
        print("Ranking jest pusty — zagraj pierwszy!")
        return
    print("RANKING")
    najlepsi = sorted(ranking, key=lambda wynik: wynik["punkty"], reverse=True)
    for miejsce, wynik in enumerate(najlepsi[:ile], start=1):
        print(f"{miejsce:2d}. {wynik['imie']:<15} {wynik['punkty']} pkt")


def pokaz_zasady():
    """Wypisuje zasady gry. Ta funkcja jest gotowa."""
    print()
    print("ZASADY")
    print(f"- W każdej grze dostajesz {LICZBA_PYTAN} pytań wylosowanych z bazy, bez powtórzeń.")
    print("- Odpowiadasz, wpisując numer odpowiedzi.")
    print("- Za każdą dobrą odpowiedź dostajesz 1 punkt.")
    print("- Wyniki trafiają do rankingu zapisanego w pliku dane/wyniki.csv.")


# ---------------------------------------------------------------------------------------------
# Główna pętla programu

def main():
    """Menu, wybór, akcja — i tak w kółko, aż gracz wybierze 0."""
    try:
        pytania = wczytaj_pytania(PLIK_PYTAN)
    except BladQuizu as blad:
        print(f"Quiz nie wystartuje: {blad}")
        sys.exit(1)
    ranking = wczytaj_ranking(PLIK_WYNIKOW)
    while True:
        pokaz_menu()
        wybor = wczytaj_wybor(["1", "2", "3", "0"])
        match wybor:
            case "1":
                imie = input("Twoje imię: ").strip()
                if imie == "":
                    imie = "Anonim"
                punkty = rozegraj(pytania)
                maks = min(LICZBA_PYTAN, len(pytania))
                print()
                print(f"{imie}: {punkty}/{maks} pkt")
                zapisz_wynik(PLIK_WYNIKOW, imie, punkty, maks)
                ranking = wczytaj_ranking(PLIK_WYNIKOW)
            case "2":
                pokaz_ranking(ranking)
            case "3":
                pokaz_zasady()
            case "0":
                print("Do zobaczenia!")
                break
