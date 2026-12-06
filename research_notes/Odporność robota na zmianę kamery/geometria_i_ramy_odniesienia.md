# Geometria i ramy odniesienia: jak sprawić, żeby polityka robota nie psuła się po przestawieniu kamery

Notatki badawcze (stan literatury na grudzień 2026). Zakres: metody, w których to, co widzi polityka, z założenia albo dzięki treningowi nie zależy od tego, gdzie stoi kamera. Kontekst: w LIBERO-Plus OpenVLA spada z 76,5% do 1,1% po zmianie kamery. Pytanie projektu brzmi: które reprezentacje utrzymują co najmniej 30% (albo dużo więcej), dlaczego tak jest i ile to kosztuje (czujnik głębi, kalibracja, obliczenia).

Oznaczenia głębokości źródła:
- **[PEŁNY]**: przeczytany pełny tekst HTML z arXiv. Tabele wyciągał automatyczny ekstraktor, a rysunków bez liczb w tekście nie dało się odczytać.
- **[ABS]**: tylko streszczenie.
- **[SNIPPET]**: tylko fragment z wyszukiwarki, nieweryfikowany u źródła.

Strony cs.rochester.edu i webdocs.cs.ualberta.ca (Jägersand, klasyczny serwomechanizm wizyjny bez kalibracji) były zablokowane w sieci tej sesji. Dane o tych pracach pochodzą więc z fragmentów wyszukiwarki.

Słowniczek (każdy termin wyjaśniony raz):
- **Ekstrynsyki (extrinsics)**: położenie i obrót kamery względem robota.
- **Intrynsyki**: ogniskowa i środek obrazu kamery.
- **Kalibracja hand–eye**: wyznaczenie, gdzie jest kamera względem robota.
- **Chmura punktów**: zbiór punktów 3D z kamery głębi.
- **Rama bazy robota**: układ współrzędnych przyczepiony do podstawy robota.
- **Ekwiwariancja**: gdy wejście obrócimy lub przesuniemy, wyjście obraca się lub przesuwa tak samo.
- **Inwariancja**: wyjście się nie zmienia.
- **IBVS (image-based visual servoing)**: sterowanie, które zmniejsza błąd mierzony bezpośrednio w pikselach.
- **Jakobian obrazu**: macierz mówiąca, jak piksele cechy przesuwają się przy małym ruchu stawów.
- **Aktualizacja Broydena**: poprawka rzędu 1, która koryguje oszacowany jakobian po każdym ruchu, bez modelu kamery.

---

## 1. Chmury punktów i cechy 3D w ramie bazy robota (DP3, 3D Diffuser Actor, Act3D, PerAct, RVT/RVT-2, BridgeVLA, Adapt3R, GeoVLA, iDP3 itd.): eksperymenty z przesuniętą kamerą i co się dzieje przy złej kalibracji

### Rejestr zbiorczy (wszystkie kategorie, liczby pod zmianą kamery)

| Metoda (rok) | Reprezentacja / rama | Cena | Wynik po zmianie kamery (oryginał → po zmianie) | Źródło, głębokość |
|---|---|---|---|---|
| OpenVLA (2024) | RGB z kamery zewnętrznej | – | 76,5 → 1,1 (LIBERO-Plus, Tab. 1) | [PEŁNY] |
| OpenVLA-OFT | RGB zewnętrzna + nadgarstek | – | 97,1 → 59,7; bez nadgarstka (OFT_w) 95,3 → 16,8 | [PEŁNY] |
| π0 / π0-fast | RGB zewnętrzna + nadgarstek | – | 94,2 → 15,8 / 85,5 → 66,4 | [PEŁNY] |
| Act3D (2023) | chmura cech 3D, uwaga zależna od względnych pozycji | głębia, kalibracja | 98,1 → 74,2 (HiveFormer: → 20,4) | [PEŁNY] |
| PerAct / RVT / RVT-2 / BridgeVLA | woksele / wirtualne widoki / rzuty ortograficzne z chmury | głębia, kalibracja, 4 kamery | COLOSSEUM „Camera Pose”: 36,3 / 42,2 / 64,4 / 73,8 (2D R3M-MLP 0,8, MVP-MLP 2,6) | [PEŁNY] (BridgeVLA Tab. 2) |
| Adapt3R (2025) | cechy CLIP podniesione do 3D, rama bazy → rama chwytaka | głębia, kalibracja | LIBERO-90: 0,74–0,85 przy małym, średnim i dużym przesunięciu; real 85,0 → 79,4 | [PEŁNY] |
| DP3 (2024) | chmura punktów (z ekstrynsykami) | głębia, kalibracja, ręczny crop | LIBERO-90: 0,028–0,376; real: 3/3 widoki „lekko zmienione” | [PEŁNY] |
| 3D Diffuser Actor (2024) | cechy 2D podniesione do 3D | głębia, kalibracja | LIBERO-90: 0,186–0,226; real 91,1 → 35,6 | [PEŁNY] (z pracy Adapt3R) |
| iDP3 (2024) | chmura w ramie kamery (egocentryczna) | głębia, bez kalibracji | nowy widok: 9/10 i 9/10 (DP obrazowy 2/10 i 0/10) | [PEŁNY] |
| RISE (2024) | chmura w ramie kamery, akcje w ramie kamery | głębia | 90 → 50 (ACT 80 → 0, DP 70 → 0, Act3D 70 → 10) | [PEŁNY] |
| GeoVLA (2025) | chmura w ramie chwytaka | głębia, parametry kamery | 90 / 90 / 80 / 70 przy 0° / 15° / 30° / 45° (π0: 50 / 50 / 40 / 30; CogACT: 80 / 60 / 40 / 0) | [PEŁNY] |
| RoboUniView (2024) | jednolita reprezentacja 3D z parametrami kamery | kalibracja | CALVIN D→D_uc: 1. zadanie 0,956 (RoboFlamingo 0,808); średnia długość 3,483 vs 2,323 | [PEŁNY] |
| GeoAware-VLA (2025) | zamrożone cechy VGGT (geometria z samego RGB) | bez głębi i kalibracji | LIBERO, nowe widoki: 82,6 (BAKU-wersja) vs BAKU 37,9; OpenVLA-OFT 50,2 | [PEŁNY] |
| A_gp / VGP-study (09.2026) | obraz + kodowanie pozycji pikseli w ramie robota (4D RoPE) | głębia, kalibracja | szafka, losowa kamera: 64,4 (DP 33,2; DP3 43,9) | [PEŁNY] |
| Plücker (2025) | obraz + mapa promieni kamery | znane ekstrynsyki | Lift: ACT 33,6 → 60,6; DP 29,1 → 51,1; SmolVLA 19,6 → 54,4 | [PEŁNY] |
| GS-VLA (08.2026) | rerendering widoku testowego do kanonicznego (Gaussian splatting) | metryczna głębia, ekstrynsyki, 13 ms | π0.5 spatial 42,6 → 86,8; XVLA 1,4 → 81,0 | [PEŁNY] |
| AnyCamVLA (03.2026) | rerendering (LVSM) do widoku treningowego | ekstrynsyki, 36,6 ms, GPU | LIBERO śr. 94,5 (π0.5 69,9; OpenVLA-OFT 62,1) | [PEŁNY] |
| ViCoL (12.2026) | trening na „skutkach” niezależnych od widoku | RGB, model świata w treningu | RoboCasa Random-6D: π0 14,6 → 39,2; GR00T 47,4 → 60,3 | [PEŁNY] |
| Canonical Policy SO(2) (2025) | kanonizacja chmury (ekwiwariancja) | głębia | 15°: 4/10 i 6/10; 30°: 3/10 i 3/10 (wszystkie bazowe 0/10, także na widoku treningowym) | [PEŁNY] |

