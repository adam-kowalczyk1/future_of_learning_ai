# H0 — niezależna weryfikacja matematyki z ITERACJA_01 (3.1–3.5, protokoły H0–H3)

Data: 2026-12-19. Recenzent niezależny. Szukałem błędów i kontrprzykładów. Wniosków z DZIENNIK.md nie traktowałem jako dowodu.

- Skrypt: `experiments/NEURON/h0.py` (część A: kinematyka i statystyka; część B: tanie próby H1 i H2). Wyniki: `logs/NEURON/h0/wynik.json`, w nim gałęzie `A` i `B`.
- Ciała: SO-ARM100 z `experiments/E27/cialo.py`, tylko import, nic nie zmienione. SO-101 z `data/so101_tabletop/robotstudio_so101/so101.xml`, czubek `gripperframe`.
- Ziarna robotów: **900–911**. Celowo nie 0–11 z E27, żeby nie podglądać danych, na których zespół policzy H1 i H2.
- Dane do prób H1 i H2 są statyczne: odczyt enkodera to prawdziwy kąt celu plus szum 0,003 rad, a czubek ma szum 1 mm. Ruchy jak w dzieciństwie E27.1: 1–2 kanały na krok, pudełko ±0,5 polecenia, bez dziury, z warstwą bezpieczeństwa. Bez dynamiki serw, więc to próba protokołu, a nie wynik H1/H2.
- Obliczenia: część A 25 s, część B 3,5 min, jeden rdzeń.

## Werdykty w skrócie

| Twierdzenie | Werdykt | Główny dowód |
|---|---|---|
| 3.1 p jest dokładnie wieloliniowe w φ(u) | POPRAWNE | resztka 3·10⁻¹² mm (SO-ARM100 ×3, SO-101) |
| 3.1 niezmienniczość: permutacja, znak, przesunięcie | POPRAWNE Z ZASTRZEŻENIEM | nieznana **skala** kanału łamie klasę (1,1× → 44 mm, stopnie → 550 mm, polecenia c → 83–134 mm) |
| 3.1 rząd ≤ 4 dla podziałów ciągłych | POPRAWNE | rzędy 4, 4, 4, 3 |
| 3.1 „podziały niezgodne z łańcuchem mają rzędy wyższe” | BŁĘDNE | gdy po drugiej stronie jest jeden przegub, rząd ≤ 3 dla każdego podziału |
| 3.1 liczby uwarunkowania (±0,5 rad, 0,075, 2·10⁻⁶) | BŁĘDNE W SZCZEGÓŁACH, wniosek trafny | pudełko ma ±0,79–1,33 rad, a nie ±0,5 rad; prawdziwe s_min/√N = 2,4·10⁻⁶ |
| 3.2 generator z małych ruchów wyznacza duże ruchy | POPRAWNE Z ZASTRZEŻENIEM | samo nachylenie nie wyznacza osi; to dokładnie model M4/M5 (`Lancuch`) |
| 3.3 wzory Hᵢⱼ = ωᵢ×Jⱼ, ωᵢ = Jᵢ×Hᵢᵢ/\|Jᵢ\|² | POPRAWNE | błąd ≤ 1·10⁻⁷ (różnice skończone) |
| 3.3 reguła par na prawdziwej kinematyce | POPRAWNE | 12/12 w środku, 1200/1200 losowych póz, SO-101 300/300 |
| 3.3 „znaki się znoszą” | POPRAWNE | decyzje identyczne po odwróceniu znaków |
| 3.3 wersja neuronowa „kto zmienia mój generator, jest przede mną” | BŁĘDNE | Hᵢⱼ = Hⱼᵢ, więc to kryterium jest symetryczne |
| 3.3 „wielomian 2. stopnia z ~150 ruchów” | BŁĘDNE (dla tego pudełka) | bez szumu tylko 8–9/12, z szumem przy N = 1000 6/12 |
| 3.4 wzór na szum fazy | POPRAWNE | Monte Carlo 0,0073–0,0099 rad, wzór 0,0072–0,0100 rad |
| 3.4 −arg H/ω = opóźnienie | POPRAWNE TYLKO DLA RÓŻNICY | serwo E27 samo ma 0,09–0,12 s opóźnienia fazowego; przy 0,4 s i f ≥ 1,3 Hz faza się zawija |
| 3.5 \|ε\|²/σ² ~ Exp(1) dla zespolonego | POPRAWNE Z ZASTRZEŻENIEM | tylko gdy σ² = E\|ε\|²; dla 3D (H4) to nie jest rozkład wykładniczy |

