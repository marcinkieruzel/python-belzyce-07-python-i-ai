"""Strażnik ćwiczenia 02. Uruchom w tym folderze:  python3 sprawdz.py

Uruchamia twój asystent.py na atrapie API kilka razy (rozmowa, parametry, brak klucza, zły klucz, brak sieci,
limit zapytań) i sprawdza, co program wysłał i co wypisał. Pliku asystent.py nie zmienia. Zajmuje ok. 20 s.
"""
import datetime
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ZRODLA = Path(__file__).resolve().parent
sys.path.insert(0, str(ZRODLA.parent / "materialy"))
import straznik as sg  # noqa: E402
import straznik_ai as ai  # noqa: E402

PROGRAM = "asystent.py"
KORZEN = ZRODLA.parent
PYTANIE_1 = "Jak wyświetlić pliki w katalogu?"
PYTANIE_2 = "A jak zobaczyć też ukryte?"


def instrukcja(dane):
    """Instrukcja roli z żądania: pole instructions albo wiadomość system/developer."""
    instr, _ = ai.wiadomosci_z_zadania(dane)
    return instr.strip()


def limit_z_zadania(dane):
    return dane.get("max_output_tokens") or dane.get("max_completion_tokens") or dane.get("max_tokens")


def komunikat_ok(tekst):
    """Komunikat o błędzie bez tracebacku."""
    return "Traceback" not in tekst


