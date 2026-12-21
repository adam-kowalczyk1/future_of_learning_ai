"""E28.5 (projekt: E28_5_PROJEKT.md). Część 1 (eksploracyjna) i modele do części 3–5, na zapisanych danych dzieciństwa W5c (bez nowej symulacji).
Uczeń: tylko tory z własnego śledzenia, enkodery, komendy (tak jak w w5c.robot). Egzamin: zapisany e28b.egzamin (prawda tylko do oceny).
  python e285.py modele 212 [KATALOG_DANYCH KATALOG_EGZAMINU]   # dopasowanie i zapis modeli + przewidywania egzaminu"""
import json
import pickle
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e28b as B  # noqa: E402
import w5c as C  # noqa: E402

R = Path(__file__).resolve().parents[2]
OUT = R / "logs/E28/e285"


def mlp(D, ns, seed, wejscie, pomieszane=False):
    """Jak B.W1 (te same losowania), ale zwraca sieć (do zapisu). wejscie: pelny (u, e0, e1), obraz (u, wygląd), enk (e0, e1; bez obrazu)."""
    r = np.random.default_rng([seed, 11]); u, e0, e1, f, du = B.pary(D, ns, r if pomieszane else None); i = r.permutation(len(u))[:40000]
    X = {"pelny": lambda: np.c_[u / [B.W, B.H], e0, e1], "obraz": lambda: np.c_[u / [B.W, B.H], f], "enk": lambda: np.c_[e0, e1]}[wejscie]()
    return dict(m=B.Siec(X.shape[1], h=128, seed=seed).fit(X[i], du[i]), wejscie=wejscie)


def mlp_pred(M, u0, e0, e1):
    u0 = np.atleast_2d(u0); n = len(u0); e0 = np.broadcast_to(e0, (n, 6)); e1 = np.broadcast_to(e1, (n, 6))
    X = {"pelny": lambda: np.c_[u0 / [B.W, B.H], e0, e1], "obraz": lambda: np.c_[u0 / [B.W, B.H], np.zeros((n, 16))], "enk": lambda: np.c_[e0, e1]}[M["wejscie"]]()
    return M["m"].pred(X)[0] + u0


def mapa_komend(s, E):
    """Uczeń: komenda → odczyt enkodera po interakcji, najmniejsze kwadraty na własnym dzieciństwie (komendy wydawał sam, odczyty widział)."""
    Z = np.load(E); P = B.program(s, 1000, B.klucz(Z["perm"])); Y = Z["E"][:, 1:].reshape(-1, 6); X = np.c_[P, np.ones(len(P))]; ok = np.ones(len(P), bool)
    for _ in range(3):  # przycięte najmniejsze kwadraty: odczyty, w których ramię nie doszło w 0,6 s (duży ruch, opór), odpadają
        A = np.linalg.lstsq(X[ok], Y[ok], rcond=None)[0]; ok = (np.abs(X @ A - Y) < 0.05).all(1)
    return A, float(np.median(np.abs(X @ A - Y)))


def modele(s, dane="logs/E28/w5c", egz="logs/E28/w5c"):
    O = OUT / "modele"; O.mkdir(parents=True, exist_ok=True); f = O / f"s{s}.pkl"
    if f.exists():
        return
    t0 = time.time(); Z = np.load(R / dane / f"dane_s{s}.npz"); D = {q: Z[q] for q in ("U", "E", "LP")}; D["F"] = np.zeros(D["U"].shape[:3] + (16,), np.float16)
    Uf = np.where((D["LP"] < C.LAMPA_PX)[:, :, None, None], D["U"], np.nan); Df = dict(D, U=Uf); Dbez = dict(D, LP=np.zeros_like(D["LP"]))
    kol = {ns: B.kolejnosc_zagniezdzenie(dict(U=Uf, E=D["E"]), ns)[0] for ns in (60, 200)}; kol_bez = B.kolejnosc_zagniezdzenie(D, 200)[0]
    M = dict(W5c=C.uczen_W5c(D, 200, s, kol[200]), W5c_bez=C.uczen_W5c(Dbez, 200, s, kol_bez), W5c_pom=C.uczen_W5c(D, 200, s, kol[200], np.random.default_rng([s, 13])),
             W5c_300=C.uczen_W5c(D, 60, s, kol[60]), W1_bez=mlp(D, 200, s, "pelny"), W1_f=mlp(Df, 200, s, "pelny"), BEZ_OBRAZU=mlp(Df, 200, s, "enk"), BEZ_KOMEND=mlp(Df, 200, s, "obraz"))
    A, blad = mapa_komend(s, R / dane / f"dane_s{s}.npz"); info = dict(kol=kol[200], kol_bez=kol_bez, mapa_max_blad=blad, czas_s=time.time() - t0, perm=Z["perm"].tolist(),
                                                                      w5c_info={k: v["info"] for k, v in M.items() if k.startswith("W5c")})
    T = pickle.load(open(R / egz / f"egzamin_s{s}.pkl", "rb")); P = {}
    for nm, m in M.items():
        for t in ("T0", "T1", "T2", "T3"):
            a = (T[t]["u0"], T[t]["e0"], T[t]["e1"]); P[f"{nm}_{t}"] = B.W5_pred(m, *a) if nm.startswith("W5c") else mlp_pred(m, *a)
    for t in ("T0", "T1", "T2", "T3"):
        P[f"prawda_{t}"] = T[t]["u1"]
    np.savez_compressed(O / f"s{s}_przewidywania.npz", **P)
    pickle.dump(dict(M=M, mapa=A, info=info), open(f.with_suffix(".tmp"), "wb")); f.with_suffix(".tmp").replace(f)
    print(time.strftime("%H:%M:%S"), s, "modele", round(time.time() - t0), "s", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "modele":
        modele(int(sys.argv[2]), *sys.argv[3:5])
