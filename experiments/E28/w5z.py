"""W5z — łańcuch z obrazu, wersja 2 (dopisek 4). Uczeń jak w e28b.py (tylko RGB, enkodery, komendy, czas); zmiany wobec W5 z dopisku 3:
1. kolejność przegubów z reguły zagnieżdżenia (E2z, 12/12), bez przeglądu permutacji;
2. człon punktu z samych danych: poruszony w interakcji ⇒ niesie go któryś ze zmienionych kanałów (k > najmniejsza pozycja zmienionego);
   stoi przy dużej zmianie kanału ⇒ k ≤ pozycja tego kanału. Do dopasowania łańcucha biorę tylko tory, dla których wszystkie k zgodne z danymi
   dają to samo przewidywanie (kanały między dolną a górną granicą się nie ruszały) — ich etykieta jest dla dopasowania pewna;
3. dopasowanie przy stałych etykietach, wiele startów LBFGS, potem odrzucenie torów niezgodnych (cienie, zgubione) i dopracowanie;
4. model ciała (chmura) tylko z torów o jednoznacznym członie (dolna = górna granica) i małej reszcie.
Samosprawdzenie: `syntetyka()` — tory z losowego łańcucha tej samej klasy (prawdziwe u0 i enkodery robota pilotażowego) + 20% torów-śmieci,
egzamin syntetyczny przez W5_pred.
  python w5z.py syntetyka [ZIARNA]"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e28b as B  # noqa: E402

WYBOR_CZLONU = "dane"  # „dane”: jednoznaczny z danych; „margines”: najlepiej tłumaczący przy dopasowanym łańcuchu
RUSZ, STOI, DUZA, ZERO = 4.0, 0.6, 0.1, 0.005  # px, px, zmiana enkodera „duża”, „żadna” (ustalone na syntetyce, dopisek 4)


def etykiety(Tr, kol):
    poz = torch.tensor([kol.index(j) for j in range(6)]); E = torch.cat([Tr["e0"][:, None], Tr["Et"]], 1); U = torch.cat([Tr["u0"][:, None], Tr["Ut"]], 1)
    dE = (E[:, 1:] - E[:, :-1]).abs(); d = (U[:, 1:] - U[:, :-1]).norm(dim=-1); w = Tr["wa"] > 0
    def pmin(m):
        return torch.where(m, poz.expand_as(m), torch.full(m.shape, 6, dtype=torch.long)).min(-1).values
    p_kazda, p_duza = pmin(dE > ZERO), pmin(dE > DUZA)
    dol = torch.where(w & (d >= RUSZ) & (p_kazda < 6), p_kazda + 1, torch.zeros_like(p_kazda)).max(1).values
    gora = torch.where(w & (d <= STOI) & (p_duza < 6), p_duza, torch.full_like(p_duza, 6)).min(1).values
    ruszone = torch.zeros(len(dol), 7, dtype=torch.bool)  # które pozycje łańcucha w ogóle się zmieniały w odcinku
    ruszone[:, :6] = (dE.max(1).values > ZERO)[:, poz.argsort()]
    zakres = torch.arange(7)[None] ; miedzy = (zakres >= dol[:, None]) & (zakres < gora[:, None])
    do_dop = (dol >= 1) & (dol <= gora) & ~(ruszone & miedzy).any(1)  # wszystkie k z [dol, gora] dają to samo przewidywanie
    return dol, gora, do_dop, (dol == gora) & (dol >= 1)


def _lbfgs(L, ld, Tr, k, it):
    o = torch.optim.LBFGS(list(L.parameters()) + [ld], max_iter=it, line_search_fn="strong_wolfe")

    def zam():
        o.zero_grad(); l = B._strata(L.przewiduj(Tr["u0"], ld.exp(), Tr["e0"], Tr["Et"], k), Tr["Ut"], Tr["wa"]).mean() + 1e-3 * (ld ** 2).mean(); l.backward(); return l
    o.step(zam)


def _sub(Tr, m):
    return {q: v[m] for q, v in Tr.items() if torch.is_tensor(v)}


MARG = (4.0, 3.0, 2.0)
GEST = (4.0, 0.03, 3)  # kandydat (tor, k): strata < 4 i ≤ min + max(1, 0,5·min); promień = 3% mediany głębokości; ≥ 3 sąsiadów z innych odcinków


@torch.no_grad()
def gestosc(L, Tr, Ls, Ds, rundy=3):
    """Człon toru = ten, przy którym jego punkt w układzie odniesienia członu ma najwięcej sąsiadów (ten sam człon, INNE odcinki, czyli inne pozy).
    Przy złym członie punkty z różnych póz się rozjeżdżają, przy dobrym nakładają (spójność 3D przez całe dzieciństwo)."""
    n = len(Ls); mn = Ls.min(1).values; kand = (Ls < GEST[0]) & (Ls <= mn[:, None] + torch.clamp(0.5 * mn[:, None], min=1.0)); ti, ki = torch.nonzero(kand, as_tuple=True)
    X = L.ruch(L.wstecz(Tr["u0"][ti], Ds[ti, ki]), Tr["e0"][ti], ki, True); rho = GEST[1] * float(Ds[ti, ki].median()); seg = torch.as_tensor(Tr["seg"])[ti]
    akt = torch.ones(len(ti), dtype=torch.bool)  # start: wszyscy kandydaci liczą się jako sąsiedzi (bez samowzmacniania pierwszego wyboru)
    for _ in range(rundy):
        g = torch.zeros(len(ti))
        for a in range(0, len(ti), 2000):
            dd = torch.cdist(X[a:a + 2000], X[akt]); sam = (ki[a:a + 2000, None] == ki[akt][None]) & (seg[a:a + 2000, None] != seg[akt][None])
            g[a:a + 2000] = ((dd < rho) & sam).sum(1).float()
        sc = g - 1e-3 * Ls[ti, ki]  # remis: mniejsza strata
        naj = torch.full((n,), -1e9); naj.scatter_reduce_(0, ti, sc, reduce="amax"); akt = sc >= naj[ti]
    k = torch.zeros(n, dtype=torch.long); gg = torch.zeros(n); k[ti[akt]] = ki[akt]; gg[ti[akt]] = (sc[akt] + 1e-3 * Ls[ti[akt], ki[akt]]).round()
    return k, (k > 0) & (gg >= GEST[2])  # człon wygrywa, gdy jego strata < 4 i następna > 3 × ta + 2


def przy_kazdym_czlonie(L, Tr, sk):
    """Strata toru przy każdym członie k = 1..6, z głębokością dopasowaną osobno (siatka, potem LBFGS głębokości przy zamrożonym łańcuchu). → [n, 7] (k = 0: inf)."""
    n = len(Tr["u0"]); Ls = torch.full((n, 7), float("inf")); Ds = torch.ones(n, 7)
    for p in L.parameters():
        p.requires_grad_(False)
    for k in range(1, 7):
        kk = torch.full((n,), k)
        with torch.no_grad():
            naj = torch.full((n,), float("inf")); dd = torch.ones(n)
            for d in B.DG * sk:
                l = B._strata(L.przewiduj(Tr["u0"], d.expand(n), Tr["e0"], Tr["Et"], kk), Tr["Ut"], Tr["wa"]); b = l < naj; naj[b], dd[b] = l[b], d
        ld = torch.nn.Parameter(dd.log()); o = torch.optim.LBFGS([ld], max_iter=50, line_search_fn="strong_wolfe")

        def zam():
            o.zero_grad(); q = B._strata(L.przewiduj(Tr["u0"], ld.exp(), Tr["e0"], Tr["Et"], kk), Tr["Ut"], Tr["wa"]).sum(); q.backward(); return q
        o.step(zam)
        with torch.no_grad():
            Ls[:, k] = B._strata(L.przewiduj(Tr["u0"], ld.exp(), Tr["e0"], Tr["Et"], kk), Tr["Ut"], Tr["wa"]); Ds[:, k] = ld.exp()
    for p in L.parameters():
        p.requires_grad_(True)
    return Ls, Ds


def W5z(D, ns, seed, kol, Tr=None, starty=8, max_torow=4000):
    t0 = time.time(); em = D["E"][:ns].reshape(-1, 6).mean(0) if D is not None else 0.0; Tr = Tr if Tr is not None else B.tory(D, ns, em)
    dol, gora, do_dop, jedn = etykiety(Tr, kol); r = np.random.default_rng([seed, 21]); idx = np.flatnonzero(do_dop.numpy()); idx = r.permutation(idx)[:max_torow]
    S = _sub(Tr, torch.tensor(idx)); kS = dol[idx]; naj = None
    for st in range(starty):
        L = B.Lan(kol, torch.Generator().manual_seed(1000 * seed + st)); ld = torch.nn.Parameter(torch.zeros(len(idx)))
        try:
            _lbfgs(L, ld, S, kS, 300)
        except RuntimeError:
            continue
        with torch.no_grad():
            s = B._strata(L.przewiduj(S["u0"], ld.exp(), S["e0"], S["Et"], kS), S["Ut"], S["wa"]); q = float(s.median())
        if naj is None or q < naj[0]:
            naj = (q, L, ld, s)
    q, L, ld, s = naj; ok = s < 4.0  # reszta < ok. 2 px: tor zgodny z łańcuchem
    S2 = _sub(S, ok); ld2 = torch.nn.Parameter(ld.data[ok].clone()); _lbfgs(L, ld2, S2, kS[ok], 300)
    # model ciała: człon toru = ten, który przy dopasowanym łańcuchu wyraźnie najlepiej tłumaczy jego ruch (margines), albo jednoznaczny z danych
    if WYBOR_CZLONU == "margines":
        Ls, Ds = przy_kazdym_czlonie(L, Tr, float(ld2.exp().median()))
        s2, i2 = Ls.sort(1); jedn = (s2[:, 0] < MARG[0]) & (s2[:, 1] > MARG[1] * s2[:, 0] + MARG[2]); dol = i2[:, 0]
    if WYBOR_CZLONU == "gestosc":
        Ls, Ds = przy_kazdym_czlonie(L, Tr, float(ld2.exp().median())); dol, jedn = gestosc(L, Tr, Ls, Ds)
    J = _sub(Tr, jedn); kJ = dol[jedn]; ldJ = torch.nn.Parameter(torch.zeros(int(jedn.sum())))
    for p in L.parameters():
        p.requires_grad_(False)
    _lbfgs(L, ldJ, J, kJ, 100)
    with torch.no_grad():
        sJ = B._strata(L.przewiduj(J["u0"], ldJ.exp(), J["e0"], J["Et"], kJ), J["Ut"], J["wa"]); dob = sJ < 4.0
        Xr = L.ruch(L.wstecz(J["u0"][dob], ldJ.exp()[dob]), J["e0"][dob], kJ[dob], True)
    info = dict(kolejnosc=[int(x) for x in kol], tory_poruszone=len(Tr["u0"]), tory_do_dopasowania=int(do_dop.sum()), tory_jednoznaczne=int(jedn.sum()), w_modelu=int(dob.sum()),
                mediana_straty_dopasowania=q, czas_s=time.time() - t0, k_hist=np.bincount(kJ[dob].numpy(), minlength=7).tolist(), skale=L.a.detach().numpy().round(3).tolist(), ogniskowa=float(L.lf.exp()))
    return dict(L=L, Xr=Xr, k=kJ[dob], em=em, info=info, tor_k=dol.numpy(), tor_dobre=jedn.numpy(), tor_seg=Tr["seg"], tor_u0=Tr["u0"].numpy())


def _widoczne(uv, z, H=480, W=640, r=3.0):
    """Punkt widoczny, gdy w promieniu r px nie ma punktu bliżej o > 2% głębokości (przybliżony z-bufor)."""
    w = (uv[:, 0] >= 0) & (uv[:, 0] < W) & (uv[:, 1] >= 0) & (uv[:, 1] < H) & (z > 0.05); idx = np.flatnonzero(w); ok = np.zeros(len(uv), bool)
    for i in idx:
        bl = idx[np.linalg.norm(uv[idx] - uv[i], axis=1) < r]; ok[i] = z[i] <= z[bl].min() * 1.02
    return ok


def syntetyka(seed, dane="logs/E28/e28b/pilot/dane_s199.npz", egz="logs/E28/e28b/pilot/egzamin_s199.pkl", ns=200, na_odcinek=80):
    """Sztuczne ciało: losowy łańcuch tej samej klasy; człon k to spójny „kij” punktów między punktami kolejnych osi (promień 2 cm).
    Dla każdego odcinka prawdziwego dzieciństwa (te same enkodery): widoczne punkty ciała przy e0, ich ruch przez łańcuch + szum 0,5 px,
    + 20% torów-śmieci (błądzenie). Egzamin syntetyczny: widoczny punkt ciała przy e0 z prawdziwego egzaminu (T0, T3), prawda przy e1."""
    import pickle
    R = Path(__file__).resolve().parents[2]; Z = np.load(R / dane); E = Z["E"][:ns]; T = pickle.load(open(R / egz, "rb")); em = E.reshape(-1, 6).mean(0)
    g = torch.Generator().manual_seed(seed); r = np.random.default_rng(seed); kol = [int(x) for x in r.permutation(6)]; P = B.Lan(kol, g)
    with torch.no_grad():
        P.w.data = torch.randn(6, 3, generator=g); P.a.data = 0.6 + 0.8 * torch.rand(6, generator=g)
        pp = [np.array([0.0, 0.15, 1.1])]  # punkty osi: łańcuch „kroczący” od podstawy, kroki 6–14 cm
        for m in range(6):
            pp.append(pp[-1] + r.normal(size=3) * 0.06 + np.array([0, -0.06, -0.02]))
        for m in range(6):
            P.p.data[kol[m]] = torch.tensor(pp[m], dtype=torch.float32)
        ciala = []
        for k in range(1, 7):
            a, b = pp[k - 1], pp[k]; s = r.uniform(0, 1, (300, 1)); X = a + s * (b - a) + r.normal(size=(300, 3)) * 0.02; ciala.append((X, np.full(300, k)))
        Xb = torch.tensor(np.concatenate([c[0] for c in ciala]), dtype=torch.float32); kb = torch.tensor(np.concatenate([c[1] for c in ciala]))
        T_ = lambda a: torch.tensor(np.asarray(a) - em, dtype=torch.float32)
        L = {q: [] for q in ("u0", "Ut", "e0", "Et", "k", "seg")}
        for s in range(ns):
            X0 = P.ruch(Xb, T_(E[s, 0]).expand(len(Xb), 6), kb); uv = P.rzut(X0).numpy(); vis = np.flatnonzero(_widoczne(uv, X0[:, 2].numpy()))
            w = r.choice(vis, min(na_odcinek, len(vis)), replace=False)
            Ut = torch.stack([P.rzut(P.ruch(Xb[w], T_(E[s, t]).expand(len(w), 6), kb[w])) for t in range(1, 6)], 1)
            L["u0"].append(torch.tensor(uv[w])); L["Ut"].append(Ut + 0.5 * torch.randn(Ut.shape, generator=g)); L["e0"].append(T_(E[s, 0]).expand(len(w), 6)); L["Et"].append(T_(E[s, 1:]).expand(len(w), 5, 6)); L["k"].append(kb[w]); L["seg"].append(np.full(len(w), s))
        Tr = {q: (torch.cat(v) if q != "seg" else np.concatenate(v)) for q, v in L.items()}; n = len(Tr["u0"]); Tr["wa"] = torch.ones(n, 5); k = Tr.pop("k")
        smiec = torch.rand(n, generator=g) < 0.2; Tr["Ut"][smiec] = Tr["u0"][smiec, None] + torch.cumsum(3 * torch.randn(int(smiec.sum()), 5, 2, generator=g), 1)
        ruch = (Tr["Ut"] - Tr["u0"][:, None]).norm(dim=-1).max(1).values >= B.RUCH_PX; Tr = {q: v[ruch] if torch.is_tensor(v) else v[ruch.numpy()] for q, v in Tr.items()}; k = k[ruch]; smiec = smiec[ruch]
    M = W5z(None, ns, seed, kol, Tr=Tr); M["em"] = em; wyn = dict(seed=seed, kolejnosc=kol, info=M["info"])
    dol, gora, do_dop, jedn = etykiety(Tr, kol); dob = ~smiec
    wyn["etykiety_jednoznaczne_trafne_bez_smieci"] = float((dol[jedn & dob] == k[jedn & dob]).float().mean())
    for t in ("T0", "T3"):
        e0, e1 = T[t]["e0"][:150], T[t]["e1"][:150]; uq, up = [], []; rr = np.random.default_rng([seed, int(t == "T3")])
        with torch.no_grad():
            for i in range(len(e0)):
                X = P.ruch(Xb, T_(e0[i]).expand(len(Xb), 6), kb); uv = P.rzut(X).numpy(); vis = np.flatnonzero(_widoczne(uv, X[:, 2].numpy()))
                j = rr.choice(vis); X1 = P.ruch(Xb[j:j + 1], T_(e1[i:i + 1]), kb[j:j + 1]); uq.append(uv[j]); up.append(P.rzut(X1).numpy()[0])
        uq, up = np.array(uq), np.array(up); pr = B.W5_pred(M, uq, e0, e1)
        wyn[t] = dict(W5z_mediana=float(np.median(np.linalg.norm(pr - up, axis=1))), W5z_srednia=float(np.linalg.norm(pr - up, axis=1).mean()),
                      W0_mediana=float(np.median(np.linalg.norm(uq - up, axis=1))), W0_srednia=float(np.linalg.norm(uq - up, axis=1).mean()))
    return wyn


def robot(s, Ns=(300, 1000), kat="logs/E28/e28b", out="logs/E28/w5z", pomieszane=True):
    """W5z na prawdziwych danych robota: dzieciństwo i egzamin z e28b.py (te same pliki), kolejność z reguły zagnieżdżenia ucznia."""
    import pickle
    R = Path(__file__).resolve().parents[2]; K, O = R / kat, R / out; O.mkdir(parents=True, exist_ok=True); Z = np.load(K / f"dane_s{s}.npz"); D = {q: Z[q] for q in ("U", "F", "E")}
    T = pickle.load(open(K / f"egzamin_s{s}.pkl", "rb")); perm = Z["perm"]; prawda = [int(np.flatnonzero(perm == j)[0]) for j in range(6)]; obr = dict(zip(Z["obr_klucze"].tolist(), Z["obr"]))
    for N in Ns:
        f = O / f"s{s}_n{N}.json"
        if f.exists():
            continue
        ns = N // B.SEG; kol = B.kolejnosc_zagniezdzenie(D, ns)[0]; q = {t: (T[t]["u0"], T[t]["e0"], T[t]["e1"]) for t in ("T0", "T1", "T2", "T3")}; P, info = {}, {}
        M = W5z(D, ns, s, kol); P["W5z"] = {t: B.W5_pred(M, *v) for t, v in q.items()}; info["W5z"] = M["info"]
        if pomieszane:
            Mp = W5z({**D, "E": D["E"][np.random.default_rng([s, 13]).permutation(len(D["E"]))]}, ns, s, kol)  # kontrola: enkodery odcinków przetasowane
            P["W5z_pomieszane"] = {t: B.W5_pred(Mp, *v) for t, v in q.items()}; info["W5z_pomieszane"] = Mp["info"]
        wyn = {nm: {t: B.miara(pp[t], T[t]["u1"]) for t in pp} for nm, pp in P.items()}
        e = json.load(open(K / f"s{s}_n{N}.json"))["wyniki"]; wyn.update({nm: e[nm] for nm in ("W0", "W1", "W1_obraz", "W1_pomieszane") if nm in e})
        np.savez_compressed(O / f"s{s}_n{N}_przewidywania.npz", **{f"{nm}_{t}": v for nm, pp in P.items() for t, v in pp.items()})
        P1 = np.load(K / f"s{s}_n{N}_przewidywania.npz"); PP = dict(W5=P["W5z"], W1={t: P1[f"W1_{t}"] for t in q})
        B.OUT = O; B.obrazy(s, N, D, M, T, PP, obr)
        o = dict(seed=s, N=N, kolejnosc_prawdziwa=prawda, kolejnosc_zagniezdzenie=kol, wyniki=wyn, info=info); f.write_text(json.dumps(o, ensure_ascii=False, indent=1))
        print(time.strftime("%H:%M:%S"), s, N, {nm: (round(v["T0"]["srednia"], 1), round(v["T3"]["srednia"], 1)) for nm, v in wyn.items()}, "kol", kol == prawda, flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "robot":
        a, b = map(int, sys.argv[2].split("-")); kat = sys.argv[3] if len(sys.argv) > 3 else "logs/E28/e28b"; out = sys.argv[4] if len(sys.argv) > 4 else "logs/E28/w5z"
        for s in range(a, b + 1):
            robot(s, kat=kat, out=out)
        sys.exit()
    if sys.argv[1] == "syntetyka":
        z = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else [1, 2, 3]; out = []
        for s in z:
            w = syntetyka(s); out.append(w); print(json.dumps(w, ensure_ascii=False), flush=True)
        f = Path(__file__).resolve().parents[2] / "logs/E28/w5z/syntetyka.json"; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(out, ensure_ascii=False, indent=1))
