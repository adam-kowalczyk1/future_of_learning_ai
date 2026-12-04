# Imitation learning na tanich ramionach: małe polityki trenowane od zera kontra dostrajane VLA (stan na 2026-12-04)

Zakres: tylko literatura (żadnych eksperymentów). Notatki służą do sformułowania falsyfikowalnych tez PRZED eksperymentem.

Oznaczenia głębokości lektury (przy każdym źródle):
- **[PT-całość]** – pobrany pełny tekst (arXiv HTML), przeczytana cała część główna.
- **[PT-fragmenty]** – pobrany pełny tekst, przeczytane akapity wyników/metod/ograniczeń dobrane słowami kluczowymi oraz tabele (nie każda linijka).
- **[ABS]** – tylko abstrakt ze strony arXiv.
- **[SNIP]** – tylko tekst wyniku wyszukiwarki (strona zablokowana albo nieczytana); traktować jako niepotwierdzone.

Uwaga o datach: część źródeł pochodzi z okresu VII–XII 2026; istnienie każdego z nich potwierdziłem pobraniem strony arXiv (abs lub html). Są to w większości preprinty bez recenzji.

### Streszczenie w 12 punktach (do szybkiego użycia przy formułowaniu tez)
1. Mała polityka (ACT ~52–84 mln parametrów) uczy się jednego zadania na jednej karcie w 0,5–6 h i działa w ~10 ms; VLA wymagają 16–40 GB VRAM i mają za sobą pretrening rzędu dziesiątek tysięcy GPU-godzin, którego nikt nie dolicza.
2. Na SO-101, w jedynym badaniu z przedziałami ufności: ≤ 25–50 demonstracji wygrywa dostrojone π0.5, od 100 demonstracji ACT co najmniej remisuje (93% vs 75%) – ale przy stałej liczbie kroków treningu, więc wynik przy dużych danych jest niepewny.
3. W czterech innych benchmarkach SO-101 (50–160 demonstracji, zadania trudniejsze/wieloobiektowe) VLA wygrywają średnio; bezwzględne sukcesy są niskie (15–55%).
4. SmolVLA nie potwierdza własnych wyników w testach niezależnych.
5. Recepta dostrajania (które wagi, ile kroków) zmienia wynik VLA bardziej niż liczba demonstracji (4% vs 65%).
6. Wady danych kosztują więcej niż architektura: bezczynny początek nagrań (3/110 → 49/150 po przycięciu), niespójny leader (36,7% → 73,3% po dodaniu sprężyn), rozproszone pokrycie (8/20 → 10/10).
7. Dane typu „powrót i korekta" (RaC) dały ~10× oszczędność danych bez pretreningu robotycznego – niezmierzone na tanich ramionach.
8. Polityka BC ucząca się komend jest krucha na dynamikę: inny egzemplarz 98% → 18%, Kp × 1,5 → 0%, ładunek → 0% (Franka/ARX); na serwach hobbystycznych nikt tego nie zmierzył.
9. Tanie remedia z literatury: wejście „komenda + wykonanie" (EC2C), cel geometryczny + adapter liniowy (SPACE), wzmocnienia podatne i przetłumione, delta „chunk-wise".
10. Propriocepcja bywa skrótem psującym uogólnianie; opóźnianie jej fuzji pomaga; harmonogramu w czasie treningu nikt nie badał.
11. Strata walidacyjna nie przewiduje sukcesu; 10 prób nie rozróżnia polityk; potrzebne miary etapowe/ciągłe i testy sekwencyjne.
12. Największe luki: dynamika na serwach z luzem (L1, L2, L8, L10), wyrównana ekspozycja (L3), pełny koszt energii (L4), enkoder naprawdę od zera (L5), reżim bez kamery (L6), moment podania podpowiedzi (L7).

