"""E16: skan zmian do puli światów testowych — sukces zerowy modelu K0 po fazie 1 (ziarna rozłączne z biegiem głównym: 100, 101; oba klocki) na zwykłym świecie i na kandydatach.
Zapis logs/E16/skan.json. Używane do wyboru wielkości zmian NOWYCH rodzajów (napęd, środek masy): spadek sukcesu ≥ 0,10, bez patrzenia na ramiona uczące."""
import json
import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E15  # noqa: E402

KAND = {"naped0.9": [dict(przyczyna="naped", droga=0.9)], "naped0.85": [dict(przyczyna="naped", droga=0.85)], "naped0.8": [dict(przyczyna="naped", droga=0.8)], "naped0.7": [dict(przyczyna="naped", droga=0.7)],
        "srodek10": [dict(przyczyna="srodek", mm=[10.0, 0.0])], "srodek15": [dict(przyczyna="srodek", mm=[15.0, 0.0])], "srodek20": [dict(przyczyna="srodek", mm=[20.0, 0.0])],
        "tarcie2.0": E15.ZMIANY["tarcie2"], "rozmiar1.3": E15.ZMIANY["rozmiar"], "stol10": E15.ZMIANY["stol"], "klocek": E15.ZMIANY["klocek"]}

if __name__ == "__main__":
    torch.set_num_threads(1)
    E15.ZMIANY.update(KAND)
    wyn = {}
    for b, s in (("KW", 100), ("KW", 101), ("PR", 100), ("PR", 101)):
        f = E15.OUT / "pilot" / f"f1_K0_{b}_s{s}.pt"
        if f.exists():
            M, _ = E15.wczytaj_model(f, s, E15.lr_body(b))
        else:
            M, h, _ = E15.faza1("K0", b, s)
        for z in (None,) + tuple(KAND):
            wyn.setdefault(str(z), []).append(E15.ocena(M, b, s, z, 700)["sukces"])
        print(b, s, {k: v[-1] for k, v in wyn.items()}, flush=True)
    sr = {k: float(np.mean(v)) for k, v in wyn.items()}
    sp = {k: sr["None"] - v for k, v in sr.items() if k != "None"}
    Path("logs/E16/skan.json").write_text(json.dumps(dict(sukces_zerowy=sr, spadek=sp), indent=1))
    print("sukces zerowy:", {k: round(v, 3) for k, v in sr.items()})
    print("spadek:", {k: round(v, 3) for k, v in sp.items()})
