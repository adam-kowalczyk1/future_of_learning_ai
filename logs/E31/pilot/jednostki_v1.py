"""E31: uczniowie z jednostek-relacji w dwóch poziomach. Nie znają nazw ani liczby światów, chwili zmiany, przegubów, kamery ani geometrii zmian.
Poziom 1: jednostka „moja komenda i → mój enkoder i” (jedna waga g_i i jej niepewność). Uczy się lokalnie, bez wspólnej sumy.
Poziom 2: wejściem jednostek są WYJŚCIA innych jednostek: wewnętrzne położenie X (3 liczby) części ciała z zamrożonego modelu z dzieciństwa (W5c, ten sam co w B).
  Y = X + A (X − środek) + b, 12 wag (9 + 3), start w zerze („nic się nie zmieniło”); u = odczyt modelu z Y. Ślad wagi = wrażliwość odczytu × wejście. Wspólna niepewność 12×12.
  Uczony jest tylko skutek ruchu (różnica dwóch przewidywań = kotwica).
Poziom 0 (jak w B): dodatkowa lokalna reszta 2×6, szybko zapominana.
  C  bez trwałej pamięci: bieżące wagi, zapominanie.
  D  + pamięć: co ZAPIS ruchów kopia całej listy (g i 12 wag) trafia do pamięci; przywołanie = zastąpienie bieżącej listy tą, która lepiej tłumaczy ostatnie ruchy.
  E  + pamięć, ale każdy kanał poziomu 1 i grupa poziomu 2 wybierają zapamiętane relacje osobno, każda na podstawie własnych błędów.
  Dtas, Etas  kontrola: przywoływana jest zapamiętana lista z wagami przetasowanymi (ta sama liczba, wielkość i reguła wyboru, zła treść)."""
import numpy as np

import e30_serwo as D0

E, V = D0.E, D0.V
torch, T, I6, I12 = E.torch, E.T, np.eye(6), np.eye(12)
HP = dict(qA=0.01, qb=0.01, sA=0.2, sb=0.1, rs=4.0, rw=0.25, qg=0.03, rg=0.03, reszta=1, qR=2500.0, zapis=10, okno=0.75, prog=2.0, dolP=0.03, lamcz=0.97)


