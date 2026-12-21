# E28: prerejestracja (most E27.1 → SO-101, H1–H3, E28 z obrazem RGB, H6)

Zapisane 19 grudnia 2026 przed jakimkolwiek wynikiem na robotach głównych. Polecenie użytkownika z 19.12: SO-101 platformą docelową, SO-ARM100 i E27 bez zmian jako odniesienie. Kolejność prac:
1. most E27.1 na SO-101;
2. H0 (niezależna weryfikacja matematyki iteracji 1, commit `95206b40`);
3. H1, H2, H3;
4. E28 z obrazem i H6.

**Co już widziałem przed zapisem:**
- pilotaż techniczny E28 (`E28_INTEGRACJA.md`): sześć testów obrazu na robocie 0, bez ucznia;
- przeniesione ciało SO-101 na robocie 0: B0 1,9 mm, odmowy 155 z 500 losowych poleceń (E27: 152 z 500);
- egzamin robota pilotażowego 99.

Pilotaże tanich kontroli idą **po** tym zapisie i tylko na robotach pilotażowych: 99 dla mostu i H1–H3, 198–199 dla E28. Robotów głównych (100–111, 200–211) i robotów E27 0–11 dla H1–H3 nie dotykam przed commitem tego pliku. Zmiany po pilotażu dopiszę z datą jako dopisek, zanim ruszy bieg główny danej części. Progów nie zmieniam.

Wspólne zasady:
- 12 robotów na część;
- pary po robocie, mediany i średnie z przedziałami 95% bootstrap po robotach;
- werdykty POTWIERDZONE / ODRZUCONE / NIEROZSTRZYGNIĘTE (stan pośredni = NIEROZSTRZYGNIĘTE);
- tylko symulacja, Mac, 0 USD, ≤ 5 procesów.

---

## Część M: most E27.1 → SO-101 z uprzywilejowanym XYZ (S0)

**Ciało:** `experiments/E28/so101/cialo.py` to `experiments/E27/cialo.py` przeniesione 1:1 na SO-101 (Menagerie `robotstudio_so101`, samo ramię, kolizje wyłączone jak w E27). Zmienione tylko:
- plik modelu;
- nazwy członów (`lower_arm`, `wrist`, `gripper`);
- punkt czubka: miejsce `gripperframe`, czyli punkt chwytu między szczękami, a nie czubek szczęki stałej jak w E27;
- krok fizyki 0,005 s z modelu.

Napędy są takie, jak w modelu SO-101 (kp 998, przeregulowanie 18–30%), bez dopasowania do SO-ARM100.

**Kod:** dzieciństwo, egzamin T0–T6 i modele M0–M5 to **ten sam, niezmieniony kod E27** (`egzamin.py`, `modele.py`, `e27_1.py`). Uruchamia go `so101/e27_1_so101.py` z wynikami w `logs/E28/so101/`.

**Roboty:** 100–111 (świeże), pilotaż 99. N = 100, 300, 1000, 3000; M4 i M5 tylko przy N = 100 i 1000, jak w E27.

**Kryteria:** P1–P8 z `experiments/E27/E27_PREREGISTRATION.md`, przepisane bez zmian, z tymi samymi progami. Dodatkowe kryterium przeniesienia:

| Nr | Teza | POTWIERDZONE | ODRZUCONE |
|---|---|---|---|
| PM1 | wynik E27.1 przenosi się na SO-101 | P2, P3, P4, P5 POTWIERDZONE na SO-101 | któreś z P3, P4, P5 ODRZUCONE |
| PM2 | błąd struktury podobny jak na SO-ARM100 | M5 T3 (średnia z 12) ≤ 2 × 4,9 mm | > 3 × 4,9 mm |

**Przewidywania:** PM1 0,75; PM2 0,7.

Ryzyko: przeregulowanie serw SO-101 przy odczycie po 0,6 s jest już wygaszone (czas do 90% wynosi 100 ms), więc nie powinno szkodzić.

---

## Część H: H1, H2, H3 (z iteracji 1 badań nad neuronem)

Główne roboty: **E27 0–11 (SO-ARM100)**, na tych samych, zamrożonych egzaminach. Dzieciństwo odtwarzam deterministycznie z `egzamin.dziecinstwo(Cialo(s), N, s)`, czyli dokładnie te dane, na których uczyły się M1 i M5. Porównanie z liczbami M1, M4 i M5 z `logs/E27/e27_1/`.

**Replikacja:** SO-101, roboty 100–111, po moście (porównanie z M5 z mostu).

**Pilotaż:** SO-101, robot 99.

### Pytanie centralne użytkownika: czy neuron fazowy wnosi nową własność, czy jest równoważny klasycznej reprezentacji sinusoidalnej?

Rozkładam je na trzy porównania:

| Model | Co to jest | Rola |
|---|---|---|
| **S** (klasyczna baza sinusoidalna) | regresja grzbietowa z cech ⊗ⱼ (1, cos eⱼ, sin eⱼ) po 6 kanałach enkoderów (729 cech), λ z 5-krotnej walidacji krzyżowej tylko na dzieciństwie | „reprezentacja sinusoidalna bez więzów grupy” |
| **M5** (E27) | łańcuch obrotowy (iloczyn wykładników, czyli grupa), kolejność szukana przeglądem 120 permutacji | istniejący model grupowy |
| **G** (fazowy z regułą H2) | ten sam łańcuch co M5 (`modele.M4` z podaną kolejnością), ale kolejność z reguły nawiasu Liego (H2), bez przeglądu permutacji | to, co JFP dodaje do M5 |

- Jeśli S ekstrapoluje tak dobrze jak M5, to więzy grupy (generatory) nie są potrzebne, a neuron fazowy jest tylko bazą sinusoidalną.
- Jeśli S ekstrapoluje źle, a G dorównuje M5, to nowa własność jest obliczeniowa (kolejność bez przeszukiwania), a nie reprezentacyjna, bo reprezentacja = M5.
- Jeśli G jest gorszy od M5, to JFP nie wnosi nic ponad M5.

### H1: dokładna baza bez więzów grupy źle ekstrapoluje

Model S, N = 1000, 12 robotów E27.

| | POTWIERDZONE | ODRZUCONE |
|---|---|---|
| H1 (główne) | S T3 (mediana błędów 12 robotów, ze średnich po przypadkach) > 2 × M5 T3 | S T3 ≤ 2 × M5 T3 |
| H1b (pomocnicze) | S T0 ≤ 1,5 × M5 T0 | S T0 > 2 × M5 T0 |

**Kontrole:**
- (a) pomieszane pary enkoder–czubek: T0 rzędu rozrzutu danych (> 50 mm);
- (b) S2: baza z cos 2u i sin 2u (5⁶ = 15 625 cech; przy N = 1000 tylko jako ciekawostka, z λ z walidacji krzyżowej): T0 nie lepsze o > 10% od S.

**Przewidywania:** autor iteracji 1 daje 65% na H1. Moje: 70%.

### H2: kolejność przegubów z nawiasu Liego

Postępowanie:
1. Dopasowuję do pierwszych N interakcji dzieciństwa (enkodery → czubek) wielomian 2. stopnia w 6 kanałach (28 wyrazów na współrzędną), najmniejsze kwadraty, wokół średniej enkoderów.
2. Z wielomianu: Jᵢ (pierwsze pochodne), Hᵢⱼ (drugie).
3. Kanał niewpływający, gdy |Jᵢ| < 1% średniej |J|. Idzie na koniec.
4. Dla pozostałych: ωᵢ = (Jᵢ × Hᵢᵢ)/|Jᵢ|².
5. Dla każdej pary: i przed j, gdy |Hᵢⱼ − ωᵢ×Jⱼ| < |Hᵢⱼ − ωⱼ×Jᵢ|.
6. Kolejność: sortowanie po liczbie wygranych pojedynków (remisy i cykle rozstrzyga suma marginesów).

Trafienie = dokładna kolejność 5 kanałów ruszających czubek.

| | POTWIERDZONE | ODRZUCONE |
|---|---|---|
| H2 | ≥ 10/12 przy N = 300 **i** ≥ 11/12 przy N = 1000 | ≤ 8/12 przy N = 1000 |
| H2b | kanał chwytaka rozpoznany jako niewpływający u ≥ 11/12 | ≤ 9/12 |
| H2c (G wobec M5) | G T3 − M5 T3 (sparowane, N = 1000): przedział w [−1; +1] mm **i** czas G ≤ 1/5 czasu M5 | przedział całkiem > +1 mm |

**Kontrola:** pomieszane pary dają dokładną kolejność u ≤ 1/12.

**Wariant wrażliwości (bez werdyktu):** wielomian 3. stopnia.

**Przewidywania:** autor 55%. Moje: 45%. Drugie pochodne z pudełka ±0,5 (to ok. ±0,8 rad na stawach) przy wielomianie 2. stopnia będą obciążone wyrazami 3. rzędu.

