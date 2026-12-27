"""E35: sieć-nauczyciel (SAC od zera) kręci rysikiem w dwóch palcach. Zna stan rysika z symulatora. Oś stożka pionowa, dłuższy koniec w dół; dłoń stoi.
Wariant A: oba palce (zgięcie, rozstaw) = 4 ruchy. C: jeden palec stoi, drugi ma 2 ruchy. J: drugi ma JEDEN staw (jak szczęka SO-101).
python nauczyciel_palce.py NAZWA ZIARNO MINUTY A|C|J|H|HC|HJ [punkt_startowy.pt | mala_siec.npy CHWYT_MM [ILE_POPRAWKI]]  → logs/E35/NAZWA/{log.csv, siec.pt}"""
import copy, os, shutil, sys, time
from pathlib import Path
import mujoco, numpy as np, torch, torch.nn as nn
from mujoco import rollout
from palce import DT, HL, NA, RA, YS, model

URZ = "mps" if torch.backends.mps.is_available() else "cpu"; KROK = .02; POD = round(KROK / DT); VMAX = 3.5 * KROK  # rad na krok: ok. 200°/s, tyle co silnik SO-101 w modelu
STER = {"A": [3, 4, 6, 7], "C": [6, 7], "J": [6], "H": [0, 1, 3, 4, 6, 7], "HC": [0, 1, 6, 7], "HJ": [0, 1, 6], "R": [0, 1, 2, 7], "RD": [0, 1, 2, 7], "RG": [0, 1, 2, 7]}  # R, RD: jak SO-101: jedna szczęka stoi, druga tylko otwiera/zamyka, ramię przesuwa chwytak do 10 (RD: 25) mm bez obracania
# RG: jak RD, ale chwytak nadąża z opóźnieniem ok. 70 ms i najwyżej 0,24 m/s
# H…: dłoń przesuwa się w poziomie do 10 mm, bez obracania
CEL_A = .021  # chwyt 21 mm nad środkiem (38:62 jak na filmie użytkownika); biegi n_* miały 35 mm
SR0 = np.zeros(NA); SR0[4], SR0[7] = -.07, .07; ZAK = np.zeros(NA); ZAK[[3, 6]] = .45; ZAK[[4, 7]] = .16; ZAK[:3] = .01; VM = np.r_[[.3 * KROK] * 3, [VMAX] * 6]; N_OBS = 3 + 3 + 3 + 1 + 4 + 4 + 4 + 4
KOLKA, SLIZG = float(os.environ.get("KOLKA", 0)), float(os.environ.get("SLIZG", .3)); PODC = float(os.environ.get("PODC", 0))  # PODC: nagroda za każdy mm podciągnięcia rysika (kara za mm zsunięcia)
#  # waga nagrody za szerokie kółka (liczone jak w sprawdzianie) i kary za zsuwanie się rysika


class Aktor(nn.Module):
    def __init__(s, na): super().__init__(); s.s = mlp(N_OBS, 2 * na)
    def forward(s, o, los=True):
        m, l = s.s(o).chunk(2, -1); l = -5 + 3.5 * (torch.tanh(l) + 1); e = torch.randn_like(m) if los else torch.zeros_like(m); u = m + e * l.exp()
        return torch.tanh(u), (-.5 * e ** 2 - l - .919 - 2 * (.6931 - u - nn.functional.softplus(-2 * u))).sum(-1)


def mlp(we, wy, h=256): return nn.Sequential(nn.Linear(we, h), nn.LayerNorm(h), nn.SiLU(), nn.Linear(h, h), nn.LayerNorm(h), nn.SiLU(), nn.Linear(h, wy))


