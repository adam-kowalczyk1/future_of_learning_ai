"""E28-B, tanie kontrole przed treningiem (robot pilotażowy 198):
1) egzamin: zakotwiczenie piksela w punkcie ciała i rzut z powrotem (błąd powinien być ~0 px);
2) granica dokładności ucznia: punkty śledzone jego własnym przepływem optycznym (DIS) przez ruch z dzieciństwa E27 (0,6 s, klatki co 1/30 s)
   wobec prawdziwego rzutu tego samego punktu ciała; dwa ustawienia DIS i przepływ bezpośredni start→koniec.
Kamera wg dopisku 1 (dalej i z boku), obraz 480×640. → logs/E28/kontrole_e28b.json"""
import json
import sys
from pathlib import Path

import cv2
import mujoco
import numpy as np

R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R))
from src.sim.so101_zmysly import Swiat  # noqa: E402


def lookat(C, T):
    f = np.subtract(T, C); f = f / np.linalg.norm(f); r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, f)
    q = np.zeros(4); mujoco.mju_mat2Quat(q, np.stack([r, u, -f], 1).reshape(-1)); return q


def dis(gladki):
    d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    if not gladki:
        d.setUseSpatialPropagation(False); d.setVariationalRefinementIterations(0)
    return d


def probka(F, uv):
    """Dwuliniowe próbkowanie przepływu F [H,W,2] w punktach uv [k,2]."""
    return np.stack([cv2.remap(F[..., i], uv[:, 0].astype(np.float32).reshape(-1, 1), uv[:, 1].astype(np.float32).reshape(-1, 1), cv2.INTER_LINEAR).ravel() for i in range(2)], 1)


if __name__ == "__main__":
    w = Swiat(robot=198, rozmiar=(480, 640)); z = w.zmysly; r = np.random.default_rng([198, 9]); wyn = {}
    try:
        C = (0.8, 0.25, 0.55); w.kamera(nazwa="front", pos=C, quat=lookat(C, (0.1, -0.02, 0.12)))
        o = z.krok(z.obserwuj()["komenda"], 15); a = o["komenda"].copy()
        # 1) zakotwiczenie i rzut bez ruchu
        mr = w.prawda()["maska_ramienia"]; v, u = np.nonzero(mr); i = r.choice(len(u), 200, replace=False); uv = np.c_[u[i], v[i]].astype(float)
        k = w.punkty(uv); p = w.rzut(); e = np.linalg.norm(p["uv"] - uv, axis=1)
        wyn["kotwica_rzut_px"] = dict(mediana=float(np.median(e[k["na_ramieniu"]])), max=float(e[k["na_ramieniu"]].max()), na_ramieniu=int(k["na_ramieniu"].sum()), widoczne=int(p["widoczny"][k["na_ramieniu"]].sum()))
        wyn["ramie_px_480x640"] = int(mr.sum())
        # 2) śledzenie przez ruchy jak w dzieciństwie E27
        B = {"gladki": [], "surowy": [], "bezposredni": [], "przesuniecie": [], "widoczne": []}
        D1, D2 = dis(True), dis(False)
        for ruch in range(20):
            mr = w.prawda()["maska_ramienia"]; v, u = np.nonzero(mr); i = r.choice(len(u), min(100, len(u)), replace=False); uv0 = np.c_[u[i], v[i]].astype(float)
            k = w.punkty(uv0); j = r.choice(6, r.integers(1, 3), replace=False); a2 = a.copy(); a2[j] = r.uniform(-0.5, 0.5, len(j))
            klatki = [cv2.cvtColor(z.obserwuj()["rgb"][0], cv2.COLOR_RGB2GRAY)]
            for _ in range(18):
                klatki.append(cv2.cvtColor(z.krok(a2, 1)["rgb"][0], cv2.COLOR_RGB2GRAY))
            p = w.rzut(); ok = k["na_ramieniu"] & p["widoczny"]
            for nazwa, D in (("gladki", D1), ("surowy", D2)):
                x = uv0.copy()
                for t in range(18):
                    x = x + probka(D.calc(klatki[t], klatki[t + 1], None), x)
                B[nazwa] += list(np.linalg.norm(x - p["uv"], axis=1)[ok])
            x = uv0 + probka(D1.calc(klatki[0], klatki[-1], None), uv0); B["bezposredni"] += list(np.linalg.norm(x - p["uv"], axis=1)[ok])
            B["przesuniecie"] += list(np.linalg.norm(p["uv"] - uv0, axis=1)[ok]); B["widoczne"].append(float(ok.mean()))
            a = a2
        wyn["sledzenie_px"] = {k_: dict(mediana=round(float(np.median(v_)), 2), p90=round(float(np.percentile(v_, 90)), 2)) for k_, v_ in B.items() if k_ != "widoczne"}
        wyn["widoczne_po_ruchu"] = round(float(np.mean(B["widoczne"])), 3)
        cv2.imwrite(str(R / "logs/E28/kontrole_e28b_klatka.png"), cv2.cvtColor(z.obserwuj()["rgb"][0], cv2.COLOR_RGB2BGR))
    finally:
        w.zamknij()
    (R / "logs/E28/kontrole_e28b.json").write_text(json.dumps(wyn, indent=1, ensure_ascii=False)); print(json.dumps(wyn, ensure_ascii=False))
