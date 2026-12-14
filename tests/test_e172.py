"""E17-2: bramka akceptacji — kontrola akceptacji i odrzucenia wymuszonych (stan wag i optymalizatora), kolejność predykcji przed skutkiem, limit pchnięć."""
import os
import sys
import tempfile
from pathlib import Path

os.environ["E17_OUT"] = tempfile.mkdtemp()
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import numpy as np  # noqa: E402
import torch  # noqa: E402
import E17  # noqa: E402
from E16 import E15  # noqa: E402
import E16  # noqa: E402

torch.set_num_threads(1)
N = 30


def bieg(force):
    E17.swiaty()
    M = E16.baza("KW", 100)
    sd = E17.sondy("KW", 100, "e171_stol14", True)
    dbg = {}
    r, Mf = E17.bramka(M, "KW", 100, "e171_stol14", 0, n=N, oceny=(0, N), stare_t=(), sd=sd, t_bl=(0, N), lr_scale=0.25, force=force, debug=dbg)
    return r, dbg


def test_odrzucenie_wymuszone_zachowuje_stan():
    r, dbg = bieg("odrzuc")
    assert r["aktualizacje_zaakceptowane"] == 0 and r["aktualizacje_podjete"] >= 5
    assert all(h["przed"] == h["po"] and h["przed"] != h["C"] and not h["akc"] for h in dbg["hashe"])
    assert r["krzywa"]["0"] == r["krzywa"]["0"] and r["pchniecia"] == N


def test_akceptacja_wymuszona_podmienia_model():
    r, dbg = bieg("akceptuj")
    assert r["aktualizacje_zaakceptowane"] == len(r["bloki"]) >= 4
    assert all(h["po"] == h["C"] and h["przed"] != h["po"] and h["akc"] for h in dbg["hashe"])
    assert r["kroki_uczenia"] == r["aktualizacje_zaakceptowane"] * 60


def test_predykcje_przed_skutkiem_i_dane_kontrolne():
    r, dbg = bieg(None)
    z = dbg["zdarzenia"]
    assert len(z) >= N and all(z[i] == "przed" and z[i + 1] == "pchnij" for i in range(0, len(z) - 1, 2))  # każde pchnięcie: najpierw zapis predykcji
    for b in r["bloki"]:
        assert len(b["pred_M"]) == len(b["pred_C"]) == len(b["skutek"]) == b["n_kontr"] <= 5
        assert isinstance(b["akceptacja"], bool)


def test_regula_R1():
    R = E17.decyzja_R1
    assert R([1] * 5, [0.5, 0.5, 0.5, 2, 2]) == (False, True)      # większość lepsza, ale średnia gorsza (1,1 > 1) -> niejednoznaczne -> odrzuć
    assert R([1] * 5, [0.1, 0.1, 2, 2, 2]) == (False, False)       # średnia gorsza i mniejszość lepsza -> odrzuć
    assert R([1] * 5, [0.1, 0.1, 0.1, 2, 2]) == (True, False)      # średnia 0,86 lepsza i 3/5 lepszych -> akceptuj
    assert R([1, 1, 1, 1, 10], [2, 2, 2, 2, 0.1]) == (False, True)  # średnia lepsza, ale tylko 1/5 lepszych -> niejednoznaczne -> odrzuć
    assert R([1] * 5, [1] * 5) == (False, True)                    # remis -> odrzuć
    assert R([], []) == (False, False)
