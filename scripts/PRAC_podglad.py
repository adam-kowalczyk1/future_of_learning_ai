"""Pracownia w MuJoCo na żywo: okno mujoco.viewer, jedna sesja (TYLKO symulacja). Gra uczeń bayesowski (bez modelu językowego, za darmo).
Użycie: .venv/bin/mjpython scripts/PRAC_podglad.py [--seed 0 --warstwa T0 --tryb idealny --tempo 1.0]
Zamknięcie okna kończy program. Po kryterium albo 30 ruchach zaczyna się następne prawo."""
import argparse
import sys
import time
from pathlib import Path

import mujoco.viewer
import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parent)]
import PRAC_E1 as M  # noqa: E402
from src.sim import pracownia_mj as MJ  # noqa: E402

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--warstwa", default="T0")
    ap.add_argument("--tryb", default="idealny", choices=["idealny", "realny"])
    ap.add_argument("--tempo", type=float, default=1.0, help="ile razy szybciej niż w rzeczywistości")
    a = ap.parse_args()
    P = M.przestrzen()
    S = MJ.Stol(a.tryb, a.seed)
    with mujoco.viewer.launch_passive(S.m, S.d, show_left_ui=False, show_right_ui=False) as v:
        v.cam.lookat[:], v.cam.distance, v.cam.azimuth, v.cam.elevation = (0, -0.17, 0.03), 0.75, 90, -50
        st = dict(n=0, t=time.time(), napis="", lewy="")

        def klatka():
            st["n"] += 1
            if st["n"] % 8:  # 8 kroków po 2 ms ≈ 60 klatek/s
                return
            if not v.is_running():
                raise SystemExit
            v.sync()
            st["t"] = max(st["t"] + 8 * S.m.opt.timestep / a.tempo, time.time() - 0.1)
            time.sleep(max(0.0, st["t"] - time.time()))

        def tekst(lewy, prawy):
            v.set_texts((mujoco.mjtFontScale.mjFONTSCALE_150, mujoco.mjtGridPos.mjGRID_TOPLEFT, lewy, prawy))

        S.klatka = klatka
        for seed in range(a.seed, 10 ** 6):
            nr, h = next((i, x) for i, (w, x, _) in enumerate(M.uklad_warstwy(seed)) if w == a.warstwa)
            prawo, u, seria = (P.prawo(h) if a.warstwa != "G+" else M.B.G_PLUS_B[h]), M.UCZNIOWIE["BAYES_EIG"](rng=np.random.default_rng([seed, nr, 5]), tau_b=0.34, eps=0.0003), 0
            n_got, e = 0, M.E.przyklad(prawo, seed * 1000 + nr, 0, 0)
            for ruch in range(1, M.BUDZET + 1):
                S.do_zapasu()
                S.pokaz_przyklad(e)
                rodzaj, co = u.akcja(e)
                st["t"] = time.time()
                tekst("Ruch\nRodzaj\nSeria", f"{ruch} / {M.BUDZET}\n{'PROBA' if rodzaj == 'gotowe' else 'PYTANIE'}\n{seria} / 3")
                if rodzaj == "gotowe":
                    o = S.wykonaj_probe(e, co)
                    lampa = bool((o >= 0).all() and prawo.plansze(np.vstack([e, o])[None])[0])
                    seria, n_got = (seria + 1 if lampa else 0), n_got + 1
                else:
                    o = S.wykonaj_pytanie(co)
                    lampa = bool((o >= 0).all() and prawo.rzedy(o[None], e)[0])
                S.lampa(lampa)
                tekst("Ruch\nRodzaj\nLampa\nSeria", f"{ruch} / {M.BUDZET}\n{'PROBA' if rodzaj == 'gotowe' else 'PYTANIE'}\n{'TAK' if lampa else 'NIE'}\n{seria} / 3")
                S._krok(500)  # sekunda na obejrzenie lampy
                if (o >= 0).all():
                    u.wynik(rodzaj, o, lampa)
                if seria == M.Z_RZEDU:
                    tekst("KRYTERIUM", f"po {ruch} ruchach")
                    S._krok(1500)
                    break
                if rodzaj == "gotowe":
                    e = M.E.przyklad(prawo, seed * 1000 + nr, 0, n_got)
