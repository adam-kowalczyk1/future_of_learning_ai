"""Zamrożony ewaluator LLM: bajtowy model językowy na data/corpus.bin (strony man, 24,3 MB).

Metryka: val bpb (bity na bajt) na 6400 stałych oknach po 128 bajtów z ostatnich 5% korpusu.
Budżet: --steps kroków (harmonogram kosinusowy po krokach), twardy limit --timeout_s. Log: logs/<name>.json z krzywą
(tokeny, analityczne FLOPs, czas, val_bpb), żeby porównywać przy równych tokenach, FLOPs albo czasie.
Uruchamiać z katalogu projektu: python3 experiments/lm_bench.py --name x
"""
import argparse, json, math, signal, sys, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F

ap = argparse.ArgumentParser()
ap.add_argument("--name", required=True)
ap.add_argument("--d", type=int, default=96)
ap.add_argument("--layers", type=int, default=4)
ap.add_argument("--heads", type=int, default=4)
ap.add_argument("--ctx", type=int, default=128)
ap.add_argument("--bs", type=int, default=64)
ap.add_argument("--steps", type=int, default=2000)
ap.add_argument("--eval_every", type=int, default=250)
ap.add_argument("--timeout_s", type=int, default=900)
ap.add_argument("--lr", type=float, default=2e-3)
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--wq", choices=["fp", "ternary"], default="fp")
ap.add_argument("--aq", type=int, default=0, help="bity aktywacji na wejściu warstw liniowych; 0 = FP")
ap.add_argument("--device", default="mps")
a = ap.parse_args()
signal.alarm(a.timeout_s)  # twardy limit czasu: przekroczenie zabija proces (crash)
torch.manual_seed(a.seed)
dev = a.device
VAL_CTX, VAL_WINDOWS = 128, 6400

data = np.fromfile("data/corpus.bin", dtype=np.uint8)
split = int(len(data) * 0.95)
train = torch.from_numpy(data[:split]).to(dev)
val = torch.from_numpy(data[split:]).to(dev)
val_pos = torch.randint(0, len(val) - VAL_CTX - 1, (VAL_WINDOWS,), generator=torch.Generator().manual_seed(1234)).to(dev)


def windows(src, pos, ctx):
    idx = pos[:, None] + torch.arange(ctx + 1, device=dev)
    w = src[idx].long()
    return w[:, :-1], w[:, 1:]


class RMSNorm(nn.Module):
    def __init__(s, d):
        super().__init__()
        s.g = nn.Parameter(torch.ones(d))

    def forward(s, x):
        return x * torch.rsqrt(x.pow(2).mean(-1, keepdim=True) + 1e-6) * s.g


class QLinear(nn.Linear):
    """wq=ternary: wagi {-1,0,+1}*skala (absmean, STE). aq=b: wejście b-bitowe (absmax na token, STE).
    Schemat BitLinear z BitNet b1.58 odtworzony z pamięci [NOT VERIFIED względem kodu Microsoftu]."""

    def __init__(s, i, o, wq, aq):
        super().__init__(i, o, bias=False)
        s.wq, s.aq = wq, aq
        s.norm = RMSNorm(i) if (wq != "fp" or aq) else nn.Identity()

    def forward(s, x):
        w = s.weight
        x = s.norm(x)
        if s.aq:
            q = 2 ** (s.aq - 1) - 1
            sc = q / x.abs().amax(-1, keepdim=True).clamp(min=1e-5)
            x = x + ((x * sc).round().clamp(-q - 1, q) / sc - x).detach()
        if s.wq == "ternary":
            sc = 1.0 / w.abs().mean().clamp(min=1e-5)
            w = w + ((w * sc).round().clamp(-1, 1) / sc - w).detach()
        return F.linear(x, w)


