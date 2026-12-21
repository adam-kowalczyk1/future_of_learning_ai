"""Podsumowanie pilotażu E29 (roboty 198–199): trafione cele na okres i rozkład błędu dla każdego katalogu ustawień."""
import pickle
import sys
from pathlib import Path

import numpy as np

K = Path(sys.argv[1])
for kat in sorted(p for p in K.iterdir() if p.is_dir()):
    W = {}
    for f in sorted(kat.glob("s*_*.pkl")):
        Z = pickle.load(open(f, "rb")); W.setdefault(Z["wariant"], []).append(Z)
    for v, L in W.items():
        g = [[sum(c["trafiony"] for c in o["cele"]) for o in Z["okresy"]] for Z in L]; kr = [k for Z in L for o in Z["okresy"] for c in o["cele"] for k in c["kroki"]]; ce = [c for Z in L for o in Z["okresy"] for c in o["cele"]]
        so = [x for Z in L if Z.get("sonda") for x in Z["sonda"]]
        print(f"{kat.name:10s} {v:6s} G na okres {g} suma {sum(map(sum, g)):3d} | końcowy {np.median([c['d'] for c in ce]):5.1f} widzenie {np.median([k['sled'] for k in kr]):4.1f} przewid. {np.median([k['przew'] for k in kr]):5.1f}"
              f" sterowanie {np.median([k['plan'] for k in kr]):5.1f} fałsz. u celu {np.mean([c['zadekl'] and not c['trafiony'] for c in ce]):.2f} | t_dec {np.mean([Z['koszt']['t_decyzje_s'] for Z in L]):.0f}s ucz {np.mean([Z['koszt']['t_uczenie_w_ruchu_s'] for Z in L]):.0f}s"
              f" sen {np.mean([Z['koszt']['t_sen_s'] for Z in L]):.0f}s zegar {np.mean([Z['koszt']['zegar_s'] for Z in L]):.0f}s"
              + (f" | sonda zg−podm {np.mean([(x['zgodna']['d0'] - x['zgodna']['d1']) - (x['podmieniona']['d0'] - x['podmieniona']['d1']) for x in so]):.1f}px" if so else ""))