### H3: drganie i demodulacja identyfikują wzmocnienie i opóźnienie

**Środowisko:**
- `experiments/NEURON/h3.py` na ciałach `Cialo(s)` z E27 (SO-ARM100, 0–11) i potem SO-101 (100–111);
- uczeń czyta enkodery co 0,02 s (50 Hz). Przy tym samym szumie 0,003 rad to wymaganie jest nowe w stosunku do E27, które czytało raz po 0,6 s;
- zmiany jak w E27.2: wzmocnienie 0,8 na kanale łokcia, opóźnienie 0,4 s wszystkich poleceń, masa +0,3 kg na chwytaku. Kontrola: brak zmiany.

**Protokół (z iteracji 1):**
- 5 losowych póz w pudełku;
- w każdej 20 s drgania o amplitudzie 0,02 rad (w jednostkach kąta stawu, tj. polecenia przeliczonego przez ciało);
- częstotliwości 0,5; 0,7; 1,1; 1,3; 1,7 Hz na 5 kanałach ramienia (losowo przypisane), chwytak bez drgania;
- demodulacja odczytu każdego kanału jego częstotliwością: H = średnia(e·e^{−iωt}) / (ε/2);
- zmiana: ΔH względem pomiaru przed zmianą, w tych samych pozach;
- wzmocnienie: |H_po| / |H_przed|;
- opóźnienie: −(arg H_po − arg H_przed)/ω.

| | POTWIERDZONE | ODRZUCONE |
|---|---|---|
| H3a wzmocnienie | błąd względny wzmocnienia kanału łokcia < 5% u ≥ 11/12 | poza granicą u > 2 robotów |
| H3b opóźnienie | błąd opóźnienia < 0,05 s na **każdym** z 5 kanałów u ≥ 11/12 | poza granicą u > 2 robotów |
| H3c fałszywe alarmy | brak zmiany: test |ΔH|²/σ̂² z progiem dla p = 0,01 na kanał, alarm u ≤ 1/12 | ≥ 3/12 |
| H3d masa | wykryta u ≥ 8/12 | ≤ 4/12 |

**Moje przewidywanie przed pomiarem:** H3b w tej postaci będzie **ODRZUCONE**. Opóźnienie 0,4 s przy jednej częstotliwości na kanał daje przesunięcie fazy 2π·f·0,4. Dla f ≥ 1,25 Hz (kanały 1,3 i 1,7 Hz) przekracza ono π i zawija się, więc opóźnienie z fazy jest wtedy niejednoznaczne. To kontrprzykład do protokołu, nie do zasady.

**Wariant H3b′** (zapisany teraz, oceniany osobno): każdy kanał drga dwiema częstotliwościami, f i f + 0,1 Hz (zbiór bez wspólnych harmonicznych). Opóźnienie liczone z różnicy faz (Δφ/Δω), jednoznaczne do 5 s. Te same progi co H3b.

**Przewidywania:** H3a 0,85; H3b 0,1; H3b′ 0,7; H3c 0,7; H3d 0,3. Przy sztywnych serwach zmiana masy prawie nie rusza odpowiedzi poniżej 2 Hz.

---

## Część E: E28, odkrywanie ciała z obrazu RGB

**Wejście ucznia (główny E28):** tylko interfejs `src/sim/so101_zmysly.py`, czyli:
- RGB z kamery `front` 240×320;
- enkodery z szumem i przesunięciem;
- własne komendy;
- czas.

Kamera każdego robota ma nieznane uczniowi położenie (±3 cm) i orientację (±4°) (`scena["kamera_los"]=0.03, ["kamera_kat"]=4`).

**Bez** XYZ, masek, geometrii, kalibracji kamery. **Cienie włączone w egzaminie głównym.**

**Roboty:** 200–211 (świeże), pilotaż 198–199. Kolejność i znaki kanałów losowe dla każdego robota (interfejs).

### E28-A: kontrolowalność i przynależność (H6), osobno

**Świat:** scena SO-101 z czterema przeszkadzajkami jednocześnie:
- **cień** (lampa z cieniem, zawsze);
- **odbicie** (pionowe lustro z boku stołu);
- **przedmiot trzymany** (klocek sztywno w chwytaku);
- **element synchroniczny**: wiatraczek na stole, obracany o 1,5 × kąt łokcia. Wariant A1: według **komendy**. Wariant A2: według **stanu** (prawdziwego kąta).

Do tego czerwony klocek krążący niezależnie (kontrola) i co 50 ruchów zmiana kierunku lampy (zdarzenie świata).

**Dzieciństwo:** 400 małych ruchów, każdy zmienia 1–2 kanały o ±0,03 (ok. 2–5° na stawie). Uczeń zapisuje trzy klatki:
- przed ruchem;
- po jednym okresie 1/30 s (stan przejściowy, gdy serwo nie dogoniło komendy);
- po 0,5 s.

**Statystyki ucznia** (tylko z jego wejścia), na siatce łat 8×8 px:
- **κ_faza** (z iteracji 1): zmiana fazy zespolonych filtrów Gabora (3 skale, 4 orientacje), regresja Δφ ≈ Σ gⱼ Δaⱼ, κ = R².
- **κ_przepływ** (klasyczny odpowiednik): przepływ optyczny DIS w łacie, regresja na Δa, R².
- **σ (stan zamiast komendy):** różnica R² regresji ruchu łaty w klatce przejściowej na zmianę enkoderów i na zmianę komendy.
- **κ_świat:** zmiana łaty przy zdarzeniach świata bez ruchu własnego (zmiana lampy).

**Mapy ucznia:**
- **K (kontrolowalność)** = łaty z κ_faza powyżej progu Otsu;
- **B (przynależność)** = K ∧ σ > 0 ∧ κ_świat poniżej progu Otsu.

**Ocena (tylko eksperymentator):**
- maski z segmentacji MuJoCo: ramię bez klocka, klocek, wiatraczek, lustro;
- cień = piksele zmienione między renderem z cieniami i bez;
- odbicie ramienia = piksele lustra zmieniające się przy ruchu ramienia, gdy klocek i lampa stoją.

| Nr | Teza | POTWIERDZONE | ODRZUCONE |
|---|---|---|---|
| H6a (iteracja 1) | K pokrywa ramię | IoU(K, ramię) ≥ 0,7 (mediana z 12) | < 0,5 |
| H6a-k1 | kontrola: pomieszane Δa | IoU ≤ 0,2 | > 0,35 |
| H6a-k2 | kontrola: niezależny klocek | ≥ 90% jego pikseli poza K | < 75% |
| H6b (iteracja 1, przewidywanie) | cień zaliczony do „ja” w sensie K | ≥ 50% pikseli cienia w K | < 20% |
| H6c (moje) | przynależność oddziela cień | ≤ 20% cienia w B **i** IoU(B, ramię) ≥ 0,6 | > 50% cienia w B albo IoU < 0,4 |
| H6d (moje) | przynależność oddziela element sterowany komendą (A1) | ≤ 20% wiatraczka w B (przy ≥ 50% w K) | > 50% w B |
| H6e (moje, przewidywanie porażki) | element sterowany stanem (A2) | — | — |
| H6f (moje, przewidywanie porażki) | odbicie | — | — |
| H6g | klocek trzymany | — | — |

H6e, H6f i H6g są opisowe, bez werdyktu:
- **H6e:** przewiduję > 50% wiatraczka w B. Tych sygnałów nie da się odróżnić od ciała.
- **H6f:** przewiduję > 50% odbicia w B. Odbicie jest sterowalne, idzie za stanem i nie zależy od lampy. Do odróżnienia trzeba spójności z jednym łańcuchem (E28-B).
- **H6g:** przewiduję, że klocek jest w B, tak jak narzędzie wcielone w schemat ciała.

**Porównanie faza / przepływ:** to samo dla κ_przepływ. Jeśli IoU dla przepływu jest ≥ IoU dla fazy − 0,05, faza nie daje tu nic ponad klasyczny przepływ.

**Przewidywania:** H6a 0,4 (cień i odbicie zaniżają IoU); H6b 0,75; H6c 0,5; H6d 0,6.

### E28-B: kolejność przegubów i przewidywanie ruchu z obrazu (właściwy E28)

**Świat:** scena SO-101 z cieniami, bez lustra, wiatraczka i klocka trzymanego. Klocki na stole stoją.

**Dzieciństwo:** N = 300 i 1000 interakcji. Polecenia jak w E27, z pudełka ±0,5 (1–2 kanały), odczyt po 0,6 s. Dodatkowo klatki pośrednie co 1/30 s, potrzebne do śledzenia punktów.

