"""Analiza dodatkowa „R4: jeden model wobec pięciu tuż po zmianie tarcia” (skill, eksperymenty.md). Tylko symulacja.
Powtarza pierwsze 50 pchnięć po zmianie (deterministycznie; sprawdzone z zapisanym biegiem), zapamiętuje wagi po 0, 5, 10, 25, 50 pchnięciach, dokłada odtworzone wagi po 300
(main_…_po.pt) i na TYCH SAMYCH 50 stanach i celach (logs/R4/cele_*) porównuje B_JEDEN (1 sieć), C_LOS (5 sieci, te same losowe ćwiczenia) i C_PIEC (5 sieci, ćwiczenia po rozbieżności):
(a) błąd przewidywania na tych samych 100 pchnięciach; (b) wybraną komendę z tych samych 512 kandydatów; (c) prawdziwy błąd do celu po 1, 2, … 10 pchnięciach.
Użycie: R4_gdzie.py bieg [-P 8] | analiza   → logs/R4/gdzie_*.json, logs/R4/gdzie_analiza.json"""
import copy
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import R4  # noqa: E402

E9, OUT = R4.E9, R4.OUT
UCZ, CZASY, MAXP = ("B_JEDEN", "C_LOS", "C_PIEC"), (0, 5, 10, 25, 50), 10


def wagi(uczen, body, seed, z):
    """Wagi po 0 … 50 pchnięciach (powtórka biegu R4) i po 300 (odtworzone). Zwraca {t: model}."""
    M, st = {}, []
    baza0, ocen0 = R4.baza, R4.ocen
    R4.baza = lambda *a, **k: M.setdefault("m", baza0(*a, **k)) and M["m"]
    R4.ocen = lambda *a, **k: st.append(copy.deepcopy(M["m"][0].Z.state_dict())) or {}
    try:
        wyb = json.loads((OUT / "wybor.json").read_text())[body]
        o = R4.bieg(uczen, body, seed, z, f=wyb["f_B" if uczen == "B_JEDEN" else "f_C"], tag="tmpgdzie", n_po=50, oceny=CZASY, n_powrot=0)
    finally:
        R4.baza, R4.ocen = baza0, ocen0
    for f in OUT.glob(f"tmpgdzie_{body}_z{z}_{uczen}_s{seed}*"):
        f.unlink()
    zap = json.loads((OUT / f"main_{body}_z{z}_{uczen}_s{seed}.json").read_text())
    a, b = ([p for p in q["pchniecia"] if p[0] == 1 and p[1] < 50] for q in (o, zap))
    assert json.dumps(a) == json.dumps(b), f"powtórka inna niż zapis: {uczen} {body} {seed} {z}"
    st = dict(zip(CZASY, st[1:]))  # st[0] = „przed” (te same wagi co t = 0)
    st[300] = torch.load(OUT / f"main_{body}_z{z}_{uczen}_s{seed}_po.pt")
    out = {}
    for t, w in st.items():
        m = R4.ModelE(seed, 1e-3, 1 if uczen == "B_JEDEN" else 5)
        m.Z.load_state_dict(w)
        out[t] = m
    return out


def ocena(x):
    body, z, seed = x
    f = OUT / f"gdzie_{body}_z{z}_s{seed}.json"
    if f.exists():
        return f.name
    torch.set_num_threads(1)
    k = E9.BODIES[body]
    sym, zad = k.sym, R4.cele(body, seed)[0]
    W = {u: wagi(u, body, seed, z) for u in UCZ}
    we = R4.Pchanie(k, seed=1, lata=True)
    R4.podkladka(we, k, z)
    ust = lambda *kl: setattr(we, "rng", np.random.default_rng([seed, *kl]))  # te same zakłócenia dla wszystkich wariantów
    # te same stany, obserwacje, kandydaci i prawdziwe skutki dwóch losowych pchnięć
    prob, start = [], []
    for g, (st0, cel) in enumerate(zad):
        ust(g, 0)
        we.reset(st0)
        st = we.obs()
        c = E9.kandydaci(we, st, np.random.default_rng([seed, g, 1]))
        start.append((st, c))
        for j in range(2 if c is not None else 0):
            ust(g, 2 + j)
            we.reset(st0)
            a = we.stan()
            r = we.pchnij(c[0][j], c[1][j], c[2][j], przed=st)
            if r["wykonane"] and not r["poza"]:
                prob.append((st, c[0][j], c[1][j], c[2][j], E9.skutek(a, we.stan(), c[0][j], sym)))
    F = np.array([E9.cechy(p[0], p[1], p[2], p[3], sym) for p in prob])
    Y = np.array([p[4] for p in prob])
    wyn = dict(body=body, z=z, seed=seed, n_pchniec=len(prob), warianty={})
    for u in UCZ:
        for t, m in W[u].items():
            przew = lambda st, phi, s, d, m=m: m(E9.cechy(st, phi, s, d, sym))[0]
            e = m(F)[0] - Y
            o = dict(blad_mm=float(1e3 * np.hypot(e[:, 0], e[:, 1]).mean()), blad_deg=float(np.degrees(np.abs(E9.roznica_kata(e[:, 2], 0, sym))).mean()), wybor=[], krzywa=[], n_do_celu=[])
            for g, (st0, cel) in enumerate(zad):
                krz, traf, st1 = [], None, None
                ust(g, 10)
                we.reset(st0)
                krz.append(float(sum(E9.koszt(we.stan(), cel, sym))))
                for n in range(MAXP):
                    st, c = start[g] if n == 0 else (we.obs(), None)
                    if E9.blisko(*E9.koszt(st, cel, sym), R4.KRYT):
                        traf = n
                        break
                    c = c if n == 0 else E9.kandydaci(we, st, np.random.default_rng([seed, g, 100 + n]))
                    if c is None:
                        break
                    p, a = E9.koszt(E9.nastepny(st, c[0], przew(st, *c)), cel, sym)
                    i = int(np.argmin(p + a))
                    ust(g, 200 + n)
                    r = we.pchnij(c[0][i], c[1][i], c[2][i], przed=st)
                    krz.append(float(sum(E9.koszt(we.stan(), cel, sym))))
                    if n == 0:
                        o["wybor"].append([g, i, float(c[0][i]), float(c[1][i]), float(c[2][i]), float((p + a)[i]), krz[0], krz[1]])
                    if r["poza"]:
                        break
                o["krzywa"].append(krz + [krz[-1]] * (MAXP + 1 - len(krz)))
                o["n_do_celu"].append(traf)
            wyn["warianty"][f"{u}|{t}"] = o
    f.write_text(json.dumps(wyn))
    return f.name


