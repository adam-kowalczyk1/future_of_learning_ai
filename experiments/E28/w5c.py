"""W5c — łańcuch z obrazu z oddzieleniem cieni i członów (dopisek 5). Uczeń widzi tylko RGB, enkodery, komendy, czas.
Zmiany wobec W5z:
1. ŚWIAT: na początku każdego odcinka (co 5 interakcji) eksperymentator na chwilę zmienia kierunek obu lamp i przywraca je (zdarzenie świata,
   bez ruchu ucznia). Uczeń tylko patrzy: narożnik, który przesuwa się przy tej zmianie, choć ciało stoi, to „nie ja” (cień, odblask).
2. ŚLEDZENIE: DIS z propagacją i wygładzaniem + kontrola w przód i z powrotem (tor, który nie wraca na < 3 px, kończy się).
3. CZŁONY Z GRUP: tory blisko siebie (≤ 40 px), które w każdej interakcji odcinka przesuwają się tak samo (różnica ≤ 2 px + 15% ruchu), łączą się
   w grupę (składowe spójne); człon grupy z jej łącznej ewidencji (mediana ruchu: ruszyła się / stała przy zmianie kanału). Grupy < 5 torów odpadają.
Strona eksperymentatora: program poleceń, zdarzenie lampy, egzamin (z e28b), a w trybie diagnozy kotwice prawdy (tylko do oceny).
  python w5c.py diagnoza            # robot 199, N = 300, z prawdą
  python w5c.py robot A-B [KATALOG] # dzieciństwo + egzamin + W1 + W5c"""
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
import w5z as Wz  # noqa: E402

R = Path(__file__).resolve().parents[2]
FB, LAMPA_PX = 3.0, 1.0
L0, L1 = np.array([0.0, 0.0, -1.0]), np.array([-0.3, 0.5, -1.0]) / np.linalg.norm([-0.3, 0.5, -1.0])  # kierunki lamp z so101_tabletop.xml
P1 = np.array([0.3, -0.4, 0.8])


def zdarzenie_lampy(w, r):
    """Eksperymentator: obie lampy w innym kierunku (górna odchylona o 20–35°, boczna przesunięta o 15–30 cm). Zwraca funkcję przywracającą."""
    a = r.uniform(np.radians(20), np.radians(35)); fi = r.uniform(0, 2 * np.pi); d0 = np.array([np.sin(a) * np.cos(fi), np.sin(a) * np.sin(fi), -np.cos(a)])
    p1 = P1 + np.r_[r.uniform(0.15, 0.3, 2) * r.choice([-1, 1], 2), 0]; d1 = np.array([0.1, -0.02, 0.0]) - p1; d1 /= np.linalg.norm(d1)
    w.swiatlo(i=0, dir=tuple(d0)); w.swiatlo(i=1, pos=tuple(p1), dir=tuple(d1))
    return lambda: (w.swiatlo(i=0, dir=tuple(L0)), w.swiatlo(i=1, pos=tuple(P1), dir=tuple(L1)))


