import numpy as np
import torch

from src.data.corpus import VAL_CTX, load_corpus
from src.eval.lm_novel import chunk_hashes, novel_mask, repeat_hits, rows_hash


def test_hash_variants_agree():
    x = np.random.default_rng(0).integers(0, 256, 5000, dtype=np.uint8)
    assert rows_hash(x[None, 100:132])[0] == chunk_hashes(x, 32)[100]


def test_random_corpus_has_no_repeats_and_planted_copy_is_found():
    data = np.random.default_rng(1).integers(0, 256, 400_000, dtype=np.uint8)
    c = load_corpus(data=data)
    assert novel_mask(c).all()
    w = int(c.val_pos[5])  # wklej do okna nr 5 dosłowny fragment 64 B ze zbioru treningowego
    data2 = data.copy()
    data2[c.split + w : c.split + w + 64] = data[1000:1064]
    c2 = load_corpus(data=data2)
    hits = repeat_hits(c2)
    assert hits[5, 0] and hits[5, 1] and not hits[5, 2]
    overlapping = ((c2.val_pos - w).abs() < VAL_CTX).numpy()  # inne okna mogą nachodzić na wklejony fragment
    assert (novel_mask(c2) | overlapping).all() and not novel_mask(c2)[5]


def test_mask_is_deterministic():
    data = np.random.default_rng(2).integers(0, 4, 300_000, dtype=np.uint8)  # mały alfabet: dużo powtórzeń 16 B? nie — losowe
    c = load_corpus(data=data)
    assert (novel_mask(c, 16) == novel_mask(c, 16)).all() and torch.is_tensor(c.val_pos)
