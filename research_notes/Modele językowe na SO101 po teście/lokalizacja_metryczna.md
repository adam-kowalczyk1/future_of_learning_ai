# Lokalizacja metryczna dla modelu językowego sterującego SO-101 — rejestr tanich poprawek

Data: 2026-12-09. Status: ZAKOŃCZONY (ok. 33 wywołań narzędzi).
Kontekst: test użytkownika 2026-12-08 (zob. `analiza_testu_uzytkownika.md` w tym katalogu). Główna porażka: model sam przeliczał piksele na mm — błędy głębi wzdłuż osi ramienia ~2,5 cm, zła wysokość maty (naprawdę z = 11–18 mm w modelu nominalnym, model zakładał 0), zła skala piksel→mm, nadgarstek zasłania cel w chwili chwytu.
Czego tu NIE powtarzam (jest w `../Sterowanie ramieniem przez modele językowe/literatura_ogolna.md`): Tabela 19 Gemini Robotics 1.5 (Point-Bench, Where2Place, RoboSpatial-Pointing dla GR-ER 1.5 / Gemini 2.5 Pro / GPT-5), EmbodiedBench (ramki YOLO +8–12 pkt), Auriga (narzędzia geometrii 30/50 → 46/50), SO-101 Bench (35% → 67% → 85%), RoboPoint (+21,8% / +30,5% z abstraktu).

Oznaczenia: [PEŁNY] = czytany pełny tekst lub odpowiednia tabela; [ABS] = tylko streszczenie; [SNIPPET] = tylko fragment z wyszukiwarki. „NIE ZNALAZŁEM” = szukałem i nie znalazłem.

Słowniczek (raz):
- Homografia — macierz 3×3 przeliczająca piksel na punkt płaszczyzny (tu: blatu/maty). Wystarczą 4 punkty o znanych współrzędnych na tej płaszczyźnie.
- PnP (Perspective-n-Point) — wyznaczenie pozycji i obrotu kamery względem obiektu o znanej geometrii (np. tablicy ArUco) z jednego zdjęcia.
- ArUco / AprilTag / ChArUco — drukowane kwadratowe znaczniki z kodem; ChArUco = szachownica z ArUco w polach.
- Kalibracja ręka–oko (hand–eye) — wyznaczenie przekształcenia kamera ↔ podstawa robota (kamera stała) lub kamera ↔ chwytak (kamera na nadgarstku).
- Open-vocabulary detector — detektor obiektów, który przyjmuje opis tekstem („czerwona płytka”) zamiast stałej listy klas.
- Set-of-Mark (SoM) — nakładanie na obraz numerowanych obszarów; model odpowiada numerem zamiast współrzędnych.

(sekcje uzupełniane w toku)

---
## Notatki robocze

### L1. PointArena / Point-Bench — arXiv 2505.09990 (V.2025; STARE) [PEŁNY: tekst + Tabela 1; wyniki modeli tylko na wykresie]
- Point-Bench = ~1000 zadań „wskaż punkt” w 5 kategoriach (Spatial, Affordance, Counting, Steerable, Reasoning); trafienie = punkt wewnątrz maski celu. Point-Act = prawdziwe xArm 6 Lite: model wskazuje piksel, kamera głębi zamienia go na punkt 3D, robot chwyta/odkłada.
- Claude (rodzina Claude 3.x): tylko zdanie z podpisu Rys.: „others (e.g., LLaVA, Grok, and Claude) consistently underperform”. Liczb dla Claude w tekście NIE ZNALAZŁEM (są tylko na wykresie słupkowym).
- Molmo-72B najlepszy; Molmo-72B vs Gemini-2.5-Pro różnica 0.43 pkt (nieistotna). Rozmiar modelu prawie nie pomaga: Qwen2.5-VL-7B w granicach 3% od 72B; Molmo-7B-O < 1% od Molmo-72B.
- Point-Act (10 uczestników, xArm): Molmo-7B-D „65% higher performance” niż GPT-4o; Point-Bench silnie koreluje z sukcesem robota (współczynnik tylko na rysunku).
- Tabela 1 (ablacja promptu, % średnio): GPT-4o domyślnie 29.5; +2 przykłady w kontekście 30.4; +łańcuch myśli (CoT) 26.6; surowe polecenie użytkownika 26.9. Gemini-2.5-Flash domyślnie 46.8; +2 przykłady 39.7; +CoT 30.9 (−16 pkt); surowe polecenie 43.1. => Do wskazywania: krótkie, precyzyjne polecenie z jasno zdefiniowanym układem współrzędnych; rozumowanie słowne NIE pomaga, często szkodzi.
- Gwałtowne skoki modeli zamkniętych po publikacji PixMo/RoboPoint (Gemini-2.x-Flash +45.9 pkt vs 1.5-Flash) — wskazywanie to umiejętność z danych treningowych, nie „samo się robi” ze skali.

