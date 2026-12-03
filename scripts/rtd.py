"""Dyskryminator podmienionych słów z generatorem ZLICZENIOWYM na klasach (Iteracja 77).

Sygnał uczący: w oknie tokenów część pozycji dostaje podróbkę — słowo, które w treningu stało między takimi samymi klasami
sąsiadów (src.data.words.ContextSampler; zero parametrów). Sieć dwustronna na poziomie słów ocenia dla KAŻDEJ pozycji, czy
słowo jest oryginalne. Wyjście = jedna liczba na pozycję (bez warstwy wyjściowej po słowniku).
Ocena BLiMP: wynik zdania = suma log p(„oryginalne”) po jego tokenach; para zaliczona, gdy zdanie poprawne ma wynik ściśle
wyższy (ta sama reguła i te same pary co w src/eval/blimp_eval.py; pary parzyste = wybór ustawień, nieparzyste = test).
Budżet: --total_s to czas ŁĄCZNY; od czasu treningu odejmowane jest przygotowanie (klasy z cls254_meta.npz + tokeny + generator).
Użycie: .venv/bin/python scripts/rtd.py --name r77_x --seed 0 --total_s 103.9
"""
import argparse
import json
import math
import sys
import time

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

sys.path.insert(0, ".")
from src.data.words import ContextSampler, tokenize  # noqa: E402
from src.eval.blimp_eval import load_blimp  # noqa: E402
from src.learning.muon import Muon  # noqa: E402
from src.models.lm import RMSNorm  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--name", required=True)
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--total_s", type=float, default=103.9)
ap.add_argument("--d", type=int, default=96)
ap.add_argument("--layers", type=int, default=4)
ap.add_argument("--heads", type=int, default=4)
ap.add_argument("--ctx", type=int, default=64)
ap.add_argument("--bs", type=int, default=256)
ap.add_argument("--lr", type=float, default=0.016)
ap.add_argument("--muon_lr", type=float, default=0.04)
ap.add_argument("--p", type=float, default=0.15, help="ułamek pozycji z podróbką")
ap.add_argument("--gen", choices=["cls", "unigram"], default="cls", help="unigram = kontrola: podróbka losowana z częstości słów, bez kontekstu")
ap.add_argument("--max_steps", type=int, default=0, help="> 0: próba dymna")
ap.add_argument("--blimp", default="data/blimp")
ap.add_argument("--blimp_per_set", type=int, default=0)
ap.add_argument("--dump", type=int, default=0, help="1 = zapisz wyniki zdań (poprawne, potem niepoprawne) do logs/<name>_scores.npy (Iteracja 78)")
ap.add_argument("--device", default="mps")
a = ap.parse_args()
torch.manual_seed(a.seed)
dev = torch.device(a.device)


