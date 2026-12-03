"""Faza superpozycji (Iteracja 71): worek s bajtów uśredniony w jedną pozycję pnia, cel = bajty następnego worka."""
import numpy as np
import torch

from src.data.corpus import load_corpus
from src.learning.train_lm import train_lm
from src.models.lm import ByteLM, LMConfig


def test_bag_input_is_order_free_inside_a_bag_and_default_is_unchanged():
    torch.manual_seed(0)
    m = ByteLM(LMConfig(d=32, layers=1, heads=2, ctx=8))
    x = torch.randint(0, 256, (2, 32))
    with torch.no_grad():
        ref = m(x[:, :8])
        m.bag = 4
        out = m(x)
        perm = m(x.view(2, 8, 4).flip(-1).reshape(2, 32))  # ta sama zawartość worków, inna kolejność w środku
        other = m(x.roll(1, 1))  # inne worki
        m.bag = 1
        again = m(x[:, :8])
    assert out.shape == (2, 8, 256) and torch.allclose(out, perm, atol=1e-5) and not torch.allclose(out, other, atol=1e-3)
    assert torch.equal(ref, again)  # bag = 1 po fazie superpozycji to dokładnie zwykły model


def test_training_with_superposition_phase_learns_and_ends_as_plain_byte_model():
    d = np.tile(np.frombuffer(b"the quick brown fox jumps over the lazy dog. ", dtype=np.uint8), 400)
    for mode, orders in (("io", (2, 3)), ("o", ())):
        C = load_corpus(data=d, orders=orders, rows_log2=8)
        torch.manual_seed(0)
        m = ByteLM(LMConfig(d=32, layers=1, heads=2, ctx=16, n_tables=len(orders), table_rows=C.rows))
        curve = train_lm(m, C, steps=200, lr=1e-2, bs=8, eval_every=100, bag=(4, 0.5, mode), log=lambda s: None)
        assert m.bag == 1 and curve[-1]["val_bpb"] < curve[0]["val_bpb"] - 1.0  # ocena zwykła (po bajcie) po obu fazach
        if orders:  # tablice n-gramów dostały gradient także w fazie worków
            assert all(e.weight.abs().sum() > 0 for e in m.ng)
