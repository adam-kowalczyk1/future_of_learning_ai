"""E23, pilot: co się zmieniło: kamera, ramię, przedmiot czy fizyka? (i kombinacje)
Robot pamięta dzieciństwo w stałym świecie (własne zdjęcia końcówki, własne pomiary klocka, własny model ruchu i rozkład własnych pomyłek). W nowej sytuacji:
  1. patrzy na końcówkę w 10 pozycjach (0 pchnięć) → kamera? ramię?   2. poprawia kalibrację i skalę poleceń   3. mierzy przedmiot → przedmiot?   4. robi 10 pchnięć → fizyka?
Progi z własnego dzieciństwa (97,5%), nie z prawdy. Prawda tylko do oceny.  python scripts/E23_zmiany.py [--n 12] [--bez]"""
import argparse
import json
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E23 as V  # noqa: E402
import E22_niepewnosc as N  # noqa: E402
from E21 import *  # noqa: E402,F401,F403
from src.learning import samokalibracja as SK_  # noqa: E402

G, T, E9, O = V.G, V.T, V.E9, V.O
RODZ = ("kamera", "ramię", "przedmiot", "fizyka")
WARUNKI = [(), ("kamera",), ("ramię",), ("przedmiot",), ("fizyka",), ("kamera", "ramię"), ("kamera", "przedmiot"), ("kamera", "fizyka"), ("ramię", "fizyka"), ("przedmiot", "fizyka"), RODZ]


def stat(e, X):
    """Dwie miary na serii pchnięć: zwykła wielkość pomyłki i stałe „ściąganie” w jedną stronę stołu. e: wybielone pomyłki [n, 3]"""
    c, s = X[:, 2], X[:, 3]; sw = np.column_stack([e[:, 0] * c - e[:, 1] * s, e[:, 0] * s + e[:, 1] * c])
    return np.array([np.minimum(e ** 2, 16).mean(), np.linalg.norm(np.clip(sw, -4, 4).mean(0))])


