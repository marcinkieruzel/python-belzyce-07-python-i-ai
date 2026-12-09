![Logotypy: Fundusze Europejskie dla Lubelskiego, Rzeczpospolita Polska, Dofinansowane przez Unię Europejską, Lubelskie](../materialy/logotypy-fe.png)

Projekt „Czas zawodowców” współfinansowany przez Unię Europejską w ramach Europejskiego Funduszu Społecznego Plus

# 03. Wyjaśnienia w quizie — projekt końcowy, element opcjonalny

Gdy gracz odpowie źle, quiz pokazuje poprawną odpowiedź — ale nie mówi, **dlaczego** jest poprawna. Dołożysz haczyk: po złej odpowiedzi quiz zapyta „Wyjaśnić? (t/n)” i, jeśli gracz zechce, poprosi model AI o krótkie wyjaśnienie. Najtrudniejsze jest tu to, żeby quiz dalej działał **bez** klucza, bez pakietu `openai` i bez internetu — tak jak do tej pory — a awaria API nie psuła gry.

**Czas:** ok. 45 minut · **Dzień 2** (7.12) · element projektu końcowego (opcjonalny): wyjaśnienie odpowiedzi z API

## Cel

Po zmianach w quizie:

```text
projekt/
├── quiz/
│   ├── ai.py          NOWY: dostepne() i wyjasnij(pytanie, wybor)
│   ├── bledy.py       + class BladAI(BladQuizu)
│   ├── main.py        + pokaz_wyjasnienie(), wywołane w rozegraj() po złej odpowiedzi
│   └── (reszta bez zmian)
├── testy/
│   └── test_ai.py     NOWY (dla chętnych): testy z podmienionym klientem
├── requirements.txt   NOWY: openai, python-dotenv
├── .env.example       NOWY: wzór pliku z kluczem
└── .gitignore         NOWY: .env, .venv/, __pycache__/
```

Przykład gry z włączonym AI (na atrapie wyjaśnienie jest „sztuczne”, na prawdziwym modelu to zwykły, krótki tekst):

```text
Pytanie 2/5
[linux] Które polecenie wypisuje katalog, w którym jesteś?
  1) ls
  2) pwd
  3) cd
  4) cat
Twoja odpowiedź: 1
Źle. Poprawna odpowiedź: pwd
Wyjaśnić? (t/n) t
pwd (print working directory) wypisuje ścieżkę bieżącego katalogu. Polecenie ls pokazuje tylko zawartość katalogu, a nie to, gdzie jesteś.
(wyjaśnienie wygenerowane przez AI)
```

## Krok 0. Kopia startowa

`start/` to wzorcowy quiz po module 5 (klasy `Pytanie` i `Quiz`). Pracujesz w kopii:

```bash
cd ~/python-belzyce-07-python-i-ai/03-wyjasnienia-w-quizie
cp -r start projekt
cd projekt
python3 -m quiz
python3 -m unittest
```

(Jeśli twój zespół ma już własny quiz po module 5, pracuj w jego kopii i uruchom strażnika z `--katalog`, patrz krok 6.)

## Krok 1. Własny wyjątek BladAI

W `quiz/bledy.py` dopisz klasę `BladAI`, która dziedziczy po `BladQuizu`. Nowy wyjątek oznacza: „nie udało się pobrać wyjaśnienia od AI”. Dzięki temu `main.py` łapie błędy AI osobno od błędów pytań.

## Krok 2. Moduł quiz/ai.py

Napisz dwie funkcje:

- `dostepne() -> bool` — `True`, gdy są oba warunki: w środowisku jest klucz `OPENAI_API_KEY` i da się zaimportować pakiet `openai`. Nie wolno jej wywołać wyjątku, gdy któregoś brakuje — zwraca `False`.
- `wyjasnij(pytanie, wybor) -> str` — zwraca krótkie wyjaśnienie, dlaczego poprawna odpowiedź jest poprawna. `pytanie` to obiekt `Pytanie`, `wybor` to numer odpowiedzi gracza (od 0).

Wymagania:

1. **`openai` importujesz wewnątrz funkcji**, nie na górze pliku. Inaczej quiz nie wystartuje u kogoś, kto pakietu nie ma (`ModuleNotFoundError` już przy `import quiz.ai`). Zrób to w `try` / `except ImportError`.
2. Klucz weź z zmiennej środowiskowej. Plik `.env` wczytaj przez `load_dotenv()` — też wewnątrz funkcji i też w `try` / `except ImportError`, bo `python-dotenv` może nie być zainstalowany (wtedy działa sama zmienna środowiskowa).
3. Nazwę modelu trzymaj w stałej `MODEL` na górze pliku (jak w ćwiczeniach 01 i 02: `os.getenv("OPENAI_MODEL", MODEL)`).
4. W zapytaniu wyślij: treść pytania, listę odpowiedzi, **tekst poprawnej odpowiedzi** (osobno) i tekst odpowiedzi gracza. Instrukcja roli: korepetytor, po polsku, 2–3 zdania. Ustaw `max_output_tokens` (np. 200), żeby wyjaśnienie nie rozrosło się do eseju.
5. **Każdy błąd API** (brak klucza, sieć, limit, błąd serwera, pusta odpowiedź) zamień na `BladAI` z krótkim komunikatem po polsku: `raise BladAI("...") from blad`. Wszystkie wyjątki pakietu `openai` dziedziczą po `openai.OpenAIError`.

