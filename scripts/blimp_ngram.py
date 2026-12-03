"""Klasyczne odniesienie dla BLiMP: słowny model n-gramowy (rzędy 1–5, interpolacja Wittena–Bella) zliczony na tych samych
95% korpusu BabyLM 10 mln słów, na których uczą się sieci. Bez gradientu; czas = zliczanie + ocena.

p_1(w) = (c(w) + 1) / (N + V);  p_n(w | h) = (c(h, w) + T(h) · p_{n−1}(w | h')) / (c(h) + T(h)),  T(h) = liczba różnych następników h;
gdy c(h) = 0, p_n = p_{n−1}. Zdanie = [granica linii] + słowa; słowa małymi literami, znaki interpunkcyjne osobno.
Uruchamiać: .venv/bin/python scripts/blimp_ngram.py  → logs/blimp_ngram.json
"""
import json
import re
import sys
import time

import numpy as np

sys.path.insert(0, ".")
from src.eval.blimp_eval import load_blimp  # noqa: E402

TOK = re.compile(rb"[a-z0-9']+|[^\sa-z0-9']")
P, MIX, N = np.uint64(0x100000001B3), np.uint64(0x9E3779B97F4A7C15), 5


def hashes(ids: np.ndarray, n: int) -> np.ndarray:
    """h[i] = hasz n-gramu ids[i-n+1..i] (dla i < n-1 wartość bez znaczenia — maskowana przez wywołującego)."""
    h = np.zeros(len(ids), dtype=np.uint64)
    for m in range(n):
        h[n - 1 :] = h[n - 1 :] * P + ids[m : len(ids) - n + 1 + m] + np.uint64(1)
    return h * MIX


def lookup(keys: np.ndarray, vals: np.ndarray, q: np.ndarray) -> np.ndarray:
    i = np.searchsorted(keys, q).clip(max=len(keys) - 1)
    return np.where(keys[i] == q, vals[i], 0)


t0 = time.time()
raw = open("data/babylm10m/train.bin", "rb").read()
raw = raw[: int(len(raw) * 0.95)]
vocab, ids = {}, []
for ln in raw.split(b"\n"):
    ids.append(0)  # granica linii
    ids += [vocab.setdefault(w, len(vocab) + 2) for w in TOK.findall(ln.lower())]  # 1 = słowo nieznane (nie występuje w treningu)
ids = np.array(ids, dtype=np.uint64)
V, NTOK = len(vocab) + 2, len(ids)
tab = {}
for n in range(1, N + 1):
    full = hashes(ids, n)[n - 1 :]
    uk, first, cnt = np.unique(full, return_index=True, return_counts=True)
    tab[n] = {"k": uk, "c": cnt}
    if n > 1:  # konteksty: liczność i liczba różnych następników
        ctx = hashes(ids, n - 1)[n - 2 : -1]
        ck, cc = np.unique(ctx, return_counts=True)
        tk, tt = np.unique(ctx[first], return_counts=True)
        tab[n] |= {"ck": ck, "cc": cc, "tk": tk, "tt": tt}
count_s = time.time() - t0

pairs = load_blimp("data/blimp")
sents = [p[2] for p in pairs] + [p[3] for p in pairs]
flat, start = [], []
for s in sents:
    start.append(len(flat))
    flat += [0] + [vocab.get(w, 1) for w in TOK.findall(s.lower())]
start.append(len(flat))
flat, start = np.array(flat, dtype=np.uint64), np.array(start)
sid = np.repeat(np.arange(len(sents)), np.diff(start))
off = np.arange(len(flat)) - start[sid]  # pozycja w zdaniu; 0 = granica (nie jest oceniana)
p = (lookup(tab[1]["k"], tab[1]["c"], hashes(flat, 1)) + 1.0) / (NTOK + V)
res = {}
for n in range(1, N + 1):
    if n > 1:
        ok = off >= n - 1  # n-gram mieści się w zdaniu (z granicą na początku)
        full, ctx = hashes(flat, n), np.roll(hashes(flat, n - 1), 1)
        c, ch, th = lookup(tab[n]["k"], tab[n]["c"], full), lookup(tab[n]["ck"], tab[n]["cc"], ctx), lookup(tab[n]["tk"], tab[n]["tt"], ctx)
        seen = ok & (ch > 0)
        p = np.where(seen, (c + th * p) / np.maximum(ch + th, 1), p)
    lp = np.bincount(sid, weights=np.where(off > 0, np.log(p), 0.0), minlength=len(sents))
    okp = lp[: len(pairs)] > lp[len(pairs) :]
    by = {}
    for (uid, _, _, _), o in zip(pairs, okp):
        by.setdefault(uid, []).append(o)
    res[n] = {"blimp_macro": round(float(np.mean([np.mean(v) for v in by.values()])), 4), "blimp_micro": round(float(okp.mean()), 4)}
    print(f"rząd ≤ {n}: makro {res[n]['blimp_macro']} mikro {res[n]['blimp_micro']}", flush=True)
unk = float((flat == 1).mean())
out = {"orders": res, "vocab": V, "train_tokens": NTOK, "count_s": round(count_s, 1), "total_s": round(time.time() - t0, 1), "unk_frac_in_blimp": round(unk, 5), "n_pairs": len(pairs)}
json.dump(out, open("logs/blimp_ngram.json", "w"), indent=1)
print("WYNIK", json.dumps({k: v for k, v in out.items() if k != "orders"}))