def main(n, bez, seed=140, kam="gora", ile=10):
    torch.set_num_threads(1)
    X, Y, *_ = V.zycie_oczy("S1 stały świat", seed, 1000, "V1", kam)
    m = G.Osie(0); Pz = G.Przeszlosc(X, Y); m.ucz(Pz); S = N.Samowiedza(m, X, Y)
    ez = S.e / m.P.sk; B = np.array([stat(ez[i : i + ile], X[i : i + ile]) for i in range(0, 1000 - ile, ile)]); prog = np.quantile(B, 0.975, 0)
    tlo = V.puste(kam, 140); w0, _ = V.swiat(np.zeros(6), 1); c0 = V.kamera(V.PR, kam, droga=w0._droga); wz = SK_.Wzorzec(c0, kam, w0); o1 = V.Wzrok("V1", c0, tlo)
    D = []  # własne pomiary znanego klocka: rozmiar i barwa
    for i in range(60):
        w0.reset(); x = c0.zdjecie(w0); e = o1(x)
        if e:
            D.append([*e["half"], *W_barwa(x, e["maska"])])
    D = np.array(D); mD, sD = np.median(D, 0), np.maximum(1.5 * np.abs(D - np.median(D, 0)).mean(0), [3e-4, 3e-4, 0.02, 0.02])
    K = []
    for _ in range(30):  # własny rozkład fałszywych odczytów samokalibracji w niezmienionym stanowisku
        w0.reset(); q = wz.ocen(V.kamera(V.PR, kam, {}, 500 + len(K), w0._droga), w0); K.append([miara_kam(c0, q), abs(q["naped"])])
    pk = np.maximum(np.quantile(K, 0.975, 0) * 2, [0.5, 0.02])
    out = []
    for iw, war in enumerate(WARUNKI):
        for r in range(n):
            g = np.random.default_rng([seed, 237, iw, r]); u, wk, rgb = np.zeros(6), {}, V.K.KLOCEK_RGB
            if "kamera" in war:
                wk.update(przes_mm=tuple(g.uniform(2, 5, 3) * g.choice([-1, 1], 3)), obrot_deg=tuple(g.uniform(0.2, 0.6, 3) * g.choice([-1, 1], 3)))
            if "ramię" in war:
                u[V.G.DR] = g.choice([-1, 1]) * g.uniform(0.4, 1.0)
            if "fizyka" in war:
                a = g.uniform(0, 6.283); u[0], u[1] = 0.8 * np.cos(a), 0.8 * np.sin(a)
            if "przedmiot" in war:
                u[V.G.DL] = g.choice([-1, 1]) * g.uniform(0.6, 1)
            w, k = V.swiat(u, 995_000_000 + 1000 * iw + r); w.reset(); c = V.kamera(k, kam, wk, 900 + r, w._droga); w.oczy(V.Wzrok("V1", c, tlo))
            o = dict(zmiana=list(war), naprawde=dict(droga=float(w._droga), dlugosc=float(k.half[0] * 1e3)))
            fl = dict.fromkeys(RODZ, False)
            if not bez:
                q = wz.popraw(c, w)
                if q is None:
                    fl["kamera"] = None
                else:
                    o["pomiar"] = dict(mapa_mm=miara_kam(c0, q), naped=q["naped"]); fl["kamera"] = o["pomiar"]["mapa_mm"] > pk[0]; fl["ramię"] = abs(q["naped"]) > pk[1]
                    if fl["ramię"]:
                        w.skala_polecen = 1 / (1 + q["naped"])
            E, XX, pol = [], [], T.E15.Cwicz(None, k, w, g, "los"); P_ = []
            while len(E) < ile:
                q = pol.krok()
                if w.ost is not None:
                    P_.append([*w.ost["half"], *W_barwa(w.obraz, w.ost["maska"])])
                if q is not None:
                    XX.append(q[0]); E.append((q[1] / V.SK - m.baza(q[0][None])[0]) / m.P.sk)
            P_ = np.array(P_); fl["przedmiot"] = bool(len(P_) == 0 or (np.abs(np.median(P_, 0) - mD) > 4 * sD).any())
            st = stat(np.array(E), np.array(XX)); fl["fizyka"] = bool((st > prog).any())
            o.update(wniosek={a: (None if b is None else bool(b)) for a, b in fl.items()}, stat=st.tolist(), prog=prog.tolist(), brak=w.brak, klatek=w.klatek); out.append(o)
        q = [x for x in out if x["zmiana"] == list(war)]
        print(f"{'+'.join(war) or 'nic':34s}", {a: f"{np.mean([bool(x['wniosek'][a]) for x in q]):.2f}" for a in RODZ}, "wszystko trafnie %.2f" % np.mean([all(bool(x["wniosek"][a]) == (a in war) for a in RODZ) for x in q]), "nie widzi %d/%d" % (sum(x["brak"] for x in q), sum(x["klatek"] for x in q)), flush=True)
    (V.OUT / "pilot" / f"zmiany{'_bez' if bez else ''}.json").write_text(json.dumps(dict(progi=dict(fizyka=prog.tolist(), kamera=pk.tolist()), wyniki=out), ensure_ascii=False))


def W_barwa(x, m):
    b = V.W.barwa(x)[0][m]; return np.median(b, 0)


def miara_kam(c0, q):
    """O ile milimetrów przesunęła się mapa stołu według samokalibracji."""
    z = np.array([[x, y, 0.0] for x in (-0.1, 0, 0.1) for y in (-0.24, -0.15)]); c, R, f = c0.kal; a = c0.rzut_kal(z)
    c0.kal = (c + 1e-3 * q["kamera"][:3], R @ cv2.Rodrigues(np.radians(q["kamera"][3:]))[0], f); b = c0.rzut_kal(z); c0.kal = (c, R, f)
    h = lambda p: cv2.perspectiveTransform(p[None].astype(np.float64), c0.H_kal)[0]
    return float(np.linalg.norm(h(a) - h(b), axis=1).mean() * 1e3)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--n", type=int, default=12); ap.add_argument("--bez", action="store_true"); a = ap.parse_args()
    t0 = time.time(); main(a.n, a.bez); print(f"{time.time() - t0:.0f} s")