Uwaga o pojęciu „od zera": prawie wszystkie „from scratch" polityki w literaturze i w LeRobot startują z enkodera obrazu ResNet-18 wstępnie trenowanego na ImageNet (ACT) albo z DINOv2/CLIP. Wg reguły projektu („no pseudo from scratch") to jest koszt do policzenia; wyjątki opisuję w sekcji 1.

---

## 1. Polityki wizualno-ruchowe trenowane od zera: ile demonstracji, parametrów, obliczeń, jakie opóźnienie

### Wniosek (Takeaway)
Klasa ACT / Diffusion Policy / VQ-BeT to 50–260 mln parametrów, 50–300 demonstracji na zadanie, od ~0,5 do ~10 godzin na jednej karcie GPU i 10–100 ms na wnioskowanie; na tanim ramieniu SO-101 ACT potrzebuje między 50 a 100 demonstracji, by przejść z ~45% do ~90% na prostym pick-and-place, a Diffusion Policy jest tam wyraźnie mniej powtarzalna.

### Ustalenia ze źródłami (Cited Findings)
- ACT: ~80 mln parametrów, trening od zera dla każdego zadania ~5 h na jednej karcie RTX 2080 Ti 11 GB, wnioskowanie ~0,01 s; 50 demonstracji na zadanie (100 dla Thread Velcro), sterowanie 50 Hz, epizody 8–14 s (400–700 kroków). Wyniki realne (1 seed, 25 prób): Cup Open 84%, Thread Velcro 20%, Prep Tape 64%, Put On Shoe 92%. — [ACT, arXiv 2304.13705](https://arxiv.org/abs/2304.13705) [PT-fragmenty]
- ACT, ablacje (symulacja, 2 zadania × dane skryptowe/ludzkie): bez action chunking (k=1) 1% sukcesu, przy k=100 44%; temporal ensembling +3,3 pp dla ACT i +4 pp dla BC-ConvMLP, ale szkodzi metodzie nieparametrycznej VINN; bez celu CVAE na danych ludzkich spadek z 35,3% do 2%; dane ludzkie są trudniejsze od skryptowych dla wszystkich metod. — [ACT](https://arxiv.org/abs/2304.13705) [PT-fragmenty]
- Diffusion Policy: enkoder ResNet-18 BEZ pretreningu (GroupNorm zamiast BatchNorm), trenowany end-to-end; DDIM 100 kroków w treningu / 10 we wnioskowaniu daje 0,1 s na karcie Nvidia 3080. Realne: Push-T 95% (E2E) vs 80% (enkoder R3M) vs 15% (ImageNet), mug flipping 90% (20 prób), sauce pouring 79%, spreading 100%; zadania dwuręczne: egg beater 55% (210 demonstracji), mat unrolling 75% (162), shirt folding 75% (284) – po 20 prób. — [Diffusion Policy, arXiv 2303.04137](https://arxiv.org/abs/2303.04137) [PT-fragmenty]
- Diffusion Policy, enkoder obrazu (robomimic Square, symulacja): ResNet-18 od zera 0,94; zamrożony pretrenowany 0,58; dostrajany pretrenowany 0,92; ViT-B (CLIP) od zera 0,22, zamrożony 0,70, dostrajany 0,98. Autorzy: większy model CNN zawsze poprawiał wynik; transformer bywał gorszy po powiększeniu. — [Diffusion Policy](https://arxiv.org/abs/2303.04137) [PT-fragmenty]
- VQ-BeT: 45 demonstracji na zadanie (zbierane „Stick", robot Stretch), realnie 47/50 vs 45/50 dla Diffusion Policy-T i 29/50 dla zwykłego BC; czas wnioskowania: VQ-BeT 18,06 ms GPU / 207,25 ms CPU pokładowe robota, DiffusionPolicy-T 573,49 ms / 5243,82 ms, BC 4,73 ms / 83,28 ms. Enkoder obrazu to pretrenowany HPR (Dobb·E), dostrajany. — [VQ-BeT, arXiv 2403.03181](https://arxiv.org/abs/2403.03181) [PT-fragmenty]
- Porównanie przepustowości na A100 (ALOHA, chunk 25): ACT (84 mln) 432,8 Hz / opóźnienie 0,058 s; Diffusion Policy (157 mln) 267,4 Hz / 0,090 s; π0 (3,3 mld) 291,6 Hz / 0,086 s; RDT-1B (1,2 mld) 84,1 Hz / 0,297 s; OpenVLA-OFT+ (7,5 mld) 77,9 Hz / 0,321 s; oryginalny OpenVLA 1,8 Hz / 0,543 s. — [OpenVLA-OFT, arXiv 2502.19645](https://arxiv.org/abs/2502.19645) [PT-fragmenty]
- SO-101, zadanie igła/nić (160 demonstracji): ACT ~52 mln parametrów, 30 tys. kroków, batch 32, ~6 h na L40S; Diffusion Policy ~263 mln, 70 tys. kroków, ~9,3 h na L40S; SmolVLA ~450 mln, 50 tys. kroków, ~8,7 h na L40S; π0 ~3,5 mld, 40 tys. kroków, batch 8, ~4,9 h na H200 141 GB. — [Wang i in., arXiv 2605.28736](https://arxiv.org/abs/2605.28736) [PT-fragmenty]
- LeRobot, przewodnik sprzętowy (wartości „orientacyjne, rząd wielkości"): ACT/VQ-BeT ~2–6 GB VRAM, Diffusion ~8–14 GB, SmolVLA ~10–16 GB, duże VLA (pi0, pi05, xvla) ~24–40 GB („24 GB tight at BS 1"); ACT na RTX 4090/3090, batch 8: ~30–60 min; Diffusion ~2–4 h; ACT na Apple Silicon M1–M3 Max (MPS), batch 4: ~6–14 h. — [LeRobot hardware guide](https://huggingface.co/docs/lerobot/hardware_guide) [PT-całość strony]
- LeRobot o ACT: „~80M parameters", „trains in a few hours on a single GPU", „often achieves high success rates with just 50 demonstrations", domyślnie 100 tys. kroków, batch 8. — [LeRobot ACT docs](https://huggingface.co/docs/lerobot/act) [PT-całość strony]
- ACT na wbudowanym Jetson Orin Nano Super 8 GB (dwuręczny SO-101, trening na RTX 3070): ACT 19/20 prób, Diffusion Policy 0/10 nawet po 200 tys. kroków; TensorRT FP16 skraca wnioskowanie ACT z 114,02 ms do 17,93 ms, INT8 do 12,65 ms przy zachowanym sukcesie (19/20, 18/20, 19/20). — [arXiv 2608.03938](https://arxiv.org/abs/2608.03938) [ABS]
- Wnioskowanie na CPU: polityka IMPACT (oparta na ACT, warunkowana językiem) daje 33,5 akcji/s w fp32 i 81,2 w int8 na Raspberry Pi 5; 76,4% średnio na LIBERO bez pretreningu robotycznego. — [vla.simd, arXiv 2609.24274](https://arxiv.org/abs/2609.24274) [ABS]
- Głowica akcji jest przewymiarowana: MLP 5 mln parametrów dorównuje lub przewyższa U-Net 244 mln i transformer w Diffusion Policy na MimicGen (8 zadań) i LIBERO (4 zestawy) – tylko symulacja. — [Freeze, Share, Shrink, arXiv 2511.12101](https://arxiv.org/abs/2511.12101) [PT-fragmenty]. Zgodnie: skalowanie U-Net (small 0,88 / base 0,90 / large 0,83) nie pomaga. — [Data Scaling Laws, arXiv 2410.18647](https://arxiv.org/abs/2410.18647) [PT-fragmenty]
- Polityki generatywne kontra regresyjne: po wyrównaniu architektury polityki regresyjne są „highly competitive" na 28 benchmarkach; przewagi dyfuzji nie tłumaczy multimodalność, tylko połączenie wstrzykiwania szumu w treningu i nadzorowanego obliczenia iteracyjnego; dwukrokowa Minimal Iterative Policy dorównuje flow. — [Much Ado About Noising, arXiv 2512.01809](https://arxiv.org/abs/2512.01809) [PT-fragmenty: wstęp i lista wkładów]
- Pamięć zamiast dużej sieci: HAVM (14 mln parametrów) trenuje się offline w 5 minut, działa w 1,1 ms; na ALOHA cube transfer (40 ludzkich demonstracji, symulacja) 79,5% wobec 78,8% Diffusion Policy. — [arXiv 2611.34014](https://arxiv.org/abs/2611.34014) [ABS]

### Wnioskowania (Inferences)
- Koszt energii treningu ACT jest rzędu 1 kWh (moje oszacowanie: 5 h × ~250 W karty klasy 2080 Ti; żadne źródło nie podaje kWh). To o 3–4 rzędy wielkości mniej niż sam pretrening OpenVLA (21 500 A100-godzin, patrz sekcja 3).
- „Od zera" w ścisłym sensie projektu spełnia Diffusion Policy w wersji oryginalnej (ResNet-18 bez pretreningu) – i tam działało to w symulacji (0,94) oraz realnie na Push-T; ACT w LeRobot NIE spełnia (ImageNet).
- Przy 10 ms wnioskowania ACT wąskim gardłem opóźnienia na tanim ramieniu nie jest sieć, tylko kamera (30 kl./s) i magistrala serw; to odwraca priorytety względem prac o VLA (RTC itd.).

### Luki (Gaps)
- Nie znalazłem pomiaru energii (kWh) ani kosztu pieniężnego treningu ACT/DP/VLA na tym samym zadaniu (zapytania w sekcji „Luki i kandydaci na tezy", L4).
- Nie znalazłem ablacji „ResNet od zera kontra ImageNet" dla ACT na realnym tanim ramieniu przy 50–200 demonstracjach (L5).
- Trening ACT na samym CPU: w wynikach wyszukiwania LeRobot radzi „CPU only: Don't train" [SNIP]; brak opublikowanych czasów.

---

## 2. Ekosystem LeRobot i tanie ramiona (SO-100, SO-101, Koch, klony ALOHA, UMI): udokumentowane wyniki i ich rygor

### Wniosek (Takeaway)
W 2026 r. pojawiło się co najmniej pięć niezależnych benchmarków na SO-101 (50–200 demonstracji na zadanie, 15–40 prób na komórkę); zgodnie pokazują niskie bezwzględne sukcesy (średnio 15–55%), dużą zależność od zadania i recepty treningu oraz to, że SmolVLA poza własnym artykułem wypada słabo.

### Ustalenia ze źródłami (Cited Findings)
- Zalecenie LeRobot: „at least 50 episodes, with 10 episodes per location", stałe kamery, spójny sposób chwytania, „avoid adding too much variation too quickly". — [LeRobot il_robots](https://huggingface.co/docs/lerobot/il_robots) [PT-fragmenty]
- SmolVLA docs: ~50 epizodów na start; „similar dataset with 25 episodes … was not enough"; 20 tys. kroków ≈ 4 h na jednej A100. — [LeRobot SmolVLA docs](https://huggingface.co/docs/lerobot/smolvla) [PT-fragmenty]
- SmolVLA (artykuł): 450 mln parametrów (≈100 mln w action expert), pretrening na 481 zbiorach społeczności = 22,9 tys. epizodów / 10,6 mln klatek, 200 tys. kroków, batch 256, 4 GPU; cały projekt ~30 tys. GPU-godzin. SO-100, po 50 demonstracji na zbiór: ACT (jedno zadanie) 70/50/25 → średnio 48,3%; π0 (wielozadaniowo) 100/40/45 → 61,7%; SmolVLA 75/90/70 → 78,3%. SO-101: ACT 70% w rozkładzie / 40% poza; SmolVLA 90% / 50%. Bez pretreningu na danych społeczności: 51,7% (wielozadaniowo), 40% (jedno zadanie). Punktacja ułamkowa (0,5 za chwyt + 0,5 za odłożenie). — [SmolVLA, arXiv 2506.01844](https://arxiv.org/abs/2506.01844) [PT-fragmenty]
- SmolVLA, tryb asynchroniczny: 9,7 s zamiast 13,75 s na zadanie (~30% szybciej), 19 zamiast 9 kostek w stałym czasie, ale średni sukces 73,3% zamiast 78,3% (sorting 50% zamiast 70%). — [SmolVLA](https://arxiv.org/abs/2506.01844) [PT-fragmenty]
- Skalowanie na SO-101 (jedno zadanie pick-and-place z dystraktorami, 1340 ocenionych epizodów, przedziały Wilsona): ACT 1/40 (12 demonstracji), 11/40 (25), 18/40 (50), 37/40 (100), 35/40 (200); π0.5 z dostrajanym action expert 16/40, 28/40, 27/40, 30/40, 29/40; SmolVLA 2/40, 4/40, 21/40, 14/40, 15/40; Diffusion Policy (przycięte demonstracje) 0/20, 6/20, 25/50, 6/30, 12/30. — [Cowling, arXiv 2610.37170](https://arxiv.org/abs/2610.37170) [PT-całość]
- Tamże, recepty: ACT 100 tys. kroków × batch 8 (A10G), DP 100 tys. × 64 (A10G), SmolVLA 20 tys. × 64 (A100, VLM zamrożony), π0.5 6 tys. × 32 (A100; 693 mln z 4,14 mld wag trenowanych). Wszystkie cztery trzymają ~30 Hz na RTX 5070 Ti 16 GB; pauza na nowy chunk: ACT 0,01 s, DP 0,04 s, SmolVLA 0,08 s, π0.5 0,17 s. — [Cowling](https://arxiv.org/abs/2610.37170) [PT-całość]
- Tamże, „ramię nigdy nie rusza" (initiation failure): 282 z 1340 epizodów; Diffusion Policy na nieprzyciętych demonstracjach 106/110, po wycięciu bezczynnego początku (mediana 2,8 s, 17,4% klatek) 15/150; SmolVLA 94/200 (47%); ACT i π0.5 0/610. — [Cowling](https://arxiv.org/abs/2610.37170) [PT-całość]
- ArmnetBench v0.1 (flota komórek SO-101, 7 polityk × 12 zadań, 50 demonstracji na zadanie, ~30 prób na parę, 2518 prób): π0.5 47,6%, π0 35,1%, GR00T N1.7 29,4%, Diffusion Policy 26,7%, ACT 19,2%, MolmoAct 2 18,9%, SmolVLA 15,0%. Zadania dwuręczne: DP druga (35,8%), ACT 2,5%. Polityki od zera wygrywają pojedyncze zadania: DP tool_removal 63% i open_lamp_door 73% (najlepsza), ACT cable_unclip 60% (π0.5 70%). cable_clip: 0% u wszystkich. — [ArmnetBench, arXiv 2607.24481](https://arxiv.org/abs/2607.24481) [PT-całość]
- VLA-REPLICA (SO-101 w lightboxie, ~1050 USD, 10 zadań, 50 demonstracji na zadanie, 150 prób ID na politykę): ACT 0,21±0,08; DiT-D 0,11; DiT-F 0,07; SmolVLA 0,29; X-VLA 0,13; π0 0,32; π0.5 0,53; MolmoAct2 0,39; GR00T N1.7 0,42. Autorzy: trzy rundy „do not establish statistically significant differences". — [VLA-REPLICA, arXiv 2605.20774](https://arxiv.org/abs/2605.20774) [PT-fragmenty]
- SO-101, 4 zadania, 100 demonstracji na zadanie (teleoperacja w przestrzeni końcówki), 20 prób na parę: ACT 33,75%, SmolVLA 32,5%, Wall-X 51,25%, π0.5 56,25%; Pen Transfer 70–95% u wszystkich, Color Sorting 0–10% u wszystkich; dominują błędy wykonania (niestabilny chwyt, pętle powtórzeń). — [Yu i Qiu, arXiv 2606.08881](https://arxiv.org/abs/2606.08881) [PT-fragmenty]
- SO-101, „suture following", 160 demonstracji, 20 prób: ACT 50%, Diffusion Policy 65%, SmolVLA 65%, π0 75%; π0 ma 65% już przy 64 epizodach. Czas wykonania: π0 6,6±0,9 s, SmolVLA 10,9±2,0 s, ACT 13,8±1,6 s, DP 27,8±9,1 s (wnioskowanie na MacBook Pro M1 Max). — [Wang i in., arXiv 2605.28736](https://arxiv.org/abs/2605.28736) [PT-fragmenty]
- Oświetlenie: 4 polityki, 50 demonstracji, SO-101: 20/40 przy ~520 lx i 19/40 przy ~45 lx (różnica −2,5 pp, 95% CI −23 do +19); automatyczna ekspozycja kamer zniwelowała 11,5-krotny spadek światła. — [arXiv 2611.13810](https://arxiv.org/abs/2611.13810) [ABS]
- Pokrycie przestrzeni roboczej: skupienie demonstracji w mniejszym obszarze podniosło sukces ACT na SO-101 z 8/20 do 10/10. — [Practice Is Not Free, arXiv 2611.19979](https://arxiv.org/abs/2611.19979) [ABS]
- Nieformalne raporty społeczności [SNIP, niezweryfikowane]: ACT 5/5 po 30 demonstracjach ze stałym startem i 3/7 po dodaniu 20 zróżnicowanych (openelab.io); 40% na 10 epizodów na Macu i „prawie 100%" po podłączeniu ramienia do innej maszyny (dev.classmethod.jp); forum HF: „nie ma użytecznej uniwersalnej liczby" dla ACT po 50 epizodach. — [wyniki wyszukiwania; forum HF](https://discuss.huggingface.co/t/what-is-the-expected-success-rate-for-a-act-trained-model-using-50-episodes/178517)
- Sim-to-real dla SO-101: Squint (visual SAC) trenuje polityki po 15 minut na jednej RTX 3090 (większość zadań zbiega w < 6 minut) na zestawie 8 zadań w ManiSkill3 i przenosi je na realne SO-101. — [Squint, arXiv 2602.21203](https://arxiv.org/abs/2602.21203) [ABS]. NeuralActuator modeluje serwa SO-101 (tarcie, histereza, luz, efekty cieplne psują przybliżenie τ = K_t·I). — [NeuralActuator, arXiv 2607.11734](https://arxiv.org/abs/2607.11734) [ABS]
- ALOHA (klasa „low-cost" ~20 tys. USD, serwa Dynamixel z wewnętrznym PID pozycji): patrz ACT w sekcji 1. Mobile ALOHA: 50 demonstracji na zadanie, współtrening ze statycznymi danymi ALOHA podnosi sukces „by up to 90%". — [Mobile ALOHA, arXiv 2401.02117](https://arxiv.org/abs/2401.02117) [ABS]
- UMI (ręczny chwytak, bez robota przy zbieraniu): dopasowanie opóźnień w czasie wnioskowania i akcje jako trajektoria względna. — [UMI, arXiv 2402.10329](https://arxiv.org/abs/2402.10329) [ABS]. 32 pary środowisko–obiekt × 50 demonstracji UMI → ~90% w nowych środowiskach (sekcja 4).

### Wnioskowania (Inferences)
- Rozrzut wyników ACT na SO-101 przy 50–100 demonstracjach (19% … 93%) tłumaczą głównie: trudność zadania, recepta treningu (30 tys. kroków × 32 u Wang kontra 100 tys. × 8 u Cowlinga) i liczba prób; nie da się z tych prac wyciągnąć jednej „krzywej ACT".
- Wynik własny SmolVLA (78,3% > π0 > ACT) nie został powtórzony niezależnie: w ArmnetBench jest ostatnia (15,0%), u Yu i Qiu poniżej ACT, u Cowlinga w 47% epizodów nie rusza.

### Luki (Gaps)
- Koch v1.1: nie znalazłem żadnego opublikowanego, policzalnego wyniku (zapytanie do arXiv API `all:"SO-101" AND cat:cs.RO` → 31 prac, żadna o Koch; osobne zapytanie o Koch (abs: Koch v1.1 / Koch arm / Koch robot, cat:cs.RO) → 1 praca nie na temat; szczegóły w dopisku B).
- Liczba prób dla tabel realnych SmolVLA: nie znalazłem jej we fragmentach, które czytałem.
- Powtarzalność między komórkami ArmnetBench: autorzy piszą wprost „cross-cell physical reproducibility remains unanswered".

---

## 3. Dostrajane modele bazowe kontra małe polityki od zera na tych samych demonstracjach – kto wygrywa i za ile

### Wniosek (Takeaway)
Przy małej liczbie demonstracji (≤ ~50) i przy zadaniach wieloobiektowych/językowych dostrojone VLA wygrywają wyraźnie; przy wąskim, jednoinstrukcyjnym zadaniu i ≥ ~100 demonstracjach mała polityka od zera dorównuje lub wygrywa – a koszt pretreningu VLA (dziesiątki tysięcy GPU-godzin, tysiące godzin danych) nie jest w tych porównaniach nigdzie doliczany.

### Ustalenia ze źródłami (Cited Findings)
- Odwrócenie kolejności na osi danych (SO-101): π0.5 prowadzi nad ACT o 38 pp przy 12 i 43 pp przy 25 demonstracjach (p < 0,001), o 23 pp przy 50 (p = 0,07); ACT prowadzi o 18 pp przy 100 (p = 0,07) i 15 pp przy 200 (p = 0,16). Autor: „pretraining buys data efficiency; on this task we did not see it buy a higher ceiling". — [Cowling, arXiv 2610.37170](https://arxiv.org/abs/2610.37170) [PT-całość]
- Zastrzeżenie tamże: stała liczba kroków → przy 200 demonstracjach π0.5 widział każdą klatkę ~1,9 raza, ACT ~7,8 raza, DP ~75 razy; plateau π0.5 może być niedotrenowaniem; porównanie robione w różne dni i przy różnym świetle. — [Cowling](https://arxiv.org/abs/2610.37170) [PT-całość]
- Recepta dostrajania waży więcej niż dane: π0.5 z LoRA rank-32 na action expert (2,7 mln wag, 0,07% modelu) 4/110; z pełnym treningiem action expert (693 mln, 16,7%) 130/200 – różnica 61 pp przy tych samych danych; 10× większy learning rate dla LoRA dał 5/10 w jednej komórce. — [Cowling](https://arxiv.org/abs/2610.37170) [PT-całość]
- OpenVLA kontra Diffusion Policy od zera na Franka (10–150 demonstracji, 5–18 prób na warunek): średnio DP 48,5±4,9%, Octo 43,4±4,4%, OpenVLA 67,2±4,0%. Zadania wąskie: „Put Carrot in Bowl" DP 90% vs OpenVLA 70%; „Pour Corn into Pot" DP 100% vs 50%; zadania wieloinstrukcyjne: „Move <object> onto Plate" DP 25% vs OpenVLA 75%. Franka-DROID: DP 35,0±8,0% vs OpenVLA 58,3±7,2%. — [OpenVLA, arXiv 2406.09246](https://arxiv.org/abs/2406.09246) [PT-fragmenty]
- Koszt OpenVLA: 7 mld parametrów, 970 tys. epizodów, 64 × A100 przez 14 dni = 21 500 A100-godzin; wnioskowanie 15 GB i ~6 Hz na RTX 4090; pełne dostrajanie 163,3 GB VRAM, LoRA r=32 59,7 GB przy 68,2±7,5% vs 69,7±7,2% dla pełnego (33 próby). — [OpenVLA](https://arxiv.org/abs/2406.09246) [PT-fragmenty]
- ALOHA (20–300 demonstracji na zadanie, 10–24 próby): „fine-tuned VLAs consistently outperform from-scratch methods"; ACT najsłabszy; Diffusion Policy dorównuje lub przewyższa RDT-1B na składaniu ubrań i nabieraniu, ale słabnie na „put X into pot" (300 demonstracji). Dostrajanie OFT: 50–150 tys. kroków na 8 × A100/H100-80GB. — [OpenVLA-OFT, arXiv 2502.19645](https://arxiv.org/abs/2502.19645) [PT-fragmenty]
- π0: 3,3 mld parametrów, mieszanka pretreningowa 10 000 godzin; wnioskowanie 73 ms na RTX 4090. W teście dostrajania „the strongest prior models are the ones that are trained entirely from scratch" (ACT, Diffusion Policy pokonują dostrojone OpenVLA i Octo); π0 po 5 h danych na zadaniu Tupperware „performs similarly to the baselines", wersja 1-godzinna jest wyraźnie lepsza od baz; 10 prób na zadanie. — [π0, arXiv 2410.24164](https://arxiv.org/abs/2410.24164) [PT-fragmenty]
- TRI LBM (≈1700 h pretreningu, 50 realnych prób na zadanie/politykę/warunek, ślepe testy A/B): dostrojony LBM statystycznie nie gorszy od polityki jednozadaniowej od zera w 3/3 zadaniach realnych i 15/16 symulacyjnych; LBM dostrojony na 15% danych bije politykę jednozadaniową na 100% danych (SetBreakfastTable); przewaga rośnie przy distribution shift (z 3/16 do 10/16 zadań). Są wyjątki: TurnCupUpsideDown – dostrojony LBM 0,335, w 89/200 prób robot nie ruszył. — [LBM, arXiv 2507.05331](https://arxiv.org/abs/2507.05331) [PT-fragmenty]
- Tamże, wymiana pretrening↔dane zadania: „if there is a lot of task-specific data, LBMs pretrained with less data might suffice". — [LBM](https://arxiv.org/abs/2507.05331) [PT-fragmenty]
- Odporność wizualna: zmiana tła (SO-101): π0 75→50%, SmolVLA 65→40%, ACT 50→10%, Diffusion Policy 65→10% (90% epizodów bez spójnej próby). — [Wang i in., arXiv 2605.28736](https://arxiv.org/abs/2605.28736) [PT-fragmenty]
- ALOHA Mobile, 4 polityki: π0 najlepiej adaptuje się poza rozkładem, „ACT provides the highest stability in-distribution". — [arXiv 2511.11298](https://arxiv.org/abs/2511.11298) [ABS]
- Symulacja wielozadaniowa (MESA-70: 70 zadań × 100 demonstracji): Diffusion Policy „tabula rasa" 1,1% średnio; π0.5 z 10 demonstracjami na zadanie bije π0 ze 100; dodanie 736 zadań pomocniczych nie daje spójnych zysków. — [MESA, arXiv 2611.05567](https://arxiv.org/abs/2611.05567) [PT-fragmenty]
- LIBERO (symulacja): Diffusion Policy 72,4%, Octo 75,1%, OpenVLA 76,5%, π0 86,0%, SmolVLA 0,45B 87,3%. — [SmolVLA, arXiv 2506.01844](https://arxiv.org/abs/2506.01844) [PT-fragmenty]. Ale LIBERO jest podejrzane jako miara: modele >90% spadają do 0,0% po rozsądnych perturbacjach. — [LIBERO-PRO, arXiv 2510.03827](https://arxiv.org/abs/2510.03827) [ABS]; z 95% poniżej 30% przy zmianie kamery i stanu początkowego. — [LIBERO-Plus, arXiv 2510.13626](https://arxiv.org/abs/2510.13626) [ABS]
- Wydajność danych dzięki sposobowi zbierania, bez pretreningu robotycznego: zawieszanie koszuli – ALOHA Unleashed (DiT 217 mln) ~89 h / 5345 demonstracji → 75,0%; Seed GR-3 (VLA 4 mld) 116 h → ~63,6%; RaC (flow-matching transformer 368 mln, enkodery ResNet-50 z ImageNet) 5 h danych z recovery+correction → 78,3% (60 prób). — [RaC, arXiv 2509.07953](https://arxiv.org/abs/2509.07953) [PT-fragmenty]

### Wnioskowania (Inferences)
- Zbiorczy obraz: (i) ≤50 demonstracji lub wiele obiektów/instrukcji/zmienne tło → VLA; (ii) jedno wąskie zadanie, stała scena, ≥100 demonstracji → ACT od zera co najmniej remisuje, przy 10–100× mniejszej pamięci i czasie wnioskowania; (iii) granica przesuwa się wraz z receptą (liczba kroków, które wagi trenowane).
- „Pełny koszt" po stronie VLA nigdy nie jest raportowany łącznie. Z danych cząstkowych: OpenVLA 21,5 tys. A100-godzin (bez kosztu SigLIP/DINOv2/Llama 2), SmolVLA ~30 tys. GPU-godzin projektu, π0 10 000 h danych robotycznych (obliczeń nie podano we fragmentach, które czytałem). Przy ~0,3–0,4 kW na A100 sam pretrening OpenVLA to rząd 6–9 MWh (moje oszacowanie), kontra ~1 kWh na trening ACT.
- Amortyzacja: pretrening VLA rozkłada się na wiele zadań; reguła projektu każe go liczyć w całości, więc uczciwe porównanie wymaga podania liczby zadań, na które koszt jest dzielony – tego nikt nie robi.

### Luki (Gaps)
- Brak porównania VLA kontra od zera przy WYRÓWNANEJ ekspozycji treningowej (Cowling zapowiada jako przyszłą pracę) – L3.
- Brak porównania z doliczonym kosztem pretreningu i energii – L4.
- Octo, GR00T N1, π0-FAST, pi0.5: znam tylko abstrakty [ABS]; liczb dostrajania na tanich ramionach z pierwszej ręki nie czytałem (GR00T N1.7 i π0/π0.5 tylko pośrednio przez ArmnetBench i VLA-REPLICA).

---

## 4. Skalowanie danych, jakość kontra ilość, DAgger i korekty człowieka

### Wniosek (Takeaway)
Uogólnianie rośnie potęgowo z liczbą środowisk i obiektów, a nie z liczbą demonstracji na środowisko (nasycenie ~50); o wyniku przy małych danych decydują spójność operatora, bezczynne fragmenty nagrań i pokrycie przestrzeni; dane typu „powrót i korekta" (RaC) dały rząd wielkości oszczędności, ale nikt nie zmierzył tego na ramionach z serwami hobbystycznymi.

### Ustalenia ze źródłami (Cited Findings)
- Data Scaling Laws (ICLR 2025; >40 000 demonstracji UMI, >15 000 prób realnych; tylko Diffusion Policy): zdolność uogólniania skaluje się w przybliżeniu potęgowo z liczbą obiektów / środowisk / par środowisko–obiekt; przy stałej liczbie środowisk brak prawa potęgowego względem liczby demonstracji (szybki wzrost, potem plateau); dla 8/16/32 par nasycenie przy 400/800/1600 demonstracjach → zalecenie 50 na parę; 32 pary × 50 → ~90% w nowym środowisku z nowym obiektem; dwa nowe zadania zebrane w jedno popołudnie przez 4 osoby. — [arXiv 2410.18647](https://arxiv.org/abs/2410.18647) [PT-fragmenty]
- Tamże, enkoder: DINOv2 ViT-L/14 dostrajany w całości 0,90; ViT-L/14 uczony od zera 0,03; zamrożony DINOv2 0,00; LoRA 0,72; ViT-S 0,66, ViT-B 0,81. — [arXiv 2410.18647](https://arxiv.org/abs/2410.18647) [PT-fragmenty]
- Krzywa na jednym zadaniu i jednej scenie: ACT rośnie stromo (iloraz szans ×3,89 na podwojenie danych), π0.5 ×1,37, SmolVLA ×1,61, DP ×1,32 (nieistotne). Więcej danych przesuwa błędy ACT z „nie trafia w obiekt" (47/60 przy 12) przez „gubi chwyt" (25–50) do „brak błędów" (100–200). — [Cowling, arXiv 2610.37170](https://arxiv.org/abs/2610.37170) [PT-całość]
- Bezczynny początek demonstracji jako wada danych: wycięcie go podniosło DP z 3/110 do 49/150 (+30 pp); hipoteza autora: szkodzi, gdy bezruch (mediana 2,8 s) jest dłuższy niż horyzont predykcji (48–50 kroków ≈ 1,6 s u DP i SmolVLA, 100 kroków ≈ 3,3 s u ACT); π0.5 (50 kroków) nie zamarza – hipoteza nie tłumaczy wszystkiego. — [Cowling](https://arxiv.org/abs/2610.37170) [PT-całość]
- Zjawisko ogólniejsze: „policy idling" – polityka przestaje się ruszać w stanach, gdzie dane zawierają małe akcje (np. przed chwytem); filtrowanie danych lub zmiana częstotliwości sterowania mają skutki uboczne. — [Exploiting Policy Idling, arXiv 2508.15669](https://arxiv.org/abs/2508.15669) [ABS]. Diffusion Policy twierdziła, że predykcja sekwencji uodparnia na idle actions (BC-RNN i IBC „often get stuck"). — [arXiv 2303.04137](https://arxiv.org/abs/2303.04137) [PT-fragmenty]
- Spójność demonstracji: w dwóch badaniach z użytkownikami (N=24 na PR2, N=30 na UR5) metryki spójności ruchu przewidywały 70% i 89% sukcesu zadań oraz 76% i 91% sukcesu uogólnienia. — [Consistency Matters, arXiv 2412.14309](https://arxiv.org/abs/2412.14309) [ABS]
- Kuracja: odfiltrowanie zawodnych strategii klasyfikatorem uczonym na rolloutach (Demo-SCORE) daje 15–35 pp wyższy sukces niż trening na wszystkich demonstracjach. — [arXiv 2503.03707](https://arxiv.org/abs/2503.03707) [ABS]
- Jakość danych rozumiana przez distribution shift (a nie „czystość"): — [Data Quality in Imitation Learning, arXiv 2306.02437](https://arxiv.org/abs/2306.02437) [ABS; szczegóły metryk action divergence / transition diversity pamiętam z wcześniejszej lektury, nie weryfikowałem w tej sesji]
- Dane ludzkie kontra skryptowe: wszystkie metody tracą po przejściu na dane ludzkie (stochastyczność, multimodalność). — [ACT, arXiv 2304.13705](https://arxiv.org/abs/2304.13705) [PT-fragmenty]. robomimic: badanie 6 algorytmów na zbiorach o różnej jakości. — [arXiv 2108.03298](https://arxiv.org/abs/2108.03298) [ABS]
- Sposób demonstrowania (kinestetycznie vs VR/spacemouse) wpływa na jakość danych i wynik uczenia. — [arXiv 2503.07017](https://arxiv.org/abs/2503.07017) [ABS]
- RaC: po wstępnym BC operator przejmuje sterowanie, gdy polityka zbacza; Reguła 1 „recover then correct" (najpierw powrót do znanego stanu, potem korekta), Reguła 2 „terminate after intervention"; trenuje się tylko na segmentach człowieka i w pełni udanych rolloutach; wynik: rząd wielkości mniej danych (5 h → 78,3% wobec ~89 h → 75%). HG-DAgger (same korekty) skaluje się gorzej. — [RaC, arXiv 2509.07953](https://arxiv.org/abs/2509.07953) [PT-fragmenty]
- Inne warianty z człowiekiem w pętli: CR-DAgger (delikatne korekty delta przez interfejs podatny + polityka resztkowa z siłą) poprawia sukces polityki bazowej o 64% (wg abstraktu). — [arXiv 2506.16685](https://arxiv.org/abs/2506.16685) [ABS]; HIL-SERL: prawie 100% sukcesu po 1–2,5 h treningu RL z interwencjami. — [arXiv 2410.21845](https://arxiv.org/abs/2410.21845) [ABS]; Sirius. — [arXiv 2211.08416](https://arxiv.org/abs/2211.08416) [ABS]; Human-Robot Copilot. — [arXiv 2604.03613](https://arxiv.org/abs/2604.03613) [ABS]
- LeRobot ma gotowy przepływ HIL-SERL dla SO-100/SO-101 („train a policy with RL on a real robot in just a few hours"), ale to dokumentacja, nie pomiar. — [LeRobot HIL-SERL docs](https://huggingface.co/docs/lerobot/hilserl) [PT-fragmenty]
- Teoria: action chunking i eksploracyjne zbieranie danych (szum w demonstracjach) omijają wykładnicze narastanie błędu w różnych reżimach; mechanizmem jest stabilność w sensie teorii sterowania. — [arXiv 2507.09061](https://arxiv.org/abs/2507.09061) [ABS]
- Współtrening na danych różnorodnych nie zawsze pomaga: podwojenie zbioru zadaniami pomocniczymi – „negligible gains". — [MESA, arXiv 2611.05567](https://arxiv.org/abs/2611.05567) [PT-fragmenty]

### Wnioskowania (Inferences)
- Dla projektu (jedno ramię, jedno biurko) prawo potęgowe „więcej środowisk" jest mało użyteczne; liczy się reżim jednej sceny: 50–100 spójnych demonstracji, bez bezczynnych początków, skupionych w obszarze roboczym.
- RaC to najsilniejsza znana dźwignia oszczędności danych niezależna od pretreningu; ale wymaga teleoperacji z płynnym przejęciem – na parze leader–follower bez napędu leadera przejęcie tworzy skok pozycji (leader nie śledzi followera). Tego ograniczenia sprzętowego nie omawia żadne z czytanych źródeł.

### Luki (Gaps)
- Brak badania DAgger/RaC na SO-100/SO-101/Koch (L9).
- Brak kontrolowanego badania „umiejętność operatora × liczba demonstracji" na tanim ramieniu; wyszukiwarka nie zwróciła takiej pracy.

---

## 5. Reprezentacja akcji: chunking, ensembling, delta/absolute, joint/EE, tokenizacja, częstotliwość, wykonanie asynchroniczne

### Wniosek (Takeaway)
Najwięcej znaczą: (1) action chunking w ogóle, (2) to, CO jest celem akcji – komenda leadera, a nie wykonany stan followera – oraz czy polityka widzi różnicę komenda–wykonanie, (3) sposób łączenia chunków przy opóźnieniu; delta „chunk-wise" bije absolutne i delta „step-wise" na ramionach AgileX, ale nikt nie sprawdził tego na serwach z luzem.

### Ustalenia ze źródłami (Cited Findings)
- Chunking: 1% → 44% sukcesu (k=1 → k=100) w ACT; pomaga też BC-ConvMLP i VINN. — [ACT, arXiv 2304.13705](https://arxiv.org/abs/2304.13705) [PT-fragmenty]. Diffusion Policy: optimum horyzontu wykonania 8 kroków; sterowanie pozycyjne lepsze od prędkościowego; odporność na opóźnienie do 4 kroków, sterowanie prędkościowe bardziej wrażliwe. — [arXiv 2303.04137](https://arxiv.org/abs/2303.04137) [PT-fragmenty]
- Chunking ma koszt: lepiej oddaje zależności czasowe, gorzej reaguje na nieoczekiwane stany. — [Bidirectional Decoding, arXiv 2408.17355](https://arxiv.org/abs/2408.17355) [ABS]. SmolVLA: chunk 10–50 najlepszy; częstsze pobieranie obserwacji (co 1 lub 10 kroków) „significantly improves performance". — [arXiv 2506.01844](https://arxiv.org/abs/2506.01844) [PT-fragmenty]
- Temporal ensembling zawodzi przy opóźnieniu: przy +100 i +200 ms wstrzykniętej latencji oba warianty TE powodują oscylacje i wyzwalają zatrzymanie ochronne robota; real-time chunking (zamrożenie akcji, które i tak się wykonają + „inpainting" reszty) działa przy >300 ms i jest ~20% szybszy od wykonania synchronicznego (π0.5, H=50, Δt=20 ms, opóźnienie modelu 76–97 ms; 480 epizodów, 10 prób na komórkę). — [RTC, arXiv 2506.07339](https://arxiv.org/abs/2506.07339) [PT-fragmenty]
- Warianty: warunkowanie na prefiksie akcji już w treningu (bez kosztu we wnioskowaniu). — [Training-Time RTC, arXiv 2512.05964](https://arxiv.org/abs/2512.05964) [ABS]; VLASH. — [arXiv 2512.01031](https://arxiv.org/abs/2512.01031) [ABS]; lekka głowica korekcyjna co krok (A2C2). — [arXiv 2509.23224](https://arxiv.org/abs/2509.23224) [ABS]; RAPAC-DP: przy dużym opóźnieniu 60,0% zamiast 28,9% dla RTC (450 prób, Franka). — [arXiv 2608.15924](https://arxiv.org/abs/2608.15924) [ABS]
- Wykonanie synchroniczne na tanim ramieniu kosztuje: pauzy 0,01 s (ACT) … 0,17 s (π0.5) na chunk; skok komendy na granicy chunków maleje z danymi tylko u polityk od zera (ACT 4,6°→2,3°, DP 8,1°→1,0°), u pretrenowanych stały 1,4–2,1°; nieudana recepta LoRA ma 4,0–5,0° – ta miara ciągła odróżnia działającą receptę od niedziałającej tam, gdzie 10 prób nie odróżnia. RTC nie naprawił nieudanej recepty (1/30 vs 0/30). — [Cowling, arXiv 2610.37170](https://arxiv.org/abs/2610.37170) [PT-całość]
- CEL AKCJI na niedoskonałym sprzęcie („Mind the Gap", CoRL 2026; ramiona ARX-R5/X5, 60 Hz, bez czujników siły): E2E (klonowanie wykonanego stanu) gubi przesunięcia komendy, którymi operator wytwarza docisk – Diffusion Policy: otwarcie mikrofalówki 0/20 (E2E), 14/20 (E2C = klonowanie komendy leadera), 20/20 (EC2C = wejściem są OBA sygnały, wyjściem komenda); wycieranie (ścisły sukces) 0/20, 4/20, 13/20; π0, wtyczka na ślepo 0/20, 8/20, 16/20. Różnica komenda–wykonanie koreluje z siłą kontaktu (R² > 0,95) w warunkach quasi-statycznych. — [arXiv 2602.08776](https://arxiv.org/abs/2602.08776) [PT-fragmenty]
- Tamże: dłuższa historia propriocepcji szkodzi w zadaniach quasi-statycznych („history shortcut": polityka przewiduje następną komendę z trendu zamiast z obrazu), a pomaga, gdy trzeba wywnioskować ukrytą masę (sortowanie wg wagi). — [arXiv 2602.08776](https://arxiv.org/abs/2602.08776) [PT-fragmenty]
- Duże badanie przestrzeni akcji (ICML 2026; >13 000 prób realnych, >500 modeli, AgileX PiPER i AIRBOT, 250 demonstracji na zadanie): delta „chunk-wise" (względem stanu na początku chunku) lepsza od „step-wise" o >10 pp średnio (step-wise wzmacnia szum liniowo z horyzontem); delta konsekwentnie ≥ absolute; joint-space stabilniejsza i coraz lepsza wraz z danymi i epokami (zwłaszcza dla regresji/ACT), task-space lepiej uogólnia; horyzont wykonania 30 kroków dla delta i 60 dla absolute przy 30 Hz. — [Demystifying Action Space Design, arXiv 2602.23408](https://arxiv.org/abs/2602.23408) [PT-fragmenty]
- Zgodny wynik dla dostrajania polityk ogólnych: najlepsza konfiguracja to delta joint position + głowica liniowa + pełne dostrajanie. — [arXiv 2410.01220](https://arxiv.org/abs/2410.01220) [SNIP]
- Komendy sterownika są związane z konkretnym egzemplarzem robota: polityka przewidująca delty stanu kartezjańskiego + liniowy „Action Adapter" kalibrowany w <1 min przenosi się między egzemplarzami (szczegóły w sekcji 7). — [SPACE, arXiv 2606.24049](https://arxiv.org/abs/2606.24049) [PT-fragmenty]
- Tokenizacja: proste binowanie na wymiar i krok zawodzi dla danych o wysokiej częstotliwości; FAST kompresuje chunk transformatą kosinusową. — [FAST, arXiv 2501.09747](https://arxiv.org/abs/2501.09747) [ABS]. W dostrajaniu OpenVLA ciągłe akcje z regresją L1 + dekodowanie równoległe + chunking dają 26× większą przepustowość i lepszy sukces niż tokeny autoregresyjne; L1 ≈ dyfuzja (LIBERO-Long 90,7 vs 91,1). — [OpenVLA-OFT, arXiv 2502.19645](https://arxiv.org/abs/2502.19645) [PT-fragmenty]
- Częstotliwość: obniżenie teleoperacji z 50 Hz do 5 Hz utrudnia precyzyjne zadania (badanie z użytkownikami w ACT). — [arXiv 2304.13705](https://arxiv.org/abs/2304.13705) [PT-fragmenty]. Zbyt wolne wnioskowanie zmienia dynamikę układu względem danych: OpenVLA w 8 bitach przy 1,2 Hz traci sukces mimo tej samej trafności tokenów offline. — [OpenVLA, arXiv 2406.09246](https://arxiv.org/abs/2406.09246) [PT-fragmenty]
- Na SO-101 każde ramię ma inne przesunięcia zerowe serw; polityka musi wychodzić w znormalizowanej, wspólnej przestrzeni akcji po kalibracji. — [VLA-REPLICA, arXiv 2605.20774](https://arxiv.org/abs/2605.20774) [PT-fragmenty]

### Wnioskowania (Inferences)
- LeRobot domyślnie zapisuje `action` = pozycja leadera i `observation.state` = pozycja followera, czyli wariant E2C; wariant EC2C (dodatkowo historia komend na wejściu) jest tani do dodania i wprost adresuje luz/tarcie/latencję – ale korelacja „różnica komenda–wykonanie ↔ siła" zakłada brak martwej strefy; przy luzie przekładni serw hobbystycznych sygnał będzie zniekształcony (nikt tego nie mierzył).
- Delta liczona względem ZMIERZONEGO stanu wnosi błąd luzu do każdej komendy; delta względem POPRZEDNIEJ KOMENDY tego nie robi. Badanie ICML 2026 nie rozróżnia tych dwóch wariantów w warunkach luzu.
- Dla małych polityk (10 ms) temporal ensembling jest tani, ale jego porażka przy latencji w RTC sugeruje, że przy opóźnieniu magistrali/kamery lepsze będzie warunkowanie na prefiksie akcji w treningu.

### Luki (Gaps)
- Brak badania delta/absolute/komenda/stan na ramieniu z serwami pozycyjnymi z luzem i opóźnieniem (L10). Zapytanie arXiv API `abs:"imitation learning" AND abs:backlash` zwróciło 2 prace (AhaRobot 2503.10070; chirurgiczna 2011.06163), żadna nie jest takim badaniem.
- Brak pomiaru budżetu opóźnień end-to-end (kamera + magistrala + sieć) na SO-101 i jego wpływu na sukces (L11).

---

## 6. Polityki tylko z propriocepcji / stanu niskowymiarowego (bez kamery)

### Wniosek (Takeaway)
W imitacji z ludzkich demonstracji propriocepcja jest znana głównie jako źródło skrótu (shortcut), który psuje uogólnianie przestrzenne; polityki całkiem bez kamery istnieją prawie wyłącznie w nurcie RL sim-to-real (montaż „na ślepo", humanoidy), a nie w klonowaniu zachowań na tanich ramionach.

### Ustalenia ze źródłami (Cited Findings)
- State-free Policy: usunięcie wejścia stanu proprioceptywnego (przy względnych akcjach końcówki i dwóch szerokokątnych kamerach nadgarstkowych) podnosi średni sukces uogólnienia wysokości z 0% do 85% i poziomego z 6% do 64%; autorzy raportują też lepszą wydajność danych. — [Do You Need Proprioceptive States in Visuomotor Policies?, arXiv 2509.18644](https://arxiv.org/abs/2509.18644) [ABS]
- Kodowanie propriocepcji ma znaczenie: „a simple episode-wise relative frame" daje najlepszy kompromis wynik/odporność (warsztat ICRA 2026). — [When Absolute State Fails, arXiv 2605.13067](https://arxiv.org/abs/2605.13067) [ABS]
- Skrót przez historię stanu: patrz „Mind the Gap" w sekcji 5; RDT-1B „over-reliance on proprioceptive state over visual feedback" (nalewa do nieistniejącej miski). — [OpenVLA-OFT, arXiv 2502.19645](https://arxiv.org/abs/2502.19645) [PT-fragmenty]
- Stan niskowymiarowy w symulacji działa dobrze: Diffusion Policy ma osobne wyniki „state-based" (trening 4500 epok). — [arXiv 2303.04137](https://arxiv.org/abs/2303.04137) [PT-fragmenty]
- Polityki ślepe z RL: montaż kołek–otwór tylko z historii pozycji, prędkości stawów i własnych akcji, przy nieznanych pozach części (sim-to-real). — [Blind Precise Assembly, arXiv 2610.23849](https://arxiv.org/abs/2610.23849) [ABS]; humanoid G1 tylko z propriocepcji – „joint encoder readouts … forming a whole-body tactile channel". — [Blind Dexterity, arXiv 2608.29487](https://arxiv.org/abs/2608.29487) [ABS]; wg streszczenia wyszukiwarki kluczowe jest podanie w obserwacji poprzednio zadanych celów stawów [SNIP].
- Bez kamery, ale z sygnałem błędu śledzenia: różnica komenda–wykonanie jako tani substytut czujnika siły. — [arXiv 2602.08776](https://arxiv.org/abs/2602.08776) [PT-fragmenty]

### Wnioskowania (Inferences)
- Reżim „bez kamery" jest sensowny tylko gdy poza obiektu jest stała lub da się ją wyczuć kontaktem. Wtedy polityka MLP na (stan, historia komend) byłaby o rzędy wielkości tańsza od ACT; ale typowe demonstracje teleoperacyjne nie zawierają zachowań „szukania dotykiem", więc BC ich nie nauczy.
- Zbieżność z wynikiem projektu (c): „poprawna podpowiedź od kroku 0 szkodzi trwale" ≈ wejście proprioceptywne od początku treningu tworzy skrót; nikt nie testował podania go PÓŹNIEJ (L7).

### Luki (Gaps)
- Nie znalazłem żadnej pracy o czystym BC z ludzkich demonstracji tylko na propriocepcji na realnym ramieniu (zapytania: WebSearch „imitation learning proprioception-only policy without camera blind manipulation low-dimensional state behavior cloning real robot"; arXiv API `(abs:"behavior cloning" OR abs:"imitation learning") AND (abs:"proprioception-only" OR abs:"without vision" OR abs:"vision-free") AND cat:cs.RO` → 7 wyników, wszystkie dotykowe/RL/lokomocja).

---

## 7. Odporność na zmienioną DYNAMIKĘ (inny egzemplarz, zużyte serwa, ładunek, opóźnienie), a nie tylko na obraz

### Wniosek (Takeaway)
Są trzy mocne, świeże dowody, że polityki BC przewidujące komendy są kruche na zmianę dynamiki (inny egzemplarz, wzmocnienia regulatora, ładunek) – wszystkie na droższych ramionach (Franka, ARX); dla SO-100/SO-101/Koch istnieje tylko jakościowa obserwacja o kalibracji i jedno powtórzenie stanowiska w innym miejscu.

### Ustalenia ze źródłami (Cited Findings)
- Inny egzemplarz tego samego modelu (Franka FR3, platforma DROID, 50 demonstracji): polityka przewidująca komendy sterownika 98% na egzemplarzu z danych → 18% na nowym; polityka delt stanu kartezjańskiego + Action Adapter 84%. — [SPACE, arXiv 2606.24049](https://arxiv.org/abs/2606.24049) [PT-fragmenty]
- Wzmocnienia regulatora (20 prób): Kp × 0,5 → 25%, Kp × 1,5 → 0% (robot „over-reaches"), przy 98% w warunkach treningu; SPACE 95% / 100%. — [SPACE](https://arxiv.org/abs/2606.24049) [PT-fragmenty]
- Ładunek obiektu: pudełko 90 g → 530 g: polityka komend 0% (chwyta, nie podnosi), SPACE 92% dzięki adaptacji online. — [SPACE](https://arxiv.org/abs/2606.24049) [PT-fragmenty]
- Ładunek na ramieniu (ARX, +500 g, zadanie Microwave): E2C 18/20 → 0/10 bez dodatkowych danych; EC2C 20/20 → 8/10. — [Mind the Gap, arXiv 2602.08776](https://arxiv.org/abs/2602.08776) [PT-fragmenty]
- Opóźnienie wnioskowania 100–400 ms (sortowanie na taśmie): naive async 50/50 → 40/50 i szarpnięcie 0,75 → 1,28 m/s³; inpainting adaptowany do latencji 50/50 → 45/50, 0,75 → 0,88. — [Mind the Gap](https://arxiv.org/abs/2602.08776) [PT-fragmenty]
- SO-101, kalibracja: dodanie szumu gaussowskiego σ = 5° do parametrów kalibracji ramienia → π0.5 nie trafia końcówką w obiekty i nie kończy zadań (test wstępny, tylko jakościowo, 3 zadania). — [VLA-REPLICA, arXiv 2605.20774](https://arxiv.org/abs/2605.20774) [PT-fragmenty]
- SO-101, drugie stanowisko w innym miejscu (inny egzemplarz ramienia, kamery, lightbox; mapowanie akcji przez kalibrację): 4 polityki (ACT, SmolVLA, π0, π0.5), jedna runda, 360 prób – „generally comparable", wiele wyników w granicach rozrzutu między rundami. — [VLA-REPLICA](https://arxiv.org/abs/2605.20774) [PT-fragmenty]
- Wrażliwość na otoczenie bez zmiany robota: ta sama polityka 13/20 przed i 0/8 po reorganizacji laboratorium (te same warunki początkowe). — [Robot Learning as an Empirical Science, arXiv 2409.09491](https://arxiv.org/abs/2409.09491) [PT-fragmenty]
- Zużycie i dryf w trakcie pomiarów: „object deterioration" i przestawiona kamera jako niekontrolowane czynniki. — [ArmnetBench, arXiv 2607.24481](https://arxiv.org/abs/2607.24481) [PT-całość]
- Tanie platformy jako źródło zakłóceń: szum aktuatorów, luz, opóźnienie, drgania, ograniczona powtarzalność – wymienione jako cecha SO-101, ale bez pomiaru wpływu każdego z osobna. — [Yu i Qiu, arXiv 2606.08881](https://arxiv.org/abs/2606.08881) [PT-fragmenty]
- Teoria/offline: odporne wnioskowanie zadania w Behavior Foundation Models przy zmianie tarcia/aktuacji/szumu (minimax, dane z jednego środowiska nominalnego). — [arXiv 2605.17017](https://arxiv.org/abs/2605.17017) [ABS]
- Niesprawdzone doniesienia [SNIP]: serwa STS3215 pod obciążeniem śledzą efektywnie ~30°/s, a polityka wychodząca poza tę obwiednię „failed to move the arm in any coherent way" (ozyphus.github.io); benchmark SO-101 w symulacji odtwarza ranking 5 polityk (Spearman ρ = 1,00), ale zawyża sukces o 9–31 pp (aiweekly.co); przewodnik NVIDIA sim-to-real dla SO-101 używa 8 h realnych trajektorii do modelu luki.

### Wnioskowania (Inferences)
- Wynik SPACE (Kp × 1,5 → 0%) jest odpowiednikiem w imitacji tego, co projekt widział w symulacji: sztywne rusztowanie regulatora wokół polityki wiąże ją z dynamiką treningową. Polityka uczona „na komendach" zapamiętuje odwzorowanie komenda→ruch konkretnego egzemplarza.
- Dwie tanie klasy remediów z literatury: (a) cel = wielkość geometryczna niezależna od regulatora + mały adapter online (SPACE); (b) wejście = komenda i wykonanie jednocześnie (EC2C). Żadnego nie testowano na serwach hobbystycznych, gdzie dochodzi martwa strefa luzu i nasycenie prędkości.

### Luki (Gaps)
- Brak kontrolowanego badania degradacji polityk imitacyjnych na SO-100/SO-101/Koch przy: innym egzemplarzu, zużytych serwach, ładunku, opóźnieniu (L1). Zapytania: WebSearch „low-cost robot arm imitation learning policy robustness servo backlash latency different arm copy transfer"; WebSearch „"SO-101" OR "SO-100" imitation policy robustness "payload" OR "servo wear" OR "backlash" OR "different arm" experiment results"; WebSearch „behavior cloning policy same robot model different unit hardware variation …"; arXiv API `abs:"imitation learning" AND (abs:"servo wear" OR abs:"actuator degradation" OR abs:"worn")` → 1 wynik (nie na temat); arXiv API `(abs:"behavior cloning" OR abs:"imitation learning") AND abs:"controller gains"` → 3 wyniki (SPACE; 2604.14484; 2604.02523 – dwa ostatnie przeczytane na poziomie abstraktu, patrz dopisek A: BC lubi wzmocnienia podatne i przetłumione, sztywne wzmacniają błąd).

---

## 8. Rygor ewaluacji

### Wniosek (Takeaway)
Typowe 10–25 prób na komórkę nie rozróżnia polityk różniących się o mniej niż ~25–40 pp; strata walidacyjna nie przewiduje sukcesu na robocie (między politykami wręcz odwrotnie); najlepsze praktyki to ślepe testy A/B, stałe warunki początkowe, liczby zamiast procentów, miary etapowe i ciągłe, testy sekwencyjne.

### Ustalenia ze źródłami (Cited Findings)
- Liczby prób w pracach kanonicznych: ACT 25 (1 seed); Diffusion Policy 20; π0 10 na zadanie; OpenVLA 5–18 na warunek; OFT 10–24; RTC 10; RaC 60; LBM 50 realnych i 200 symulacyjnych; ArmnetBench ~30; VLA-REPLICA 15 na zadanie; Yu i Qiu 20; Wang 20; Cowling 40 na komórkę. — źródła jak w sekcjach 1–3.
- Ten sam checkpoint testowany dwa razy na tych samych 10 ułożeniach różni się średnio o 2,0 sukcesu na 10; wynik zmienił się w 40 ze 120 ułożeń (przy niezależnych losowaniach oczekiwano by 44); dwa bloki po 10 muszą różnić się o ~6, by różnica była odróżnialna od przypadku; komórka 40 epizodów ma przedział ok. ±15 pp. — [Cowling, arXiv 2610.37170](https://arxiv.org/abs/2610.37170) [PT-całość]
- Audyt punktacji człowieka względem nagrań: sprzeczność w 27 z 1340 epizodów (2,0%); oceniający nie był zaślepiony. — [Cowling](https://arxiv.org/abs/2610.37170) [PT-całość]. LBM: rozbieżność QA 2,31% dla sukcesu i 6,25% dla pytań rubryki. — [arXiv 2507.05331](https://arxiv.org/abs/2507.05331) [PT-fragmenty]
- Zmienność między seedami: Diffusion Policy trzykrotnie większa niż przy niezależnych losowaniach (przy 100 demonstracjach seed 1: 6/10, seed 3: 0/10 i znów 0/10); SmolVLA – seedy różnią się tym, czy ramię w ogóle rusza. — [Cowling](https://arxiv.org/abs/2610.37170) [PT-całość]
- Strata walidacyjna kontra sukces (SO-101, 82 checkpointy, 930 prób): w obrębie polityki błąd akcji na danych odłożonych koreluje z sukcesem (Spearman ρ od −0,23 do −0,88), ale nie mocniej niż sama liczba epizodów i wcale między seedami; MIĘDZY politykami ranking jest odwrócony (ρ = +0,90 przy 200 epizodach): polityka o najniższym błędzie odłożonym odniosła sukces w 3 ze 110 prób. — [arXiv 2611.00283](https://arxiv.org/abs/2611.00283) [ABS]
- Zgodnie w symulacji: Diffusion Policy na PushT – strata walidacyjna rośnie od 10 tys. do 60 tys. kroków, a sukces rośnie; ACT Transfer Cube – strata −2%, sukces +15%; wniosek „we should not use validation loss to early stop training". — [blog HF, Barannikov, 2024](https://huggingface.co/blog/m1b/validation-loss-robotics) [PT-fragmenty]. ACT w oryginale wybierał checkpoint po najniższej stracie walidacyjnej (cytat w blogu).
- „Many of the effects we observe were only measurable with larger-than-standard sample sizes and careful statistical testing … there is significant risk that many robotics papers are measuring statistical noise". — [LBM, arXiv 2507.05331](https://arxiv.org/abs/2507.05331) [PT-fragmenty]
- Zalecenia: podawać liczbę prób (nie same procenty), opis warunków początkowych i ich relacji do treningowych, czas ewaluacji, rubryki postępu zadania, ślepe przeplatane testy A/B w jednej sesji. — [Robot Learning as an Empirical Science, arXiv 2409.09491](https://arxiv.org/abs/2409.09491) [PT-fragmenty]
- Narzędzia statystyczne: test sekwencyjny do porównania dwóch polityk przy małej próbie (STEP, RSS 2025). — [arXiv 2503.10966](https://arxiv.org/abs/2503.10966) [ABS]; rozszerzenie na miary częściowe i ciągłe (SAVI, RSS 2026). — [arXiv 2603.13616](https://arxiv.org/abs/2603.13616) [ABS]; dolne ograniczenia wydajności z małej liczby prób. — [arXiv 2405.05439](https://arxiv.org/abs/2405.05439) [ABS]
- Miary bogatsze niż sukces: drabina etapów (ruszył / dotarł / niósł / dostarczył), trafność pierwszego chwytu, zgodność kolejnych chunków – „moved more steadily with data than success rates did". — [Cowling](https://arxiv.org/abs/2610.37170) [PT-całość]; wynik znormalizowany 0–3 na etap zamiast sukcesu. — [Data Scaling Laws, arXiv 2410.18647](https://arxiv.org/abs/2410.18647) [PT-fragmenty]
- Ukryte zmienne: lux nie opisuje tego, co widzi polityka (autoekspozycja). — [arXiv 2611.13810](https://arxiv.org/abs/2611.13810) [ABS]; limit czasu epizodu zamienia wolne sukcesy w porażki (9 epizodów z kulką w chwytaku). — [Cowling](https://arxiv.org/abs/2610.37170) [PT-całość]; brak limitów czasu i niezapisane pozycje początkowe. — [ArmnetBench, arXiv 2607.24481](https://arxiv.org/abs/2607.24481) [PT-całość]
- Automatyzacja: tablica zadań, która sama się resetuje i punktuje tym samym serwem co ramię (projekt, bez wyników). — [LeBox, arXiv 2612.02474](https://arxiv.org/abs/2612.02474) [ABS]

### Wnioskowania (Inferences)
- Tezy projektu powinny przewidywać efekt ≥ ~25 pp albo używać miar ciągłych/etapowych i testu sekwencyjnego; inaczej realny test na jednym ramieniu nie rozstrzygnie.
- W symulacji (setki rolloutów) da się rozstrzygać małe efekty, ale ranking sim↔real bywa zachowany przy zawyżonym poziomie [SNIP] – wnioski ilościowe wymagają ostrożności.

### Luki (Gaps)
- Brak taniego wskaźnika offline, który przewiduje sukces; kandydat (skok na granicy chunków) zmierzony tylko w trakcie rolloutów (L12).

---

## Katalog źródeł (tytuł, rok, miejsce/arXiv, URL, co czytałem, ograniczenia)

Kluczowe liczby każdego źródła są w sekcjach 1–8; tu podaję metrykę i ograniczenia.

**Tanie ramiona, benchmarki 2026**
1. *From 12 to 200 Demonstrations: How ACT, Diffusion Policy, SmolVLA and π0.5 Scale on a Low-Cost Arm* – S. Cowling, 2026, arXiv 2610.37170 – https://arxiv.org/abs/2610.37170 – [PT-całość]. Ograniczenia: jedno zadanie, jedno ramię, jeden operator; stała liczba kroków (dane splątane z ekspozycją); polityki testowane w różne dni i świetle; ocena niezaślepiona; 2–4 seedy; preprint jednego autora.
2. *Does Validation Loss Predict Real-Robot Success? …* – S. Cowling, 2026, arXiv 2611.00283 – https://arxiv.org/abs/2611.00283 – [ABS]. Te same dane co (1).
3. *Camera equalisation of an 11.5x drop in environmental illuminance …* – 2026, arXiv 2611.13810 – https://arxiv.org/abs/2611.13810 – [ABS]. 10 prób na komórkę; ekspozycja nie była zablokowana.
4. *ArmnetBench v0.1: Parallel Real-World Evaluation of Manipulation Policies on a Low-Cost Arm Farm* – Selvaraj, Uttini, Kuosmanen, 2026, arXiv 2607.24481 – https://arxiv.org/abs/2607.24481 – [PT-całość]. Ograniczenia: każde zadanie na jednej komórce; brak limitów czasu; pozycje początkowe niezapisane; jedna recepta na politykę; zużycie obiektów; przestawiona kamera na jednej komórce.
5. *VLA-REPLICA: A Low-Cost, Reproducible Benchmark for Real-World Evaluation of VLA Models* – Huang i in., 2026, arXiv 2605.20774 (wg wyszukiwarki plakat NeurIPS 2026) – https://arxiv.org/abs/2605.20774 – [PT-fragmenty]. Ograniczenia: 15 prób na zadanie; replikacja międzyośrodkowa w jednej rundzie; test kalibracji tylko jakościowy.
6. *Benchmarking Vision-Language-Action Models on SO-101: Failure and Recovery Analysis* – Yu, Qiu, 2026, arXiv 2606.08881 – https://arxiv.org/abs/2606.08881 – [PT-fragmenty]. 20 prób na parę; brak przedziałów ufności; recepty treningu nieczytane.
7. *Imitation Learning for Robot Assistance in Open Surgery: A Multi-Policy Evaluation on Suture Following* – Wang i in., 2026, arXiv 2605.28736 – https://arxiv.org/abs/2605.28736 – [PT-fragmenty]. 20 prób; kamery 10 Hz; jedno zadanie (dojazd i chwyt nici); ACT trenowany krócej niż domyślnie w LeRobot.
8. *Practice Is Not Free: Measuring the Embodied Cost of Reset-Free Robot Practice* – 2026, arXiv 2611.19979 – https://arxiv.org/abs/2611.19979 – [ABS]. 51 minut czasu robota; wyniki nieistotne statystycznie.
9. *LeBox: A Self-Resetting, Self-Scoring Task Board …* – 2026, arXiv 2612.02474 – https://arxiv.org/abs/2612.02474 – [ABS]. Tylko projekt, bez wyników.
10. *Bimanual Manipulation Within an 8 GB Budget: Zero-Copy Sensing and Quantized ACT on an Entry-Level Jetson* – 2026, arXiv 2608.03938 – https://arxiv.org/abs/2608.03938 – [ABS]. Jedno zadanie; DP „nie zbiegła" – możliwy artefakt recepty.
11. *vla.simd: Efficient CPU Inference for Language-Conditioned Manipulation* – 2026, arXiv 2609.24274 – https://arxiv.org/abs/2609.24274 – [ABS]. Wyniki sukcesu głównie z LIBERO.
12. *NeuralActuator: Neural Actuation Modeling for Robot Dynamics and External Force Perception* – RSS 2026, arXiv 2607.11734 – https://arxiv.org/abs/2607.11734 – [ABS]. Model aktuatora, nie polityka.
13. *Squint: Fast Visual Reinforcement Learning for Sim-to-Real Robotics* – RA-L 2026, arXiv 2602.21203 – https://arxiv.org/abs/2602.21203 – [ABS]. RL, nie imitacja.
14. *SmolVLA: A Vision-Language-Action Model for Affordable and Efficient Robotics* – Shukor i in., 2025, arXiv 2506.01844 – https://arxiv.org/abs/2506.01844 – [PT-fragmenty]. Ocena własna autorów; punktacja ułamkowa; liczba prób realnych nieustalona; pretrening tylko na SO-100.
15. Dokumentacja LeRobot: il_robots, act, smolvla, hardware_guide, hilserl, rtc – 2025–2026 – https://huggingface.co/docs/lerobot/ – [PT-fragmenty / całość krótkich stron]. To zalecenia praktyczne, nie pomiary.
16. *Is using a validation set useful for end-to-end learning in robotics?* – M. Barannikov, blog HF, 1 XII 2024 – https://huggingface.co/blog/m1b/validation-loss-robotics – [PT-fragmenty]. Tylko symulacja (PushT, Transfer Cube), 3 seedy.
17. *LeRobot: An Open-Source Library for End-to-End Robot Learning* – Cadene i in., ICLR 2026 (wg bibliografii źródła 1) – nieczytane; *Robot Learning: A Tutorial*, 2025, arXiv 2510.12403 – https://arxiv.org/abs/2510.12403 – [ABS].

**Polityki od zera – prace podstawowe**
18. *Learning Fine-Grained Bimanual Manipulation with Low-Cost Hardware* (ACT/ALOHA) – Zhao i in., RSS 2023, arXiv 2304.13705 – https://arxiv.org/abs/2304.13705 – [PT-fragmenty]. Realnie 1 seed, 25 prób; „low-cost" = ~20 tys. USD; enkoder ResNet-18 z ImageNet.
19. *Diffusion Policy: Visuomotor Policy Learning via Action Diffusion* – Chi i in., RSS 2023 / wersja rozszerzona (IJRR), arXiv 2303.04137 – https://arxiv.org/abs/2303.04137 – [PT-fragmenty]. 20 prób realnych; robot UR5/Franka; raportuje też „max" po checkpointach.
20. *Behavior Generation with Latent Actions* (VQ-BeT) – Lee i in., ICML 2024, arXiv 2403.03181 – https://arxiv.org/abs/2403.03181 – [PT-fragmenty]. 10 prób na zadanie; enkoder pretrenowany.
21. *Mobile ALOHA* – Fu, Zhao, Finn, 2024, arXiv 2401.02117 – https://arxiv.org/abs/2401.02117 – [ABS].
22. *ALOHA Unleashed: A Simple Recipe for Robot Dexterity* – 2024, arXiv 2410.13126 – https://arxiv.org/abs/2410.13126 – [ABS]; liczby (217 mln, ~89 h, 5345 demonstracji, 75%) wg tabeli w RaC.
23. *Much Ado About Noising: Dispelling the Myths of Generative Robotic Control* – 2025, arXiv 2512.01809 – https://arxiv.org/abs/2512.01809 – [PT-fragmenty: wstęp]. Nie czytałem sekcji eksperymentalnych.
24. *Freeze, Share, Shrink: Rethinking the Action Backbone in Diffusion Policies* – 2025, arXiv 2511.12101 – https://arxiv.org/abs/2511.12101 – [PT-fragmenty]. Tylko symulacja.
25. *Hetero-Associative Visuomotor Memory …* (HAVM) – 2026, arXiv 2611.34014 – https://arxiv.org/abs/2611.34014 – [ABS]. Tylko symulacja.
26. *Robot Utility Models* – 2024, arXiv 2409.05865 – https://arxiv.org/abs/2409.05865 – [ABS].
27. *Universal Manipulation Interface* (UMI) – 2024, arXiv 2402.10329 – https://arxiv.org/abs/2402.10329 – [ABS].

**Modele bazowe i ich dostrajanie**
28. *OpenVLA: An Open-Source Vision-Language-Action Model* – Kim i in., CoRL 2024, arXiv 2406.09246 – https://arxiv.org/abs/2406.09246 – [PT-fragmenty]. 5–18 prób na warunek.
29. *Fine-Tuning Vision-Language-Action Models: Optimizing Speed and Success* (OpenVLA-OFT) – Kim, Finn, Liang, 2025, arXiv 2502.19645 – https://arxiv.org/abs/2502.19645 – [PT-fragmenty]. 10–24 próby; wybór najlepszego checkpointu co 50 tys. kroków w LIBERO.
30. *π0: A Vision-Language-Action Flow Model for General Robot Control* – Black i in., 2024, arXiv 2410.24164 – https://arxiv.org/abs/2410.24164 – [PT-fragmenty]. 10 prób na zadanie; dane i pretrening zamknięte.
31. *π0.5* – 2025, arXiv 2504.16054 – https://arxiv.org/abs/2504.16054 – [ABS]. *FAST* – 2025, arXiv 2501.09747 – https://arxiv.org/abs/2501.09747 – [ABS]. *Knowledge Insulating VLA* – 2025, arXiv 2505.23705 – https://arxiv.org/abs/2505.23705 – [ABS].
32. *Octo* – 2024, arXiv 2405.12213 – https://arxiv.org/abs/2405.12213 – [ABS]. *GR00T N1* – 2025, arXiv 2503.14734 – https://arxiv.org/abs/2503.14734 – [ABS]. *TinyVLA* – arXiv 2409.12514 – [ABS]. *VLA-0* – arXiv 2510.13054 – [ABS].
33. *A Careful Examination of Large Behavior Models for Multitask Dexterous Manipulation* – TRI LBM Team, 2025, arXiv 2507.05331 – https://arxiv.org/abs/2507.05331 – [PT-fragmenty]. Baza jednozadaniowa ma tę samą architekturę DiT z pretrenowanym CLIP; błąd normalizacji w pretreningu (autorzy pokazują mały wpływ).
34. *Experiences from Benchmarking VLA Models for Robotic Manipulation* – 2025, arXiv 2511.11298 – https://arxiv.org/abs/2511.11298 – [ABS].
35. *MESA: An Evaluation Framework for Compositional, Semantic, and Spatial Generalization in Robotics* – 2026, arXiv 2611.05567 – https://arxiv.org/abs/2611.05567 – [PT-fragmenty]. Symulacja; dane generowane MimicGen.
36. *LIBERO-PRO* – arXiv 2510.03827 – https://arxiv.org/abs/2510.03827 – [ABS]. *LIBERO-Plus* – arXiv 2510.13626 – https://arxiv.org/abs/2510.13626 – [ABS].

**Dane, jakość, człowiek w pętli**
37. *Data Scaling Laws in Imitation Learning for Robotic Manipulation* – Lin i in., ICLR 2025, arXiv 2410.18647 – https://arxiv.org/abs/2410.18647 – [PT-fragmenty]. Tylko Diffusion Policy i dane UMI; 6 punktów na dopasowanie prawa potęgowego; 5 prób na środowisko.
38. *RaC: Robot Learning for Long-Horizon Tasks by Scaling Recovery and Correction* – 2025, arXiv 2509.07953 – https://arxiv.org/abs/2509.07953 – [PT-fragmenty]. Ramiona xArm-7 (nie tanie); porównanie z ALOHA Unleashed na innym sprzęcie.
39. *Consistency Matters* – 2024/2025, arXiv 2412.14309 – https://arxiv.org/abs/2412.14309 – [ABS]. Proste zadania, klasyczne LfD.
40. *Curating Demonstrations using Online Experience* (Demo-SCORE) – 2025, arXiv 2503.03707 – [ABS]. *Data Quality in Imitation Learning* – 2023, arXiv 2306.02437 – [ABS]. *What Matters in Learning from Offline Human Demonstrations* (robomimic) – CoRL 2021, arXiv 2108.03298 – [ABS]. *How to Train Your Robots?* – ICRA 2025, arXiv 2503.07017 – [ABS].
41. *Exploiting Policy Idling for Dexterous Manipulation* – IROS 2025 (wersja podobna), arXiv 2508.15669 – https://arxiv.org/abs/2508.15669 – [ABS].
42. *Compliant Residual DAgger* – 2025, arXiv 2506.16685 – [ABS]. *HIL-SERL* – 2024, arXiv 2410.21845 – [ABS]. *Sirius* – RSS 2023, arXiv 2211.08416 – [ABS]. *Human-Robot Copilot* – 2026, arXiv 2604.03613 – [ABS].
43. *Action Chunking and Exploratory Data Collection Yield Exponential Improvements in Behavior Cloning for Continuous Control* – 2025, arXiv 2507.09061 – https://arxiv.org/abs/2507.09061 – [ABS]. Praca teoretyczna.

**Akcje, opóźnienia, dynamika**
44. *Mind the Gap: Rethinking I/O Design for Contact-Rich Visuomotor Policy Learning* – CoRL 2026, arXiv 2602.08776 – https://arxiv.org/abs/2602.08776 – [PT-fragmenty]. Ramiona ARX (droższe, bez luzu serw hobbystycznych); 10–20 prób; semantyka różnicy komenda–wykonanie związana z konkretnym sterownikiem.
45. *Demystifying Action Space Design for Robotic Manipulation Policies* – ICML 2026 (wg wyszukiwarki), arXiv 2602.23408 – https://arxiv.org/abs/2602.23408 – [PT-fragmenty]. AgileX/AIRBOT; sterownik pozycyjny niskiego poziomu; brak warunków z luzem.
46. *SPACE: Enabling Learning from Cross-Robot Data Toward Generalist Policies* – 2026, arXiv 2606.24049 – https://arxiv.org/abs/2606.24049 – [PT-fragmenty]. Franka FR3; jedno zadanie w testach wzmocnień; 20 prób.
47. *Real-Time Execution of Action Chunking Flow Policies* (RTC) – 2025, arXiv 2506.07339 – https://arxiv.org/abs/2506.07339 – [PT-fragmenty]. Tylko polityki flow/dyfuzyjne; 10 prób na komórkę.
48. *Training-Time Action Conditioning for Efficient Real-Time Chunking* – arXiv 2512.05964 – [ABS]. *VLASH* – arXiv 2512.01031 – [ABS]. *A2C2* – arXiv 2509.23224 – [ABS]. *RAPAC-DP* – arXiv 2608.15924 – [ABS]. *Bidirectional Decoding* – arXiv 2408.17355 – [ABS].
49. *Do You Need Proprioceptive States in Visuomotor Policies?* – 2025, arXiv 2509.18644 – https://arxiv.org/abs/2509.18644 – [ABS]. Wymaga pełnej obserwacji zadania z kamer nadgarstkowych i względnych akcji EE.
50. *When Absolute State Fails* – warsztat ICRA 2026, arXiv 2605.13067 – [ABS]. *When Dynamics Shift, Robust Task Inference Wins* – arXiv 2605.17017 – [ABS]. *Blind Precise Assembly* – arXiv 2610.23849 – [ABS]. *Blind Dexterity* – arXiv 2608.29487 – [ABS]. *χ0* – arXiv 2602.09021 – [ABS].
51. *Effective Tuning Strategies for Generalist Robot Manipulation Policies* – arXiv 2410.01220 – [SNIP]. *AhaRobot* – arXiv 2503.10070 – [SNIP]. *Behavior Cloning Under PD Control: A Finite-Horizon Theory of Gain-Dependent Error Amplification* – arXiv 2604.14484 – [ABS, dopisek A]. *Tune to Learn: How Controller Gains Shape Robot Policy Learning* – arXiv 2604.02523 – [ABS, dopisek A].
54. Źródła z dopisków A–D (17 pozycji: 2604.02523, 2604.14484, 2410.01220, 2610.08183, 2601.11269, 2611.03168, 2606.25985, 2609.13984, 2411.09942, 2605.02881, 1703.09327, 2610.22977, 2610.02813, 2611.03091, 2610.20429, 2610.36420, 1810.02890) – metryka, co czytałem i ograniczenia podane przy każdej pozycji w sekcji 9.

**Ewaluacja**
52. *Robot Learning as an Empirical Science: Best Practices for Policy Evaluation* – Kress-Gazit i in., 2024, arXiv 2409.09491 – https://arxiv.org/abs/2409.09491 – [PT-fragmenty].
53. *Is Your Imitation Learning Policy Better than Mine? Policy Comparison with Near-Optimal Stopping* – RSS 2025, arXiv 2503.10966 – [ABS]. *Beyond Binary Success* – RSS 2026, arXiv 2603.13616 – [ABS]. *How Generalizable Is My Behavior Cloning Policy?* – RA-L 2024, arXiv 2405.05439 – [ABS].

---

## 9. Źródła doczytane po pierwszym zapisie (dopiski A–D)

### Dopisek A – wzmocnienia regulatora PD a klonowanie zachowań; enkoder obrazu (6 źródeł, wszystkie [ABS])

- **Tune to Learn: How Controller Gains Shape Robot Policy Learning** – 2026, arXiv 2604.02523 – https://arxiv.org/abs/2604.02523 – [ABS]. Systematyczne badanie wpływu wzmocnień regulatora pozycji na trzy elementy: (1) „behavior cloning benefits from compliant and overdamped gain regimes", (2) RL od zera działa we wszystkich reżimach przy dostrojonych hiperparametrach, (3) „sim-to-real transfer is harmed by stiff and overdamped gain regimes". Teza autorów: wzmocnienia wybierać pod „learnability", nie pod pożądaną sztywność zadania, bo efektywna sztywność wynika z interakcji polityki warunkowanej stanem i regulatora. Ograniczenie: znam tylko abstrakt (liczb, platform i liczby prób nie czytałem).
- **Behavior Cloning Under PD Control: A Finite-Horizon Theory of Gain-Dependent Error Amplification** – 2026, arXiv 2604.14484 – https://arxiv.org/abs/2604.14484 – [ABS]. Teoria: błędy akcji przechodzą przez pętlę PD w błędy pozycji; ogon prawdopodobieństwa porażki = wzmocnienie regulatora × (strata walidacyjna + luz uogólnienia), więc „validation loss alone can mis-rank gains"; ranking: podatne-przetłumione najciaśniejsze, sztywne-niedotłumione najluźniejsze; w skalarnym układzie PD wariancja błędu pozycji rośnie ze sztywnością i maleje z tłumieniem. Ograniczenie: praca teoretyczna, założenia o niezależnych błędach sub-gaussowskich.
- **Effective Tuning Strategies for Generalist Robot Manipulation Policies** – 2024, arXiv 2410.01220 – https://arxiv.org/abs/2410.01220 – [ABS] (awans z [SNIP]). 2500 rolloutów na konfigurację (symulacja); wynik dostrajania silnie zależy od przestrzeni akcji, głowicy, sygnału nadzoru i zestawu trenowanych wag; w reżimie małych danych dobrze dostrojony model ogólny „significantly outperforms the state-of-the-art imitation learning algorithms". Konkretną najlepszą konfigurację (delta joint position + głowica liniowa + pełne dostrajanie) znam tylko z wyniku wyszukiwarki.
- **Compact Robot Policies Need Fine-Grained Visual Representations** (CoRP) – 2026, arXiv 2610.08183 – https://arxiv.org/abs/2610.08183 – [ABS]. Polityka 48,9 mln parametrów (bez VLM) osiąga 97,0% na LIBERO i 75,78%/73,36% na RoboTwin 2.0, dorównując systemom 40,9–163,6× większym; przy stałym generatorze akcji: losowo inicjowany ViT-S/14 spada do 78,1%, ResNet-34 z ImageNet do 74,5%; zamrożenie enkodera kosztuje 19,8 pp; 48 tokenów na widok lepsze niż wszystkie tokeny (97,0% vs 83,2%). Ograniczenie: tylko symulacja, zadania wielozadaniowe z językiem.
- **X-Distill: Cross-Architecture Vision Distillation for Visuomotor Learning** – 2026, arXiv 2601.11269 – https://arxiv.org/abs/2601.11269 – [ABS]. ResNet-18 destylowany z zamrożonego DINOv2 na ImageNet, potem dostrajany z głowicą dyfuzyjną, „consistently outperforms policies equipped with from-scratch ResNet or fine-tuned DINOv2 encoders" na 34 benchmarkach symulacyjnych i 5 zadaniach realnych. Ograniczenie: liczb nie czytałem; destylacja to nadal koszt pretreningu (DINOv2 + ImageNet).
- **Rollout then Recycle: 3,718 Labelled Real-Robot Episodes …** – warsztat CoRL 2026, arXiv 2611.03168 – https://arxiv.org/abs/2611.03168 – [ABS]. Udostępnia wszystkie epizody ArmnetBench (600 demonstracji + 3118 rolloutów 7 polityk na 12 zadaniach SO-101; 73% rolloutów to porażki) w formacie LeRobot v3.0 – gotowy materiał do analiz offline bez własnego robota.

Znaczenie dla sekcji 5 i 7 oraz luki L8: istnieją już dwie prace (jedna empiryczna, jedna teoretyczna) mówiące, że BC najlepiej uczy się przy PODATNYCH, PRZETŁUMIONYCH wzmocnieniach, a sztywne wzmacniają błąd akcji – to zgodne z wynikiem SPACE (Kp × 1,5 → 0%) i z obserwacją projektu, że sztywne rusztowanie PD wiąże politykę z dynamiką treningową. Nadal brak: (a) pomiaru na serwach hobbystycznych z luzem, (b) pytania o MOMENT włączenia/zmiany wzmocnień w trakcie uczenia.
Znaczenie dla sporu nr 6 (enkoder od zera): CoRP i X-Distill wzmacniają stronę „pretrening wizualny jest decydujący" – ale oba w reżimie wielozadaniowym/językowym lub z uogólnianiem; dla jednej stałej sceny nadal jedynym pomiarem jest tabela Diffusion Policy (ResNet-18 od zera 0,94).

### Dopisek B – sprawdzenie luki „Koch", opóźnienia na SO-ARM101, sterowanie bilateralne, wstrzykiwanie szumu (5 źródeł [ABS] + 4 zapytania)

Sprawdzenia luk przez arXiv API (każde z jedną ponowną próbą przy braku odpowiedzi):
- `(abs:"Koch v1.1" OR abs:"Koch arm" OR abs:"Koch robot") AND cat:cs.RO` → 1 wynik (2503.14847, *Project Jenkins* – dane neuronalne małpy, nie benchmark polityk). **Wniosek: dla ramienia Koch nie znalazłem żadnego opublikowanego, policzalnego wyniku imitacji.**
- `all:"SO-ARM100" OR all:"SO-ARM101" OR all:"SO-ARM"` → 5 wyników, w tym dwie prace niżej (2609.13984, 2606.25985).
- `abs:LeRobot AND (abs:"sim-to-real" OR abs:"digital twin") AND cat:cs.RO` → 1 wynik (NeuralActuator).
- `abs:"bilateral control" AND abs:"imitation learning" AND abs:"low-cost"` → 1 wynik (2411.09942).
- Uwaga metodyczna: wcześniejsze `all:"SO-100" AND cat:cs.RO` dało 0, a `all:SO100` dało 1 – wyszukiwarka arXiv źle tokenizuje nazwy z myślnikiem, więc te zera NIE są dowodem braku prac o SO-100.

Źródła:
- **Action ControlNet: A Lightweight Delay-Aware Adapter for Smooth Asynchronous Control in VLA Models** – 2026, arXiv 2606.25985 – https://arxiv.org/abs/2606.25985 – [ABS]. Mały adapter warunkowany „executed motion suffix" przy w większości zamrożonej głowicy akcji; testy na Kinetix, Meta-World MT50 i realnym SO-ARM101; poprawia odporność na opóźnienie wnioskowania i gładkość względem bezpośredniego sklejania chunków. Ograniczenie: abstrakt bez liczb; dotyczy głowic dyfuzyjnych/flow w VLA, nie małych polityk regresyjnych. To jedyna znaleziona praca badająca opóźnienie na ramieniu klasy SO-101.
- **What Makes an Efficient VLA? Navigating Action-Head Design, Scaling, and Latency** – 2026, arXiv 2609.13984 – https://arxiv.org/abs/2609.13984 – [ABS]. Przy stałych rodzinach szkieletu (SigLIP2, Qwen2.5) o wyniku głowicy akcji decyduje INICJALIZACJA (skopiowanie ostatnich warstw szkieletu językowego), a nie architektura dekodera, funkcja straty ani budżet wnioskowania; flow matching i cięższy dekoder pomagają tylko, gdy głowica jest „misaligned"; dodatkowe przejścia wnioskowania nie dają mierzalnej korzyści. Ograniczenie: abstrakt; wniosek dotyczy VLA, nie polityk od zera.
- **ALPHA-α and Bi-ACT Are All You Need: Importance of Position and Force Information/Control for Imitation Learning … with Low-Cost System** – 2024, arXiv 2411.09942 – https://arxiv.org/abs/2411.09942 – [ABS]. Nurt japoński „bilateral control-based imitation learning": tani sprzęt z trybami pozycja/prędkość/moment, ACT rozszerzony o informację siłową z sterowania bilateralnego (leader odczuwa siłę followera), co poprawia adaptację do twardości, kształtu i masy obiektów. Ograniczenie: abstrakt bez liczb; wymaga serw ze sterowaniem momentem (nie zwykłych serw pozycyjnych).
- **MolmoAct2: Action Reasoning Models for Real-world Deployment** – 2026, arXiv 2605.02881 – https://arxiv.org/abs/2605.02881 – [ABS]. Otwarty VLA z podzbiorami danych SO100/101 filtrowanymi pod kątem jakości i otwartym tokenizerem OpenFAST; w niezależnych testach na SO-101: 18,9% (ArmnetBench, przedostatni) i 0,39 ID / 0,47 OOD (VLA-REPLICA, najlepszy OOD).
- **DART: Noise Injection for Robust Imitation Learning** – Laskey i in., CoRL 2017, arXiv 1703.09327 – https://arxiv.org/abs/1703.09327 – [ABS]. Wstrzykiwanie szumu w politykę demonstratora podczas zbierania danych wymusza pokazanie powrotów z błędów bez interakcji on-policy; poziom szumu dobierany do błędu wytrenowanej polityki; testy w MuJoCo i na robocie Toyota HSR. To „eksploracyjne zbieranie danych" z teorii 2507.09061 i tani kuzyn RaC, który nie wymaga przejmowania sterowania – ważne dla pary leader–follower bez napędu leadera.

Znaczenie dla L9: obok RaC/HG-DAgger istnieje klasa metod BEZ interwencji w locie (DART: szum w komendach podczas teleoperacji), która omija ograniczenie sprzętowe tanich ramion; nie znalazłem jej pomiaru na SO-100/SO-101.
Znaczenie dla L11: opóźnienie na SO-ARM101 badano dotąd tylko dla VLA (Action ControlNet).

### Dopisek C – spójność danych z taniego leadera, opóźniona fuzja propriocepcji, luka aktuatora w BC, akcje dyskretne (4 źródła [ABS])

- **Hardware-as-Regularization: Enhancing Data Consistency in Imitation Learning via an Adjustable Passive Compliant Leader Arm** – 2026, arXiv 2610.22977 – https://arxiv.org/abs/2610.22977 – [ABS]. Tanie pasywne ramiona leader nie mają sił przywracających, więc redundantne stawy są nieograniczone i trajektorie w przestrzeni stawów są bardzo niespójne; pasywny moduł (regulowane sprzęgło + drukowana sprężyna spiralna) ciągnie każdy staw do neutralnej postawy – odpowiednik regularyzacji L2 w przestrzeni stawów. Wynik: wyraźnie mniejsza wariancja trajektorii, spójność porównywalna z aktywną „wirtualną sprężyną", a sukces polityki np. 73,3% zamiast 36,7% na Block Stacking; spójność maleje monotonicznie ze spadkiem sztywności. Ograniczenie: abstrakt (liczby prób, polityki i ramienia nie znam). **To najmocniejszy znaleziony dowód ilościowy, że jakość/spójność demonstracji z taniego leadera podwaja sukces przy tej samej liczbie demonstracji.**
- **Register-Routed Delayed Fusion: Rewiring Shortcut-Prone Observation Fusion in Visuomotor Imitation** – 2026, arXiv 2610.02813 – https://arxiv.org/abs/2610.02813 – [ABS]. W gęstej fuzji tokenów obraz „widzi" propriocepcję od pierwszej warstwy enkodera, co pozwala kompaktowym sygnałom wcześnie zdominować reprezentację wzrokową; RRDF maskuje bezpośrednią uwagę obraz↔stan i dopuszcza wymianę dopiero później przez „register workspace". Na 5 zadaniach symulacyjnych i 3 realnych dorównuje lub przewyższa gęsty ACT; lepszy przy zmianie wyglądu i na odłożonych pozycjach; mniejsza wrażliwość obrazu na stan. Ograniczenie: abstrakt bez liczb. Uwaga: to opóźnienie fuzji w GŁĘBOKOŚCI sieci, nie w CZASIE treningu – luka L7 (harmonogram w czasie treningu) pozostaje otwarta, ale jest to najbliższy sąsiad.
- **KlaskTron-IL: A Contact-Rich Adversarial Imitation Learning Benchmark with a Validated Sim-to-Real Bridge** – 2026, arXiv 2611.03091 – https://arxiv.org/abs/2611.03091 – [ABS]. Zbiór 80 tys. kroków ludzkich demonstracji na fizycznym robocie + syntetyczne do 5 mln kroków; diagnozuje m.in. „BC's data scaling plateau"; polityka przenosi się zero-shot tylko, gdy jej komendy mieszczą się w zakresie identyfikacji modelu aktuatora (±0,2 m/s). Wg streszczenia wyszukiwarki [SNIP] zrealizowana prędkość na sprzęcie była ok. połowy symulowanej przy tej samej komendzie. Ograniczenie: inna platforma (gra Klask), abstrakt.
- **When Do Discrete Actions Make Good Continuous Controllers?** – 2026, arXiv 2610.20429 – https://arxiv.org/abs/2610.20429 – [ABS]. Porównanie regresji jednokrokowej i wielokrokowego flow dla akcji ciągłych i dyskretnych, w treningu jednozadaniowym od zera i wielozadaniowym VLA, w symulacji i na sprzęcie: nawet najprostsza kwantyzacja równymi binami „can match or even outperform continuous-action policies"; problemem dyskretnych nie jest precyzja, lecz błąd faktoryzacji rozkładu po czasie i wymiarach. Ograniczenie: abstrakt. Spór z FAST/OFT (tam proste binowanie „performs poorly" dla danych o wysokiej częstotliwości).

Znaczenie dla sekcji 4: do listy dźwigni jakości danych dochodzi mechanika leadera (spójność w przestrzeni stawów) – istotne, bo polityki w LeRobot uczą się w przestrzeni stawów, gdzie redundancja 5–6 DoF daje wiele trajektorii dla tego samego ruchu końcówki.
Znaczenie dla „Wyniki negatywne i spory": nowy spór nr 18 – **tokenizacja akcji**: „proste binowanie zawodzi" (FAST, OFT) kontra „proste binowanie dorównuje" (2610.20429).

### Dopisek D – symulacyjny bliźniak SO-101, uzupełnienia abstraktów (1 źródło [SNIP] + 4 uzupełnienia [ABS])

- **SO-101 Bench: Accessible Spatial Manipulation** – 2026, arXiv 2610.36420 – https://arxiv.org/abs/2610.36420 – [SNIP] (nie pobierałem strony; liczby z wyniku wyszukiwarki i omówień prasowych). Cyfrowy bliźniak stanowiska SO-101 w Isaac Lab; pięć systemów trenowanych bez danych realnych (cztery VLA i agent LLM) zachowuje ten sam ranking na fizycznym ramieniu (wg omówień Spearman ρ = 1,00 na 45 dopasowanych układach), ale symulacja zawyża sukces o 9–31 pp (np. 84% w symulacji vs 64% na sprzęcie); w innym eksperymencie tej pracy (GR00T tylko-real vs tylko-sim, 15 warunków) ρ = 0,74, a korelacja na poziomie epizodów tylko 0,35. Wniosek ostrożny: symulacja SO-101 nadaje się do RANKINGU, nie do poziomów bezwzględnych; nie dotyczy małych polityk od zera (nie były w zestawie).
- Octo (uzupełnienie abstraktu, arXiv 2405.12213): pretrening na 800 tys. trajektorii Open X-Embodiment; dostrajanie do nowych wejść i przestrzeni akcji „within a few hours on standard consumer GPUs”; 9 platform. W testach π0 i OpenVLA dostrojony Octo przegrywa z Diffusion Policy/ACT od zera na zadaniach wąskich (sekcja 3).
- GR00T N1 (uzupełnienie abstraktu, arXiv 2503.14734): mieszanka trajektorii realnych, wideo ludzi i danych syntetycznych; „outperforms the state-of-the-art imitation learning baselines on standard simulation benchmarks”; na humanoidzie GR-1 „high data efficiency” – bez liczb w abstrakcie. Niezależnie na SO-101: GR00T N1.7 29,4% (ArmnetBench), 0,42 (VLA-REPLICA).
- Robot Utility Models (uzupełnienie abstraktu, arXiv 2409.05865): pięć polityk zero-shot, średnio 90% w nowych środowiskach na tanim robocie Stretch; lekcja autorów: „importance of training data over training algorithm and policy class”, potrzeba „diverse yet high-quality demonstrations”, ponawianie prób z zewnętrznym weryfikatorem mLLM.
- HG-DAgger (arXiv 1810.02890, [ABS]): w klasycznym DAgger ekspert etykietuje bez pełnej kontroli nad układem, co przy człowieku „is likely to degrade the quality of the collected labels due to perceived actuator lag”; HG-DAgger oddaje człowiekowi pełną kontrolę w chwili interwencji. Testy: jazda autonomiczna (symulacja i real). Uwaga dla tanich ramion: odczuwalne opóźnienie aktuatora jest tu nazwane wprost jako źródło złych etykiet.

---

## Słowa kluczowe i nazwy zjawisk

Te same zjawiska mają różne nazwy w różnych społecznościach; lista do dalszych wyszukiwań.

- Polityki: `action chunking`, `ACT`, `Diffusion Policy`, `flow matching policy`, `VQ-BeT`, `regression control policy (RCP)` vs `generative control policy (GCP)`, `Minimal Iterative Policy (MIP)`, `specialist` / `single-task policy` / `tabula rasa policy` (= od zera) vs `generalist` / `LBM (Large Behavior Model)` / `VLA` / `robot foundation model`; `action expert`, `expert-only fine-tuning`, `LoRA`, `PEFT`, `knowledge insulation`.
- Błąd narastający: `compounding errors`, `covariate shift`, `distribution shift`, `closed-loop vs open-loop`, `manifold adherence`, w teorii sterowania: `incremental stability`, `gain-dependent error amplification`.
- Bezruch polityki: `initiation failure`, `policy idling`, `idle actions`, `pausing`, `freezing`, `failure to start`, `no-op filtering`, `idle lead-in trimming`.
- Skróty: `shortcut learning`, `causal confusion`, `copycat problem`, `history shortcut`, `proprioceptive overfitting`, `state-free policy`, `vision–proprioception imbalance`, `spurious correlations`.
- Cel akcji i sprzęt: `leader–follower teleoperation`, `command cloning (E2C)` vs `execution cloning (E2E)`, `dual-state conditioning (EC2C)`, `command–execution mismatch` / `intent–execution mismatch` / `tracking error as force proxy`, `virtual equilibrium`, `sensorless force estimation`, `bilateral control` (Bi-ACT – nurt japoński), `control command policy` vs `state delta policy`, `action adapter`.
- Przestrzeń akcji: `absolute vs delta (relative) actions`, `chunk-wise delta` vs `step-wise delta`, `joint-space` vs `task-space` / `end-effector`, `relative trajectory` (UMI), `episode-wise relative frame`, `action tokenization`, `FAST`, `residual VQ`.
- Opóźnienia: `inference delay`, `latency matching`, `asynchronous inference`, `real-time chunking (RTC)`, `inpainting`, `prefix conditioning`, `temporal ensembling`, `execution horizon`, `receding horizon control`, `pending-action compensation`, `action supply vs feedback frequency`.
- Dynamika: `unit-to-unit variation`, `hardware instance`, `cross-site reproducibility`, `controller gains`, `payload shift`, `system-dynamics shift`, `actuator model`, `backlash`, `hysteresis`, `stiction`, `sim-to-real gap`, `dynamics randomization`, `embodiment uncertainty`.
- Dane: `data scaling law`, `power law`, `environment–object pairs`, `demonstration consistency`, `data curation`, `demonstration quality`, `operator skill`, `multimodality`, `co-training`, `recovery and correction data`, `HG-DAgger`, `interactive imitation learning`, `human-in-the-loop`, `intervention`, `shared autonomy`, `exploratory data collection` / `noise injection` (DART).
- Ewaluacja: `blind A/B testing`, `initial conditions`, `task completion rubric`, `staged outcome`, `Wilson interval`, `sequential testing` / `anytime-valid inference (SAVI)`, `STEP`, `seed variance`, `re-test variability`, `scoring audit`, `validation loss vs success rate`, `hold-out action error`, `chunk jump` / `chunk-to-chunk agreement`.
- Uczenie w czasie (łącznik z wynikami projektu): `critical learning periods`, `loss of plasticity`, `curriculum onset`, `scaffold`, `residual policy learning`, `warm start`.

---

## Wyniki negatywne i spory

1. **Kto wygrywa na tanim ramieniu – spór o oś danych.** Cowling: ACT od zera ≥ π0.5 od 100 demonstracji (93% vs 75%, p = 0,07). ArmnetBench (50 demonstracji), VLA-REPLICA (50), Yu i Qiu (100), Wang (160): VLA wygrywają średnio, ACT bywa ostatni lub przedostatni (19,2%; 0,21; 33,75%; 50%). Nie jest to czysta sprzeczność: różnią się zadania (wieloobiektowe, językowe, dwuręczne), recepty i liczba prób; ale Wang (160 demonstracji, ACT najsłabszy) i Yu–Qiu (100 demonstracji) pokazują, że próg „≥100 demonstracji → ACT wystarczy" NIE jest ogólny. — [2610.37170](https://arxiv.org/abs/2610.37170), [2607.24481](https://arxiv.org/abs/2607.24481), [2605.20774](https://arxiv.org/abs/2605.20774), [2606.08881](https://arxiv.org/abs/2606.08881), [2605.28736](https://arxiv.org/abs/2605.28736)
2. **SmolVLA nie powtarza się niezależnie.** Własny wynik 78,3% > π0 61,7% > ACT 48,3%; niezależnie: ostatnia w ArmnetBench (15,0%), ≈ ACT u Yu–Qiu (32,5% vs 33,75%), w 47% epizodów nie rusza u Cowlinga, 0,29 w VLA-REPLICA. — [2506.01844](https://arxiv.org/abs/2506.01844) vs źródła z p. 1
3. **LoRA „dorównuje pełnemu dostrajaniu" – nie zawsze.** OpenVLA: 68,2% vs 69,7%. π0.5 na SO-101: LoRA 4/110 vs expert-only 130/200. DINOv2 w Diffusion Policy: LoRA 0,72 vs 0,90. — [2406.09246](https://arxiv.org/abs/2406.09246), [2610.37170](https://arxiv.org/abs/2610.37170), [2410.18647](https://arxiv.org/abs/2410.18647)
4. **Diffusion Policy poza pracą źródłową jest krucha.** 0/10 po 200 tys. kroków (Jetson/SO-101); 106/110 epizodów bez ruchu na nieprzyciętych danych; największa zmienność między seedami; najwolniejsza (27,8 s vs 6,6 s π0); 1,1% w wielozadaniowej symulacji MESA. Ale: druga na zadaniach dwuręcznych ArmnetBench i najlepsza w 2 z 12 zadań. — [2608.03938](https://arxiv.org/abs/2608.03938), [2610.37170](https://arxiv.org/abs/2610.37170), [2605.28736](https://arxiv.org/abs/2605.28736), [2611.05567](https://arxiv.org/abs/2611.05567), [2607.24481](https://arxiv.org/abs/2607.24481)
5. **Po co dyfuzja?** Teza „bo modeluje multimodalność" (Diffusion Policy) kontra „multi-modality … do not explain GCPs' performance; regresja z dobrą architekturą jest konkurencyjna" (Much Ado) i „L1 ≈ dyfuzja" (OFT); przeciwnie SmolVLA: flow matching 80,25 vs regresja L1 75,25 na LIBERO. — [2303.04137](https://arxiv.org/abs/2303.04137), [2512.01809](https://arxiv.org/abs/2512.01809), [2502.19645](https://arxiv.org/abs/2502.19645), [2506.01844](https://arxiv.org/abs/2506.01844)
6. **Pretrenowany enkoder obrazu: konieczny czy nie?** Diffusion Policy: ResNet-18 od zera najlepszy lub równy (0,94 vs 0,92), zamrożone pretrenowane słabe. Data Scaling Laws: ViT-L od zera 0,03, pretrening + pełne dostrajanie konieczne. Różnica: rozmiar/architektura enkodera (ResNet-18 vs ViT-L) i cel (jedna scena vs nowe środowiska). — [2303.04137](https://arxiv.org/abs/2303.04137), [2410.18647](https://arxiv.org/abs/2410.18647)
7. **Większa głowica akcji nie pomaga.** U-Net large gorszy od base; MLP 5 mln ≈ U-Net 244 mln. — [2410.18647](https://arxiv.org/abs/2410.18647), [2511.12101](https://arxiv.org/abs/2511.12101)
8. **Stan proprioceptywny: pomoc czy szkoda?** Standard: wejście obowiązkowe. State-free Policy: usunięcie daje 0% → 85%. „Mind the Gap": krótka historia komend+wykonania pomaga, długa szkodzi w zadaniach quasi-statycznych. — [2509.18644](https://arxiv.org/abs/2509.18644), [2602.08776](https://arxiv.org/abs/2602.08776)
9. **Temporal ensembling.** +3,3 pp w ACT; szkodzi VINN; przy +100 ms latencji wywołuje oscylacje i zatrzymanie ochronne. — [2304.13705](https://arxiv.org/abs/2304.13705), [2506.07339](https://arxiv.org/abs/2506.07339)
10. **Wykonanie asynchroniczne nie jest darmowe.** SmolVLA async: szybciej o 30%, ale sukces 73,3% vs 78,3%; RTC nie naprawia źle dostrojonej polityki (1/30 vs 0/30). — [2506.01844](https://arxiv.org/abs/2506.01844), [2610.37170](https://arxiv.org/abs/2610.37170)
11. **Strata walidacyjna nie wybiera checkpointu ani polityki.** ACT (oryginał) wybierał po stracie; blog HF i 2611.00283 pokazują brak lub odwrotną zależność. — [blog HF](https://huggingface.co/blog/m1b/validation-loss-robotics), [2611.00283](https://arxiv.org/abs/2611.00283)
12. **Benchmarki symulacyjne są nasycone i zawyżone.** LIBERO >90% → 0,0% (LIBERO-PRO), 95% → <30% (LIBERO-Plus). — [2510.03827](https://arxiv.org/abs/2510.03827), [2510.13626](https://arxiv.org/abs/2510.13626)
13. **„Wiele prac mierzy szum".** Ostrzeżenie TRI; potwierdzenie na SO-101: bloki po 10 prób różnią się o 2 przy tym samym checkpoincie. — [2507.05331](https://arxiv.org/abs/2507.05331), [2610.37170](https://arxiv.org/abs/2610.37170)
14. **Dostrojony model bazowy bywa gorszy od polityki od zera.** OpenVLA i Octo przegrywają z ACT/DP w testach π0; dostrojony LBM przegrywa w 1/16 zadań symulacyjnych i „nie rusza" w 89/200 prób jednego zadania. — [2410.24164](https://arxiv.org/abs/2410.24164), [2507.05331](https://arxiv.org/abs/2507.05331)
15. **Więcej różnorodnych danych pomocniczych nie pomaga automatycznie.** — [2611.05567](https://arxiv.org/abs/2611.05567)
16. **Rekomendacja LeRobot „50 epizodów" kontra pomiar.** Na jednym zadaniu ACT przy 50 demonstracjach ma 45% (31–60%), a 93% dopiero przy 100; „25 epizodów nie wystarcza" dla SmolVLA zgadza się z 10% przy 25. — [LeRobot docs](https://huggingface.co/docs/lerobot/il_robots), [2610.37170](https://arxiv.org/abs/2610.37170)
17. **Polityka komend nie przenosi się na drugi egzemplarz tego samego robota** (98% → 18%) – wynik negatywny dla zwyczajowego założenia „ten sam model robota = te same dane". — [2606.24049](https://arxiv.org/abs/2606.24049)
18. **Tokenizacja akcji.** „Proste binowanie na wymiar i krok zawodzi dla danych o wysokiej częstotliwości” (FAST; OFT: ciągłe L1 lepsze od tokenów) kontra „even the most naive, uniform-bin quantization, can match or even outperform continuous-action policies” (problemem jest błąd faktoryzacji, nie precyzja). — [2501.09747](https://arxiv.org/abs/2501.09747), [2502.19645](https://arxiv.org/abs/2502.19645), [2610.20429](https://arxiv.org/abs/2610.20429)
19. **Sztywny regulator pomaga czy szkodzi?** Intuicja inżynierska: sztywne śledzenie = dokładność. Wyniki: BC uczy się najlepiej przy wzmocnieniach podatnych i przetłumionych; sztywne wzmacniają błąd akcji; polityka komend załamuje się przy Kp × 1,5 (0%). Jednocześnie sim-to-real cierpi przy „stiff and overdamped”. — [2604.02523](https://arxiv.org/abs/2604.02523), [2604.14484](https://arxiv.org/abs/2604.14484), [2606.24049](https://arxiv.org/abs/2606.24049)
20. **Symulacja SO-101: ranking tak, poziomy nie.** Ranking polityk zachowany (ρ = 1,00 wg omówień), ale sukces zawyżony o 9–31 pp, a korelacja epizodowa 0,35. — [2610.36420](https://arxiv.org/abs/2610.36420) [SNIP]
21. **Głowica akcji w VLA: architektura czy inicjalizacja?** Flow matching i cięższy dekoder pomagają tylko przy źle zainicjowanej głowicy; dodatkowe kroki wnioskowania nic nie dają. — [2609.13984](https://arxiv.org/abs/2609.13984) [ABS]
22. **Spójność demonstracji waży tyle, co ich liczba.** Pasywny podatny leader: 73,3% zamiast 36,7% przy tych samych warunkach; skupienie demonstracji w mniejszym obszarze: 8/20 → 10/10; zbyt wczesne dodawanie zmienności szkodzi (zalecenie LeRobot). — [2610.22977](https://arxiv.org/abs/2610.22977) [ABS], [2611.19979](https://arxiv.org/abs/2611.19979) [ABS], [LeRobot docs](https://huggingface.co/docs/lerobot/il_robots)

---

## Luki i kandydaci na tezy

Dla każdej luki: rozumowanie, zapytania użyte do sprawdzenia, jednozdaniowy pomysł taniego falsyfikowalnego testu (NIE wykonany).

**L1. Brak pomiaru degradacji polityk imitacyjnych pod zmianą dynamiki na ramionach z serwami hobbystycznymi.**
Rozumowanie: SPACE (Franka) i „Mind the Gap" (ARX) pokazują załamanie 98%→18% (inny egzemplarz), →0% (Kp × 1,5; +440 g obiektu; +500 g na ramieniu). Na SO-101 jest tylko jakościowy test szumu kalibracji i jednorundowa replikacja stanowiska; ArmnetBench wprost zostawia pytanie otwarte. Serwa hobbystyczne dodają luz, tarcie statyczne, nasycenie prędkości i starzenie – czynniki nieobecne w tamtych pracach. Dwie prace o wzmocnieniach PD (2604.02523, 2604.14484) przewidują kierunek efektu (sztywniej = gorzej dla BC), ale nie mierzą przeniesienia między egzemplarzami. Symulacja SO-101 zachowuje ranking polityk, lecz zawyża poziomy (2610.36420 [SNIP]) – test symulacyjny rozstrzyga więc kolejność metod, nie wielkość spadku na sprzęcie.
Zapytania: WebSearch „low-cost robot arm imitation learning policy robustness servo backlash latency different arm copy transfer"; „"SO-101" OR "SO-100" imitation policy robustness "payload" OR "servo wear" OR "backlash" OR "different arm" experiment results"; „behavior cloning policy same robot model different unit hardware variation "robot-to-robot" OR "inter-robot" OR "unit-to-unit" transfer degradation imitation learning"; „imitation learning policy robustness dynamics shift payload actuator latency behavior cloning real robot study 2025 arXiv"; arXiv API `all:"SO-101" AND cat:cs.RO` (31 prac przejrzanych po tytułach), `abs:"imitation learning" AND abs:backlash` (2), `abs:"imitation learning" AND (abs:"servo wear" OR abs:"actuator degradation" OR abs:"worn")` (1, nie na temat).
Test: w symulatorze z parametrami serw z własnej identyfikacji wytrenować małą politykę BC na dynamice nominalnej i zmierzyć sukces przy Kp × {0,5; 1,5}, luzie × {0; 2}, opóźnieniu +{1; 3} kroków, ładunku +{0; 50%} – teza obalona, jeśli spadek jest < 10 pp w każdym warunku.

**L2. Cel i wejście akcji przy luzie: komenda leadera, stan followera, czy oba (EC2C)?**
Rozumowanie: EC2C daje duże zyski na ARX (np. 8/20 → 16/20; 0/10 → 8/10 pod ładunkiem), ale jego uzasadnienie (różnica komenda–wykonanie ∝ siła) zakłada brak martwej strefy; przy luzie przekładni różnica zawiera histerezę. Nie wiadomo, czy EC2C nadal pomaga, czy uczy się artefaktu konkretnego egzemplarza (i wtedy gorzej się przenosi).
Zapytania: jak w L1 oraz WebSearch wyniki dla „Mind the Gap"; arXiv API `abs:"imitation learning" AND abs:backlash`.
Test: w symulacji z modelem luzu porównać E2C i EC2C trenowane na luzie b i testowane na luzie 0 oraz 2b – teza „EC2C jest odporniejsze" obalona, jeśli EC2C traci więcej niż E2C przy zmianie luzu.

**L3. Krzywa danych przy wyrównanej ekspozycji treningowej.**
Rozumowanie: jedyna krzywa z przedziałami ufności (Cowling) ma stałą liczbę kroków; nie wiadomo, czy plateau π0.5 (~70%) i ACT (~90%) to sufit, czy niedotrenowanie; od tego zależy odpowiedź „kto wygrywa przy 100–200 demonstracjach".
Zapytania: lektura sekcji 5 i 8.2 źródła; arXiv API `all:"SO-101" AND cat:cs.RO` (brak pracy następczej o stałej liczbie przejść poza 2611.00283).
Test: w symulacji wytrenować tę samą małą politykę dla 25/50/100/200 demonstracji raz przy stałej liczbie kroków, raz przy stałej liczbie przejść po danych – teza „plateau przy stałych krokach to artefakt" obalona, jeśli obie krzywe pokrywają się w granicach błędu.

**L4. Nikt nie liczy pełnego kosztu (energia, pamięć, pretrening) w porównaniu od zera kontra VLA.**
Rozumowanie: raportowane są sukcesy przy tej samej liczbie demonstracji, nie przy tym samym budżecie; pretrening (21,5 tys. A100-godzin; ~30 tys. GPU-godzin; 10 000 h danych) jest pomijany; brak jakichkolwiek kWh.
Zapytania: WebSearch „imitation learning training energy consumption kWh robot policy ACT diffusion VLA carbon footprint compute accounting"; „ACT policy trained on CPU laptop without GPU training time small imitation learning policy energy consumption compute cost comparison VLA" – brak liczb.
Test: dla jednego zadania policzyć z logów (czas × moc karty) energię do osiągnięcia ustalonego progu sukcesu dla ACT od zera i dla dostrojenia małego VLA, z i bez doliczenia pretreningu podzielonego przez N zadań – teza „ACT jest ≥100× tańszy energetycznie przy ≥100 demonstracjach" obalona, jeśli stosunek jest < 100.

**L5. Enkoder obrazu naprawdę od zera na tanim ramieniu.**
Rozumowanie: sprzeczne wyniki (ResNet-18 od zera 0,94 w DP; ViT-L od zera 0,03 w Data Scaling Laws); ACT w LeRobot zawsze startuje z ImageNet, więc „od zera" w benchmarkach SO-101 jest pseudo-od-zera wg reguły projektu; brak ablacji przy 50–200 demonstracjach.
Zapytania: WebSearch „ACT diffusion policy vision encoder trained from scratch without ImageNet pretraining low-data real robot ablation pretrained visual representation necessary" – brak ablacji dla ACT.
Test: w symulacji z renderowanym obrazem porównać mały CNN od zera (GroupNorm, losowe kadrowanie) z ResNet-18 z ImageNet przy 50/100/200 demonstracjach, w rozkładzie i po zmianie tła – teza „od zera dorównuje w rozkładzie przy ≥100, a przegrywa po zmianie tła" obalona, jeśli przegrywa już w rozkładzie o > 10 pp.

**L6. Reżim bez kamery (propriocepcja + historia komend) w imitacji.**
Rozumowanie: nie ma ani jednej pracy BC z ludzkich demonstracji tylko na propriocepcji na realnym ramieniu; nurt RL pokazuje, że stawy są czujnikiem kontaktu; „Mind the Gap" pokazuje, że błąd śledzenia niesie informację o sile i masie. Dla zadań ze stałą pozą obiektu byłby to najtańszy możliwy reżim (MLP, CPU, minuty).
Zapytania: WebSearch „imitation learning proprioception-only policy without camera "blind" manipulation low-dimensional state behavior cloning real robot"; arXiv API `(abs:"behavior cloning" OR abs:"imitation learning") AND (abs:"proprioception-only" OR abs:"without vision" OR abs:"vision-free") AND cat:cs.RO` (7, żadna na temat).
Test: w symulacji zadanie ze stałą pozą celu i losową masą/tarciem: MLP na (stan, k ostatnich komend) kontra ten sam MLP bez historii komend – teza „historia komend daje odporność na zmianę dynamiki" obalona, jeśli różnica poza zakresem treningowym jest < 5 pp.

**L7. Moment wprowadzenia „podpowiedzi" (propriocepcja, rusztowanie regulatora) w treningu imitacyjnym – okresy krytyczne.**
Rozumowanie: wyniki projektu (rusztowanie PD od początku szkodzi poza zakresem fizyki; podpowiedź podana późno pomaga) mają w literaturze imitacji tylko pośrednie odpowiedniki: skrót proprioceptywny (State-free), skrót historii, izolowanie gradientów (knowledge insulation), różnica LoRA/expert-only. Najbliższy sąsiad: Register-Routed Delayed Fusion (2610.02813) opóźnia fuzję stanu z obrazem w GŁĘBOKOŚCI sieci i zyskuje na odłożonych pozycjach. Nikt nie badał harmonogramu włączania wejścia stanu lub rusztowania w CZASIE treningu BC.
Zapytania: WebSearch „"critical learning periods" OR "critical period" robot policy learning imitation OR reinforcement early training prior shortcut permanent deficit" (wyniki: Achille i in. o sieciach głębokich; okres wrażliwy na start curriculum w PPO na ramieniu w symulacji; nic o imitacji); WebSearch „residual policy on top of PD controller behavior cloning generalization out-of-distribution dynamics hurts OR degrades "residual" imitation learning study" (literatura przedstawia residua jako remedium, brak dowodu szkody).
Test: w symulacji BC z obrazem (lub cechami wizualnymi) i stanem: wejście stanu (a) od kroku 0, (b) włączone po X% treningu, (c) nigdy – teza „(b) uogólnia przestrzennie lepiej niż (a) i nie gorzej niż (c) w rozkładzie" obalona, jeśli (b) ≤ (a) poza rozkładem.

**L8. Wzmocnienia regulatora niskiego poziomu jako hiperparametr uczenia i źródło kruchości.**
Rozumowanie: SPACE pokazuje skrajną wrażliwość na Kp po treningu; istnieją dwie świeże prace o wpływie wzmocnień na uczenie polityk (2604.02523: BC korzysta z reżimu podatnego i przetłumionego, a sim-to-real cierpi przy sztywnym i przetłumionym; 2604.14484: teoria – wariancja błędu pozycji rośnie ze sztywnością, strata walidacyjna źle szereguje wzmocnienia; obie znam z abstraktów). Żadna nie bada serw z luzem ani tego, czy politykę da się uodpornić przez zmienność wzmocnień w danych. Dla serw STS3215 wzmocnienia PID są ustawialne i różnią się między egzemplarzami/po zużyciu.
Zapytania: arXiv API `(abs:"behavior cloning" OR abs:"imitation learning") AND abs:"controller gains"` (3 wyniki).
Test: w symulacji trenować BC przy losowanym Kp ∈ [0,5; 1,5] × nominalne kontra stałe Kp i testować na Kp spoza zakresu – teza „randomizacja wzmocnień w danych usuwa kruchość bez straty w nominalnych" obalona, jeśli strata nominalna > 5 pp lub brak zysku poza zakresem.

**L9. Dane „powrót i korekta" (RaC / HG-DAgger) na tanim ramieniu przy stałym budżecie danych.**
Rozumowanie: RaC daje ~10× oszczędność na xArm; na SO-101 brak pomiaru; para leader–follower bez napędu leadera utrudnia płynne przejęcie sterowania (skok pozycji) – możliwe, że zysk znika albo wymaga innego protokołu (np. wstrzymanie i ręczne dosunięcie leadera). Alternatywa bez przejmowania sterowania: szum wstrzykiwany w komendy podczas teleoperacji (DART, 1703.09327) – także niezmierzona na tych ramionach. HG-DAgger wprost wskazuje „perceived actuator lag” jako źródło złych etykiet człowieka.
Zapytania: WebSearch „DAgger human-in-the-loop corrections SO-100 OR SO-101 OR "low-cost arm" LeRobot interventions data efficiency arXiv 2026" (brak pracy na tych platformach).
Test: w symulacji z zaszumionym ekspertem skryptowym porównać, przy tej samej liczbie klatek, (a) same pełne demonstracje, (b) 50% pełnych + segmenty korekty, (c) 50% pełnych + powrót-potem-korekta – teza „(c) > (a) o ≥ 15 pp" obalona, jeśli różnica mniejsza.

**L10. Delta względem zmierzonego stanu czy względem poprzedniej komendy – przy luzie.**
Rozumowanie: badanie ICML 2026 pokazuje delta chunk-wise > absolute na ramionach bez istotnego luzu; LeRobot dla SO-101 domyślnie używa absolutnych celów stawów; przy luzie odniesienie do zmierzonego stanu dodaje błąd martwej strefy do każdej komendy.
Zapytania: WebSearch „action space design imitation learning absolute vs delta joint vs end-effector empirical study arXiv 2025 2026"; arXiv API `abs:"imitation learning" AND abs:backlash`.
Test: w symulacji z luzem porównać trzy parametryzacje (absolute; delta od zmierzonego stanu; delta od ostatniej komendy) dla tej samej polityki – teza „delta od komendy ≥ pozostałe przy luzie > 0" obalona, jeśli absolute wygrywa.

**L11. Budżet opóźnień na tanim ramieniu i wybór metody łączenia chunków dla polityk regresyjnych.**
Rozumowanie: prace o RTC dotyczą opóźnienia wnioskowania dużych modeli i polityk flow; ACT ma 10 ms, więc dominują kamera, magistrala i ewentualnie sieć; temporal ensembling zawodzi przy +100 ms; warunkowanie na prefiksie w treningu nie było testowane dla polityk regresyjnych na serwach hobbystycznych.
Zapytania: jak w L1; lektura RTC, Training-Time RTC, RAPAC-DP (abstrakty).
Test: w symulacji wstrzyknąć opóźnienie obserwacji i akcji 0–5 kroków i porównać (a) wykonanie synchroniczne, (b) temporal ensembling, (c) trening z prefiksem akcji – teza „(c) utrzymuje sukces przy opóźnieniu 3 kroków, (b) nie" obalona, jeśli (b) ≥ (c).

**L12. Tani wskaźnik offline zamiast straty walidacyjnej.**
Rozumowanie: strata walidacyjna nie przewiduje sukcesu; u Cowlinga skok komendy na granicy chunków (mierzony w rolloutach) odróżniał działającą receptę od niedziałającej przy każdym budżecie danych. Nie sprawdzono, czy analogiczna miara liczona offline (niezgodność nakładających się chunków przewidzianych z kolejnych klatek demonstracji odłożonych) też to robi.
Zapytania: lektura 2610.37170 i abstraktu 2611.00283; WebSearch wyniki o „validation loss".
Test: na zbiorze checkpointów ze znanym sukcesem w symulacji policzyć korelację rangową sukcesu z (a) błędem akcji na danych odłożonych, (b) niezgodnością nakładających się chunków – teza „(b) koreluje silniej niż (a)" obalona, jeśli |ρ_b| ≤ |ρ_a|.

**L13. Bezczynny początek demonstracji: zależność od stosunku czasu bezruchu do horyzontu predykcji.**
Rozumowanie: hipoteza Cowlinga tłumaczy 3 z 4 polityk; test interwencyjny wykonano tylko dla Diffusion Policy; dla SmolVLA i ACT brak; nie ma krzywej dawka–odpowiedź.
Zapytania: lektura 2610.37170, abstrakt 2508.15669.
Test: w symulacji doklejać do demonstracji bezruch o długości 0; 0,5; 1; 2 × horyzont predykcji i mierzyć odsetek epizodów bez startu – teza „próg leży przy bezruchu ≈ horyzontowi" obalona, jeśli odsetek rośnie liniowo bez progu albo nie zależy od horyzontu.