### L2. RoboARCade — arXiv 2611.08209 (XI.2026) [PEŁNY: Tabela 1, sek. 1–4] — porównanie interfejsów z Claude
- 22 zadania MuJoCo, render Blender, bez uprzywilejowanego stanu. Dwa interfejsy: (a) „multi-view RGBD” = kolorowe obrazy + wyrównana głębia + PARAMETRY KAMER (intrinsics/extrinsics) + propriocepcja, model wydaje przyrosty kartezjańskie; (b) VIA (Visual Interface Agent, arXiv 2607.11119) = przeglądarkowa przestrzeń 3D z chmurą punktów z RGB-D, wybór miejsc na obrazie („select image locations”), wirtualny chwytak do ustawienia przed ruchem, podgląd osiągalności.
- Tabela 1 (sukces podzadań %, koszt $/próbę): Claude Fable 5.1 RGBD 36.8 / 33.16 → VIA 43.6 / 55.50; GPT-6 Astra RGBD 48.3 / 13.89 → VIA 49.8 / 31.84; Claude Opus 5 VIA 30.3 / ≥60.00; GPT-5.6 Sol VIA 14.0.
- => Bogatszy interfejs „wskaż i ustaw w 3D” daje Fable +6.8 pkt, Astrze +1.5 pkt, przy 1.7–2.3× koszcie. Słabszym modelom pomaga bardziej.
- Błędy: zrozumienie sceny tylko 2–6% porażek podzadań; reszta: zły sposób (approach) i precyzja. Modele same mierzą chybienia („3-4mm off-center”, „1.5 cm too high”). Fałszywe „zrobione”: 24% (Astra VIA) do 39% (Opus 5 VIA) podzadań.
- Cytowane: „Claude plays robotics” (Berman, Ilie, Deng, Freeman; Anthropic, 2026): przy bezpośrednich poleceniach ruchu końcówki modele ukończyły co najwyżej 5.5% zadań LIBERO, „or 32% of a ten-task subset with a cursor tool” [SNIPPET z cytowania — źródło niżej, jeśli znajdę]. VIA: 96.7% na 3 zadaniach LIBERO-Goal.

### L3. „Claude plays robotics” — Anthropic Frontier Red Team, opublikowane 9.07.2026 (anthropic.com/research/claude-plays-robotics) [PEŁNY: tekst + dodatek; liczby per model tylko częściowo, reszta na wykresach] — JEDYNY znaleziony pomiar narzędzia „wskaż” dla Claude
- Ramię: symulowana Franka Panda 7-DoF, zadania kuchenne z LIBERO; modele Claude Opus 4 → 4.7 i Claude Mythos Preview (także GPT-5.4, Gemini 3.1). Bezpośrednie sterowanie: pełny sukces 0–5.5%. Symulator NIE pauzowany przy ramieniu.
- Ablacje narzędzi wizualnych (podzbiór 10 zadań × 5 ziaren = 50 prób na komórkę):
  - „cursor tool” = mały czerwony X na obrazie kamery chwytaka, który model może PRZESUWAĆ i PYTAĆ, jaki obiekt i jaka ODLEGŁOŚĆ jest w tym punkcie. Cytat: „The cursor tool, by contrast, gives every model a large uplift on manipulation—for Mythos Preview, success on the 10-task subset goes from 6% to 32%.”
  - mapy głębi (półprzezroczysta mapa ciepła na obrazie) i nakładki segmentacji z etykietami: „roughly neutral” — „They convey the right kind of information, but the signal seems too diffuse to help reliably.”
  - Lokomocja (Go2): środkowy celownik na obrazie i mapa głębi ≈ neutralne (głębia lekko szkodzi silniejszym modelom); „compass” (kierunek w stopniach jako TEKST) bije wszystko. Wniosek autorów: „models mainly need better orientation, not a different view of the scene”.
  - Zamiana obrazu na opis tekstowy (Gemini 3.1): starszym Claude pomaga, Opus 4.6/4.7 lekko szkodzi => nowsze modele czytają z pikseli więcej niż daje opis.