class Swiat:
    def __init__(s, n, ziarno, war, bank=128, lot=.5, watki=2, baza=0):
        s.n, s.war, s.lot, s.W, s.pop, s.zs = n, war, lot, None, .7, 0; s.r = np.random.default_rng([353, ziarno]); s.m = [model(baza + 10000 * ziarno + i, "z-") for i in range(bank)]; s.d = [mujoco.MjData(s.m[0]) for _ in range(watki)]; s.ro = rollout.Rollout(nthread=watki); m = s.m[0]; s.nq, s.nv = m.nq, m.nv
        s.stan = np.zeros((n, 1 + m.nq + m.nv)); s.u = np.zeros((n, NA)); s.idx = np.zeros(n, int); s.t = np.zeros(n, int); s.kat = np.zeros(n); s.ster = STER[war]; s.reset(np.arange(n))

    def reset(s, k):
        n = len(k); r = s.r; s.idx[k] = r.integers(len(s.m), size=n); s.t[k] = 0; s.u[k] = SR0; lot = r.random(n) < s.lot; a = np.where(lot, r.uniform(.5, 1.2, n), r.uniform(.1, .5, n)); st = np.zeros((n, s.stan.shape[1])); st[:, 1:1 + NA] = SR0
        o = np.stack([0 * a, np.sin(a), np.cos(a)], 1) * np.where(r.random(n) < .5, 1, -1)[:, None] ** np.array([[0, 1, 0]]); zn = np.sign(o[:, 1]); st[:, 1 + RA:4 + RA] = [0, YS, 0]; st[:, 1 + RA:4 + RA] -= (CEL_A + r.uniform(-.008, .008 + s.zs, n))[:, None] * o; b = -a * zn; st[:, 4 + RA], st[:, 5 + RA] = np.cos(b / 2), np.sin(b / 2)
        w = 2 * np.pi * r.uniform(1, 2.2, n) * lot; st[:, 1 + s.nq + NA + 4] = -w * o[:, 1]; c = np.cross(np.stack([0 * w, 0 * w, w], 1), o) * -CEL_A; st[:, 1 + s.nq + NA:4 + s.nq + NA] = c; s.stan[k] = st; s.kat[k] = np.arctan2(o[:, 1], o[:, 0])

    def czytaj(s):
        q, v = s.stan[:, 1:1 + s.nq], s.stan[:, 1 + s.nq:]; w, x, y, z = q[:, RA + 3:RA + 7].T; o = np.stack([2 * (x * z + w * y), 2 * (y * z - w * x), 1 - 2 * (x * x + y * y)], 1); e1 = np.stack([1 - 2 * (y * y + z * z), 2 * (x * y + w * z), 2 * (x * z - w * y)], 1); e2 = np.cross(o, e1)
        wl = v[:, NA + 3:NA + 6]; do = e1 * wl[:, 1:2] - e2 * wl[:, 0:1]; sz = np.stack([0 * w, 0 * w + YS, YS * np.sin((q[:, 3] + q[:, 6]) / 2)], 1) + q[:, :3]; g = sz - q[:, RA:RA + 3]; a = (g * o).sum(1); return q, v, o, do, g, a, np.linalg.norm(g - np.clip(a, -HL, HL)[:, None] * o, axis=1)

    def obs(s):
        q, v, o, do, g, a, odl = s.czytaj(); p = g - a[:, None] * o; f = [3, 4, 6, 7]; O = np.concatenate([o, do / 10, p * 100, (a[:, None] - CEL_A) * 30, (q[:, f] - SR0[f]) * 4, v[:, f] / 5, (s.u[:, f] - SR0[f]) * 4, q[:, :2] * 100, s.u[:, :2] * 100], 1).astype(np.float32)
        if s.war[0] == "R": O[:, [10, 18]] = np.stack([q[:, 2], s.u[:, 2]], 1) * 100; O[:, [14, 11, 15]] = v[:, [2, 0, 1]] * 3
        # wyżej: w R* palec pierwszy stoi, więc w jego miejsca wchodzi wysokość i prędkość chwytaka; do 27.12 04:25 sieci R* tego nie widziały
        return O

    def krok(s, akc):
        wl = akc  # koszt ruchu liczy się od tego, co dodaje duża sieć
        if s.W is not None: import ewolucja as E; akc = np.clip(E.ruch(np.broadcast_to(s.W, (s.n, *s.W.shape)), E.cechy(s)) + s.pop * akc, -1, 1)  # mała sieć z ewolucji + poprawka dużej
        c = np.tile(SR0, (s.n, 1)); c[:, s.ster] += akc * ZAK[s.ster] * np.where(np.isin(s.war, ["RD", "RG"]) & (np.array(s.ster) < 3), 2.5, 1); st0 = s.u.copy(); s.u += np.clip(c - s.u, -VM, VM) if s.war != "RG" else np.clip((c - s.u) * np.r_[[.25] * 3, [1] * 6], -VM * np.r_[[.8] * 3, [1] * 6], VM * np.r_[[.8] * 3, [1] * 6]); U = st0[:, None] + (s.u - st0)[:, None] * ((np.arange(POD) + 1) / POD)[None, :, None]
        Z, _ = s.ro.rollout([s.m[j] for j in s.idx], s.d, s.stan, U, nstep=POD, skip_checks=False); a0 = s.czytaj()[5]; s.stan = Z[:, -1].copy(); s.t += 1; zle = ~np.isfinite(s.stan).all(1) | (np.abs(s.stan) > 1e3).any(1); s.stan[zle] = 0; s.stan[zle, 4 + RA] = 1
        q, v, o, do, g, a, odl = s.czytaj(); nach = np.degrees(np.arccos(np.clip(o[:, 2], -1, 1))); f = np.arctan2(o[:, 1], o[:, 0]); df = (f - s.kat + np.pi) % (2 * np.pi) - np.pi; s.kat = f; wst = np.clip((nach - 12) / 25, 0, 1) * np.clip((86 - nach) / 12, 0, 1); obr = df / 2 / np.pi * wst
        # nagroda rośnie już od małych kółek (sin² nachylenia); w biegach n_* poniżej 12° nie było nic i sieć tylko trzymała
        upadl = zle | (odl > .028) | (np.abs(a) > .078); r = KOLKA * np.clip(obr / KROK, -2.5, 2.5) / 2 + np.clip(df / 2 / np.pi / KROK, -2.5, 2.5) / 2 * np.minimum(np.sin(np.radians(np.minimum(nach, 90))) ** 2 / .4, 1) - SLIZG * np.clip((np.abs(a - CEL_A) - (.010 if s.war[0] == "R" else 0)) / .02, 0, 2) ** 2 - .02 * (wl ** 2).mean(1) - PODC * np.clip((a - a0) * 1000, -1, 1) - 4 * upadl; return r.astype(np.float32), upadl, dict(obr=obr, nach=nach, a=a, da=(a - a0) * 1000)


