"""E28.5 pakiet A (projekt: części 1, 4, 5 na świeżych robotach 224–235). Świat jak W5c, z jedną zmianą: na początku odcinka uczeń stoi
(6 klatek uspokojenia + 3 klatki testu, ta sama komenda), a eksperymentator zmienia lampy na klatce testu 1 albo 2 (losowo) i od razu je przywraca.
UCZEŃ widzi tylko obrazy, enkodery, komendy; nie wie, na której klatce była zmiana (W5c_auto wykrywa ją sam). W5c_wyr dostaje prawdziwą klatkę (jak etap 5).
EKSPERYMENTATOR: losowanie klatki zmiany (zapis osobno, tylko do oceny), egzamin e28b.egzamin, kategorie punktów.
  python e285_pakiet.py robot S [N] [KATALOG]"""
import json
import pickle
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e28b as B  # noqa: E402
import e285 as X5  # noqa: E402
import w5c as C  # noqa: E402

R = Path(__file__).resolve().parents[2]
SPOK, OKNO, STOJE, MIARA = 6, 3, 0.01, 0  # MIARA: 0 średnia, 1 mediana, 2 p75, 3 p90 |ΔI|  # klatki uspokojenia, klatki testu, próg „stoję” na enkoderach (uczeń)


def dziecinstwo_okno(z, polecenia, zdarzenie, r_ev, ck=None, co_s=900):
    """→ U, E (jak w5c), LP3 [ns, MP, 3] przesunięcia narożników w 3 parach klatek testu, GL [ns, 3, 4] średnia i percentyle 50/75/90 |ΔI| par, EO [ns, 4, 6] enkodery w oknie (uczeń);
    EV [ns] klatka zmiany 1–2 (eksperymentator). Punkt kontrolny i odtwarzanie sprawdzane bit w bit jak w w5c.dziecinstwo."""
    D1 = B.dis(True); ns = len(polecenia) // B.SEG; MP = B.MAXP
    U = np.full((ns, MP, B.SEG + 1, 2), np.nan, np.float32); E = np.zeros((ns, B.SEG + 1, 6), np.float32); LP3 = np.full((ns, MP, OKNO), np.nan, np.float32)
    GL = np.zeros((ns, OKNO, 4), np.float32); EO = np.zeros((ns, OKNO + 1, 6), np.float32); EV = np.zeros(ns, int); s0 = 0
    if ck is not None and Path(ck).exists():
        Z = np.load(ck); s0 = int(Z["s"]); U[:s0], E[:s0], LP3[:s0], GL[:s0], EO[:s0], EV[:s0] = Z["U"], Z["E"], Z["LP3"], Z["GL"], Z["EO"], Z["EV"]
    o = z.krok(np.zeros(6), B.KR); c_hold = o["komenda"].copy(); tck = time.time()
    for s in range(ns):
        od = s < s0; f_ev = 1 + int(r_ev.integers(2))
        for _ in range(SPOK):
            o = z.krok(c_hold, 1)
        G, eo = [B.szary(o["rgb"][0])], [o["enkodery"]]
        for f in range(1, OKNO + 1):
            przywroc = zdarzenie() if f == f_ev else None; o = z.krok(c_hold, 1)
            if przywroc:
                przywroc()
            G.append(B.szary(o["rgb"][0])); eo.append(o["enkodery"])
        g = G[-1]; x = cv2.goodFeaturesToTrack(g, MP, 0.01, 8).reshape(-1, 2).astype(np.float32); n = len(x); zyje = np.ones(n, bool)
        if od:
            assert np.array_equal(E[s, 0], o["enkodery"]) and EV[s] == f_ev, f"odtworzenie rozjechane: odcinek {s}"
        else:
            for f in range(OKNO):
                LP3[s, :n, f] = np.linalg.norm(B.probka(D1.calc(G[f], G[f + 1], None), x), axis=1); d = np.abs(G[f + 1].astype(np.int16) - G[f]); GL[s, f] = (d.mean(), *np.percentile(d, (50, 75, 90)))
            EO[s], EV[s], U[s, :n, 0], E[s, 0] = eo, f_ev, x, o["enkodery"]
        for t in range(B.SEG):
            kl, xs = [g], x.copy()
            for _ in range(B.KR):
                o = z.krok(polecenia[s * B.SEG + t], 1); g2 = B.szary(o["rgb"][0])
                if not od:
                    x = x + B.probka(D1.calc(g, g2, None), np.clip(x, 0, [B.W - 1, B.H - 1]).astype(np.float32)); kl.append(g2)
                g = g2
            if od:
                assert np.array_equal(E[s, t + 1], o["enkodery"]), f"odtworzenie rozjechane: odcinek {s}"
            else:
                xb = x.copy()
                for i in range(B.KR, 0, -1):
                    xb = xb + B.probka(D1.calc(kl[i], kl[i - 1], None), np.clip(xb, 0, [B.W - 1, B.H - 1]).astype(np.float32))
                zyje &= (np.linalg.norm(xb - xs, axis=1) < C.FB) & (x[:, 0] >= 0) & (x[:, 0] <= B.W - 1) & (x[:, 1] >= 0) & (x[:, 1] <= B.H - 1)
                x = np.clip(x, 0, [B.W - 1, B.H - 1]).astype(np.float32); U[s, :n, t + 1] = np.where(zyje[:, None], x, np.nan); E[s, t + 1] = o["enkodery"]
        c_hold = polecenia[s * B.SEG + B.SEG - 1]
        if ck is not None and not od and (time.time() - tck > co_s or s == ns - 1):
            tmp = Path(str(ck) + ".tmp.npz"); np.savez(tmp, U=U[:s + 1], E=E[:s + 1], LP3=LP3[:s + 1], GL=GL[:s + 1], EO=EO[:s + 1], EV=EV[:s + 1], s=s + 1); tmp.replace(ck); tck = time.time()
            print(time.strftime("%H:%M:%S"), "punkt kontrolny", Path(ck).name, s + 1, "/", ns, flush=True)
    return dict(U=U, E=E, LP3=LP3, GL=GL, EO=EO), EV


