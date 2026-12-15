"""E18-0: dźwięk powstaje tylko z sił i prędkości; bez kontaktu nie zdradza obiektu; nagrywanie nie zmienia fizyki."""
import inspect
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.sim import dzwiek as D  # noqa: E402
from src.sim import pchanie as P  # noqa: E402

STAN, PCH = np.array([0.0, -0.2, 0.3]), (0.4, 0.004, 0.05)


def pchniecie(masa=0.1, tarcie=0.4, nagraj=True, deg=12):
    g = [dict(przyczyna="stol", deg=float(deg), os="x")]
    w = D.Nagrywany(P.KWADRAT, seed=1, zmiany=g, lata=False)
    w.nagraj, w.sigma = nagraj, np.zeros(3)
    w.obiekt(masa, tarcie); w.reset(STAN)
    r = w.pchnij(*PCH, przed=STAN)
    return r, w.m.opt.timestep


def test_nagrywanie_nie_zmienia_fizyki():
    a, b = pchniecie()[0]["po"], pchniecie(nagraj=False)[0]["po"]
    assert np.array_equal(a, b)


def test_sily_zgodne_z_fizyka():
    r, dt = pchniecie(masa=0.2, tarcie=0.4)
    z, g = r["zapis"], r["granice"]
    assert len(g) == 13 and g[-1] == len(z)
    assert abs(z[: g[1], 0].mean() - 0.2 * 9.81 * np.cos(np.radians(12))) < 0.02  # przed dotknięciem nacisk = składowa ciężaru (w czasie pchania końcówka dociska klocek tarciem)
    N, T, V = z[g[4]: g[9], :3].T
    sl = V > 0.02
    assert sl.any() and abs((T[sl] / N[sl]).mean() - 0.4) < 0.05  # podczas poślizgu siła styczna = tarcie × nacisk
    assert z[: g[1], 3].max() == 0  # przed opuszczeniem końcówki brak dotyku


def test_dzwiek_nie_zna_wlasciwosci_obiektu():
    assert set(inspect.signature(D.graj).parameters) == {"zapis", "dt", "faktura", "scenariusz", "rng", "H", "serwa", "mikrofon"}
    assert {f.name for f in __import__("dataclasses").fields(D.Faktura)} == {"glosnosc", "skala"}
    r, dt = pchniecie()
    a, b = (D.graj(r["zapis"], dt, D.Faktura(), "silny", np.random.default_rng(0), D.filtr_stolu()) for _ in range(2))
    assert np.array_equal(a, b)
    cisza = r["zapis"].copy(); cisza[:, :6] = 0  # bez kontaktu faktura nie ma znaczenia: słychać tylko serwa i mikrofon
    x, y = (D.graj(cisza, dt, f, "silny", np.random.default_rng(0), D.filtr_stolu()) for f in (D.Faktura(0.5, 2e-5), D.Faktura(2.0, 8e-5)))
    assert np.array_equal(x, y)


def test_glosnosc_rosnie_z_predkoscia_i_ma_ksztalt():
    r, dt = pchniecie()
    H, f = D.filtr_stolu(), D.Faktura()
    szybciej = r["zapis"].copy(); szybciej[:, [2, 5]] *= 4
    e = [D.logmel(D.graj(z, dt, f, "slaby", np.random.default_rng(0), H, serwa=0, mikrofon=1e-4))[40:-60].mean() for z in (r["zapis"], szybciej)]
    assert e[1] > e[0] + 0.5
    c = D.cechy_dzwieku(D.graj(r["zapis"], dt, f, "slaby", np.random.default_rng(0), H), r["granice"], dt)
    assert c.shape == (D.PASMA * D.FAZY,) and np.isfinite(c).all()
    assert D.cechy_obciazenia(r["zapis"], r["granice"], dt, np.random.default_rng(0)).shape == (30,)
