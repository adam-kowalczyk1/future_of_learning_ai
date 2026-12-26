"""E34: sieć-nauczyciel. Uczy się łapać od zera metodą prób i błędów (SAC); zna położenie rysika z symulatora, nie widzi obrazu.
python nauczyciel.py NAZWA ZIARNO MINUTY [punkt_startowy]   → logs/E34/NAZWA/{log.csv, siec.pt}"""
import copy
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn

from swiat import N_AKC, N_OBS, Swiat

URZ = "mps" if torch.backends.mps.is_available() else "cpu"


def mlp(we, wy, h=512):
    return nn.Sequential(nn.Linear(we, h), nn.LayerNorm(h), nn.SiLU(), nn.Linear(h, h), nn.LayerNorm(h), nn.SiLU(), nn.Linear(h, h), nn.LayerNorm(h), nn.SiLU(), nn.Linear(h, wy))


class Aktor(nn.Module):
    def __init__(s, we=N_OBS): super().__init__(); s.we = we; s.s = mlp(we, 2 * N_AKC)
    def forward(s, o, los=True):
        m, l = s.s(o[..., :s.we]).chunk(2, -1); l = -5 + 3.5 * (torch.tanh(l) + 1); e = torch.randn_like(m) if los else torch.zeros_like(m); u = m + e * l.exp(); a = torch.tanh(u)
        lp = (-.5 * e ** 2 - l - .919 - 2 * (.6931 - u - nn.functional.softplus(-2 * u))).sum(-1); return a, lp, torch.tanh(m)


def ocena(akt, sw, ile=121):
    """Każdy świat: jedna próba od początku, bez losowania w ruchach. Zwraca odsetek utrzymanych 1 s, puszczonych, upuszczonych i uderzeń dłoni."""
    sw.reset(np.arange(sw.n)); o = sw.obs(); zyw = np.ones(sw.n, bool); ud = np.zeros(sw.n); up = np.zeros(sw.n); dl = np.zeros(sw.n); cz = np.full(sw.n, np.nan)
    for k in range(ile):
        with torch.no_grad(): a = akt(torch.as_tensor(o, device=URZ), False)[2].cpu().numpy()
        _, _, o, i = sw.krok(a); cz[zyw & (i["udane"] > 0) & np.isnan(cz)] = (k + 1) * .1; ud[zyw] = np.maximum(ud, i["udane"])[zyw]; up[zyw] = i["upadl"][zyw]; dl[zyw] = np.maximum(dl, i["dlon"])[zyw]; zyw &= ~i["koniec"]
        if not zyw.any(): break
    return (ud * (dl == 0)).mean(), up.mean(), dl.mean(), np.nanmedian(cz) if ud.any() else np.nan


