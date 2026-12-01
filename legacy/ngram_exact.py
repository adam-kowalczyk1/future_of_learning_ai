"""Iteracja 4 (LLM): „uczenie = zliczanie”, wersja z DOKŁADNYMI licznikami (bez mieszania kolizji).

Różnica względem ngram_bench.py (odrzucony): kontekst jest weryfikowany (klucz 64-bit), nieznany kontekst
oddaje całą masę niższemu rzędowi zamiast czytać cudze liczniki. Model bajtowy, interpolowane odejmowanie
bezwzględne (absolute discounting):
  p_k(y|ctx) = max(c(ctx,y) - D, 0) / c(ctx) + D * N1+(ctx) / c(ctx) * p_{k-1}(y|ctx'),  p_0 = 1/256,
  kontekst niewidziany: p_k = p_{k-1}. Rozkład sumuje się do 1 z konstrukcji (test w __main__).
Pamięć: próg --min_count przycina pary (kontekst, bajt) o małej liczności; liczę 11 bajtów na parę
(klucz 8 B + licznik 2 B + 1 B udziału w rekordzie kontekstu) — tablica haszująca z weryfikacją.
Ten sam zamrożony ewaluator co lm_bench.py. Uruchamiać z katalogu projektu.
"""
import argparse, json, time
import numpy as np, torch

ap = argparse.ArgumentParser()
ap.add_argument("--orders", default="1,2,3,4,5,6,8,12")
ap.add_argument("--min_counts", default="1,2,4,16,64,256")
ap.add_argument("--out", default="logs/iter04_ngram_exact.json")
a = ap.parse_args()
ORDERS = [int(x) for x in a.orders.split(",") if x]
VAL_CTX, VAL_WINDOWS = 128, 6400
P = np.uint64(0x100000001B3)

data = np.fromfile("data/corpus.bin", dtype=np.uint8)
split = int(len(data) * 0.95)
tune_from = int(split * 0.99)  # ostatni 1% zbioru treningowego: wyłącznie wybór D
train, tune, val = data[:tune_from], data[tune_from:split], data[split:]
val_pos = torch.randint(0, len(val) - VAL_CTX - 1, (VAL_WINDOWS,), generator=torch.Generator().manual_seed(1234)).numpy()
VW = val[val_pos[:, None] + np.arange(VAL_CTX + 1)]
TW = tune[: (len(tune) // 129) * 129].reshape(-1, 129)


def ctx_hash(W, k):
    """h[:, t] = hasz bajtów W[:, t:t+k] (kontekst celu W[:, t+k]); FNV-podobny, 64 bity."""
    h = np.full((W.shape[0], W.shape[1] - k), 0xCBF29CE484222325, dtype=np.uint64)
    for m in range(k):
        h = (h ^ W[:, m : W.shape[1] - k + m].astype(np.uint64)) * P
    return h


def pair_key(h, y):
    return (h ^ (y.astype(np.uint64) + np.uint64(0x9E3779B97F4A7C15))) * P


def build(min_count):
    """Zwraca listę rzędów: (klucze par, liczniki par, klucze kontekstów, suma c, N1+) po przycięciu par < min_count."""
    tabs, n_pairs, t0 = [], 0, time.time()
    for k in ORDERS:
        h, y = ctx_hash(train[None, :], k)[0], train[k:]
        pk, inv_first, pc = np.unique(pair_key(h, y), return_index=True, return_counts=True)
        keep = pc >= min_count
        pk, pc, ctx_of_pair = pk[keep], pc[keep], h[inv_first[keep]]
        ck, inv = np.unique(ctx_of_pair, return_inverse=True)
        tabs.append((pk, pc.astype(np.float64), ck, np.bincount(inv, weights=pc, minlength=len(ck)), np.bincount(inv, minlength=len(ck)).astype(np.float64)))
        n_pairs += len(pk)
    return tabs, n_pairs, time.time() - t0


def lookup(keys, vals, q):
    i = np.minimum(np.searchsorted(keys, q), len(keys) - 1)
    return np.where(keys[i] == q, vals[i], 0.0)


def probs(tabs, W, D):
    """p[:, j] = prawdopodobieństwo celu W[:, j+1] przy kontekście uciętym do początku okna."""
    n, L = W.shape
    p = np.full((n, L - 1), 1 / 256)
    for k, (pk, pc, ck, cs, n1) in zip(ORDERS, tabs):
        if k > L - 1 or len(pk) == 0:
            continue
        h = ctx_hash(W, k)[:, : L - k]
        c_ctx, c_n1, c_pair = lookup(ck, cs, h), lookup(ck, n1, h), lookup(pk, pc, pair_key(h, W[:, k:]))
        seen = c_ctx > 0
        cc = np.where(seen, c_ctx, 1.0)
        p[:, k - 1 :] = np.where(seen, np.maximum(c_pair - D, 0) / cc + D * c_n1 / cc * p[:, k - 1 :], p[:, k - 1 :])
    return p


def bpb(tabs, W, D):
    return float(-np.log2(probs(tabs, W, D)).mean())


if __name__ == "__main__":
    # test normalizacji na pełnym modelu z małą liczbą rzędów: suma po 256 bajtach = 1
    _orders, ORDERS = ORDERS, [1, 2, 3]
    t3, _, _ = build(2)
    ctxs = VW[:40, :4].copy()
    tot = np.zeros(40)
    for byte in range(256):
        ctxs[:, 3] = byte
        tot += probs(t3, ctxs, 0.7)[:, 2]
    assert abs(tot - 1).max() < 1e-9, tot
    ORDERS = _orders
    res = []
    for mc in [int(x) for x in a.min_counts.split(",")]:
        tabs, n_pairs, t_train = build(mc)
        D = min((0.3, 0.5, 0.7, 0.85, 0.95), key=lambda d: bpb(tabs, TW, d))
        t0 = time.time()
        v = bpb(tabs, VW, D)
        r = {"min_count": mc, "pairs": int(n_pairs), "mbytes": round(n_pairs * 11 / 1e6, 2), "D": D, "val_bpb": round(v, 4),
             "train_s": round(t_train, 1), "eval_s": round(time.time() - t0, 1), "lookups_per_byte": 3 * len(ORDERS)}
        res.append(r)
        print("WYNIK", json.dumps(r), flush=True)
        del tabs
    json.dump({"orders": ORDERS, "train_bytes": int(len(train)), "runs": res}, open(a.out, "w"), indent=1)
