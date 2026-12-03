"""Ocena gramatyczna na parach minimalnych (src/eval/blimp_eval.py): zgodność z ręcznym rachunkiem i z indeksami n-gramów treningu."""
import numpy as np
import torch
import torch.nn.functional as F

from src.data.corpus import load_corpus, ngram_index
from src.eval.blimp_eval import PREFIX, blimp_accuracy, sentence_logprob
from src.learning.train_lm import train_lm
from src.models.lm import ByteLM, LMConfig


def test_sentence_logprob_matches_manual_sum_also_with_ngram_tables():
    torch.manual_seed(0)
    orders, rl = (2, 3), 8
    m = ByteLM(LMConfig(d=32, layers=1, heads=2, ctx=24, n_tables=2, table_rows=1 << rl))
    for e in m.ng:
        torch.nn.init.normal_(e.weight, std=0.5)  # tablice muszą wpływać na wynik, inaczej test niczego nie sprawdza
    sents = [b"the cat sleeps.", b"dogs run"]
    lp, cut = sentence_logprob(m, sents, orders, rl)
    assert cut == 0
    for s, got in zip(sents, lp.tolist()):
        row = np.frombuffer(PREFIX + s, dtype=np.uint8)
        x = torch.from_numpy(row[:-1].copy()).long()[None]
        ng = [torch.where(torch.arange(len(row) - 1) >= k - 1, torch.from_numpy(ngram_index(row, k, rl)[:-1]).long(), 1 << rl)[None] for k in orders]
        with torch.no_grad():
            want = F.log_softmax(m(x, ng), -1)[0, torch.arange(len(row) - 1), torch.from_numpy(row[1:].copy()).long()].sum().item()
        assert abs(got - want) < 1e-3
    long_lp, cut = sentence_logprob(m, [b"x" * 100], orders, rl)  # dłuższe niż kontekst: ucięte i policzone
    assert cut == 1 and torch.isfinite(long_lp).all()


def test_accuracy_prefers_the_sentence_seen_in_training():
    d = np.tile(np.frombuffer(b"the cat sleeps.\nthe cats sleep.\n", dtype=np.uint8), 400)
    C = load_corpus(data=d)
    torch.manual_seed(0)
    m = ByteLM(LMConfig(d=32, layers=1, heads=2, ctx=32))
    train_lm(m, C, steps=300, lr=1e-2, bs=8, eval_every=10**9, log=lambda s: None)
    pairs = [("agr", "morphology", b"the cat sleeps.", b"the cat sleep."), ("agr", "morphology", b"the cats sleep.", b"the cats sleeps."), ("other", "syntax", b"the cat sleeps.", b"cat the sleeps.")]
    r = blimp_accuracy(m, pairs)
    assert r["blimp_macro"] == 1.0 and r["n_sets"] == 2 and r["by_field"] == {"morphology": 1.0, "syntax": 1.0}
    flipped = blimp_accuracy(m, [(u, f, b, g) for u, f, g, b in pairs])
    assert flipped["blimp_macro"] == 0.0