**Egzamin (zamrożony przed nauką, osobna kopia świata), „przewidź, gdzie będzie ten punkt”:**
- przypadek: stan startowy (obraz I₀, enkodery e₀), piksel zapytania u₀ na ramieniu (losowany z maski ramienia, tylko po stronie oceniającego), enkodery po ruchu e₁;
- uczeń zwraca û₁;
- prawda: rzut po ruchu tego samego punktu powierzchni ciała (punkt 3D z głębi i segmentacji przy u₀, przypięty do swojego członu);
- przypadki z punktem zasłoniętym po ruchu odrzucone (test głębi);
- zestawy T0–T3 jak w E27 (te same reguły poleceń), po 300 przypadków, 3 punkty zapytania na stan.

Uczniowie:

| Uczeń | Co dostał od człowieka |
|---|---|
| W0 | nic: û₁ = u₀ (punkt się nie rusza) |
| W1 | MLP (zespół 5): (u₀, e₀, e₁) → Δu; cele z **własnego** przepływu optycznego ucznia (DIS) między klatkami dzieciństwa |
| W5 | klasa „łańcuch przegubów obrotowych + kamera otworkowa o nieznanych parametrach”; kolejność szukana jak w M5; punkty śledzone przez ucznia jego przepływem; każdy punkt przypisany do członu przez dopasowanie |
| W5-H2 | W5 z kolejnością z reguły H2 zastosowanej do torów punktów obrazu (zamiast czubka) |

| Nr | Teza | POTWIERDZONE | ODRZUCONE |
|---|---|---|---|
| E1 | struktura z obrazu ekstrapoluje | W5 T3 < W1 T3 (sparowane, przedział < 0), N = 1000 | przedział > 0 |
| E2 | kolejność z obrazu | W5 dokładna kolejność ≥ 9/12 | ≤ 6/12 |
| E3 | wynik E27.1 przeżywa zejście na obraz | W5 T3 ≤ 3 × W5 T0 | W5 T3 > 6 × W5 T0 |
| E4 | MLP z obrazu nie ekstrapoluje | W1 T3 > 3 × W1 T0 | W1 T3 < 1,5 × W1 T0 |
| E5 (H2 z obrazu) | reguła H2 na torach obrazu | W5-H2 dokładna kolejność ≥ 9/12 | ≤ 6/12 |

Jednostka błędu: piksele.

**Wskaźnik pomocniczy (bez werdyktu):** błąd w mm przez uprzywilejowany rzut wsteczny na głębokość punktu.

**Przewidywania:** E1 0,6; E2 0,4; E3 0,4; E4 0,8; E5 0,3.

**Do ustalenia po pilotażu na 198–199** (dopisek przed biegiem głównym, bez zmiany progów):
- rozmiar sieci W1;
- liczba śledzonych punktów i reguła ich wyboru w W5;
- liczba startów dopasowania W5.

---

## Koszty (szacunki przed pilotażem; uzupełnię liczbami z pilotażu)

| Część | Obliczenia | Uwagi |
|---|---|---|
| M (most) | ok. 1,5 h przy 5 procesach (E27.1: M5 przy N = 1000 to 6–10 min na robota) | pilot 99 w toku |
| H1, H2 | minuty | na istniejących danych E27 i mostu |
| H3 | ok. 10–20 min | 4 warunki × 5 póz × 2 × 20 s symulacji na robota |
| E28-A | ok. 15–30 min | 400 ruchów × 3 klatki + Gabor na robota |
| E28-B | 3–6 h | dopasowanie łańcucha z kamerą to kilka razy więcej niż M5; renderowanie ok. 15 ms na klatkę |
| razem | ok. 6–9 h | 0 USD, Mac, ≤ 5 procesów |

Kod E28-B (W1, W5) jeszcze nie istnieje. To kilka godzin pracy, a nie obliczeń.

---

## Dopisek 1 (19.12, ok. 21:35, po pilotażach na robotach 99 i 198, przed biegami głównymi H1–H3 i E28)

Progi i tezy bez zmian. Zmiany w sposobie liczenia, wynikające z pilotażu:

1. **H2, definicja trafienia w kodzie** (`experiments/NEURON/h12.py`): pierwsza wersja kodu wymagała, żeby kanał chwytaka był odrzucony jako niewpływający, zanim porówna kolejność. Tekst prerejestracji mówi „dokładna kolejność 5 kanałów ruszających czubek”, a chwytak ocenia osobno H2b. Kod poprawiony do tekstu: kolejność liczona po usunięciu kanału chwytaka.
2. **H3, szum demodulacji** (`experiments/NEURON/h3.py`): wariancję liczyłem z jednej częstotliwości bez drgania i 5 póz, czyli 5 próbek. To dało fałszywy alarm w kontroli „brak zmiany” na robocie 99 (statystyka 27,5 przy progu 11,6). Teraz liczę ją z 4 częstotliwości bez drgania (0,95; 1,55; 1,95; 2,15 Hz) × 5 póz, osobno dla każdego kanału. Próg bez zmian: kwantyl 0,99 rozkładu Gamma(5, 1) = 11,60 na kanał, alarm robota = alarm na którymkolwiek kanale.
3. **H3b′:** dwie częstotliwości na kanał mierzę w dwóch kolejnych przebiegach po 20 s (f, potem f + 0,1 Hz), nie jednocześnie. W zbiorze f + 0,1 są pary harmoniczne (0,6 / 1,2 / 1,8 Hz). Przy amplitudzie 0,02 rad serwo jest praktycznie liniowe, więc nie oczekuję przecieku.
4. **E28-A, miara R²:** łata bez zmienności (płaska ściana, lustro odbijające ścianę) dawała R² = 1 także przy pomieszanych komendach. Teraz łata ze zmiennością poniżej 10⁻³ mediany ma R² = 0.
5. **E28-A, ustawienie sceny przed biegiem głównym (do ponownego pilotażu na 198–199):** pilot 198 pokazał, że pomiar jeszcze nie działa:
   - kamera `front` z losowym przesunięciem ucina górę ramienia;
   - ramię zajmuje tylko ok. 3,9 tys. pikseli;
   - odbicia ramienia w lustrze przy pozie startowej prawie nie widać;
   - przepływ DIS w ustawieniu „medium” wygładza ruch na sąsiednie łaty (IoU z ramieniem 0,18);
   - σ jest prawie wszędzie ≤ 0, bo zmiana enkoderów po 1–4 okresach jest porównywalna z ich szumem.

   Zmiany:
   - kamera ucznia ustawiona dalej i z boku: (0,8; 0,25; 0,55), patrzy na (0,1; −0,02; 0,12); na niej losowe przesunięcie ±3 cm i obrót ±4°;
   - obraz 480×640;
   - przepływ DIS bez propagacji przestrzennej i bez wygładzania wariacyjnego;
   - klatka przejściowa po 2–4 okresach;
   - ruchy ±(0,02–0,05).

   Bieg główny E28-A ruszy dopiero po pilotażu z tymi zmianami. Jeśli potrzebne będą dalsze zmiany, dopiszę je tu przed biegiem głównym.

---

## Dopisek 2 (20.12, ok. 09:10, przed wynikami pilotażu 2 E28-A, przed H2c3 i przed kodem E28-B)

Polecenie użytkownika z 20.12: pełny plan E28, z dodatkowymi wymaganiami. Progi z części E i dopisku 1 bez zmian. Dopisuję tylko nowe rzeczy.

### A. Czy pomiar E28-A działa (sprawdzane przed interpretacją)

Każdy robot E28-A dostaje cztery kontrole pomiaru. Nie zależą one od mechanizmu ucznia (`walidacja()` i `kontrola_syntetyczna()` w `experiments/E28/e28a.py`):

- **W-A1, maski oceny:** ramię ≥ 15 000 px (480×640), cień ramienia ≥ 500 px, odbicie ramienia ≥ 300 px, klocek trzymany ≥ 200 px, wiatraczek ≥ 200 px, ślad niezależnego klocka ≥ 200 px.
- **W-A2, zjawisko jest w obrazie ucznia:** w pierwszych 100 ruchach co najmniej 5% pikseli ramienia zmienia się o > 10 poziomów, a statyczne tło (bez wszystkich elementów) najwyżej 1%.
- **W-A3, σ da się zmierzyć:** mediana |Δe(klatka przejściowa) − Δe(klatka końcowa)| na ruszonych kanałach ≥ 3 × szum różnicy enkoderów (0,002·√2).
- **W-A4, kod statystyk na sztucznych obrazach** (teksturowany kwadrat przesuwany o G·Δa, tło stoi):
  - κ_faza i κ_przepływ: mediana w kwadracie ≥ 0,5, poza nim ≤ 0,1;
  - pomieszane Δa: ≤ 0,1 wszędzie.

**Reguła:**
- Robot, który nie przejdzie W-A1–W-A3, wypada z werdyktów H6. Podaję go osobno z przyczyną.
- Gdy wypadnie więcej niż 4 z 12 robotów w wariancie albo nie przejdzie W-A4, wszystkie werdykty H6 w tym wariancie brzmią NIEROZSTRZYGNIĘTE („pomiar nie działa”), a nie ODRZUCONE. Porażki pomiaru nie przypisuję mechanizmowi uczenia.

