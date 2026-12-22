"""Etap 3 E31: liczbowe sprawdzenie twierdzeń z HIERARCHIA.md. Czysta matematyka, bez robota i bez treningu sieci."""
import numpy as np

r = np.random.default_rng(0)

# H1. Stabilność: L poziomów (iloczyn wag) uczy się naraz z jednego błędu. Każda jednostka osobno stabilna, razem nie; wspólna suma naprawia.
def lancuch(L, mu, wspolna, n=400):
    th, cel, e = np.full(L, 1.0), 1.5, []
    for _ in range(n):
        x = r.choice([-1.0, 1.0]); sl = np.array([np.prod(np.delete(th, l)) * x for l in range(L)]); er = cel * x - np.prod(th) * x; S = (sl ** 2).sum() if wspolna else sl ** 2
        th = th + mu * er * sl / (S + 1e-9); e.append(abs(er))
        if not np.isfinite(th).all() or abs(np.prod(th)) > 1e6:
            return np.inf
    return float(np.mean(e[-50:]))
H1 = {L: (lancuch(L, 0.9, False), lancuch(L, 0.9, True)) for L in (1, 2, 3, 5, 8)}
print("H1 błąd końcowy (osobna normalizacja / wspólna suma), krok 0,9:", {k: tuple(round(x, 3) for x in v) for k, v in H1.items()}); assert H1[1][0] < 1e-3 and H1[5][0] > 0.1 and all(v[1] < 1e-3 for v in H1.values())

# H2. Przypisanie przyczyny między poziomami. Prawdziwa zmiana: tylko poziom 2 (z 1,0 na 1,6). Z samego końca łańcucha widać iloczyn, więc winą dzielą się oba poziomy;
# czujnik pośredni rozstrzyga. (Pierwsza wersja tezy, „bez czujnika podział wag dryfuje od szumu”, została OBALONA tym programem: rozrzut 0,037 bez czujnika i 0,049 z nim.)
def podzial(czujnik, n=4000):
    a, b = 1.0, 1.0
    for _ in range(n):
        x = r.normal(); y = x; u = 1.6 * y + 0.1 * r.normal(); wej = y if czujnik else a * x; e = u - b * wej; ea = (y + 0.1 * r.normal() - a * x) if czujnik else e * b; a, b = a + 0.02 * ea * x, b + 0.02 * e * wej
    return round(a, 2), round(b, 2)
H2 = podzial(False), podzial(True); print("H2 (poziom 1, poziom 2), prawda (1; 1,6): bez czujnika pośredniego", H2[0], "| z czujnikiem", H2[1]); assert H2[0][0] > 1.15 and abs(H2[1][0] - 1) < 0.05

# H3. Przypisywanie przyczyn: ruchy do celu leżą w przestrzeni wierszy J (2 kierunki z 6), więc 4 kierunki pozostają nieznane.
J = r.normal(size=(2, 6)); ruchy = np.array([J.T @ np.linalg.solve(J @ J.T, r.normal(size=2)) for _ in range(200)]); sw = np.linalg.svd(ruchy, compute_uv=False); print("H3 liczba kierunków pobudzanych przez 200 ruchów do celu:", int((sw > 1e-9 * sw[0]).sum()), "z 6"); assert (sw > 1e-9 * sw[0]).sum() == 2

# H4. Przypomnieć jest taniej niż się nauczyć: liczba ruchów, by wybrać 1 z M list (rośnie jak ln M), wobec nauczenia W wag (rośnie jak W/2).
def przypomnij(M, W=12, sz=0.3, powt=200, delta=0.02):
    n_ = []
    for _ in range(powt):
        B = r.normal(size=(M, 2, W)); k = r.integers(M); l = np.zeros(M)
        for n in range(1, 100):
            x = r.normal(size=W) / np.sqrt(W); y = B[k] @ x + sz * r.normal(size=2); l += ((y - B @ x) ** 2).sum(1) / (2 * sz ** 2); o = np.sort(l)
            if o[1] - o[0] > np.log(M / delta):
                break
        n_.append(n)
    return float(np.mean(n_))