# ---------- UCZEŃ: wykrywanie zmiany warunków obserwacji ----------
def otsu(v):
    """Granica dwóch grup w 1D maksymalizująca wariancję międzygrupową."""
    v = np.sort(np.asarray(v, float)); n = len(v); c = np.cumsum(v); i = np.arange(1, n); ma, mb = c[:-1] / i, (c[-1] - c[:-1]) / (n - i)
    j = int(np.argmax(i * (n - i) * (ma - mb) ** 2)); return (v[j] + v[j + 1]) / 2


def wykryj(D, miara=MIARA):
    """Zaprogramowane: „zmiana obrazu, gdy stoję, to nie ja”; miara = jedna ze statystyk |ΔI| pary klatek (MIARA, wybrana w pilotażu). Wyuczone z własnych danych: granica (Otsu na log miary
    po wszystkich parach, w których enkodery stały) i próg przesunięcia narożnika (Otsu na log przesunięć narożników w parach uznanych za zmienione). → LP_auto / próg, flagi par."""
    st = (np.abs(np.diff(D["EO"], axis=1)).max(-1) < STOJE); lg = np.log(D["GL"][..., miara] + 0.05); gr = otsu(lg[st]); fl = st & (lg > gr)
    v = D["LP3"][np.broadcast_to(fl[:, None, :], D["LP3"].shape)]; v = v[~np.isnan(v)]; tau = float(np.exp(otsu(np.log(v + 0.01))) - 0.01)  # dopisek 7: Otsu na log przesunięć w parach ze zmianą
    LPa = np.where(fl[:, None, :], D["LP3"], 0.0).max(-1) / tau
    return LPa, fl, dict(granica_log=float(gr), prog_px=tau, pary_stoje=float(st.mean()), pary_oflagowane=float(fl.mean()))


