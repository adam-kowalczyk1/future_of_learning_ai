"""E20: zero-shot nie patrzy na obserwacje, adaptacja wag nie psuje modelu bazowego, kontekst odtwarza ODKRYTY, obrys zależy od klocka."""
import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import E20 as P  # noqa: E402


def hist(n=6):
    k = P.klocek(P.SWIATY["znany 14°"])
    X, Y, _ = P.T.sesja(P.swiat(P.SWIATY["znany 14°"], 1), k, np.random.default_rng(0), n)
    return X, Y


def test_tryby():
    X, Y = hist()
    mix, odk = P.T.Kon(1, 1e-3, "MIX"), P.T.Kon(1, 1e-3, "ORACLE")
    z, a, b, s = P.Zamrozony(mix), P.Adaptacja(mix, X, Y, 3e-3), P.Kontekst(odk, "odkryty"), P.Kontekst(P.copy.deepcopy(odk), "stale", 0.5)
    w0 = [p.detach().clone() for p in mix.parametry]
    for m in (z, a, b, s):
        m.reset()
    assert (b.M.z == 0).all() and (s.M.z == 0.5).all()
    for x, y in zip(X, Y):
        for m in (z, a, b, s):
            m.obserwuj(x, y)
    assert all(torch.equal(p, q) for p, q in zip(w0, mix.parametry)) and not torch.equal(a.M.Z.W[0], mix.Z.W[0])
    assert np.isclose(float(b.M.z[0, 0]), float(P.O.filtr(P.O.wiar(odk, X[None], Y[None]))[0] @ P.O.SI)) and (s.M.z == 0.5).all() and z.M.z is None
    a.reset()
    assert torch.equal(a.M.Z.W[0], mix.Z.W[0])


def test_obrys_zalezy_od_klocka():
    c = P.zadanie("przejscie", np.random.default_rng(0), (0.03, 0.015, 0.015))
    k = P.zadanie("przejscie", np.random.default_rng(0), (0.015, 0.015, 0.015))
    y = (c.zakazane[0][3] + c.zakazane[1][2]) / 2
    st = np.array([0, y, np.pi / 2])
    assert c.narusza(st) and not k.narusza(st) and np.array_equal(P.P.HALF, [0.03, 0.015])


def test_liczba_pchniec_diagnostycznych():
    d = {a: P.diag(a) for a in ("A1000", "B1000", "B4000", "B1000 k0", "B1000 k1", "B1000 k2", "B1000 zero-shot", "B4000 zero-shot", "C1000", "D4000", "E1000", "F4000", "SPEC1000", "PRAWDA")}
    assert d == {"A1000": 0, "B1000": 5, "B4000": 5, "B1000 k0": 0, "B1000 k1": 1, "B1000 k2": 2, "B1000 zero-shot": 0, "B4000 zero-shot": 0, "C1000": 0, "D4000": 5, "E1000": 5, "F4000": 0, "SPEC1000": 0, "PRAWDA": 0}
