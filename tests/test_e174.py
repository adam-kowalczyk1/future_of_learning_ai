"""E17-4: wspólny start wag, historia bez przecieku celu, zanikanie i maska EST, kolejność czasu, filtr BAYES."""
import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import E17_4 as T  # noqa: E402


def dane(n=300, seed=0):
    rng = np.random.default_rng(seed)
    a = rng.uniform(-3, 3, n)
    X = rng.normal(size=(n, 8)); X[:, 2], X[:, 3] = np.cos(a), np.sin(a)
    return X, rng.normal(size=(n, 3)) * T.SK, np.repeat([0, 14], n // 2)


def test_wspolny_start_i_parametry():
    M = {t: T.Kon(3, 1e-3, t) for t in T.RAMIONA}
    for t in T.RAMIONA:
        assert torch.equal(M[t].Z.W[0][:, :8], M["MIX"].Z.W[0]) and torch.equal(M[t].Z.W[1], M["MIX"].Z.W[1])
    n = {t: sum(p.numel() for p in m.parametry) // 5 for t, m in M.items()}
    assert n["ENC"] == n["POM"] and n["MIX"] == 5126 and n["ORACLE"] == 5190


def test_historia_nie_zawiera_celu_ani_przyszlosci(monkeypatch):
    """Przechwytuje historię podawaną enkoderowi: każdy wpis jest wcześniejszy niż cel, a pierwszy jest bezpośrednio przed nim."""
    X, Y, C = dane()
    X[:, 0] = np.arange(len(X))  # numer przejścia jako cecha
    M, zap = T.Kon(1, 1e-3, "ENC"), []
    k0, p0 = M.kontekst, M.przod
    monkeypatch.setattr(M, "kontekst", lambda h, m: (zap.append([h.clone(), m.clone()]), k0(h, m))[1])
    monkeypatch.setattr(M, "przod", lambda x, z=None: (zap[-1].append(x.clone()), p0(x, z))[1])
    T.trenuj(M, X, Y, C, torch.ones(5, len(X), dtype=torch.long), 5, 0)
    for h, m, x in zap:
        wiek = x[..., :1] - h[..., 0]
        assert (wiek[m] >= 1).all() and (wiek[m] <= T.KMAX).all() and (wiek[..., 0][m[..., 0]] == 1).all()


def test_est_zanikanie_i_pusta_historia():
    M = T.Kon(1, 1e-3, "EST")
    h, lam, kap = torch.zeros(5, 1, 3, 3), torch.sigmoid(torch.tensor(2.0)), torch.nn.functional.softplus(torch.tensor(0.0))
    h[:, :, 0, 0], h[:, :, 1, 0], h[:, :, 2, 0] = 1.0, 2.0, 100.0
    m = torch.tensor([True, True, False]).expand(5, 1, 3)
    assert torch.allclose(M.kontekst(h, m)[..., 0], (1 + 2 * lam) / (1 + lam + kap))
    assert (M.kontekst(h, torch.zeros_like(m)) == 0).all() and (T.kontekst_z_historii(M, np.zeros((2, 0, 8)), np.zeros((2, 0, 3)), None) == 0).all()


def test_kontekst_oceny_jak_w_treningu():
    """Ta sama historia podana w ocenie (kolejność czasu) i w treningu (od najnowszego) daje ten sam kontekst; najstarsze ponad 20 nie wchodzą."""
    X, Y, _ = dane(60)
    M = T.Kon(2, 1e-3, "ENC")
    z = T.kontekst_z_historii(M, X[None, 10:40], Y[None, 10:40], None)
    h = T.T32(T.wpisy("ENC", X, Y, None))[torch.arange(39, 19, -1)]
    assert torch.allclose(z[:, 0], M.kontekst(T.z_wiekiem("ENC", h[None, None].expand(5, 1, -1, -1)), torch.ones(5, 1, 20, dtype=torch.bool))[:, 0], atol=1e-6)


def test_reszty_w_ukladzie_stolu():
    """Stałe przesunięcie w dół stołu (+x) daje tę samą resztę niezależnie od kierunku pchnięcia."""
    X, _, _ = dane(50)
    zero = lambda F: (np.zeros((len(F), 3)),)
    c, s = X[:, 2], X[:, 3]
    Y = np.stack([0.01 * c, -0.01 * s, 0 * c], -1)  # +1 cm w osi x stołu zapisane w układzie pchnięcia
    assert np.allclose(T.reszty_stol(zero, X, Y), [0.2, 0, 0])


def test_bayes():
    L = np.zeros((1, 6, 2)); L[0, :, 1] = 2.0
    assert abs(T.bayes(L[:, :0], (0, 14))[0]) < 1e-9 and T.bayes(L, (0, 14))[0] > 0.9
    L2 = np.concatenate([L[..., ::-1], L], 1)  # zmiana świata: po 6 pchnięciach filtr przechodzi na drugą stronę
    assert T.bayes(L2[:, :6], (0, 14))[0] < -0.9 and T.bayes(L2, (0, 14))[0] > 0.9


def test_odkryty_wygladzanie_i_filtr():
    import E17_4_odkryty as O
    n = 80
    c = np.where(np.arange(n) < 40, O.SI[1], O.SI[7])
    L = -2.0 * (O.SI[None] - c[:, None] + np.random.default_rng(0).normal(0, 0.5, (n, 1))) ** 2
    g = O.wygladz(L)
    assert np.allclose(g.sum(1), 1) and (g @ O.SI)[:30].mean() < -0.4 and (g @ O.SI)[50:].mean() > 0.4
    assert np.allclose(O.filtr(L[None, :0])[0], 1 / 9) and O.filtr(L[None])[0] @ O.SI > 0.4
