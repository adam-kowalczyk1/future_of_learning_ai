"""E34, etap 2: skąd porażki (ziarna robocze, nigdy sprawdzianowe). D415=1 python diagnoza.py SIEC.pt|NAUCZYCIEL ZIARNO [prob]"""
import sys
import numpy as np, torch
import swiat, uczen as U
from egzamin import WAR, wczytaj


def main():
    plik, z = sys.argv[1], int(sys.argv[2]); n = int(sys.argv[3]) if len(sys.argv) > 3 else 250; NA = plik == "NAUCZYCIEL"
    kl = U.Klasa(n, z, 1 if NA else 4, wyg=int(sys.argv[4]) if len(sys.argv) > 4 else 700_000_000 + z * 1000, bank=n, **WAR["S2"]); sw = kl.sw; sw.lmin = 1.0; sw.reset(np.arange(n)); kl.nowe(np.arange(n)); siec = None if NA else wczytaj(plik); na = U.nauczyciel("logs/E34/nauczyciel_d415.pt")
    h = None if NA else torch.zeros((1, n, siec.h), device=U.URZ); zyw = np.ones(n, bool); w = {k: np.zeros(n) for k in ("ud", "dl", "up", "pu", "tdl", "tud")}; bl, od, wi, bp, ra, kie = [], [], [], [], [], []; odl0 = np.linalg.norm(sw.p - sw.g, axis=1)
    if not NA: i1, i2, c = kl.widok()
    for t in range(swiat.LIMIT + 1):
        q = kl.pomoc(); wi.append(np.where(zyw, sw.wid, np.nan)); od.append(np.where(zyw, np.linalg.norm(q[:, :3], axis=1) * 100, np.nan)); an = na(torch.as_tensor(sw.obs()), False)[2].detach().numpy()
        if NA: a = an
        else:
            with torch.no_grad(): cc = torch.as_tensor(c, device=U.URZ); f, zg = siec.oczy(U.T1(i1), U.T2(i2), cc); a, pm, h = siec.ruch(f[:, None], cc[:, None], h); a = a[:, 0].cpu().numpy(); zg = zg.cpu().numpy(); pm = pm[:, 0].cpu().numpy()
            ok = zyw & sw.wid; e_ = (zg[:, :3] - q[:, :3]) * 100; pr_ = q[:, :3] / 10 - sw.kam[0]; pr_ /= np.linalg.norm(pr_, axis=1, keepdims=True); os_ = q[:, 3:6]; vv = (sw.g - gp) / .1 if t else sw.g * 0; vr = np.einsum('nij,ni->nj', sw.R, vv); gp = sw.g.copy(); kie.append(np.where(ok[:, None], np.stack([np.abs((e_ * os_).sum(1)), np.abs((e_ * pr_).sum(1)), np.linalg.norm(vr, axis=1) * 1000, -(e_ * vr).sum(1) / (np.linalg.norm(vr, axis=1) + 1e-6)], 1), np.nan)); bl.append(np.where(ok, np.linalg.norm(zg[:, :3] - q[:, :3], axis=1) * 100, np.nan)); bp.append(np.where(zyw & (sw.tw >= 0), np.linalg.norm(pm[:, :3] - q[:, :3], axis=1) * 100, np.nan)); ra.append(np.where(zyw & (sw.tw >= 0), np.abs(a - an).mean(1), np.nan))
        tw = sw.tw.copy(); _, _, _, f = kl.krok(a); pie = zyw & (f["dlon"] > 0) & (w["dl"] == 0); w["tdl"][pie] = t / 10; pu = zyw & (f["udane"] > 0) & (w["ud"] == 0); w["tud"][pu] = t / 10
        for k, j in (("ud", "udane"), ("dl", "dlon"), ("up", "upadl")): w[k][zyw] = np.maximum(w[k], f[j])[zyw]
        if t == 0: tpierw = np.full(n, np.nan)
        tpierw[zyw & np.isnan(tpierw) & (tw >= 0)] = t / 10; zyw &= ~f["koniec"]
        if not zyw.any(): break
        if not NA: i1, i2, c = kl.widok()
    kl.oczy.koniec(); ok = (w["ud"] > 0) & (w["dl"] == 0); dl = (w["dl"] > 0) & ~ok; up = (w["up"] > 0) & ~ok & ~dl; cz = ~ok & ~dl & ~up; od, wi = np.array(od), np.array(wi); md = np.nanmin(od, 0)
    print(f"{plik} ziarno {z}: złapane {ok.mean():.3f} dłoń {dl.mean():.3f} upuszczone {up.mean():.3f} czas {cz.mean():.3f}")
    for nz, g in (("złapane", ok), ("dłoń", dl), ("upuszczone", up), ("czas", cz)):
        if g.any(): print(f"  {nz:10s} n={g.sum():3d} | nigdy nie zobaczony {np.isnan(tpierw[g]).mean():.2f}, pierwszy raz mediana {np.nanmedian(tpierw[g]):.1f} s | odległość startu {np.median(odl0[g]) * 100:.0f} cm (10%: {np.percentile(odl0[g], 10) * 100:.0f}) | najbliżej {np.median(md[g]):.0f} mm | widać {np.nanmean(wi[:, g]):.2f} czasu" + (f" | dłoń po {np.median(w['tdl'][g]):.1f} s, przed 1 s: {(w['tdl'][g] < 1).mean():.2f}" if nz == "dłoń" else ""))
    if not NA:
        bl, bp, ra = np.array(bl), np.array(bp), np.array(ra)
        for a_, b_ in ((0, 30), (30, 60), (60, 120), (120, 250), (250, 900)): g = (od[:len(bl)] >= a_) & (od[:len(bl)] < b_); print(f"  rysik {a_}–{b_} mm od chwytu: błąd oczu {np.nanmedian(bl[g]):.1f} (90%: {np.nanpercentile(bl[g], 90):.0f}), pamięci {np.nanmedian(bp[g]):.1f} (90%: {np.nanpercentile(bp[g], 90):.0f}) mm, różnica od nauczyciela {np.nanmean(ra[g]):.2f}, widać {np.nanmean(wi[:len(bl)][g]):.2f}")
    if not NA:
        kie = np.array(kie)
        for a_, b_ in ((0, 30), (30, 60), (60, 120), (120, 250)): g = (od[:len(bl)] >= a_) & (od[:len(bl)] < b_); k = kie[g]; print(f"  {a_}–{b_} mm: błąd wzdłuż rysika {np.nanmedian(k[:, 0]):.0f}, w głąb obrazu {np.nanmedian(k[:, 1]):.0f}, cały {np.nanmedian(bl[g]):.0f} mm | chwytak {np.nanmedian(k[:, 2]):.0f} mm/s, błąd wstecz po ruchu {np.nanmedian(k[:, 3]):.0f} mm")
    np.savez(f"logs/E34/diag_{'n' if NA else 'u'}_{z}.npz", ok=ok, dl=dl, up=up, cz=cz, odl0=odl0, tpierw=tpierw)


if __name__ == "__main__": main()
