"""Dokładka do R4 (tylko symulacja): uczeń OD ZERA na nowej podkładce — czy niski sukces po zmianie to sufit podkładki, czy brak czasu na naukę.

Ten sam uczeń L co w E9 (2000 pchnięć, te same ustawienia uczenia co na starej podkładce), ale od pierwszego pchnięcia na podkładce
o tarciu × mnożnik. Potem — tak jak modele sprzed zmiany w R4 — uczenie powtórzone na jego zapisanych pchnięciach dla pięciu sieci i dla jednej,
i ocena na TYCH SAMYCH 50 celach testowych R4 na nowej podkładce. Porównanie (pary po ziarnie) z wynikami R4: uczniowie po 300 pchnięciach
po zmianie oraz ich własny poziom na starej podkładce.

  python scripts/R4_od_zera.py --seed 0            # jedno ziarno (wynik: logs/R4/odzera_KW_z2.0_s0.json; gotowy wynik jest pomijany)
  python scripts/R4_od_zera.py --analiza           # zestawienie → logs/R4/analysis_odzera_KW_z2.0.json
"""
import argparse
import dataclasses
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location("R4", ROOT / "scripts" / "R4.py")
R4 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R4)
E9 = R4.E9
from src.analysis.trials import sign_flip_p  # noqa: E402
from src.sim.pchanie import Pchanie  # noqa: E402

SUFIT, ODZYSK = 0.05, 0.9  # reguła odczytu zapisana przed biegiem (PREREG, dopisek do Iteracji 103)


def plik(body, m, seed, tag="R4odzera"):
    return R4.OUT / f"{'odzera' if tag == 'R4odzera' else tag}_{body}_z{m}_s{seed}.json"


def bieg(body, seed, m, n_push=None, tag="R4odzera"):
    k, stary = E9.BODIES[body], json.loads((E9.OUT / f"main_{body}_lata1_L_s{seed}.json").read_text())
    nowe = f"{body}x{m}"
    E9.BODIES[nowe] = dataclasses.replace(k, fric=k.fric * m)  # ten sam klocek na nowej podkładce (świat czyta tarcie przy każdym pchnięciu)
    t0 = time.time()
    if not (E9.OUT / f"{tag}_{nowe}_lata1_L_s{seed}.json").exists():
        E9.bieg("L", nowe, seed, True, lr=stary["lr"], kroki=stary["kroki"], n_push=n_push or stary["n_push"], tag=tag)
    zad, skrot = R4.cele(body, seed)
    out = dict(cialo=body, seed=seed, zmiana=m, cele=skrot, lr=stary["lr"], kroki=stary["kroki"])
    for E in (5, 1):
        M, koszt = R4.baza(tag, nowe, seed, E)
        we = Pchanie(k, seed=8000 + seed, lata=True)
        R4.podkladka(we, k, m)
        przew = lambda st, phi, s, d: M(E9.cechy(st, phi, s, d, k.sym))[0]
        out[f"E{E}"] = dict(R4.ocen(przew, we, zad, np.random.default_rng(9500 + seed), k.sym), koszt_z_gory=koszt)
    out["czas_s"] = time.time() - t0
    R4._zapisz(plik(body, m, seed, tag), lambda p: Path(p).write_text(json.dumps(out)))
    return out


def analiza(body, m):
    S = sorted(int(f.stem.split("_s")[-1]) for f in R4.OUT.glob(f"odzera_{body}_z{m}_s*.json"))
    r4 = lambda u, s: json.loads((R4.OUT / f"main_{body}_z{m}_{u}_s{s}.json").read_text())
    od = {s: json.loads(plik(body, m, s).read_text()) for s in S}
    wyn = dict(cialo=body, zmiana=m, ziarna=S, regula=dict(sufit=SUFIT, odzysk=ODZYSK))
    for E, u in ((5, "C_PIEC"), (1, "B_JEDEN")):
        z0 = np.array([od[s][f"E{E}"]["sukces"] for s in S])
        przed, po0, po300 = (np.array([f(r4(u, s)) for s in S]) for f in (lambda o: o["przed"]["sukces"], lambda o: o["po"]["0"]["sukces"], lambda o: o["po"]["300"]["sukces"]))
        d = z0 - po300
        wyn[f"E{E}"] = dict(uczen_R4=u, od_zera=float(z0.mean()), R4_przed=float(przed.mean()), R4_po0=float(po0.mean()), R4_po300=float(po300.mean()),
                            od_zera_minus_po300=dict(sign_flip_p(d), dodatnie=int((d > 0).sum())), od_zera_do_poziomu_starej=float(z0.mean() / przed.mean()),
                            odczyt="sufit podkładki" if d.mean() <= SUFIT else "da się nauczyć jak na starej" if z0.mean() >= ODZYSK * przed.mean() else "pośrednio")
        print(f"E{E}: od zera na nowej {z0.mean():.3f} | {u}: przed {przed.mean():.3f}, zaraz po {po0.mean():.3f}, po 300 {po300.mean():.3f} | od zera − po 300: {d.mean():+.3f} "
              f"(p = {wyn[f'E{E}']['od_zera_minus_po300']['p_jednostronne']:.4f}, {int((d > 0).sum())} z {len(S)}) → {wyn[f'E{E}']['odczyt']}")
    (R4.OUT / f"analysis_odzera_{body}_z{m}.json").write_text(json.dumps(wyn, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--body", default="KW"); ap.add_argument("--zmiana", type=float, default=2.0); ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--n_push", type=int, default=None, help="tylko do sprawdzenia działania"); ap.add_argument("--tag", default="R4odzera"); ap.add_argument("--analiza", action="store_true")
    a = ap.parse_args()
    if a.analiza:
        analiza(a.body, a.zmiana)
    elif not plik(a.body, a.zmiana, a.seed, a.tag).exists():
        o = bieg(a.body, a.seed, a.zmiana, a.n_push, a.tag)
        print(f"koniec od zera {a.body} ×{a.zmiana} s{a.seed}: pięć sieci {o['E5']['sukces']:.2f}, jedna {o['E1']['sukces']:.2f}, czas {o['czas_s']:.0f}", flush=True)
