"""E14, krok 0 pilota pytań: diagnoza na istniejących wagach (bez treningu). Te same gry, ten sam budżet 30 ruchów; sieć ZAWSZE sama wybiera próby.
Gdy sieć chce zapytać, treść pytania pochodzi z:
  wlasne  — sieć (jak w ocenie);
  losowe  — losowa trójka;
  bayes   — uczeń bayesowski na całej gramatyce: trójka o największej niepewności odpowiedzi (dla odpowiedzi pewnych po prawie = zysk informacji),
            spośród 300 losowych trójek, na próbce 4000 praw z posterioru;
  brak    — zamiast pytania sieć robi swoją najlepszą próbę.
Miary: wygrane i ruchy na warstwę; pytań na grę; ZMIANA WYBRANEJ PRÓBY OD ODPOWIEDZI: te same kandydatki oceniane po prawdziwej i po odwróconej
odpowiedzi (wybór = najwyższa własna szansa na TAK) — czy sama odpowiedź zmienia wybór; obok zmiana przed/po pytaniu (zawiera szum remisów).
Interpretacja zapisana z góry: duża poprawa przy „bayes” = problem w wyborze pytań; brak poprawy = problem w wykorzystaniu odpowiedzi.
  python scripts/E14_diag0.py logs/E14/r2_A_N0_s0_b240k.pt …  → logs/E14/diag0_<model>.json"""
import json
import sys
from pathlib import Path

import numpy as np
import torch

sys.path[:0] = [str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parent)]
import E14  # noqa: E402
from src.learning import mozg as Z  # noqa: E402
from src.sim.pracownia import N, TR, ind  # noqa: E402

E3, M = E14.E3, E14.M


class Post:
    """Dokładny posterior ucznia bayesowskiego (zbiór praw niesprzecznych z historią; wagi a priori jak u BAYES)."""

    def __init__(s, rng):
        s.P, s.rng = M.przestrzen(), rng
        s.w0 = 0.5 ** s.P.g / np.bincount(s.P.g, minlength=4)[s.P.g]
        s.zyw, s.e = np.arange(len(s.P.z)), None

    def _prz(s, h, e):
        return h[(s.P.z[h] == 1) | s.P.linie(h, [ind(*e)])[:, 0]]

    def przyklad(s, e):
        s.e = e
        s.zyw = s._prz(s.zyw, e)
        if len(s.zyw) == 0:
            s.zyw = s._prz(np.arange(len(s.P.z)), e)

    def wynik(s, rodzaj, co, lampa):
        pr = s.P.linie(s.zyw, [ind(*co)])[:, 0] if rodzaj == "pytanie" else s.P.lampa(s.zyw, np.vstack([s.e, co]))
        s.zyw = s.zyw[pr == lampa]
        if len(s.zyw) == 0:
            s.zyw = s._prz(np.arange(len(s.P.z)), s.e)

    def pytanie(s):
        w = s.w0[s.zyw]
        h = s.zyw if len(s.zyw) <= 4000 else s.rng.choice(s.zyw, 4000, p=w / w.sum())
        wh = s.w0[h] if len(s.zyw) <= 4000 else np.ones(len(h))
        q = s.rng.choice(len(TR), 300, replace=False)
        p = (wh @ s.P.linie(h, q).astype(float)) / wh.sum()
        ent = -(p * np.log2(p + 1e-12) + (1 - p) * np.log2(1 - p + 1e-12))
        return TR[q[int(ent.argmax())]]