## 3.1 Wieloliniowość i niezmienniczość

**Dokładność.** Dopasowałem W' (729 cech, 3000 punktów z pełnego zakresu stawów, losowe permutacje, znaki i przesunięcia kanałów). Maksymalna resztka wynosi 2,7–3,4·10⁻¹² mm, a wagi kanału szczęki ≤ 1,3·10⁻¹⁴. Protokół H0 dla 3.1 (≤ 10⁻⁶ mm) jest spełniony. Na danych dzieciństwa bez szumu (OLS) błąd na T3 wynosi 10⁻⁹ mm. Zła ekstrapolacja z H1 pochodzi więc wyłącznie z szumu, a nie z obciążenia klasy modeli.

**Kontrprzykłady na niezmienniczość.** Wyprowadzenie wymaga, żeby kanał był **kątem w radianach ze skalą ±1**: qₖ = ±u + o. Gdy skala jest inna (u = k·q), cos(k·u) nie jest liniowy w (1, cos u, sin u):

| skala kanału | maksymalna resztka |
|---|---|
| 1,1 | 44–46 mm |
| stopnie | 500–560 mm |
| tiki 4096/obrót | 490–550 mm |
| polecenia c ∈ [−1, 1] (skala half, czyli 0,9–2,6 rad na jednostkę) | 83–134 mm |

Wniosek praktyczny: na prawdziwym SO-101 (LeRobot podaje stopnie albo zakres −100…100) trzeba znać skalę. Bez niej klasa przestaje być dokładna.

Inne zastrzeżenia:
- Kanał z przekładnią nieliniową (na przykład chwytak z czworobokiem) też wypada z klasy.
- Luz przekładni (w XML SO-101 ±0,5°, na razie niewłączony) zmienia kąt członu poza odczytem enkodera. Na czubku to rząd 3 mm.
- Kanał bez wpływu na czubek (szczęka) rzeczywiście dostaje wagi zero.

**Pociąg tensorowy.** Policzyłem rzędy wszystkich rozwinięć W' (staw 0–4, kolejność łańcucha). SO-ARM100 i SO-101 dają identyczne rzędy, bo mają tę samą topologię.
- Podziały ciągłe od podstawy {wyjście, 0..k} mają rzędy 4, 4, 4, 3. To się zgadza.
- Kontrprzykład: {wyjście, 0,1,2,4}|{3}, {wyjście, 0,1,3,4}|{2}, {wyjście, 0,2,3,4}|{1} i {wyjście, 1,2,3,4}|{0} mają rząd **3**. Jeden przegub po drugiej stronie zawsze daje rząd ≤ 3, więc te podziały są nieodróżnialne od zgodnych.
- Skutek: rzędy po stronie podstawy wyznaczają przeguby 0, 1, 2, ale nie rozstrzygają, który z dwóch ostatnich (pochylenie czy obrót nadgarstka) jest ostatni. Jedyny słaby sygnał to rząd po stronie czubka: 8 wobec 9.
- „Wyjście wisi po stronie podstawy” jest poprawne: z wyjściem po stronie czubka rzędy wynoszą do 11.
- Przy s_min ~10⁻⁶ rzędy są niewidoczne w danych z szumem. To ciekawostka teoretyczna, a nie narzędzie.

**Uwarunkowanie (liczby).**
- W E27 pudełko ma ±0,5 **jednostki polecenia**, nie ±0,5 rad: q = mid + znak·half·c (`cialo.py`). W radianach to ±0,91; 0,83; 0,79; 0,79; 1,33.
- Dla ±0,5 rad odchylenie składnika krzywizny (reszta cos u po rzutowaniu na 1 i sin u) wynosi **0,037**, a nie 0,075. Liczba 0,075 to odchylenie u², czyli podwojona krzywizna.
- W prawdziwym pudełku odchylenia wynoszą 0,088–0,23, a ich iloczyn 2,1·10⁻⁵.
- Iloczyn per staw jest tylko heurystyką. Bezpośrednio z macierzy cech (N = 1000, 243 cechy ramienia): s_min/√N = 2,4·10⁻⁶. Odchylenie najgorszego współczynnika przy σ = 1 mm wynosi ~1,3·10⁴ mm/mm.
- Wniosek z dokumentu („rząd 10⁴”) wyszedł trafny przypadkiem: dwa błędy się zniosły.
- Odchylenie przewidywania OLS przy σ = 1 mm na współrzędną:

