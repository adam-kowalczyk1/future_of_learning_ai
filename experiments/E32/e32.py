"""E32: czy robot może nie gubić z oczu punktu, którym steruje. Świat, cele, budżet, uczeń C, płynna komenda i model śledzenia: zamrożone E31 (e31.py, jednostki.py, modele31.py).
Nowe jest tylko zachowanie w trakcie ruchu (okres32). Obraz co 6 klatek, tylko klatki do bieżącej.
  I  prawda zawsze (= C@ideal z E31)          T  BootsTAPIR 512, zawsze ufa pomiarowi (= C@tapir512 z E31)     [oba: niezmieniony kod E31]
  S  BootsTAPIR 512 + stop: przy pewności < 0,5 komenda wraca od razu do ostatniego pewnego spojrzenia, w tym samym ruchu; planer woli potem inne napędy niż te, których ruch skończył się zgubieniem
  S0 jak S, bez omijania napędów (pilotaż)
  O, O0  jak S, S0, ale oko bezbłędne: prawdziwe położenie i pewność 1 tylko wtedy, gdy punkt widać (uprzywilejowane)
  K  BootsTAPIR 512, bez stopu; przy niepewności na końcu ruchu podstawia własne przewidywanie
  OK jak K, ale z bezbłędnym okiem (dodane po bramce, tylko pilotaż): przejazd na ślepo na własnym przewidywaniu
  L  jak wybrane S, ale pewność spojrzeń losowana z zapisów pilotażu (kontrola)
  python e32.py ROBOT KATALOG WARIANT[,...] [ZIARNO_CELÓW]   okresy Z1–Z4, życie zaczyna się od Z1 (jak część W w E31)"""
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "E31"))
import e31 as Q  # noqa: E402
import jednostki as J  # noqa: E402

E, V, R = Q.E, Q.V, Q.R
PROG, NKL, KARA = 0.5, 6, 0.9
WAR = dict(OK=("oko", "zgad", False), S=("tapir512", "stop", True), S0=("tapir512", "stop", False), O=("oko", "stop", True), O0=("oko", "stop", False), K=("tapir512", "zgad", False), L=("tapir512", "los", True), L0=("tapir512", "los", False))


class C32(J.C):
    """Uczeń C z E31; jedyna różnica: gdy krok szedłby w stronę zmiany komend, która skończyła się zgubieniem punktu (s.zle), napędy, które najbardziej się do niej przyczyniły, są do 10 razy droższe, więc punkt przesuwają inne.
    (Kara za sam kierunek nic nie daje: każdy ruch o tym samym skutku w obrazie ma tę samą składową wzdłuż kroku o najmniejszej normie.)"""
    zle = ()

    def ruch(s, u, e, c, g):
        cn, pred = super().ruch(u, e, c, g); D = [z for z in s.zle[-2:] if z @ (cn - c) > 0]
        if not D:
            return cn, pred
        W = np.diag(1 - KARA * np.max([(z / np.abs(z).max()) ** 2 for z in D], axis=0)); A = s.Rm + s.jak2(u, e, c); d = W @ A.T @ np.linalg.solve(A @ W @ A.T + E.HP["mu"] * np.eye(2), g - u); d *= min(1.0, E.AMAX / (np.abs(d).max() + 1e-9))
        for _ in range(8):
            cn = np.clip(c + d, -E.DOM, E.DOM)
            if V.dozwolona(cn, s.k, E.DOM):
                return cn, pred
            d = d / 2
        return c.copy(), pred


def spojrz(oko, sw, rgb):
    if oko is None:
        u, v = sw.punkt(); return u, float(v)
    p, w = oko.krok(rgb); return p[0], float(w[0])


