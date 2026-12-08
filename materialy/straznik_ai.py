"""Wspólny kod strażników modułu 7: atrapa API, kontrola klucza i pliku .env. Nie musisz go czytać.

Strażnik uruchamia twój program w osobnym procesie, na atrapie API (materialy/atrapa_api.py), z kluczem,
który sam wymyśla. Dzięki temu nic nie kosztuje, nie potrzebuje internetu i dokładnie widzi, co twój program
wysłał do „modelu”.
"""
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

MATERIALY = Path(__file__).resolve().parent
sys.path.insert(0, str(MATERIALY))
import straznik as sg  # noqa: E402
from atrapa_api import uruchom_w_tle, wiadomosci_z_zadania, zbuduj_odpowiedz  # noqa: E402

KORZEN = MATERIALY.parent
WZOR_KLUCZA = re.compile(r"sk-[A-Za-z0-9_\-]{20,}")
KLUCZ_STRAZNIKA = "klucz-testowy-straznika"      # dowolny napis; atrapa przyjmie każdy poza „zly-klucz”
POMIJANE_KATALOGI = {".git", ".venv", "venv", "__pycache__", ".ipynb_checkpoints", "node_modules"}


def ma_openai(python=None):
    """Czy interpreter ma pakiet openai (domyślnie ten, którym działa strażnik)."""
    if python is None or str(python) == sys.executable:
        return importlib.util.find_spec("openai") is not None
    return subprocess.run([str(python), "-c", "import openai"], capture_output=True).returncode == 0


def pliki_tekstowe(katalog, rozszerzenia=(".py", ".txt")):
    """Pliki kodu do przeszukania pod kątem kluczy (bez .venv i .git); .env.example też."""
    for sciezka in sorted(Path(katalog).rglob("*")):
        if any(c in POMIJANE_KATALOGI for c in sciezka.relative_to(katalog).parts):
            continue
        if sciezka.is_file() and (sciezka.suffix in rozszerzenia or sciezka.name == ".env.example"):
            yield sciezka


def klucze_w_kodzie(katalog):
    """Lista (plik, linia), w których jest coś podobnego do prawdziwego klucza (sk- i długi ciąg)."""
    znalezione = []
    for sciezka in pliki_tekstowe(katalog):
        try:
            tekst = sciezka.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for nr, linia in enumerate(tekst.splitlines(), start=1):
            if WZOR_KLUCZA.search(linia):
                znalezione.append((str(sciezka.relative_to(katalog)), nr))
    return znalezione


def _git(korzen, *argumenty):
    return subprocess.run(["git", *argumenty], cwd=str(korzen), capture_output=True, text=True)


def _wzorce_gitignore(korzen):
    plik = Path(korzen) / ".gitignore"
    if not plik.is_file():
        return []
    return [w.strip() for w in plik.read_text(encoding="utf-8", errors="replace").splitlines()
            if w.strip() and not w.strip().startswith("#")]


def env_w_gitignore(korzen):
    """Czy .gitignore wyklucza plik .env. W repozytorium pyta gita, poza nim czyta .gitignore."""
    korzen = Path(korzen)
    if (korzen / ".git").exists() and shutil.which("git"):
        wynik = _git(korzen, "check-ignore", "-q", ".env")
        if wynik.returncode in (0, 1):
            return wynik.returncode == 0
    return any(w in (".env", "/.env", ".env*", "*.env", "**/.env") for w in _wzorce_gitignore(korzen))


def env_sledzony(korzen):
    """Czy git śledzi plik .env (to bardzo źle: klucz trafiłby na GitHuba). Poza repozytorium: False."""
    korzen = Path(korzen)
    if not (korzen / ".git").exists() or not shutil.which("git"):
        return False
    return _git(korzen, "ls-files", "--error-unmatch", ".env").returncode == 0


