"""Posortowane konteksty (Iteracja 54): poprawność sąsiedztwa i brak wycieku."""
import numpy as np
import torch

from src.data.classes import byte_classes
from src.data.corpus import load_corpus, windows
from src.data.sorted_ctx import SortedAll, SortedCtx
from src.models.lm import ByteLM, LMConfig


def _lcs(d, a, b, M):
    m = 0
    while m < M and a - m - 1 >= 0 and b - m - 1 >= 0 and d[a - m - 1] == d[b - m - 1]:
        m += 1
    return m


def test_neighbors_match_brute_force():
    d = np.random.default_rng(0).integers(97, 100, 1500, dtype=np.uint8)
    split = 1200
    sc, full = SortedCtx(d, split), torch.from_numpy(d)
    for t in (1, 2, 77, 1199, 1200, 1333, 1499):
        b, ln, ok = sc.neighbors(full, torch.tensor([t]), K=4, M=21)
        best = max(_lcs(d, t, u, 21) for u in range(1, split) if u != t)
        assert ln[0][ok[0]].max().item() == best  # najdłuższe dopasowanie w całym zbiorze treningowym jest wśród sąsiadów
        lo = sc.lo[t].item()
        hi = lo + 1 + (1 <= t < split)
        idx = [j for j in [lo - k for k in range(4)] + [hi + k for k in range(4)] if 0 <= j < sc.n_train]  # kolejność jak w neighbors()
        pos = sc.tpos[idx].tolist()
        assert t not in pos and all(1 <= p < split for p in pos)  # nigdy własna pozycja, nigdy walidacja
        for bb, ll, p in zip(b[0][ok[0]].tolist(), ln[0][ok[0]].tolist(), pos):
            assert bb == d[p] and ll == _lcs(d, t, p, 21)


def test_exclusion_window_and_window_cap():
    d = np.tile(np.frombuffer(b"abcabdabcabe", dtype=np.uint8), 600)
    C = load_corpus(data=d)
    C.sorted, C.sorted_k, C.sorted_m, C.sorted_excl = SortedCtx(d, C.split), 4, 21, 300
    pos = torch.tensor([500, 900])
    ng = windows(C, 0, pos, 32)[2]
    ln = ng[-1][1]
    assert ln.shape == (2, 32, 16) and (ln <= torch.arange(1, 33)[None, :, None]).all()  # dopasowanie nie sięga poza okno
    t = pos[:, None] + torch.arange(1, 33)
    ok2 = C.sorted.neighbors(C.full, t, 4, 21, 300)[2]
    lo = C.sorted.lo[t].long()
    assert ok2.sum(-1).max() <= 8  # co najwyżej K ważnych na stronę
    # każdy ważny sąsiad leży co najmniej 300 bajtów od zapytania: sprawdzenie przez brutalne odtworzenie kandydatów
    k = torch.arange(8)
    j = torch.cat([lo[..., None] - k, lo[..., None] + 2 + k], -1).clamp(0, C.sorted.n_train - 1)
    p = C.sorted.tpos[j].long()
    assert ((p - t[..., None]).abs()[ok2] >= 300).all()


def test_reader_starts_as_identity_and_learns():
    d = np.tile(np.frombuffer(b"the quick brown fox jumps over the lazy dog. ", dtype=np.uint8), 300)
    C = load_corpus(data=d)
    C.sorted, C.sorted_k = SortedCtx(d, C.split), 4
    torch.manual_seed(0)
    m = ByteLM(LMConfig(d=32, layers=1, heads=2, ctx=32, sorted_k=4))
    x, y, ng = windows(C, 0, torch.tensor([10, 500]), 32)
    with torch.no_grad():
        out0 = m(x, ng)
        m.sw.weight.fill_(0.5)
        out1 = m(x, ng)
        m.sw.weight.zero_()
        ref = m(x, [(ng[-1][0], ng[-1][1], torch.zeros_like(ng[-1][2]))])
    assert torch.allclose(out0, ref) and not torch.allclose(out0, out1)  # zera na starcie = model bez czytnika
    loss = torch.nn.functional.cross_entropy(m(x, ng).view(-1, 256), y.reshape(-1))
    loss.backward()
    assert m.sw.weight.grad.abs().sum() > 0 and m.sl.weight.grad.abs().sum() > 0


def test_stream_store_uses_only_the_past_and_exact_match_lengths():
    d = np.random.default_rng(1).integers(97, 100, 1200, dtype=np.uint8)
    sa, full = SortedAll(d), torch.from_numpy(d)
    for t in (5, 300, 777, 1199):
        b, ln, ok = sa.neighbors(full, torch.tensor([t]), K=4, M=21)
        r = sa.rank[t].item()
        cand = [r - k for k in range(1, 9)] + [r + k for k in range(1, 9)]
        for slot, j in enumerate(cand):
            if ok[0, slot]:
                p = sa.pos[j].item()
                assert p < t and b[0, slot].item() == d[p] and ln[0, slot].item() == _lcs(d, t, p, 21)
        if t == 1199:  # pod koniec korpusu prawie wszystkie rangi leżą w przeszłości: najlepsze dopasowanie musi być wśród sąsiadów
            assert ln[0].max().item() == max(_lcs(d, t, u, 21) for u in range(1, t))
        assert ok[0, :8].sum() <= 4 and ok[0, 8:].sum() <= 4
    lim = sa.neighbors(full, torch.tensor([1199]), K=4, M=21, limit=600)
    r = sa.rank[1199].item()
    for slot, j in enumerate([r - k for k in range(1, 9)] + [r + k for k in range(1, 9)]):
        if lim[2][0, slot]:
            assert sa.pos[j].item() < 600


