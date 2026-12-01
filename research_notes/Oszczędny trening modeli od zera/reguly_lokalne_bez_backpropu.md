# Reguły uczenia bez globalnej propagacji wstecznej (i bez BPTT): realny koszt i skalowanie względem backpropu (stan: grudzień 2026)

Uwagi o wiarygodności ekstrakcji (dotyczą całych notatek):
- Liczby pochodzą ze stron źródeł pierwotnych (arXiv HTML / ar5iv / PMC / PLOS), odczytanych automatycznie; nie widziałem surowych tabel PDF. Tam, gdzie dwie niezależne prace podają tę samą liczbę (np. PCX ↔ ePC ↔ „Deeper PCN”), zgodność potwierdzona.
- Render HTML arXiv potrafi podwajać cyfry („55 seeds” = 5, „1010×” = prawdopodobnie 10×). Miejsca podejrzane są oznaczone **[artefakt?]**.
- „(wyciąg)” = liczba znana tylko z fragmentu wyników wyszukiwarki wskazującego na dane źródło, niezweryfikowana w pełnym tekście.
- „BP” = backprop end-to-end. Skróty: PC = predictive coding, EP = equilibrium propagation, FF = Forward-Forward, DFA = direct feedback alignment, FG = forward gradient, ZO = zeroth-order.

## 1. Predictive coding: ile iteracji T, iPC, skalowanie w głąb, biblioteki, czas ścienny i dokładność vs backprop

### Takeaway
Standardowy PC dorównuje BP tylko w płytkich sieciach (do ~5–7 warstw, VGG-5/7 na CIFAR-10/100/Tiny ImageNet) przy T ≈ 4–24 iteracji i 3–7× dłuższej epoce; w ResNet-18 załamuje się (CIFAR-10: 43–70% vs 93% BP). Prace 2025 odzyskują parytet w ResNet-18 (ePC, „spiking precision”), ale kosztem lokalności (ePC używa backpropu do relaksacji) lub przy T ≈ głębokość i 2.7–8× wolniejszej epoce; nikt nie pokazał zmierzonej przewagi obliczeniowej PC nad BP na GPU.