def main():
    nazwa, ziarno, minuty = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); kat = Path("logs/E34") / nazwa; kat.mkdir(parents=True, exist_ok=True)
    torch.manual_seed(ziarno); N, B, POJ, G = 512, 2048, 1_000_000, .97
    if nazwa.startswith("d415"): from swiat2 import N_KRY, N_RUCH, SwiatD as Sw  # etap 2: ruszający zna tylko to, co widziała kamera
    else: Sw, N_RUCH, N_KRY = Swiat, N_OBS, N_OBS
    sw = Sw(N, 1 + ziarno, bank=6000); eg = Sw(128, 900 + ziarno, poziom=1.0, bank=600)
    akt, kry = Aktor(N_RUCH).to(URZ), nn.ModuleList([mlp(N_KRY + N_AKC, 1) for _ in range(2)]).to(URZ); cel = copy.deepcopy(kry); la = torch.tensor(-2.0, device=URZ, requires_grad=True)
    if len(sys.argv) > 4: p = torch.load(sys.argv[4], map_location=URZ); akt.load_state_dict(p["akt"]); kry.load_state_dict(p["kry"]); cel.load_state_dict(p["cel"]); la.data = p["la"]; sw.poziom, sw.ruch = p["poziom"], p["ruch"]
    oa, ok, ol = torch.optim.Adam(akt.parameters(), 3e-4), torch.optim.Adam(kry.parameters(), 3e-4), torch.optim.Adam([la], 3e-4)
    pam = [torch.zeros((POJ, k), device=URZ) for k in (N_KRY, N_AKC, 1, 1, N_KRY)]; wsk = pel = 0; o = sw.obs(); t0 = time.time(); krok = 0; srv = 0.0; licz = 0; ost = zap = t0
    log = open(kat / "log.csv", "a"); log.write("minuta,kroki,poziom,ruch,udane_trening,ocena_pelna,upuszczone,dlon,czas_s,nagroda,alfa,wybuchy\n"); nag = []
    while time.time() - t0 < minuty * 60:
        to = torch.as_tensor(o, device=URZ)
        with torch.no_grad(): a = akt(to)[0] if krok > 10 or len(sys.argv) > 4 else 2 * torch.rand((N, N_AKC), device=URZ) - 1
        r, kon, o2, i = sw.krok(a.cpu().numpy())
        # o2 to ostatnia obserwacja starej próby, a sw.obs() już nowej; przejścia urwane przez czas pomijamy
        dobre = np.flatnonzero(~i["koniec"] | (kon > 0)); n = len(dobre); g = torch.as_tensor((wsk + np.arange(n)) % POJ, device=URZ); td = torch.as_tensor(dobre, device=URZ)
        for b, v in zip(pam, (to, a, torch.as_tensor(r[:, None], device=URZ), torch.as_tensor(kon[:, None], device=URZ), torch.as_tensor(o2, device=URZ))): b[g] = v[td]
        wsk = (wsk + n) % POJ; pel = min(POJ, pel + n); o = sw.obs(); krok += 1; nag.append(r.mean())
        if i["koniec"].any(): kk = i["koniec"].sum(); w = min(1, kk / 400); srv = (1 - w) * srv + w * (i["udane"] * ~i["dlon"])[i["koniec"]].mean(); licz += kk
        if licz > 1500 and srv > .7:
            licz = 0
            if sw.poziom < 1: sw.poziom = min(1, sw.poziom + .1)
            elif sw.ruch < .06: sw.ruch += .01
            srv *= .8
        if pel < 5000: continue
        for u in range(4):
            j = torch.randint(0, pel, (B,), device=URZ); so, sa, rr, d, s2 = (b[j] for b in pam); al = la.exp().detach()
            with torch.no_grad(): a2, lp, _ = akt(s2); x2 = torch.cat([s2, a2], 1); y = rr[:, 0] + G * (1 - d[:, 0]) * (torch.min(cel[0](x2), cel[1](x2))[:, 0] - al * lp)
            x = torch.cat([so, sa], 1); lk = sum(((q(x)[:, 0] - y) ** 2).mean() for q in kry); ok.zero_grad(); lk.backward(); ok.step()
            if u % 2 == 0:
                ap, lp, _ = akt(so); xp = torch.cat([so, ap], 1); st = (al * lp - torch.min(kry[0](xp), kry[1](xp))[:, 0]).mean(); oa.zero_grad(); st.backward(); oa.step()
                sl = -(la.exp() * (lp.detach() - 4.0)).mean(); ol.zero_grad(); sl.backward(); ol.step()
            with torch.no_grad(): torch._foreach_lerp_(list(cel.parameters()), list(kry.parameters()), .01)
        if time.time() - ost > 60:
            ost = time.time(); eg.ruch = sw.ruch; e = ocena(akt, eg)
            log.write(f"{(ost - t0) / 60:.1f},{krok * N},{sw.poziom:.1f},{sw.ruch:.2f},{srv:.3f},{e[0]:.3f},{e[1]:.3f},{e[2]:.3f},{e[3]:.1f},{np.mean(nag):.3f},{la.exp().item():.4f},{sw.zle}\n"); log.flush(); nag = []
            torch.save(dict(akt=akt.state_dict(), kry=kry.state_dict(), cel=cel.state_dict(), la=la.data, poziom=sw.poziom, ruch=sw.ruch, krok=krok), kat / "siec.pt")
    log.write("KONIEC\n")


if __name__ == "__main__": main()
