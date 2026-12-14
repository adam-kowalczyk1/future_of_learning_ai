"""E15-B (długość dzieciństwa) i E15-C (różnorodność dzieciństwa) — dodatkowe eksperymenty eksploracyjne (rejestracja w PREREG przed pomiarem; nie wchodzą do werdyktu E15).
Wspólne z E15: świat, ocena, ćwiczenia, model, zmiany rdzenia z logs/E15/wybor_zmian.json, harmonogram. Wyniki: logs/E15/bc/<klocek>_s<ziarno>.json.
E15-B: łączny budżet 2300 pchnięć na zadanie; dzieciństwo K3 przez c × 2300 pchnięć (c = 0, 10, 25, 50, 75%) na zwykłym świecie, potem (1 − c) × 2300 pchnięć na zadaniu (reguła „cel”).
E15-C: dzieciństwo K3 o 2000 pchnięć w trzech wersjach — stabilny świat (to samo co K3 z biegu głównego), różne światy (5 × 400 pchnięć: zwykły + 4 zmiany z puli dzieciństwa,
  rozłącznej z rodzinami zmian testowych oprócz tarcia w przeciwnym kierunku), stopniowa trudność (800 zwykłych, potem 400 × tarcie 0,8, 0,65, 0,5) — potem 300 pchnięć na każdym zadaniu."""
import argparse
import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E15  # noqa: E402
from E15 import E9, R4, STOL  # noqa: E402

E15.ZMIANY.update(tarcie05=[dict(przyczyna="tarcie", mnoznik=0.5)], masa05=[dict(przyczyna="masa", mnoznik=0.5)], naped09=[dict(przyczyna="naped", droga=0.9)],
                  srodekm=[dict(przyczyna="srodek", mm=[-8.0, 0.0])], tarcie08=[dict(przyczyna="tarcie", mnoznik=0.8)], tarcie065=[dict(przyczyna="tarcie", mnoznik=0.65)])
RAZEM = 2300
PROC = (10, 25, 50, 75)
RAZNE = ("zwykly", "tarcie05", "masa05", "naped09", "srodekm")
TRUDNOSC = (("zwykly", 800), ("tarcie08", 400), ("tarcie065", 400), ("tarcie05", 400))


def plan_rozne(seed):
    r = np.random.default_rng([seed, 55]).permutation(len(RAZNE))
    return [(RAZNE[i], 400) for i in r]


def faza1_plan(body, seed, plan, lr=None, kroki=300):
    """Dzieciństwo K3 (LP z E9) z wymianą świata między odcinkami planu [(zmiana, n), …]; odcinek „zwykly” = E9.Pchanie jak w E9. Model, statystyki rejonów i generatory ciągłe."""
    torch.manual_seed(seed)
    lr = E15.lr_body(body) if lr is None else lr
    k = E9.BODIES[body]
    sym = k.sym
    rng = np.random.default_rng(5000 + seed)
    M = E15._na_modelE(E9.Model(seed, lr), seed, lr)
    hist = [[] for _ in range(E9.K_REG)]
    t_all = 0
    for idx, (zm, n) in enumerate(plan):
        w = E9.Pchanie(k, seed=1000 + seed + 100 * idx, lata=True) if zm == "zwykly" else E15.Ukryty(k, seed=1000 + seed + 100 * idx, zmiany=E15.ZMIANY[zm], lata=True)
        c = E15.Cwicz(M, k, w, rng, "lp", hist)
        for t in range(n):
            wyn = c.krok()
            if wyn is not None:
                M.dodaj(*wyn)
            t_all += 1
            if t_all % 25 == 0 and len(M.X) >= 8:
                M.ucz(kroki)
    return M, c.hist


class BC(E15.Jednostka):
    def model_B(self, proc):
        f = self.dir / f"f1_B{proc}_{self.body}_s{self.seed}.pt"
        if not f.exists():
            n1 = int(round(proc / 100 * RAZEM))
            M, hist = faza1_plan(self.body, self.seed, [("zwykly", n1)])
            E15.zapisz_model(M, hist, f)
        return E15.wczytaj_model(f, self.seed, self.lr)

    def model_C(self, wariant):
        f = self.dir / f"f1_C{wariant}_{self.body}_s{self.seed}.pt"
        if not f.exists():
            plan = plan_rozne(self.seed) if wariant == "rozne" else list(TRUDNOSC)
            M, hist = faza1_plan(self.body, self.seed, plan)
            E15.zapisz_model(M, hist, f)
        return E15.wczytaj_model(f, self.seed, self.lr)

    def zad_B(self, proc, j):
        zm = E15.harmonogram(self.seed, E15.zmiany_rdzenia())[j]
        n2 = RAZEM - int(round(proc / 100 * RAZEM))

        def licz():
            M, hist = self.model_B(proc) if proc else (E15.nowy_model(self.seed + 888, self.lr), [[] for _ in range(E9.K_REG)])
            oc = tuple(sorted({0, 50, 100, 200, 300, n2}))
            r, M, hist = E15.faza2(M, hist, self.body, self.seed, zm, "cel", 30 + j, n=n2, oceny=oc, stare=False)
            r["zmiana"], r["n_dziecinstwa"], r["n_zadania"] = zm, RAZEM - n2, n2
            return r
        return self.zrob(f"B{proc}|cel|N{j}", licz)

    def zad_C(self, wariant, j):
        zm = E15.harmonogram(self.seed, E15.zmiany_rdzenia())[j]

        def licz():
            M, hist = self.model_C(wariant)
            r, M, hist = E15.faza2(M, hist, self.body, self.seed, zm, "cel", j)
            r["zmiana"] = zm
            return r
        return self.zrob(f"C{wariant}|cel|N{j}", licz)


def uruchom(body, seed, tag="bc", b=True, c=True):
    J = BC(body, seed, tag)
    if c:
        for wariant in ("rozne", "trudnosc"):
            for j in range(3):
                J.zad_C(wariant, j)
    if b:
        for proc in (0,) + PROC:
            for j in range(3):
                J.zad_B(proc, j)
    J.w["koniec"] = time.strftime("%Y-%m-%d %H:%M:%S")
    J.plik.write_text(__import__("json").dumps(J.w))


if __name__ == "__main__":
    torch.set_num_threads(1)
    ap = argparse.ArgumentParser()
    ap.add_argument("--do", required=True)
    ap.add_argument("--ziarna", type=int, nargs="+", default=list(range(12)))
    ap.add_argument("--tag", default="bc")
    a = ap.parse_args()
    import os
    d = E15.OUT / a.tag
    d.mkdir(parents=True, exist_ok=True)
    koniec = time.mktime(time.strptime(a.do, "%Y-%m-%d %H:%M"))
    for s in a.ziarna:
        for b in ("KW", "PR"):
            if time.time() > koniec:
                print("limit czasu", flush=True)
                sys.exit()
            plik = d / f"{b}_s{s}.json"
            if plik.exists() and '"koniec"' in plik.read_text():
                continue
            try:
                os.close(os.open(d / f"{b}_s{s}.claim", os.O_CREAT | os.O_EXCL | os.O_WRONLY))
            except FileExistsError:
                continue
            print(f"BC {b} s{s} start {time.strftime('%H:%M:%S')}", flush=True)
            uruchom(b, s, a.tag)
            print(f"BC {b} s{s} koniec {time.strftime('%H:%M:%S')}", flush=True)
