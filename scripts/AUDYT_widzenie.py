"""Audyt widzenia E9–E22: dokładne odtworzenie prób z E21 i zapis wszystkiego, co dostaje robot. Obrazy z wirtualnej kamery są tylko dla człowieka: żaden eksperyment ich nie używał.
  python scripts/AUDYT_widzenie.py → logs/AUDYT/widzenie.json"""
import base64
import io
import json
import sys
from pathlib import Path

import mujoco
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E22_niepewnosc as N  # noqa: E402
from E21 import *  # noqa: E402,F401,F403
import pickle  # noqa: E402

G, P, T, E9, SK, Z, Z1 = N.G, N.P, N.T, N.E9, N.SK, N.Z, N.Z1
WL = ["nachylenie x", "nachylenie y", "tarcie", "masa", "długość klocka", "napęd"]
KAM = mujoco.MjvCamera()
KAM.lookat[:], KAM.distance, KAM.azimuth, KAM.elevation = (0.0, -0.17, 0.03), 0.50, 90, -52


def zdjecie(w, r):
    r.update_scene(w.d, camera=KAM)
    b = io.BytesIO(); Image.fromarray(r.render()).save(b, "JPEG", quality=72)
    return base64.b64encode(b.getvalue()).decode()


def proba(sc, seed, j, zad, konf=0):
    d = pickle.load(open(G.OUT / "bieg" / "modele" / f"{sc[:2]}_1000_s{seed}.pkl", "rb"))["M"]
    zm, rng = sorted(set(G.SCEN[sc][0])), np.random.default_rng([seed, 225, int(sc[1])])
    for k in range(j + 1):
        u = np.zeros(6); u[zm] = rng.uniform(-1, 1, len(zm))
    w, kl = G.swiat(u, 970_000_000 + 1000 * seed + 10 * int(sc[1]) + j)
    w.m.geom_rgba[w.gk] = (0.15, 0.49, 0.88, 1)
    w.m.geom_rgba[mujoco.mj_name2id(w.m, mujoco.mjtObj.mjOBJ_GEOM, "stol")] = (0.86, 0.84, 0.80, 1)
    w.m.vis.headlight.ambient[:], w.m.vis.headlight.diffuse[:] = 0.45, 0.6  # tylko światło do zdjęć, fizyka bez zmian
    r, rob, iz = mujoco.Renderer(w.m, 360, 480), N.Robot(d["CREATE"]), P.ZADANIA.index(zad)
    s_ = [seed, 226, int(sc[1]), j, iz, konf]
    cel = Z.zadanie(zad, np.random.default_rng(s_), kl.half)
    w.rng = np.random.default_rng([*s_, 1])
    for x, y in zip(*T.sesja(w, kl, np.random.default_rng([*s_, 2]), Z1.K_DIAG)[:2]):
        rob.obserwuj(x, y)
    w.rng = np.random.default_rng([*s_, 3])
    K, ile, stary_jedz, stary_pchnij = [], [0], w._jedz, w.pchnij

    def jedz(*a, **k):
        o = stary_jedz(*a, **k); ile[0] += 1
        if ile[0] == 7 and K:
            K[-1]["obraz_w_trakcie"] = zdjecie(w, r)
        return o

    def pchnij(phi, sk, dl, przed=None):
        st = np.asarray(przed); F = E9.cechy(st, phi, sk, dl, P.SYM); ile[0] = 0
        y = np.asarray(rob(st[None], np.array([phi]), np.array([sk]), np.array([dl])))[0]
        K.append(dict(widzi=st.tolist(), prawda=w.stan().tolist(), akcja=[float(phi), float(sk), float(dl)], wejscie=F.tolist(), przewiduje=y.tolist(), przewidywany_stan=E9.nastepny(st, phi, y).tolist(), ukryte=rob.c.tolist(), obraz_przed=zdjecie(w, r)))
        t = w.czas_sym
        q = stary_pchnij(phi, sk, dl, przed=przed)
        K[-1].update(czas_s=w.czas_sym - t, widzi_po=q["po"].tolist(), prawda_po=w.stan().tolist(), skutek=E9.skutek(st, q["po"], phi, P.SYM).tolist(), obraz_po=zdjecie(w, r))
        return q
    w._jedz, w.pchnij = jedz, pchnij
    wy = P.proba("CREATE", rob, w, cel, np.random.default_rng([*s_, 4]), 4)
    st = next(q for q in json.loads((G.OUT / "bieg" / "zadania" / f"{sc[:2]}_s{seed}.json").read_text())["wyniki"] if (q["arm"], q["swiat"], q["zadanie"], q["konf"]) == ("CREATE", j, zad, konf))
    return dict(scenariusz=sc, seed=seed, swiat=j, zadanie=zad, wynik=wy, zgodne_z_E21=all(wy[k] == st[k] for k in ("sukces", "naruszenie", "pchniec")), nieznane={WL[i]: float(v) for i, v in zip(zm, N.D1.G.A.fizyka(u)[zm])}, half=list(map(float, kl.half[:2])),
                cel=dict(poz=cel.poz.tolist(), kat=cel.kat, tol_mm=cel.tol_mm, tol_deg=cel.tol_deg, zakazane=[list(v) for v in cel.zakazane], promien=cel.promien, start=cel.start.tolist()), kroki=K)


if __name__ == "__main__":
    L = [proba("S3 dwie", 480, 0, z) for z in P.ZADANIA] + [proba("S4 cztery", 480, 0, "przeszkoda")]  # pierwsze ziarno, pierwszy świat, pierwsza konfiguracja; bez wybierania udanych
    X, Y, U, S = G.zycie("S4 cztery", 480, 1000)
    o = dict(proby=L, dziecinstwo=dict(X=X[:8].tolist(), Y=(Y[:8] * SK).tolist(), n=len(X)))
    t = np.array([k["czas_s"] for q in L for k in q["kroki"]])
    e = np.array([np.r_[np.abs(np.array(k["widzi"])[:2] - np.array(k["prawda"])[:2]) * 1e3, abs(np.degrees(k["widzi"][2] - k["prawda"][2]))] for q in L for k in q["kroki"]])
    o["czas_pchniecia_s"] = dict(srednio=float(t.mean()), min=float(t.min()), maks=float(t.max()), n=len(t))
    Path("logs/AUDYT").mkdir(exist_ok=True)
    Path("logs/AUDYT/widzenie.json").write_text(json.dumps(o))
    for q in L:
        print(q["scenariusz"], q["zadanie"], q["wynik"], "zgodne:", q["zgodne_z_E21"], "nieznane:", q["nieznane"], "c:", np.round(q["kroki"][0]["ukryte"], 2), "krok 1 wejście:", np.round(q["kroki"][0]["wejscie"], 2))
    print(o["czas_pchniecia_s"], "średnia różnica widzi−prawda", e.mean(0))
