"""Atrapa API OpenAI: lokalny serwer, który udaje prawdziwe API, ale nic nie kosztuje i działa bez internetu.

Uruchomienie (w osobnym terminalu albo w tle):

    python3 materialy/atrapa_api.py            # nasłuchuje na http://127.0.0.1:8765/v1
    python3 materialy/atrapa_api.py --port 9000

Żeby biblioteka `openai` rozmawiała z atrapą zamiast z prawdziwym API, dopisz do pliku `.env`:

    OPENAI_BASE_URL=http://127.0.0.1:8765/v1
    OPENAI_API_KEY=atrapa

Atrapa rozumie żądania Responses API (POST /v1/responses) i Chat Completions (POST /v1/chat/completions)
i zwraca odpowiedź w takim samym kształcie jak prawdziwe API. Odpowiedź jest zawsze ta sama dla tych samych
danych (deterministyczna) i powtarza parametry, żeby było widać, jak działają:

- instrukcja roli (`instructions` / wiadomość `system`) pojawia się w odpowiedzi,
- historia rozmowy: atrapa pisze, ile wcześniejszych pytań dostała i które było ostatnie (po słowie „Historia”),
- `temperature` (0-2): im wyższa, tym więcej ozdobników w odpowiedzi (prawdziwy model robi się bardziej losowy),
- `max_output_tokens` (albo `max_tokens`): atrapa liczy token jako słowo i ucina odpowiedź;
  status odpowiedzi to wtedy `incomplete` (Chat Completions: `finish_reason` = `length`).

Błędy do ćwiczeń: pytanie zaczynające się od `!blad401`, `!blad429` albo `!blad500` kończy się takim błędem HTTP.
Zły klucz (`zly-klucz`) dostaje 401, tak jak w prawdziwym API.
Model o nazwie zaczynającej się od `gpt-atrapa-rozumujacy` odrzuca `temperature` (błąd 400), tak jak modele
rozumujące w prawdziwym API.

Tylko biblioteka standardowa. Atrapa nie jest modelem i nie wie nic o świecie.
"""
import argparse
import hashlib
import json
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = 8765
OZDOBNIKI = [
    "Mówiąc obrazowo, to trochę jak układanie klocków.",
    "Warto dodać, że istnieje kilka sposobów, żeby na to spojrzeć.",
    "Z drugiej strony, wszystko zależy od kontekstu.",
    "Ciekawostka: ten temat bywa tłumaczony na wiele różnych sposobów.",
    "Można to też porównać do gotowania według przepisu.",
    "Na koniec jeszcze jedna uwaga, której nikt nie prosił.",
]
BLEDY = {
    "!blad401": (401, "invalid_api_key", "Incorrect API key provided: atrapa."),
    "!blad429": (429, "rate_limit_exceeded", "Rate limit reached for requests (to jest atrapa)."),
    "!blad500": (500, "server_error", "The server had an error while processing your request (atrapa)."),
}


def _tekst(tresc):
    """Zamienia treść wiadomości (tekst albo lista części) na zwykły tekst."""
    if isinstance(tresc, str):
        return tresc
    czesci = []
    for czesc in tresc or []:
        if isinstance(czesc, dict) and isinstance(czesc.get("text"), str):
            czesci.append(czesc["text"])
    return " ".join(czesci)


def wiadomosci_z_zadania(dane):
    """Zwraca (instrukcje, [(rola, tekst), ...]) z żądania Responses albo Chat Completions."""
    instrukcje = dane.get("instructions") or ""
    wejscie = dane.get("input", dane.get("messages", []))
    if isinstance(wejscie, str):
        wejscie = [{"role": "user", "content": wejscie}]
    wiadomosci = []
    for w in wejscie:
        rola = w.get("role", "user")
        tekst = _tekst(w.get("content"))
        if rola in ("system", "developer"):
            instrukcje = (instrukcje + " " + tekst).strip()
        else:
            wiadomosci.append((rola, tekst))
    return instrukcje, wiadomosci


