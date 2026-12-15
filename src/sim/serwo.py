"""Odczyt obciążenia serw STS3215 (SO-101) z momentów symulatora: co naprawdę widać w rejestrze Present_Load (E18-0). Tylko symulacja.

Rejestr 60 (Present_Load): wypełnienie PWM w krokach 0,1% ze znakiem kierunku, nie moment ani prąd. Wypełnienie zależy od momentu silnika (R/kt) i prędkości (kt·ω),
a moment silnika od tarcia przekładni, które dodaje się przy ruchu „pod górę”, a odejmuje przy cofaniu. Tarcie podstawowe jest już w modelu ramienia (frictionloss 0,1 N·m;
zidentyfikowane dla STS3215 7,4 V: 0,053 N·m), tu dochodzi część zależna od obciążenia.
Źródła: github.com/Rhoban/bam, params/feetech_sts3215_7_4V/m6.json (kt, R, tarcie); github.com/UD-Y/servosense (zasilanie ok. 5 V, szum ±1 krok — założenie tamtego modelu);
arxiv.org/abs/2607.11734 (odczyt całego ramienia ok. 63 Hz); github.com/0xshinobii/so101-rt-control (prawdziwe ramię: masa 90–180 g z rozrzutem 8–15 g między próbami).
NIE SPRAWDZONE na naszym ramieniu. Uproszczenia: moment bierze się ze sztywniejszego regulatora symulatora (kp 50 N·m/rad), bez luzu, temperatury i spadków napięcia w czasie ruchu."""
import dataclasses

import numpy as np

MOMENT, PREDKOSC = slice(7, 12), slice(12, 17)  # kolumny zapisu z src/sim/dzwiek.py


@dataclasses.dataclass
class Serwo:
    kt: float = 1.2753  # N·m/A
    R: float = 2.7534  # Ω
    U: float = 5.0  # V
    tarcie_silnika: float = 0.0449  # ułamek momentu silnika
    tarcie_zewn: float = 0.2436  # ułamek momentu zewnętrznego
    stribeck: float = 0.1423  # dodatek przy małej prędkości
    predkosc_stribecka: float = 0.371  # rad/s
    wykladnik_stribecka: float = 9.93
    przejscie: float = 0.01  # rad; droga, na której tarcie zmienia znak po zmianie kierunku (założenie, model Dahla)
    rozrzut: float = 0.02  # N·m; stały błąd każdego stawu w jednym pchnięciu. Z pomiaru: 8–15 g na ok. 0,2 m to 0,015–0,03 N·m
    szum: float = 1.0  # kroki rejestru, każdy odczyt
    wzmocnienie: float = 1.0  # inny egzemplarz, napięcie
    mnoznik_tarcia: float = 1.0
    hz: float = 60.0


def odczyt(zapis, dt, rng, s=Serwo()):
    """[krok, 17] → (odczyty rejestru [próbka, 5] w krokach 0,1%, odstęp próbek)."""
    M, w = zapis[:, MOMENT], zapis[:, PREDKOSC]
    kier, k = np.zeros_like(M), np.zeros(5)
    for i, v in enumerate(w * dt / s.przejscie):  # kierunek tarcia z pamięcią
        k = np.clip(k + v * (1 - k * np.sign(v)), -1, 1)
        kier[i] = k
    tar = s.mnoznik_tarcia * (s.tarcie_silnika + s.tarcie_zewn + s.stribeck * np.exp(-(np.abs(w) / s.predkosc_stribecka) ** s.wykladnik_stribecka))
    ms = M + kier * tar * np.abs(M) + s.rozrzut * rng.standard_normal(5)
    pwm = 1000 * s.wzmocnienie * (s.R / s.kt * ms + s.kt * w) / s.U
    i = np.arange(0, len(M), 1 / (s.hz * dt)).astype(int)
    return np.clip(np.round(pwm[i] + s.szum * rng.standard_normal((len(i), 5))), -1000, 1000), 1 / s.hz
