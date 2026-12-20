"""Ocena diagnostyki W5c (robot 199, N = 300, z prawdą): test lampy, śledzenie, grupy, etykiety, egzamin. → logs/E28/w5c/diagnoza/ocena.json
  python analiza_w5c_diag.py [prog_lampy]"""
import json
import pickle
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e28b as B  # noqa: E402
import w5c as C  # noqa: E402

R = Path(__file__).resolve().parents[2]; K = R / "logs/E28/w5c/diagnoza"
if __name__ == "__main__":
    prog = float(sys.argv[1]) if len(sys.argv) > 1 else C.LAMPA_PX
    Z = np.load(K / "dane.npz", allow_pickle=True); U, E, LP, V, KT, KAT = Z["U"], Z["E"], Z["LP"], Z["V"], C.czlon_prawdziwy(Z["C"]), Z["KAT"]; ns = len(U)
    perm = np.load(R / "logs/E28/e28b/pilot/dane_s199.npz")["perm"]; kol = [int(np.flatnonzero(perm == j)[0]) for j in range(6)]; o = {"prog_lampy_px": prog}
    jest = ~np.isnan(LP)
    o["test_lampy"] = {k: dict(n=int((KAT == k).sum()), odrzucone=round(float((LP[(KAT == k) & jest] >= prog).mean()), 3), mediana_przesuniecia=round(float(np.median(LP[(KAT == k) & jest])), 2)) for k in ("ramie", "cien", "przedmiot", "tlo")}
    ram = (KT > 0)[:, :, None] & ~np.isnan(U[..., 0]) & ~np.isnan(V[..., 0]); bl = np.linalg.norm(U - V, axis=-1)
    o["sledzenie_na_ramieniu"] = {t: dict(mediana=round(float(np.median(bl[:, :, t][ram[:, :, t]])), 2), p90=round(float(np.percentile(bl[:, :, t][ram[:, :, t]], 90)), 1), n=int(ram[:, :, t].sum())) for t in (1, 2, 5)}
    G = C.grupy(U, LP, lampa_px=prog); ET = C.etykiety_grup(U, E, G, kol); s_, p_ = np.nonzero(G >= 0); gid = G[s_, p_]; kt = KT[s_, p_]; kat = KAT[s_, p_]
    pur, jed_ok, dop_ok = [], [], []
    for g in np.unique(gid):
        m = gid == g; v = np.bincount(kt[m], minlength=7); pur.append(v.max() / m.sum()); maj = int(v.argmax()); dol, gora, dop, jed = ET[int(g)]
        if jed:
            jed_ok.append((dol == maj, m.sum()))
        if dop:
            dE = np.abs(np.diff(E[s_[m][0]], axis=0)).max(0); poz = np.array([kol.index(j) for j in range(6)]); ruszone = np.zeros(7, bool); ruszone[poz[dE > C.Wz.ZERO]] = True
            a, b = sorted((dol, maj)); dop_ok.append(((maj > 0) and not ruszone[a:b].any(), m.sum()))
    wa = lambda L: round(float(sum(x * n for x, n in L) / max(sum(n for _, n in L), 1)), 3)
    o["grupy"] = dict(liczba=len(ET), tory=len(gid), tory_na_ramieniu=round(float((kt > 0).mean()), 3), kategorie={k: int((kat == k).sum()) for k in ("ramie", "cien", "przedmiot", "tlo")},
                      czystosc_wazona=round(float(np.average(pur, weights=[(gid == g).sum() for g in np.unique(gid)])), 3), jednoznaczne_trafne=wa(jed_ok), do_dop_rownowazne=wa(dop_ok),
                      tory_jednoznaczne=int(sum(n for _, n in jed_ok)), tory_do_dop=int(sum(n for _, n in dop_ok)))
    T = pickle.load(open(R / "logs/E28/e28b/pilot/egzamin_s199.pkl", "rb")); D = dict(U=U, E=E, LP=np.where(np.isnan(LP), 0, LP) if prog > 1e6 else LP)
    C.LAMPA_PX = prog; M = C.W5c(D, ns, 199, kol); o["W5c_info"] = {k: v for k, v in M["info"].items() if k != "kolejnosc"}
    o["egzamin_mediana_px"] = {t: dict(W5c=round(float(np.median(np.linalg.norm(B.W5_pred(M, T[t]["u0"], T[t]["e0"], T[t]["e1"]) - T[t]["u1"], axis=1))), 1),
                                       W0=round(float(np.median(np.linalg.norm(T[t]["u0"] - T[t]["u1"], axis=1))), 1)) for t in ("T0", "T3")}
    print(json.dumps(o, ensure_ascii=False, indent=1)); (K / f"ocena_prog{prog:g}.json").write_text(json.dumps(o, ensure_ascii=False, indent=1))