| | T0 | T3, mediana | T3, p95 |
|---|---|---|---|
| 243 cechy (ramię) | 0,49 mm | 15 mm | 170 mm |
| 729 cech (6 kanałów) | 2,2 mm | 200 mm | 4000 mm |

## 3.2 Generator i wykładnik

- **Zastrzeżenie 1.** „Z małych ruchów wyznaczamy nachylenie, a grupa daje resztę” jest niepełne. Nachylenie J = ω×(p−r) zostawia oś ω nieokreśloną o jeden stopień swobody: każdy obrót ω wokół J daje to samo J.
  - Kontrprzykład analityczny: dwie osie o tym samym J, różniące się o kąt α, rozjeżdżają się na czubku o (1−cos q)·|J|·2 sin(α/2).
  - Przykład liczbowy: |J| = 0,3 m/rad, α = 30°, q = 1 rad daje 71 mm.
  - Do wyznaczenia osi potrzebna jest krzywizna (Hᵢᵢ) albo J w kilku konfiguracjach.
- **Zastrzeżenie 2.** Założenie „to obrót o stałej osi” jest dokładnie klasą `Lancuch` z `experiments/E27/modele.py`: obrót Rodriguesa, oś i punkt uczone, czyli iloczyn eksponent. Część 3.2 **nie dodaje niczego** do M4/M5. Wyjaśnia tylko, dlaczego M4/M5 ekstrapolują.
- Próba H1 to potwierdza. Na danych syntetycznych, ziarna 900–911, N = 1000:

| model | T0 | T3 (mediana) |
|---|---|---|
| M4 (`Lancuch`, znana kolejność) | 2,6 mm | 4,7 mm |
| model wieloliniowy z regresją grzbietową | 2,9 mm | 29,7 mm (zakres 25,6–37,1) |

## 3.3 Kolejność z drugich pochodnych

- **Wzory sprawdzone liczbowo** (różnice skończone):
  - Hᵢⱼ = ωᵢ×Jⱼ (i przed j): błąd ≤ 1,0·10⁻⁷ m;
  - Hᵢᵢ = ωᵢ×Jᵢ: błąd ≤ 3·10⁻⁸;
  - ωᵢ = Jᵢ×Hᵢᵢ/|Jᵢ|²: błąd ≤ 9·10⁻⁸.
- **Wyniki reguły:**
  - prawdziwa kinematyka, środek pudełka: 12/12 robotów, szczęka odrzucona 12/12;
  - 100 losowych póz na robota: 1200/1200;
  - SO-101: 300/300 póz.
  - Najmniejszy margines względny |ωᵢ×Jⱼ − ωⱼ×Jᵢ|/|Hᵢⱼ| wynosi 0,27, więc nie ma par bliskich remisu.
- Osie równoległe nie psują reguły. Twierdzenie poprawne, zgodne z analizą: różnica kandydatów równa się −(rᵢ−rⱼ)⊥.
- Obrót nadgarstka ma |J| = 11,5 mm/rad wobec 160–360 mm/rad pozostałych. To mało, ale bez szumu wystarcza.
- **Znaki:** po odwróceniu znaku wszystkich kanałów albo kanałów 0 i 2 decyzje są identyczne. POPRAWNE. Reguła jest też niezmiennicza względem dodatniej skali kanału, bo kandydaci i Hᵢⱼ skalują się tak samo jak znaki. To mocniejsze niż 3.1: reguła działa także w jednostkach polecenia.
- **Kontrprzykład ogólny.** Różnica kandydatów to prędkość czubka pod nawiasem Liego [ξᵢ, ξⱼ]. Reguła remisuje, gdy ta prędkość znika.
  - Przykład dokładny: osie z i x przecinają się w 0, a czubek leży na prostej ω₁×ω₂ (oś y). Wtedy H₁₂ = 0 i oba kandydaty są równe 0 (`kontrprzyklad_osie_przeciete`).
  - Osie współliniowe remisują zawsze, ale wtedy kolejność i tak nie ma znaczenia.
  - Wśród 1500 losowych póz SO-ARM100 i SO-101 w pudełku takich nie ma.
