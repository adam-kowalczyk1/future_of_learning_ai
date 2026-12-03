"""Klucze słów i klas słów (src/data/words.py): tokeny, przyczynowość, niezależność wierszy, klasy, użycie przez model i ewaluator."""
import numpy as np
import torch

from src.data.corpus import load_corpus, windows
from src.data.words import WordKeys, tokenize
from src.eval.blimp_eval import blimp_accuracy
from src.eval.lm_eval import val_bpb
from src.models.lm import ByteLM, LMConfig


def B(s):
    return np.frombuffer(s, dtype=np.uint8).copy()


def test_tokens_and_what_is_known_at_each_position():
    d = B(b"The dog's toy. A\n")
    start, h, known = tokenize(d)
    assert start.tolist() == [0, 4, 10, 13, 15, 16]  # the | dog's | toy | . | a | \n
    #                         T  h  e  _  d  o  g  '  s  _  t  o  y  .  _  A  \n
    assert known.tolist() == [0, 0, 0, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 4, 4, 4, 6]
    assert h[0] == tokenize(B(b"THE"))[1][0] and h[0] != h[2]  # wielkość liter bez znaczenia
    start2, _, _ = tokenize(B(b"abcdefgh"), T=4)  # granica wiersza tnie token
    assert start2.tolist() == [0, 4]


def test_window_keys_are_causal_row_local_and_skip_a_possibly_cut_first_word():
    rng = np.random.default_rng(0)
    words = [b"the", b"dog", b"dogs", b"runs", b"run", b"a", b"cat", b".", b"\n"]
    d = B(b" ".join(words[i] for i in rng.integers(0, len(words), 2000)))
    wk = WordKeys(d, k=4)
    specs, T, rl = ["w1", "w2", "c1", "c3"], 48, 10
    xb = d[: 20 * T].reshape(20, T).copy()
    ref = wk.window_keys(xb, specs, rl)
    assert all(r.shape == (20, T) and r.dtype == np.int64 for r in ref)
    for cut in (5, 17, 40):  # inna przyszłość w każdym wierszu nie zmienia kluczy do pozycji cut włącznie
        x2 = xb.copy()
        x2[:, cut + 1 :] = rng.integers(97, 123, (20, T - cut - 1))
        for a, b in zip(ref, wk.window_keys(x2, specs, rl)):
            assert np.array_equal(a[:, : cut + 1], b[:, : cut + 1])
    perm = rng.permutation(20)  # klucze wiersza zależą tylko od tego wiersza
    for a, b in zip(ref, wk.window_keys(xb[perm], specs, rl)):
        assert np.array_equal(a[perm], b)
    none = 1 << rl
    row = B(b"ogs run . the dog runs .")[None]  # zaczyna się znakiem słowa: „ogs” może być uciętym słowem
    w1 = wk.window_keys(row, ["w1"], rl)[0][0]
    assert (w1[:7] == none).all() and w1[7] != none  # „ogs” pominięte; „run” (bajty 4–6) znane od spacji po nim, czyli od pozycji 7
    row = B(b"\ndogs run . the dog runs .")[None]  # zaczyna się znakiem nowej linii: nic nie jest ucięte
    w1 = wk.window_keys(row, ["w1"], rl)[0][0]
    assert w1[0] != none and w1[5] != w1[0] and w1[4] == w1[0]  # „\\n” znane od razu; „dogs” znane od pozycji 5


def test_distributional_classes_separate_words_by_their_neighbours():
    rng = np.random.default_rng(1)
    sing, plur = [b"dog", b"cat", b"bird", b"horse"], [b"dogs", b"cats", b"birds", b"horses"]
    sents = []
    for _ in range(3000):
        if rng.random() < 0.5:
            sents.append(b"this " + sing[rng.integers(4)] + b" is here .")
        else:
            sents.append(b"these " + plur[rng.integers(4)] + b" are here .")
    wk = WordKeys(B(b"\n".join(sents)), k=6)
    cls = lambda w: int(wk.cls[wk.ids(tokenize(B(w))[1])[0]])
    assert len({cls(w) for w in sing}) == 1 and len({cls(w) for w in plur}) == 1 and cls(b"dog") != cls(b"dogs")
    assert cls(b"zebra") == 6  # słowo spoza słownika: osobna klasa


def test_model_computes_word_keys_itself_so_frozen_evaluators_work_unchanged():
    d = np.tile(B(b"these dogs are here .\nthis dog is here .\n"), 400)
    C = load_corpus(data=d, orders=(2,), rows_log2=8)
    wk = WordKeys(d[: C.split], k=4)
    torch.manual_seed(0)
    m = ByteLM(LMConfig(d=32, layers=1, heads=2, ctx=32, n_tables=3, table_rows=C.rows))
    for e in m.ng:
        torch.nn.init.normal_(e.weight, std=0.5)
    x, y, ng = windows(C, 0, torch.tensor([3, 41]), 32)
    with torch.no_grad():
        plain = m(x, [*ng, torch.full_like(x, C.rows), torch.full_like(x, C.rows)])
        m.wordkeys = lambda xx: [torch.from_numpy(k) for k in wk.window_keys(xx.numpy().astype(np.uint8), ["w1", "c2"], 8)]
        withk = m(x, ng)
    assert withk.shape == (2, 32, 256) and not torch.allclose(plain, withk)
    assert torch.allclose(plain[:, :2], withk[:, :2])  # na początku okna nie ma jeszcze zakończonych słów
    assert 0 < val_bpb(m, C) < 20
    r = blimp_accuracy(m, [("a", "syntax", b"these dogs are here .", b"these dog are here .")], orders=(2,), rows_log2=8)
    assert r["n_pairs"] == 1 and r["blimp_macro"] in (0.0, 1.0)


def test_count_based_sampler_returns_words_seen_between_the_same_neighbour_classes():
    from src.data.words import ContextSampler

    rng = np.random.default_rng(0)
    ids = rng.integers(1, 30, 5000)
    cls_of = rng.integers(0, 5, 30)
    cls = cls_of[ids]
    g = ContextSampler(ids, cls)
    seen = {}
    for j in range(1, len(ids) - 1):
        seen.setdefault((int(cls[j - 1]), int(cls[j + 1])), set()).add(int(ids[j]))
    left, right = torch.from_numpy(cls[:-2]), torch.from_numpy(cls[2:])
    out = g.sample(left, right, torch.rand(len(left), generator=torch.Generator().manual_seed(0)))
    assert all(int(o) in seen[(int(a), int(b))] for o, a, b in zip(out.tolist(), left.tolist(), right.tolist()))
    assert int(g.sample(torch.tensor([200]), torch.tensor([201]), torch.tensor([0.5]))[0]) == -1  # kontekst nigdy niewidziany
    freq = torch.bincount(g.sample(left[:1].expand(4000), right[:1].expand(4000), torch.rand(4000, generator=torch.Generator().manual_seed(1))), minlength=30)
    assert freq.sum() == 4000 and (freq > 0).sum() == len(seen[(int(left[0]), int(right[0]))])  # losuje wszystkie słowa tego kontekstu