def test_factorized_reader_matches_explicit_sum():
    torch.manual_seed(0)
    m = ByteLM(LMConfig(d=32, layers=1, heads=2, ctx=16, sorted_k=2, sorted_c=3))
    with torch.no_grad():
        m.sw.weight.normal_()
    x = torch.randint(0, 256, (2, 16))
    nb, ln, ok = torch.randint(0, 256, (2, 16, 8)), torch.randint(0, 22, (2, 16, 8)), torch.rand(2, 16, 8) > 0.3
    ln = ln * ok
    with torch.no_grad():
        out = m(x, [(nb, ln, ok)])
        base = m(x, [(nb, ln, torch.zeros_like(ok))])  # bez głosów zostaje tylko składnik zależny od najdłuższego dopasowania
        e = torch.einsum("btsc,btsd,cd->btd", m.sw(ln) * ok[..., None], m.head.weight[nb], m.sa) * 32**0.5
        h0 = m.emb(x) + m.pos(torch.arange(16)) + m.sl(ln.max(-1).values)
        ref = m.head(m.nf(m.blocks[0](h0 + e)))
    assert torch.allclose(out, ref, atol=1e-4) and not torch.allclose(out, base)


def test_stream_features_do_not_depend_on_the_future():
    """Z szerokim oknem kandydatów cechy zapytania t są identyczne, gdy korpus utniemy tuż za t (przyszłość nie istnieje)."""
    d = np.random.default_rng(2).integers(97, 100, 900, dtype=np.uint8)
    full_store, full = SortedAll(d), torch.from_numpy(d)

    def feats(store, data, t):
        b, ln, ok = store.neighbors(data, torch.tensor([t]), K=4, M=21, cand=900)
        return [sorted(zip(b[0, s][ok[0, s]].tolist(), ln[0, s][ok[0, s]].tolist())) for s in (slice(0, 4), slice(4, 8))]

    for t in (40, 200, 451, 700, 898):
        cut = d[: t + 1].copy()
        assert feats(full_store, full, t) == feats(SortedAll(cut), torch.from_numpy(cut), t)


def test_class_store_votes_with_real_bytes_and_starts_neutral():
    d = np.tile(np.frombuffer(b"The Cat sat. the cat SAT! 12 cats; 34 Cats. ", dtype=np.uint8), 200)
    C = load_corpus(data=d)
    for kind in ("kmeans", "hand", "random"):
        cmap = byte_classes(d, C.split, kind, 8, 0)
        assert cmap.shape == (256,) and (cmap == byte_classes(d, C.split, kind, 8, 0)).all()
    hand = byte_classes(d, C.split, "hand")
    assert hand[ord("T")] == hand[ord("t")] and hand[ord("1")] == hand[ord("3")] and hand[ord("a")] != hand[ord("b")]
    C.sorted, C.sorted_k, C.sorted_limit, C.sorted2 = SortedAll(d), 4, 0, SortedAll(hand[d])
    torch.manual_seed(0)
    m = ByteLM(LMConfig(d=32, layers=1, heads=2, ctx=32, sorted_k=4, sorted_c=2, sorted2_c=2))
    x, y, ng = windows(C, 0, torch.tensor([4000, 6000]), 32)
    assert len(ng) == 2 and ng[0][0].max() < 256 and ng[0][1].max() <= 40  # głosy to prawdziwe bajty, długości w alfabecie klas
    # historia klas jest co najmniej tak długa jak historia bajtów (klasy sklejają bajty)
    assert ng[0][1].max(-1).values.float().mean() >= ng[1][1].max(-1).values.float().mean()
    with torch.no_grad():
        out0 = m(x, ng)
        m.sw2.weight.fill_(0.3)
        assert not torch.allclose(out0, m(x, ng))
    assert torch.nn.functional.cross_entropy(m(x, ng).view(-1, 256), y.reshape(-1)).isfinite()


def test_output_side_reader_votes_in_logits_and_starts_neutral():
    torch.manual_seed(0)
    m = ByteLM(LMConfig(d=32, layers=1, heads=2, ctx=8, sorted_k=2, sorted_out=True))
    x = torch.randint(0, 256, (2, 8))
    nb, ln, ok = torch.randint(0, 256, (2, 8, 4)), torch.randint(1, 22, (2, 8, 4)), torch.ones(2, 8, 4, dtype=torch.bool)
    with torch.no_grad():
        base = m(x, [(nb, ln, ok)])
        m.sw.weight.fill_(2.0)
        out = m(x, [(nb, ln, ok)])
    diff = out - base  # różnica = dokładnie głosy: 2,0 na każde wystąpienie bajtu wśród sąsiadów
    want = torch.zeros(2, 8, 256).scatter_add_(-1, nb, torch.full((2, 8, 4), 2.0))
    assert torch.allclose(diff, want, atol=1e-5)