### Takeaway
Wyrażenie geometrii w ramie robota (chmura, woksele, rzuty z chmury) rzeczywiście utrzymuje wynik powyżej 30%, a często powyżej 60–80%, po zmianie kamery. Przykłady: Act3D 74,2%, BridgeVLA 73,8%, RVT-2 64,4%, Adapt3R 74–85%. Nie dzieje się to jednak automatycznie. DP3 i 3D Diffuser Actor w teście Adapt3R spadły do 3–38% i 19–23%, czyli o wyniku decydują szczegóły: cechy liczone per obraz, przycięcie, rama chwytaka, zasłanianie. Cena to kamera głębi i znane ekstrynsyki. Pomiary wrażliwości na złą kalibrację są nieliczne: tolerancja to około 1 cm i 1° (VGP) do 3 cm i 3° (GS-VLA). Przy 5 cm i 5° spadek wynosi już −23,8 pp.

### Cited Findings
- **LIBERO-Plus, Tab. 1 (wartości z tabeli):** OpenVLA 76,5 → 1,1 (Camera); OpenVLA-OFT 97,1 → 59,7; OpenVLA-OFT_w (tylko kamera zewnętrzna) 95,3 → 16,8; OpenVLA-OFT_m 97,6 → 57,9; π0 94,2 → 15,8; π0-fast 85,5 → 66,4; NORA 87,9 → 4,0; WorldVLA 79,1 → 0,3; UniVLA 95,2 → 4,3; RIPT-VLA 97,5 → 58,3. [PEŁNY] — [LIBERO-Plus](https://arxiv.org/html/2510.13626)
- **LIBERO-Plus, jak przesuwa kamerę (dodatek A.4):**
  - C1: odległość ×1,01–2,00 wzdłuż osi optycznej.
  - C2: ruch po sferze, azymut i elewacja w stożkach 15°–75°.
  - C3: obrót kamery w miejscu, yaw, pitch i roll o 2°–10°.

  Autorzy tłumaczą przewagę modeli z kamerą na nadgarstku (Finding 4) i różnorodnością danych treningowych. [PEŁNY] — [LIBERO-Plus](https://arxiv.org/html/2510.13626)
- **LIBERO-Plus, Tab. 2:** model autorów, dotrenowany na danych z kamerami przesuniętymi o 5° na sferze (ponad 20 000 trajektorii), osiąga na wymiarze Camera 92,8 wobec 55,6 dla bazowego OpenVLA-OFT_m. Uwaga na niespójność w pracy: tekst podaje przewagę „+37,2 nad następnym najlepszym”, ale najlepszy inny wynik w Tab. 2 to 56,4, więc przewaga wynosi 36,4. [PEŁNY] — [LIBERO-Plus](https://arxiv.org/html/2510.13626)
- **Adapt3R, metoda.** Cechy z CLIP ResNet są rzutowane do 3D z użyciem kalibracji, przenoszone do ramy bazy, a potem do ramy chwytaka (z propriocepcji). Do tego kodowanie Fourierowskie pozycji, przycięcie do stołu i 512 punktów. [PEŁNY] — [Adapt3R](https://arxiv.org/html/2503.04877)
- **Adapt3R, Tab. 9 (LIBERO-90, zmiana kamery zero-shot; przesunięcia small (0,0; +0,3; −0,1) m, medium (−0,2; +0,7; −0,2) m, large (−1,2; +1,0; −0,2) m, kamera skierowana na start chwytaka):**

  | Model | small | medium | large |
  |---|---|---|---|
  | DP + RGB | 0,133 | 0,058 | 0,042 |
  | DP + RGBD | 0,178 | 0,075 | 0,080 |
  | DP + DP3 | 0,179 | 0,174 | 0,028 |
  | 3D Diffuser Actor | 0,226 | 0,208 | 0,186 |
  | DP + Adapt3R | 0,740 | 0,798 | 0,791 |
  | BAKU + DP3 | 0,311 | 0,261 | 0,135 |
  | BAKU + Adapt3R | 0,847 | 0,829 | 0,829 |
  | ACT + Adapt3R | 0,787 | 0,706 | 0,749 |

  [PEŁNY] — [Adapt3R](https://arxiv.org/html/2503.04877)
- **Adapt3R, Tab. 3 (ablacja BAKU).** Pełny Adapt3R: 91,9 na oryginale; 84,7 / 82,9 / 82,9 przy obrocie kamery θ = 0,4 / 1,0 / 2,0 rad wokół pionowej osi. Usunięcie ramy chwytaka, cech obrazu albo kodowania pozycji obniża kolumny z widokami. [PEŁNY] — [Adapt3R](https://arxiv.org/html/2503.04877)
- **Adapt3R, robot rzeczywisty (średnie ukończenie, oryginał → nieznany widok):** RGB 72,2 → 27,8; DP3 13,9 → 8,3; 3D Diffuser Actor 91,1 → 35,6; Adapt3R 85,0 → 79,4. Ograniczenia według autorów: zależność od głębi i macierzy kalibracji, które bywają „missing or inaccurate” w dużych zbiorach, oraz porażki głębi na obiektach odbijających i przezroczystych. Ilościowego badania błędu kalibracji brak. [PEŁNY] — [Adapt3R](https://arxiv.org/html/2503.04877)
- **COLOSSEUM (2024).** Autorzy piszą, że modele 3D (RVT, PerAct) są „robust to changes in Camera_Pose, because they do not directly learn on captured view”: PerAct buduje woksele, a RVT renderuje nowe widoki z chmury. Dla modeli 2D (R3M-MLP, MVP-MLP) pozycja kamery jest jednym z najsilniejszych czynników. Zakres perturbacji: pozycje i kąty Eulera trzech kamer, zakresy ±0,1 i ±0,05, jednostki niepodane. Korelacja sim–real dla Camera_Pose: 0,46 ≤ R² ≤ 0,52. [PEŁNY, rysunek 5 nieczytelny] — [COLOSSEUM](https://arxiv.org/html/2402.08191)
- **BridgeVLA, Tab. 2 (COLOSSEUM, kolumna Camera Pose, %):** R3M-MLP 0,8; MVP-MLP 2,6; PerAct 36,3; RVT 42,2; RVT-2 64,4 ± 0,5; BridgeVLA 73,8 ± 0,3.
  - Wejście BridgeVLA to trzy rzuty ortograficzne (góra, przód, prawo) z chmury złożonej z 4 skalibrowanych kamer RGB-D.
  - Eksperymentów real z przesuniętą kamerą brak: kamera stała na statywie.

  [PEŁNY] — [BridgeVLA](https://arxiv.org/html/2506.07961)
- **Act3D (2023, starszy wynik).** Test „Generalization across camera viewpoints”: trening na standardowych kamerach, zmiana tylko w teście, 5 zadań single-task. Act3D 74,2% (spadek względny 24%, z 98,1%) wobec HiveFormer 20,4% (spadek 77%). Nowe pozycje kamer nie są opisane. Absolutne pozycje 3D nie są używane, uwaga zależy tylko od względnych pozycji cech. Kalibracja w realu: easy_handeye. [PEŁNY] — [Act3D](https://arxiv.org/html/2306.17817)
- **GROOT (CoRL 2023, starszy).** Streszczenie mówi o doskonałej generalizacji przy „camera viewpoint shifts”, ale nie podaje liczb. [ABS] — [GROOT](https://arxiv.org/abs/2310.14386)
- **RoboUniView (2024), Tab. 2, CALVIN D → D_uc (zmienione parametry kamery):**
  - RoboUniView: 0,956 / 0,825 / 0,681 / 0,561 / 0,460, średnia długość 3,483 (bez zmiany 3,491).
  - RoboFlamingo: 0,808 / 0,602 / 0,427 / 0,283 / 0,203, średnio 2,323 (bez zmiany 2,968).
  - Metoda potrzebuje parametrów kamery; limitations: „relies on precise camera calibration”.

  [PEŁNY] — [RoboUniView](https://arxiv.org/html/2406.18977)
- **RISE (2024), Tab. VI (Collect Pens, 10 prób, nowy widok kamery):** ACT 80 → 0; DP 70 → 0; Act3D 70 → 10; RISE 90 → 50. Chmura i akcje są w ramie kamery, odległości przesunięcia nie podano. [PEŁNY] — [RISE](https://arxiv.org/html/2404.12281)
- **DP3 (2024), Tab. XII (Roll-Up, po 1 próbie na widok):** DP3 ✓✓✓, Diffusion Policy (obraz) ✗✗✗, DP (głębia) ✗✗✗.
  - Autorzy przyznają, że widoki były tylko „altered slightly”, a większe zmiany „might be hard to handle”.
  - Przy teście chmury przekształcano ręcznie i dopasowywano crop („precise transformation is not required”).
  - Usunięcie cropu obniża średni wynik z 78,3 do 45,3.

  [PEŁNY] — [DP3](https://arxiv.org/html/2403.03954)
- **iDP3 (2024), Tab. IV „New View” (10 prób):**
  - Pick&Place: DP(R3M) 2/10, iDP3 9/10. Pour: 0/10 vs 9/10.
  - iDP3 trzyma chmurę w ramie kamery, „directly”, bez kalibracji i segmentacji. DP3 w ramie świata wymaga kalibracji.
  - Autorzy: reprezentacje są „surprisingly view-invariant”, choć „did not incorporate specific designs for equivariance or invariance”. Wielkość zmiany widoku nie jest podana.

  [PEŁNY] — [iDP3](https://arxiv.org/html/2410.10803)
- **GeoVLA (2025), Tab. 7 (Stack Block, real):** π0: 50 / 50 / 40 / 30; CogACT: 80 / 60 / 40 / 0; GeoVLA: 90 / 90 / 80 / 70 dla widoku bazowego, 15°, 30° i 45°. Chmura w ramie chwytaka. Sposób fizycznego przesunięcia kamery nie jest opisany. [PEŁNY] — [GeoVLA](https://arxiv.org/html/2508.09071v2)
- **Studium VGP / A_gp (CMU, 26.09.2026), Tab. IV:** DP3 (chmura obiektu w ramie bazy, z prawdziwą segmentacją) 50,9 przy stałej kamerze i 43,9 przy losowej; A_gp (obraz + 4D RoPE w ramie robota) 69,1 i 64,4.
  - Tab. II: Diffusion Policy 56,1 → 33,2 (szafka); globalna kompresja (spatial softmax) 55,2 → 33,4; kodowanie sinusoidalne w obrazie 59,1 → 39,5.
  - Wniosek autorów: liczy się, gdzie leżą piksele względem robota, a nie, gdzie jest kamera.

  [PEŁNY] — [VGP study](https://arxiv.org/html/2609.32762)
- **Studium VGP, kalibracja.** Polityka trenowana bez szumu kalibracji jest odporna na błąd rzędu oczekiwanego w realu (około 1 cm i 1°). Pogarsza się, gdy rośnie szum głębi. Krzywe są tylko na rysunku. [PEŁNY] — [VGP study](https://arxiv.org/html/2609.32762)
- **GS-VLA (08.2026), wrażliwość na kalibrację.** Tolerancja na szum ekstrynsyk około 3 cm i 3°. Przy 5 cm i 5° libero_10 spada o 23,8 pp, a długie zadania są najwrażliwsze. Błąd intrynsyk szkodzi mniej (do 2,8 pp). [PEŁNY] — [GS-VLA](https://arxiv.org/html/2608.19066v1)
- **VersaCamVLA (10.2026; polityka warunkowana ekstrynsykami, RoboTwin 2.0).** Szum σt = 20 mm, σr = 2° obniża średni wynik z 52,56% do 52,13%. Przy σt = 50 mm, σr = 5° zostaje 50,38%. [SNIPPET] — [VersaCamVLA](https://arxiv.org/pdf/2610.12451)
- **DexArt (2023, starszy).** Polityka PointNet na chmurze wykazuje „great robustness against viewpoint change” przy azymucie −60°…60° i kącie biegunowym −20°…20° (35 pozycji tylko w teście). ResNet-18 (R3M) „suffers dramatically”. Liczby są tylko na rysunku 9. [PEŁNY, bez liczb] — [DexArt](https://arxiv.org/html/2305.05706)

### Inferences
- „Rama bazy” usuwa kamerę z wejścia tylko wtedy, gdy cechy też są niezależne od widoku. 3D Diffuser Actor i DP3 mają rzuty do ramy bazy, a mimo to w teście Adapt3R spadły do około 20% i 3–38%. Adapt3R (to samo podniesienie do 3D, ale rama chwytaka, mocny crop, losowanie punktów po cechach) trzyma 74–85%.
- Wniosek praktyczny: po zmianie kamery zostają dwie rzeczy, których rama nie usuwa. Pierwsza to inne zasłonięcia i inna gęstość punktów, druga to cechy obrazu liczone w pikselach nowego widoku. Adapt3R i A_gp walczą z nimi przez rzadszą, mocniej przyciętą reprezentację i kodowanie pozycji w ramie robota. To moja interpretacja: autorzy Adapt3R pokazują ablacje, ale nie rozkładają spadku 3DDA na przyczyny.
- Wysokie wyniki bez kalibracji (iDP3, RISE) to chmury w ramie kamery. Zmiana kamery jest dla nich sztywnym przekształceniem całej chmury, więc odporność musi pochodzić z generalizacji sieci, a nie z konstrukcji. Zgadza się to z tym, że testowane zmiany były „minor/large”, bez liczb, i tylko 10 prób na warunek.
- Pierwsza odpowiedź na „dlaczego ≥30%” brzmi: kamera na nadgarstku. OpenVLA-OFT ma 59,7, a bez nadgarstka 16,8. Widok z nadgarstka nie zmienia się, gdy przestawiamy kamerę zewnętrzną. To tani, czysto „ramowy” trik: kamera jest w ramie chwytaka.
- Dziwna para π0 (15,8) i π0-fast (66,4) przy tych samych danych sugeruje, że w VLA o odporności decyduje też sposób kodowania akcji i obrazu, a nie tylko geometria. Nie znalazłem wyjaśnienia w tekście.

### Gaps
- PerAct, GNFactor, SPA, 3D-VLA, PointVLA: nie znalazłem w tej sesji własnych eksperymentów z przesuniętą kamerą w teście; pełnych tekstów nie sprawdzałem (NIE ZNALAZŁEM). PerAct ma liczby tylko pośrednio przez COLOSSEUM.
- Per-zadaniowe tabele kamer w dodatku COLOSSEUM (Tab. IV–VII) wyglądały na przesunięte kolumnami przy ekstrakcji (np. MVP lepszy od PerAct, RVT prawie wszędzie 0), więc ich nie używam. Rysunek 5 (procentowa zmiana) jest nieczytelny.
- Ilościowa krzywa „wynik vs błąd ekstrynsyk” dla klasycznych polityk na chmurach (DP3, 3DDA, PerAct, RVT): NIE ZNALAZŁEM. Są tylko VGP (około 1 cm i 1°, rysunek), GS-VLA (3 cm i 3°, 5 cm i 5°), VersaCamVLA [SNIPPET] i DP3 (jakościowo: „precise transformation not required”).
- Nieznane ekstrynsyki w teście, czyli kalibracja nieznana, a nie tylko błędna: żadna z polityk w ramie bazy nie ma takiego testu (NIE ZNALAZŁEM). Rozwiązania pośrednie: rama kamery (iDP3, RISE) albo cechy z VGGT bez kalibracji (GeoAware).
- GROOT: brak liczb (mam tylko streszczenie).

---

## 2. Kanonizacja: przerenderowanie lub przeprojektowanie widoku testowego do widoku treningowego (głębia + ekstrynsyki → wirtualna kamera), wirtualne widoki RVT, rzuty ortograficzne

### Takeaway
Rerendering widoku testowego do kamery treningowej to dziś (2026) najmocniejsza metoda „plug-and-play” dla zamrożonych VLA. AnyCamVLA osiąga średnio 94,5% na LIBERO przy perturbacjach do 15 cm i 60°, a GS-VLA podnosi π0.5 z 42,6 do 86,8 (spatial). Ceną są znane ekstrynsyki, metryczna głębia (GS-VLA) lub kilka widoków (LVSM) oraz 13–37 ms GPU na klatkę. Najtańsza wersja, czyli rzut z głębią bez sieci, daje dużą część zysku: w ablacji AnyCamVLA 81,1 wobec 49,0 bez adaptacji. Homografia (płaskie przekształcenie obrazu) jest bezużyteczna w scenie 3D: 31,7.

### Cited Findings
- **AnyCamVLA (Heo i in., 03.2026).** Feed-forward LVSM (171M parametrów) syntetyzuje obraz z kamery treningowej z obrazów z kamery testowej. Wymaga znanych parametrów obu kamer we wspólnej ramie: kalibracja raz przy ustawieniu, ArUco dla kamery ręcznej. Czas 36,55 ms na 2 widoki 256×256 (RTX 4090), polityka działa z częstotliwością 10 Hz. Perturbacje do 15 cm i 60°. [PEŁNY] — [AnyCamVLA](https://arxiv.org/html/2603.05868)
- **AnyCamVLA, Tab. I (LIBERO, kamera agenta, wszystkie zestawy; small / medium / large / średnio):**

  | Model | small | medium | large | średnio |
  |---|---|---|---|---|
  | OpenVLA-OFT | 85,2 | 54,9 | 46,2 | 62,1 |
  | π0.5 | 92,4 | 72,2 | 45,0 | 69,9 |
  | π0.5* (augmentacja) | 87,6 | 87,9 | 86,2 | 87,2 |
  | GeoAwareVLA | 87,1 | 87,2 | 84,0 | 86,1 |
  | Ours-π | 96,4 | 94,8 | 92,5 | 94,5 |

  [PEŁNY] — [AnyCamVLA](https://arxiv.org/html/2603.05868)
- **AnyCamVLA, Tab. III (ablacja, LIBERO-Long; średni sukces / PSNR):** brak adaptacji 49,0 / 13,64; homografia 31,7 / 14,72; rzut z głębią 81,1 / 18,27; LVSM bez dotrenowania 33,2 / 16,54; pełny 88,6 / 23,20. [PEŁNY] — [AnyCamVLA](https://arxiv.org/html/2603.05868)
- **AnyCamVLA, Tab. II (kamera na nadgarstku, LIBERO-Long; średnio):** π0.5 28,6; π0.5* 83,1; GeoAwareVLA 5,2; Ours-π 88,6. Cechy geometryczne (GeoAware) nie chronią więc przed ruchem kamery nadgarstkowej. [PEŁNY] — [AnyCamVLA](https://arxiv.org/html/2603.05868)
- **GS-VLA (Park i Kim, 19.08.2026).** Jeden obraz RGB i metryczna głębia; każdy piksel kotwiczy gaussian; U-Net około 4M parametrów (w jednym miejscu pracy błędnie „44M”); render w pozie kanonicznej. 13 ms na klatkę (A5000).
  - Przy εt = 100 cm (bez kanonizacji → forward-warp → GS-VLA): XVLA spatial 1,4 → 19,7 → 81,0; OpenVLA-OFT object 19,8 → 30,5 → 81,6; π0.5 spatial 42,6 → 56,5 → 86,8; π0.5 libero_10 9,3 → 22,9 → 72,1; π0.5 goal 66,3 → 72,4 → 92,2.
  - Głębia z DepthAnything V2 bez dotrenowania daje tylko 44,5%, po dotrenowaniu 71,7%.
  - Przy 200 cm: 78,5% (spatial) i 52,9% (libero_10).
  - Zysk maleje z obrotem: +42,2 pp przy 10° yaw i +21,0 pp przy 20°.
  - Tylko symulacja.

  [PEŁNY] — [GS-VLA](https://arxiv.org/html/2608.19066v1)
- **Niezależne porównanie w ViCoL (12.2026; RoboCasa, 24 zadania, 720 epizodów na warunek, losowy offset 6-DoF kamer zewnętrznych):** GR00T N1.6 70,1 → 47,4; GR00T + AnyCamVLA (rerendering) 66,8 → 53,8; GR00T + Spatial Forcing 68,7 → 49,2; GR00T + ViCoL 71,1 → 60,3. W cudzym benchmarku z dużymi offsetami rerendering daje więc tylko około +6,4 pp. [PEŁNY] — [ViCoL](https://arxiv.org/html/2612.05956)
- **Kanoniczne widoki jako wejście uczone (studium VGP), Tab. I:** „Canonical Views” 59,1 / 52,8 (szafka stała / losowa), średnio 48,9; Plücker 43,4; A_gp 63,5. Na widokach spoza rozkładu (Tab. III): Canonical Views 45,6, Plücker 29,8, A_gp 51,4. [PEŁNY] — [VGP study](https://arxiv.org/html/2609.32762)
- **OG-VLA (2025).** Chmura z wszystkich kamer (RGB, głębia, poza, intrynsyki) jest renderowana przez 4 stałe kamery ortograficzne, „independent of the input camera poses”. Brak ilościowej ablacji samej kamery: COLOSSEUM jest raportowany tylko na zestawie „all perturbation” (10,5% absolutnie, +45,8% względnie). [PEŁNY] — [OG-VLA](https://arxiv.org/html/2506.01196v2)
- **RVT / RVT-2 / BridgeVLA.** Wirtualne widoki lub rzuty z chmury w ramie robota dają COLOSSEUM Camera Pose 42,2 / 64,4 / 73,8 (por. sekcja 1). [PEŁNY] — [BridgeVLA](https://arxiv.org/html/2506.07961), [COLOSSEUM](https://arxiv.org/html/2402.08191)
- **ATK (2025), kanonizacja na poziomie punktów kluczowych.** Odpowiadające punkty 2D znajduje się w nowym widoku i „project[s] back into the original camera frame”. Wymaga znanych ekstrynsyk obu kamer (ArUco; jako alternatywę autorzy wskazują CtRNet). Liczb pod zmianą widoku brak, a autorzy przyznają, że punkty 2D czynią politykę „sensitive to camera perspective changes”. [PEŁNY] — [ATK](https://arxiv.org/html/2506.13867)

### Inferences
- W scenie 3D homografia przegrywa nawet z brakiem adaptacji (31,7 vs 49,0), a prosty rzut z głębią wygrywa (81,1). W płaskiej scenie, takiej jak 2-członowe ramię w projekcie oglądane z góry, homografia byłaby dokładna. Test na płaskim ramieniu przeszacuje więc wartość tanich metod 2D. Prawdziwy sprawdzian wymaga sceny 3D, np. SO-100.
- Forward-warp (rzut piksel po pikselu z głębią) daje w GS-VLA mniejszy zysk niż w ablacji AnyCamVLA (np. π0.5 spatial 42,6 → 56,5, ale w AnyCamVLA 49,0 → 81,1). Prawdopodobna przyczyna to różne implementacje: dziury, wypełnianie, rozmiar zmian. Wniosek: „rzut z głębią” to rodzina metod o rozrzucie wyników 15–30 pp.
- Kanonizacja przenosi koszt z treningu na wdrożenie: zero nowych prób robota, ale potrzeba znanych ekstrynsyk. W kategoriach projektu (próby do kryterium po zmianie) to 0 prób, jeśli poza nowej kamery jest znana. Jeśli trzeba ją wyznaczyć, koszt to ruchy kalibracyjne (sekcja 5).

### Gaps
- Rerendering przy nieznanych ekstrynsykach, np. z pozą kamery estymowaną z obrazu robota i jej błędem przeniesionym na wynik: NIE ZNALAZŁEM.
- Liczbowe wyniki kanonizacji na LIBERO-Plus (dokładnie ten benchmark z pytania): NIE ZNALAZŁEM. GS-VLA i AnyCamVLA mają własne randomizacje, a AnyCamVLA używa LIBERO-Plus tylko jako źródła tekstur.
- RVT/RVT-2 przy celowo złej kalibracji: NIE ZNALAZŁEM.

---

## 3. Ekwiwariancja (EquiBot, Equivariant Diffusion Policy, ET-SEED, Canonical Policy, Pix2Act): czy pomaga na ruch kamery, czy tylko na pozę obiektu?

### Takeaway
Większość prac o ekwiwariancji testuje tylko zmianę pozy, skali i położenia obiektów, nie kamery. EquiBot wprost pisze, że może zawieść, gdy „camera angle changes dramatically”. Ruch kamery jest równoważny odwrotnemu sztywnemu ruchowi sceny tylko wtedy, gdy wejście jest w ramie kamery i cała scena się przesuwa (Canonical Policy formułuje to wprost). Wtedy ekwiwariancja może pomóc, ale nie naprawia zasłonięć ani nowych, niewidzianych fragmentów. Jedyne liczby z prawdziwą kamerą: Canonical Policy SO(2) 4/10 i 6/10 przy 15° oraz 3/10 i 3/10 przy 30°, przy bazach 0/10 nawet na widoku treningowym, czyli to słaby dowód. Pix2Act (augmentacja ekwiwariantna w obrazie) jest jakościowo „niewzruszony” przez losowe przesunięcia kamery, ale nie podaje liczb.

### Cited Findings
- **EquiBot (2024).** Ekwiwariancja SIM(3): środek i skala są kanonizowane przed dyfuzją, obrót obsługują Vector Neurons. Wszystkie testy OOD to obrót, skala i pozycja obiektów lub sceny, bez kamery. W limitations: „might also fail when the scene is partially occluded or the camera angle changes dramatically”. Rama chmury nie jest nazwana. [PEŁNY] — [EquiBot](https://arxiv.org/html/2407.01479)
- **Canonical Policy (2025).**
  - Chmura jest centrowana, sieć SO(3)-ekwiwariantna (Vector Neurons) wyznacza obrót, a wejście przechodzi do ramy kanonicznej. Wariant SO(2) zachowuje tylko kąt wokół osi z.
  - Autorzy: zmiana kamery jest „theoretically equivalent to an inverse transformation of the scene”.
  - Real (UR5, Shoe Alignment, 10 prób; widoki: treningowy, około 15°, około 30°): CP-SO2 4/10 i 6/10 → 4/10 i 6/10 → 3/10 i 3/10. ACT, DP, EquiDiff i DP3 mają 0/10 we wszystkich trzech, także na widoku treningowym.
  - Przy 30° autorzy wskazują na „significant occlusion, previously unseen regions”.

  [PEŁNY] — [Canonical Policy](https://arxiv.org/html/2505.18474)
- **Pix2Act (Huang, …, Wang, Walters, Platt; 13.07.2026).** Akcje są 2D-trajektoriami punktów chwytaka w dwóch kamerach na nadgarstku. 3D odtwarza się triangulacją, co wymaga skalibrowanej pary kamer. Augmentacja ekwiwariantna: obrót ±30° i przesunięcie ±h/8 każdego obrazu razem z trajektoriami; kamera agenta augmentowana osobno, „encourages invariance”. W teście z losowo przesuniętą kamerą agenta Pix2Act jest „unaffected”, a DP nie kończy zadań. Liczb brak. MimicGen (Tab. 1): Pix2Act 75,2% wobec EquiDiff-Voxel 63,1%, EquiDiff-Img 53,6%, DP 28,3%, DP3 21,8%. [PEŁNY] — [Pix2Act](https://arxiv.org/html/2607.11167)
- **Fragment z wyszukiwarki o Canonical Policy:** SO(2) „kept 40–60% success when camera viewpoints shifted by 15° and 30°, while baselines failed completely”. Pełny tekst (wyżej) pokazuje 30–60%, czyli 3/10 przy 30°, więc fragment jest nieco zawyżony. [SNIPPET] skorygowany przez [PEŁNY] — [Canonical Policy](https://arxiv.org/html/2505.18474)

### Inferences
- **Precyzyjnie, dlaczego ekwiwariancja zwykle nie pomaga na kamerę.** Jeśli chmura jest w ramie bazy i kalibracja jest poprawna, ruch kamery nie przesuwa sceny. Zmienia się tylko to, co widać (zasłonięcia, gęstość). Ekwiwariancja wobec ruchów sceny nie ma tu czego naprawiać. Jeśli chmura jest w ramie kamery, ruch kamery to sztywne przekształcenie całej sceny razem z robotem. Polityka SE(3)-ekwiwariantna dałaby wtedy poprawną akcję w ramie kamery, ale żeby ją wykonać, trzeba znać ekstrynsyki albo wyrażać akcję względem widocznego chwytaka, czyli relatywnie.
- **Mapowanie na przypadki.** SO(2)-ekwiwariancja, czyli obrót wokół pionu, odpowiada kamerze obracanej wokół pionowej osi przy stałej wysokości (jak Canonical Policy i Adapt3R θ). Nie obejmuje pochylenia kamery (tilt): to obrót poza płaszczyzną, który SO(2) obsługuje tylko częściowo. To interpretacja zgodna z wypowiedziami autorów, nie ich test.
- Dla kamery z góry nad płaskim ramieniem obrót kamery wokół osi optycznej to obrót obrazu. SO(2)-ekwiwariantny CNN albo augmentacja obrotem (styl Pix2Act) powinna go wchłonąć „za darmo”. To tani test w symulacji projektu.

### Gaps
- Equivariant Diffusion Policy (EquiDiff, 2024) i ET-SEED: nie znalazłem eksperymentów z przesuwaną kamerą (NIE ZNALAZŁEM; pełnych tekstów w tej sesji nie czytałem). W Canonical Policy EquiDiff ma 0/10 przy każdym widoku, ale także na treningowym, więc nic to nie mówi o kamerze.
- Liczby Pix2Act pod perturbacją kamery: tylko jakościowe (NIE ZNALAZŁEM liczb).
- Wariant SE(3) Canonical Policy pod zmianą kamery: niezaraportowany.

---

## 4. Reprezentacje względne i obrazowe: IBVS, serwomechanizm bez kalibracji z jakobianem estymowanym online (Broyden), polityki na punktach kluczowych i trajektoriach punktów (ATM, Track2Act, ReKep, KETO), ramy względem obiektu i chwytaka

### Takeaway
Klasyczny IBVS bez kalibracji z założenia nie potrzebuje modelu kamery ani robota. Jakobian obrazu inicjuje się kilkoma małymi ruchami próbnymi, po jednym na staw (np. 3 ruchy dla 3 stawów), i potem poprawia aktualizacją Broydena przy każdym kroku. Po przestawieniu kamery wystarczy ponownie oszacować jakobian, czyli kilka ruchów. Musi być jednak spełniony warunek, że cel jest opisany relacją widocznych cech (chwytak przy obiekcie), a nie obrazem celu zrobionym ze starego miejsca. Twardych liczb „ile kroków do ponownej zbieżności po ruchu kamery” w źródłach dostępnych w tej sesji nie znalazłem. Współczesne polityki na punktach 2D (ATK) są wrażliwe na perspektywę i ratują się reprojekcją ze znanymi ekstrynsykami. Dla ATM, Track2Act, ReKep i KETO nie znalazłem testów ze zmianą kamery. Najmocniejszy dowód „względnej” reprezentacji to kamera na nadgarstku i rama chwytaka: OpenVLA-OFT 59,7 vs 16,8 bez nadgarstka, Adapt3R z ramą chwytaka, GeoVLA w ramie chwytaka.

### Cited Findings
- **Jägersand, Fuentes, Nelson, ICRA 1997 (starszy).** Ocena serwomechanizmu bez kalibracji, adaptacyjnego i nieadaptacyjnego, w 3, 6 i 12 stopniach swobody (DOF). Jakobian estymowany online, bez wiedzy a priori, podczas wykonywania zadania 3-DOF. Dla 6 i więcej DOF pomagała zgrubna estymata początkowa. Pod sterowaniem wizyjnym PUMA 762 osiągała pozycjonowanie do 5× dokładniejsze niż pod sterowaniem stawowym, ręka Utah/MIT około 2× lepiej. Więcej śledzonych cech zmniejszało błędy i pozwalało wykrywać odstające cechy i częściowe zasłonięcia. [SNIPPET, abstrakt przez wyszukiwarkę] — [Jägersand 1997](https://www.cs.rochester.edu/users/faculty/nelson/pubs/abstracts/1997_icra_servo.html)
- **Hosoda i Asada, IROS 1994 (starszy).** Estymator jakobianu online, który „needs no prior knowledge” kinematyki ani parametrów kamery i ogniw; zbieżność dowodzona przez Lapunowa. Rozbieżność źródeł: praca z Sabanci opisuje go jako rozszerzone najmniejsze kwadraty z wykładniczym ważeniem, a Broydena przypisuje Jägersandowi. DIJE (2025) cytuje Hosodę dla „Broyden updating” i pokazuje, że jego reguła jest szczególnym przypadkiem filtru Kalmana. [SNIPPET] — [bibbase Hosoda & Asada](https://bibbase.org/network/publication/hosoda-asada-versatilevisualservoingwithoutknowledgeoftruejacobian-1994); [Sabanci](https://research.sabanciuniv.edu/5635/1/TD-012599.pdf); [DIJE](https://arxiv.org/html/2507.00446)
- **Inicjalizacja jakobianu.**
  - Piepmeier i in. („Uncalibrated Dynamic Visual Servoing”): jakobian początkowy z trzech ruchów początkowych, po jednym na każdy z trzech stawów.
  - Musić i in. 2014: małe znane przyrosty jednego stawu przy unieruchomionych pozostałych; pełny jakobian raz na początku, potem korekty rzędu 1. Błąd inicjalizacji może zdestabilizować serwomechanizm niezależnie od metody.

  [SNIPPET] — [Piepmeier](https://www.researchgate.net/publication/3299424_Uncalibrated_Dynamic_Visual_Servoing); [Musić i in. 2014](https://journals.sagepub.com/doi/10.5772/58822)
- **DIJE (2025).** Gęsty jakobian 2×Nj na każdy piksel, z przepływu optycznego (Farnebäck) i prędkości stawów, filtr Kalmana z diagonalną kowariancją. J₀ = 0, kontrola co 0,7 s, 30 fps. Kamera była ręcznie celowana przed każdym eksperymentem. Brak testu przestawienia kamery, brak liczby ruchów do zbieżności („quickly learn”). Autorzy zauważają, że wiele metod UVS (serwomechanizm bez kalibracji, Uncalibrated Visual Servoing) zakłada, że kontrolowany punkt jest znany z góry, np. dzięki markerom. [PEŁNY] — [DIJE](https://arxiv.org/html/2507.00446)
- **ATK (2025).** Polityka na wybranych punktach kluczowych 2D. W realu (Tab. 3, bez zmian widoku) ATK 0,64 wobec 0,04 (RGB), 0,04 (głębia) i 0,02 (chmura). Pod zmianą widoku brak liczb, a autorzy piszą, że 2D-punkty czynią politykę „sensitive to camera perspective changes” (rozwiązanie: reprojekcja ze znanymi ekstrynsykami). [PEŁNY] — [ATK](https://arxiv.org/html/2506.13867)
- **Rama nadgarstka lub chwytaka, LIBERO-Plus.** Zasłonięcie widoku zewnętrznego przy zachowanym nadgarstku („3rd-black”) zostawia niektórym modelom 43,6 / 43,0 / 67,3 (modele nienazwane). Autorzy: widok z nadgarstka daje „stable close-range geometric and contact cues”. [PEŁNY] — [LIBERO-Plus](https://arxiv.org/html/2510.13626)
- **Pix2Act (2026).** Akcje w przestrzeni obrazu kamer na nadgarstku, opisane jako „Image-space”, plus augmentacja: jakościowo odporne na losowe przestawienie kamery agenta (por. sekcja 3). [PEŁNY] — [Pix2Act](https://arxiv.org/html/2607.11167)

### Inferences
- **Koszt klasycznego UVS po zmianie kamery** to w najprostszym przypadku n ruchów próbnych, po jednym na staw (dla 2-członowego ramienia: 2). Do tego kilka do kilkunastu kroków Broydena, ale ta druga liczba nie jest potwierdzona w źródłach. To rząd wielkości mniej niż ponowny trening polityki obrazowej. W kategoriach projektu („próby do kryterium”) UVS powinien dojść do kryterium w pierwszej próbie po zmianie, jeśli cel jest relacją cech. To hipoteza do zmierzenia, nie wynik z literatury.
- **Warunek krytyczny:** cel w IBVS musi być niezmienniczy względem kamery. Przykład: „punkt chwytaka pokrywa się w obrazie z punktem celu”, co przy dwóch kamerach oznacza też zbieżność w 3D. Obraz celu nagrany z poprzedniego miejsca kamery jest po ruchu kamery błędny. Teoria takich zadań: Hager, Dodds i in., zadania „decydowalne” bez kalibracji. Nie sprawdziłem jej w tej sesji, patrz Gaps.
- Współczesne polityki na trajektoriach punktów (ATM, Track2Act) przewidują ruch punktów w obrazie, więc dziedziczą zależność od kamery. Bez reprojekcji albo podniesienia do 3D nie ma powodu, by były odporne. To wniosek z konstrukcji; testów nie znalazłem.

### Gaps
- ATM, Track2Act, ReKep, KETO: eksperymenty ze zmianą kamery w teście: NIE ZNALAZŁEM. Wyszukiwanie nie zwróciło tych prac w kontekście widoku. ReKep wyraża punkty w 3D z kalibrowanych kamer, ale nie sprawdziłem tego w pełnym tekście.
- Klasyczne liczby: ile iteracji Broydena do ponownej zbieżności po przestawieniu kamery w trakcie zadania. NIE ZNALAZŁEM (strony Jägersanda i UAlberta były zablokowane w sieci sesji). Samouczki Chaumette i Hutchinson (2006/2007, część II o estymacji jakobianu) też nie zostały otwarte.
- Hager, Dodds, Morse, Hespanha (1999), specyfikacja zadań dla koordynacji ręka–oko bez kalibracji: NIE SPRAWDZIŁEM w tej sesji. To kluczowe źródło dla pytania, „który cel jest niezmienniczy względem kamery”.

---

## 5. Metody bez znajomości pozy kamery: samokalibracja hand–eye z ruchu robota (ile ruchów i obrazów) oraz wyuczona estymacja pozy kamery z obrazu robota (DREAM, RoboPose, CtRNet i następcy): dokładność i szybkość

### Takeaway
Teoretyczne minimum kalibracji hand–eye to 2 ruchy, czyli 3 pozy, o nierównoległych osiach obrotu (Tsai i Lenz 1989, Shiu i Ahmad 1989). W praktyce używa się więcej, i to możliwie dużych, ruchów z optymalizacją nieliniową. Da się to zrobić bez tablicy kalibracyjnej, ze struktury z ruchu (Andreff i in. 2001). Wyuczone metody „z obrazu robota” działają w jednym przebiegu sieci: około 44 ms (22,6 FPS) dla metody holistycznej i 30 Hz dla CtRNet, wobec 570,8 ms (1,8 FPS) dla RoboPose. Ich średni błąd pozy to rząd 1–3 cm (ADD) na zbiorach DREAM-real, czyli dokładnie na granicy tolerancji polityk 3D i rerenderingu (około 1 cm i 1° do 3 cm i 3°). CtRNet w serwomechanizmie pozycyjnym osiąga 2 mm i 0,002 rad.

### Cited Findings
- **Minimum hand–eye.** „at least two relative motions with non-parallel rotational axes” (Shiu i Ahmad), to samo u Tsai i Lenz 1989. Strobl i Hirzinger: „at least n = 3 stations”. Tsai i Lenz zalecają „as large calibration motions as possible”. Najdokładniejsze są nieliniowe najmniejsze kwadraty. [SNIPPET] — [Strobl & Hirzinger 2006](https://www.robotic.dlr.de/fileadmin/robotic/stroblk/publications/strobl_2006iros.pdf); [Hand-Eye Calibration, arXiv 2311.12655](https://ar5iv.labs.arxiv.org/html/2311.12655)
- **Andreff, Horaud, Espiau (IJRR 2001, starszy).** Kalibracja hand–eye bez obiektu kalibracyjnego, przez strukturę z ruchu i znane ruchy robota; odzyskuje też nieznaną skalę. Obejmuje przypadki szczególne: czyste translacje, czyste obroty, ruch płaski. Liczby ruchów w abstrakcie brak. [ABS] — [Andreff i in.](https://arxiv.org/abs/2311.11808)
- **EasyHeC (2023).** Kalibracja bez markerów: optymalizacja pozy przez różniczkowalny rendering i automatyczny wybór póz stawów („consistency-based joint space exploration”). Liczb w abstrakcie brak. [ABS] — [EasyHeC](https://arxiv.org/abs/2305.01191)
- **CtRNet (2023), Tab. 1 (DREAM-real, ADD AUC ↑ / średni ADD [m] ↓):**
  - Panda 3CAM-AK: CtRNet 89,928 / 0,013; RoboPose 76,497 / 0,024; DREAM-H 60,520 / 0,056.
  - 3CAM-XK: RoboPose 85,926 / 0,014; CtRNet 79,465 / 0,032.
  - 3CAM-RS: CtRNet 90,789 / 0,010.
  - ORB: CtRNet 85,289 / 0,021.
  - Wszystkie: CtRNet 85,962; RoboPose 80,094; DREAM-H 68,584.

  CtRNet wymaga kątów stawów na wejściu. [PEŁNY] — [CtRNet](https://arxiv.org/html/2302.14332)
- **CtRNet, Tab. 4 (serwomechanizm pozycyjny, Baxter):** DREAM 30 Hz, 0,235 ± 0,313 m i 0,300 ± 0,544 rad; rendering różniczkowalny 1 Hz, 0,046 m i 0,036 rad; CtRNet 30 Hz, 0,002 ± 0,001 m i 0,002 ± 0,001 rad. Tab. 3: liczba obrazów syntetycznych do pretreningu: 500 → 2167 mm; 1000 → 92,9 mm; 2000 → 67,5 mm; 4000 → 63,0 mm; 8000 → 63,8 mm. [PEŁNY] — [CtRNet](https://arxiv.org/html/2302.14332)
- **Holistic robot pose, nieznane stany stawów (2024), Tab. 2 (Panda 3CAM-AK, V100S):** DREAM-F† (zna stawy) AUC 68,9, 66,0 ms, 15,1 FPS; RoboPose 70,4, 570,8 ms, 1,8 FPS; ta metoda 82,2, 44,3 ms, 22,6 FPS. Tab. 1, średni ADD: około 18–29 mm na zbiorach Panda i Kuka. Autorzy: klasyczna kalibracja hand–eye musi być powtarzana offline po każdej zmianie, co nazywają „tedious”. Czasu ponownej estymacji po ruchu kamery nie testowano. [PEŁNY] — [Holistic pose](https://arxiv.org/html/2402.05655)
- **RoboPose (2021, starszy).** Wersja per-klatka około 1 FPS, wersja online 16 FPS przy podobnej dokładności; działa przy nieznanych stawach (render & compare). [SNIPPET] — [RoboPose](https://arxiv.org/pdf/2104.09359)
- **Następcy (2024–2026):** RoboPEPP, RoboTAG, MonoSE(3)-Diffusion, CtRoFlow (10.2026), CtRNet-X. Fragmenty podają np. RoboTAG „highest average AUC of 76.9%”, ale komórki tabel w wyszukiwarce były zniekształcone. [SNIPPET] — [RoboPEPP](https://arxiv.org/html/2411.17662v2); [RoboTAG](https://arxiv.org/pdf/2511.07717); [CtRoFlow](https://arxiv.org/pdf/2610.21086)
- **Studium VGP.** GeoAware-VLA omija kalibrację: zamrożony VGGT, czyli sieć wytrenowana do odtwarzania parametrów kamery, głębi i chmur, daje 82,6 / 77,9 na nowych widokach LIBERO „without explicit depth or calibration” (szczegóły w sekcji 1). Ten sam model ma tylko 5,2% przy ruchu kamery nadgarstkowej (AnyCamVLA, Tab. II). [PEŁNY] — [GeoAware-VLA](https://arxiv.org/html/2509.14117v3); [AnyCamVLA](https://arxiv.org/html/2603.05868)

### Inferences
- Łańcuch „kamera się ruszyła → estymuj pozę z obrazu robota → podaj pozę do polityki w ramie bazy albo do rerenderingu” jest wykonalny w około 50 ms, bez ruchów kalibracyjnych. Błąd 1–3 cm leży jednak na krawędzi tolerancji: 1 cm i 1° w VGP, 3 cm i 3° w GS-VLA, a przy 5 cm i 5° spadek o 23,8 pp. Spodziewam się więc częściowego odzyskania wyniku. Nikt tego łańcucha nie zmierzył end-to-end (patrz Gaps).
- Samokalibracja z ruchu robota to w teorii 2 ruchy. W praktyce, w prostym symulatorze bez szumu, wystarczy kilka póz. Z szumem pikseli przy obrazie 32×32 (piksel to duży kawałek sceny) potrzeba będzie znacznie więcej, bo błąd rzutu jest rzędu ±0,5 piksela. To mierzalna krzywa: liczba ruchów → błąd pozy → wynik polityki.
- Dla płaskiego 2-członowego ramienia z kamerą z góry wystarczy homografia z 4 punktów, np. 4 pozycji końcówki, bo scena jest płaska. Dla SO-100 (3D) potrzeba PnP (≥4 punkty przy znanych intrynsykach) albo DLT (≥6 punktów, bez intrynsyk). To fakty z geometrii, a nie z czytanych źródeł; do weryfikacji w kodzie.

### Gaps
- Pomiar end-to-end „estymowana poza kamery (CtRNet, holistic) → polityka 3D lub rerendering → sukces”: NIE ZNALAZŁEM.
- Ile ruchów lub obrazów potrzebuje EasyHeC i jaką dokładność osiąga: NIE ZNALAZŁEM (tylko abstrakt).
- Dokładna liczba póz w praktycznych zaleceniach hand–eye dla zadanej dokładności: NIE ZNALAZŁEM. Źródła mówią tylko „więcej i większe ruchy”.

---

## 6. Co tanio przetestować w prostej symulacji z syntetyczną kamerą 32×32–64×64 (src/sim/arm.py: 2-członowe ramię momentowe; src/sim/so100.py: SO-ARM100 w MuJoCo z serwami pozycyjnymi; bez renderowania obrazu)

### Takeaway
Wszystkie kluczowe mechanizmy da się sprawdzić bez renderera. Wystarczy rzut kamerą otworkową znanych punktów 3D (końcówka, cel, kilka punktów ciała) na siatkę 32×32 lub 64×64 jako rozmyte plamki, plus kanał głębi z tego samego rzutu. Zmiana kamery to zmiana ekstrynsyk. Miarą jest liczba prób po zmianie kamery do osiągnięcia kryterium, przy tym samym budżecie i z kosztem zapłaconym z góry (ruchy kalibracyjne liczone jako próby). Porównanie: uczeń bez poprawki, uczeń z poprawką i klasyczny IBVS z jakobianem Broydena.

### Cited Findings
- Wzorce do odtworzenia w miniaturze. Każda pozycja to (metoda: wynik w źródle):
  - Adapt3R, chmura w ramie bazy lub chwytaka zamiast pikseli: 0,74–0,85 wobec 0,04–0,13 dla DP+RGB. [PEŁNY] — [Adapt3R](https://arxiv.org/html/2503.04877)
  - AnyCamVLA, rzut z głębią do kamery treningowej: 81,1 wobec 49,0; homografia 31,7. [PEŁNY] — [AnyCamVLA](https://arxiv.org/html/2603.05868)
  - VGP, kodowanie pozycji pikseli w ramie robota zamiast w ramie obrazu: 64,4 wobec 39,5 (losowa kamera). Gęste tokeny zamiast globalnej kompresji (spatial softmax): 64,4 wobec 33,4. [PEŁNY] — [VGP study](https://arxiv.org/html/2609.32762)
  - Plücker, warunkowanie znaną pozą kamery: np. ACT Lift 33,6 → 60,6. Bez warunkowania trzeba było „several times more cameras”, żeby osiągnąć to samo. [PEŁNY] — [Plücker](https://arxiv.org/html/2510.02268v1)
  - Kamera w ramie chwytaka: OpenVLA-OFT 59,7 wobec 16,8 bez nadgarstka. [PEŁNY] — [LIBERO-Plus](https://arxiv.org/html/2510.13626)
  - UVS: jakobian z n ruchów próbnych (po jednym na staw), potem Broyden. [SNIPPET] — [Piepmeier](https://www.researchgate.net/publication/3299424_Uncalibrated_Dynamic_Visual_Servoing)
  - Minimum hand–eye: 2 ruchy o nierównoległych osiach. [SNIPPET] — [Strobl & Hirzinger](https://www.robotic.dlr.de/fileadmin/robotic/stroblk/publications/strobl_2006iros.pdf)

### Inferences
Propozycje eksperymentów, od najtańszego. Każdy mierzy liczbę prób do kryterium po zmianie kamery, „z poprawką” wobec „bez poprawki”, plus baseline klasyczny.

- **E0. Syntetyczna kamera (wspólna dla wszystkich).**
  - Funkcja `project(points_3d, K, T_cam) → obraz HxW` z plamkami gaussowskimi oraz mapa głębi.
  - Ramię 2-członowe: punkty w płaszczyźnie z = 0. SO-100: punkty z MuJoCo (`site_xpos`).
  - Zmiany kamery w trzech rodzajach (bo działają na nie różne poprawki):
    - (a) obrót wokół pionu,
    - (b) pochylenie (tilt),
    - (c) przesunięcie lub zbliżenie.
- **E1. Rama bazy z prawdziwymi, zaszumionymi i estymowanymi ekstrynsykami (odpowiednik Adapt3R, DP3).**
  - Wejście ucznia: punkty z głębi odrzutowane do ramy bazy, zamiast pikseli.
  - Warianty ekstrynsyk:
    - (i) prawdziwe,
    - (ii) z szumem 1, 3 i 5 cm oraz 1°, 3° i 5° (czy powtórzy się próg z GS-VLA i VGP?),
    - (iii) wyznaczone samokalibracją z k ∈ {2, 3, 5, 10, 20} póz robota, dopasowanie PnP lub DLT, a dla płaskiego ramienia homografia; k doliczane do kosztu.
  - Spodziewane: (i) 0 prób do kryterium po zmianie; (iii) krzywa „k → błąd → próby”.
- **E2. Kanonizacja przez rzut z głębią (odpowiednik „Depth” w AnyCamVLA i forward-warp w GS-VLA).** Obraz z nowej kamery jest przerzutowany pikselami z głębią do kamery treningowej, a uczeń pozostaje bez zmian. Mierzyć osobno dziury (piksele niewidziane) przy dużych obrotach, bo to główny tryb porażki w GS-VLA i Canonical Policy. Na płaskim ramieniu homografia jest dokładna, więc ten wynik będzie optymistyczny. Prawdziwy test to SO-100.
- **E3. Klasyczny baseline: IBVS bez kalibracji z Broydenem.**
  - Cecha: pozycja plamki końcówki w obrazie. Cel: pozycja plamki celu, czyli relacja dwóch widocznych cech, niezmiennicza względem kamery.
  - Dla 2-członowego ramienia jakobian ma wymiar 2×2: 2 ruchy próbne, potem rank-1 Broyden.
  - Mierzyć: liczbę ruchów próbnych plus liczbę kroków do błędu poniżej progu, w pierwszej próbie po zmianie kamery, przy różnych zmianach (a), (b) i (c), oraz przy celu podanym jako „obraz celu ze starej kamery”. Ta wersja powinna zawieść, co jest kontrolą negatywną.
  - Ramię momentowe (arm.py) wymaga warstwy niższej, np. PD na prędkość stawów. Zgodnie z „rusztowaniem PD” projektu lepiej zacząć od SO-100 z serwami pozycyjnymi.
- **E4. Ekwiwariancja vs kamera.** Kamera z góry obracana wokół osi optycznej (czysty obrót obrazu) kontra pochylana. Uczeń z augmentacją obrotem obrazu, czyli ekwiwariancją przez dane w stylu Pix2Act, albo z SO(2)-ekwiwariantnym CNN. Hipoteza z literatury: pomoże na (a), nie na (b). To precyzyjny test tezy „ekwiwariancja pomaga na pozę, nie na kamerę”.
- **E5. Kodowanie pozycji pikseli w ramie robota (VGP 4D RoPE) vs globalny spatial softmax.** Tanie, bo na 32×32 to tylko dodatkowe kanały (x, y, z) w ramie bazy dla każdego piksela z głębi i ekstrynsyk. Dobre do sprawdzenia, czy „gęste tokeny + pozycja w ramie robota” daje przewagę także w małej skali.
- **E6. Kamera w ramie chwytaka.** Druga syntetyczna kamera przyczepiona do końcówki: wyciąć okno 16×16 wokół końcówki, czyli „gripper-relative crop”. Kamera zewnętrzna zmienia pozę, nadgarstkowa nie. Spodziewany efekt: jak OFT vs OFT_w (59,7 vs 16,8). To najtańsza poprawka, bo nie wymaga kalibracji.
- **Jak liczyć koszt z góry:** ruchy kalibracyjne (E1-iii) i próbne (E3) dodawać do liczby prób po zmianie. Obliczenia, np. rzut z głębią, notować osobno jako czas na krok. Kryterium i budżet ustalić przed biegiem, zgodnie ze skillem „pomiar-adaptacji-robota”.

### Gaps
- Brak w literaturze gotowego benchmarku „próby do kryterium po zmianie kamery”. Wszystkie znalezione prace mierzą sukces zero-shot po zmianie, a nie szybkość ponownego uczenia (NIE ZNALAZŁEM). Ten pomiar byłby więc wkładem projektu, a nie replikacją.
- Liczba kroków Broydena do ponownej zbieżności po ruchu kamery: brak liczby w źródłach (sekcja 4), więc E3 da ją po raz pierwszy w tym projekcie.
- Rozdzielczość 32×32–64×64: żadna z czytanych prac nie raportuje wyników w tak małej rozdzielczości. Najmniejsza wzmianka to 256×256 w AnyCamVLA. Efekt kwantyzacji pikseli na błąd samokalibracji i IBVS trzeba zmierzyć samemu.
