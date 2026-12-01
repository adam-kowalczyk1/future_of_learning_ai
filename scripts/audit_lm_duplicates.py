"""Audyt Red-Team ewaluatora LLM: ile okien walidacyjnych powtarza dosłownie tekst treningowy i czy zysk
metody utrzymuje się na oknach BEZ powtórzeń.

Okno (128 B) jest „nowe”, jeśli żaden z jego 4 rozłącznych fragmentów po 32 B nie występuje dosłownie w zbiorze
treningowym. Wynik: udział okien z powtórzeniami oraz val bpb obu modeli osobno na oknach nowych i powtórzonych.
Przykład: .venv/bin/python scripts/audit_lm_duplicates.py --fp logs/ckpt_fp_s0.pt --ng logs/ckpt_ng_s0.pt
"""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.data.corpus import VAL_CTX, VAL_WINDOWS, load_corpus, windows  # noqa: E402
from src.models.lm import ByteLM, LMConfig  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--corpus", default="data/corpus.bin")
ap.add_argument("--fp", default="")
ap.add_argument("--ng", default="")
ap.add_argument("--chunk", type=int, default=32)
ap.add_argument("--out", default="logs/iter11_audit_duplicates.json")
ap.add_argument("--device", default="mps")
a = ap.parse_args()
P = np.uint64(0x100000001B3)


def chunk_hashes(x: np.ndarray, L: int) -> np.ndarray:
    """h[i] = hasz bajtów x[i:i+L] (64-bit, wielomianowy)."""
    h = np.zeros(len(x) - L + 1, dtype=np.uint64)
    for m in range(L):
        h = h * P + x[m : len(x) - L + 1 + m].astype(np.uint64) + np.uint64(1)
    return h


def rows_hash(Wc: np.ndarray) -> np.ndarray:
    """Ten sam hasz co chunk_hashes, liczony dla każdego wiersza (fragment o długości Wc.shape[1])."""
    h = np.zeros(len(Wc), dtype=np.uint64)
    for m in range(Wc.shape[1]):
        h = h * P + Wc[:, m].astype(np.uint64) + np.uint64(1)
    return h


C = load_corpus(a.corpus, (2, 3, 4, 6), 16, device=a.device)
data = C.full.cpu().numpy()
train = data[: C.split]
pos = (C.split + C.val_pos.cpu().numpy())[:, None] + np.arange(VAL_CTX + 1)
W = data[pos]  # (6400, 129)
out = {"corpus": a.corpus, "windows": VAL_WINDOWS}
for L in (16, 32, 64):
    seen = np.unique(chunk_hashes(train, L))
    starts = np.arange(0, VAL_CTX - L + 1, L)
    hw = np.stack([rows_hash(W[:, s : s + L]) for s in starts], 1)
    hit = seen[np.minimum(np.searchsorted(seen, hw), len(seen) - 1)] == hw  # (okna, fragmenty)
    out[f"udzial_okien_z_powtorzeniem_{L}B"] = round(float(hit.any(1).mean()), 4)
    out[f"udzial_fragmentow_powtorzonych_{L}B"] = round(float(hit.mean()), 4)
    if L == a.chunk:
        novel = ~hit.any(1)
out["okna_nowe"], out["okna_z_powtorzeniem"] = int(novel.sum()), int((~novel).sum())
print(json.dumps(out, ensure_ascii=False), flush=True)


@torch.no_grad()
def per_window_bpb(ckpt, tables):
    c = load_corpus(a.corpus, (2, 3, 4, 6) if tables else (), 16, device=a.device)
    m = ByteLM(LMConfig(n_tables=4 if tables else 0, table_rows=c.rows if tables else 0)).to(a.device)
    m.load_state_dict(torch.load(ckpt, map_location=a.device))
    m.eval()
    res = []
    for i in range(0, VAL_WINDOWS, 400):
        x, y, ng = windows(c, c.split, c.val_pos[i : i + 400], VAL_CTX)
        res.append(F.cross_entropy(m(x, ng).view(-1, 256), y.reshape(-1), reduction="none").view(-1, VAL_CTX).mean(1).cpu())
    return torch.cat(res).numpy() / math.log(2)


if a.fp and a.ng:
    fp, ng = per_window_bpb(a.fp, False), per_window_bpb(a.ng, True)
    for name, mask in (("wszystkie", np.ones_like(novel)), ("nowe", novel), ("z_powtorzeniem", ~novel)):
        out[f"bpb_{name}"] = {"n": int(mask.sum()), "fp96": round(float(fp[mask].mean()), 4), "ng16": round(float(ng[mask].mean()), 4),
                              "zysk": round(float(fp[mask].mean() - ng[mask].mean()), 4)}
    out["udzial_zysku_na_nowych"] = round(out["bpb_nowe"]["zysk"] / out["bpb_wszystkie"]["zysk"], 3)
    print(json.dumps({k: v for k, v in out.items() if k.startswith(("bpb_", "udzial_zysku"))}, ensure_ascii=False), flush=True)
json.dump(out, open(a.out, "w"), indent=1, ensure_ascii=False)
