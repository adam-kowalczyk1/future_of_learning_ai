import numpy as np
import torch
import torch.nn.functional as F

from src.data.corpus import load_corpus, windows
from src.kernels.sparse_rows import LazyRowAdam
from src.learning.train_lm import train_lm
from src.models.lm import ByteLM, LMConfig


def test_rows_touched_every_step_match_dense_adam_exactly():
    torch.manual_seed(0)
    w0 = torch.randn(5, 3)
    dense = torch.nn.Parameter(w0.clone())
    opt = torch.optim.Adam([dense], lr=0.01, betas=(0.9, 0.95), eps=1e-8)
    lazy_w = w0.clone()
    lazy = LazyRowAdam([lazy_w])
    idx = torch.arange(5).reshape(1, 5)
    for _ in range(6):
        g = torch.randn(1, 5, 3)
        dense.grad = g[0].clone()
        opt.step()
        lazy.step([(idx, g)], 0.01)
    assert torch.allclose(lazy_w, dense.data, atol=1e-6)


def test_untouched_rows_stay_untouched_and_duplicates_are_summed():
    w = torch.zeros(6, 2)
    lazy = LazyRowAdam([w])
    idx = torch.tensor([[1, 1, 4]])
    g = torch.tensor([[[1.0, 0.0], [1.0, 0.0], [0.0, -2.0]]])
    lazy.step([(idx, g)], 0.1)
    assert (w[[0, 2, 3, 5]] == 0).all() and (lazy.v[0][[0, 2, 3, 5]] == 0).all() and (lazy.clock[0][[0, 2, 3, 5]] == 0).all()
    assert torch.allclose(w[1], torch.tensor([-0.1, 0.0]), atol=1e-6)  # pierwszy krok Adama: lr · znak(sumy gradientów)
    assert torch.allclose(w[4], torch.tensor([0.0, 0.1]), atol=1e-6)
    assert torch.allclose(lazy.v[0][1], torch.tensor([0.05 * 4.0, 0.0]))  # (1 - 0,95) · (1 + 1)^2: gradienty powtórzeń zsumowane
    assert lazy.rows_touched == 2 and lazy.bytes_per_step() == 2 * (2 * 28 + 8)


def test_row_gradients_equal_dense_embedding_gradients():
    """Gradient względem odczytanych wierszy, zsumowany po indeksach, to dokładnie gęsty gradient tablicy."""
    data = np.random.default_rng(3).integers(0, 16, 6000, dtype=np.uint8)
    c = load_corpus(orders=(2, 3), rows_log2=8, data=data)
    torch.manual_seed(0)
    m = ByteLM(LMConfig(16, 1, 2, 32, "fp", 0, 2, c.rows))
    for e in m.ng:
        torch.nn.init.normal_(e.weight, std=0.1)
    x, y, ng = windows(c, 0, torch.tensor([10, 500, 900]), 32)
    F.cross_entropy(m(x, ng).view(-1, 256), y.reshape(-1)).backward()
    dense = [e.weight.grad.clone() for e in m.ng]
    m.zero_grad()
    for e in m.ng:
        e.weight.requires_grad_(False)
    m.row_grads = []
    F.cross_entropy(m(x, ng).view(-1, 256), y.reshape(-1)).backward()
    for (i, r), d in zip(m.row_grads, dense):
        got = torch.zeros_like(d).index_add_(0, i.reshape(-1), r.grad.reshape(-1, d.shape[1]))
        assert torch.allclose(got, d, atol=1e-6)


def test_train_lm_with_row_optimizer_learns_like_dense_and_restores_state():
    data = np.random.default_rng(4).integers(0, 6, 30_000, dtype=np.uint8)
    c = load_corpus(orders=(2, 3), rows_log2=8, data=data)
    res = {}
    for opt in ("dense", "rows"):
        torch.manual_seed(0)
        m = ByteLM(LMConfig(16, 1, 2, 32, "fp", 0, 2, c.rows))
        res[opt] = train_lm(m, c, steps=150, lr=0.02, bs=8, eval_every=150, log=lambda s: None, table_opt=opt)
    start, dense, rows = res["rows"][0]["val_bpb"], res["dense"][-1]["val_bpb"], res["rows"][-1]["val_bpb"]
    assert rows < start - 2.0 and abs(rows - dense) < 0.3  # uczy się i kończy blisko gęstej aktualizacji
    assert m.row_grads is None and all(e.weight.requires_grad for e in m.ng) and all(e.weight.abs().sum() > 0 for e in m.ng)
    assert 0 < m.table_bytes_per_step < 2 * (c.rows + 1) * 16 * 28  # mniej niż gęsta aktualizacja obu tablic
