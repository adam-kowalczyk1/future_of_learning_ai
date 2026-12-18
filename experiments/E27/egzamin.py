"""E27: dzieciństwo (dane uczące) i zamrożony egzamin T0–T6 dla jednego robota (ziarna). Wykonania egzaminu idą na OSOBNEJ kopii ciała i nie trafiają do nauki.
Dzieciństwo: gaworzenie z pozycji startowej, każde polecenie zmienia 1–2 kanały na wartość z pudełka [-0,5; 0,5], z wyłączoną „dziurą” (dwa kanały naraz > 0,2).
T0 to samo co dzieciństwo; T1 dziura; T2 zmiana 4–6 kanałów naraz w pudełku; T3 poza pudełkiem (któryś kanał |c| > 0,65), fizycznie osiągalne;
T4 pięć poleceń po kolei (przewidywanie końca łańcucha); T5 pary różnych ustawień (odczyty różne o > 0,8 rad) z czubkiem w tym samym miejscu (< 8 mm), z osobnej puli 2000 ustawień z całego zakresu; T6 cele nieosiągalne (punkty dalej niż zasięg + 3 cm)."""
import numpy as np

from cialo import Cialo

PUD = 0.5


def dziura(c, k):
    return (c[k[0]] > 0.2) & (c[k[1]] > 0.2)


def ruch(r, cc, ile, box, k=None, unikaj=True):
    for _ in range(1000):
        x = cc.copy(); j = r.choice(6, ile, replace=False); x[j] = r.uniform(-box, box, ile)
        if not (unikaj and k is not None and dziura(x, k)):
            return x
    return cc


def dziecinstwo(cialo, n, seed, box=PUD):
    """n interakcji gaworzenia. → C (polecenia), E (enkodery), Y (czubek), Z (znaczniki), odmowy, poprzednie enkodery"""
    r = np.random.default_rng([seed, 1]); k = klucz(cialo); out = {q: [] for q in ("C", "E", "Y", "Z", "O", "Ep")}; cialo.reset(); ep, *_ = cialo.wykonaj(np.zeros(6))
    for _ in range(n):
        c = ruch(r, cialo.c, r.integers(1, 3), box, k); e, y, z, o = cialo.wykonaj(c)
        for q, v in zip(("C", "E", "Y", "Z", "O", "Ep"), (c, e, y, z, o, ep)):
            out[q].append(v)
        ep = e
    return {q: np.array(v) for q, v in out.items()}


def klucz(c):
    """Kanały ramienia i łokcia (te dwa, których wspólna górna ćwiartka jest dziurą)."""
    return [int(np.flatnonzero(c.perm == 1)[0]), int(np.flatnonzero(c.perm == 2)[0])]


def egzamin(seed, n=300):
    c = Cialo(seed); r = np.random.default_rng([seed, 2]); k = klucz(c); T = {}

    def zbior(gen, nazwa):
        L = {q: [] for q in ("C0", "E0", "C", "E", "Y", "Z", "Q")}
        while len(L["C"]) < n:
            c0, c1 = gen()
            c.reset(); e0, _, _, o0 = c.wykonaj(c0)
            if o0:
                continue
            e, y, z, o = c.wykonaj(c1)
            if o:
                continue
            for q, v in zip(L, (c0, e0, c1, e, y, z, c.d.qpos.copy())):
                L[q].append(v)
        T[nazwa] = {q: np.array(v) for q, v in L.items()}
    pud = lambda: ruch(r, np.zeros(6), 6, PUD, k)
    zbior(lambda: (pud(), ruch(r, pud(), r.integers(1, 3), PUD, k)), "T0")
    def w_dziurze():
        x = r.uniform(-PUD, PUD, 6); x[k] = r.uniform(0.2, PUD, 2); return x
    zbior(lambda: (pud(), w_dziurze()), "T1")
    zbior(lambda: (pud(), ruch(r, pud(), r.integers(4, 7), PUD, k)), "T2")
    def poza():
        x = r.uniform(-0.95, 0.95, 6)
        while np.abs(x).max() < 0.65:
            x = r.uniform(-0.95, 0.95, 6)
        return x
    zbior(lambda: (pud(), poza()), "T3")
    L = {q: [] for q in ("E0", "CS", "Y")}  # T4: pięć poleceń po kolei w pudełku
    while len(L["Y"]) < n:
        c.reset(); c0 = pud(); e0, _, _, o = c.wykonaj(c0); cs = [c0]; ok = not o
        for _ in range(5):
            x = ruch(r, cs[-1], r.integers(1, 4), PUD, k); e, y, z, o = c.wykonaj(x); ok &= not o; cs.append(x)
        if ok:
            L["E0"].append(e0); L["CS"].append(np.array(cs[1:])); L["Y"].append(y)
    T["T4"] = {q: np.array(v) for q, v in L.items()}
    Ep_, Yp_ = [], []  # T5: osobna pula 2000 ustawień z pełnego bezpiecznego zakresu
    while len(Yp_) < 2000:
        x = r.uniform(-0.95, 0.95, 6); c.reset(); e, y, z, o = c.wykonaj(x)
        if not o:
            Ep_.append(e); Yp_.append(y)
    Q, E_ = np.array(Yp_), np.array(Ep_); D = np.linalg.norm(Q[:, None] - Q[None], axis=-1); np.fill_diagonal(D, 9); i, j = np.nonzero((D < 0.008) & (np.linalg.norm(E_[:, None] - E_[None], axis=-1) > 0.8)); w = i < j
    T["T5"] = dict(Ea=E_[i[w]], Eb=E_[j[w]], Ya=Q[i[w]], Yb=Q[j[w]])
    zas = np.linalg.norm(np.concatenate([T[t]["Y"] for t in ("T0", "T1", "T2", "T3")]) - c.prawda(np.zeros(6))[0], axis=1).max(); kier = r.normal(size=(n, 3)); kier[:, 2] = np.abs(kier[:, 2]); kier /= np.linalg.norm(kier, axis=1, keepdims=True)
    T["T6"] = dict(Y=c.prawda(np.zeros(6))[0] + kier * (zas + r.uniform(0.03, 0.15, (n, 1))), zasieg=zas)
    return T


if __name__ == "__main__":
    import hashlib
    import pickle
    import sys
    from pathlib import Path
    K = Path(__file__).resolve().parents[2] / "logs/E27"; K.mkdir(parents=True, exist_ok=True); z0, z1 = map(int, sys.argv[1].split("-"))
    for s in range(z0, z1 + 1):
        f = K / f"egzamin_s{s}.pkl"
        if not f.exists():
            T = egzamin(s); pickle.dump(T, open(f, "wb")); print(s, {t: len(v.get("Y", v.get("Ya"))) for t, v in T.items() if t != "T6"}, "zasięg", round(float(T["T6"]["zasieg"]), 3), hashlib.sha256(f.read_bytes()).hexdigest()[:12], flush=True)
