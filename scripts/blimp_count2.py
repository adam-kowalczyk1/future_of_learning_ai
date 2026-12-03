"""Zliczanie rozszerzone (Iteracja 80): mieszanka modeli klasowych o kilku ziarnistościach + cechy NIELOKALNE w obrębie zdania.

Podstawa: p_k(słowo | kontekst) = p(klasa_k | klasy 4 poprzednich słów) · p(słowo | klasa_k) dla k ∈ {32, 128, 512} (jak w Iteracji 74);
mieszanka = suma ważona tych prawdopodobieństw (nadal poprawny model prawdopodobieństwa).
Cechy nielokalne (klasy o ziarnistości 128): klasa pierwszego tokenu zdania oraz zbiór klas, które wystąpiły w zdaniu co najmniej
5 pozycji wcześniej. Dla tokenu klasy c dodawane są log-ilorazy log P(cecha | c) / P(cecha) z wagą λ (naiwny Bayes) —
wynik zdania przestaje być wtedy prawdopodobieństwem (ocena nienormalizowana).
Wybór ustawień na parach parzystych, wynik na nieparzystych. Uruchamiać: .venv/bin/python scripts/blimp_count2.py → logs/blimp_count2.json
"""
import itertools
import json
import sys
import time

import numpy as np

sys.path.insert(0, ".")
from src.data.ngram_count import build, line_features, prob  # noqa: E402
from src.data.words import WordKeys, tokenize  # noqa: E402
from src.eval.blimp_eval import load_blimp  # noqa: E402

t0 = time.time()
raw = np.fromfile("data/babylm10m/train.bin", dtype=np.uint8)
raw = raw[: int(len(raw) * 0.95)]
pairs = load_blimp("data/blimp")
sents = [p[2] for p in pairs] + [p[3] for p in pairs]
PAD = b"\n\n\n\n"
qbytes = np.frombuffer(b"".join(PAD + s + PAD for s in sents), dtype=np.uint8)
ntok = np.array([len(tokenize(np.frombuffer(s, dtype=np.uint8))[0]) for s in sents])
sid = np.repeat(np.arange(len(sents)), ntok + 8)
off = np.arange(len(sid)) - np.concatenate([[0], np.cumsum(ntok + 8)[:-1]])[sid]
scored = (off >= 4) & (off <= 4 + ntok[sid])
uid = np.array([p[0] for p in pairs])
uids = sorted(set(uid.tolist()))
half = np.arange(len(pairs)) % 2
hard = np.isin(uids, json.load(open("logs/blimp_diag.json"))["hard_sets"])  # 17 zestawów trudnych z Iteracji 79
tot = lambda v: np.bincount(sid, weights=np.where(scored, v, 0.0), minlength=len(sents))


def accuracy(lp):
    ok = lp[: len(pairs)] > lp[len(pairs) :]
    per = {n: np.array([ok[(uid == u) & m].mean() for u in uids]) * 100 for n, m in (("dev", half == 0), ("test", half == 1), ("full", half >= 0))}
    return {"dev": round(float(per["dev"].mean()), 2), "test": round(float(per["test"].mean()), 2), "full": round(float(per["full"].mean()), 2),
            "hard": round(float(per["full"][hard].mean()), 2), "rest": round(float(per["full"][~hard].mean()), 2)}


_, h, _ = tokenize(raw)
_, hq, _ = tokenize(qbytes)
P, wks = {}, {}
for k in (32, 128, 512):
    wk = wks[k] = WordKeys(raw, k)
    ids, q = wk.ids(h), wk.ids(hq)
    V, N = len(wk.uh) + 1, len(ids)
    cls, qc = wk.cls[ids], wk.cls[q]
    cw, cc = np.bincount(ids, minlength=V + 1), np.bincount(cls, minlength=k + 1)
    P[k] = prob(build(cls), qc, N, k + 1) * np.where(q > 0, cw[q] / np.maximum(cc[qc], 1), 1.0 / V)
    print(f"k = {k}:", accuracy(tot(np.log(P[k]))), f"{time.time() - t0:.0f} s", flush=True)
res = {}
for w in [(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 1), (1, 1, 0), (0, 1, 1), (1, 0, 1), (1, 2, 2), (2, 2, 1)]:
    res[f"mix{w}"] = (accuracy(tot(np.log(sum(a * P[k] for a, k in zip(w, (32, 128, 512))) / sum(w)))), w)
best_mix = max(res, key=lambda n: res[n][0]["dev"])
print("mieszanki:", {n: (r[0]["dev"], r[0]["test"], r[0]["hard"]) for n, r in res.items()}, "| wybrana:", best_mix, flush=True)
wb = res[best_mix][1]
base = tot(np.log(sum(a * P[k] for a, k in zip(wb, (32, 128, 512))) / sum(wb)))

# cechy nielokalne na klasach o ziarnistości 128
K, wk = 128, wks[128]
ids, q = wk.ids(h), wk.ids(hq)
cls, qc = wk.cls[ids], wk.cls[q]
nl = int(wk.ids(tokenize(np.frombuffer(b"\n", dtype=np.uint8))[1])[0])
nc = np.bincount(cls, minlength=K + 1).astype(np.float64)
first, seen = line_features(cls, ids == nl, K)
qfirst, qseen = line_features(qc, q == nl, K)
A = 1.0  # wygładzanie
nf = np.bincount(first * (K + 1) + cls, minlength=(K + 1) ** 2).reshape(K + 1, K + 1).astype(np.float64)  # [cecha, klasa]
lf = np.log((nf + A) / (nc[None] + A * (K + 1))) - np.log((nf.sum(1, keepdims=True) + A) / (len(cls) + A * (K + 1)))
adj_first = lf[qfirst, qc]
adj_bag = np.zeros(len(qc))
for (X, m), (_, mq) in zip(seen(), qseen()):
    n1 = np.bincount(cls[m], minlength=K + 1).astype(np.float64)
    p1c, p1 = (n1 + A) / (nc + 2 * A), (n1.sum() + A) / (len(cls) + 2 * A)
    adj_bag += np.where(mq, np.log(p1c / p1)[qc], np.log((1 - p1c) / (1 - p1))[qc])
print(f"cechy nielokalne policzone: {time.time() - t0:.0f} s", flush=True)
grid = {}
for lf_, lb in itertools.product((0.0, 0.1, 0.3, 1.0), (0.0, 0.03, 0.1, 0.3, 1.0)):
    grid[f"first{lf_}_bag{lb}"] = accuracy(base + tot(lf_ * adj_first + lb * adj_bag))
best = max(grid, key=lambda n: grid[n]["dev"])
for n, r in grid.items():
    print(n, r, flush=True)
out = {"single": {k: accuracy(tot(np.log(P[k]))) for k in P}, "mixtures": {n: r[0] for n, r in res.items()}, "mixture_selected_on_dev": best_mix,
       "nonlocal_grid": grid, "selected_on_dev": best, "selected": grid[best], "total_s": round(time.time() - t0, 1)}
json.dump(out, open("logs/blimp_count2.json", "w"), indent=1)
print("WYNIK", json.dumps({k: out[k] for k in ("mixture_selected_on_dev", "selected_on_dev", "selected", "total_s")}))