def statyczne(M, D, LP, ns):
    """W5c_S: narożnik śledzony cały odcinek, po teście lampy, ruch < 1,5 px, choć ≥ 2 kanały zmieniły się o > 0,1 — „nie rusza się, cokolwiek robię”.
    Do modelu jako człon 0; głębokość nierozróżnialna, więc zaprogramowana: 3 × mediana głębokości chmury (punkty ruchome wygrywają w tym samym pikselu)."""
    U, E = D["U"][:ns], D["E"][:ns]; ok = ~np.isnan(U[..., 0]).any(-1) & (LP[:ns] < 1.0); dm = np.linalg.norm(U - U[:, :, :1], axis=-1).max(-1)
    kan = (np.abs(E - E[:, :1]).max(1) > 0.1).sum(-1) >= 2; m = ok & (dm < B.RUCH_PX) & kan[:, None]; u = np.unique(np.round(U[m][:, 0] / 2) * 2, axis=0)
    u = u[np.random.default_rng(3).permutation(len(u))[:3000]]; L = M["L"]
    with torch.no_grad():
        zf = 3.0 * float(L.ruch(M["Xr"], torch.zeros(len(M["Xr"]), 6), M["k"])[:, 2].median()) if len(M["Xr"]) else 1.0
        Xs = L.wstecz(torch.tensor(u, dtype=torch.float32), torch.full((len(u),), zf))
    return dict(M, Xr=torch.cat([M["Xr"], Xs]), k=torch.cat([M["k"], torch.zeros(len(u), dtype=M["k"].dtype)])), len(u)


@torch.no_grad()
def w5_R(M, u0, e0, e1):
    """W5c_R (zaprogramowane): brak punktu modelu w promieniu 5 px przy e0 → punkt stoi."""
    P = B.W5_pred(M, u0, e0, e1); L = M["L"]
    for i in range(len(u0)):
        uv = L.rzut(L.ruch(M["Xr"], torch.tensor(e0[i] - M["em"], dtype=torch.float32).expand(len(M["Xr"]), 6), M["k"])).numpy()
        if np.linalg.norm(uv - u0[i], axis=1).min() > 5:
            P[i] = u0[i]
    return P


