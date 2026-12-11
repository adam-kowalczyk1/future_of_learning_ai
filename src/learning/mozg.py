"""„Mózg” Pracowni (etap 3): mały transformer czytający zapis gry jako ciąg znaków i przewidujący następny znak — także odpowiedź lampy.

Zapis jednego prawa: START; potem zdarzenia: PRZYKŁAD 3 klocki | PYTANIE 3 klocki lampa | PRÓBA 6 klocków lampa. Lampa: TAK / NIE.
Gra: mózg losuje z siebie K prób i K pytań, dla każdego sam przewiduje szansę na TAK i wybiera jak uczeń bayesowski: próbę, jeśli jej szansa ≥ tau, inaczej ruch o największej
niepewności lampy. Wagi w grze są zamrożone.  Wejście „obiekty”: klocek = trzy osobne kanały (kolor, kształt, rozmiar), przez które idą TE SAME warstwy (wspólny moduł reguły),
potem kanały się sumują; zwykłe: 24 nierozróżnialne wewnątrz znaki. Liczba warstw i parametrów w obu prawie ta sama."""
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from src.sim.pracownia import K as N_LIT
from src.sim.pracownia import N, TYPY

PAD, START, PRZ, PYT, PRO, TAK, NIE, KL = 0, 1, 2, 3, 4, 5, 6, 7  # znak klocka typu t = KL + t
V = KL + N
ILE = {PRZ: 3, PYT: 3, PRO: 6}


def polozenia(x):
    """(numer zdarzenia, miejsce w zdarzeniu) dla znaków [B, T]; liczone z samych znaków."""
    m = (x == PRZ) | (x == PYT) | (x == PRO)
    i = torch.arange(x.shape[1], device=x.device).expand_as(x)
    ost = torch.cummax(torch.where(m, i, torch.zeros_like(i)), 1).values
    zd = m.cumsum(1)
    return zd.clamp(max=63), torch.where(zd > 0, (i - ost).clamp(max=9), torch.zeros_like(i))  # przed pierwszym zdarzeniem (START, dopełnienie z lewej): 0


