"""E34: sieć-uczeń. Widzi dwa obrazy i odczyty napędów, pamięta kilka sekund, oddaje ruch. Uczy się od nauczyciela na własnych próbach (DAgger).
python uczen.py NAZWA ZIARNO MINUTY NAUCZYCIEL.pt [punkt_startowy]"""
import os
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from nauczyciel import URZ, Aktor
from oczy import D415, H, HN, W, WN, Oczy
from swiat import N_AKC, Swiat

if D415: from swiat2 import N_RUCH, SwiatD as Swiat

N_POM = 13  # położenie rysika względem chwytaka 3, oś 3, położenie w świecie 3, czy puszczony 1, położenie dłoni względem chwytaka 3
N_CEL = N_POM  # tyle liczb ma wzór odpowiedzi
if D415: N_POM, N_CEL = 14, 15  # etap 2: + czy widać teraz; we wzorze jeszcze: czy rysik był już kiedyś widziany
N_CIALO = 19  # 6 odczytów, 6 różnic cel–odczyt, 6 liczb poprzedniego ruchu, dozwolona prędkość: wszystko dostępne na prawdziwym ramieniu
SZUM_ENK = np.radians(.3)


class Oko(nn.Module):
    """Mały splot; 48 „punktów uwagi” (gdzie w obrazie) i krótki opis całości (co widać)."""
    def __init__(s, kan, h, w):
        super().__init__(); s.a = nn.Sequential(nn.PixelUnshuffle(2), nn.Conv2d(4 * kan, 48, 3, 2, 1), nn.GroupNorm(8, 48), nn.SiLU(), nn.Conv2d(48, 64, 3, 1, 1), nn.SiLU(), nn.Conv2d(64, 48, 3, 1, 1))
        s.b = nn.Sequential(nn.SiLU(), nn.Conv2d(48, 64, 3, 2, 1), nn.SiLU(), nn.Conv2d(64, 32, 3, 2, 1), nn.SiLU(), nn.Flatten(), nn.LazyLinear(128)); h, w = h // 4, w // 4
        y, x = torch.meshgrid(torch.linspace(-1, 1, h), torch.linspace(-1, 1, w), indexing="ij"); s.register_buffer("sx", x.reshape(1, 1, -1)); s.register_buffer("sy", y.reshape(1, 1, -1))

    def forward(s, i):
        with torch.autocast(i.device.type, dtype=torch.float16, enabled=i.device.type == "mps"): c = s.a(i); b = s.b(c)
        c, b = c.float(), b.float(); p = c.flatten(2).softmax(-1); return torch.cat([(p * s.sx).sum(-1), (p * s.sy).sum(-1), (p * c.flatten(2)).sum(-1) * .2, b], 1)


class Blok(nn.Module):
    def __init__(s, k): super().__init__(); s.b = nn.Sequential(nn.SiLU(), nn.Conv2d(k, k, 3, 1, 1), nn.SiLU(), nn.Conv2d(k, k, 3, 1, 1)); nn.init.zeros_(s.b[3].weight); nn.init.zeros_(s.b[3].bias)
    def forward(s, x): return x + s.b(x)


