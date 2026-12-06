# Szybka adaptacja wytrenowanej polityki po przestawieniu kamery: adaptacja w czasie testu, samokalibracja, dostrajanie na kilku przykładach

Stan na grudzień 2026. Notatki z przeglądu literatury. Nie uruchamiałem kodu projektu ani symulacji.

**Oznaczenia głębokości źródła:** [PEŁNY] to przeczytany pełny tekst (HTML arXiv; przy bardzo długich stronach mogło zabraknąć końcówki dodatków, co zaznaczam). [ABS] to tylko streszczenie albo strona arXiv. [SNIPPET] to tylko fragment z wyszukiwarki. „NIE ZNALAZŁEM” oznacza lukę: szukałem i nie znalazłem.

**Słowniczek (każde pojęcie wyjaśniam raz):**
- **Polityka wizuomotoryczna:** sieć, która z obrazu z kamery od razu wylicza ruch robota.
- **VLA (vision-language-action):** duża polityka, która dostaje obraz i polecenie słowne, a zwraca akcje. Przykłady: OpenVLA, π0, π0.5.
- **Ekstrynsyki kamery:** położenie i obrót kamery względem robota, czyli 6 liczb.
- **Kalibracja hand–eye (ręka–oko):** wyznaczenie ekstrynsyk. Odmiana **eye-to-hand** to kamera stojąca nieruchomo i patrząca na robota (przypadek z tego projektu). Odmiana **eye-in-hand** to kamera zamontowana na chwytaku.
- **TTA (test-time adaptation, adaptacja w czasie testu):** sieć uczy się dalej już po wdrożeniu, bez nagrody, z pomocniczego zadania samonadzorowanego.
- **IDM (inverse dynamics model, odwrotny model dynamiki):** przewiduje akcję z dwóch kolejnych obrazów.
- **Model w przód (forward dynamics):** przewiduje następny stan z obecnego stanu i akcji.
- **LoRA:** dostrajanie przez doklejenie małych macierzy niskiego rzędu do wag sieci. Wagi oryginalne pozostają zamrożone.
- **Jakobian obrazu:** macierz mówiąca, jak przesuną się punkty w obrazie przy małym ruchu stawów.
- **Babbling ruchowy (motor babbling):** przypadkowe ruchy wykonywane po to, żeby nauczyć się zależności ruch → obraz.

**Rejestr zbiorczy.** Dla miary projektu najważniejsze są dwie kolumny: „koszt po zmianie” oraz „koszt z góry”.

| Metoda (rok) | Co się dzieje po przestawieniu kamery | Koszt PO zmianie | Odzysk sukcesu (bez → z mechanizmem) | Koszt Z GÓRY | Źródło |
|---|---|---|---|---|---|
| WACO, tylko etap działania (XI 2026) | Wylicza przesunięcie kamery i bazy z 1 klatki RGB-D i sprowadza wejścia do widoku kanonicznego. Polityka bez zmian. | 0 demonstracji, 0 prób. Około 771 ms CPU na epizod. | UR5e: 43,3 → 70,0% (średnia po przesunięciach). LIBERO-Plus kamera: 62,5 → 89,4% | Pakiet kalibracyjny: nominalne ekstrynsyki, poza bazy, 1 klatka RGB-D pustej sceny. Wymaga kamery głębi. | [PEŁNY] arXiv 2611.24360 |
| WACO, pełne (dostrajanie na danych kanonicznych) | Jak wyżej, plus dostrojenie na kilkudziesięciu demonstracjach z pozy nominalnej | 0 po zmianie | Symulacja, 10 demonstracji na zadanie: 63,2 → 82,4%. UR5e: 43,3 → 80,0% (wyrocznia 85,4%) | Dostrajanie na 10–50 demonstracjach na zadanie | [PEŁNY] 2611.24360 |
| FLA / FTM / LoRA, jednostrzałowo (XII 2025) | Dostrojenie tylko ścieżki wizualnej na nowym widoku | 1 demonstracja na zadanie z nowego widoku, 2000 kroków treningu (real: 750) | π0.5: 48,5 → 90,8% (FLA, 4,7 mln parametrów); 87,1% (FTM, około 4 tys. parametrów); 90,3% (LoRA, 467 mln) | Brak (poza samą VLA) | [PEŁNY] arXiv 2512.02902 |
| AnyCamVLA (III 2026) | Synteza obrazu „z dawnego punktu widzenia” przed zamrożoną VLA | 0 demonstracji. Około 30–37 ms na klatkę. Wymaga znanych ekstrynsyk nowej kamery. | LIBERO: 67,9 → 94,5% (średnia); duże przesunięcie: 39,9 → 92,5% | Model syntezy widoku (LVSM) dostrojony na wielowidokowych danych z symulacji. Jednorazowa kalibracja kamer. | [PEŁNY] arXiv 2603.05868 |
| PEA: sonda, estymacja, akcja (XI 2026) | 30-krokowa sonda ruchowa przed każdym epizodem, identyfikacja w postaci zamkniętej, adapter LoRA warunkowany sondą | 30 kroków sondy na epizod | Przesunięcia sprzężone (kamera + wzmocnienie): 42,8 → 76,3% (sam identyfikator), → 93,0% (z LoRA) | 800 sond kalibracyjnych. LoRA 16,9 mln parametrów uczona na około 700–750 epizodach „nauczyciela”. | [PEŁNY*] arXiv 2611.28308 |
| MoVie (2023, starsze) | TTA ze stratą modelu w przód. Aktualizuje tylko STN i płytki koder. | „kilka albo mniej niż jeden epizod”. 32 kroki gradientu na krok środowiska. | xArm, nowy widok: 16 → 46%. Adroit: 8 → 34%. Nie wraca do poziomu z treningu. | Model świata (TD-MPC) wytrenowany wcześniej | [PEŁNY] arXiv 2307.00972 |
| PAD (2020/2021, starsze) | TTA ze stratą IDM | 1 krok gradientu na krok czasu | **Brak testu zmiany pozy kamery** | Gałąź IDM trenowana razem z polityką | [PEŁNY] arXiv 2007.04309 |
| EasyHeC++ (2024, starsze) | Bezmarkerowa kalibracja ręka–oko przez renderowanie różniczkowalne | 1–5 póz robota. „5 minut” na rekalibrację. | Błąd translacji 0,318 cm przy 1 widoku → 0,135 cm przy 5 widokach (synteza). Real: 0,3 cm. | Brak treningu (inicjalizacja 6 s albo około 10 min). EasyHeC wymagał ponad 10 h treningu. | [PEŁNY] arXiv 2410.09293 |
| Tsai–Lenz (1989, klasyka) | Rozwiązanie AX=XB metodą najmniejszych kwadratów | Minimum 3 pozy (2 ruchy o nierównoległych osiach obrotu) | Dokładne przy dobrych ruchach | Marker kalibracyjny | [SNIPPET] |