# ---------- UCZEŃ ----------
def dziecinstwo(z, polecenia, zdarzenie, oko=None, ck=None, co_s=900):
    """Jak e28b.dziecinstwo, plus: test lampy na starcie odcinka (przesunięcie narożnika przy zmianie lamp) i śledzenie gładkie z kontrolą w przód i z powrotem.
    `zdarzenie()` i `oko(...)` należą do eksperymentatora; uczeń dostaje tylko kolejne obrazy.
    Punkt kontrolny (dopisek 5c, tylko infrastruktura): co `co_s` s zapis U, E, LP gotowych odcinków do `ck`. Wznowienie odtwarza świat od początku tymi samymi
    wywołaniami (krok, obserwuj, zdarzenie lampy, oko), ale bez śledzenia; enkodery z odtworzenia muszą się zgadzać bit w bit z zapisanymi, inaczej błąd."""
    D1 = B.dis(True); ns = len(polecenia) // B.SEG; MP = B.MAXP
    U = np.full((ns, MP, B.SEG + 1, 2), np.nan, np.float32); E = np.zeros((ns, B.SEG + 1, 6), np.float32); LP = np.full((ns, MP), np.nan, np.float32); s0 = 0
    if ck is not None and Path(ck).exists():
        C = np.load(ck); s0 = int(C["s"]); U[:s0], E[:s0], LP[:s0] = C["U"], C["E"], C["LP"]
    o = z.krok(np.zeros(6), B.KR); g = B.szary(o["rgb"][0]); tck = time.time()
    for s in range(ns):
        od = s < s0  # odtwarzanie gotowego odcinka
        x = cv2.goodFeaturesToTrack(g, MP, 0.01, 8).reshape(-1, 2).astype(np.float32); n = len(x); zyje = np.ones(n, bool)
        przywroc = zdarzenie(); gB = B.szary(z.obserwuj()["rgb"][0]); przywroc()
        if od:
            assert np.array_equal(E[s, 0], o["enkodery"]), f"odtworzenie rozjechane: odcinek {s}"
        else:
            LP[s, :n] = np.linalg.norm(B.probka(D1.calc(g, gB, None), x), axis=1)
            U[s, :n, 0], E[s, 0] = x, o["enkodery"]
        if oko is not None:
            oko(s, 0, x)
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
                zyje &= (np.linalg.norm(xb - xs, axis=1) < FB) & (x[:, 0] >= 0) & (x[:, 0] <= B.W - 1) & (x[:, 1] >= 0) & (x[:, 1] <= B.H - 1)
                x = np.clip(x, 0, [B.W - 1, B.H - 1]).astype(np.float32); U[s, :n, t + 1] = np.where(zyje[:, None], x, np.nan); E[s, t + 1] = o["enkodery"]
            if oko is not None:
                oko(s, t + 1, None)
        if ck is not None and not od and (time.time() - tck > co_s or s == ns - 1):
            tmp = Path(str(ck) + ".tmp.npz"); np.savez(tmp, U=U[:s + 1], E=E[:s + 1], LP=LP[:s + 1], s=s + 1); tmp.replace(ck); tck = time.time()
            print(time.strftime("%H:%M:%S"), "punkt kontrolny", Path(ck).name, s + 1, "/", ns, flush=True)
    return dict(U=U, E=E, LP=LP)


def grupy(U, LP, lampa_px=LAMPA_PX, r_px=40.0, tol=2.0, wzgl=0.15, min_gr=5):
    """Grupy sztywnego ruchu w każdym odcinku. → id grupy [ns, MP] (-1: brak, odrzucony przez test lampy albo za mała grupa)."""
    ns, MP = U.shape[:2]; G = np.full((ns, MP), -1); nast = 0
    for s in range(ns):
        u = U[s]; ok = ~np.isnan(u[:, :, 0]).any(1) & (LP[s] < lampa_px)  # cały odcinek śledzony, nie rusza się przy zmianie lamp
        dm = np.nan_to_num(np.linalg.norm(u - u[:, :1], axis=-1).max(1)); ok &= dm >= B.RUCH_PX; i = np.flatnonzero(ok)
        if len(i) < min_gr:
            continue
        d = np.diff(u[i], axis=1)  # [m, SEG, 2] przesunięcia w kolejnych interakcjach
        bl = np.linalg.norm(u[i, 0][:, None] - u[i, 0][None], axis=-1) < r_px
        rz = np.linalg.norm(d[:, None] - d[None], axis=-1); sk = np.maximum(np.linalg.norm(d, axis=-1)[:, None], np.linalg.norm(d, axis=-1)[None])
        A = bl & (rz <= tol + wzgl * sk).all(-1)
        lab = -np.ones(len(i), int); c = 0
        for a in range(len(i)):  # składowe spójne grafu A
            if lab[a] >= 0:
                continue
            st = [a]; lab[a] = c
            while st:
                b = st.pop()
                for e in np.flatnonzero(A[b] & (lab < 0)):
                    lab[e] = c; st.append(e)
            c += 1
        for k in range(c):
            m = lab == k
            if m.sum() >= min_gr:
                G[s, i[m]] = nast; nast += 1
    return G


