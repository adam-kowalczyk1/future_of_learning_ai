# Reprezentacje pośrednie niezależne od obiektów dla szybkiej pętli SO-101 (stan na 2026-12-09)

Status: W TOKU (zapis przyrostowy). Tylko literatura; nic nie uruchamiano.

Kontekst: rozszerza `research_notes/Pytania integracja i myślenie/wizja_bez_tokenow.md` (tam: tokeny vs keypointy/chmury/serwo, ATM, DP3, Burns, Hansen, DexGraspVLA, sloty). Tu NIE powtarzam tamtych liczb, tylko dopisuję: (1) badania porównujące reprezentacje pośrednie (Sax, Chen, Zhou), (2) polityki na śladach/przepływie/keypointach/afordancjach z liczbami, (3) chwyt bez kamery głębi, (4) opóźnienia modeli percepcji na laptopie/Macu/GPU, (5) odporność na ruch kamery i światło.

## Zebrane abstrakty (partia 1, [ABS], export.arxiv.org)
- Sax i in. 2018, arXiv 1812.11971 — mid-level perception (odległość, krawędzie itd.) vs od zera w RL nawigacji: lepsze uogólnienie i próbkowanie, ALE „requires careful selection"; zestaw „max-coverage".
- Chen, Sax i in. 2020, arXiv 2011.06698 — manipulacja + nawigacja; mid-level > domain randomization przy większych przesunięciach domeny.
- Zhou, Krähenbühl, Koltun 2019, arXiv 1905.12887 — „computer vision does matter": reprezentacje pośrednie → szybszy trening, wyższy wynik, lepsze uogólnienie (jazda, symulacja).
- General Flow 2401.11439 — 81% zero-shot, 18 zadań, 6 scen (3D flow z RGBD wideo ludzi).
- MT-π 2501.06994 — 86,5% na 4 zadaniach real, +40% nad IL bez danych ludzi.
- Point Policy 2502.20391 — tylko wideo ludzi; +75% abs.; +74% dla nowych egzemplarzy.
- P3-PO 2412.06784 — punkty wskazane raz przez człowieka; +43% abs., +58% nowe egzemplarze, +80% bałagan.
- Robo-ABC 2401.07487 — 85,7% chwytów międzykategoriowych; +31,6% trafności afordancji.
- HRP 2407.18911 — afordancje z wideo ludzi jako pretrening: ≥15% na 5 zadaniach, 3000+ prób, 3 widoki kamery.
- FabricFlowNet 2111.05623 — przepływ optyczny jako wejście i akcja dla tkaniny; uogólnia z kwadratu na T-shirt.

## Zebrane (partia 2) — szybkość i porównania [PEŁNY tam gdzie zaznaczone]
- TAPNext 2504.05579 [PEŁNY, tab. 2]: TAPNext-B 256 pkt: 197 FPS H100 / 70 FPS V100, opóźnienie 5,05 / 14,2 ms; 1024 pkt 187/42 FPS, 5,33/23 ms. CoTracker3 online 256 pkt: 102/33 FPS, opóźnienie 80/240 ms (potrzebuje ≥8 klatek); 1024 pkt 45/14 FPS, 177/576 ms. TAPNext-S 56M, -B 194M; 256×256. AJ DAVIS-first: TAPNext-B 62,4; BootsTAPNext-B 65,2; Track-On 65,0; CoTracker3 64,4; TAPIR 58,5; online BootsTAP 59,7.
- CoTracker3 2410.11831 [PEŁNY, tab. 2]: µs/klatkę/punkt: TAPIR 293 (31M), CoTracker 472 (45M), LocoTrack 290 (12M), BootsTAPIR 303 (78M), CoTracker3 online 405 (25M), offline 209 (25M); sprzęt nie podany.
- Depth Anything V2 Small Core ML (Apple, HF) [PEŁNY karta]: Neural Engine FP16, 49,8 MB: M3 Max 24,58 ms, M1 Max 32,8 ms, iPhone 15 Pro Max 33,9 ms, iPhone 12 Pro Max 31,1 ms; rozdzielczość dla czasów nie podana (ocena 518×396).
- GG-CNN 1804.05172 [ABS]: pętla zamknięta do 50 Hz; 83% nowe obiekty o trudnej geometrii, 88% obiekty przesuwane w trakcie, 81% dynamiczny bałagan (z obrazu GŁĘBI).
- GR-ConvNet 1909.04810 [ABS]: ~20 ms; Cornell 97,7%, Jacquard 94,6%; real 95,4% / 93% (n-kanałowe wejście, RGB-D).
- NeuFlow v2 2408.10161 [ABS]: >20 FPS przy 512×384 na Jetson Orin Nano; 10–70× szybszy przy podobnej dokładności. NeuFlow v1: ~30 FPS na brzegowych.
- EdgeTAM 2501.07256 [ABS]: 16 FPS na iPhone 15 Pro Max. EfficientTAM 2411.18933 [ABS]: ~10 FPS iPhone 15 Pro Max; ~2× szybszy niż SAM 2 na A100.
- Video Depth Anything 2501.12375 [ABS]: najmniejszy model 30 FPS (sprzęt w abstrakcie nie podany).
- Dong i in. 2026, 2602.04880 [PEŁNY-fragm.]: 9 enkoderów (ResNet-IN, ViT-IN, CLIP, MoCo-v3, MAE, DINOv1/v2, R3M, SD); proxy „czy z cech da się odczytać stan środowiska" koreluje z sukcesem polityki (Pearson r 0,753, MMRV 0,035); brak zwycięzcy na wszystkich środowiskach.
- Mid-Level MoE (Yang i in. 2025, 2506.06196) [PEŁNY-fragm.]: sim: 69,6% vs 45,1% bez reprezentacji, 51,5% język, 58% keypointy; GT-reprezentacje Single Insertion: bbox 0,85, grasp plans 0,87, trace 2D 0,92, trace z głębią 0,97; nowe kubki 85%, nowy marker 90% (20 prób). ~1000 traj./zadanie sim, ~500 real. Hz nie podane; autorzy: częstotliwość wymusiła destylację.
- VRB 2304.08488 [PEŁNY]: imitacja 8 zadań: VRB 57% vs Hotspots 25% (kNN 0,64, BC 0,51); rzadkie obiekty 0,27 vs 0,13; 30–150 epizodów/zadanie; 54K krotek z EPIC-Kitchens; podnoszenie do 3D przez skalibrowaną RealSense D415i.