- **Błąd w wersji „neuronowej”.**
  - Mieszane pochodne są symetryczne: ∂Jⱼ/∂qᵢ = Hᵢⱼ = Hⱼᵢ = ∂Jᵢ/∂qⱼ. „Ruch i zmienia generator j” zachodzi więc zawsze w obie strony.
  - Liczbowo: łokieć zmienia J podstawy o 5,8%/rad, a podstawa zmienia J łokcia o 6,9%/rad.
  - Kierunek wynika dopiero z **porównania wektorów 3D z osiami** (ωᵢ×Jⱼ wobec ωⱼ×Jᵢ). Skalarna faza jednostki (rzut J) tego nie daje.
  - Sprawdziłem też skalarny wariant: wcześniejszy przegub tylko obraca Jⱼ, więc d|Jⱼ|/dqᵢ = 0. Bez szumu jest dokładny (1200/1200), ale margines wynosi 6·10⁻⁶, a z szumem daje **0/12**. Nie nadaje się.
- **Estymator z protokołu H2 jest zły.** Globalny wielomian 2. stopnia na pudełku ±0,8–1,3 rad jest obciążony przez wyrazy trzeciego rzędu. Pełna kolejność 5 przegubów ramienia:

| estymator pochodnych | N = 300, bez szumu | N = 300, szum | N = 1000, bez szumu | N = 1000, szum |
|---|---|---|---|---|
| wielomian 2. stopnia (protokół) | 9/12 | 5/12 | 8/12 | **6/12** |
| wielomian 3. stopnia | 12/12 | 12/12 | 12/12 | 12/12 |
| pochodne modelu wieloliniowego z H1 | — | — | — | 12/12 |
| kontrola: pomieszane pary | — | 0/12 | — | 0/12 |

  - Wszystkie błędne pary to **ramię–łokieć (staw 1–2), nie nadgarstek**. Przewidywanie z H2 („błędy przy obrocie nadgarstka”) jest więc błędne.
  - Kryterium szczęki „|J| < 1% średniej” zawodzi z powodu obciążenia, także bez szumu: 0–4/12 przy wielomianach, 9/12 przy modelu wieloliniowym.

## 3.4 Drganie i demodulacja

Symulacja na dynamice MuJoCo z E27: 12 robotów, 3 pozy, 20 s przy 50 Hz, amplituda stawu 0,02 rad. Częstotliwości kanałów 0,5; 0,7; 1,1; 1,3; 1,7 i 1,9 Hz (szósty kanał dodałem sam).

- **Szum fazy:** wzór σ/(ε√(T/2)) jest poprawny, a liczby z dokumentu (0,007 rad, około 1 ms przy 1 Hz) się zgadzają. Uwaga: w mianowniku trzeba wziąć amplitudę **odpowiedzi**, która wynosi 0,014–0,019 rad, a nie amplitudę polecenia.
- **Opóźnienie własne serwa** (−arg H/ω bez zmiany ciała): 0,12; 0,11; 0,10; 0,10; 0,09; 0,09 s. Serwo nie jest czystym opóźnieniem: ma kp = 50, armaturę 0,1 i tarcie.
  - Pomiar bezwzględny daje około 0,4 + 0,1 s, a nie 0,4 s.
  - Ten błąd przekracza próg 0,05 s z H3. Trzeba mierzyć **różnicę** arg(H₁/H₀).
- **Zawijanie fazy (błąd protokołu H3).** Przy prawdziwym opóźnieniu transportowym 0,4 s:

| częstotliwość, Hz | 0,5 | 0,7 | 1,1 | 1,3 | 1,7 | 1,9 |
|---|---|---|---|---|---|---|
| zmierzona różnica opóźnienia, s | 0,396 | 0,399 | 0,400 | **−0,369** | **−0,188** | **−0,126** |

  - Dla f·τ > 0,5 cyklu faza się zawija. Liczby zgadzają się co do tysięcznej z teorią zawinięcia.
  - Kanały, którym protokół przydzieli 1,3 i 1,7 Hz, nie spełnią warunku „< 0,05 s” niezależnie od jakości metody.
  - Naprawa: częstotliwości < 1/(2·τ_max), albo dwie bliskie częstotliwości na kanał i nachylenie fazy.
  - Przy nieznanym znaku między poleceniem a enkoderem dochodzi niejednoznaczność π. W E27 jej nie ma, bo znak się skraca.
