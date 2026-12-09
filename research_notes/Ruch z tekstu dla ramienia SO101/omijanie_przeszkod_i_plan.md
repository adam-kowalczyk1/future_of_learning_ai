# Omijanie przeszkód przez ramię w czasie rzeczywistym i plan dla SO-101 (stan: grudzień 2026)

Notatka badawcza (tylko literatura; żaden kod projektu nie był uruchamiany). Etykiety: **[PEŁNY]** = przeczytany pełny tekst / HTML pracy (przez narzędzie streszczające, liczby cytowane z tabel); **[ABS]** = tylko streszczenie; **[SNIPPET]** = fragment z wyszukiwarki; **[DOK]** = oficjalna dokumentacja, README repozytorium lub karta PyPI; **[WNIOSEK]** / **[SZACUNEK]** = moje rozumowanie, nie liczba ze źródła. „NIE ZNALAZŁEM” = szukałem i nie znalazłem.

Kontekst pytania: ARDY (NVIDIA 2026) generuje ruch postaci z tekstu w czasie rzeczywistym — 33 ms na okno 2 s przy 4 krokach dyfuzji na RTX 4090, tylko GPU NVIDIA/Linux (`research_notes/Szybki model rozumienia otoczenia robota/ardy_nvidia.md`). To ruch **kinematyczny** (bez fizyki i bez kolizji z otoczeniem jako twardego warunku). Pytanie: czy SO-101 może podobnie „dopasować się do otoczenia”, np. ominąć klocek albo przejść nad nim.

Słowniczek (wyjaśnione raz):
- **IK (kinematyka odwrotna)** — obliczenie kątów stawów, przy których chwytak trafia w zadany punkt.
- **Planer ruchu** — program szukający ciągu położeń stawów od startu do celu bez kolizji. **RRT/RRT-Connect, AIT\*, BIT\*** to planery losujące (próbkujące): rzucają losowe konfiguracje i łączą je w drzewo.
- **Optymalizacja trajektorii (CHOMP, TrajOpt)** — poprawianie całej ścieżki naraz tak, by była gładka i daleko od przeszkód (spadek gradientu po „koszcie kolizji”).
- **SDF / ESDF (funkcja odległości ze znakiem)** — mapa, która w każdym punkcie przestrzeni mówi „ile cm do najbliższej przeszkody” (ujemna w środku przeszkody). **TSDF** to jej obcięta wersja składana z kolejnych obrazów głębi. **Woksel** — sześcienna komórka siatki 3D.
- **Mapa wysokości (2.5D)** — siatka nad stołem, w której każda komórka ma jedną liczbę: wysokość najwyższego punktu nad nią. „2.5D”, bo nie widać, co jest pod nawisem.
- **Polityka reaktywna** — reguła, która w każdej chwili (setki razy na sekundę) wylicza następny krok z bieżącego stanu, zamiast planować całą drogę z góry. **RMP (Riemannian Motion Policy) / geometric fabrics** — rodzina takich reguł od NVIDIA: każda przeszkoda „odpycha”, cel „przyciąga”, a matematyka (geometria riemannowska/Finslera) składa to stabilnie.
- **Dyfuzja** — sieć, która zaczyna od szumu i w kilku–kilkuset krokach „odszumia” go do trajektorii; **prowadzenie kosztem (guidance)** = w każdym kroku przesuwa się trajektorię w stronę mniejszej kolizji.
- **Cold start / czas reakcji** — czas od nowej obserwacji do pierwszej komendy.
- **DoF (stopnie swobody)** — liczba niezależnych stawów. Franka Panda (prawie wszystkie prace) ma 7; SO-101 ma 5 w ramieniu + chwytak.
- **Percentyl 98** — czas, którego nie przekracza 98% zadań (mówi o „najgorszych przypadkach”).

---

## 1. Klasyczne i GPU-owe planowanie ruchu (MoveIt/OMPL, CHOMP/TrajOpt, cuRobo, VAMP); jak opisuje się przeszkody

### Takeaway
Klasyczne planowanie z dobrym modelem świata jest dziś szybkie i prawie bezbłędne na benchmarkach: cuRobo (GPU NVIDIA) planuje średnio w 50 ms z sukcesem 99,8%, a VAMP (CPU, także Apple M1 przez instrukcje NEON) rozwiązuje zadania Pandy z medianą 35 µs. Słabym ogniwem nie jest planer, tylko **mapa przeszkód** z kamer (częściowe widoki, szum) — tam rosną różnice między metodami.