## Krok 3. Haczyk w main.rozegraj

W `quiz/main.py` dopisz funkcję `pokaz_wyjasnienie(pytanie, wybor)`:

1. jeśli `ai.dostepne()` jest `False` — nic nie robi (quiz działa jak dawniej, gracz nawet nie wie, że AI istnieje),
2. pyta `Wyjaśnić? (t/n) ` (użyj gotowej `wczytaj_wybor(["t", "n"], ...)`),
3. przy `t` wywołuje `ai.wyjasnij(...)` i wypisuje wynik, a pod nim linię `(wyjaśnienie wygenerowane przez AI)`,
4. łapie `BladAI` i wypisuje krótki komunikat (np. „Nie udało się pobrać wyjaśnienia: ...”). **Błąd API nie może przerwać quizu.**

Wywołaj ją w `rozegraj()` zaraz po komunikacie „Źle. Poprawna odpowiedź: …” (tylko po złej odpowiedzi).

## Krok 4. Pliki pomocnicze

W katalogu `projekt/` utwórz:

- `requirements.txt` z dwiema liniami: `openai` i `python-dotenv`,
- `.env.example` — skopiuj z katalogu głównego repozytorium (`cp ../../.env.example .`),
- `.gitignore` z liniami `.env`, `.venv/` i `__pycache__/` (bez `dane/wyniki.csv`: raport z modułu 6 czyta ten plik z repozytorium zespołu).

Klucz do `.env` w katalogu `projekt/` albo w katalogu głównym repozytorium (`load_dotenv()` szuka pliku w górę po drzewie katalogów).

## Krok 5. Testy (dla chętnych)

Test jednostkowy nie powinien wołać prawdziwego API (kosztuje, wymaga internetu i daje inny wynik za każdym razem). W `testy/test_ai.py` podmień klienta: `unittest.mock.patch.dict(sys.modules, {"openai": falszywy_modul})` albo `mock.patch` na funkcji `ai.wyjasnij`. Sprawdź:

- `dostepne()` jest `False` bez klucza,
- `wyjasnij()` wysyła do modelu treść pytania i poprawną odpowiedź,
- błąd klienta kończy się `BladAI`,
- po złej odpowiedzi i `t` w grze pojawia się wyjaśnienie z dopiskiem, po `n` nie.

Wskazówka: `mock.patch("builtins.input", side_effect=["1", "t"])` podaje odpowiedzi gracza.

## Krok 6. Strażnik

```bash
cd ~/python-belzyce-07-python-i-ai/03-wyjasnienia-w-quizie
python3 sprawdz.py                    # sprawdza folder projekt/
python3 sprawdz.py --katalog ~/moj-quiz   # albo quiz w innym katalogu
```

Strażnik pracuje na kopii quizu i podmienia w niej pytania na własne. Sprawdza po kolei: czy jest `BladAI(BladQuizu)` i funkcje w `ai.py`, czy quiz działa **bez pakietu `openai` i bez klucza**, czy na atrapie API po złej odpowiedzi pojawia się „Wyjaśnić? (t/n)”, wyjaśnienie z podpisem AI i czy do modelu idzie tylko tyle zapytań, ile razy gracz wpisał `t`, czy brak sieci nie wywala gry i czy wszystkie testy (`python3 -m unittest`) przechodzą.

## W repozytorium zespołu

Ten element jest opcjonalny — zespół, który wybierze go do projektu końcowego, robi tak:

1. Przenieś `quiz/ai.py` i zmiany w `bledy.py` oraz `main.py` do wspólnego repozytorium zespołu (pull request albo wspólny commit; konflikty w `main.py` rozwiążcie razem).
2. **Do wspólnego repozytorium nie trafia klucz**: `.env` jest w `.gitignore` zespołu, a w repozytorium jest tylko `.env.example`. Każdy członek zespołu ma własny plik `.env` na swoim komputerze.
3. Dopiszcie `openai` i `python-dotenv` do `requirements.txt` zespołu, a w README zespołu jedno zdanie: „AI jest opcjonalne: bez klucza quiz działa normalnie”.
4. Przed hackathonem (14.12) ustalcie, czyj klucz (albo klucz prowadzącego) będzie używany na pokazie i w jakim limicie.

## Dla chętnych

- Dodaj `podpowiedz(pytanie)`: AI daje wskazówkę **przed** odpowiedzią, bez zdradzania wyniku (jak ją sprawdzić, żeby nie zdradziła?).
- Zapamiętuj wyjaśnienia w słowniku w pamięci, żeby to samo pytanie nie kosztowało dwa razy.
