# Ruch dopasowany do otoczenia: postacie i roboty, które omijają, przeskakują, siadają (stan na 2026-12-09)

Etykiety: [PEŁNY] = przeczytany pełny tekst (HTML arXiv / strona projektu), [ABS] = tylko streszczenie (arXiv API), [SNIPPET] = tylko fragment z wyszukiwarki. [WNIOSEK] = moje wnioskowanie. „NIE ZNALAZŁEM” = szukałem, nie ma.
Notatka kompletna (2026-12-09). Wszystkie lata podane przy pracach; „starsze” = sprzed 2025.

## 0. ARDY — czy ma jakiekolwiek wejście sceny?

### Takeaway
Nie. ARDY (arXiv 2607.08741) przyjmuje tylko tekst, historię ruchu i ograniczenia przestrzenne (tor/punkty miednicy, pozy kluczowe, pozycje końcówek, kontakty stóp). Nie ma chmury punktów, mapy wysokości ani przeszkód.

### Cited Findings
- Wejścia modelu: tekst (koder LLM2Vec na Llama-3-8B-Instruct), historia ruchu (do 8 s w demo), cele przestrzenne z maską binarną: klatki kluczowe i tor miednicy 2D, pozy całego ciała, rzadkie pozycje/obroty końcówek, klatki kontaktu stóp; brak wejścia sceny (chmura punktów, mapa wysokości, przeszkody, obiekty) [PEŁNY] — [arXiv 2607.08741 HTML](https://arxiv.org/html/2607.08741v1)
- „Scena” pojawia się tylko jako układ współrzędnych („constraints defined within the global scene space”) i jako etykieta kontaktu stopy z podłogą, którą model sam generuje (to cecha ruchu, nie wejście terenu) [PEŁNY] — [arXiv 2607.08741](https://arxiv.org/html/2607.08741v1)
- Ograniczenia wg autorów: „ARDY is a purely kinematic model and lacks awareness of physical dynamics”; ślizganie stóp i drgania; przyszły kierunek: zintegrować fizykę [PEŁNY] — [arXiv 2607.08741](https://arxiv.org/html/2607.08741v1)
- Praca nie opisuje własnego wdrożenia na Unitree G1 ani regulatora śledzącego; w bibliografii cytuje BeyondMimic, SONIC i ResMimic (regulatory śledzące) oraz prace o interakcji ze sceną (LINGO = Jiang i in. 2024b; Zhao i in. 2023) tylko jako prace pokrewne [PEŁNY] — [arXiv 2607.08741](https://arxiv.org/html/2607.08741v1). Wariant G1 istnieje jako karta modelu (szkielet G1, 34 stawy, 25 kl./s) — [HF ARDY-G1](https://huggingface.co/nvidia/ARDY-G1-RP-25FPS-Horizon52) (wg notatki ardy_nvidia.md).

## 1. Warstwa kinematyczna: generatory ruchu „widzące” scenę (scena jako chmura punktów / siatka zajętości / mapa wysokości)

Słowniczek: **kinematyczny** = model wypluwa same pozy (położenia stawów) bez symulacji sił — może „przeniknąć” przez meble, ślizgać stopami. **Siatka zajętości (occupancy/voxel grid)** = sześcian podzielony na kostki z 0/1 „tu jest przeszkoda”. **Penetracja** = o ile ciało wchodzi w obiekt (miara błędu). **Autoregresyjny** = generuje kawałek po kawałku, każdy dalszy na podstawie poprzednich.

### Takeaway
Scena wchodzi do tych modeli jako lokalny „sześcian zajętości” wokół postaci i celu (TRUMANS, LINGO) albo chmura punktów całej sceny (HUMANISE, „Move as You Say”), kodowana transformerem/PointTransformerem i podawana obok tekstu. Dane są małe (15–16 h mocap) lub syntetyczne (AMASS „wklejony” w skany ScanNet). Mierzą penetrację, kontakt, odległość do celu — żaden z przeczytanych nie mierzy „przeszedł przez przeszkodę wspinając się/przeskakując”; omijają i siadają.

### Cited Findings
- **HUMANISE (NeurIPS 2022, starsze)**: syntetyczny zbiór — sekwencje ruchu z AMASS wyrównane (dopasowane) do scen 3D ze ScanNet, opisy generowane automatycznie (np. „sit on the armchair near the desk”); model warunkowany sceną i tekstem [ABS] — [arXiv 2210.09729](http://arxiv.org/abs/2210.09729v1). Opisy z Sr3D; zbiór „constrained by a narrow scope of action types and fixed-form utterances” (krytyka w pracy „Move as You Say”) [PEŁNY] — [arXiv 2403.18036](https://arxiv.org/html/2403.18036v1)
- **SceneDiffuser (CVPR 2023, starsze)**: jeden dyfuzyjny model warunkowany sceną do generowania póz/ruchu człowieka, chwytów, planowania ścieżki i ruchu ramienia robota; łączy generację, optymalizację „fizyczną” (koszty kolizji) i planowanie celu w jednym procesie odszumiania [ABS] — [arXiv 2301.06015](http://arxiv.org/abs/2301.06015v1)
- **„Move as You Say, Interact as You Can” (CVPR 2024)**: scena = kolorowa chmura punktów zmniejszona do **8 192 punktów**; wstępnie wytrenowany Point Transformer daje 32-wymiarowe cechy punktów → model dyfuzyjny przewiduje „mapę afordancji” (affordance = gdzie w scenie da się coś zrobić; tu: odległości 6 stawów — miednica, dłonie, stopy, szyja — do punktów sceny), a drugi model dyfuzyjny generuje z niej ruch [PEŁNY] — [arXiv 2403.18036](https://arxiv.org/html/2403.18036v1)
  - Wyniki na HUMANISE: odległość do celu 0,156 vs 0,422 (bazowy cVAE); kontakt 96,04% vs 84,06%; „bez kolizji” 99,70% vs 99,77% (czyli praktycznie bez różnicy); brak wskaźnika sukcesu i penetracji [PEŁNY] — [arXiv 2403.18036](https://arxiv.org/html/2403.18036v1)
  - Autorzy: „data limitation remains a critical hurdle” [PEŁNY] — tamże
- **TRUMANS (CVPR 2024)**: zbiór > 15 h mocap, 100 scen wewnętrznych, 1,6 mln klatek (30 Hz), 7 osób, 20 typów obiektów; augmentacja (każdy obiekt w 2 wariantach, > 200 modeli ludzi do renderu) [PEŁNY] — [arXiv 2403.08629](https://arxiv.org/html/2403.08629v2)
  - Jak wchodzi scena: binarna siatka voxeli; lokalna siatka wokół pod-celu, w pionie 0–1,8 m, obrócona wg kierunku miednicy, dzielona na „łatki” w płaszczyźnie xy (wysokość jako kanały) i kodowana ViT (Vision Transformer) [PEŁNY] — tamże
  - Wyniki (ustawienie statyczne): kontakt 0,992; penetracja średnia 1,820 / maks. 11,74; wskaźnik „odróżnialności od mocap” 0,258 (vs SceneDiffuser 0,645, GMD 0,871); bez augmentacji penetracja maks. 15,52 [PEŁNY] — tamże
  - Badanie z 31 osobami: „tylko około ćwierć” uczestników odróżnia ruch od mocap (szansa losowa 1/5) [PEŁNY] — tamże
  - Szybkość: odcinek 1,6 s (10 kl./s) w 0,7 s na A800; trening 48 h, 500 tys. kroków na 4×A800 [PEŁNY] — tamże
  - Ograniczenie: nie tworzy zachowań spoza zbioru (przykład autorów: schodzenie ze stołu) — **przeskakiwanie/wspinanie nie oceniane** [PEŁNY] — tamże
- **LINGO (SIGGRAPH Asia 2024, „Autonomous Character-Scene Interaction Synthesis from Text Instruction”)**: zbiór 16 h, 120 scen, 40 typów ruchów; nagrany w VR — aktor widzi wirtualną scenę w goglach, ruch z VICON 30 kl./s [PEŁNY] — [arXiv 2410.03187](https://arxiv.org/html/2410.03187v2)
  - Jak wchodzi scena: dwa sześciany 32×32×32 voxeli o boku 1,2 m (kostka ≈ 3,75 cm): „bieżący” wokół miednicy i „przewidujący” 0,8 m przed postacią w stronę celu (lub przy obiekcie); razem 64 kanały 32×32 → łatki 8×8 → ViT (6 warstw) → jeden token 512-wym. obok tekstu [PEŁNY] — tamże
  - Wyniki (chodzenie, 100 par start–cel): odsetek penetracji sceny 0,038 vs TRUMANS 0,048; penetracja średnia 0,402 vs 1,011; maks. 0,948 vs 7,441; ślizg stóp 0,432 vs 0,472. Sięganie: błąd 0,061 vs GOAL 0,156. **Brak wskaźnika sukcesu** [PEŁNY] — tamże
  - Ograniczenie: „does not guarantee a perfect physical plausibility”; przeskakiwanie/wspinanie nie omawiane — tylko omijanie i „subtle body adjustments” [PEŁNY] — tamże
- **Sitcom-Crafter (2024)**: system 8 modułów (fabuła → polecenia → ruch); moduł interakcji człowiek–człowiek w scenie unika kolizji, syntetyzując punkty pola odległości (SDF = signed distance function, funkcja „jak daleko do powierzchni”) wokół przestrzeni ruchu — „bez dodatkowego zbierania danych”; chód i interakcję ze sceną biorze z istniejących metod [ABS] — [arXiv 2410.10790](http://arxiv.org/abs/2410.10790v2)

### Inferences
- [WNIOSEK] W warstwie kinematycznej „przeskok przez klocek” zaszedłby tylko wtedy, gdy (a) model dostaje siatkę zajętości/wysokości przed sobą i (b) w danych treningowych są przykłady przekraczania przeszkód. W TRUMANS/LINGO danych tego typu nie ma (sceny mieszkalne), więc najpewniej obejdą klocek albo „wejdą” w niego (penetracja), a nie przeskoczą.
- [WNIOSEK] Miary są „miękkie” (penetracja w cm, kontakt) — nikt nie raportuje „ile razy postać przewróciłaby się w fizyce”.

### Gaps
- HUMANISE: liczby (motions/sceny) nie odczytane z pełnego tekstu (wersja 2022 bez HTML) — znane mi z pamięci ≈19,6 tys. ruchów, 643 sceny — NIE ZWERYFIKOWANE w tej sesji.
- Prace kinematyczne 2025–2026 z terenem/przeszkodami: patrz niżej (PARC itp.), jeśli znalezione.

## 2. Warstwa fizyczna (symulowane postacie): prior ruchu + RL + percepcja (mapa wysokości)

Słowniczek: **RL (uczenie ze wzmocnieniem)** = polityka uczy się metodą prób i błędów w symulatorze, za nagrodę (np. „trzymaj się wzorca ruchu”). **Regulator śledzący (tracker)** = sieć, która dostaje docelową pozę/ruch i liczy momenty/cele stawów, żeby symulowane ciało to wykonało bez upadku. **Mapa wysokości (height map/height scan)** = siatka punktów wokół postaci, w każdym wysokość podłoża — najprostszy „wzrok” na teren. **Destylacja (DAgger)** = uczeń (często z gorszymi czujnikami) uczy się naśladować nauczyciela, który widzi więcej. **Prior ruchu** = wiedza „jak wygląda naturalny ruch” z mocap lub z generatora tekst→ruch.

### Takeaway
Wzorzec jest jeden: (1) kinematyczny generator albo zbiór mocap mówi „jak ruch ma wyglądać”, (2) polityka RL w symulatorze fizyki mówi „jak to wykonać bez upadku”, (3) percepcja (mapa wysokości 16×16 itp.) wchodzi do polityki RL i/lub do generatora. Gdy percepcji brak (CLoSD), postać idzie tam, gdzie plan każe — nie omija i nie przeskakuje. Gdy jest, ale dane nie mają przeskoków (MaskedMimic), postać „udaje zwykły chód” na nierównym terenie. Przeskok/wspinanie pojawia się dopiero, gdy dane zawierają takie ruchy (PARC: mocap parkouru + generator warunkowany mapą wysokości + iteracyjna poprawka fizyką). Koszt: od 1 GPU przez ~miesiąc (PARC) do 4×A100 przez ~2 tygodnie i ~40 mld kroków symulacji (MaskedMimic).

### Cited Findings
- **MaskedMimic (NVIDIA, SIGGRAPH Asia 2024)**: jedna polityka „inpaintingu ruchu” — dostaje dowolny podzbiór celów: klatki kluczowe, tekst, obiekty, ścieżkę [ABS] — [arXiv 2409.14393](http://arxiv.org/abs/2409.14393v1)
  - Percepcja: mapa wysokości **16×16 punktów co 10 cm** (kwadrat ~1,5 m) obracana z postacią; obiekty = 8 narożników prostopadłościanu otaczającego + typ obiektu [PEŁNY] — [arXiv 2409.14393 HTML](https://arxiv.org/html/2409.14393v1)
  - Trening: etap 1 — nauczyciel (pełne śledzenie póz, RL) widzi pozy, mapę wysokości, teren/obiekty; etap 2 — destylacja DAgger do warunkowego VAE (uczeń dostaje cele z maskami). Dane: AMASS (ruch), HumanML3D (opisy tekstowe), SAMP (siadanie na obiektach) [PEŁNY] — tamże
  - Obliczenia: Isaac Gym, **16 384 równoległe środowiska na 4×A100, ~2 tygodnie; ~30 mld kroków dla nauczyciela i ~10 mld dla ucznia**; sterowanie 30 Hz, symulacja 120 Hz [PEŁNY] — tamże
  - Wyniki: śledzenie pełnego ciała na płaskim (test) 99,2% sukcesu; na **nierównym terenie (test) 95,4%** (nauczyciel 98,2%); śledzenie z samych 3 punktów VR na terenie 93,6%; lokomocja do celu 96,3% (płasko i teren); siadanie na obiekcie 96,9% (bez strukturalnego maskowania 0%) [PEŁNY] — tamże
  - Schody: tak (chodzenie po schodach przy podążaniu za ścieżką głowy); **przeskakiwanie przeszkód: nie wspomniane**; tekst bez liczbowych wyników sukcesu (tylko jakościowo) [PEŁNY] — tamże
  - Kluczowe ograniczenie: „on irregular terrain, the character tends to mimic standard walking motions rather than planning more suitable foot placements” [PEŁNY] — tamże
- **CLoSD (ICLR 2025)**: planista dyfuzyjny DiP (tekst + cel położenia stawu) w pętli zamkniętej z regulatorem śledzącym (PHC) w Isaac Gym; symulowany ruch wraca jako „prefiks” do kolejnego planu [PEŁNY] — [arXiv 2410.03441 HTML](https://arxiv.org/html/2410.03441v1)
  - **Percepcja: brak.** Ani planista, ani tracker nie dostają geometrii sceny ani mapy wysokości; jedyne „środowisko” = pozycja celu. Autorzy w przyszłych kierunkach: „introduce exteroception, i.e., vision or height maps”. Przeszkody/teren/wspinanie nie oceniane [PEŁNY] — tamże
  - Koszt: DiP trenowany 600 tys. kroków na 1×RTX 3090 (użyto checkpointu 200 tys.); tracker 62 tys. epok PPO + 4 tys. dostrajania, 3 072 środowiska na 1×A100; DiP liczy 40-klatkowy plan w 11,4 ms (10 kroków dyfuzji) [PEŁNY] — tamże
  - Sukces: dojście do celu 1,0; uderzenie obiektu 0,9; siadanie 0,88; wstawanie 0,98 (vs UniHSI 0,96 / 0,02 / 0,85 / 0,08); pętla otwarta (bez sprzężenia): siadanie 0,19, wstawanie 0,23 [PEŁNY] — tamże
- **PACER / „Trace and Pace” (NVIDIA, CVPR 2023, starsze)**: dyfuzja trajektorii pieszych (cele, prędkość, grupy, kontekst otoczenia) + fizyczny regulator humanoida na zróżnicowanym terenie; funkcja wartości z RL używana do „prowadzenia” dyfuzji ku trajektoriom omijającym kolizje i lepiej przechodzącym nierówny teren [ABS] — [arXiv 2304.01893](http://arxiv.org/abs/2304.01893v1)
- **InsActor (NeurIPS 2023, starsze)**: dyfuzyjny planista ruchu z instrukcji + mapowanie planu na sekwencję ukrytych „umiejętności” fizycznej postaci; zadania: ruch z instrukcji i dochodzenie do punktów [ABS] — [arXiv 2312.17135](http://arxiv.org/abs/2312.17135v1). Percepcja terenu w streszczeniu: brak wzmianki.
- **SuperPADL (NVIDIA, 2024)**: fizyczny tekst→ruch skalowany przez progresywną destylację wielu ekspertów RL do jednej polityki; > 5 000 umiejętności, czas rzeczywisty na konsumenckim GPU [ABS] — [arXiv 2407.10481](http://arxiv.org/abs/2407.10481v1). Teren/przeszkody w streszczeniu: brak wzmianki.
- **UniPhys (2025)**: jeden model dyfuzyjny (behavior cloning, „Diffusion Forcing”) łączy planistę i regulator; warunki: tekst, trajektorie, cele; uogólnia przez „guided sampling” [ABS] — [arXiv 2504.12540](http://arxiv.org/abs/2504.12540v1). Percepcja terenu w streszczeniu: brak wzmianki.
- **PARC (SFU + NVIDIA, SIGGRAPH 2025)** — najbliżej „przeskocz klocek”: [PEŁNY] — [arXiv 2505.04002 HTML](https://arxiv.org/html/2505.04002v1)
  - Generator kinematyczny (dyfuzja) warunkowany **lokalną mapą wysokości 31×31 (komórki 0,4 m)** + kierunkiem celu (bez tekstu); tracker RL też widzi mapę wysokości
  - Dane startowe: **14 min 7 s** mocap parkouru (wspinanie, przeskoki, skoki, bieg, schody, platformy) + 50 przestrzennych wariantów każdego klipu; potem generator tworzy ~1000–2000 nowych ruchów na iterację na nowych terenach, tracker w fizyce je „naprawia”, poprawione wracają do danych
  - Sukces trackera na niewidzianych terenach (100 ruchów testowych): iteracja 1 → 27%, 2 → 44%, 3 → 60%, 4 → **68%**; bez korekty fizyką generator wyraźnie gorszy (np. odsetek klatek ze „skokiem stawów” 18,68% vs 2,73%)
  - Koszt: **1×A6000, ok. miesiąc łącznie**; Isaac Gym 30/120 Hz; generator nie działa w czasie rzeczywistym (~12 s na 0,5 s ruchu, paczka 32)
  - Ograniczenia: tereny proceduralne (pudełka), nienaturalne zachowania nie w pełni usunięte

### Inferences
- [WNIOSEK] W postaciach fizycznych sama fizyka nie „wymyśli” skoku: tracker bez percepcji uderzy w klocek i może upaść (lub go „przepchnie”); z mapą wysokości, ale bez przykładów skoków w danych, wykona chód z wyższym krokiem albo potknie się (MaskedMimic sam to przyznaje). Skok pojawia się, gdy jest w danych i polityka/generator widzi teren.
- [WNIOSEK] PARC pokazuje tani przepis na brak danych: mały zbiór (14 min) + generator + filtr fizyki → więcej danych; to przenośne na ramię (mało demonstracji → generator → symulacja odrzuca/naprawia).

### Gaps
- PACER, InsActor, SuperPADL, UniPhys — liczby sukcesu na terenie nie odczytane (tylko streszczenia).
- „Terrain-traversal” postacie starsze (np. DeepLoco, Peng 2017) — pominięte, poza budżetem.

## 3. Prawdziwe roboty: percepcyjna lokomocja i parkour (czujniki, przepis sim-to-real, liczby)

Słowniczek: **percepcja egzoceptywna (exteroception)** = czujniki patrzące na świat (kamera głębi, LiDAR), w odróżnieniu od **propriocepcji** (czucie własnych stawów, IMU). **Kamera głębi** (np. Intel RealSense D435/D435i) = obraz, w którym każdy piksel to odległość. **Scandots** = punkty wysokości terenu z symulatora (idealna mapa wysokości, dostępna tylko w symulacji). **Sim-to-real** = przeniesienie polityki z symulatora na robota; **randomizacja domeny** = losowe zmiany tarcia, masy, opóźnień, szumu kamery w treningu, żeby robot zniósł różnice. **Motion matching** = wybór najbliższego pasującego fragmentu z biblioteki ruchów.

### Takeaway
Na prawdziwych robotach przeskok/wspinanie robi polityka RL, która widzi teren kamerą głębi (lub mapą wysokości) i była trenowana w symulatorze na tysiącach losowych przeszkód; polecenie to tylko kierunek/prędkość („idź do przodu”), a decyzję „skacz/wejdź/przekrocz” podejmuje sama polityka z obrazu głębi. Przepis jest stały od 2023: nauczyciel z idealną mapą wysokości w symulacji → uczeń z kamerą głębi (DAgger) → randomizacja szumu głębi i opóźnień → zero-shot na robocie. Modele tekst→ruch (SONIC/GEM, ARDY, Kimodo) w większości systemów nie widzą terenu; jedyny znaleziony system „tekst + wzrok” na G1 (HALO, Apple, XI 2026) siada, przechodzi przez drzwi, czołga się — ale nie przeskakuje przeszkód.

### Cited Findings
- **Extreme Parkour (CMU, IX 2023, starsze; czworonóg Unitree A1, 12 stawów)**: jedna kamera głębi RealSense D435 w „głowie”, 10±2 Hz, obraz zmniejszony do 58×87; sieć głębi 10 Hz + polityka 50 Hz na Jetson NX; stałe opóźnienie głębi 0,08 s [PEŁNY, PDF] — [arXiv 2309.14341](https://arxiv.org/pdf/2309.14341)
  - Etap 1: RL ze scandots + kierunek z punktów na trasie; etap 2: destylacja do kamery głębi, polityka **sama przewiduje swój kierunek (yaw)** wg przeszkody. Człowiek z joystickiem (wariant NoDir) zawodzi przy nagłych zmianach kierunku [PEŁNY] — tamże
  - Wyniki: wskok na przeszkodę 2× wysokości robota, skok przez szczelinę 2× długości (rysunek: 80 cm), rampa 37°, chodzenie na przednich łapach; „ours” vs wyrocznia z idealnym kierunkiem: 0,92 vs 0,94 (znormalizowana liczba osiągniętych punktów trasy); w realu 5 prób na teren i poziom, „20–80% wyższy sukces” na najtrudniejszych wariantach vs warianty bazowe [PEŁNY] — tamże
  - Koszt: **„trained on a single 3090 GPU in less than 20 hours”**; nagrody proste, „no priors” (bez danych mocap) [PEŁNY] — tamże
- **Humanoid Parkour Learning (CoRL 2024, starsze; Unitree H1, 19 stawów)**: RealSense D435i na głowie, głębia 480×640 → 48×64, 10 Hz; komputer i7 (NUC) na robocie; polityka 50 Hz, PD silników 1000 Hz [PEŁNY] — [arXiv 2406.10759 HTML](https://arxiv.org/html/2406.10759v2)
  - Nauczyciel: scandots 11×19; uczeń: CNN na głębi, DAgger; **bez priora ruchu** („no motion reference”), zamiast tego szum fraktalny terenu; PPO, 4 096 środowisk, Isaac Gym; destylacja 4×RTX 3090, 24 h [PEŁNY] — tamże
  - Sukces w symulacji (%): wskok 85, skok w dal 80, schody w górę 100, płotek 95; uczeń trenowany „od zera” bez nauczyciela: 0 / 0 / 5 / 10. Na robocie: 10 prób na konfigurację, wyniki tylko na wykresie (abstrakt: platforma 0,42 m, szczelina 0,8 m, bieg 1,8 m/s) [PEŁNY] — tamże
  - Decyzja o skoku: polityka sama wybiera umiejętność z głębi, człowiek daje tylko obrót joystickiem. Ograniczenie: „difficult to generalize to unseen terrains without further training” [PEŁNY] — tamże
- **Perceptive Humanoid Parkour, PHP (II 2026; Unitree G1)** [PEŁNY] — [arXiv 2602.15827 HTML](https://arxiv.org/html/2602.15827v2)
  - Wejście ucznia: głębia 58×87, 30 Hz + propriocepcja + **dyskretne polecenie prędkości 2D** (bez tekstu — język jako przyszła praca); nauczyciel: mapa wysokości 0,7×0,7 m
  - Dane ruchu: klipy człowieka przeniesione na G1 (OmniRetarget), lustrzane; wg tabeli III ok. 495,5 s chodu + 66,2 s parkouru (≈9,4 min — moja suma); motion matching składa z nich długie trajektorie offline; eksperci RL śledzą je, potem destylacja (DAgger + RL) do jednej polityki z głębią; 16 384 środowiska, 20 tys. iteracji
  - Robot **sam wybiera: przekroczyć, wejść, przeskoczyć (vault) albo zeskoczyć z przewrotem**
  - Symulacja: sukces 1,00 / 0,99 / 0,95 dla przeszkód 36 / 58 / 76 cm (przy 1 i 2 m/s; 500 prób na zadanie). Robot: wspięcie na 1,25 m (96% wzrostu robota 1,3 m) w 3,63 s; przeskok 0,40×0,50 m przy szczytowej 3,41 m/s; przebieg 48 s z przeszkodami przesuwanymi o ~0,5 m w trakcie — **na robocie pojedyncze pokazy, bez wskaźnika sukcesu**
  - Sim-to-real: przesunięcie/obrót kamery ±2,5 cm/±2,5°, przesunięcie głębi ±3 cm, szum gaussowski 3 cm, opóźnienie 60–80 ms, tarcie 0,4–1,3, pchnięcia
  - Ograniczenia: brak rozumienia semantycznego; wąskie pole widzenia kamery przy dużej prędkości
- **Deep Whole-body Parkour (I 2026; G1 29 stawów)**: D435i na głowie, głębia 50 Hz na Jetsonie; mapa wysokości tylko dla krytyka w treningu. Ruchy z mocap aktorów na prawdziwych przeszkodach (zeskanowanych LiDAR-em iPada): 4 ruchy (wspięcie z kolana, przeskok z przewrotem, „dive roll”, wskok do siadu), skrzynia 0,5×0,6×0,4 m. **Wybór ruchu: ręczna maszyna stanów** [PEŁNY] — [arXiv 2601.07701 HTML](https://arxiv.org/html/2601.07701v1)
  - Najważniejszy wynik dla pytania: **bez głębi przesunięcie startu o ~0,4 m daje „catastrophic failure”** przeskoku i wspięcia; z głębią 100% sukcesu w siatce ±0,6 m (symulacja). Na robocie brak liczb [PEŁNY] — tamże
- **Inne 2026 (tylko streszczenia)**: Hiking in the Wild — G1, fabryczna D435i, głębia+propriocepcja → stawy bez mapowania, do 2,5 m/s [ABS] — [arXiv 2601.07718](http://arxiv.org/abs/2601.07718v2); RPL — kilka kamer głębi, nauczyciele z mapą wysokości → transformer; w realu: stoki 20°, schody 22/25/30 cm, kamienie 25×25 cm z przerwami 60 cm, ładunek 2 kg [ABS] — [arXiv 2602.03002](http://arxiv.org/abs/2602.03002v3); Echo in the Steps — pamięć bramkowana głębi do rzadkich podpór [ABS] — [arXiv 2609.28960](http://arxiv.org/abs/2609.28960v1)
- **Perceptive BFM (VI 2026)**: zachowuje surowy ruch człowieka jako interfejs, a lokalna obserwacja terenu dopasowuje kontakty, postawę i czas; cytat: „a human motion may specify the intended behavior, but not the footholds, clearance, body height, or contact timing” [ABS] — [arXiv 2606.08059](https://arxiv.org/abs/2606.08059). **P-BFM (X 2026)**: „intencja niezależna od terenu” + „realizacja zależna od terenu”; jedna stała intencja daje różne zachowania (wysokość kroku, długość, postawa, miejsce stopy); zero-shot na G1 z głębią z robota [ABS] — [arXiv 2610.15833](http://arxiv.org/abs/2610.15833v1)
- **BeyondMimic (VIII 2025)**: śledzenie ruchu + ukryty model dyfuzyjny z „classifier guidance” (sterowanie kosztem w czasie próbkowania); omijanie przeszkody przez koszt z pola odległości SDF — na robocie „successfully detoured around the obstacle”; **skąd robot zna przeszkodę — czujnik nie podany**; ~2,5 h ruchu człowieka; horyzont 0,64 s; bez tekstu; brak liczb sukcesu dla omijania [PEŁNY, częściowo] — [arXiv 2508.08241 HTML](https://arxiv.org/html/2508.08241v4)
- **GMT (2025), ASAP (2025)**: ogólne śledzenie ruchu (adaptacyjne próbkowanie + mixture-of-experts) i korekta różnicy sim–real modelem „delta action” na G1 — bez percepcji otoczenia w streszczeniach [ABS] — [arXiv 2506.14770](http://arxiv.org/abs/2506.14770v2), [arXiv 2502.01143](http://arxiv.org/abs/2502.01143v3)
- **SONIC (NVIDIA, XI 2025)**: tracker-„model bazowy”: 700 h mocap → 611 h po filtracji, 100+ mln klatek, sieć 1,2–42 mln parametrów, **21 tys. godzin GPU (128 GPU × 7 dni)**, Isaac Lab; na G1 śledzenie 99,2% (123/124 sekwencji); planista kinematyczny (prędkość 0–6 m/s, kierunek, styl) < 5 ms na laptopie, ~12 ms na Jetson Orin; tekst przez osobny model GEM; VLA (GR00T N1.5) średnio 75% [PEŁNY] — [arXiv 2511.07820 HTML](https://arxiv.org/html/2511.07820v4)
  - **Planista ani tracker nie widzą terenu; ruchy po schodach odfiltrowano z danych jako „physically implausible” dla G1** [PEŁNY] — tamże
- **HALO (Apple, XI 2026) — jedyny znaleziony system „tekst + wzrok” na G1**: VLM (Qwen3.6-35B-A3B, 4-bit, na Mac mini M4 Pro) co ~2 s rozbija polecenie na podzadania → generator ruchu (obraz RGB 224×224 + tekst podzadania, DiT z flow matching, plan 5 s przy 30 Hz, ~3 Hz) → tracker z głębią 48×84 (D435i, 30 Hz) + propriocepcja, 50 Hz [PEŁNY] — [arXiv 2611.06908 HTML](https://arxiv.org/html/2611.06908v1)
  - Dane w 100% syntetyczne: 1 000 proceduralnych domów (Infinigen), ~300 h (tabela: 296,3 h, 162 698 epizodów); ruchy głównie z **Kimodo** (kinematyczny model dyfuzyjny NVIDIA), pchanie z mocap, czołganie z wideo telefonem
  - Koszt: synteza danych 48 h na 250×H100; generator 64×B200; tracker 4×H100, 16 384 środowiska
  - Real (6 nieznanych pomieszczeń, 360 prób): średnio **91%** — idź-do 92, siądź 85, drzwi bokiem 93, kucnij 100, czołgaj się 90, pchaj 88; łańcuchy zadań średnio 70%
  - **Przekraczanie/przeskakiwanie przeszkód: nie jest umiejętnością HALO**; ograniczenie autorów: tracker „nie wie, po co jest plan”
- **ARDY-G1 (karta modelu)**: „The model is not aware of objects in the scene around a character”; wyjście: globalna translacja korzenia + obroty stawów, 34 stawy G1, 25 kl./s; zastosowanie: „motion planning for humanoid robots”; karta **nie wskazuje regulatora śledzącego** (odsyła do kodu) [PEŁNY] — [HF ARDY-G1](https://huggingface.co/nvidia/ARDY-G1-RP-25FPS-Horizon52)

### Inferences
- [WNIOSEK] Dwie rodziny na robotach nie spotkały się w pełni: (a) „widzą, ale nie rozumieją tekstu” (Extreme Parkour, PHP, RPL, Hiking) i (b) „rozumieją tekst, ale nie widzą” (SONIC+GEM, ARDY-G1, BeyondMimic). HALO i P-BFM/Perceptive BFM (2026) to pierwsze mosty; żaden z nich nie pokazuje przeskoku przez klocek na polecenie tekstowe.
- [WNIOSEK] Koszt „widzącego” skoczka jest zaskakująco mały (A1: 1×3090 < 20 h), bo nie ma priora z mocap; koszt rośnie, gdy chce się ludzkiego stylu + wielu umiejętności (SONIC 21 tys. GPU-h, HALO setki H100).

### Gaps
- HumanoidVerse (framework sim-to-real) — NIE SPRAWDZIŁEM w tej sesji (budżet).
- Liczby sukcesu na prawdziwym robocie dla PHP i Deep Whole-body Parkour — autorzy ich nie podają (tylko pokazy).
- System „tekst + percepcja + przeskok przeszkody” na prawdziwym humanoidzie — NIE ZNALAZŁEM (wyszukiwanie wprost nie dało takiej pracy).
- Dokładne kolumny tabeli 2 w Extreme Parkour (który wiersz to „ours”) — nie rozstrzygnięte z tekstu PDF; podaję tylko liczby z tabeli 3.

## 4. Pytanie kluczowe: klocek przed postacią/robotem + „idź do przodu” — co sprawia, że go przekroczy/przeskoczy?

### Takeaway
Przekroczenie klocka wymaga trzech rzeczy naraz: **(1) coś musi klocek zobaczyć** (mapa wysokości, siatka zajętości, kamera głębi), **(2) w danych lub w treningu RL musiały być przykłady pokonywania przeszkód**, **(3) ktoś musi zamienić „widzę klocek” na ruch** — albo generator warunkowany sceną, albo polityka RL, która sama wybiera skok. ARDY nie ma (1): na „walk forward” wygeneruje prosty chód przez klocek (w animacji stopy wejdą w klocek; na robocie ze „ślepym” trackerem robot kopnie klocek lub się potknie). Może go przekroczyć tylko wtedy, gdy zewnętrzny moduł percepcji poda mu ograniczenia (tor miednicy obok klocka, pozycja/kontakt stopy nad klockiem w chwili t) — ARDY takie ograniczenia przyjmuje.

### Cited Findings
- ARDY: wejście = tekst + historia + ograniczenia (tor miednicy, pozy, końcówki, kontakty stóp); „not aware of objects in the scene” — [arXiv 2607.08741](https://arxiv.org/html/2607.08741v1), [HF ARDY-G1](https://huggingface.co/nvidia/ARDY-G1-RP-25FPS-Horizon52)
- Bez percepcji pętla zamknięta z fizyką też nie pomaga: CLoSD nie ma „exteroception”, autorzy wprost wskazują to jako brak — [arXiv 2410.03441](https://arxiv.org/html/2410.03441v1)
- Percepcja bez odpowiednich danych daje „zwykły chód” na nierównym terenie (MaskedMimic) — [arXiv 2409.14393](https://arxiv.org/html/2409.14393v1)
- Percepcja + dane parkouru + RL: PARC (68% sukcesu trackera na niewidzianych terenach po 4 iteracjach), PHP (95–100% w symulacji dla 36–76 cm, wybór „przekrocz/wejdź/przeskocz” bez tekstu) — [arXiv 2505.04002](https://arxiv.org/html/2505.04002v1), [arXiv 2602.15827](https://arxiv.org/html/2602.15827v2)
- Ten sam ruch z mocap bez głębi: przesunięcie przeszkody o ~0,4 m → katastrofa; z głębią 100% w ±0,6 m (sym.) — [arXiv 2601.07701](https://arxiv.org/html/2601.07701v1)
- Omijanie bez kamery w modelu: BeyondMimic omija przeszkodę zadaną kosztem SDF (pozycja musi być znana z zewnątrz) — [arXiv 2508.08241](https://arxiv.org/html/2508.08241v4)

### Tabela: system → jak widzi otoczenie → co steruje ruchem → czy przeskoczy klocek → ile danych/obliczeń

| System (rok) | Jak widzi otoczenie | Co steruje ruchem | Czy przekroczy/przeskoczy klocek na „idź do przodu”? | Dane / obliczenia |
|---|---|---|---|---|
| ARDY (2026) [PEŁNY] | Nie widzi („not aware of objects”) | Tekst + historia + ograniczenia (tor miednicy, końcówki, kontakty stóp) | **Nie sam z siebie** — przejdzie „przez” klocek; tak tylko, gdy zewnętrzna percepcja poda ograniczenia (np. stopa nad klockiem) | 630 h mocap; 33 ms/okno na RTX 4090 |
| HUMANISE (2022), „Move as You Say” (2024) [ABS/PEŁNY] | Chmura punktów sceny (8 192 pkt, Point Transformer) | Tekst + scena → mapa afordancji → ruch | Nie badane; dane to siadanie/podchodzenie | HUMANISE syntetyczny (AMASS+ScanNet) |
| TRUMANS (2024) [PEŁNY] | Lokalna siatka voxeli 0–1,8 m, ViT | Akcja + scena, dyfuzja autoregresyjna | Raczej obejdzie; przeskok poza danymi (nie oceniane) | 15 h mocap, 100 scen; 4×A800, 48 h |
| LINGO (2024) [PEŁNY] | Dwa sześciany 32³ (1,2 m): przy postaci i 0,8 m w stronę celu | Tekst + cel + scena | Obejdzie/„dopasuje ciało”; przeskok nie omawiany | 16 h mocap (VR), 120 scen |
| CLoSD (2025) [PEŁNY] | Brak (tylko pozycja celu) | Tekst+cel → plan dyfuzyjny → tracker RL w fizyce, pętla zamknięta | **Nie** — uderzy w klocek (fizyka nie przeniknie), możliwy upadek | HumanML3D+AMASS; 1×3090 + 1×A100 |
| MaskedMimic (2024) [PEŁNY] | Mapa wysokości 16×16, co 10 cm; obiekty jako 8 narożników | Dowolne maskowane cele (pozy, tekst, obiekty) → polityka fizyczna | Schody tak; na nierównym terenie „naśladuje zwykły chód” → przeskok wątpliwy | AMASS+HumanML3D+SAMP; 4×A100 ~2 tyg., ~40 mld kroków |
| PARC (2025) [PEŁNY] | Mapa wysokości 31×31 (0,4 m) w generatorze i w trackerze | Kierunek celu (bez tekstu) → generator → tracker RL | **Tak** (wspina się, przeskakuje), 68% sukcesu na nowych terenach | 14 min mocap + generowane; 1×A6000 ~1 mies. |
| BeyondMimic (2025) [PEŁNY częśc.] | Brak kamery w modelu; przeszkoda jako koszt SDF (pozycja z zewnątrz) | Dyfuzja ukryta + guidance + tracker; G1 | Omija (realny pokaz), przeskoku nie pokazano | ~2,5 h ruchu |
| SONIC (2025) [PEŁNY] | Brak; schody odfiltrowane z danych | Planista (prędkość, kierunek, styl) / GEM (tekst) / VLA → tracker | **Nie** | 700 h mocap; 21 tys. GPU-h |
| HALO (2026) [PEŁNY] | RGB 224×224 (generator) + głębia 48×84 (tracker) | VLM → tekst podzadania + obraz → plan 5 s → tracker z głębią | Przechodzi bokiem przez uchylone drzwi, kuca, czołga się pod stołem, siada; **przeskoku nie ma w repertuarze** | ~300 h syntetycznych, 1 000 domów; 250×H100×48 h + 64×B200 |
| Extreme Parkour (2023, A1) [PEŁNY] | Głębia D435, 58×87, 10 Hz (uczeń); scandots (nauczyciel) | Prędkość; polityka sama wybiera kierunek i skok | **Tak** — wskok 2× wysokości, szczelina 2× długości | Bez mocap; 1×3090 < 20 h |
| Humanoid Parkour Learning (2024, H1) [PEŁNY] | Głębia D435i 48×64, 10 Hz; scandots 11×19 (nauczyciel) | Joystick (obrót); polityka sama wybiera umiejętność | **Tak** — sym.: płotek 95%, wskok 85%; real: 0,42 m, szczelina 0,8 m | Bez mocap; 4096 środ.; destylacja 4×3090 24 h |
| PHP (2026, G1) [PEŁNY] | Głębia 58×87, 30 Hz; nauczyciel: skan 0,7×0,7 m | Dyskretna prędkość 2D; polityka wybiera przekrocz/wejdź/przeskocz/zeskocz | **Tak** — sym. 95–100% (36–76 cm); real: ściana 1,25 m (pokaz) | ≈9,4 min ruchu człowieka; 16 384 środ. |
| Deep Whole-body Parkour (2026, G1) [PEŁNY] | Głębia D435i 50 Hz | Klip mocap wybierany ręczną maszyną stanów + tracker z głębią | **Tak**, ale ruch wybiera człowiek; bez głębi błąd 0,4 m = katastrofa | 4 ruchy mocap; Isaac Lab |
| Perceptive BFM / P-BFM (2026, G1) [ABS] | Lokalny teren / głębia z robota | Surowy ruch człowieka lub „intencja” → polityka dopasowuje stopy, kontakty | Dopasuje wysokość kroku i stopy do terenu; skok przez klocek — nie stwierdzone w streszczeniach | brak liczb w streszczeniu |

### Inferences
- [WNIOSEK] Prosta odpowiedź dla użytkownika: model jak ARDY **nie dopasowuje się do otoczenia** — dopasowuje się do tekstu i ograniczeń. Film ARDY pokazuje płaską podłogę. Żeby postać/robot przeskoczył klocek, potrzebna jest warstwa, która widzi (kamera głębi → mapa wysokości) i albo (a) zamienia klocek na ograniczenia dla ARDY („stopa na wys. 20 cm w x=0,5 m”), albo (b) jest polityką RL wytrenowaną na przeszkodach, która sama dopasuje krok/skok. W robotach 2023–2026 działa głównie (b).
- [WNIOSEK] Najbardziej prawdopodobna architektura 2026–2027: generator „co i w jakim stylu” (tekst) + percepcyjny tracker „jak tu, na tym terenie” (P-BFM, Perceptive BFM, HALO). Granica: tracker może podnieść stopę, ale nie „wymyśli” przeskoku, jeśli plan mówi „idź” — przy wysokim klocku plan musi się zmienić (zmiana intencji), co wymaga, żeby planista też widział (HALO: RGB do generatora).

### Lekcje dla ramienia SO-101
1. **Generator ruchu z tekstu jest ślepy — potrzebny osobny „wzrok” zamieniony na ograniczenia.** Dla ramienia „klocek” to np. kubek na drodze chwytaka. Tani odpowiednik: kamera głębi (albo dwie kamery RGB + estymacja głębi) → lokalna siatka zajętości wokół chwytaka (jak LINGO 32³ na 1,2 m; dla ramienia np. 32³ na 0,4 m ≈ 1,25 cm kostki) → ograniczenia „chwytak przez punkt nad przeszkodą w chwili t” albo koszt kolizji (jak SDF w BeyondMimic). [WNIOSEK]
2. **Podział „co” / „jak tu”**: generator stylu/trajektorii (tekst) + wykonawca, który widzi scenę. Dla ramienia wykonawcą może być klasyczny planista z kolizjami + IK (ramię jest wolne i prawie quasi-statyczne, więc fizyka mniej boli niż u humanoida) — RL potrzebny dopiero do kontaktu (pchanie, chwyt). [WNIOSEK]
3. **Mało danych → generator + filtr symulacji (przepis PARC) i sceny proceduralne (przepis HALO).** PARC zaczął od 14 min ruchu i poprawiał generowane ruchy fizyką (sukces 27% → 68%); HALO zrobił 300 h danych tylko z symulacji 1 000 domów (91% w realu). Dla SO-101: kilkadziesiąt demonstracji + generator + MuJoCo/Isaac odrzuca kolizje i niemożliwe ruchy + losowe układy przedmiotów na stole. [WNIOSEK na podstawie cytowanych liczb]
4. **Nauczyciel z idealną sceną → uczeń z kamerą (DAgger) i randomizacja szumu głębi/opóźnień — to tanie.** Extreme Parkour: 1×RTX 3090, < 20 h; szum głębi 3 cm, opóźnienie 60–80 ms (PHP). Mierzyć **odsetek sukcesu** w prawdziwych próbach (jak HALO: 10 prób × warunek), a nie tylko penetrację/kontakt (jak warstwa kinematyczna). [WNIOSEK]

### Gaps
- Czy repozytorium ARDY (github nv-tlabs/ardy) zawiera przykład podłączenia do trackera G1 (np. SONIC) — NIE SPRAWDZIŁEM (tylko karta modelu i praca).
- System, który na polecenie tekstowe przekracza/przeskakuje przeszkodę na prawdziwym humanoidzie — NIE ZNALAZŁEM.
- Analogiczne prace dla tanich ramion (tekst→ruch + percepcja sceny dla SO-100/101) — poza zakresem tej notatki, nie szukałem.
