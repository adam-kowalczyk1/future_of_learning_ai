"""E14: wagi straty, budżet ruchów, kontrola z przemieszaną lampą, miara ruchów informacyjnych."""
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "scripts"), str(Path(__file__).resolve().parents[1])]
import E14  # noqa: E402
from src.learning import mozg as Z  # noqa: E402


def test_wagi_i_maska():
    x = [Z.START] + Z.znaki("przyklad", [0, 1, 2]) + Z.znaki("pytanie", [3, 4, 5], False) + Z.znaki("gotowe", [[0, 1, 2], [3, 4, 5]], True)
    u = E14.maska_gry(x)
    assert not u[:5].any() and u[5:9].all() and not u[9] and u[10:17].all()  # START i przykład nie są ruchami sieci
    w = E14.wagi(x, u, a=0.5)
    assert w[0] == 0 and (w[1:5] == 0).all()  # pierwszy przykład w grze nieprzewidywalny
    assert w[9] == 3 and w[-1] == 3 and w[5] == 0.5  # lampa 3 zawsze, ruch z wagą epizodu
    assert E14.ruchow(x) == 2


def test_dane_cudze_i_pomieszanie():
    D = E14._porcja((2, 10, 0, "B", 0, 300))
    assert sum(E14.ruchow(x) for x, _ in D) >= 300
    assert all(((w == 3) == np.isin(x, [Z.TAK, Z.NIE])).all() for x, w in D)
    Dp = E14.pomieszaj(D, np.random.default_rng(0))
    tak = lambda D: sum(int((x == Z.TAK).sum()) for x, _ in D)
    assert tak(Dp) == tak(D) and any((a != b).any() for (a, _), (b, _) in zip(D, Dp))
    assert all(((a == b) | np.isin(a, [Z.TAK, Z.NIE])).all() for (a, _), (b, _) in zip(D, Dp))  # zmienia się tylko lampa


def test_informacyjnosc_powtorzone_pytanie():
    P = E14.M.przestrzen()
    h, e = E14.pula_N(2, 1, 0)
    pr = P.prawo(int(h[0]))
    ex = E14.E3.daj_przyklad(pr, e[0], np.random.default_rng(0))
    q = ex if pr.z == 0 else np.arange(3)
    lam = bool(pr.rzedy(np.asarray(q)[None], ex)[0])
    x = [Z.START] + Z.znaki("przyklad", ex) + Z.znaki("pytanie", q, lam) + Z.znaki("pytanie", q, lam)
    r = E14.informacyjnosc(x)
    assert len(r) == 2 and 0 <= r[0][1] <= 1
    assert min(r[1][1], 1 - r[1][1]) < 1e-9  # to samo pytanie drugi raz niczego nie uczy


def test_pytan_z_rzedu_i_nagroda():
    x = [Z.START] + Z.znaki("przyklad", [0, 1, 2]) + Z.znaki("gotowe", [[0, 1, 2], [3, 4, 5]], True) + Z.znaki("przyklad", [0, 1, 2])
    x += Z.znaki("pytanie", [3, 4, 5], True) + Z.znaki("pytanie", [6, 7, 8], False)
    assert E14.pytan_z_rzedu(x) == 2
    assert abs(E14.nagroda(x, 0.0) - 0.3) < 1e-9 and E14.nagroda(x, 0.9) == 0.9


def test_aliasy_zachowuja_lampe():
    """Przemianowanie wartości zamienia tylko klocki (permutacją 24 typów); znaczniki i lampa zostają."""
    per = E14.E3.zamiany()[0]
    al = np.concatenate([np.tile(np.arange(Z.KL), (len(per), 1)), per + Z.KL], 1)
    D = E14._porcja((2, 10, 0, "C", 0, 100))
    x = D[0][0].astype(np.int64)
    y = al[5][x]
    assert ((x < Z.KL) == (y < Z.KL)).all() and (x[x < Z.KL] == y[y < Z.KL]).all()
    assert len(set(per[5].tolist())) == 24
