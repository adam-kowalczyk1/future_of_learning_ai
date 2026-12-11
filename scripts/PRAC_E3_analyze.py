"""Pracownia, etap 3 — analiza. Użycie: .venv/bin/python scripts/PRAC_E3_analyze.py <rot> → logs/PRAC/analysis_e3_r<rot>.json
Wszyscy grali te same prawa i przykłady, więc różnice liczę parami po prawach (95% przedział bootstrapowy średniej). Przy jednej rotacji i jednym treningu to opis, nie wniosek."""
import json
import sys

import numpy as np

import PRAC_E3 as E

rot, K = int(sys.argv[1]), ("T0", "T1", "T2", "T3a", "T3b", "T4", "G+")
W = {f.stem.split("_", 2)[2]: json.loads(f.read_text()) for f in sorted(E.OUT.glob(f"gra_r{rot}_*.json"))}
W = {n: w for n, w in W.items() if len(w["gry"]) == 350}
pole = {n: np.array([g["pole"] for g in w["gry"]]) for n, w in W.items()}
wa = np.array([g["warstwa"] for g in next(iter(W.values()))["gry"]])
assert all([(g["warstwa"], g["h"]) for g in w["gry"]] == [(g["warstwa"], g["h"]) for g in next(iter(W.values()))["gry"]] for w in W.values())
rng = np.random.default_rng(0)


def roznica(a, b, m):
    d = (pole[a] - pole[b])[m]
    b_ = rng.choice(d, (5000, len(d))).mean(1)
    return dict(srednia=float(d.mean()), od=float(np.percentile(b_, 2.5)), do=float(np.percentile(b_, 97.5)))


wyn = dict(rot=rot, tabela={n: {k: dict(pole=float(p[wa == k].mean()), z_kryterium=W[n]["warstwy"][k]["z_kryterium"], pytan=W[n]["warstwy"][k]["pytan"]) for k in K} for n, p in pole.items()}, roznice={})
for a, b in (("M0", "TREN_BEZ_LAMP"), ("POM", "TREN_BEZ_LAMP"), ("M0", "POM"), ("M1", "M0"), ("M2", "M0"), ("M3", "M0"), ("M23", "M0"), ("M23", "TREN"), ("M4", "M23"), ("M4", "BAYES_EIG"), ("M4", "BAYES_PRIOR"), ("M4", "M4_OBCA"), ("M4", "WYCZERPUJACY"), ("BAYES_PRIOR", "BAYES_EIG")):
    if a in pole and b in pole:
        wyn["roznice"][f"{a} − {b}"] = {k: roznica(a, b, wa == k) for k in K[:-1]} | {"T0–T3b": roznica(a, b, np.isin(wa, K[:5]))}
(E.M.LOGI / f"analysis_e3_r{rot}.json").write_text(json.dumps(wyn, ensure_ascii=False, indent=1))
print(f"{'':14s}" + "".join(f"{k:>8s}" for k in K))
for n in sorted(pole, key=lambda n: -pole[n].mean()):
    print(f"{n:14s}" + "".join(f"{wyn['tabela'][n][k]['pole']:8.3f}" for k in K))
for n, d in wyn["roznice"].items():
    print(f"{n:24s}" + " ".join(f"{k}: {x['srednia']:+.2f} [{x['od']:+.2f},{x['do']:+.2f}]" for k, x in d.items()))
