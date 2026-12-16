"""E21, krok 0 (tylko pomiar w symulatorze, bez uczenia reprezentacji): które ukryte właściwości da się w ogóle rozpoznać z własnych pchnięć?
θ = (nachylenie, tarcie, masa, droga napędu). Te same pchnięcia w światach θ ± δ → czułość J skutku (i odczytu obciążenia serw) na każdą właściwość → informacja Fishera po k losowych pchnięciach.
Czułość liczona przy szumie kamery w dwóch NIEZALEŻNYCH zestawach losowań, a informacja jako iloczyn krzyżowy J₁ᵀC⁻¹J₂: przypadkowe przeskoki kontaktu nie korelują, więc nie udają informacji (wersja 1 bez tego zawyżała masę).
Szum: „idealny model” (tylko kamera i serwa) albo „nauczony model” (dochodzi błąd sieci ODKRYTY 4000 z E20, dla obciążenia reszta regresji jądrowej).
  python scripts/E21_identyfikowalnosc.py [-P 4] → logs/E21/identyfikowalnosc.json"""
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E17_4 as T  # noqa: E402
from src.sim import dzwiek as D  # noqa: E402
from src.sim import serwo as S  # noqa: E402

E9, SK = T.E9, T.SK
NAZWY = ("nachylenie", "tarcie", "masa", "naped")
LO, HI = np.array([0.0, 0.26, np.log(0.5), 0.85]), np.array([12.0, 0.60, np.log(3.0), 1.0])  # zakresy E21; tarcie > tg 12°, więc klocek nie zjeżdża sam
N, N_BAZ, N_POWT, KROK, PRIOR = 120, 16, 4, 0.6, 1 / 3  # KROK w skali −1…+1 (60% połowy zakresu); PRIOR: wariancja rozkładu jednostajnego na −1…+1
KS = (1, 2, 5, 10, 20, 40, 100)


def swiat(u, seed):
    """u w skali −1…+1 (może wyjść lekko poza, oprócz drogi napędu > 1, która jest fizycznie dozwolona w modelu)."""
    deg, mu, lm, droga = (LO + HI) / 2 + u * (HI - LO) / 2
    w = D.Nagrywany(E9.PROSTOKAT, seed=seed, lata=False)
    w._zastosuj(dict(przyczyna="stol", deg=float(deg), os="x"))
    w.obiekt(E9.PROSTOKAT.mass * float(np.exp(lm)), float(mu))
    w._droga = float(droga)
    return w


def zestaw(n, seed):
    w, rng, P = swiat(np.zeros(4), 1), np.random.default_rng([seed, 210]), []
    while len(P) < n:
        st = w.losowy_stan()
        c = E9.kandydaci(w, st, rng, 64)
        if c is not None:
            P.append((st, c[0][0], c[1][0], c[2][0]))
    return P


def skutki(u, P, szum, seed):
    """→ (ruch [n, 3] w jednostkach uczenia, obciążenie serw [n, 30]); szum=False: dokładna obserwacja i wspólne losowania odczytu serw."""
    w, R, L = swiat(u, seed), [], []
    sig = w.sigma.copy()
    for i, (st, phi, s, d) in enumerate(P):
        w.sigma = sig * szum
        w.reset(st)
        o = w.obs()
        r = w.pchnij(phi, s, d, przed=o)
        if not r["wykonane"]:
            R.append(np.full(3, np.nan)); L.append(np.full(30, np.nan)); continue
        dt = w.m.opt.timestep
        x, do = S.odczyt(r["zapis"], dt, np.random.default_rng([i, 211, seed if szum else 0]))
        R.append(E9.skutek(o, r["po"], phi, 2) / SK); L.append(D.fazy(x, do, r["granice"], dt))
    return np.array(R), np.array(L)


def baza(j):
    u0, P = np.random.default_rng([j, 212]).uniform(-0.4, 0.4, 4), zestaw(N, j)
    JR, JL = np.zeros((2, N, 3, 4)), np.zeros((2, N, 30, 4))
    for a in range(4):
        e = KROK * np.eye(4)[a]
        for q in (0, 1):
            (r1, l1), (r0, l0) = skutki(u0 + e, P, True, 100 + 4 * a + 2 * q), skutki(u0 - e, P, True, 101 + 4 * a + 2 * q)
            JR[q, ..., a], JL[q, ..., a] = (r1 - r0) / (2 * KROK), (l1 - l0) / (2 * KROK)
    Q = [skutki(u0, P, True, 10 + p) for p in range(N_POWT)]
    res = [np.stack([q[i] for q in Q]) - np.stack([q[i] for q in Q]).mean(0) for i in (0, 1)]
    return dict(u0=u0, JR=JR, JL=JL, rR=res[0].reshape(-1, 3), rL=res[1].reshape(-1, 30))


def kow(r, dof=1.0, ridge=0.05):
    r = r[np.isfinite(r).all(1)]
    C = r.T @ r / len(r) * dof
    return C + ridge * np.diag(np.diag(C)) + 1e-9 * np.eye(len(C))