def sprawdz_bezpieczenstwo(r, korzen, katalog_kodu=None):
    """Wspólne punkty ćwiczeń 01 i 02: .env, .gitignore, brak klucza w kodzie. Dopisuje wyniki do raportu r."""
    korzen = Path(korzen)
    jest_env = (korzen / ".env").is_file()
    if not jest_env:
        r.popraw("Nie ma pliku .env w katalogu repozytorium.",
                 [f"skopiuj wzór i wpisz klucz od prowadzącego: cp .env.example .env (w katalogu {korzen.name})"])
    else:
        r.ok("Plik .env istnieje.")
    if env_sledzony(korzen):
        r.popraw("Git śledzi plik .env - klucz trafiłby do repozytorium!",
                 ["usuń go z gita (plik zostaje na dysku): git rm --cached .env", "potem zrób commit"])
    elif not env_w_gitignore(korzen):
        r.popraw(".env nie jest w .gitignore, więc git add -A dodałby klucz do repozytorium.",
                 ["dopisz linię .env do pliku .gitignore w katalogu głównym repozytorium"])
    else:
        r.ok(".env jest w .gitignore (git go nie widzi).")
    wyciek = klucze_w_kodzie(katalog_kodu or korzen)
    if wyciek:
        r.popraw("W kodzie jest coś, co wygląda jak prawdziwy klucz API (sk- i długi ciąg).",
                 [f"{plik}, linia {nr}" for plik, nr in wyciek] +
                 ["usuń klucz z kodu i wpisz go tylko do .env; jeśli był już w commicie - powiedz prowadzącemu, "
                  "klucz trzeba unieważnić"])
    else:
        r.ok("W plikach .py nie ma klucza API.")


class Przebieg:
    """Wynik jednego uruchomienia programu na atrapie: wynik procesu i żądania, które atrapa dostała."""

    def __init__(self, wynik, zadania):
        self.wynik = wynik
        self.zadania = zadania

    @property
    def tekst(self):
        return self.wynik.out + self.wynik.err

    def tresci(self, nr=-1):
        """Cały tekst żądania nr jako jeden napis (do szukania pytań i odpowiedzi)."""
        import json
        return json.dumps(self.zadania[nr]["dane"], ensure_ascii=False)

    def oczekiwana_odpowiedz(self, nr=-1):
        """Tekst, który atrapa odpowiedziała na żądanie nr (liczony tak samo jak w atrapie)."""
        dane = self.zadania[nr]["dane"]
        instrukcje, wiadomosci = wiadomosci_z_zadania(dane)
        limit = dane.get("max_output_tokens") or dane.get("max_completion_tokens") or dane.get("max_tokens")
        return zbuduj_odpowiedz(instrukcje, wiadomosci, dane.get("temperature"), limit)[0]


def kopia_robocza(katalog, pomijane=()):
    """Kopia katalogu ćwiczenia w świeżym katalogu tymczasowym (żeby plik .env z repo nie zasłonił testu)."""
    cel = Path(tempfile.mkdtemp(prefix="straznik-ai-")) / Path(katalog).name
    shutil.copytree(katalog, cel, ignore=shutil.ignore_patterns(*POMIJANE_KATALOGI, "*.pyc", *pomijane))
    return cel


def uruchom_na_atrapie(polecenie, cwd, wejscie=None, klucz=KLUCZ_STRAZNIKA, adres=None, limit=40, env_dodatkowe=None):
    """Uruchamia polecenie z OPENAI_BASE_URL na atrapie (albo na podanym `adres`) i z kluczem `klucz`.

    klucz=None: zmienna OPENAI_API_KEY w ogóle nie istnieje. Zwraca Przebieg.
    """
    serwer = uruchom_w_tle()
    try:
        env = sg.srodowisko(OPENAI_BASE_URL=adres or serwer.adres_api)
        for zmienna in ("OPENAI_API_KEY", "OPENAI_MODEL", "OPENAI_ORG_ID", "OPENAI_PROJECT_ID"):
            env.pop(zmienna, None)
        if klucz is not None:
            env["OPENAI_API_KEY"] = klucz
        env.update(env_dodatkowe or {})
        wynik = sg.uruchom(polecenie, cwd, wejscie=wejscie, limit=limit, env=env)
        return Przebieg(wynik, list(serwer.zadania))
    finally:
        serwer.shutdown()
        serwer.server_close()


def stala_str(plik, nazwa):
    """Wartość tekstowej stałej (np. MODEL = "...") z pliku .py albo None."""
    import ast
    drzewo = sg.drzewo(plik)
    if drzewo is None:
        return None
    for wezel in ast.walk(drzewo):
        if isinstance(wezel, ast.Assign) and any(isinstance(c, ast.Name) and c.id == nazwa for c in wezel.targets):
            if isinstance(wezel.value, ast.Constant):
                return wezel.value.value
    return None


def klucz_w_wywolaniu(plik):
    """Linie, w których api_key= dostaje napis wpisany w kod (zamiast zmiennej środowiskowej)."""
    import ast
    drzewo = sg.drzewo(plik)
    linie = []
    if drzewo is None:
        return linie
    for wezel in ast.walk(drzewo):
        if isinstance(wezel, ast.Call):
            for k in wezel.keywords:
                if k.arg == "api_key" and isinstance(k.value, ast.Constant) and isinstance(k.value.value, str):
                    linie.append(wezel.lineno)
    return linie
