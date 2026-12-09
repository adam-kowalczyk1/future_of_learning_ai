# Małe, szybkie modele widzenia dla robota i destylacja dużych modeli w szybkich uczniów (stan na XII 2026)

> Notatki z 2026-12-09. Etykiety: **[PEŁNY]** = przeczytany pełny tekst albo tabela (arxiv.org/html), **[ABS]** = tylko streszczenie (export.arxiv.org API), **[SNIPPET]** = tylko fragment z wyszukiwarki, niezweryfikowany, **NIE ZNALAZŁEM** = szukano i nie znaleziono, **[WNIOSEK]** = moje rozumowanie, nie pomiar. Daty to daty pierwszej wersji na arXiv; wszystko sprzed 2025 r. oznaczam „starsze”.
> Kontekst: ramię SO-101; kamery: telefon z góry, kamera USB na nadgarstku, kamera z przodu; Mac z Apple Silicon albo jedna karta GPU. Wolny planista LLM (4–8 s na wywołanie) ma pod sobą szybką pętlę ≥10–30 Hz, która musi działać na NOWYCH obiektach bez douczania. W teście z 8 XII 2026 Opus 5.5 i Fable 5.2 nie pomyliły ani razu obiektu, ale chybiały o centymetry (błąd głębi ok. 2,5 cm) i chwyt płaskiej płytki wyszedł 0/5 ([raport użytkownika](../../reports/Modele%20językowe%20na%20SO101%20po%20teście.md)). Mirage (Cactus Compute, ok. 22 MB) jest opisany osobno ([notatka](../Pytania%20integracja%20i%20myślenie/mirage_maly_model_wzrokowy.md)).
> Słowniczek (raz): **szkielet (backbone)** = sieć zamieniająca obraz w wektory cech; **cechy gęste** = osobny wektor dla każdej łatki obrazu (np. 16×16 px), potrzebne do masek i wskazywania miejsc; **destylacja** = uczenie małego modelu-ucznia naśladowania wyjść dużego modelu-nauczyciela; **zero-shot** = bez douczania na danym zbiorze/obiekcie; **AP / APr** = średnia precyzja detekcji (APr = na rzadkich klasach LVIS, najlepszy wskaźnik „nowych” obiektów); **J&F** = miara jakości masek w wideo (0–100); **mIoU / IoU** = pokrycie maski z prawdą; **ANE / Neural Engine** = układ do sieci neuronowych w Apple Silicon; **CoreML** = format i silnik Apple do uruchamiania modeli; **MPS** = backend PyTorch na GPU Maca; **FPS** = klatki na sekundę; **homografia** = macierz 3×3 przeliczająca piksel na punkt płaszczyzny stołu.

## 1. Małe ogólne szkielety (DINOv2/v3, RADIO, EfficientViT, SigLIP2, Theia): szybkość na Macu i jakość cech gęstych

### Takeaway
Najlepszym znalezionym małym szkieletem z cechami gęstymi jest DINOv3 ViT-S/16 (21M) lub ViT-S+ (29M), destylowany z 7B: na segmentacji i głębi lepszy od DINOv2-S, a model tej wielkości z głowicą gęstą chodzi na Macu w ok. 25–33 ms na Neural Engine (pomiar Apple dla Depth Anything V2 Small na DINOv2-S). RADIO/C-RADIOv4 i SigLIP2 nie mają wariantów „small” (najmniejsze: C-RADIOv4 412M, SigLIP2 ViT-B 86M); Theia (86M) ma dobre wyniki na robotach, ale tylko z uczeniem z pokazów.

