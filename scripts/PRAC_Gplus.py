"""Analiza dodatkowa „Pracownia G⁺: dwa rodzaje zera” (skill, eksperymenty.md): czy uczniowie z modelem językowym w ogóle proponowali prawa spoza gramatyki i co się z nimi stało.
Odtwarza sesje G⁺ z pamięci odpowiedzi modelu (PRAC_BUDZET=0: żadnego nowego wywołania), porównuje ruchy z zapisanymi i zbiera WSZYSTKIE propozycje, także odrzucone od razu.
Wynik: logs/PRAC/gplus_analiza.json (sesje z Iteracji 106 i 106b; działa tylko na kodzie sprzed naprawy G⁺, bo potem zmienił się opis gry dla modelu) albo, z argumentem gplus2, logs/PRAC/gplus2_analiza.json. Tylko prawo A (z G⁺)."""
import json
import os
import sys
from pathlib import Path

os.environ["PRAC_BUDZET"], os.environ["PRAC_LICZNIK"] = "0", "/dev/null"
sys.path[:0] = [str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parent)]
import numpy as np  # noqa: E402

import PRAC_E1 as M  # noqa: E402
from src.sim.pracownia import N, TR, TYPY  # noqa: E402

M.wydano = lambda: 1.0  # bezpiecznik: każde wywołanie spoza pamięci kończy się błędem
B = M.B


class Dziennik(M.LlmElim):
    def __init__(s, **k):
        s.log = []
        super().__init__(**k)

    def _proponuj(s):
        s.wolan += 1
        user = "\n".join(s.linie) + ("\n\nJuż odrzucone hipotezy:\n" + "\n".join(dict.fromkeys(s.odrz[-40:])) if s.odrz else "") + "\n\nPodaj hipotezy."
        for o in s.wolaj(M.WSTEP + "\n\n" + M.ROLA_ELIM, user, M.S_ELIM)["hipotezy"][:s.K]:
            r = dict(ruch=s.ruchow + 1, python=o["forma"] == "python", tekst=o["python"] if o["forma"] == "python" else None, los=None)
            s.log.append(r)
            try:
                h = M.hipoteza(o)
            except Exception as e:
                s.nieczytelne += 1
                r["los"] = f"nieczytelna: {type(e).__name__}: {str(e)[:60]}"
                continue
            r["opis"] = h.opis
            if h.opis in s.odrz or h.opis in [x.opis for x in s.hip]:
                r["los"] = "powtórka"
            elif all(s._zgodna(h, ev) for ev in s.ev):
                s.hip.append(h)
                r.update(los="ocalała", h=h, probowana=0, odpadla=None)
            else:
                s.odrz.append(h.opis)
                r["los"] = "sprzeczna z historią"

    def _dodaj(s, ev):
        if ev[0] == "gotowe":
            for r in s.log:
                if r["los"] == "ocalała" and r["odpadla"] is None:
                    r["probowana"] += bool(r["h"].plansze(ev[1][None])[0])  # zagrana plansza spełniała tę hipotezę
        super()._dodaj(ev)
        zyje = {id(h) for h in s.hip}
        for r in s.log:
            if r["los"] == "ocalała" and r["odpadla"] is None and id(r["h"]) not in zyje:
                r["odpadla"] = s.ruchow


def plansze_prawdy(p, rng, n):
    """n losowych plansz spełniających prawo G⁺ (klocki mogą się powtarzać)."""
    out = []
    grupy = [np.flatnonzero(TYPY[:, p.a] == v) for v in range(TYPY[:, p.a].max() + 1)]
    while len(out) < n:
        b = rng.integers(N, size=(3, 3))
        w = TYPY[b[0], p.a]
        for k in range(3):
            if p.rodzaj == "LUSTRO_KOL":
                b[2, k] = rng.choice(grupy[w[k]])
                b[1, k] = rng.choice(np.flatnonzero(TYPY[:, p.a] != w[k]))
            else:
                b[1, k] = rng.choice(grupy[np.roll(w, p.d)[k]])
                b[2, k] = rng.choice(grupy[np.roll(w, 2 * p.d)[k]])
        out.append(b)
    out = np.array(out)
    assert p.plansze(out).all()
    return out


def porownaj(h, p, rng):
    """Hipoteza wobec prawdy: (równa, spełnia ją ułamek plansz prawdy, ułamek plansz hipotezy spełniających prawdę)."""
    pr = plansze_prawdy(p, rng, 1500)
    psute = pr.copy()
    i = np.arange(len(psute))
    psute[i, rng.integers(3, size=len(i)), rng.integers(3, size=len(i))] = rng.integers(N, size=len(i))
    los = rng.integers(N, size=(6000, 3, 3))
    X = np.concatenate([pr, psute, los])
    a, b = h.plansze(X), p.plansze(X)
    return bool((a == b).all()), float(a[:1500].mean()), float(b[a].mean()) if a.any() else None


