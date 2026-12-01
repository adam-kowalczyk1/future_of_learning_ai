import subprocess
import sys
from pathlib import Path

import pytest
import torch

ROOT = Path(__file__).resolve().parents[1]


def run(*args):
    out = subprocess.run([sys.executable, "scripts/lm.py", "--steps", "60", "--eval_every", "60", *args], cwd=ROOT, capture_output=True, text=True, timeout=300)
    assert out.returncode == 0, out.stderr[-2000:]
    return out.stdout


@pytest.mark.slow
@pytest.mark.skipif(not torch.backends.mps.is_available() or not (ROOT / "data/corpus.bin").exists(), reason="wymaga MPS i lokalnego korpusu")
def test_golden_60_steps_mps():
    """Złote liczby sprzed migracji (experiments/lm_bench.py, MPS, seed 0): 4,7328 bez tablic; 4,7102 z tablicami 2^12
    oraz 4,7119 / 4,7147 po kwantyzacji tablic do 2 / 1 bitu."""
    assert "step 60 tok 0.5M" in (o := run("--name", "t_golden_fp")) and "val_bpb 4.7328" in o
    o = run("--name", "t_golden_ng", "--ngram_orders", "2,3,4,6", "--ngram_rows_log2", "12", "--ng_ptq_bits", "2,1")
    assert "val_bpb 4.7102" in o and "2 bit: val_bpb 4.7119" in o and "1 bit: val_bpb 4.7147" in o
    for n in ("t_golden_fp", "t_golden_ng"):
        (ROOT / "logs" / f"{n}.json").unlink()
