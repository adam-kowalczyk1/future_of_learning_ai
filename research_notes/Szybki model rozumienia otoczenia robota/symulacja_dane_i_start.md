# Symulacja, dane syntetyczne i publiczne oraz praktyczny start: szybki, niezależny od obiektu model percepcji dla SO-101

Stan: grudzień 2026 (notatki w budowie, zapisywane przyrostowo).
Etykiety: [PEŁNY] = przeczytany pełny tekst/strona; [ABS] = tylko abstrakt; [SNIPPET] = tylko fragment z wyszukiwarki; [DOK] = dokumentacja.

## 1. Sim-to-real dla percepcji niezależnej od obiektu

### Takeaway
Percepcja „bez znajomości obiektu” (segmentacja nieznanych obiektów, punkty chwytu, głębia) przenosi się z symulacji do rzeczywistości najlepiej, gdy (a) uczy się na **głębi lub geometrii**, a nie na surowym, nierealistycznym RGB, (b) obiekty są **bardzo liczne i różne** (tysiące siatek z ShapeNet/Objaverse albo miliony proceduralnych kształtów), (c) zamiast uczyć od zera, **dostraja się mały „adapter” na gotowym modelu podstawowym** (SAM, Depth Anything). Wyniki na prawdziwych, niewidzianych obiektach: segmentacja F≈84–91% (OCID/OSD) bez ani jednego prawdziwego zdjęcia w treningu; chwyt 80–90% sukcesu na prawdziwym robocie. Ceną jest prędkość: najlepsze metody segmentacji działają 3–8 klatek/s na dużej karcie NVIDIA.

### Cited Findings