def okres32(sw, ucz, oi, oko, tryb, unik, n_max=E.OKR, losy=None):
    n, gi, cele = 0, 0, []
    while n < n_max:
        c0, g, nowe = E.cel(sw, oi + Q.ZIARNO, gi); o = sw.reset(c0); u, _ = sw.punkt(); e, c, ut, zm = o["enkodery"].astype(float), c0.copy(), u.copy(), True; ucz.nowy_cel(u, g); ucz.zle = []; d0 = float(np.linalg.norm(g - u)); kroki = []; pewne, wroc, skala = (c.copy(), u.copy()), False, 1.0
        if oko:
            oko.start(o["rgb"][0].copy(), np.array([u], float))
        for _ in range(E.MAXR):
            if n >= n_max or (not wroc and np.linalg.norm(u - g) <= E.STOP_PX):
                break
            cn, _ = ucz.ruch(u, e, c, g); cn = np.clip(c + np.clip((cn - c) * skala, -E.AMAX, E.AMAX), -E.DOM, E.DOM); cn = pewne[0].copy() if wroc else cn if V.dozwolona(cn, sw.k, E.DOM) else c.copy()
            plan, zw, byl, stop, dobra, P, t0 = cn.copy(), zm, wroc, 0, c.copy(), [], 0.0; los = None if losy is None else losy[int(byl)][int(ucz.los.integers(len(losy[int(byl)])))]
            for i in range(1, E.KRW // 3 + 1):  # komenda zmienia się co 3 klatki, spojrzenie co 6
                kom = dobra if stop else Q.rampa(c, plan, 3 * i); o = sw.krok(kom, 3)
                if 3 * i % NKL == 0:
                    t = time.time(); m, w = spojrz(oko, sw, o["rgb"][0].copy() if oko else None); t0 += time.time() - t; w = w if los is None else los[len(P)]; P.append((m, w))
                    if tryb != "zgad" and not byl and not stop:
                        if w >= PROG:
                            dobra = np.array(kom, float)
                        else:
                            stop = 3 * i
            cn = np.array(kom, float); m, w = P[-1]; m = np.asarray(m, float); zm = w >= PROG; pred = ucz.przewiduj(u, e, c, cn); u2 = m if zm else pewne[1].copy() if byl else np.asarray(pred, float)
            if tryb != "zgad":
                wroc = not zm and not byl; zgub = bool(stop) or wroc; skala = 0.5 * skala if zgub else min(1.0, 1.5 * skala) if zm and not byl else skala; pewne = (cn.copy(), u2.copy()) if zm else pewne; dk = plan - c
                if unik and zgub and np.linalg.norm(dk) > 1e-6:
                    ucz.zle.append(dk / np.linalg.norm(dk))
            ut2, vis = sw.punkt(); e2 = o["enkodery"].astype(float); n += 1
            if zm and zw:
                ucz.obserwuj(u, e, c, cn, u2, e2, g, pred)
            kroki.append(dict(c=c.round(4).tolist(), cn=cn.round(4).tolist(), plan=plan.round(4).tolist(), e=e.round(4).tolist(), e2=e2.round(4).tolist(), u=ut.round(2).tolist(), u2=ut2.round(2).tolist(), pred=np.round(pred, 2).tolist(), d=float(np.linalg.norm(ut2 - g)), vis=bool(vis), m=u2.round(2).tolist(), w=round(w, 3), zm=bool(zm), powrot=bool(byl), stop=int(stop), spoj=[round(float(x[1]), 3) for x in P], ms=round(1e3 * t0), **ucz.zapis()))
            u, ut, e, c = u2, ut2, e2, cn
        dk = kroki[-1]["d"] if kroki else d0
        cele.append(dict(gi=gi, nowe=int(nowe), g=np.round(g, 2).tolist(), d0=d0, d=dk, trafiony=bool(kroki) and dk <= E.TRAF_PX, ruchy=len(kroki), kroki=kroki, n_po=n)); gi += 1
    return cele


def bieg(s, kat, war):
    O = R / kat; O.mkdir(parents=True, exist_ok=True); sw, MOD, siec = None, Q.model(s), None
    try:
        for w in war:
            f = O / f"s{s}_{w}.json"
            if f.exists():
                continue
            sw = sw or E.Sw(s, 3101); ok, _ = Q.swiaty31(s, sw); t = time.time(); W = []
            if w in "IT":
                ucz = J.C(MOD, sw.k, s); pom = Q.Pomiar("ideal" if w == "I" else "tapir512")
            else:
                oko, tryb, unik = WAR[w]; ucz = C32(MOD, sw.k, s); ucz.los = np.random.default_rng([s, 3201, Q.ZIARNO]); losy = json.load(open(R / "logs/E32/losy.json")) if tryb == "los" else None
                if oko == "tapir512":
                    import modele31
                    siec = siec or modele31.MODELE[oko]()
            for oi in range(1, 5):
                sw.ustaw(ok[oi][1]); W.append(dict(nazwa=ok[oi][0], cele=Q.okres(sw, ucz, oi, pom=pom) if w in "IT" else okres32(sw, ucz, oi, siec if oko == "tapir512" else None, tryb, unik, losy=losy)))
            f.with_suffix(".tmp").write_text(json.dumps(dict(robot=s, wariant=w, ziarno=Q.ZIARNO, okresy=W, czas_s=round(time.time() - t)))); f.with_suffix(".tmp").replace(f)
            print(time.strftime("%H:%M:%S"), s, w, [sum(c["trafiony"] for c in o["cele"]) for o in W], round(time.time() - t), "s", flush=True)
    finally:
        if sw:
            sw.w.zamknij()


if __name__ == "__main__":
    bieg(int(sys.argv[1]), sys.argv[2], sys.argv[3].split(","))
