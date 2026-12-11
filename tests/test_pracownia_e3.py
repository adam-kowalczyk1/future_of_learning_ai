"""Etap 3 Pracowni: zapis gry, zamiana nazw, mózg (pamięć podręczna uwagi = pełne przejście), hipotezy sprawdzane kodem."""
import sys
from pathlib import Path

import numpy as np
import pytest
import torch

sys.path[:0] = [str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parents[1] / "scripts")]
import PRAC_E3 as E  # noqa: E402
from src.learning import mozg as Z  # noqa: E402
from src.sim.pracownia import LIT, TR, ind  # noqa: E402

M, B = E.M, E.B


@pytest.fixture(scope="module")
def P():
    return M.przestrzen()


def test_zapis_gry_zgadza_sie_z_sedzia_i_daje_sie_odczytac(P):
    rng = np.random.default_rng(1)
    h = [int(x) for x in np.flatnonzero((P.g == 2) & (P.z == 0))[::3000]]
    gr = E.Tren(np.array(h), rng)
    for i in h[:4]:
        prawo = P.prawo(i)
        prz = np.array([prawo.przyklad(rng) for _ in range(5)])
        x, w = E.epizod(prawo, prz, gr, rng, p_los=0.3)
        assert len(x) == len(w) <= E.DL and x[0] == Z.START and not any(v for v, t in zip(w, x) if t == Z.START)
        ev, pr = E.zdarzenia(x)
        for rodzaj, e, co, lampa in ev:
            assert lampa == (bool(prawo.rzedy(co[None], e)[0]) if rodzaj == "pytanie" else bool(prawo.plansze(np.vstack([e, co])[None])[0]))
        ok = E.zgodne(np.arange(0, P.n12), ev, pr)
        assert ok[i] and ok.mean() < 0.5  # prawda zawsze zostaje, reszta odpada


def test_zamiana_nazw_przenosi_prawo():
    per, lit = E.zamiany()
    assert per.shape == (288, 24) and lit.shape == (288, len(LIT))
    rng = np.random.default_rng(2)
    for _ in range(200):
        p, l, t = rng.integers(288), rng.integers(len(LIT)), rng.integers(len(TR))
        a, b, c = per[p][TR[t]]
        assert LIT[l][t] == LIT[lit[p, l]][ind(a, b, c)]


@pytest.mark.parametrize("obiekty", [False, True])
def test_pamiec_uwagi_daje_to_samo_co_pelne_przejscie(obiekty):
    torch.manual_seed(0)
    m = Z.Mozg(d=64, warstw=4, glow=4, obiekty=obiekty, cel=True).eval()
    hist = [[Z.START] + Z.znaki("przyklad", [1, 2, 3]) + Z.znaki("pytanie", [4, 5, 6], True), [Z.START] + Z.znaki("przyklad", [7, 8, 9])]
    g = Z.Gracz(m, K=3, kawalek=2, seed=1)
    x, zd, uk, pam = g._prefiks(hist)
    kl, pt = g._probki(x, zd, pam, Z.PRO)
    for i in range(2):
        for k in range(3):
            assert len(set(kl[i, k].tolist())) == 6
            y = torch.tensor([hist[i] + [Z.PRO] + [Z.KL + int(t) for t in kl[i, k]]])
            l = m(y, *Z.polozenia(y), None)[0][0, -1]
            assert abs(float(torch.softmax(l[[Z.TAK, Z.NIE]], 0)[0]) - pt[i, k]) < 1e-4
        y = torch.tensor([hist[i]])
        assert torch.allclose(m(y, *Z.polozenia(y), None)[1][0, -1], uk[i], atol=1e-4)
    assert [r[0] for r in g.ruchy(hist)] and g.prawo(hist)[0].shape == (2, len(LIT))


def test_warianty_maja_prawie_tyle_samo_parametrow():
    n = [sum(p.numel() for p in Z.Mozg(obiekty=o).parameters()) for o in (False, True)]
    assert abs(n[0] - n[1]) / n[0] < 0.02 and 4.5e6 < n[0] < 5.5e6


def test_hipotezy_mozgu_sprawdza_kod(P, monkeypatch):
    """Mózg, który zna prawo, wygrywa od razu; mózg, który się myli, i tak dochodzi do zgodnych praw przez przegląd."""
    h = int(np.flatnonzero((P.g == 2) & (P.z == 0))[5000])
    prawo, rng = P.prawo(h), np.random.default_rng(3)

    class G:
        def __init__(s, dobry):
            s.l = np.full((1, len(LIT)), -8.0)
            if dobry:
                s.l[0, [P.i[h], P.j[h]]] = 8.0

        def prawo(s, hist):
            return s.l, np.array([[6.0, 0, 0]])

    for dobry in (True, False):
        m = E.M4(G(dobry), np.random.default_rng(0), n=200)
        if not dobry:
            monkeypatch.setattr(m, "n", 1)
        w = E.gra(2, [("T0", h, 0)], lambda a, hi, es: m.ruchy(hi, es), budzet=6)[0]
        assert (w["kryterium"] == 3) if dobry else (m.licz["przeglad"] > 0 and w["historia"])


def test_warstwy_sa_nowe_dla_gracza_znajacego_tylko_trening(P):
    """Prawo odłożonej rodziny w ogóle nie występuje w puli treningowej, a pula ma tylko prawa z etykietą trening."""
    if not (E.OUT / "bank2_r2.npz").exists():
        pytest.skip("brak banku przykładów")
    h = set(E.pula(2, "wszystkie")[0].tolist())
    et = M.warstwy(2)[0]
    assert all(et[x] == 0 for x in h) and len(E.pula(2, "300")[0]) == 300
    for w, x, _ in E.prawa_testowe(2, 3):
        assert (x in h) if w == "T0" else w == "G+" or x not in h


def test_przyklad_nie_zdradza_prawa(P):
    """Dane treningowe: prawo wierszowe i kolumnowe ma setki różnych przykładów (przy 12 mózg uczył się ich na pamięć), a każdy przykład jest poprawny."""
    rng = np.random.default_rng(4)
    for z in (0, 1):
        for h in rng.choice(np.flatnonzero((P.g == 2) & (P.z == z)), 6, replace=False):
            pr = P.prawo(int(h))
            if pr.przyklad(np.random.default_rng(0)) is None:
                continue
            x = [tuple(E.daj_przyklad(pr, None, rng)) for _ in range(150)]
            assert len(set(x)) > 60 or len(set(x)) >= 0.5 * len(pr.idx)
            assert all(B.wypelnienie(pr.tab, pr.z, np.array(e), rng) is not None for e in list(dict.fromkeys(x))[:8])
