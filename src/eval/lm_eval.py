"""ZAMROŻONY ewaluator LLM. Nie edytować: sumy kontrolne w src/eval/FROZEN.sha256 (tests/test_eval_frozen.py).

Metryka: val bpb (bity na bajt) na 6400 stałych oknach × 128 bajtów z ostatnich 5% korpusu; kontekst
każdej pozycji jest ucięty do początku okna (model nie widzi niczego spoza 128 bajtów).
"""
import math

import torch
import torch.nn.functional as F

from src.data.corpus import VAL_CTX, VAL_WINDOWS, Corpus, windows


@torch.no_grad()
def val_bpb(model, corpus: Corpus) -> float:
    was_training = model.training
    model.eval()
    tot = 0.0
    for i in range(0, VAL_WINDOWS, 400):
        x, y, ng = windows(corpus, corpus.split, corpus.val_pos[i : i + 400], VAL_CTX)
        tot += F.cross_entropy(model(x, ng).view(-1, 256), y.reshape(-1), reduction="sum").item()
    model.train(was_training)
    return tot / (VAL_WINDOWS * VAL_CTX) / math.log(2)
