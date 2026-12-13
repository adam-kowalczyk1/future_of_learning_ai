"""E15: wybór zmian rdzenia wg reguły z PREREG (Iteracja 108, dopisek): sukces zerowy modelu K1 (po fazie 1, 2000 pchnięć) na zwykłym świecie i na każdej zmianie z puli,
średnia z jednostek pilota; rdzeń = 5 zmian o największym spadku, spadek ≥ 0,10, co najmniej trzy rodzaje. Zapis logs/E15/wybor_zmian.json (lista) i wybor_zmian_dane.json."""
import json
import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E15  # noqa: E402

RODZAJ = dict(tarcie2="dynamika", masa3="dynamika", srodek="rozklad_masy", rozmiar="rozklad_masy", naped="naped", klocek="ksztalt", stol="grawitacja")

if __name__ == "__main__":
    torch.set_num_threads(1)
    jedn = [("KW", 100), ("KW", 101), ("PR", 100)]
    dane = {z: [] for z in (None,) + E15.LISTA_ZMIAN}
    for b, s in jedn:
        M, _ = E15.wczytaj_model(E15.OUT / "pilot" / f"f1_K1_{b}_s{s}.pt", s)
        for z in dane:
            dane[z].append(E15.ocena(M, b, s, z, 500)["sukces"])
            print(b, s, z, dane[z][-1], flush=True)
    sr = {str(z): float(np.mean(v)) for z, v in dane.items()}
    spadek = {z: sr["None"] - sr[z] for z in E15.LISTA_ZMIAN}
    kand = sorted(E15.LISTA_ZMIAN, key=lambda z: -spadek[z])
    wybor = []
    for z in kand:  # największe spadki ≥ 0,10; różnorodność: najwyżej dwie zmiany tego samego rodzaju
        if spadek[z] >= 0.10 and sum(RODZAJ[q] == RODZAJ[z] for q in wybor) < 2 and len(wybor) < 5:
            wybor.append(z)
    for z in kand:  # uzupełnienie do 5, jeśli zbyt mało spełnia warunki
        if len(wybor) < 5 and z not in wybor:
            wybor.append(z)
    (E15.OUT / "wybor_zmian_dane.json").write_text(json.dumps(dict(sukces_zerowy=sr, spadek=spadek, wybor=wybor, jednostki=jedn), indent=1))
    (E15.OUT / "wybor_zmian.json").write_text(json.dumps(wybor))
    print("sukces zerowy K1:", {k: round(v, 3) for k, v in sr.items()})
    print("spadek:", {k: round(v, 3) for k, v in spadek.items()})
    print("rdzeń:", wybor, "| spełniających ≥ 0,10:", [z for z in kand if spadek[z] >= 0.10])
