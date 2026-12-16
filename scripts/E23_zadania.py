"""E23, pilot: całe próby z obrazu. Dzieciństwo z oczami → CREATE (E21) → planista E19 w nowych światach; robot dostaje wyłącznie zdjęcia. Obrys klocka też z obrazu.
  python scripts/E23_zadania.py --tryb V1 --kam gora --seed 140 [--war "ciepłe światło"] [--zapis]"""
import argparse
import base64
import json
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E23 as V  # noqa: E402
import E21_rozwoj as R  # noqa: E402
import E22_niepewnosc as N  # noqa: E402
from E21 import *  # noqa: E402,F401,F403

G, P, T, E9, W, SYM = V.G, V.P, V.T, V.E9, V.W, V.P.SYM
OUT = V.OUT / "pilot"


def jpg(x, q=80):
    return base64.b64encode(cv2.imencode(".jpg", cv2.cvtColor(x, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, q])[1]).decode()


def rama(geo, p):
    """Rogi prostopadłościanu (dół i góra) na obrazie: to, w co wierzy robot."""
    c, n = np.cos(p[2]), np.sin(p[2]); a, b = W.ROGI[:, 0] * p[3], W.ROGI[:, 1] * p[4]
    return geo.kam.rzut_kal(np.column_stack([p[0] + a * c - b * n, p[1] + a * n + b * c, W.ROGI[:, 2] * 2 * geo.half[2]])).round(1).tolist()