## Zebrane (partia 3)
- RoboTAP 2308.15975 [PEŁNY]: 10 Hz, kamera na nadgarstku 640×480 bez kalibracji i bez głębi; serwo w obrazie (Jakobian przy założeniu FOV 90°, głębia jednostkowa); 3–6 pokazów/zadanie; precyzja: <~4 mm blisko, <~1 cm daleko; nie nadaje się do <5 mm (shape-matching, Lego); porażki: zasłanianie chwytakiem, utrata cech przy zmianie skali, podobne rozpraszacze; światło nie badane; brak liczb sukcesu real (sim 83,8 ± 1,7).
- MOMA 2506.17110 [PEŁNY]: mono głębia (Depth Anything ViT-L dostrojony) + jednorazowe wyrównanie skali/przesunięcia/obrotu z 1 obrazu RGB-D (dziesiątki–setki punktów): MAE 13,4 mm (surowe DAM 120,9 mm); chwyt dwupalczasty 82% nieprzezroczyste / 70% przezroczyste, ssawka 86%/78% (50 prób); DAM 0,6 s/obraz na RTX 3090, wyrównanie <10 ms.
- Prompt Depth Anything 2412.14015 [PEŁNY-fragm.]: ACT trenowany na obiektach matowych, test na wszystkich; RGB: far 0,0 w kilku kolumnach, głębia z PromptDA 1,0/1,0/1,0; ViT-S 80 FPS przy 768×1024 (GPU nie podane wprost; ViT-L 20,4 FPS na A100).
- Video Depth Anything 2501.12375 [PEŁNY, tab. 3]: A100, 518×518: VDA-S 9,1 ms FP32; VDA-L 67 ms; DAv2-L 60 ms; DepthCrafter 910 ms.
- NeuFlow v2 2408.10161 [PEŁNY, tab. I]: RTX 2080 Sintel 1024×436: NeuFlow-V2 0,015 s, RAFT(32 it.) 0,125 s, SEA-RAFT(M) 0,061 s; Jetson Orin Nano: 0,106 s vs RAFT 1,060 s; EPE Sintel clean/final 1,24/2,67 vs RAFT 1,43/2,71. RAFT-small nie ma w tabeli.
- SKIL 2501.14400 [ABS]: semantyczne keypointy z modeli bazowych; 2× bazy (kubek, mysz); ręcznik na wieszak 70% z 30 pokazami.
- AMPLIFY 2506.14198 [ABS]: tokeny ruchu z trajektorii keypointów; 1,2–2,2× w reżimie małych danych.
- OptiGrasp 2409.19494 [ABS]: ssawka z samego RGB (Depth Anything jako szkielet), trening tylko syntetyczny, 82,3% real.
