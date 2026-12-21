"""E30 część D: serwo rozebrane na operacje. Idealny pomiar punktu (bez śledzenia), ta sama pętla, cele i budżet; każdy wariant różni się JEDNĄ operacją.
Bez treningu sieci: modele W5c są zamrożone (E28), uczy się tylko filtr liniowy serwa.
  B        pełne serwo z E29
  Bzap     bez zapominania (q = 0)
  Bjedn    jednostki lokalne: każdy kanał zna tylko własną niepewność (przekątna P), wspólna jest jedynie suma przewidywań i niepewności
  Bhebb    jak Bjedn, ale bez wspólnej sumy: każdy kanał tłumaczy cały skutek sam
  Bzamr    6 ruchów próbnych, potem koniec uczenia
  Bbezp    bez ruchów próbnych: losowy Jakobian na start (o typowej wielkości), uczenie w działaniu
  Bslepe   uczy się z obserwacji, ale błąd do celu liczy z własnego przewidywania, a nie z tego, co widzi
  Wabs     zamrożony W5c w tym samym regulatorze, cel względem przewidzianego położenia bezwzględnego (stały błąd zostaje)
  Wkot     zamrożony W5c zakotwiczony: używana tylko różnica przewidywań (Jakobian modelu)
  Wkotu    Wkot + filtr serwa uczący się poprawki do Jakobianu modelu (bez ruchów próbnych)
  python e30_serwo.py ROBOT KATALOG WARIANT[,WARIANT...] [OKRESY]"""
import json
import pickle
import sys
import time

import numpy as np

import e30 as P

E, V, I6 = P.E, P.V, np.eye(6)


class Bzap(E.UB):
    def obserwuj(s, u0, e, c, cn, u, e2, g, pred): s.np_ += 1; (s._ucz_r2(cn - c, u - u0, 0.0) if np.abs(cn - c).max() > 1e-6 else None)

    def _ucz_r2(s, a, d, q):
        q0 = E.HP["q"]; E.HP["q"] = q; s._ucz_r(a, d); E.HP["q"] = q0


class Bjedn(E.UB):
    def _ucz_r(s, a, d): super()._ucz_r(a, d); s.P = np.diag(np.diag(s.P))


class Bhebb(E.UB):
    def _ucz_r(s, a, d):
        p = np.diag(s.P) + E.HP["q"]; K = p * a / (a * p * a + E.HP["r"]); s.Rm = s.Rm + (d[:, None] - s.Rm * a) * K; s.P = np.diag(p * (1 - K * a))


class Bzamr(E.UB):
    def obserwuj(s, u0, e, c, cn, u, e2, g, pred):
        if s.np_ < 6:
            super().obserwuj(u0, e, c, cn, u, e2, g, pred)


class Bbezp(E.UB):
    def __init__(s, *a, **k): super().__init__(*a, **k); s.Rm, s.np_ = np.random.default_rng([s.seed, 3097]).normal(size=(2, 6)) * 150.0, 6


class Bslepe(E.UB):
    def nowy_cel(s, u, g): super().nowy_cel(u, g); s.uw = u.copy()

    def ruch(s, u, e, c, g):
        cn, pr = super().ruch(s.uw, e, c, g); return cn, pr

    def obserwuj(s, u0, e, c, cn, u, e2, g, pred):
        s.uw = u.copy() if s.np_ < 6 else s.uw + s.Rm @ (cn - c); super().obserwuj(u0, e, c, cn, u, e2, g, pred)


class Wkot(E.UB):
    abs_, uczy = False, False

    def __init__(s, MOD, k, seed): super().__init__(MOD, k, seed); s.A, s.M, s.np_ = MOD["mapa"], MOD["M"]["W5c_wyr"] if "W5c_wyr" in MOD["M"] else MOD["M"]["W5c"], 6

    def jak(s, u, e, c):
        h = 0.05; F = E.UA.baza(s, u, e, np.vstack([c + h * I6, c - h * I6, c[None]])); return ((F[:6] - F[6:12]) / (2 * h)).T, F[12] - u

    def ruch(s, u, e, c, g):
        J, z = s.jak(u, e, c); R0 = s.Rm; s.Rm = R0 + J; cel = g - z if s.abs_ else g
        try:
            return super().ruch(u, e, c, cel)
        finally:
            s.Rm = R0

    def obserwuj(s, u0, e, c, cn, u, e2, g, pred):
        if s.uczy:
            J, _ = s.jak(u0, e, c); super().obserwuj(u0, e, c, cn, u - J @ (cn - c), e2, g, pred)


class Wabs(Wkot): abs_ = True


class Wkotu(Wkot): uczy = True


WAR = dict(B=E.UB, Bzap=Bzap, Bjedn=Bjedn, Bhebb=Bhebb, Bzamr=Bzamr, Bbezp=Bbezp, Bslepe=Bslepe, Wabs=Wabs, Wkot=Wkot, Wkotu=Wkotu)


def bieg(s, kat, war, okresy=5):
    O = P.R / kat; O.mkdir(parents=True, exist_ok=True); mp = f"logs/E28/e285/pakietA/modele_s{s}.pkl" if s >= 224 else f"logs/E28/e285/modele/s{s}.pkl"; MOD = pickle.load(open(P.R / mp, "rb")); sw = None
    try:
        for w in war:
            f = O / f"s{s}_{w}.json"
            if f.exists():
                continue
            sw = sw or E.Sw(s, 3096); ok, _ = E.swiaty(s); ucz = WAR[w](MOD, sw.k, s); t = time.time(); W = []
            for oi in range(okresy):
                sw.ustaw(ok[oi][1]); W.append(dict(nazwa=ok[oi][0], cele=P.okres(sw, ucz, oi, "ideal", E.OKR)))
            f.with_suffix(".tmp").write_text(json.dumps(dict(okresy=W))); f.with_suffix(".tmp").replace(f)
            print(s, w, [sum(c["trafiony"] for c in o["cele"]) for o in W], round(time.time() - t), "s", flush=True)
    finally:
        if sw:
            sw.w.zamknij()


if __name__ == "__main__":
    bieg(int(sys.argv[1]), sys.argv[2], sys.argv[3].split(",") if sys.argv[3] != "wszystkie" else list(WAR), *[int(x) for x in sys.argv[4:]])