def analiza():
    from src.analysis.trials import sign_flip_p
    S = [json.loads(f.read_text()) for f in sorted(OUT.glob("gdzie_[KP]*_s*.json"))]
    T, wyn = CZASY + (300,), {}
    for b, z in [(b, z) for b in ("KW", "PR") for z in (0.5, 2.0)]:
        X = sorted([s for s in S if s["body"] == b and s["z"] == z], key=lambda s: s["seed"])
        w = wyn[f"{b} tarcie ×{z}"] = dict(ziaren=len(X))
        for t in T:
            q = w[str(t)] = {}
            for u in UCZ:
                V = [s["warianty"][f"{u}|{t}"] for s in X]
                K = np.array([np.mean(v["krzywa"], 0) for v in V])  # [ziarno, pchnięcie]
                q[u] = dict(blad_mm=float(np.mean([v["blad_mm"] for v in V])), blad_deg=float(np.mean([v["blad_deg"] for v in V])), blad_do_celu=[round(float(x), 1) for x in K.mean(0)],
                            sukces=float(np.mean([np.mean([n is not None for n in v["n_do_celu"]]) for v in V])))
            for a, c in (("C_PIEC", "B_JEDEN"), ("C_LOS", "B_JEDEN")):
                d, kom = {}, []
                for s in X:
                    A, B = ({r[0]: r for r in s["warianty"][f"{u}|{t}"]["wybor"]} for u in (a, c))
                    for g in A.keys() & B.keys():
                        x, y = A[g], B[g]
                        kom.append([x[1] == y[1], abs(np.degrees(E9.roznica_kata(x[2], y[2]))), 1e3 * abs(x[3] - y[3]), 1e3 * abs(x[4] - y[4]), x[7] - y[7]])
                kom = np.array(kom, float)
                d["komendy"] = dict(te_same=float(kom[:, 0].mean()), kat_mediana=float(np.median(kom[:, 1])), punkt_mm_mediana=float(np.median(kom[:, 2])), dlugosc_mm_mediana=float(np.median(kom[:, 3])))
                par = lambda f: np.array([f(s["warianty"][f"{a}|{t}"]) - f(s["warianty"][f"{c}|{t}"]) for s in X])
                for n, f in (("blad_mm", lambda v: v["blad_mm"]), ("blad_deg", lambda v: v["blad_deg"]), ("po_1_pchnieciu", lambda v: np.mean(v["krzywa"], 0)[1]), ("po_2", lambda v: np.mean(v["krzywa"], 0)[2]), ("po_3", lambda v: np.mean(v["krzywa"], 0)[3]),
                             ("po_5", lambda v: np.mean(v["krzywa"], 0)[5]), ("po_10", lambda v: np.mean(v["krzywa"], 0)[10]), ("pomylka_pierwszego", lambda v: np.mean([abs(r[7] - r[5]) for r in v["wybor"]]))):
                    r = par(f)
                    d[n] = dict(roznica=float(r.mean()), p=sign_flip_p(r)["p_dwustronne"], ujemne=int((r < 0).sum()))
                q[f"{a} − {c}"] = d
    (OUT / "gdzie_analiza.json").write_text(json.dumps(wyn, ensure_ascii=False, indent=1))
    for n, w in wyn.items():
        print("\n==", n, "ziaren", w["ziaren"])
        for t in T:
            q = w[str(t)]
            print(f" t={t:3d} błąd mm/° " + " ".join(f"{u} {q[u]['blad_mm']:.2f}/{q[u]['blad_deg']:.2f}" for u in UCZ) + " | do celu po 0,1,2,3,5,10: " + " ; ".join(f"{u} {[q[u]['blad_do_celu'][i] for i in (0, 1, 2, 3, 5, 10)]}" for u in ("B_JEDEN", "C_PIEC")))
            for k in ("C_PIEC − B_JEDEN", "C_LOS − B_JEDEN"):
                d = q[k]
                print(f"       {k}: te same komendy {d['komendy']['te_same']:.2f}, kąt {d['komendy']['kat_mediana']:.1f}°, punkt {d['komendy']['punkt_mm_mediana']:.1f} mm, długość {d['komendy']['dlugosc_mm_mediana']:.1f} mm | " + " ".join(f"{x} {d[x]['roznica']:+.2f} (p {d[x]['p']:.3f}, {d[x]['ujemne']}/12 ujemnych)" for x in ("blad_mm", "blad_deg", "po_1_pchnieciu", "po_2", "po_5", "po_10")))


if __name__ == "__main__":
    if sys.argv[1] == "analiza":
        analiza()
    else:
        zad = [(b, z, s) for s in range(12) for b in ("KW", "PR") for z in (0.5, 2.0)]
        with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 8) as pool:
            for n in pool.imap_unordered(ocena, zad):
                print("koniec", n, flush=True)
        print("koniec biegu gdzie", flush=True)
