# Ruch dopasowany do otoczenia: postacie i roboty, które omijają, przeskakują, siadają (stan na 2026-12-09)

Etykiety: [PEŁNY] = przeczytany pełny tekst (HTML arXiv / strona projektu), [ABS] = tylko streszczenie (arXiv API), [SNIPPET] = tylko fragment z wyszukiwarki. [WNIOSEK] = moje wnioskowanie. „NIE ZNALAZŁEM” = szukałem, nie ma.
Pliki robocze w toku — uzupełniane przyrostowo.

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

