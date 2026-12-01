"""ZAMROŻONE rozszerzenie ewaluatora LLM (dodane po audycie Iteracji 11): wynik osobno na oknach „nowych”.

Okno walidacyjne (128 B) jest „nowe”, jeśli żaden z jego rozłącznych fragmentów po `chunk` bajtów nie występuje
dosłownie w zbiorze treningowym. Powód: podział korpusu po bajtach zostawia w walidacji powtórzenia tekstu
treningowego (strony man: 30,9% okien), które nagradzają samo zapamiętywanie.
"""
import math

import numpy as np
import torch
import torch.nn.functional as F

from src.data.corpus import VAL_CTX, VAL_WINDOWS, Corpus, windows

_P = np.uint64(0x100000001B3)


def chunk_hashes(x: np.ndarray, L: int) -> np.ndarray:
    """h[i] = 64-bitowy hasz wielomianowy bajtów x[i:i+L]."""
    h = np.zeros(len(x) - L + 1, dtype=np.uint64)
    for m in range(L):
        h = h * _P + x[m : len(x) - L + 1 + m].astype(np.uint64) + np.uint64(1)
    return h


def rows_hash(W: np.ndarray) -> np.ndarray:
    """Ten sam hasz co chunk_hashes, dla każdego wiersza macierzy (n, L)."""
    h = np.zeros(len(W), dtype=np.uint64)
    for m in range(W.shape[1]):
        h = h * _P + W[:, m].astype(np.uint64) + np.uint64(1)
    return h


def repeat_hits(corpus: Corpus, chunk: int = 32) -> np.ndarray:
    """(okna, fragmenty) bool: czy dany rozłączny fragment okna występuje dosłownie w zbiorze treningowym."""
    data = corpus.full.cpu().numpy()
    seen = np.unique(chunk_hashes(data[: corpus.split], chunk))
    W = data[(corpus.split + corpus.val_pos.cpu().numpy())[:, None] + np.arange(VAL_CTX)]
    hw = np.stack([rows_hash(W[:, s : s + chunk]) for s in range(0, VAL_CTX - chunk + 1, chunk)], 1)
    return seen[np.minimum(np.searchsorted(seen, hw), len(seen) - 1)] == hw


def novel_mask(corpus: Corpus, chunk: int = 32) -> np.ndarray:
    return ~repeat_hits(corpus, chunk).any(1)


@torch.no_grad()
def val_bpb_by_novelty(model, corpus: Corpus, novel: np.ndarray) -> dict:
    was_training = model.training
    model.eval()
    per = []
    for i in range(0, VAL_WINDOWS, 400):
        x, y, ng = windows(corpus, corpus.split, corpus.val_pos[i : i + 400], VAL_CTX)
        per.append(F.cross_entropy(model(x, ng).view(-1, 256), y.reshape(-1), reduction="none").view(-1, VAL_CTX).mean(1).cpu())
    model.train(was_training)
    bpb = torch.cat(per).numpy() / math.log(2)
    return {"all": round(float(bpb.mean()), 4), "novel": round(float(bpb[novel].mean()), 4), "repeated": round(float(bpb[~novel].mean()), 4) if (~novel).any() else None,
            "n_novel": int(novel.sum())}
