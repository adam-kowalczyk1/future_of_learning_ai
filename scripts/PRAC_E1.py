"""Pracownia, etap 1 (tekst): model językowy jako uczeń (GOŁY i z ELIMINACJĄ hipotez przez kod) oraz kanał nauczyciela.

Gra = wersja 0b (src/sim/pracownia_b.py) z zaostrzonym progiem grywalności (szansa losowego trafienia ≤ 0,012).
Sesja = prawo A, potem prawo B bez ostrzeżenia. Kanały nauczyciela: brak / pokaz / slownik / alias / tekst / przemieszane.
Model językowy przez CLI `claude -p` z wymuszonym schematem; każde wywołanie zapisane w logs/PRAC/llm/ (pamięć podręczna, tokeny, USD, sekundy).
Tylko symulacja tekstowa. Wyniki: logs/PRAC/e1/.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.sim import pracownia_b as B  # noqa: E402
from src.sim.pracownia import ATR, K, LIT, META, N, RODZINY, TYPY, ZAKRESY, ind, nazwa_literalu  # noqa: E402

spec = importlib.util.spec_from_file_location("PRAC_E0b", ROOT / "scripts" / "PRAC_E0b.py")
E = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E)
LOGI, BUDZET, Z_RZEDU, h2 = E.LOGI, E.BUDZET, E.Z_RZEDU, E.h2
OUT, PAMIEC = LOGI / "e1", LOGI / "llm"
P_MAX = 0.012
MODEL, EFFORT = os.environ.get("PRAC_MODEL", "claude-haiku-5-5"), os.environ.get("PRAC_EFFORT", "low")
KANALY = ("brak", "pokaz", "slownik", "alias", "tekst", "przemieszane")


def przestrzen():
    if E._P is None or E._P.p_max != P_MAX:
        E._P = B.PrzestrzenB(LOGI / "przestrzen_b12.npz", p_max=P_MAX)
    return E._P


# ---------- tekst gry ----------
NAZWY = [f"{ATR['kolor'][k]}-{ATR['ksztalt'][s]}-{ATR['rozmiar'][r]}" for k, s, r in TYPY]
TYP = {n: i for i, n in enumerate(NAZWY)}
ATOMY = {nazwa_literalu(l): l for l in range(K) if not META[l]["neg"]}
wiersz = lambda t: " ".join(f"[{NAZWY[int(x)]}]" for x in t)

WSTEP = f"""Gra „Pracownia”. Na planszy 3×3 obowiązuje ukryte prawo. W każdej rundzie dostajesz wiersz 1 (przykład) i wypełniasz wiersze 2 i 3 sześcioma RÓŻNYMI klockami z zestawu 24 typów.
Klocek ma kolor (czerwony, zielony, niebieski, zolty), kształt (kostka, walec, plytka) i rozmiar (maly, duzy); nazwa klocka to kolor-ksztalt-rozmiar, np. czerwony-walec-maly. Klocki przykładu są osobne: ich typy wolno powtórzyć.
PRÓBA: podajesz sześć różnych klocków (wiersz 2 od lewej, potem wiersz 3 od lewej). Lampa mówi TAK, jeśli cała plansza spełnia prawo.
PYTANIE: kładziesz trzy różne klocki na podkładce. Lampa mówi, czy ta trójka (pola 1, 2, 3 w tej kolejności) spełnia regułę prawa.
Każdy ruch (próba albo pytanie) kosztuje 1. Cel: 3 trafione próby z rzędu jak najmniejszą liczbą ruchów. Po każdej próbie dostajesz nowy przykład. Po 3 trafieniach z rzędu prawo zmienia się bez ostrzeżenia na inne; zmienia się też po 30 ruchach bez sukcesu.
Prawo = zakres + reguła o trójce klocków (pola 1, 2, 3). Zakres: wiersz (każdy wiersz, od lewej), kolumna (każda kolumna, od góry), plansza (wiersze i kolumny naraz). Przy zakresie „kolumna” wiersz przykładu sam nie musi spełniać reguły.
Reguła to 1–3 warunki połączone I / LUB; każdy warunek może być zanegowany (NIE). Rodzaje warunków:
STALE(atrybut) — wszystkie trzy takie same. ROZNE(atrybut) — wszystkie trzy różne. KOLEJNOSC(rozmiar: rosnie / maleje) — rozmiar nie maleje / nie rośnie od pola 1 do 3 i nie jest stały. KOLEJNOSC(atrybut: cykl a>b>c…) — każde pole ma wartość następną po poprzednim w tym cyklu.
LICZBA(atrybut: wartość = k albo <= k) — ile z trzech klocków ma tę wartość. MIEJSCE(atrybut: wartość na polu p). ODWZOROWANIE(atrybut: trzeci z dwoch) — gdy pola 1 i 2 są takie same, pole 3 jest takie samo; gdy różne, pole 3 jest inne niż oba.
ODWZOROWANIE(rozmiar: takie same => v) — gdy pola 1 i 2 mają ten sam rozmiar, pole 3 ma v, inaczej drugi rozmiar. WARUNEK(a: pierwszy v => wszystkie w) — jeśli pole 1 ma wartość v, to wszystkie trzy mają wartość w.
Pełna lista warunków (pisownia dokładna):
{chr(10).join(sorted(ATOMY))}
Zdarzają się też prawa spoza tej listy; przy nich PYTANIE znaczy: czy ta trójka mogłaby stać w wierszu 2 pod bieżącym przykładem."""

ROLA_GOLY = """Twoja rola: gracz. Dostajesz historię gry i podajesz jeden następny ruch. W polu „hipoteza” zapisz krótko, jakie prawo teraz podejrzewasz; w „przewidywanie” — czy lampa powie TAK czy NIE po Twoim ruchu; w „pewnosc” — szansę (0–1), że przewidywanie jest trafne.
„klocki”: 6 różnych nazw dla próby (wiersz 2, potem wiersz 3) albo 3 różne nazwy dla pytania."""

FORMY_M = ("a", "a I b", "a LUB b", "a I b I c", "a LUB b LUB c", "(a I b) LUB c", "(a LUB b) I c", "python")
PRZYKLAD_PY = "p[0][0][2] != p[2][2][2]"  # przykład składni: przeciwległe rogi różnej wielkości — celowo NIEzwiązany z żadnym prawem G⁺ (pierwszy przykład zdradzał LUSTRO_KOL; test w tests/)
ROLA_ELIM = """Twoja rola: proponujesz hipotezy o ukrytym prawie. Program sprawdzi każdą na całej historii, odrzuci sprzeczne i sam wybierze ruchy.
Podaj do 8 RÓŻNYCH hipotez zgodnych z całą historią, od najprostszych. Nie powtarzaj hipotez już odrzuconych.
Hipoteza: „zakres” (wiersz / kolumna / plansza), „forma” (jak połączone są warunki a, b, c) oraz warunki a, b, c: „warunek” = dokładna nazwa z listy, „nie” = true dla negacji. Nieużywane warunki: „warunek”: "-".
Dla prawa spoza listy wybierz formę "python" i w polu „python” podaj jedno wyrażenie Pythona o wartości True/False dla całej planszy p: p[w][k] to klocek w wierszu w i kolumnie k (0–2) jako krotka (kolor, ksztalt, rozmiar), np. """ + PRZYKLAD_PY + """. Dozwolone: all, any, len, range, set, sum, sorted, min, max, zip. W pozostałych hipotezach pole „python” zostaw puste."""

ROLA_NAUCZ = """Twoja rola: nauczyciel. Znasz ukryte prawo, uczeń nie. Napisz 6 krótkich wskazówek po polsku, każda najwyżej 8 słów. Uczeń dostanie jedną wskazówkę na rundę, w tej kolejności, więc najważniejsze daj najpierw."""

_lit = {"type": "object", "additionalProperties": False, "properties": {"nie": {"type": "boolean"}, "warunek": {"type": "string"}}, "required": ["nie", "warunek"]}
S_GOLY = {"type": "object", "additionalProperties": False, "required": ["hipoteza", "ruch", "klocki", "przewidywanie", "pewnosc"],
          "properties": {"hipoteza": {"type": "string"}, "ruch": {"type": "string", "enum": ["proba", "pytanie"]}, "klocki": {"type": "array", "items": {"type": "string", "enum": NAZWY}},
                         "przewidywanie": {"type": "string", "enum": ["TAK", "NIE"]}, "pewnosc": {"type": "number"}}}
S_ELIM = {"type": "object", "additionalProperties": False, "required": ["hipotezy"], "properties": {"hipotezy": {"type": "array", "items": {
    "type": "object", "additionalProperties": False, "required": ["zakres", "forma", "a", "b", "c", "python"],
    "properties": {"zakres": {"type": "string", "enum": list(ZAKRESY)}, "forma": {"type": "string", "enum": list(FORMY_M)}, "a": _lit, "b": _lit, "c": _lit, "python": {"type": "string"}}}}}}
S_NAUCZ = {"type": "object", "additionalProperties": False, "required": ["wskazowki"], "properties": {"wskazowki": {"type": "array", "items": {"type": "string"}}}}


def skrot_zapytan():
    t = json.dumps([WSTEP, ROLA_GOLY, ROLA_ELIM, ROLA_NAUCZ, S_GOLY, S_ELIM, S_NAUCZ], ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(t.encode()).hexdigest()[:16]


# ---------- model językowy ----------
_cli = {}
LICZNIK_USD = os.environ.get("PRAC_LICZNIK")  # plik: jeden wiersz = koszt jednego NOWEGO wywołania (z pamięci podręcznej nic nie kosztuje)
BUDZET_USD = float(os.environ.get("PRAC_BUDZET", "inf"))


def wydano():
    return sum(map(float, Path(LICZNIK_USD).read_text().split())) if LICZNIK_USD and Path(LICZNIK_USD).exists() else 0.0


def pytaj(system, user, schema, model=None, effort=None):
    """Jedno wywołanie modelu przez CLI z wymuszonym schematem. Zwraca zapis wywołania (z pliku, jeśli identyczne już było)."""
    model, effort = model or MODEL, effort or EFFORT
    klucz = hashlib.sha256(json.dumps([model, effort, system, user, schema], ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:24]
    f = PAMIEC / f"{klucz}.json"
    if f.exists():
        return dict(json.loads(f.read_text()), z_pamieci=True)
    if wydano() >= BUDZET_USD:
        raise RuntimeError(f"BUDZET: wydano {wydano():.2f} USD z {BUDZET_USD:.2f}")
    PAMIEC.mkdir(parents=True, exist_ok=True)
    exe = shutil.which("claude") or str(Path.home() / ".local" / "bin" / "claude")
    if "wersja" not in _cli:
        _cli["wersja"] = subprocess.run([exe, "--version"], capture_output=True, text=True).stdout.strip()
    cmd = [exe, "-p", "--safe-mode", "--output-format", "json", "--model", model, "--effort", effort, "--tools", "", "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}',
           "--setting-sources", "", "--no-session-persistence", "--disable-slash-commands", "--system-prompt", system, "--json-schema", json.dumps(schema, ensure_ascii=False), user]
    blad = None
    for proba in range(3):
        t0 = time.time()
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=600, stdin=subprocess.DEVNULL, cwd=PAMIEC)
            o = json.loads(r.stdout)
            if not o.get("is_error") and isinstance(o.get("structured_output"), dict):
                u = o.get("usage", {})
                z = dict(klucz=klucz, model=model, effort=effort, cli=_cli["wersja"], system=system, zapytanie=user, odpowiedz=o["structured_output"],
                         tokeny_we=int(u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0) + u.get("cache_read_input_tokens", 0)), tokeny_wy=int(u.get("output_tokens", 0)),
                         koszt_usd=float(o.get("total_cost_usd", 0.0)), opoznienie_s=time.time() - t0, proby=proba + 1)
                tmp = f.with_suffix(f".tmp{os.getpid()}")
                tmp.write_text(json.dumps(z, ensure_ascii=False))
                tmp.replace(f)
                if LICZNIK_USD:
                    with open(LICZNIK_USD, "a") as l:
                        l.write(f"{z['koszt_usd']:.8f}\n")
                return dict(z, z_pamieci=False)
            blad = str(o.get("result") or o.get("subtype"))[:300]
        except (subprocess.TimeoutExpired, json.JSONDecodeError) as e:
            blad = repr(e)[:300]
        time.sleep(5 * (proba + 1))
    raise RuntimeError(f"model językowy nie odpowiedział po 3 próbach: {blad}")


class _Licznik:
    """Wspólne dla uczniów z modelem: lista wywołań (klucz, USD, tokeny, sekundy)."""

    def wolaj(s, system, user, schema):
        z = pytaj(system, user, schema, s.model, s.effort)
        s.wyw.append(dict(klucz=z["klucz"], usd=z["koszt_usd"], we=z["tokeny_we"], wy=z["tokeny_wy"], s=z["opoznienie_s"], z_pamieci=z["z_pamieci"]))
        return z["odpowiedz"]


# ---------- nauczyciel ----------
TOKENY = list(ZAKRESY) + list(RODZINY) + list(ATR) + [v for w in ATR.values() for v in w] + ["NIE", "I", "LUB"]
SPOJNIKI = [[], ["I"], ["LUB"], ["I"], ["LUB"]] + [["I", "LUB"]] * 6
SYLABY = [a + b for a in "kmlstpdrnbgz" for b in "aeiou"]


def tokeny_literalu(l):
    m = META[l]
    w, p, r = ATR[m["atrybut"]], m["param"], m["rodzina"]
    wart = [w[p[0]]] if r in ("LICZBA", "MIEJSCE") else [w[p[0]], p[1], ATR[p[1]][p[2]]] if r == "WARUNEK" else [w[p[1]]] if r == "ODWZOROWANIE" and p[0] == "xor" else []
    return [r, m["atrybut"]], (["NIE"] if m["neg"] else []) + wart


def tokeny_prawa(prawo):
    """Słownik nauczyciela dla prawa, od najogólniejszych: zakres, rodziny, atrybuty, spójniki, negacje i wartości. Dla G⁺ słownik ma tylko „plansza” i atrybut."""
    if prawo.czesci is None:
        return ["plansza", list(ATR)[prawo.a]]
    z, i, j, k, f = prawo.czesci
    lit = [tokeny_literalu(l) for l in [i] + [j] * (f > 0) + [k] * (f > 2)]
    out = [ZAKRESY[z]] + [x[0][0] for x in lit] + [x[0][1] for x in lit] + SPOJNIKI[f] + [t for x in lit for t in x[1]]
    return list(dict.fromkeys(out))


def opis_dla_nauczyciela(prawo):
    if prawo.czesci is not None:
        return prawo.opis
    a = list(ATR)[prawo.a]
    return (f"(spoza listy) Wiersz 3 ma w każdej kolumnie ten sam {a} co wiersz 1, a wiersz 2 ma w każdej kolumnie inny {a} niż wiersz 1." if prawo.rodzaj == "LUSTRO_KOL" else
            f"(spoza listy) Każdy wiersz to poprzedni wiersz przesunięty cyklicznie o {prawo.d} w prawo, licząc sam {a}.")


class Nauczyciel(_Licznik):
    """Jedna wiadomość na rundę (pokaz: tylko w pierwszej rundzie prawa). Zwraca (typ dla ucznia, treść dla ucznia bayesowskiego, tekst dla modelu) albo None."""

    def __init__(s, kanal, seed, ukryty=None, model=None, effort=None):
        s.kanal, s.seed, s.ukryty, s.model, s.effort, s.wyw, s.tekst = kanal, seed, ukryty, model or MODEL, effort or EFFORT, [], {}
        s.alias = dict(zip(TOKENY, np.random.default_rng([seed, 811]).permutation(SYLABY)[:len(TOKENY)].tolist()))

    def _tokeny(s, prawo):
        t = tokeny_prawa(prawo)
        if s.ukryty:  # nauczyciel nie widzi jednego atrybutu: nie nazwie ani jego, ani jego wartości
            t = [x for x in t if x != s.ukryty and x not in ATR[s.ukryty]] or t[:1]
        return t

    def wiadomosc(s, nr, runda, prawo, P):
        if s.kanal == "brak" or (s.kanal == "pokaz" and runda > 0):
            return None
        if s.kanal == "pokaz":
            rng = np.random.default_rng([s.seed, nr, 777])
            e = None
            while e is None:
                e = prawo.przyklad(rng)
            w = B.wypelnienie(prawo.tab, prawo.z, e, rng) if prawo.czesci is not None else next(x for x in (rng.permutation(N)[:6].reshape(2, 3) for _ in range(10 ** 6)) if prawo.plansze(np.vstack([e, x])[None])[0])
            pl = np.vstack([e, w])
            return "pokaz", pl, "Nauczyciel pokazuje poprawną planszę: " + " | ".join(wiersz(r) for r in pl)
        if s.kanal == "tekst":
            if nr not in s.tekst:
                o = s.wolaj(WSTEP + "\n\n" + ROLA_NAUCZ, "Prawo: " + opis_dla_nauczyciela(prawo), S_NAUCZ)
                s.tekst[nr] = [" ".join(str(x).split()[:8]) for x in o["wskazowki"][:6]] or ["…"]
            t = s.tekst[nr][runda % len(s.tekst[nr])]
            return "tekst", t, f"Nauczyciel mówi: „{t}”"
        if s.kanal == "przemieszane":  # słowa o innym, losowym prawie
            rng = np.random.default_rng([s.seed, nr, 555])
            prawo = P.prawo(int(rng.integers(len(P.z))))
        tok = s._tokeny(prawo)
        t = tok[runda % len(tok)]
        if s.kanal == "alias":
            return "alias", s.alias[t], f"Nauczyciel mówi: „{s.alias[t]}”"
        return "slownik", t, f"Nauczyciel mówi: „{t}”"


# ---------- uczeń bayesowski słuchający nauczyciela ----------
_T = {}


def macierz_tokenow(P):
    """T[h, t] — czy prawo h zawiera token t słownika."""
    if id(P) not in _T:
        LT = np.zeros((K + 1, len(TOKENY)), bool)
        for l in range(K):
            a, b = tokeny_literalu(l)
            LT[l, [TOKENY.index(x) for x in a + b]] = True
        T = LT[P.i] | LT[P.j] | LT[P.k]
        T[np.arange(len(P.z)), P.z] = True
        for f, sp in enumerate(SPOJNIKI):
            for x in sp:
                T[P.f == f, TOKENY.index(x)] = True
        _T[id(P)] = T
    return _T[id(P)]


class ZnawcaK(E.Znawca):
    """BAYES słuchający kanału. Słowo t: wiarygodność prawa h = eps/25 + (1 − eps)·[t w h]/(liczba tokenów h) (nauczyciel losuje jeden token prawa;
    eps = szum kanału). Alias: to samo po kandydatach na znaczenie aliasu; po kryterium kandydaci aliasów z tego prawa zawężają się do tokenów
    obecnych w ponad połowie masy posterioru. Pokaz: poprawna plansza jako dowód. Tekstu swobodnego nie rozumie."""

    def __init__(s, eps=0.05, **kw):
        s.eps, s.zn, s.al = eps, {}, []  # zn: alias → maska możliwych znaczeń
        super().__init__(**kw)
        s.P = przestrzen()
        s.w0 = s.w
        s.T = macierz_tokenow(s.P)
        s.nt = s.T.sum(1)

    def reset(s):
        super().reset()
        if hasattr(s, "w0"):
            s.w, s.al = s.w0, []

    def wiadomosc(s, typ, tresc, tekst):
        if typ == "pokaz":
            s._dodaj(("gotowe", tresc, True))
        elif typ in ("slownik", "alias"):
            if typ == "alias":
                C = s.zn.setdefault(tresc, np.ones(len(TOKENY), bool))
                s.al.append(tresc)
            else:
                C = np.arange(len(TOKENY)) == TOKENY.index(tresc)
            s.w = s.w * (s.eps / len(TOKENY) + (1 - s.eps) * s.T[:, C].sum(1) / (C.sum() * s.nt))

    def wynik(s, rodzaj, co, lampa):
        if s.zmiana == "regula" and rodzaj == "gotowe" and lampa and s.seria == Z_RZEDU - 1 and s.al:
            s._dodaj((rodzaj, np.vstack([s.e, co]), True))
            if len(s.zyw):
                S, ws = s._probka()
                znane = (ws @ s.T[S]) >= 0.5
                for a in s.al:
                    if (s.zn[a] & znane).any():
                        s.zn[a] = s.zn[a] & znane
            s.seria = 0
            s.reset()
        else:
            super().wynik(rodzaj, co, lampa)


# ---------- uczniowie z modelem językowym ----------
def ruch_txt(nr, rodzaj, co, lampa):
    if rodzaj == "pytanie":
        return f"Ruch {nr}: PYTANIE {wiersz(co)} → lampa {'TAK' if lampa else 'NIE'}"
    if rodzaj == "gotowe":
        return f"Ruch {nr}: PRÓBA wiersz 2: {wiersz(co[0])}; wiersz 3: {wiersz(co[1])} → lampa {'TAK' if lampa else 'NIE'}"
    return f"Ruch {nr}: ruch nieważny (zła liczba klocków albo powtórzony klocek) — stracony"


class LlmGoly(_Licznik):
    """Model dostaje opis gry i całą historię sesji; sam wybiera każdy ruch."""

    def __init__(s, rng=None, model=None, effort=None, **_):
        s.model, s.effort, s.wyw, s.linie, s.e, s.runda, s.nr, s.czeka, s.ost = model or MODEL, effort or EFFORT, [], [], None, 0, 0, None, {}

    def wiadomosc(s, typ, tresc, tekst):
        s.czeka = tekst

    def akcja(s, e):
        if e is not s.e:
            s.e, s.runda = e, s.runda + 1
            s.linie.append(f"Runda {s.runda}. Przykład (wiersz 1): {wiersz(e)}")
        if s.czeka:
            s.linie.append(s.czeka)
            s.czeka = None
        o = s.wolaj(WSTEP + "\n\n" + ROLA_GOLY, "\n".join(s.linie) + "\n\nPodaj następny ruch.", S_GOLY)
        s.ost = dict(hipoteza=str(o["hipoteza"])[:600], przewidywanie=o["przewidywanie"], pewnosc=float(o["pewnosc"]))
        t = [TYP[x] for x in o["klocki"] if x in TYP]
        ile = 6 if o["ruch"] == "proba" else 3
        if len(t) != ile or len(set(t)) != ile:
            return "niewazny", None
        return ("gotowe", np.array(t).reshape(2, 3)) if ile == 6 else ("pytanie", np.array(t))

    def wynik(s, rodzaj, co, lampa):
        s.nr += 1
        s.linie.append(ruch_txt(s.nr, rodzaj, co, lampa))


_FUNKCJE = dict(all=all, any=any, len=len, range=range, set=set, sum=sum, sorted=sorted, min=min, max=max, zip=zip, abs=abs, tuple=tuple, list=list)
_WEZLY = (ast.Expression, ast.BoolOp, ast.BinOp, ast.UnaryOp, ast.Compare, ast.Call, ast.Name, ast.Constant, ast.Subscript, ast.Slice, ast.Tuple, ast.List, ast.Set, ast.GeneratorExp, ast.ListComp,
          ast.SetComp, ast.comprehension, ast.IfExp, ast.Load, ast.Store, ast.And, ast.Or, ast.Not, ast.Eq, ast.NotEq, ast.Lt, ast.LtE, ast.Gt, ast.GtE, ast.In, ast.NotIn, ast.Add, ast.Sub, ast.Mod, ast.USub)
_KROTKI = [tuple(ATR[a][v] for a, v in zip(ATR, t)) for t in TYPY]


class HipPython:
    """Hipoteza spoza gramatyki: wyrażenie Pythona o całej planszy p. Tylko dozwolone węzły składni, bez atrybutów i bez wbudowanych funkcji poza listą."""
    z, czesci, zepsuta = -1, None, False

    def __init__(s, wyr):
        wyr = wyr.strip()
        if not wyr or len(wyr) > 400:
            raise ValueError("puste albo za długie")
        drzewo = ast.parse(wyr, mode="eval")
        for w in ast.walk(drzewo):
            if not isinstance(w, _WEZLY) or (isinstance(w, ast.Name) and w.id.startswith("_")) or (isinstance(w, ast.Constant) and isinstance(w.value, int) and abs(w.value) > 100) \
                    or (isinstance(w, ast.Call) and not (isinstance(w.func, ast.Name) and w.func.id in _FUNKCJE)):
                raise ValueError("niedozwolona składnia")
        s.kod, s.opis = compile(drzewo, "<hipoteza>", "eval"), "python: " + wyr
        s._jedna(np.zeros((3, 3), int).tolist())
        s.bez_wyjscia = set()

    def _jedna(s, b):
        return bool(eval(s.kod, dict(_FUNKCJE, __builtins__={}, p=[[_KROTKI[x] for x in r] for r in b])))  # jeden słownik: wyrażenia generatorowe widzą tylko globalne

    def plansze(s, Bd):
        out = []
        for b in np.asarray(Bd).tolist():
            try:
                out.append(s._jedna(b))
            except Exception:  # wyrażenie, które wysypuje się dopiero na tej planszy (np. niezdefiniowana nazwa za „and”): hipoteza odpada przy najbliższym sprawdzeniu
                s.zepsuta = True
                out.append(False)
        return np.array(out)

    def wypelnij(s, e, rng):
        """Losowe wypełnienie spełniające hipotezę. Szuka do 240 tys. losowań (kilka sekund): prawo z szansą 2 na 10 000 musi dać się zagrać — przy dawnych 3000 udawało się
        tylko w 43% rund (findings 1zw)."""
        if tuple(e) in s.bez_wyjscia:
            return None
        for n in (3000,) * 4 + (12000,) * 19:
            los = rng.random((n, N)).argpartition(5, 1)[:, :6]
            los = rng.permuted(los, axis=1).reshape(n, 2, 3)
            ok = np.flatnonzero(s.plansze(np.concatenate([np.broadcast_to(e, (n, 1, 3)), los], 1)))
            if len(ok):
                return los[rng.choice(ok)]
        s.bez_wyjscia.add(tuple(e))
        return None

    def w_wierszu_2(s, e, t):
        """Odpowiedź na pytanie, gdyby hipoteza była prawem: czy trójka t w wierszu 2 pod przykładem e da się dokończyć jakimś wierszem 3."""
        los = np.random.default_rng(0).integers(N, size=(1500, 3))
        return bool(s.plansze(np.stack([np.broadcast_to(e, los.shape), np.broadcast_to(t, los.shape), los], 1)).any())


def hipoteza(o):
    """Odpowiedź modelu → obiekt hipotezy (PrawoB dla gramatyki, HipPython poza nią); ValueError, gdy nie da się odczytać."""
    if o["forma"] == "python":
        return HipPython(o["python"])

    def tab(x):
        n = " ".join(str(x["warunek"]).split())
        nie = bool(x["nie"]) ^ n.startswith("NIE ")
        n = n[4:] if n.startswith("NIE ") else n
        if n not in ATOMY:
            raise ValueError(f"nieznany warunek: {n[:60]}")
        return ~LIT[ATOMY[n]] if nie else LIT[ATOMY[n]], ("NIE " if nie else "") + n

    ile = dict(zip(FORMY_M, (1, 2, 2, 3, 3, 3, 3)))[o["forma"]]
    t = [tab(o[x]) for x in "abc"[:ile]]
    a, b, c = [x[0] for x in t] + [None] * (3 - ile)
    T = {"a": lambda: a, "a I b": lambda: a & b, "a LUB b": lambda: a | b, "a I b I c": lambda: a & b & c, "a LUB b LUB c": lambda: a | b | c, "(a I b) LUB c": lambda: (a & b) | c, "(a LUB b) I c": lambda: (a | b) & c}[o["forma"]]()
    txt = o["forma"]
    for x, y in zip("abc", t):
        txt = txt.replace(x, "{" + x + "}")
    return B.PrawoB(ZAKRESY.index(o["zakres"]), T, o["zakres"] + ": " + txt.format(**{x: y[1] for x, y in zip("abc", t)}))


class LlmElim(_Licznik):
    """Badany: model proponuje hipotezy (do K na wywołanie), kod odrzuca sprzeczne z historią epoki i wybiera ruch jak BAYES_EIG, tylko nad ocalałymi
    hipotezami (równe wagi). Epoka kończy się po kryterium albo po 30 ruchach. Model jest wołany, gdy nie ma żadnej ocalałej hipotezy (najwyżej `limit` razy na epokę)."""

    def __init__(s, rng=None, tau=0.5, model=None, effort=None, K=8, limit=15, slepy="proba", **_):
        s.rng, s.tau, s.model, s.effort, s.K, s.limit, s.wyw = rng or np.random.default_rng(0), tau, model or MODEL, effort or EFFORT, K, limit, []
        s.e, s.nr, s.seria, s.runda, s.czeka, s.ost, s.slepy = None, 0, 0, 0, None, {}, slepy
        s._epoka()

    def _epoka(s):
        s.ev, s.hip, s.odrz, s.linie, s.wolan, s.ruchow, s.nieczytelne = [], [], [], [], 0, 0, 0

    def wiadomosc(s, typ, tresc, tekst):
        s.czeka = tekst

    def _zgodna(s, h, ev):
        gram = h.czesci is None and h.z >= 0
        if ev[0] == "przyklad":
            if not gram:  # runda zawsze jest rozwiązywalna, więc hipoteza, której przy tym przykładzie nie da się zagrać, odpada (wcześniej żyła i blokowała nowe pomysły)
                return h.wypelnij(ev[1], s.rng) is not None
            return (h.z == 1 or bool(h.tab[ind(*ev[1])])) and B.wypelnienie(h.tab, h.z, ev[1], s.rng) is not None
        if ev[0] == "pytanie":
            return (bool(h.tab[ind(*ev[1])]) if gram else h.w_wierszu_2(ev[3], ev[1])) == ev[2]
        return bool(h.plansze(ev[1][None])[0]) == ev[2] and not getattr(h, "zepsuta", False)

    def _dodaj(s, ev):
        s.ev.append(ev)
        zyje = [s._zgodna(h, ev) for h in s.hip]
        s.odrz += [h.opis for h, z in zip(s.hip, zyje) if not z]
        s.hip = [h for h, z in zip(s.hip, zyje) if z]

    def _proponuj(s):
        s.wolan += 1
        user = "\n".join(s.linie) + ("\n\nJuż odrzucone hipotezy:\n" + "\n".join(dict.fromkeys(s.odrz[-40:])) if s.odrz else "") + "\n\nPodaj hipotezy."
        for o in s.wolaj(WSTEP + "\n\n" + ROLA_ELIM, user, S_ELIM)["hipotezy"][:s.K]:
            try:
                h = hipoteza(o)
            except Exception:  # nieczytelna albo niedozwolona hipoteza: pomijam i liczę
                s.nieczytelne += 1
                continue
            if h.opis in s.odrz or h.opis in [x.opis for x in s.hip]:
                continue
            if all(s._zgodna(h, ev) for ev in s.ev):
                s.hip.append(h)
            else:
                s.odrz.append(h.opis)

    def akcja(s, e):
        if e is not s.e or not s.ev:
            if e is not s.e:
                s.e, s.runda = e, s.runda + 1
            s.linie.append(f"Runda {s.runda}. Przykład (wiersz 1): {wiersz(e)}")
            s._dodaj(("przyklad", e))
        if s.czeka:
            s.linie.append(s.czeka)
            s.czeka = None
        for _ in range(2):
            if not s.hip and s.wolan < s.limit:
                s._proponuj()
        kand = [x for x in ((B.wypelnienie(h.tab, h.z, e, s.rng) if h.z >= 0 else h.wypelnij(e, s.rng)) for h in s.hip[:16]) if x is not None]
        s.ost = dict(hipotezy=[h.opis for h in s.hip], odrzuconych=len(s.odrz), wolan_w_epoce=s.wolan)
        if not kand:
            s.ost["szansa"] = None
            if s.slepy == "pytanie":  # brak pomysłu: pytanie o losową trójkę mówi więcej niż losowa plansza (która prawie zawsze daje NIE)
                return "pytanie", s.rng.permutation(N)[:3]
            return "gotowe", s.rng.permutation(N)[:6].reshape(2, 3)
        pf = np.array([np.mean([h.plansze(np.vstack([e, k])[None])[0] for h in s.hip]) for k in kand])
        gram = [h for h in s.hip if h.z >= 0]
        if pf.max() >= s.tau or len(gram) < 2:
            s.ost["szansa"] = float(pf.max())
            return "gotowe", kand[int(np.argmax(pf))]
        pyt = np.concatenate([B.QTR[s.rng.integers(len(B.QTR), size=400)]] + [ind(k[:, 0], k[:, 1], k[:, 2]) for k in kand])
        pyt = pyt[B.D3[pyt]]
        pq = np.mean([h.tab[pyt] for h in gram], 0)
        hq, hf = h2(pq), h2(pf) + 1e-6 * pf
        if hq.max() > hf.max() + 1e-3:
            s.ost["szansa"] = float(pq[int(np.argmax(hq))])
            return "pytanie", B.TR[pyt[int(np.argmax(hq))]]
        s.ost["szansa"] = float(pf[int(np.argmax(hf))])
        return "gotowe", kand[int(np.argmax(hf))]

    def wynik(s, rodzaj, co, lampa):
        s.nr, s.ruchow = s.nr + 1, s.ruchow + 1
        s.linie.append(ruch_txt(s.nr, rodzaj, co, lampa))
        if rodzaj == "gotowe":
            s.seria = s.seria + 1 if lampa else 0
        s._dodaj((rodzaj, np.vstack([s.e, co]) if rodzaj == "gotowe" else co, bool(lampa), s.e))
        if s.seria == Z_RZEDU or s.ruchow >= BUDZET:
            s.seria = 0
            s._epoka()


UCZNIOWIE = {"WYCZERPUJACY": lambda **k: ZnawcaK(tryb="wycz", rng=k["rng"]), "BAYES_MAP": lambda **k: ZnawcaK(tryb="map", rng=k["rng"]),
             "BAYES_EIG": lambda **k: ZnawcaK(tryb="eig", tau=k["tau_b"], eps=k["eps"], rng=k["rng"]), "LLM_GOLY": lambda **k: LlmGoly(), "LLM_ELIM": lambda **k: LlmElim(rng=k["rng"], tau=k["tau_e"], limit=k.get("limit", 15), slepy=k.get("slepy", "proba"))}
Z_MODELEM = ("LLM_GOLY", "LLM_ELIM")


# ---------- sesja ----------
def sesja(uczen, prawa, seed, naucz, P, budzet=BUDZET):
    """Jak w wersji 0b; do tego wiadomość nauczyciela na początku każdej rundy i pełny dziennik ruchów (hipotezy i przewidywania ucznia)."""
    wyn, stare = [], None
    for nr, prawo in enumerate(prawa):
        n_got, seria, do_kryt, pytan, trafien, persew, niewaz, ruchy, t0, w0, n0 = 0, 0, None, 0, 0, 0, 0, [], time.time(), len(getattr(uczen, "wyw", [])), len(naucz.wyw)
        e = E.przyklad(prawo, seed, nr, 0)
        msg = naucz.wiadomosc(nr, 0, prawo, P)
        for ruch in range(1, budzet + 1):
            if msg:
                uczen.wiadomosc(*msg)
            rodzaj, co = uczen.akcja(e)
            lampa = None
            if rodzaj == "pytanie":
                lampa, pytan = bool(prawo.rzedy(co[None], e)[0]), pytan + 1
            elif rodzaj == "gotowe":
                pl = np.vstack([e, co])[None]
                lampa = bool(prawo.plansze(pl)[0])
                persew += int(not lampa and stare is not None and bool(stare.plansze(pl)[0]))
                seria, trafien, n_got = (seria + 1 if lampa else 0), trafien + lampa, n_got + 1
            else:
                niewaz, seria = niewaz + 1, 0
            uczen.wynik(rodzaj, co, bool(lampa))
            ruchy.append(dict(ruch=ruch, rodzaj=rodzaj, klocki=None if co is None else [NAZWY[int(x)] for x in np.ravel(co)], lampa=lampa, wiadomosc=msg[2] if msg else None, **getattr(uczen, "ost", {})))
            msg = None
            if seria == Z_RZEDU:
                do_kryt = ruch
                break
            if rodzaj == "gotowe":
                e = E.przyklad(prawo, seed, nr, n_got)
                msg = naucz.wiadomosc(nr, n_got, prawo, P)
        wyw = getattr(uczen, "wyw", [])[w0:] + naucz.wyw[n0:]
        wyn.append(dict(prawo=prawo.opis, proby_do_kryterium=do_kryt, pole=0.0 if do_kryt is None else (budzet - do_kryt + 1) / budzet, pytan=pytan, trafien=trafien, prob_gotowe=n_got, perseweracje=persew,
                        niewazne=niewaz, czas_s=round(time.time() - t0, 1), wywolan=len(wyw), wywolan_nowych=sum(not w["z_pamieci"] for w in wyw), usd=sum(w["usd"] for w in wyw),
                        tokeny_we=sum(w["we"] for w in wyw), tokeny_wy=sum(w["wy"] for w in wyw), s_modelu=sum(w["s"] for w in wyw), ruchy=ruchy))
        stare = prawo
    return wyn


def uklad(seed, n=1, n_plus=1):
    """Na ziarno: n praw A na każdą głębokość (zakres losowy) + n_plus praw G⁺; do każdego prawo B (grywalne, głębokość ≤ 2, inne niż A)."""
    P, rng, out = przestrzen(), np.random.default_rng([seed, 199]), []
    da = lambda h: P.prawo(h).przyklad(np.random.default_rng([seed, 98, int(h)])) is not None
    for g in (1, 2, 3):
        kom, wz = np.flatnonzero(P.g == g), []
        while len(wz) < n:
            h = int(rng.choice(kom))
            if h not in wz and da(h):
                wz.append(h)
        out += [("G", h) for h in wz]
    out += [("G+", int(i)) for i in rng.choice(len(B.G_PLUS_B), n_plus, replace=False)]
    pary = []
    for skad, a in out:
        while True:
            b = int(rng.integers(P.n12))
            if (skad == "G+" or b != a) and da(b):
                break
        pary.append((skad, a, b))
    return pary


WARSTWY = ("T0", "T1", "T2", "T3a", "T3b", "T4")
_W = {}


def warstwy(rot):
    """(etykiety, indeks pokrycia, indeks pokrycia po samych literałach) dla rotacji rot: rodzina testowa T4 = RODZINY[rot], walidacyjna następna. Podział stały (seed 0) —
    ten sam dla wszystkich uczniów i dla „mózgu” z etapu 3, który na „trening” będzie uczony."""
    if rot not in _W:
        P, et = przestrzen(), B.podzial(przestrzen(), rot=rot, rodziny=RODZINY)
        _W[rot] = et, B.indeks_pokrycia(P, et), B.indeks_pokrycia(P, et, trojki=False)
    return _W[rot]


def uklad_warstwy(seed, n_plus=1):
    """Na ziarno: po jednym prawie A z każdej warstwy T0–T4 (rotacja rodzin: seed % 7) + n_plus praw G⁺; prawo B zawsze z treningu (T0).
    Żeby warstwa różniła się od treningu JEDNĄ rzeczą: T4 losowane z głębokości ≤ 2, T3b tylko z praw, których każda część wystąpiła w treningu (pokrycie > 0), T2 tylko z praw, których każdy literał wystąpił w treningu."""
    P, rng = przestrzen(), np.random.default_rng([seed, 211])
    et, ip, il = warstwy(seed % len(RODZINY))
    da = lambda h: P.prawo(h).przyklad(np.random.default_rng([seed, 98, int(h)])) is not None
    kod = dict(T0="trening", T1="T1", T2="T2", T3a="T3a", T3b="T3b", T4="T4")
    pula = {w: (et == B.ETYKIETY.index(kod[w])) & {"T4": P.g <= 2, "T3b": ip > 0, "T2": il > 0}.get(w, True) for w in WARSTWY}

    def los(kom, nie=-1):
        while True:
            h = int(rng.choice(kom))
            if h != nie and da(h):
                return h
    out = [(w, los(np.flatnonzero(pula[w]))) for w in WARSTWY] + [("G+", int(i)) for i in rng.choice(len(B.G_PLUS_B), n_plus, replace=False)]
    tren = np.flatnonzero(pula["T0"])
    return [(w, a, los(tren, a if w != "G+" else -1)) for w, a in out]


def zadanie(arg):
    tag, seed, nr, skad, a, b, nazwa, kanal, ust = arg
    ust = dict(ust)
    bez_b = ust.pop("bez_b", False)
    f = OUT / f"{tag}_{nazwa}_{kanal}_s{seed}_p{nr}.json"
    if f.exists():
        return f.name, 0.0
    P = przestrzen()
    A = P.prawo(a) if skad != "G+" else B.G_PLUS_B[a]
    u = UCZNIOWIE[nazwa](rng=np.random.default_rng([seed, nr, 5]), **ust)
    naucz = Nauczyciel(kanal, seed * 1000 + nr, ukryty=ust.get("ukryty"))
    t0 = time.time()
    w = sesja(u, [A] if bez_b else [A, P.prawo(b)], seed * 1000 + nr, naucz, P)
    w += [dict(w[0], prawo=None, ruchy=[], usd=0.0, s_modelu=0.0)] if bez_b else []
    o = dict(tag=tag, seed=seed, para=nr, skad=skad, a=a, b=b, uczen=nazwa, kanal=kanal, ustawienia=ust, gleb=int(P.g[a]) if skad != "G+" else None, zakres=int(P.z[a]) if skad != "G+" else None,
             **(dict(rot=seed % len(RODZINY), rodzina_T4=RODZINY[seed % len(RODZINY)], pokrycie=int(warstwy(seed % len(RODZINY))[1][a]), pokrycie_lit=int(warstwy(seed % len(RODZINY))[2][a])) if skad in WARSTWY else {}),
             model=MODEL if nazwa in Z_MODELEM or kanal == "tekst" else None, effort=EFFORT, zapytania=skrot_zapytan(), A=w[0], B=w[1], od_nowa=getattr(u, "od_nowa", None), czas_s=round(time.time() - t0, 1))
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = f.with_suffix(f".tmp{os.getpid()}")
    tmp.write_text(json.dumps(o, ensure_ascii=False))
    tmp.replace(f)
    return f.name, o["A"]["usd"] + o["B"]["usd"]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("etap", choices=["generator", "bieg"])
    ap.add_argument("--seeds", default="100,101")
    ap.add_argument("--n", type=int, default=1)
    ap.add_argument("--n_plus", type=int, default=1)
    ap.add_argument("--warstwy", type=int, default=0, help="1 = układ warstwowy: po jednym prawie z T0, T1, T2, T3a, T3b, T4 + G⁺ na ziarno")
    ap.add_argument("--tag", default="pilot")
    ap.add_argument("--warunki", default="LLM_ELIM:brak", help="lista uczeń:kanał po przecinku")
    ap.add_argument("--tau_b", type=float, default=0.34)
    ap.add_argument("--tau_e", type=float, default=0.5)
    ap.add_argument("--eps", type=float, default=0.05)
    ap.add_argument("--ukryty", default=None)
    ap.add_argument("--limit", type=int, default=None, help="ile wywołań modelu na prawo (LLM_ELIM); domyślnie 15")
    ap.add_argument("--slepy", default=None, choices=["proba", "pytanie"], help="co robi LLM_ELIM bez pomysłu (domyślnie: losowa próba)")
    ap.add_argument("--bez_b", type=int, default=0, help="1 = tylko prawo A")
    ap.add_argument("--tylko", default=None, help="tylko te warstwy, np. G+,T4,T0 (numery par jak w pełnym układzie)")
    ap.add_argument("-P", type=int, default=8)
    a = ap.parse_args()
    przestrzen()
    if a.etap == "generator":
        (LOGI / "generator_b12.json").write_text(json.dumps(E.test_generatora(), ensure_ascii=False, indent=1))
    else:
        ust = dict(tau_b=a.tau_b, tau_e=a.tau_e, eps=a.eps, **({"ukryty": a.ukryty} if a.ukryty else {}), **({"limit": a.limit} if a.limit else {}), **({"slepy": a.slepy} if a.slepy else {}), **({"bez_b": True} if a.bez_b else {}))
        zad = [(a.tag, int(s), nr, skad, x, y, w.split(":")[0], w.split(":")[1], ust) for s in a.seeds.split(",") for nr, (skad, x, y) in enumerate(uklad_warstwy(int(s), a.n_plus) if a.warstwy else uklad(int(s), a.n, a.n_plus)) for w in a.warunki.split(",") if not a.tylko or skad in a.tylko.split(",")]
        usd = 0.0
        with Pool(a.P) as pool:
            for nazwa, u in pool.imap_unordered(zadanie, zad):
                usd += u
                print("koniec", nazwa, f"{u:.3f} USD", flush=True)
        print(f"koniec biegu {a.tag}: {len(zad)} sesji, {usd:.2f} USD", flush=True)
