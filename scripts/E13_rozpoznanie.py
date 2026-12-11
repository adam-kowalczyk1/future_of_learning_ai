"""E13, rozpoznanie (tylko symulacja, ziarna strojenia 90, 91; darmowe): z których par przyczyn R4b złożyć układ 2 × 2.
Dla każdej z 7 odmian przyczyn i każdej naprawy: prawdziwy sukces (30 celów, do 10 pchnięć) → F (koszt złej naprawy) i EVPI pary przy szansach 50/50:
  EVPI = średnia(najlepsza naprawa dla prawdziwej przyczyny) − najlepsza(jedna naprawa dla obu). Oraz D: o ile logarytm wiarygodności rozróżnia przyczyny pary na jedno
zwykłe pchnięcie do celu i na najlepszy ruch-pytanie. Wynik: logs/E13/rozpoznanie.json."""
import itertools
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import R4b  # noqa: E402

L, U, E9, R4, OUT = R4b.L, R4b.U, R4b.E9, R4b.R4, Path("logs/E13")
ODM = {"tarcie×0,5": dict(przyczyna="tarcie", mnoznik=0.5), "tarcie×2": dict(przyczyna="tarcie", mnoznik=2.0), "kamera 5 mm": dict(przyczyna="kamera", przes_mm=5, kierunek_rad=0.0),
       "kamera 10 mm": dict(przyczyna="kamera", przes_mm=10, kierunek_rad=0.0), "kamera 3°": dict(przyczyna="kamera", obrot_deg=3), "napęd 0,95": dict(przyczyna="naped", droga=0.95),
       "opóźnienie": dict(przyczyna="opoznienie", kroki=3)}


def teta(n, a=None):
    return {"tarcie×0,5": L.Teta(a=a), "tarcie×2": L.Teta(a=a), "kamera 5 mm": L.Teta(przes=(0.005, 0.0)), "kamera 10 mm": L.Teta(przes=(0.010, 0.0)), "kamera 3°": L.Teta(obrot=float(np.radians(3))),
            "napęd 0,95": L.Teta(droga=0.95), "opóźnienie": L.Teta(opozn=3.0)}[n]


def przygotuj(body, seed):
    k = E9.BODIES[body]
    M, _ = R4.baza("stroj", body, seed, 5)
    przew = lambda st, phi, s, d: M(E9.cechy(st, phi, s, d, k.sym))[0]
    return k, przew, R4b.kalibracja(body)[0]


def pchniecia(body, seed, n, ile=60):
    """Zwykłe pchnięcia do celów roboczych (bez napraw) w świecie z przyczyną n — jak w epizodzie R4b."""
    k, przew, kal = przygotuj(body, seed)
    w = U.Ukryty(k, seed=[seed, 13, 1], zmiany=[ODM[n]], lata=True)
    u = R4b.Uczen(w, R4b.Stos(przew, k.sym), np.random.default_rng([seed, 13, 3]), kal)
    w.reset()
    for _ in range(ile):
        u.krok()
    return u.pch


def jedno(x):
    body, seed, n = x
    k, przew, kal = przygotuj(body, seed)
    P = {m: pchniecia(body, seed, m) for m in ODM if m.startswith("tarcie") or m == n}
    w0 = U.Ukryty(k, seed=[seed, 13, 9], lata=True)
    w0.reset()
    bib = L.Biblioteka(w0, przew, k.sym, kal)
    a = {m: bib.dopasuj_tarcie(P[m]) for m in P if m.startswith("tarcie")}
    T = {m: teta(m, a.get(m)) for m in ODM}
    zad, _ = R4b.cele(body, seed, R4b.N_CELOW)
    suk = {}
    for naprawa in ["nic"] + [m for m in ODM if m != "opóźnienie"]:
        stos = R4b.Stos(przew, k.sym)
        if naprawa != "nic":
            stos.n = T[naprawa]
        we = U.Ukryty(k, seed=[seed, 13, 2], zmiany=[ODM[n]], lata=True)
        suk[naprawa] = R4b.ocen(stos, we, zad, np.random.default_rng([seed, 13, 4]))["sukces"]
    sp = np.asarray(kal.s_p)
    lw = {m: [L.wiarygodnosc(bib.blad_pchniecia(T[m], p), sp) for p in P[n]] for m in ODM}
    llr = {m: float(np.mean(np.array(lw[n]) - np.array(lw[m]))) for m in ODM if m != n}
    pyt = {}
    for m in ODM:
        if m != n:
            H = [(n, "", T[n], 0.5), (m, "", T[m], 0.5)]
            obs, naj = np.array([0.0, -0.2, 0.3]), 0.0
            for r in [(r, i) for r in ("znacznik", "pusty") for i in range(L.NZ)] + [(r, f) for r in ("lekkie", "dlugie") for f in (0.0, np.pi / 2)]:
                naj = max(naj, bib.zysk_informacji(H, np.array([0.5, 0.5]), r, obs) / np.log(2))
            pyt[m] = naj
    return dict(body=body, seed=seed, przyczyna=n, sukces_po_naprawie=suk, llr_na_pchniecie=llr, bity_z_pytania=pyt, skala_tarcia=a)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    zad = [(b, s, n) for s in (90, 91) for b in ("KW", "PR") for n in ODM]
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 6) as pool:
        W = pool.map(jedno, zad, chunksize=1)
    (OUT / "rozpoznanie.json").write_text(json.dumps(W, ensure_ascii=False, indent=1))
    for b in ("KW", "PR"):
        S = {n: {r: np.mean([w["sukces_po_naprawie"][r] for w in W if w["body"] == b and w["przyczyna"] == n]) for r in W[0]["sukces_po_naprawie"]} for n in ODM}
        print("==", b, "sukces: wiersz = prawdziwa przyczyna, kolumna = naprawa", list(S["opóźnienie"]))
        for n in ODM:
            print(f"  {n:13s}", {r: round(v, 2) for r, v in S[n].items()})
        naz = lambda n: "nic" if n == "opóźnienie" else n
        for n, m in itertools.combinations(ODM, 2):
            if n.split("×")[0] == m.split("×")[0] == "tarcie" or (n.startswith("kamera") and m.startswith("kamera")):
                continue
            evpi = 0.5 * (max(S[n].values()) + max(S[m].values())) - max(0.5 * (S[n][r] + S[m][r]) for r in S[n])
            zla = 0.5 * (S[n][naz(n)] - S[n][naz(m)] + S[m][naz(m)] - S[m][naz(n)])
            D = np.mean([w["llr_na_pchniecie"][o] for w in W if w["body"] == b for (p, o) in ((n, m), (m, n)) if w["przyczyna"] == p])
            q = np.mean([w["bity_z_pytania"][o] for w in W if w["body"] == b for (p, o) in ((n, m), (m, n)) if w["przyczyna"] == p])
            print(f"     {n} / {m}: EVPI {evpi:+.3f}, koszt złej naprawy F {zla:+.3f}, D na pchnięcie {D:.2f}, bity z najlepszego pytania {q:.2f}")