def robot(s, N=1000, out="logs/E28/e285/pakietA"):
    O = R / out; O.mkdir(parents=True, exist_ok=True); fd = O / f"dane_s{s}.npz"; fe = O / f"egzamin_s{s}.pkl"; ns = N // B.SEG
    if not fd.exists():
        t0 = time.time(); w = B.Swiat(robot=s, rozmiar=(B.H, B.W)); z = w.zmysly; r = np.random.default_rng([s, 41]); r_ev = np.random.default_rng([s, 43])
        try:
            B.kamera_ucznia(w, s, B.KAMERA); P = B.program(s, N, B.klucz(w.prawda()["perm"])); ck = O / f"ck_s{s}.npz"
            D, EV = dziecinstwo_okno(z, P, lambda: C.zdarzenie_lampy(w, r), r_ev, ck); perm = w.prawda()["perm"]
        finally:
            w.zamknij()
        np.savez_compressed(fd, **D, EV=EV, perm=perm, czas_sym_s=time.time() - t0); ck.unlink()
    if not fe.exists():
        pickle.dump(B.egzamin(s), open(fe, "wb"))
    f = O / f"s{s}_n{N}.json"
    if f.exists():
        return
    t0 = time.time(); Z = np.load(fd); D = {q: Z[q] for q in ("U", "E", "LP3", "GL", "EO")}; EV = Z["EV"]; T = pickle.load(open(fe, "rb"))
    LPw = D["LP3"][np.arange(len(EV)), :, EV - 1]; LPa, fl, det = wykryj(D)
    prawda_fl = np.zeros_like(fl); prawda_fl[np.arange(len(EV)), EV - 1] = True; prawda_fl[np.arange(len(EV)), EV] = True  # pary z klatką zmiany (ocena)
    det.update(czulosc=float((fl & prawda_fl).sum() / prawda_fl.sum()), precyzja=float((fl & prawda_fl).sum() / max(fl.sum(), 1)))
    base = dict(U=D["U"], E=D["E"], F=np.zeros(D["U"].shape[:3] + (16,), np.float16)); filtr = lambda lp: dict(base, LP=lp, U=np.where((lp < 1.0)[:, :, None, None], D["U"], np.nan))
    kol = {nm: B.kolejnosc_zagniezdzenie(filtr(lp), ns)[0] for nm, lp in (("wyr", LPw), ("auto", LPa), ("bez", np.zeros_like(LPw)))}
    M = dict(W5c_wyr=C.uczen_W5c(dict(base, LP=LPw), ns, s, kol["wyr"]), W5c_auto=C.uczen_W5c(dict(base, LP=LPa), ns, s, kol["auto"]),
             W5c_bez=C.uczen_W5c(dict(base, LP=np.zeros_like(LPw)), ns, s, kol["bez"]), W1_f=X5.mlp(filtr(LPw), ns, s, "pelny"), W1_bez=X5.mlp(dict(base, LP=LPw), ns, s, "pelny"))
    MS, n_stat = statyczne(M["W5c_wyr"], D, LPw, ns)
    q = {t: (T[t]["u0"], T[t]["e0"], T[t]["e1"]) for t in ("T0", "T1", "T2", "T3")}; P = {"W0": {t: v[0].copy() for t, v in q.items()}}
    for nm, m in M.items():
        P[nm] = {t: B.W5_pred(m, *v) if nm.startswith("W5c") else X5.mlp_pred(m, *v) for t, v in q.items()}
    P["W5c_S"] = {t: B.W5_pred(MS, *v) for t, v in q.items()}; P["W5c_R"] = {t: w5_R(M["W5c_wyr"], *v) for t, v in q.items()}
    wyn = {nm: {t: B.miara(pp[t], T[t]["u1"]) for t in pp} for nm, pp in P.items()}
    baza = {nm: {t: float(np.linalg.norm(pp[t] - T[t]["u1"], axis=1)[T[t]["czlon"] == 6].mean()) for t in pp} for nm, pp in P.items()}
    np.savez_compressed(O / f"s{s}_n{N}_przewidywania.npz", **{f"{nm}_{t}": v for nm, pp in P.items() for t, v in pp.items()}, **{f"prawda_{t}": T[t]["u1"] for t in q},
                        **{f"czlon_{t}": T[t]["czlon"] for t in q})
    A, _ = X5.mapa_komend(s, fd) if N == 1000 else (None, None)
    pickle.dump(dict(M=M, mapa=A, kol=kol), open(O / f"modele_s{s}.pkl", "wb"))
    prawda = [int(np.flatnonzero(Z["perm"] == j)[0]) for j in range(6)]
    o = dict(seed=s, N=N, wyniki=wyn, baza_srednia_px=baza, wykrywanie=det, statyczne_punkty=n_stat, kolejnosc={k: dict(kol=v, trafiona=v == prawda) for k, v in kol.items()},
             info={nm: m["info"] for nm, m in M.items() if nm.startswith("W5c")}, czas_uczen_s=time.time() - t0, czas_sym_s=float(Z["czas_sym_s"]))
    f.write_text(json.dumps(o, ensure_ascii=False, indent=1))
    print(time.strftime("%H:%M:%S"), s, N, {nm: (round(v["T0"]["srednia"], 1), round(v["T3"]["srednia"], 1)) for nm, v in wyn.items()}, "wykrywanie", {k: round(v, 3) for k, v in det.items()}, flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "robot":
        robot(int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 1000, sys.argv[4] if len(sys.argv) > 4 else "logs/E28/e285/pakietA")
