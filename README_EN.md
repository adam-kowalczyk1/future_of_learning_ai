# future_of_learning_ai

[Polska wersja / Polish version](README.md)

An autonomous, open-source ML research loop studying how to train **language models and simulated robotics policies from scratch** with less compute, memory, energy, and data — without sacrificing quality. Every hypothesis has acceptance criteria committed to git *before* measurement, a frozen evaluator, a negative control, and a single unambiguous verdict.

**Status (as of 2026-12-03):** 87 completed iterations (`results.tsv`: 46 confirmed, 23 rejected, 19 inconclusive; multi-hypothesis iterations have multiple rows). Iteration 88 was interrupted by laptop sleep/restart with no verdict. All experiments so far ran on an Apple M1 Max (32 GB); the project is now scaling to GPU servers.

> **Scope & honesty note:** None of these findings claim to be previously unknown in the literature. They are careful, reproducible measurements of known mechanisms (or new small-scale regimes), with models up to ~3M parameters, minute-scale training runs, and simulation-only robotics.

## Key Results

| Finding | Numbers | Where |
|---|---|---|
| An n-gram count prior added directly to model outputs from step 0 causes lasting harm; enabling it later helps. The gap grows with model size and training length | `d = 96`, 2,000 steps: `2.048` vs `1.967` bits/byte; `d = 240`, 6,000 steps: `1.954` vs `1.735` | Iterations 59–68 |
| Wrapping a learned policy with a PD controller scaffold speeds up early training, but degrades out-of-distribution physics performance | `+5.7%` to `+9.1%` cost across four 12-seed runs | Iterations 83–86 |
| A word-class n-gram model (no neural network) reaches ~90% of the published GPT-2 baseline on BLiMP grammar evaluation | `59.6%` in ~45 s on CPU vs `66.4%` (model card) | Iterations 72–80 |
| At this scale, a classical compressor beats every tested neural model | PPMd: `1.562` bits/byte in 26 s; best neural model: `1.673` in 588 s | Iteration 54 |
| "1 layer + learned n-gram tables + Muon" vs a small Transformer at equal wall-clock time | `1.76–1.77` vs `2.11` after 104 s | Iterations 43–53 |

Full human-readable summary (Polish): [to_human/SUMMARY_LATEST.md](to_human/SUMMARY_LATEST.md).

## Repository Layout

| Path | Description |
|---|---|
| `MASTER_PROMPT.md` | Prompt for continuing the autonomous loop on a GPU server |
| `PROTOCOL.md` | Research loop protocol (v1–v5) and local rules |
| `research-state.yaml` | Machine-readable state, verdicts, lessons, and next step |
| `findings.md` | Full iteration logs, outer-loop syntheses, and literature notes |
| `PREREG.md` | Pre-registered test criteria committed before measurement |
| `results.tsv` | One summary row per hypothesis |
| `DEAD_ENDS.md`, `IDEAS_QUEUE.md` | Rejected hypotheses with numbers; upcoming queue |
| `src/` | `models`, `learning`, `data`, `sim`, `eval` (frozen via `src/eval/FROZEN.sha256`), `kernels`, `profile` |
| `tests/` | 87 fast unit tests + 2 slow tests (`pytest -m slow`) |
| `scripts/` | Experiment runners (`run_iterNN.sh`) |
| `logs/` | Raw JSON and text logs backing every number in `findings.md` |
| `deploy/prior_order/` | Scaling test package (25M params, 30,000 steps) |
| `reports/`, `research_notes/` | Initial literature review |
| `legacy/` | Code from Iterations 1–10 prior to refactor |

## Quickstart

```bash
git clone https://github.com/adam-kowalczyk1/future_of_learning_ai.git && cd future_of_learning_ai
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
bash scripts/fetch_data.sh          # downloads public datasets (~260 MB) and verifies checksums
.venv/bin/python -m pytest          # runs fast unit tests including src/eval/ integrity check
```

On a GPU server, install a CUDA-matching build of `torch`. All scripts accept `--device` (`cuda` / `mps` / `cpu`). Note: the `cuda` path has not been executed yet — start with a smoke test:

```bash
SMOKE=1 DEVICE=cuda bash deploy/prior_order/run.sh
```

## License

Released under the [MIT License](LICENSE).
