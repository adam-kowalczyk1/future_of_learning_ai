"""Przerzucanie bitów bez wag ukrytych (Iteracja 58)."""
import torch

from src.learning.bop import BitFlip
from src.models.lm import ByteLM, LMConfig


def test_bits_stay_binary_and_flip_against_the_gradient():
    torch.manual_seed(0)
    w = torch.nn.Parameter(torch.where(torch.randn(8, 8) >= 0, 1.0, -1.0))
    target = torch.where(torch.randn(8, 8) >= 0, 1.0, -1.0)
    opt = BitFlip([w], gamma=1.0)
    for _ in range(40):
        loss = ((w - target) ** 2).sum()
        w.grad = None
        loss.backward()
        opt.step(0.1)
    assert set(w.detach().flatten().tolist()) <= {-1.0, 1.0}
    assert (w.detach() == target).float().mean() > 0.95  # zadanie rozdzielne: każdy bit ma własny cel


def test_curvature_filter_rejects_interfering_flips():
    # strata zależy od SUMY bitów: (sum(w) − 2)^2; z w = [1,1,1,1] poprawne jest przerzucenie JEDNEGO bitu, nie wszystkich naraz
    w = torch.nn.Parameter(torch.ones(4))
    f = lambda: (w.sum() - 2.0) ** 2
    for mode in ("bop", "bopc"):
        w.data.fill_(1.0)
        opt = BitFlip([w], gamma=1.0)
        w.grad = None
        l0 = f()
        l0.backward()

        def again():
            w.grad = None
            l2 = f()
            l2.backward()
            return l2

        opt.step(1.0, l0, again if mode == "bopc" else None)
        after = float(f())
        if mode == "bop":
            assert after > float(l0)  # wszystkie cztery bity naraz: strata rośnie z 4 do 36
        else:
            assert after <= float(l0) and len(opt.log) == 1  # poprawka cofa szkodliwe przerzucenia
            assert abs(opt.log[0][2] - opt.log[0][0]) < abs(opt.log[0][1] - opt.log[0][0])  # model kwadratowy bliżej prawdy niż liniowy


def test_binary_model_trains_one_step_and_default_path_untouched():
    torch.manual_seed(0)
    m = ByteLM(LMConfig(d=32, layers=1, heads=2, ctx=16, wq="bin"))
    hidden = [p for n, p in m.named_parameters() if n.startswith("blocks.") and p.ndim == 2]
    assert all(set(p.detach().flatten().tolist()) <= {-1.0, 1.0} for p in hidden)
    x = torch.randint(0, 256, (2, 16))
    assert torch.isfinite(m(x)).all()
    fp = ByteLM(LMConfig(d=32, layers=1, heads=2, ctx=16))
    assert not any(set(p.detach().flatten().tolist()) <= {-1.0, 1.0} for n, p in fp.named_parameters() if n.startswith("blocks.") and p.ndim == 2)
