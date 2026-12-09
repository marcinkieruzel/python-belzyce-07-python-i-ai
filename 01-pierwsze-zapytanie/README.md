![Logotypy: Fundusze Europejskie dla Lubelskiego, Rzeczpospolita Polska, Dofinansowane przez Unię Europejską, Lubelskie](../materialy/logotypy-fe.png)

Projekt „Czas zawodowców” współfinansowany przez Unię Europejską w ramach Europejskiego Funduszu Społecznego Plus

# 01. Pierwsze zapytanie

API to kelner: ty (program) składasz zamówienie, kelner niesie je do kuchni (model), a potem przynosi odpowiedź. Nie wchodzisz do kuchni i nie wiesz, jak model działa — znasz tylko menu (dokumentację) i płacisz za zamówienie (klucz).

Napiszesz program, który wysyła do modelu jedno pytanie i wypisuje odpowiedź. Zanim to zrobisz, ustawisz klucz tak, żeby nie mógł wyciec.

**Czas:** ok. 35 minut · **Dzień 1** (3.12) · wymaga włączonego środowiska (`source .venv/bin/activate`, patrz README repozytorium)

## Krok 1. Klucz do pliku .env

Prowadzący pokazuje na projektorze, jak wygląda konto i skąd bierze się klucz, a ty dostajesz własny klucz od niego (nie zakładasz konta). Katalog główny repozytorium ma plik `.env.example`, czyli wzór. Skopiuj go i wpisz klucz:

```bash
cd ~/python-belzyce-07-python-i-ai
cp .env.example .env
nano .env                 # w linii OPENAI_API_KEY= wpisz klucz od prowadzącego, zapisz: Ctrl+O, Enter, Ctrl+X
```

Bez klucza (albo gdy nie ma internetu) pracuj na atrapie: patrz sekcja „Atrapa API” w README repozytorium. W `.env` zostają wtedy linie `OPENAI_BASE_URL=...` i `OPENAI_API_KEY=atrapa`.

## Krok 2. Sprawdź, że git nie zobaczy klucza

`.gitignore` w tym repozytorium zawiera linię `.env`. Sprawdź, że to działa:

```bash
git check-ignore -v .env      # ma wypisać linię z .gitignore, która wyklucza .env
git status                    # na liście nie ma być pliku .env
```

<!-- wynik:01-check-ignore -->
```text
$ git check-ignore -v .env
.gitignore:14:.env	.env
```
<!-- /wynik -->

Numer linii w `.gitignore` może być inny. Gdyby `git check-ignore` nic nie wypisał, dopisz `.env` do `.gitignore` — i dopiero wtedy zapisuj klucz.

## Krok 3. Program pierwsze.py

W tym folderze utwórz `pierwsze.py` (około 10 linii):

```python
import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()                      # wczytuje klucz z pliku .env do zmiennych środowiska
MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna")

klient = OpenAI()                  # sam bierze OPENAI_API_KEY (i OPENAI_BASE_URL, jeśli jest)
odpowiedz = klient.responses.create(model=MODEL, input="Wyjaśnij w dwóch zdaniach, czym jest API.")
print(odpowiedz.output_text)
```

Co tu się dzieje:

- `load_dotenv()` czyta plik `.env` i wpisuje jego linie do zmiennych środowiska. Klucza nie ma więc w kodzie.
- `OpenAI()` bez argumentów szuka zmiennej `OPENAI_API_KEY`. Adres serwera bierze ze zmiennej `OPENAI_BASE_URL` (to dzięki niej atrapa działa bez zmian w kodzie).
- `MODEL` to nazwa modelu w jednym miejscu. Prowadzący może podać inny model w `.env` (`OPENAI_MODEL=...`), bez zmieniania kodu.
- `klient.responses.create(...)` wysyła zapytanie (`input`) i czeka na odpowiedź. Zwraca obiekt, w którym jest dużo więcej niż tekst (identyfikator, zużycie tokenów, status).
- `odpowiedz.output_text` to sam tekst odpowiedzi. Wypisujesz tekst, a nie cały obiekt.

## Krok 4. Uruchom

```bash
python3 pierwsze.py
```

Na prawdziwym modelu dostaniesz dwa zdania o API (za każdym razem trochę inne). Na atrapie wynik wygląda tak (atrapa nie zna odpowiedzi, powtarza pytanie i parametry):

<!-- wynik:01-atrapa -->
```text
$ python3 pierwsze.py
[atrapa] Pytanie: Wyjaśnij w dwóch zdaniach, czym jest API. Parametry: temperature=1, max_output_tokens=brak. Ciekawostka: ten temat bywa tłumaczony na wiele różnych sposobów. Warto dodać, że istnieje kilka sposobów, żeby na to spojrzeć. Na koniec jeszcze jedna uwaga, której nikt nie prosił.
```
<!-- /wynik -->

Gdy wypiszesz `print(odpowiedz)` (bez `.output_text`), zobaczysz cały obiekt z mnóstwem pól. Spróbuj, a potem wróć do wersji z tekstem.

Jeśli program zgłasza błąd:

- `ModuleNotFoundError: No module named 'openai'` — nie masz włączonego środowiska: `source .venv/bin/activate`.
- `OpenAIError: The api_key client option must be set` — program nie widzi klucza: czy w `.env` jest linia `OPENAI_API_KEY=...` i czy wywołałeś `load_dotenv()` przed `OpenAI()`?
- `AuthenticationError ... 401` — klucz jest zły albo wygasł: poproś prowadzącego.
- `APIConnectionError` — brak połączenia z serwerem (internet albo atrapa nie działa).

## Krok 5. Strażnik

```bash
python3 sprawdz.py
```

Strażnik sprawdza: czy `.env` istnieje, jest w `.gitignore` i nie jest śledzony przez Git, czy w plikach `.py` nie ma klucza (ciąg zaczynający się od `sk-`), czy program czyta klucz ze środowiska i czy wypisuje sam tekst odpowiedzi. Uruchamia przy tym twój program na atrapie, więc nic nie kosztuje.

## Dla chętnych

- Zmień pytanie na takie z dziedziny, która cię interesuje, i porównaj odpowiedzi modelu przy kilku uruchomieniach.
- Wypisz zużycie: `print(odpowiedz.usage.total_tokens)`. Zapytanie kosztuje tyle, ile tokenów (kawałków słów) wyśle i dostanie z powrotem.
- Pozwól wpisać pytanie z klawiatury: `input("Pytanie: ")` zamiast stałego tekstu.
