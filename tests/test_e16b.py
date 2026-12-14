"""Kontrola dodatnia i ujemna potoku analizy E16-1b na danych syntetycznych: z sygnałem → KONTYNUUJ, bez sygnału → ZAMYKAM."""
import sys
import tempfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import E16b_analiza as A  # noqa: E402


def zrob(d, sygnal, rng):
    for rola, seeds in (("tr", range(200, 206)), ("v", range(400, 404))):
        for b in ("KW", "PR"):
            for s in seeds:
                arr = {"T": np.array([0, 50, 120, 250])}
                for t in arr["T"]:
                    X = rng.normal(size=(16, 18))
                    v = sygnal * X[:, 3]  # cecha spoza punktów odniesienia (kolumny 11–14)
                    for n, sc in (("own5", 1.0), ("own20", 1.0), ("task5", 1.0), ("task20", 1.0)):
                        arr[f"{n}_{t}"] = v[:, None] + rng.normal(size=(16, 8)) * sc
                    arr[f"X_{t}"] = X
                np.savez(Path(d) / f"{rola}_{b}_s{s}.npz", **arr)


def test_kontrola_dodatnia_i_ujemna():
    for sygnal, oczek in ((2.0, "KONTYNUUJ"), (0.0, "ZAMYKAM")):
        with tempfile.TemporaryDirectory() as d:
            zrob(d, sygnal, np.random.default_rng(1))
            out = A.main(d, str(Path(d) / "o.json"))
            assert out["decyzja"] == oczek, (sygnal, out["kryteria"])
