"""Nagrania .npz → .npy (szybkie czytanie bez rozpakowywania)."""
import sys
from pathlib import Path

import numpy as np

for f in sorted(Path(sys.argv[1]).glob("*.npz")):
    g = f.with_suffix(".npy")
    if not g.exists():
        try:
            np.save(g, np.load(f)["I"])
        except Exception:
            pass