**Poprawka kodu R²:** reguła z dopisku 1 („łata ze zmiennością poniżej 10⁻³ mediany ma R² = 0”) nie działała, gdy ponad połowa łat stoi. W float32 ich zmienność to nie zero, tylko ok. 10⁻²⁷. Mediana była wtedy liczbą z szumu numerycznego, a stojące łaty dostawały R² = 1. Wykryłem to na sztucznych obrazach (W-A4) przed pilotażem 2. Teraz liczę medianę tylko z łat o zmienności > 10⁻⁸ × największa.

**Wymóg 3 (punkty wybrane przez ucznia):** uczeń sam wybiera do 400 narożników Shi–Tomasi na swoim pierwszym obrazie. Podaję, ile z nich leży na ramieniu, cieniu ramienia, odbiciu, klocku trzymanym, wiatraczku, niezależnym klocku i tle. Liczę to dla wszystkich narożników oraz dla tych w jego mapach K i B. Kategorie biorę z prawdziwych masek, wyłącznie do oceny.

**Wymóg 8, zjawiska nierozróżnialne z obserwacji ucznia (bez werdyktu, w raporcie jako takie):**
- klocek trzymany sztywno: kinematycznie jest częścią ostatniego członu;
- wiatraczek sterowany prawdziwym kątem (A2): ruch jest deterministyczną funkcją stanu ciała;
- odbicie w płaskim lustrze: sztywny obraz ciała w odbitej geometrii. W E28-A nie da się go odróżnić żadną statystyką łaty; ewentualnie dopiero spójnością z jednym łańcuchem w 3D.

H6e, H6f i H6g już są opisowe. Nie liczę ich jako porażek.

### H2c3: reguła kolejności z wielomianem 3. stopnia (niezależna prerejestracja na świeżych robotach)

Skąd: w H2 wersja 3. stopnia trafiła opisowo 12/12 na obu platformach (roboty 0–11 i 100–111). Tu sprawdzam to na nowych robotach, z progami ustalonymi teraz.

- **Roboty:** 300–311 na SO-ARM100 (ciało E27) i 300–311 na SO-101. Nigdzie wcześniej nie używane.
- **Dane:** dzieciństwo E27 (1–2 kanały, pudełko ±0,5, dziura), XYZ czubka. Uprzywilejowany pomiar, jak E27.1.
- **Metoda:** `kwadrat(E, Y, 3)` i `kolejnosc_lie` z `experiments/NEURON/h12.py` bez zmian.
- **Trafienie:** dokładna kolejność 5 kanałów ruszających czubek (jak w dopisku 1).
- **Kod:** `experiments/NEURON/h2c3.py`; pilot technicznie na robocie 98 SO-ARM100, wynik w `logs/NEURON/h2c3/pilot/`, poza werdyktem.

| Nr | Teza | POTWIERDZONE | ODRZUCONE |
|---|---|---|---|
| H2c3-a | reguła 3. stopnia trafia kolejność (N = 1000, bez szumu) | ≥ 11/12 na **obu** platformach | ≤ 8/12 na którejkolwiek |
| H2c3-b | odporna na szum pomiaru XYZ σ = 1 mm na oś | ≥ 10/12 na obu | ≤ 6/12 na którejkolwiek |
| H2c3-c | niezmiennicza względem nieznanych skal kanałów: mnożnik log-jednostajny 0,25–4, losowy znak, przesunięcie ±0,5 | ≥ 11/12 na obu | ≤ 8/12 na którejkolwiek |
| H2c3-d | wystarcza N = 300 doświadczeń | ≥ 10/12 na obu | ≤ 6/12 na którejkolwiek |
| H2c3-k | kontrola: pomieszane Y | ≤ 1/12 na każdej | ≥ 3/12 na którejkolwiek (kontrola zawiodła) |

Między progami: NIEROZSTRZYGNIĘTE.

**Opisowo:**
- krzywa trafień od N (50, 100, 200, 300, 500, 1000);
- krzywa od szumu (0,5; 1; 2; 5 mm);
- warunek „razem”: skale + 1 mm + N = 300.

**Przewidywania:**
- H2c3-a 0,85;
- H2c3-b 0,6;
- H2c3-c 0,8: z rachunku wynika, że porównanie di < dj nie zależy od skali, znaku ani przesunięcia kanałów;
- H2c3-d 0,7.

### E28-B: wymagania 2–6 (szczegóły w dopisku 3, po pilotażu na 198–199)

- **Wybór punktów bez MuJoCo:** uczeń wybiera punkty do śledzenia sam, narożnikami Shi–Tomasi na własnym obrazie. Żadnych masek, głębi, geometrii ani kalibracji. Prawdziwe maski i głębia służą wyłącznie egzaminowi i ocenie (ile punktów ucznia wpadło na ramię, tło, cień i klocki).
- **Kontrole dodatkowe:**
  - pomieszane enkodery (permutacja między interakcjami) dla W1 i W5;
  - uczeń wyłącznie z obrazu (W1 bez enkoderów: położenie piksela i wygląd łaty wokół niego).
- **Niewykonana wcześniej kombinacja ruchów (wymóg 6):** zestaw T1 („dziura”) to stany, w których dwa kanały (bark i łokieć) są jednocześnie > 0,2. Takich stanów nie było w dzieciństwie. Zestaw T2 to ruchy 4–6 kanałów naraz, a w dzieciństwie były tylko ruchy 1–2 kanałów. Sprawdzę z danych, że w dzieciństwie nie było żadnej takiej kombinacji. Bez nowego progu: T1 i T2 raportuję dla W0, W1, W5 obok T0.

### Dopisek 2b (20.12, 09:14 wg zegara systemowego, po pilotażu 2 E28-A na 198–199, przed biegiem głównym E28-A)

Pilotaż 2 (wyniki w `logs/E28/e28a/pilot2/`) nie przeszedł kontroli pomiaru: W-A1 (ramię ok. 5,1–5,4 tys. px, próg 15 tys.) i W-A3 (rozjazd stanu przejściowego 1,2 szumu, próg 3). W-A2 przeszła. To błąd ustawienia, a nie wynik ucznia. Werdyktów z pilotażu nie liczę.

Zmiany ustawienia (progi W-A i H6 bez zmian):
- **Kamera w połowie drogi do celu:** (0,45; 0,115; 0,335), patrzy na (0,1; −0,02; 0,12), plus losowe ±3 cm i ±4°. Przegląd samego renderu (bez ucznia) na robotach 198, 199, 200 i 205 dał: ramię 21–25 tys. px, cień ramienia ok. 23 tys., odbicie ok. 20 tys., klocek trzymany 3,2–4,4 tys., wiatraczek 4,2–4,8 tys.
- **Klatka przejściowa po 1 okresie** (1/30 s), jak w pierwotnym tekście części E. Dopisek 1 przesunął ją na 2–4 okresy. Po tylu okresach serwo SO-101 jest już prawie u celu, a σ nie da się zmierzyć.

Pilotaż 3 na 198–199 z tymi zmianami. Bieg główny ruszy tylko wtedy, gdy oba roboty przejdą W-A1–W-A3.

### Dopisek 2c (20.12, 09:28 wg zegara systemowego, po pilotażu 3 E28-A, przed biegiem głównym)

Pilotaż 3 (`logs/E28/e28a/pilot3/`):
- W-A1 przeszła na obu robotach (ramię 21,9–24,6 tys. px).
- **W-A2 nie przeszła:** „statyczne tło” zmieniało się w 3,8–6,5% pikseli. To błąd **definicji kontroli**, nie sceny. Tło liczyłem z masek przy pozie startowej, a ramię w dzieciństwie przesuwa się (o ±0,3 wokół startu) i zasłania kawałki tego „tła”, podobnie jak jego ruchomy cień.
- **W-A3 na granicy:** 2,5 (robot 198) i 3,2 (robot 199) przy progu 3. Serwo SO-101 przy jednym okresie 1/30 s jest już prawie u celu.

Zmiany (progi W-A i H6 bez zmian):
1. **W-A2:** tło statyczne = piksele, w których przez całe dzieciństwo nie było ramienia ani żadnego cienia. Eksperymentator co 10 ruchów zapisuje maskę ramienia i różnicę renderu z cieniami i bez. Uczeń tego nie dostaje.
2. **Kamera 100 kl./s** zamiast 30, rząd wielkości docelowej OV9281 (ok. 80 kl./s). Przy 100 kl./s krok fizyki zostaje 5 ms.
   - klatka przejściowa po 1 okresie (10 ms);
   - klatka końcowa po 0,5 s (50 okresów);
   - ślad niezależnego klocka: 20 klatek co 8 okresów.