def ocena(akt, sw, sek=8):
    """Start z bezruchu na innych fizykach: odsetek trzymających do końca, obroty na sekundę w drugiej połowie, odsetek kręcących ≥1 obr/s, ślizg mm, średnie nachylenie."""
    sw.reset(np.arange(sw.n)); zyw = np.ones(sw.n, bool); T = int(sek / KROK); O, N, A = [], [], []
    for k in range(T):
        with torch.no_grad(): a = akt(torch.as_tensor(sw.obs(), device=URZ), False)[0].cpu().numpy()
        _, up, i = sw.krok(a); zyw &= ~up; O.append(i["obr"] * zyw); N.append(i["nach"]); A.append(i["a"])
    v = np.sum(O[T // 2:], 0) / (sek / 2); return zyw.mean(), np.median(v), (zyw & (v >= 1)).mean(), np.median(np.ptp(np.array(A[T // 2:]), axis=0)) * 1000, np.median(np.array(N[T // 2:])[:, zyw]) if zyw.any() else np.nan


def main():
    nazwa, zi, minuty, war = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]; start = len(sys.argv) == 6; mala = np.load(sys.argv[5]) if len(sys.argv) > 6 else None
    global CEL_A; import ewolucja
    if mala is not None: CEL_A = ewolucja.N.CEL_A = float(sys.argv[6]) / 1000
    kat = Path("logs/E35") / nazwa; kat.mkdir(parents=True, exist_ok=True); torch.manual_seed(zi); torch.set_num_threads(1); N, B, POJ, G = 256, 1024, 600_000, float(os.environ.get("GAMMA", .98)); na = len(STER[war])
    sw = Swiat(N, 1 + zi, war); eg = Swiat(64, 500 + zi, war, bank=64, lot=0., watki=1); sw.zs = float(os.environ.get("ZSUNIETY", 0)); sw.W = eg.W = mala; sw.pop = eg.pop = float(sys.argv[7]) if len(sys.argv) > 7 else .7; akt = Aktor(na).to(URZ); kry = nn.ModuleList([mlp(N_OBS + na, 1) for _ in range(2)]).to(URZ); cel = copy.deepcopy(kry); la = torch.tensor(-2.5, device=URZ, requires_grad=True)
    if start: CH = torch.load(sys.argv[5], map_location="cpu", weights_only=False).get("chwyt", CEL_A); assert abs(CH - CEL_A) < 1e-9, "inny chwyt niż w pliku"
    if start: p = torch.load(sys.argv[5], map_location=URZ, weights_only=False); akt.load_state_dict(p["akt"]); kry.load_state_dict(p["kry"]); cel.load_state_dict(p["cel"]); la.data = p["la"]; mala = sw.W = eg.W = p.get("mala"); sw.pop = eg.pop = p.get("pop", .7)
    oa, ok, ol = torch.optim.Adam(akt.parameters(), 3e-4), torch.optim.Adam(kry.parameters(), 3e-4), torch.optim.Adam([la], 3e-4); pam = [torch.zeros((POJ, k), device=URZ) for k in (N_OBS, na, 1, 1, N_OBS)]; wsk = pel = krok = 0; o = sw.obs(); t0 = ost = time.time(); nag = []; naj = 0
    log = open(kat / "log.csv", "a"); log.write("minuta,kroki,nagroda,trzyma_8s,obr_na_s,kreci,slizg_mm,nachylenie,alfa\n"); log.flush()
    while time.time() - t0 < minuty * 60:
        to = torch.as_tensor(o, device=URZ)
        with torch.no_grad(): a = akt(to)[0] if krok > 20 or start else (.4 if mala is not None else 1) * (2 * torch.rand((N, na), device=URZ) - 1)
        r, up, _ = sw.krok(a.cpu().numpy()); o2 = sw.obs(); g = torch.as_tensor((wsk + np.arange(N)) % POJ, device=URZ)
        for b, v in zip(pam, (to, a, torch.as_tensor(r[:, None], device=URZ), torch.as_tensor(up[:, None].astype(np.float32), device=URZ), torch.as_tensor(o2, device=URZ))): b[g] = v
        wsk = (wsk + N) % POJ; pel = min(POJ, pel + N); krok += 1; nag.append(r.mean()); k = np.flatnonzero(up | (sw.t >= 600))
        if len(k): sw.reset(k); o2 = sw.obs()
        o = o2
        if pel < 5000: continue
        for u in range(4):
            j = torch.randint(0, pel, (B,), device=URZ); so, sa, rr, d, s2 = (b[j] for b in pam); al = la.exp().detach()
            with torch.no_grad(): a2, lp = akt(s2); x2 = torch.cat([s2, a2], 1); y = rr[:, 0] + G * (1 - d[:, 0]) * (torch.min(cel[0](x2), cel[1](x2))[:, 0] - al * lp)
            x = torch.cat([so, sa], 1); lk = sum(((q(x)[:, 0] - y) ** 2).mean() for q in kry); ok.zero_grad(); lk.backward(); ok.step()
            if u % 2 == 0:
                ap, lp = akt(so); xp = torch.cat([so, ap], 1); st = (al * lp - torch.min(kry[0](xp), kry[1](xp))[:, 0]).mean(); oa.zero_grad(); st.backward(); oa.step(); sl = -(la.exp() * (lp.detach() - .8 * na)).mean(); ol.zero_grad(); sl.backward(); ol.step()
            with torch.no_grad(): torch._foreach_lerp_(list(cel.parameters()), list(kry.parameters()), .01)
        if time.time() - ost > 45:
            ost = time.time(); e = ocena(akt, eg); log.write(f"{(ost - t0) / 60:.1f},{krok * N},{np.mean(nag):.3f},{e[0]:.3f},{e[1]:.2f},{e[2]:.3f},{e[3]:.0f},{e[4]:.0f},{la.exp().item():.4f}\n"); log.flush(); nag = []; torch.save(dict(akt=akt.state_dict(), kry=kry.state_dict(), cel=cel.state_dict(), la=la.data, war=war, mala=mala, chwyt=CEL_A, pop=sw.pop), kat / "siec.pt")
            if e[2] > naj: naj = e[2]; shutil.copy(kat / "siec.pt", kat / "siec_naj.pt")
    log.write("KONIEC\n")


if __name__ == "__main__": main()
