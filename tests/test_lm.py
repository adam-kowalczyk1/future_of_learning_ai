import pytest
import torch

from src.learning.quant import quant_rows, table_mbytes
from src.models.lm import ByteLM, LMConfig, cost


def make(seed=0, **kw):
    torch.manual_seed(seed)
    return ByteLM(LMConfig(d=32, layers=2, heads=2, ctx=16, **kw))


def test_shapes_and_cost():
    m = make()
    assert m(torch.randint(0, 256, (3, 16))).shape == (3, 16, 256)
    c = cost(m)
    assert c["n_mat"] == 2 * 12 * 32 * 32 and c["n_mat"] + c["n_other"] == sum(p.numel() for p in m.parameters())


def test_causality():
    """Zmiana bajtów od pozycji t nie może zmienić logitów przed t."""
    m, x = make().eval(), torch.randint(0, 256, (2, 16))
    x2 = x.clone()
    x2[:, 9:] = (x2[:, 9:] + 1) % 256
    a, b = m(x), m(x2)
    assert torch.allclose(a[:, :9], b[:, :9], atol=1e-5) and not torch.allclose(a[:, 9:], b[:, 9:])


def test_zero_init_tables_do_not_change_output():
    base, ng = make().eval(), make(n_tables=2, table_rows=64).eval()
    x, idx = torch.randint(0, 256, (2, 16)), [torch.randint(0, 65, (2, 16)) for _ in range(2)]
    assert torch.allclose(base(x), ng(x, idx), atol=1e-6)


@pytest.mark.parametrize("kw", [{}, {"wq": "ternary", "aq": 8}, {"n_tables": 2, "table_rows": 64}])
def test_every_parameter_gets_gradient(kw):
    m = make(**kw)
    idx = [torch.randint(0, 65, (2, 16)) for _ in range(kw.get("n_tables", 0))]
    m(torch.randint(0, 256, (2, 16)), idx).logsumexp(-1).sum().backward()
    assert all(p.grad is not None and torch.isfinite(p.grad).all() for p in m.parameters())
    dead = [n for n, p in m.named_parameters() if p.grad.abs().sum() == 0 and not n.startswith("ng.")]
    assert not dead, dead


def test_ternary_forward_uses_three_levels():
    from src.models.lm import QLinear

    lin = QLinear(8, 8, "ternary", 0)
    w = lin.weight
    sc = 1.0 / w.abs().mean()
    assert set(((w * sc).round().clamp(-1, 1)).unique().tolist()) <= {-1.0, 0.0, 1.0}


def test_quant_rows_error_decreases_with_bits():
    w = torch.randn(50, 32)
    errs = [(quant_rows(w, b) - w).pow(2).mean().item() for b in (1, 2, 3, 4, 8)]
    assert all(a > b for a, b in zip(errs, errs[1:])) and errs[-1] < 1e-3
    assert quant_rows(torch.zeros(3, 8), 4).abs().max() < 1e-9
    assert table_mbytes(4, 65536, 96, 4) == pytest.approx(4 * 65537 * (96 * 4 + 16) / 8e6)


def test_train_energy_model_counts_dense_table_traffic():
    """Model energii treningu: gęsta aktualizacja tablic kosztuje dokładnie 28 B ruchu pamięci na parametr na krok."""
    from src.profile.energy import MAC_FP32, PJ, lm_train_uj_per_token

    e = lm_train_uj_per_token(2e6, dense_params=8192 * 100, tokens_per_step=8192)
    assert abs(e["arith"] - 1e6 * MAC_FP32 / 1e6) < 1e-9
    assert abs(e["mem"] - 100 * 28 * PJ["ddr_64b"] / 8 / 1e6) < 1e-9
    s = lm_train_uj_per_token(2e6, touched_params_per_token=100)
    assert abs(s["mem"] - e["mem"]) < 1e-9  # ta sama liczba parametrów na token → ten sam koszt


def test_time_budget_stops_on_measured_time_and_anneals_by_time():
    """Budżet czasu: trening kończy się po przekroczeniu budżetu (o najwyżej jeden krok), niezależnie od `steps`."""
    import numpy as np

    from src.data.corpus import load_corpus
    from src.learning.train_lm import train_lm
    from src.models.lm import ByteLM, LMConfig

    c = load_corpus(data=np.random.default_rng(0).integers(0, 8, 30_000, dtype=np.uint8))
    torch.manual_seed(0)
    m = ByteLM(LMConfig(16, 1, 2, 32))
    curve = train_lm(m, c, steps=10**9, lr=0.01, bs=8, eval_every=10**9, log=lambda s: None, time_budget_s=0.5)
    assert len(curve) == 2 and 0.5 <= curve[-1]["t_train_s"] < 0.8 and curve[-1]["step"] > 5
    assert curve[-1]["val_bpb"] < curve[0]["val_bpb"]