- Opóźnienia (dodatek, bez formalnego badania): bez rozumowania 2–8 s (tekst), 5–15 s z 1–2 obrazami; Opus 4.6/4.7 z wysokim rozumowaniem 15–60 s, ogony 60–180 s.
- WNIOSEK dla nas: (1) narzędzie, które ODDAJE liczbę metryczną dla wskazanego miejsca, działa; (2) nakładki „do oglądania” (mapa głębi, kolorowa segmentacja) — nie; (3) metryczną informację lepiej podać tekstem/liczbą niż obrazem.

### L4. Inne źródła o wskazywaniu (2026) [ABS, chyba że zaznaczono]
- VIA: Visual Interface Agent — arXiv 2607.11119 (VII.2026) [ABS]: robot jako „GUI” dla agenta komputerowego; agent „probe pixels of interest with mouse-like tools” i ustawia wirtualny chwytak; zero-shot, sim + prawdziwy manipulator mobilny; „Performance scales well with the size and strength of the underlying FMs”. Wg RoboARCade: 96.7% na 3 zadaniach LIBERO-Goal (mała próba).
- Low-Cost Post-Training for Faster Pointing — arXiv 2612.06627 (3.12.2026) [ABS]: punkt jako cyfry w JSON = 21–28 tokenów; po douczeniu 2 tokeny/punkt; Moondream 3.1: 5.0 ms na kolejny punkt; PointArena +4.5 do +18.4 pkt dla Gemma 4 / Qwen3.5 (2B–9B). => małe otwarte modele wskazują szybko (ms), nadają się na lokalne narzędzie.
- PointRL — arXiv 2608.25299 [ABS]: Qwen3.5-4B na PointArena 56.11% → 65.58% po RL.
- PointArena 2026 (konkurs): 2. miejsce 77.2% overall (2606.29850) [ABS] — pułap 2026 dla wyspecjalizowanych systemów ~77% trafień w maskę.
- Small VLMs as pointing decision models — arXiv 2611.38866 [ABS]: rozkład prawdopodobieństwa po cyfrach współrzędnych daje mapę pewności i „samosprawdzenie” (czy umiem wskazać precyzyjnie); 0.8B na Raspberry Pi 5.
- Claude (jakakolwiek wersja 4.x/5.x) na Point-Bench / PointArena / RefSpatial / Where2Place z liczbami — NIE ZNALAZŁEM. Jedyny pomiar Claude-z-narzędziem-wskazywania: L3 (kursor 6% → 32%, Mythos Preview).

