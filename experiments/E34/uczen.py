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
from oczy import H, HN, W, WN, Oczy
from swiat import LIMIT, N_AKC, Swiat

N_CIALO = 19  # 6 odczytów, 6 różnic cel–odczyt, 6 liczb poprzedniego ruchu, dozwolona prędkość: wszystko dostępne na prawdziwym ramieniu
SZUM_ENK = np.radians(.3)


class Oko(nn.Module):
    """Mały splot; 48 „punktów uwagi” (gdzie w obrazie) i krótki opis całości (co widać)."""
    def __init__(s, kan, h, w):
        super().__init__(); s.a = nn.Sequential(nn.Conv2d(kan, 24, 5, 2, 2), nn.SiLU(), nn.Conv2d(24, 48, 3, 2, 1), nn.GroupNorm(8, 48), nn.SiLU(), nn.Conv2d(48, 48, 3, 1, 1), nn.SiLU(), nn.Conv2d(48, 48, 3, 1, 1))
        s.b = nn.Sequential(nn.SiLU(), nn.Conv2d(48, 64, 3, 2, 1), nn.SiLU(), nn.Conv2d(64, 32, 3, 2, 1), nn.SiLU(), nn.Flatten(), nn.LazyLinear(128)); h, w = h // 4, w // 4
        y, x = torch.meshgrid(torch.linspace(-1, 1, h), torch.linspace(-1, 1, w), indexing="ij"); s.register_buffer("sx", x.reshape(1, 1, -1)); s.register_buffer("sy", y.reshape(1, 1, -1))

    def forward(s, i):
        with torch.autocast(i.device.type, dtype=torch.float16, enabled=i.device.type == "mps"): c = s.a(i); b = s.b(c)
        c, b = c.float(), b.float(); p = c.flatten(2).softmax(-1); return torch.cat([(p * s.sx).sum(-1), (p * s.sy).sum(-1), (p * c.flatten(2)).sum(-1) * .2, b], 1)


class Uczen(nn.Module):
    def __init__(s, h=384):
        super().__init__(); s.o1, s.o2 = Oko(3, H, W), Oko(1, HN, WN); s.l = nn.Sequential(nn.LazyLinear(h), nn.LayerNorm(h), nn.SiLU()); s.g = nn.GRU(h, h, batch_first=True)
        s.akc = nn.Sequential(nn.Linear(h, 256), nn.SiLU(), nn.Linear(256, N_AKC)); s.pom = nn.Sequential(nn.Linear(h, 256), nn.SiLU(), nn.Linear(256, 10))  # pom: tylko do nauki (gdzie jest rysik względem chwytaka)
        s.h = h

    def forward(s, i1, i2, c, h0, zer=None):
        """i1 [B,T,3,H,W] i2 [B,T,1,HN,WN] w 0..1, c [B,T,19], h0 [1,B,h], zer [B,T]: 1 = przed tym krokiem zaczęła się nowa próba."""
        B, T = c.shape[:2]; x = s.l(torch.cat([s.o1(i1.flatten(0, 1) * 2 - 1), s.o2(i2.flatten(0, 1) * 2 - 1), c.flatten(0, 1)], 1)).view(B, T, -1)
        if zer is None: y, h0 = s.g(x, h0)
        else:
            o = []
            for t in range(T): h0 = h0 * (1 - zer[:, t])[None, :, None]; a, h0 = s.g(x[:, t:t + 1], h0); o.append(a)
            y = torch.cat(o, 1)
        return torch.tanh(s.akc(y)), s.pom(y), h0


def psuj(i1, i2):
    """Losowe światło, kontrast, barwa, rozmycie, szum i małe przesunięcie: to samo w całym odcinku, szum osobno w każdej klatce."""
    B, T = i1.shape[:2]; o = []
    for i in (i1, i2):
        k = i.shape[2]; f = lambda a, b, n=1: torch.empty((B, 1, n, 1, 1), device=i.device).uniform_(a, b)
        x = i.flatten(0, 1); d = 3; x = F.pad(x, (d,) * 4, mode="replicate"); a, b = np.random.randint(0, 2 * d + 1, 2); x = x[:, :, a:a + i.shape[3], b:b + i.shape[4]]
        if np.random.random() < .4: x = F.avg_pool2d(F.pad(x, (1,) * 4, mode="replicate"), 3, 1)
        x = x.view(i.shape); x = (x - .5) * f(.6, 1.4) + .5; x = x * f(.7, 1.3) * f(.85, 1.15, k) + f(-.12, .12); x = x.clamp(0, 1) ** f(.7, 1.4); o.append((x + torch.randn_like(x) * f(0, .05)).clamp(0, 1))
    return o


