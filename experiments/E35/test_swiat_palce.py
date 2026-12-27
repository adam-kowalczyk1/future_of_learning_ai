"""Kontrola świata dwóch palców: chwyt nad środkiem, dodatnia precesja, zgodność prędkości z różnicą skończoną, spokojne trzymanie bez kręcenia."""
from nauczyciel_palce import *


def test_swiat():
    s = Swiat(64, 1, "A", bank=16, lot=1.); _, _, o, do, _, a, odl = s.czytaj(); assert np.all(np.abs(a - CEL_A) < .009) and odl.max() < 1e-6 and (np.cross(o, do)[:, 2] > 0).all() and (o[:, 2] > 0).all()
    s.stan[:, 1 + RA:4 + RA] += [0, 0, .5]; s.krok(np.zeros((64, 4))); o2 = s.czytaj()[2]; assert np.abs((o2 - o) / KROK - do).max() < .15 * np.abs(do).max()  # rysik daleko od palców: swobodny lot
    s = Swiat(64, 1, "A", bank=16, lot=0.); up = np.zeros(64, bool); obr = 0
    for _ in range(100): _, u, i = s.krok(np.zeros((64, 4))); up |= u; obr = obr + i["obr"]
    assert up.mean() < .1 and np.abs(obr).max() < 1.2, (up.mean(), np.abs(obr).max())


def test_wysokosc():
    s = Swiat(8, 1, "RG", bank=8, watki=1); [s.krok(np.ones((8, 4))) for _ in range(10)]; q = s.czytaj()[0]; o = s.obs(); assert np.allclose(o[:, 10], q[:, 2] * 100, atol=1e-4) and o[:, 10].min() > .3  # sieć widzi wysokość chwytaka


if __name__ == "__main__": test_swiat(); test_wysokosc(); print("ok")
