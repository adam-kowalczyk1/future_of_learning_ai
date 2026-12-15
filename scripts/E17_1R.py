"""E17-1R (PREREG Iteracja 116): te same pary co E17-1 (ziarna 20–31, stoły 14° i 7°, ×1 i ×¼), ale zjazdy klocka > 0,15 m obcięte albo pominięte w nauce.
  python scripts/E17_1R.py bieg [-P 4] | analiza | zgodnosc"""
import json
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E16  # noqa: E402
import E17  # noqa: E402
import E17_3  # noqa: E402
from E16 import E9  # noqa: E402

OUT, REF = Path("logs/E17/e171r"), Path("logs/E17/e171")
STOLY, LR = ("e171_stol14", "e171_stol7"), dict(std=1.0, kand=0.25)
LIMIT = E17_3.LIMIT


def komp(a):
    body, seed, zm, arm, war = a
    torch.set_num_threads(1)
    f = OUT / f"{body}_s{seed}__{war}__{arm}__{zm}.json"
    if f.exists():
        return f.name
    E17.swiaty()
    M, licz = E16.baza(body, seed), [0]
    E9.skutek = E17_3.skutek_ogr if war == "obciete" else E17_3._skutek
    dodaj = M.dodaj

    def filtr(x, y):
        zj = float(np.hypot(y[0], y[1])) >= LIMIT - 1e-6
        licz[0] += zj
        if not (zj and war == "pominiete"):
            dodaj(x, y)
    M.dodaj = filtr
    r, _, _ = E16.adaptuj(M, body, seed, zm, "K0", E17.W171.index(zm), oceny=(50, 300), stare=True, stare_t=(300,), lr_scale=LR[arm])
    E9.skutek = E17_3._skutek
    r.update(body=body, seed=seed, swiat=zm, arm=arm, wariant=war, zjazdy=int(licz[0]))
    f.parent.mkdir(parents=True, exist_ok=True)
    Path(str(f) + ".tmp").write_text(json.dumps(r)); os.replace(str(f) + ".tmp", f)
    return f.name


def analiza():
    from E17_4_analiza import ci
    L = lambda p: json.loads(Path(p).read_text())
    J = [(b, s) for s in E17.SEEDY171 for b in ("KW", "PR")]
    d, st, zj = {}, {}, {}
    for zm in STOLY:
        z = np.array([L(REF / f"{b}_s{s}__zam__{zm}.json")["krzywa"]["300"]["sukces"] for b, s in J])
        zs = np.array([L(REF / f"{b}_s{s}__zam_stary.json")["stary"]["300"]["sukces"] for b, s in J])
        for arm in LR:
            for war in ("pierwotne", "obciete", "pominiete"):
                R = [L(REF / f"{b}_s{s}__{arm}__{zm}.json") if war == "pierwotne" else L(OUT / f"{b}_s{s}__{war}__{arm}__{zm}.json") for b, s in J]
                d[zm, arm, war] = np.array([r["krzywa"]["300"]["sukces"] for r in R]) - z
                st[zm, arm, war] = np.array([r["stary"]["300"]["sukces"] for r in R]) - zs
                if war != "pierwotne":
                    zj[f"{zm}|{arm}|{war}"] = float(np.mean([r["zjazdy"] for r in R]))
    o = dict(n=len(J), delta={}, stary={}, poprawa={}, zjazdy_na_300=zj)
    for arm in LR:
        for war in ("pierwotne", "obciete", "pominiete"):
            r = np.mean([d[zm, arm, war] for zm in STOLY], 0)
            o["delta"][f"{arm}|{war}"] = dict(razem=ci(r), **{zm: ci(d[zm, arm, war]) for zm in STOLY}, **{b: ci(r[[i for i, j in enumerate(J) if j[0] == b]]) for b in ("KW", "PR")})
            o["stary"][f"{arm}|{war}"] = dict(razem=ci(np.mean([st[zm, arm, war] for zm in STOLY], 0)), **{zm: ci(st[zm, arm, war]) for zm in STOLY})
            if war != "pierwotne":
                o["poprawa"][f"{arm}|{war}"] = ci(np.mean([d[zm, arm, war] - d[zm, arm, "pierwotne"] for zm in STOLY], 0))
    p = o["delta"]["std|pierwotne"]["razem"][0]
    w = ("obciete", "pominiete")
    o["zjazdy_wyjasniaja_wiekszosc"] = bool(all(o["poprawa"][f"std|{x}"][1] > 0 and abs(min(o["delta"][f"std|{x}"]["razem"][0], 0)) < abs(p) / 2 for x in w))
    o["szkoda_pozostaje"] = {x: bool(o["delta"][f"std|{x}"]["razem"][2] < 0) for x in w}
    Path("logs/E17/analiza_e171r.json").write_text(json.dumps(o, indent=1, ensure_ascii=False))
    print(json.dumps(o, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    if sys.argv[1] == "analiza":
        analiza()
    elif sys.argv[1] == "zgodnosc":  # bez filtra musi odtworzyć E17-1 co do liczby
        OUT = Path("/private/tmp/claude-501/s/105023931708/scratchpad/e171r")
        komp(("PR", 20, "e171_stol14", "std", "surowe"))
        a, b = json.loads((OUT / "PR_s20__surowe__std__e171_stol14.json").read_text()), json.loads((REF / "PR_s20__std__e171_stol14.json").read_text())
        print("zgodne z E17-1:", all(a["krzywa"][t] == b["krzywa"][t] for t in ("50", "300")) and a["stary"]["300"] == b["stary"]["300"], a["krzywa"], "zjazdy", a["zjazdy"])
    else:
        P = int(sys.argv[sys.argv.index("-P") + 1]) if "-P" in sys.argv else 4
        Z = [(b, s, zm, arm, war) for s in E17.SEEDY171 for b in ("PR", "KW") for zm in STOLY for arm in LR for war in ("obciete", "pominiete")]
        t0 = time.time()
        with Pool(P) as p:
            for i, f in enumerate(p.imap_unordered(komp, Z), 1):
                if i % 16 == 0:
                    print(f"{time.strftime('%H:%M:%S')} {i}/{len(Z)}, {time.time() - t0:.0f} s", flush=True)