def etykiety_grup(U, E, G, kol):
    """Człon każdej grupy z mediany ruchu jej torów: ruszyła się przy zmianie kanałów ⇒ k > najmniejsza pozycja zmienionego; stała przy dużej zmianie ⇒ k ≤ pozycja.
    → słownik id → (dol, gora, czy_do_dopasowania, czy_jednoznaczna)."""
    poz = np.array([kol.index(j) for j in range(6)]); wyn = {}
    for g in np.unique(G[G >= 0]):
        s, p = np.nonzero(G == g); s = s[0]; d = np.median(np.linalg.norm(np.diff(U[s, p], axis=1), axis=-1), 0); dE = np.abs(np.diff(E[s], axis=0))
        dol, gora = 0, 6
        for t in range(B.SEG):
            zk = np.flatnonzero(dE[t] > Wz.ZERO); zd = np.flatnonzero(dE[t] > Wz.DUZA)
            if d[t] >= Wz.RUSZ and len(zk):
                dol = max(dol, poz[zk].min() + 1)
            if d[t] <= Wz.STOI and len(zd):
                gora = min(gora, poz[zd].min())
        ruszone = np.zeros(7, bool); ruszone[poz[dE.max(0) > Wz.ZERO]] = True
        wyn[int(g)] = (dol, gora, bool(dol >= 1 and dol <= gora and not ruszone[dol:gora].any()), bool(dol >= 1 and dol == gora))
    return wyn


def W5c(D, ns, seed, kol, starty=8, max_torow=4000):
    """Dopasowanie łańcucha (jak W5z) na torach z grup z pewną etykietą; model ciała z grup o jednoznacznym członie."""
    t0 = time.time(); U, E = D["U"][:ns], D["E"][:ns]; em = E.reshape(-1, 6).mean(0); G = grupy(U, D["LP"][:ns]); ET = etykiety_grup(U, E, G, kol)
    s_, p_ = np.nonzero(G >= 0); gid = G[s_, p_]; dop = np.array([ET[g][2] for g in gid], bool); jed = np.array([ET[g][3] for g in gid], bool); dol = np.array([ET[g][0] for g in gid])
    T_ = lambda a: torch.tensor(np.asarray(a), dtype=torch.float32)
    def tr(m):
        uu = U[s_[m], p_[m]]; return dict(u0=T_(uu[:, 0]), Ut=T_(uu[:, 1:]), wa=torch.ones(int(m.sum()), B.SEG), e0=T_(E[s_[m], 0] - em), Et=T_(E[s_[m], 1:] - em))
    r = np.random.default_rng([seed, 31]); m_fit = np.zeros(len(gid), bool); m_fit[r.permutation(np.flatnonzero(dop))[:max_torow]] = True; S = tr(m_fit); kS = torch.tensor(dol[m_fit]); naj = None
    for st in range(starty):
        L = B.Lan(kol, torch.Generator().manual_seed(1000 * seed + st)); ld = torch.nn.Parameter(torch.zeros(len(kS)))
        try:
            Wz._lbfgs(L, ld, S, kS, 300)
        except RuntimeError:
            continue
        with torch.no_grad():
            sc = B._strata(L.przewiduj(S["u0"], ld.exp(), S["e0"], S["Et"], kS), S["Ut"], S["wa"])
        if naj is None or float(sc.median()) < naj[0]:
            naj = (float(sc.median()), L, ld, sc)
    q, L, ld, sc = naj; ok = sc < 4.0; S2 = {k: v[ok] for k, v in S.items()}; ld2 = torch.nn.Parameter(ld.data[ok].clone()); Wz._lbfgs(L, ld2, S2, kS[ok], 300)
    J = tr(jed); kJ = torch.tensor(dol[jed]); ldJ = torch.nn.Parameter(torch.zeros(len(kJ)))
    for p in L.parameters():
        p.requires_grad_(False)
    Wz._lbfgs(L, ldJ, J, kJ, 100)
    with torch.no_grad():
        sJ = B._strata(L.przewiduj(J["u0"], ldJ.exp(), J["e0"], J["Et"], kJ), J["Ut"], J["wa"]); dob = sJ < 4.0
        Xr = L.ruch(L.wstecz(J["u0"][dob], ldJ.exp()[dob]), J["e0"][dob], kJ[dob], True)
    tk = np.zeros(len(gid), int); tk[jed] = dol[jed]
    info = dict(kolejnosc=[int(x) for x in kol], tory_w_grupach=len(gid), grupy=len(ET), tory_do_dopasowania=int(dop.sum()), tory_jednoznaczne=int(jed.sum()), w_modelu=int(dob.sum()),
                mediana_straty_dopasowania=q, czas_s=time.time() - t0, k_hist=np.bincount(kJ[dob].numpy(), minlength=7).tolist(), skale=L.a.detach().numpy().round(3).tolist())
    return dict(L=L, Xr=Xr, k=kJ[dob], em=em, info=info, G=G, tor_k=tk, tor_dobre=jed, tor_seg=s_, tor_u0=U[s_, p_, 0])


