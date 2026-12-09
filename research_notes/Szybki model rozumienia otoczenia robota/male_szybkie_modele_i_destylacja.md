# Małe, szybkie modele widzenia dla robota i destylacja dużych modeli (stan na XII 2026)

> Notatki robocze (zapisywane przyrostowo, 2026-12-09). Etykiety: [PEŁNY] = przeczytany pełny tekst/tabela, [ABS] = tylko streszczenie arXiv, [SNIPPET] = fragment z wyszukiwarki, NIE ZNALAZŁEM = szukano, brak. [WNIOSEK] = moje rozumowanie.
> Kontekst: SO-101, kamery: telefon z góry, USB na nadgarstku, kamera z przodu; Mac (Apple Silicon) albo jedna karta GPU. Wolny planista LLM (4–8 s na wywołanie) + szybka pętla ≥10–30 Hz. Test użytkownika: Opus 5.5 / Fable 5.2 rozumieją scenę, ale mylą się o centymetry i nie chwytają (reports/Modele językowe na SO101 po teście.md). Mirage (Cactus Compute) opisany już w research_notes/Pytania integracja i myślenie/mirage_maly_model_wzrokowy.md.

## (w toku) Pierwsza partia streszczeń arXiv [ABS]
- Theia 2407.20179 (VII 2024, starsze): destylacja wielu modeli-nauczycieli w jeden mały model dla uczenia robotów.
- AM-RADIO 2312.06709 (XII 2023, starsze): wielonauczycielska destylacja CLIP+DINOv2+SAM; E-RADIO „at least 7x faster than the teacher models”.
- RADIOv2.5 2412.07679 (XII 2024): warianty -B, -L, -H, -g.
- MobileSAM 2306.14289 (VI 2023, starsze): „With a single GPU, MobileSAM runs around 10ms per image: 8ms on the image encoder and 4ms on the mask decoder”; „around 5 times faster than the concurrent FastSAM”.
- FastSAM 2306.12156: CNN (YOLOv8-seg) trenowany na 1/50 SA-1B, „50 times higher run-time speed” niż SAM.
- EfficientViT-SAM 2402.05008: „48.9x measured TensorRT speedup on A100 GPU over SAM-ViT-H without sacrificing performance”.
- YOLO-World 2401.17270: „35.4 AP with 52.0 FPS on V100” na LVIS (zero-shot).
- OWLv2 2306.09683: LVIS rare AP z 31.2% do 44.6% (L/14, OWL-ST).
- OK-Robot 2401.12202: 58.5% pick-and-drop w 10 domach, 82% w czystszych.
- DexGraspVLA 2502.20900: „90+% dexterous grasping success rate under thousands of challenging unseen cluttered scenes”.

## (w toku) Liczby z pełnych tekstów [PEŁNY]
- EdgeTAM (arXiv 2501.07256, I 2025): J&F 87.7 DAVIS17 / 70.0 MOSE / 72.3 SA-V val / 71.7 SA-V test, „16 FPS on iPhone 15 Pro Max” (CoreML, CPU+NPU, Xcode, iOS 18.1); „runs 22× faster than SAM 2”; „the smallest SAM 2 variant runs at only around 1 FPS on an iPhone 15 Pro Max”; naiwny RepViT-M1 + 2 bloki pamięci = „merely 2.5 FPS”. Wąskie gardło SAM 2 na telefonie: uwaga krzyżowa do pamięci, nie koder obrazu. Na A100 mały model nie wykorzystuje GPU (<50% SM), ograniczenie CPU/IO.
- EfficientTAM (2411.18933, XI 2024): „261 ms per frame on iPhone 15 Pro Max” (1024×1024); SA-V test 74.5% vs SAM 2 74.7%; SAM 2 tiny 43.8 FPS vs SAM 2 base+ 47.2 FPS na A100 (hierarchiczny koder nie przyspiesza); niższa rozdzielczość: „12.5x speedup on iPhone 15”.
- YOLOE (2503.07465, III 2025), Tab. 1, LVIS minival zero-shot, FPS T4 TensorRT / iPhone 12 CoreML: YOLOE-v8-S 12M, 305.8/64.3 FPS, AP 27.9, APr 22.3; v8-M 27M 156.7/41.7, AP 32.6; v8-L 45M 102.5/27.2, AP 35.9, APr 33.2; YOLOE-11-S 10M 301.2/73.3 AP 27.5; 11-L 26M 130.5/35.1 AP 35.2. Dla porównania YOLO-Worldv2-S 13M 216.4/48.9 AP 24.4; -L 48M 80.0/22.1 AP 35.5; GDINO-T 172M AP 27.4 (APr 18.1); OWL/GLIP-T 232M AP 26.0. Bez podpowiedzi (prompt-free) YOLOE-v8-L 27.2 AP. Segmentacja zero-shot LVIS: v8-M/L 20.8/23.5 APm.
- SAM 3 (2511.16719, XI 2025): 850M parametrów (450M koder obrazu, 300M tekstu, 100M detektor+tracker); „On an H200 GPU, SAM 3 runs in 30 ms for a single image with 100+ detected objects”; wideo: koszt rośnie liniowo z liczbą śledzonych obiektów, do 30 FPS potrzeba „up to 10 objects on 2 H200s”. Wspomina SAM 3.1 i „SAM 3 Multiplex” (wsadowe śledzenie, Fig. 31, H100). [WNIOSEK] SAM 3 jest za duży na pętlę 30 Hz na Macu; nadaje się jako wolny „nauczyciel/etykieciarz”.
- Theia (2407.20179, VII 2024): uczeń DeiT-Tiny/Small/Base, nauczyciele CLIP-L, DINOv2-L, ViT-H, SAM-H, Depth-Anything-L; Tab. 1 CortexBench (14 zadań) Theia-B 79.79 vs MVP-L 77.42, R3M 76.51, E-RADIO 73.50, VIP 71.18, VC-1-L 69.56. Tab. 2 prawdziwy robot (WidowX 250s, Spot; 20–50 prób): Theia-B (86M) Door Opening 92%/66%, Pick-and-Place 85%/75%; E-RADIO (390M) 72%/46%, 75%/55%; DINOv2-L (303M) 46%/12%, 10%/0%; ViT-H (632M) 18%/4%. Uwaga: to polityki uczone z demonstracji na konkretnym zadaniu (behavioral cloning), nie zero-shot.
- ReKep (2409.01652, IX 2024): punkty kluczowe (DINOv2+SAM) śledzone „at 20 Hz”, optymalizacja „approximately 10 Hz”; VLM (GPT-4o) tylko generuje ograniczenia na początku/ przy powrocie.
- DexGraspVLA (2502.20900, II 2025): Qwen-VL jako wolny planista daje ramkę → SAM daje maskę → Cutie śledzi maskę w każdym kroku → zamrożony DINOv2 + DiT (polityka dyfuzyjna); sterowanie 20 Hz; 90.8% chwytów w 1 287 niewidzianych kombinacjach obiekt/światło/tło (360 nowych obiektów).