def blad_modelu():
    """Kowariancja błędu nauczonego modelu ruchu: ODKRYTY 4000 (pilot E20, ziarno 120) z najlepszym c na znanym stole 14°, 200 odłożonych pchnięć; obciążenie: reszta regresji jądrowej (5-krotna walidacja, 400 pchnięć, świat środkowy)."""
    import E20 as G
    import torch
    M = T.Kon(120, 1e-3, "ORACLE"); M.wczytaj(torch.load("logs/E20/pilot2/wagi/s120_4000_ODK.pt"))
    p = G.SWIATY["znany 14°"]
    X, Y = T.E16.sonda(G.swiat(p, 122_000), G.klocek(p), np.random.default_rng([120, 240, 0]), 200)
    r = min((Y / SK - M.przod(T.T32(X).expand(T.E_, -1, -1), torch.full((T.E_, len(X), 1), float(c)))[0].mean(0).detach().numpy() for c in G.O.SI), key=lambda r: (r ** 2).sum())
    P = zestaw(400, 999)
    _, L = skutki(np.zeros(4), P, True, 5)
    F = np.array([np.r_[E9.cechy(st, phi, s, d, 2)] for st, phi, s, d in P])
    ok = np.isfinite(L).all(1); F, L = F[ok], L[ok]
    A, los = (F[:, None] - F[None]) ** 2, np.arange(len(F)) % 5
    najl = None
    for ell in (1.0, 2.0, 4.0):
        for lam in (1e-3, 1e-2, 1e-1, 1.0):
            K, E = np.exp(-A.sum(-1) / (2 * ell ** 2)), np.zeros_like(L)
            for f in range(5):
                a, b = los != f, los == f
                m = L[a].mean(0)
                E[b] = L[b] - m - K[np.ix_(b, a)] @ np.linalg.solve(K[np.ix_(a, a)] + lam * np.eye(a.sum()), L[a] - m)
            w = float((E ** 2 / L.var(0)).mean())
            if najl is None or w < najl[0]:
                najl = (w, E)
    return np.clip(r, -5, 5), najl[1], najl[0]


def informacja(J, C):
    """J [2 zestawy, n, cechy, 4]; iloczyn krzyżowy zestawów, rzut na macierze nieujemne."""
    J = J[:, np.isfinite(J).all((0, 2, 3))]
    F = np.einsum("nia,ij,njb->ab", J[0], np.linalg.inv(C), J[1]) / J.shape[1]
    l, V = np.linalg.eigh((F + F.T) / 2)
    return (V * np.maximum(l, 0)) @ V.T


def opis(F):
    """Po k pchnięciach: odsetek początkowej niepewności (odch. stand.) usunięty dla każdej właściwości i liczba rozpoznawalnych wymiarów."""
    o = {}
    for k in KS:
        V = np.linalg.inv(np.eye(4) / PRIOR + k * F)
        o[str(k)] = dict(usuniete=(1 - np.sqrt(np.diag(V) / PRIOR)).tolist(), wymiary=float(4 - np.trace(V) / PRIOR))
    V = np.linalg.inv(np.eye(4) / PRIOR + 20 * F)
    o["korelacja_20"] = (V / np.sqrt(np.outer(np.diag(V), np.diag(V)))).tolist()
    o["sam"] = (1 - np.sqrt(1 / (1 + 20 * np.diag(F) * PRIOR))).tolist()  # gdyby pozostałe trzy były znane
    return o


if __name__ == "__main__":
    P = int(sys.argv[sys.argv.index("-P") + 1]) if "-P" in sys.argv else 4
    with Pool(P) as p:
        B = p.map(baza, range(N_BAZ), chunksize=1)
    CR, CL = kow(np.concatenate([b["rR"] for b in B]), N_POWT / (N_POWT - 1)), kow(np.concatenate([b["rL"] for b in B]), N_POWT / (N_POWT - 1))
    rM, rL, niewyj = blad_modelu()
    CM, CLM = CR + kow(rM), CL + kow(rL)
    wyn = dict(nazwy=NAZWY, lo=LO.tolist(), hi=HI.tolist(), szum_ruchu=np.diag(CR).tolist(), blad_modelu=np.diag(kow(rM)).tolist(), obciazenie_niewyjasnione=niewyj,
               efekt_ruch=[float(np.nanmean([(b["JR"][0, ..., a] * b["JR"][1, ..., a]).sum(-1) for b in B])) for a in range(4)], warianty={})
    for nm, cr, cl in (("idealny model", CR, CL), ("nauczony model", CM, CLM)):
        for zm in ("ruch", "ruch i obciążenie"):
            Fs = [informacja(b["JR"], cr) + (informacja(b["JL"], cl) if zm != "ruch" else 0) for b in B]
            O = [opis(F) for F in Fs]
            wyn["warianty"][f"{nm}, {zm}"] = dict(
                srednio={k: dict(usuniete=np.mean([o[k]["usuniete"] for o in O], 0).tolist(), wymiary=float(np.mean([o[k]["wymiary"] for o in O]))) for k in map(str, KS)},
                korelacja_20=np.mean([np.abs(o["korelacja_20"]) for o in O], 0).tolist(), sam_20=np.mean([o["sam"] for o in O], 0).tolist(), informacja=[F.tolist() for F in Fs])
    wyn["u0"] = [b["u0"].tolist() for b in B]
    Path("logs/E21").mkdir(parents=True, exist_ok=True)
    np.savez_compressed("logs/E21/czulosci.npz", JR=np.stack([b["JR"] for b in B]), JL=np.stack([b["JL"] for b in B]))
    Path("logs/E21/identyfikowalnosc.json").write_text(json.dumps(wyn, indent=1, ensure_ascii=False))
    for k, v in wyn["warianty"].items():
        print(k)
        for q in ("5", "20", "100"):
            print("  k", q, {n: round(x, 2) for n, x in zip(NAZWY, v["srednio"][q]["usuniete"])}, "wymiary %.2f" % v["srednio"][q]["wymiary"])
        print("  |kor| nachylenie–tarcie %.2f" % v["korelacja_20"][0][1], "gdy reszta znana", np.round(v["sam_20"], 2).tolist())
