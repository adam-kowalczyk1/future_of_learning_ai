"""E17-3: SEQ i MIX to ten sam wielozbiór prezentacji; identyfikator świata działa tylko w ORACLE; wspólny start wag."""
import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import E17_3 as T  # noqa: E402


def test_prezentacje_seq_i_mix(monkeypatch):
    monkeypatch.setattr(T, "K", 200); monkeypatch.setattr(T, "K300", 30)
    P = T.prezentacje("KW", 1, 500, 400)
    for s, m in (("SEQ", "MIX"), ("SEQ300", "MIX300")):
        assert P[s].shape == P[m].shape and not torch.equal(P[s], P[m])
        for e in range(T.E_):
            assert torch.equal(P[s][:, e].flatten().sort()[0], P[m][:, e].flatten().sort()[0])
    assert P["SEQ"][:200].max() < 500 <= P["SEQ"][200:].min()
    assert P["stol300"].max() < 500 + T.N300
    assert abs(float((P["MIX"][:100] >= 500).float().mean()) - 0.5) < 0.03  # przemieszane od początku


def test_modele():
    F = np.random.default_rng(0).normal(size=(7, 8))
    a, o, k = T.Mod(3, 1e-3), T.Mod(3, 1e-3, "id"), T.Mod(3, 1e-3, "stale")
    assert torch.equal(a.Z.W[0], o.Z.W[0][:, :8]) and torch.equal(o.Z.W[0], k.Z.W[0]) and torch.equal(a.Z.W[1], o.Z.W[1])
    assert [sum(p.numel() for p in m.Z.parameters()) // 5 for m in (a, o, k)] == [5126, 5190, 5190]
    wy = {}
    for nm, m in (("a", a), ("o", o), ("k", k)):
        for sw in T.SW:
            m.swiat = sw
            wy[nm, sw] = m(F)[0]
    assert np.allclose(wy["a", "stary"], wy["a", "stol"]) and np.allclose(wy["k", "stary"], wy["k", "stol"])
    assert not np.allclose(wy["o", "stary"], wy["o", "stol"])


def test_trening_jak_E9():
    """Ten sam krok co E9.Model.ucz przy tych samych prezentacjach."""
    rng = np.random.default_rng(0)
    X, Y = rng.normal(size=(50, 8)), rng.normal(size=(50, 3))
    ref, m = T.E9.Model(4, 1e-3), T.Mod(4, 1e-3)
    for x, y in zip(X, Y):
        ref.dodaj(x, y * T.E16.SK)
    g = torch.Generator().manual_seed(5)
    idx = torch.stack([torch.randint(50, (5, 64), generator=g) for _ in range(10)])
    m.trenuj(*(torch.tensor(np.array(v), dtype=torch.float32) for v in (X, Y)), torch.tensor(np.array(ref.Wb)).T, idx)
    ref.g = torch.Generator().manual_seed(5)
    ref.ucz(10)
    for p, q in zip(ref.Z.parameters(), m.Z.parameters()):
        assert torch.allclose(p, q, atol=1e-6)


def test_ograniczenie_skutku():
    st, phi = np.array([0.0, -0.195, 0.3]), 0.5
    for d, ile in ((0.08, 0.08), (30.0, T.LIMIT)):
        po = st + np.array([d * 0.6, d * 0.8, 0.2])
        a, b = T._skutek(st, po, phi, 4), T.skutek_ogr(st, po, phi, 4)
        assert abs(np.linalg.norm(b[:2]) - ile) < 1e-9 and np.allclose(a[:2] / np.linalg.norm(a[:2]), b[:2] / np.linalg.norm(b[:2])) and a[2] == b[2]