class Klasa:
    """Światy + kamery z opóźnieniem + znikanie rysika. Daje uczniowi dokładnie to, co da prawdziwe ramię."""
    def __init__(s, n, ziarno, procesy=int(os.environ.get("OCZY", 4)), znika=0.0, wyg=0, **kw):
        s.sw = Swiat(n, ziarno, **kw); s.n, s.nq = n, s.sw.m0.nq; s.oczy = Oczy(n, s.nq, procesy, 400, wyg); s.r = np.random.default_rng(ziarno + 7); s.znika = znika
        s.hist = np.repeat(s._teraz()[None], 4, 0); s.op1, s.op2 = s.r.integers(1, 3, n), s.r.integers(0, 2, n); s.ukryj = np.zeros((n, 2), int); s.nowe(np.arange(n))

    def _teraz(s): return np.concatenate([s.sw.stan[:, 1:1 + s.nq], s.sw.dp, s.sw.dq], 1)

    def nowe(s, i):
        s.hist[:, i] = s._teraz()[i]; s.oczy.wk[i] = s.r.integers(0, 1 << 30, len(i)); s.op1[i], s.op2[i] = s.r.integers(1, 3, len(i)), s.r.integers(0, 2, len(i))
        a = s.r.integers(5, 40, len(i)); s.ukryj[i] = np.stack([a, a + s.r.integers(5, 21, len(i))], 1); s.ukryj[i[s.r.random(len(i)) >= s.znika]] = 0

    def widok(s):
        n = np.arange(s.n); S = [s.hist[s.op1, n].copy(), s.hist[s.op2, n].copy()]; u = (s.sw.t >= s.ukryj[:, 0]) & (s.sw.t < s.ukryj[:, 1]) & (s.sw.eq > 0); ra = s.sw.ra
        for x, c in zip(S, (s.oczy.S1, s.oczy.S2)): x[u, ra + 2] = -5; x[u, s.nq + 2] = -5; c[:] = x
        i1, i2 = s.oczy.rysuj(); sw = s.sw; q = sw.q + s.r.normal(0, SZUM_ENK, sw.q.shape)
        return i1.copy(), i2.copy(), np.concatenate([q, (sw.cel - q) * 4, sw.akc, sw.vmax[:, None]], 1).astype(np.float32)

    def krok(s, a):
        o = s.sw.krok(a); s.hist[1:] = s.hist[:-1].copy(); s.hist[0] = s._teraz(); k = np.flatnonzero(o[3]["koniec"])
        if len(k): s.nowe(k)
        return o

    def pomoc(s): w = s.sw; return np.concatenate([w.wek * 10, w.osg, w.p * 4, (w.eq[:, None] == 0)], 1).astype(np.float32)


T1 = lambda i: torch.as_tensor(i, device=URZ).permute(*range(i.ndim - 3), -1, -3, -2).float() / 255
T2 = lambda i: torch.as_tensor(i, device=URZ).unsqueeze(-3).float() / 255