**Reguła stopu, ustalona teraz:** jeśli w pilotażu 4 (roboty 198, 199) którykolwiek robot nie przejdzie W-A1–W-A3, nie robię biegu głównego E28-A. H6a–H6d dostają wtedy NIEROZSTRZYGNIĘTE („pomiar nie działa”), a wyniki pilotaży raportuję wyłącznie opisowo. Dalszego strojenia sceny nie będzie.

## Dopisek 3 (20.12, 10:07 wg zegara systemowego, po pilotażu E28-B na 198–199, przed biegiem głównym E28-B na 200–211)

**Pilotaż E28-B** (`logs/E28/e28b/s19{8,9}_n{300,1000}.*`). Średnie błędy w pikselach (T0 / T3):

| uczeń | robot 198, N = 1000 | robot 199, N = 1000 |
|---|---|---|
| W0 | 61 / 59 | 58 / 64 |
| W1 | 36 / 42 | 35 / 45 |
| W5 | 56 / 80 | 45 / 65 |
| W4 (W5 z prawdziwą kolejnością) | 57 / 77 | 43 / 52 |

**Sprawdzenie implementacji W5 na danych syntetycznych:** tory wygenerowane z losowego łańcucha tej samej klasy, z szumem 0,5 px, przy prawdziwych `u0` i enkoderach robota 199.
- Ustawienia z pilotażu: mediana straty 18,6. Dłużej (12 rund × 300 kroków): 6,9.
- Ze znanym członem każdego punktu: 3 z 12 startów LBFGS dochodzą do poziomu szumu (0,27).
- Z członem nieznanym, przy każdym z wypróbowanych startów (z danych, z punktów „pewnych”, siatka głębokości za skalą sceny): najlepsza mediana straty ok. 5,3, człon trafiony w 75%.

**Wniosek:** moja implementacja W5 nie odzyskuje łańcucha nawet z idealnych danych własnej klasy. To błąd implementacji ucznia, a nie wynik o mechanizmie. W5, W4 i W5-pomieszane nie wchodzą do biegu głównego, żeby nie liczyć bez sensu. Zgodnie z wymaganiem 1 użytkownika:
- **E1, E2, E3:** NIEROZSTRZYGNIĘTE („implementacja ucznia nie przeszła sprawdzenia na danych syntetycznych”), nie ODRZUCONE;
- **E5:** NIEROZSTRZYGNIĘTE także z innego powodu: reguła H2 wymaga wektorów 3D, a tory obrazu są 2D.

**Bieg główny E28-B** (roboty 200–211, N = 300 i 1000; `e28b.py --bez-W5`): W0, W1, W1-obraz (kontrola wyłącznie z obrazu), W1-pomieszane (kontrola przetasowanych enkoderów). Ustawienia W1 ustalone na pilotażu:
- MLP 14 → 128 → 128 → 2, zespół 5, 3000 kroków po 256 próbek;
- ≤ 40 000 losowych próbek (u, e_t, e_t+1) → Δu ze wszystkich torów ucznia.

**Punkty ucznia:** do 300 narożników Shi–Tomasi na jego obrazie, nowe co 5 interakcji, śledzone przepływem DIS bez wygładzania klatka po klatce (1/30 s). Do oceny co 10. odcinek eksperymentator dzieli je na ramię, przedmiot, cień i tło (`kategorie()`).

**Miary werdyktów** (ustalone teraz):
- błąd zestawu = średnia odległość w pikselach;
- stosunek T3/T0 = mediana po robotach ze stosunków liczonych dla każdego robota osobno;
- E4 (W1 nie ekstrapoluje): progi jak w części E28-B, N = 1000.

**Nowa hipoteza E2z, reguła zagnieżdżenia** (czysto z danych ucznia: własne tory i własne enkodery):
- dla każdego kanału liczę, jaka część śledzonych punktów rusza się (≥ 1,5 px) w interakcjach, w których zmienił się tylko ten kanał (|Δe| > 0,05);
- kolejność łańcucha = malejąco po tej części, bo przegub bliżej podstawy niesie więcej ciała;
- w pilotażu: dokładna kolejność wszystkich 6 kanałów 4 z 4 (198 i 199, N = 300 i 1000).

| Nr | Teza | POTWIERDZONE | ODRZUCONE |
|---|---|---|---|
| E2z | reguła zagnieżdżenia daje dokładną kolejność 6 kanałów z obrazu (N = 1000) | ≥ 9/12 | ≤ 6/12 |

Opisowo: E2z przy N = 300. Przewidywanie E2z: 0,7.

**Kontrole (opisowo, bez progów):**
- W1-pomieszane i W1-obraz wobec W0;
- T1 (stany nigdy niewidziane w dzieciństwie) i T2 (ruch 4–6 kanałów naraz, w dzieciństwie najwyżej 2) wobec T0 dla W0 i W1;
- liczba poleceń w dziurze w dzieciństwie musi wynieść 0, a najwięcej kanałów zmienionych naraz 2 (zapisywane w pliku).

Procesy: 3 roboty naraz. Każdy ma osobny proces symulatora, razem 6 procesów systemu, z czego 3 obliczeniowe.

## Dopisek 4 (20.12, 11:54 wg zegara systemowego): próba naprawy W5 (W5z), wyłącznie roboty pilotażowe i dane syntetyczne

Polecenie użytkownika: „napraw W5”. Wszystkie próby z tego dopisku dotyczą wyłącznie danych syntetycznych i robotów pilotażowych 198–199. Robotów 200–211 nie użyłem, nowych robotów też nie. Żaden werdykt się nie zmienia: E1–E3 i E5 zostają NIEROZSTRZYGNIĘTE. Biegu głównego W5z nie było, bo żadna wersja nie zadziałała na prawdziwych danych pilotażu.

**W5z** (`experiments/E28/w5z.py`):
- kolejność z reguły zagnieżdżenia;
- człon punktu z samych danych: ruszył się przy zmianie kanału albo stał przy dużej zmianie;
- dopasowanie tylko na torach, których etykieta jest dla przewidywania pewna;
- wiele startów LBFGS.

Progi ustawione na danych syntetycznych: ruch ≥ 4 px, stoi ≤ 0,6 px, zmiana duża > 0,1, brak zmiany ≤ 0,005.

**Diagnostyka** po stronie eksperymentatora (`diagnoza_w5z.py`, `diagnoza_sledzenia.py`, `diagnoza_w5z_proba.py`): prawdziwe położenie i człon punktów ucznia z kotwic. Służy tylko do znalezienia przyczyny, nie do werdyktu.

Wyniki: `logs/E28/w5z/`. Opis: `experiments/E28/E28_ETAP3_W5.md`.

## Dopisek 5 (20.12, 13:10 wg zegara systemowego): W5c — oddzielenie cieni i członów; prerejestracja na świeżych robotach 212–223, przed jakimkolwiek wynikiem na nich

Polecenie użytkownika: „oddziel cienie i człony”. Projekt i ustawienia wybrane na danych diagnostycznych i pilotażu robotów 198–199. Robotów 200–223 przy tym nie używałem.

**Korekta wcześniejszej diagnostyki:** prawdziwe człony w `diagnoza_w5z.py` i `diagnoza_sledzenia.py` były przesunięte o 1–2. Poprawione w `w5c.czlon_prawdziwy`, przeliczone w `logs/E28/w5c/diagnoza/poprawka.json`. Po korekcie (robot 199, N = 300, mediana T0 / T3):
- prawdziwe tory i człony: 1,9 / 2,4 px;
- tory ucznia z gładkim śledzeniem, prawdziwe człony: 6,6 / 7,5 px;
- tory i człony ucznia: 16,3 / 23,9 px.

Wąskim gardłem jest przypisanie członów.

**Świat W5c:** na początku każdego odcinka (co 5 interakcji) eksperymentator zmienia kierunek obu lamp i od razu je przywraca:
- górna lampa odchylona o 20–35°;
- boczna przesunięta o 15–30 cm.

Uczeń widzi jedną dodatkową klatkę. Egzamin jest bez zmian (lampy domyślne, ten sam `e28b.egzamin`).

**Uczeń W5c** (`experiments/E28/w5c.py`, `w5z.py`), wyłącznie z RGB, enkoderów, komend i czasu:
1. **Test lampy:** narożnik, który przy zmianie lamp przesuwa się o ≥ 1 px, choć ciało stoi, nie jest ciałem. Na diagnostyce odrzuca 85% narożników na cieniach i 7% na ramieniu.
2. **Śledzenie:** DIS z propagacją i wygładzaniem, z kontrolą w przód i z powrotem (3 px).
3. **Kolejność:** reguła zagnieżdżenia na torach po teście lampy.
4. **Łańcuch:** dopasowanie W5z (etykiety pewne dla przewidywania, 8 startów LBFGS).
5. **Człon toru:** ten, przy którym jego punkt w układzie odniesienia członu ma najwięcej sąsiadów z innych odcinków (promień 2% mediany głębokości). Do modelu ciała wchodzi przy ≥ max(3, 3·odcinki/60) sąsiadach.