**Klasyczna randomizacja domeny (DR = losowe tekstury, światło, kamera w symulatorze, żeby świat prawdziwy wyglądał dla sieci jak „jeszcze jedna losowa wersja”)**
- Tobin i in. 2017 [ABS, wynik z 2017 r.]: detektor obiektu uczony **wyłącznie na obrazach z symulatora z nierealistycznymi losowymi teksturami**, bez wstępnego uczenia na prawdziwych zdjęciach, lokalizuje obiekty w prawdziwym świecie z dokładnością **1,5 cm** — [arXiv 1703.06907](https://arxiv.org/abs/1703.06907)
- Tobin i in. 2018 [ABS, wynik z 2017/2018 r.]: model chwytu uczony **tylko na „milionach” proceduralnie generowanych losowych obiektów** (bez żadnych realistycznych obiektów w treningu) ma **>90% sukcesu w symulacji na niewidzianych realistycznych obiektach i 80% w prawdziwych próbach chwytu**. Dokładnej liczby obiektów abstrakt nie podaje — [arXiv 1710.06425](https://arxiv.org/abs/1710.06425)

**Segmentacja nieznanych obiektów (UOIS = Unseen Object Instance Segmentation: zaznacz każdy osobny obiekt na stole, choć sieć nigdy go nie widziała)**
- UOIS-Net (Xie i in., 2019/2020) [PEŁNY, wynik z 2020 r.]: syntetyczny zbiór **TOD (Tabletop Object Dataset): 40 tys. scen × 7 ujęć ≈ 280 tys. obrazów**, 5–25 obiektów ShapeNet na scenę, render PyBullet 640×480 — **bez wysiłku na fotorealizm**. Trening wyłącznie na TOD: 100 tys. iteracji, batch 8, jedna RTX 2080 Ti. Wynik na prawdziwych zdjęciach: OCID Overlap F **81,7**, OSD **79,9** (Mask R-CNN na samym RGB: 36,6 / 46,0; na samej głębi: 79,9 / 72,2). Kluczowe zdanie autorów: uczenie na **samej głębi** lepiej uogólnia na świat rzeczywisty; dodanie nierealistycznego RGB do wejścia **obniżało** wynik, a RGB przydało się tylko do dopracowania krawędzi masek — [arXiv 1907.13236](https://arxiv.org/html/1907.13236)
- OCID = 2346 prawdziwych zdjęć z półautomatycznymi etykietami; OSD = 111 ręcznie oznaczonych zdjęć (to standardowe zbiory testowe) — [arXiv 1907.13236](https://arxiv.org/html/1907.13236) [PEŁNY]
- UOAIS-Net (Back i in., 2022) [PEŁNY, wynik z 2022 r.]: zbiór **UOAIS-Sim: 50 tys. fotorealistycznych obrazów RGB-D z 1000 scen**, render BlenderProc, **375 teksturowanych modeli** (KIT, BigBird, BOP; YCB celowo wyłączone jako test), 1–40 obiektów na losowo teksturowanej powierzchni, losowa kamera. Trening ok. **88 h na jednej A100**; inferencja **0,13 s/obraz na Titan XP (~7,7 kl./s)**; OSD Overlap F 85,2, OCID 71,9 (tabela częściowo zniekształcona w HTML — do sprawdzenia w PDF) — [arXiv 2109.11103](https://arxiv.org/html/2109.11103)
- UOIS-SAM (Cao i in., 2024–2026, wersja HTML zawiera porównanie z SAM3) [PEŁNY częściowo, 100 tys. z 157 tys. znaków]: dostraja SAM tylko **małym adapterem (6,49 mln trenowanych parametrów z 343,6 mln)** na **4000 scenach TOD (10% zbioru)**, wejście **tylko RGB** (głębia względna z zamrożonego Depth Anything V2). Koszt treningu: **2,13 godziny GPU** (bez wstępnego uczenia modeli bazowych), szczyt pamięci 14,2 GiB. Wynik: OCID Overlap/Boundary F **90,7/87,0** (wariant SAM2.1), OSD **91,1/86,2**; SAM3 z podpowiedzią tekstową bez dostrajania: OCID 84,3/81,5, OSD 86,8/80,3. Szybkość (wariant SAM1, RTX 4090D, FP32, 480×640): **258 ms/obraz (~3,9 kl./s)**, z czego sam enkoder SAM 152 ms; UOAIS-Net 171 ms, UCN 345 ms, MSMFormer 328 ms — [arXiv 2409.15481](https://arxiv.org/html/2409.15481)
- SynTable: generator danych syntetycznych do segmentacji amodalnej na stole oparty na Isaac Sim — [arXiv 2307.07333](https://arxiv.org/pdf/2307.07333) [SNIPPET]

**Punkty chwytu z geometrii**
- Contact-GraspNet (Sundermeyer i in., 2021) [PEŁNY, wynik z 2021 r.]: trening **wyłącznie syntetyczny** — ACRONYM: **8872 siatki ShapeNet, 17,7 mln symulowanych chwytów, 10 tys. scen** po 8–12 obiektów; wejście: głębia → chmura 20 tys. punktów. Prawdziwy Franka, **9 zagraconych scen, 51 niewidzianych obiektów: 90,2% sukcesu** (84,3% za pierwszym razem); 6-DOF GraspNet 62,7%. Inferencja 0,28 s na scenę (0,19 s lokalnie). Trening **ok. 40 h na jednej V100** — [arXiv 2103.14127](https://arxiv.org/html/2103.14127)
- GraspGen (NVIDIA, 2025) [PEŁNY]: **53,1 mln syntetycznych chwytów na 36 366 siatkach Objaverse** (licencja CC BY, 1156 kategorii LVIS), etykiety przez symulowane „potrząsanie” w Isaac; chwytaki: Franka, Robotiq-2F-140, przyssawka 30 mm. Prawdziwy UR10: **90,5% na pojedynczych obiektach, 81,3% ogółem** w zagraconych scenach (M2T2 52,6%, AnyGrasp 63,7%). Koszt: **ok. 3000 godzin GPU V100** na generację danych i trening. Liczby parametrów i czasu inferencji praca nie podaje — [arXiv 2507.13097](https://arxiv.org/html/2507.13097)

**Głębia z jednego obrazu (monokularna)**
- Depth Anything V2 (2024) [PEŁNY]: nauczyciel (DINOv2-G) uczony **wyłącznie na 595 tys. syntetycznych obrazach** (BlendedMVS 115 tys., Hypersim 60 tys., IRS 103 tys., TartanAir 306 tys., Virtual KITTI 2 20 tys.; suma z tabeli 604 tys. — niespójność w pracy), potem pseudo-etykietuje **ok. 62 mln prawdziwych zdjęć** dla uczniów 25 mln–1,3 mld parametrów. Uzasadnienie: syntetyczne etykiety są ostrzejsze i obejmują obiekty przezroczyste/odblaskowe; dodanie 5% prawdziwych etykiet (HRWSI) **pogarszało** ostrość. Modele metryczne dostrojono na syntetycznych Hypersim (wnętrza) i Virtual KITTI — [arXiv 2406.09414](https://arxiv.org/html/2406.09414)

### Inferences
- Wzorzec powtarza się w trzech zadaniach (segmentacja, chwyt, głębia): **syntetyka + geometria/głębia przenosi się bez dostrajania na prawdziwe obiekty**, a syntetyczne RGB przenosi się źle, chyba że jest fotorealistyczne albo idzie przez zamrożony model bazowy (SAM, DINOv2, Depth Anything). Dla SO-101 bez kamery głębi oznacza to: głębię brać z gotowego Depth Anything V2 (lub z iPhone’a z LiDAR, jeśli to model Pro — do sprawdzenia u użytkownika), a własny mały model uczyć na wejściu „RGB + głębia względna”.
- Najlepsze dziś wyniki osiąga się **dostrajając mały adapter (miliony, nie dziesiątki milionów parametrów) na 4 tys. syntetycznych scen w ~2 h GPU** (UOIS-SAM). To skala, która mieści się na Macu. Problemem jest szybkość: SAM w pełnej wersji to ~0,26 s/obraz na RTX 4090, więc na Macu raczej 1 s lub więcej (wniosek, nie pomiar). Szybki model 20–50 mln parametrów trzeba więc **destylować** (uczyć małą sieć naśladować dużą) — na syntetyce z idealnymi etykietami i na pseudo-etykietach z własnych zdjęć.
- Dla chwytu SO-101 (szczęki ok. kilku cm) gotowe modele uczone pod Frankę/Robotiq nie pasują wprost do geometrii chwytaka; GraspGen pokazuje jednak, że dane chwytu można wygenerować dla dowolnego chwytaka z siatek Objaverse — tyle że kosztem tysięcy godzin GPU w pełnej skali.

### Gaps
- Nie znalazłem pracy, która mierzy sim-to-real dla **punktów kluczowych niezależnych od obiektu** (keypoints) na tanim ramieniu typu SO-100/SO-101 (NIE ZNALAZŁEM w tej rundzie).
- Nie mam liczby obiektów w pracy Tobina 2018 (abstrakt mówi tylko „miliony”) ani wyniku na konkretnym zbiorze YCB.
- Prędkości metod UOIS na Apple Silicon — NIE ZNALAZŁEM pomiarów.
- MetaGraspNet i GraspNet-1Billion — opisane w sekcji 3, jeśli znajdę dane.

## 2. Symulatory i renderery na jednej maszynie dla SO-100/SO-101

### Takeaway
Na Macu realnie działają **MuJoCo (zwykły renderer OpenGL, CPU-fizyka)** i **Genesis (backend Apple Metal)**; wszystkie szybkie „wsadowe” renderery GPU (MJX+Madrona, MuJoCo Warp, ManiSkill3/SAPIEN, Isaac Sim/Lab) wymagają **karty NVIDIA**, a Isaac Sim w ogóle nie ma wersji na macOS. Gotowe modele ramienia istnieją: `trs_so_arm100` w MuJoCo Menagerie (SO-100, 5 stopni swobody + chwytak), pliki **MJCF i URDF dla SO-101** w repozytorium TheRobotStudio, agent SO100 i zadanie GraspCube w ManiSkill3, SO-101 w Isaac Lab (LeIsaac, NVIDIA Isaac Teleop). Do generowania danych percepcyjnych (setki tysięcy obrazów) nie potrzeba jednak szybkości RL: nawet kilkadziesiąt klatek/s z MuJoCo na Macu daje 100 tys. obrazów w ~1 dobę (wniosek z arytmetyki, nie pomiar).

### Cited Findings

**Modele SO-100/SO-101**
- MuJoCo Menagerie `trs_so_arm100` [DOK]: model MJCF ramienia SO-ARM100 (TheRobotStudio), wymaga **MuJoCo ≥ 3.1.6**, aktuatory **pozycyjne**, przybliżone limity stawów, ręcznie zrobione wypukłe siatki kolizyjne szczęk + dodatkowe prostopadłościany kolizyjne, `impratio=10`, `cone=elliptic`; plik `scene.xml` z podłożem i niebem; **brak kamery w modelu**; licencja Apache-2.0; **SO-101 nie jest wspomniane** — [GitHub mujoco_menagerie/trs_so_arm100](https://github.com/google-deepmind/mujoco_menagerie/tree/main/trs_so_arm100)
- Repozytorium TheRobotStudio/SO-ARM100, katalog `Simulation/SO101`: `so101_new_calib.urdf`, `so101_old_calib.urdf` oraz pliki **MJCF** dla SO-101 (nazw nie pokazano na stronie), README o różnicach kalibracji i generacji MJCF z CAD — [GitHub SO-ARM100/Simulation](https://github.com/TheRobotStudio/SO-ARM100/tree/main/Simulation) [DOK, lista plików niepełna]
- ManiSkill3 ma zadanie `so100_arm/grasp_cube` (agent SO100, sterowanie `pd_joint_target_delta_pos`, opcja konfiguracji randomizacji domeny) — [kod źródłowy ManiSkill](https://maniskill.readthedocs.io/en/latest/_modules/mani_skill/envs/tasks/digital_twins/so100_arm/grasp_cube.html) [SNIPPET; strona dokumentacji niedostępna z tej sesji]
- LeIsaac (LightwheelAI): Isaac Lab + LeRobot, teleoperacja SO-101 Leader w symulacji, zapis wprost do formatu LeRobot — [docsearch LeIsaac](https://docsearch.algolia.com/mcp/docs/repo/lightwheelai/leisaac) [SNIPPET]; NVIDIA Isaac Teleop: przewodnik SO-101 sim + real, dane w formacie LeRobot, dostrajanie GR00T N1.7 (część kroków oznaczona jako niegotowa w wersji preview) — [Isaac Teleop LeRobot SO-101](https://nvidia.github.io/IsaacTeleop/main/getting_started/lerobot/index.html) [SNIPPET]

**Przepustowość renderowania (obrazy/s)**
- ManiSkill3 (2024/2025) [PEŁNY, 100 tys. z 149 tys. znaków]: symulacja z renderowaniem **do 30 000+ kl./s** w testowanych środowiskach; scena pokojowa ReplicaCAD ~2000+ kl./s (RoboCasa bez równoległości GPU: ~25 kl./s). Przy kamerze 128×128 (RGB + głębia + segmentacja) i 128 środowiskach ManiSkill3 zużywa **3,5 GB** pamięci GPU, Isaac Lab **14,1 GB** (Isaac Lab powyżej 128 środowisk zabrakło pamięci; Isaac Lab śledzi promienie, ManiSkill rasteryzuje — porównanie nie całkiem uczciwe). Bufor 200 tys. klatek 128×128 RGB ≥ 9 GB. PPO z obrazu 128×128 (PickCube, RTX 4090) ~10 min. Sim-to-real: **ramię Koch v1.1 za 300 USD + kamera telefonu**, PPO z siecią Nature CNN, 256 środowisk, 15 mln próbek, ~1 h na RTX 4090 → **22/24 (91,6%) bez dostrajania w realu** — [arXiv 2410.00425](https://arxiv.org/html/2410.00425)
- lerobot-sim2real (Stone Tao, ManiSkill) [DOK]: samouczek „zero-shot RGB sim2real” dla **SO100/SO101** chwytającego kostki 2,5 cm. Kroki: kalibracja serw → ustawienie kamery w symulacji (przykład pozycji [0,7; 0,37; 0,28] m) → **nakładka obrazu symulacji na podgląd na żywo i strojenie FOV** (autorzy: „najtrudniejszy krok”) → **„green screen”: zdjęcie tła bez robota wklejane jako tło symulacji** (128×128) → PPO: 1024 środowisk, 100 mln kroków; zwykle **25–40 mln kroków ≈ 1 h na RTX 4090**, **8–10 GB pamięci GPU**; wymaga karty NVIDIA ≥ 8 GB (Colab działa, ale wolno); wdrożenie przy 15 Hz. **Wskaźnika sukcesu w realu nie podano**; typowe porażki: zła kalibracja serw i kamery — [GitHub lerobot-sim2real](https://github.com/StoneT2000/lerobot-sim2real), [docs/zero_shot_rgb_sim2real.md](https://github.com/StoneT2000/lerobot-sim2real/blob/main/docs/zero_shot_rgb_sim2real.md)
- MuJoCo Playground (MJX + Madrona, 2025) [PEŁNY, 100 tys. z 125 tys. znaków]: kroki środowiska z obrazem: CartpoleBalance ~**403 000/s**, PandaPickCubeCartesian ~**37 000/s** (jedna kamera; rozdzielczości i karty tekst nie podaje). Sim-to-real Franka PickCube z obrazu 64×64 RGB: **12/12 (100%)**, trening ~10 min na RTX 4090. Ray tracer Madrona napisany w CUDA (NVIDIA); autorzy: wizja z Madroną „na wczesnym etapie” — [arXiv 2502.08844](https://arxiv.org/html/2502.08844v1)
- MuJoCo Warp (MJWarp) [DOK]: „zaprojektowany dla sprzętu NVIDIA”, wymaga **GPU NVIDIA do szybkiej symulacji**, CPU tylko do debugowania; wsadowy renderer śledzący promienie: siatki, tekstury, wiele kamer o różnych rozdzielczościach/FOV, rybie oko i dystorsja, światła i cienie, Gaussian splats; deklaruje „miliony klatek/s na GPU NVIDIA” **bez podanych warunków**; `pip install mujoco-warp`; rozwijany przez DeepMind i NVIDIA (projekt Newton). Apple/macOS nie są wspomniane — [README mujoco_warp](https://raw.githubusercontent.com/google-deepmind/mujoco_warp/main/README.md)
- Genesis [DOK]: kompilator kerneli celuje w **CUDA, AMD ROCm, Apple Metal, Vulkan, x86, ARM64**; na Apple Silicon używa Metal/MPS przez PyTorch; renderery: Nyx (własny), Luisa (ray tracer), Pyrender (rasteryzator); `pip install genesis-world`, Python ≥ 3.12; „Genesis World 1.0” — wpis z maja 2026; **brak liczb FPS na stronie** i **brak wzmianki o SO-100/SO-101**; licencja Apache 2.0 — [GitHub Genesis](https://github.com/Genesis-Embodied-AI/Genesis)
- Isaac Sim 5.x/6.x [SNIPPET]: wymagania w wynikach wyszukiwania są sprzeczne — strona wymagań wymienia jako poziomy GeForce **RTX 4080/5080 16 GB** i RTX PRO 6000 Blackwell 48 GB; post na forum podaje minimum 8 GB (zalecane 10 GB); dla wersji 2023.1.1 minimum RTX 2070 8 GB. **Karty bez rdzeni RT (A100, H100) nie są wspierane** (dok. 6.0.1). Systemy: **Ubuntu 22.04/24.04 i Windows 11**; macOS nie występuje na liście — [wymagania Isaac Sim 6.0.0](https://docs.isaacsim.omniverse.nvidia.com/6.0.0/installation/requirements.html), [forum NVIDIA](https://forums.developer.nvidia.com/t/is-8gb-vram-enough-for-basic-isaac-sim-5-1-usage/373600) (strony dokumentacji niedostępne z tej sesji; tylko fragmenty)

### Inferences
- Dla tego użytkownika (Mac, brak NVIDIA) najtańszą ścieżką jest **MuJoCo na Macu** (projekt już go ma: `src/sim/so100.py`) z dodaną kamerą i renderowaniem przez `mujoco.Renderer` (RGB, głębia, maska segmentacji są w MuJoCo natywnie). Szybkie renderery wsadowe (ManiSkill3, MJWarp, Madrona) dają 10³–10⁵ kl./s, ale tylko na NVIDIA; opłaca się po nie sięgać dopiero przy uczeniu polityk RL z obrazu, nie przy zbiorze 100 tys.–1 mln obrazów do percepcji.
- Najbliższy gotowy, sprawdzony przepis sim-to-real dla SO-100/101 to **lerobot-sim2real (ManiSkill + green screen)**, ale wymaga NVIDIA ≥ 8 GB, czyli wynajęcia GPU w chmurze. Pomysł „green screen” (prawdziwe tło + wyrenderowane robot i obiekty) można przenieść do własnego generatora w MuJoCo: wklejać prawdziwe zdjęcia tła z kamery z góry jako tło i losować obiekty — to łączy realizm tła z idealnymi etykietami.
- Isaac Sim/Lab jest dla tego użytkownika nieopłacalny na start (brak macOS, ≥ 8–16 GB VRAM RTX, ciężka instalacja); sens ma tylko, gdy trzeba fotorealistycznego śledzenia promieni (np. obiekty przezroczyste).

### Gaps
- Nie znalazłem zmierzonej liczby klatek/s dla `mujoco.Renderer` (OpenGL/CGL) na Apple Silicon ani dla Genesis na Metal (NIE ZNALAZŁEM).
- Strony dokumentacji ManiSkill (readthedocs), MuJoCo (readthedocs), NVIDIA (docs.nvidia.com, docs.isaacsim.omniverse.nvidia.com) były **niedostępne z tej sesji** (blokada sieci) — wymagania Isaac Sim i obsługę macOS w ManiSkill trzeba potwierdzić bezpośrednio.
- Nie znalazłem oficjalnego środowiska gym LeRobot z SO-101 i renderowaniem kamer (patrz sekcja 5 — sprawdzane osobno).

## 3. Dane publiczne bez dostrajania pod konkretne obiekty

### Takeaway
Do **percepcji niezależnej od obiektu** najbardziej przydają się zbiory z idealnymi etykietami geometrii: syntetyczne TOD (≈280 tys. obrazów), UOAIS-Sim (50 tys.), MetaGraspNet (217 tys., wersja V2 >296 tys.), ACRONYM (17,7 mln chwytów) oraz siatki Objaverse (800 tys.+, XL 10 mln+) do własnego renderu. Duże zbiory robotyczne (Open X-Embodiment, DROID, dane społeczności LeRobot) **nie mają etykiet masek ani punktów chwytu** — to zapisy demonstracji (obraz + kąty + polecenie). Dla tego projektu są cenne jako **prawdziwe, nieoznaczone zdjęcia ramion SO-100/101 i stołów** do pseudo-etykietowania (np. przez SAM/Depth Anything) i do testu, czy model nie gubi się na cudzych scenach — a nie jako dane treningowe z gotowymi etykietami.

### Cited Findings

**Zbiory robotyczne (demonstracje)**
- Open X-Embodiment (2023) [ABS, wynik z 2023 r.]: dane z **22 robotów, 21 instytucji, 527 umiejętności (160 266 zadań)** w ujednoliconym formacie — [arXiv 2310.08864](https://arxiv.org/abs/2310.08864)
- DROID (2024) [ABS]: **76 tys. trajektorii (350 h)**, **564 sceny, 84 zadania**, 50 osób zbierających w Ameryce Pn., Azji i Europie przez 12 miesięcy; pełny zbiór otwarty — [arXiv 2403.12945](https://arxiv.org/abs/2403.12945). Liczby kamer i rozmiaru na dysku nie potwierdziłem w tej rundzie (NIE ZNALAZŁEM w przeczytanym abstrakcie).
- SmolVLA (2025) [PEŁNY, 100 tys. z 127 tys. znaków]: pretrening na **481 zbiorach społeczności z Hugging Face, 22,9 tys. epizodów, 10,6 mln klatek**, jeden typ robota (**SO100**; SO101 nie było w pretreningu). Kamery ręcznie zmapowane na widok **z góry, z nadgarstka, z boku** (OBS_IMAGE_1..3); opisy zadań były zaszumione („task desc”, „Hold”), więc przepisano je modelem Qwen2.5-VL-3B. 30 kl./s, obrazy skalowane do 512×512. Model 450 mln parametrów; pretrening 200 tys. kroków, batch 256, 4 GPU; cały projekt ok. **30 tys. godzin GPU**. Wynik na prawdziwym SO-100: SmolVLA średnio **78,3%**, π0 3,5 mld 61,7%, ACT 48,3% — [arXiv 2506.01844](https://arxiv.org/html/2506.01844v1)
- Community Dataset v3 (HuggingFaceVLA, karta z 10.12.2025) [DOK]: **791 zbiorów, 50 622 epizody, 25 971 082 klatki, 251,5 h**, 235 autorów, 46 typów robotów; najczęstsze: so100 (248 zbiorów), so101_follower (124), so100_follower (121), so101 (82) — razem **575 zbiorów SO-100/101 (≈73%)**; repozytorium zajmuje **ok. 667 GB** (wartość `usedStorage` z API HF) — [HF HuggingFaceVLA/community_dataset_v3](https://huggingface.co/datasets/HuggingFaceVLA/community_dataset_v3)
- Liczba zbiorów na Hugging Face z tagiem `so101`: **2445**, z tagiem `so100`: **5018** (zapytanie do API HF 9.12.2026, z paginacją; tag nadaje autor, więc część to zbiory testowe/puste) — [API HF datasets?filter=so101](https://huggingface.co/api/datasets?filter=so101&limit=1000) [DOK, własne zliczenie]
- Przykładowe zbiory referencyjne LeRobot: `lerobot/svla_so101_pickplace` — 50 epizodów, 11 939 klatek, 30 kl./s, **2 kamery 640×480 (up, side)**, wideo AV1; `lerobot/svla_so100_pickplace` — 50 epizodów, 19 631 klatek, **kamery top + wrist 640×480** — [HF svla_so101_pickplace](https://huggingface.co/datasets/lerobot/svla_so101_pickplace), [HF svla_so100_pickplace](https://huggingface.co/datasets/lerobot/svla_so100_pickplace) [DOK, meta/info.json]
- Na HF istnieją już symulacyjne zbiory SO-101 w MuJoCo, np. `1006labs/so101-table-clean-mujoco` (rozmiar 1–10 mln wierszy według tagu) — [HF 1006labs/so101-table-clean-mujoco](https://huggingface.co/datasets/1006labs/so101-table-clean-mujoco) [DOK, tylko metadane; jakości nie sprawdzałem]

**Zbiory percepcyjne z etykietami (segmentacja, chwyt, głębia)**
- TOD (UOIS): 40 tys. scen × 7 ujęć, ShapeNet, PyBullet — patrz sekcja 1 — [arXiv 1907.13236](https://arxiv.org/html/1907.13236)
- UOAIS-Sim: 50 tys. obrazów RGB-D, 375 modeli, BlenderProc — [arXiv 2109.11103](https://arxiv.org/html/2109.11103)
- GraspNet-1Billion (2019/2020) [ABS, wersja arXiv]: **87 040 obrazów RGB-D, ponad 370 mln póz chwytu**, prawdziwe zdjęcia zagraconych scen, analityczna ocena dowolnego chwytu — [arXiv 1912.13470](https://arxiv.org/abs/1912.13470). Uwaga: nazwa „1Billion” i wersja konferencyjna podają inne liczby; w abstrakcie arXiv są te powyżej.
- MetaGraspNet (2022) [SNIPPET]: **217 tys. syntetycznych obrazów RGB-D, 82 typy przedmiotów**, etykiety: detekcja, segmentacja amodalna, **punkty kluczowe**, kolejność chwytania, chwyty dla szczęk i przyssawki; prawdziwy zbiór testowy **>2,3 tys. obrazów** w 5 poziomach trudności + zbiór nieznanych obiektów; wersja **MetaGraspNetV2 (IEEE T-ASE 2023): >296 tys. obrazów** — [arXiv 2208.03963](https://arxiv.org/abs/2208.03963v1), [GitHub MetaGraspNet](https://www.github.com/maximiliangilles/MetaGraspNet)
- DREDS (2022) [ABS]: **130 tys. fotorealistycznych obrazów RGB** z symulowaną głębią aktywnego stereo z realistycznym szumem, obiekty lustrzane i przezroczyste; model uczony na DREDS przenosi się bez dostrajania na prawdziwe zbiory (ClearGrasp) — [arXiv 2208.03792](https://arxiv.org/abs/2208.03792)
- ACRONYM: 8872 siatki ShapeNet, 17,7 mln chwytów (patrz sekcja 1) — [arXiv 2103.14127](https://arxiv.org/html/2103.14127)

**Losowe obiekty do własnego renderu**
- Objaverse 1.0 (2022) [ABS]: **800 tys.+ modeli 3D** z opisami i tagami — [arXiv 2212.08051](https://arxiv.org/abs/2212.08051)
- Objaverse-XL (2023) [ABS]: **ponad 10 mln obiektów 3D** (deduplikowane; projekty ręczne, fotogrametria, skany); Zero123 uczony na >100 mln wyrenderowanych widokach — [arXiv 2307.05663](https://arxiv.org/abs/2307.05663)
- Podzbiór Objaverse z licencją CC BY nakładający się na LVIS: **36 366 siatek / 1156 kategorii** (użyty w GraspGen) — [arXiv 2507.13097](https://arxiv.org/html/2507.13097)

### Inferences
- Dla szybkiego modelu „gdzie są obiekty, gdzie je chwycić, jak daleko” najprostszy zestaw startowy to: **TOD lub UOAIS-Sim (segmentacja) + MetaGraspNet (keypointy, chwyty) + własny render MuJoCo z siatkami Objaverse i proceduralnymi bryłami** dopasowany do geometrii SO-101 i jego kamer. Zbiory demonstracji (community v3, DROID) warto pobrać **tylko jako próbkę kilku tysięcy klatek z kamer top/wrist** — do pseudo-etykiet i testu odporności — bo pełne 667 GB nie wnosi etykiet percepcyjnych.
- Kamery w danych społeczności mają typowo **640×480 i 30 kl./s, widoki top/wrist/side** — zgodne z konfiguracją użytkownika (iPhone z góry, kamera USB na nadgarstku, webcam z boku). To ułatwia test „czy mój model działa na cudzych SO-101”.

### Gaps
- Nie sprawdziłem licencji każdego zbioru percepcyjnego (TOD, UOAIS-Sim, MetaGraspNet) pod kątem użycia komercyjnego.
- Liczby kamer i rozmiaru DROID oraz rozmiaru OXE w TB — NIE ZNALAZŁEM w przeczytanych abstraktach.
- Nie znalazłem publicznego zbioru masek/keypointów nagranego **na SO-100/SO-101** (NIE ZNALAZŁEM).

## 4. Budżet obliczeń: Apple Silicon vs jedna karta NVIDIA vs chmura

### Takeaway
Jedyny porównywalny, oficjalny punkt odniesienia (dokumentacja LeRobot) mówi, że ta sama nauka ACT trwa **~30–60 min na RTX 4090/3090 i ~6–14 h na Apple M1/M2/M3 Max (MPS)** — czyli Mac „Max” jest ok. **10× wolniejszy** od jednej konsumenckiej karty NVIDIA. Wynajęcie RTX 4090 kosztuje **ok. 0,3–0,7 USD/h** (H100 ok. 2–3 USD/h). Dla modelu 20–50 mln parametrów na 100 tys.–1 mln obrazów wychodzi (szacunek): **od <1 h do kilku godzin na wynajętej 4090 (kilka USD)** albo **od kilku godzin do 1–2 dób na Macu Max**. Najtańsza rozsądna ścieżka: generować dane i robić małe próby na Macu, a pełny trening puścić na wynajętej 4090.

### Cited Findings
- LeRobot „Compute & Hardware Guide” [DOK, liczby orientacyjne ±50%]: 5 epok na zbiorze ~50 epizodów (~45 tys. klatek 640×480): **ACT, RTX 4090/3090, batch 8: ~30–60 min**; ACT na L4/A10G: ~1–2 h; Diffusion na 4090: ~2–4 h; SmolVLA na L4/A10G (batch 4): ~3–6 h; SmolVLA na A100 40 GB: ~1–2 h; π0/π0.5 na A100: ~4–8 h; **ACT na Apple Silicon M1/M2/M3 Max (MPS), batch 4: ~6–14 h**. Pamięć: ACT ~2–6 GB, Diffusion ~8–14 GB, SmolVLA ~10–16 GB, π0 ~24–40 GB. Zasada: uczenie przez naśladowanie zbiega w **5–10 epokach**; „CPU only — nie trenuj” — [HF LeRobot hardware_guide](https://huggingface.co/docs/lerobot/hardware_guide)
- LeRobot [DOK]: trening na Macu przez `--policy.device=mps`; alternatywy: Google Colab (notatnik ACT) i **Hugging Face Jobs** (`--job.target=a10g-small` itd., płatność za sekundę, domyślny limit 48 h) — [HF LeRobot il_robots](https://huggingface.co/docs/lerobot/il_robots)
- Ceny chmury (zestawienia z maja–listopada 2026, ceny zmienne) [SNIPPET]: RunPod **RTX 4090: 0,34 USD/h (Community) / 0,69 USD/h (Secure)** (jedno źródło z października 2026: 0,89 USD/h Secure); RunPod H100 PCIe 1,99–2,89 USD/h, H100 SXM 2,69–4,39 USD/h; Vast.ai RTX 4090 typowo **0,29–0,50 USD/h** (minimum ok. 0,13), H100 ok. 0,90–2,21 USD/h zależnie od źródła — [RunPod pricing](https://www.runpod.io/gpu-cloud/pricing), [Spheron 2026](https://www.spheron.network/blog/gpu-cloud-pricing-comparison-runpod-vs-vastai-2026/), [dev.to 2026](https://dev.to/jovan_chan_9500711396d4e6/cloud-gpu-pricing-compared-runpod-vs-vastai-vs-lambda-labs-2026-35bn)
- Porównanie M4 Max vs RTX 4090 na ResNet-50 z blogów [SNIPPET, wątpliwe]: 4090 ~3× szybsza (ok. 15 s vs 45–50 s na „epokę”), ale liczby są wewnętrznie niespójne (epoka ImageNet w 15 s ≠ ~1400 obr./s podawane gdzie indziej); nie podano wersji PyTorch ani batcha — [scalastic.io](https://scalastic.io/en/apple-silicon-vs-nvidia-cuda-ai-2025/), [bestgpuforai](https://bestgpuforai.com/articles/best-gpu-for-pytorch/)
- PyTorch MPS ma narzut względem natywnego MLX (przykład z inferencji LLM: MLX-LM 58,0 tok/s vs PyTorch MPS 40,9 tok/s na tym samym M4 Max) i mniej operatorów niż CUDA; brak treningu rozproszonego na MPS [SNIPPET] — [markaicode CUDA vs Metal](https://markaicode.com/vs/cuda-vs-metal/), [scalastic.io](https://scalastic.io/en/apple-silicon-vs-nvidia-cuda-ai-2025/)
- Punkty odniesienia z prac percepcyjnych (patrz sekcja 1): adapter UOIS-SAM **2,13 h GPU**; UOIS-Net 100 tys. iteracji × batch 8 (RTX 2080 Ti); Contact-GraspNet **~40 h V100**; UOAIS-Net **~88 h A100**; wizyjne PPO w ManiSkill3 ~1 h na RTX 4090 (15 mln próbek); GraspGen ~3000 h GPU V100 (z generacją danych) — [arXiv 2409.15481](https://arxiv.org/html/2409.15481), [arXiv 1907.13236](https://arxiv.org/html/1907.13236), [arXiv 2103.14127](https://arxiv.org/html/2103.14127), [arXiv 2109.11103](https://arxiv.org/html/2109.11103), [arXiv 2410.00425](https://arxiv.org/html/2410.00425), [arXiv 2507.13097](https://arxiv.org/html/2507.13097)

### Inferences
- **Przeliczenie (moja arytmetyka, nie pomiar):** z tabeli LeRobot ACT widzi 5 × 45 tys. = 225 tys. próbek (2 kamery 640×480). 4090: 225 tys./(1800–3600 s) ≈ **60–125 próbek/s**; Mac Max: 225 tys./(21 600–50 400 s) ≈ **4,5–10 próbek/s** → stosunek ≈ 10×. Sieć percepcyjna 20–30 mln parametrów na jednym obrazie 256×256 ma ok. 9× mniej pikseli niż ACT na dwóch kamerach 640×480, więc przepustowość może być rzędu kilkuset próbek/s na 4090 i kilkudziesięciu na Macu Max (szacunek; do zmierzenia w tygodniu 1).
- **Tabela szacunkowa** (model 20–50 mln parametrów, obrazy ≤320×240, zakładane 500 próbek/s na 4090 i 50 próbek/s na Macu Max; rzeczywistość ±2×):

| Zbiór × epoki | Próbki | RTX 4090 (własna lub wynajęta) | Koszt wynajmu 4090 (0,35–0,7 USD/h) | Mac M-Max (MPS) | Zwykły Mac M1–M4 (nie Max/Pro) |
|---|---|---|---|---|---|
| 100 tys. × 10 | 1 mln | ~0,5 h | ~0,2–0,4 USD | ~5–6 h | prawdopodobnie 2–4× dłużej niż Max (brak pomiaru) |
| 100 tys. × 30 | 3 mln | ~1,7 h | ~0,6–1,2 USD | ~17 h | j.w. |
| 1 mln × 10 | 10 mln | ~5,5 h | ~2–4 USD | ~2,3 doby | niepraktyczne |

- **Dostrajanie** (np. adapter na zamrożonym enkoderze, jak w UOIS-SAM) jest o rząd tańsze niż trening od zera: kilkadziesiąt tys. próbek, godzina–dwie na Macu.
- **Render nie jest wąskim gardłem**: nawet przy 20 kl./s z MuJoCo na Macu 100 tys. obrazów to ~1,4 h, a 1 mln ~14 h (arytmetyka). Wąskim gardłem będzie trening na MPS i ładowanie danych; obrazy warto zapisywać jako małe PNG/JPEG lub tablice, nie jako wideo AV1.
- **MLX** może być szybszy od PyTorch MPS, ale wymaga przepisania modelu i nie ma gotowych przepisów LeRobot; dla startu PyTorch MPS + wynajęta 4090 to mniejsze ryzyko.

### Gaps
- Nie znalazłem rzetelnego, powtarzalnego pomiaru treningu CNN (obrazy/s) na M3/M4 Max w PyTorch MPS ani w MLX (NIE ZNALAZŁEM); blogowe liczby są niespójne.
- Nie wiem, jaki dokładnie Mac ma użytkownik (M-chip, liczba rdzeni GPU, RAM) — to zmienia czasy 2–4×.
- Ceny chmury szybko się zmieniają; podane to migawki z 2026 r.

## 5. Plan startowy krok po kroku i plan 4-tygodniowy

(w toku)