class C(E.UB):
    pam, osobno, tas = False, False, False

    def __init__(s, MOD, k, seed):
        super().__init__(MOD, k, seed); s.A, s.M, s.np_ = MOD["mapa"], MOD["M"].get("W5c_wyr", MOD["M"].get("W5c")), 6; L = s.M["L"]; s.f = float(L.lf.exp()); X, kk = s.M["Xr"], s.M["k"]; s.cz = []
        for j in range(1, 7):
            m = kk == j; s.cz.append(X[m if m.sum() > 5 else kk == kk.max()].median(0).values)
        s.cz, s.kq, s.em, s.sr = torch.stack(s.cz), torch.arange(1, 7), T(s.M["em"]), X[kk >= 3].median(0).values.numpy().astype(float)
        s.g, s.pg, s.w, s.Pw = np.ones(6), np.full(6, 0.05 ** 2), np.zeros(12), np.diag(np.r_[np.full(9, HP["sA"] ** 2), np.full(3, HP["sb"] ** 2)]); s.Rm, s.P = np.zeros((2, 6)), np.eye(6) * HP["qR"]
        s.bcz, s.j, s.n, s.mem, s.memg, s.sk, s.skok, s.lc = np.zeros(6), None, 0, [], [], np.random.default_rng([seed, 3103]).permutation(12), 0, 0.0

    # ---- przewidywanie
    def X(s, Eh):  # [n, 6] enkoderów → [n, 6 części, 3]
        Eh = np.atleast_2d(Eh); n = len(Eh)
        with torch.no_grad():
            return s.M["L"].ruch(s.cz.repeat(n, 1), (T(Eh) - s.em).repeat_interleave(6, 0), s.kq.repeat(n)).numpy().reshape(n, 6, 3).astype(float)

    def odczyt(s, X, w): Y = X + (X - s.sr) @ w[:9].reshape(3, 3).T + w[9:]; return s.f * Y[..., :2] / np.maximum(Y[..., 2:], 0.05), Y

    def slad(s, X, Y):  # d odczyt / d wagi: wrażliwość odczytu × wejście jednostki
        z = max(Y[2], 0.05); G = np.array([[s.f / z, 0, -s.f * Y[0] / z ** 2], [0, s.f / z, -s.f * Y[1] / z ** 2]]); return np.hstack([np.einsum("ai,j->aij", G, X - s.sr).reshape(2, 9), G])

    def skutek(s, X1, X2, w, j): return s.odczyt(X2[j], w)[0] - s.odczyt(X1[j], w)[0]

    def czesc(s, u, e):
        if s.j is None:
            kk, _ = E.wybierz(s.M, u, e); s.j = max(kk, 1) - 1
        return s.j

    def przewiduj(s, u, e, c, cn): j = s.czesc(u, e); X = s.X(np.stack([e, e + s.g * (cn - c)])); return u + s.skutek(X[0], X[1], s.w, j) + s.Rm @ (cn - c)

    def jak2(s, u, e, c):
        j, h = s.czesc(u, e), 0.05; X = s.X(np.vstack([e + h * I6 * s.g, e - h * I6 * s.g])); F = s.odczyt(X[:, j], s.w)[0]; return ((F[:6] - F[6:]) / (2 * h)).T

    def ruch(s, u, e, c, g):
        R0 = s.Rm; s.Rm = R0 + s.jak2(u, e, c)
        try:
            return super().ruch(u, e, c, g)
        finally:
            s.Rm = R0

    # ---- uczenie
    def _nll(s, X1, X2, w, P, d, j):
        q = s.skutek(X1, X2, w, j); H = s.slad(X2[j], s.odczyt(X2[j], w)[1]) - s.slad(X1[j], s.odczyt(X1[j], w)[1]); S = H @ P @ H.T + np.eye(2) * (HP["rs"] ** 2 + (HP["rw"] * np.linalg.norm(d)) ** 2); r = d - q
        return 0.5 * min(float(r @ np.linalg.solve(S, r)), 25.0) + 0.5 * np.log(np.linalg.det(S)), r, H, S

    def _nllg(s, g, pg, a, de): v = pg * a ** 2 + HP["rg"] ** 2; return 0.5 * np.minimum((de - g * a) ** 2 / v, 25.0) + 0.5 * np.log(v)

    def obserwuj(s, u0, e, c, cn, u, e2, g, pred):
        a, d, de = cn - c, u - u0, e2 - e
        if np.abs(a).max() < 1e-6:
            return
        j = s.czesc(u0, e); X1, X2 = s.X(np.stack([e, e2])); la = HP["okno"]; s.n += 1; s.skok = 0
        lg0 = s._nllg(s.g, s.pg + HP["qg"] ** 2, a, de); l0, r, H, S = s._nll(X1, X2, s.w, s.Pw, d, j); s.lc = la * s.lc + l0; s.lgc = la * getattr(s, "lgc", np.zeros(6)) + lg0
        for m in s.mem:  # świadectwo zapamiętanych list na tych samych ruchach
            m["l"] = la * m["l"] + s._nll(X1, X2, m["wp"], m["P"], d, j)[0]; m["lg"] = la * m["lg"] + s._nllg(m["gp"], m["pg"], a, de)
        # bieżące jednostki poziomu 1: każda sama
        p = s.pg + HP["qg"] ** 2; K = p * a / (p * a ** 2 + HP["rg"] ** 2); s.g, s.pg = s.g + K * (de - s.g * a), p * (1 - K * a)
        # bieżące jednostki poziomu 2: wspólna suma przewidywań, ślad × zaskoczenie
        K = s.Pw @ H.T @ np.linalg.inv(S); wo = min(1.0, 3.0 / np.sqrt(max(r @ np.linalg.solve(S, r), 1e-9))); s.w = s.w + K @ r * wo; s.Pw = s.Pw - K @ H @ s.Pw + np.diag(np.r_[np.full(9, HP["qA"] ** 2), np.full(3, HP["qb"] ** 2)])
        if s.pam and s.mem:
            s._przywolaj()
        e6 = s.odczyt(X2, s.w)[0] - s.odczyt(X1, s.w)[0] - d; s.bcz = HP["lamcz"] * s.bcz + (e6 ** 2).sum(1) / (HP["rs"] ** 2 + (HP["rw"] * np.linalg.norm(d)) ** 2); s.j = int(s.bcz.argmin()) if s.bcz.min() + 2 < s.bcz[s.j] else s.j
        if HP["reszta"]:
            q, E.HP["q"] = E.HP["q"], HP["qR"]; s._ucz_r(a, d - s.skutek(X1, X2, s.w, s.j)); s.Rm *= 0.8; E.HP["q"] = q
        if s.pam and s.n % HP["zapis"] == 0:
            w, gg = s.w.copy(), s.g.copy(); s.mem.append(dict(w=w, g=gg, wp=w[s.sk] if s.tas else w, gp=gg[s.sk[s.sk < 6]] if s.tas else gg, P=s.Pw + np.diag(np.full(12, HP["dolP"] ** 2)), pg=s.pg + 0.03 ** 2, l=s.lc, lg=s.lgc.copy()))

    def _przywolaj(s):
        """Próg = koszt wyboru spośród M zapamiętanych (ln M) + zapas: przy wielu kandydatach któryś zawsze pasuje przypadkiem."""
        prog = HP["prog"] + np.log(len(s.mem))
        if s.osobno:
            m = min(s.mem, key=lambda m: m["l"])
            if s.lc - m["l"] > prog:
                s.w, s.Pw, s.lc, s.skok = m["wp"].copy(), m["P"].copy(), m["l"], 1; s.Rm = 0 * s.Rm
            for i in range(6):
                m = min(s.mem, key=lambda m: m["lg"][i])
                if s.lgc[i] - m["lg"][i] > prog:
                    s.g[i], s.pg[i], s.lgc[i], s.skok = m["gp"][i], m["pg"][i], m["lg"][i], s.skok + 2
        else:
            m = min(s.mem, key=lambda m: m["l"] + m["lg"].sum())
            if s.lc + s.lgc.sum() - m["l"] - m["lg"].sum() > prog:
                s.w, s.Pw, s.g, s.pg, s.lc, s.lgc, s.skok = m["wp"].copy(), m["P"].copy(), m["gp"].copy(), m["pg"].copy(), m["l"], m["lg"].copy(), 1; s.Rm = 0 * s.Rm

    def zapis(s): return dict(skok=s.skok, j=s.j)


class D(C): pam = True


class Eo(C): pam, osobno = True, True


class Dtas(D): tas = True


class Etas(Eo): tas = True


WAR = dict(A=E.UB, B=D0.Wkotu, C=C, D=D, E=Eo, Dtas=Dtas, Etas=Etas)
