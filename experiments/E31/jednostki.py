"""E31: uczniowie z jednostek-relacji w dwóch poziomach. Nie znają nazw ani liczby światów, chwili zmiany, przegubów, kamery ani geometrii zmian.
Poziom 1: jednostka „moja komenda i → mój enkoder i”: e = g·c + b (dwie wagi i ich niepewność). Uczy się lokalnie, bez wspólnej sumy, także z pozy na starcie celu.
Poziom 2: wejściem jednostek są WYJŚCIA innych jednostek: wewnętrzne położenie X (3 liczby) części ciała z zamrożonego modelu z dzieciństwa (W5c, ten sam co w B).
  Y = X + A (X − środek) + b, 12 wag (9 + 3), u = odczyt modelu z Y. Ślad wagi = wrażliwość odczytu × wejście. Uczony jest tylko skutek ruchu (kotwica).
  Utrwalanie: po każdym ruchu wagi dopasowane do powtórki ostatnich własnych ruchów (Gauss–Newton) z punktem startowym (w0, P0). Punkt startowy = przywołane wspomnienie; „nic się nie zmieniło” (zera) ma każdy wariant.
Poziom 0 (jak w B): lokalna reszta 2×6, szybko zapominana.
Zmianę wykrywa samo świadectwo: jeśli wspomnienie (albo zera) lepiej przewidywało ostatnie ruchy niż bieżące wagi, staje się punktem startowym, a starsze ruchy znikają z powtórki.
  C     bez trwałej pamięci: jedyne „wspomnienie” to zera z dzieciństwa.
  D     + pamięć: co ZAPIS ruchów kopia całej listy (oba poziomy) trafia do pamięci; przywoływana zawsze cała.
  E     + pamięć, ale każdy kanał poziomu 1 i grupa poziomu 2 wybierają wspomnienie osobno, każde na podstawie własnych błędów.
  Dtas, Etas  kontrola: wspomnienia mają przetasowane wagi (ta sama liczba, wielkość i reguła wyboru, zła treść).
  Dwyr  DIAGNOSTYCZNY SUFIT (uprzywilejowany): ewaluator podaje chwilę zmiany i właściwe wspomnienie (e31.py), jeśli istnieje."""
import numpy as np

import e30_serwo as D0

E, V = D0.E, D0.V
torch, T, I6 = E.torch, E.T, np.eye(6)
HP = dict(sA=0.1, sb=0.1, rs=4.0, rw=0.25, lam=0.95, ile=40, qg=0.03, qb1=0.02, r1=0.02, qR=2500.0, gasR=0.8, zapis=10, okno=0.75, prog=2.0, dolP=0.03, zost=2, tlum=1.0)


def zera(): return np.zeros(12), np.diag(np.r_[np.full(9, HP["sA"] ** 2), np.full(3, HP["sb"] ** 2)])