### Cited Findings
- **cuRobo — czas:** na 2 600 zadaniach (MotionBenchMaker 800 + zbiór MπNets 1 800; Franka Panda, 12 typów scen) średni czas generacji ruchu **50 ms vs 2,95 s** Tesseract (60×); 75. percentyl **30 ms vs 2,47 s** (72×); 98. percentyl **260 ms vs 22 s** (83×); RTX 4090 + Ryzen 9 7950X — [cuRobo, arXiv 2310.17274](https://arxiv.org/html/2310.17274) [PEŁNY]
- **cuRobo — sukces:** **99,8%** (5 porażek, wszystkie wg autorów nieważne pod ich sprawdzaniem kolizji prostopadłościanami, np. cel w kolizji) vs Tesseract **98,53%** (38 porażek) — [cuRobo](https://arxiv.org/html/2310.17274) [PEŁNY]
- **cuRobo — części:** sam planer geometryczny średnio **0,02 s vs 1,5 s** RRTConnect (101×; 98. percentyl 0,04 s vs 20 s, 581×); optymalizacja trajektorii średnio **87×** szybsza od TrajOpt (75. percentyl **10 ms vs 1,79 s**) — [cuRobo](https://arxiv.org/html/2310.17274) [PEŁNY]
- **cuRobo — IK:** przy partii 1 000 zapytań **37 134 rozw./s vs 1 590/s** (TracIK); IK bez kolizji **7 611/s vs 95/s**; ale **pojedyncze zapytanie: cuRobo 2,7 ms vs TracIK (CPU) 0,9 ms** — GPU wygrywa tylko przy wielu zapytaniach naraz — [cuRobo](https://arxiv.org/html/2310.17274) [PEŁNY]
- **cuRobo na Jetson AGX Orin:** średnio **0,22 s (60 W) i 0,48 s (15 W)** vs Tesseract 6,13 s i 10,3 s — [cuRobo](https://arxiv.org/html/2310.17274) [PEŁNY]
- **Jak cuRobo widzi przeszkody:** prostopadłościany (OBB), szczelne siatki trójkątów (drzewo BVH z NVIDIA Warp), obraz głębi przez **nvblox** (ESDF budowany ze strumieni TSDF), lub dowolna różniczkowalna SDF; **robot przybliżony kulami**; kolizje sprawdzane także „po drodze” (zamiatanie między punktami trajektorii) — [cuRobo](https://arxiv.org/html/2310.17274) [PEŁNY]
- **cuRobo wymaga NVIDII:** wymagania instalacji v2: „Ubuntu>=20.04 (inne Linuxy mogą działać)”, „**NVIDIA GPU > Turing** i co najmniej 4 GB VRAM”, sterownik ≥ 580.65.06 (CUDA 12+); README: „CUDA-accelerated library … built on PyTorch, CUDA, and Warp” — [cuRobo installation.rst](https://raw.githubusercontent.com/NVlabs/curobo/main/docs/getting-started/installation.rst), [cuRobo README](https://github.com/NVlabs/curobo) [DOK]. macOS nie jest wymieniony nigdzie — **działa tylko z GPU NVIDIA** (na Macu: NIE).
- **Licencja cuRobo:** README v2 (2026) podaje **Apache 2.0** [DOK] — [cuRobo README](https://github.com/NVlabs/curobo); starszy wpis z wyszukiwarki mówi, że do zastosowań komercyjnych trzeba licencji NVIDIA lub wtyczki MoveIt [SNIPPET] — sprzeczność wynika najpewniej z różnych wersji (v1 vs v2).
- **VAMP (Kavraki Lab, ICRA 2024):** dzięki instrukcjom wektorowym CPU (SIMD) RRT-Connect rozwiązuje zadania Pandy z MotionBenchMaker z **medianą 35 mikrosekund na jednym rdzeniu**; działa też na słabych ARM (OrangePi); wspiera **x86 z AVX2 i ARM z NEON („Raspberry Pi, Mac M1”)**; kolizje z chmurą punktów przez strukturę CAPT (**< 10 ns na zapytanie** dla tysięcy punktów); dodatki „heightmaps” w instalacji; własnego robota trzeba wygenerować narzędziem `cricket` (gotowe: UR5, Panda, Fetch, Baxter) — [VAMP README](https://github.com/KavrakiLab/vamp) [DOK], [arXiv 2309.14545](https://arxiv.org/abs/2309.14545) [DOK-cytat w README]
- **OMPL (biblioteka planerów losujących, rdzeń MoveIt):** na PyPI pakiet `ompl` **2.0.1 z gotowymi kołami dla macOS 15 arm64 i x86_64** — [PyPI ompl](https://pypi.org/project/ompl/) [DOK]
- **MoveIt 2 na macOS:** ROS 2 Jazzy wspiera macOS tylko na poziomie Tier 3 (bez oficjalnych binariów) [SNIPPET, tabela słabo odczytana] — [ROS 2 Jazzy release](https://docs.ros.org/en/jazzy/Releases/Release-Jazzy-Jalisco.html); istnieją nieoficjalne kompilacje MoveIt 2 przez RoboStack (conda, macOS arm64) i Homebrew (wpis społeczności) — [RoboStack ros-jazzy-moveit-py](https://anaconda.org/robostack-jazzy/ros-jazzy-moveit-py) [SNIPPET], [Discourse: Jazzy na Homebrew](https://discourse.openrobotics.org/t/ros2-jazzy-is-now-available-on-homebrew/55737) [SNIPPET], [Discourse: MoveIt 2 na Kilted/Apple Silicon](https://discourse.openrobotics.org/t/moveit-2-motion-planning-working-on-ros-2-kilted-for-macos-apple-silicon/51352) [SNIPPET]
- **CHOMP i OMPL na trudnym zbiorze MπNets** (ustawienia autorów EDMP; nie strojone pod ten zbiór): sukces „both” **CHOMP 32,2%, OMPL 42,6%** — [EDMP, arXiv 2309.11414](https://arxiv.org/html/2309.11414) [PEŁNY]. Te liczby pokazują, że „klasyczny” nie znaczy automatycznie „dobry” — zależy od ustawienia i budżetu czasu (cuRobo na tym samym zbiorze ~99,8%).

### Inferences
- [WNIOSEK] Dla SO-101 (5 osi, małe sceny stołowe, 1–5 klocków) problem planowania jest **o rząd łatwiejszy** niż benchmarki Pandy w szafkach i półkach. Planer CPU (OMPL z pip, VAMP z NEON, albo prosty RRT/„przejdź górą” w Pythonie) powinien wystarczyć; GPU nie jest potrzebne do samego planowania.
- [WNIOSEK] Najważniejszy wybór to **reprezentacja przeszkód**: dla kamery z góry naturalna jest mapa wysokości (2.5D), a dla robota — kule/kapsuły wzdłuż ogniw (tak jak w cuRobo, VAMP i PyRoki). Sprawdzenie „kula vs mapa wysokości” to kilka odczytów z tablicy na kulę.
- [WNIOSEK] IK dla pojedynczego zapytania jest szybsze na CPU (0,9 ms TracIK vs 2,7 ms cuRobo) — kolejny argument, że Mac bez NVIDII nie jest tu ograniczeniem.

### Gaps
- Czas MoveIt/OMPL na Apple Silicon dla małego ramienia — NIE ZNALAZŁEM pomiarów.
- Czy VAMP ma gotowy model SO-101/SO-100 — NIE ZNALAZŁEM (README wymienia tylko UR5, Panda, Fetch, Baxter; trzeba generować przez `cricket`).
- Liczby wydajności OMPL 2.0 w Pythonie na macOS — NIE ZNALAZŁEM.

---

## 2. Uczone planery i polityki reaktywne (MπNets, Neural MP, dyfuzja z prowadzeniem kolizją, DiffusionSeeder, DRP, RMP/fabrics)

### Takeaway
Uczone planery trenuje się na **milionach syntetycznych scen** wygenerowanych klasycznym planerem (MπNets 3,27 mln, Neural MP ~1 mln, DRP > 10 mln trajektorii z cuRobo, DiffusionSeeder ~3 mln scen / 15 mln trajektorii). Wygrywają z klasyką głównie przy **zaszumionych, częściowych chmurach punktów i ruchomych przeszkodach**, ale prawie każdy z nich zostawia „klasyczny bezpiecznik”: test kolizji w czasie testu (Neural MP), optymalizator cuRobo (DiffusionSeeder) albo nieuczony moduł RMP przy szybkich przeszkodach (DRP). Najlepsze wyniki reaktywne daje **połączenie** uczenia z prostą regułą odpychania.

### Cited Findings
**MπNets (NVIDIA, CoRL 2022)** — [arXiv 2210.12209](https://arxiv.org/html/2210.12209) [PEŁNY]
- Dane: **3,27 mln** problemów w ponad **575 000** proceduralnie generowanych scen (streszczenie mówi „33 mln w 500 000” — niespójność w samej pracy).
- Sukces (global / hybrid / both): **75,78 / 95,33 / 95,06%**; porównanie: MPNets 41,33 / 65,28 / 67,67; **Geometric Fabrics 38,44 / 59,33 / 60,06**; STORM 50,22 / 74,50 / 76,00.
- Czas rozwiązania **0,33 ± 0,08 s**; czas reakcji (cold start) **6,8 ms**; STORM 13,4 ms; **Geometric Fabrics 0,24 ms**.
- Wejście: 7 stawów + posegmentowana, skalibrowana chmura punktów (4 096 pkt, **9 Hz** z RealSense L515). Na prawdziwym robocie wyniki **tylko jakościowe**.
- Odporność w symulacji: szum σ = 3 cm → ok. **89,28%**; pojedynczy widok kamery **93,22%** (kolizje 0,94% → 3,06%); ruchome przeszkody **88,1% (wolne), 57,4% (średnie), 28,3% (szybkie)**.

**Neural MP (CMU, 2024)** — [arXiv 2409.05864](https://arxiv.org/html/2409.05864) [PEŁNY]
- Dane: ok. **1 mln** trajektorii/scen, zbieranie ok. **3,5 dnia na klastrze 2 000 CPU**; 6 kategorii scen (półki, szafki, mikrofalówki, zmywarki, pudła, kredensy), do 5 dużych przeszkód.
- Model ok. **20 mln parametrów** (PointNet++ 4 mln + LSTM 16 mln).
- Real (Franka, 64 zadania, 16 scen, 4 skalibrowane RealSense): **95,83%** vs **cuRobo 79,17%**, AIT\* (80 s) 72,92%, **MπNets 16,67%**.
- Średni czas planowania **3,9 s** (MπNets 1,0 s; AIT\* 80 s); naruszenia bezpieczeństwa **4,2%** vs MπNets 18,75%, AIT\* 0%.
- **Optymalizacja w czasie testu:** 100 próbek trajektorii → wybór tej z najmniejszą kolizją wg SDF z chmury (0,01–0,02 s na zapytanie). Bez niej (z obiektem w dłoni) sukces spada z 81% do 31%.
- Skalowanie danych (trudne półki i kosze): **1K → 15%, 10K → 50%, 100K → 65%, 1M → 80%**.
- Niespójność: obiekt w dłoni 81% (tekst) vs 87,5% (Tabela IV aneksu).

**EDMP (2023), dyfuzja prowadzona zespołem kosztów kolizji** — [arXiv 2309.11414](https://arxiv.org/html/2309.11414) [PEŁNY]
- Sukces „both” **85,06%** (global 75,93; hybrid 86,13) vs MπNets 95,06%, STORM 76%, OMPL 42,6%, CHOMP 32,2%.
- 12 funkcji kosztu (5 „objętość przecięcia”, 7 „objętość zamiatana”) na prostopadłościanach + różniczkowalna kinematyka; w każdym kroku odszumiania odejmuje się gradient kosztu; wynik = trajektoria o najmniejszym koszcie.
- Trening ok. **9 h na GTX 2080**, dane MπNets (6,54 mln trajektorii). Działa bez douczania z trzymanym obiektem; sceny z kulami: **8/10**. Czasu planowania NIE ZNALAZŁEM.

**Sum of Costs Diffusion with Dynamic Guidance (Kaplan, Erkent; arXiv V 2026)** — [arXiv 2605.24690](https://arxiv.org/html/2605.24690v1) [PEŁNY]
- Prowadzenie dyfuzji gradientem **sumy** kosztów kolizji + dynamiczny wybór kroku, od którego włącza się prowadzenie.
- Zbiór MπNets (global / both / hybrid): **94,22 / 96,88 / 96,66%** vs MπNets 75,78 / 95,06 / 95,33; EDMP 75,93 / 85,06 / 86,13; GPD 87,00 / 92,61 / 92,83; Cascaded Diffusion 85,13 / – / 98,00.
- T = **256** kroków dyfuzji, K = **500** równoległych próbek; trening 7 h na RTX A6000; tylko symulacja (PyBullet), **brak robota** i **brak czasu planowania** w tekście.

**Motion Planning Diffusion (MPD, 2023/2024)** — [arXiv 2412.19948](https://arxiv.org/abs/2412.19948) [ABS]
- Uczy rozkładu trajektorii jako krzywych B-spline (gładkie z definicji, mniej parametrów), łączy z gradientem kosztu kolizji przy odszumianiu; ramię 7-DoF i pokazy człowieka w realu. Liczb nie czytałem.

**DiffusionSeeder (NVIDIA, CoRL 2024) — dyfuzja jako „start” dla cuRobo** — [arXiv 2410.16727](https://arxiv.org/html/2410.16727v1) [PEŁNY]
- Wejście: **obraz głębi** 256×256 + parametry kamery + start + cel. Inferencja **6 ms** (koder + 5 kroków DDIM) na RTX 4090.
- Częściowo widziane sceny: planowanie **17 ms** (47 ms z nvblox) vs cuRobo-100 **207 ms**; sukces **85,8%** vs cuRobo 77,9% (cuRobo-1: 66,2%), MπNets 27,4%, BiT\* 26,6%. Przyspieszenie średnio **12×**, 98. percentyl **36×**.
- Dane: ok. **3 mln** scen MπNets, **15 mln** trajektorii, **12 mln** wyrenderowanych obrazów głębi; trening ok. **2 dni na 8× A100**.
- Real (Franka, 7 scen): **86%** sukcesu, 26 ms vs cuRobo **57%**, 65 ms.

**Deep Reactive Policy — DRP / IMPACT (CMU, CoRL 2025)** — [arXiv 2509.06953](https://arxiv.org/html/2509.06953v1) [PEŁNY]
- IMPACT: transformer **4,67 mln parametrów**, uczony na **> 10 mln** trajektorii z cuRobo; chmura sceny 2 048 pkt → 128 tokenów; paczka 10 akcji. Pretrening ok. **3 dni na 1× RTX 4090**, dostrajanie ok. 10 h.
- Szybkość: **300 Hz** na RTX 4090 + 7950X; cold start **3,48 ms**.
- **DCP-RMP** — nieuczony moduł typu RMP: znajduje najbliższy **ruchomy** punkt chmury (porównanie kolejnych chmur drzewem KD) i „odpycha” cel w przestrzeni stawów, zanim dostanie go sieć.
- Symulacja (DRPBench; SE = statyczne, SAO = nagle pojawiająca się przeszkoda, FDO = latające przeszkody, GB = blokowanie celu, DGB = dynamiczne blokowanie): DRP **84,60 / 86,00 / 75,50 / 66,67 / 65,25**; cuRobo 82,97 / 59,00 / 39,50 / 0 / 3,00; NeuralMP 50,59 / 33,16 / 19,00 / 0 / 0,25; **MπNets 2,50 / 0,33 / 0 / 0 / 0**. Czysty RMP na GB: **71,08** (lepiej niż DRP).
- Ablacja: bez DCP-RMP IMPACT na FDO **32,00** (z nim 75,50), na DGB **0,25** (z nim 65,25); dołożenie DCP-RMP do **cuRobo**: FDO 39,50 → 51,50, DGB 3,00 → 54,50.
- Real (Franka, 2–4 skalibrowane RealSense D455): DRP **90 / 100 / 70 / 92,86 / 93,33%**; cuRobo-Vox **60 / 3,33 / 0 / 0 / 0**; NeuralMP 30 / 6,67 / 0 / 0 / 0.

**RMPflow i geometric fabrics (NVIDIA)** — [RMPflow, arXiv 1811.07049](https://arxiv.org/abs/1811.07049) [ABS], [Geometric Fabrics, arXiv 2109.10443](https://arxiv.org/abs/2109.10443) [ABS]
- RMPflow składa lokalne reguły ruchu (cel, przeszkody, limity) w jedną politykę z warunkami stabilności; fabrics uogólniają mechanikę klasyczną (geometria Finslera) i wg autorów działają lepiej niż „dopracowana implementacja RMP”.
- Liczby z porównań w innych pracach: fabrics **0,24 ms** na reakcję, ale tylko **59,33%** sukcesu na zbiorze MπNets „hybrid” — [MπNets](https://arxiv.org/html/2210.12209) [PEŁNY]. To typowe: polityka reaktywna jest błyskawiczna, ale lokalna (utyka w „ślepych zaułkach”, np. w szafce), dlatego łączy się ją z planerem globalnym.

### Rejestr liczb (zbiorczo)

| Metoda | Typ | Czas | Sukces (gdzie) | Dane / sprzęt |
|---|---|---|---|---|
| cuRobo | GPU, optymalizacja + RRT | śr. 50 ms, p98 260 ms | 99,8% (2 600 zadań sym.) | RTX 4090; tylko NVIDIA |
| VAMP | CPU SIMD, RRT-Connect | mediana 35 µs (Panda, 1 rdzeń) | — (NIE ZNALAZŁEM % w README) | AVX2 lub NEON (Mac M1) |
| CHOMP / OMPL (w EDMP) | klasyka | — | 32,2% / 42,6% (MπNets „both”) | — |
| MπNets | sieć reaktywna | 6,8 ms reakcja; 0,33 s całość | 95,06% sym.; 16,67% real (w Neural MP); 2,50% (DRPBench SE) | 3,27 mln probl. |
| Neural MP | sieć + test kolizji | 3,9 s | 95,83% real (64 zad.) | ~1 mln scen; 2 000 CPU × 3,5 dnia |
| EDMP | dyfuzja + koszt kolizji | NIE ZNALAZŁEM | 85,06% sym. | 9 h GTX 2080 |
| Sum of Costs Diffusion | dyfuzja + suma kosztów | NIE ZNALAZŁEM | 96,88% sym. („both”) | 7 h RTX A6000; T = 256, K = 500 |
| DiffusionSeeder | dyfuzja → cuRobo | 17 ms (47 ms z mapą) | 85,8% sym. częśc.; 86% real | 8× A100 × 2 dni |
| DRP (IMPACT + DCP-RMP) | sieć 300 Hz + RMP | 3,48 ms reakcja | 84,6% SE sym.; 90–100% real (stat.) | > 10 mln traj.; 1× 4090 × 3 dni |
| Geometric Fabrics | reguła reaktywna | 0,24 ms | 59,33% (MπNets hybrid) | brak uczenia |

### Inferences
- [WNIOSEK] Wzorzec „generuj miliony scen klasycznym planerem → ucz sieć → zostaw klasyczny bezpiecznik” jest wspólny dla MπNets, Neural MP, DiffusionSeeder i DRP. Sieć nie zastępuje sprawdzania kolizji; zastępuje (przyspiesza) **szukanie** albo daje **reakcję** przy ruchomych przeszkodach.
- [WNIOSEK] Zgodnie z lekcją projektu („klasyka często dorównuje uczonym”): w symulacji z pełną wiedzą o scenie cuRobo ma 99,8%, a najlepsza dyfuzja 96,88%. Uczone metody wygrywają w realu, gdy chmura punktów jest częściowa i zaszumiona (Neural MP 95,83% vs cuRobo 79,17%; DiffusionSeeder 86% vs 57%; DRP 90% vs cuRobo-Vox 60%). Każde z tych porównań robili autorzy metody uczonej — trzeba to brać z ostrożnością.
- [WNIOSEK] Uczone planery słabo przenoszą się poza swój rozkład scen: MπNets ma 95% na swoim zbiorze i 2,5% na statycznym DRPBench.
- [WNIOSEK] Wszystkie liczby dotyczą Franki (7 DoF) i kamer głębi RealSense/Kinect/Orbbec. Dla SO-101 (5 DoF, kamera RGB z góry) **nie ma gotowego uczonego planera** — trzeba by go wytrenować od zera na własnych scenach.

### Gaps
- Uczony planer albo polityka reaktywna dla SO-100/SO-101 lub innego taniego ramienia 5-DoF z przeszkodami — NIE ZNALAZŁEM.
- Czas planowania EDMP i Sum of Costs Diffusion — NIE ZNALAZŁEM w tekstach. Przy T = 256 i K = 500 to raczej sekundy niż milisekundy [WNIOSEK, niezmierzone].
- Liczby czasowe geometric fabrics poza tabelą MπNets (np. częstotliwość w DeXtreme) — nie sprawdzałem.
- „Avoid Everything” i inne prace 2025–2026 typu „cuRobo-guided diffusion” poza DiffusionSeeder — w zapytaniu do arXiv API NIE ZNALAZŁEM.

---

## 3. Jak łączy się tekst/cel z omijaniem przeszkód (VoxPoser, ReKep, „LLM wyznacza cel, planer omija”)

### Takeaway
Działający wzorzec to podział ról: **model językowy pisze cel i ograniczenia** (jako kod, mapy kosztu albo funkcje), a **szybka pętla optymalizacji/planowania** liczy ruch z kosztem kolizji i przelicza go 5–10 razy na sekundę. Słabe miejsca to percepcja (śledzenie punktów, detekcja) i to, że VoxPoser planuje tylko ruch chwytaka, a nie całego ramienia.

### Cited Findings
- **VoxPoser (Stanford, 2023):** GPT-4 pisze kod Pythona, który przez API percepcji (OWL-ViT → ramka, SAM → maska, XMem → śledzenie) i NumPy buduje **mapy wartości 3D 100×100×100**: „afordancje” (gdzie iść; transformata odległości) i „unikanie” (przeszkody; filtr Gaussa), osobno prędkość, obrót, chwytak; planer zachłanny z wagami **2 (cel) i 1 (unikanie)**; wykonywany pierwszy punkt, **przeplanowanie 5 Hz**; 2 kamery Azure Kinect 20 Hz — [VoxPoser, arXiv 2307.05973](https://arxiv.org/html/2307.05973) [PEŁNY]
- VoxPoser, real, 10 prób na zadanie: „Move & Avoid” **9/10** (z zakłóceniami 8/10); średnio **88,0%** statycznie i **70,0%** z zakłóceniami vs „LLM + prymitywy” **24,0% / 0,0%**. Ograniczenia wg autorów: zależność od zewnętrznej percepcji (większość błędów to błędy percepcji), **planowanie tylko trajektorii chwytaka, nie całego ramienia**, ręczne inżynierowanie promptów — [VoxPoser](https://arxiv.org/html/2307.05973) [PEŁNY]
- **ReKep (Stanford, CoRL 2024):** GPT-4o pisze ograniczenia jako funkcje Pythona na punktach kluczowych (f(k) ≤ 0 = spełnione); solver ma pomocniczy koszt **unikania kolizji ze sceną** w problemie podcelu i ścieżki; pierwsze rozwiązanie ok. **1 s**, kolejne ok. **10 Hz**; śledzenie punktów 20 Hz; IK z PyBullet — [ReKep, arXiv 2409.01652](https://arxiv.org/html/2409.01652) [PEŁNY]
- ReKep, real, 10 prób na zadanie: auto **44,3%**, z ręcznie wskazanymi punktami **68,6%**, VoxPoser **10,0%**; z zakłóceniami 26,7% / 46,7% / 6,7%. Najwięcej porażek: śledzenie punktów, potem propozycja punktów i VLM; optymalizator — mało — [ReKep](https://arxiv.org/html/2409.01652) [PEŁNY]
- Kontekst projektu: w teście 8 XII 2026 modele językowe nie pomyliły **obiektu** w 260 odpowiedziach, ale myliły **centymetry** (błąd głębi ok. 2,5 cm) i jeden krok trwał 16–19 s — `reports/Szybki model rozumienia otoczenia robota.md` (plik projektu).

### Inferences
- [WNIOSEK] Dla SO-101 model językowy powinien zwracać **symboliczny cel** („nad klockiem nr 2”, „gest: pomachaj”, „nie dotykaj kubka”, „przejdź górą”), a nie współrzędne ani trajektorię. Milimetry daje kalibracja maty, ruch — planer z mapą wysokości. To ten sam podział co w raporcie o szybkiej percepcji.
- [WNIOSEK] Wada VoxPoser (tylko chwytak) jest dla „ominięcia klocka” kluczowa: przedramię SO-101 może zahaczyć klocek, nawet gdy tor chwytaka jest wolny. Sprawdzanie kolizji musi obejmować **całe ramię** (kule/kapsuły na ogniwach).
- [WNIOSEK] Opóźnienie modelu językowego (4–19 s) nie przeszkadza omijaniu, jeśli przeszkody sprawdza szybka pętla (5–10 Hz w VoxPoser/ReKep), a model tylko zmienia cel.

### Gaps
- Prace łączące tekst z omijaniem przeszkód na SO-100/SO-101 — NIE ZNALAZŁEM.
- Modele „styl ruchu z tekstu” dla ramion (np. modyfikacja trajektorii poleceniem typu „dalej od butelki”) — nie sprawdzałem w tej notatce.

---

## 4. Co jest wykonalne dla SO-101 z Makiem i tanimi kamerami

### Takeaway
Wszystko, co potrzebne do klasycznego omijania przeszkód, istnieje i działa na Macu: gotowe modele SO-101 (URDF i MuJoCo, także w MuJoCo Menagerie z prostymi bryłami kolizji), IK (placo — tego używa LeRobot, pinocchio, ikpy), planery (OMPL z kołami dla macOS arm64, VAMP z NEON), sterowanie z unikaniem kolizji (mink na MuJoCo, PyRoki z mapą wysokości). cuRobo, nvblox, ARDY i większość uczonych planerów wymagają GPU NVIDIA. Mapa przeszkód z kamery z góry: homografia maty + znana wysokość obiektu (z katalogu lub dotknięcia) daje mapę 2.5D z błędem rzędu kalibracji (kilka mm), a głębia z jednego obrazu — ok. 13 mm nawet po dopasowaniu skali.

### Cited Findings
**Modele SO-101**
- Oficjalne repozytorium TheRobotStudio zawiera **URDF i MJCF (MuJoCo) SO-101** wygenerowane z CAD Onshape (onshape-to-robot): `so101_new_calib.urdf/.xml`, `so101_old_calib.urdf`, `scene.xml`; dwie kalibracje zera (środek zakresu vs wyprostowane ramię); **kolizyjne siatki podstawy usunięto** z powodu problemów w symulacji i planowaniu; parametry silników STS3215; jest też URDF ramienia-lidera (bez MJCF) — [SO-ARM100/Simulation/SO101](https://github.com/TheRobotStudio/SO-ARM100/tree/main/Simulation/SO101) [DOK]
- Stawy w URDF: shoulder_pan ±1,91986 rad (±110°), shoulder_lift ±1,74533 (±100°), elbow_flex ±1,69, wrist_flex ±1,65806, wrist_roll −2,74385…2,84121, gripper −0,174533…1,74533 — [so101_new_calib.urdf](https://raw.githubusercontent.com/TheRobotStudio/SO-ARM100/main/Simulation/SO101/so101_new_calib.urdf) [DOK]
- **MuJoCo Menagerie ma `robotstudio_so101`** (wymaga MuJoCo ≥ 3.1.3), pochodną oficjalnego MJCF, z **dodanymi prostymi bryłami kolizji chwytaka i ramienia**, parametrami kontaktu do manipulacji i uchwytem kamery; licencja Apache 2.0; jest też starszy `trs_so_arm100` — [Menagerie robotstudio_so101](https://github.com/google-deepmind/mujoco_menagerie/tree/main/robotstudio_so101) [DOK]
- MuJoCo i Genesis działają na Macu; szybkie renderery wsadowe (ManiSkill3, MuJoCo Warp, Madrona) wymagają NVIDII — `reports/Szybki model rozumienia otoczenia robota.md` (plik projektu, źródła tam).

**IK i planowanie na macOS**
- **LeRobot liczy kinematykę SO-101 biblioteką `placo`** (klasa `RobotKinematics`, ramka `gripper_frame_link`) — [lerobot/model/kinematics.py](https://github.com/huggingface/lerobot/blob/main/src/lerobot/model/kinematics.py) [DOK]; `placo` 0.12.0 ma koła **macOS arm64** — [PyPI placo](https://pypi.org/project/placo/) [DOK]
- **Pinocchio** (pakiet `pin`) ma koła **macOS 11 arm64** — [PyPI pin](https://pypi.org/project/pin/) [DOK]; **ikpy** 4.6.0 to czysty Python (koło „any”) — [PyPI ikpy](https://pypi.org/project/ikpy/) [DOK]
- **OMPL 2.0.1**: koła macOS 15 arm64/x86_64 — [PyPI ompl](https://pypi.org/project/ompl/) [DOK]
- **VAMP**: ARM NEON („Mac M1”), PyPI `vamp-planner` 0.6.4 tylko jako źródło (kompilacja przy instalacji); własny robot przez `cricket` — [VAMP README](https://github.com/KavrakiLab/vamp), [PyPI vamp-planner](https://pypi.org/project/vamp-planner/) [DOK]
- **PyBullet** 3.2.7 na PyPI: tylko źródło + koło Linux x86_64 (na Macu kompilacja ze źródła) — [PyPI pybullet](https://pypi.org/project/pybullet/) [DOK]
- **mink** (IK różniczkowe na MuJoCo): w każdym kroku rozwiązuje program kwadratowy na prędkość; limity: zakresy i prędkości stawów oraz **`CollisionAvoidanceLimit` między parami brył**; instrukcje dla macOS (`mjpython`) — [mink README](https://github.com/kevinzakka/mink) [DOK]
- **PyRoki** (JAX; CPU/GPU/TPU): IK i optymalizacja trajektorii z kosztami kolizji; geometria kolizji ograniczona do **kul, kapsuł, półprzestrzeni i map wysokości** (siatki przybliżane kapsułami); autorzy piszą, że jest **„prawdopodobnie wolniejszy” od cuRobo** przy wielu kolizjach; kompilacja JIT przy pierwszym uruchomieniu i zmianie kształtów — [PyRoki README](https://github.com/chungmin99/pyroki) [DOK]
- **cuRobo / nvblox / ARDY: tylko NVIDIA** (patrz sekcja 1 i notatka ARDY). Wtyczka **cuMotion** łączy cuRobo z MoveIt 2 w Isaac ROS (też NVIDIA) — [Isaac ROS cuMotion, wątek Discourse](https://discourse.openrobotics.org/t/collision-aware-motion-planning-with-nvidia-isaac-ros-cumotion/58330) [SNIPPET]

**Mapa przeszkód z kamery z góry**
- Transporter Networks (Google, 2020) jako obserwację używają **ortograficznej mapy wysokości z góry**: obszar **0,5 × 1 m**, obraz **160 × 320** pikseli, każdy piksel = kolumna **3,125 × 3,125 mm**, kanały RGB + wysokość; w symulacji złożona z 3 kamer RGB-D, w realu z jednej kamery głębi — [Transporter Networks, arXiv 2010.14406](https://arxiv.org/html/2010.14406) [PEŁNY]
- Projekt już ma: homografię maty z 4 znaczników ArUco (piksel → mm na płaszczyźnie stołu) i wysokość z dotknięć maty (touch-off), z celem mediany błędu < 5 mm; kamera–podstawa 5,3 mm z jednego zdjęcia w FidEx — `reports/Szybki model rozumienia otoczenia robota.md`, [FidEx, arXiv 2601.08034](https://arxiv.org/abs/2601.08034) [PEŁNY częściowo, wg raportu projektu]
- Głębia z jednego obrazu: Depth Anything V2 Small w CoreML **24,58 ms** (MacBook Pro M3 Max), **32,80 ms** (M1 Max) — [Apple CoreML DA V2 Small](https://huggingface.co/apple/coreml-depth-anything-v2-small) [PEŁNY, pomiar producenta, wg raportu projektu]; błąd po dopasowaniu skali (ViT-L) **MAE 13,4 mm**, bez dopasowania **120,9 mm** — [MOMA, arXiv 2506.17110](https://arxiv.org/html/2506.17110v1) [PEŁNY, wg raportu projektu]

### Inferences
- [WNIOSEK] **Mapa 2.5D z kamery z góry**: (1) maska obiektu (EdgeTAM/YOLOE z raportu percepcji) → obrys w mm przez homografię; (2) wysokość z **katalogu znanych obiektów** (klocek 40 mm), z dotknięcia chwytakiem albo — tylko dla obiektów stojących i z dużym marginesem — z głębi monokularnej; (3) wpisanie do siatki, np. 5 mm na komórkę (Transporter: 3,125 mm); (4) **powiększenie przeszkód o margines** ≥ błąd kalibracji + promień kul ramienia (np. 10–15 mm przy wysokości z katalogu, 20–30 mm przy głębi monokularnej) [SZACUNEK].
- [WNIOSEK] **Paralaksa**: homografia działa dla płaszczyzny stołu (z = 0). Wierzch wysokiego obiektu widziany z góry jest przesunięty od środka obrazu proporcjonalnie do h/H (wysokość obiektu / wysokość kamery nad stołem). Przy kamerze 60 cm i klocku 6 cm to ok. 10% odległości od punktu pod kamerą, np. 2 cm przy krawędzi maty. Trzeba to poprawić (znana pozycja kamery z ArUco) albo dodać do marginesu.
- [WNIOSEK] Mapa wysokości jest **zachowawcza** dla klocków na stole (zakłada, że pod wierzchem wszystko jest pełne). To dobrze dla bezpieczeństwa i źle tylko dla „przejazdu pod mostkiem”, który na SO-101 jest mało istotny.
- [WNIOSEK] **5 DoF SO-101**: ramię nie może ustawić chwytaka w dowolnej pozycji z dowolną orientacją, więc „ominięcie bokiem” często oznacza inny obrót podstawy (shoulder_pan) i podejście z innej strony, a „przejście górą” — punkt pośredni nad przeszkodą (wysokość przeszkody + margines) i zejście. Dla małych scen wystarczy prosty planer: najpierw spróbuj prostej interpolacji w stawach, jeśli koliduje → „przejdź górą” (1–3 punkty pośrednie), jeśli to się nie da → RRT-Connect z OMPL, potem skrócenie ścieżki i wygładzenie.
- [SZACUNEK, niezmierzone] Opóźnienia na Macu (M-series, CPU): aktualizacja mapy wysokości z gotowej maski < 5 ms; sprawdzenie ~10–20 kul × 100 punktów trajektorii z mapą wysokości w NumPy ~1 ms; IK placo/pinocchio < 1 ms na zapytanie (por. 0,9 ms TracIK na CPU); RRT-Connect w OMPL dla 5 stawów i kilku klocków — dziesiątki ms (VAMP pokazuje mikrosekundy, ale wymaga wygenerowania modelu). Razem z percepcją (EdgeTAM/YOLOE ~15–60 ms na klatkę wg raportu projektu) cały cykl „kamera → nowy plan” rzędu 50–150 ms, czyli 7–20 Hz. To wystarcza na klocek położony przed ramieniem; nie wystarcza na szybko rzucany przedmiot.
- [WNIOSEK] Ramię SO-101 z kontrolą pozycji serw STS3215 przez LeRobot (~30 Hz w pętli projektu) i tak nie zareaguje szybciej niż kilkadziesiąt ms; planer nie jest wąskim gardłem.

### Gaps
- Zmierzony błąd mapy wysokości z jednej kamery z góry dla tanich ramion — NIE ZNALAZŁEM.
- Zasięg i dokładne wymiary ogniw SO-101 nie zostały tu policzone (do odczytania z URDF).
- Gotowy przykład „SO-101 + OMPL/mink + przeszkody” — NIE ZNALAZŁEM (wyszukiwanie zwróciło tylko UR5/UR10e/Franka).
- Dziwny wynik PyPI: dla `mujoco` i `mink` lista plików wyglądała na zamienioną (mujoco jako „any.whl”) — nie opieram na tym żadnego wniosku; to, że MuJoCo działa na Macu, opieram na raporcie projektu i README mink.

---

## 5. Praktyczny plan 3-etapowy dla SO-101 (najpierw symulacja)

### Takeaway
Etap 1 (klasyczne IK + test kolizji z mapą wysokości) da prawie na pewno „ominięcie/przejście nad klockiem” bez żadnego uczenia i bez GPU. Etap 2 dokłada tekst jako **cel**, nie jako ruch. Etap 3 („ARDY dla ramienia”) ma sens tylko wtedy, gdy etap 1–2 pokaże konkretną słabość (styl, płynność, ruchome przeszkody) — i zawsze z klasycznym bezpiecznikiem.

### Cited Findings (podstawa liczb w planie)
- Generowanie danych do uczonych planerów: Neural MP ok. 1 mln trajektorii w ok. 3,5 dnia na 2 000 CPU — [Neural MP](https://arxiv.org/html/2409.05864) [PEŁNY]; DRP > 10 mln trajektorii z cuRobo, trening 4,67 mln parametrów ok. 3 dni na 1× RTX 4090 — [DRP](https://arxiv.org/html/2509.06953v1) [PEŁNY]; EDMP trening ok. 9 h na GTX 2080 — [EDMP](https://arxiv.org/html/2309.11414) [PEŁNY]; DiffusionSeeder 2 dni na 8× A100 — [DiffusionSeeder](https://arxiv.org/html/2410.16727v1) [PEŁNY].
- Skalowanie danych: 1K → 15%, 10K → 50%, 100K → 65%, 1M → 80% (Neural MP, trudne sceny) — [Neural MP](https://arxiv.org/html/2409.05864) [PEŁNY].
- Miary stosowane w literaturze: sukces, czas (średnia, 75. i 98. percentyl) — [cuRobo](https://arxiv.org/html/2310.17274); odsetek naruszeń bezpieczeństwa / kolizji — [Neural MP](https://arxiv.org/html/2409.05864); czas reakcji (cold start) — [MπNets](https://arxiv.org/html/2210.12209), [DRP](https://arxiv.org/html/2509.06953v1) [PEŁNY].

### Inferences

**Etap 1 — klasyczne IK + test kolizji z mapą wysokości (MuJoCo na Macu, potem real)**
- Co: model `robotstudio_so101` z Menagerie; sceny z 1–5 klockami (2–10 cm) położonymi losowo, w tym celowo **na prostej drodze** start → cel; mapa wysokości z symulowanej kamery z góry + znane wysokości + sztuczny szum kalibracji (σ = 2, 5, 10 mm) i paralaksa; robot jako kule/kapsuły na ogniwach.
- Planery do porównania (od najprostszego): A) prosta interpolacja w stawach (punkt odniesienia — ile kolizji bez omijania); B) „przejdź górą” — punkt pośredni nad max(wysokość) + margines; C) RRT-Connect z OMPL w przestrzeni 5 stawów + skrócenie ścieżki + wygładzenie i parametryzacja w czasie; D) reaktywnie: mink z `CollisionAvoidanceLimit` 50–100 Hz na klocek przesuwany w trakcie ruchu.
- Miary: **odsetek kolizji** (w symulacji: każdy kontakt ramię–klocek; w realu: klocek przesunięty o > 5 mm w obrazie z góry); **sukces** (chwytak w celu ±1 cm, bez kolizji, w limicie czasu); **czas planowania** (mediana, p95, p98 — jak w cuRobo); **gładkość** (całka kwadratu zrywu, liczba zmian kierunku, czas ruchu); **minimalny prześwit** do przeszkody (mm); **czułość na błąd kalibracji** (kolizje vs σ szumu).
- Kryterium przejścia [PROPOZYCJA]: w symulacji ≥ 95% sukcesu i ≤ 1% kolizji przy σ = 5 mm, p98 planowania < 200 ms na Macu; w realu 20–50 prób z klockiem na drodze, wyłącznik bezpieczeństwa, niski moment serw.
- Obliczenia [SZACUNEK]: tylko CPU Maca; tysiące scen na godzinę; 1–3 dni kodu (część kalibracji już jest w planie percepcji).

**Etap 2 — tekst → cel/gest przez model językowy + planer**
- Co: model językowy dostaje migawkę sceny (JSON z ponumerowanymi obiektami i mapą wysokości w skrócie) i zwraca **cel symboliczny**: obiekt/miejsce, gest z biblioteki („pomachaj”, „wskaż”, „narysuj koło nad matą”), ograniczenia („nie dotykaj kubka”, „trzymaj ≥ 5 cm nad stołem”, „przejdź górą”). Planer z etapu 1 zamienia to na ruch; gesty to krzywe w przestrzeni chwytaka sprawdzane tym samym testem kolizji. Bufor: ramię wykonuje bieżący kawałek, gdy model myśli (wniosek E5 z notatki ARDY).
- Miary: **trafność interpretacji** (czy wybrany cel/gest zgadza się z poleceniem; ocena człowieka na 50–100 poleceniach, także podchwytliwych: „przesuń klocek przez kubek”); **odsetek kolizji i sukces — nie gorsze niż w etapie 1** (model językowy nie może pogorszyć bezpieczeństwa); **opóźnienie** od polecenia do ruchu (model 4–19 s wg testu projektu; planer < 0,2 s); **odsetek poleceń odrzuconych jako niewykonalne** (np. cel poza zasięgiem 5 DoF).
- Obliczenia: Mac + API modelu językowego; bez GPU.

**Etap 3 (opcjonalny) — uczony „ARDY dla ramienia”**
- Co: mały generator trajektorii stawów (transformer z paczkami akcji jak IMPACT albo dyfuzja z B-spline jak MPD) warunkowany: mapą wysokości (np. 64×64), stanem stawów, celem i osadzeniem tekstu (styl: „wolno”, „łukiem”, „energicznie”). Dane: trajektorie z planera etapu 1 w losowych scenach (generowane w symulacji) + nagrania teleoperacji SO-101 z LeRobot dla stylu. **Zawsze z bezpiecznikiem**: test kolizji z mapą wysokości przed wykonaniem (jak 100 próbek w Neural MP) i reaktywne odpychanie (jak DCP-RMP w DRP); przy wykryciu kolizji — powrót do planera etapu 1.
- Miary: te same co w etapie 1 **na scenach niewidzianych w treningu** (inne kształty, położenia, liczba klocków), porównanie z planerem etapu 1 przy tym samym budżecie czasu; **czas inferencji na Macu** (cel < 30 ms na paczkę [PROPOZYCJA]); gładkość/„naturalność” (ocena człowieka parami: planer vs model); **odsetek interwencji bezpiecznika** (ile trajektorii sieci odrzucono).
- Obliczenia [SZACUNEK]: SO-101 ma 5 stawów i proste sceny, więc 100K–1M trajektorii zamiast 1–10 mln. Przy szybkim planerze CPU generowanie to godziny–doba na Macu (Neural MP potrzebował 2 000 CPU × 3,5 dnia, ale z wolnym AIT\* i trudnymi scenami). Trening modelu 1–5 mln parametrów: od kilku godzin do ok. doby na jednym wynajętym GPU (punkt odniesienia: IMPACT 4,67 mln parametrów, 10 mln trajektorii, 3 dni na RTX 4090; EDMP 9 h na GTX 2080); na Macu (MPS) wolniej, do sprawdzenia.
- Warunek startu [PROPOZYCJA]: etap 3 rozpoczynać tylko, jeśli etap 1–2 ma zmierzoną wadę, którą model ma szansę naprawić (np. p98 czasu > 200 ms, nienaturalne ruchy w ocenie ludzi, porażki przy przesuwanym klocku). Literatura wskazuje, że przy dobrym modelu świata klasyka ma ~99,8% sukcesu, a zyski uczenia pojawiają się głównie przy złej percepcji i ruchomych przeszkodach.

### Gaps
- Brak bezpośrednich pomiarów jakichkolwiek planerów na SO-101 — wszystkie czasy dla Maca w tym planie to szacunki do sprawdzenia w etapie 1.
- Nie wiadomo, ile teleoperacji SO-101 w zbiorach LeRobot zawiera omijanie przeszkód — NIE SPRAWDZAŁEM.
- Bezpieczeństwo prawdziwego SO-101 przy kolizji (moment serw, ryzyko uszkodzenia) — poza zakresem literatury przeczytanej tutaj.