### L5. Podpowiedzi wizualne: siatki, znaczniki [PEŁNY częściowo / ABS]
- MOKA 2403.03174 [PEŁNY częściowo]: kamera Z GÓRY (top-down) + głębia; VLM (GPT-4V) wybiera spośród narysowanych kropek-kandydatów na obiektach (czerwone/niebieskie) i z siatki 5×5 pól opisanych a–e (kolumny) i 1–5 (rzędy) dla punktów w powietrzu; WYSOKOŚĆ punktu w powietrzu model podaje osobno. Punkty na obiektach → 3D z zarejestrowanej głębi. Uzasadnienie autorów: „VLMs are better at multiple-choice problems than directly producing continuous-valued locations”. Liczby ablacji siatki — nie odczytałem (tabela w dodatku C-A).
- Grid-Augmented Vision 2411.18270 [PEŁNY częściowo]: siatka 9×9 (czarna, przezroczystość 0.3) na COCO 2017: IoU 0.27 → 0.56 („107.4%”), GIoU 0.18 → 0.53. UWAGA: to model trenowany na obrazach z siatką (piszą o koszcie „during both training and inference”), NIE zero-shot model frontier — nie przenosić liczby wprost.
- Scaffold prompting 2402.12058 [ABS]: matryca kropek z współrzędnymi tekstowymi na obrazie; lepsze niż GPT-4V + tekstowy CoT na zadaniach wizualnych (liczb nie czytałem).
- Anthropic (L3): celownik na obrazie i nakładka głębi ≈ neutralne dla Claude; narzędzie zwracające liczby — duży zysk.
- Pomiarów siatki/linijki/osi dla Claude z liczbami w sterowaniu ramieniem — NIE ZNALAZŁEM. Pomiarów specyficznych dla kamery z góry poza MOKA — NIE ZNALAZŁEM.

### L6. Fiducial Exoskeletons (FidEx) — arXiv 2601.08034 (I.2026) [PEŁNY częściowo: Tabele I–III, sek. IV] — kalibracja taniego ramienia SO-100 jednym zdjęciem
- Pomysł: na każdy człon ramienia nakładka z druku 3D ze znacznikiem ArUco o znanej geometrii. Z JEDNEGO zdjęcia RGB: pozycja kamery względem podstawy (= poza znacznika podstawy), pozy członów, kąty stawów (optymalizacja zgodna z kinematyką; opcjonalnie start z enkoderów) i KALIBRACJA offsetów stawów. Zastępuje klasyczną kalibrację ręka–oko (wiele póz, zależna od dokładnej kinematyki).
- Sprzęt: SO-100 (~100 $; poprzednik SO-101 o tej samej idei serw). Kod i pliki do druku opublikowane.
- Tabela II (vs Dr. Robot): błąd położenia kamery 0.0053 m (5.3 mm) vs 0.7392 m; obrót kamery 0.2148° vs 109.36°; czas 0.0427 s vs 4.9311 s; stawy (L2) 0.0855 vs 3.3852.
- Tabela I (sterowanie, końcówka, jednostki w tabeli nie odczytane — podaję surowo): „Eff. Trans” Naive Move .37 → Ours w/o Delta .22 → Ours w/ Delta .21; tekst: estymacja stanu końcówki −75% błędu, sterowanie −40% samą rekalibracją, −45% z korektą delta (ruch → zdjęcie → dopchnięcie o różnicę).
- Chwyt analityczny (IK) krążka z ArUco: 9/10 z kalibracją FidEx vs 4/10 z typową ręczną kalibracją „middle-pose” LeRobot. => Sama kalibracja stawów zmienia chwyt z 40% na 90% bez żadnego modelu językowego.
- Tabela III: przy zasłonięciu 1/3/4 znaczników IoU 0.88/0.87/0.87 (z enkoderami) — odporne na częściowe zasłanianie.

### L7. Głębia z taniego sprzętu i z jednego obrazu [PEŁNY: tabele; ABS gdzie zaznaczono]
- Depth Pro 2410.02073, Tabela 1 (zero-shot metryczna głębia, δ1 = % pikseli z błędem względnym < 25%; wyżej lepiej): Sun-RGBD (wnętrza): Depth Pro 89.0, UniDepth 95.8, ZoeDepth 85.7, Depth Anything 85.0, Metric3D v2 75.6, Depth Anything v2 72.4. Middlebury: Depth Pro 60.5, DA v2 37.2. Czas: 2.25 Mpx w 0.3 s na GPU (abstrakt).
  => WNIOSEK: kryterium „błąd < 25%” spełnia 60–96% pikseli. Przy 40 cm 25% = 10 cm. Monokularna głębia metryczna bez kalibracji NIE da dokładności centymetrowej na 30–60 cm. Nadaje się co najwyżej do kształtu względnego, po dopasowaniu skali do znanej płaszczyzny (stół).
