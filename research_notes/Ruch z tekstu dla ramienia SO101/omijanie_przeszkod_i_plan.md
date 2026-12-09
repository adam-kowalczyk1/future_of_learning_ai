# Omijanie przeszkód przez ramię w czasie rzeczywistym i plan dla SO-101 (stan: grudzień 2026)

Notatka robocza (zapisywana przyrostowo). Etykiety: [PEŁNY] = przeczytany pełny tekst / HTML pracy; [ABS] = tylko streszczenie; [SNIPPET] = fragment z wyszukiwarki; [DOK] = oficjalna dokumentacja / repozytorium. „NIE ZNALAZŁEM” = szukałem, nie znalazłem.

## 1. Klasyczne i GPU-owe planowanie ruchu ramienia (MoveIt/OMPL, CHOMP/TrajOpt, cuRobo); jak opisuje się przeszkody

### Takeaway
(w toku)

### Cited Findings
- cuRobo (NVIDIA, 2023): na 2 600 zadaniach (MotionBenchMaker 800 + MπNets 1 800, ramię Franka Panda, 12 typów scen) średni czas generacji ruchu 50 ms vs 2,95 s Tesseract (60×); 75. percentyl 30 ms vs 2,47 s (72×); 98. percentyl 260 ms vs 22 s (83×); RTX 4090 + Ryzen 9 7950X — [cuRobo, arXiv 2310.17274](https://arxiv.org/html/2310.17274) [PEŁNY]
- cuRobo: sukces 99,8% (5 porażek, wszystkie nieważne pod sprawdzaniem kolizji prostopadłościanami, np. cel w kolizji) vs Tesseract 98,53% (38 porażek) — [cuRobo](https://arxiv.org/html/2310.17274) [PEŁNY]
- cuRobo, sam planer geometryczny: średnio 0,02 s vs 1,5 s RRTConnect (101×); optymalizacja trajektorii 87× szybsza od TrajOpt (75. percentyl 10 ms vs 1,79 s) — [cuRobo](https://arxiv.org/html/2310.17274) [PEŁNY]
- cuRobo IK: 37 134 rozwiązań/s vs 1 590/s TracIK przy partii 1000; IK bez kolizji 7 611/s vs 95/s; ale przy pojedynczym zapytaniu cuRobo 2,7 ms vs TracIK 0,9 ms (CPU szybszy dla jednego zapytania) — [cuRobo](https://arxiv.org/html/2310.17274) [PEŁNY]
- cuRobo na Jetson AGX Orin: 0,22 s (60 W) i 0,48 s (15 W) vs Tesseract 6,13 s i 10,3 s — [cuRobo](https://arxiv.org/html/2310.17274) [PEŁNY]
- Przeszkody w cuRobo: prostopadłościany (OBB), szczelne siatki (BVH z NVIDIA Warp), kamera głębi przez nvblox (ESDF budowane ze strumieni TSDF), dowolna różniczkowalna funkcja odległości ze znakiem; robot przybliżony kulami — [cuRobo](https://arxiv.org/html/2310.17274) [PEŁNY]
- Jądra cuRobo napisane w CUDA C++ — [cuRobo](https://arxiv.org/html/2310.17274) [PEŁNY]

## 2. Uczone planery i reaktywne polityki

### Cited Findings
- MπNets (NVIDIA 2022): dane 3,27 mln problemów w ponad 575 000 proceduralnie generowanych scen (streszczenie podaje „33 mln w 500 000” — niespójność w samej pracy); sukces 95,33% na teście „hybrid” vs MPNets 65,28%, Geometric Fabrics 59,33%, STORM 74,50%; czas rozwiązania 0,33 ± 0,08 s; czas reakcji (cold start) 6,8 ms; Geometric Fabrics 0,24 ms; STORM 13,4 ms — [MπNets, arXiv 2210.12209](https://arxiv.org/html/2210.12209) [PEŁNY]
- MπNets: wejście = konfiguracja stawów 7 DoF + posegmentowana chmura punktów (4 096 pkt, 9 Hz z RealSense L515); na prawdziwym robocie wyniki tylko jakościowe; ruchome przeszkody w symulacji: 88,1% (wolne), 57,4% (średnie), 28,3% (szybkie); jeden widok kamery: 93,22% (vs 95,06%) — [MπNets](https://arxiv.org/html/2210.12209) [PEŁNY]
- Neural MP (2024): ok. 1 mln scen/trajektorii, zbieranie ~3,5 dnia na 2 000 CPU; model ok. 20 mln parametrów (PointNet++ 4 mln + LSTM 16 mln); na 64 zadaniach w realu (16 scen): 95,83% vs cuRobo 79,17%, AIT* (80 s) 72,92%, MπNets 16,67%; średni czas planowania 3,9 s (MπNets 1,0 s, AIT* 80 s); kolizje/naruszenia 4,2% vs MπNets 18,75%; skalowanie danych: 1K→15%, 10K→50%, 100K→65%, 1M→80% — [Neural MP, arXiv 2409.05864](https://arxiv.org/html/2409.05864) [PEŁNY]
- Neural MP używa optymalizacji w czasie testu: 100 próbek trajektorii, wybór tej z najmniejszą kolizją wg SDF z chmury punktów (0,01–0,02 s na zapytanie); 4 skalibrowane kamery RealSense — [Neural MP](https://arxiv.org/html/2409.05864) [PEŁNY]
- EDMP (2023, dyfuzja z prowadzeniem kosztem kolizji): sukces 85,06% („both”) vs MπNets 95,06%, STORM 76%, OMPL 42,6%, CHOMP 32,2% (OMPL/CHOMP w ustawieniu autorów EDMP); 12 funkcji kosztu (objętości przecięcia i zamiatane); trening ~9 h na GTX 2080, dane MπNets; czasu planowania NIE ZNALAZŁEM w tekście — [EDMP, arXiv 2309.11414](https://arxiv.org/html/2309.11414) [PEŁNY]

## 3. Tekst/cel + świadomość przeszkód
(w toku)

## 4. Co wykonalne dla SO-101 na Macu
(w toku)