**Porównania na tych samych danych dzieciństwa:**
- W0 (punkt stoi);
- W1 (MLP na torach W5c);
- W1-pomieszane i W5c-pomieszane (enkodery przetasowane między odcinkami).

**Pilotaż** (`logs/E28/w5c/pilot/`, poza werdyktem). N = 1000, po ostatecznej zmianie progu sąsiadów; średnie T0 / T3 w px:

| uczeń | robot 198 | robot 199 |
|---|---|---|
| W5c | 21,9 / 24,6 | 16,3 / 21,5 |
| W1 | 35,3 / 39,9 | 34,5 / 44,7 |
| W0 | 61,4 / 58,5 | 58,0 / 63,5 |

**Roboty:** 212–223 (świeże), N = 300 i 1000, 4 roboty naraz.

**Miary:** jak w dopisku 3:
- błąd zestawu = średnia odległość w px;
- stosunki = mediana po robotach ze stosunków liczonych dla każdego robota osobno.

| Nr | Teza (N = 1000) | POTWIERDZONE | ODRZUCONE |
|---|---|---|---|
| E1c | struktura z obrazu ekstrapoluje lepiej niż MLP: W5c T3 < W1 T3 | przedział 95% (bootstrap mediany różnic par) < 0 | przedział > 0 |
| E3c | wynik E27.1 przeżywa zejście na obraz: W5c T3 / W5c T0 | ≤ 3 | > 6 |
| E8c | W5c co najmniej o połowę lepszy niż punkt stoi: W5c T0 / W0 T0 | ≤ 0,5 | ≥ 0,75 |
| E9c | kontrola: przetasowane enkodery niszczą W5c: W5c-pomieszane T0 / W0 T0 | ≥ 0,9 | ≤ 0,6 |

Między progami: NIEROZSTRZYGNIĘTE.

**Przewidywania:** E1c 0,8; E3c 0,85; E8c 0,75; E9c 0,9.

**Opisowo:**
- mediany błędów;
- T1 (stany niewidziane) i T2 (4–6 kanałów naraz);
- N = 300;
- reguła zagnieżdżenia na torach po teście lampy;
- kategorie punktów ucznia;
- odsetek narożników odrzuconych testem lampy.

Werdykty E1–E3 z części E28-B zostają NIEROZSTRZYGNIĘTE, a E1c–E9c to nowe tezy.

### Dopisek 5b (20.12, 14:45 wg zegara systemowego, po części biegu W5c)

- **Pusty model ciała.** Robot 214 przerwał się na kontroli „W5c-pomieszane” (N = 300), bo model ciała był pusty. Poprawka kodu (`e28b.W5_pred`): przy pustym modelu przewidywanie = punkt stoi. Robot 214 przeliczony z zapisanych danych. Progi i tezy bez zmian.
- **Bieg niepełny.** Moim błędem przy zmianie limitu czasu zatrzymały się roboty 216–219, a 220–223 nie wystartowały. Gotowe są 212–215. Zgodnie z prerejestracją (12 robotów) E1c, E3c, E8c i E9c brzmią NIEROZSTRZYGNIĘTE (bieg niepełny). Liczby z 4 robotów raportuję tylko opisowo.
- **Dokończenie.** Jeśli dokończę roboty 216–223 tym samym kodem i ustawieniami, werdykt policzę na wszystkich 12 według progów z dopisku 5, bez zmian.

### Dopisek 5c (20.12, 17:29 wg zegara systemowego, po starcie dokończenia 216–223, przed jakimkolwiek ich wynikiem)

- **Zgoda użytkownika na dokończenie** robotów 216–223 w ramach reszty budżetu; model, progi i tezy E1c, E3c, E8c, E9c bez zmian.
- **Tylko infrastruktura: punkt kontrolny dzieciństwa** (`w5c.dziecinstwo`, argument `ck`). Co 15 min zapis gotowych odcinków (U, E, LP). Wznowienie odtwarza świat od początku tymi samymi wywołaniami (krok, obserwuj, zdarzenie lampy, ocena kategorii), bez śledzenia, i sprawdza, że enkodery zgadzają się bit w bit. Test `experiments/E28/test_punkt_kontrolny.py` na robocie pilotażowym 198: przerwane i wznowione dzieciństwo = dzieciństwo bez przerwy (U, E, LP, kategorie identyczne). Uczeń, egzamin i ocena bez zmian.
- **Bieg:** launchd `pl.future.w5c2`, start 17:29:18, 4 roboty naraz, limit 110 min (reszta budżetu 7 h). Jeśli limit zatrzyma bieg przed 12 robotami, werdykty zostają NIEROZSTRZYGNIĘTE (bieg niepełny), jak w dopisku 5b.
- **Wspólna ocena:** werdykty na 12 robotach skryptem `analiza_w5c.py` bez zmian progów; przedziały ufności jak w dopisku 5 (bootstrap median po robotach); dodatkowo audyt (tylko odczyt) jako opis, bez nowych tez.

### Dopisek 5d (21.12, 01:33 wg zegara systemowego, po zakończeniu dokończenia)

- **Wynik dokończenia: 8 z 12 robotów** (212–219). Roboty 216–219 wznowione z punktów kontrolnych; odtworzenie zgodne bit w bit (żaden błąd „odtworzenie rozjechane”).
- **220–223 niedokończone.** GPU zajęte przez inne programy, więc tempo spadło z ok. 7 do ok. 2,2 odcinka na minutę. Robotów 220–223 nie dało się skończyć w 7 h. Zatrzymałem je o 01:30:26, zaraz po trzecim punkcie kontrolnym (133–136/200 odcinków zapisanych). Wcześniej przesunąłem własny limit z 01:33:46 na 01:38:46, w granicy budżetu.
- **Werdykty E1c, E3c, E8c, E9c: NIEROZSTRZYGNIĘTE (bieg niepełny: 8/12)**, zgodnie z dopiskami 5b i 5c. Model, progi, tezy i kod ucznia bez zmian.
- **Jeśli roboty 220–223 zostaną dokończone** z tych punktów kontrolnych tym samym kodem, werdykt policzę na 12 robotach według progów z dopisku 5.
- **Audyt (tylko opis):** MLP (W1) uczy się na wszystkich torach dzieciństwa, bez filtra lampy, a W5c na torach po teście lampy. Ta różnica była w dopisku 5 zapisana nieściśle („W1 na torach W5c”). Nie zmieniam tego po wynikach. Opisuję ją jako zastrzeżenie w raporcie `E28_ETAP5_RAPORT.md`.

### Dopisek 5e (21.12, 08:14 wg zegara systemowego, po dokończeniu 220–223)

- **Zgoda użytkownika (21.12 rano):** dodatkowe 1,5 h obliczeń na dokończenie robotów 220–223 z punktów kontrolnych, bez zmiany kryteriów, modeli i danych egzaminacyjnych.
- **Bieg:** `logs/E28/w5c/bieg4.sh` (launchd), ten sam kod co w b8c3226e. Start o 07:57:50, gdy GPU było poniżej 40% przez 3 minuty. Koniec o 08:13:22, czyli ok. 16 min biegu.
- **Odtworzenie** 133–136 odcinków z punktów kontrolnych zgodne bit w bit: w `bieg4.log` brak błędów, „rozjechane” i Traceback.
- **Komplet 12/12 robotów.** Werdykty liczę według progów z dopisku 5, bez zmian:
  - E1c **POTWIERDZONE**: W5c T3 − W1 T3 = −18,0 px [−20,8; −11,0], 12/12 robotów;
  - E3c **POTWIERDZONE**: 1,31 (próg ≤ 3);
  - E8c **POTWIERDZONE**: 0,31 (próg ≤ 0,5);
  - E9c **POTWIERDZONE**: 1,01 (próg ≥ 0,9).
- **Zastrzeżenie z dopisku 5d pozostaje.** MLP uczył się bez filtra lampy, więc E1c porównuje łańcuch z filtrem z MLP bez filtra. Rozdzielenie tych dwóch czynników to część 1 projektu E28.5 (`E28_5_PROJEKT.md`, nieuruchomiony).

## Dopisek 6 (21.12, 08:46 wg zegara systemowego): E28.5. Część 1 (eksploracyjna) wykonana; część 3, czyli wybór między dwiema przyszłościami (E28-D1) i sięganie do celu, zamrożona przed egzaminem

**Zgoda użytkownika (21.12 rano):** E28.5 z budżetem 4,5 h obliczeń, ≤ 5 procesów, 0 USD.
- Kolejność: część 1 na zapisanych danych 212–223 (charakter eksploracyjny), potem priorytetowo część 3 z testem wyboru A/B przed sięganiem, potem reszta, jeśli starczy budżetu.
- Projekt: `E28_5_PROJEKT.md`. Wyniki E28 (dopiski 5–5e) zostają bez zmian. Nowe pliki trafiają do `logs/E28/e285/`.

