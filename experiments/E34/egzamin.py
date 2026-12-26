"""E34: egzamin ucznia na nowych światach (E34_KRYTERIA.md). python egzamin.py SIEC.pt WARUNEK [prob] [ziarno]
WARUNEK: S1 blisko, S2 gdziekolwiek, S3 dłoń do 5 cm/s, S4 rysik znika na 0,5–2 s, SLEPY = S2 z czarnymi obrazami, WOLNO = S2 przy 20°/s"""
import json
import sys
from pathlib import Path

import numpy as np
import torch

import uczen as U

WAR = dict(S1=dict(poziom=.3), S2=dict(poziom=1.0), S3=dict(poziom=1.0, ruch=.05), S4=dict(poziom=1.0, znika=1.0), SLEPY=dict(poziom=1.0), WOLNO=dict(poziom=1.0))


def proby(kl, siec, slepy=False, wolno=False):
    n = kl.n; kl.sw.reset(np.arange(n)); kl.nowe(np.arange(n))
    if wolno: kl.sw.vmax[:] = np.radians(20)
    i1, i2, c = kl.widok(); h = torch.zeros((1, n, siec.h), device=U.URZ); zyw = np.ones(n, bool); w = {k: np.zeros(n) for k in ("udane", "dlon", "upadl", "czas", "puszczony", "wybuch")}
    for t in range(121):
        if slepy: i1[:] = 0; i2[:] = 0
        with torch.no_grad(): a, _, h = siec(U.T1(i1[:, None]), U.T2(i2[:, None]), torch.as_tensor(c[:, None], device=U.URZ), h)
        _, _, _, f = kl.krok(a[:, 0].cpu().numpy()); w["czas"][zyw & (f["udane"] > 0) & (w["udane"] == 0)] = (t + 1) / 10
        for k in ("udane", "dlon", "upadl"): w[k][zyw] = np.maximum(w[k], f[k])[zyw]
        w["puszczony"][zyw] = np.maximum(w["puszczony"], (kl.sw.eq == 0) | f["upadl"] | (f["udane"] > 0))[zyw]; zyw &= ~f["koniec"]
        if not zyw.any(): break
        i1, i2, c = kl.widok()
    return w


def wczytaj(p):
    s = U.Uczen().to(U.URZ); s(torch.zeros(1, 1, 3, U.H, U.W, device=U.URZ), torch.zeros(1, 1, 1, U.HN, U.WN, device=U.URZ), torch.zeros(1, 1, U.N_CIALO, device=U.URZ), torch.zeros(1, 1, s.h, device=U.URZ)); s.load_state_dict(torch.load(p, map_location=U.URZ)["uczen"]); return s.eval()


def main():
    plik, war = sys.argv[1], sys.argv[2]; ile = int(sys.argv[3]) if len(sys.argv) > 3 else 1000; z = int(sys.argv[4]) if len(sys.argv) > 4 else 5000; s = wczytaj(plik); n = 250; R = []
    kl = U.Klasa(n, z, 4, wyg=500_000_000 + z * 1000, bank=3000, **WAR[war]); kl.sw.lmin = 1.0
    for _ in range(ile // n): R.append(proby(kl, s, war == "SLEPY", war == "WOLNO"))
    kl.oczy.koniec(); w = {k: np.concatenate([r[k] for r in R]) for k in R[0]}; ok = (w["udane"] > 0) & (w["dlon"] == 0); m = ok.mean(); b = 1.96 * np.sqrt(m * (1 - m) / len(ok))
    o = dict(siec=plik, warunek=war, prob=len(ok), zaliczone=round(float(m), 3), przedzial95=[round(float(m - b), 3), round(float(m + b), 3)], utrzymane=round(float(w["udane"].mean()), 3), uderzona_dlon=round(float(w["dlon"].mean()), 3), puszczone=round(float(w["puszczony"].mean()), 3), upuszczone=round(float(w["upadl"].mean()), 3), czas_mediana=float(np.median(w["czas"][w["udane"] > 0])) if w["udane"].any() else None, wybuchy=getattr(kl.sw, "zle", 0))
    print(json.dumps(o, ensure_ascii=False)); k = Path(plik).parent; np.savez(k / f"egz_{war}_{z}.npz", **w)
    with open(k / "egzamin.jsonl", "a") as f: f.write(json.dumps(o, ensure_ascii=False) + "\n")


if __name__ == "__main__": main()
