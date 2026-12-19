# E28, etap 1: most na SO-101, H0–H3, plan i tanie kontrole przed treningiem E28

19 grudnia 2026, 22:32 (zegar systemowy). Bez treningu uczniów E28.

**Prerejestracja:** [E28_PREREGISTRATION.md](E28_PREREGISTRATION.md).
- Commit `7b7cdf95` o 21:23, przed wynikami na robotach głównych.
- Dopisek 1, commit `7ae9873a` o 21:33, po pilotażach, przed biegami głównymi. Progi bez zmian.

SO-ARM100 i wszystkie pliki E27 pozostały nietknięte.

---

## 1. Most: E27.1 na SO-101 z uprzywilejowanym XYZ

Ten sam, niezmieniony kod E27 (dzieciństwo, egzamin, modele M0–M5). Zmienione tylko ciało, na SO-101 z Menagerie. 12 świeżych robotów (100–111). Liczby z `logs/E28/so101/analiza.json`.

| N = 1000, średnia z 12 robotów [95%] | T0 (jak w nauce) [mm] | T3 (poza zbadanym obszarem) [mm] |
|---|---|---|
| MLP (M1) | 3,0 | 67,3 [62,7; 72,2] |
| łańcuch, kolejność podana (M4) | 2,4 | 3,3 [3,0; 3,6] |
| łańcuch, kolejność szukana (M5) | 2,4 [2,3; 2,5] | **3,5** [3,2; 3,8] |
| prawdziwa kinematyka (B0) | 1,7 | 2,1 |
| *dla porównania E27, SO-ARM100: M5* | *2,7* | *4,9* |

- Kolejność przegubów znaleziona u 12/12 robotów, dokładnie u 11/12 (E27: 12/12 i 10/12).
- **Werdykty:** P1–P8 POTWIERDZONE (te same progi co w E27). **PM1 POTWIERDZONE** (wynik E27.1 przenosi się na SO-101). **PM2 POTWIERDZONE** (M5 T3 3,5 mm ≤ 9,8 mm).
- Na SO-101 wynik jest nawet trochę lepszy niż na SO-ARM100. Prawdopodobnie serwa SO-101 są sztywniejsze i mniej się uginają. Tego nie sprawdzałem.
- Czas: ok. 1 h 4 min przy 3 procesach (21:24–22:28), dłużej niż szacowane 30 min.

---

## 2. H0: niezależna weryfikacja matematyki (commit `95206b40`)

H0 sprawdzał osobny agent, któremu nie podałem mojej tezy. Liczył na robotach 900–911, a nie na danych H1/H2. Plik: [research_notes/neuron/H0_WERYFIKACJA.md](../../research_notes/neuron/H0_WERYFIKACJA.md), liczby w `logs/NEURON/h0/wynik.json`.

**Poprawne:**
- kinematyka jest dokładnie wieloliniowa w (1, cos, sin) każdego przegubu (resztka 3·10⁻¹² mm);
- wzory na mieszane drugie pochodne są dobre (błąd ≤ 10⁻⁷);
- reguła par na prawdziwej kinematyce daje dobrą kolejność u 12/12 robotów i w 1200/1200 losowych pozach;
- znaki kanałów się znoszą;
- wzór na szum fazy zgadza się z symulacją.

**Błędy i kontrprzykłady:**
1. **Skala kanału.** Niezmienniczość obejmuje kolejność, znak i przesunięcie, ale **nie skalę** kanału. Skala 1,1 daje resztkę 44 mm, a stopnie 550 mm. Dotyczy to E28: interfejs ucznia podaje kąty znormalizowane, nie radiany.
2. **„Wyższy rząd dla podziałów niezgodnych z łańcuchem”** jest fałszywe, gdy po jednej stronie jest jeden przegub.
3. **Liczby uwarunkowania.** Pudełko ma ±0,79–1,33 rad, a nie ±0,5 rad. Wniosek był trafny przypadkiem.
4. **Generator z samego nachylenia** nie wyznacza osi. Model „generator + wykładnik” to dokładnie łańcuch M4/M5 z E27.
5. **Neuronowa wersja reguły kolejności** („kto zmienia mój generator, jest przede mną”) jest błędna, bo Hᵢⱼ = Hⱼᵢ. Kierunek daje dopiero porównanie wektorów 3D.
6. **Wielomian 2. stopnia** w H2 jest na tym pudełku obciążony. H0 przewidział, że H2 odpadnie przez estymator, a nie przez regułę.
7. **H3:** serwo samo opóźnia fazę o 0,09–0,12 s, więc trzeba mierzyć różnicę względem stanu przed zmianą. Opóźnienie 0,4 s zawija fazę od 1,3 Hz.
8. **H4:** dla błędu 3D rozkład to χ²₃/3, nie wykładniczy. CUSUM bez dryfu daje fałszywe alarmy w 20–100% przypadków, zależnie od horyzontu.