- Prompt Depth Anything 2412.14015, Tabela 1 (ARKitScenes, nagrania iPhone, odległości pokojowe; L1 i RMSE w metrach): surowa głębia iPhone LiDAR („ARKit Depth”) L1 0.0251 / RMSE 0.0424; PDA (LiDAR jako podpowiedź dla Depth Anything) 0.0135–0.0161 / 0.032–0.038; modele monokularne bez LiDAR np. Metric3D v2 0.1777 / 0.2766, ZoeDepth 0.6158; po wyrównaniu do LiDAR (RANSAC) DA v2 0.0716, Metric3D v2 0.0626. => iPhone LiDAR ≈ 2.5 cm średniego błędu na scenach pokojowych; fuzja z modelem ≈ 1.4–1.6 cm. Pomiarów dla 30–60 cm w tej tabeli brak.
- Mobile-LIO 2611.30166 [ABS]: głębia iPhone do 3 m różni się od skanu laserowego o medianę 1.8–2.3 cm; 20–54 cm błędu przy 5–7 m.
- Depth Anything 3 (2511.10647) [ABS]: geometria z dowolnej liczby widoków, lepsza od DA2 w głębi monokularnej i od VGGT (+25.1% dokładności geometrii) — liczb dla bliskiego zasięgu brak.
- MoGe-2 2507.02546 [ABS]: metryczna mapa punktów z jednego obrazu; liczby nieczytane.

### L8. Detektory / segmentatory jako narzędzia; opóźnienia na laptopie [ABS / SNIPPET]
- Moondream 3.1: 5.0 ms na każdy kolejny punkt (wg 2612.06627 [ABS]; sprzęt nie podany w abstrakcie, prawdopodobnie GPU, NIE Mac).
- Grounded SAM 2 (Grounding DINO + SAM 2): średnio 510 ms vs 210 ms FastSAM + YOLOE — strona projektu RTSM [SNIPPET]; sprzęt nie podany (instalacja pod CUDA) — to NIE jest wynik dla Apple Silicon.
- Florence-2-Edge FP16: 70.2 ms p50 na Neural Engine M4 (Core ML) — nieformalna tabela [SNIPPET], nie recenzowane.
- MacBook Air M2: operacje nieobsługiwane przez MPS spadają na CPU i dramatycznie zwiększają opóźnienie (badanie YOLO/RT-DETR) [SNIPPET].
- Zmierzone opóźnienia Grounding DINO, OWLv2, SAM 2/3 na M1–M4 w recenzowanym źródle — NIE ZNALAZŁEM. Trzeba zmierzyć samemu (stały rozmiar wejścia, rozgrzewka, p50/p95).
- Jak to podłączyć do agenta (z L2, L3, poprzednich notatek): narzędzie przyjmuje tekst/ID/piksel, ZWRACA LICZBY (mm, etykieta), nie kolorowy obraz. Anthropic: nakładki segmentacji ≈ neutralne, kursor zwracający obiekt + odległość = duży zysk. EmbodiedBench (poprzednie notatki): numerowane ramki +8–12 pkt.
- Wskazówka z PointArena (L1): krótkie polecenie z jasno zdefiniowanym układem współrzędnych; bez łańcucha myśli przy samym wskazywaniu.

### L9. Tania kalibracja dla SO-101 [PEŁNY / SNIPPET]
- FidEx (L6): najlepszy znaleziony pomiar dla taniego ramienia: kamera–podstawa 5.3 mm / 0.21° z jednego zdjęcia; chwyt 9/10 vs 4/10 przy ręcznej kalibracji stawów LeRobot.
- LeRobot: kalibracja = mapowanie zakresów enkoderów stawów (przesuwanie każdego stawu przez zakres); kalibracji kamera–robot ani wysokości stołu w dokumentacji NIE ZNALAZŁEM [SNIPPET z learn.arm.com i huggingface.co/docs/lerobot/so101].
- Forum OpenCV „Eye To Hand Calibration Using LeRobot” [SNIPPET]: SO-101 + nieruchomy RealSense + funkcja hand-eye z OpenCV; błąd reprojekcji ~0.025 (jednostka niepodana), dokładności fizycznej w mm NIE podano; autor narzeka, że mała liczba stopni swobody SO-101 utrudnia zebranie zróżnicowanych póz (klasyczna kalibracja ręka–oko potrzebuje obrotów wokół różnych osi).
- VLA-REPLICA 2605.20774 [SNIPPET]: kamery ustawiane ręcznie aż nakładka zgadza się z obrazem wzorcowym — powtarzalność, nie pomiar metryczny.
- „Touch-off” wysokości stołu przez obciążenie / błąd pozycji serwa STS3215 — publikacji z liczbami NIE ZNALAZŁEM. W układzie użytkownika jest już „zatrzymanie przy oporze” — to wystarcza jako czujnik dotyku (mój wniosek, niezmierzony).
- Dokumentacji OpenCV (calibrateHandEye) i strony NVIDIA „Calibrating the SO-101” nie udało się pobrać z tej sieci — nieczytane.

