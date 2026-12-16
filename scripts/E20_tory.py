"""E20: zapis prawdziwych przebiegów do wizualizacji. Te same wagi, światy i losowania co w biegu głównym, pierwsza konfiguracja (bez wybierania udanych); wynik musi się zgadzać z zapisanym.
  python scripts/E20_tory.py [--pilot] → logs/E20/tory/s430.json"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E20 as G  # noqa: E402

T, P = G.T, G.P
ARMS = ("A1000", "B1000", "B4000", "SPEC1000", "PRAWDA")


def main(seed, out):
    mod, _ = G.dziecinstwo(seed, out)
    r, W = json.loads((Path(out) / f"s{seed}.json").read_text()), {}
    for j, (nm, p) in enumerate(G.SWIATY.items()):
        kl = G.klocek(p)
        fab = {"A1000": lambda: G.Zamrozony(mod[1000]["mix"]), "B1000": lambda: G.Kontekst(mod[1000]["odk"], "odkryty"), "B4000": lambda: G.Kontekst(mod[4000]["odk"], "odkryty"), "SPEC1000": lambda: G.Zamrozony(G.specjalista(seed, j, p, out)), "PRAWDA": lambda: P.Bogaty(min(p["deg"], 14))}
        for arm in ARMS:
            w, w2 = G.swiat(p, 120_000 + 100 * seed + j), G.swiat(p, 130_000 + 100 * seed + j) if arm == "PRAWDA" else None
            for iz, zad in enumerate(P.ZADANIA):
                cel, model, tor = G.zadanie(zad, np.random.default_rng([seed, 242, j, iz, 0]), kl.half), fab[arm](), []
                model.reset()
                if G.diag(arm):
                    w.rng = np.random.default_rng([seed, 243, j, iz, 0])
                    for x, y in zip(*T.sesja(w, kl, np.random.default_rng([seed, 244, j, iz, 0]), G.diag(arm))[:2]):
                        model.obserwuj(x, y)
                w.rng = np.random.default_rng([seed, 245, j, iz, 0])
                wy = P.proba("PRAWDA" if arm == "PRAWDA" else arm, model, w, cel, np.random.default_rng([seed, 246, j, iz, 0]), 4, w2, tor)
                z = [q for q in r["wyniki"].get(arm, []) if (q["swiat"], q["zadanie"], q["konf"]) == (nm, zad, 0)]
                zg = bool(z) and (z[0]["sukces"], z[0]["pchniec"]) == (wy["sukces"], wy["pchniec"])
                W[f"{arm}|{zad}|{nm}"] = dict(ruchy=tor, wynik=wy, zgodny=zg, half=list(kl.half[:2]), cel=dict(start=cel.start.tolist(), poz=cel.poz.tolist(), tol_mm=cel.tol_mm, kat=cel.kat, zakazane=[list(q) for q in cel.zakazane], promien=cel.promien))
    f = Path(out) / "tory" / f"s{seed}.json"
    f.parent.mkdir(exist_ok=True)
    f.write_text(json.dumps(W))
    print(f, "zgodne z biegiem głównym:", sum(v["zgodny"] for v in W.values()), "z", len(W))


if __name__ == "__main__":
    main(*((G.PILOT, str(G.OUT / "pilot2")) if "--pilot" in sys.argv else (G.SEEDY[0], str(G.OUT))))
