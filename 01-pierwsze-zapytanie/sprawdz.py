"""Strażnik ćwiczenia 01. Uruchom w tym folderze:  python3 sprawdz.py

Sprawdza, czy klucz jest bezpieczny (.env, .gitignore, brak klucza w kodzie), a potem uruchamia twój
pierwsze.py na atrapie API i patrzy, co wysłał i co wypisał. Pliku pierwsze.py nie zmienia.
"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ZRODLA = Path(__file__).resolve().parent
sys.path.insert(0, str(ZRODLA.parent / "materialy"))
import straznik as sg  # noqa: E402
import straznik_ai as ai  # noqa: E402

PROGRAM = ZRODLA / "pierwsze.py"
KORZEN = ZRODLA.parent


def main():
    r = sg.Raport("Ćwiczenie 01: pierwsze zapytanie do API")
    ai.sprawdz_bezpieczenstwo(r, KORZEN)
    if not PROGRAM.is_file():
        r.popraw("Nie ma pliku pierwsze.py w folderze 01-pierwsze-zapytanie.", ["utwórz go według kroku 3 w README"])
        return r.koniec("")
    blad = sg.blad_skladni(PROGRAM, ZRODLA)
    if blad:
        r.popraw("pierwsze.py ma błąd składni.", [blad])
        return r.koniec("")
    for nr in ai.klucz_w_wywolaniu(PROGRAM):
        r.popraw("Klucz wpisany w kodzie: api_key= dostaje napis.",
                 [f"pierwsze.py, linia {nr}: usuń api_key=; klient sam czyta OPENAI_API_KEY ze środowiska"])
    if not ai.ma_openai():
        r.popraw("Ten Python nie ma pakietu openai.",
                 ["włącz środowisko: source .venv/bin/activate, potem pip install -r requirements.txt"])
        return r.koniec("")

    roboczy = ai.kopia_robocza(ZRODLA)
    przebieg = ai.uruchom_na_atrapie([sys.executable, "pierwsze.py"], roboczy)
    w = przebieg.wynik
    opis = sg.opisz_przebieg(w, ZRODLA, 15)
    if opis:
        r.popraw("Program się nie udał.", [opis])
        return r.koniec("")
    if not przebieg.zadania:
        r.popraw("Program nic nie wysłał do API.", ["wywołaj klient.responses.create(...), krok 3 w README"])
        return r.koniec("")
    r.ok("Program wysłał zapytanie do API i skończył bez błędu.")
    pierwsze = przebieg.zadania[0]
    if pierwsze["klucz"] != ai.KLUCZ_STRAZNIKA:
        r.popraw("Program użył innego klucza niż ten, który ma w środowisku.",
                 ["klucz ma pochodzić ze zmiennej OPENAI_API_KEY: OpenAI() bez argumentu api_key, "
                  "a plik .env wczytaj przez load_dotenv()"])
    else:
        r.ok("Klucz pochodzi ze środowiska (zmienna OPENAI_API_KEY), nie z kodu.")
    oczekiwana = przebieg.oczekiwana_odpowiedz(0)
    braki = []
    if oczekiwana not in w.out:
        braki.append("nie widzę w wyniku tekstu odpowiedzi. Odpowiedź to odpowiedz.output_text.")
    if any(z in w.out for z in ("Response(", "ResponseOutputMessage", "resp_atrapa", "output_text=")):
        braki.append("wypisujesz cały obiekt odpowiedzi; wypisz tylko tekst: print(odpowiedz.output_text).")
    r.etap("Program wypisuje sam tekst odpowiedzi.", braki)
    if ai.stala_str(PROGRAM, "MODEL") is None and "MODEL" not in PROGRAM.read_text(encoding="utf-8"):
        r.uwaga("Nazwę modelu warto trzymać w stałej MODEL na górze pliku - prowadzący może ją zmienić w jednym miejscu.")
    return r.koniec("Wszystko gra: klucz jest bezpieczny, a pierwsze zapytanie działa. Przejdź do ćwiczenia 02.")


if __name__ == "__main__":
    sys.exit(main())