### L10. Głębia z iPhone — dokładność na krótkim dystansie [SNIPPET]
- TrueDepth (przedni, iPhone X): w publikacjach dokładność „below a millimeter in a close measuring range”, zasięg roboczy do ~40–50 cm (Breitbarth i in., SPIE 2019; preprint Zeiss 2201.10865 krytykuje powtarzalność wcześniejszych pomiarów) [SNIPPET]. Tabeli błędu dla 30 / 50 cm NIE ZNALAZŁEM.
- LiDAR iPad Pro 2020: odchylenie standardowe < 0.5 cm w zakresie 0.2–5 m [SNIPPET].
- ARKitScenes (L7): surowa głębia iPhone LiDAR L1 ≈ 2.5 cm w skali pokoju.

---
# SYNTEZA

## 0. Najważniejsze (krótko)
1. „Wskaż, nie szacuj” ma bezpośredni dowód dla Claude: narzędzie-kursor zwracające obiekt i ODLEGŁOŚĆ w miejscu wskazanym przez model podniosło sukces Claude Mythos Preview na 10 zadaniach LIBERO z 6% do 32% (Anthropic, VII.2026). Nakładki „do oglądania” (mapa głębi, kolorowa segmentacja, celownik) były ≈ neutralne. => Liczby z narzędzia, nie obrazki.
2. Surowe wskazywanie pikseli przez ogólne modele jest średnie: Claude (3.x) „consistently underperform” na Point-Bench; wyspecjalizowane systemy 2026 ~77% trafień w maskę; małe modele (Molmo, Moondream, Qwen3.5) wskazują w milisekundach. Liczb dla Claude 4.x/5.x na benchmarkach wskazywania — NIE ZNALAZŁEM. Bezpieczniej: model wybiera NUMER (ID kandydata z detektora / pole siatki), a geometrię liczy narzędzie (MOKA: „VLMs are better at multiple-choice problems”).
3. Interfejs 3D „wskaż i ustaw” (VIA) daje Fable 5.1 +6.8 pkt (36.8 → 43.6%) przy +67% kosztu (RoboARCade). Modele same rozpoznają chybienia o 3–15 mm — brakuje im narzędzia, które zamieni to na korektę.
4. Kalibracja taniego ramienia ma największy zmierzony efekt bez żadnego LLM: FidEx na SO-100 — chwyt 9/10 vs 4/10, kamera–podstawa 5.3 mm z jednego zdjęcia.
5. Głębia z jednego obrazu (Depth Anything V2, Depth Pro, Metric3D v2) NIE da centymetrów na 30–60 cm (miara δ1 = błąd < 25%: 60–96% pikseli). iPhone LiDAR ≈ 2.5 cm średnio (sceny pokojowe), TrueDepth sub-mm z bliska [SNIPPET]. Dla płaskiego blatu homografia z kamery z góry jest prostsza i dokładniejsza niż jakakolwiek głębia.

