"""E26: jeden model świata dla ogólnych ruchów chwytaka. Co 0,05 s: punkty chwytaka (gdzie są i dokąd pojechałyby w powietrzu) + punkty przedmiotu → ruch przedmiotu w przestrzeni (przesunięcie i obrót).
Nie ma tu pojęć: pchnięcie, chwyt, przewrócenie, uniesienie. Założone przez nas: przedmiot jest sztywny, punkty i ich normalne są znane (na razie z symulatora), grawitacja działa w dół (symetria obrotu wokół pionu).
`Regula`: ta sama rola bez nauki: dotknięty punkt jedzie z chwytakiem."""
import torch
import torch.nn as nn

S_, DT = 0.01, 0.05  # skala ruchu [m] i krok [s]


def obrot(w):
    """Wektor obrotu [B, 3] → macierz."""
    t = torch.sqrt((w * w).sum(-1) + 1e-12)[:, None, None]; o = torch.zeros_like(w[:, 0])
    K = torch.stack([torch.stack([o, -w[:, 2], w[:, 1]], -1), torch.stack([w[:, 2], o, -w[:, 0]], -1), torch.stack([-w[:, 1], w[:, 0], o], -1)], 1)
    return torch.eye(3, device=w.device) + torch.sin(t) / t * K + (1 - torch.cos(t)) / t ** 2 * K @ K


def styki(c, R, P, Nn, g0):
    """Najbliższy punkt powierzchni dla każdego punktu chwytaka. → punkt, normalna, odległość ze znakiem (ujemna: chwytak „w środku”), numer"""
    X, N = c[:, None] + P @ R.transpose(1, 2), Nn @ R.transpose(1, 2); i = torch.cdist(g0, X).argmin(-1)
    p, n = torch.gather(X, 1, i[..., None].expand(-1, -1, 3)), torch.gather(N, 1, i[..., None].expand(-1, -1, 3))
    return p, n, ((g0 - p) * n).sum(-1), i


class Model(nn.Module):
    """Dotyki (32 punkty chwytaka najbliższe przedmiotowi) i 24 punkty bryły → suma i największa odpowiedź → ruch sztywny przedmiotu. Wersja z siłami w punktach i trzema poprawkami była w próbach 3 razy wolniejsza i nie lepsza."""

    def __init__(s, h=96, ile=32):
        super().__init__(); s.ile = ile
        s.a = nn.Sequential(nn.Linear(23, h), nn.SiLU(), nn.Linear(h, h), nn.SiLU()); s.b = nn.Sequential(nn.Linear(7, 64), nn.SiLU(), nn.Linear(64, 64), nn.SiLU())
        s.o = nn.Sequential(nn.Linear(2 * h + 128, 160), nn.SiLU(), nn.Linear(160, 160), nn.SiLU(), nn.Linear(160, 6)); nn.init.zeros_(s.o[-1].weight); nn.init.zeros_(s.o[-1].bias)

    def forward(s, c, R, dc, dR, P, Nn, kt, g0, g1, jaw):
        """c, R: poza; dc, dR: poprzedni krok (przesunięcie, obrót); P, Nn: punkty i normalne w układzie przedmiotu; kt: numery 24 punktów opisujących bryłę → nowe c, R"""
        j = torch.cdist(g0, c[:, None] + P[:, ::4] @ R.transpose(1, 2)).amin(-1).topk(s.ile, largest=False).indices[..., None].expand(-1, -1, 3)
        g0, g1, jaw = torch.gather(g0, 1, j), torch.gather(g1, 1, j), torch.gather(jaw.expand(len(c), -1, -1), 1, j[..., :2]); p, n, d, _ = styki(c, R, P, Nn, g0); r = p - c[:, None]; u = g1 - g0
        pop = lambda r: dc[:, None] + r - r @ dR  # ruch punktu w poprzednim kroku: r − dRᵀ r
        f = torch.cat([((g0 - p) / S_).clamp(-3, 3), n, (d / 0.005).clamp(-4, 4)[..., None], (((g1 - p) * n).sum(-1) / 0.005).clamp(-4, 4)[..., None], u / S_, r / 0.03, pop(r) / S_, (g0[..., 2:] / 0.03).clamp(-1, 4), p[..., 2:] / 0.03, jaw, torch.exp(-d.abs() / 0.003)[..., None], (u * n).sum(-1, keepdim=True) / S_], -1)
        w = torch.exp(-(g0 - p).norm(dim=-1) / 0.02)[..., None]; h = s.a(f) * w
        q = torch.gather(P, 1, kt[..., None].expand(-1, -1, 3)) @ R.transpose(1, 2); z = s.b(torch.cat([q / 0.03, (c[:, None, 2:] + q[..., 2:]) / 0.03, pop(q) / S_], -1))
        y = s.o(torch.cat([h.sum(1) / 8, h.amax(1), z.mean(1), z.amax(1)], -1))
        return c + S_ * y[:, :3], obrot(0.15 * y[:, 3:]) @ R