### Cited Findings
**Dokładność i załamanie z głębokością (PCX, ICLR 2025)**
- VGG-5: CIFAR-10 PC (centered nudging) 89.47±0.13 vs BP-SE 89.43±0.12; CIFAR-100 top-1 67.19±0.24 vs 66.28±0.23; Tiny ImageNet top-1 46.40±0.1 (negative nudging) vs BP 44.90±0.2 — [PCX, Tab. 1](https://arxiv.org/html/2407.01163v2)
- VGG-7: CIFAR-10 88.40 (CN) vs BP 89.91; CIFAR-100 top-1 64.76 vs 65.36; Tiny ImageNet top-1 najlepszy PC 41.15 (PC-CE) vs BP 46.08 — [PCX, Tab. 1](https://arxiv.org/html/2407.01163v2)
- VGG-9: CIFAR-10 87.19 (CN) vs BP 90.02; Tiny ImageNet top-1 41.59 (NN) vs BP 45.66 — [PCX, Tab. 1](https://arxiv.org/html/2407.01163v2)
- ResNet-18: CIFAR-10 najlepszy wariant PC = iPC 70.44±0.81 vs BP 92.83–93.21; CIFAR-100 top-1 29.45 vs 72.32; Tiny ImageNet top-1 15.95 (NN) vs BP 58.00 — [PCX, Tab. 1](https://arxiv.org/html/2407.01163v2)
- Autorzy: wyniki porównywalne z BP dla modeli „głębokości do 7”, głębsze „lag behind”; trend PC: VGG5 > VGG7 > VGG9 > ResNet (dla BP trend odwrotny). Energia ostatniej warstwy jest o rzędy wielkości większa niż wejściowej — [PCX, Sec. 4.1, 5](https://arxiv.org/html/2407.01163v2)

**Ile iteracji T**
- PCX przeszukiwał T ∈ {4..8} (MLP, VGG-5), {8..12} (VGG-7), {9..18} (VGG-9), {6..24} (ResNet-18); autoenkodery T=20. T ograniczono celowo, „to ensure a fair comparison with BP in terms of training times” — [PCX, App. B/C](https://arxiv.org/html/2407.01163v2)
- „Deeper PCN” (Qi, Forasassi, Lukasiewicz, Salvatori 2025): użyte T = 5, 7, 10, 10, 18 dla VGG5, VGG7, VGG10, ResNet10, ResNet18 (czyli T ≈ liczba warstw) — [arXiv 2506.23800, Tab. 7](https://arxiv.org/html/2506.23800v3)
- μPC: „all networks used as many inference steps as hidden layers” (do 128); przy jednym kroku jakość spada asymptotycznie i z głębokością — [μPC](https://arxiv.org/html/2505.13124v1)
- Dolne ograniczenie teoretyczne: błąd w węźle ℓ łańcucha staje się niezerowy dopiero w kroku t = L − ℓ, więc inferencja musi trwać co najmniej tyle kroków; podobieństwo kosinusowe do gradientu BP „drops rapidly as the number of inference steps falls below the number of layers” — [Zahid, Guo, Fountas 2023, Sec. 3.4.2](https://ar5iv.labs.arxiv.org/html/2304.02658)
- Bez limitu budżetu jest dużo gorzej: w głębokich nieliniowych MLP standardowy (stanowy) PC potrzebował „more than 100,000” kroków do zbieżności; sygnał zanika poniżej precyzji float32 w 4–8 krokach przy λ = 0.01–0.1 — [ePC, arXiv 2505.20137](https://arxiv.org/html/2505.20137v3)
- NGC (Ororbia & Kifer; baza biblioteki ngc-learn): T = 50 kroków inferencji na próbkę; autorzy przyznają „higher per-sample processing cost” — [arXiv 2012.03405](https://ar5iv.labs.arxiv.org/html/2012.03405)
- iPC: jedna iteracja inferencji na aktualizację wag (wagi aktualizowane w każdym kroku); mimo to dla LM przeszukiwano T ∈ {4..8} (najlepsze 6) i {3..6} (najlepsze 4) kroków na batch — [iPC, App. C.2, D.3.1](https://ar5iv.labs.arxiv.org/html/2212.00720)

**Zmierzony czas ścienny vs BP**
- PCX (JAX, JIT), sekundy/epokę, BP vs PC: MLP/FashionMNIST 1.82 vs 1.94; AlexNet/CIFAR-10 1.04 vs 3.86; VGG-5/CIFAR-100 1.61 vs 5.33; VGG-7/Tiny ImageNet 7.59 vs 54.60. Starsza implementacja (Song): 5.94 / 17.93 / 13.49 / 137.58 s — [PCX, Tab. 4](https://arxiv.org/html/2407.01163v2)
- PCX: czas treningu „scales linearly with the amount of layers”, JIT nie zrównolegla po warstwach; kompilacja daje „up to 50x” przyspieszenia **[artefakt? możliwe 5×]** — [PCX, Sec. 6](https://arxiv.org/html/2407.01163v2)
- „Deeper PCN”, CIFAR-10, s/epokę: VGG10 (T=10) BP 1.90 vs PC 5.08 vs iPC 7.00; ResNet18 (T=18) BP 2.78 vs PC 14.92 vs iPC 22.14; koszt PC skaluje się w przybliżeniu jak T×L — [arXiv 2506.23800, Tab. 7](https://arxiv.org/html/2506.23800v3)
- Wcześniejsza praca o równoważności PC z BP na dowolnych grafach raportowała identyczną jakość przy ok. 100× większym koszcie obliczeń (wyciąg) — [Millidge et al. 2020](https://arxiv.org/pdf/2006.04182)

**iPC — twierdzenia o wydajności**
- Tab. 4: BP = (2L−1) mnożeń macierzy, w tym (2L−1) sekwencyjnych; iPC = (2L−1) mnożeń, 2 sekwencyjne. Tw. 3.1: O(1) vs O(L) — ale tylko przy pełnej równoległości i full-batch; „we lose our advantage in efficiency over BP” w treningu mini-batchowym; „We only provide partial evidence of the increased efficiency against BP” — [iPC](https://ar5iv.labs.arxiv.org/html/2212.00720)
- Pomiar tylko na CPU: iPC wolniejszy dla małych sieci (hidden ≤ 64); w skrajnym przypadku (32 warstwy ukryte) „1010 times faster” **[artefakt? prawdopodobnie 10×]**; brak pomiarów GPU — [iPC, App. C.4](https://ar5iv.labs.arxiv.org/html/2212.00720)
- Klasyfikacja (iPC, Tab. 1): CIFAR-10 AlexNet BP 75.64 / PC 64.63 / iPC 72.42; z augmentacją 83.12 / 71.99 / 80.11; CNN CIFAR-10 69.34 / 70.84 / 72.54 — [iPC](https://ar5iv.labs.arxiv.org/html/2212.00720)
- W niezależnym benchmarku iPC wypada słabiej niż w pracy źródłowej: VGG-7 CIFAR-10 80.15 vs BP 89.91; Tiny ImageNet VGG-5 29.94 vs 44.90 — [PCX, Tab. 1](https://arxiv.org/html/2407.01163v2)

**Krytyka kosztu (twierdzenia formalne)**
- Złożoność czasowa wariantów PC jest ograniczona od dołu przez złożoność backpropu; równoległość PC „merely results in additional, or unused, computation, and not faster error propagation”; warianty PC „are guaranteed to have worse time complexity than backpropagation” — [Zahid et al. 2023](https://ar5iv.labs.arxiv.org/html/2304.02658)
- Praca Zahida nie analizuje iPC (zastrzeżenie ekstrakcji) — [Zahid et al. 2023](https://ar5iv.labs.arxiv.org/html/2304.02658)

**Skalowanie w głąb 2025–2026**
- μPC (NeurIPS 2025): reparametryzacja Depth-μP pozwala trenować sieci rezydualne do 128 warstw, ale tylko w pełni połączone, na MNIST (~98% w 5 epok) i Fashion-MNIST (~89% w <15 epok); brak CIFAR-10, brak porównania kosztu z BP („whether μPC provides any compute or memory efficiencies over BP” — praca przyszła); złe uwarunkowanie inferencji z głębokością nierozwiązane — [μPC](https://arxiv.org/html/2505.13124v1)
- ePC (Goemaere, Oliviers, Bogacz, Demeester): optymalizacja błędów zamiast stanów; ResNet-18 CIFAR-10 92.17±0.26 vs BP 92.36±0.12 (stanowy PC: 53.74); VGG-9 88.80 vs 90.04; zbieżność „up to three orders of magnitude faster” niż stanowy PC; krok ePC 5–20% dłuższy niż krok sPC; brak porównania czasu z BP — [ePC, Tab. 1](https://arxiv.org/html/2505.20137v3)
- ePC nie jest lokalny w relaksacji: krok aktualizacji błędów jest oznaczony „Backprop” (Alg. 2), lokalne pozostają tylko aktualizacje wag; autorzy: ePC „was never intended as a biologically plausible algorithm” — [ePC](https://arxiv.org/html/2505.20137v3)
- „Spiking precision + forward updates”: CIFAR-10 ResNet18 iPC+S 91.96 vs BP 93.13 (zwykły PC 15.63, iPC 21.90); VGG10 PC+S+F 93.27 vs BP 92.68; Tiny ImageNet ResNet18 iPC+S 57.83 vs BP 58.18; VGG-15 Tiny ImageNet top-1 50.10–50.24 vs BP 44.52 (bez BN) — [arXiv 2506.23800, Tab. 2–3](https://arxiv.org/html/2506.23800v3)
- Ograniczenie tej metody: forward update wymaga przechowywania początkowych predykcji μ₀ do końca relaksacji (nielokalność w czasie) — [arXiv 2506.23800](https://arxiv.org/html/2506.23800v3)
- Pełny ImageNet: PCN trenowany EP (VGG10) — patrz sekcja 3 — [arXiv 2606.03584](https://arxiv.org/html/2606.03584)
- Teoria (luty 2026): dla liniowych sieci rezydualnych zbiór stabilnych parametryzacji PC jest taki sam jak dla BP, o ile osiągnięta zostaje równowaga aktywności (wyciąg) — [arXiv 2602.07697](https://arxiv.org/abs/2602.07697v1)

**„Prospective configuration” (Song et al., Nat. Neurosci. 2024)**
- (wyciąg; pełny tekst nieodczytany) Autorzy twierdzą, że w symulacjach sieci energetyczne (PC) uczą się szybciej i skuteczniej niż BP w zadaniach typowych dla zwierząt i ludzi oraz redukują interferencję; Bogacz zastrzega „big gap” między modelami abstrakcyjnymi a anatomią — [Oxford, komunikat](https://www.ox.ac.uk/news/2024-01-03-study-shows-way-brain-learns-different-way-artificial-intelligence-systems-learn); [Song et al. 2024, PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7615830/)

### Inferences
- Narzut czasu epoki PC względem BP z tabel (moja arytmetyka): PCX 1.07× (MLP), 3.7× (AlexNet), 3.3× (VGG-5), 7.2× (VGG-7); „Deeper PCN” 2.7× (VGG10), 5.4× (ResNet18), iPC 3.7× i 8.0×. Narzut rośnie z głębokością, bo T ≳ L, a koszt ~T×L.
- „Parytet” PCX jest warunkowy: T dobrano pod budżet czasu, a mimo to epoka trwa 3–7× dłużej; przy równym czasie ściennym PC przegrywa w każdej konfiguracji konwolucyjnej.
- Dwie prace z 2025, które zamykają lukę w ResNet-18, robią to przez osłabienie lokalności (backprop w relaksacji w ePC; pamięć μ₀). Twierdzenie „PC lokalny i równy BP w głębokich sieciach” pozostaje niepokazane.
- Przewaga O(1) vs O(L) iPC dotyczy idealnego sprzętu równoległego i full-batch; nie jest zyskiem zmierzonym na GPU.

### Gaps
- Brak zmierzonych porównań czasu/energii dla ngc-learn i pypc względem BP na CIFAR/Tiny ImageNet (znaleziono tylko PCX i tabelę z arXiv 2506.23800).
- Liczby z Song et al. 2024 (online, małe dane, continual learning; liczba kroków relaksacji) nieodczytane — PMC i Nature blokowały automatyczny dostęp.
- Brak pomiarów pamięci aktywacji PC vs BP w cytowanych pracach.
- Brak wyników PC na pełnym ImageNet poza pracą EP-PCN (sekcja 3) i brak ResNet-50/ViT.

## 2. Temporal predictive coding i warm-start stanów w strumieniach: czy są pomiary redukcji liczby iteracji?

### Takeaway
Jest jeden bezpośredni pomiar (PCN-TA, warsztat IROS 2025): utrzymanie stanów latentnych między klatkami pozwala zejść ze 100 do 50 iteracji na klatkę przy lepszej dokładności, ale na małym zbiorze COIL-20 i bez liczb dokładności w tekście. Praca tPC (PLOS Comp. Biol.) inicjuje inferencję optimum z poprzedniego kroku, lecz redukcję iteracji uzasadnia tylko jakościowo.

### Cited Findings
- PCN-TA (Zadeh-Jousdani, Hajizada, Hüllermeier): stany latentne z poprzedniej klatki jako punkt startu; testowano 50 i 100 iteracji vs 100 dla bazowego PCN; abstrakt: „50% fewer inference steps than baseline PC networks” oraz „10% fewer weight updates compared to backpropagation” — [arXiv 2510.25993](https://arxiv.org/html/2510.25993v1)
- W PCN-TA brak tabel: dokładność tylko na wykresie (PCN-TA z 50 iteracjami > PCN ze 100; w późnych epokach przewyższa BP); liczba „10%” nie pada w treści, BP startuje od „nearly 1.7 million updates” w 1. epoce — [arXiv 2510.25993](https://arxiv.org/html/2510.25993v1)
- Skala PCN-TA: COIL-20 (20 obiektów, 128×128, skala szarości), 1 warstwa konwolucyjna (124 filtry) + FC 200 + FC 128; autorzy: zbiór mały, a przy założeniu stałej predykcji PCN-TA „no longer approximates backpropagation” — [arXiv 2510.25993](https://arxiv.org/html/2510.25993v1)
- tPC (Millidge, Tang, Osanlouy, Harper, Bogacz): „we initialize the inference of each step with the optimum of the last step”; 5 kroków inferencji na obserwację i wersja zbieżna dorównują filtrowi Kalmana, 1 krok daje gorsze śledzenie (wygładzona trajektoria) — [PLOS Comp. Biol. 2024](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011183)
- tPC: „tPC performs on par with Kalman filtering, albeit not estimating the posterior uncertainty”; w eksperymentach uczenia 20 kroków inferencji (krok 0.2); dla filmów naturalnych 330 iteracji na klatkę (Δt = 0.1 ms, by pasować do 30 Hz) — [PLOS Comp. Biol. 2024](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011183)
- tPC: argument, że przy wolno zmieniającej się scenie algorytm „does not have to make many iterations”, jest jakościowy — brak zmierzonej redukcji — [PLOS Comp. Biol. 2024](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011183)
- Pokrewne: iPC aktualizuje wagi po każdym kroku inferencji (T=1 na aktualizację) — [iPC](https://ar5iv.labs.arxiv.org/html/2212.00720); w PCN-EP równowaga fazy swobodnej jest uzyskiwana jednym przebiegiem w przód — [arXiv 2606.03584](https://arxiv.org/html/2606.03584)

### Inferences
- Zmierzona redukcja to 2× (100→50 iteracji) na jednym, małym zbiorze; 50 iteracji relaksacji na klatkę to wciąż rząd wielkości więcej pracy niż jeden forward+backward.
- Brak krzywej „liczba iteracji do zadanej tolerancji vs wielkość zmiany wejścia między klatkami” — to luka eksperymentalna, nie wynik negatywny.
- 330 iteracji na klatkę w modelu filmów naturalnych pokazuje, że warm-start sam nie gwarantuje małej liczby iteracji; zależy od kroku całkowania i modelu.

### Gaps
- Nie znaleziono pomiarów warm-startu dla sterowania/robotyki ani dla głębokich PCN na wideo (np. Moving MNIST, KITTI) z porównaniem do BP przy równym koszcie.
- Nie znaleziono pomiaru energii dla temporal PC na sprzęcie neuromorficznym.

## 3. Equilibrium propagation: największe skale, koszt faz relaksacji, realizacje sprzętowe

### Takeaway
EP doszedł w 2026 do pełnego ImageNetu (VGG10: top-5 błąd 13.23% vs 12.2% BP), ale kosztem 18 dni vs 36 godzin na jednym A100; na CIFAR-10 dorównuje BP przy 220–310 iteracjach relaksacji na przykład. Zmierzony sprzęt to układy rzędu 32 krawędzi; deklarowane oszczędności energii (10⁵×) to szacunki, nie pomiary treningu w skali.

### Cited Findings
**Skala i jakość**
- Pełny ImageNet 224×224, PCN VGG10 trenowany EP (Kerjan, Høier, Scellier; Rain AI, VI 2026): błąd top-1 33.81% / top-5 13.23% (centered) vs BP 32.35% / 12.20%; wariant random 34.73% / 14.02% — [arXiv 2606.03584, Tab. 2](https://arxiv.org/html/2606.03584)
- Koszt tamże: EP 18 dni (centered) lub 10 dni (backward/random) vs BP 36 godzin, pojedynczy A100; na przykład: 1 przebieg w przód + K=10 iteracji z +β + K=10 z −β; PyTorch eager, „could likely be accelerated” — [arXiv 2606.03584, App. B.3](https://arxiv.org/html/2606.03584)
- ImageNet 32×32, holomorficzny EP (Laborieux & Zenke, NeurIPS 2022), 5-warstwowy CNN typu VGG: top-1 36.5±0.3 vs BP 37.2±0.4; top-5 60.8 vs 60.9; CIFAR-10 88.6 vs 88.3; CIFAR-100 61.6 vs 62.0 — [hEP, Tab. 2](https://ar5iv.labs.arxiv.org/html/2209.00530)
- hEP nie podaje czasu treningu ani liczby kroków dla CNN; stwierdza, że programowe implementacje EP są „generally slow compared to backprop”; wymaga symetrycznych wag i dynamiki holomorficznej (bez ReLU/max-pool) — [hEP](https://ar5iv.labs.arxiv.org/html/2209.00530)
- hEP bez symetrii wag skaluje się do ImageNet 32×32 „with a small performance gap” (wyciąg) — [Laborieux & Zenke, ICLR 2024](https://arxiv.org/html/2309.02214v2)
- Laborieux et al. 2021 (4 warstwy konw.): CIFAR-10 błąd 11.68±0.17 (EP symetryczny, 3 fazy) vs 11.10±0.21 (BPTT); jednostronny EP 86.64±5.82 — [PMC7930909](https://pmc.ncbi.nlm.nih.gov/articles/PMC7930909/)
- Scellier, Ernoult, Kendall, Kumar 2023 (głębokie konw. sieci Hopfielda, 100 epok): błąd testowy C-EP vs truncated BP: MNIST 0.44 vs 0.42; CIFAR-10 11.1 vs 10.1; CIFAR-100 37.0 vs 33.4; warianty jednostronne zawodzą (P-EP CIFAR-10 72.6, N-EP SVHN 80.4) — [arXiv 2312.15103, Tab. 1](https://ar5iv.labs.arxiv.org/html/2312.15103)
- Tamże po 300 epokach: CIFAR-10 9.70%, CIFAR-100 top-1 31.6% — [arXiv 2312.15103, Tab. 2](https://ar5iv.labs.arxiv.org/html/2312.15103)
- Hopfield-ResNet13 (IIT Madras 2025): CIFAR-10 EP 93.92 vs BP 93.78; CIFAR-100 71.05 vs 75.12; VGG5 CIFAR-100 70.78 vs 72.54 — [arXiv 2509.26003, Tab. II](https://arxiv.org/html/2509.26003v2)

**Koszt relaksacji**
- Laborieux 2021: faza swobodna T = 250 kroków, w gradiencie K = 30 (MSE) lub 25 (CE) kroków, 3 fazy; „EP is 20% slower than BPTT”; pamięć: EP trzyma tylko stany stacjonarne, BPTT cały rozwinięty graf; średnio 2 dni na przebieg na RTX 2080 Ti — [PMC7930909](https://pmc.ncbi.nlm.nih.gov/articles/PMC7930909/)
- Scellier 2023: 60 iteracji fazy swobodnej (aktualizacje asynchroniczne, 16 bitów) zamiast 250 (32 bity); „13.5 times faster” niż Laborieux 2021 na tym samym A100; 100 epok CIFAR-10 ≈ 3 h (3:18 w Tab. 2), wobec ~24 h (Laborieux & Zenke 2022) i ~120 h (Laydevant 2021); „simulations are typically very slow” — [arXiv 2312.15103](https://ar5iv.labs.arxiv.org/html/2312.15103)
- Hopfield-ResNet13: T1 = 120, T2 = 50 dla +β i 50 dla −β; >30 h na 300 epok CIFAR-10 (RTX 6000 Ada); pamięć 1612 MiB vs 1324 MiB dla BP ResNet13 (batch 128) — [arXiv 2509.26003](https://arxiv.org/html/2509.26003v2)
- PCX podaje: Eqprop na CIFAR-100 „≈110 seconds” na epokę vs „≈5.5” w PCX (autorzy: porównanie nie „apple-to-apple”) — [PCX, Sec. 6.1](https://arxiv.org/html/2407.01163v2)

**Sprzęt: zmierzone vs deklarowane**
- Zmierzone: sieć 32 „bliźniaczych krawędzi” (pary MOSFET) ucząca się regułą Coupled Learning (pokrewną EP): XOR w ~5–10 s, regresja nieliniowa w ~4 s; moc inferencji 151 µW (XOR), 345±72 µW (regresja), 5–10 µW na krawędź — [Dillavou et al.](https://ar5iv.labs.arxiv.org/html/2311.00537)
- Tamże: układ uczący pobiera ~100 mW na krawędź (wzmacniacze operacyjne, mnożnik); energia inferencji 10–20 pJ na krawędź to oszacowanie z pomiarów; ~100–150 fJ na parametr i 10⁷ krawędzi w 10 mm² to projekcje — [Dillavou et al.](https://ar5iv.labs.arxiv.org/html/2311.00537)
- Yi et al. (Nat. Electronics 2023, crossbar memrystorowy, trening różnicą aktywności): redukcja energii treningu „up to 100,000 times” względem GPU według „initial evaluations”; abstrakt APS: 5 rzędów mniej energii, 36× mniejsza latencja; demonstracja jakościowa (rekonstrukcja wzorów Braille’a) — [TechXplore](https://techxplore.com/news/2022-12-memristor-crossbar-based-scalable-energy-efficient-ai.html); [APS March 2023](https://meetings-archive.aps.org/mar/2023/s53/11)
- Obwód crossbar dla EP (Oh et al. 2023) jest zweryfikowany symulacyjnie, nie w krzemie (wyciąg) — [PMC10384638](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10384638/)
- Autorzy EP-PCN na ImageNet: nie wiadomo, czy energia PCN i dynamika nudge dadzą się efektywnie zrealizować sprzętowo; praca to wyłącznie symulacja GPU — [arXiv 2606.03584](https://arxiv.org/html/2606.03584)

### Inferences
- Koszt EP na ImageNet względem BP (moja arytmetyka): 432 h / 36 h = 12× (centered), 240 h / 36 h ≈ 6.7× (random); 21 przebiegów sieci na przykład vs 2 dla BP.
- Liczba iteracji na przykład: Laborieux 2021 ≈ 250 + 2×30 = 310; Hopfield-ResNet13 = 120 + 100 = 220; Scellier 2023 ≥ 60 w fazie swobodnej. Porównanie „20% wolniej” dotyczy BPTT przez tę samą dynamikę, nie BP w sieci feedforward.
- W układzie Dillavou moc toru uczenia (~100 mW/krawędź) jest ~10⁴× większa od mocy inferencji (5–10 µW/krawędź) — zmierzona energooszczędność dotyczy inferencji, nie treningu.
- Jedyna zmierzona przewaga EP na GPU to pamięć względem BPTT (brak rozwiniętego grafu); względem BP w sieci feedforward Hopfield-ResNet zużył więcej pamięci.

### Gaps
- Brak zmierzonej energii treningu EP na sprzęcie analogowym w skali powyżej dziesiątek elementów.
- Nie odczytano liczb z pracy o maszynie Isinga trenowanej EP (Laydevant et al.) ani pełnego tekstu Yi et al. (paywall).
- Brak EP na ResNet-50/Transformerach.

## 4. Forward-Forward i następcy 2023–2026; uczenie lokalne warstwowe/blokowe (greedy, local losses, DNI, NoProp, Mono-Forward)

### Takeaway
Czysty FF pozostaje daleko za BP i luka rośnie ze skalą (Transformer 124M: perplexity 258 vs 28; pomiar energii: +862% vs BP). Uczenie blokowe z backpropem wewnątrz 2–4 bloków jest jedyną rodziną bliską BP w dużej skali (ImageNet, LM 2B) i daje zmierzone ~1.9–2.6× mniej pamięci, ale płaci 11–97% dodatkowych FLOPs i traci szybko przy większej liczbie bloków.

### Cited Findings
**Forward-Forward**
- Hinton 2022: MNIST błąd 1.36% (4×2000 ReLU, 60 epok) vs BP ~1.4% w ~20 epok; 0.64% po 500 epokach z jitterem; CIFAR-10 błąd testowy FF 41–46% vs BP 37–39%; „somewhat slower than backpropagation and does not generalize quite as well” — [arXiv 2212.13345](https://ar5iv.labs.arxiv.org/html/2212.13345)
- Tamże: korzyści dla sprzętu analogowego / „mortal computation” są spekulacją bez pomiarów; skalowanie „remains to be seen” — [arXiv 2212.13345](https://ar5iv.labs.arxiv.org/html/2212.13345)
- Pomiar energii (NVML, A100; Spyra & Dzwinel 2025), Fashion-MNIST, MLP 4×2000: FF 89.63% vs BP 88.88%, ale 574.60 s i 14.28 Wh vs 43.09 s i 1.48 Wh (energia +862.35%) — [arXiv 2511.01061, Tab. 1, 3](https://arxiv.org/html/2511.01061v1)
- „The Price of Locality” (Wu, Liu, Chen; NeurIPS 2026): Transformery na OpenWebText, perplexity BP / FFA / LCE: 7M: 138 / 516 / 166; 16M: 68 / 313 / 84; 30M: 48 / 275 / 64; 51M: 39 / 256 / 54; 124M: 28 / 258 / 42; stosunek FFA/BP rośnie 3.73× → 9.19×, LCE/BP 1.20× → 1.51× — [arXiv 2609.33240, Tab. 2](https://arxiv.org/html/2609.33240v1)
- Tamże, CIFAR-10 ResNet-18/24/56: BP 0.95–0.96; warianty FFA oparte na „goodness” 0.31–0.42; lokalne LCE/SFF/DF poniżej BP o „55–88 pp” **[artefakt? prawdopodobnie 5–8 pp]** — [arXiv 2609.33240, Fig. 2](https://arxiv.org/html/2609.33240v1)
- Tamże, mechanizm: podłoga błędu przez dryf rozkładu wejść przy równoczesnych aktualizacjach warstw oraz kolaps jądra podobieństwa do rangi 1 z głębokością; efektywna ranga CNN3: BP 42.78 vs FFA 3.43 — [arXiv 2609.33240](https://arxiv.org/abs/2609.33240)
- ASGE (FF dla CNN, 2025): CIFAR-10 90.62% (VGG11), CIFAR-100 65.42%; ImageNet top-1/top-5 26.21%/47.49% (VGG11) i 51.58%/75.23% (ResNet18 z 4× szerszymi kanałami); BP VGG8: CIFAR-10 91.68, CIFAR-100 69.11, ImageNet 46.16/72.02 — [arXiv 2509.12394, Tab. 4](https://arxiv.org/html/2509.12394v2)
- ASGE: pamięć aktywacji na CIFAR-100/VGG8: BP 150 MB vs 1.25 MB (65.34%) lub 0.25 MB (63.31%); „generally requires longer training time to converge than end-to-end BP” — [arXiv 2509.12394, Tab. 3](https://arxiv.org/html/2509.12394v2)
- Wcześniejsze FF w tabeli ASGE: FF MLP4 CIFAR-10 59.00; CaFo 67.43; SymBa 59.09; CwC 78.11; DeeperForward (ResNet18) 88.72 / CIFAR-100 53.09 — [arXiv 2509.12394, Tab. 4](https://arxiv.org/html/2509.12394v2)
- HCL-FF (2026): CIFAR-10 91.68%, CIFAR-100 70.09%, powyżej ResNet-20 z BP, poniżej wariantu BP o równej liczbie parametrów (wyciąg) — [arXiv 2605.24797](https://arxiv.org/pdf/2605.24797)

**Mono-Forward, CaFo (pomiar energii)**
- Mono-Forward, CIFAR-10, MLP 3×2000: 62.34% vs BP 61.13%; 177.70 s vs 268.45 s; 3.17 Wh vs 5.35 Wh; pamięć 1120 vs 1184 MiB — [arXiv 2511.01061, Tab. 2](https://arxiv.org/html/2511.01061v1)
- MF vs BP na innych zbiorach: CIFAR-100 czas −1.28%, energia −12.48%; MNIST energia −13.34%; Fashion-MNIST czas +18.20%, energia +9.90%; przewaga pamięci ~5%; tylko MLP — CNN/Transformery „remains an important open question” — [arXiv 2511.01061, Tab. 5](https://arxiv.org/html/2511.01061v1)
- CaFo-DFA: energia +301.94% (CIFAR-10) i +576.82% (CIFAR-100) vs BP; CaFo-Rand −13.23 pp dokładności na CIFAR-10 — [arXiv 2511.01061, Tab. 4](https://arxiv.org/html/2511.01061v1)

**NoProp**
- NoProp-DT (T=10 bloków): CIFAR-10 79.25–80.54% vs BP 79.92%; CIFAR-100 45.19–46.06% vs 45.85–47.8%; Tiny ImageNet 26.55% vs 23.83–31.26% („proof of concept”) — [arXiv 2503.24322, Tab. 1–2](https://arxiv.org/html/2503.24322v2)
- Pamięć GPU: CIFAR-10 0.64 GB vs BP 1.17 GB; CIFAR-100 1.23 vs 1.73 GB; warianty ciągłe (CT/FM) 0.44–0.50 GB, ale CIFAR-100 tylko 21–38% i T=1000 kroków przy inferencji — [arXiv 2503.24322, Tab. 3–4](https://arxiv.org/html/2503.24322v2)
- Zastrzeżenie: „Each block is trained with a local objective using back-propagation internally”; tytuł v2 zmieniono na „without Full Back-propagation or Full Forward-propagation” — [arXiv 2503.24322](https://arxiv.org/html/2503.24322v2)

**Uczenie blokowe / warstwowe z lokalnymi stratami (backprop wewnątrz bloku)**
- Greedy layer-wise na ImageNet (Belilovsky 2019): VGG-11 trenowany warstwowo (k=3) 67.6% top-1 / 88.0% top-5 vs end-to-end 67.9 / 88.0; SimCNN k=1: 58.1 / 79.7; wersja e2e modelu k=1 potrzebuje „5× more GPU memory” — [arXiv 1812.11446, Tab. 3](https://ar5iv.labs.arxiv.org/html/1812.11446)
- InfoPro (ICLR 2021), ImageNet, K=2 moduły: ResNet-101 błąd top-1 21.85% vs 22.03% e2e przy pamięci 12.06 vs 19.71 GB (−38.8%) i narzucie czasu 11.7%; ResNet-152 21.45 vs 21.60, 15.53 vs 26.29 GB (−40.9%), +8.7% czasu — [arXiv 2101.10832, Tab. 4](https://ar5iv.labs.arxiv.org/html/2101.10832)
- Degradacja z liczbą modułów (ResNet-32, CIFAR-10, e2e 7.37% błędu): greedy SL 10.30 / 16.07 / 21.19 / 24.59% dla K=2/4/8/16; InfoPro 7.76 / 8.58 / 11.13 / 12.75% — [arXiv 2101.10832, Tab. 2](https://ar5iv.labs.arxiv.org/html/2101.10832)
- Blockwise SSL (Siddiqui 2023): ResNet-50 w 4 blokach, Barlow Twins, linear probe ImageNet 70.48% vs 71.57% e2e; trening sekwencyjny bloków 67.12% vs równoczesny 68.84%; luka „widens as we progressively subdivide”; „no practical advantage of our method at this point”; brak liczb pamięci — [arXiv 2302.01647](https://arxiv.org/html/2302.01647v2)
- Kontrolowana lokalność (CNN12, CIFAR-10): 12×1 bloków 53.02%, 6×2 58.09%, 4×3 67.57%, 3×4 72.22%, 2×6 76.21%, 1×12 78.74% vs BP 85.67% — [arXiv 2609.33240, Tab. 1](https://arxiv.org/html/2609.33240v1)
- SOLO (CAS, IX 2026), LM do 2B parametrów, 15B tokenów SlimPajama, perplexity WikiText BP / K=2 / K=4: 340M 28.04 / 29.05 / 31.19; 1.3B 21.61 / 22.29 / 23.59; 2B 20.93 / 21.57 / 22.21; luka względna 3.6% → 3.1% (K=2) i 11.2% → 6.1% (K=4) — [arXiv 2609.35440, Tab. 2](https://arxiv.org/html/2609.35440)
- SOLO, koszt (4×A100): pamięć szczytowa/GPU BP / K=2 / K=4: 340M 29.6 / 15.8 / 11.2 GB; 1.3B 48.9 / 32.7 / 20.9; 2B 48.0 / 42.9 / 26.7; przepustowość tok/s: 340M 247k / 208k / 156k; 1.3B 76k / 77k / 63k; 2B 62k / 53k / 46k; głowy pomocnicze +11–13% FLOPs/token przy K=2 — [arXiv 2609.35440, Tab. 2](https://arxiv.org/html/2609.35440)
- SOLO, tryb potokowy (1.2B, 96 warstw, 8×A100): pamięć aktywacji 17.4 → 2.5 GB (7.0×), przepustowość 1.44× najlepszego 1F1B; testowano tylko 2 i 4 moduły; brak gwarancji zbieżności — [arXiv 2609.35440, Sec. 3.3](https://arxiv.org/html/2609.35440)
- Greedy local learning dla LM (X 2026; FineWeb-Edu), luka w NLL (nat/token) do e2e (2.771 przy 125M; 2.418 przy 400M): MLP-aux +0.046 / +0.132 (125M, K=2/4), +0.041 / +0.112 (400M); najlepszy wariant (Transformer-aux + MTP w 1. bloku) +0.017 / +0.074 i +0.027 / +0.062 — [arXiv 2610.04867, Tab. 1](https://arxiv.org/html/2610.04867)
- Tamże, pamięć (400M, K=4): 29.16 → 14.52–15.76 GiB szczytowo (~1.9–2.0×); dodatkowe FLOPs przy K=4: +78.2–97.3% (125M), +38.7–47.7% (400M); porównania token-matched, pojedyncze ziarno, bez pomiaru czasu ściennego — [arXiv 2610.04867, Tab. 4, App. F](https://arxiv.org/html/2610.04867)
- Successive Gradient Reconciliation: na ImageNet lepszy od InfoPro na ResNet-50 i z większą oszczędnością pamięci (wyciąg) — [arXiv 2406.05222](https://arxiv.org/pdf/2406.05222)

### Inferences
- Moja arytmetyka: FF w pomiarze NVML to 13.3× czasu i 9.6× energii BP; Mono-Forward 0.66× czasu i 0.59× energii BP, ale tylko dla MLP 3×2000 na CIFAR-10 (~62% dokładności — reżim nieistotny praktycznie).
- SOLO: pamięć 0.53× (340M, K=2) do 0.38× (K=4) przy przepustowości 0.84× i 0.63×; przy 2B: 0.89× / 0.56× pamięci i 0.85× / 0.74× przepustowości. Zysk pamięci jest realny, zysk czasu — brak (poza trybem potokowym).
- Luka lokalności zależy głównie od liczby cięć gradientu: 2 bloki kosztują ~3% perplexity, 4 bloki 6–11%, pełna lokalność warstwowa (LCE) 20–51%, FF 4–9×. Metody „bez backpropu” bliskie BP w dużej skali to w praktyce backprop skrócony do 2–4 bloków.
- Różnica 26.21% (FF na ImageNet, VGG11) vs 46.16% (BP, VGG8) to ok. 20 pp; wynik 51.58% wymaga 4× szerszej sieci.

### Gaps
- Decoupled neural interfaces / synthetic gradients: nie znaleziono wyników w dużej skali z lat 2023–2026; jedyne liczby to małe LSTM w preprincie e-prop (sekcja 7).
- Brak pomiarów energii dla uczenia blokowego w skali LM (tylko pamięć i przepustowość).
- Mono-Forward poza MLP — brak niezależnych wyników.

## 5. Feedback alignment / DFA na Transformerach i LM (oraz target propagation)

### Takeaway
DFA trenuje Transformery, ale wyraźnie gorzej od BP (WikiText-103: 52.0 vs 29.8 perplexity) i według praw skalowania nigdy nie jest bardziej opłacalny obliczeniowo, a luka rośnie ze skalą (57M–509M). Warianty z uczonym sprzężeniem (NDFA, 2026) zbliżają się do BP na ViT-Tiny, kosztem dodatkowych podsieci; target propagation dorównuje BP tylko do ImageNet 32×32 w 6-warstwowej sieci.

### Cited Findings
- Launay et al. (NeurIPS 2020), WikiText-103, Transformer 6 warstw, d=512, 8 głów, BPE 32k, 20 epok: DFA (macro) 95.0 → 77.1 (Adam) → 55.0 (β2=0.999) → 52.0 (harmonogram LR); DFA micro 93.3; BP 34.4 → 29.8; trening tylko górnej warstwy („shallow”) 428 — [arXiv 2006.12878, Tab. 5](https://ar5iv.labs.arxiv.org/html/2006.12878)
- Tamże, inne zadania: Criteo DeepFM AUC 0.7956 (DFA) vs 0.7954 (BP); Deep&Cross 0.8009 vs 0.8104; grafy Cora GraphConv 79.9 vs 80.1, DNAConv PubMed 79.9 vs 87.2; NeRF-Synthetic PSNR 25.41 (DFA) vs 31.01 (BP) — [arXiv 2006.12878, Tab. 1–4](https://ar5iv.labs.arxiv.org/html/2006.12878)
- Tamże: „DFA is unable to train convolutional layers” (cytat z wcześniejszych prac) — [arXiv 2006.12878, Sec. 1.1](https://ar5iv.labs.arxiv.org/html/2006.12878)
- „Scaling Laws Beyond Backpropagation” (dekodery 57M–509M, 30B tokenów CommonCrawl): wykładnik α_C = −0.071 (BP) vs −0.040 (DFA) vs −0.019 (shallow); „there is never a region for which using DFA is preferrable to using backpropagation”; „the gap with BP widens as compute budget and model scale increases” — [arXiv 2210.14593, Tab. 1](https://ar5iv.labs.arxiv.org/html/2210.14593)
- Tamże: koszt DFA szacowany na 4ND FLOPs vs 6ND dla BP (~30% oszczędności), optymistycznie 2ND — i nawet wtedy DFA „is never more compute-efficient” — [arXiv 2210.14593](https://ar5iv.labs.arxiv.org/html/2210.14593)
- NDFA (X 2026; uczona nieliniowa podsieć sprzężenia): ViT-Tiny CIFAR-10 BP 92.26 / DFA 28.76 / NDFA 91.15 (K=5), przy K=13 NDFA 77.88; ImageNet ViT-Tiny BP 73.58 / DFA 0.72 / NDFA 66.27; ResNet-32 ImageNet 69.22 / 44.20 / 61.28 — [arXiv 2610.36718, Tab. 4–5](https://arxiv.org/html/2610.36718)
- NDFA, język: WikiText-2 perplexity BP 84.02 / DFA 229.64 / NDFA 87.96 (ViT-Tiny; brak GPT) — [arXiv 2610.36718, Tab. 9](https://arxiv.org/html/2610.36718)
- NDFA, koszt: czas samego przebiegu wstecz na iterację, AlexNet: BP 2.34 ms, DFA 0.25 ms, NDFA 0.92 ms; ResNet-32: 3.45 / 0.24 / 0.78 ms; przy głębokości surogatu 4 NDFA wolniejszy od BP (0.71×); brak pomiarów pamięci; „an observable gap to BP still remains on very deep architectures” — [arXiv 2610.36718, Tab. 6, 15](https://arxiv.org/html/2610.36718)
- FA/DFA na ImageNet w pracy Ren et al.: błąd testowy FA 94.55%, DFA 91.17% vs BP 36.82% — [arXiv 2210.03310, Tab. 3](https://ar5iv.labs.arxiv.org/html/2210.03310)
- Bartunov et al. 2018, ImageNet błąd top-1/top-5: FA 93.08 / 82.54; DTP 98.34 / 94.56; BP 71.43 / 49.07 (sieć lokalnie połączona), BP ConvNet 63.93 / 40.17; wniosek: żaden testowany algorytm nie skaluje się do ImageNet — [arXiv 1807.04587, Tab. 2](https://ar5iv.labs.arxiv.org/html/1807.04587)
- Target propagation (Ernoult et al. 2022, DTP z uczonymi celami): CIFAR-10 VGG-like (5 konw. + 1 FC) 89.38±0.20 vs BP 89.07±0.22; ImageNet 32×32 top-1 36.81 vs 37.47, top-5 60.54 vs 61.25 (jedno ziarno) — [arXiv 2201.13415, Tab. 2–3](https://ar5iv.labs.arxiv.org/html/2201.13415)
- Tamże, koszt: 20–60 iteracji treningu wag sprzężenia na warstwę na batch ([25, 35, 40, 60, 25] dla ImageNet 32×32); „entails longer simulation times”; brak pomiaru czasu — [arXiv 2201.13415, Tab. 6–7](https://ar5iv.labs.arxiv.org/html/2201.13415)
- Difference Target Prop w zestawieniu NoProp: MNIST 98.06, CIFAR-10 50.71 — [arXiv 2503.24322, Tab. 1](https://arxiv.org/html/2503.24322v2)

### Inferences
- DFA na LM: 52.0 / 29.8 = 1.74× perplexity BP po strojeniu optymalizatora; bez strojenia 95.0 / 34.4 = 2.76× (moja arytmetyka).
- Oszczędność „backward 2.5–14× szybszy” w DFA/NDFA dotyczy tylko fazy wstecznej; przebieg w przód i pamięć aktywacji pozostają, więc łączny zysk na krok jest ograniczony (szacunek Filipovicha: 4ND vs 6ND).
- Czysty DFA na ViT nie działa (0.72% ImageNet); działające warianty uczą sprzężenia dodatkowymi stratami lokalnymi, co zbliża je do rodziny „local losses”.

### Gaps
- Praca Caillon et al. „Scaling direct feedback learning with Jacobian alignment guarantees” (ICLR 2026, GrAPE) znana tylko z cytowania — liczb nie odczytano.
- Nie znaleziono DFA/FA na GPT ≥100M z lat 2024–2026 poza pracą o prawach skalowania (2022); tam brak tabel perplexity (tylko wykres strat).
- Pomiary optycznych koprocesorów DFA (LightOn) nie były sprawdzane.

## 6. Forward gradients / zeroth-order / perturbation learning w skali

### Takeaway
Estymatory losowe przegrywają przez wariancję rosnącą z wymiarem: na ImageNet32 forward gradient z losowymi kierunkami daje ~5% (vs 54% BP), a GPT 16M trenowany Split-FG ma perplexity 387 (gorzej niż bigram 198) przy 3.2× czasu kroku. ZO działa dobrze tylko w fine-tuningu z promptem (MeZO: 12× mniej pamięci, ale 32–100× więcej kroków) lub w małych, rzadkich sieciach (DeepZero: ResNet-20, 86.94% CIFAR-10).

### Cited Findings
- Baydin et al. 2022: koszt forward gradient względem samego przebiegu funkcji Rf = 2.435 vs backprop Rb = 4.389 (regresja logistyczna), 2.468 vs 4.165 (MLP), 1.434 vs 2.211 (CNN); Rf/Rb = 0.555–0.649; czas do referencyjnej straty Tf/Tb = 0.553 / 0.211 / 0.514; wyłącznie MNIST, zwykły SGD, brak pomiaru wariancji — [arXiv 2202.08587](https://ar5iv.labs.arxiv.org/html/2202.08587)
- Ren, Kornblith, Liao, Hinton 2022, błąd testowy ImageNet: BP 36.82; lokalny BP (L-BP) 42.38; LG-BP 54.37; LG-FG-A 58.37; globalny FG przez wagi 97.71, przez aktywacje 98.83; CIFAR-10: BP 33.62, LG-FG-A 30.68, FG-W 55.95 — [arXiv 2210.03310, Tab. 3](https://ar5iv.labs.arxiv.org/html/2210.03310)
- Tamże: „the gradient estimation variance grows with the number of hidden dimensions for activity perturbation, and is even worse for shared weight perturbation”; „Global perturbation learning fails to learn”; LG-FG-A nie dochodzi do 0% błędu treningowego — [arXiv 2210.03310](https://ar5iv.labs.arxiv.org/html/2210.03310)
- Fournier et al. (ICML 2023), ResNet-18, 16 bloków: ImageNet32 e2e 53.7%; FG z lokalnym „gradient guess” 40.0%; losowe kierunki Gaussa 4.9% (wagi) / 4.9% (aktywacje); CIFAR-10 94.3 / 88.0 / 50.0 / 38.9; przy 8 blokach z głową MLP 45.8% vs 54.6% — [arXiv 2306.06968, Tab. 2–3](https://ar5iv.labs.arxiv.org/html/2306.06968)
- Tamże: szersza sieć pogarsza losowe kierunki (aktywacje: 38.9 → 36.2 → 29.6 przy szerokości ×0.5/×2/×4); „deteriorates as the size of the gradient increases due to the curse of dimensionality”; pochodna kierunkowa kosztuje „around as much as a forward pass” — [arXiv 2306.06968, Tab. 8](https://ar5iv.labs.arxiv.org/html/2306.06968)
- MeZO (fine-tuning): „up to 12× memory reduction”; OPT-30B na jednym A100 80 GB vs 2.7B dla BP; 7.74× szybszy krok i 8× mniej GPU przy 30B, połowa GPU-godzin; ale 100K kroków vs 1K (RoBERTa-large) i 20K vs 625 (OPT) — [arXiv 2305.17333](https://ar5iv.labs.arxiv.org/html/2305.17333)
- MeZO, jakość (OPT-13B): SST-2 91.4 vs 92.0 FT; BoolQ 67.6 vs 77.1; RTE 66.1 vs 70.8; „MeZO only works when using prompts”: bez promptu SST-2 51.9 vs 89.6 z promptem; teoria: spowolnienie zależy od efektywnej rangi hesjanu, a bez tego założenia rośnie jak d; brak eksperymentów od zera — [arXiv 2305.17333, Tab. 1, 5](https://ar5iv.labs.arxiv.org/html/2305.17333)
- DeepZero (ICLR 2024): ResNet-20 (270K parametrów) CIFAR-10 86.94% (ZO od zera, rzadkie CGE); liczba zapytań skaluje się z liczbą nieprzyciętych parametrów; eksperymenty na 4×V100 — [arXiv 2310.02025](https://arxiv.org/html/2310.02025v4)
- DeepZero, 8-warstwowy CNN: 64.1% w 28.15 h (szer. 64) i 57.7% w 4.34 h (szer. 32) vs DFA 49.9% w 0.42 h, Align-ada 58.0% w 4.59 h; autorzy: „scalability remains a significant challenge” — [arXiv 2310.02025, Tab. 1](https://arxiv.org/html/2310.02025v4)
- Split Forward Gradients (VII 2026), GPT 16.1M, WikiText-103, 1 epoka (119.1M tokenów): BP (Adam) 149.61 PPL, 41.7 ms/krok, 1237.7 MiB; Split-FG (K=4 JVP) 386.70 PPL, 133.8 ms/krok, 810.6 MiB; czysty FG K=1 40128.90; K=4 strojony 2884.97; zamrożony trunk + dokładna głowa 667.64; bigram 198.12; strojony AdamW BP 75.5 — [arXiv 2607.16612](https://arxiv.org/html/2607.16612)
- Split-FG, wizja: CIFAR-10 60.5±1.2% vs BP 88.2% (ResNet-20); CIFAR-100 35.2% vs 65.6%; czysty FG 29.5% / 1.2%; wariancja skaluje się jak P_trunk/K; krok 1.5–4.5× wolniejszy dla K=2–8 — [arXiv 2607.16612, Tab. 2](https://arxiv.org/html/2607.16612)
- Praca z 2026 o hierarchicznym ZO: metody ZO pozostają głównie przy fine-tuningu i są uznawane za niepraktyczne do treningu głębokich sieci od zera (wyciąg) — [arXiv 2602.10607](https://arxiv.org/html/2602.10607)

### Inferences
- Jeden krok forward gradient z K stycznymi to ~K+1 przebiegów w przód; Split-FG z K=4 kosztuje 3.2× kroku BP i daje 2.6× gorszą perplexity niż słabo strojony BP (5.1× gorszą niż strojony) — w modelu 16M. Wynik jest poniżej poziomu modelu bigramowego.
- Zysk pamięci forward-mode jest zmierzony, ale skromny w małej skali (−34.5% w GPT 16M); u Baydina „virtually no difference”. Duży zysk (12×) pokazano tylko w MeZO dla fine-tuningu.
- MeZO: przy 2 przebiegach w przód na krok i 32–100× większej liczbie kroków łączna liczba przebiegów w przód to ~64–200× liczby kroków FT (moja arytmetyka); bilans GPU-godzin ratuje brak przebiegu wstecz i mniejsza liczba GPU.
- Jedyny działający w skali ImageNet32 wariant FG używa kierunków z lokalnych strat (czyli lokalnego backpropu), a nie losowych.

### Gaps
- Brak wyników ZO/FG dla pretreningu LM > 16M parametrów od zera.
- DeepZero nie podaje czasu ściennego vs BP dla ResNet-20; liczba zapytań na iterację przy 90% rzadkości (~27K) to wyprowadzenie, nie liczba z pracy.
- Nie odczytano liczbowych wyników pracy o hierarchicznym ZO (2602.10607).

## 7. Uczenie rekurencyjne online: e-prop, RTRL i przybliżenia (UORO, SnAp, KF-RTRL), prace 2023–2026

### Takeaway
Dokładny RTRL kosztuje O(n⁴) czasu i O(n³) pamięci, więc praktyczne są tylko architektury z rekurencją diagonalną/elementową w jednej warstwie (eLSTM, LRU, RTU), gdzie koszt to ~2× inferencji, a strata do BPTT wynosi 1–4 pp (LRA). e-prop ma koszt rzędu BPTT bez przechowywania historii i zmierzoną realizację krzemową (<150 µW trening), ale jakościowo ustępuje BPTT (TIMIT 0.629 vs 0.671).

### Cited Findings
**Złożoność**
- RTRL dla w pełni rekurencyjnej sieci: czas O(N⁴), pamięć O(N³) na krok; eLSTM (rekurencja elementowa): O(N²) czasu i pamięci; dwie warstwy czynią RTRL ponownie nieobliczalnym; L warstw wymaga L(L+1)/2 macierzy wrażliwości — [Irie, Gopalakrishnan, Schmidhuber 2023](https://ar5iv.labs.arxiv.org/html/2305.19044)
- Tab. 1 SnAp (pamięć / czas na krok; k = stan, p = parametry, d = gęstość): BPTT Tk+p / k²+p; UORO k+p / k²+p; RTRL k+kp / k²+k²p; SnAp-1 k+dp / d(k²+p); KF-RTRL i OK podnoszą koszt do O(k³) — [SnAp, Menick et al.](https://ar5iv.labs.arxiv.org/html/2006.07232)
- Zmierzone FLOPs SnAp vs BPTT: SnAp-1 1× (GRU), 2× (LSTM); SnAp-2 597× (GRU 128, 75% rzadkości), 183× (256, 93.8%), 44.8× (512, 98.4%); SnAp-3 582–1024× (GRU) — [SnAp, Tab. 3](https://ar5iv.labs.arxiv.org/html/2006.07232)
- RTRL z rzadkością aktywności i parametrów (Subramoney 2023): koszt ω̃²β̃²n²p, czyli ~1% operacji gęstego RTRL przy 80% rzadkości parametrów i 50% rzadkości wstecznej — wynik analityczny; jedyny eksperyment: 16 jednostek EGRU, spirale 2D; „given the appropriate hardware substrate” — [arXiv 2303.05641](https://ar5iv.labs.arxiv.org/html/2303.05641)

**Jakość vs BPTT**
- SnAp, WikiText-103 znakowo: SnAp-1 lepszy od RFLO i UORO; UORO nie przebija nawet braku treningu wag rekurencyjnych; przy 75% rzadkości SnAp-1/2 „closely match BPTT” (liczby tylko na wykresie); obciążenie SnAp rośnie w trakcie treningu (udział przechwyconej wielkości wpływu SnAp-1: 73% → 6% po 100k kroków) — [SnAp, Fig. 3, Tab. 4](https://ar5iv.labs.arxiv.org/html/2006.07232)
- Zucchet et al. 2023 (LRU z diagonalną rekurencją zespoloną, 4 warstwy): metoda „merely doubles the memory and computational requirements of a single inference pass”; LRA: sCIFAR 79.59 vs 83.40 BPTT; IMDB 86.48 vs 87.69; ListOps 37.62 vs 39.75; sam „spatial backprop” 58.20 / 83.50 / 32.02 — [arXiv 2305.15947, Tab. 2](https://ar5iv.labs.arxiv.org/html/2305.15947)
- Tamże, zadanie kopiowania (strata treningowa): metoda 8.44×10⁻³ vs BPTT 7.59×10⁻⁶; między warstwami nadal używany jest backprop przestrzenny, a obciążenie rośnie z głębokością; czas treningu 36 / 10 / 40 h (RTX 3090) — [arXiv 2305.15947, Tab. 1](https://ar5iv.labs.arxiv.org/html/2305.15947)
- Irie et al., RL (DMLab-30, <1.2B klatek), wynik RTRL vs TBPTT: rooms_watermaze 40.2 vs 15.8 (M=10), 52.3 vs 44.5 (M=50), 54.8 vs 45.6 (M=100); IMPALA przy 10B klatek 47.0; „no task actually absolutely requires RTRL in practice” poza watermaze; część wizyjna trenowana TBPTT, bo RTRL dla niej „is intractable” — [arXiv 2305.19044, Tab. 1](https://ar5iv.labs.arxiv.org/html/2305.19044)
- Recurrent Trace Units (NeurIPS 2024): RTRL liniowy w wymiarze ukrytym; przy budżecie 15 000 FLOPs RTU przewyższają GRU i LRU z T-BPTT (trace conditioning); w MuJoCo-POMDP (PPO, ~24k parametrów rekurencyjnych) RTU lepsze we wszystkich środowiskach; ograniczenie: rekurencja wielowarstwowa — [arXiv 2409.01449](https://ar5iv.labs.arxiv.org/html/2409.01449)
- 2026 (niezależny preprint): na zadaniach z rzadkim nadzorem (copy, adding) wszystkie warianty RTRL, w tym pełny, degradują przez dryf numeryczny; rzadka propagacja stabilniejsza na atraktorze Lorenza (CV 13% vs 88%) (wyciąg) — [arXiv 2603.15195](https://arxiv.org/abs/2603.15195)
- 2025–2026: RTRL dla diagonalnych SSM/LRU stosowany do dostrajania online na sprzęcie wbudowanym (predykcja emisji) i w sterowaniu pojazdem; brak bezpośrednich benchmarków RTRL vs BPTT dla Mamby (wyciąg) — [arXiv 2508.00804](https://arxiv.org/abs/2508.00804); [arXiv 2602.02236](https://arxiv.org/html/2602.02236v3)

**e-prop**
- Preprint e-prop (Bellec et al. 2019): TIMIT, dokładność LSNN: e-prop 1 0.629, z symetrycznym sprzężeniem 0.651, BPTT 0.671; tylko odczyt 0.529; najlepszy LSTM 0.704 — [arXiv 1901.09049](https://ar5iv.labs.arxiv.org/html/1901.09049)
- Tamże, predykcja słów (200 jednostek LSTM, słownik 10k), perplexity: BPTT(Δt=20) 113; BPTT(Δt=4) 121; synthetic gradients 118; e-prop 1 115; e-prop 3 113 — [arXiv 1901.09049](https://ar5iv.labs.arxiv.org/html/1901.09049)
- Tamże, złożoność: RTRL O(n⁴) mnożeń; BPTT i e-prop O(n²) (ślady kwalifikowalności n×n); e-prop nie przechowuje historii stanów; twierdzenia o energii na Loihi/SpiNNaker są jakościowe, bez liczb — [arXiv 1901.09049](https://ar5iv.labs.arxiv.org/html/1901.09049)
- Zmierzony krzem: ReckOn (28 nm, 0.45 mm², spikująca RNN z uczeniem on-chip): budżet mocy treningu <150 µW, narzut pamięci 0.8%; zadania: nawigacja, gesty, słowa kluczowe — [Frenkel & Indiveri, arXiv 2208.09759](https://arxiv.org/abs/2208.09759)

### Inferences
- Nisza z mierzalną przewagą: pamięć O(1) w długości sekwencji przy uczeniu w pełni online dla jednowarstwowych modeli diagonalnych (koszt ~2× inferencji) i małych sieci RL; przewaga nad TBPTT rośnie przy krótkim oknie obcięcia (watermaze: 40.2 vs 15.8 przy M=10).
- Głębokość jest wąskim gardłem wszystkich metod RTRL: wielowarstwowość wymaga albo przybliżenia (stop-gradient między warstwami), albo backpropu przestrzennego, co przenosi je do klasy „lokalne w czasie, nielokalne w głębokości”.
- SnAp-2 jest tańszy od BPTT dopiero przy rzadkości ≥98–99%; przy 75% kosztuje ~600× FLOPs.
- ReckOn to jedyna znaleziona liczba energii zmierzona w krzemie dla reguły typu e-prop; dotyczy sieci rzędu setek neuronów, nie modeli językowych.

### Gaps
- Wersja Nature Communications e-prop (2020; Atari, TIMIT sekwencyjny) niedostępna dla automatu (przekierowanie do logowania) — liczby pochodzą z preprintu arXiv 1901.09049.
- Brak wyników RTRL/e-prop dla LM > kilkuset jednostek z lat 2024–2026.
- Reguła uczenia w ReckOn (zmodyfikowany e-prop) i dokładności zadań nie zostały potwierdzone z abstraktu.

## 8. Czy jakakolwiek reguła bez backpropu wytrenowała od zera model językowy porównywalny z małym GPT?

### Takeaway
Nie. W klasie GPT-2-small (124M) najlepsza w pełni lokalna reguła (lokalna entropia krzyżowa na warstwę) osiąga perplexity 42 vs 28 dla BP, FF 258; DFA daje 52 vs 29.8 w modelu 6-warstwowym; forward gradient 387 vs 150 w modelu 16M. Blisko BP (3–6% perplexity przy 2B) są tylko metody blokowe, które używają backpropu wewnątrz 2–4 bloków.

### Cited Findings
- FF i lokalna CE na OpenWebText, model 124M (L=12), budżet 2.48B tokenów: BP 28 / FFA 258 / LCE 42 perplexity; przy 7M: 138 / 516 / 166; luka rośnie ze skalą — [arXiv 2609.33240, Tab. 2](https://arxiv.org/html/2609.33240v1)
- DFA, Transformer 6 warstw, WikiText-103: 52.0 vs 29.8 (BP) — [arXiv 2006.12878, Tab. 5](https://ar5iv.labs.arxiv.org/html/2006.12878)
- DFA, dekodery 57M–509M: nigdy nie jest korzystniejszy obliczeniowo od BP; luka rośnie ze skalą — [arXiv 2210.14593](https://ar5iv.labs.arxiv.org/html/2210.14593)
- NDFA (uczone sprzężenie), WikiText-2: 87.96 vs 84.02 (BP), DFA 229.64 — mały model i mały zbiór — [arXiv 2610.36718, Tab. 9](https://arxiv.org/html/2610.36718)
- Forward gradient, GPT 16.1M, WikiText-103: Split-FG 386.70 vs BP 149.61 (strojony BP 75.5; bigram 198.12), 3.2× czasu kroku, −34.5% pamięci — [arXiv 2607.16612](https://arxiv.org/html/2607.16612)
- Predictive coding, 2 bloki Transformera, 1 głowa, hidden 128, 200k zdań z 1B Word: masked LM iPC 106.19±10.54 vs BP 120.02±13.19 (BP zbiegł w 7/10 ziaren), PC 523.08; conditional LM iPC 142.54 vs BP 113.32, PC 206.34 — [iPC, Tab. 3](https://ar5iv.labs.arxiv.org/html/2212.00720)
- PC z rozkładami niegaussowskimi, 1 blok, hidden 128: ~176 vs ~163 (BP); standardowy PC ~590 (wyciąg) — [arXiv 2211.03481](https://arxiv.org/pdf/2211.03481)
- e-prop, 200 LSTM, słownik 10k: 115 vs 113 (BPTT) — [arXiv 1901.09049](https://ar5iv.labs.arxiv.org/html/1901.09049)
- Blokowe (backprop wewnątrz bloków): SOLO 2B: 21.57 (K=2) / 22.21 (K=4) vs 20.93 BP; zero-shot średnio 45.8 / 45.3 vs 46.1 — [arXiv 2609.35440, Tab. 2](https://arxiv.org/html/2609.35440)
- Blokowe, 400M: luka NLL +0.027 (K=2) do +0.062 (K=4) nat/token przy ~1.9–2.0× mniejszej pamięci szczytowej i +38.7–47.7% FLOPs — [arXiv 2610.04867](https://arxiv.org/html/2610.04867)

### Inferences
- Ranking luki do BP dla LM od zera (moja arytmetyka na podstawie powyższych): bloki z BP wewnątrz, K=2: ×1.03; K=4: ×1.06–1.11; lokalna CE na warstwę (124M): ×1.5; DFA (6 warstw): ×1.74; forward gradient (16M): ×2.6–5.1; FF (124M): ×9.2.
- Im bardziej reguła lokalna i „bez backpropu”, tym większa luka i tym szybciej rośnie ze skalą; jedyny trend malejący ze skalą pokazano dla metod blokowych przy K=4 (11.2% → 6.1%; +0.132 → +0.112 nat).
- Wyniki PC/iPC na LM są w skali zabawkowej (2 bloki, d=128) i z niestabilnym baseline’em BP; nie dają podstaw do ekstrapolacji na GPT.
- Żadna z tych prac nie raportuje łącznego kosztu (FLOPs lub energia) niższego niż BP przy równej jakości LM; zmierzone zyski to pamięć (0.38–0.89× w SOLO; 0.65× w Split-FG).

### Gaps
- Wyszukiwanie nie zwróciło żadnej pracy trenującej model klasy GPT regułą PC lub EP z raportowaną perplexity (stan XII 2026); największy znaleziony LM trenowany PC to 2 bloki, d=128. To brak dowodu, nie dowód niemożliwości.
- Brak wyników na TinyStories dla reguł bez backpropu (wyszukiwanie nie zwróciło żadnej pracy).
- Brak bpc dla nowoczesnych znakowych LM trenowanych bez backpropu; SnAp podaje krzywe bez liczb.
- Prace z IX–X 2026 (SOLO, Price of Locality, Greedy LL, NDFA) to świeże preprinty lub prace warsztatowe; brak niezależnych replikacji.
