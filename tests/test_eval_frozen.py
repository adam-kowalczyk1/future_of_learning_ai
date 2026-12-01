import hashlib
from pathlib import Path

EVAL = Path(__file__).resolve().parents[1] / "src" / "eval"


def test_frozen_eval_files_unchanged():
    """src/eval/ jest zamrożony: każda zmiana pliku wymaga świadomej aktualizacji FROZEN.sha256 i wpisu w findings.md."""
    want = dict(line.split() for line in (EVAL / "FROZEN.sha256").read_text().splitlines())
    got = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(EVAL.glob("*.py")) if p.name != "__init__.py"}
    assert got == want
