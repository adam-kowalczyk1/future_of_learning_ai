"""R4b: pętla epizodu — zero pamięci między epizodami, budżet prób, deklaracje."""
import importlib.util
import json
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location("R4b", Path(__file__).resolve().parents[1] / "scripts" / "R4b.py")
R4b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R4b)
pytestmark = pytest.mark.skipif(not (R4b.R4.SRC / "wybor.json").exists(), reason="brak danych E9 (modele sprzed zmiany)")
MALE = dict(zrodlo="stroj", budzet=12, oceny=(0, 12), n_celow=2)
Z = [dict(przyczyna="kamera", przes_mm=10, kierunek_rad=0.7), dict(przyczyna="naped", droga=0.95), dict(przyczyna="opoznienie", kroki=3)]
txt = lambda o: json.dumps({k: v for k, v in o.items() if k != "czas_symulacji_s"}, sort_keys=True, default=lambda x: x.tolist() if hasattr(x, "tolist") else float(x))


@pytest.mark.parametrize("uczen", R4b.UCZNIOWIE)
def test_zero_pamieci_miedzy_epizodami(uczen):
    """Wynik epizodu nie zależy od tego, jakie epizody były przed nim ani w jakiej kolejności."""
    sam = txt(R4b.epizod(uczen, "KW", 90, Z[1], **MALE))
    for z in (Z[0], Z[2]):
        R4b.epizod(uczen, "KW", 90, z, **MALE)
    assert txt(R4b.epizod(uczen, "KW", 90, Z[1], **MALE)) == sam


@pytest.mark.parametrize("uczen", R4b.UCZNIOWIE)
def test_budzet_i_deklaracje(uczen):
    o = R4b.epizod(uczen, "KW", 90, Z[0], **MALE)
    assert len(o["dziennik"]) == 12 and o["proby"] <= 12  # każdy krok to najwyżej jedna prawdziwa próba (brak ruchu nie zużywa próby)
    assert o["proby"] == sum(o["liczniki"][k] for k in ("pchniecia", "pytania", "sprawdzenia"))
    assert (o["deklaracja_koncowa"] in R4b.U.LISTA) == (uczen in ("BAYES", "IDENT"))
    assert set(o["oceny"]) == {"0", "12"} and 0 <= o["oceny"]["12"]["sukces"] <= 1


def test_wersja_trudniejsza():
    """Dwa epizody z parą tarcie + kamera, jeden spoza listy, jeden z listy; deklaracje z poszerzonego zbioru; rozkład BAYES sumuje się do 1."""
    ep = R4b.losuj_epizody_trudne(90)
    p = [z["przyczyna"] for z in ep]
    assert p.count("tarcie+kamera") == 2 and p.count("stol") == 1 and len(set(p) & set(R4b.U.LISTA)) == 1 and ep == R4b.losuj_epizody_trudne(90)
    para = next(z for z in ep if z["przyczyna"] == "tarcie+kamera")
    for u, ust in (("BAYES", dict(zadna=2.5)), ("IDENT", dict(zadna=1.5))):
        o = R4b.epizod(u, "KW", 90, para, ust=ust, **MALE)
        assert o["deklaracja_koncowa"] in R4b.U.LISTA + ("tarcie+kamera", "zadna")
        r = [d["rozklad"] for d in o["dziennik"] if d.get("rozklad")]
        assert not r or (abs(sum(r[-1].values()) - 1) < 1e-6 and "zadna" in r[-1])


def test_dodatek_krotsza_lista():
    """Krótsza lista przyczyn: BAYES ma hipotezy tylko z niej, a bieg bierze te same epizody co bieg główny (te same numery)."""
    ep = R4b.U.losuj_epizody(90)
    o = R4b.bieg("BAYES", "KW", 90, "stroj", dict(mozliwe="tarcie"), tag="test_dodatek", budzet=12, oceny=(0, 12), n_celow=2)
    R4b.plik("test_dodatek", "KW", "BAYES", dict(mozliwe="tarcie"), 90).unlink()
    assert [e["zmiana"] for e in o["epizody"]] == [z for z in ep if z["przyczyna"] == "tarcie"]
    assert o["epizody"][0]["deklaracja_koncowa"] == "tarcie"
    r = [d["rozklad"] for d in o["epizody"][0]["dziennik"] if d.get("rozklad")]
    assert all(abs(x["tarcie"] - 1) < 1e-9 for x in r)
