"""Strażnik ćwiczenia 03. Uruchom w tym folderze:  python3 sprawdz.py  [--katalog projekt]

Sprawdza quiz w folderze projekt/ (kopia start/): czy działa bez pakietu openai i bez klucza, czy z atrapą API
pokazuje wyjaśnienia i czy błąd API nie wywala gry. Twoich plików nie zmienia, pracuje na kopii.
"""
import argparse
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ZRODLA = Path(__file__).resolve().parent
KORZEN = ZRODLA.parent
sys.path.insert(0, str(KORZEN / "materialy"))
import straznik as sg  # noqa: E402
import straznik_ai as ai  # noqa: E402

PYTANIA = [{"pytanie": f"Pytanie testowe numer {i}?", "odpowiedzi": [f"trafna {i}", f"zła {i}a", f"zła {i}b", f"zła {i}c"],
            "poprawna": 0, "kategoria": "test"} for i in range(1, 6)]
BEZ_OPENAI = ("import sys, runpy; sys.modules['openai'] = None; sys.modules['dotenv'] = None; "
              "runpy.run_module('quiz', run_name='__main__')")
Z_ATRAPA = "import runpy; runpy.run_module('quiz', run_name='__main__')"
SPRAWDZENIE = ("from quiz.bledy import BladAI, BladQuizu; from quiz import ai; "
               "print(issubclass(BladAI, BladQuizu), callable(ai.dostepne), callable(ai.wyjasnij))")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--katalog", type=Path, default=ZRODLA / "projekt", help="folder z quizem (domyślnie projekt/)")
    args = parser.parse_args()
    projekt = args.katalog.resolve()
    r = sg.Raport("Ćwiczenie 03: wyjaśnienia w quizie")
    if not (projekt / "quiz").is_dir():
        r.popraw(f"Nie ma folderu {projekt.name}/quiz.", ["zrób kopię startu: cp -r start projekt (README, krok 0)"])
        return r.koniec("")
    ai.sprawdz_bezpieczenstwo(r, KORZEN, projekt)
    if not (projekt / "quiz" / "ai.py").is_file():
        r.popraw("Nie ma pliku quiz/ai.py.", ["utwórz go według README, krok 2"])
        return r.koniec("")
    for plik in sorted((projekt / "quiz").glob("*.py")):
        blad = sg.blad_skladni(plik, projekt)
        if blad:
            r.popraw(f"{plik.name} ma błąd składni.", [blad])
            return r.koniec("")
    if not ai.ma_openai():
        r.popraw("Ten Python nie ma pakietu openai.", ["włącz środowisko: source .venv/bin/activate"])
        return r.koniec("")

    roboczy = ai.kopia_robocza(projekt, pomijane=("wyniki.csv",))
    (roboczy / "dane" / "pytania.json").write_text(json.dumps(PYTANIA, ensure_ascii=False), encoding="utf-8")
    (roboczy / "dane" / "wyniki.csv").unlink(missing_ok=True)

    # --- struktura -----------------------------------------------------------------------------------
    w = sg.uruchom([sys.executable, "-c", SPRAWDZENIE], roboczy)
    braki = []
    if w.out.split() != ["True", "True", "True"]:
        braki.append("quiz/bledy.py ma mieć class BladAI(BladQuizu), a quiz/ai.py funkcje dostepne() i wyjasnij() "
                     + (sg.opisz_blad(w.err, projekt).replace("\n", " | ") if w.traceback else ""))
    r.etap("Jest BladAI(BladQuizu) oraz ai.dostepne() i ai.wyjasnij().", braki)

    # --- quiz bez openai i bez klucza ---------------------------------------------------------------
    p = ai.uruchom_na_atrapie([sys.executable, "-c", BEZ_OPENAI], roboczy,
                              ["1", "Ala", "2", "2", "2", "2", "2", "0"], klucz=None)
    braki = []
    opis = sg.opisz_przebieg(p.wynik, projekt, 40)
    if opis:
        braki.append(opis)
    elif "Do zobaczenia!" not in p.wynik.out:
        braki.append("quiz nie doszedł do końca (menu, opcja 0)")
    if "Wyjaśnić?" in p.wynik.out:
        braki.append("bez klucza i pakietu quiz nie może pytać o wyjaśnienie")
    r.etap("Quiz działa bez pakietu openai i bez klucza (tak jak wcześniej).", braki)

    # --- wyjaśnienia na atrapie ---------------------------------------------------------------------
    p = ai.uruchom_na_atrapie([sys.executable, "-c", Z_ATRAPA], roboczy,
                              ["1", "Ala", "2", "t", "2", "n", "2", "t", "2", "n", "2", "t", "0"])
    braki = []
    opis = sg.opisz_przebieg(p.wynik, projekt, 40)
    if opis:
        braki.append(opis)
    else:
        if p.wynik.out.count("Wyjaśnić? (t/n)") < 5 and p.wynik.out.count("Źle. Poprawna odpowiedź") == 5:
            braki.append("po każdej złej odpowiedzi, gdy ai.dostepne(), ma paść pytanie „Wyjaśnić? (t/n)”")
        if len(p.zadania) != 3:
            braki.append(f"gracz wybrał wyjaśnienie 3 razy (t), a do API poszło {len(p.zadania)} zapytań; "
                         "przy „n” nie wolno pytać modelu")
        else:
            tresc = p.tresci(0)
            if "Pytanie testowe numer" not in tresc or tresc.count("trafna") < 2:
                braki.append("zapytanie do modelu powinno zawierać treść pytania i osobno wskazaną poprawną odpowiedź "
                             "(jej tekst, a nie tylko listę odpowiedzi)")
            if "[atrapa]" not in p.wynik.out:
                braki.append("tekst wyjaśnienia z API nie został wypisany")
        if p.wynik.out.count("(wyjaśnienie wygenerowane przez AI)") != len(p.zadania):
            braki.append("pod każdym wyjaśnieniem ma stać „(wyjaśnienie wygenerowane przez AI)”")
    r.etap("Z kluczem (atrapa) po złej odpowiedzi można poprosić o wyjaśnienie, które jest podpisane jako AI.", braki)

    # --- błąd API ------------------------------------------------------------------------------------
    p = ai.uruchom_na_atrapie([sys.executable, "-c", Z_ATRAPA], roboczy,
                              ["1", "Ala", "2", "t", "2", "t", "2", "n", "2", "n", "2", "n", "0"],
                              adres="http://127.0.0.1:1/v1", limit=60)
    braki = []
    opis = sg.opisz_przebieg(p.wynik, projekt, 60)
    if opis:
        braki.append(opis + "\nBłąd API nie może przerwać quizu: złap BladAI w main.py i wypisz krótki komunikat.")
    elif "Do zobaczenia!" not in p.wynik.out:
        braki.append("po błędzie API quiz nie doszedł do końca")
    r.etap("Błąd API (brak sieci) nie wywala quizu.", braki)

    # --- dotychczasowe testy -------------------------------------------------------------------------
    if (roboczy / "testy").is_dir():
        w = sg.uruchom([sys.executable, "-m", "unittest"], roboczy, limit=120)
        braki = [] if w.kod == 0 else ["testy nie przechodzą:\n" + sg.ostatnie_linie(w.err, 8)]
        r.etap("Testy jednostkowe (python3 -m unittest) przechodzą.", braki)
    return r.koniec("Quiz podpowiada wyjaśnienia od AI, a bez klucza działa jak dawniej. Element modułu 7 gotowy.")


if __name__ == "__main__":
    sys.exit(main())
