![Logotypy: Fundusze Europejskie dla Lubelskiego, Rzeczpospolita Polska, Dofinansowane przez Unię Europejską, Lubelskie](../materialy/logotypy-fe.png)

Projekt „Czas zawodowców” współfinansowany przez Unię Europejską w ramach Europejskiego Funduszu Społecznego Plus

# 02. Asystent

Zbudujesz asystenta tekstowego: program, w którym wpisujesz pytania, a model odpowiada — pamięta rozmowę, ma przydzieloną rolę (dziedzinę), ma ustawiane parametry, nie wysypuje się przy błędach i zapisuje rozmowę do pliku. Robisz go **krok po kroku**: po każdym kroku program działa i możesz go uruchomić.

**Czas:** ok. 90 minut · **Dzień 2** (7.12) · wymaga ćwiczenia 01 (klucz w `.env`) i włączonego środowiska

Wszystko robisz w jednym pliku `asystent.py` w tym folderze. Możesz pracować na prawdziwym modelu albo na atrapie (README repozytorium, sekcja „Atrapa API”). Na atrapie widać dokładnie, co wysłałeś, dlatego łatwiej sprawdzać kroki 2–4.

## Wybierz dziedzinę

Asystent ma być ekspertem od jednej rzeczy. Wybierz (albo wymyśl własną):

- pomocnik z Linuksa dla początkujących (moduł 1),
- korepetytor z matematyki dla pierwszej klasy technikum,
- przewodnik po historii Bełżyc i regionu,
- trener quizowy: zadaje pytania z wybranego tematu,
- pomocnik od Pythona: tłumaczy błędy z `traceback` po ludzku.

## Krok 1. Pętla: pytanie, odpowiedź, „koniec”

Program w pętli pyta o tekst, wysyła go do modelu i wypisuje odpowiedź. Słowo `koniec` kończy pętlę i **nie** idzie do modelu.

```python
import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna")
klient = OpenAI()

while True:
    pytanie = input("Ty: ").strip()
    if pytanie.lower() == "koniec":
        break
    odpowiedz = klient.responses.create(model=MODEL, input=pytanie)
    print("Asystent:", odpowiedz.output_text)
```

**Oczekiwane zachowanie:** po wpisaniu pytania pojawia się odpowiedź i znów pytanie `Ty:`; po `koniec` program się kończy. Zadaj dwa pytania, drugie nawiązujące do pierwszego („A jak zobaczyć też ukryte?”) — model nie wie, o czym mówisz. To naprawia krok 2.

## Krok 2. Historia rozmowy

Model nie ma pamięci. Za każdym razem dostaje tylko to, co mu wyślesz. Żeby „pamiętał”, wysyłasz **całą dotychczasową rozmowę**: listę wiadomości. Każda wiadomość to słownik z rolą (`"user"` — ty, `"assistant"` — model) i treścią. Parametr `input` przyjmuje taką listę zamiast jednego tekstu.

- przed pętlą utwórz pustą listę `historia`,
- po wpisaniu pytania dopisz `{"role": "user", "content": pytanie}`,
- wyślij `input=historia`,
- po odpowiedzi dopisz `{"role": "assistant", "content": odpowiedz.output_text}`.

**Oczekiwane zachowanie:** drugie pytanie („A jak zobaczyć też ukryte?”) dostaje odpowiedź w kontekście pierwszego. Na atrapie widać w odpowiedzi linię `Historia: wcześniejszych pytań 1, ostatnie: ...`.

## Krok 3. Rola asystenta

Instrukcja roli mówi modelowi, kim jest i jak ma odpowiadać. Idzie w osobnym parametrze `instructions` (nie jest częścią rozmowy). Zrób stałą na górze pliku i przekazuj ją w każdym zapytaniu:

```python
ROLA = ("Jesteś pomocnikiem z Linuksa dla uczniów technikum, którzy dopiero zaczynają. "
        "Odpowiadasz po polsku, najwyżej czterema zdaniami, i zawsze podajesz przykład polecenia.")
...
odpowiedz = klient.responses.create(model=MODEL, instructions=ROLA, input=historia)
```

Napisz własną rolę dla swojej dziedziny: kim jest asystent, dla kogo, w jakim języku i jak długo odpowiada, czego **nie** robi (np. „jeśli pytanie nie dotyczy Linuksa, uprzejmie odmów”).

**Oczekiwane zachowanie:** odpowiedzi trzymają się roli (długość, język, format). Zadaj pytanie spoza dziedziny i zobacz, co się dzieje.

## Krok 4. Parametry: temperature i limit tokenów

- `temperature` (0–2) — jak bardzo model ma być „swobodny”. Przy 0 odpowiada zachowawczo i prawie zawsze tak samo, przy 2 bardziej losowo i kreatywnie (a czasem od rzeczy).
- `max_output_tokens` — górny limit długości odpowiedzi. Token to kawałek słowa (po polsku zwykle 2–3 znaki). Za mały limit **ucina odpowiedź w pół zdania**, a status odpowiedzi to wtedy `"incomplete"`. Minimalna wartość to 16.

