"""Ostatnia próba W5z na danych diagnostycznych robota 199 (N = 300): dwa sposoby śledzenia (surowy jak e28b; gładki + kontrola w przód i z powrotem 3 px)
× dwa sposoby wyboru członu do modelu ciała („dane”, „margines”). Egzamin pilotażowy robota 199 (T0, T3), mediany px. → logs/E28/w5z/diagnoza/proba.json"""
import json
import pickle
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e28b as B  # noqa: E402
import w5z as Wz  # noqa: E402

R = Path(__file__).resolve().parents[2]
if __name__ == "__main__":
    S = np.load(R / "logs/E28/w5z/diagnoza/sledzenie.npz"); T = pickle.load(open(R / "logs/E28/e28b/pilot/egzamin_s199.pkl", "rb")); perm = np.load(R / "logs/E28/e28b/pilot/dane_s199.npz")["perm"]
    kol = [int(np.flatnonzero(perm == j)[0]) for j in range(6)]; ns = 60; wyn = {"W0": {t: float(np.median(np.linalg.norm(T[t]["u0"] - T[t]["u1"], axis=1))) for t in ("T0", "T3")}}
    for m in ("surowy", "gladki_fb"):
        D = dict(U=S[f"U_{m}"], E=S["E"], F=np.zeros(S[f"U_{m}"].shape[:3] + (16,), np.float16))
        for wyb in ("dane", "margines"):
            Wz.WYBOR_CZLONU = wyb; M = Wz.W5z(D, ns, 199, kol)
            wyn[f"{m}_{wyb}"] = dict(zagniezdzenie_trafione=B.kolejnosc_zagniezdzenie(D, ns)[0] == kol, info={k: v for k, v in M["info"].items() if k != "kolejnosc"},
                                    W5z_mediana_px={t: float(np.median(np.linalg.norm(B.W5_pred(M, T[t]["u0"], T[t]["e0"], T[t]["e1"]) - T[t]["u1"], axis=1))) for t in ("T0", "T3")})
            print(m, wyb, wyn[f"{m}_{wyb}"]["W5z_mediana_px"], flush=True)
    (R / "logs/E28/w5z/diagnoza/proba.json").write_text(json.dumps(wyn, ensure_ascii=False, indent=1))
