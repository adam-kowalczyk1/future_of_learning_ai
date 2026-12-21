"""E30 część B: czy lepsze własne śledzenie oddaje serwu skuteczność w pętli sterowania. Świat, zmiany, cele, serwo i budżet jak w E29 (ten sam kod);
zmienia się tylko pomiar punktu. Prawda służy wyłącznie ocenie (poza wariantem ideal, który jest uprzywilejowany).
  ideal  prawdziwe położenie punktu po ruchu (sufit)
  stare  śledzenie z E29: DIS klatka po klatce
  kom    komisja śledzeń z głosowaniem, bez użycia pewności
  wag    komisja + samoocena: szum pomiaru zależy od zgody komisji (sig), położenie = przewidywanie serwa złączone z pomiarem wg niepewności, krok ≤ krok0 px
  pew    jak wag, a przy zgodzie < zgoda robot nie uczy się z ruchu, wraca do ostatniej pewnej pozycji (ruch z budżetu) i skraca krok
  python e30.py ROBOT WARIANT KATALOG [OKRESY] [N_RUCHÓW]"""
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / "experiments/E29"), str(R / "experiments/E30")]
import e29 as E  # noqa: E402
import sledzenie as S  # noqa: E402

B, V = E.B, E.V
HP = dict(zgoda=0.5, promien=3.0, krok0=40.0, krok_min=10.0, skroc=0.5, wydluz=1.5, sig=[25.0, 8.0, 4.0, 2.0])  # sig: szum [px] dla zgody <1, 1–2, 2–3, ≥3; strojone tylko na robotach 198–199
HP.update(json.loads(os.environ.get("E30_HP", "{}")))  # tylko pilotaż
SAMO = ("wag", "pew")
ZIARNO = int(os.environ.get("E30_ZIARNO", 30))  # przesunięcie numeru okresu w generatorze celów: cele inne niż w E29


def glos(G, u):
    """Komisja: wynik z największą zgodą ważoną własną wiarygodnością (błędem powrotu). Zwraca położenie i zgodę (0..6)."""
    U, fb = S.ruch(G, u); w = 1 / (1 + fb ** 2); D = np.linalg.norm(U[:, None] - U[None], axis=2) < HP["promien"]; z = (D * w[None]).sum(1); b = int((z + 1e-3 * w).argmax()); q = D[b] * w
    return (U * q[:, None]).sum(0) / q.sum(), float(z[b])


def ogranicz(ucz, c, cn, lim):
    """Skraca ruch tak, by przewidziane przesunięcie punktu nie przekroczyło lim pikseli (tylko po ruchach próbnych)."""
    p = float(np.linalg.norm(ucz.Jc @ (cn - c))); return c + (cn - c) * min(1.0, lim / (p + 1e-9)) if ucz.np_ >= 6 else cn


