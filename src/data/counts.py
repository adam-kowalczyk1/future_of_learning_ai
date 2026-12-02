"""Tablice zliczeń n-gramów: dla każdego rzędu macierz [wiersze + 1, 256] — ile razy po kontekście (haszowany wiersz
z `ngram_index`) wystąpił dany następny bajt. Liczone WYŁĄCZNIE z części treningowej (cel i+1 < split); wiersz
„brak kontekstu” (ostatni) zostaje zerowy. To jeden przebieg po danych: bez gradientu i bez stanu optymalizatora."""
import numpy as np
import torch

from src.data.corpus import Corpus


def build_counts(c: Corpus) -> list[torch.Tensor]:
    data, out = c.full.cpu().numpy(), []
    for k, ix in zip(c.orders, c.ng_idx):
        # konteksty na pozycjach k-1 .. split-2 (pierwsze k-1 pozycji korpusu nie mają pełnego n-gramu), cele na k .. split-1
        flat = ix[k - 1 : c.split - 1].cpu().numpy().astype(np.int64) * 256 + data[k : c.split]
        cnt = np.bincount(flat, minlength=(c.rows + 1) * 256).reshape(c.rows + 1, 256)
        out.append(torch.from_numpy(cnt.astype(np.float32)).to(c.full.device))
    return out


def topk_counts(cnt: torch.Tensor, k: int) -> torch.Tensor:
    """Format oszczędny: k największych zliczeń w wierszu; reszta masy rozłożona równo na pozostałe 256 - k bajtów
    (suma wiersza bez zmian)."""
    v, i = cnt.topk(k, dim=1)
    rest = (cnt.sum(1, keepdim=True) - v.sum(1, keepdim=True)) / (256 - k)
    return rest.expand(-1, 256).clone().scatter_(1, i, v)


def topk_mbytes(n_orders: int, rows: int, k: int) -> float:
    """Pamięć formatu oszczędnego: na wiersz k × (1 B identyfikator + 2 B zliczenie) + 4 B suma wiersza."""
    return n_orders * rows * (3 * k + 4) / 1e6