class C(E.UB):
    pam, osobno, tas = False, False, False

    def __init__(s, MOD, k, seed):
        super().__init__(MOD, k, seed); s.M, s.np_ = MOD["M"].get("W5c_wyr", MOD["M"].get("W5c")), 6; s.L = s.M["L"]; s.f = float(s.L.lf.exp()); X, kk = s.M["Xr"], s.M["k"]; s.cz = []
        for j in range(1, 7):
            m = kk == j; s.cz.append(X[m if m.sum() > 5 else kk == kk.max()].median(0).values)
        s.cz, s.kq, s.em, s.sr = torch.stack(s.cz), torch.arange(1, 7), T(s.M["em"]), X[kk >= 3].median(0).values.numpy().astype(float); s.sk = np.random.default_rng([seed, 3103]).permutation(12)
        s.th, s.Pt = np.tile([1.0, 0.0], (6, 1)), np.tile(np.diag([0.05 ** 2, 0.03 ** 2]), (6, 1, 1)); s.w, s.Pw = zera(); s.w0, s.P0 = zera(); s.Rm, s.P = np.zeros((2, 6)), I6 * HP["qR"]
        s.j, s.n, s.buf, s.lc, s.lgc, s.skok, s.nowy = None, 0, [], 0.0, np.zeros(6), 0, True; s.mem = [dict(w=s.w, P=s.Pw, th=s.th.copy(), Pt=s.Pt.copy(), l=0.0, lg=np.zeros(6))]

    # ---- przewidywanie
    def X(s, Eh):  # [n, 6] enkoderów → [n, 3]: położenie własnej części ciała w modelu
        Eh = np.atleast_2d(Eh); n = len(Eh)
        with torch.no_grad():
            return s.L.ruch(s.cz[s.j:s.j + 1].repeat(n, 1), T(Eh) - s.em, s.kq[s.j:s.j + 1].repeat(n)).numpy().astype(float)

    def odczyt(s, X, w): Y = X + (X - s.sr) @ w[:9].reshape(3, 3).T + w[9:]; return s.f * Y[..., :2] / np.maximum(Y[..., 2:], 0.05), Y

    def slad(s, X, Y):  # d odczyt / d wagi: wrażliwość odczytu × wejście jednostki; [n, 2, 12]
        z = np.maximum(Y[:, 2], 0.05); o = 0 * z; G = s.f * np.stack([np.stack([1 / z, o, -Y[:, 0] / z ** 2], 1), np.stack([o, 1 / z, -Y[:, 1] / z ** 2], 1)], 1); return np.concatenate([np.einsum("nai,nj->naij", G, X - s.sr).reshape(len(X), 2, 9), G], 2)

    def skutek(s, X1, X2, w): return s.odczyt(X2, w)[0] - s.odczyt(X1, w)[0]

    def enk(s, e, c, cn): return e + s.th[:, 0] * (cn - c) if s.nowy else s.th[:, 0] * cn + s.th[:, 1]

    def _start(s, u, e, c):  # własna poza na starcie celu: komenda i enkoder znane bez ruchu
        if s.j is None:
            s.j = max(E.wybierz(s.M, u, e)[0], 1) - 1
        if s.pierwszy:
            s.pierwszy = False; s._ucz1(c, e, s._nll1(s.th, s.Pt, c, e)); s.nowy = False

    def nowy_cel(s, u, g): super().nowy_cel(u, g); s.pierwszy = True

    def przewiduj(s, u, e, c, cn): s._start(u, e, c); X = s.X(np.stack([e, s.enk(e, c, cn)])); return u + s.skutek(X[:1], X[1:], s.w)[0] + s.Rm @ (cn - c)

    def jak2(s, u, e, c): h = 0.05; F = s.odczyt(s.X(np.vstack([e + h * I6 * s.th[:, 0], e - h * I6 * s.th[:, 0]])), s.w)[0]; return ((F[:6] - F[6:]) / (2 * h)).T

    def ruch(s, u, e, c, g):
        s._start(u, e, c); R0 = s.Rm; s.Rm = R0 + s.jak2(u, e, c)
        try:
            return super().ruch(u, e, c, g)
        finally:
            s.Rm = R0

    # ---- poziom 1
    def _nll1(s, th, Pt, c, e): h = np.stack([c, np.ones(6)], 1); v = np.einsum("ia,iab,ib->i", h, Pt + np.diag([HP["qg"] ** 2, HP["qb1"] ** 2]), h) + HP["r1"] ** 2; r = e - (th * h).sum(1); return 0.5 * np.minimum(r ** 2 / v, 25.0) + 0.5 * np.log(v)

    def _ucz1(s, c, e, l):
        s.lgc = HP["okno"] * s.lgc + l; h = np.stack([c, np.ones(6)], 1); P = s.Pt + np.diag([HP["qg"] ** 2, HP["qb1"] ** 2]); K = np.einsum("iab,ib->ia", P, h); K /= ((K * h).sum(1) + HP["r1"] ** 2)[:, None]
        for m in s.mem:
            m["lg"] = HP["okno"] * m["lg"] + s._nll1(m["th"], m["Pt"], c, e)
        s.th = s.th + K * (e - (s.th * h).sum(1))[:, None]; s.Pt = P - np.einsum("ia,ib,ibc->iac", K, h, P)

    # ---- poziom 2
    def _nll2(s, X1, X2, w, P, d):
        F2, Y2 = s.odczyt(X2, w); F1, Y1 = s.odczyt(X1, w); H = s.slad(X2, Y2)[0] - s.slad(X1, Y1)[0]; r = d - (F2 - F1)[0]; S = H @ P @ H.T + np.eye(2) * (HP["rs"] ** 2 + (HP["rw"] * np.linalg.norm(d)) ** 2); return 0.5 * min(float(r @ np.linalg.solve(S, r)), 25.0) + 0.5 * float(np.log(np.linalg.det(S)))

    def _utrwal(s, it=3):
        X1, X2, d = (np.stack([b[i] for b in s.buf]) for i in range(3)); a = HP["lam"] ** np.arange(len(d))[::-1] / (HP["rs"] ** 2 + (HP["rw"] * np.linalg.norm(d, axis=1)) ** 2); Pi = np.linalg.inv(s.P0); w = s.w
        for _ in range(it):
            F1, Y1 = s.odczyt(X1, w); F2, Y2 = s.odczyt(X2, w); H = s.slad(X2, Y2) - s.slad(X1, Y1); r = d - (F2 - F1); z = np.sqrt((r ** 2).sum(1) / (HP["rs"] ** 2 + (HP["rw"] * np.linalg.norm(d, axis=1)) ** 2) + 1e-9); q = a * np.minimum(1, 3 / z)
            A = Pi + np.einsum("n,nai,naj->ij", q, H, H); w = w + HP["tlum"] * np.linalg.solve(A, Pi @ (s.w0 - w) + np.einsum("n,nai,na->i", q, H, r))
        s.w, s.Pw = w, np.linalg.inv(A)

    # ---- uczenie i pamięć
    def obserwuj(s, u0, e, c, cn, u, e2, g, pred):
        if np.abs(cn - c).max() < 1e-6:
            return
        s._start(u0, e, c); d = u - u0; X = s.X(np.stack([e, e2])); s.n += 1; s.skok = 0; s._ucz1(cn, e2, s._nll1(s.th, s.Pt, cn, e2)); s.lc = HP["okno"] * s.lc + s._nll2(X[:1], X[1:], s.w, s.Pw, d)
        for m in s.mem:
            m["l"] = HP["okno"] * m["l"] + s._nll2(X[:1], X[1:], m["w"], m["P"], d)
        s.buf = (s.buf + [(X[0], X[1], d)])[-HP["ile"]:]; s._przywolaj(); s._utrwal(); q, E.HP["q"] = E.HP["q"], HP["qR"]; s._ucz_r(cn - c, d - s.skutek(X[:1], X[1:], s.w)[0]); s.Rm = s.Rm * HP["gasR"]; E.HP["q"] = q
        if s.pam and s.n % HP["zapis"] == 0:
            s.zapamietaj()

    def zapamietaj(s):
        w, th = s.w.copy(), s.th.copy()
        if s.tas:  # te same liczby na złych miejscach
            w, th = w[s.sk], th[s.sk[s.sk < 6]]
        s.mem.append(dict(w=w, P=s.Pw + np.eye(12) * HP["dolP"] ** 2, th=th, Pt=s.Pt + np.diag([0.03 ** 2, 0.02 ** 2]), l=s.lc, lg=s.lgc.copy()))

    def _wez2(s, m): s.w0, s.P0, s.w, s.Pw, s.lc = m["w"], m["P"], m["w"].copy(), m["P"].copy(), m["l"]; s.buf = s.buf[-HP["zost"]:]; s.Rm = 0 * s.Rm

    def _przywolaj(s):
        """Próg = koszt wyboru spośród M wspomnień (ln M) + zapas: przy wielu kandydatach któryś zawsze pasuje przypadkiem."""
        prog = HP["prog"] + np.log(len(s.mem))
        if s.osobno or not s.pam:
            m = min(s.mem, key=lambda m: m["l"])
            if s.lc - m["l"] > prog:
                s._wez2(m); s.skok = 1
            for i in range(6):
                m = min(s.mem, key=lambda m: m["lg"][i])
                if s.lgc[i] - m["lg"][i] > prog:
                    s.th[i], s.Pt[i], s.lgc[i], s.skok = m["th"][i], m["Pt"][i], m["lg"][i], s.skok + 2
        else:
            m = min(s.mem, key=lambda m: m["l"] + m["lg"].sum())
            if s.lc + s.lgc.sum() - m["l"] - m["lg"].sum() > prog:
                s._wez2(m); s.th, s.Pt, s.lgc, s.skok = m["th"].copy(), m["Pt"].copy(), m["lg"].copy(), 1

    def zapis(s): return dict(skok=s.skok)


