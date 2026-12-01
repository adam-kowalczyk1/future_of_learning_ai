"""Iteracja 3 (LLM): „uczenie = zliczanie”. Haszowane n-gramy bajtowe ze stałą pamięcią, predykcja bit po bicie.

Ten sam zamrożony ewaluator co lm_bench.py: 6400 okien × 128 bajtów z ostatnich 5% korpusu, kontekst ucięty
do początku okna (jak w Transformerze). Uczenie: jedno przejście po zbiorze treningowym, same inkrementacje liczników.
Bajt = 8 decyzji binarnych (MSB pierwszy); kontekst bitu = hasz(k poprzednich bajtów, prefiks bitów bajtu).
Rozkład jest znormalizowany z konstrukcji (każda decyzja binarna), więc kolizje haszy dodają szum, ale nie
zaniżają bpb. Pamięć: na rząd tablica 2^b × 2 liczników uint16 (n0, n1).
Rekurencja po rzędach: p_k(bit=1) = (n1 + alfa * p_{k-1}) / (n0 + n1 + alfa), p_0 = 0,5.
Uruchamiać z katalogu projektu: python3 experiments/ngram_bench.py
"""
import argparse, json, time
import numpy as np, torch

ap = argparse.ArgumentParser()
ap.add_argument("--orders", default="1,2,3,4,5,6,8,12")
ap.add_argument("--bits", default="15,18,21,24")
ap.add_argument("--out", default="logs/iter03_ngram.json")
a = ap.parse_args()
ORDERS = [int(x) for x in a.orders.split(",") if x]
VAL_CTX, VAL_WINDOWS = 128, 6400
P, MIX, C = np.uint64(0x100000001B3), np.uint64(0x9E3779B97F4A7C15), np.uint64(0xD6E8FEB86659FD93)

data = np.fromfile("data/corpus.bin", dtype=np.uint8)
split = int(len(data) * 0.95)
tune_from = int(split * 0.99)  # ostatni 1% zbioru treningowego służy wyłącznie do wyboru alfa
train, tune, val = data[:tune_from], data[tune_from:split], data[split:]
# dokładnie te same pozycje okien walidacyjnych co w lm_bench.py (torch.Generator seed 1234)
val_pos = torch.randint(0, len(val) - VAL_CTX - 1, (VAL_WINDOWS,), generator=torch.Generator().manual_seed(1234)).numpy()
VW = val[val_pos[:, None] + np.arange(VAL_CTX + 1)]  # (6400, 129): bajt j+1 przewidywany z bajtów 0..j okna
TW = tune[: (len(tune) // 129) * 129].reshape(-1, 129)  # okna strojenia alfa


def ctx_hash(W, k):
    """W: (n, L). Zwraca h (n, L-k): h[:, t] = hasz bajtów W[:, t:t+k] (kontekst celu W[:, t+k])."""
    h = np.zeros((W.shape[0], W.shape[1] - k), dtype=np.uint64)
    for m in range(k):
        h = h * P + W[:, m : W.shape[1] - k + m].astype(np.uint64) + np.uint64(1)
    return h


def slot(h, pre, b):
    return (((h + pre * C) * MIX) >> np.uint64(64 - b)).astype(np.int64)


def build(b):
    tabs, t0 = [], time.time()
    for k in ORDERS:
        h, y = ctx_hash(train[None, :], k)[0], train[k:]
        T, pre = np.zeros(2 << b, dtype=np.int64), np.ones(len(y), dtype=np.uint64)
        for j in range(8):
            bit = (y >> (7 - j)) & 1
            T += np.bincount(slot(h, pre, b) * 2 + bit, minlength=2 << b)
            pre = pre * np.uint64(2) + bit
        tabs.append(np.minimum(T, 65535).astype(np.uint16).reshape(-1, 2))
    return tabs, time.time() - t0


def bpb(tabs, b, W, alpha):
    n, L = W.shape
    hs = [ctx_hash(W, k)[:, : L - k] for k in ORDERS if k <= L - 1]  # cele W[:, k:]
    y, pre, logp = W[:, 1:], np.ones((n, L - 1), dtype=np.uint64), np.zeros((n, L - 1))
    for j in range(8):
        bit = (y >> (7 - j)) & 1
        p1 = np.full((n, L - 1), 0.5)
        for k, T, h in zip(ORDERS, tabs, hs):
            c = T[slot(h, pre[:, k - 1 :], b)].astype(np.float64)
            p1[:, k - 1 :] = (c[..., 1] + alpha * p1[:, k - 1 :]) / (c[..., 0] + c[..., 1] + alpha)
        logp += np.log2(np.where(bit == 1, p1, 1 - p1))
        pre = pre * np.uint64(2) + bit
    return float(-logp.mean())


if __name__ == "__main__":
    assert abs(bpb([], 4, VW[:50], 1.0) - 8.0) < 1e-9  # bez tablic model musi dać dokładnie 8 bitów/bajt
    res = []
    for b in [int(x) for x in a.bits.split(",")]:
        tabs, t_train = build(b)
        alpha = min((0.03, 0.1, 0.25, 0.5, 1, 2, 4), key=lambda al: bpb(tabs, b, TW, al))
        t0 = time.time()
        v = bpb(tabs, b, VW, alpha)
        r = {"bits": b, "mbytes": round(len(ORDERS) * (2 << b) * 2 / 1e6, 3), "alpha": alpha, "val_bpb": round(v, 4),
             "train_s": round(t_train, 1), "eval_s": round(time.time() - t0, 1),
             "train_increments": int(8 * sum(len(train) - k for k in ORDERS)), "lookups_per_byte": 8 * len(ORDERS)}
        res.append(r)
        print("WYNIK", json.dumps(r), flush=True)
        del tabs
    json.dump({"orders": ORDERS, "train_bytes": int(len(train)), "runs": res}, open(a.out, "w"), indent=1)
