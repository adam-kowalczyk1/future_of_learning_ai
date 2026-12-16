"""E21: reguła nowej osi — szum nie tworzy osi, prawdziwa brakująca zmienna tak, decyzja wymaga powtarzalnego zysku."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from E21_regula_symulacja import strumien  # noqa: E402
from src.analysis.nowa_os import alarm, decyzja  # noqa: E402


def test_alarm_widzi_brakujaca_zmienna():
    assert alarm(*strumien(np.random.default_rng(0), 600, 1, 1.0))[1] < 0.02
    p = [alarm(*strumien(np.random.default_rng(i), 600, 0, 0.0))[1] for i in range(8)]
    assert np.mean(np.array(p) <= 0.05) <= 0.5


def test_decyzja():
    rng = np.random.default_rng(1)
    a = rng.uniform(0.8, 1.2, 25)
    assert decyzja(a, a * 0.9)[0] and not decyzja(a, a)[0] and not decyzja(a, a * 1.1)[0]
    jeden = a.copy(); jeden[3] -= 0.7  # zysk w jednym odcinku to za mało
    assert not decyzja(a, jeden)[0]
    assert not decyzja(a, a * 0.99)[0]  # pewny, ale mniejszy niż DELTA