def main():
    r = sg.Raport("Ćwiczenie 02: asystent tekstowy")
    plik = ZRODLA / PROGRAM
    ai.sprawdz_bezpieczenstwo(r, KORZEN)
    if not plik.is_file():
        r.popraw(f"Nie ma pliku {PROGRAM} w folderze 02-asystent.", ["utwórz go według README, krok 1"])
        return r.koniec("")
    blad = sg.blad_skladni(plik, ZRODLA)
    if blad:
        r.popraw("asystent.py ma błąd składni.", [blad])
        return r.koniec("")
    for nr in ai.klucz_w_wywolaniu(plik):
        r.popraw("Klucz wpisany w kodzie.", [f"asystent.py, linia {nr}: usuń api_key="])
    if not ai.ma_openai():
        r.popraw("Ten Python nie ma pakietu openai.",
                 ["włącz środowisko: source .venv/bin/activate, potem pip install -r requirements.txt"])
        return r.koniec("")
    polecenie = [sys.executable, PROGRAM]
    roboczy = ai.kopia_robocza(ZRODLA, pomijane=("rozmowy",))

    # --- 1. rozmowa -------------------------------------------------------------------------------
    p = ai.uruchom_na_atrapie(polecenie, roboczy, [PYTANIE_1, PYTANIE_2, "koniec"])
    opis = sg.opisz_przebieg(p.wynik, ZRODLA, 40)
    if opis:
        r.popraw("Rozmowa z asystentem się nie udała.", [opis])
        return r.koniec("")
    zad = p.zadania
    r.etap("Pętla działa i kończy się po słowie „koniec”.",
           [] if len(zad) == 2 else [f"na dwa pytania i „koniec” powinny pójść 2 zapytania do API, poszło {len(zad)} "
                                     "(„koniec” nie może iść do modelu)"])
    if len(zad) != 2:
        return r.koniec("")
    odp1 = p.oczekiwana_odpowiedz(0)
    r.etap("Odpowiedzi modelu są wypisywane (tekst, nie cały obiekt).",
           [] if odp1 in p.wynik.out and "ResponseOutputMessage" not in p.wynik.out
           else ["w wyniku nie ma tekstu odpowiedzi albo wypisujesz cały obiekt (odpowiedz.output_text)"])
    drugie = p.tresci(1)
    r.etap("Model pamięta rozmowę (do drugiego zapytania idzie historia).",
           [] if PYTANIE_1 in drugie and odp1 in drugie
           else ["drugie zapytanie powinno zawierać pierwsze pytanie i pierwszą odpowiedź asystenta: "
                 "trzymaj listę wiadomości {\"role\": ..., \"content\": ...} i dopisuj do niej po każdej wymianie"])
    rola = instrukcja(zad[0]["dane"])
    r.etap("Asystent ma instrukcję roli (dziedzina).",
           [] if len(rola) >= 20 and all(instrukcja(z["dane"]) == rola for z in zad)
           else ["przekaż w każdym zapytaniu instrukcję roli (instructions=...) - minimum jedno pełne zdanie"])

    # --- 2. parametry -----------------------------------------------------------------------------
    braki = []
    if zad[0]["dane"].get("temperature") is None:
        braki.append("zapytanie nie ma parametru temperature (stała TEMPERATURE)")
    if not limit_z_zadania(zad[0]["dane"]):
        braki.append("zapytanie nie ma limitu tokenów (max_output_tokens, stała MAX_TOKENS)")
    r.etap("Temperatura i limit tokenów idą do API (wartości domyślne ze stałych).", braki)
    p2 = ai.uruchom_na_atrapie(polecenie + ["--temperature", "0.2", "--max-tokens", "25"], roboczy,
                               [PYTANIE_1, "koniec"])
    braki = []
    if p2.wynik.kod != 0 or not p2.zadania:
        braki.append("program nie przyjął --temperature i --max-tokens (argparse); "
                     + (sg.opisz_przebieg(p2.wynik, ZRODLA, 40) or f"kod wyjścia {p2.wynik.kod}"))
    else:
        d = p2.zadania[0]["dane"]
        if d.get("temperature") != 0.2:
            braki.append(f"--temperature 0.2 nie dotarło do API (poszło: {d.get('temperature')})")
        if limit_z_zadania(d) != 25:
            braki.append(f"--max-tokens 25 nie dotarło do API (poszło: {limit_z_zadania(d)})")
        if "ucięt" not in p2.wynik.out.lower():
            braki.append("odpowiedź ucięta limitem ma status \"incomplete\" - wypisz wtedy "
                         "„(odpowiedź ucięta przez limit tokenów)”")
    r.etap("Parametry z linii poleceń (--temperature, --max-tokens) działają, a ucięcie jest zauważone.", braki)

    # --- 3. dopisek i zapis -----------------------------------------------------------------------
    model = zad[0]["dane"].get("model", "")
    dzis = datetime.date.today().isoformat()
    braki = []
    if not re.search(r"Odpowiedź wygenerowana przez AI", p.wynik.out):
        braki.append("pod odpowiedzią ma stać „Odpowiedź wygenerowana przez AI (model, data)”")
    else:
        if model and model not in p.wynik.out.split("Odpowiedź wygenerowana przez AI", 1)[1][:120]:
            braki.append(f"w dopisku brakuje nazwy modelu ({model})")
        if dzis not in p.wynik.out:
            braki.append(f"w dopisku brakuje dzisiejszej daty ({dzis}, format RRRR-MM-DD)")
    r.etap("Pod każdą odpowiedzią jest dopisek „wygenerowana przez AI (model, data)”.", braki)
    zapisane = [f for f in roboczy.rglob("*.txt")]
    tresc = "\n".join(f.read_text(encoding="utf-8", errors="replace") for f in zapisane)
    braki = []
    if not zapisane:
        braki.append("nie znalazłem pliku z rozmową - zapisz ją do pliku .txt (np. w folderze rozmowy/)")
    else:
        if PYTANIE_1 not in tresc or odp1 not in tresc:
            braki.append("plik rozmowy powinien zawierać pytania i odpowiedzi asystenta")
        if "wygenerowana przez AI" not in tresc:
            braki.append("w pliku rozmowy też ma być dopisek o AI - plik można później wkleić gdzie indziej")
    r.etap("Rozmowa zapisuje się do pliku.", braki)

    # --- 4. błędy ---------------------------------------------------------------------------------
    def spokojnie(opis, przebieg, szukane, dalej=None):
        braki = []
        tekst = przebieg.tekst
        if not komunikat_ok(tekst):
            braki.append("zamiast komunikatu jest traceback: " + sg.opisz_blad(przebieg.wynik.err, ZRODLA).replace("\n", " | "))
        elif not re.search(szukane, tekst, re.I):
            braki.append("nie widzę czytelnego komunikatu po polsku (powinien zawierać: " + szukane.replace("|", " / ") + ")")
        if dalej and not braki and dalej not in tekst:
            braki.append("po błędzie program powinien działać dalej i odpowiedzieć na następne pytanie")
        r.etap(opis, braki)

    spokojnie("Brak klucza: czytelny komunikat zamiast tracebacku.",
              ai.uruchom_na_atrapie(polecenie, roboczy, [PYTANIE_1, "koniec"], klucz=None), r"klucz")
    spokojnie("Zły klucz (401): czytelny komunikat.",
              ai.uruchom_na_atrapie(polecenie, roboczy, [PYTANIE_1, "koniec"], klucz="zly-klucz"), r"klucz")
    spokojnie("Brak połączenia z serwerem: czytelny komunikat.",
              ai.uruchom_na_atrapie(polecenie, roboczy, [PYTANIE_1, "koniec"], adres="http://127.0.0.1:1/v1"),
              r"połącz|sieć|sieci|internet|serwer")
    nastepne = "Czy to działa po błędzie?"
    p429 = ai.uruchom_na_atrapie(polecenie, roboczy, ["!blad429 test", nastepne, "koniec"])
    spokojnie("Limit zapytań (429): komunikat, a rozmowa toczy się dalej.", p429, r"limit|za dużo|429|odczekaj",
              dalej="[atrapa] Pytanie: " + nastepne)
    uwagi = [u for u in sg.uwagi_o_plikach(plik)]
    for u in uwagi:
        r.uwaga(u)
    return r.koniec("Asystent działa: pamięta rozmowę, ma rolę i parametry, zapisuje rozmowy i nie wysypuje się "
                    "przy błędach. Wypełnij tabelkę obserwacji w README i przejdź do etyki.")


if __name__ == "__main__":
    sys.exit(main())
