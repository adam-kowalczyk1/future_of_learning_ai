"""Ewaluator gramatyczny LLM: BLiMP (pary minimalne, wersja filtrowana BabyLM 2026). ZAMROŻONY od Iteracji 72
(suma kontrolna w src/eval/FROZEN.sha256).

Metryka: dla każdej pary (zdanie poprawne, zdanie niepoprawne) model „zalicza” parę, gdy suma log p(bajt | poprzednie
bajty) po bajtach zdania poprawnego jest ŚCIŚLE większa niż dla niepoprawnego. Oba zdania dostają ten sam stały
prefiks (znak nowej linii) i nic więcej. Wynik główny: średnia trafność po 67 zestawach (makro); 50% = losowo.
Model widzi tylko bajty zdania — pamięci zewnętrzne (zliczenia, czytniki posortowanych kontekstów) nie są obsługiwane.
"""
import glob
import os

import numpy as np
import pyarrow.parquet as pq
import torch
import torch.nn.functional as F

from src.data.corpus import Corpus, ngram_index, windows

PREFIX = b"\n"


def load_blimp(path="data/blimp", per_set=0):
    """Lista (UID, dziedzina, poprawne, niepoprawne) w bajtach; per_set > 0: tylko tyle pierwszych par z każdego zestawu."""
    out = []
    for f in sorted(glob.glob(os.path.join(path, "*.parquet"))):
        rows = pq.read_table(f, columns=["sentence_good", "sentence_bad", "field", "UID"]).to_pylist()
        out += [(r["UID"], r["field"], r["sentence_good"].encode(), r["sentence_bad"].encode()) for r in (rows[:per_set] if per_set else rows)]
    return out


@torch.no_grad()
def sentence_logprob(model, sents, orders=(), rows_log2=16, device="cpu", bs=1024):
    """Suma log-prawdopodobieństw bajtów każdego zdania (tensor CPU) i liczba zdań uciętych do kontekstu modelu.
    Wiersz = prefiks + zdanie + zera; indeksy n-gramów liczone tą samą funkcją co w treningu (n-gram nie wychodzi poza wiersz)."""
    assert not model.cnt and not model.cfg.sorted_k, "BLiMP: tylko model bez pamięci zewnętrznych"
    ctx = model.cfg.ctx
    R = ctx + 1
    arr, L, cut = np.zeros((len(sents), R), dtype=np.uint8), np.zeros(len(sents), dtype=np.int64), 0
    for i, s in enumerate(sents):
        b = PREFIX + s
        cut += len(b) > R
        b = b[:R]
        arr[i, : len(b)], L[i] = np.frombuffer(b, dtype=np.uint8), len(b) - len(PREFIX)
    flat = arr.reshape(-1)
    C = Corpus(torch.from_numpy(flat).to(device), 0, torch.zeros(0), tuple(orders), 1 << rows_log2, [torch.from_numpy(ngram_index(flat, k, rows_log2)).to(device) for k in orders])
    was_training, out = model.training, []
    model.eval()
    for a in range(0, len(sents), bs):
        n = min(bs, len(sents) - a)
        x, y, ng = windows(C, 0, torch.arange(a, a + n, device=C.full.device) * R, ctx)
        lp = F.log_softmax(model(x, ng), -1).gather(-1, y[..., None]).squeeze(-1)
        # pozycja j przewiduje bajt wiersza j + 1; bajty zdania to wiersz[len(PREFIX) .. len(PREFIX) + L)
        j = torch.arange(ctx, device=lp.device)[None]
        m = (j >= len(PREFIX) - 1) & (j < len(PREFIX) - 1 + torch.from_numpy(L[a : a + n]).to(lp.device)[:, None])
        out.append((lp * m).sum(1).cpu().double())
        if lp.device.type == "mps":
            torch.mps.empty_cache()
    model.train(was_training)
    return torch.cat(out), cut


def blimp_accuracy(model, pairs, orders=(), rows_log2=16, device="cpu"):
    """Zwraca słownik: trafność makro po zestawach (wynik główny), mikro, po dziedzinach i po zestawach."""
    lp, cut = sentence_logprob(model, [p[2] for p in pairs] + [p[3] for p in pairs], orders, rows_log2, device)
    ok = (lp[: len(pairs)] > lp[len(pairs) :]).double()
    by_uid, by_field = {}, {}
    for (uid, fld, _, _), o in zip(pairs, ok.tolist()):
        by_uid.setdefault(uid, []).append(o)
    for (uid, fld, _, _) in pairs:
        by_field.setdefault(fld, set()).add(uid)
    acc = {u: sum(v) / len(v) for u, v in by_uid.items()}
    return {"blimp_macro": round(sum(acc.values()) / len(acc), 4), "blimp_micro": round(ok.mean().item(), 4), "n_pairs": len(pairs), "n_sets": len(acc), "truncated": cut,
            "by_field": {f: round(sum(acc[u] for u in us) / len(us), 4) for f, us in sorted(by_field.items())}, "by_uid": {u: round(a, 4) for u, a in sorted(acc.items())}}
