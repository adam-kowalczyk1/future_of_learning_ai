"""E19, EKSPLORACYJNIE (PREREG Iteracja 119, dopisek 4): czy odkryty kontekst pomaga w nowych czynnościach? Te same wagi, konfiguracje i losowania co w E19, bez nauki.
  python scripts/E19_kontekst.py bieg [-P 5] | analiza"""
import json
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E19 as G  # noqa: E402
from E17_4_analiza import ci  # noqa: E402

KAT = G.OUT / "kontekst"
RAM = ("MIX4000", "ODK1000_C0", "ODK4000_C0", "ODK1000_ODWR", "ODK4000_ODWR")


class Odwrocony(G.Siec):
    def _licz(s):
        super()._licz()
        s.M.z = -s.M.z


def model(seed, arm):
    z, n = ("A1000" if "1000" in arm else "A"), ("MIX" if arm.startswith("MIX") else "ODK")
    M = G.T.Kon(seed, 1e-3, "MIX" if n == "MIX" else "ORACLE")
    M.wczytaj(torch.load(G.OUT / "wagi" / f"s{seed}_{z}_{n}.pt"))
    return G.Siec(M) if n == "MIX" else G.Siec(M, 0.0) if arm.endswith("C0") else Odwrocony(M, "odkryty") if arm.endswith("ODWR") else G.Siec(M, "odkryty")


def ramie(seed, arm, konf=G.N_KONF):
    R = []
    for iz, zad in enumerate(G.ZADANIA):
        for deg in G.SWIATY:
            w, m = G.swiat(deg, 70_000 + 10 * seed + deg), model(seed, arm)
            for q in range(konf):
                cel, proby = G.zadanie(zad, np.random.default_rng([seed, 220, iz, deg, q])), []
                m.reset()
                for pr in range(G.PROBY):
                    w.rng = np.random.default_rng([seed, 221, iz, deg, q, pr])
                    proby.append(G.proba(arm, m, w, cel, np.random.default_rng([seed, 222, iz, deg, q, pr]), 4))
                    if proby[-1]["sukces"]:
                        break
                R.append(dict(zadanie=zad, deg=deg, konf=q, proby=proby))
    return R


def jednostka(seed):
    torch.set_num_threads(1)
    f, r = KAT / f"s{seed}.json", {}
    if f.exists():
        r = json.loads(f.read_text())
    for a in RAM:
        if a not in r:
            r[a] = ramie(seed, a)
            Path(str(f) + ".tmp").write_text(json.dumps(r)); os.replace(str(f) + ".tmp", f)
    return f.name


def analiza():
    b = lambda R: [[p["sukces"], p["pchniec"]] for q in R for p in q["proby"]]
    ziarna = [s for s in G.SEEDY if (KAT / f"s{s}.json").exists()]
    W = {s: {**json.loads((G.OUT / f"s{s}.json").read_text())["wyniki"], **json.loads((KAT / f"s{s}.json").read_text())} for s in ziarna}
    W = {s: r for s, r in W.items() if all(a in r for a in RAM)}

    def m(a, f, sw=G.SWIATY):
        return np.array([np.mean([np.mean([f(q["proby"]) for q in r[a] if q["zadanie"] == z and q["deg"] == d]) for z in G.ZADANIA for d in sw]) for r in W.values()])
    P1, P3 = (lambda p: p[0]["sukces"]), (lambda p: any(x["sukces"] for x in p))
    o = dict(n=len(W), zgodnosc_z_biegiem=b(ramie(400, "ODK1000")) == b(W[400]["ODK1000"]), pierwsza={a: ci(m(a, P1)) for a in ("ODK1000", "MIX1000", "ODK4000") + RAM}, do_3={a: ci(m(a, P3)) for a in ("ODK1000", "MIX1000", "ODK4000") + RAM}, roznice={})
    for n in ("1000", "4000"):
        for x in (f"MIX{n}", f"ODK{n}_C0", f"ODK{n}_ODWR"):
            o["roznice"][f"ODK{n} - {x}"] = {"1. próba": ci(m(f"ODK{n}", P1) - m(x, P1)), "do 3 prób": ci(m(f"ODK{n}", P3) - m(x, P3)), **{f"1. próba, {d}°": ci(m(f"ODK{n}", P1, (d,)) - m(x, P1, (d,))) for d in G.SWIATY}}
    (G.OUT / "analiza_kontekst.json").write_text(json.dumps(o, indent=1, ensure_ascii=False))
    f = lambda v: f"{v[0]:+.3f} [{v[1]:+.3f}; {v[2]:+.3f}]"
    print("n =", o["n"], "| zgodność z biegiem głównym:", o["zgodnosc_z_biegiem"])
    for a, v in o["pierwsza"].items():
        print(f"{a:13s} 1. próba {f(v)}  do 3 prób {f(o['do_3'][a])}")
    for a, v in o["roznice"].items():
        print(a, {k: f(x) for k, x in v.items()})


if __name__ == "__main__":
    if sys.argv[1] == "analiza":
        analiza()
    else:
        KAT.mkdir(exist_ok=True)
        t = time.time()
        with Pool(int(sys.argv[sys.argv.index("-P") + 1]) if "-P" in sys.argv else 5) as p:
            for i, n in enumerate(p.imap_unordered(jednostka, G.SEEDY), 1):
                print(f"{time.strftime('%H:%M:%S')} kontekst {i}/{len(G.SEEDY)} {n}, {time.time() - t:.0f} s", flush=True)
        print("koniec kontekst", flush=True)
