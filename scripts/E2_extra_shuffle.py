"""E2 — ANALIZA DODATKOWA, NIEZAREJESTROWANA (dopisana 2026-12-05 po wstępnym wyniku kontroli „atrapy”; nie wchodzi do werdyktu).

Pytanie: czy wiadomość planisty PARA_przed niesie informację zależną od chwili w epizodzie, czy jest prawie stała dla celu?
Atrapy z prerejestracji (inny start, ten sam cel) prawie nie szkodziły. Tu: własne wiadomości planisty z TEGO SAMEGO epizodu
(ten sam start i cel), nagrane w zwykłym przebiegu, odtwarzane w losowej kolejności czasowej (osobna permutacja na zadanie,
ziarno 7). Siatka d ∈ {4, …, 9} × tarcie {0,45; 1,0; 1,8} × {nieruchomy, ruchomy}; wagi z logs/E2/E2_PARA_przed_s<0–11>.pt.
Wynik: logs/E2/extra_atrapy_czas.json (koszt normalnie / przetasowane w czasie, mediany po ziarnach).
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("E2", ROOT / "scripts" / "E2.py")
E2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E2)
torch.set_num_threads(1)


def shuffled_override(L, arm, task, seed=7):
    msgs = []
    plan = L.plan

    def spy(*a):
        r = plan(*a)
        msgs.append(r)
        return r

    L.plan = spy
    try:
        E2.J_of(L, arm, task)
    finally:
        del L.plan
    M = torch.stack(msgs)  # (T, n, k)
    g = torch.Generator().manual_seed(seed)
    P = torch.argsort(torch.rand(M.shape[0], M.shape[1], generator=g), dim=0)
    S = M.gather(0, P[..., None].expand(-1, -1, M.shape[2]))
    return lambda t: S[t]


def main():
    tasks = {"static": E2.static_tasks(), "moving": E2.moving_tasks()}
    res = {}
    for s in range(12):
        L = E2.make("PARA_przed", s)
        L.load_state_dict(torch.load(ROOT / "logs" / "E2" / f"E2_PARA_przed_s{s}.pt"))
        r = {}
        for d in range(4, 10):
            for b in E2.FRICS:
                arm = E2.Arm(E2.ArmParams(delay=d, bv=0.2 * b))
                for tn, task in tasks.items():
                    r[f"d{d}_b{b}_{tn}"] = round(E2.J_of(L, arm, task).mean().item(), 5)
                    r[f"d{d}_b{b}_{tn}_czas"] = round(E2.J_of(L, arm, task, override=shuffled_override(L, arm, task)).mean().item(), 5)
        res[s] = r
        print(s, flush=True)
    summ = {}
    for zak, ds in (("w_zakresie", (4, 5, 6)), ("poza", (7, 8, 9))):
        for suf in ("", "_czas"):
            v = [np.mean([res[s][f"d{d}_b{b}_{t}{suf}"] for d in ds for b in E2.FRICS for t in tasks]) for s in res]
            summ[f"{zak}{suf or '_normalnie'}"] = round(float(np.median(v)), 5)
    out = {"NIEZAREJESTROWANE": True, "opis": __doc__.strip().splitlines()[0], "mediany": summ, "na_ziarno": res}
    json.dump(out, open(ROOT / "logs" / "E2" / "extra_atrapy_czas.json", "w"), indent=1, ensure_ascii=False)
    print(summ)


if __name__ == "__main__":
    sys.exit(main())
