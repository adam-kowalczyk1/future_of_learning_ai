"""E23: od obrazu RGB do (x, y, kąt, półdługość) klocka. Żadna z tych funkcji nie dostaje stanu z symulatora; etykiety uprzywilejowane tylko w jawnie nadzorowanym wariancie `V2N`.
  Geometria   kontur maski → najlepiej dopasowany rzut prostopadłościanu (kalibracja i wysokość klocka od programisty)
  maska_klas  klasyczna maska: co różni się barwą od zapamiętanego tła (mediana własnych zdjęć)
  Siec        mały uczony enkoder: maska i poza
V1 = maska_klas + Geometria;  V2 = Siec (maska i poza uczone);  V3 = maska z Sieci + Geometria."""
import cv2
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

MALY = (120, 160)
ROGI = np.array([[i, j, k] for i in (-1, 1) for j in (-1, 1) for k in (0, 1)], float)


def barwa(x):
    """Logarytm stosunku barw: prawie niezależny od jasności i cienia."""
    x = cv2.GaussianBlur(x, (0, 0), 1.0).astype(np.float32) + 8
    return np.log(x[..., [0, 2]] / x[..., 1:2]), x.mean(-1)


def tlo(zdjecia):
    """Robot sam poznaje pusty stół: mediana własnych zdjęć, na których klocek leżał w różnych miejscach."""
    return np.median(np.asarray(zdjecia)[:: max(1, len(zdjecia) // 60)], 0).astype(np.uint8)


def najwieksza(m, min_pkt=60):
    n, L, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
    if n < 2:
        return None
    i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    return L == i if st[i, cv2.CC_STAT_AREA] >= min_pkt else None


def maska_klas(x, t, ramie=None, prog=0.16, szum=25, waga_j=0.0):
    """prog, szum, waga_j (udział jasności): w V1 ustawione ręcznie, w V1s dobrane przez dostroj()."""
    (a, ja), (b, _) = barwa(x), barwa(t)
    d = a - b
    d = d - np.median(d, (0, 1))
    if waga_j:
        j = np.log((ja + 1e-3) / b_j(t)); d = np.concatenate([d, waga_j * (j - np.median(j))[..., None]], -1)
    m = np.linalg.norm(d, axis=-1) > prog * (1 + szum / ja)  # globalna zmiana barwy światła odjęta; ciemne piksele mają większy szum
    if ramie is not None:
        m &= ~cv2.dilate(ramie.astype(np.uint8), np.ones((3, 3))).astype(bool)
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    return najwieksza(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)))


def b_j(t):
    return barwa(t)[1]


def dostroj(Z, M, t, ramie, seed=0, ile=48):
    """V1s: ta sama klasyczna maska, parametry z siatki ocenione na tych samych wyobrażonych zmianach wyglądu, na których uczy się sieć. Z: pełne zdjęcia, M: maski [120, 160] od V1."""
    g, i = torch.Generator().manual_seed(seed), np.random.default_rng(seed).choice(len(Z), min(ile, len(Z)), replace=False)
    P_, N_, (h, w) = [], [], Z[0].shape[:2]
    for k in i:
        x = torch.from_numpy(Z[k]).permute(2, 0, 1)[None].float() / 255; m = cv2.resize(M[k].astype(np.uint8), (w, h), interpolation=cv2.INTER_NEAREST).astype(bool)
        P_.append((zaburz(x, torch.from_numpy(m)[None], g)[0].permute(1, 2, 0).numpy() * 255).astype(np.uint8)); N_.append(m)
    naj = -1, None
    for prog in (0.04, 0.06, 0.08, 0.11, 0.16, 0.22, 0.30):
        for szum in (0, 25, 60):
            for wj in (0.0, 0.3, 0.6, 1.0):
                o = [maska_klas(x, t, ramie, prog, szum, wj) for x in P_]
                q = float(np.mean([0 if a is None else (a & b).sum() / max((a | b).sum(), 1) for a, b in zip(o, N_)]))
                if q > naj[0]:
                    naj = q, dict(prog=prog, szum=szum, waga_j=wj)
    return naj


class Geometria:
    """Krawędzie klocka na obrazie → poza i wymiary. Od programisty: kalibracja kamery, wysokość klocka, założenie kształtu prostopadłościanu, typowe wymiary (jako słaba podpowiedź)."""

    def __init__(s, kam, half, ramie=None):
        s.kam, s.half, s.ramie = kam, np.array(half, float), None if ramie is None else cv2.dilate(ramie.astype(np.uint8), np.ones((7, 7))).astype(bool)

    def _obrys(s, p):
        c, n = np.cos(p[2]), np.sin(p[2])
        a, b = ROGI[:, 0] * p[3], ROGI[:, 1] * p[4]
        q = s.kam.rzut_kal(np.column_stack([p[0] + a * c - b * n, p[1] + a * n + b * c, ROGI[:, 2] * 2 * s.half[2]]))
        return cv2.convexHull(q.astype(np.float32))[:, 0].astype(float)

    @staticmethod
    def _odl(P, W):
        A, B = W, np.roll(W, -1, 0)
        d = B - A
        t = np.clip(((P[:, None] - A) * d).sum(-1) / ((d * d).sum(-1) + 1e-9), 0, 1)
        return np.linalg.norm(P[:, None] - A - t[..., None] * d, axis=-1).min(1)

    def __call__(s, m, h=None):
        if m is None:
            return None
        k = max(cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=len)[:, 0].astype(float)
        H, W = m.shape
        ok = (k[:, 0] > 1) & (k[:, 0] < W - 2) & (k[:, 1] > 1) & (k[:, 1] < H - 2)
        if s.ramie is not None:
            ok &= ~s.ramie[k[:, 1].astype(int), k[:, 0].astype(int)]  # krawędź z ramieniem to zasłonięcie, a nie brzeg klocka
        ile = ok.mean()
        if ok.sum() < 12:
            return None
        Pk = k[ok][:: max(1, ok.sum() // 80)]
        q = cv2.perspectiveTransform(k[None].astype(np.float32), s.kam.H_kal)[0]
        (cx, cy), (a, b), kt = cv2.minAreaRect(q)
        kt = np.radians(kt) + (np.pi / 2 if b > a else 0)
        st, naj = np.array([1e-3, 1e-3, 0.02, 1e-3, 1e-3]), None
        wag = np.array([0, 0, 0, 1.0, 1.0]) / 0.006  # słaba podpowiedź wymiarów: ±6 mm = 1 piksel
        for dk in (0.0, np.pi / 2):
            p = np.array([cx, cy, kt + dk, *s.half[:2]])
            r = lambda p: np.r_[s._odl(Pk, s._obrys(p)) / np.sqrt(len(Pk)) * 3, (p - np.r_[0, 0, 0, s.half[:2]]) * wag]
            e, mu = r(p), 1e-2
            for _ in range(12):
                J = np.stack([(r(p + st[i] * np.eye(5)[i]) - e) for i in range(5)], 1)  # w krokach st
                d = np.linalg.solve(J.T @ J + mu * np.eye(5), -J.T @ e) * st
                pn = p + d; en = r(pn)
                if en @ en < e @ e:
                    p, e, mu = pn, en, mu * 0.3
                    if np.abs(d / st).max() < 0.02:
                        break
                else:
                    mu *= 10
            if naj is None or e @ e < naj[1]:
                naj = p, e @ e
        p = naj[0]
        return dict(x=p[0], y=p[1], kat=p[2], half=np.clip(p[3:5], 0.005, 0.06), blad_px=float(s._odl(Pk, s._obrys(p)).mean()), pewnosc=float(ile))


class Siec(nn.Module):
    """Mały enkoder RGB: 4 poziomy splotów, mapa „gdzie jest przedmiot” i kierunek. Wejście: 120 × 160 × 3."""

    def __init__(s, c=(16, 32, 48, 64)):
        super().__init__()
        w = lambda a, b, k=1: nn.Sequential(nn.Conv2d(a, b, 3, k, 1), nn.GroupNorm(4, b), nn.SiLU())
        s.d = nn.ModuleList([w(5, c[0]), w(c[0], c[1], 2), w(c[1], c[2], 2), w(c[2], c[3], 2)])
        s.g = nn.ModuleList([w(c[3] + c[2], c[2]), w(c[2] + c[1], c[1]), w(c[1] + c[0], c[0])])
        s.maska = nn.Conv2d(c[0], 1, 1)
        s.poza = nn.Sequential(nn.Linear(c[0] + c[2] + 2, 64), nn.SiLU(), nn.Linear(64, 4))  # poprawka środka [piksele/10], cos 2θ, sin 2θ na obrazie stołu

    def forward(s, x):
        B, _, H, W = x.shape
        yy, xx = torch.meshgrid(torch.linspace(-1, 1, H, device=x.device), torch.linspace(-1, 1, W, device=x.device), indexing="ij")
        h, sk = torch.cat([x, xx.expand(B, 1, H, W), yy.expand(B, 1, H, W)], 1), []
        for d in s.d:
            h = d(h); sk.append(h)
        z4 = None
        for i, g in enumerate(s.g):
            h = g(torch.cat([F.interpolate(h, size=sk[2 - i].shape[-2:], mode="nearest"), sk[2 - i]], 1))
            z4 = h if i == 0 else z4
        m = s.maska(h)
        p = torch.sigmoid(m) ** 2
        n = p.sum((2, 3)) + 1e-3
        sr = torch.stack([(p[:, 0] * xx).sum((1, 2)) / n[:, 0], (p[:, 0] * yy).sum((1, 2)) / n[:, 0]], 1)
        q = F.interpolate(p, size=z4.shape[-2:], mode="area")
        opis = torch.cat([(h * p).sum((2, 3)) / n, (z4 * q).sum((2, 3)) / (q.sum((2, 3)) + 1e-3), sr], 1)
        o = s.poza(opis)
        return m[:, 0], sr + 0.1 * o[:, :2], F.normalize(o[:, 2:], dim=1), opis


def wejscie(X):
    """uint8 [n, H, W, 3] → [n, 3, 120, 160]"""
    return torch.from_numpy(np.stack([cv2.resize(x, MALY[::-1], interpolation=cv2.INTER_AREA) for x in X])).permute(0, 3, 1, 2).float() / 255


def zaburz(x, m, g):
    """Wyobrażone warunki: jasność, barwa światła, cienie, szum, inny kolor przedmiotu. x [B, 3, H, W], m [B, H, W]."""
    B, u = len(x), lambda *k: torch.rand(*k, device=x.device, generator=g)
    kol = u(B, 3, 1, 1) * (u(B, 1, 1, 1) < 0.5)
    ma = m[:, None].float()
    x = torch.where((kol.sum(1, keepdim=True) > 0) & (ma > 0.5), x.mean(1, keepdim=True) / (x * ma).sum((1, 2, 3), keepdim=True).clamp(min=1e-3) * ma.sum((1, 2, 3), keepdim=True) * 3 * 0.33 * kol * 1.2, x)
    for _ in range(2):  # cień: ciemniejsza półpłaszczyzna albo pas
        a, b, c = u(B, 1, 1) * 6.283, u(B, 1, 1) * 2 - 1, 0.2 + u(B, 1, 1)
        yy, xx = torch.meshgrid(torch.linspace(-1, 1, x.shape[2], device=x.device), torch.linspace(-1, 1, x.shape[3], device=x.device), indexing="ij")
        d = xx * torch.cos(a) + yy * torch.sin(a) - b
        x = x * (1 - (0.1 + 0.5 * u(B, 1, 1, 1)) * (((d > 0) & (d < c)) & (u(B, 1, 1) < 0.5))[:, None].float())
    x = x * (0.45 + 1.1 * u(B, 1, 1, 1)) * (0.85 + 0.3 * u(B, 3, 1, 1))
    return (x + (0.005 + 0.025 * u(B, 1, 1, 1)) * torch.randn(x.shape, device=x.device, generator=g)).clamp(0, 1)


def ucz(X, M, poza, seed=0, kroki=1500, dev="mps", postep=None):
    """X zdjęcia, M maski [n, 120, 160] (bool), poza [n, 4]: środek na obrazie (−1..1) i cos 2θ, sin 2θ. Skąd pochodzą etykiety, decyduje wywołujący: własny ruch (V2) albo symulator (V2N)."""
    torch.manual_seed(seed)
    n, x, m, p = Siec().to(dev), wejscie(X).to(dev), torch.from_numpy(np.asarray(M)).to(dev), torch.tensor(np.asarray(poza), dtype=torch.float32, device=dev)
    o, g = torch.optim.AdamW(n.parameters(), 2e-3, weight_decay=1e-4), torch.Generator(device=dev).manual_seed(seed)
    h = torch.optim.lr_scheduler.OneCycleLR(o, 4e-3, total_steps=kroki)
    for k in range(kroki):
        i = torch.randint(len(x), (16,), device=dev, generator=g)
        a = zaburz(x[i], m[i], g)
        lm, sr, kt, _ = n(a)
        y = m[i].float()
        pr = torch.sigmoid(lm)
        dice = 1 - (2 * (pr * y).sum((1, 2)) + 1) / (pr.sum((1, 2)) + y.sum((1, 2)) + 1)
        L = F.binary_cross_entropy_with_logits(lm, y, pos_weight=torch.tensor(4.0, device=dev)) + dice.mean() + 20 * F.smooth_l1_loss(sr, p[i, :2], beta=0.02) + (1 - (kt * p[i, 2:]).sum(1)).mean()
        o.zero_grad(); L.backward(); o.step(); h.step()
        if postep and k % 250 == 0:
            postep(k, float(L))
    return n.eval().to("cpu")