def main(a):
    torch.set_num_threads(1)
    sc = next(q for q in G.SCEN if q.startswith(a.sc)); zm = sorted(set(G.SCEN[sc][0]))
    X, Y, *_ = V.zycie_oczy(sc, a.seed, 1000, a.tryb, a.kam)
    T_ = G.Tworca(); R.zyj_create(X, Y, T_, 1000, G.KROK_T)
    S_ = N.Samowiedza(T_.mod, X, Y)
    siec, tlo = None if a.tryb in ("V0", "V1") else V.wczytaj_siec(a.tryb, a.kam, 140), V.puste(a.kam, 140) if a.tryb != "V0" else None
    rng, Wy, Z, t0 = np.random.default_rng([a.seed, 235, int(a.sc[1])]), [], [], time.time()
    for j in range(a.swiatow):
        u = np.zeros(6); u[zm] = rng.uniform(-1, 1, len(zm))
        for iz, zad in enumerate(P.ZADANIA):
            s_ = [a.seed, 236, j, iz]
            w, kl = V.swiat(u, 985_000_000 + 1000 * a.seed + 10 * j + iz)
            if a.tryb != "V0":
                w.oczy(V.Wzrok(a.tryb, V.kamera(kl, a.kam, V.WAR[a.war], j), tlo, siec))
            cel = N.Z.zadanie(zad, np.random.default_rng(s_), kl.half); pr_half = np.array(kl.half[:2])
            rob = N.Robot(T_.mod)
            for x, y in zip(*T.sesja(w, kl, np.random.default_rng([*s_, 2]), 5)[:2]):
                rob.obserwuj(x, y)
            if a.tryb != "V0" and w.ost is not None:
                cel.half = np.clip(w.ost["half"], 0.008, 0.045)  # planista zna tylko obrys zobaczony
            K, st_p, plan, st_pl = [], w.pchnij, {}, P.planuj

            def planuj(model, w_, cel_, st, rng_, H_):
                A, J = st_pl(model, w_, cel_, st, rng_, H_); q, x = A[int(np.argmin(J))], np.array(st)[None]; T3 = [x[0]]
                for b in q:  # przewidywana trajektoria całego planu (4 ruchy)
                    x = E9.nastepny(x, b[None, 0], np.asarray(model(x, *b[None].T))); T3.append(x[0])
                plan["tor"] = np.array(T3); return A, J

            def pchnij(phi, sk, d, przed=None):
                st = np.asarray(przed); y = np.asarray(rob(st[None], np.array([phi]), np.array([sk]), np.array([d])))[0]; n1 = E9.nastepny(st, phi, y)
                k = dict(widzi=st.tolist(), prawda=w.stan().tolist(), akcja=[float(phi), float(sk), float(d)], przewiduje=n1.tolist(), ukryte=rob.c.tolist())
                if a.zapis and a.tryb != "V0":
                    g, h2 = w.wzrok.geo, cel.half; A_, B_ = V.PP.punkty_pchniecia(st, phi, sk, d)
                    k.update(obraz=jpg(w.obraz), maska=jpg(np.repeat((w.ost["maska"] if w.ost else np.zeros(w.obraz.shape[:2], bool)).astype(np.uint8)[..., None] * 255, 3, 2), 60), rama=rama(g, [*st, *h2]), rama_przew=rama(g, [*n1, *h2]), strzalka=g.kam.rzut_kal(np.array([[*A_, 0.015], [*B_, 0.015]])).round(1).tolist(), pewnosc=None if w.ost is None else w.ost.get("pewnosc"))
                    v_ = np.sqrt(S_.ocen(E9.cechy(st, phi, sk, d, SYM)[None], rob)[S_.naj][0]) * V.SK; t_ = np.linspace(0, 6.283, 25); al = st[2] + phi
                    el = np.array([[n1[0] + v_[0] * np.cos(b) * np.cos(al) - v_[1] * np.sin(b) * np.sin(al), n1[1] + v_[0] * np.cos(b) * np.sin(al) + v_[1] * np.sin(b) * np.cos(al), 0.0] for b in t_])
                    kont = [] if w.ost is None else max(cv2.findContours(w.ost["maska"].astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0], key=len)[:, 0].tolist()
                    k.update(niepewnosc=g.kam.rzut_kal(el).round(1).tolist(), niepewnosc_mm=float(np.hypot(*v_[:2]) * 1e3), niepewnosc_st=float(np.degrees(v_[2])), kontur=kont, plan=g.kam.rzut_kal(np.column_stack([plan["tor"][:, :2], np.zeros(len(plan["tor"]))])).round(1).tolist())
                    if siec is not None:
                        with torch.no_grad():
                            lm, sr, kt, _ = siec(W.wejscie([w.obraz]))
                        k["mapa"] = jpg(cv2.applyColorMap((cv2.resize(torch.sigmoid(lm)[0].numpy(), (320, 240)) * 255).astype(np.uint8), cv2.COLORMAP_INFERNO)[..., ::-1], 70)
                        k["punkt"] = [float((sr[0, 0] + 1) / 2 * 319), float((sr[0, 1] + 1) / 2 * 239), float(kt[0, 0]), float(kt[0, 1])]
                q = st_p(phi, sk, d, przed=przed)
                k.update(widzi_po=q["po"].tolist(), prawda_po=w.stan().tolist())
                if a.zapis and a.tryb != "V0":
                    k.update(obraz_po=jpg(w.obraz), rama_po=rama(g, [*q["po"], *h2]), tor=g.kam.rzut_kal(np.column_stack([np.array(w.tor)[::6, :2], np.zeros(len(w.tor[::6]))])).round(1).tolist())
                K.append(k); return q
            w.pchnij = pchnij
            P.planuj = planuj
            try:
                wy = P.proba("CREATE", rob, w, cel, np.random.default_rng([*s_, 4]), 4)
            finally:
                P.planuj = st_pl
            Wy.append(dict(swiat=j, zadanie=zad, brak=getattr(w, "brak", 0), klatek=getattr(w, "klatek", 0), **wy))
            if a.zapis and j == 0:
                g = w.wzrok.geo; stref = [[g.kam.rzut_kal(np.array([x, y, 0.0])).round(1).tolist() for x, y in ((z[0], max(z[2], -.30)), (z[1], max(z[2], -.30)), (z[1], min(z[3], -.09)), (z[0], min(z[3], -.09)))] for z in cel.zakazane]
                kolo = [g.kam.rzut_kal(np.array([cel.poz[0] + .015 * np.cos(q), cel.poz[1] + .015 * np.sin(q), 0.0])).round(1).tolist() for q in np.linspace(0, 6.283, 25)]
                Z.append(dict(zadanie=zad, wynik=wy, kroki=K, strefy=stref, cel=rama(g, [*cel.poz, cel.kat, *cel.half]) if cel.kat is not None else None, kolo=kolo, tryb=a.tryb, kam=a.kam, war=a.war))
    o = dict(tryb=a.tryb, kam=a.kam, war=a.war, sc=a.sc, seed=a.seed, osi=T_.K, prob=len(Wy), sukces=float(np.mean([q["sukces"] for q in Wy])), naruszenie=float(np.mean([q["naruszenie"] for q in Wy])), brak=sum(q["brak"] for q in Wy), klatek=sum(q["klatek"] for q in Wy), czas_s=time.time() - t0)
    with open(OUT / "zadania.jsonl", "a") as f:
        f.write(json.dumps(o, ensure_ascii=False) + "\n")
    if a.zapis:
        (OUT / f"wizualizacja_{a.tryb}_{a.kam}_{list(V.WAR).index(a.war)}.json").write_text(json.dumps(Z))
    print(o, flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--tryb", default="V1"); ap.add_argument("--kam", default="gora"); ap.add_argument("--seed", type=int, default=140); ap.add_argument("--sc", default="S3"); ap.add_argument("--war", default="dzieciństwo"); ap.add_argument("--swiatow", type=int, default=6); ap.add_argument("--zapis", action="store_true")
    main(ap.parse_args())
