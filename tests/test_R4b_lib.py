"""R4b: wspólna biblioteka hipotez — przewidywania zgodne ze światem z ukrytą przyczyną, naprawy odzyskują parametry, BAYES rozpoznaje przyczynę."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

from src.sim import pchanie as P
from src.sim import pchanie_ukryte as U

spec = importlib.util.spec_from_file_location("R4b_lib", Path(__file__).resolve().parents[1] / "scripts/R4b_lib.py")
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)
E9 = L.E9
ST = np.array([0.0, -0.20, 0.3])
PRZEW = E9.heur(500.0)


def swiat(*zm, szum=False, seed=0):
    kw = {} if szum else dict(sigma_xy=0.0, sigma_th=0.0, sigma_t=0.0)
    w = U.Ukryty(P.KWADRAT, seed=seed, zmiany=zm, lata=False, **kw)
    w.reset(ST)
    return w


@pytest.fixture(scope="module")
def bib():
    kal, n = L.kalibruj(swiat())
    assert n == 2 * L.NZ + 20 and np.linalg.norm(kal.e0, axis=1).max() < 0.004
    return L.Biblioteka(swiat(), PRZEW, P.KWADRAT.sym, kal)


def test_pchniecie_nominalne_i_przesuniecie_kamery(bib):
    phi, sk, d = 0.4, 0.01, 0.05
    po = bib.pchniecie(L.NOMINALNA, ST, phi, sk, d)
    assert np.allclose(po, E9.nastepny(ST, phi, PRZEW(ST, np.array([phi]), np.array([sk]), np.array([d]))[0]))
    u = E9.kierunki(ST, phi)[0]  # obraz przesunięty o 5 mm wzdłuż pchnięcia: prawdziwy klocek jest bliżej, więc końcówka pcha go o 5 mm dalej
    po = bib.pchniecie(L.Teta(przes=tuple(0.005 * u)), ST, phi, sk, d)
    assert abs((po[:2] - ST[:2]) @ u - (d + 0.005)) < 1e-9
    assert np.allclose(bib.pchniecie(L.Teta(a=(2.0, 2.0, 2.0)), ST, phi, sk, d)[:2] - ST[:2], 2 * d * u)
    assert np.allclose(bib.pchniecie(L.Teta(przes=(0.0, 0.08)), ST, 0.0, 0.0, d), np.r_[ST[:2], ST[2]])  # pchnięcie mija klocek


def test_znacznik_zgodny_ze_swiatem_i_naprawy(bib):
    for zm, th in ((dict(przyczyna="naped", droga=0.95), L.Teta(droga=0.95)), (dict(przyczyna="kamera", przes_mm=10, kierunek_rad=1.0), L.Teta(przes=(0.01 * np.cos(1.0), 0.01 * np.sin(1.0)))),
                   (dict(przyczyna="kamera", obrot_deg=-3.0), L.Teta(obrot=float(np.radians(-3.0)))), (dict(przyczyna="opoznienie", kroki=3), L.Teta(opozn=3))):
        w, zn = swiat(zm), []
        for i in range(L.NZ):
            w.reset(np.r_[2 * U.SRODEK - U.ZNACZNIKI[i], 0.0])
            r, r2 = w.pytanie_znacznik(ktory=i), w.pytanie_pusty(ktory=i)
            k, roz, t = bib.znacznik(th, i)
            assert k == r["kontakt"] and np.linalg.norm(roz - r["roznica"]) < 0.0015 and abs(t - r2["czas"]) < 0.005, (zm, i, roz, r["roznica"], t, r2["czas"])
            zn.append(dict(i=i, roznica=r["roznica"], czas=r2["czas"]))
        if zm["przyczyna"] == "naped":
            assert abs(bib.dopasuj_naped(zn) - 0.95) <= 0.01 and abs(bib.dopasuj_naped(zn[:1]) - 0.95) <= 0.01
        if "przes_mm" in zm:
            assert np.allclose(bib.dopasuj_kamere(zn[:1])[0], th.przes, atol=5e-4) and np.allclose(bib.dopasuj_kamere(zn)[0], th.przes, atol=5e-4)
        if "obrot_deg" in zm:
            p, o = bib.dopasuj_kamere(zn)
            assert abs(np.degrees(o) + 3.0) < 0.5 and np.linalg.norm(p) < 1e-3
        if zm["przyczyna"] == "opoznienie":
            assert 1.5 < bib.dopasuj_opoznienie(zn) < 4.5


def test_tarcie_skala_z_pchniec(bib):
    rng, pch = np.random.default_rng(0), []
    for _ in range(12):
        phi, sk, d = rng.uniform(-3, 3), rng.uniform(-0.01, 0.01), rng.uniform(0.03, 0.08)
        po = E9.nastepny(ST, phi, np.array([1.5, 1.0, 0.6]) * PRZEW(ST, np.array([phi]), np.array([sk]), np.array([d]))[0])
        pch.append(dict(obs=ST, phi=phi, sk=sk, d=d, po=po))
    a = bib.dopasuj_tarcie(pch)
    assert abs(a[0] - 1.5) < 0.05 and abs(a[2] - 0.6) < 0.1 and np.abs(bib.blad_pchniecia(L.Teta(a=(1.5, 1.0, 0.6)), pch[0])).max() < 1e-9


@pytest.mark.parametrize("zm", [dict(przyczyna="naped", droga=0.95), dict(przyczyna="kamera", przes_mm=5, kierunek_rad=2.0), dict(przyczyna="kamera", obrot_deg=3.0),
                                dict(przyczyna="opoznienie", kroki=3), dict(przyczyna="tarcie", mnoznik=2.0)])
def test_bayes_rozpoznaje_po_kilku_ruchach_bez_pchniec(bib, zm):
    """Z szumem pomiaru; tylko dotknięcia znacznika i ruchy bez klocka (model w teście to prosta reguła, więc pchnięć nie używam).
    Tarcie rozpoznawane tu przez eliminację: znaczniki i czas w normie."""
    w, B = swiat(zm, szum=True, seed=3), L.Bayes(bib)
    assert abs(sum(B.przyczyny().values()) - 1) < 1e-9 and max(B.przyczyny().values()) == pytest.approx(0.25)
    for _ in range(10):
        obs = w.obs()
        ruch = max(((r, i) for r in ("znacznik", "pusty") for i in range(L.NZ) if np.linalg.norm(U.ZNACZNIKI[i] - obs[:2]) > 0.06), key=lambda r: bib.zysk_informacji(B.H, B.post, r, obs))
        r = (w.pytanie_znacznik if ruch[0] == "znacznik" else w.pytanie_pusty)(ktory=ruch[1])
        B.po_ruchu((r["ruch"], r["i"]), L.pomiar(r))
    pr = B.przyczyny()
    assert max(pr, key=pr.get) == zm["przyczyna"] and pr[zm["przyczyna"]] > 0.8, pr
    B.reset()
    assert max(B.przyczyny().values()) == pytest.approx(0.25)
