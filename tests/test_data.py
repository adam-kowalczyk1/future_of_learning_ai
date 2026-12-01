import numpy as np
import torch

from src.data.corpus import VAL_CTX, load_corpus, ngram_index, windows

DATA = np.random.default_rng(0).integers(0, 256, 40_000, dtype=np.uint8)


def test_ngram_index_ignores_future_bytes():
    """Indeks na pozycji i nie może zależeć od bajtów > i (w szczególności od celu i+1)."""
    for k in (2, 3, 6):
        a = ngram_index(DATA, k, 12)
        d2 = DATA.copy()
        d2[1001:] ^= 0xFF
        b = ngram_index(d2, k, 12)
        assert (a[:1001] == b[:1001]).all() and (a[1001:] != b[1001:]).any()


def test_ngram_index_depends_only_on_last_k_bytes():
    d2 = DATA.copy()
    d2[500] ^= 0xFF
    a, b = ngram_index(DATA, 4, 12), ngram_index(d2, 4, 12)
    changed = np.nonzero(a != b)[0]
    assert changed.min() >= 500 and changed.max() <= 503


def test_windows_mask_blocks_context_before_window():
    c = load_corpus(orders=(2, 6), rows_log2=12, data=DATA)
    x, y, ng = windows(c, 0, torch.tensor([100, 2000]), 32)
    assert x.shape == y.shape == (2, 32) and (x[:, 1:] == y[:, :-1]).all()
    for k, t in zip(c.orders, ng):
        assert (t[:, : k - 1] == c.rows).all() and (t[:, k - 1 :] < c.rows).all()


def test_split_and_val_windows_disjoint_and_deterministic():
    c, c2 = load_corpus(data=DATA), load_corpus(data=DATA)
    assert (c.val_pos == c2.val_pos).all()
    assert c.split == int(len(DATA) * 0.95)
    assert int(c.val_pos.max()) + VAL_CTX + 1 <= len(DATA) - c.split  # okna walidacyjne mieszczą się za split
    xv, _, _ = windows(c, c.split, c.val_pos[:8], VAL_CTX)
    assert (xv == c.full[(c.split + c.val_pos[:8, None] + torch.arange(VAL_CTX))].long()).all()


def test_shift_control_keeps_index_distribution():
    a = load_corpus(orders=(3,), rows_log2=10, data=DATA).ng_idx[0]
    b = load_corpus(orders=(3,), rows_log2=10, shift=977, data=DATA).ng_idx[0]
    assert sorted(a.tolist()) == sorted(b.tolist()) and (a != b).any()
