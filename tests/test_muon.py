import torch

from src.learning.muon import Muon, newton_schulz5, ns_flops


def test_newton_schulz_pushes_singular_values_towards_one():
    """Pięć kroków podnosi wartości osobliwe w okolice 1; bardzo małe (stosunek < ~1e-2) zostają niedociągnięte."""
    torch.manual_seed(0)
    for shape in ((384, 96), (96, 384)):  # macierze gaussowskie prostokątne: uwarunkowanie rzędu 3
        sv = torch.linalg.svdvals(newton_schulz5(torch.randn(shape)))
        assert sv.min() > 0.3 and sv.max() < 1.6, (shape, sv.min().item(), sv.max().item())
    sv = torch.linalg.svdvals(newton_schulz5(torch.randn(96, 96)))  # kwadratowa: ogon małych wartości zostaje
    assert 0.6 < sv.median() < 1.3 and sv.max() < 1.6


def test_newton_schulz_keeps_singular_vectors():
    torch.manual_seed(1)
    G = torch.randn(64, 32)
    U, _, Vh = torch.linalg.svd(G, full_matrices=False)
    X = newton_schulz5(G)
    assert (X - U @ Vh).norm() / (U @ Vh).norm() < 0.6  # kierunek zgodny z U·Vᵀ (wartości osobliwe ~0,5–1,5, nie dokładnie 1)
    assert torch.trace(X.T @ (U @ Vh)) / 32 > 0.8


def test_muon_step_is_scale_invariant_and_reduces_loss():
    torch.manual_seed(2)
    W = torch.nn.Parameter(torch.randn(48, 24))
    T = torch.randn(48, 24)
    opt = Muon([W], lr=0.05)
    losses = []
    for _ in range(60):
        loss = (W - T).pow(2).mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
        losses.append(loss.item())
    assert losses[-1] < 0.6 * losses[0] and all(x > y for x, y in zip(losses[:20], losses[1:21]))  # stały krok w normie spektralnej
    a = newton_schulz5(torch.ones(4, 4) + torch.eye(4))
    b = newton_schulz5(1000 * (torch.ones(4, 4) + torch.eye(4)))
    assert torch.allclose(a, b, atol=1e-4)  # aktualizacja nie zależy od skali gradientu


def test_ns_flops_formula():
    assert ns_flops((384, 96)) == 5 * (4 * 96 * 96 * 384 + 2 * 96**3)
