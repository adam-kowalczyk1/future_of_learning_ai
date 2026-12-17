"""E26.1B (PREREG Iteracja 129): czy porażka przy podnoszeniu to brak doświadczenia, czy budowa modelu? Nauka wyłącznie na zapisanych życiach robota 144 (oba, razem 2000 ruchów). Bez etapu 2.
  python scripts/E26_1B.py egzamin | nauka | ocena | proba   [--kat logs/E26/1B] [--kroki 4000]"""
import argparse
import collections
import json
import pickle
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import torch

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
import E26_dane as D  # noqa: E402
import E26_etap1 as E  # noqa: E402
from src.learning import ruch_skladany as K  # noqa: E402
from src.learning import ruch_swiata as M  # noqa: E402

KL = {  # nazwa: (klasa, ustawienia, mnożnik kroków); liczba parametrów M0, M1, M2 i kontroli „miesza” równa do 3%
    "M0": (M.Model, {}, 1.0), "M1": (K.Suma, dict(h=250, hb=150), 1.0), "M2": (K.Uklad, dict(h=250, hb=142, norma=True), 1.0), "M2 miesza": (K.UkladMiesz, dict(h=146, hb=78), 1.0), "M0 duży": (M.Model, dict(h=200), 1.66)}  # M0 duży: więcej parametrów i tyle obliczeń co M2
ZIARNA = (0, 1, 2)


def zycia():
    Z = [pickle.load(open(f"logs/E26/etap1/zycie_{t}_s144.pkl", "rb")) for t in ("oslep", "ciekawosc")]; return Z[0]["L"] + Z[1]["L"], Z[0]["jaw"]


def dwustronne(L, jaw):
    """Ruchy, w których obie szczęki choć raz dotknęły przedmiotu z przeciwnych stron (to samo kryterium co w pokryciu)."""
    from E26_1B_pokrycie import opis
    return (np.concatenate([opis(L[i : i + 500], jaw)["przeciw"] for i in range(0, len(L), 500)]) > 0).any(1)


def ucz(a):
    nm, j, zbior, kat, kroki = a; f = Path(kat) / f"{zbior}_{nm.replace(' ', '_')}_{j}.pt"
    if f.exists():
        return f.name
    torch.set_num_threads(1); L, jaw = zycia(); kl, kw, mn = KL[nm]
    if zbior == "bez":  # próba składania wewnątrz doświadczeń: nauka bez ani jednego dotyku z dwóch stron
        w = dwustronne(L, jaw); L = [z for z, q in zip(L, w) if not q]
    if zbior == "rob":  # robocze: co siódmy ruch odłożony na sprawdzenie
        L = [z for i, z in enumerate(L) if i % 7]
    t0 = time.time(); m, h = M.ucz(D.paczka(L, jaw), 144_000 + 100 + j, int(kroki * mn), klasa=kl, **kw); f.parent.mkdir(parents=True, exist_ok=True); torch.save(dict(w=m.state_dict(), nm=nm, strata=h[::50], czas_s=time.time() - t0, ruchow=len(L)), f); return f"{f.name} {time.time() - t0:.0f} s"


def wczytaj(kat, zbior, nm):
    o = []
    for f in sorted(Path(kat).glob(f"{zbior}_{nm.replace(' ', '_')}_[0-9].pt")):
        m = KL[nm][0](**KL[nm][1]); m.load_state_dict(torch.load(f)["w"]); o.append(m.eval())
    return o


# ---------------------------------------------------------------- świeży egzamin: ręcznie zadane ruchy, nowe przedmioty
def ruch(nm, r, h):
    """Sześć punktów toru (x, y względem przedmiotu, z, pochylenie, obrót, szczęki). `h`: półwysokość przedmiotu."""
    z, o, b = r.uniform(0.008, 0.02), r.uniform(0.5, 0.9), r.uniform(-2.7, 2.7); dx = r.normal(0, 0.003, 2); f = lambda x, y, z_, s_, p_=0.0: [x, y, z_, p_, b, s_]; nad = [f(*dx, 0.12, o), f(*dx, z, o), f(*dx, z, o), f(*dx, z, 0.0)]
    a = r.uniform(-np.pi, np.pi); u, n = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
    if nm == "podniesienie":
        k = r.uniform(0.06, 0.12); return np.array(nad + [f(*dx, z, 0.0), f(*dx, k, 0.0)])
    if nm == "samo ściśnięcie":
        return np.array(nad + [f(*dx, z, 0.0)] * 2)
    if nm == "ściśnięcie i przesunięcie":
        k = r.uniform(0.03, 0.06) * u; return np.array(nad + [f(*dx, z, 0.0), f(*(dx + k), z, 0.0)])
    q = n * r.uniform(-0.012, 0.012); p = lambda s_, z_: f(*(s_ * u + q), z_, 0.0)
    if nm == "pchnięcie":
        return np.array([p(-0.065, 0.09), p(-0.065, z), p(-0.03, z), p(0.0, z), p(r.uniform(0.0, 0.04), z), p(-0.03, 0.10)])
    zg = float(np.clip(2 * h * r.uniform(0.6, 0.95), 0.01, 0.12))  # pchnięcie wysoko: przewraca wysokie
    return np.array([p(-0.065, 0.13), p(-0.065, zg), p(-0.03, zg), p(0.0, zg), p(r.uniform(0.01, 0.05), zg), p(-0.03, 0.14)])


RODZAJE = {"podniesienie": 900, "samo ściśnięcie": 300, "ściśnięcie i przesunięcie": 300, "pchnięcie": 300, "pchnięcie wysoko": 300, "na oślep": 500}