class Regula:
    """Bez nauki: dotknięty punkt jedzie z chwytakiem. Przedmiot ustępuje tak, żeby palec w niego nie wszedł: najmniejszy ruch po stole (przesunięcie i obrót wokół pionu) zgodny ze wszystkimi dotykami.
    Chwyt: obie szczęki dotykają przeciwnych ścian → przedmiot jedzie razem z nieruchomą szczęką, także w górę. Puszczony opada na stół.
    prog [m], rho (opór obrotu [m]), zysk, tarcie (jak mocno palec ciągnie powierzchnię wzdłuż siebie, np. naciskając z góry) i chwyt dobierane na przeżyciach robota (dostroj)."""

    def __init__(s, prog=0.002, rho=0.02, zysk=1.0, tarcie=0.0, chwyt=True):
        s.prog, s.rho, s.zysk, s.tarcie, s.chwyt = prog, rho, zysk, tarcie, chwyt

    def __call__(s, c, R, dc, dR, P, Nn, kt, g0, g1, jaw):
        p, n, _, _ = styki(c, R, P, Nn, g1); d1 = ((g1 - p) * n).sum(-1); bok = (g1 - p - d1[..., None] * n).norm(dim=-1); B, dev = len(c), c.device
        W = ((d1 < 0) & (bok < 0.006)).float(); cel = s.zysk * d1.clamp(max=0)  # tyle trzeba się cofnąć wzdłuż normalnej (ujemne)
        r = p - c[:, None]; k = r[..., 0] * n[..., 1] - r[..., 1] * n[..., 0]; J = torch.stack([n[..., 0], n[..., 1], k], -1)  # ruch po stole: vx, vy, ω
        A = torch.einsum("bgi,bgj,bg->bij", J, J, W); e = torch.einsum("bgi,bg,bg->bi", J, cel, W)
        if s.tarcie:
            u = g1 - g0; ut = u - (u * n).sum(-1, keepdim=True) * n; Jt = torch.zeros(*r.shape[:2], 2, 3, device=dev); Jt[..., 0, 0] = Jt[..., 1, 1] = 1; Jt[..., 0, 2], Jt[..., 1, 2] = -r[..., 1], r[..., 0]
            A = A + s.tarcie * torch.einsum("bgki,bgkj,bg->bij", Jt, Jt, W); e = e + s.tarcie * torch.einsum("bgki,bgk,bg->bi", Jt, ut[..., :2], W)
        t = torch.linalg.solve(A + 1e-2 * torch.diag(torch.tensor([1.0, 1.0, s.rho ** 2], device=dev)), e)
        z = torch.zeros(B, 3, device=dev); z[:, 2] = t[:, 2]; dRn = obrot(z); cn = torch.cat([c[:, :2] + t[:, :2], c[:, 2:]], 1); Rn = dRn @ R; ch = torch.zeros(B, dtype=torch.bool, device=dev)
        if s.chwyt:
            p0, n0, d0, _ = styki(c, R, P, Nn, g0); bl = (d0 < s.prog) & ((g0 - p0 - d0[..., None] * n0).norm(dim=-1) < 0.006); a, b = bl & (jaw[0, :, 0] > 0.5), bl & (jaw[0, :, 1] > 0.5)
            na, nb = [(n0 * q[..., None]).sum(1) / q.sum(1, keepdim=True).clamp(min=1) for q in (a, b)]; ch = a.any(1) & b.any(1) & ((na * nb).sum(-1) < -0.5)
            F = jaw[0, :, 0] > 0.5; X0, X1 = g0[:, F], g1[:, F]; m0, m1 = X0.mean(1), X1.mean(1); u_, _, v_ = torch.linalg.svd(torch.einsum("bgi,bgj->bij", X1 - m1[:, None], X0 - m0[:, None])); Dg = torch.eye(3, device=dev).expand(B, 3, 3).clone(); Dg[:, 2, 2] = torch.det(u_ @ v_); Rg = u_ @ Dg @ v_
            cn, Rn = torch.where(ch[:, None], m1 + torch.einsum("bij,bj->bi", Rg, c - m0), cn), torch.where(ch[:, None, None], Rg @ R, Rn)
        dol = (cn[:, None] + P @ Rn.transpose(1, 2))[..., 2].amin(1)
        return torch.cat([cn[:, :2], (cn[:, 2] - torch.where(ch, dol.clamp(max=0), dol))[:, None]], 1), Rn


def dostroj(blad):
    """Najlepsza reguła według `blad(regula)` → liczba (na przeżyciach robota). Siatka 3 × 3 × 4 × 2 i dwie wartości zysku."""
    return min(((float(blad(q)), i, q) for i, q in enumerate(Regula(p, r, z, t, c) for p in (0.001, 0.002, 0.004) for r in (0.01, 0.02, 0.04) for z in (0.7, 1.0) for t in (0.0, 0.1, 0.5, 2.0) for c in (False, True) if c or p == 0.002)))[2]