def gra(rot, lista, G, wariant, rng, budzet=30):
    P = M.przestrzen()
    pr = [E3.B.G_PLUS_B[h] if k == "G+" else P.prawo(h) for k, h, _ in lista]
    prz = lambda i, n: M.E.przyklad(pr[i], rot * 1000 + lista[i][2], 0, n)
    e = [prz(i, 0) for i in range(len(pr))]
    hist = [[Z.START] + Z.znaki("przyklad", x) for x in e]
    post = [Post(np.random.default_rng([rot, lista[i][2], 77])) for i in range(len(pr))] if wariant == "bayes" else None
    if post:
        for i in range(len(pr)):
            post[i].przyklad(e[i])
    seria, proby, kryt, pyt = [0] * len(pr), [0] * len(pr), [None] * len(pr), [0] * len(pr)
    zmiany, zm_odp, dp, akt = [], [], [], list(range(len(pr)))
    for ruch in range(1, budzet + 1):
        R = G.ruchy([hist[i] for i in akt])
        kand = list(G.kand)
        przed = {}
        for n_, (i, (rodzaj, co)) in enumerate(zip(akt, R)):
            if rodzaj == "pytanie":
                if wariant == "brak":
                    kp, pp = kand[n_]
                    R[n_] = ("gotowe", kp[int(pp.argmax())].reshape(2, 3))
                    continue
                if wariant == "losowe":
                    R[n_] = ("pytanie", rng.permutation(N)[:3])
                elif wariant == "bayes":
                    R[n_] = ("pytanie", post[i].pytanie())
                przed[i] = kand[n_]
        for i, (rodzaj, co) in zip(akt, R):
            co = np.asarray(co)
            lampa = bool(pr[i].rzedy(co[None], e[i])[0]) if rodzaj == "pytanie" else bool(pr[i].plansze(np.vstack([e[i], co])[None])[0])
            hist[i] += Z.znaki(rodzaj, co, lampa)
            if post:
                post[i].wynik(rodzaj, co, lampa)
            if rodzaj == "pytanie":
                pyt[i] += 1
                continue
            seria[i], proby[i] = (seria[i] + 1 if lampa else 0), proby[i] + 1
            if seria[i] == 3:
                kryt[i] = ruch
            else:
                e[i] = prz(i, proby[i])
                hist[i] += Z.znaki("przyklad", e[i])
                if post:
                    post[i].przyklad(e[i])
        if przed:  # te same kandydatki przed i po odpowiedzi
            ids = list(przed)
            kk = np.stack([przed[i][0] for i in ids])
            po = G._ocen([hist[i] for i in ids], kk)
            odw = G._ocen([hist[i][:-1] + [Z.NIE if hist[i][-1] == Z.TAK else Z.TAK] for i in ids], kk)  # ta sama historia, odwrócona odpowiedź
            for i, p2, p3 in zip(ids, po, odw):
                p1 = przed[i][1]
                zmiany.append(int(p1.argmax()) != int(p2.argmax()))
                zm_odp.append(int(p2.argmax()) != int(p3.argmax()))
                dp.append(float(np.abs(p2 - p3).mean()))
        akt = [i for i in akt if kryt[i] is None]
        if not akt:
            break
    gry = [dict(warstwa=k, h=h, kryterium=c, pytan=q) for (k, h, _), c, q in zip(lista, kryt, pyt)]
    sr = lambda v: float(np.mean(v)) if v else None
    return gry, dict(zmiana_wybranej_proby_od_odpowiedzi=sr(zm_odp), zmiana_wybranej_proby_przed_po=sr(zmiany), zmiana_szansy_od_odpowiedzi=sr(dp), pytan_zmierzonych=len(zmiany))


def podsumuj(gry):
    t = {}
    for k in dict.fromkeys(g["warstwa"] for g in gry):
        x = [g for g in gry if g["warstwa"] == k]
        t[k] = dict(wygranych=float(np.mean([g["kryterium"] is not None for g in x])), ruchow=float(np.mean([31 if g["kryterium"] is None else g["kryterium"] for g in x])),
                    pytan=float(np.mean([g["pytan"] for g in x])))
    return t


def main(pliki, rot=2, n=30):
    dev = E14.urzadzenie()
    if dev == "mps":
        torch.mps.set_per_process_memory_fraction(0.4)
    for f in pliki:
        z = torch.load(f, weights_only=False)
        u = z["ust"]
        m = Z.Mozg(d=u["d"], warstw=u["warstw"], glow=u["glow"])
        m.load_state_dict(z["stan"])
        m = m.to(dev).eval()
        h, _ = E14.pula_N(rot, 0, 0)
        lista = E14.lista_testu(rot, h, n)
        out = {}
        for w in ("wlasne", "losowe", "bayes", "brak"):
            G = E14.Gracz(m, kawalek=32, seed=7)
            gry, zm = gra(rot, lista, G, w, np.random.default_rng(11))
            out[w] = dict(warstwy=podsumuj(gry), **zm)
            print(Path(f).stem, w, {k: (round(v["wygranych"], 2), round(v["pytan"], 1)) for k, v in out[w]["warstwy"].items()}, "zmiana wyboru od odpowiedzi", zm["zmiana_wybranej_proby_od_odpowiedzi"], flush=True)
            (E14.OUT / f"diag0_{Path(f).stem}.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