\* PEA: przeczytałem około 100 tys. ze 140 tys. znaków. Dodatek był ucięty.

## 1. Adaptacja w czasie testu (TTA) przy zmianie punktu widzenia: liczby i liczba kroków

### Takeaway
Klasyczne TTA z pomocniczą stratą (PAD, 2021) **nigdy nie było testowane na przestawieniu kamery**. Jedyny pełny test TTA pod zmianą widoku, jaki znalazłem (MoVie, 2023), daje wyraźny, ale niepełny odzysk w czasie „mniej niż jednego do kilku epizodów”. W tym samym teście strata odwrotnej dynamiki (IDM, rdzeń PAD) prawie nie pomaga. Działa strata modelu w przód przy aktualizacji tylko pierwszych warstw.

### Cited Findings
- **PAD (Hansen i in., arXiv lipiec 2020, ICLR 2021; starsze) [PEŁNY]**
  - **Mechanizm:** polityka dalej się uczy po wdrożeniu, bez nagrody. Pomocnicze zadanie to IDM w DMControl i manipulacji albo przewidywanie obrotu w CRLMaze (sekcja 4.2). Robi „one gradient step per time iteration” (sekcja 4). Wsad ma 32 losowo przycięte kopie ostatniej obserwacji (dodatek F). — [arXiv 2007.04309v3](https://arxiv.org/html/2007.04309v3)
  - **Brak testu kamery:** PAD **nie ma eksperymentu ze zmianą pozy kamery**. Prawdziwy robot ma kamerę „uncalibrated”, ale zmiany testowe to tkanina, światła disco i dynamika. Tabela 5 (real): Push (cloth) SAC 60% → +IDM (PAD) 88%; Push (disco) 60% → 84%; Reach (cloth) 48% → 80%. Tabela 6 (symulacja, zmiany dynamiki): Push (all) 56% → 76%. Abstrakt: poprawa „in 31 out of 36 environments”. — [arXiv 2007.04309v3](https://arxiv.org/html/2007.04309v3)
- **MoVie (Yang i in., NeurIPS 2023; starsze) [PEŁNY]**
  - **Mechanizm:** TTA dla agenta z modelem świata (TD-MPC). Model dynamiki jest zamrożony. Strata to błąd modelu dynamiki, bez nagrody. Aktualizowane są tylko 2 bloki STN (spatial transformer, czyli warstwa, która uczy się przekształcenia geometrycznego obrazu) oraz płytki koder.
  - **Budżet:** bufor 256, wsad 32, „32 gradient updates after each environment step”. Każde ziarno to 20 kolejnych epizodów. Autorzy: „typically only a few or even less than one episode is needed”. — [arXiv 2307.00972](https://arxiv.org/html/2307.00972)
  - **MoVie, tabela 1 (sukces %), xArm, nowy widok:** TD-MPC 16 / DM 36 / IDM+STN 18 / MoVie 46. Adroit, nowy widok: 8 / 14 / 12 / 34. Nowe pole widzenia (FOV), xArm: 34 / 47 / 40 / 75. Wszystkie ustawienia, xArm: 28 / 40 / 32 / 52. DMControl (nagroda), nowy widok: 395,61 / 508,85 / 378,80 / 623,19. — [arXiv 2307.00972](https://arxiv.org/html/2307.00972)
  - **MoVie, brak pełnego odzysku:** sukcesy treningowe xArm to 96 / 90 / 80 / 83 (reach / push / peg / hammer), średnio około 87 (moje wyliczenie). MoVie daje 52 we wszystkich ustawieniach testowych. — [arXiv 2307.00972](https://arxiv.org/html/2307.00972)
- **Nowsze prace TTA [SNIPPET]:** „Efficient Test-Time Adaptation For Robot Policies” (arXiv 2610.20318) jest ogólne, nie o kamerze. Jego cel samonadzorowany to maksymalizacja wartości krytyka na buforowanych obserwacjach. — [arXiv 2610.20318](https://arxiv.org/pdf/2610.20318)
- **Kontekst [SNIPPET]:** VersaCamVLA (arXiv 2610.12451) wymienia „training-free test-time adaptation” jako jedną z dróg do odporności na punkt widzenia. — [arXiv 2610.12451](https://arxiv.org/pdf/2610.12451)

### Inferences
- **IDM a zmiana widoku:** w tabeli MoVie wariant „IDM+STN” (najbliższy PAD) daje xArm 18% wobec 16% bez adaptacji, a w DMControl wypada gorzej (378,80 wobec 395,61). Wniosek: **sama odwrotna dynamika nie wystarcza, żeby wymusić poprawne „przemapowanie widoku”**. Strata modelu w przód przy zamrożonej dynamice daje mocniejszy sygnał, bo dynamika ciała się nie zmieniła i można ją traktować jako kotwicę.
- **Miara projektu:** MoVie daje odzysk w czasie poniżej jednego do kilku epizodów, ale tylko do około 50–60% poziomu z treningu. W mierze projektu to „szybko, ale nie do kryterium”, jeśli kryterium jest wysokie.

### Gaps
- **PAD:** NIE ZNALAZŁEM liczb PAD pod zmianą pozy kamery. Takiego testu w pracy nie ma.
- **Adaptacja statystyk BatchNorm:** NIE ZNALAZŁEM prac z TTA przez aktualizację statystyk BatchNorm (styl Tent) dla polityk robotycznych pod zmianą kamery. Szukałem tylko ogólnie, jednym zapytaniem.
- **Krzywe próby → kryterium:** NIE ZNALAZŁEM krzywych typu „liczba prób do kryterium” po zmianie kamery. Prace podają sukces przy stałym budżecie.

## 2. Dostrajanie na kilku demonstracjach VLA i polityk dyfuzyjnych do nowego widoku: ile demonstracji

### Takeaway
Najlepsze świeże liczby mówią, że **1 demonstracja na zadanie z nowego widoku** plus około 2000 kroków treningu, przy dostrajaniu tylko kodera obrazu, przywraca π0.5 z 48,5% do około 90% na LIBERO. Mechanizm geometryczny WACO (XI 2026) potrzebuje **0 demonstracji po zmianie**. Przy 10 demonstracjach na zadanie (zebranych przed zmianą) bije standardowy przepis z 50 demonstracjami: 82,4% wobec 74,0%.

### Cited Findings
- **„VLA Models Are More Generalizable Than You Think” (arXiv 2512.02902, XII 2025) [PEŁNY; przeczytane około 100 tys. ze 128 tys. znaków]**
  - **Ustawienie:** dostrajanie „one-shot”, czyli 1 ludzka demonstracja na zadanie (sekcja 4.1). Adaptowana jest tylko ścieżka wizualna. Dekoder i koder języka są zamrożone (sekcja 3.1). — [arXiv 2512.02902](https://arxiv.org/html/2512.02902)
  - **Wyniki, tabela 1 (średnia po zestawach LIBERO, nowa kamera):** π0 LoRA 83,6%; π0.5 LoRA 90,3%; π0.5 FTM 87,1%; π0.5 FLA 90,8%. Tabela 5: π0 FLA (rząd 16) 84,0%; π0.5 FLA (rząd 32) 91,2%. Bez adaptacji: π0.5 48,5% (tabela 3, kolumna kamery); OpenVLA-OFT 50,3% (średnia, tabela 1). — [arXiv 2512.02902](https://arxiv.org/html/2512.02902)
  - **Parametry (tabele 4–5):**
    - FTM: 0,004 mln parametrów. To globalne przekształcenie afiniczne tokenów wizualnych, F̂ = (1+γ)⊙F + β (sekcja 3.3).
    - FLA: 4,7 mln (rząd 16) albo 9,4 mln (rząd 32). To LoRA tylko w koderze SigLIP.
    - Pełna LoRA: 466,96 mln (π0.5).
    - Autorzy: FLA ma około 99× mniej parametrów niż LoRA. — [arXiv 2512.02902](https://arxiv.org/html/2512.02902)
  - **Koszt i real:** symulacja: 2000 kroków, Adam, wsad 32, 1× A100 (sekcja 4.3). Real (sekcja 7.3): 1 demonstracja GELLO z nowego widoku, 750 kroków, wsad 32. Czasu treningu nie podano. — [arXiv 2512.02902](https://arxiv.org/html/2512.02902)
  - **Zastrzeżenie:** w tabeli 3 wartości FTM (87,1 / 96,0 / 96,0 / 93,6) dają średnią około 93,2, a w kolumnie „Across Subsets” jest 90,5. Możliwy błąd w tabeli. — [arXiv 2512.02902](https://arxiv.org/html/2512.02902)
- **WACO, „Towards Pose-Robust Few-Shot VLA Models” (arXiv 2611.24360, XI 2026, preprint) [PEŁNY; około 100 tys. ze 111 tys. znaków]**
  - **Ustawienie:** dostrajanie na demonstracjach z pozy nominalnej. Potem test pod przesunięciem kamery, bazy albo obu.
  - **Tabela VIII (średni sukces po 9 warunkach przesunięcia):**

    | Demonstracje na zadanie | B1 (standardowy przepis) | WACO |
    |---|---|---|
    | 10 | 63,2% | 82,4% (+19,2) |
    | 20 | 66,6% | 82,3% (+15,7) |
    | 50 | 74,0% | 87,2% (+13,2) |

    „WACO z 10 demonstracjami (82,4) przewyższa B1 z 50 (74,0)”. — [arXiv 2611.24360](https://arxiv.org/html/2611.24360v1)
  - **Tabela VI (50 demonstracji, 200 epizodów na komórkę):**
    - B1: czysto 84,5; kamera L1/L2/L3 82,0/83,5/67,5; baza L3 63,0; oba L3 44,5.
    - WACO: czysto 87,0; kamera L3 84,5; baza L3 86,5; oba L3 79,0. — [arXiv 2611.24360](https://arxiv.org/html/2611.24360v1)
  - **Prawdziwy UR5e (tabela IX; 20 prób na zadanie i warunek, 4 zadania), średnia po przesunięciach:**
    - π0.5 (B1): 43,3% (kamera 60,0)
    - B1 + augmentacja 2D: 49,2%
    - sam etap działania WACO na B1, bez treningu: 70,0%
    - WACO: 80,0% (kamera 85,0)
    - wyrocznia z prawdziwymi ekstrynsykami: 85,4%
  - **Najtrudniejsze zadania przy 10 demonstracjach (tabela X):** B1 28,3% wobec WACO 67,5%. — [arXiv 2611.24360](https://arxiv.org/html/2611.24360v1)
- **AnyCamVLA (arXiv 2603.05868, III 2026) [PEŁNY]**
  - **Bez liczby demonstracji:** praca nie podaje, ile demonstracji potrzebowałoby dostrajanie. Pisze, że uogólnienie widoku „requires demonstrations from a large number of tasks”.
  - **Zapominanie:** dostrojenie π0.5 na 1 zadaniu **obniżyło** wynik na nowym widoku w pozostałych 9 zadaniach. Wynik na oryginalnym widoku spadał we wszystkich konfiguracjach dostrajania (rys. 3; autorzy nazywają to katastrofalnym zapominaniem). — [arXiv 2603.05868](https://arxiv.org/html/2603.05868v2)
- **Inne prace [SNIPPET]:** wyszukiwarka zwróciła jeszcze „Domain Arithmetic: One-Shot VLA Adaptation under Environmental Shifts” (arXiv 2607.00666) oraz „Grounding Actions in Camera Space” (arXiv 2508.13103). Nie czytałem ich. Liczb nie podaję. — [arXiv 2607.00666](https://arxiv.org/pdf/2607.00666), [arXiv 2508.13103](https://arxiv.org/pdf/2508.13103)

### Inferences
- **Skala liczb:** liczby z różnych prac układają się w drabinę:
  - 0 demonstracji po zmianie, jeśli mamy model geometrii (WACO, AnyCamVLA);
  - 1 demonstracja na zadanie, jeśli dostrajamy tylko widzenie (FLA, FTM);
  - dziesiątki demonstracji przy przepisie standardowym, nadal ze spadkiem (B1).
- **Zapominanie:** dostrajanie całej sieci grozi zapomnieniem starego widoku (AnyCamVLA). To argument za adaptacją małego, odseparowanego modułu.
- **Zastrzeżenie co do demonstracji:** demonstracja to nie jest autonomiczna próba. Zbiera ją człowiek (teleoperacja). W mierze projektu („próby po zmianie”) trzeba to liczyć osobno, jako koszt ludzki.

### Gaps
- **Krzywe po zmianie:** NIE ZNALAZŁEM pracy, która podaje krzywą „liczba demonstracji z NOWEGO widoku → sukces” dla 1, 5, 10, 50. WACO skaluje demonstracje z pozy nominalnej. 2512.02902 testuje tylko 1.
- **Visual prompt tuning:** NIE ZNALAZŁEM prac z dostrajaniem przez wizualne prompty (visual prompt tuning) dla zmiany widoku w robotyce.

## 3. Samokalibracja przez własny ruch robota: babbling, ręka–oko online, Jakobian obrazu, samorozpoznanie

### Takeaway
Do ponownego ustawienia relacji kamera–robot wystarcza bardzo mało ruchów.
- **Klasyka:** minimum 3 pozy, czyli 2 ruchy o nierównoległych osiach obrotu.
- **Nowoczesna kalibracja bezmarkerowa:** robot sam jest wzorcem kalibracyjnym. 1–5 póz daje błąd 0,1–0,5 cm, a rekalibracja trwa „5 minut”.
- **Samorozpoznanie i Jakobian obrazu:** metody istnieją od lat, ale nie znalazłem w nich liczby ruchów potrzebnych do zbieżności.

### Cited Findings
- **Tsai–Lenz (1989; klasyka) [SNIPPET, źródła wtórne]:** do jednoznacznego rozwiązania AX=XB potrzeba co najmniej 3 stacji (póz), czyli 2 ruchów o nierównoległych osiach obrotu. Bez tego nie da się wyznaczyć translacji wzdłuż wspólnej osi. Praktyczna rada: duże kąty między osiami, bo przy prawie równoległych osiach zadanie jest źle uwarunkowane. — [Strobl i Hirzinger, IROS 2006 (DLR)](https://www.robotic.dlr.de/fileadmin/robotic/stroblk/publications/strobl_2006iros.pdf); [arXiv 2311.12655](https://arxiv.org/pdf/2311.12655v2)
- **EasyHeC (Chen, Qin, Zhou, Su; 2023; starsze) [ABS]:** bezmarkerowa kalibracja eye-to-hand.
  - Minimalizuje różnicę między wyrenderowaną a obserwowaną maską robota, piksel po pikselu (renderowanie różniczkowalne).
  - Do tego „eksploracja przestrzeni stawów”: wybiera pozy dające najwięcej informacji. — [arXiv 2305.01191](https://arxiv.org/abs/2305.01191v2)
- **EasyHeC++ (arXiv 2410.09293, X 2024; starsze) [PEŁNY]**
  - **Dane syntetyczne eye-to-hand (xArm), 1→5 widoków:**

    | Metoda | Błąd translacji [cm] | Błąd rotacji [°] |
    |---|---|---|
    | EasyHeC | 0,488 → 0,206 | 0,322 → 0,081 |
    | EasyHeC++ | 0,318 → 0,135 | 0,246 → 0,045 |
    | Marker, 20 widoków | 2,000 | 0,870 |
    | DREAM | 0,529 → 0,303 | — |

  - **Real (tabela VII, cm):** DREAM 1,5; EasyHeC 0,4; EasyHeC++ 0,3. Eye-in-hand (tabela VIII): EasyHeC++ 0,31.
  - **Czas:** „15 minutes for a new robot arm, and 5 minutes for re-calibration”. Tabela IX: EasyHeC (PVNet) wymaga „10h+” treningu. EasyHeC++ nie wymaga treningu (inicjalizacja przez dopasowanie cech: 6 s). — [arXiv 2410.09293](https://arxiv.org/html/2410.09293)
- **WACO jako samokalibracja z jednej klatki [PEŁNY]:**
  - **Kotwica ramienia:** ramię, ustawione kinematyką prostą (forward kinematics, FK) według zmierzonych kątów, jest dopasowywane do głębi metodą trimmed ICP. Daje to ekstrynsyki metrycznie.
  - **Kotwica świata:** klatka jest dopasowywana do zdjęcia pustej sceny (SIFT, RANSAC, ICP).
  - **Dokładność, real (tabela XIII, 120 estymat):** przesunięcie kamery: mediana 2,8 mm i 0,3°. Bramka spójności akceptuje 91,7% estymat. Dla porównania: powtarzalność ręcznej rekalibracji to 1,8 mm i 0,3°.
  - **Dokładność, symulacja (tabela XII):** mediana 0,3 mm i 0,0°. — [arXiv 2611.24360](https://arxiv.org/html/2611.24360v1)
- **Jakobian obrazu online, metoda Broydena (Hosoda; Jägersand; Piepmeier) [SNIPPET]:**
  - **Opis:** to sterowanie wizualne bez kalibracji (uncalibrated visual servoing). Jakobian obrazu jest szacowany na bieżąco aktualizacją Broydena.
  - **Słabości:** czysta aktualizacja Broydena daje „unpredictable convergence” dla niepowiązanych par aktuator–cecha i jest wrażliwa na szum. Porównania z filtrem Kalmana i filtrem cząsteczkowym istnieją, ale bez liczby ruchów w znalezionym fragmencie. — [arXiv 1903.08336](https://arxiv.org/pdf/1903.08336); [IJARS 2014](https://journals.sagepub.com/doi/10.5772/51833)
- **DIJE (IROS 2022; starsze) [ABS]:**
  - Gęsty Jakobian obrazu dla każdego piksela: przepływ optyczny plus uproszczony filtr Kalmana, w czasie rzeczywistym.
  - Bez markerów i bez znajomości budowy robota. Odróżnia ruch własny od zewnętrznego, nawet nakładający się.
  - Użyty do sterowania wizualnego na robocie mięśniowo-szkieletowym.
  - Brak liczb na stronie streszczenia. — [arXiv 2507.00446](https://arxiv.org/abs/2507.00446)
- **Samowykrywanie przez kontyngencję czasową (Stoytchev, Robotica 2011; starsze) [SNIPPET/ABS]:** robot w trakcie babblingu (losowe, rytmiczne ruchy) uczy się opóźnienia między komendą a widocznym ruchem (efferent–afferent delay). Potem używa go do klasyfikacji bodźców wizualnych jako „ja” albo „inne”. — [Stoytchev 2011, PDF](https://home.engineering.iastate.edu/alexs/papers/Robotica_2011/Self-Detection_In_Robots.pdf)

### Inferences
- **Mało ruchów wystarcza:** jeśli robot jest własnym wzorcem kalibracyjnym (FK + model kształtu), to po przestawieniu kamery wystarczy **1–5 póz albo 1 klatka RGB-D**, żeby wrócić do dokładności rzędu milimetrów. Pod warunkiem że polityka korzysta z ekstrynsyk, a nie „nauczyła się” widoku na stałe.
- **Kolejność:** wyniki EasyHeC++ (1 widok → 5 widoków: błąd translacji spada około 2,4×) sugerują krzywą „liczba ruchów-pytań → dokładność”, którą można powtórzyć w symulacji.

### Gaps
- **Broyden:** NIE ZNALAZŁEM konkretnej liczby ruchów do zbieżności Jakobianu metodą Broydena (prace Jägersanda 1997 i Hosody nie były dostępne w pełnym tekście).
- **Babbling ruchowy:** NIE ZNALAZŁEM liczby ruchów babblingu potrzebnych do (ponownego) nauczenia się odwzorowania oko–ręka w robotyce rozwojowej. Przeglądu schematu ciała Hoffmanna i in. (2010) nie czytałem.
- **Stoytchev i DIJE:** NIE ZNALAZŁEM liczb skuteczności dla samowykrywania Stoytcheva ani dla DIJE (tylko streszczenia).

## 4. Rozdzielenie „przeucz widok” od „przeucz umiejętność”: model ciała i świata, kilka parametrów zamiast całej sieci

### Takeaway
Tak, jest wyraźna i świeża linia prac, która **zamraża umiejętność (politykę) i przeucza albo przelicza tylko percepcję**. Liczba adaptowanych parametrów waha się od 6 ekstrynsyk do kilku milionów. Odzysk jest często bliski poziomowi wyroczni. Najmocniejsze liczby to:
- WACO na prawdziwym UR5e: 43,3 → 80,0% wobec wyroczni 85,4%;
- FTM: 4 tys. parametrów, 87,1%, wobec pełnej LoRA z 467 mln parametrów i 90,3%.

### Cited Findings
- **WACO [PEŁNY]:** polityka pozostaje „unmodified”. Zmieniane są wejścia (obraz, stan, akcja, poza startowa) przez sprowadzenie do ramy kanonicznej. Wymiana tylko geometrii, bez treningu (sam etap działania), daje:
  - na prawdziwym robocie: 43,3 → 70,0%;
  - na ścieżce kamery LIBERO-Plus: 62,5 → 89,4% (tabela VII, ziarno 0; 88,0% średnio z 3 ziaren).
  - Dla porównania OpenVLA-OFT+ z **20 tys. trajektorii zaburzonych danych** osiąga tam 92,8% (tabela VII). — [arXiv 2611.24360](https://arxiv.org/html/2611.24360v1)
- **AnyCamVLA [PEŁNY]:** VLA jest zamrożona. Przed nią stoi model syntezy nowego widoku (LVSM), który renderuje obraz „jak z kamery treningowej”. Wymaga znanych ekstrynsyk obu kamer (kalibracja raz; dla kamer ręcznych używano markerów ArUco).
  - **Tabela I (LIBERO, wszystkie zestawy):** π0.5 średnio 67,9% (małe / średnie / duże przesunięcie: 92,4 / 71,4 / 39,9) → AnyCamVLA 94,5% (96,4 / 94,8 / 92,5).
  - **Tabela III (LIBERO-Long):** 49,0 → 88,6%, wobec 92,4% na oryginalnym widoku.
  - **Opóźnienie:** 36,55 ms na 2 widoki 256×256 (RTX 4090). — [arXiv 2603.05868](https://arxiv.org/html/2603.05868v2)
- **FTM / FLA (2512.02902) [PEŁNY]:** adaptowana jest tylko ścieżka wizualna.
  - FTM: 0,004 mln parametrów (afiniczne γ, β na tokenach). Daje 87,1%.
  - FLA: 4,7 mln parametrów. Daje 90,8%.
  - Pełna LoRA: 467 mln parametrów. Daje 90,3% (tabele 1, 4, 5). — [arXiv 2512.02902](https://arxiv.org/html/2512.02902)
- **MoVie [PEŁNY]:** model dynamiki (umiejętność i model świata) jest zamrożony. Aktualizowane są tylko 2 bloki STN i płytki koder. — [arXiv 2307.00972](https://arxiv.org/html/2307.00972)
- **GS-VLA (arXiv 2608.19066, VIII 2026) [ABS]:** „plug-and-play” kanonikalizator widoku oparty na 3D Gaussian splatting, z 4 mln parametrów, przed zamrożoną VLA. Według abstraktu małe przesunięcie mocowania kamery obniża LIBERO „from about 90% to about 10% in the worst case”. Moduł odzyskuje „a large fraction”, ale abstrakt nie podaje liczb. — [arXiv 2608.19066](https://arxiv.org/abs/2608.19066)
- **Warunkowanie na ekstrynsykach (arXiv 2510.02268, X 2025) [ABS]:** polityka dostaje ekstrynsyki jako wejście (zanurzenia Plückera promieni pikseli).
  - Według abstraktu bez nich polityki zgadują pozę kamery z tła i zawodzą po zmianie. Z nimi „restores performance” dla ACT, Diffusion Policy i SmolVLA.
  - Liczb nie widziałem. — [arXiv 2510.02268](https://arxiv.org/abs/2510.02268)
- **PEA [PEŁNY*]:** jawny podział na dwie części.
  - **Ruch i aktuacja:** identyfikator w postaci zamkniętej, bez treningu polityki: wzmocnienie na oś, opóźnienie 0–3 kroków, dryf.
  - **Widok:** adapter LoRA (rząd 14, 16,9 mln parametrów) warunkowany ruchem i klatkami z sondy. — [arXiv 2611.28308](https://arxiv.org/html/2611.28308)

### Inferences
- **Najtańsza ścieżka:** w świetle tych prac najtańsza droga to „polityka w ramie robota + jawna geometria kamery”. Po zmianie trzeba odzyskać tylko około 6 liczb (ekstrynsyki), a to robot umie zrobić własnym ciałem (sekcja 3).
- **Koszt z góry:** polityka musi od początku być zbudowana tak, żeby korzystać z ekstrynsyk (kanonikalizacja, warunkowanie albo chmura punktów w ramie robota). Często potrzebna jest też kamera głębi (WACO) albo model syntezy widoku (AnyCamVLA, GS-VLA).
- **Zakres moich ustaleń:** to zgodne z tezą projektu „model własnego ciała przyspiesza adaptację”. Ciało (FK) jest tu wzorcem kalibracyjnym, który się nie zmienił, gdy kamera się ruszyła. Ale nie znalazłem pracy, która mierzy to w jednostce „próby do kryterium”.

### Gaps
- **Wspólny test:** NIE ZNALAZŁEM pracy, która porównuje w jednym teście trzy warianty: (a) adaptację 6 parametrów ekstrynsyk, (b) adaptację całego kodera, (c) dostrojenie całej polityki. Pod tą samą miarą „prób po zmianie” i z kosztem z góry.
- **GS-VLA i warunkowanie na ekstrynsykach:** NIE ZNALAZŁEM liczb odzysku (tylko abstrakty).

## 5. Aktywne sondowanie: celowe ruchy do ustalenia nowej pozy kamery („ruchy-pytania”)

### Takeaway
Są dwie konkretne, świeże realizacje:
- **PEA (XI 2026):** krótka, **zaprojektowana** sonda o długości 30 kroków przed epizodem. W tej samej długości bije sondę losową: 76,3% wobec 60,5% przy sprzężonej zmianie kamera + wzmocnienie. Z adapterem dochodzi do 93,0%.
- **EasyHeC:** aktywny wybór najbardziej informatywnych póz stawów do kalibracji kamery (1–5 póz).

Dłuższa kalibracja (500 kroków) nie gwarantuje lepszego wyniku. Liczy się projekt ruchu, nie jego długość.

### Cited Findings
- **PEA, sonda (arXiv 2611.28308, XI 2026, preprint) [PEŁNY*]:** 30 kroków w wolnej przestrzeni:
  - 2 kroki bez ruchu (ustalenie się ramienia);
  - dla każdej osi „dublet” o zerowej sumie: +c, +c, −c, −c, przy c = 0,5, gdy pozostałe osie stoją;
  - 4 kroki zamknięcia i otwarcia pustego chwytaka.
  - Estymacja jest w postaci zamkniętej (wzmocnienie, opóźnienie, dryf). Mapowanie wzmocnienia skalibrowano raz na 800 sondach treningowych. — [arXiv 2611.28308](https://arxiv.org/html/2611.28308)
- **PEA, wyniki dla Cosmos-Policy (LIBERO-Spatial, tabela 1).** Kolumny: typy widziane / niewidziane / nowa dynamika. Według abstraktu kolumna „widziane” to przesunięcia sprzężone kamera + wzmocnienie; to moje odczytanie.

  | Wariant | Widziane | Niewidziane | Nowa dynamika |
  |---|---|---|---|
  | Zamrożona polityka | 42,8 | 40,8 | 61,0 |
  | PEA-ID (sam identyfikator, 30 kroków) | 76,3 | 68,8 | 89,7 |
  | PEA (identyfikator + LoRA) | 93,0 | 87,8 | 90,3 |

  Baseline’y z tej samej tabeli:
  - losowa sonda 30-krokowa w stylu ICWM: 60,5 / 47,5 / 66,5;
  - kalibracja w stylu SPACE, 500 kroków: 44,0 / 33,3 / 71,8;
  - dostrajanie + ARX, 500 kroków: 76,3 / 85,0 / 86,8. — [arXiv 2611.28308](https://arxiv.org/html/2611.28308)
- **PEA dla OpenVLA-OFT (tabela 2):** oryginał 35,0 / 49,0 / 63,5; PEA-ID 48,5 / 61,5 / 89,0; PEA 83,7 / 74,0 / 84,2. — [arXiv 2611.28308](https://arxiv.org/html/2611.28308)
- **PEA na prawdziwym robocie:** tylko obciążenie 200 g, nie kamera. AgileX PiPER z π0.5: 4/10 → 8/10 prób. Autorzy: „indicative rather than significant” (test Fishera, p = 0,17). — [arXiv 2611.28308](https://arxiv.org/html/2611.28308)
- **EasyHeC++, aktywny wybór póz [PEŁNY]:** w każdej iteracji próbkuje kandydackie pozy stawów w symulatorze i wybiera tę, która „identifies the most informative one”. Powtarza do limitu iteracji. Wynik: 1–5 widoków wystarcza do błędu poniżej 0,5 cm (sekcja 3). — [arXiv 2410.09293](https://arxiv.org/html/2410.09293)
- **WACO jako bierna „pojedyncza sonda” [PEŁNY]:** wykorzystuje bieżącą pozę ramienia, bez specjalnego ruchu, z 1 klatki RGB-D. Bramka spójności (residuum powyżej 2 cm albo 2°) wyłącza estymatę, gdy jest niepewna. — [arXiv 2611.24360](https://arxiv.org/html/2611.24360v1)
- **Stoytchev [SNIPPET]:** babbling (rytmiczne ruchy) jako „pytanie” o to, co w obrazie jest „mną”. — [Stoytchev 2011](https://doi.org/10.1017/S0263574710000755)

### Inferences
- **Projekt ruchu:** porównanie PEA-ID z losową sondą w stylu ICWM to najbliższy literaturowy odpowiednik tezy projektu o „ruchach-pytaniach”. **Ta sama długość (30 kroków), inny projekt ruchu, +15,8 pkt** (76,3 wobec 60,5). Zastrzeżenie: warianty mogą różnić się też estymatorem, a nie tylko kształtem ruchu. Z tekstu nie wynika czyste rozdzielenie.
- **Długość sondy:** 500-krokowa kalibracja w stylu SPACE (44,0%) wypada gorzej niż 30-krokowa sonda zaprojektowana. Długość sondy nie jest głównym czynnikiem.

### Gaps
- **Sonda dla samej kamery:** NIE ZNALAZŁEM pracy, w której robot wykonuje zaprojektowane ruchy-pytania wyłącznie po to, żeby wyznaczyć nową pozę kamery dla polityki VLA, z krzywą „liczba ruchów → sukces zadania”. EasyHeC mierzy dokładność kalibracji, a nie sukces zadania. PEA łączy kamerę z aktuacją.
- **Sonda PEA a kamera:** NIE ZNALAZŁEM osobnych liczb PEA dla samej kamery, bez zmian aktuacji. Dodatek był ucięty.

## 6. Co tanio przetestować w prostej symulacji z syntetyczną kamerą 32×32–64×64

### Takeaway
Najtańsze i najbardziej rozstrzygające testy:
- **(A)** „przeucz tylko widok” (kilka parametrów kamery, odtworzonych z własnych ruchów i FK) wobec dostrajania całej sieci;
- **(B)** zaprojektowana sonda wobec losowej przy tej samej długości;
- **(C)** aktywny wybór póz kalibracyjnych.

Wszystkie da się zrobić na `src/sim/arm.py` (2-stawowe ramię sterowane momentem) z rzutowaniem punktów stawów na sztuczny obraz, bez renderera. Jako klasyczny baseline: Tsai–Lenz / DLT z co najmniej 3 póz oraz sterowanie Broydenem.

### Cited Findings (oczekiwania z literatury, do porównania)
- **Klasyka:** minimum 3 pozy (2 ruchy, nierównoległe osie) dla kalibracji ręka–oko. — [Strobl 2006](https://www.robotic.dlr.de/fileadmin/robotic/stroblk/publications/strobl_2006iros.pdf)
- **Robot jako wzorzec:** 1→5 póz zmniejsza błąd translacji z 0,318 do 0,135 cm (EasyHeC++). — [arXiv 2410.09293](https://arxiv.org/html/2410.09293)
- **Sonda zaprojektowana a losowa:** 76,3 wobec 60,5% przy tej samej długości 30 kroków (PEA, tabela 1). — [arXiv 2611.28308](https://arxiv.org/html/2611.28308)
- **Rodzaj straty TTA:** model w przód plus STN pomaga (xArm 16 → 46%), IDM plus STN prawie nie pomaga (18%) (MoVie, tabela 1). — [arXiv 2307.00972](https://arxiv.org/html/2307.00972)
- **Mało parametrów:** 4 tys. parametrów (FTM) daje 87,1%, a 467 mln (LoRA) daje 90,3% po 1 demonstracji (2512.02902). — [arXiv 2512.02902](https://arxiv.org/html/2512.02902)
- **Sama geometria bez treningu:** 43,3 → 70,0% na prawdziwym robocie (WACO). — [arXiv 2611.24360](https://arxiv.org/html/2611.24360v1)

### Inferences (propozycje eksperymentów, moje)
Dotyczą `src/sim/arm.py`. W katalogu są też `arm_dr.py` i `arm_mujoco.py`; ich nie czytałem. Do pomiaru jest skill projektu „pomiar-adaptacji-robota”.

- **Kamera syntetyczna bez renderera.** Rzutujemy punkty (baza, łokieć, koniec ramienia, cel) modelem otworkowym (pinhole) z pozą kamery (R, t) na obraz 32×32 albo 64×64. Rysujemy je jako plamki gaussowskie.
  - Dla płaskiego ramienia i kamery z góry zmiana kamery to przekształcenie podobieństwa 2D: 4 parametry (obrót, przesunięcie x/y, skala).
  - Dla kamery skośnej to homografia: 8 parametrów.
  - „Przestawienie kamery” to zmiana tych parametrów w środku biegu. Kryterium: na przykład ≥ 90% sięgnięć do celu z tolerancją 5% długości ramienia, w oknie 20 epizodów.
- **(A) Przeucz tylko widok (odpowiednik WACO / FTM / AnyCamVLA).**
  - **Uczeń z mechanizmem:** polityka działa na współrzędnych w ramie robota, a percepcja to mała głowica, która z obrazu wyznacza punkty. Po zmianie dopasowujemy tylko 4–8 parametrów kamery z K klatek własnych ruchów. Pozycje stawów zna z FK („ramię jako wzorzec”).
  - **Uczeń bez mechanizmu:** końcówka-do-końcówki (end-to-end) sieć CNN, dostrajana na próbach z nowego widoku.
  - **Baseline klasyczny:** DLT/PnP albo Tsai–Lenz metodą najmniejszych kwadratów z co najmniej 3 póz.
  - **Miara:** liczba prób po zmianie do kryterium. Koszt z góry: architektura z jawną geometrią, kalibracja nominalna.
  - **Przewidywanie z literatury:** K ≈ 1–5 póz wystarcza; uczeń bez mechanizmu potrzebuje wielu epizodów i może zapominać stary widok (AnyCamVLA).
- **(B) Ruch-pytanie zaprojektowany a losowy (odpowiednik PEA).** Ta sama liczba kroków sondy (na przykład 8, 16 albo 30). Porównujemy dublety po jednym stawie (+c, +c, −c, −c) z losowym babblingiem. Mierzymy błąd parametrów kamery i liczbę prób do kryterium. Ważne: ten sam estymator dla obu sond, żeby rozdzielić efekt kształtu ruchu (czego PEA nie rozdziela).
- **(C) Aktywny wybór pozy (odpowiednik EasyHeC).** Kolejną pozę wybieramy tak, żeby najbardziej zmniejszyć niepewność parametrów kamery. Na przykład maksymalizujemy wyznacznik macierzy informacji Fishera z Jakobianu rzutu po parametrach kamery. Wariant kontrolny: pozy losowe. Miara: liczba póz do błędu poniżej progu i liczba prób do kryterium.
- **(D) TTA bez nagrody (MoVie a PAD).** Strata modelu w przód przy zamrożonej dynamice, z aktualizacją tylko pierwszej warstwy albo STN, wobec straty IDM. Liczymy kroki i epizody do kryterium. Literatura przewiduje, że IDM prawie nie pomaga przy zmianie widoku.
- **(E) Klasyczny Broyden (bez modelu).** Sterowanie wizualne bez kalibracji: Jakobian obrazu 2×2 dla płaskiego ramienia (pozycja końca w obrazie wobec 2 stawów), aktualizowany Broydenem po każdym ruchu. Inicjalizacja wymaga co najmniej 2 liniowo niezależnych ruchów próbnych; to moje wnioskowanie z wymiaru. To mocny baseline „bez uczenia”. Kryterium osiąga po kilku ruchach, ale tylko dla sięgania do celu widocznego w obrazie.
- **(F) Kilka demonstracji z nowego widoku.** K = 1, 5, 10 demonstracji. Trzy warianty: dostrojenie całej sieci, mała warstwa afiniczna na cechach (FTM, kilkadziesiąt parametrów) i LoRA. Odtwarzamy kształt tabeli VIII z WACO i tabeli 1 z 2512.02902 w miniaturze.
- **(G) Samorozpoznanie przez kontyngencję (Stoytchev / DIJE).** W obrazie jest dodatkowy, ruchomy obiekt-zakłócacz. Robot oznacza piksele „moje” przez korelację zmian obrazu z własnymi komendami, z uwzględnieniem opóźnienia. Mierzymy, ile ruchów trzeba do poprawnej segmentacji ramienia po zmianie kamery. To warunek wstępny dla (A) bez FK-renderera.
- **SO-ARM100 (`src/sim/so100.py`).** Ten sam układ w 3D: 6 parametrów ekstrynsyk. Serwa pozycyjne ułatwiają sondę dubletową. Wymaga to jednak dopisania rzutowania punktów (renderowania jeszcze nie ma).
- **Koszt z góry do wpisania w raporcie:**
  - (A): projekt architektury z jawną geometrią i nominalna kalibracja;
  - (B, C): projekt sondy, czyli kilkaset sond do kalibracji estymatora, jak 800 w PEA;
  - (D): trening modelu dynamiki;
  - (F): demonstracje (koszt ludzki, liczony osobno od prób autonomicznych).

### Gaps
- **Brak gotowego punktu odniesienia:** NIE ZNALAZŁEM w literaturze żadnej pracy z małą, syntetyczną kamerą i miarą „próby do kryterium po zmianie kamery”. Liczby powyżej to tylko oczekiwania jakościowe z dużych benchmarków (LIBERO, UR5e).
- **LIBERO-Plus:** liczby z kontekstu zadania (OpenVLA 76,5% → 1,1%, arXiv 2510.13626) przyjmuję od zlecającego. Nie weryfikowałem ich u źródła. WACO (tabela VII) podaje dla ścieżki kamery LIBERO-Plus: OpenVLA-OFT 56,4%, π0.5 62,5%. — [arXiv 2611.24360](https://arxiv.org/html/2611.24360v1)