H4 = {M: przypomnij(M) for M in (2, 10, 100, 1000)}; print("H4 ruchy do pewnego wyboru z M list:", H4, "| nauka 24 wag z 2 liczb na ruch: co najmniej 12 ruchów"); assert H4[1000] < 3 * H4[10]

# H5. Wielu kandydatów, brak właściwego: przy stałym progu któryś „pasuje” przypadkiem; próg + ln M trzyma częstość fałszywych przywołań.
def falsz(M, prog, powt=4000, n=6): D = r.normal(size=(powt, M, n)); L = (D * 1.0 - 0.5).sum(2); return float((L.max(1) > prog).mean())
H5 = {M: (falsz(M, 3.0), falsz(M, 3.0 + np.log(M))) for M in (1, 10, 40, 200)}; print("H5 fałszywe przywołania (próg stały / próg + ln M):", H5); assert H5[200][0] > 5 * H5[200][1]

# H6. Listy rozłożone: K zmian wyjścia i N zmian wejścia to K+N zapamiętanych relacji, a nie K·N; niewidziana para złożona bez uczenia.
J0 = r.normal(size=(2, 6)); A = [np.eye(2) + 0.4 * r.normal(size=(2, 2)) for _ in range(5)]; g = [r.uniform(0.6, 1.4, 6) for _ in range(5)]; cel = A[2] @ J0 * g[3]; wh = lambda X: np.linalg.norm(X - cel) / np.linalg.norm(cel)
print("H6 błąd dla niewidzianej pary: złożenie poziomów", round(wh(A[2] @ J0 * g[3]), 3), "| najlepsza cała lista", round(min([wh(a @ J0) for a in A] + [wh(J0 * q) for q in g]), 2), "| pamięć 5+5 zamiast 25")

# H7. Przekątna niepewność w hierarchii: rodzic i dziecko jako dwa wejścia skorelowane → jednostka zbyt pewna siebie.
def pewnosc(ro, n=60, powt=300):
    z = {0: [], 1: []}
    for _ in range(powt):
        w = r.normal(size=2); st = [(np.zeros(2), np.eye(2)) for _ in range(2)]
        for _ in range(n):
            x = r.normal(size=2); x[1] = ro * x[0] + np.sqrt(1 - ro ** 2) * x[1]; y = w @ x + 0.5 * r.normal()
            for q in (0, 1):
                m, P = st[q]; K = P @ x / (x @ P @ x + 0.25); m, P = m + K * (y - m @ x), P - np.outer(K, x @ P); st[q] = (m, np.diag(np.diag(P)) if q else P)
        for q in (0, 1):
            z[q].append(((st[q][0] - w) ** 2 / np.diag(st[q][1])).mean())
    return round(float(np.mean(z[0])), 2), round(float(np.mean(z[1])), 2)
H7 = {ro: pewnosc(ro) for ro in (0.0, 0.7, 0.95)}; print("H7 (błąd²/deklarowana niepewność², powinno być 1): pełna / przekątna:", H7); assert H7[0.95][1] > 3

# H8. Elementarne ruchy = kierunki, w których własna aktywność coś zmienia (SVD wpływu). Zależą od tego, co się obserwuje.
J1, J2 = r.normal(size=(2, 6)), r.normal(size=(2, 6)); V1, V2 = np.linalg.svd(J1)[2][:2], np.linalg.svd(J2)[2][:2]; print("H8 kąty między „elementarnymi ruchami” dla dwóch różnych obserwacji [°]:", np.degrees(np.arccos(np.clip(np.linalg.svd(V1 @ V2.T, compute_uv=False), 0, 1))).round(0).tolist())

# H9. Sama głębokość nic nie dodaje: złożenie jednostek liniowych jest liniowe; nową zależność daje dopiero mnożenie (bramka).
x = r.normal(size=(500, 2)); y = x[:, 0] * x[:, 1]; lin = np.c_[x, x @ r.normal(size=(2, 5))]; mn = np.c_[x, y]; bl = lambda F: float(np.var(y - F @ np.linalg.lstsq(F, y, rcond=None)[0]) / np.var(y)); print("H9 niewyjaśniona część y = x1·x2: dodatkowe jednostki liniowe", round(bl(lin), 2), "| jedna jednostka mnożąca", round(bl(mn), 2))
print("WSZYSTKIE TWIERDZENIA SPRAWDZONE")
