"""E29, diagnoza PO FAKCIE (dopisek 1 do prerejestracji; nie zmienia werdyktów P1–P5): warianty planujące CEM z karą ρ‖a‖² (px), która była w projekcie,
a której zabrakło w e29.cem. Osobny plik: zamrożony e29.py bez zmian. Reszta (świat, cele, budżet, uczniowie) identyczna.
  python e29_diag.py S WARIANT KATALOG OKRESY RHO"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e29 as E  # noqa: E402

if __name__ == "__main__":
    s, war, kat, okr, rho = int(sys.argv[1]), sys.argv[2], sys.argv[3], int(sys.argv[4]), float(sys.argv[5]); cem0 = E.cem
    E.cem = lambda f, c, k, r, **kw: cem0(lambda Cn: f(Cn) + rho * ((Cn - c) ** 2).sum(1), c, k, r, **kw)
    E.HP["rho"] = rho; E.zycie(s, war, kat, okr)