class Block(nn.Module):
    def __init__(s, d, h, wq, aq):
        super().__init__()
        s.h, s.n1, s.n2 = h, RMSNorm(d), RMSNorm(d)
        s.qkv, s.proj = QLinear(d, 3 * d, wq, aq), QLinear(d, d, wq, aq)
        s.fc1, s.fc2 = QLinear(d, 4 * d, wq, aq), QLinear(4 * d, d, wq, aq)

    def forward(s, x):
        B, T, D = x.shape
        q, k, v = s.qkv(s.n1(x)).view(B, T, 3, s.h, D // s.h).permute(2, 0, 3, 1, 4)
        att = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        x = x + s.proj(att.transpose(1, 2).reshape(B, T, D))
        return x + s.fc2(F.gelu(s.fc1(s.n2(x))))


class LM(nn.Module):
    def __init__(s):
        super().__init__()
        s.emb, s.pos = nn.Embedding(256, a.d), nn.Embedding(max(a.ctx, VAL_CTX), a.d)
        s.blocks = nn.ModuleList(Block(a.d, a.heads, a.wq, a.aq) for _ in range(a.layers))
        s.nf, s.head = RMSNorm(a.d), nn.Linear(a.d, 256, bias=False)

    def forward(s, x):
        h = s.emb(x) + s.pos(torch.arange(x.shape[1], device=x.device))
        for b in s.blocks:
            h = b(h)
        return s.head(s.nf(h))


m = LM().to(dev)
n_mat = a.layers * 12 * a.d * a.d  # wagi macierzy w blokach (te, które mogą być ternarne)
n_other = sum(p.numel() for p in m.parameters()) - n_mat  # embeddingi, pozycje, głowica, normy: zawsze FP16
bits = (2 if a.wq == "ternary" else 16) * n_mat + 16 * n_other  # ternary liczone po 2 bity (pakowanie I2_S)
flops_fwd_tok = a.layers * (24 * a.d * a.d + 4 * a.ctx * a.d) + 2 * 256 * a.d  # analitycznie, na token
flops_train_tok = 3 * flops_fwd_tok


@torch.no_grad()
def evaluate():
    m.eval()
    tot = 0.0
    for i in range(0, VAL_WINDOWS, 400):
        x, y = windows(val, val_pos[i:i + 400], VAL_CTX)
        tot += F.cross_entropy(m(x).view(-1, 256), y.reshape(-1), reduction="sum").item()
    m.train()
    return tot / (VAL_WINDOWS * VAL_CTX) / math.log(2)


opt = torch.optim.AdamW(m.parameters(), lr=a.lr, betas=(0.9, 0.95), weight_decay=0.0)
t_train, step, curve = 0.0, 0, []
while True:
    if step % a.eval_every == 0 or step >= a.steps:
        bpb = evaluate()
        tok = step * a.bs * a.ctx
        curve.append({"step": step, "tokens": tok, "train_flops": tok * flops_train_tok, "t_train_s": round(t_train, 1), "val_bpb": round(bpb, 4)})
        print(f"{a.name} step {step} tok {tok/1e6:.1f}M t {t_train:.0f}s val_bpb {bpb:.4f}", flush=True)
        if step >= a.steps:
            break
    t0 = time.perf_counter()
    lr = a.lr * min(1.0, (step + 1) / 100) * (0.1 + 0.45 * (1 + math.cos(math.pi * step / a.steps)))
    for gp in opt.param_groups:
        gp["lr"] = lr
    x, y = windows(train, torch.randint(0, len(train) - a.ctx - 1, (a.bs,), device=dev), a.ctx)
    loss = F.cross_entropy(m(x).view(-1, 256), y.reshape(-1))
    if not torch.isfinite(loss):
        print(f"{a.name} CRASH: strata nieskończona w kroku {step}", flush=True)
        sys.exit(2)
    opt.zero_grad(set_to_none=True)
    loss.backward()
    opt.step()
    if dev == "mps":
        torch.mps.synchronize()
    step += 1
    t_train += time.perf_counter() - t0

out = {"name": a.name, "cfg": vars(a), "n_mat": n_mat, "n_other": n_other, "bits": bits, "mbytes": round(bits / 8e6, 3),
       "flops_fwd_tok": flops_fwd_tok, "steps": step, "tokens": step * a.bs * a.ctx, "final_val_bpb": curve[-1]["val_bpb"], "curve": curve}
json.dump(out, open(f"logs/{a.name}.json", "w"))
print("WYNIK", json.dumps({k: out[k] for k in ("name", "n_mat", "n_other", "mbytes", "steps", "tokens", "final_val_bpb")}), flush=True)
