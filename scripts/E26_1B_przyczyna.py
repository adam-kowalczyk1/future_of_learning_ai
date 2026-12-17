"""E26.1B, przyczyna: czy zapisane doświadczenia zawierają informację potrzebną do przewidzenia podnoszenia? Napisane w trakcie nauki, przed zobaczeniem wyników. → logs/E26/1B/przyczyna.json
 A. Co doświadczenie mówi o chwytaku jadącym w górę przy dotyku boku: jednostronnym i przy ściskaniu. B. Prawo w jednym kroku: modele dostają prawdziwy stan i przewidują tylko 0,05 s. C. Gdzie w czasie ruchu psuje się przewidywanie podnoszenia."""
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import torch

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
import E26_1B as B  # noqa: E402
import E26_dane as D  # noqa: E402
import E26_etap1 as E  # noqa: E402
from E26_1B_pokrycie import opis  # noqa: E402
from src.learning import ruch_swiata as M  # noqa: E402

torch.set_num_threads(5); KAT = Path("logs/E26/1B"); L, jaw = B.zycia(); Z = pickle.load(open(KAT / "egzamin.pkl", "rb")); U = [z for z in Z["podniesienie"] if z["rodzaj"] == "uniesiony"]; o = {}
W = [opis(L[i : i + 500], jaw) for i in range(0, len(L), 500)]; W = {k: np.concatenate([w[k] for w in W]) for k in W[0]}; Wu = opis(U, jaw)


def ile(w, m):
    """Ruch przedmiotu w górę na 1 mm ruchu chwytaka w górę; kroki i ruchy."""
    return dict(krokow=int(m.sum()), ruchow=int(m.any(1).sum()), przedmiot_na_mm_chwytaka=float(w["dz_p"][m].sum() / w["dz_chw"][m].sum()) if m.any() else None, udzial_krokow_gdzie_jedzie_razem=float(np.mean(w["dz_p"][m] > 0.5 * w["dz_chw"][m])) if m.any() else None)


gora = lambda w: w["dz_chw"] > 1; jedna = lambda w: (w["bok"] > 0) & (w["przeciw"] == 0); sc = lambda w, a=1.0, b=99.0: (w["przeciw"] > 0) & (w["wcisk"] > a) & (w["wcisk"] <= b)
o["A"] = {n: dict(dotyk_boku_bez_sciskania=ile(w, gora(w) & jedna(w)), sciskanie=ile(w, gora(w) & sc(w)), sciskanie_1_3mm=ile(w, gora(w) & sc(w, 1, 3)), sciskanie_ponad_3mm=ile(w, gora(w) & sc(w, 3))) for n, w in (("nauka (oba życia)", W), ("udane podniesienia z egzaminu", Wu))}
i, t = np.nonzero(gora(W) & sc(W)); o["A"]["wszystkie kroki ściskania w górę w nauce"] = [dict(ruch=int(a), krok=int(b), wcisk_mm=round(float(W["wcisk"][a, b]), 1), chwytak_mm=round(float(W["dz_chw"][a, b]), 1), przedmiot_mm=round(float(W["dz_p"][a, b]), 1), spod_mm=round(float(W["dol"][a, b]), 1)) for a, b in zip(i, t)]
o["A"]["głębokość ściskania w podniesieniach (mm, kwantyle 10/50/90)"] = np.quantile(Wu["wcisk"][gora(Wu) & sc(Wu)], [0.1, 0.5, 0.9]).round(1).tolist()

Mo = {**{n: [b] for n, b in B.przeciwnicy(None, jaw).items()}, **{n: B.wczytaj(KAT, "oba", n) for n in B.KL}}


def krok(ruchy, maska, w):
    """B: przewidziany ruch przedmiotu w pionie w jednym kroku, gdy wszystko wcześniej jest prawdziwe."""
    i, t = np.nonzero(maska); w_ = (t > 0) & (t < D.T); i, t = i[w_][:3000], t[w_][:3000]; X = D.paczka([ruchy[a] for a in i], jaw); k = torch.arange(len(i)); c, R, G = X["c"], X["R"], X["G"]; s = (c[k, t], R[k, t], c[k, t] - c[k, t - 1], R[k, t] @ R[k, t - 1].transpose(1, 2), X["P"], X["N"], X["kt"], G[k, t], G[k, t + 1], X["jaw"])
    pr = 1e3 * (c[k, t + 1] - c[k, t]); r = dict(krokow=len(i), prawda_pion_mm=float(pr[:, 2].mean()), chwytak_pion_mm=float(w["dz_chw"][i, t].mean()))
    with torch.no_grad():
        for n, ms in Mo.items():
            d = torch.stack([1e3 * (m(*s)[0] - s[0]) for m in ms]).mean(0); r[n] = dict(pion_mm=float(d[:, 2].mean()), blad_mm=float((d - pr).norm(dim=-1).mean()))
    return r


o["B"] = {"nauka: dotyk boku bez ściskania, chwytak w górę": krok(L, gora(W) & jedna(W), W), "nauka: ściskanie, chwytak w górę": krok(L, gora(W) & sc(W), W), "egzamin: ściskanie, chwytak w górę": krok(U, gora(Wu) & sc(Wu), Wu)}
X = D.paczka(U, jaw); T, _ = E.prawda(X); o["C"] = dict(chwile_s=[round(0.05 * q, 2) for q in (48, 64, 80, 88, 96, 106)], opis="2,4 s: chwytak na dole; 3,2 s: zaciśnięty; 4,0 s: zaczyna jechać w górę; 4,8 s: koniec ruchu; 5,3 s: koniec", prawda_spod_mm=[float(1e3 * T[:, q, :, 2].amin(-1).mean()) for q in (48, 64, 80, 88, 96, 106)])
for n, ms in Mo.items():
    Y = torch.stack([E.tor(m, X) for m in ms]); e = ((Y - T).norm(dim=-1).mean(-1) * 1e3).clamp(max=200).mean((0, 1)); o["C"][n] = dict(blad_mm=[round(float(e[q]), 1) for q in (48, 64, 80, 88, 96, 106)], spod_mm=[round(float(1e3 * Y[:, :, q, :, 2].amin(-1).mean()), 1) for q in (48, 64, 80, 88, 96, 106)])
(KAT / "przyczyna.json").write_text(json.dumps(o, indent=1, ensure_ascii=False)); print(json.dumps(o, indent=1, ensure_ascii=False))
