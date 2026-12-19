"""E27: dane do raportu HTML z prawdziwych przebiegów MuJoCo (robot 0) i plików wynikowych. → logs/E27/wizualizacja.json, potem E27_RESULTS.html (raport_html.py)."""
import json
import pickle
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import modele as M  # noqa: E402
from cialo import Cialo  # noqa: E402
from e27_2 import dostroj, dostroj_lancuch  # noqa: E402
from egzamin import dziecinstwo  # noqa: E402

K = Path(__file__).resolve().parents[2] / "logs/E27"; S = 0; R = lambda a: np.round(np.asarray(a) * 1e3, 1).tolist()


def ruchy(c, polecenia, modele):
    """Prawdziwe ruchy (znaczniki co 0,03 s) i przewidywania czubka modeli z odczytów enkoderów na końcu."""
    o = []
    for x in polecenia:
        e, y, z, od, tor = c.wykonaj(x, zapis=True)
        if od:
            continue
        ciało = [R(c.prawda(q)[[0, 1, 2, 3]]) for q, _ in tor]  # bark, łokieć, nadgarstek, czubek
        o.append(dict(tor=ciało, czubek=R(y), przewidywania={n: R(m.pred(e[None])[0][0]) for n, m in modele.items()}, niepewnosc={n: round(float(1e3 * m.pred(e[None])[1][0]), 1) for n, m in modele.items()}))
    return o


if __name__ == "__main__":
    c = Cialo(S); D = dziecinstwo(c, 1000, S); ok = ~D["O"]; E, Y = D["E"][ok], D["Y"][ok]; kol = json.loads((K / "e27_1" / f"s{S}_n1000.json").read_text())["modele"]["M5"]["kolejnosc"]
    m1 = M.M1(seed=S).fit(E, Y); ml = M.M4(kol, seed=S, bootstrap=3).fit(E, Y); T = pickle.load(open(K / f"egzamin_s{S}.pkl", "rb")); r = np.random.default_rng(5); out = dict(robot=S)
    out["przestrzen"] = dict(dziecinstwo=R(Y[::3]), osiagalna=R(np.r_[T["T0"]["Y"], T["T3"]["Y"]]), baza=R(c.prawda(np.zeros(6))[0]))
    for nm, md in (("MLP", m1), ("łańcuch", ml)):
        P, U = md.pred(T["T3"]["E"]); out.setdefault("egzamin_T3", {})[nm] = dict(blad=np.round(1e3 * np.linalg.norm(P - T["T3"]["Y"], axis=1), 1).tolist(), niepewnosc=np.round(1e3 * U, 1).tolist())
    out["egzamin_T3"]["czubek"] = R(T["T3"]["Y"])
    c.reset(); out["ruchy_w_pudelku"] = ruchy(c, r.uniform(-0.5, 0.5, (4, 6)), {"MLP": m1, "łańcuch": ml})
    c.reset(); out["ruchy_poza"] = ruchy(c, [x for x in r.uniform(-0.95, 0.95, (30, 6)) if np.abs(x).max() > 0.8][:4], {"MLP": m1, "łańcuch": ml})
    b = Cialo(S, "dlugosc+"); b.r = np.random.default_rng(9); En, Yn = [], []
    while len(Yn) < 25:
        x = r.uniform(-0.5, 0.5, 6); e, y, z, od = b.wykonaj(x)
        if not od:
            En.append(e); Yn.append(y)
    En, Yn = np.array(En), np.array(Yn); po = {"łańcuch przed adaptacją": ml, "łańcuch po 25 (Ł nowe)": dostroj_lancuch(ml, En, Yn, "nowe"), "MLP po 25 (okno 20)": dostroj(m1, En[-20:], Yn[-20:])}
    b.reset(); out["zmiana_ciala"] = dict(opis="przedramię +10%", ruchy=ruchy(b, r.uniform(-0.6, 0.6, (4, 6)), po))
    (K / "wizualizacja.json").write_text(json.dumps(out, ensure_ascii=False)); print("zapisano", len(json.dumps(out)) // 1024, "KB")