Zrób z nich stałe `TEMPERATURE = 1.0` i `MAX_TOKENS = 300` oraz argumenty linii poleceń (moduł `argparse`):

```bash
python3 asystent.py --temperature 0 --max-tokens 100
```

Parametry przekaż do `klient.responses.create(..., temperature=..., max_output_tokens=...)`. Gdy `odpowiedz.status == "incomplete"`, wypisz pod odpowiedzią `(odpowiedź ucięta przez limit tokenów)`.

Dokumentacja każe pomijać `temperature` w części modeli rozumujących (np. GPT-6.2 Astra i Sol), a dla domyślnego `gpt-6-luna` nie mówi, czy ją przyjmuje. Jeśli model odrzuci ten parametr błędem 400, program ma sam powtórzyć zapytanie bez tego parametru i napisać o tym jedną linijkę (podpowiedź: `except BadRequestError`).

### Eksperyment: wypełnij tabelkę

Zadaj to samo pytanie („Wyjaśnij, co robi polecenie `ls -l`”) przy każdym zestawie parametrów i zapisz obserwacje. Zadaj je **po dwa razy** — czy odpowiedzi są takie same?

Na prawdziwym API rób to na modelu bez rozumowania, który przyjmuje `temperature`, tak jak na slajdach z eksperymentem: dopisz do `.env` linię `OPENAI_MODEL=gpt-4.1-mini` (prowadzący powie, czy ten model jest dostępny), a po eksperymencie ją usuń.

| Nr | temperature | max-tokens | Obserwacje: długość, styl, czy dwie odpowiedzi są takie same? |
| --- | --- | --- | --- |
| 1 | 0 | 300 | |
| 2 | 1 | 300 | |
| 3 | 2 | 300 | |
| 4 | 1 | 20 | |
| 5 | 1 | 16 | |

Na atrapie obserwacje będą inne niż na prawdziwym modelu: atrapa nie jest losowa, ale im wyższa `temperature`, tym więcej ozdobników dokłada do odpowiedzi, a limit tokenów ucina ją w tym samym miejscu. Spróbuj odpowiedzieć na pytania: który parametr wpływa na **koszt**? Który na **powtarzalność**? Co wybrałbyś dla asystenta, który podaje daty historyczne, a co dla takiego, który wymyśla nazwy gier?

## Krok 5. Błędy bez tracebacku

Prawdziwe API zawodzi: nie ma internetu, klucz jest zły, kończy się limit. Użytkownik asystenta nie ma czytać tracebacku. Opakuj wywołanie modelu w `try` / `except` i wypisz zrozumiały komunikat po polsku, a **pętla ma toczyć się dalej** (pytanie, które nie dostało odpowiedzi, usuń z historii). Obsłuż:

| Sytuacja | Wyjątek z pakietu `openai` | Komunikat |
| --- | --- | --- |
| brak klucza | sprawdź `os.getenv("OPENAI_API_KEY")` przed startem | „Brak klucza API…” i `sys.exit(1)` |
| zły klucz (401) | `AuthenticationError` | „Serwer odrzucił klucz…” (i koniec programu) |
| brak sieci | `APIConnectionError` | „Nie mogę połączyć się z serwerem…” |
| za dużo zapytań (429) | `RateLimitError` | „Za dużo zapytań… odczekaj chwilę” |
| inny błąd serwera | `APIStatusError` (ma `status_code`) | „Serwer zwrócił błąd 500” |

Wszystkie te wyjątki importujesz z `openai`: `from openai import APIConnectionError, APIStatusError, AuthenticationError, RateLimitError`. Kolejność `except` ma znaczenie: `AuthenticationError` i `RateLimitError` są szczególnymi przypadkami `APIStatusError`, więc muszą stać wcześniej.

Jak wywołać błędy w testach? Na atrapie: wpisz pytanie zaczynające się od `!blad429` (albo `!blad500`), zatrzymaj atrapę (brak sieci) albo wpisz w `.env` `OPENAI_API_KEY=zly-klucz`. Pakiet `openai` sam ponawia zapytanie dwa razy przy błędach 429, 500 i braku sieci, więc komunikat pojawi się po chwili.

## Krok 6. Dopisek „wygenerowana przez AI”

Tekst, który napisało AI, ma być tak oznaczony — także po wklejeniu do innego dokumentu. Pod każdą odpowiedzią wypisz (i zapisz do pliku z kroku 7) dopisek z modelem i datą:

```text
[Odpowiedź wygenerowana przez AI (gpt-6-luna, 2026-12-07)]
```

Datę weź z `datetime.now()` i sformatuj `f"{datetime.now():%Y-%m-%d}"`, nazwę modelu ze stałej `MODEL`.

## Krok 7. Zapis rozmowy do pliku

Po każdej wymianie dopisz do pliku w folderze `rozmowy/` (obok `asystent.py`; folder jest w `.gitignore`) pytanie, odpowiedź i dopisek. Nazwa pliku z czasem rozpoczęcia rozmowy: `rozmowa-20261207-101530.txt`.

