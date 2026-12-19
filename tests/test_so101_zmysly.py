"""E28: czy do ucznia nie przecieka nic poza RGB, zaszumionymi enkoderami, własną komendą i czasem."""
import subprocess
import sys
import textwrap
from pathlib import Path

import numpy as np
import pytest

from src.sim.so101_zmysly import KATALOG, UCZEN_KLUCZE, Swiat, Zmysly

pytestmark = pytest.mark.skipif(not (KATALOG / "so101_tabletop.xml").exists(), reason="brak data/so101_tabletop (experiments/E28/pobierz_so101.sh)")
KORZEN = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def swiat():
    w = Swiat(robot=3)
    yield w
    w.zamknij()


def _sprawdz_obs(o):
    assert set(o) == set(UCZEN_KLUCZE)
    assert isinstance(o["rgb"], tuple) and all(x.dtype == np.uint8 and x.ndim == 3 and x.shape[2] == 3 for x in o["rgb"])
    assert o["enkodery"].shape == (6,) and o["enkodery"].dtype == np.float32
    assert o["komenda"].shape == (6,) and o["komenda"].dtype == np.float32
    assert type(o["czas"]) is float


def test_tylko_dozwolone_klucze(swiat):
    _sprawdz_obs(swiat.zmysly.obserwuj())
    o = swiat.zmysly.krok(np.zeros(6))
    _sprawdz_obs(o)  # krok zwraca samą obserwację: bez nagrody, terminated, truncated, info


def test_uchwyt_ucznia_bez_symulatora(swiat):
    z = swiat.zmysly
    assert Zmysly.__slots__ == ("_l",) and not hasattr(z, "__dict__")
    assert type(z._l).__module__.startswith("multiprocessing")


def test_lacze_ucznia_odrzuca_inne_wiadomosci(swiat):
    z = swiat.zmysly
    for msg in [("prawda", 0), ("kamera", {"nazwa": "front", "pos": (0, 0, 0)}), ("poza", np.zeros(6)), ("krok",), ("obserwuj", 1)]:
        z._l.send(msg)
        assert z._l.recv() == {"blad": "uczeń może tylko krok/obserwuj"}
    _sprawdz_obs(z.obserwuj())


def test_proces_ucznia_nie_laduje_mujoco():
    kod = textwrap.dedent("""
        import sys, numpy as np
        from src.sim.so101_zmysly import Swiat
        if __name__ == "__main__":
            w = Swiat(robot=1); o = w.zmysly.krok(np.zeros(6)); w.zamknij()
            assert "mujoco" not in sys.modules, "mujoco w procesie ucznia"
            print("OK")
    """)
    r = subprocess.run([sys.executable, "-c", kod], cwd=KORZEN, capture_output=True, text=True, timeout=120)
    assert r.returncode == 0 and "OK" in r.stdout, r.stderr[-2000:]


def test_enkodery_zaszumione_nie_prawdziwe(swiat):
    z = swiat.zmysly
    z.krok(np.zeros(6), 15)
    p = swiat.prawda()
    norm = p["znak"] * (p["q"][p["perm"]] - (p["lo"] + p["hi"])[p["perm"]] / 2) / ((p["hi"] - p["lo"])[p["perm"]] / 2)
    e = np.array([z.obserwuj()["enkodery"] for _ in range(200)])
    assert not np.any(np.isclose(e[0], p["q"]))
    blad = e - norm - p["przes"]
    assert abs(blad.mean()) < 0.001 and 0.0015 < blad.std() < 0.0025  # szum 0,002 wokół prawdy z przesunięciem
    assert np.all(np.abs(p["przes"]) > 0)  # nieznane przesunięcie zera


def test_kanaly_nie_zdradzaja_chwytaka():
    perms = []
    for r in range(8):
        w = Swiat(robot=r, rozmiar=(16, 16))
        p = w.prawda()
        perms.append(int(np.flatnonzero(p["perm"] == 5)[0]))
        o = w.zmysly.krok(np.ones(6) * 2.0)
        assert np.all(o["komenda"] == 1.0)  # ten sam zakres [-1, 1] w każdym kanale
        w.zamknij()
    assert len(set(perms)) >= 3  # chwytak nie siedzi zawsze na tym samym kanale


def test_obraz_to_rgb_nie_segmentacja(swiat):
    o = swiat.zmysly.obserwuj()["rgb"][0]
    assert len(np.unique(o.reshape(-1, 3), axis=0)) > 500  # zdjęcie, nie mapa etykiet


def test_brak_xyz_w_obserwacji(swiat):
    z = swiat.zmysly
    o = z.obserwuj()
    xyz = swiat.prawda()["xyz_chwytak"]
    for v in (o["enkodery"], o["komenda"], np.array([o["czas"]])):
        assert not np.any(np.isclose(v[:, None], xyz[None, :], atol=1e-6))
