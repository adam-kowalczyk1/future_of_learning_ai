"""E18-0 pełny: kontrola pojemności, wspólny start, pomieszanie tylko dźwięku, historia bez celu, zamrożone wagi w ocenie."""
import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import E18_0_pelny as P  # noqa: E402

ZA, ZS = ("dzwiek", 144), ("serwo", 30)


def test_pojemnosc():
    for zm, duzy in (((), (ZA,)), ((ZS,), (ZS, ZA))):
        cel = P.n_par(P.Zmysly(0, duzy))
        assert abs(P.n_par(P.Zmysly(0, zm, P.szerokosc(zm, cel))) / cel - 1) < 0.02


def test_wspolny_start():
    a, e, f = P.Zmysly(3), P.Zmysly(3, (ZS,)), P.Zmysly(3, (ZS, ZA))
    for m in (e, f):
        assert torch.equal(a.W2, m.W2) and torch.equal(a.Wo, m.Wo) and torch.equal(a.Z.W[0], m.Z.W[0]) and torch.equal(a.Z.W[1], m.Z.W[1])
        assert torch.allclose(a.W1 * 11 ** 0.5, m.W1[:, :11] * m.W1.shape[1] ** 0.5)
    assert torch.equal(e.Wa[0], f.Wa[0])


def test_historia_tylko_wczesniejsze_pchniecia_tego_przedmiotu(monkeypatch):
    n = 10 * P.HIST
    d = dict(X=np.zeros((n, 8)), Y=np.zeros((n, 3)), H=np.zeros((n, 11)), ob_n=np.zeros((n, 2)))
    d["X"][:, 0] = d["H"][:, 0] = np.arange(n)
    M, zap = P.Zmysly(1), []
    k0, z0 = M.kontekst, M.Z.forward
    monkeypatch.setattr(M, "kontekst", lambda H, Q, m: (zap.append([H.clone(), m.clone()]), k0(H * 0, Q, m))[1])
    monkeypatch.setattr(M.Z, "forward", lambda x: (zap[-1].append(x.clone()), z0(x * 0 + 0.1))[1])
    P.ucz(M, d, [], 0, n_ob=10, kroki=4)
    for H, m, x in zap:
        cel, h = x[..., :1].long(), H[..., 0].long()
        ok = m.bool()
        assert (h[ok] < cel.expand_as(h)[ok]).all() and (h // P.HIST == cel // P.HIST)[ok].all()


def test_ocena_nie_zmienia_wag_i_k0_nie_widzi_historii():
    rng = np.random.default_rng(0)
    n = (P.N_UCZ + 2 * P.N_TEST) * P.HIST
    d = dict(X=rng.normal(size=(n, 8)), Y=rng.normal(size=(n, 3)) * P.SK, ob_n=rng.normal(size=(n, 2)))
    d["H"] = np.concatenate([d["X"], d["Y"] / P.SK], 1)
    M, pod = P.Zmysly(1, (ZS,)), P.podzbiory(1)
    w = [p.clone() for p in M.parameters()]
    Q = [rng.normal(size=(P.N_TEST, P.HIST, 30)) for _ in range(2)]
    a, b = P.ocen(M, d, [Q[0]], pod), P.ocen(M, d, [Q[1]], pod)
    assert a.shape == (len(P.KS), P.N_TEST) and np.array_equal(a[0], b[0]) and not np.allclose(a[3], b[3])
    assert all(torch.equal(p, q) for p, q in zip(w, M.parameters()))
