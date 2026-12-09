![Logotypy: Fundusze Europejskie dla Lubelskiego, Rzeczpospolita Polska, Dofinansowane przez Unię Europejską, Lubelskie](materialy/logotypy-fe.png)

Projekt „Czas zawodowców” współfinansowany przez Unię Europejską w ramach Europejskiego Funduszu Społecznego Plus

# Moduł 7 — Python i sztuczna inteligencja w praktyce

**Kurs „Python Developer”** · Bełżyce · zajęcia 3 i 7 grudnia 2026

Ćwiczenia do siódmego modułu kursu. Napiszesz pierwszy program, który rozmawia z modelem językowym przez API, zbudujesz z niego asystenta z pamięcią, rolą i parametrami, a na końcu dołożysz do quizu wyjaśnienia odpowiedzi od AI. Klucz do API dostajesz od prowadzącego — nie zakładasz żadnych kont.

## Jak pobrać ćwiczenia

W terminalu, w katalogu domowym:

```bash
cd ~
git clone https://github.com/marcinkieruzel/python-belzyce-07-python-i-ai.git
cd python-belzyce-07-python-i-ai
```

Jeśli nie masz Gita, pobierz repozytorium jako ZIP: zielony przycisk **Code** → **Download ZIP**, i rozpakuj je w katalogu domowym.

## Środowisko (raz, na początku)

Ćwiczenia potrzebują pakietów `openai` i `python-dotenv`, więc pracujesz w środowisku wirtualnym (jak w module 1):

```bash
cd ~/python-belzyce-07-python-i-ai
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Po otwarciu nowego terminala wystarczy `source .venv/bin/activate` (w katalogu repozytorium). Strażnicy (`sprawdz.py`) uruchamiaj w tym samym terminalu, w którym środowisko jest włączone.

## Ćwiczenia

| Nr | Ćwiczenie | Co ćwiczysz | Czas | Dzień |
| --- | --- | --- | --- | --- |
| 01 | [Pierwsze zapytanie](01-pierwsze-zapytanie/) — klucz API i 10 linii kodu | plik `.env`, `.gitignore`, `load_dotenv`, `klient.responses.create`, `output_text` | ok. 35 min | 1 (3.12) |
| 02 | [Asystent](02-asystent/) — rozmowa z modelem krok po kroku | pętla, historia rozmowy, rola, `temperature` i `max_output_tokens`, obsługa błędów, zapis do pliku, etyka | ok. 90 min | 2 (7.12) |
| 03 | [Wyjaśnienia w quizie](03-wyjasnienia-w-quizie/) — projekt końcowy, element opcjonalny | importy wewnątrz funkcji, własny wyjątek `BladAI`, testy z podmienionym klientem | ok. 45 min | 2 (7.12) |

Ćwiczenia robisz po kolei. Każde ma strażnika — skrypt `sprawdz.py`. Uruchamiasz go w folderze ćwiczenia (`python3 sprawdz.py`), a on uruchamia twój program **na atrapie API** (nic nie kosztuje), sprawdza wyniki i mówi po ludzku, czego jeszcze brakuje.

## Klucz API: zasady

Klucz to hasło do konta, z którego ktoś płaci za zapytania. Kto go zna, może wydawać cudze pieniądze.

- Klucz wpisujesz **tylko** do pliku `.env`, który jest w `.gitignore`. Nigdy do pliku `.py`, README, czatu ani na zrzut ekranu.
- Przed każdym `git add` i `git commit` sprawdź `git status`: pliku `.env` na liście nie ma być.
- Klucz, który trafił do repozytorium (nawet na chwilę), jest spalony: powiedz prowadzącemu, klucz zostanie unieważniony.
- Prowadzący dał ci klucz z limitem wydatków na czas kursu. Po kursie przestaje działać.

## Atrapa API — praca bez klucza i bez internetu

W `materialy/atrapa_api.py` jest lokalny serwer, który udaje API OpenAI: przyjmuje te same żądania i odpowiada w tym samym kształcie, ale zamiast modelu składa odpowiedź z twoich danych (pytanie, rola, historia, parametry). Dzięki temu widać, **co** wysłał twój program. Strażnicy używają jej samej.

```bash
python3 materialy/atrapa_api.py &        # działa w tle na http://127.0.0.1:8765/v1
```

Żeby twoje programy rozmawiały z atrapą zamiast z prawdziwym API, w pliku `.env` wpisz:

```text
OPENAI_BASE_URL=http://127.0.0.1:8765/v1
OPENAI_API_KEY=atrapa
```

Żeby wrócić do prawdziwego modelu, usuń te dwie linie (albo zamień je na klucz od prowadzącego i usuń `OPENAI_BASE_URL`). Zatrzymanie atrapy: `pkill -f atrapa_api.py`.

## Co jest w repozytorium

- `01-pierwsze-zapytanie/`, `02-asystent/`, `03-wyjasnienia-w-quizie/` — ćwiczenia; każde ma własne `README.md` i strażnika `sprawdz.py`.
- `materialy/` — logotypy projektu, `atrapa_api.py` oraz `straznik.py` i `straznik_ai.py` (wspólny kod strażników; nie musisz go czytać).
- `.env.example` — wzór pliku z kluczem; `.gitignore` — lista plików, których Git nie śledzi (m.in. `.env`).
- `requirements.txt` — pakiety: `openai`, `python-dotenv`.

Ćwiczenia nie mają wersji do Google Colab: program potrzebuje klucza, a klucza nie wolno wpisywać do udostępnianego notatnika.