def okres(sw, ucz, oi, war, n_max):
    n, gi, cele, D1 = 0, 0, [], B.dis(True)
    while n < n_max:
        c0, g, nowe = E.cel(sw, oi + ZIARNO, gi); o = sw.reset(c0); ut, _ = sw.punkt(); u, e, c, gg = ut.copy(), o["enkodery"].astype(float), c0.copy(), B.szary(o["rgb"][0]); ucz.nowy_cel(u, g); kroki = []; d0 = float(np.linalg.norm(g - ut)); lim, powrot, sonda = HP["krok0"], None, 1.0
        for _ in range(E.MAXR):
            if n >= n_max or (powrot is None and np.linalg.norm(u - g) <= E.STOP_PX):
                break
            if powrot is not None:
                cn = powrot[0].copy()
            else:
                ucz.Jc = ucz.Rm + ucz.jak(u, e, c)[0] if hasattr(ucz, "jak") else ucz.Rm; cn, _ = ucz.ruch(u, e, c, g)
                if war in SAMO:
                    cn = ogranicz(ucz, c, cn, lim) if ucz.np_ >= 6 else c + (cn - c) * sonda
                cn = np.clip(c + np.clip(cn - c, -E.AMAX, E.AMAX), -E.DOM, E.DOM); cn = cn if V.dozwolona(cn, sw.k, E.DOM) else c.copy()
            u0, G, zg, uczy, byl_powrot = u.copy(), [gg], 6.0, powrot is None, powrot is not None
            if war == "ideal" or byl_powrot:
                o = sw.krok(cn, E.KRW); G.append(B.szary(o["rgb"][0]))
            else:
                for _ in range(E.KRW):
                    o = sw.krok(cn, 1); G.append(B.szary(o["rgb"][0]))
            ut2, vis = sw.punkt()
            if war == "ideal":
                u = ut2.copy()
            elif byl_powrot:
                u, powrot = powrot[1].copy(), None
            elif war == "stare":
                for a, b in zip(G[:-1], G[1:]):
                    u = V.sledz(D1, a, b, u)[0]
            else:
                u, zg = glos(G, u)
                if war in SAMO:  # złączenie przewidywania (niepewność z filtru serwa) z pomiarem (niepewność z komisji)
                    a, sg = cn - c, HP["sig"][min(3, int(zg))]; S2 = float(a @ (ucz.P + E.HP["q_b"] * np.eye(6)) @ a) if ucz.np_ >= 6 else 1e9; m = u - u0; u = u0 + ucz.Jc @ a + S2 / (S2 + sg ** 2) * (m - ucz.Jc @ a)
            if war == "pew" and not byl_powrot:
                if zg < HP["zgoda"]:
                    powrot, uczy = (c.copy(), u0.copy()), False; lim = max(HP["krok_min"], min(lim, float(np.linalg.norm(u - u0))) * HP["skroc"]); sonda = max(0.25, sonda * HP["skroc"])
                else:
                    lim = min(HP["krok0"], lim * HP["wydluz"])
            kroki.append(dict(d=float(np.linalg.norm(ut2 - g)), d_ucz=float(np.linalg.norm(u - g)), sled=float(np.linalg.norm(u - ut2)), zgoda=zg, powrot=byl_powrot, dl=float(np.linalg.norm(ut2 - ut)), vis=bool(vis)))
            if uczy:
                r0 = E.HP["r"]; E.HP["r"] = HP["sig"][min(3, int(zg))] ** 2 if war in SAMO else r0; ucz.obserwuj(u0, e, c, cn, u0 + m if war in SAMO else u, None, g, None); E.HP["r"] = r0
            gg, e, c, ut, n = G[-1], o["enkodery"].astype(float), cn, ut2, n + 1
        if powrot is not None:  # budżet się skończył w stanie „nie wiem"
            pass
        dk = kroki[-1]["d"] if kroki else d0
        cele.append(dict(okres=oi, gi=gi, nowe=int(nowe), d0=d0, d=dk, trafiony=bool(kroki) and dk <= E.TRAF_PX, zadekl=powrot is None and float(np.linalg.norm(u - g)) <= E.STOP_PX, ruchy=len(kroki), kroki=kroki, n_po=n)); gi += 1
    return cele


def zycie(s, war, kat, okresy=2, n=E.OKR):
    """war = pomiar[+uczeń]: sam pomiar = serwo B; „+Wkotu” = zakotwiczony W5c z uczeniem serwa (e30_serwo)."""
    pom, _, nu = war.partition("+"); O = R / kat; O.mkdir(parents=True, exist_ok=True); f = O / f"s{s}_{war}.json"; W = json.load(open(f)) if f.exists() else dict(okresy=[])
    if len(W["okresy"]) >= okresy:
        return
    sw = E.Sw(s, 3090); ok, _ = E.swiaty(s)
    try:
        ucz = E.UB(dict(M=dict(W5c=None), mapa=np.zeros((7, 6))), sw.k, s)
        if nu:
            import pickle

            import e30_serwo as D
            ucz = D.WAR[nu](pickle.load(open(R / (f"logs/E28/e285/pakietA/modele_s{s}.pkl" if s >= 224 else f"logs/E28/e285/modele/s{s}.pkl"), "rb")), sw.k, s)
        if W["okresy"]:
            a = W["stan"]; ucz.ustaw((np.array(a[0]), np.array(a[1]), a[2]))
        for oi in range(len(W["okresy"]), okresy):
            t = time.time(); sw.ustaw(ok[oi][1]); cele = okres(sw, ucz, oi, pom, n); W["okresy"].append(dict(nazwa=ok[oi][0], cele=cele, sek=round(time.time() - t))); W["stan"] = [ucz.Rm.tolist(), ucz.P.tolist(), ucz.np_]
            tmp = f.with_suffix(".tmp"); json.dump(W, open(tmp, "w")); tmp.replace(f)
            print(s, war, ok[oi][0], "trafione", sum(x["trafiony"] for x in cele), "/", len(cele), "błąd śledzenia med", round(float(np.median([k["sled"] for x in cele for k in x["kroki"]])), 1), W["okresy"][-1]["sek"], "s", flush=True)
    finally:
        sw.w.zamknij()


if __name__ == "__main__":
    zycie(int(sys.argv[1]), sys.argv[2], sys.argv[3], *[int(x) for x in sys.argv[4:]])
