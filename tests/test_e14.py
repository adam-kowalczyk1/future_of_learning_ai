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


def test_D_wagi_tylko_z_lamp_po_przemieszaniu():
    """Kontrola D: nagroda i wagi zależą wyłącznie od zapisu PO przemieszaniu lamp — podmiana prawdziwego pola niczego nie zmienia."""
    def gra(trafienia):
        x = [Z.START] + Z.znaki("przyklad", [0, 1, 2])
        for t in trafienia:
            x += Z.znaki("gotowe", [[0, 1, 2], [3, 4, 5]], t) + Z.znaki("przyklad", [0, 1, 2])
        return np.array(x, np.int8)
    out = [(gra([True] * 3), 0.9), (gra([False] * 5), 0.0), (gra([True, False, True]), 0.0)]
    out_klamstwo = [(x, 1.0 - p) for x, p in out]  # inne „prawdziwe” wyniki, ten sam zapis
    a = E14.wazone(out, True, np.random.default_rng(3))
    b = E14.wazone(out_klamstwo, True, np.random.default_rng(3))
    assert all((wa == wb).all() and (xa == xb).all() for (xa, wa), (xb, wb) in zip(a[0], b[0])) and a[1] == b[1]
    c = E14.wazone(out, False, np.random.default_rng(3))
    d = E14.wazone(out_klamstwo, False, np.random.default_rng(3))
    assert c[1] != d[1]  # bez mieszania prawdziwy wynik się liczy


def test_pole_z_zapisu():
    x = [Z.START] + Z.znaki("przyklad", [0, 1, 2])
    for _ in range(3):
        x += Z.znaki("pytanie", [3, 4, 5], False) + Z.znaki("gotowe", [[0, 1, 2], [3, 4, 5]], True) + Z.znaki("przyklad", [0, 1, 2])
    assert abs(E14.pole_z_zapisu(x) - 25 / 30) < 1e-9


def test_urzadzenie():
    assert E14.urzadzenie() in ("cuda", "mps", "cpu")


def test_nagroda2_zwyciestwo_zawsze_wyzej():
    """Nagroda 2: najpóźniejsze zwycięstwo (pole 1/30) warte więcej niż przegrana ze wszystkimi trafionymi próbami."""
    x = [Z.START] + Z.znaki("przyklad", [0, 1, 2])
    for _ in range(10):
        x += Z.znaki("gotowe", [[0, 1, 2], [3, 4, 5]], True) + Z.znaki("przyklad", [0, 1, 2])
    assert E14.nagroda2(x, 1 / 30) > E14.nagroda2(x, 0.0) and abs(E14.nagroda2(x, 0.0) - 0.4) < 1e-9
    assert E14.nagroda(x, 1 / 30) < E14.nagroda(x, 0.0)  # stara nagroda: tu przegrana warta więcej niż zwycięstwo


def test_zakaz_powtorzen_w_rundzie():
    x = [Z.START] + Z.znaki("przyklad", [0, 1, 2]) + Z.znaki("pytanie", [3, 4, 5], True)
    assert E14.zadane_w_rundzie(x) == {(3, 4, 5)}
    x += Z.znaki("gotowe", [[0, 1, 2], [3, 4, 5]], False) + Z.znaki("przyklad", [6, 7, 8])
    assert E14.zadane_w_rundzie(x) == set()  # nowa plansza: zakaz od nowa


def test_koszt_pytania():
    """Kierunek 3: przy koszcie 0 pytania nie zużywają budżetu, ale liczą się do limitu interakcji; przy koszcie 1 gra jak dotąd."""
    class Pyta:
        def ruchy(s, hist):
            return [("pytanie", np.array([0, 1, 2])) for _ in hist]
    P = E14.M.przestrzen()
    h, e = E14.pula_N(2, 3, 0)
    pr = [P.prawo(int(q)) for q in h]
    rng = np.random.default_rng(0)
    for koszt, inter in ((1.0, 30), (0.5, 60), (0.0, 60)):
        w = E14.graj(Pyta(), pr, lambda i, n: E14.E3.daj_przyklad(pr[i], e[i], rng), koszt=koszt)
        assert all(g["interakcji"] == inter and g["kryterium"] is None for g in w)