# ---------- EKSPERYMENTATOR ----------
CZLON_CIALA = {6: 0, 7: 1, 8: 2, 9: 3, 10: 4, 11: 5, 12: 5, 13: 6}  # base, shoulder, upper_arm, lower_arm, wrist, gripper, camera_mount (na gripper), moving_jaw


def czlon_prawdziwy(C):
    """Id ciała MuJoCo → liczba przegubów, które je niosą (0 = podstawa albo nie-ramię). Poprawka: wcześniej numerowałem kolejne id od 1, co przesuwało człony o 1–2."""
    return np.vectorize(lambda c: CZLON_CIALA.get(int(c), 0))(C)


def diagnoza(s=199, N=300):
    """Dzieciństwo W5c na robocie pilotażowym z kotwicami prawdy (kategoria i człon każdego narożnika, prawdziwe położenia na granicach)."""
    out = R / "logs/E28/w5c/diagnoza"; out.mkdir(parents=True, exist_ok=True); w = B.Swiat(robot=s, rozmiar=(B.H, B.W)); z = w.zmysly; r = np.random.default_rng([s, 41])
    ns = N // B.SEG; V = np.full((ns, B.MAXP, B.SEG + 1, 2), np.nan, np.float32); C = np.full((ns, B.MAXP), -1); KAT = np.full((ns, B.MAXP), "", object)
    def oko(sg, t, x):
        if x is not None:
            on = z.obserwuj()["rgb"][0].astype(int); w.cienie(False); off = z.obserwuj()["rgb"][0].astype(int); w.cienie(True)
            q = w.punkty(x); n = len(x); u, v = x[:, 0].astype(int), x[:, 1].astype(int); cien = np.abs(on - off).max(-1)[v, u] > 10
            C[sg, :n] = np.where(q["na_ramieniu"], q["czlon"], -1); KAT[sg, :n] = np.where(q["na_ramieniu"], "ramie", np.where(q["czlon"] != 0, "przedmiot", np.where(cien, "cien", "tlo"))); V[sg, :n, 0] = x
        else:
            p = w.rzut(); n = int((KAT[sg] != "").sum()); V[sg, :n, t] = np.where(p["widoczny"][:n, None], p["uv"][:n], np.nan)
    try:
        B.kamera_ucznia(w, s, B.KAMERA); P = B.program(s, N, B.klucz(w.prawda()["perm"])); D = dziecinstwo(z, P, lambda: zdarzenie_lampy(w, r), oko)
    finally:
        w.zamknij()
    KT = czlon_prawdziwy(C)
    np.savez_compressed(out / "dane.npz", **D, V=V, C=C, KT=KT, KAT=KAT.astype(str))
    return out


def uczen_W5c(D, ns, seed, kol, pomieszaj=None):
    """W5c: tory odrzucone testem lampy usunięte; W5z z członem z gęstości 3D (dopisek 5)."""
    U = np.where((D["LP"] < LAMPA_PX)[:, :, None, None], D["U"], np.nan); E = D["E"]
    if pomieszaj is not None:
        E = E[pomieszaj.permutation(len(E))]
    Wz.WYBOR_CZLONU, Wz.GEST = "gestosc", (4.0, 0.02, max(3, round(3 * ns / 60)))  # ≥ 3 sąsiadów na 60 odcinków (dopisek 5)
    return Wz.W5z(dict(U=U, E=E), ns, seed, kol)


