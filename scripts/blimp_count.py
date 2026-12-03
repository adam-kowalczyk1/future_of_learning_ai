"""Gramatyka z samego zliczania (Iteracja 74): słowne i KLASOWE modele n-gramowe, przyczynowe i dwustronne, oceniane na BLiMP.

Wszystko liczone na tych samych 95% korpusu BabyLM co sieci; zero gradientu. Tokeny i klasy: src/data/words.py.
Łańcuch poziomów z interpolacją Wittena–Bella: p_L(w | kontekst_L) = (c(kontekst, w) + T(kontekst) · p_{L−1}) / (c(kontekst) + T(kontekst)).
  przyczynowy:  (), (−1), (−2,−1), (−3,−2,−1), (−4,…,−1)
  dwustronny:   (), (−1), (−1,+1), (−2,−1,+1), (−2,−1,+1,+2)   → ocena zdania = suma log p(słowo | sąsiedzi z obu stron)
Model klasowy: p(w | kontekst) = p(klasa(w) | klasy kontekstu) · p(w | klasa(w)). Mieszanka: λ · słowny + (1 − λ) · klasowy.
Pary BLiMP dzielone w każdym zestawie na część do wyboru ustawień (parzyste) i testową (nieparzyste).
Uruchamiać: .venv/bin/python scripts/blimp_count.py → logs/blimp_count.json
"""
import json
import sys
import time

import numpy as np

sys.path.insert(0, ".")
from src.data.words import WordKeys, tokenize  # noqa: E402
from src.eval.blimp_eval import load_blimp  # noqa: E402

P, MIX = np.uint64(0x100000001B3), np.uint64(0x9E3779B97F4A7C15)
CHAINS = {"c": [(), (-1,), (-2, -1), (-3, -2, -1), (-4, -3, -2, -1)], "b": [(), (-1,), (-1, 1), (-2, -1, 1), (-2, -1, 1, 2)]}


def hkey(cols):
    h = np.zeros(len(cols[0]), dtype=np.uint64)
    for c in cols:
        h = h * P + c.astype(np.uint64) + np.uint64(1)
    return h * MIX


def shifted(seq, o):
    out = np.zeros_like(seq)
    if o < 0:
        out[-o:] = seq[:o]
    elif o > 0:
        out[:-o] = seq[o:]
    return out


def lookup(keys, vals, q):
    i = np.searchsorted(keys, q).clip(max=len(keys) - 1)
    return np.where(keys[i] == q, vals[i], 0)


def build(seq, chain):
    tabs = []
    for offs in chain:
        ctx = hkey([shifted(seq, o) for o in offs]) if offs else np.zeros(len(seq), dtype=np.uint64)
        uk, first, cnt = np.unique(hkey([ctx, seq]), return_index=True, return_counts=True)
        t = {"k": uk, "c": cnt}
        if offs:
            t["ck"], t["cc"] = np.unique(ctx, return_counts=True)
            t["tk"], t["tt"] = np.unique(ctx[first], return_counts=True)
        tabs.append(t)
    return tabs


def prob(tabs, chain, q, n_train, n_types):
    p = (lookup(tabs[0]["k"], tabs[0]["c"], hkey([np.zeros(len(q), dtype=np.uint64), q])) + 1.0) / (n_train + n_types)
    for offs, t in zip(chain[1:], tabs[1:]):
        ctx = hkey([shifted(q, o) for o in offs])
        c, ch, th = lookup(t["k"], t["c"], hkey([ctx, q])), lookup(t["ck"], t["cc"], ctx), lookup(t["tk"], t["tt"], ctx)
        p = np.where(ch > 0, (c + th * p) / np.maximum(ch + th, 1), p)
    return p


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
scored = (off >= 4) & (off <= 4 + ntok[sid])  # tokeny zdania + jeden znak końca linii
half = np.arange(len(pairs)) % 2  # 0 = wybór ustawień, 1 = test (kolejność par w zestawie)
uid = np.array([p[0] for p in pairs])
uids = sorted(set(uid.tolist()))