def zbuduj_odpowiedz(instrukcje, wiadomosci, temperatura, limit):
    """Deterministyczna odpowiedź atrapy. Zwraca (tekst, ucieto, liczba_tokenow_wejscia)."""
    pytania = [t for r, t in wiadomosci if r == "user"]
    pytanie = pytania[-1] if pytania else ""
    t = 1.0 if temperatura is None else float(temperatura)
    czesci = [f"[atrapa] Pytanie: {pytanie}",
              f"Parametry: temperature={t:g}, max_output_tokens={limit if limit else 'brak'}."]
    if instrukcje:
        skrot = instrukcje if len(instrukcje) <= 60 else instrukcje[:60].rsplit(" ", 1)[0] + " (...)"
        czesci.append(f"Rola: {skrot}")
    if len(pytania) > 1:
        czesci.append(f"Historia: wcześniejszych pytań {len(pytania) - 1}, ostatnie: {pytania[-2]}")
    ile = round(max(0.0, min(t, 2.0)) * 3)
    # ozdobniki: różne dla różnych pytań, ale zawsze te same dla tego samego pytania
    wybrane = sorted(OZDOBNIKI, key=lambda o: hashlib.sha256(f"{pytanie}|{o}".encode("utf-8")).digest())
    czesci.extend(wybrane[:ile])
    slowa = " ".join(czesci).split()
    ucieto = bool(limit) and len(slowa) > limit
    if ucieto:
        slowa = slowa[:limit]
    wejscie = sum(len(t.split()) for _, t in wiadomosci) + len(instrukcje.split())
    return " ".join(slowa), ucieto, wejscie


class Atrapa(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, adres):
        super().__init__(adres, Obsluga)
        self.zadania = []          # zapamiętane żądania: słowniki sciezka, klucz, dane (do testów strażników)
        self.cicho = False

    @property
    def adres_api(self):
        return f"http://127.0.0.1:{self.server_address[1]}/v1"


