"""E14: liczba ruchów do kryterium (31 = brak w 30) osobno na każdej warstwie nowości, dla każdego ramienia i wielkości puli N,
z uczniami odniesienia z etapu 3 na tych samych prawach (te same prawa, inne numery gier → inne przykłady).
Nachylenie od log N liczone tylko, gdy w pliku są co najmniej 2 wielkości puli; przedział bootstrap po ziarnach.
  python scripts/E14_analiza.py logs/E14/r2_*_b240k.json"""
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

WARSTWY = ("T0", "T1", "T2", "T3a", "T3b", "T4", "G+")
ODN = ("BAYES_EIG", "BAYES_PRIOR", "TREN_BEZ_LAMP", "WYCZERPUJACY")


def ruchy(gry, k, prawa=None):
    x = [31 if g["kryterium"] is None else g["kryterium"] for g in gry if g["warstwa"] == k and (prawa is None or g["h"] in prawa)]
    return float(np.mean(x)) if x else None


def main(pliki):
    W = [json.loads(Path(p).read_text()) for p in pliki]
    tab = defaultdict(lambda: defaultdict(list))  # (ramię, N) → warstwa → [średnia po ziarnie]
    prawa = defaultdict(set)
    for z in W:
        for k in WARSTWY:
            tab[z["ramie"], z["praw_w_puli"]][k].append(ruchy(z["gry"], k))
            prawa[k] |= {g["h"] for g in z["gry"] if g["warstwa"] == k}
    out = dict(ramiona={f"{r} N={n}": {k: dict(ruchow=float(np.mean(v)), ziaren=len(v)) for k, v in d.items() if v[0] is not None} for (r, n), d in sorted(tab.items())})
    out["odniesienia"] = {}
    for o in ODN:
        f = Path(f"logs/PRAC/e3/gra_r2_{o}.json")
        if f.exists():
            g = json.loads(f.read_text())["gry"]
            out["odniesienia"][o] = {k: ruchy(g, k, prawa[k]) for k in WARSTWY if k != "T0"}
    nach = {}
    for r in {r for r, _ in tab}:
        Ns = sorted(n for q, n in tab if q == r)
        if len(Ns) < 2:
            continue
        for k in WARSTWY[1:]:
            y = [np.array(tab[r, n][k]) for n in Ns]
            rng, b = np.random.default_rng(0), []
            for _ in range(2000):
                b.append(np.polyfit(np.log10(Ns), [rng.choice(v).mean() if len(v) > 1 else v[0] for v in y], 1)[0])
            nach[f"{r} {k}"] = dict(nachylenie=float(np.polyfit(np.log10(Ns), [v.mean() for v in y], 1)[0]), przedzial95=[float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))])
    out["nachylenie_ruchow_od_log10N"] = nach
    print("ruchy do kryterium (31 = brak w 30; mniej = lepiej)")
    print(f"{'':18s}" + "".join(f"{k:>7s}" for k in WARSTWY))
    for r, d in out["ramiona"].items():
        print(f"{r:18s}" + "".join(f"{d[k]['ruchow']:7.1f}" if k in d else f"{'-':>7s}" for k in WARSTWY))
    for o, d in out["odniesienia"].items():
        print(f"{o:18s}{'-':>7s}" + "".join(f"{d[k]:7.1f}" if d.get(k) is not None else f"{'-':>7s}" for k in WARSTWY[1:]))
    for k, v in nach.items():
        print("nachylenie", k, round(v["nachylenie"], 2), np.round(v["przedzial95"], 2))
    return out


if __name__ == "__main__":
    o = main(sys.argv[1:])
    Path("logs/E14/analiza.json").write_text(json.dumps(o, ensure_ascii=False, indent=1))