class D(C): pam = True


class Eo(C): pam, osobno = True, True


class Dtas(D): tas = True


class Etas(Eo): tas = True


class Dwyr(C):
    """Sufit: wspomnienie z końca okresu wskazane przez ewaluator, w chwili zmiany; poza tym jak C."""

    def zmiana(s, skad2, skad1, nazwa):
        s.kon = getattr(s, "kon", {}); s.kon[nazwa] = dict(w=s.w.copy(), P=s.Pw + np.eye(12) * HP["dolP"] ** 2, th=s.th.copy(), Pt=s.Pt + np.diag([0.03 ** 2, 0.02 ** 2])); z = s.mem[0]; m2, m1 = s.kon.get(skad2, z), s.kon.get(skad1, z)
        s.buf = []; s.w0, s.P0, s.w, s.Pw, s.lc, s.Rm = m2["w"], m2["P"], m2["w"].copy(), m2["P"].copy(), 0.0, 0 * s.Rm; s.th, s.Pt, s.lgc = m1["th"].copy(), m1["Pt"].copy(), np.zeros(6)


# ponytail: Cv1 = poprzednia wersja (uczenie ruch po ruchu) tylko do pilotażu
WAR = dict(A=E.UB, B=D0.Wkotu, C=C, D=D, E=Eo, Dtas=Dtas, Etas=Etas, Dwyr=Dwyr)
try:
    import jednostki_v1

    WAR["Cv1"] = jednostki_v1.C
except ImportError:
    pass
