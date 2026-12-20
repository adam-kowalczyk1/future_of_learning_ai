"""Przeliczenie diagnostyki z poprawnym członem prawdy (w5c.czlon_prawdziwy; wcześniej człony były przesunięte o 1–2). Robot 199, N = 300.
Zestawy: „surowe” (logs/E28/w5z/diagnoza/dane.npz: śledzenie jak e28b) i „gladkie_lampa” (logs/E28/w5c/diagnoza/dane.npz: gładkie + w przód i z powrotem + test lampy).
Dla każdego: trafność reguły członów (w5z.etykiety) na torach ramienia; egzamin łańcucha z (a) prawdziwymi torami i członami, (b) torami ucznia i prawdziwymi członami,
(c) torami i członami ucznia (W5z), (d) jak (c) z testem lampy. → logs/E28/w5c/diagnoza/poprawka.json"""
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e28b as B  # noqa: E402
import w5c as C  # noqa: E402
import w5z as Wz  # noqa: E402

R = Path(__file__).resolve().parents[2]


def lancuch(Tr, k, kol, em, T, seed=0):
    m = k > 0; S = {q: v[m] for q, v in Tr.items() if torch.is_tensor(v)}; kk = k[m]; naj = None
    for st in range(8):
        L = B.Lan(kol, torch.Generator().manual_seed(7000 + st)); ld = torch.nn.Parameter(torch.zeros(len(kk)))
        try:
            Wz._lbfgs(L, ld, S, kk, 300)
        except RuntimeError:
            continue
        with torch.no_grad():
            sc = B._strata(L.przewiduj(S["u0"], ld.exp(), S["e0"], S["Et"], kk), S["Ut"], S["wa"])
        if naj is None or float(sc.median()) < naj[0]:
            naj = (float(sc.median()), L, ld, sc)
    q, L, ld, sc = naj; d = sc < 4.0
    with torch.no_grad():
        M = dict(L=L, Xr=L.ruch(L.wstecz(S["u0"][d], ld.exp()[d]), S["e0"][d], kk[d], True), k=kk[d], em=em)
    return dict(mediana_straty=round(q, 2), w_modelu=int(d.sum()), egzamin_mediana_px={t: round(float(np.median(np.linalg.norm(B.W5_pred(M, T[t]["u0"], T[t]["e0"], T[t]["e1"]) - T[t]["u1"], axis=1))), 1) for t in ("T0", "T3")})


if __name__ == "__main__":
    T = pickle.load(open(R / "logs/E28/e28b/pilot/egzamin_s199.pkl", "rb")); perm = np.load(R / "logs/E28/e28b/pilot/dane_s199.npz")["perm"]; kol = [int(np.flatnonzero(perm == j)[0]) for j in range(6)]
    wyn = {"W0_mediana_px": {t: round(float(np.median(np.linalg.norm(T[t]["u0"] - T[t]["u1"], axis=1))), 1) for t in ("T0", "T3")}}
    for nazwa, f in (("surowe", "logs/E28/w5z/diagnoza/dane.npz"), ("gladkie_lampa", "logs/E28/w5c/diagnoza/dane.npz")):
        Z = np.load(R / f, allow_pickle=True); U, E, V = Z["U"], Z["E"], Z["V"]; KT = C.czlon_prawdziwy(Z["C"]); ns = len(U); em = E.reshape(-1, 6).mean(0); w = {}
        warianty = [("bez_lampy", np.ones(U.shape[:2], bool))] + ([("test_lampy", Z["LP"] < C.LAMPA_PX)] if "LP" in Z else [])
        for wn, maska in warianty:
            U2 = np.where(maska[:, :, None, None], U, np.nan); Tr = B.tory(dict(U=U2, E=E), ns, em)
            ok = (~np.isnan(U2[:, :, 0, 0])) & (np.nanmax(np.linalg.norm(U2 - U2[:, :, :1], axis=-1), -1) >= B.RUCH_PX); kt = torch.tensor(KT[ok])
            dol, gora, dop, jed = Wz.etykiety(Tr, kol); r = (kt > 0)
            w[wn] = dict(poruszone=len(kt), na_ramieniu=round(float(r.float().mean()), 3), jednoznaczne=int(jed.sum()), jednoznaczne_na_ramieniu=round(float(r[jed].float().mean()), 3),
                         jednoznaczne_trafne_na_ramieniu=round(float((dol[jed & r] == kt[jed & r]).float().mean()), 3),
                         tory_ucznia_prawdziwe_czlony=lancuch(Tr, kt, kol, em, T), tory_i_czlony_ucznia=lancuch(Tr, torch.where(jed | dop, dol, torch.zeros_like(dol)), kol, em, T))
            print(nazwa, wn, json.dumps(w[wn], ensure_ascii=False), flush=True)
        TrV = B.tory(dict(U=V, E=E), ns, em); okV = (~np.isnan(V[:, :, 0, 0])) & (np.nanmax(np.linalg.norm(V - V[:, :, :1], axis=-1), -1) >= B.RUCH_PX)
        w["prawdziwe_tory_prawdziwe_czlony"] = lancuch(TrV, torch.tensor(KT[okV]), kol, em, T); print(nazwa, "prawda", w["prawdziwe_tory_prawdziwe_czlony"], flush=True); wyn[nazwa] = w
    (R / "logs/E28/w5c/diagnoza/poprawka.json").write_text(json.dumps(wyn, ensure_ascii=False, indent=1))
