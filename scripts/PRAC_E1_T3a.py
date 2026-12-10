"""Pracownia, etap 1 — pytanie użytkownika: czemu u BAYES_EIG T3a (0,74) wychodzi łatwiejsze niż T0 (0,63): łatwość praw, przypadek czy przeciek z generatora.
Darmowe (bez modelu językowego), eksploracyjne. Tylko prawo A, uczniowie BAYES_EIG i WYCZERPUJACY bez nauczyciela.
(a) NOWE prawa: ziarna 2000–2149, ten sam kod losowania co bieg główny (uklad_warstwy), po jednym prawie T0 i T3a na ziarno;
(b) TE SAME 24 prawa z biegu głównego, 10 nowych rozgrywek każde (inne przykłady).
Wynik: logs/PRAC/t3a.json (każda rozgrywka osobnym wierszem w logs/PRAC/t3a.jsonl, bieg wznawialny)."""
import json
import sys
from multiprocessing import Pool

import numpy as np

import PRAC_E1 as M

PLIK = M.LOGI / "t3a.jsonl"


def graj(x):
    czesc, w, seed, h, ucz, nr = x
    P = M.przestrzen()
    u = M.UCZNIOWIE[ucz](rng=np.random.default_rng([nr, 5]), tau_b=0.34, tau_e=1.0, eps=0.0003)
    o = M.sesja(u, [P.prawo(h)], nr, M.Nauczyciel("brak", nr), P)[0]
    return dict(czesc=czesc, warstwa=w, seed=seed, h=h, uczen=ucz, nr=nr, zakres=int(P.z[h]), forma=int(P.f[h]), pole=o["pole"], kryterium=o["proby_do_kryterium"], pierwsza=bool(o["ruchy"][0]["lampa"]) if o["ruchy"][0]["rodzaj"] == "gotowe" else None, pytan=o["pytan"])


if __name__ == "__main__":
    M.przestrzen()
    zad = []
    for s in list(range(12)) + list(range(2000, 2150)):
        for i, (w, a, _) in enumerate(M.uklad_warstwy(s)):
            if w in ("T0", "T3a"):
                for u in ("BAYES_EIG", "WYCZERPUJACY"):
                    zad += [("a", w, s, a, u, 10 ** 6 + s * 100 + i)] if s >= 2000 else [("b", w, s, a, u, 2 * 10 ** 6 + s * 1000 + i * 100 + r) for r in range(10)]
    got = {(d["czesc"], d["h"], d["uczen"], d["nr"]) for d in map(json.loads, PLIK.read_text().splitlines())} if PLIK.exists() else set()
    zad = [z for z in zad if (z[0], z[3], z[4], z[5]) not in got]
    print(len(zad), "rozgrywek do policzenia", flush=True)
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 3) as pool, PLIK.open("a") as f:
        for d in pool.imap_unordered(graj, zad):
            f.write(json.dumps(d) + "\n"), f.flush()
    print("koniec")