### Cited Findings
- **DINOv3** (VIII 2025) [PEŁNY], Fig. 16(a): rodzina destylowana z ViT-7B: ViT-S 21M (12 / 63 GFLOPs przy 256 / 512 px), ViT-S+ 29M (16 / 79), ViT-B 86M (47 / 216), ViT-L 300M (163 / 721), ViT-H+ 840M; ConvNeXt-T 29M (5 / 20 GFLOPs), -S 50M, -B 89M, -L 198M. O ViT-S: „designed to run efficiently on resource-constrained devices such as laptops” — [DINOv3, arXiv 2508.10104](https://arxiv.org/html/2508.10104)
- DINOv3, Tab. 14 (zadania gęste, małe modele) [PEŁNY]: ViT-S DINOv2 → DINOv3: ADE20k (segmentacja) 45.5 → 47.0 mIoU; NYU (głębia, RMSE, mniej = lepiej) 0.446 → 0.403; DAVIS (śledzenie przez dopasowanie cech) 73.6 → 72.7; NAVI (dopasowanie punktów) 53.4 → 56.3; SPair 51.6 → 50.4. ViT-S+ DINOv3: 48.8 / 0.399 / 75.5 / 57.1 — [DINOv3](https://arxiv.org/html/2508.10104)
- DINOv3, Tab. 15 [PEŁNY]: ConvNeXt-T destylowany z DINOv3 ma 42.7 mIoU na ADE20k wobec 24.8 dla ConvNeXt-T uczonego z etykietami ImageNet-22k (512 px); autorzy: sieci splotowe łatwiej skwantyzować (zmniejszyć precyzję liczb) niż ViT — [DINOv3](https://arxiv.org/html/2508.10104)
- **Twardy pomiar na Macu** [PEŁNY]: Apple, Depth Anything V2 Small w CoreML (DPT na DINOv2-S, 24.8M parametrów, float16 49.8 MB, wejście 518×396): 31.10 ms iPhone 12 Pro Max, 33.90 ms iPhone 15 Pro Max, **32.80 ms MacBook Pro M1 Max, 24.58 ms MacBook Pro M3 Max**, wszędzie „Neural Engine”; błąd F16 vs PyTorch abs-rel 0.0089 — [apple/coreml-depth-anything-v2-small](https://huggingface.co/apple/coreml-depth-anything-v2-small)
- DINOv3 ViT-S/16 w polityce dyfuzyjnej (symulacja; Push-T, Lift, Can, Square): do +10 pp sukcesu na Can wobec ResNet-18, remis na pozostałych; zamrożony DINOv3 „remains competitive” [ABS] (IX 2025) — [DINOv3-Diffusion Policy, 2509.17684](https://arxiv.org/abs/2509.17684)
- DINOv3 jako zamrożony szkielet w zbiorach jagód: segmentacja dobra, detekcja ograniczona przez „patch discretization” (łatki 16 px) [ABS] (III 2026) — [2603.02419](https://arxiv.org/abs/2603.02419)
- **AM-RADIO** (XII 2023, starsze) [ABS]: destylacja wielu nauczycieli (CLIP, DINOv2, SAM) w jeden model; wariant E-RADIO „at least 7x faster than the teacher models” — [AM-RADIO, 2312.06709](https://arxiv.org/abs/2312.06709). README repozytorium [SNIPPET]: E-RADIO „6-10x faster than CLIP and DINOv2”; C-RADIOv3 w rozmiarach -B, -L, -H, -g — [NVlabs/RADIO](https://github.com/NVlabs/RADIO)
- **RADIOv2.5** (XII 2024) [ABS]: warianty -B, -L, -H, -g; rozwiązuje m.in. „resolution mode shifts” i nierównowagę nauczycieli — [2412.07679](https://arxiv.org/abs/2412.07679)
- **C-RADIOv4** (24 I 2026) [ABS]: tylko -SO400M (412M) i -H (631M); nauczyciele SigLIP2, DINOv3, SAM3; „brings back the ViTDet option for drastically enhanced efficiency at high-resolution”; liberalna licencja — [C-RADIOv4, 2601.17237](https://arxiv.org/abs/2601.17237)
- **SigLIP 2** (II 2025) [ABS]: rozmiary ViT-B (86M), L (303M), So400m (400M), g (1B); lepsza lokalizacja i cechy gęste niż SigLIP — [SigLIP 2, 2502.14786](https://arxiv.org/abs/2502.14786)
- **Theia** (VII 2024, starsze) [PEŁNY]: uczeń DeiT-Tiny/Small/Base destylowany z 5 nauczycieli (CLIP-L, DINOv2-L, ViT-H, SAM-H, Depth-Anything-L). Tab. 1 CortexBench (14 zadań, symulacja): Theia-B 79.79, MVP-L 77.42, R3M 76.51, E-RADIO 73.50, VIP 71.18, VC-1-L 69.56. Tab. 2 prawdziwy robot (WidowX 250s i Spot, 20–50 prób, polityka uczona z pokazów): Theia-B (86M) Door Opening 92% / 66% (otwarcie / pełne otwarcie), Pick-and-Place 85% / 75% (chwyt / odłożenie); E-RADIO (390M) 72% / 46%, 75% / 55%; DINOv2-L (303M) 46% / 12%, 10% / 0%; ViT-H (632M) 18% / 4%, 15% / 0% — [Theia, 2407.20179](https://arxiv.org/html/2407.20179)
- **X-Distill** (I 2026) [ABS]: DINOv2 (zamrożony nauczyciel) → ResNet-18 na ImageNet, potem dostrojenie z polityką dyfuzyjną; 34 zadania symulowane + 5 prawdziwych; lepszy niż ResNet od zera i niż dostrojony DINOv2 — [X-Distill, 2601.11269](https://arxiv.org/abs/2601.11269)
- **eVGGT** (IX 2025) [ABS]: destylacja geometrycznego modelu VGGT w mały koder; „nearly 5 times speedup and a 63% reduction in memory”, do +6.3% sukcesu wobec koderów 2D — [eVGGT, 2509.15880](https://arxiv.org/abs/2509.15880)
- **EfficientViT-SAM** (II 2024) [ABS]: „48.9x measured TensorRT speedup on A100 GPU over SAM-ViT-H without sacrificing performance” — [2402.05008](https://arxiv.org/abs/2402.05008)
- **DeFM** (I 2026) [ABS]: model bazowy uczony na 60 mln obrazów głębi, destylowany do małych modeli — przydatny dopiero z kamerą głębi — [DeFM, 2601.18923](https://arxiv.org/abs/2601.18923)

### Inferences
- [WNIOSEK] DINOv3 ViT-S ma tę samą wielkość co szkielet Depth Anything V2 Small, więc w CoreML na ANE powinien zmieścić się w ok. 25–35 ms (30–40 FPS) na M1–M3; przez PyTorch MPS raczej wolniej. Nie jest to pomiar DINOv3.
- [WNIOSEK] Szkielet sam nie mówi „gdzie jest obiekt”: daje cechy, na których trzeba coś postawić (dopasowanie do kliknięcia planisty, mała głowica, śledzenie). Dla SO-101 jego rola to „pamięć wyglądu celu” między kamerami i klatkami (tak jak DINOv2 w ReKep i DexGraspVLA, p. 5).
- [WNIOSEK] Łatki 16 px przy obrazie 512 px to ok. 32×32 pól; płaska płytka z kamery z góry może zajmować kilka łatek — precyzja miejsca wymaga masek (SAM-podobnych) albo dopasowania podpikselowego, nie samych cech łatek.

### Gaps
- Pomiarów czasu DINOv3 ViT-S/S+, ConvNeXt-T, Theia, E-RADIO ani SigLIP2-B na Macu (MPS/CoreML/ANE) NIE ZNALAZŁEM; jedyny twardy pomiar Mac to Depth Anything V2 Small (Apple).
- Wariantu SigLIP2 mniejszego niż B (86M) ani C-RADIOv4 mniejszego niż 412M NIE ZNALAZŁEM.
- Testu cech gęstych małych szkieletów na obrazach z tanich ramion (SO-100/101) NIE ZNALAZŁEM.

## 2. Szybka segmentacja i śledzenie bez uczenia na konkretnych obiektach (MobileSAM, EfficientSAM, EdgeSAM, EdgeTAM, SAM 2 tiny, SAM 3, FastSAM)

### Takeaway
Do śledzenia maski obiektu wskazanego punktem lub ramką przez planistę najlepiej udokumentowany jest EdgeTAM: 16 FPS na iPhonie 15 Pro Max (CoreML) przy jakości bliskiej SAM 2; do pojedynczych klatek EdgeSAM (>30 FPS na iPhonie 14). SAM 3 (850M) rozumie nazwy pojęć („żółta taśma”), ale to model na serwerowy GPU — 30 ms na H200 — więc na Macu nadaje się na wolnego nauczyciela/weryfikatora, nie do pętli 30 Hz.

### Cited Findings
- **EdgeTAM** (I 2025, CVPR 2025) [PEŁNY]: J&F 87.7 DAVIS 2017, 70.0 MOSE, 72.3 SA-V val, 71.7 SA-V test, „running at 16 FPS on iPhone 15 Pro Max” (CoreML przez coremltools, pomiar w Xcode, iOS 18.1); „runs 22× faster than SAM 2”. Najmniejszy SAM 2 „runs at only around 1 FPS on an iPhone 15 Pro Max”; sama zamiana kodera na RepViT-M1 + 2 bloki pamięci daje „merely 2.5 FPS” — wąskim gardłem jest uwaga krzyżowa do pamięci poprzednich klatek, nie koder obrazu. Na A100 EdgeTAM wykorzystuje <50% GPU (ograniczenie CPU/IO) — [EdgeTAM, 2501.07256](https://arxiv.org/html/2501.07256)
- **EfficientTAM** (XI 2024) [PEŁNY]: „261 ms per frame on iPhone 15 Pro Max” przy 1024×1024; SA-V test 74.5% vs SAM 2 74.7%; obniżenie rozdzielczości daje „12.5x speedup on iPhone 15”. Ten sam tekst: SAM 2 tiny nie jest szybszy od SAM 2 base+ na A100 (43.8 vs 47.2 FPS; kolejność liczb w artykule niespójna między akapitami) z powodu hierarchicznego kodera — [EfficientTAM, 2411.18933](https://arxiv.org/html/2411.18933)
- **EdgeSAM** (XII 2023, starsze) [ABS]: destylacja kodera SAM w czysty CNN z podpowiedziami (punkt/ramka) w pętli destylacji; „37-fold speed increase compared to the original SAM”, „over 7 times as fast” jak MobileSAM/EfficientSAM na urządzeniach brzegowych; mIoU +2.3/1.5 (COCO) i +3.1/1.6 (LVIS); „the first SAM variant that can run at over 30 FPS on an iPhone 14” — [EdgeSAM, 2312.06660](https://arxiv.org/abs/2312.06660). Wg tej pracy MobileSAM ok. 5 obrazów/s na iPhonie 14 [SNIPPET].
- **MobileSAM** (VI 2023, starsze) [ABS]: destylacja kodera ViT-H SAM w lekki koder; „With a single GPU, MobileSAM runs around 10ms per image: 8ms on the image encoder and 4ms on the mask decoder”; „around 5 times faster than the concurrent FastSAM” — [MobileSAM, 2306.14289](https://arxiv.org/abs/2306.14289)
- **EfficientSAM** (XII 2023, starsze) [ABS]: wstępny trening SAMI (odtwarzanie cech kodera SAM), „~4 AP” lepiej niż inne szybkie SAM na COCO/LVIS — [EfficientSAM, 2312.00863](https://arxiv.org/abs/2312.00863)
- **FastSAM** (VI 2023, starsze) [ABS]: zwykły detektor CNN z gałęzią masek, trenowany na 1/50 SA-1B, „50 times higher run-time speed” niż SAM — [FastSAM, 2306.12156](https://arxiv.org/abs/2306.12156)
- **SAM 3** (XI 2025) [PEŁNY]: podpowiedź pojęciem (krótka fraza rzeczownikowa albo przykład obrazkowy) → maski i tożsamości wszystkich pasujących obiektów w obrazie i wideo; „SAM 3 has 850M parameters” (450M koder obrazu, 300M koder tekstu, 100M detektor+tracker); „On an H200 GPU, SAM 3 runs in 30 ms for a single image with 100+ detected objects”; koszt wideo rośnie liniowo z liczbą obiektów — 30 FPS dla „up to 10 objects on 2 H200s”; zapowiedź SAM 3.1 / „SAM 3 Multiplex” (wsadowe śledzenie, ok. 7% narzutu przy 1 obiekcie, Fig. 31, H100) — [SAM 3, 2511.16719](https://arxiv.org/html/2511.16719)
- **EfficientSAM3** (XI 2025) [ABS]: destylacja SAM3 w 3 etapach (koder na SA-1B, pamięć Perceiver na SA-V, dostrojenie na danych SAM3) do 9 uczniów RepViT/TinyViT/EfficientViT; wersja v1 bez liczb („results will be reported in a future revision”) — [EfficientSAM3, 2511.15833](https://arxiv.org/abs/2511.15833). Strona projektu [SNIPPET]: modele etapu 3 wydane, „90% smaller than ImageSAM3”, eksport ONNX/CoreML — [strona projektu](https://simonzeng7108.github.io/efficientsam3/)
- **SAM3-LiteText** (II 2026) [ABS]: koder tekstu SAM3 → uczeń MobileCLIP; „reduces text encoder parameters by up to 88%” przy porównywalnej segmentacji; analiza 404 796 prawdziwych podpowiedzi — [2602.12173](https://arxiv.org/abs/2602.12173)

### Inferences
- [WNIOSEK] Wzór dla SO-101: planista (co 4–8 s) daje punkt albo ramkę → EdgeTAM/EfficientTAM śledzi maskę w każdej klatce → środek i kontur maski idą do kalibracji (homografia stołu) → milimetry. To przenosi „gdzie dokładnie” z LLM na szybki model geometryczny.
- [WNIOSEK] iPhone 15 Pro Max i MacBook M1 Max mają podobną szybkość ANE (33.9 vs 32.8 ms w pomiarze Apple, p. 1), więc 16 FPS EdgeTAM na iPhonie sugeruje rząd 15–25 FPS na Macu w CoreML — nie zmierzone.
- [WNIOSEK] Dla płaskich płytek (cienkie, jednolite) ryzykiem jest „przeciekanie” maski na matę; trzeba to sprawdzić na własnych klatkach.

### Gaps
- Pomiarów EdgeTAM, EdgeSAM, MobileSAM, EfficientTAM na Macu (MPS/CoreML) NIE ZNALAZŁEM (tylko iPhone i A100).
- Liczb jakości/szybkości uczniów EfficientSAM3 NIE ZNALAZŁEM (v1 arXiv bez wyników).
- Czasu SAM 3 na Macu albo na karcie konsumenckiej NIE ZNALAZŁEM.

## 3. Szybka detekcja otwartego słownika i wskazywanie (YOLO-World, YOLOE, OWLv2, Grounding DINO, Moondream, Florence-2, Molmo, Mirage)

### Takeaway
Dla „znajdź na obrazie rzecz nazwaną słowem” w pętli 10–30 Hz najmocniejszy znaleziony kandydat to YOLOE (III 2025): YOLOE-11-S/v8-S 64–73 FPS na iPhonie 12 w CoreML przy AP 27.5–27.9 zero-shot na LVIS; obsługuje też podpowiedź obrazkową (ramka z jednej klatki) i tryb bez podpowiedzi. OWLv2, Grounding DINO, Florence-2, Molmo i Moondream są dokładniejsze lub bardziej „rozmowne”, ale wolne (Moondream 2 na Macu ok. 2 s na wskazanie) — to warstwa wolna, nie szybka.

### Cited Findings
- **YOLOE** (III 2025) [PEŁNY], Tab. 1 (LVIS minival, zero-shot, FPS: T4 TensorRT / iPhone 12 CoreML): YOLOE-v8-S 12M: 305.8 / 64.3 FPS, AP 27.9, APr 22.3; v8-M 27M: 156.7 / 41.7, AP 32.6, APr 26.9; v8-L 45M: 102.5 / 27.2, AP 35.9, APr 33.2; YOLOE-11-S 10M: 301.2 / 73.3, AP 27.5, APr 21.4; 11-M 21M: 168.3 / 39.2, AP 33.0; 11-L 26M: 130.5 / 35.1, AP 35.2. Dla porównania YOLO-Worldv2-S 13M: 216.4 / 48.9, AP 24.4; -L 48M: 80.0 / 22.1, AP 35.5; Grounding DINO-T 172M: AP 27.4, APr 18.1; GLIP-T 232M: AP 26.0. Podpowiedź obrazkowa (V) daje APr porównywalne z tekstową; segmentacja zero-shot v8-M/L 20.8 / 23.5 APm; tryb bez podpowiedzi v8-L 27.2 AP — [YOLOE, 2503.07465](https://arxiv.org/html/2503.07465)
- **YOLO-World** (I 2024, starsze) [ABS]: „35.4 AP with 52.0 FPS on V100” na LVIS — [YOLO-World, 2401.17270](https://arxiv.org/abs/2401.17270)
- **Grounding DINO 1.5** (V 2024, starsze) [ABS]: wersja Edge „optimized with TensorRT, achieves a speed of 75.2 FPS” przy 36.2 AP zero-shot na LVIS-minival (sprzęt w obciętym streszczeniu niewidoczny); Pro: 55.7 AP LVIS-minival zero-shot — [Grounding DINO 1.5, 2405.10300](https://arxiv.org/abs/2405.10300)
- **OWLv2** (VI 2023, starsze) [ABS]: samouczenie na pseudo-etykietach (OWL-ST) podnosi AP na rzadkich klasach LVIS „from 31.2% to 44.6%” (L/14) — [OWLv2, 2306.09683](https://arxiv.org/abs/2306.09683). Czasu OWLv2 na klatkę NIE ZNALAZŁEM.
- **Florence-2** (XI 2023, starsze) [ABS]: jeden model sekwencja-do-sekwencji do opisu, detekcji, ugruntowania i segmentacji; zbiór FLD-5B (5.4 mld adnotacji, 126 mln obrazów) — [Florence-2, 2311.06242](https://arxiv.org/abs/2311.06242). Czasu na Macu NIE ZNALAZŁEM; rozmiarów modelu w tej sesji nie sprawdzałem.
- **Molmo / PixMo** (IX 2024, starsze) [ABS]: zbiór PixMo do wskazywania punktów 2D, zebrany bez użycia cudzych VLM — [Molmo, 2409.17146](https://arxiv.org/abs/2409.17146). **MolmoAct-7B** (VIII 2025) [ABS]: ślady trajektorii 2D jako plan pośredni; 70.5% SimplerEnv zero-shot, 86.6% LIBERO — [MolmoAct, 2508.07917](https://arxiv.org/abs/2508.07917)
- **RoboPoint** (VI 2024, starsze) [ABS]: VLM wskazujący punkty-afordancje (miejsca do działania), trenowany na danych syntetycznych; +21.8% trafności wskazań vs GPT-4o i +30.5% sukcesu zadań — [RoboPoint, 2406.10721](https://arxiv.org/abs/2406.10721)
- Wskazywanie u dużych modeli (za raportem użytkownika): Point-Bench GPT-5 43.6 pkt, Gemini Robotics-ER 1.5 71.6 pkt; liczb dla Claude 4.x/5.x NIE ZNALAZŁEM — [Gemini Robotics 1.5, 2510.03342](https://arxiv.org/abs/2510.03342) (cytowane w [raporcie](../../reports/Modele%20językowe%20na%20SO101%20po%20teście.md))
- **Moondream** [SNIPPET]: producent pisze, że punkt/ramka idą osobnymi tokenami („point and detect feel near-instant”), bez liczb ms — [Moondream Station M3 preview](https://moondream.ai/blog/moondream-station-m3-preview); niezależny blog: starszy Moondream 2 przez transformers na MPS (Mac Studio) — detekcja ok. 2.0–2.4 s, wskazanie ok. 1.8–2.1 s na wywołanie — [N. Batra, 2026-05-02](https://nipunbatra.github.io/blog/posts/2026-05-02-moondream-photon/moondream.html); Moondream 3 w MLX 4-bit: ok. 5 GB na dysku, ok. 6.5 GB pamięci szczytowej — [karta HF](https://huggingface.co/beshkenadze/moondream3-preview-mlx-4bit); Photon: Mac mini M4 0.84 zapytań/s (model nieopisany) — [Photon 1.2.0](https://moondream.ai/blog/photon-1-2-0-update)
- **Mirage** (Cactus Compute, XI 2026): 51.3–54.1 mln parametrów, wagi 2-bitowe, ok. 22 MB; głowica gęsta co 8 px (64 wykrycia, 32 maski-prototypy); 74 ms na NPU Galaxy S26, 107 ms CPU (liczby firmy [SNIPPET]); dokładności położeń NIE ZNALAZŁEM — [notatka projektu](../Pytania%20integracja%20i%20myślenie/mirage_maly_model_wzrokowy.md), [karta HF](https://huggingface.co/Cactus-Compute/mirage)

### Inferences
- [WNIOSEK] LVIS APr ok. 21–33 dla małych detektorów oznacza, że na rzadkich/dziwnych nazwach („bokserki”, „płytka z literą”) będą częste pominięcia; dlatego w pętli lepiej użyć podpowiedzi obrazkowej (YOLOE-V: planista zaznacza obiekt raz, detektor szuka „tego samego”) albo śledzenia maski (p. 2) niż samej nazwy.
- [WNIOSEK] FPS z iPhone 12 (A14) są dolną granicą dla Maca z M1+ w CoreML; YOLOE-S przez CoreML powinien przekroczyć 30 FPS na Macu, przez PyTorch MPS — nie wiadomo.
- [WNIOSEK] Modele „gadające” (Moondream, Florence-2, Molmo, Mirage z dekoderem tekstu) pasują do roli „szybszego planisty” (1–10 Hz), nie do korekty chwytu przy 30 Hz.

### Gaps
- Pomiarów YOLOE/YOLO-World/Grounding DINO/Florence-2/OWLv2 na Macu (MPS lub CoreML) NIE ZNALAZŁEM.
- Jakości wskazywania (Point-Bench, RoboRefIt) dla Moondream 3, Florence-2 i Mirage w źródłach pierwotnych NIE ZNALAZŁEM.
- Testu tych detektorów na scenach z SO-100/SO-101 NIE ZNALAZŁEM (wyszukiwanie dało tylko ogólne łańcuchy Grounding DINO → SAM → chwyt).

## 4. Destylacja wolnego dużego modelu (VLM/LLM, SAM 3, modele bazowe) w szybkiego ucznia dla robota; ryzyka

### Takeaway
Destylacja działa w trzech znanych odmianach: (a) szkielet z wielu nauczycieli (Theia, RADIO, X-Distill, eVGGT, małe DINOv3), (b) duży model jako etykieciarz danych dla małego detektora/polityki (OWL-ST, VLM→YOLO, Manipulate-Anything, MOKA, VLA-AD), (c) cechy 2D „wtopione” w scenę 3D (Distilled Feature Fields). Główne ryzyko: uczeń kopiuje błędy i uprzedzenia nauczyciela; filtr pewności i trening odporny na szum (co-teaching) mierzalnie pomagają, ale przy etykietach zrobionych raz uczeń zwykle nie przeskoczy nauczyciela.

### Cited Findings
- **VLA-AD** (V 2026) [ABS, symulacja LIBERO]: OpenVLA-7B → uczeń 158M (44× mniej), średnia luka 0.27% do nauczyciela, „runs at 12.5 Hz on an RTX 4090”, 3.28× szybciej; VLM daje w treningu fazy zadania i opisy kierunku ruchu, w działaniu ani nauczyciel, ani VLM nie są potrzebne; z nauczycielem π0.5-4B uczeń przewyższył nauczyciela — [VLA-AD, 2605.16241](https://arxiv.org/abs/2605.16241)
- **Theia** (VII 2024) — liczby w p. 1; destylacja 5 modeli w 86M dała lepszego ucznia niż każdy nauczyciel osobno na robocie (Tab. 2), a proste sklejenie cech CLIP+DINOv2+ViT „performed much worse” [PEŁNY] — [Theia](https://arxiv.org/html/2407.20179)
- **Distilled Feature Fields / F3RM** (VII 2023, starsze) [PEŁNY]: robot robi serię zdjęć sceny (kamera na „kiju do selfie”), z nich NeRF (model 3D sceny) uczony też odtwarzać cechy CLIP/DINO; chwyt i odłożenie z 2 pokazów; manipulacja na polecenie słowne (Tab. 2): kolor 7/10, materiał 7/10, relacje 4/10, ogólne 4/10, nowe kategorie (OOD) 9/10, razem 31/50; autorzy: „far from practical for industrial use”; skanowanie i trening pola zajmują czas (dokładne liczby są w formułach, nieodczytane), więc to nie jest pętla zamknięta — [F3RM, 2308.07931](https://arxiv.org/html/2308.07931)
- **OWLv2 / OWL-ST** [PEŁNY, rozdz. 4.4]: filtrowanie pseudo-etykiet po pewności to „bias-variance trade-off … between including only high-confidence pseudo-annotations but inheriting the annotator's biases, or … increasing the noise”; próg 0.3 „works well, while strict thresholds lead to poor results”; w głównych wynikach wszystkie adnotacje >0.1, ale tylko obrazy z co najmniej jedną >0.3 — [OWLv2](https://arxiv.org/html/2306.09683)
- **VLM → YOLO z co-teachingiem** (XI 2025) [ABS]: VLM-y mają „tendency to hallucinate predictions”; dwa modele YOLO odrzucają nawzajem ramki o dużej stracie; KITTI mAP@0.5 z 31.12% do 46.61% względem YOLOv5m na samych pseudo-etykietach — [2511.09955](https://arxiv.org/abs/2511.09955); wg fragmentu: zwykła destylacja „negatively influenced by noisy teacher labels”, najlepiej 77.80% mAP@0.5 przy 25% prawdziwych etykiet [SNIPPET]
- CrossRectify [SNIPPET]: przy pseudo-etykietach generowanych raz „student performance is upper-bounded by that of teacher” — [2201.10734](https://arxiv.org/pdf/2201.10734)
- **Manipulate-Anything** (VI 2024, starsze) [ABS]: VLM generuje pokazy na prawdziwym robocie; polityki uczone z nich bardziej odporne niż z pokazów ludzkich — [2406.18915](https://arxiv.org/abs/2406.18915). **MOKA** (III 2024, starsze) [ABS]: VLM wskazuje punkty na obrazie z naniesionymi znacznikami; doświadczenia zebrane przez MOKA używane do „policy distillation” — [MOKA, 2403.03174](https://arxiv.org/abs/2403.03174)
- **GenSAM** (XII 2023, starsze) [ABS]: jedna ogólna podpowiedź tekstowa → VLM daje mapy cieplne → punkty-podpowiedzi dla SAM, adaptacja w czasie testu per obraz; dotyczy obiektów zakamuflowanych, nie robotów i nie szybkości — [GenSAM, 2312.07374](https://arxiv.org/abs/2312.07374)
- **SAM 3 jako nauczyciel**: EfficientSAM3 i SAM3-LiteText (p. 2) już destylują SAM3 w małe modele; C-RADIOv4 ma SAM3 wśród nauczycieli [ABS] — [C-RADIOv4](https://arxiv.org/abs/2601.17237)
- Poradnik (nie badanie) [SNIPPET]: Gemini jako etykieciarz → uczeń RF-DETR na urządzenie brzegowe — [Roboflow](https://roboflow.com/blog/distill-a-vlm-into-object-detection-model); ten sam dostawca ostrzega, że złe klasy i źle położone ramki stają się powtarzanymi błędami w zbiorze treningowym — [Roboflow, teacher-student](https://roboflow.com/blog/teacher-student-training-for-object-detection)
- Destylacja „heurystyki czytania” zamiast wag (VI 2026) [ABS]: agent kodujący pisze jednozdaniową wskazówkę dla zamrożonego VLM; bez douczania wag — [2606.08542](https://arxiv.org/abs/2606.08542)

### Inferences
- [WNIOSEK] Dla użytkownika najtańsza i najbezpieczniejsza „destylacja” to NIE nowy model, tylko użycie gotowych uczniów (DINOv3-S, EdgeTAM, YOLOE), a duży model (Opus/Fable, SAM 3) jako sprawdzian ich wyjść na nagranych klatkach. Gdyby jednak douczać (np. YOLOE na ogólnych klasach „płytka”, „taśma”, „tkanina” w ujęciu z góry), to jest to dostosowanie do kamery i stołu, nie do konkretnego egzemplarza.
- [WNIOSEK] Opus/Fable nie mylą obiektów (0 pomyłek w 260 odpowiedziach), ale mylą się o centymetry — więc jako nauczyciel nadają się do etykiet „co to jest / który”, a nie do etykiet położenia. Etykiety położenia (maski, ramki) lepiej brać z SAM 3 lub z kliknięć człowieka.

### Gaps
- Pracy, która destyluje etykiety z LLM/VLM w mały detektor lub sieć afordancji dla taniego ramienia i mierzy sukces chwytu na nowych obiektach, NIE ZNALAZŁEM (najbliżej: VLA-AD — polityka, symulacja; Manipulate-Anything — pokazy).
- Liczb, ile błędu nauczyciela przechodzi na ucznia w robotyce, NIE ZNALAZŁEM (są tylko z detekcji samochodowej i z mowy).
- „VLM-to-small-model distillation for robots” jako nazwanej metody NIE ZNALAZŁEM; to zbiorcze określenie dla prac wyżej.

## 5. Co faktycznie działało w pętli sterowania robota (częstotliwość i sukces)

### Takeaway
Wzór „wolny VLM wskazuje cel raz → szybki segmentator/tracker + zamrożony DINOv2 w każdej klatce” ma najlepsze liczby na prawdziwym sprzęcie: DexGraspVLA 20 Hz i 90.8% chwytów w 1 287 niewidzianych układach; ReKep śledzi punkty 20 Hz, optymalizuje ruch ok. 10 Hz. Systemy bez szybkiego śledzenia (OK-Robot, F3RM) mają 58.5% i 31/50.

### Cited Findings
- **DexGraspVLA** (II 2025) [PEŁNY]: Qwen-VL jako wolny planista daje ramkę → SAM daje maskę → Cutie (szybki tracker masek wideo) śledzi maskę „at each timestep” → zamrożony DINOv2 + DiT (polityka dyfuzyjna); „the control frequency is 20 Hz”; kamery: RealSense D405C na nadgarstku + D435 na głowie; „90.8% success rate for grasping in cluttered scenes spanning 1,287 unseen object, lighting, and background combinations” (360 nowych obiektów, 6 teł, 3 oświetlenia); wariant z douczanym DINOv2 („DINOv2-train”) był ablacją — [DexGraspVLA, 2502.20900](https://arxiv.org/html/2502.20900)
- **ReKep** (IX 2024, starsze) [PEŁNY]: DINOv2 proponuje punkty kluczowe, SAM daje maski, GPT-4o pisze ograniczenia jako funkcje Pythona; „Actual keypoint positions are tracked using visual input at 20 Hz”; pierwsze rozwiązanie ok. 1 s, potem „approximately 10 Hz”; ograniczenie: „relies on accurate point tracking … challenging … due to heavy intermittent occlusions” — [ReKep, 2409.01652](https://arxiv.org/html/2409.01652)
- **OK-Robot** (I 2024, starsze) [ABS]: gotowe modele otwartej wiedzy (VLM do detekcji + prymitywy chwytu i nawigacji), bez treningu; 58.5% podnieś-i-odłóż w 10 domach, 82% w czystszych; główny wniosek: „critical role of nuanced details when combining Open Knowledge systems” — [OK-Robot, 2401.12202](https://arxiv.org/abs/2401.12202)
- **VoxPoser** (VII 2023, starsze) [ABS]: LLM pisze kod łączący VLM w mapy 3D; trajektorie w pętli zamkniętej odporne na zakłócenia — [VoxPoser, 2307.05973](https://arxiv.org/abs/2307.05973). Częstotliwości i nazw modeli percepcji w streszczeniu nie ma.
- **HAMSTER** (II 2025) [ABS]: VLM rysuje zgrubną ścieżkę 2D chwytaka, niski poziom „3D-aware” wykonuje precyzyjnie — [HAMSTER, 2502.05485](https://arxiv.org/abs/2502.05485)
- **Theia** — prawdziwy robot, ale polityka z pokazów (p. 1); **F3RM** 31/50 (p. 4); **VLA-AD** 12.5 Hz na RTX 4090, tylko symulacja (p. 4).

### Inferences
- [WNIOSEK] DexGraspVLA to najbliższy wzór dla SO-101: wolny model mówi „który” (to umie Opus/Fable), szybka część trzyma „gdzie” w każdej klatce. Różnica: DexGraspVLA uczył politykę z pokazów; u użytkownika na początek wystarczy maska + kalibracja + prymityw chwytu w kodzie.
- [WNIOSEK] 20 Hz w obu pracach osiągnięto na GPU; na Macu realny cel to 10–20 Hz z modelami CoreML na ANE.

### Gaps
- Użycia EdgeTAM, YOLOE, DINOv3-S albo Mirage w pętli sterowania ramienia z podaną częstotliwością NIE ZNALAZŁEM.
- Pętli percepcji na Macu (Apple Silicon) w pracy o manipulacji NIE ZNALAZŁEM.

## 6. Krótka lista dla szybkiej pętli SO-101 i jak to sprawdzić bez ruszania ramienia

### Takeaway
Proponowany zestaw [WNIOSEK, oparty na liczbach wyżej]: planista LLM wskazuje obiekt (nazwa + punkt/ramka) raz na 4–8 s; YOLOE-S znajduje kandydatów, EdgeTAM trzyma maskę w każdej klatce, DINOv3-S przenosi „ten sam obiekt” między kamerami, Depth Anything V2 Small daje względną wysokość; milimetry zawsze z kalibracji stołu (homografia), nie z modelu.

### Cited Findings (podstawa wyboru; liczby z punktów 1–5)
- YOLOE-11-S / v8-S: 73.3 / 64.3 FPS iPhone 12 CoreML, AP 27.5 / 27.9 zero-shot LVIS — [YOLOE](https://arxiv.org/html/2503.07465)
- EdgeTAM: 16 FPS iPhone 15 Pro Max, J&F 72.3 SA-V val — [EdgeTAM](https://arxiv.org/html/2501.07256); EdgeSAM >30 FPS iPhone 14 (pojedyncze klatki) — [EdgeSAM](https://arxiv.org/abs/2312.06660)
- DINOv3 ViT-S/S+: 21M/29M, ADE20k 47.0/48.8, NYU 0.403/0.399 — [DINOv3](https://arxiv.org/html/2508.10104)
- Depth Anything V2 Small CoreML: 32.80 ms M1 Max, 24.58 ms M3 Max — [Apple](https://huggingface.co/apple/coreml-depth-anything-v2-small)
- SAM 3: 850M, 30 ms na H200 — [SAM 3](https://arxiv.org/html/2511.16719)

### Inferences — lista (3–5 wyborów)
1. **YOLOE-11-S (albo v8-S) z podpowiedzią tekstową i obrazkową** — wyjście: ramki + maski obiektów nazwanych słowem lub „podobnych do zaznaczonego”. Oczekiwane FPS na Macu: ≥30 w CoreML [WNIOSEK z 64–73 FPS na iPhonie 12]. Sprawdzenie: na nagranych klatkach z testu (JPEG z 3 kamer) podać nazwy z epizodów („roll of tape”, „flat tile”, „boxer shorts”), ręcznie policzyć trafienia/pominięcia na ok. 50 klatkach na kamerę; potem to samo z podpowiedzią obrazkową (jedna ramka narysowana ręcznie). Zmierzyć ms/klatkę po rozgrzaniu (100 klatek).
2. **EdgeTAM (zapas: EfficientTAM-S lub SAM 2.1 tiny)** — wyjście: maska jednego obiektu śledzona klatka po klatce od jednego punktu/ramki. Oczekiwane: 15–25 FPS na Macu w CoreML [WNIOSEK z 16 FPS iPhone 15 Pro Max], w PyTorch MPS mniej. Sprawdzenie: 30-sekundowe nagranie z kamery na nadgarstku i z przodu, przesuwać obiekt ręką i zasłaniać dłonią; kliknąć punkt w 1. klatce; co 30 klatek porównać z ręcznie narysowaną maską (IoU) i policzyć utraty śledzenia.
3. **DINOv3 ViT-S/16 (albo S+), zamrożony** — wyjście: wektory cech co 16 px; użycie: dopasowanie „ten sam obiekt” między kamerą z góry a nadgarstkiem i punkty kluczowe jak w ReKep. Oczekiwane: ok. 25–35 ms na ANE [WNIOSEK przez analogię z Depth Anything V2 Small]. Sprawdzenie: kliknąć obiekt na obrazie z góry, policzyć podobieństwo cosinusowe łatek na obrazie z nadgarstka (zrobionym w tej samej chwili) i zobaczyć, czy maksimum wypada na obiekcie; liczba trafień na 30 parach.
4. **Depth Anything V2 Small (CoreML Apple)** — wyjście: mapa głębi względnej (bez skali). 24.6–32.8 ms na M1 Max–M3 Max (pomiar Apple). Rola: wysokość obiektów i chwytaka względem maty po przeskalowaniu do 2–3 punktów znanej wysokości; nie zastępuje homografii. Sprawdzenie: ustawić klocki o znanej wysokości (np. 10, 20, 40 mm) na macie, porównać różnice głębi z linijką; w raporcie modele oceniały wysokość maty na 11–18 mm zamiast 0 — to dokładnie ten pomiar.
5. **SAM 3 (lub Mirage) jako wolny sprawdzian, nie pętla** — SAM 3 (850M) offline na nagraniach daje maski „prawdy przybliżonej” dla punktów 1–2; Mirage (22 MB) warto porównać z YOLOE na tych samych klatkach (ramki, czas). Sprawdzenie: ten sam zestaw klatek, ta sama metryka (pominięcia, IoU, ms).
- Wspólna metryka dla wszystkich [WNIOSEK]: (a) ms/klatkę na Macu po rozgrzaniu; (b) drganie środka maski na nieruchomej scenie (odchylenie standardowe w px przez 100 klatek) przeliczone przez homografię na mm; (c) błąd środka maski względem środka zmierzonego ręcznie (mm). Próg użyteczności dla chwytu płytki: błąd i drganie wyraźnie poniżej szerokości szczęki chwytaka.

### Gaps
- Żaden z wyborów nie ma opublikowanego pomiaru na Macu poza Depth Anything V2 Small; czasy 1–3 są szacunkami przez analogię z iPhone/ANE i trzeba je zmierzyć.
- Nie znalazłem źródła, które mierzy dokładność milimetrową tych modeli w ujęciu z góry na płaskim stole (to musi pokazać test użytkownika na własnych klatkach).