---

## 3. H1, H2, H3: główne roboty E27 (SO-ARM100, 0–11) i replikacja na SO-101 (100–111)

Mediany z 12 robotów, N = 1000. Liczby z `logs/NEURON/analiza_h_e27.json` i `analiza_h_so101.json`.

| | E27 (SO-ARM100) | SO-101 |
|---|---|---|
| S, baza sinusoidalna (729 cech), T0 / T3 [mm] | 3,0 / **35,6** | 2,9 / **30,2** |
| M5, łańcuch, T0 / T3 [mm] | 2,7 / **4,8** | 2,4 / **3,6** |
| M1, MLP, T0 / T3 [mm] | 3,1 / 70,9 | 3,0 / 67,4 |
| **H1** (S T3 > 2 × M5 T3) | **POTWIERDZONE** | **POTWIERDZONE** |
| H1b (S T0 ≤ 1,5 × M5 T0) | POTWIERDZONE | POTWIERDZONE |
| **H2** (kolejność z wielomianu 2. stopnia: ≥ 10/12 przy N = 300 i ≥ 11/12 przy N = 1000) | 7/12 i 3/12 → **ODRZUCONE** | 4/12 i 4/12 → **ODRZUCONE** |
| H2b (kanał chwytaka uznany za niewpływający, próg 1%) | 2/12 → ODRZUCONE | 1/12 → ODRZUCONE |
| H2c (łańcuch z kolejnością z H2 ≈ M5) | +43,9 mm [28,6; 57,7] → ODRZUCONE | +35,7 mm → ODRZUCONE |
| *wielomian 3. stopnia (opisowo, bez werdyktu)* | *12/12 i 12/12* | *12/12 i 12/12* |
| *łańcuch z kolejnością z wielomianu 3. stopnia − M5, T3 (opisowo)* | *+0,32 mm [−0,18; 1,13]; 21 s wobec 475 s* | *−0,15 mm [−0,44; 0,00]; 17 s wobec 251 s* |
| **H3a** (wzmocnienie, błąd < 5%) | 12/12, błąd średnio 2,2% → **POTWIERDZONE** | 12/12, 0,4% → **POTWIERDZONE** |
| **H3b** (opóźnienie z jednej częstotliwości) | 0/12 → **ODRZUCONE** (zgodnie z moim przewidywaniem: zawijanie fazy na 1,3 i 1,7 Hz) | 0/12 → ODRZUCONE |
| **H3b′** (dwie częstotliwości na kanał) | 12/12 → **POTWIERDZONE** | 12/12 → **POTWIERDZONE** |
| H3c (fałszywe alarmy przy braku zmiany ≤ 1/12) | 1/12 → POTWIERDZONE | **4/12 → ODRZUCONE** |
| H3d (masa +0,3 kg wykryta ≥ 8/12) | 12/12 → POTWIERDZONE | 3/12 → ODRZUCONE |

**Uwagi:**
- **H2.** W błędnych kolejnościach zamieniona jest zawsze para „bark ↔ łokieć”, a nie nadgarstek, jak przewidywała iteracja 1. Wynik z wielomianem 3. stopnia był w prerejestracji tylko wariantem opisowym. Werdyktu nie zmieniam. Żeby uznać tę wersję reguły, trzeba ją zarejestrować i sprawdzić na nowych robotach.
- **H3c na SO-101: mój błąd metody.** Wariancję szumu szacuję z 20 próbek na kanał, a próg liczę tak, jakby była znana. Właściwy rozkład to F, a nie Gamma. Dla F(10, 40) kwantyl 0,99 to ok. 14,0, nie 11,6. Wynik jest ODRZUCONE i tak zostaje.
- **H3d.** Masę widać na miękkich serwach SO-ARM100, a na sztywnych SO-101 prawie nie.

---

## 4. Odpowiedź na pytanie: czy neuron fazowy wnosi nową własność?

**Jako reprezentacja: nie.**
- H0 pokazuje matematycznie, że jednostka fazowa to obrót 2×2 sterowany poleceniem z liniowym odczytem. Sieć takich jednostek daje dokładnie wielomiany trygonometryczne, czyli tę samą klasę co model S.
- H1 pokazuje liczbowo, że ta klasa ekstrapoluje źle: 30–36 mm na T3, czyli 7–8 razy gorzej niż łańcuch. Jest za to dwa razy lepsza niż MLP.
- Dobrą ekstrapolację daje struktura łańcucha (iloczyn obrotów 3D), którą E27 miało już w M4/M5. Skalarna faza tej struktury nie wyraża.

**Jako algorytm: możliwe, że tak, ale niepotwierdzone.**
- Reguła kolejności z mieszanych drugich pochodnych z wielomianem 3. stopnia dała 12/12 robotów na obu platformach. M5 osiąga 10/12 i 11/12.
- Działa też 14–22 razy szybciej niż przegląd 120 permutacji w M5, przy tym samym błędzie.
- To jednak wynik opisowy: wersja zarejestrowana (2. stopień) przegrała. Nowa własność, jeśli jest, to tańsze odkrywanie budowy ciała, a nie nowy typ neuronu.

