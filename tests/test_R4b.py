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