class Warstwa(nn.Module):
    def __init__(s, d, glow):
        super().__init__()
        s.g, s.n1, s.n2 = glow, nn.LayerNorm(d), nn.LayerNorm(d)
        s.qkv, s.wy, s.mlp = nn.Linear(d, 3 * d), nn.Linear(d, d), nn.Sequential(nn.Linear(d, 4 * d), nn.GELU(), nn.Linear(4 * d, d))

    def forward(s, x, maska, pam=None):
        B, T, d = x.shape
        q, k, v = (t.view(B, T, s.g, d // s.g).transpose(1, 2) for t in s.qkv(s.n1(x)).chunk(3, -1))
        if pam is not None:
            k, v = torch.cat([pam[0], k], 2), torch.cat([pam[1], v], 2)
        a = F.scaled_dot_product_attention(q, k, v, attn_mask=maska, is_causal=maska is None).transpose(1, 2).reshape(B, T, d)
        x = x + s.wy(a)
        return x + s.mlp(s.n2(x)), (k, v)


class Mozg(nn.Module):
    def __init__(s, d=256, warstw=6, glow=8, obiekty=False, cel=False):
        super().__init__()
        s.obiekty, s.cel = obiekty, cel
        s.znak = nn.Embedding(V if not obiekty else KL, d)
        s.zd, s.mi = nn.Embedding(64, d), nn.Embedding(10, d)
        w = warstw // 2 if obiekty else 0
        s.wspolne, s.razem = (nn.ModuleList([Warstwa(d, glow) for _ in range(n)]) for n in (w, warstw - w))
        s.n, s.gl = nn.LayerNorm(d), nn.Linear(d, V)
        if obiekty:
            s.wart, s.kanal, s.gl_cech = nn.ModuleList([nn.Embedding(n, d) for n in (4, 3, 2)]), nn.Parameter(torch.randn(3, d) * 0.02), nn.Linear(d, 9)
        if cel:
            s.gl_prawo = nn.Linear(d, N_LIT + 3)  # które literały ma prawo + zakres
        s.register_buffer("typy", torch.tensor(TYPY), persistent=False)
        for p in s.parameters():
            if p.dim() > 1:
                nn.init.normal_(p, std=0.02)

    def _wejscie(s, x, zd, mi):
        poz = s.zd(zd) + s.mi(mi)
        if not s.obiekty:
            return s.znak(x) + poz
        kl = x >= KL
        sp = s.znak(x.clamp(max=KL - 1)) * ~kl[..., None]
        t = s.typy[(x - KL).clamp(min=0)]
        return torch.cat([sp + s.wart[c](t[..., c]) * kl[..., None] + s.kanal[c] + poz for c in range(3)], 0)  # [3B, T, d]

    def forward(s, x, zd, mi, maska, pam=None):
        """maska [B, 1, T, wszystkie] (True = wolno patrzeć); None = zwykła przyczynowa (dopełnienie z prawej nikomu nie przeszkadza). Zwraca (logity, ukryte, nowa pamięć)."""
        h, nowa, j = s._wejscie(x, zd, mi), [], 0
        m3 = maska.repeat(3, 1, 1, 1) if s.obiekty and maska is not None else None
        for w in s.wspolne:
            if pam is None:  # kanały po kolei: przy paczce > ok. 256 karta Maca (MPS, torch 2.11) liczy złe gradienty uwagi — sprawdzone wobec procesora
                cz = [w(q, maska) for q in h.chunk(3)]
                h, p = torch.cat([q[0] for q in cz]), tuple(torch.cat([q[1][k] for q in cz]) for k in (0, 1))
            else:
                h, p = w(h, m3, pam[j])
            nowa.append(p); j += 1
        if s.obiekty:
            h = h.view(3, x.shape[0], *h.shape[1:]).sum(0)
        for w in s.razem:
            h, p = w(h, maska, None if pam is None else pam[j])
            nowa.append(p); j += 1
        h = s.n(h)
        l = s.gl(h)
        if s.obiekty:
            c = s.gl_cech(h)
            dod = c[..., s.typy[:, 0]] + c[..., 4 + s.typy[:, 1]] + c[..., 7 + s.typy[:, 2]]
            l = torch.cat([l[..., :KL], l[..., KL:] + dod], -1)
        return l, h, nowa


def maska_przyczynowa(x):
    T = x.shape[1]
    return (torch.ones(T, T, dtype=torch.bool, device=x.device).tril()[None] & (x != PAD)[:, None, :] | torch.eye(T, dtype=torch.bool, device=x.device)[None])[:, None]


def strata(m, x, wazne, prawo=None):
    """x [B, T] znaki, wazne [B, T] bool — które znaki przewidujemy; prawo: (literały [B, N_LIT], zakres [B]) albo None."""
    zd, mi = polozenia(x)
    l, h, _ = m(x, zd, mi, None)
    cel = x[:, 1:]
    ce = F.cross_entropy(l[:, :-1].reshape(-1, V), cel.reshape(-1), reduction="none").view_as(cel)
    lampa = (cel == TAK) | (cel == NIE)
    w = wazne[:, 1:].float() * torch.where(lampa, 3.0, 1.0)
    st = (ce * w).sum() / w.sum()
    inf = dict(lampa=(ce * lampa).sum().detach() / lampa.sum(), ruch=(ce * (wazne[:, 1:] & ~lampa)).sum().detach() / (wazne[:, 1:] & ~lampa).sum().clamp(min=1))
    if m.cel:
        po = (x != PAD) & (torch.arange(x.shape[1], device=x.device) >= 4)  # po pierwszym przykładzie, w każdym miejscu
        g = m.gl_prawo(h)
        b = F.binary_cross_entropy_with_logits(g[..., :N_LIT], prawo[0][:, None].expand(-1, x.shape[1], -1), reduction="none").sum(-1)
        z = F.cross_entropy(g[..., N_LIT:].reshape(-1, 3), prawo[1][:, None].expand(-1, x.shape[1]).reshape(-1), reduction="none").view_as(b)
        c = ((b + z) * po).sum() / po.sum()
        st, inf["prawo"] = st + 0.1 * c, c.detach()
    return st, inf


class Gracz:
    """Wiele gier naraz. historia: lista ciągów znaków (jedna na grę)."""

    def __init__(s, m, K=16, tau=0.34, seed=0, kawalek=32):
        s.m, s.K, s.tau, s.kaw, s.dev = m.eval(), K, tau, kawalek if not m.obiekty else min(kawalek, 10), next(m.parameters()).device
        s.gen = torch.Generator(device=s.dev).manual_seed(seed)

    @torch.no_grad()
    def _prefiks(s, hist):
        T = -(-max(map(len, hist)) // 32) * 32
        x = torch.full((len(hist), T), PAD, dtype=torch.long)
        for i, h in enumerate(hist):
            x[i, T - len(h):] = torch.tensor(h)  # dopełnienie z lewej
        x = x.to(s.dev)
        zd, mi = polozenia(x)
        l, h, pam = s.m(x, zd, mi, maska_przyczynowa(x))
        return x, zd[:, -1], h[:, -1], pam

    @torch.no_grad()
    def prawo(s, hist):
        """Mózg z celem „nazwij prawo”: logity (literały [gry, N_LIT], zakres [gry, 3]) po ostatnim znaku każdej gry."""
        out = []
        for a in range(0, len(hist), s.kaw):
            cz = hist[a:a + s.kaw]
            h = s._prefiks(cz + [[START]] * (s.kaw - len(cz)))[2]
            out.append(s.m.gl_prawo(h)[:len(cz)].float().cpu().numpy())
        g = np.concatenate(out)
        return g[:, :N_LIT], g[:, N_LIT:]

    @torch.no_grad()
    def _probki(s, x, zd, pam, marker):
        """K wylosowanych ruchów danego rodzaju na grę: (klocki [B, K, ile], szansa na TAK [B, K])."""
        B, K, ile = x.shape[0], s.K, ILE[marker]
        rep = lambda t: t.repeat_interleave(K, 0)
        kan = lambda t: rep(t) if t.shape[0] == B else rep(t.view(3, B, *t.shape[1:]).flatten(0, 1))  # [3B, …] powtórzone po B też daje kolejność kanał × gra × K
        pam = [(kan(k), kan(v)) for k, v in pam]
        ok = rep(x != PAD)
        z = rep((zd + 1).clamp(max=63))[:, None]
        zn, wyb, log0 = torch.full((B * K, 1), marker, device=s.dev), [], torch.zeros(B * K, N, device=s.dev)
        for j in range(ile + 1):
            ok = torch.cat([ok, torch.ones_like(ok[:, :1])], 1)
            l, _, pam = s.m(zn, z, torch.full_like(z, j), ok[:, None, None, :], pam)
            if j == ile:
                pt = torch.softmax(l[:, -1, [TAK, NIE]], -1)[:, 0]
                return torch.stack(wyb, 1).view(B, K, ile).cpu().numpy(), pt.view(B, K).cpu().numpy()
            p = torch.softmax((l[:, -1, KL:] + log0).float(), -1)
            k = torch.multinomial(p, 1, generator=s.gen)
            log0.scatter_(1, k, -1e9)
            wyb.append(k[:, 0])
            zn = k + KL

    def ruchy(s, hist):
        """Dla każdej gry: ("gotowe", [2, 3]) albo ("pytanie", [3])."""
        out = []
        for a in range(0, len(hist), s.kaw):
            cz = hist[a:a + s.kaw]
            x, zd, _, pam = s._prefiks(cz + [[START]] * (s.kaw - len(cz)))
            kp, pp = s._probki(x, zd, pam, PRO)
            kq, pq = s._probki(x, zd, pam, PYT)
            ent = lambda p: -(p * np.log2(p + 1e-9) + (1 - p) * np.log2(1 - p + 1e-9))
            for i in range(len(cz)):
                j, q, e = int(pp[i].argmax()), int(ent(pq[i]).argmax()), int(ent(pp[i]).argmax())
                if pp[i, j] >= s.tau or ent(pp[i, e]) >= ent(pq[i, q]):
                    out.append(("gotowe", kp[i, j if pp[i, j] >= s.tau else e].reshape(2, 3)))
                else:
                    out.append(("pytanie", kq[i, q]))
            del pam
            if s.dev.type == "mps":
                torch.mps.empty_cache()
        return out


def znaki(rodzaj, klocki, lampa=None):
    """Zdarzenie → lista znaków."""
    return [dict(przyklad=PRZ, pytanie=PYT, gotowe=PRO)[rodzaj]] + [KL + int(t) for t in np.ravel(klocki)] + ([] if lampa is None else [TAK if lampa else NIE])
