import numpy as np

from src.analysis import osie as O


def dane(rng, n, K, sila, blok=40, rho=0.0):
    X = rng.standard_normal((n, 8))
    F = np.column_stack([np.ones(n), X])
    B = rng.standard_normal((K, 9, 3)) / 3
    c = np.repeat(rng.standard_normal((n // blok + 1, K)), blok, 0)[:n]
    return F, rng.standard_normal((n, 3)) + np.sqrt(sila) * np.einsum("nk,nf,kfo->no", c, F, B), B, c


def test_odzyskuje_osie_i_granice():
    F, R, B, c = dane(np.random.default_rng(0), 1200, 2, 1.0)
    W, h, seg = O.ucz(F, R, 2)
    S = np.linalg.lstsq(W.reshape(2, -1).T, B.reshape(2, -1).T, rcond=None)[0]
    assert np.linalg.norm(W.reshape(2, -1).T @ S - B.reshape(2, -1).T) < 0.35 * np.linalg.norm(B)
    assert 24 <= len(seg) <= 36
    C = O.filtr(O.wplyw(F, W), R, h)
    e = lambda C: ((R - np.einsum("nk,nf,kfo->no", C, F, W)) ** 2).mean()
    assert e(C[:-1]) < 0.75 * e(0 * C[:-1])


def test_filtr_nie_patrzy_w_przyszlosc():
    F, R, B, _ = dane(np.random.default_rng(1), 100, 2, 1.0)
    R2 = R.copy(); R2[60:] = 9
    assert np.allclose(O.filtr(O.wplyw(F, B), R, 0.02)[:61], O.filtr(O.wplyw(F, B), R2, 0.02)[:61])


def test_zaklad_trzyma_alfa_i_wykrywa():
    rng = np.random.default_rng(2)

    def maks(sr, n=1000):
        z = O.Zaklad()
        return max(z.krok(np.clip(sr + 0.4 * rng.standard_t(3) * 0.6, -1, 1)) for _ in range(n))
    zle = np.mean([maks(0.0) >= np.log(20) for _ in range(200)])
    dobre = np.mean([maks(0.1) >= np.log(20) for _ in range(50)])
    assert zle <= 0.06 and dobre >= 0.9, (zle, dobre)


def test_wzory_z_dokumentu_teoretycznego():
    """to_human/E21_TEORIA.md: (a) zysk ewidencji małej nowej osi = ½ε²(wᵀs)² − ½ε²wᵀHw; (b) obrót osi nie zmienia ewidencji; (c) wzór na ewidencję zgodny z bezpośrednią gęstością."""
    rng = np.random.default_rng(3)
    F, R = rng.standard_normal((30, 4)), rng.standard_normal((30, 3))
    w = rng.standard_normal((4, 3))
    s, H = np.einsum("nf,no,fo->", F, R, w), ((F @ w) ** 2).sum()
    ev = lambda W: (lambda q: O._ewidencja(q[0][-1], q[1][-1])[0])(O._stat(O.wplyw(F, W), R))
    e = 1e-2
    assert np.isclose(ev(e * w[None]), 0.5 * e * e * (s * s - H), rtol=0.05)
    W, Q = rng.standard_normal((3, 4, 3)), np.linalg.qr(rng.standard_normal((3, 3)))[0]
    assert np.isclose(ev(W), ev(np.einsum("kl,lfo->kfo", Q, W)))
    A = np.einsum("nf,kfo->kno", F, W).reshape(3, -1)
    S, r = np.eye(90) + A.T @ A, R.ravel()
    assert np.isclose(ev(W), -0.5 * np.linalg.slogdet(S)[1] - 0.5 * r @ np.linalg.solve(S, r) + 0.5 * r @ r)
