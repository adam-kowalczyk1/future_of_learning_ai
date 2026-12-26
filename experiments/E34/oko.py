"""E34, etap patrzenia: sieć uczy się z pojedynczych obrazów, gdzie jest rysik względem chwytaka i co zrobiłby nauczyciel.
Osobny wątek zbiera wciąż nowe światy, karta uczy się na losowo wybranych klatkach. python oko.py NAZWA ZIARNO MINUTY NAUCZYCIEL.pt [siec.pt]"""
import sys
import threading
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

import uczen as U


def main():
    nazwa, ziarno, minuty = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); kat = Path("logs/E34") / nazwa; kat.mkdir(parents=True, exist_ok=True); torch.manual_seed(ziarno); N, POJ, B = 256, 110_000, 256
    na = U.nauczyciel(sys.argv[4]); kl = U.Klasa(N, 400 + ziarno, wyg=10_000_000 * (ziarno + 1), poziom=1.0, ruch=.05, bank=8000, watki=2)
    P = [np.empty((POJ, U.H, U.W, 3), np.uint8), np.empty((POJ, U.HN, U.WN), np.uint8), np.empty((POJ, U.N_CIALO), np.float32), np.empty((POJ, U.N_CEL), np.float32), np.empty((POJ, 6), np.float32)]; st = dict(n=0, stop=False, blad=None)

    def zbieraj():
        r = np.random.default_rng(ziarno + 50); tryb = np.zeros(N, int); los = np.zeros((N, 6)); t = 0
        try:
            while not st["stop"]:
                with torch.no_grad(): a = na(torch.as_tensor(kl.sw.obs()), False)[2].numpy()
                z = r.random(N) < .12; tryb[z] = r.integers(0, 4, z.sum()); los[z] = r.uniform(-1, 1, (z.sum(), 6))  # 0,1: nauczyciel; 2: nauczyciel z odchyłką; 3: błądzenie
                a = np.where((tryb == 3)[:, None], los, a + (tryb == 2)[:, None] * .7 * los); kl.krok(a); t += 1
                if t % 2: continue
                i1, i2, c = kl.widok()
                with torch.no_grad(): a = na(torch.as_tensor(kl.sw.obs()), False)[2].numpy()
                q = kl.pomoc(); od = np.linalg.norm(q[:, :3], axis=1) * 100; w = np.flatnonzero(r.random(N) < np.where(q[:, 9] > 0, .05, np.where(od < 30, .25, 1.0)) * (np.where(q[:, 13] > 0, 1, .3) if U.D415 else 1)); j = (st["n"] + np.arange(len(w))) % POJ  # bez zalewu klatek „rysik już w szczękach”
                for b, v in zip(P, (i1, i2, c, q, a)): b[j] = v[w]
                st["n"] += len(w)
        except Exception as e: st["blad"] = repr(e); raise

    w = threading.Thread(target=zbieraj, daemon=True); w.start()
    while st["n"] < 8000 and not st["blad"]: time.sleep(1)
    u = U.nowy(torch.load(sys.argv[5], map_location=U.URZ)["uczen"] if len(sys.argv) > 5 else None, duze=len(sys.argv) < 6); par = [*u.o1.parameters(), *(() if U.D415 else u.o2.parameters()), *u.wid.parameters(), *u.zgad.parameters()]; op = torch.optim.AdamW(par, 1e-3, weight_decay=1e-4); r = np.random.default_rng(ziarno); t0 = ost = time.time(); k = 0; S = []
    log = open(kat / "log.csv", "a"); log.write("minuta,kroki,klatki,strata_pom,strata_ruchu,blad_mm,blad_blisko_mm,blad_osi_st,sredni_60_120_mm\n")
    while time.time() - t0 < minuty * 60 and not st["blad"]:
        for g in op.param_groups: g["lr"] = 7e-4 * min(1, (k + 1) / 200) * (.02 + .98 * .5 * (1 + np.cos(np.pi * min(1, (time.time() - t0) / (minuty * 60)))))
        j = np.sort(r.integers(0, min(st["n"], POJ), B)); i1, i2, c, p, a = (b[j] for b in P); i1, i2 = U.Psuj(B)(U.T1(i1), U.T2(i2)); c, p, a = (torch.as_tensor(x, device=U.URZ) for x in (c, p, a))
        z = u.oczy(i1, i2, c)[1]; l1 = U.strata_pom(z[:, :U.N_POM], p, True); l2 = F.smooth_l1_loss(z[:, U.N_POM:].contiguous(), a, beta=.2); op.zero_grad(); (1024 * (l1 + .3 * l2)).backward(); torch._foreach_div_([x.grad for x in par], 1024.0); gn = nn.utils.clip_grad_norm_(par, 1.0); k += 1
        if torch.isfinite(gn): op.step()
        if k % 10 == 0:
            e = (z[:, :3] - p[:, :3]).norm(dim=1) * 100; g = p[:, 13] > 0 if U.D415 else p[:, 0] < 1e9; bl = g & (p[:, :3].norm(dim=1) < .6); os = torch.rad2deg(torch.acos((F.normalize(z[:, 3:6], dim=1) * p[:, 3:6]).sum(1).clamp(-1, 1))); S.append([l1.item(), l2.item(), e[g].median().item(), e[bl].median().item(), os[g].median().item(), e[g & (p[:, :3].norm(dim=1) >= .6) & (p[:, :3].norm(dim=1) < 1.2)].median().item()])
        if time.time() - ost > 60:
            ost = time.time(); m = np.nanmean(S, 0); S = []; log.write(f"{(ost - t0) / 60:.1f},{k},{st['n']},{m[0]:.4f},{m[1]:.4f},{m[2]:.1f},{m[3]:.1f},{m[4]:.1f},{m[5]:.1f}\n"); log.flush(); torch.save(dict(uczen=u.state_dict()), kat / "siec.pt")
    torch.save(dict(uczen=u.state_dict()), kat / "siec.pt"); log.write(f"KONIEC {st['blad'] or ''}\n"); st["stop"] = True; w.join(20); kl.oczy.koniec()


if __name__ == "__main__": main()