def robot(s, Ns=(300, 1000), out="logs/E28/w5c", egz_kat=None):
    """Dzieciństwo W5c (zmiany lamp, gładkie śledzenie) → egzamin (jak e28b) → W0, W1, W1-pomieszane, W5c, W5c-pomieszane."""
    O = R / out; O.mkdir(parents=True, exist_ok=True); fd = O / f"dane_s{s}.npz"; fe = (R / egz_kat if egz_kat else O) / f"egzamin_s{s}.pkl"
    if not fd.exists():
        t0 = time.time(); w = B.Swiat(robot=s, rozmiar=(B.H, B.W)); z = w.zmysly; r = np.random.default_rng([s, 41]); kat, obr = {}, {}; ocena = B.kategorie(w)
        def oko(sg, t, x):
            if x is not None and sg % 10 == 0:
                kat[sg] = ocena(x)
            if x is not None and sg in (0, 10, 59, 100, 199):
                obr[sg] = z.obserwuj()["rgb"][0].copy()
        try:
            B.kamera_ucznia(w, s, B.KAMERA); k2 = B.klucz(w.prawda()["perm"]); P = B.program(s, max(Ns), k2); ck = O / f"ck_s{s}.npz"
            D = dziecinstwo(z, P, lambda: zdarzenie_lampy(w, r), oko, ck); perm = w.prawda()["perm"]
        finally:
            w.zamknij()
        np.savez_compressed(fd, **D, perm=perm, obr_klucze=np.array(sorted(obr)), obr=np.array([obr[q] for q in sorted(obr)]), kat=json.dumps(kat), czas_sym_s=time.time() - t0)
        ck.unlink()
    if not fe.exists():
        pickle.dump(B.egzamin(s), open(fe, "wb"))
    Z = np.load(fd); D = {q: Z[q] for q in ("U", "E", "LP")}; D["F"] = np.zeros(D["U"].shape[:3] + (16,), np.float16); T = pickle.load(open(fe, "rb"))
    prawda = [int(np.flatnonzero(Z["perm"] == j)[0]) for j in range(6)]; obr = dict(zip(Z["obr_klucze"].tolist(), Z["obr"]))
    for N in Ns:
        f = O / f"s{s}_n{N}.json"
        if f.exists():
            continue
        ns = N // B.SEG; q = {t: (T[t]["u0"], T[t]["e0"], T[t]["e1"], T[t]["f0"]) for t in ("T0", "T1", "T2", "T3")}; P, info = {"W0": {t: v[0].copy() for t, v in q.items()}}, {}
        Uf = np.where((D["LP"] < LAMPA_PX)[:, :, None, None], D["U"], np.nan); kol = B.kolejnosc_zagniezdzenie(dict(U=Uf, E=D["E"]), ns)[0]; info["zagniezdzenie"] = dict(kolejnosc=kol, trafiona=kol == prawda)
        for nm, tr in (("W1", "pelny"), ("W1_pomieszane", "pomieszane")):
            m = B.W1(D, ns, s, tr); P[nm] = {t: m(*v) for t, v in q.items()}
        for nm, pm in (("W5c", None), ("W5c_pomieszane", np.random.default_rng([s, 13]))):
            M = uczen_W5c(D, ns, s, kol, pm); P[nm] = {t: B.W5_pred(M, *v[:3]) for t, v in q.items()}; info[nm] = M["info"]
            if pm is None:
                MW = M
        wyn = {nm: {t: B.miara(pp[t], T[t]["u1"]) for t in pp} for nm, pp in P.items()}
        np.savez_compressed(O / f"s{s}_n{N}_przewidywania.npz", **{f"{nm}_{t}": v for nm, pp in P.items() for t, v in pp.items()}, **{f"prawda_{t}": T[t]["u1"] for t in q})
        B.OUT = O; B.obrazy(s, N, D, MW, T, dict(W5=P["W5c"], W1=P["W1"]), obr)
        lp = D["LP"][:ns]; o = dict(seed=s, N=N, kolejnosc_prawdziwa=prawda, wyniki=wyn, info=info, kategorie_punktow=json.loads(str(Z["kat"])), odrzucone_testem_lampy=float(np.mean(lp[~np.isnan(lp)] >= LAMPA_PX)))
        f.write_text(json.dumps(o, ensure_ascii=False, indent=1))
        print(time.strftime("%H:%M:%S"), s, N, {nm: (round(v["T0"]["srednia"], 1), round(v["T3"]["srednia"], 1), round(v["T0"]["mediana"], 1), round(v["T3"]["mediana"], 1)) for nm, v in wyn.items()}, "kol", kol == prawda, flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "robot":
        a, b = map(int, sys.argv[2].split("-")); out = sys.argv[3] if len(sys.argv) > 3 else "logs/E28/w5c"; ek = sys.argv[4] if len(sys.argv) > 4 else None
        for s in range(a, b + 1):
            robot(s, out=out, egz_kat=ek)
        sys.exit()
    if sys.argv[1] == "diagnoza":
        t0 = time.time(); print(diagnoza(), round(time.time() - t0), flush=True)