def przedmiot(nm, r):
    if nm in ("podniesienie", "samo ściśnięcie", "ściśnięcie i przesunięcie"):  # mieszczą się między szczękami
        if r.random() < 0.3:
            a = r.uniform(0.011, 0.018); return "walec", (a, a, r.uniform(0.012, 0.035))
        return "box", (r.uniform(0.012, 0.03), r.uniform(0.010, 0.017), r.uniform(0.012, 0.035))
    if nm == "pchnięcie wysoko":
        return "box", (r.uniform(0.012, 0.02), r.uniform(0.010, 0.016), r.uniform(0.03, 0.05))
    return D.przedmiot(r)


def egzamin(kat, seed=20261217, skala=1.0):
    f = Path(kat) / "egzamin.pkl"; assert not f.exists(), "egzamin już jest zamrożony"; o = {}
    for i, (nm, n) in enumerate(RODZAJE.items()):
        r, L = np.random.default_rng([seed, 290, i]), []
        for k in range(int(n * skala)):
            if k % 10 == 0:
                ob = przedmiot(nm, r); rob = D.Robot(*ob)
            rob.poloz(r); z = rob.wykonaj(r.uniform(D.LO, D.HI, (D.K, 6)) if nm == "na oślep" else ruch(nm, r, ob[1][2])); z.pop("Gp"); z.update(rodzaj=D.rodzaj(z), przedmiot=k // 10); L.append(z)
        o[nm] = L; print(nm, dict(collections.Counter(z["rodzaj"] for z in L)), flush=True)
    o["jaw"] = rob.jaw; f.parent.mkdir(parents=True, exist_ok=True); pickle.dump(o, open(f, "wb"))


def miary(Y, X):
    """Na ruch: błąd po 0,5 s i na końcu [mm], najwyższe przewidziane położenie spodu na końcu [mm]."""
    T, st = E.prawda(X); a, b = E.bledy(Y, T, st); return np.stack([a, b, 1e3 * Y[:, -1, :, 2].amin(-1).numpy()], 1)


def przeciwnicy(L, jaw):
    """B0 = dotychczasowa reguła z ustawieniami z etapu 1 (z wpisanym chwytem); B0 bez chwytu = ta sama bez tej wiedzy; nic."""
    p = json.loads(Path("logs/E26/etap1/analiza.json").read_text())["zycia"]["ciekawosc"]["regula"]; return {"B0": M.Regula(**{**p, "chwyt": True}), "B0 bez chwytu": M.Regula(**{**p, "chwyt": False}), "nic": lambda c, R, *a: (c, R)}


def ocena(kat):
    torch.set_num_threads(5); Z = pickle.load(open(Path(kat) / "egzamin.pkl", "rb")); jaw = Z.pop("jaw"); o = {}; stare = E.modele([torch.load(f"logs/E26/etap1/model_ciekawosc_{j}_s144.pt") for j in range(3)]); B = przeciwnicy(None, jaw)
    Mo = {**{n: [b] for n, b in B.items()}, "M0 etap 1": stare, **{n: wczytaj(kat, "oba", n) for n in KL}, **{f"{n} (nauka bez dwustronnych)": wczytaj(kat, "bez", n) for n in ("M0", "M2")}}; tory = {}
    for nm, L in Z.items():
        X = D.paczka(L, jaw); o[nm] = dict(rodzaj=[z["rodzaj"] for z in L], przedmiot=[z["przedmiot"] for z in L], prawda_spod=(1e3 * E.prawda(X)[0][:, -1, :, 2].amin(-1)).tolist(), modele={})
        for n, ms in Mo.items():
            Y = [torch.cat([E.tor(m, {k: (v if k == "jaw" else v[i : i + 150]) for k, v in X.items()}) for i in range(0, len(L), 150)]) for m in ms]; o[nm]["modele"][n] = [np.round(miary(y, X), 2).tolist() for y in Y]
            if nm == "podniesienie" and n in ("M0", "M1", "M2", "B0", "B0 bez chwytu"):
                i = [k for k, z in enumerate(L) if z["rodzaj"] == "uniesiony"][:6] + [k for k, z in enumerate(L) if z["rodzaj"] != "uniesiony"][:3]; tory[n] = Y[0][i].numpy().round(4).tolist(); tory.setdefault("nr", i); tory.setdefault("prawda", E.prawda(X)[0][i].numpy().round(4).tolist())
        print(nm, flush=True)
    (Path(kat) / "wyniki.json").write_text(json.dumps(o, ensure_ascii=False)); (Path(kat) / "tory.json").write_text(json.dumps(tory, ensure_ascii=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("co", choices=["egzamin", "nauka", "ocena", "proba"]); ap.add_argument("--kat", default="logs/E26/1B"); ap.add_argument("--kroki", type=int, default=4000); ap.add_argument("--mod"); ap.add_argument("-P", type=int, default=5); a = ap.parse_args(); t0 = time.time()
    if a.co == "egzamin":
        egzamin(a.kat)
    elif a.co == "ocena":
        ocena(a.kat)
    else:
        L = [(n, j, "oba", a.kat, a.kroki) for j in ZIARNA for n in KL] + [(n, j, "bez", a.kat, a.kroki) for j in ZIARNA for n in ("M0", "M2")] if a.co == "nauka" else [(n, 0, "rob", a.kat, a.kroki) for n in (a.mod.split(",") if a.mod else KL)]
        with Pool(min(a.P, 5)) as p:
            for i, f in enumerate(p.imap_unordered(ucz, sorted(L, key=lambda q: (q[2] != "oba", q[1], -KL[q[0]][2]))), 1):
                print(f"{time.strftime('%H:%M:%S')} {i}/{len(L)} {f}, {time.time() - t0:.0f} s", flush=True)