class Blk(nn.Module):
    def __init__(s, d, heads):
        super().__init__()
        s.h, s.n1, s.n2 = heads, RMSNorm(d), RMSNorm(d)
        s.qkv, s.proj = nn.Linear(d, 3 * d, bias=False), nn.Linear(d, d, bias=False)
        s.fc1, s.fc2 = nn.Linear(d, 4 * d, bias=False), nn.Linear(4 * d, d, bias=False)

    def forward(s, x):
        B, T, D = x.shape
        q, k, v = s.qkv(s.n1(x)).view(B, T, 3, s.h, D // s.h).permute(2, 0, 3, 1, 4)
        x = x + s.proj(F.scaled_dot_product_attention(q, k, v).transpose(1, 2).reshape(B, T, D))  # uwaga dwustronna
        return x + s.fc2(F.gelu(s.fc1(s.n2(x))))


class Enc(nn.Module):
    def __init__(s, V, d, layers, heads, ctx):
        super().__init__()
        s.we, s.ce, s.pe = nn.Embedding(V + 1, d), nn.Embedding(256, d), nn.Embedding(ctx, d)
        s.blocks = nn.ModuleList(Blk(d, heads) for _ in range(layers))
        s.nf, s.out = RMSNorm(d), nn.Linear(d, 1)

    def forward(s, w, c):
        h = s.we(w) + s.ce(c) + s.pe(torch.arange(w.shape[1], device=w.device))
        for b in s.blocks:
            h = b(h)
        return s.out(s.nf(h)).squeeze(-1)  # logit „podmienione”


# --- przygotowanie (liczone do budżetu): tokeny, klasy, generator
t0 = time.perf_counter()
meta = np.load("data/babylm10m/cls254_meta.npz")
uh, vcls, nl = meta["uh"], meta["cls"].astype(np.int64), int(meta["eos"])
raw = np.fromfile("data/babylm10m/train.bin", dtype=np.uint8)
start, h, _ = tokenize(raw)
i_ = np.searchsorted(uh, h).clip(max=len(uh) - 1)
ids = np.where(uh[i_] == h, i_ + 1, 0)[start < int(len(raw) * 0.95)]
gen = ContextSampler(ids, vcls[ids], dev)
ids_t, cls_of = torch.from_numpy(ids).to(dev), torch.from_numpy(vcls).to(dev)
V, N = len(uh), len(ids)
prep_s = float(meta["prep_s"]) + time.perf_counter() - t0
budget = max(a.total_s - prep_s, 1.0)
print(f"{a.name}: tokenów {N}, słownik {V}, przygotowanie {prep_s:.1f} s (w tym klasy {float(meta['prep_s']):.1f} s), budżet treningu {budget:.1f} s", flush=True)

m = Enc(V, a.d, a.layers, a.heads, a.ctx).to(dev)
hidden = [p for n, p in m.named_parameters() if n.startswith("blocks.") and p.ndim == 2]
rest = [p for p in m.parameters() if all(p is not q for q in hidden)]
opts = [torch.optim.AdamW(rest, lr=a.lr, betas=(0.9, 0.95), weight_decay=0.0), Muon(hidden, lr=a.muon_lr)]
base = [a.lr, a.muon_lr]
ar = torch.arange(a.ctx, device=dev)
t_train, step, ema = 0.0, 0, None
while t_train < budget and not (a.max_steps and step >= a.max_steps):
    t1 = time.perf_counter()
    prog = min(t_train / budget, 1.0)
    f = min(1.0, (step + 1) / 100) * (0.1 + 0.45 * (1 + math.cos(math.pi * prog)))
    for o, b in zip(opts, base):
        for g in o.param_groups:
            g["lr"] = b * f
    idx = torch.randint(1, N - a.ctx - 1, (a.bs,), device=dev)[:, None] + ar
    w = ids_t[idx]
    if a.gen == "cls":
        rep = gen.sample(cls_of[ids_t[idx - 1]], cls_of[ids_t[idx + 1]], torch.rand(idx.shape, device=dev))
    else:
        rep = ids_t[torch.randint(0, N, idx.shape, device=dev)]
    w2 = torch.where((torch.rand(idx.shape, device=dev) < a.p) & (rep >= 0), rep, w)
    loss = F.binary_cross_entropy_with_logits(m(w2, cls_of[w2]), (w2 != w).float())
    for o in opts:
        o.zero_grad(set_to_none=True)
    loss.backward()
    for o in opts:
        o.step()
    if dev.type == "mps":
        torch.mps.synchronize()
    step += 1
    t_train += time.perf_counter() - t1
    ema = loss.item() if ema is None else 0.98 * ema + 0.02 * loss.item()

# --- ocena BLiMP: zdanie między dwoma znakami nowej linii; wynik = suma log p(oryginalne) po tokenach zdania
pairs = load_blimp(a.blimp, a.blimp_per_set)
sents = [p[2] for p in pairs] + [p[3] for p in pairs]
nl_id = int(np.searchsorted(uh, tokenize(np.frombuffer(b"\n", dtype=np.uint8))[1][0])) + 1
toks, cut = [], 0
for s_ in sents:
    h_ = tokenize(np.frombuffer(s_, dtype=np.uint8))[1]
    j_ = np.searchsorted(uh, h_).clip(max=len(uh) - 1)
    v_ = np.where(uh[j_] == h_, j_ + 1, 0)
    cut += len(v_) > a.ctx - 2
    toks.append(v_[: a.ctx - 2])
score, mean_score = np.zeros(len(sents)), np.zeros(len(sents))
m.eval()
with torch.no_grad():
    lens = np.array([len(t) for t in toks])
    for L in np.unique(lens):  # zdania tej samej długości w jednym wsadzie — bez dopełniania
        if L == 0:
            continue
        sel = np.flatnonzero(lens == L)
        for a0 in range(0, len(sel), 2048):
            part = sel[a0 : a0 + 2048]
            w = torch.from_numpy(np.stack([np.concatenate([[nl_id], toks[i], [nl_id]]) for i in part])).to(dev)
            lp = F.logsigmoid(-m(w, cls_of[w]))[:, 1:-1].double().cpu().numpy() if dev.type != "mps" else F.logsigmoid(-m(w, cls_of[w]))[:, 1:-1].cpu().double().numpy()
            score[part], mean_score[part] = lp.sum(1), lp.mean(1)


def acc(v, part=None):
    ok = v[: len(pairs)] > v[len(pairs) :]
    by = {}
    for j, (p, o) in enumerate(zip(pairs, ok)):
        if part is None or j % 2 == part:
            by.setdefault(p[0], []).append(bool(o))
    return {u: sum(x) / len(x) for u, x in by.items()}


if a.dump:
    np.save(f"logs/{a.name}_scores.npy", score)
mac = lambda d: round(sum(d.values()) / len(d), 4)
full = acc(score)
out = {"name": a.name, "cfg": vars(a), "steps": step, "t_train_s": round(t_train, 1), "prep_s": round(prep_s, 1), "train_loss_ema": round(ema, 4), "params": sum(p.numel() for p in m.parameters()),
       "blimp": {"macro": mac(full), "macro_dev": mac(acc(score, 0)), "macro_test": mac(acc(score, 1)), "macro_mean_score": mac(acc(mean_score)), "truncated": int(cut), "n_pairs": len(pairs), "by_uid": {u: round(x, 4) for u, x in sorted(full.items())}}}
json.dump(out, open(f"logs/{a.name}.json", "w"))
print("WYNIK", json.dumps({k: out[k] for k in ("name", "steps", "t_train_s", "prep_s", "train_loss_ema")} | {k: out["blimp"][k] for k in ("macro", "macro_dev", "macro_test", "macro_mean_score")}), flush=True)