**Identyfikacja napędu drganiem (H3)** działa dla wzmocnienia i (z dwiema częstotliwościami) dla opóźnienia. To klasyczna identyfikacja częstotliwościowa, bez nowości.

---

## 5. E28: plan i tanie kontrole przed treningiem

### 5.1 Co już sprawdzone

| Kontrola | Wynik | Wniosek |
|---|---|---|
| egzamin E28-B: zakotwiczenie piksela w punkcie ciała i rzut z powrotem | 0 px błędu | matematyka egzaminu się zgadza |
| E28-B: punkty śledzone własnym przepływem ucznia przez ruch 0,6 s (klatki co 1/30 s), robot 198, 480×640 | mediana 0,65 px, 90. percentyl 5,3 px przy przesunięciach do 43 px; 91% punktów widocznych po ruchu | uczeń może sam śledzić punkty ciała z dokładnością kilku pikseli |
| przepływ od razu start → koniec | 90. percentyl 35 px | trzeba śledzić klatka po klatce |
| E28-A (H6), robot 198, pierwsze ustawienie | nie działa: kamera ucina ramię, ramię zajmuje 3,9 tys. px, odbicie ramienia w lustrze niewidoczne, DIS rozmywa ruch (IoU z ramieniem 0,18), σ prawie wszędzie ≤ 0 | trzeba zmienić ustawienie (dopisek 1, pkt 5) i ponowić pilotaż |
| E28-A: błąd miary R² dla łat płaskich | dawał R² = 1 przy pomieszanych komendach; poprawione, kontrola pomieszana daje teraz 0 | |
| nowe ustawienie kamery (dalej i z boku) | widać całe ramię, jego cień i odbicie w lustrze | kandydat do E28 |

**Interfejs ucznia:** 8 testów wycieku przechodzi także po dodaniu lustra, klocka trzymanego, wiatraczka, losowej kamery i narzędzi egzaminu (eksperymentator ma je na osobnym łączu).

### 5.2 Plan dalej (w tej kolejności)

1. **E28-A, ponowny pilotaż** na 198–199 z ustawieniem z dopisku 1: kamera z boku, 480×640, DIS bez wygładzania, większe ruchy. Jeśli się uda, bieg główny na 200–211, oba warianty wiatraczka. Cienie zostają.
2. **E28-B, kod uczniów W1 (MLP na torach z własnego przepływu) i W5 (łańcuch + kamera otworkowa).** Uwaga z H0: interfejs podaje kąty znormalizowane, więc W5 musi uczyć się skali każdego kanału. Model S z H1 nie zadziała tu bez tego.
3. **Nowa, zarejestrowana próba reguły kolejności z wielomianem 3. stopnia** na świeżych robotach, z S0 i potem z torów obrazu (E5 w prerejestracji).
4. Poprawienie progu H3c (rozkład F) jako nowej hipotezy, bez zmiany werdyktu.

### 5.3 Koszty (po pilotażach)

| Część | Obliczenia | Praca |
|---|---|---|
| most | zrobione: 1 h 4 min | |
| H0–H3 | zrobione: ok. 10 min | |
| E28-A | ok. 70 s na robota przy 240×320; przy 480×640 ok. 3–4 min, czyli 12 robotów × 2 warianty ≈ 1,5 h przy 1 procesie, 20–30 min przy 4 | ponowny pilotaż: ok. 30 min |
| E28-B | dzieciństwo 1000 ruchów × 18 klatek ≈ 5 min renderowania na robota; dopasowanie W5 szacuję na 10–30 min na robota → 2–6 h | kod W1/W5: kilka godzin |
| razem do końca E28 | ok. 3–7 h | 0 USD, Mac |

---

## 6. Błędy w tym etapie

- **Kod H2:** pierwsza wersja liczyła trafienie surowiej niż tekst prerejestracji. Poprawione do tekstu przed biegiem głównym (dopisek 1).
- **H3:** pierwsze szacowanie szumu z 5 próbek dało fałszywy alarm na robocie pilotażowym. Poprawione przed biegiem, ale próg nadal ignoruje niepewność oszacowania (H3c ODRZUCONE na SO-101).
- **E28-A:** miara R² dla łat bez zmienności i złe ustawienie kamery, oba złapane w pilotażu.
- **Most:** szacowałem 30 min, wyszło 64 min.
- **Ostrzeżenie MuJoCo** o ograniczonej dokładności głębi (`ARB_clip_control`). Egzamin E28-B liczy punkty z bufora głębi. Zgodność śledzenia (mediana 0,65 px) pośrednio potwierdza, że wystarcza, ale nie sprawdzałem tego wprost.