def main():
    nazwa, ziarno, minuty, naucz = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]; kat = Path("logs/E34") / nazwa; kat.mkdir(parents=True, exist_ok=True)
    torch.manual_seed(ziarno); np.random.seed(ziarno); N, T, K = 256, 16, 14; pn = torch.load(naucz, map_location=URZ); na = Aktor().to(URZ); na.load_state_dict(pn["akt"]); na.eval()
    kl = Klasa(N, 200 + ziarno, znika=0.0, wyg=1_000_000 * (ziarno + 1), poziom=1.0, ruch=0.0, bank=6000); u = Uczen().to(URZ); i1, i2, c = kl.widok(); h = torch.zeros((1, N, u.h), device=URZ)
    with torch.no_grad(): u(T1(i1[:, None]), T2(i2[:, None]), torch.as_tensor(c[:, None], device=URZ), h)
    it0 = 0
    if len(sys.argv) > 5: p = torch.load(sys.argv[5], map_location=URZ); u.load_state_dict(p["uczen"]); it0 = p["it"]; kl.sw.ruch, kl.znika = p["ruch"], p["znika"]
    op = torch.optim.AdamW(u.parameters(), 5e-4, weight_decay=1e-4); buf = []; zer = np.ones(N, np.float32); t0 = ost = time.time(); it = it0; kon_u, ud_u, st = [], [], []
    log = open(kat / "log.csv", "a"); log.write("minuta,obieg,strata_ruchu,strata_pom,blad_mm,udane_ucznia,prob,ruch,znika\n")
    while time.time() - t0 < minuty * 60:
        beta = max(0, 1 - it / 40); kto = kl.r.random(N) < beta; h0 = h.clone(); D = [[] for _ in range(6)]; caly = ~kto; u.eval()
        for t in range(T):
            with torch.no_grad():
                h = h * (1 - torch.as_tensor(zer, device=URZ))[None, :, None]; a, _, h = u(T1(i1[:, None]), T2(i2[:, None]), torch.as_tensor(c[:, None], device=URZ), h); an = na(torch.as_tensor(kl.sw.obs(), device=URZ), False)[2].cpu().numpy()
            for b, v in zip(D, (i1, i2, c, an, kl.pomoc(), zer.copy())): b.append(v)
            a = np.where(kto[:, None], an, a[:, 0].cpu().numpy()); a = a + kl.r.normal(0, .1, a.shape) * (kl.r.random((N, 1)) < .3)
            _, _, _, inf = kl.krok(a); zer = inf["koniec"].astype(np.float32); f = inf["koniec"] & caly
            if beta == 0: kon_u += [1] * int(f.sum()); ud_u += list(inf["udane"][f])
            i1, i2, c = kl.widok()
        buf.append([np.stack(x, 1) for x in D] + [h0.cpu().numpy()[0]]); buf = buf[-K:]; u.train(); lr = 5e-4 * min(1, (it - it0 + 1) / 10) * (.5 * (1 + np.cos(np.pi * min(1, (time.time() - t0) / (minuty * 60)))) * .95 + .05)
        for g in op.param_groups: g["lr"] = lr
        for _ in range(8):
            z = [(kl.r.integers(len(buf)), kl.r.integers(N, size=16)) for _ in range(4)]; x1, x2, xc, xa, xp, xz, xh = (np.concatenate([buf[b][k][j] for b, j in z]) for k in range(7))
            a, p, _ = u(*psuj(T1(x1), T2(x2)), torch.as_tensor(xc, device=URZ), torch.as_tensor(xh, device=URZ)[None], torch.as_tensor(xz, device=URZ)); cp = torch.as_tensor(xp, device=URZ)
            l1 = F.smooth_l1_loss(a, torch.as_tensor(xa, device=URZ), beta=.2); l2 = F.smooth_l1_loss(p, cp, beta=.2); op.zero_grad(); (1024 * (l1 + .3 * l2)).backward(); torch._foreach_div_([g.grad for g in u.parameters()], 1024.0); gn = nn.utils.clip_grad_norm_(u.parameters(), 1.0)  # skalowanie: małe gradienty nie giną w 16 bitach
            if torch.isfinite(gn): op.step()
            st.append((l1.item(), l2.item(), (p[..., :3] - cp[..., :3]).norm(dim=-1).median().item() * 100))
        it += 1
        if len(ud_u) >= 600 and np.mean(ud_u[-600:]) > .6 and kl.znika == 0: kl.znika = .3; kl.sw.ruch = .02
        if len(ud_u) >= 3000 and np.mean(ud_u[-600:]) > .6: kl.sw.ruch = .05
        if time.time() - ost > 60:
            ost = time.time(); s = np.mean(st, 0); log.write(f"{(ost - t0) / 60:.1f},{it},{s[0]:.4f},{s[1]:.4f},{s[2]:.1f},{np.mean(ud_u[-600:]) if ud_u else -1:.3f},{len(ud_u)},{kl.sw.ruch},{kl.znika}\n"); log.flush(); st = []
            torch.save(dict(uczen=u.state_dict(), it=it, ruch=kl.sw.ruch, znika=kl.znika), kat / "siec.pt")
    log.write("KONIEC\n"); kl.oczy.koniec()


if __name__ == "__main__": main()
