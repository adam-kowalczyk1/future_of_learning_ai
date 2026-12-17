import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments/FLOWER"))
from kartka import K, Kartka, blad, cel, obraz  # noqa: E402


def test_swiat():
    for tr in "WSLH":
        w = Kartka(950, tr); r = np.random.default_rng(0); g, a = cel(w, r); z = w.wykonaj(a[None], r); assert blad(obraz(z["p"], z["i"]), g)[0] < 1e-9  # cel jest wykonalny
        z = w.wykonaj(a[None], r, 0.005); assert blad(obraz(z["p"], z["i"]), g)[0] < 0.09 or tr in "SLH"
    w = Kartka(950, "S"); g, a = cel(w, np.random.default_rng(0)); b = a.copy(); b[:, 2] = -1; z = w.wykonaj(b[None], r); assert z["i"].sum() == 0 and abs(blad(obraz(z["p"], z["i"]), g)[0] - 1) < 1e-6  # ta sama droga z otwartymi palcami: pusta kartka, błąd 1
    b = a.copy(); b[0, 2] = 1; z = w.wykonaj(b[None], r); assert z["i"].sum() == 0  # palce zamknięte od początku nie chwytają


def test_uczen_nie_widzi_celu_programu():
    from uczniowie import zycie
    w = Kartka(950, "S"); g, _ = cel(w, np.random.default_rng(0)); a = zycie(w, g, "Z", 950, 40); b = zycie(w, g, "Z", 950, 40); assert np.array_equal(a["X"], b["X"]) and len(a["e"]) == 40  # powtarzalność
    c = zycie(w, 1 - np.clip(g, 0, 1), "Z", 950, 40); assert np.array_equal(a["X"][:20], c["X"][:20])  # pierwsze 20 prób nie zależy od celu


def test_tasowana_pamiec_nie_zmienia_zapisu_prawdy():
    from uczniowie import zycie
    w = Kartka(950, "S"); g, _ = cel(w, np.random.default_rng(0)); o = zycie(w, g, "Z", 950, 60, pamiec="tasowana"); z = w.wykonaj(o["X"], np.random.default_rng(0)); assert np.abs(blad(obraz(z["p"], z["i"]), g) - o["e"]).mean() < 0.05