def rozwin(f, c, R, P, Nn, kt, G, jaw, dc=None, dR=None):
    """Cały ruch z wyobraźni: G [B, T+1, M, 3] → c [B, T+1, 3], R [B, T+1, 3, 3]"""
    dc, dR = torch.zeros_like(c) if dc is None else dc, torch.eye(3, device=c.device).expand_as(R) if dR is None else dR; C, Rr = [c], [R]
    for t in range(G.shape[1] - 1):
        cn, Rn = f(c, R, dc, dR, P, Nn, kt, G[:, t], G[:, t + 1], jaw); dc, dR = cn - c, Rn @ R.transpose(1, 2); c, R = cn, Rn; C.append(c); Rr.append(R)
    return torch.stack(C, 1), torch.stack(Rr, 1)


class Zespol:
    """Średni ruch kilku modeli; niezgoda między nimi = niepewność."""

    def __init__(s, M):
        s.M = M

    @torch.no_grad()
    def tory(s, *a):
        return [rozwin(m, *a) for m in s.M]


def punkty(c, R, P, kt):
    q = torch.gather(P, 1, kt[..., None].expand(-1, -1, 3)); return c[:, :, None] + torch.einsum("bki,btji->btkj", q, R)


def ucz(D, seed, kroki=3000, start=None, dalej=None, lr=2e-3, B=256, dev="cpu", pomieszaj=False, klasa=None, **model):
    """D: dict tensorów c [n, T+1, 3], R, G [n, T+1, M, 3], P, N, kt, jaw. Najpierw pojedyncze kroki z szumem, potem rozwijanie po 8 kroków. pomieszaj: kontrola z ruchem chwytaka z innej interakcji."""
    torch.manual_seed(seed); g = torch.Generator().manual_seed(seed); m = (klasa or Model)(**model).to(dev)
    if start is not None:
        m.load_state_dict(start.state_dict())
    n, T = D["c"].shape[0], D["c"].shape[1] - 1; X = punkty(D["c"], D["R"], D["P"], D["kt"]); ruch = (X[:, 1:] - X[:, :-1]).norm(dim=-1).amax(-1)
    with torch.no_grad():
        bl = torch.stack([styki(D["c"][:, t], D["R"][:, t], D["P"], D["N"], D["G"][:, t])[2].abs().amin(1) for t in range(T)], 1)
    w = torch.where((ruch > 3e-4) | (bl < 0.01), 1.0, 0.08).flatten().double()  # najczęściej chwile, w których coś się rusza
    D = {k: v.to(dev) for k, v in D.items()}; wag = torch.multinomial
    if pomieszaj:
        D["G"] = D["G"][torch.randperm(n, generator=g)]
    op = torch.optim.AdamW(m.parameters(), lr=lr, weight_decay=1e-4); sch = torch.optim.lr_scheduler.OneCycleLR(op, lr, total_steps=kroki, pct_start=0.1); hist = []
    for k in range(kroki):
        K = 1 if k < 0.5 * kroki else 5 if k < 0.75 * kroki else 15; j = wag(w, B if K == 1 else B // 2, replacement=True, generator=g); i, t = j // T, (j % T).clamp(max=T - K); i, t = i.to(dev), t.to(dev); b = len(i)
        kat = 6.2832 * torch.rand(b, generator=g).to(dev); z = torch.zeros(b, 3, device=dev); z[:, 2] = kat; Rz = obrot(z); sr = D["c"][i, t] * torch.tensor([1.0, 1, 0], device=dev)
        pc = lambda x: torch.einsum("bij,b...j->b...i", Rz, x - sr.view(b, *[1] * (x.dim() - 2), 3)); tt = t[:, None] + torch.arange(K + 1, device=dev)
        C, Ro, Gg = pc(D["c"][i[:, None], tt]), Rz[:, None] @ D["R"][i[:, None], tt], pc(D["G"][i[:, None], tt]); tp = (t - 1).clamp(min=0); cp, Rp = pc(D["c"][i, tp]), Rz @ D["R"][i, tp]
        sz = lambda s_: s_ * torch.randn(b, 3, generator=g).to(dev); c0, R0 = C[:, 0] + sz(3e-4), obrot(sz(0.005)) @ Ro[:, 0]; dc, dR = c0 - cp, R0 @ Rp.transpose(1, 2); P, N, kt = D["P"][i], D["N"][i], D["kt"][i]
        Cp, Rr = rozwin(m, c0, R0, P, N, kt, Gg, D["jaw"], dc, dR); E = (punkty(Cp, Rr, P, kt) - punkty(C, Ro, P, kt))[:, 1:].reshape(-1) / 0.005; L = nn.functional.smooth_l1_loss(E, torch.zeros_like(E))
        op.zero_grad(); L.backward(); nn.utils.clip_grad_norm_(m.parameters(), 1.0); op.step(); sch.step(); hist.append(float(L.detach()))
    return m.cpu().eval(), hist
