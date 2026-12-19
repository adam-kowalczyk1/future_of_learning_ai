"""E27, testy przyczynowe (wzorowane na E0). Na robotach 0–11: model łańcucha z kolejnością znalezioną przez M5 w E27.1 i MLP, dzieciństwo 1000.
 a usunięcie jednego doświadczenia;  b podmiana skutków 50 doświadczeń w jednym obszarze (+3 cm) i jej wpływ na decyzję i wynik sięgania;  c tasowanie skutków (ten sam rozkład, zerwane pary);
 f podmiana nieistotnego sygnału (enkoder szczęki);  e wyzerowanie kontekstu po adaptacji do przesunięcia obserwacji;  g powrót do starego ciała z zapamiętanym kontekstem;
 h dwie identyczne kopie ucznia, różne wyniki tego samego eksperymentu (ciało zmienione lub nie) → różne decyzje; każda lepsza w „swoim” świecie.
  python przyczyny.py ZIARNA [-P 5] → logs/E27/przyczyny/s{seed}.json"""
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
K = Path(__file__).resolve().parents[2] / "logs/E27"


def jedno(seed):
    f = K / "przyczyny" / f"s{seed}.json"
    if f.exists():
        return None
    import modele as M
    from cialo import Cialo
    from e27_2 import dostroj_lancuch
    from egzamin import dziecinstwo
    t0 = time.time(); kol = json.loads((K / "e27_1" / f"s{seed}_n1000.json").read_text())["modele"]["M5"]["kolejnosc"]; c = Cialo(seed); D = dziecinstwo(c, 1000, seed); ok = ~D["O"]; E, Y = D["E"][ok], D["Y"][ok]; r = np.random.default_rng([seed, 70])
    import pickle
    T = pickle.load(open(K / f"egzamin_s{seed}.pkl", "rb")); mm = lambda P, Q: float(1e3 * np.linalg.norm(P - Q, axis=-1).mean()); o = dict(seed=seed)
    L = M.M4(kol, seed=seed, bootstrap=1).fit(E, Y); Ml = M.M1(seed=seed, kroki=2000).fit(E, Y); bazaL, bazaM = L.pred(T["T0"]["E"])[0], Ml.pred(T["T0"]["E"])[0]
    # a) usunięcie jednego doświadczenia najbliższego punktowi egzaminu
    i = int(np.argmin(np.linalg.norm(E - T["T0"]["E"][0], axis=1))); E1, Y1 = np.delete(E, i, 0), np.delete(Y, i, 0)
    o["a_usuniecie_zmiana_przewidywania_mm"] = dict(lancuch=mm(M.M4(kol, seed=seed, bootstrap=1).fit(E1, Y1).pred(T["T0"]["E"][:1])[0], bazaL[:1]), mlp=mm(M.M1(seed=seed, kroki=2000).fit(E1, Y1).pred(T["T0"]["E"][:1])[0], bazaM[:1]))
    # b) podmiana skutków w obszarze: 50 doświadczeń najbliżej wybranego punktu dostaje czubek przesunięty o 3 cm
    sr = E[r.integers(len(E))]; j = np.argsort(np.linalg.norm(E - sr, axis=1))[:50]; Y2 = Y.copy(); Y2[j] += [0.03, 0, 0]
    Lb, Mb = M.M4(kol, seed=seed, bootstrap=1).fit(E, Y2), M.M1(seed=seed, kroki=2000).fit(E, Y2); bl = np.argsort(np.linalg.norm(T["T0"]["E"] - sr, axis=1)); blisko, daleko = bl[:20], bl[-100:]
    o["b_podmiana_przesuniecie_mm"] = dict(lancuch_blisko=mm(Lb.pred(T["T0"]["E"][blisko])[0], bazaL[blisko]), lancuch_daleko=mm(Lb.pred(T["T0"]["E"][daleko])[0], bazaL[daleko]), mlp_blisko=mm(Mb.pred(T["T0"]["E"][blisko])[0], bazaM[blisko]), mlp_daleko=mm(Mb.pred(T["T0"]["E"][daleko])[0], bazaM[daleko]))
    def siegnij(model, g, n=3000):  # decyzja: enkodery (cel stawów) wybrane w modelu; wykonanie przez prawdziwe ciało: polecenie odwrotne do mapy enkoderów jest znane z dzieciństwa (regresja)
        V = E[r.integers(len(E), size=n)] + r.normal(0, 0.15, (n, 6)); p = model.pred(V)[0]; return V[int(np.argmin(np.linalg.norm(p - g, axis=1)))]
    g = T["T0"]["Y"][blisko[0]]; dec = [siegnij(L, g), siegnij(Lb, g)]; o["b_decyzja_zmiana_rad"] = float(np.abs(dec[0] - dec[1]).max())
    def prawdziwy(e):  # skutek wykonania ustawienia odczytów e na prawdziwym ciele (uprzywilejowane: tylko do oceny)
        return c.prawda(c.katy(e))[3]
    o["b_wynik_siegniecia_mm"] = dict(prawdziwe_dane=float(1e3 * np.linalg.norm(prawdziwy(dec[0]) - g)), podmienione=float(1e3 * np.linalg.norm(prawdziwy(dec[1]) - g)))
    # c) tasowanie: te same skutki, zerwane pary
    Y3 = Y[r.permutation(len(Y))]; o["c_tasowanie_T0_mm"] = dict(lancuch=mm(M.M4(kol, seed=seed, bootstrap=1).fit(E, Y3).pred(T["T0"]["E"])[0], T["T0"]["Y"]), mlp=mm(M.M1(seed=seed, kroki=2000).fit(E, Y3).pred(T["T0"]["E"])[0], T["T0"]["Y"]), bez_tasowania_lancuch=mm(bazaL, T["T0"]["Y"]), bez_tasowania_mlp=mm(bazaM, T["T0"]["Y"]))
    # f) nieistotny sygnał: enkoder kanału szczęki zastąpiony losową wartością z jego zakresu
    sz = int(np.flatnonzero(c.perm == 5)[0]); X4 = T["T0"]["E"].copy(); X4[:, sz] = r.uniform(E[:, sz].min(), E[:, sz].max(), len(X4))
    o["f_nieistotny_sygnal_zmiana_mm"] = dict(lancuch=mm(L.pred(X4)[0], bazaL), mlp=mm(Ml.pred(X4)[0], bazaM))
    # e, g) kontekst: adaptacja do przesunięcia obserwacji na 20 nowych próbach; wyzerowanie kontekstu; powrót do starego ciała z zapamiętanym (zerowym) kontekstem
    b = Cialo(seed, "kamera"); En, Yn = [], []
    while len(Yn) < 20:
        x = r.uniform(-0.5, 0.5, 6); e, y, z, o_ = b.wykonaj(x)
        if not o_:
            En.append(e); Yn.append(y)
    En, Yn = np.array(En), np.array(Yn); Lk = dostroj_lancuch(L, En, Yn, "kontekst"); ek = [];
    bk = Cialo(seed, "kamera"); Ek, Yk = [], []
    while len(Yk) < 200:
        x = r.uniform(-0.5, 0.5, 6); e, y, z, o_ = bk.wykonaj(x)
        if not o_:
            Ek.append(e); Yk.append(y)
    Ek, Yk = np.array(Ek), np.array(Yk)
    o["e_kontekst_mm"] = dict(przed_adaptacja=mm(L.pred(Ek)[0], Yk), po_adaptacji=mm(Lk.pred(Ek)[0], Yk), kontekst_wyzerowany=mm(L.pred(Ek)[0], Yk))
    o["g_powrot_do_starego_ciala_mm"] = dict(model_po_adaptacji=mm(Lk.pred(T["T0"]["E"])[0], T["T0"]["Y"]), zapamietany_stary_kontekst=mm(bazaL, T["T0"]["Y"]))
    # h) bliźniaki: ta sama wiedza, jeden eksperyment (10 prób) w dwóch różnych światach (ciało bez zmiany / ramię −10%); potem ta sama decyzja „sięgnij do g” oceniona w obu światach
    w = {"bez zmiany": Cialo(seed), "ramię −10%": Cialo(seed, "dlugosc-")}; mod = {}
    xs = r.uniform(-0.5, 0.5, (10, 6))
    for nm, cc in w.items():
        Eq, Yq = [], []
        for x in xs:
            e, y, z, o_ = cc.wykonaj(x)
            if not o_:
                Eq.append(e); Yq.append(y)
        mod[nm] = dostroj_lancuch(L, np.array(Eq), np.array(Yq), "nowe", lam=0.1)
    G = T["T0"]["Y"][r.choice(300, 10, replace=False)]; H = {}
    for nm, md in mod.items():
        D_ = [siegnij(md, g_) for g_ in G]; H[nm] = {sw: float(np.mean([1e3 * np.linalg.norm(cw.prawda(cw.katy(d))[3] - g_) for d, g_ in zip(D_, G)])) for sw, cw in w.items()}; H[nm]["decyzje"] = D_
    o["h_bliźniaki"] = dict(roznica_decyzji_rad=float(np.mean([np.abs(a - b_).max() for a, b_ in zip(H["bez zmiany"].pop("decyzje"), H["ramię −10%"].pop("decyzje"))])), wyniki_mm=H)
    o["czas_s"] = time.time() - t0; f.parent.mkdir(parents=True, exist_ok=True); tmp = f.with_suffix(".tmp"); tmp.write_text(json.dumps(o, ensure_ascii=False)); tmp.rename(f); return f"s{seed} {o['czas_s']:.0f} s"


if __name__ == "__main__":
    import argparse
    import os
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    p = argparse.ArgumentParser(); p.add_argument("ziarna"); p.add_argument("-P", type=int, default=5); a = p.parse_args(); z0, z1 = map(int, a.ziarna.split("-"))
    with Pool(a.P) as pool:
        for w in pool.imap_unordered(jedno, range(z0, z1 + 1)):
            if w:
                print(time.strftime("%H:%M:%S"), w, flush=True)
    print("GOTOWE", flush=True)