## 1. Rejestr poprawek (co, dowód, koszt)
| # | Poprawka | Dowód (liczby) | Koszt | Uwagi dla SO-101 użytkownika |
|---|---|---|---|---|
| A | Homografia blatu z kamery iPhone z góry + narzędzie `pixel_to_xyz(u,v, wysokość_obiektu)` | pośredni: PointArena Point-Act (piksel + głębia → chwyt), MOKA (top-down), Auriga narzędzia geometrii 30→46/50 (poprzednie notatki) | 4 znaczniki ArUco na rogach maty (lub arkusz ChArUco), ~1–2 h | rozwiązuje skalę piksel→mm i oś „wzdłuż ramienia” (z góry ta oś jest w płaszczyźnie obrazu, nie w głębi). Uwaga paralaksa: punkt na wierzchu obiektu o wysokości h, w odległości r od punktu pod kamerą na wysokości H przesuwa się o r·h/H (np. H=600 mm, r=200 mm, h=20 mm → 6.7 mm — MOJE WYLICZENIE) — rzutować na płaszczyznę z = wysokość wierzchu, nie z = 0. |
| B | „Touch-off”: końcówką chwytaka dotknąć 4–9 punktów maty (powolne zejście, stop przy oporze), zapisać z i (x,y) z modelu nominalnego → mapa korekt | FidEx: lepsza kalibracja stawów → chwyt 4/10 → 9/10, błąd sterowania −40% / −45%; publikacji o dotyku przez obciążenie serwa NIE ZNALAZŁEM | 30–60 min, zero sprzętu | ustala z maty (11–18 mm) i lokalne przesunięcia IK 1–3 cm; te same dotknięcia wiążą układ maty (A) z układem podstawy. |
| C | Kursor / sonda: model wskazuje miejsce na obrazie z góry (lub nadgarstka), narzędzie odsyła tekstem etykietę + (x,y,z) mm + odległość od chwytaka | Anthropic: kursor 6% → 32% (Mythos Preview, LIBERO-10), głębia/segmentacja ≈ 0 | mały, jeśli jest A | najbliższe literalnemu „point, don't estimate” zmierzonemu na Claude. |
| D | Detektor open-vocabulary (OWLv2 / Grounding DINO / Moondream / Florence-2) → numerowane kandydaty (Set-of-Mark) na obrazie z góry; model zwraca ID; narzędzie zwraca środek w mm | EmbodiedBench: numerowane ramki +8.3 do +12.5 pkt (Claude-3.5-Sonnet 29.2 → 37.5%); MOKA; Claude słaby w surowym wskazywaniu (PointArena) | pół dnia; opóźnienie na Macu NIEZMIERZONE w literaturze (setki ms dla Grounded SAM 2 na nieznanym sprzęcie) | płaskie płytki i tkanina — sprawdzić, czy detektor je w ogóle widzi; jeśli nie, zostaje A+C. |
| E | Znacznik ArUco na chwytaku (lub FidEx) + korekta „delta”: po ruchu do pozycji nad celem (zanim nadgarstek zasłoni cel) zmierzyć rzeczywiste xy chwytaka kamerą z góry i dopchnąć o różnicę | FidEx: kamera–podstawa 5.3 mm; korekta delta dodatkowe −5% błędu; Auriga: stop przy rozbieżności 34 → 36/50 | wydruk znacznika, 2–4 h | rozwiązuje zasłanianie: cel zapamiętany w mm PRZED podejściem, ostatnie centymetry pionowo w dół na skalibrowanym IK. |
| F | Głębia: iPhone LiDAR/TrueDepth lub model monokularny | LiDAR ~2.5 cm (pokój), TrueDepth sub-mm z bliska [SNIPPET]; monokular δ1 tylko 60–96% | średni (aplikacja do strumienia głębi) | potrzebne dopiero przy obiektach na obiektach; dla blatu A+B wystarczają. |
| G | Interfejs typu VIA (chmura punktów + wirtualny chwytak + podgląd) | Fable 5.1 +6.8 pkt, koszt +67% (RoboARCade) | duży | za drogi na teraz. |
| — | Siatka / linijka / osie narysowane na obrazie dla Claude | pomiarów dla Claude w sterowaniu NIE ZNALAZŁEM; celownik ≈ neutralny (Anthropic); siatka 9×9 IoU 0.27 → 0.56 tylko dla modelu trenowanego (2411.18270) | bardzo mały | tanie do przetestowania, ale literatura nie obiecuje zysku dla Claude; lepiej siatka z NAZWANYMI polami (a–e × 1–5, MOKA) jako wybór wielokrotny niż „odczytaj mm z linijki”. |

