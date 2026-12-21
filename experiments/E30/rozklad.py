"""E30 część C (opisowa, bez treningu): co dokładnie serwo wie, a czego nie wie model świata. Istniejące, zamrożone modele W5c z E28/E29.
Prawda (przesunięcia punktu z symulatora) służy tylko do oceny. Dla 20 póz na świat (dom + 4 zmiany):
  zero    przesunięcie przewidywane przez W5c dla ruchu zerowego (powinno być 0)
  J*      prawdziwy lokalny Jakobian; Jw Jakobian ukryty w W5c; Js Jakobian z 6 prób po 0,15 (jak serwo)
  ro      najgorszy współczynnik skracania błędu jednym krokiem: ||I - J* K||, K = tłumiona odwrotność z oszacowania; < 1 = błąd maleje w każdą stronę
  dryf    względna zmiana J* przy oddaleniu pozy o r
  python rozklad.py ROBOT KATALOG"""
import json
import pickle
import sys
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / "experiments/E29"))
import e29 as E  # noqa: E402

V = E.V; N = 20; I6 = np.eye(6)


def jak(f, h=0.05):
    return np.stack([(f(h * I6[i]) - f(-h * I6[i])) / (2 * h) for i in range(6)], 1)


def odw(J): return J.T @ np.linalg.inv(J @ J.T + 100.0 * np.eye(2))


def bieg(s):
    mp = f"logs/E28/e285/pakietA/modele_s{s}.pkl" if s >= 224 else f"logs/E28/e285/modele/s{s}.pkl"; M = pickle.load(open(R / mp, "rb")); sw = E.Sw(s, 3095); ok, _ = E.swiaty(s); W = []
    try:
        A = E.UA(M, sw.k, s)
        for nm, swiat in ok[:5]:
            sw.ustaw(swiat); r = np.random.default_rng([s, 3095])
            for gi in range(N):
                c0, g, nowe = E.cel(sw, 60, gi); o = sw.reset(c0); u, _ = sw.punkt(); e = o["enkodery"].astype(float); m0, _ = sw.tele(c0)
                praw = lambda a: sw.tele(c0 + a)[0] - m0; w5 = lambda a: A.przew(u, e, c0, (c0 + a)[None])[0] - u
                Jp, Jw, z = jak(praw), jak(w5), w5(np.zeros(6)); Js = np.stack([praw(0.15 * (-1 if c0[i] > 0 else 1) * I6[i]) / (0.15 * (-1 if c0[i] > 0 else 1)) for i in range(6)], 1)
                kr = []
                for L in (0.05, 0.1, 0.2, 0.4):
                    a = r.normal(size=6); a *= L / np.abs(a).max(); d = praw(a); kr.append([L, float(np.linalg.norm(d)), float(np.linalg.norm(w5(a) - d)), float(np.linalg.norm(w5(a) - z - d)), float(np.linalg.norm(Js @ a - d))])
                dr = []
                for L in (0.1, 0.2, 0.4):
                    a = r.normal(size=6); a *= L / np.abs(a).max(); J2 = jak(lambda b: sw.tele(c0 + a + b)[0]); dr.append([L, float(np.linalg.norm(J2 - Jp) / np.linalg.norm(Jp))])
                ro = lambda J: float(np.linalg.norm(np.eye(2) - Jp @ odw(J), 2)); ek = lambda J: float(np.linalg.norm(J - Jp) / np.linalg.norm(Jp))
                W.append(dict(swiat=nm, nowe=int(nowe), zero=float(np.linalg.norm(z)), ro_w5=ro(Jw), ro_s=ro(Js), ro_p=ro(Jp), blad_Jw=ek(Jw), blad_Js=ek(Js), ruchy=kr, dryf=dr))
    finally:
        sw.w.zamknij()
    return W


if __name__ == "__main__":
    O = R / sys.argv[2]; O.mkdir(parents=True, exist_ok=True); s = int(sys.argv[1]); json.dump(bieg(s), open(O / f"s{s}.json", "w")); print(s, "koniec", flush=True)
