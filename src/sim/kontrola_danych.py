"""Automatyczna kontrola fizycznej poprawności przejść pchania (po błędzie zjazdów klocka z E15–E17, findings 1zz-o i 1zz-p).
Wejście: cechy X [n, 8] (E9.cechy) i skutki Y [n, 3] w metrach i radianach. Wyjście: lista naruszeń; pusta = dane przechodzą.
Użycie w kodzie zbierania: `wymagaj(X, Y, "nazwa")` przed nauką. Przegląd zapisanych danych: scripts/audyt_danych.py."""
import numpy as np

STOL_PRZEKATNA = 0.264  # m, przekątna dozwolonego obszaru stołu (0,24 × 0,11)
ZAPAS = 0.06  # m ponad zadaną długość pchnięcia; w poprawnych światach E9–E17-4 (0–14°, bez łaty) największe przesunięcie 0,11 m przy d ≤ 0,09
D_JEDN = 0.09  # skala długości pchnięcia w cechach E9 (kolumna 7)


def sprawdz(X, Y, maks_udzial_dlugich=0.005):
    X, Y, zle = np.asarray(X, float), np.asarray(Y, float), []
    if len(X) == 0:
        return ["brak danych"]
    if not (np.isfinite(X).all() and np.isfinite(Y).all()):
        return ["wartości nieskończone albo NaN"]
    r, d = np.hypot(Y[:, 0], Y[:, 1]), X[:, 7] * D_JEDN
    if r.max() > STOL_PRZEKATNA:
        zle.append(f"przesunięcie {r.max():.2f} m większe niż przekątna stołu ({(r > STOL_PRZEKATNA).sum()} z {len(r)} przejść): klocek zjechał albo spadł")
    dl = (r > d + ZAPAS).mean()
    if dl > maks_udzial_dlugich:
        zle.append(f"{100 * dl:.1f}% przejść dłuższych niż pchnięcie + {1e3 * ZAPAS:.0f} mm: klocek porusza się sam")
    if np.abs(Y[:, 2]).max() > np.pi + 1e-6:
        zle.append("obrót ponad 180°: zła różnica kątów")
    kw = ((Y / np.array([0.05, 0.02, 0.3])) ** 2).sum(1)  # w jednostkach uczenia; pół obrotu daje 110
    if kw.max() > 500:
        zle.append(f"{(kw > 500).sum()} wartości odstających (kwadrat błędu do {kw.max():.0f}): pojedyncze przykłady będą sterować nauką")
    if len(np.unique(Y.round(9), axis=0)) < 0.9 * len(Y):
        zle.append("ponad 10% powtórzonych skutków: zablokowany świat albo powielone dane")
    if (np.abs(np.hypot(X[:, 2], X[:, 3]) - 1) > 1e-6).any():
        zle.append("kierunek pchnięcia nie jest wektorem jednostkowym: zły układ cech")
    return zle


def wymagaj(X, Y, nazwa="dane"):
    zle = sprawdz(X, Y)
    if zle:
        raise ValueError(f"{nazwa}: dane niefizyczne — " + "; ".join(zle))