## 2. Ranking dla tego układu (koszt vs oczekiwany zysk) i jak zmierzyć
1. **A + B razem: homografia maty z kamery z góry + touch-off z maty** (najtańsze, usuwa trzy zaobserwowane błędy: skalę, wysokość maty, głębię wzdłuż osi). Pomiar bez ruchu ramienia: 20 statycznych zdjęć z obiektami / kostką ArUco w znanych miejscach (linijka) — błąd w mm (a) gdy model sam podaje mm (obecnie), (b) gdy model podaje piksel, a homografia liczy mm; cel: mediana < 5 mm. Touch-off: dotknąć 5 NOWYCH punktów i zmierzyć błąd z (mm) przed/po korekcie.
2. **C: kursor/sonda zwracająca liczby** (jedyny pomiar na Claude: 6% → 32%). Pomiar statyczny: ten sam zestaw zdjęć — po ilu zapytaniach kursora model trafia w obiekt i z jakim błędem mm; potem na ramieniu: odsetek podejść, w których chwytak kończy ≤ 5 mm od środka celu.
3. **E: ArUco na chwytaku + korekta delta przed ostatnim zejściem** (zasłanianie i błąd IK 1–3 cm). Pomiar bez LLM: 20 poleceń `move_xyz` nad matą — zadane vs zmierzone kamerą xy (mm), przed i po jednej korekcie delta.
4. **D: detektor → numerowane kandydaty, model wybiera ID** (zamiast surowego piksela). Pomiar statyczny: na 30 zdjęciach odsetek poprawnych ID i błąd środka w mm vs surowe wskazanie piksela przez Claude; plus zmierzone p50/p95 opóźnienia detektora na Macu użytkownika.
5. **F: głębia z iPhone** tylko jeśli A–E nie wystarczą (obiekty piętrowe). Pomiar: głębia w 10 punktach na 30–60 cm vs linijka.
(G — interfejs VIA — odłożyć: +6.8 pkt przy +67% kosztu.)

## 3. Ograniczenia
- Brak liczb dla Claude 4.x/5.x na Point-Bench/PointArena/RefSpatial/Where2Place — NIE ZNALAZŁEM. Wynik kursora (Anthropic) to symulacja Franka, Mythos Preview; dla Opus 5.5 / Fable 5.2 na SO-101 nie zmierzono.
- Liczby głębi z iPhone dla 30–60 cm tylko ze snippetów. Opóźnienia detektorów na Apple Silicon — brak wiarygodnych źródeł.
- Strony OpenCV, NVIDIA (SO-101), forum OpenCV nie dały się pobrać z tej sieci; x.com, HN pominięte.
- Paralaksa (r·h/H) i rozdzielczość mm/piksel — moje wyliczenia, nie źródła.

## Źródła
- Anthropic, „Claude plays robotics” (9.07.2026): https://www.anthropic.com/research/claude-plays-robotics
- RoboARCade 2611.08209; VIA 2607.11119; PointArena 2505.09990; RoboRefer 2506.04308; 2612.06627; 2608.25299; 2606.29850; 2611.38866
- MOKA 2403.03174; Grid-Augmented Vision 2411.18270; Scaffold 2402.12058
- FidEx 2601.08034; VLA-REPLICA 2605.20774; forum.opencv.org/t/eye-to-hand-calibration-using-lerobot/24195 [SNIPPET]; huggingface.co/docs/lerobot/so101 [SNIPPET]
- Depth Pro 2410.02073; Prompt Depth Anything 2412.14015; Depth Anything V2 2406.09414; Metric3D v2 2404.15506; Depth Anything 3 2511.10647; MoGe-2 2507.02546; Mobile-LIO 2611.30166; TrueDepth: arXiv 2201.10865 i SPIE 11144 [SNIPPET]
- RTSM benchmarks (calabi-inc.github.io/rtsm/benchmarks) [SNIPPET]