- **E27.2 a lock-in:**
  - `opoznienie` w E27 to przełączenie polecenia po 0,4 s wewnątrz interakcji trwającej 0,6 s, a nie opóźnienie transportowe. H3 wymaga nowej implementacji (FIFO; tak zrobiłem).
  - `wzmocnienie` mnoży odchylenie polecenia od środka zakresu, więc przesuwa też punkt pracy. Lock-in mierzy stosunek 0,78 (0,777–0,786) wobec 0,8. Błąd 2–3% wynika z tarcia przy mniejszej amplitudzie. Mieści się w 5%.
- **Masa +0,3 kg:** zmiana |H| ≤ 1,4% i fazy ≤ 0,03 rad (mediany), przy szumie fazy około 0,009 rad na pomiar. Część „masa ≥ 8/12” jest bardzo słaba. Moja ocena jest niższa niż 40% z dokumentu.

## 3.5 Skalibrowane zaskoczenie

- **Szum zespolony, σ² = E|ε|²:** P(S > 3) = 0,0497 wobec e⁻³ = 0,0498. POPRAWNE.
  - Gdy σ² oznacza wariancję **jednej składowej**, fałszywych alarmów jest 4,4 razy więcej (0,22).
- **3D (H4), S = |ε|²/(3σ²):** to χ²₃/3, nie Exp(1). P(S > 3) = 0,029 zamiast 0,05, a P(S > 4,6) = 0,0033 zamiast 0,01.
  - Gdy wariancja pochodzi z k = 30 sąsiadów zamiast być znana, P(S > 3) rośnie do 0,034.
- **CUSUM na (S − 1) bez dryfu** to błądzenie losowe. Przy progu 6 fałszywe alarmy zdarzają się w 20% przypadków w ciągu 25 kroków, 75% w ciągu 100 i ~100% w ciągu 400.
  - Potrzebny jest dryf k > 0, czyli S − 1 − k, oraz próg policzony dla konkretnego horyzontu, na przykład Monte Carlo z rozkładu zerowego.
  - Zwykły „próg z chi-kwadrat” nie wystarcza.

## Uwagi do protokołów H0–H3

- **H0:** oba kryteria spełnione (3.1: 3·10⁻¹² mm; 3.3: 12/12). Do protokołu trzeba dopisać założenie o skali kanału w radianach.
- **H1:** próba na ziarnach 900–911 wskazuje wynik zgodny z twierdzeniem: T3 29,7 mm > 9,8 mm, a T0 2,9 mm ≤ 1,5 × M4.
  - **Pomieszanie:** model wieloliniowy ma 729×3 parametrów, a łańcuch ~40. H1 nie odróżnia „więzów grupy” od „małej liczby parametrów”. Proponuję dodać ramię: pociąg tensorowy o wymiarze wiązania 4, bez więzów obrotu.
  - **Kontrola (b) jest pusta:** baza 2. stopnia (15 625 cech) daje T0 6,9 mm, czyli gorzej przez wariancję. Kontrola „nie poprawi o 10%” zawsze przejdzie. Lepiej sprawdzać resztę na danych bez szumu (B0, OLS).
  - λ = 0,01 we wszystkich 12 robotach. Siatkę warto zagęścić.
  - Regresja grzbietowa na ⊗φ to dokładnie regresja jądrowa z jądrem Πⱼ(1 + cos Δuⱼ). Tak ją policzyłem.
- **H2:**
  - Zamienić wielomian 2. stopnia na wielomian 3. stopnia (84 współczynniki) albo na pochodne modelu wieloliniowego. Inaczej H2 zostanie „odrzucone” przez estymator, a nie przez regułę.
  - Kryterium szczęki: test istotności J zamiast progu 1%.
  - Dopisać sposób rozwiązywania cykli. Użyłem liczby wygranych.
  - Przewidywanie o nadgarstku jest niezgodne z próbą: błędy dotyczą stawów 1–2.
- **H3:** wymaga nowego środowiska z prawdziwym opóźnieniem transportowym. Kryterium opóźnienia trzeba liczyć jako różnicę względem stanu bez zmiany. Częstotliwości muszą wykluczać zawinięcie. Część o masie raczej nie przejdzie.

## Pytanie 6: czy neuron fazowy (JFP) wnosi nową właściwość?