### Część 1: wykonana, eksploracyjna, bez werdyktu

Roboty 212–223 są już oglądane w etapie 5.

Modele dopasowane ponownie (`e285.py modele`) odtwarzają przewidywania etapu 5 co do bitu (W5c, W1, W5c-pomieszane: różnica 0,0 px). Część 3 używa więc dokładnie modeli z etapu 5.

**T3, N = 1000, mediana różnic po robotach i przedział 95%:**

| porównanie | różnica [przedział 95%] | lepszy pierwszy |
|---|---|---|
| W5c − W1_f (MLP z tym samym filtrem lampy) | −17,0 px [−20,2; −9,7] | 12/12 |
| W5c_bez − W1_bez (oba bez filtra) | +2,9 [−0,6; +7,1] | 3/12 |
| W1_f − W1_bez (filtr dla MLP) | −0,9 [−1,6; 0,0] | — |
| W5c − W5c_bez (filtr dla łańcucha) | −21,0 [−22,7; −17,2] | — |

Plik: `logs/E28/e285/cz1.json`.

### Część 3: pilotaż (roboty pilotażowe 198–199, 48 par, 12 celów; ziarna 900–901)

**Zmiany protokołu po pilotażu**, przed egzaminem i bez wglądu w dane egzaminu:
1. **Świat osiada 3 s przed pomiarami.** W pilotażu klocki osiadały przez pierwsze sekundy, więc obraz startowy różnił się w 9 parach o 1–48 jednostek jasności, przy identycznych stawach.
2. **Ruchy próbne serwa wizualnego idą przed zdjęciem obrazu ucznia.**
3. **Para jest ważna tylko wtedy, gdy obraz startowy obu gałęzi jest identyczny z obrazem ucznia co do piksela, a stawy co do bitu.** Inaczej ewaluator losuje nową parę przed jakąkolwiek decyzją ucznia. W teście po poprawce warunek spełniło 12/12 par.
4. **Wspólna reguła stopu przy sięganiu.** Uczeń nie rusza się, gdy według własnego pomiaru jest ≤ 5 px od celu albo gdy przewidywany zysk < 2 px. W pilotażu W5c doszedł do 5 px i potem się oddalił.

**Liczby z pilotażu** (opisowo, 2 roboty; nie służyły do ustawiania progów):

| uczeń | trafność wyboru |
|---|---|
| W5c | 0,85 |
| MLP z filtrem | 0,77 |
| serwo wizualne | 0,50 (1,0 na łatwych, 0,04 na trudnych) |
| losowo | 0,46 |
| bez obrazu | 0,60 |
| prawdziwa geometria | 1,00 |

Sięganie (mediana końcowego błędu 2D): W5c 11,9 px, MLP 33,0, serwo 26,2, prawdziwa geometria 2,2.

### Część 3: egzamin (zamrożone tu, przed jakimkolwiek wynikiem)

**Roboty i modele**
- Roboty 212–223 z modelami z `logs/E28/e285/modele/`: zamrożone, z dzieciństwa N = 1000.
- Pary i cele są świeże: ziarno 2851, nieużywane wcześniej.
- Na robota: 80 par (po 20 w komórkach znane/nowe × łatwe/trudne) i 12 celów sięgania (6 znanych, 6 nowych).
- Kod: `e285_wybor.py` (sesja, decyzje) i `e285_analiza.py` (`cz3`, `werdykty3`), w wersji z tego commitu.

**Zadanie wyboru**
- Ewaluator ustawia stan startowy i punkt na chwytaku (prawdziwa maska, tylko u ewaluatora).
- Cel g to piksel tego punktu w wylosowanej konfiguracji c*.
- Komendy A i B to losowe ruchy 1–3 kanałów, fizycznie wykonane. Prawdziwa geometria różnicuje je o ≥ 10 px.
- Komórki:
  - **trudne:** prawdziwy lokalny Jakobian w starcie wybiera źle (margines ≥ 5 px);
  - **łatwe:** wybiera dobrze (margines ≥ 5 px);
  - **znane:** start i komendy w pudełku dzieciństwa ±0,5;
  - **nowe:** start z kanałem ≥ 0,65, komendy do ±0,95.
- Uczeń dostaje tylko obraz startowy, enkodery, własną bieżącą komendę, punkt i cel na obrazie oraz komendy A i B.
- Ewaluator wykonuje obie gałęzie po 1,2 s z identycznego stanu. Skutki zapisuje osobno (`ocena`); decyzje czytają tylko `uczen`.
- Pary z remisem (|dA − dB| < 5 px) nie wchodzą do trafności.

**Uczniowie**

| grupa | kto |
|---|---|
| badany | W5c |
| uczciwe kontrole | W1_f (MLP z tym samym filtrem lampy); VS (klasyczne serwo wizualne: Jakobian obrazu z 6 własnych ruchów próbnych ±0,05); LOS (losowy wybór); BEZ_OBRAZU (MLP z samych enkoderów); BEZ_KOMEND (MLP z samego obrazu, bez enkoderów) |
| opisowo | W5c_pom (model uczony na przetasowanych enkoderach, „bez poprawnych komend”); ZAMIANA (W5c z komendami A i B zamienionymi na wejściu); W1_bez; W5c_bez; W5c_300 (słabszy model) |
| uprzywilejowane | ORAKEL (prawdziwa geometria, poza statyczna); LIN_PRAWDA (prawdziwy lokalny Jakobian) |

**Sięganie (generowanie ruchu)**
- Każde ramię ma ≤ 4 własne kroki ze śledzeniem punktu: W5c i W1_f (CEM na własnym modelu), VS (Newton + Broyden), ORAKEL (prawdziwy Jakobian), LOS (1 krok).
- Miara: prawdziwy błąd 2D po ostatnim kroku, plus opisowo 3D.

**Tezy** (jednostka: robot, n = 12; przedziały różnic to bootstrap mediany, 98,75%)

| teza | POTWIERDZONE | ODRZUCONE |
|---|---|---|
| D1: trafność wyboru W5c > każdej uczciwej kontroli | dolna granica > 0 dla wszystkich 5 | górna granica < +0,05 dla którejkolwiek |
| D2: rzeczywista redukcja odległości W5c > każdej uczciwej kontroli | dolna granica > 0 dla wszystkich | górna granica < +2 px dla którejkolwiek |
| D3: trudne pary, trafność W5c (przedział 95% mediany) | dolna granica > 0,5 i mediana ≥ 0,65 | górna granica < 0,55 |
| D4: nowe konfiguracje | przedział W5c − W1_f > 0 i mediana trafności W5c ≥ 0,75 | górna granica < 0 albo mediana < 0,6 |
| D5: sięganie, końcowy błąd 2D W5c (mediana po celach robota) | < W1_f i < VS (górne granice < 0) | dolna granica > 0 wobec któregokolwiek |

- Strata względem lepszej komendy w parze = −redukcja + stała pary, więc liczy się razem z D2.
- **Ważność:** mediana trafności ORAKEL ≥ 0,9 i wszystkie pary z identycznym startem. Inaczej wszystko jest NIEROZSTRZYGNIĘTE.
- **Opisowo:**
  - 3D (trafność i strata w mm; cel 2D nie wyznacza 3D, przypadek nierozróżnialny);
  - kalibracja pewności W5c i W1_f: p = Φ(|margines| / (√2 · własny błąd z dzieciństwa)), AUROC i ECE;
  - jakość modelu (W5c_300, Spearman błędu T3 z trafnością);
  - wszystkie komórki osobno.
- **Przewidywania:** D1 0,5; D2 0,5; D3 0,6; D4 0,6; D5 0,6.
- **Ograniczenie:** pary, w których gałąź trąca klocek, odpadają (warunek identycznego startu), więc egzamin obejmuje ruchy bez kontaktu z przedmiotami.

## Dopisek 7 (21.12, 09:02 wg zegara systemowego): E28.5 pakiet A na świeżych robotach 224–235 (części 1, 4, 5 oraz 2a–2b), zamrożony przed biegiem

### Świat

Jak W5c (etap 5), z jedną zmianą:
- Na początku odcinka uczeń stoi: 6 klatek uspokojenia, potem 3 klatki testu, ta sama komenda.
- Eksperymentator zmienia lampy na klatce testu 1 albo 2 (losowo, ziarno [robot, 43]) i od razu je przywraca.
- Uczeń nie wie, na której klatce była zmiana. Zapisuje przesunięcia narożników w 3 parach klatek testu i statystyki |ΔI| par.

Kod: `e285_pakiet.py`, analiza: `e285_analiza.py pakietA`, oba w wersji z tego commitu. N = 1000; egzamin: `e28b.egzamin` (300 punktów na test).

### Uczniowie (wszyscy na tych samych danych dzieciństwa)