class Obsluga(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, format, *args):
        if not self.server.cicho:
            sys.stderr.write("[atrapa] " + (format % args) + "\n")

    def _wyslij(self, kod, obiekt):
        cialo = json.dumps(obiekt, ensure_ascii=False).encode("utf-8")
        self.send_response(kod)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(cialo)))
        self.end_headers()
        self.wfile.write(cialo)

    def _blad(self, kod, typ, komunikat):
        self._wyslij(kod, {"error": {"message": komunikat, "type": typ, "param": None, "code": typ}})

    def _klucz(self):
        naglowek = self.headers.get("Authorization", "")
        return naglowek[7:].strip() if naglowek.startswith("Bearer ") else ""

    def do_GET(self):
        if self.path.rstrip("/") == "/v1/models":
            self._wyslij(200, {"object": "list", "data": [
                {"id": "gpt-atrapa", "object": "model", "created": 0, "owned_by": "atrapa"}]})
        else:
            self._blad(404, "invalid_request_error", f"Nie ma takiego adresu: {self.path}")

    def do_POST(self):
        dlugosc = int(self.headers.get("Content-Length") or 0)
        surowe = self.rfile.read(dlugosc) if dlugosc else b""
        sciezka = self.path.split("?")[0].rstrip("/")
        try:
            dane = json.loads(surowe.decode("utf-8") or "{}")
        except ValueError:
            return self._blad(400, "invalid_request_error", "Treść żądania nie jest poprawnym JSON.")
        klucz = self._klucz()
        self.server.zadania.append({"sciezka": sciezka, "klucz": klucz, "dane": dane})
        if not klucz or klucz == "zly-klucz":
            return self._blad(401, "invalid_api_key", "Incorrect API key provided.")
        if sciezka not in ("/v1/responses", "/v1/chat/completions"):
            return self._blad(404, "invalid_request_error", f"Nie ma takiego adresu: {sciezka}")
        instrukcje, wiadomosci = wiadomosci_z_zadania(dane)
        ostatnie = ([t for r, t in wiadomosci if r == "user"] or [""])[-1].strip()
        for znacznik, (kod, typ, komunikat) in BLEDY.items():
            if ostatnie.startswith(znacznik):
                return self._blad(kod, typ, komunikat)
        czat = sciezka.endswith("/chat/completions")
        limit = dane.get("max_output_tokens") or dane.get("max_completion_tokens") or dane.get("max_tokens")
        if limit is not None and (not isinstance(limit, int) or limit < 1):
            return self._blad(400, "invalid_request_error", "Limit tokenów musi być liczbą całkowitą dodatnią.")
        temperatura = dane.get("temperature")
        if temperatura is not None and str(dane.get("model", "")).startswith("gpt-atrapa-rozumujacy"):
            return self._blad(400, "invalid_request_error",
                              "Unsupported parameter: 'temperature' is not supported with this model.")
        if temperatura is not None and not 0 <= temperatura <= 2:
            return self._blad(400, "invalid_request_error", "temperature must be between 0 and 2.")
        tekst, ucieto, wejscie = zbuduj_odpowiedz(instrukcje, wiadomosci, temperatura, limit)
        model = dane.get("model", "gpt-atrapa")
        wyjscie = len(tekst.split())
        czas = int(time.time())
        if czat:
            self._wyslij(200, {
                "id": "chatcmpl-atrapa", "object": "chat.completion", "created": czas, "model": model,
                "choices": [{"index": 0, "message": {"role": "assistant", "content": tekst, "refusal": None,
                                                     "annotations": []},
                             "finish_reason": "length" if ucieto else "stop", "logprobs": None}],
                "usage": {"prompt_tokens": wejscie, "completion_tokens": wyjscie,
                          "total_tokens": wejscie + wyjscie}})
        else:
            self._wyslij(200, {
                "id": "resp_atrapa", "object": "response", "created_at": czas, "status":
                "incomplete" if ucieto else "completed",
                "error": None, "incomplete_details": {"reason": "max_output_tokens"} if ucieto else None,
                "instructions": instrukcje or None, "max_output_tokens": limit, "model": model,
                "output": [{"type": "message", "id": "msg_atrapa", "status": "incomplete" if ucieto else "completed",
                            "role": "assistant",
                            "content": [{"type": "output_text", "text": tekst, "annotations": []}]}],
                "parallel_tool_calls": True, "temperature": 1.0 if temperatura is None else temperatura,
                "tool_choice": "auto", "tools": [], "top_p": 1.0,
                "usage": {"input_tokens": wejscie, "input_tokens_details": {"cached_tokens": 0},
                          "output_tokens": wyjscie, "output_tokens_details": {"reasoning_tokens": 0},
                          "total_tokens": wejscie + wyjscie}})


def uruchom_w_tle(port=0, cicho=True):
    """Startuje atrapę w wątku (port 0 = dowolny wolny). Zwraca serwer; zatrzymanie: serwer.shutdown()."""
    serwer = Atrapa(("127.0.0.1", port))
    serwer.cicho = cicho
    threading.Thread(target=serwer.serve_forever, daemon=True).start()
    return serwer


def main():
    parser = argparse.ArgumentParser(description="Atrapa API OpenAI (lokalny serwer do ćwiczeń).")
    parser.add_argument("--port", type=int, default=PORT)
    args = parser.parse_args()
    try:
        serwer = Atrapa(("127.0.0.1", args.port))
    except OSError as blad:
        sys.exit(f"Nie mogę uruchomić atrapy na porcie {args.port}: {blad.strerror}. "
                 "Może już działa? Spróbuj: --port 8766 (i zmień port w OPENAI_BASE_URL).")
    print(f"Atrapa API działa: {serwer.adres_api}  (zatrzymanie: Ctrl+C)", flush=True)
    try:
        serwer.serve_forever()
    except KeyboardInterrupt:
        print("\nAtrapa zatrzymana.")


if __name__ == "__main__":
    main()