**Odpowiedź: matematycznie nie. Dla propriocepcji jest równoważny klasycznej reprezentacji sinusoidalnej z liniowym odczytem i regułą LMS. Własność ekstrapolacji, którą mu przypisano, należy do modelu łańcucha (POE = M4/M5), a jednostka skalarna nie umie jej wyrazić w 3D.**

1. **Stan i przewidywanie.** z_pred = z·exp(Σ(αⱼ + i·gⱼ)Δaⱼ) to w zmiennych (log|z|, θ) model liniowy względem poleceń. Na płaszczyźnie (Re z, Im z) to blok 2×2 obrotu ze skalowaniem, czyli jedna nieprzywiedlna reprezentacja torusa. Dokładnie tego używają Cohen i Welling 2014, Quessard 2020 i Keurti 2023. Reguła na gⱼ to LMS na błędzie fazy, czyli regresja prędkości fazy: oscylator sterowany prędkością w duchu Burgessa.
2. **Złożenie mnożące.** z_rodzic·z_lokalny = e^{i(θ₁+θ₂)}. Liczby zespolone są przemienne, więc sieć JFP z iloczynami i liniowymi odczytami daje **dokładnie wielomiany trygonometryczne** kątów. To ta sama klasa co ⊗φ z 3.1, jądro Π(1 + cos Δu). Dziedziczy więc złe uwarunkowanie z H1: 29,7 mm na T3 wobec 4,7 mm dla łańcucha.
3. **Gdzie siedzi ekstrapolacja.** Więz „krzywizna wynika z tego samego generatora co nachylenie” dotyczy 3×3 K i K² w SO(3)/SE(3), a nie liczby i z i² = −1. W JFP ten więz obowiązuje wewnątrz fazy jednostki, ale **odczyt położenia czubka W' jest wolny**, a właśnie tam leży źle uwarunkowane 3ⁿ współczynników.
   - Iloczyny fazorów z **rzeczywistymi** długościami członów (Σ lₖ Π e^{iθ}) wyrażają dokładnie łańcuch płaski, czyli przeguby równoległe. W SO-ARM/SO-101 to trzy pochylenia.
   - Podstawa (oś pionowa) i obrót nadgarstka już się w tym nie mieszczą bez macierzy.
   - Zrobienie tego porządnie wymaga generatorów macierzowych, a to jest `Lancuch` z E27 pod inną nazwą.
4. **Co jest tylko nazwą:**

| element JFP | klasyczny odpowiednik |
|---|---|
| pary kwadraturowe | filtry Gabora |
| drganie z demodulacją | identyfikacja częstotliwościowa, multisinus, extremum seeking |
| skalibrowane zaskoczenie | test NIS z filtru Kalmana, χ² |
| κ | R² regresji na własnych poleceniach, wykrywanie kontyngencji |
| gniazda kontekstu | MOSAIC |

5. **Co jest naprawdę inne, choć małe:**
   - **Uczona częstotliwość g.** Stałe cechy Fouriera zawodzą przy nieznanej skali kanału (kontrprzykład z 3.1), a jednostka z uczonym g może tę skalę wchłonąć. To jednak już istnieje jako uczone cechy Fouriera.
   - **Reguła 3.3** (kolejność z Hᵢⱼ wobec ωᵢ×Jⱼ). Jest poprawna, odporna przy dobrym estymatorze (12/12 z szumem, N = 300, wielomian 3. stopnia) i tańsza niż przegląd 120 permutacji w M5. To jednak **algorytm na wektorach 3D**, który nie potrzebuje neuronu fazowego. Jego wersja skalarna i hebbowska jest błędna z powodu symetrii Hᵢⱼ. Wzór ∂Jⱼ/∂qᵢ = ωᵢ×Jⱼ jest podręcznikowy. Nowe może być jedynie jego użycie do ustalania kolejności przegubów; tego nie sprawdzałem w literaturze.
   - **Teza „jeden typ jednostki dla propriocepcji, wzroku i napędu”** to hipoteza architektoniczna (H6), a nie właściwość matematyczna. Jej wartość rozstrzygnie dopiero E28.

Rekomendacja: w H1 i E28 traktować JFP jako cechy Fouriera z uczoną częstotliwością i odczytem LMS (bazę porównawczą), a nie jako nowy mechanizm. Do E28 przenieść regułę 3.3 z poprawionym estymatorem jako osobny, tani konkurent dla M5.