def po_liniach(h, rng):
    """Czy hipoteza to ta sama reguła osobno w każdym wierszu (albo w każdej kolumnie) — czyli kształt praw z gramatyki. Zwraca "wiersz", "kolumna" albo None (łączy linie ze sobą)."""
    t = TR[rng.permutation(len(TR))[:2500]]
    for nazwa in ("wiersz", "kolumna"):
        zloz = (lambda a, b, c: np.stack([a, b, c], 1)) if nazwa == "wiersz" else (lambda a, b, c: np.stack([a, b, c], 2))
        f = h.plansze(zloz(t, t, t))
        ok, zle = t[f], t[~f]
        if len(ok) == 0 or len(zle) == 0:
            continue
        g = lambda z, n=1200: z[rng.integers(len(z), size=n)]
        tak, nie = h.plansze(zloz(g(ok), g(ok), g(ok))), [h.plansze(zloz(*(g(zle) if j == k else g(ok) for j in range(3)))) for k in range(3)]
        if tak.all() and not any(x.any() for x in nie):
            return nazwa
    return None


if __name__ == "__main__":
    P, wyn, rng = M.przestrzen(), [], np.random.default_rng(0)
    zad = [("gplus2", "LLM_ELIM", "brak", 10 ** 6)] if "gplus2" in sys.argv else [("main", "LLM_ELIM", k, 15) for k in ("brak", "slownik", "przemieszane")] + [("bezlim", "LLM_ELIM", "brak", 10 ** 6)]
    for tag, ucz, kan, limit in zad:
        for seed in range(12):
            nr, (skad, a, _) = 6, M.uklad_warstwy(seed)[6]
            assert skad == "G+"
            p, s0 = B.G_PLUS_B[a], json.loads((M.OUT / f"{tag}_{ucz}_{kan}_s{seed}_p{nr}.json").read_text())
            u = Dziennik(rng=np.random.default_rng([seed, nr, 5]), tau=1.0, limit=limit, **({"slepy": "pytanie"} if tag == "gplus2" else {}))
            try:
                w = M.sesja(u, [p], seed * 1000 + nr, M.Nauczyciel(kan, seed * 1000 + nr), P)[0]
            except RuntimeError:  # dwie sesje zadały naraz to samo pytanie i w pamięci została odpowiedź drugiej: odtworzenie się rozjeżdża, biorę zapis sesji (tylko hipotezy ocalałe)
                w = s0["A"]
                for r in u.log:
                    r.pop("h", None)
                u.log = [dict(ruch=r["ruch"], python=o.startswith("python: "), tekst=o[8:] if o.startswith("python: ") else None, opis=o, los="ocalała", probowana=None, odpadla=None)
                         for o, r in {o: r for r in reversed(w["ruchy"]) for o in r["hipotezy"]}.items()]
            zgodne = [(r["klocki"], r["lampa"], r["hipotezy"]) for r in w["ruchy"]] == [(r["klocki"], r["lampa"], r["hipotezy"]) for r in s0["A"]["ruchy"]]
            for r in u.log:
                h = r.pop("h", None)
                if r["python"]:
                    if h is None and "opis" in r:
                        h = M.HipPython(r["tekst"])
                    if h is not None:
                        r["rowna_prawdzie"], r["prawda_ja_spelnia"], r["jej_plansze_sa_prawda"] = porownaj(h, p, rng)
                        r["po_liniach"] = po_liniach(h, rng)
            wyn.append(dict(tag=tag, uczen=ucz, kanal=kan, seed=seed, prawo=p.opis, odtworzona_tak_samo=zgodne, ruchow=len(w["ruchy"]), trafien=w["trafien"], pytan=w["pytan"], propozycje=u.log))
            py = [r for r in u.log if r["python"]]
            print(tag, kan, seed, p.opis, "odtworzona", zgodne, "propozycji", len(u.log), "python", len(py), "nieczytelne", sum(str(r["los"]).startswith("niecz") for r in py), "ocalałe", sum(r["los"] == "ocalała" for r in py),
                  "łączące linie", sum("po_liniach" in r and r["po_liniach"] is None for r in py), "prawda", sum(bool(r.get("rowna_prawdzie")) for r in py), "trafień", w["trafien"], flush=True)
    (M.LOGI / ("gplus2_analiza.json" if "gplus2" in sys.argv else "gplus_analiza.json")).write_text(json.dumps(wyn, ensure_ascii=False, indent=1))
