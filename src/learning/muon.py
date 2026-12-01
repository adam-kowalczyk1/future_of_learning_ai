"""Muon (MomentUm Orthogonalized by Newton-Schulz) dla macierzy wag ukrytych — implementacja jednourządzeniowa.

Odwzorowana z pobranego źródła KellerJordan/Muon (muon.py, commit f98f1ca) [VERIFIED w tej sesji]:
kwintyczna iteracja Newtona–Schulza o współczynnikach (3,4445; −4,7750; 2,0315), 5 kroków, normalizacja normą
Frobeniusa, pęd z interpolacją (beta 0,95) i krokiem Nesterowa, skalowanie max(1, wiersze/kolumny)^0,5.
Różnica: liczę w float32 (MPS), nie w bfloat16. Wg źródła Muon stosuje się tylko do wag ukrytych; osadzenia,
głowica i wzmocnienia norm zostają przy AdamW.
"""
import torch


def newton_schulz5(G: torch.Tensor, steps: int = 5) -> torch.Tensor:
    """Przybliżona ortogonalizacja: zwraca coś bliskiego U·Vᵀ dla G = U·S·Vᵀ (wartości osobliwe ~0,5–1,5)."""
    a, b, c = 3.4445, -4.7750, 2.0315
    X = G.mT if G.size(-2) > G.size(-1) else G
    X = X / (X.norm(dim=(-2, -1), keepdim=True) + 1e-7)
    for _ in range(steps):
        A = X @ X.mT
        X = a * X + (b * A + c * A @ A) @ X
    return X.mT if G.size(-2) > G.size(-1) else X


class Muon(torch.optim.Optimizer):
    def __init__(self, params, lr=0.02, momentum=0.95, ns_steps=5, weight_decay=0.0):
        super().__init__(list(params), {"lr": lr, "momentum": momentum, "ns_steps": ns_steps, "weight_decay": weight_decay})

    @torch.no_grad()
    def step(self, closure=None):
        for g in self.param_groups:
            for p in g["params"]:
                if p.grad is None:
                    continue
                st = self.state[p]
                if not st:
                    st["m"] = torch.zeros_like(p)
                st["m"].lerp_(p.grad, 1 - g["momentum"])
                upd = newton_schulz5(p.grad.lerp(st["m"], g["momentum"]), g["ns_steps"])
                upd = upd * max(1.0, p.size(-2) / p.size(-1)) ** 0.5
                if g["weight_decay"]:
                    p.mul_(1 - g["lr"] * g["weight_decay"])
                p.add_(upd, alpha=-g["lr"])


def ns_flops(shape, steps: int = 5) -> int:
    """Analityczny koszt ortogonalizacji jednej macierzy (m×n, n ≤ m): na krok X·Xᵀ, A·A i (·)·X."""
    m, n = max(shape), min(shape)
    return steps * (4 * n * n * m + 2 * n**3)
