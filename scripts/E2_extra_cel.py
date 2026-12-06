"""E2 — analiza dodatkowa, NIEZAREJESTROWANA (2026-12-06, po przeglądzie): klasyka z celem przesuniętym na chwilę przyłożenia.

Klasyka z Iteracji 91 celowała w bieżący cel, a polecenie działa po d krokach; na celu ruchomym to ją osłabia (w E1 na
zdrowym ramieniu J 0,109 → 0,076). Te same wzmocnienia co w biegu głównym (strojone na celach nieruchomych, więc przesunięcie
ich nie zmienia), ta sama siatka opóźnienie × tarcie × zadanie; przesunięcie o opóźnienie nominalne (5 kroków).
Użycie: E2_extra_cel.py → logs/E2/extra_klasyka_cel.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import importlib.util

spec = importlib.util.spec_from_file_location("E2", ROOT / "scripts" / "E2.py")
E2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E2)


class ClassicV(E2.Classic):
    def _pd(s, q, dq, qt, dqt):
        return super()._pd(q, dq, qt + dqt * s.model.p.delay * s.model.p.dt, dqt)


def slope_and_level(grid, task):
    cell = lambda d: float(np.mean([grid[f"d{d}_b{b}_{task}"] for b in E2.FRICS]))
    return round(float(np.polyfit((4, 5, 6, 7, 8, 9), [cell(d) for d in (4, 5, 6, 7, 8, 9)], 1)[0]), 5), round(float(np.mean([cell(d) for d in (4, 5, 6)])), 5)


def main():
    torch.set_num_threads(1)
    out, nominal = {}, E2.Arm()
    for name, side in (("KLASYKA_przed", "przed"), ("KLASYKA_za_predyktor", "za")):
        t = json.load(open(ROOT / "logs" / "E2" / f"classic_tune_{name}.json"))
        C, g = ClassicV(t["kp"], t["kd"], nominal, side), {}
        for d in E2.DELAYS:
            for b in E2.FRICS:
                arm = E2.Arm(E2.ArmParams(delay=d, bv=0.2 * b))
                for tn, task in (("static", E2.static_tasks()), ("moving", E2.moving_tasks())):
                    g[f"d{d}_b{b}_{tn}"] = round(E2.J_of(C, arm, task).mean().item(), 5)
        out[name] = {tn: {"bez_przesuniecia": slope_and_level(t["grid"], tn), "cel_przesuniety": slope_and_level(g, tn)} for tn in ("static", "moving")}
        out[name]["grid_cel_przesuniety"] = g
        print(name, {tn: out[name][tn] for tn in ("static", "moving")}, flush=True)
    ps = [json.load(open(ROOT / "logs" / "E2" / f"E2_PARA_przed_s{s}.json"))["grid"] for s in range(12)]
    out["PARA_przed_mediana_12_ziaren"] = {tn: [float(np.median([slope_and_level(g, tn)[i] for g in ps])) for i in (0, 1)] for tn in ("static", "moving")}
    out["opis"] = "(nachylenie d 4–9, J w zakresie d 4–6) osobno dla celu nieruchomego i ruchomego; analiza dodatkowa, niezarejestrowana"
    print("PARA_przed", out["PARA_przed_mediana_12_ziaren"])
    json.dump(out, open(ROOT / "logs" / "E2" / "extra_klasyka_cel.json", "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