| uczeń | filtr cieni |
|---|---|
| W5c_wyr | test lampy na prawdziwej parze klatek, próg 1 px (= W5c z etapu 5) |
| W5c_auto | sam wykrywa zmianę (opis niżej) |
| W5c_bez | bez filtra |
| W1_f | MLP z filtrem W5c_wyr |
| W1_bez | MLP bez filtra |
| W5c_S | model W5c_wyr + punkty nieruchome (opis w części 5) |
| W5c_R | model W5c_wyr + reguła: brak punktu modelu w promieniu 5 px oznacza, że punkt stoi |
| W0 | punkt stoi |

**Jak W5c_auto wykrywa zmianę:**
- **Zaprogramowane:** „zmiana obrazu, gdy stoję, to nie ja”.
- **Miara zmiany:** średnia |ΔI| pary klatek. Pary, w których enkodery zmieniły się o ≥ 0,01, odpadają.
- **Wyuczone z własnych danych:** granica „zmiana / brak” (Otsu na log miary) i próg przesunięcia narożnika (Otsu na log przesunięć w parach uznanych za zmienione).
- **Zmiana po pilotażu** (robot 199, N = 300): pierwotny próg (99,5. percentyl przesunięć w parach spokojnych) wyszedł 0,03 px. Renderer nie ma szumu, więc W5c_auto odrzucał wszystko i jego model był pusty. Po zmianie próg na danych pilotażu wynosi 1,17 px; zgodność decyzji odrzucenia z wyrocznią to 94,6%.
- **Wykrywanie w pilotażu:** czułość 0,98, precyzja 1,00.

### Część 5 (W5c_S): bez zmian wobec projektu

- Punkty „nie rusza się, cokolwiek robię” wchodzą do modelu jako człon 0, z głębokością 3 × mediana chmury.
- **Pilotaż (robot 199):** ani ta wersja, ani dwie inne próbowane na pilotażu nie zmieniły błędu na punktach podstawy (T0 4,3 px, T3 10,2 px wobec 0 dla W0).
- **Przyczyna widoczna w pilotażu:** do punktów egzaminu na podstawie najbliżej (mediana 1,9 px) leżą punkty ruchomego modelu ciała, a punkty nieruchome dopiero dalej (2,2 px). Model ciała zawiera więc punkty na podstawie, błędnie przypisane do ruchomych członów.

### Tezy

Jednostka: robot, n = 12. Przedziały różnic: bootstrap mediany, 98,75%.

| teza | POTWIERDZONE | ODRZUCONE |
|---|---|---|
| H1: struktura przy równym filtrze, W5c_wyr T3 − W1_f T3 | górna granica < 0 | dolna granica > −3 px |
| H4a: wykrywanie (prawda tylko do oceny), czułość i precyzja na parach klatek, mediany | obie ≥ 0,95 | któraś < 0,8 |
| H4b: bez straty, W5c_auto T3 − W5c_wyr T3 | górna granica < 2 px | dolna granica > 2 px |
| H5a: podstawa, W5c_S na prawdziwych punktach podstawy (średnia T0 i T3), mediana | ≤ 2 px | > 5 px |
| H5b: bez szkody, W5c_S − W5c_wyr na T0 i T3 | obie górne granice < 1 px | któraś dolna granica > 1 px |
| H2a: ogniskowa kompensowana głębokością | mediana \|log(f/415,7)\| ≥ 0,2 i mediana \|log((f/Z̄)/(f/Z̄)_prawda)\| ≤ 0,1 | ta druga > 0,2 |
| H2b: proporcje (stosunek ramię/przedramię) i kąty między kolejnymi osiami | mediana \|log błędu stosunku\| ≤ log 1,25 i mediana średniego błędu kątów ≤ 15° | > log 1,5 albo > 30° |

- **Geometria** (`e285_geometria.py`, prawda z osobnej instancji MuJoCo, tylko do oceny): Z̄ ucznia to mediana głębokości jego chmury; Z̄_prawda to mediana głębokości pikseli ramienia przy pozie odniesienia ucznia.
- **Opisowo:**
  - 2c: 8 startów, rozrzut parametrów wobec rozrzutu przewidywań;
  - W5c_bez − W1_bez, W1_f − W1_bez, W5c_R, kierunki osi w układzie kamery.
- **Przewidywania:** H1 0,8; H4a 0,7; H4b 0,6; H5a 0,15; H5b 0,6; H2a 0,4; H2b 0,4.
- **Eksploracyjnie, równolegle:** ta sama geometria na robotach 212–223.
- **Budżet:** limit 120 min biegu (pozostałe ok. 3,4 h z 4,5 h). Część 2d tylko wtedy, gdy po pakiecie A zostanie budżet.

## Dopisek 8 (21.12, 09:33 wg zegara systemowego): E28.5 część 2d, nowa perspektywa kamery; zamrożona po pilotażu na 199, przed biegiem na 224–235

**Protokół** (`e285_perspektywa.py`):
- Po dzieciństwie eksperymentator przesuwa kamerę: obrót wokół pionu przez środek pola pracy o 20–30°, odległość × 0,85–1,15. Uczniowi o tym nie mówi.
- Uczeń wykonuje 20 interakcji z tym samym śledzeniem i testem lampy co w etapie 5. Uczy się z pierwszych K = 5, 10, 20.
- Egzamin T0 i T3 w nowym widoku: `e28b.egzamin`, 300 punktów.

**Uczniowie**

| uczeń | co się dopasowuje |
|---|---|
| W5c_poza | tylko 6 parametrów (obrót i przesunięcie całego łańcucha i modelu ciała względem kamery); łańcuch, ogniskowa, model ciała zamrożone |
| W5c_od_zera | cały W5c na K nowych interakcjach |
| W1_dostrojony | W1_f z pakietu A douczony na tych samych interakcjach (300 kroków) |
| W1_stary, W5c_stary, W0 | bez uczenia w nowym widoku |

**Zmiana po pilotażu** (robot 199, modele N = 300):
- Pierwsza wersja szacowania położenia kamery dawała każdemu torowi swobodną głębokość. Pogarszała wynik: 82 / 83 px wobec 67 / 59 px bez oszacowania.
- Nowa wersja dopasowuje model ciała do obrazu: łączy każdy tor z najbliższym punktem modelu, promień 30 → 8 px. Startuje z 7 obrotów wokół środka modelu ciała i wybiera start po średnim błędzie uciętym na 50.
- Pilotaż nowej wersji (T0 / T3, px): K = 5: 60,5 / 63,4; K = 10: 44,6 / 42,7; K = 20: 40,7 / 39,5. Porównanie: W1_stary 88 / 90, W1_dostrojony 96 / 97, W5c_od_zera i W0 ok. 100.

**Teza H2d (z projektu E28.5):** geometria ucznia generalizuje na nową perspektywę po oszacowaniu położenia kamery.
- Kryterium na robota: T0 ≤ 1,25 × T0 W5c_wyr tego robota przed zmianą kamery (pakiet A). Brak przy K = 20 oznacza wynik cenzurowany.
- **POTWIERDZONE:** kryterium przy K ≤ 10 u ≥ 9 z 12 robotów i W5c_poza_K20 − W1_dostrojony_K20 na T3 < 0 (przedział 98,75%).
- **ODRZUCONE:** brak kryterium przy K = 20 u ≥ 6 z 12 robotów.
- **Przewidywanie:** 0,15 na POTWIERDZONE. Pilotaż sugeruje częściową, ale niepełną generalizację, zgodną z błędną ogniskową i skalą.

**Roboty:** 224–235 (świeże, modele z pakietu A), 4 procesy, limit 40 min.

### Dopisek 9 (21.12, 11:14 wg zegara systemowego): wyniki E28.5 (dopiski 6–8), kryteria bez zmian

Raport: `E28_5_RAPORT.md`. Niezależne przeliczenie: `logs/E28/e285/sprawdzenie.json` (różnica odległości z surowych skutków 0,0 px).

| teza | werdykt |
|---|---|
| D1 trafność wyboru | POTWIERDZONE: W5c 0,88 wobec MLP z filtrem 0,78, +0,10 [0,03; 0,16] |
| D2 redukcja odległości | POTWIERDZONE |
| D3 pary trudne | POTWIERDZONE, przedział [0,71; 0,86] |
| D4 nowe konfiguracje | POTWIERDZONE |
| D5 sięganie | ODRZUCONE: serwo wizualne 9,4 px wobec W5c 20,2 |
| H1 struktura przy równym filtrze (224–235) | POTWIERDZONE, −9,3 px [−23,6; −6,9] |
| H4a, H4b samodzielne wykrywanie światła | POTWIERDZONE |
| H5a podstawa | ODRZUCONE, 5,7 px |
| H5b | NIEROZSTRZYGNIĘTE |
| H2a, H2b geometria | ODRZUCONE |
| H2d nowa perspektywa | ODRZUCONE, 0/12 robotów osiągnęło kryterium |
