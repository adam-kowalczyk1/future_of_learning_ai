"""Kwantyzacja tablic po treningu (bez dotrenowania), na wiersz: 16-bitowa skala dopasowana do błędu
(5 kandydatów) × jednolita siatka 2^b poziomów; b = 1: znak × średnia |w|.
Wzorowane na opisie arXiv 2610.31646 [REPORTED, streszczenie], uproszczone."""
import torch


def quant_rows(w: torch.Tensor, b: int) -> torch.Tensor:
    if b == 1:
        return torch.sign(w) * w.abs().mean(1, keepdim=True)
    lv, mx = 2**b - 1, w.abs().amax(1, keepdim=True).clamp(min=1e-12)
    best, best_err = None, None
    for c in (1.0, 0.8, 0.6, 0.45, 0.3):
        sc = mx * c
        wq = (torch.round((w / sc).clamp(-1, 1) * 0.5 * lv + 0.5 * lv) / lv * 2 - 1) * sc
        err = (wq - w).pow(2).sum(1, keepdim=True)
        if best is None:
            best, best_err = wq, err
        else:
            better = err < best_err
            best, best_err = torch.where(better, wq, best), torch.where(better, err, best_err)
    return best


def table_mbytes(n_tables: int, rows: int, d: int, bits: int) -> float:
    """Pamięć tablic po kwantyzacji: d·bits na wiersz + 16-bitowa skala."""
    return n_tables * (rows + 1) * (d * bits + 16) / 8e6
