"""E34, etap 2: jedyna kamera D415 na nadgarstku. Nauczyciel wie o rysiku i dłoni tylko tyle, ile kamera już pokazała (ostatnie widziane miejsce), więc sam musi się rozejrzeć.
Obserwacja = [to, co wie ruszający (N_RUCH)] + [pełny stan, tylko dla oceniającego w czasie nauki].
ponytail: w nauce nauczyciela zasłanianie rysika przez szczęki pominięte (uczeń i tak widzi prawdziwy obraz)."""
import mujoco
import numpy as np

import swiat
from scena import DL, KAM_NADG, KROK, model
from swiat import N_OBS, Swiat

swiat.LIMIT = 200  # 20 s: dochodzi szukanie
N_RUCH, N_KRY = N_OBS + 3, 2 * N_OBS + 3
TG = np.tan(np.radians([69 / 2, 42.5 / 2])) * .93  # pole widzenia koloru D415 z małym zapasem na brzegu


class SwiatD(Swiat):
    def __init__(s, n, ziarno=0, *a, **k):
        k.setdefault("modele", [model(1000 * ziarno + i, d415=True) for i in range(n)])
        s.tw = np.full(n, -1.0); s.wp, s.wo, s.wd, s.wv = (np.zeros((n, 3)) for _ in range(4)); s.kam = None; super().__init__(n, ziarno, *a, **k)

    def _kamera(s):
        """Położenie kamery względem środka chwytu (stałe, bo obie rzeczy siedzą na tym samym członie)."""
        m, w = s.m0, s.w; mujoco.mj_kinematics(m, w); mujoco.mj_camlight(m, w); k = m.camera("wrist_cam").id; q = np.r_[1, KAM_NADG / 2]; D = np.zeros(9); mujoco.mju_quat2Mat(D, q / np.linalg.norm(q))
        g, R = w.site("chwyt").xpos, w.site("chwyt").xmat.reshape(3, 3); s.kam = R.T @ (w.cam_xpos[k] - g), R.T @ w.cam_xmat[k].reshape(3, 3) @ D.reshape(3, 3)

    def reset(s, idx): s.tw[idx] = -1; super().reset(idx)

    def _cechy(s):
        super()._cechy()
        if s.kam is None: s._kamera()
        c = s.g + s.R @ s.kam[0]; R = s.R @ s.kam[1]; P = s.p[:, None] + np.linspace(-.5, .5, 9)[None, :, None] * DL * s.o[:, None] - c[:, None]; P = np.einsum("nij,nki->nkj", R, P); z = -P[..., 2:]
        s.wid = ((z[..., 0] > .03) & (np.abs(P[..., :2]) < z * TG).all(-1)).mean(1) >= .2; s.nowo = s.wid & (s.tw < 0); w = s.wid; s.tw[w] = s.t[w]
        for a, b in ((s.wp, s.p), (s.wo, s.o), (s.wd, s.dp), (s.wv, s.p - s.pp)): a[w] = b[w]

    def obs(s):
        pelna = super().obs(); zna = (s.tw >= 0)[:, None]; o = pelna.copy(); T = lambda v: np.einsum("nij,ni->nj", s.R, v)
        a, b = -s.tz + .045, np.full(s.n, DL / 2 - .016); l = ((s.g - s.wp) * s.wo).sum(1); l = np.where(s.eq > 0, np.clip(l, a, b), np.clip(l, -b, b)); w = T(s.wp + l[:, None] * s.wo - s.g)
        o[:, 12:27] = np.concatenate([w * 10, np.clip(w * 50, -2, 2), T(s.wo), T(s.wd - s.g) * 5, T(s.wv) / KROK * 5], 1) * zna  # to samo co w pełnej, ale z ostatniego widzianego miejsca
        return np.concatenate([o, s.wid[:, None], zna, np.minimum(np.where(s.tw >= 0, s.t - s.tw, s.t), 200)[:, None] / 50, pelna], 1).astype(np.float32)

    def krok(s, akc):
        byl = s.tw < 0; r, kon, o, i = super().krok(akc)  # o: obserwacja sprzed ewentualnego nowego początku
        return r + .1 * o[:, N_OBS] + (byl & (o[:, N_OBS + 1] > 0)), kon, o, i


if __name__ == "__main__":
    s = SwiatD(256, 5, watki=1, poziom=1.0, bank=600); s.lmin = 1.0; s.reset(np.arange(256)); o = s.obs(); assert o.shape[1] == N_KRY
    w = s.wid; print("widać na starcie", w.mean()); assert np.allclose(o[w, :N_OBS], o[w, N_RUCH:], atol=1e-4), "gdy widać, wiedza ma być pełna"; assert (o[~w, 12:27] == 0).all(), "gdy nie widać, żadnych danych o rysiku i dłoni"
    b = np.zeros(256, bool) | w
    for t in range(60): _, _, o, i = s.krok(s.r.uniform(-1, 1, (256, 6))); b |= o[:, N_OBS + 1] > 0; w = o[:, N_OBS] > 0; assert np.allclose(o[w, :12], o[w, N_RUCH:N_RUCH + 12]) and np.allclose(o[w, 12:27], o[w, N_RUCH + 12:N_RUCH + 27], atol=2e-3)
    print("zobaczony choć raz przy ruchach losowych przez 6 s", b.mean())