class Oko2(nn.Module):
    """Większe oko (po diagnozie etapu 2: stare myliło się o 2–5 cm na wyraźnych klatkach). Te same „punkty uwagi”, więcej warstw, współrzędne obrazu na wejściu."""
    def __init__(s, kan, h, w):
        super().__init__(); y, x = torch.meshgrid(torch.linspace(-1, 1, h // 4), torch.linspace(-1, 1, w // 4), indexing="ij"); s.register_buffer("xy", torch.stack([x, y])[None])
        s.a = nn.Sequential(nn.PixelUnshuffle(2), nn.Conv2d(4 * kan, 62, 3, 2, 1)); s.b = nn.Sequential(nn.GroupNorm(8, 64), Blok(64), Blok(64)); s.p = nn.Conv2d(64, 64, 1)
        s.c = nn.Sequential(nn.Conv2d(64, 128, 3, 2, 1), nn.GroupNorm(8, 128), Blok(128), Blok(128), Blok(128), nn.SiLU(), nn.Conv2d(128, 48, 3, 2, 1), nn.SiLU(), nn.Flatten(), nn.LazyLinear(256))

    def forward(s, i):
        with torch.autocast(i.device.type, dtype=torch.float16, enabled=i.device.type == "mps"): x = s.a(i); x = s.b(torch.cat([x, s.xy.expand(len(x), -1, -1, -1).to(x.dtype)], 1)); k = s.p(x); b = s.c(x)
        k, b = k.float(), b.float(); p = k.flatten(2).softmax(-1); x, y = s.xy.flatten(2)[:, :1], s.xy.flatten(2)[:, 1:]; return torch.cat([(p * x).sum(-1), (p * y).sum(-1), (p * k.flatten(2)).sum(-1) * .2, b], 1)


class Uczen(nn.Module):
    """oczy: obraz → cechy (uczone w oko.py). Reszta: cechy + ciało → pamięć → ruch."""
    def __init__(s, h=512, duze=False):
        super().__init__(); s.h = h; s.o1 = (Oko2 if duze else Oko)(3, H, W); s.o2 = None if D415 else Oko(1, HN, WN); s.wid = nn.Sequential(nn.LazyLinear(512), nn.LayerNorm(512), nn.SiLU(), nn.Linear(512, 256), nn.LayerNorm(256), nn.SiLU()); s.zgad = nn.Linear(256, N_POM + N_AKC)
        s.l = nn.Sequential(nn.LazyLinear(h), nn.LayerNorm(h), nn.SiLU()); s.g = nn.GRU(h, h, batch_first=True); s.akc = nn.Sequential(nn.Linear(h, 256), nn.SiLU(), nn.Linear(256, N_AKC)); s.pom = nn.Sequential(nn.Linear(h, 256), nn.SiLU(), nn.Linear(256, N_POM))

    def oczy(s, i1, i2, c):
        """[B,k,H,W] w 0..1 → cechy [B,256+N_POM] (opis i wprost zgadnięte położenie rysika)"""
        w = s.wid(torch.cat([s.o1(i1 * 2 - 1), c] if D415 else [s.o1(i1 * 2 - 1), s.o2(i2 * 2 - 1), c], 1)); z = s.zgad(w); return torch.cat([w, z[:, :N_POM]], 1), z

    def ruch(s, f, c, h0, zer=None):
        """f [B,T,·], c [B,T,19], h0 [1,B,h], zer [B,T]: 1 = przed tym krokiem zaczęła się nowa próba."""
        x = s.l(torch.cat([f, c], 2))
        if zer is None: y, h0 = s.g(x, h0)
        else:
            o = []
            for t in range(x.shape[1]): h0 = h0 * (1 - zer[:, t])[None, :, None]; a, h0 = s.g(x[:, t:t + 1], h0); o.append(a)
            y = torch.cat(o, 1)
        return torch.tanh(s.akc(y)), s.pom(y), h0

    def krok(s, i1, i2, c, h0):
        """Jedna decyzja, wszystko w numpy (tak samo użyje jej prawdziwe ramię)."""
        with torch.no_grad(): c = torch.as_tensor(c, device=URZ); f, _ = s.oczy(T1(i1), T2(i2), c); a, _, h0 = s.ruch(f[:, None], c[:, None], h0)
        return a[:, 0].cpu().numpy(), h0


class Psuj:
    """Losowe światło, kontrast, barwa, rozmycie i szum: stałe przez całą próbę (szum osobno w każdej klatce). Obrazy [B,k,H,W] w 0..1."""
    def __init__(s, n): s.p = [s._los(n, k) for k in (3, 1)]
    def _los(s, n, k):
        f = lambda a, b, j=1: torch.empty((n, j, 1, 1), device=URZ).uniform_(a, b); return [f(-.6, 1).clamp(min=0), f(.6, 1.4), f(.7, 1.3) * f(.85, 1.15, k), f(-.12, .12), f(.7, 1.4), f(0, .05)]
    def nowe(s, i):
        for m, k in zip(s.p, (3, 1)):
            for a, b in zip(m, s._los(len(i), k)): a[torch.as_tensor(i, device=URZ)] = b
    def __call__(s, *obr):
        o = []
        for x, (r, k, w, d, g, z) in zip(obr, s.p): x = x + r * (F.avg_pool2d(F.pad(x, (1,) * 4, mode="replicate"), 3, 1) - x); x = (((x - .5) * k + .5) * w + d).clamp(0, 1) ** g; o.append((x + torch.randn_like(x) * z).clamp(0, 1))
        return o


class Klasa:
    """Światy + kamery z opóźnieniem + znikanie rysika. Daje uczniowi dokładnie to, co da prawdziwe ramię."""
    def __init__(s, n, ziarno, procesy=int(os.environ.get("OCZY", 4)), znika=0.0, wyg=0, **kw):
        s.sw = Swiat(n, ziarno, **kw); s.n, s.nq = n, s.sw.m0.nq; s.oczy = Oczy(n, s.nq, procesy, 400, wyg); s.r = np.random.default_rng(ziarno + 7); s.znika = 0 if D415 else znika
        s.hist = np.repeat(s._teraz()[None], 4, 0); s.op1, s.op2 = s.r.integers(1, 3, n), s.r.integers(0, 2, n); s.ukryj = np.zeros((n, 2), int); s.nowe(np.arange(n))

    def _teraz(s): return np.concatenate([s.sw.stan[:, 1:1 + s.nq], s.sw.dp, s.sw.dq], 1)

    def nowe(s, i):
        s.hist[:, i] = s._teraz()[i]; s.oczy.wk[i] = s.r.integers(0, 1 << 30, len(i)); s.op1[i], s.op2[i] = s.r.integers(1, 3, len(i)), s.r.integers(0, 2, len(i))
        a = s.r.integers(5, 40, len(i)); s.ukryj[i] = np.stack([a, a + s.r.integers(5, 21, len(i))], 1); s.ukryj[i[s.r.random(len(i)) >= s.znika]] = 0

    def zacznij(s):
        n = np.arange(s.n); S = [s.hist[s.op1, n].copy(), s.hist[s.op2, n].copy()]; u = (s.sw.t >= s.ukryj[:, 0]) & (s.sw.t < s.ukryj[:, 1]) & (s.sw.eq > 0); ra = s.sw.ra
        for x, c in zip(S, (s.oczy.S1, s.oczy.S2)): x[u, ra + 2] = -5; x[u, s.nq + 2] = -5; c[:] = x
        s.oczy.zacznij(); sw = s.sw; q = sw.q + s.r.normal(0, SZUM_ENK, sw.q.shape); s.cialo = np.concatenate([q, (sw.cel - q) * 4, sw.akc, sw.vmax[:, None]], 1).astype(np.float32)

    def odbierz(s): i1, i2 = s.oczy.odbierz(); return i1.copy(), i2.copy(), s.cialo

    def widok(s): s.zacznij(); return s.odbierz()

    def krok(s, a):
        o = s.sw.krok(a); s.hist[1:] = s.hist[:-1].copy(); s.hist[0] = s._teraz(); k = np.flatnonzero(o[3]["koniec"])
        if len(k): s.nowe(k)
        return o

    def pomoc(s): w = s.sw; return np.concatenate([w.wek * 10, w.osg, w.p * 4, (w.eq[:, None] == 0), np.einsum("nij,ni->nj", w.R, w.dp - w.g) * 5] + ([w.wid[:, None], w.tw[:, None] >= 0] if D415 else []), 1).astype(np.float32)


T1 = lambda i: torch.as_tensor(i, device=URZ).permute(*range(i.ndim - 3), -1, -3, -2).contiguous().float() / 255
T2 = lambda i: torch.as_tensor(i, device=URZ).unsqueeze(-3).float() / 255


def nowy(p=None, duze=False):
    u = Uczen(duze=duze or (p is not None and "o1.xy" in p)).to(URZ); c = torch.zeros(2, N_CIALO, device=URZ); f, _ = u.oczy(torch.zeros(2, 3, H, W, device=URZ), torch.zeros(2, 1, HN, WN, device=URZ), c); u.ruch(f[:, None], c[:, None], torch.zeros(1, 2, u.h, device=URZ))
    if p is not None:
        if p["zgad.weight"].shape[0] == 10 + N_AKC:  # starsze sieci nie zgadywały położenia dłoni: dokładamy trzy wyjścia
            s = u.state_dict(); p = dict(p)
            for k in ("zgad.weight", "zgad.bias"): p[k] = torch.cat([p[k][:10], s[k][10:13], p[k][10:]])
            for k in ("pom.2.weight", "pom.2.bias"): p[k] = torch.cat([p[k], s[k][10:13]])
            w = p["l.0.weight"]; p["l.0.weight"] = torch.cat([w[:, :266], torch.zeros_like(w[:, :3]), w[:, 266:]], 1)
        u.load_state_dict(p)
    return u


def nauczyciel(p):
    a = Aktor(N_RUCH) if D415 else Aktor(); a.load_state_dict(torch.load(p, map_location="cpu")["akt"]); return a


def strata_pom(p, c, teraz=False):
    """Błąd położenia liczy się tym mocniej, im bliżej rysika jest chwytak. Etap 2: tylko gdy rysik jest w kadrze (`teraz`, oczy) albo był już widziany (pamięć)."""
    if D415: w = c[..., 13:14] if teraz else c[..., 14:15]; e = F.smooth_l1_loss(p.contiguous(), c[..., :14], beta=.05, reduction="none"); v = w / (w.mean() + .02); return (e[..., :3] * v / (c[..., :3].norm(dim=-1, keepdim=True) + .3)).mean() + .3 * (e[..., 3:9] * v).mean() + .1 * (e[..., 9:13] * v).mean() + .1 * e[..., 13:].mean()
    w = 1 / (c[..., :3].norm(dim=-1, keepdim=True) + .3); e = F.smooth_l1_loss(p.contiguous(), c, beta=.05, reduction="none"); return (e[..., :3] * w).mean() + .3 * e[..., 3:].mean()


def main():
    """Oczy zamrożone; pamięć i ruch uczą się na własnych próbach, nauczyciel tylko mówi, co zrobiłby w każdej chwili.
    python uczen.py NAZWA ZIARNO MINUTY NAUCZYCIEL.pt SIEC.pt   (SIEC z oko.py albo wcześniejszego uczen.py)"""
    nazwa, ziarno, minuty = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); kat = Path("logs/E34") / nazwa; kat.mkdir(parents=True, exist_ok=True); torch.manual_seed(ziarno); np.random.seed(ziarno)
    N, TT, B, T, ROZ = 256, 2400, 128, 32, 8; na = nauczyciel(sys.argv[4]); p = torch.load(sys.argv[5], map_location=URZ); u = nowy(p["uczen"]); dalej = "krok" in p; razem = len(sys.argv) > 6 and sys.argv[6] == "razem"
    if razem: TT = 700; PO = 80_000; O = [np.empty((PO, H, W, 3), np.uint8), np.empty((PO, HN, WN), np.uint8), np.empty((PO, N_CIALO), np.float32), np.empty((PO, N_CEL), np.float32), np.empty((PO, N_AKC), np.float32)]; no = 0; po = [*u.o1.parameters(), *(() if D415 else u.o2.parameters()), *u.wid.parameters(), *u.zgad.parameters()]; oo = torch.optim.AdamW(po, 3e-4, weight_decay=1e-4); so = []
    kl = Klasa(N, 200 + ziarno, znika=.25, wyg=20_000_000 * (ziarno + 1), poziom=1.0, ruch=.05, bank=8000, watki=2); ps = Psuj(N); par = [*u.l.parameters(), *u.g.parameters(), *u.akc.parameters(), *u.pom.parameters()]; op = torch.optim.AdamW(par, 5e-4, weight_decay=1e-4)
    M = [torch.zeros((TT, N, k), device=URZ, dtype=d) for k, d in ((256 + N_POM, torch.float16), (N_CIALO, torch.float32), (N_AKC, torch.float32), (N_CEL, torch.float32), (1, torch.float32))]
    h = torch.zeros((1, N, u.h), device=URZ); zer = np.ones(N, np.float32); t = nu = 0; t0 = ost = time.time(); ud, st = [], []; caly = np.ones(N, bool); log = open(kat / "log.csv", "a"); log.write("minuta,decyzje,kroki_nauki,strata_ruchu,strata_pom,udane,dlon,upuszczone,prob\n"); kl.zacznij()
    while time.time() - t0 < minuty * 60:
        cz = (time.time() - t0) / (minuty * 60); lr = 5e-4 * min(1, (nu + 1) / 300) * (.03 + .97 * .5 * (1 + np.cos(np.pi * min(1, cz))))
        for g in op.param_groups: g["lr"] = lr
        for _ in range((1 if razem else 3) if t > T + 8 else 0):  # karta uczy, gdy procesory rysują następne obrazy
            pel = min(t, TT); s0 = torch.randint(0, pel - T, (B,)) + (t - pel); j = torch.randint(0, N, (B,)); ix = ((s0[:, None] + torch.arange(T)) % TT).to(URZ); jx = j[:, None].expand(B, T).to(URZ); f, c, a, q, z = (m[ix, jx].float() for m in M)
            y, w, _ = u.ruch(f, c, torch.zeros((1, B, u.h), device=URZ), z[..., 0]); l1 = F.smooth_l1_loss(y[:, ROZ:].contiguous(), a[:, ROZ:].contiguous(), beta=.1); l2 = strata_pom(w[:, ROZ:], q[:, ROZ:].contiguous()); op.zero_grad(); (l1 + .1 * l2).backward(); nn.utils.clip_grad_norm_(par, 1.0); op.step(); nu += 1
            if nu % 10 == 0: st.append((l1.item(), l2.item()))
        if razem and no > 6000:
            for g in oo.param_groups: g["lr"] = .4 * lr
            j = np.sort(kl.r.integers(0, min(no, PO), 256)); x1, x2, xc, xp, xa = (b[j] for b in O); xc, xp, xa = (torch.as_tensor(x, device=URZ) for x in (xc, xp, xa)); z = u.oczy(*Psuj(256)(T1(x1), T2(x2)), xc)[1]
            l3 = strata_pom(z[:, :N_POM], xp, True) + .3 * F.smooth_l1_loss(z[:, N_POM:].contiguous(), xa, beta=.2); oo.zero_grad(); (1024 * l3).backward(); torch._foreach_div_([x.grad for x in po], 1024.0)
            if torch.isfinite(nn.utils.clip_grad_norm_(po, 1.0)): oo.step()
            if t % 10 == 0: e = (z[:, :3] - xp[:, :3]).norm(dim=1) * 100; g = xp[:, 13] > 0 if D415 else xp[:, 0] < 1e9; so.append((e[g].median().item(), e[g & (xp[:, :3].norm(dim=1) < .6)].median().item()))
        i1, i2, c = kl.odbierz(); an = na(torch.as_tensor(kl.sw.obs()), False)[2].detach().numpy(); beta = 0 if dalej else max(0, 1 - cz * minuty / 3)
        with torch.no_grad():
            ct = torch.as_tensor(c, device=URZ); zt = torch.as_tensor(zer, device=URZ); f = u.oczy(*ps(T1(i1), T2(i2)), ct)[0]; a, _, h = u.ruch(f[:, None], ct[:, None], h * (1 - zt)[None, :, None]); a = a[:, 0].cpu().numpy()
            for m, v in zip(M, (f, ct, torch.as_tensor(an, device=URZ), torch.as_tensor(kl.pomoc(), device=URZ), zt[:, None])): m[t % TT] = v.to(m.dtype)
        if razem:
            qp = kl.pomoc(); w = kl.r.random(N) < np.where(qp[:, 9] > 0, .05, np.where(np.linalg.norm(qp[:, :3], axis=1) < .3, .2, .7)); j = (no + np.arange(w.sum())) % PO; no += len(j)
            for b, v in zip(O, (i1, i2, c, kl.pomoc(), an)): b[j] = v[w]
        if t % 16 == 0: kto = kl.r.random(N) < beta
        caly &= ~kto; a = np.where(kto[:, None], an, a) + kl.r.normal(0, .15, a.shape) * (kl.r.random((N, 1)) < .2); inf = kl.krok(a)[3]; kon = inf["koniec"]; zer = kon.astype(np.float32); k = np.flatnonzero(kon); t += 1
        if len(k): ud += [(inf["udane"][i] * (not inf["dlon"][i]), inf["dlon"][i], inf["upadl"][i]) for i in k if caly[i]]; caly[k] = True; ps.nowe(k)
        kl.zacznij()
        if time.time() - ost > 60:
            ost = time.time(); s = np.mean(st, 0) if st else (0, 0); e = np.mean(ud[-800:], 0) if ud else (-1, -1, -1); log.write(f"{(ost - t0) / 60:.1f},{t * N},{nu},{s[0]:.4f},{s[1]:.4f},{e[0]:.3f},{e[1]:.3f},{e[2]:.3f},{len(ud)}" + (",{:.1f},{:.1f}".format(*np.nanmean(so, 0)) if razem and so else "") + "\n"); log.flush(); st = []; so = []; torch.save(dict(uczen=u.state_dict(), krok=nu), kat / "siec.pt")
    kl.odbierz(); torch.save(dict(uczen=u.state_dict(), krok=nu), kat / "siec.pt"); log.write("KONIEC\n"); kl.oczy.koniec()


if __name__ == "__main__": main()