def accuracy(lp):
    ok = lp[: len(pairs)] > lp[len(pairs) :]
    r = {}
    for name, m in (("dev", half == 0), ("test", half == 1), ("full", half >= 0)):
        r[name] = round(float(np.mean([ok[(uid == u) & m].mean() for u in uids])) * 100, 2)
    return r


DUMP = len(sys.argv) > 1 and sys.argv[1] == "dump"  # tylko wybrany model (klasowy przyczynowy, 512 klas): wyniki zdań do pliku (Iteracja 78)
res, logp = {}, {}
for k in ((512,) if DUMP else (128, 512)):
    wk = WordKeys(raw, k)
    _, h, _ = tokenize(raw)
    ids = wk.ids(h)
    _, hq, _ = tokenize(qbytes)
    q = wk.ids(hq)
    assert len(q) == len(sid), (len(q), len(sid))
    V, N = len(wk.uh) + 1, len(ids)
    cls, qc = wk.cls[ids], wk.cls[q]
    cw, cc = np.bincount(ids, minlength=V + 1), np.bincount(cls, minlength=k + 1)
    pwc = np.where(q > 0, cw[q] / np.maximum(cc[qc], 1), 1.0 / V)  # p(słowo | klasa); słowo nieznane: stała
    for ch in (("c",) if DUMP else ("c", "b")):
        if ("W" + ch) not in logp and not DUMP:
            logp["W" + ch] = prob(build(ids, CHAINS[ch]), CHAINS[ch], q, N, V)
            res["W" + ch] = accuracy(np.bincount(sid, weights=np.where(scored, np.log(logp["W" + ch]), 0.0), minlength=len(sents)))
            print("W" + ch, res["W" + ch], f"{time.time() - t0:.0f} s", flush=True)
        pcl = prob(build(cls, CHAINS[ch]), CHAINS[ch], qc, N, k + 1)
        pc = pcl * pwc
        lp_c = np.bincount(sid, weights=np.where(scored, np.log(pc), 0.0), minlength=len(sents))
        res[f"C{ch}{k}"] = accuracy(lp_c)
        print(f"C{ch}{k}", res[f"C{ch}{k}"], f"{time.time() - t0:.0f} s", flush=True)
        if DUMP:
            np.save("logs/blimp_count_lp_Cc512.npy", lp_c)
            tot = lambda v: np.bincount(sid, weights=np.where(scored, v, 0.0), minlength=len(sents))  # składniki wyniku zdania (Iteracja 79)
            np.savez("logs/blimp_count_parts_Cc512.npz", lp=lp_c, cls=tot(np.log(pcl)), lex=tot(np.log(pwc)), uni=tot(np.log((cw[q] + 1.0) / (N + V))), ntok=tot(np.ones(len(q))))
            print("zapisano logs/blimp_count_lp_Cc512.npy;", res[f"C{ch}{k}"], f"{time.time() - t0:.0f} s")
            sys.exit(0)
        for lam in (0.25, 0.5, 0.75):
            pm = lam * logp["W" + ch] + (1 - lam) * pc
            res[f"W{ch}+C{ch}{k}@{lam}"] = accuracy(np.bincount(sid, weights=np.where(scored, np.log(pm), 0.0), minlength=len(sents)))
            print(f"W{ch}+C{ch}{k}@{lam}", res[f"W{ch}+C{ch}{k}@{lam}"], flush=True)
best = max(res, key=lambda n: res[n]["dev"])
out = {"results": res, "selected_on_dev": best, "selected": res[best], "total_s": round(time.time() - t0, 1), "n_pairs": len(pairs)}
json.dump(out, open("logs/blimp_count.json", "w"), indent=1)
print("WYNIK", json.dumps({k: v for k, v in out.items() if k != "results"}))