- zbuduj ścieżkę od pliku programu: `Path(__file__).parent / "rozmowy"` (jak w module 4),
- `mkdir(exist_ok=True)` tworzy folder, gdy go nie ma,
- plik otwieraj w trybie dopisywania: `open(plik, "a", encoding="utf-8")`, dzięki temu przerwana rozmowa też zostaje zapisana.

**Oczekiwane zachowanie** po całej rozmowie (przykład na atrapie, na prawdziwym modelu odpowiedzi są inne):

<!-- wynik:02-rozmowa -->
```text
$ python3 asystent.py
Asystent (gpt-6-luna, temperature=1.0, limit 300 tokenów). Wpisz „koniec”, żeby wyjść.
Ty: Jak wyświetlić pliki?
Asystent: [atrapa] Pytanie: Jak wyświetlić pliki? Parametry: temperature=1, max_output_tokens=300. Rola: Jesteś pomocnikiem z Linuksa dla uczniów technikum, którzy (...) Z drugiej strony, wszystko zależy od kontekstu. Można to też porównać do gotowania według przepisu. Na koniec jeszcze jedna uwaga, której nikt nie prosił.
[Odpowiedź wygenerowana przez AI (gpt-6-luna, 2026-12-09)]
Ty: A jak ukryte?
Asystent: [atrapa] Pytanie: A jak ukryte? Parametry: temperature=1, max_output_tokens=300. Rola: Jesteś pomocnikiem z Linuksa dla uczniów technikum, którzy (...) Historia: wcześniejszych pytań 1, ostatnie: Jak wyświetlić pliki? Ciekawostka: ten temat bywa tłumaczony na wiele różnych sposobów. Mówiąc obrazowo, to trochę jak układanie klocków. Na koniec jeszcze jedna uwaga, której nikt nie prosił.
[Odpowiedź wygenerowana przez AI (gpt-6-luna, 2026-12-09)]
Ty: koniec
Rozmowa zapisana w pliku: /home/uczen/python-belzyce-07-python-i-ai/02-asystent/rozmowy/rozmowa-20261209-003755.txt
```
<!-- /wynik -->

(Data i nazwa pliku będą u ciebie inne.)

## Krok 8. Strażnik

```bash
python3 sprawdz.py
```

Strażnik uruchamia asystenta na atrapie kilkanaście razy (rozmowa, parametry, brak klucza, zły klucz, brak sieci, limit zapytań) i sprawdza każdy punkt z kroków 1–7. Trwa ok. 20 sekund. Twoich plików nie zmienia, a pliki rozmów zapisuje w kopii roboczej.

## Etyka AI: co wolno, a czego nie

Asystent jest wygodny, więc warto ustalić zasady, zanim ktoś pomyśli „to zrobi to za mnie”.

**W szkole**

- Wolno: poprosić o wyjaśnienie, przykład, podpowiedź, sprawdzenie własnego pomysłu, pomoc w znalezieniu błędu w kodzie. Wolno uczyć się, rozmawiając z asystentem.
- Nie wolno: oddawać cudzej pracy (czyli odpowiedzi AI) jako własnej, jeśli nauczyciel tego nie dopuścił. Zasady dla danej pracy ustala nauczyciel; w razie wątpliwości zapytaj **przed** oddaniem pracy.
- Nie wolno: używać AI do wyśmiewania, podszywania się pod kogoś ani do tekstów, które komuś szkodzą.

**Jak cytować AI**

Napisz, że to AI, jakim modelem, kiedy i o co zapytałeś. Na przykład: „Fragment powstał z pomocą modelu gpt-6-luna (OpenAI), 7.12.2026; zapytanie: »Wyjaśnij różnicę między listą a krotką«. Odpowiedź sprawdziłem w dokumentacji Pythona.” Tak samo zrób z kodem: komentarz przy fragmencie, który wygenerowało AI. Dopisek z kroku 6 robi to automatycznie.

**Pamiętaj**

- **Nie wklejaj danych osobowych**: imion i nazwisk innych osób, adresów, numerów telefonów, haseł, zdjęć, ocen kolegów. To, co wyślesz, trafia na cudzy serwer.
- **Model się myli i zmyśla** (także daty, nazwy funkcji i adresy stron, i brzmi przy tym pewnie). Sprawdź w dokumentacji albo uruchom kod, zanim uwierzysz.
- Model nie wie, co jest prawdą; przewiduje, jaki tekst pasuje do pytania. Nie traktuj go jak źródła, tylko jak asystenta, którego pracę kontrolujesz.
- Odpowiedzi mogą powielać uprzedzenia z danych, na których model się uczył.
- Każde zapytanie kosztuje (pieniądze i energię). Nie zadawaj pytań „na próbę” w pętli.

## Dla chętnych

- Dodaj polecenie `/reset`, które czyści historię rozmowy.
- Dodaj `/zapisz nazwa` albo wczytywanie zapisanej rozmowy z pliku, żeby wrócić do niej następnego dnia.
- Wypisz po każdej odpowiedzi zużycie tokenów (`odpowiedz.usage`) i sumę z całej rozmowy.
