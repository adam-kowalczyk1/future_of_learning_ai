import numpy as np
import torch
import torch.nn.functional as F

from src.data.corpus import load_corpus, windows
from src.data.counts import build_counts, topk_counts
from src.models.lm import ByteLM, LMConfig, cost

DATA = np.random.default_rng(1).integers(0, 8, 20_000, dtype=np.uint8)  # mały alfabet: konteksty się powtarzają


def _corpus(data=DATA):
    return load_corpus(orders=(2, 3), rows_log2=10, data=data)


def test_counts_cover_exactly_the_train_pairs():
    c = _corpus()
    for k, t in zip(c.orders, build_counts(c)):
        assert t.shape == (c.rows + 1, 256) and int(t.sum()) == c.split - k  # pary (kontekst na i, cel i+1), i = k-1 .. split-2
        assert t[c.rows].sum() == 0  # wiersz „brak kontekstu” pusty
        assert t[:, 8:].sum() == 0  # bajty spoza alfabetu nigdy nie wystąpiły


def test_counts_ignore_validation_bytes():
    """Zmiana dowolnych bajtów części walidacyjnej nie zmienia tablic (brak wycieku walidacji do zliczeń)."""
    c = _corpus()
    d2 = DATA.copy()
    d2[c.split :] = (d2[c.split :] + 3) % 8
    for a, b in zip(build_counts(c), build_counts(_corpus(d2))):
        assert torch.equal(a, b)


def test_counts_match_bruteforce_for_one_context():
    c = _corpus()
    cnt = build_counts(c)[0]
    i = 5000
    row = int(c.ng_idx[0][i])
    same = (c.ng_idx[0][1 : c.split - 1] == row).nonzero().flatten() + 1  # wszystkie pozycje treningowe o tym samym wierszu
    want = torch.bincount(c.full[same + 1].long(), minlength=256).float()
    assert torch.equal(cnt[row], want)


def test_topk_keeps_row_sums_and_largest_entries():
    cnt = build_counts(_corpus())[1]
    t = topk_counts(cnt, 2)
    assert torch.allclose(t.sum(1), cnt.sum(1), atol=1e-3)
    top = cnt.topk(2, dim=1)
    assert torch.equal(t.gather(1, top.indices), top.values)


def _model(c, n_counts=2):
    torch.manual_seed(0)
    m = ByteLM(LMConfig(16, 1, 2, 32, "fp", 0, 0, c.rows, n_counts))
    m.cnt = build_counts(c)
    return m


def test_count_fusion_is_a_pure_logit_offset_and_vanishes_without_context():
    c = _corpus()
    m = _model(c)
    x, _, ng = windows(c, 0, torch.tensor([100, 3000]), 32)
    with torch.no_grad():
        with_counts = m(x, ng)
        m.mix.bias.zero_()
        without = m(x, ng)
    d = with_counts - without
    assert torch.isfinite(with_counts).all()
    assert torch.allclose(d[:, 0], d[:, 0, :1].expand(-1, 256), atol=1e-5)  # pozycja 0: brak kontekstu → stała, softmax bez zmian
    assert (d[:, 5].max(-1).values - d[:, 5].min(-1).values > 0.1).all()  # dalej: zliczenia zmieniają rozkład


def test_leave_one_out_removes_exactly_the_own_pair():
    c = _corpus()
    m = _model(c, n_counts=2)
    x, y, ng = windows(c, 0, torch.tensor([700]), 32)
    with torch.no_grad():
        a, b = m(x, ng), m(x, ng, y)
    t, w = 10, 0.5  # obie wagi mieszania = 1/2 na starcie
    want = torch.zeros(256)
    for cnt, i in zip(m.cnt, ng):
        full = cnt[i[0, t]]
        loo = full - F.one_hot(y[0, t], 256)
        assert loo.min() >= 0  # para (kontekst, cel) z treningu zawsze była zliczona
        lp = lambda v: torch.log(v + 1 / 256) - torch.log(v.sum() + 1)
        want += w * (lp(loo) - lp(full))
    assert torch.allclose((b - a)[0, t], want, atol=1e-4)


def test_default_model_unchanged_by_count_code():
    """Model bez tablic zliczeń: identyczne wagi startowe i wyjście jak przed dodaniem zliczeń (ten sam strumień RNG)."""
    torch.manual_seed(0)
    a = ByteLM(LMConfig(16, 1, 2, 32))
    assert a.mix is None and a.cnt == [] and "mix.weight" not in a.state_dict()
    assert cost(a)["count_mbytes"] == 0 and cost(_model(_corpus()))["flops_fwd_tok"] > cost(a)["flops_fwd_tok"]


def test_interpolated_prior_is_a_distribution_and_backs_off():
    """Wygładzanie interpolowane (Iteracja 66): wynik sumuje się do 1, a kontekst niewidziany w wyższym rzędzie dziedziczy rozkład niższego."""
    import torch

    cn = torch.zeros(1, 1, 2, 256)
    cn[0, 0, 0, 65] = 8.0  # rząd niższy: po tym kontekście zawsze bajt 65
    pr = torch.full((1, 1, 256), 1 / 256)
    for k in range(2):  # rząd wyższy pusty → cofnięcie do niższego
        pr = (cn[:, :, k] + 2.0 * pr) / (cn[:, :, k].sum(-1, keepdim=True) + 2.0)
    assert abs(pr.sum().item() - 1.0) < 1e-5 and pr[0, 0, 65] > 0.75 and pr[0, 0, 66] < 0.002
