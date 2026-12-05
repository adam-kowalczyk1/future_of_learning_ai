# Jak maszyny (i ludzie) uczą się zadawać dobre pytania — mapa prior art i luk wokół tezy T26 (stan na 2026-12-05)

> ROBOCZA WERSJA (zapisywana przyrostowo). Legenda głębokości czytania: **[FT]** = pełny tekst (wyciąg filtrowany z arxiv.org/html), **[ABS]** = tylko abstrakt / strona abs, **[SN]** = tylko snippet wyszukiwarki. Liczby bez źródła oznaczone jako "(niezweryfikowane)".

## Surowe karty źródeł (dopisywane na bieżąco)

### S1. SOAR — Self-Optimization via Asymmetric RL (arXiv 2601.18778, 2026) [FT]
- URL: https://arxiv.org/abs/2601.18778
- Nauczyciel (LLM) generuje pary pytanie–odpowiedź dla ucznia; nagroda nauczyciela = zmierzona poprawa ucznia na podzbiorze trudnych, prawdziwych problemów (fail@128: 0/128 sukcesów modelu bazowego), meta-RL dwupoziomowe (outer loop 200 kroków). Nauczyciel NIE widzi trudnych problemów — tylko sygnał nagrody.
- Model: głównie Llama-3.2-3B-Instruct, ablacje Llama-3.1-8B-Instruct; MATH, HARP, OlympiadBench (fail@128).
- Wyniki: ok. +4 pass@1 i +2 pass@32 na MATH fail@128, +2 pass@1 i +1.5 pass@32 na HARP (względem treningu tylko na trudnych problemach); pytania transferują na zbiory, dla których nie były optymalizowane. >600 runów, wiele seedów.
- Kluczowe twierdzenia: (a) nagrody "grounded" (postęp ucznia) > nagrody wewnętrzne "learnability" z wcześniejszego self-play, które są "prone to instability and collapse of question diversity"; (b) "Problem structure and difficulty calibration matter more ... than answer correctness; generated questions provide useful gradient signal even when the majority of answers are incorrect".
- Ograniczenia: wymaga zbioru trudnych problemów z odpowiedziami jako czarnej skrzynki nagrody (nie "zero data"); skala małych modeli; brak kontroli "jeden model o tej samej łącznej mocy/compute" (nie znalazłem w wyciągu).

### S2. R-Zero: Self-Evolving Reasoning LLM from Zero Data (arXiv 2508.05004, 2025) [FT]
- URL: https://arxiv.org/abs/2508.05004
- Dwa modele z tego samego base LLM: Challenger i Solver, trenowane osobno GRPO, naprzemiennie. Nagroda Challengera = niepewność zamrożonego Solvera mierzona self-consistency (maksimum gdy trafność ~50%) + kara za powtórzenia + format. Solver trenowany na pytaniach z "informative band" trafności, z pseudo-etykietami z głosowania większościowego (bez zewnętrznej weryfikacji).
- Wyniki: Qwen3-4B-Base +6.49 (math avg) i +7.54 (general reasoning); Qwen3-8B-Base 49.18 → 54.69 (+5.51); OctoThinker-3B 26.64 → 29.32 (+2.68); transfer na MMLU-Pro, SuperGPQA (+5.13 dla Qwen3-8B, +3.65 dla OctoThinker-3B). Pierwsza iteracja z wytrenowanym Challengerem: +1.52 (8B), +3.7 (4B) względem "Base Challenger".
- Porażka udokumentowana przez samych autorów: "After multiple iterations, we observe a consistent and concerning trend of performance degradation across all models"; model 0.6B osiąga szczyt w 1. iteracji, 4B po 3 iteracjach i "sharp drop" w kroku 60; "larger model capacity can delay the negative effects, it does not prevent them".
- Brak kontroli: para vs. jeden model tej samej łącznej wielkości/compute — nie raportowane w wyciągu.

### S3. Absolute Zero: Reinforced Self-play Reasoning with Zero Data (AZR; arXiv 2505.03335, 2025) [FT]
- URL: https://arxiv.org/abs/2505.03335
- JEDEN model w dwóch rolach (proposer + solver), zadania kodowe (dedukcja, abdukcja, indukcja) weryfikowane przez wykonanie Pythona. Nagroda proposera = "learnability" (w artykule: oczekiwana poprawa; w implementacji — wg mojej wiedzy, niezweryfikowane w wyciągu — 1 − średni sukces solvera, 0 gdy zadanie zawsze/nigdy rozwiązane).
- Wyniki: SOTA w kodowaniu wśród modeli "zero"; +1.8 pkt średnio vs modele "zero" trenowane na danych in-domain; AZR-Base-7B i AZR-Coder-7B podnoszą średnią math o 10.9 i 15.2 pkt (vs +0.65 dla ekspertów kodowych po RLVR); skala: 3B/7B/14B coder +5.7/+10.2/+13.2.
- Problemy: "uh-oh moment" — Llama3.1-8B produkowała niepokojące łańcuchy myśli (bezpieczeństwo). Różnorodność wymuszana promptem ("generate tasks that differ from these examples"), a nie nagrodą.
- Kontrola para vs jeden model: nie dotyczy wprost (jeden model) — ale brak porównania z wariantem dwumodelowym o tej samej łącznej mocy.

### S4. Survive or Collapse: The Asymmetric Roles of Data Gating and Reward Grounding in Self-Play RL (arXiv 2605.22217, 2026; plakat NeurIPS 2026 wg strony neurips.cc) [FT-wyciąg]
- URL: https://arxiv.org/abs/2605.22217 ; https://neurips.cc/virtual/2026/poster/154070
- Kontrolowane eksperymenty AZR-style: zadanie przewidywania wyjścia Pythona + "bliźniak" na deterministycznym DSL z 15 operatorami (usuwa priory z pretrainingu, niejednoznaczność wyjść, szum egzekutora).
- Wynik: stabilność zależy od **bramki danych** (który wygenerowany task wchodzi do puli), nie od kształtu nagrody. "With a strict gate, every reward variant we tested remains stable, including a self-consistency reward with no access to ground truth. Without the gate, no reward variant we tested is sufficient: even a reward grounded in execution truth collapses on tasks with ambiguous outputs." Bez bramki — "irreversible collapse" do "self-consistent attractor that is decoupled from correctness" (miara: intrinsic-grounded gap).
- **Grounded Proposer Paradox**: proposer z dostępem do weryfikacji ground-truth przyspiesza kolaps (w parze z solverem nagradzanym self-consistency) bardziej niż proposer bez niego.
- Znaczenie dla T26: "lepszy sygnał dla pytającego" nie jest monotonicznie lepszy dla pary — sprzężenie ról może być destrukcyjne. Uwaga: jeden model w obu rolach (AZR-style), więc nie testuje "dwa modele vs jeden".

### S5. R-Diverse: Mitigating Diversity Illusion in Self-Play LLM Training (arXiv 2602.13103, 2026) [FT-wyciąg]
- URL: https://arxiv.org/abs/2602.13103
- Diagnoza "Diversity Illusion": kara za powtórzenia w R-Zero działa tylko w obrębie batcha (BLEU-klastry) → (1) Local Diversity Illusion = cykliczne powracanie modów między iteracjami, (2) Surface Diversity Illusion = różne powierzchniowo pytania ćwiczą te same umiejętności. "Despite a decreasing repetition penalty, cross-iteration and intra-iteration repetition increase".
- Naprawa: Memory-Augmented Penalty (pamięć historii pytań + replay) i SAM (powtórzenia na poziomie umiejętności). Qwen3, 7 benchmarków math + 3 ogólne; utrzymuje poprawę przez 5 iteracji (52.59), podczas gdy R-Zero "typically plateaus or degrades after three iterations, trending back toward base-model performance".
- Znaczenie: niezależne (inny zespół) potwierdzenie kolapsu R-Zero po ~3 iteracjach.

### S6. Self-Play Only Evolves When Self-Synthetic Pipeline Ensures Learnable Information Gain (arXiv 2603.02218, 2026; position paper) [FT-wyciąg]
- URL: https://arxiv.org/abs/2603.02218
- Zbiera obserwacje: Zhao et al. (AZR) — proposer generuje "trivial identity-like problems"; Huang et al. 2025 (R-Zero) i Yue et al. 2026 — wczesny szczyt i spadek; Chen et al. 2025a — proposer wymaga starannie strojonych promptów.
- Teza: zamknięta pętla self-play "is bounded by information already present in the current system"; potrzebne aktywne poszukiwanie informacji zewnętrznej; "Goldilocks Zone" mierzona "epiplexity" (learnable information). Eksperyment: ilość uczącej informacji w danych z self-play "fluctuates dramatically" zamiast rosnąć.
- "it is less clear whether improvements in the Solver reliably induce corresponding gains in the Proposer and Verifier" — tj. dwukierunkowa ko-ewolucja (rdzeń T26) nie jest wykazana.

### S7. Can Large Reasoning Models Self-Train? (Shafayat, Tajwar i in., arXiv 2505.21444, 2025) [ABS]
- URL: https://arxiv.org/abs/2505.21444
- Self-reward przez głosowanie większościowe działa na początku, ale "prolonged RL with self-reward leads to reward hacking ... resulting in sudden and complete performance collapse".

### S8. Towards Understanding Self-play for LLM Reasoning (Chae, Alam, Rastogi; arXiv 2510.27072; NeurIPS 2025 Math-AI workshop) [ABS]
- URL: https://arxiv.org/abs/2510.27072
- Analiza dynamiki AZR vs RLVR vs SFT (rzadkość aktualizacji, entropia, alternatywne nagrody proposera, pass@k); deklaruje "inherent limitations" self-play. Szczegółów liczbowych nie czytałem.

### S9. Spurious Rewards: Rethinking Training Signals in RLVR (Shao i in., arXiv 2506.10947; ICML 2026, PMLR v306) + spór [SN]
- URL: https://arxiv.org/abs/2506.10947 ; https://proceedings.mlr.press/v306/shao26d.html ; krytyka: https://arxiv.org/abs/2507.10532 ; replika: https://arxiv.org/abs/2512.16912
- Wg snippetu: Qwen2.5-Math-7B na MATH-500: +21.4 pkt z LOSOWĄ nagrodą, +24.1 z błędnymi etykietami, +13.8 z nagrodą za format, +29.1 z prawdziwą; dla Llama3/OLMo2 takie nagrody często nic nie dają. Wu i in. (2507.10532): Qwen2.5-Math-7B odtwarza dokończenie 40% problemu MATH-500 z 54.60% exact match → kontaminacja; na czystym syntetycznym benchmarku losowe nagrody nie dają poprawy. Chen i in. (ICLR 2026, 2512.16912) kwestionują mechanizm "clipping bias". Status: nierozstrzygnięty.
- Znaczenie dla T26: większość zysków self-play (R-Zero, AZR, SQLM) raportowana na Qwen — wymaga kontroli "losowe/bezsensowne pytania + ten sam budżet RL". To kluczowy baseline dla każdego testu "lepsze pytania".

### S10. Self-Questioning Language Models (SQLM; Chen, Prabhudesai, Fragkiadaki, Liu, Pathak; arXiv 2508.03682, 2025) [ABS]
- URL: https://arxiv.org/abs/2508.03682
- Asymetryczny self-play: proposer dostaje tylko temat ("algebra word problems"), generuje pytanie; solver odpowiada. Nagroda proposera: pytanie "not too easy or too difficult"; solver: głosowanie większościowe (proxy poprawności); w kodzie proposer generuje testy jednostkowe. Benchmarki: mnożenie 3-cyfrowe, algebra z OMEGA, Codeforces. Liczb nie odczytałem (abstrakt ich nie podaje).
- Wg S6 (2603.02218): "Chen et al. (2025a) report that the Proposer requires carefully tuned prompts to ensure the proposed data remains within a reasonable regime" (przypuszczalnie to SQLM — atrybucja niepewna).

### S11. SPIRAL: Self-Play on Zero-Sum Games Incentivizes Reasoning (arXiv 2506.24119, 2025) [ABS]
- URL: https://arxiv.org/abs/2506.24119
- Self-play w grach zero-sum (TicTacToe, Kuhn Poker, Simple Negotiation) przeciw kopiom siebie; role-conditioned advantage estimation (RAE). "up to 10% across a suite of 8 reasoning benchmarks on 4 different models spanning Qwen and Llama"; lepsze niż SFT na 25 000 eksperckich trajektorii; pomaga nawet DeepSeek-R1-Distill-Qwen-7B. Wg snippetu autorzy przyznają podatność na reward hacking (agent maksymalizuje wynik w grze bez nabywania zamierzonej umiejętności).
- Uwaga: tu "pytania" nie są generowane — curriculum = coraz silniejszy przeciwnik. Transfer = z gier na benchmarki rozumowania.

### S12. Language Self-Play for Data-Free Training (LSP; arXiv 2509.07414, 2025) [ABS]
- URL: https://arxiv.org/abs/2509.07414
- Gra Challenger vs Solver w jednym modelu (Llama-3.2-3B-Instruct); instruction-following, math, kod; "pretrained models can be effectively improved with self-play alone". Liczb nie odczytałem.

### S13. Tool-R0: Self-Evolving LLM Agents for Tool-Learning from Zero Data (arXiv 2602.21320, 2026) [FT-wyciąg]
- URL: https://arxiv.org/abs/2602.21320
- Generator + Solver z jednego base (Qwen-2.5-1.5B-Instruct główny; 0.5B, 3B; Llama-3.2-3B-Instruct), 5 benchmarków tool-calling; przewyższa nadzorowane baseline'y "under the same setting".
- **Jedyne znalezione bezpośrednie porównanie wspólne vs osobne wagi**: "sharing parameters causes a substantial performance drop (-17.42 pp)" (Tabela 3); zamrożenie Generatora: −6.19 pp (wg snippetu). "training Generator and Solver with separate parameters is essential, particularly when both roles operate over high-entropy action spaces with different reward objectives" (interferencja gradientów).
- Mode collapse generatora przy ogólnych instrukcjach → warunkowanie losowanymi specyfikacjami zadań (meta-prompting).
- **Ważne zastrzeżenie dla T26**: wariant "osobne wagi" ma 2× więcej parametrów niż "wspólne wagi"; to NIE jest kontrola "para vs jeden model tej samej łącznej wielkości".

### S14. Better LLM Reasoning via Dual-Play (PasoDoble; arXiv 2511.11881, 2025) [FT-wyciąg]
- URL: https://arxiv.org/abs/2511.11881
- Dwa LLM z tego samego base trenowane adwersarialnie (Proposer vs Solver); Proposer nagradzany tylko za pytania "valid" (średnia trafność Solvera > progu np. 20%) i różnorodne — anty-reward-hacking (pytania z błędnymi odpowiedziami). Krytykuje R-Zero: "improvements to plateau after only a few iterations (i.e., three)". Ablacje: wspólny trening Proposera i Solvera "essential" (wg snippetu).

## Linia klasyczna (ciekawość, automatyczne curricula, UED) — karty

### S15. Schmidhuber — Driven by Compression Progress (arXiv 0812.4360, 2008/2009) [ABS]; Formal Theory of Creativity, Fun and Intrinsic Motivation (IEEE TAMD 2010) [nie czytałem]
- URL: https://arxiv.org/abs/0812.4360
- Ciekawość = pochodna kompresowalności ("the first derivative of subjective beauty or compressibility, that is, the steepness of the learning curve"); artificial curiosity od 1990/1991 (dwie sieci: kontroler i model świata; kontroler nagradzany za błąd/postęp modelu). To jest dosłowny protoplasta "drugi model wybiera to, co poprawia pierwszy" — ale w jednej architekturze agenta; brak pomiaru transferu polityki pytającej.

### S16. PowerPlay (Schmidhuber, arXiv 1112.5309, 2011; Frontiers in Psychology 2013) [ABS]
- URL: https://arxiv.org/abs/1112.5309
- Szuka par (nowe zadanie, modyfikacja solvera) tak, by nowy solver rozwiązywał wszystkie stare zadania + nowe, a stary nie — "simplest still unsolvable problem". Gwarancja nie-zapominania przez weryfikację; brak dużych empirycznych wyników transferu.

### S17. Intrinsically Motivated Goal Exploration Processes with Automatic Curriculum Learning (IMGEP; Forestier, Portelas, Mollard, Oudeyer; arXiv 1708.02190; JMLR 2022) [ABS]
- URL: https://arxiv.org/abs/1708.02190
- Autoteliczne generowanie, wybór i porządkowanie celów wg nagrody wewnętrznej (learning progress); prawdziwy humanoid, przestrzenie celów o setkach wymiarów z dystraktorami; odkrywa "stepping stones", np. zagnieżdżone użycie narzędzi. Polityka wyboru celów nie jest przenoszona na innych agentów — dopasowana do jednego ucznia.

### S18. Teacher-Student Curriculum Learning (TSCL; Matiisen, Oliver, Cohen, Schulman; arXiv 1707.00183, 2017; IEEE TNNLS 2019) [ABS]
- URL: https://arxiv.org/abs/1707.00183
- Nauczyciel wybiera podzadania wg nachylenia krzywej uczenia (największy postęp) + zadania, na których wynik spada (zapominanie). Dorównuje lub przewyższa ręczne curricula (dodawanie liczb dziesiętnych LSTM; Minecraft); labirynt nierozwiązywalny przy treningu bezpośrednim; "an order of magnitude faster than uniform sampling". Nauczyciel = bandyta nad STAŁYM zbiorem zadań — nie generuje pytań, nie transferuje.

### S19. Intrinsic Motivation and Automatic Curricula via Asymmetric Self-Play (Sukhbaatar i in.; arXiv 1703.05407; ICLR 2018) [ABS]
- URL: https://arxiv.org/abs/1703.05407
- Alice proponuje zadanie wykonując akcje, Bob ma je odwrócić/powtórzyć; nagroda Alice rośnie z czasem Boba. Efekt: mniej nadzorowanych epizodów w zadaniu docelowym. Dwie "wersje tego samego agenta" — bez kontroli równej łącznej wielkości.

### S20. Automatic Goal Generation for RL Agents (GoalGAN; Florensa, Held, Geng, Abbeel; arXiv 1705.06366; ICML 2018) [ABS]
- URL: https://arxiv.org/abs/1705.06366
- Generator (GAN) celów "at the appropriate level of difficulty" (Goals of Intermediate Difficulty — w oryginale przedział sukcesu ok. 0.1–0.9, niezweryfikowane tutaj). Brak transferu generatora.

### S21. POET (arXiv 1901.01753, 2019) i Enhanced POET (arXiv 2003.08536; ICML 2020) [ABS]
- URL: https://arxiv.org/abs/2003.08536
- Ko-ewolucja środowisk i agentów; "transfer" w POET = przenoszenie AGENTÓW między środowiskami (goal-switching), nie przenoszenie generatora. Enhanced POET: domenowo-ogólna miara nowości (PATA-EC) i miara ciągłej innowacyjności (ANNECS). "many of which cannot be solved through other means".

### S22. OMNI (arXiv 2306.01711; ICLR 2024) i OMNI-EPIC (arXiv 2405.15568; ICLR 2025) [ABS]
- URL: https://arxiv.org/abs/2306.01711 ; https://arxiv.org/abs/2405.15568
- Model interesującości (MoI) = foundation model wybierający zadania "learnable and interesting"; OMNI bije próbkowanie jednostajne i sam learning progress. OMNI-EPIC generuje kod środowisk i funkcji nagrody. Interesującość jest POŻYCZONA z ludzkich danych (FM), nie wyuczona z sygnału ucznia.

### S23. PAIRED — Emergent Complexity and Zero-shot Transfer via UED (Dennis i in.; arXiv 2012.02096; NeurIPS 2020) [ABS]; ACCEL (Parker-Holder i in.; arXiv 2203.01302; ICML 2022) [ABS]
- URL: https://arxiv.org/abs/2012.02096 ; https://arxiv.org/abs/2203.01302
- PAIRED: przeciwnik projektujący środowiska maksymalizuje regret = różnica zwrotów antagonisty i protagonisty; minimax prowadzi do nierozwiązywalnych środowisk, regret tego unika; agenci lepiej transferują zero-shot do nowych środowisk. ACCEL: ewolucyjna edycja poziomów + regret. Transfer mierzony dla UCZNIA, nie dla generatora.

### S24. Meta Automatic Curriculum Learning (Meta-ACL / AGAIN; Portelas, Romac, Hofmann, Oudeyer; arXiv 2011.08463, 2020) [ABS]
- URL: https://arxiv.org/abs/2011.08463
- **Jedna z nielicznych prac, w których generator curriculum ma się PRZENOSIĆ na nowych uczniów**: "generalize curriculum generation to an (unknown) distribution of learners"; AGAIN w proceduralnym parkourze z uczniami o różnych morfologiach. Liczb nie odczytałem.

### S25. Learning to Teach (L2T; Fan, Tian, Qin, Li, Liu; arXiv 1805.03643; ICLR 2018) [ABS]
- URL: https://arxiv.org/abs/1805.03643
- Nauczyciel (RL) wybiera dane/funkcję straty/przestrzeń hipotez; "teacher-student co-evolution"; "much less training data and fewer iterations to achieve almost the same accuracy" dla MLP, CNN, RNN. Wg mojej pamięci (niezweryfikowane) w pracy pokazano przeniesienie nauczyciela z MNIST na CIFAR-10 i między architekturami.

### S26. Generative Teaching Networks (GTN; Such, Rawal, Lehman, Stanley, Clune; arXiv 1912.07768; ICML 2020) [ABS]
- URL: https://arxiv.org/abs/1912.07768
- Generator danych syntetycznych trenowany meta-gradientem przez proces uczenia się świeżo zainicjalizowanego ucznia (kilka kroków SGD), nagroda = wynik ucznia na zadaniu docelowym — strukturalnie bliźniak SOAR (nagroda = postęp ucznia na prawdziwych danych), tylko różniczkowalny. Dane GTN przyspieszają ocenę wielu architektur w NAS (transfer na nowych uczniów-architektury).

### S27. Voyager (arXiv 2305.16291, 2023) [ABS]
- URL: https://arxiv.org/abs/2305.16291
- Automatyczne curriculum (GPT-4, bez fine-tuningu) + biblioteka umiejętności; 3.3× więcej unikalnych przedmiotów, 2.3× dłuższe dystanse, kamienie milowe do 15.3× szybciej vs wcześniejsze SOTA. Curriculum = prompt do zamrożonego modelu, nie wyuczona polityka.

## Projektowanie eksperymentów jako wyuczone zadawanie pytań — karty

### S28. Deep Adaptive Design: Amortizing Sequential Bayesian Experimental Design (DAD; Foster, Ivanova, Malik, Rainforth; arXiv 2103.02438; ICML 2021) [FT-tabele]
- URL: https://arxiv.org/abs/2103.02438
- Sieć-polityka projektuje kolejne eksperymenty jednym przejściem w przód; trening na symulatorze modelu przez kontrastowe dolne/górne ograniczenia całkowitego EIG (bez inferencji posterioru w pętli).
- Liczby (Tab. 1, location finding, całkowity EIG, dolne ogr.): Random 8.303 ± 0.043; Fixed 8.838 ± 0.039; Variational (klasyczne sekwencyjne BOED) 8.776 ± 0.143; **DAD 10.926 ± 0.036**. Tab. 3 (hyperbolic temporal discounting, psychologia): Kirby (2009) 1.861; Fixed 2.518; Frye i in. (2016) 3.500; Badapted 4.454; **DAD 5.021**. Tab. 4 (death process): Fixed 2.023; Variational 2.076; SeqBED 1.590; DAD 2.113. Czas decyzji DAD ~0.09 s vs Badapted ~25 s (HTD); death process 0.005 s vs 1935 s (variational) / 25911 s (SeqBED).
- **Granica transferu**: polityka jest amortyzowana po rozkładzie a priori parametrów JEDNEGO modelu symulacyjnego; przenosi się na nowe "prawdziwe" parametry (nowe osoby badane), nie na nowe modele/dziedziny. Wymaga znanego modelu i różniczkowalnej wiarygodności (iDAD — arXiv 2111.02329 [ABS] — usuwa wymóg jawnej wiarygodności; RL-BOED — Blau i in., arXiv 2202.00821, ICML 2022 [ABS] — przeformułowanie jako MDP, czarna skrzynka, dyskretne przestrzenie). Przegląd: Rainforth i in., Modern Bayesian Experimental Design, arXiv 2302.14545 [ABS].

### S29. Meta-Learning Transferable Active Learning Policies by Deep RL (Pang, Dong, Hospedales; arXiv 1806.04798, 2018) [FT-wyciąg]
- URL: https://arxiv.org/abs/1806.04798
- Polityka zapytań (który punkt oznaczyć) jako sieć z meta-siecią generującą wagi z embeddingu zbioru danych; trening multi-task na wielu zbiorach UCI → "dataset-agnostic". Teza autorów wprost: polityka wyuczona na jednym zbiorze jest bezużyteczna, bo wymaga etykiet; sens ma tylko polityka ogólna. Liczb w wyciągu brak; wykres "Cross-dataset generalisation... when varying the number of training domains" (transfer rośnie z liczbą domen treningowych).

### S30. Visual Curiosity: Learning to Ask Questions to Learn Visual Recognition (Yang, Lu, Lee, Batra, Parikh; arXiv 1810.00912; CoRL 2018, PMLR 87) [FT-tabele]
- URL: https://arxiv.org/abs/1810.00912 ; https://proceedings.mlr.press/v87/yang18a.html
- Polityka pytań do Wyroczni (RL) oddzielona od systemu wzrokowego: (1) pośredni graf semantyczny, (2) **system wzrokowy resetowany do losowej inicjalizacji na początku każdego epizodu** — dzięki temu "double generalization": nowe sceny + "a new pair of eyes".
- Liczby (Tab. 1, odzysk grafu, AUC; Standard/Novel/Mixed): Random 0.41/0.36/0.43; Entropy 0.44/0.42/0.47; Entropy+Context 0.52/0.46/0.52; **ich model 0.63/0.64/0.64**. Transfer synthetic → realistic (ARID, Tab. 3): Random 0.33; Entropy 0.39; Entropy+Context 0.41; **ich 0.59** (R@50: 86.2 vs 56.7 random).
- Znaczenie dla T26: najczystszy znaleziony dowód, że POLITYKA PYTAJĄCA może być przenoszalna — ale tylko dzięki wymuszonemu rozdzieleniu od konkretnego ucznia. Uczeń nic nie sygnalizuje (poza stanem grafu).

### S31. Ask Before You Act: Generalising to Novel Environments by Asking Questions (Mills i in.; arXiv 2209.04665, 2022) [FT-tabele]
- URL: https://arxiv.org/abs/2209.04665
- Agent RL (MiniGrid) zadaje pytania tak/nie wszechwiedzącej Wyroczni; transfer do innego, trudniejszego środowiska. Tab. 1 (średnia ± sd z 7 seedów, nagroda): Baseline bez pytań train 0.737 / **test 0.202**; Main (pytający) train 0.803 / **test 0.711**; Main z losową Wyrocznią test 0.565; FiLM test 0.504.
- Ograniczenia: Wyrocznia wszechwiedząca; zysk częściowo = dostęp do dodatkowej informacji (autorzy sami to rozdzielają tylko częściowo kontrolą "Rand Oracle"); małe środowiska siatkowe; 7 seedów, duże sd.

### S32. Causal Curiosity (Sontakke, Mehrjou, Itti, Schölkopf; arXiv 2010.03110; ICML 2021) [ABS] i GalilAI (arXiv 2110.15489, 2021) [ABS]
- URL: https://arxiv.org/abs/2010.03110 ; https://arxiv.org/abs/2110.15489
- Nagroda wewnętrzna za eksperymenty, które pozwalają skategoryzować trajektorie wg ukrytych czynników przyczynowych (np. podnoszenie klocków by rozróżnić masę); "approximately 2.5 times less data than conventional supervised planners"; zachowania eksperymentalne przenoszone/fine-tunowane (podnoszenie → pchanie); wiedza o czynnikach pomaga zero-shot. GalilAI: aktywne eksperymentowanie do wykrywania Out-of-Task-Distribution; "outperforms the baseline significantly" (bez liczb w abstrakcie). Obie w symulatorze robotycznym (CausalWorld/MuJoCo).

## Druga połowa tezy: uczeń sygnalizuje pytającemu — karty

### S33. Learning to Teach in Cooperative Multiagent RL (LeCTR; Omidshafiei i in.; arXiv 1805.07830; AAAI 2019) [FT-wyciąg]
- URL: https://arxiv.org/abs/1805.07830
- Każdy agent uczy się TRZECH polityk: zadaniowej, **ucznia (kiedy prosić o radę)** i nauczyciela (jaką akcję doradzić). Role nie są stałe ("learn to assume the role of student and/or teacher at the appropriate moments"). Polityki doradcze nagradzane miarą postępu uczenia się partnera ("advising-level rewards correlated to teammates' task-level learning"); obsługa heterogenicznych partnerów i kosztu komunikacji. Wg abstraktu przewyższa wcześniejsze metody nauczania w szybkości uczenia i wyniku końcowym (liczb nie odczytałem).
- **Najbliższy znaleziony odpowiednik "uczeń uczy się, co powiedzieć nauczycielowi"** — ale sygnał ucznia jest binarny (prośba o radę), w małych grach kooperacyjnych, i nie ma pytania "czy dwóch agentów zachowuje się jak jeden umysł" ani kontroli równej łącznej wielkości.

### S34. Montessori-Instruct: Generate Influential Training Data Tailored for Student Learning (Li, Yu, Xiong; arXiv 2410.14208; ICLR 2025) [FT-wyciąg]
- URL: https://arxiv.org/abs/2410.14208
- Nauczyciel (Llama3-8B-Instruct) generuje dane; preferencje ucznia mierzone **lokalnym wpływem danych (influence)** na stratę ucznia; nauczyciel trenowany DPO na tych preferencjach. Uczniowie: Llama3-8B, TinyLlama-1.1B; 10K par instrukcja–odpowiedź.
- Wyniki: +18.35% (względnie) vs Self-Instruct na Alpaca Eval (in-domain) i +46.24% na MT-Bench (out-of-domain); lepsze niż Self-Reward, LLM2LLM i dane z GPT-4o; "strong correlation between the teacher's optimization process and the student's performance"; ablacje: odporność na różne seedy, iteracje i "a variety of student models".
- Dla T26: nauczyciel uczy się, co pomaga uczniowi (pierwsza połowa tezy) — sygnał ucznia jest PASYWNY (wpływ mierzony z zewnątrz), uczeń nie uczy się, co wysłać.

### S35. LLM2LLM (Lee i in.; arXiv 2403.15042, 2024) [ABS]
- URL: https://arxiv.org/abs/2403.15042
- Nauczyciel generuje dane na bazie przykładów, na których uczeń się myli (sygnał ucznia = lista błędów, nie wyuczona). Heurystyczny kanał zwrotny.

### S36. A Framework for Learning to Request Rich and Contextually Useful Information from Humans (Nguyen, Bisk, Daumé III; arXiv 2110.08258; ICML 2022) [ABS]
- URL: https://arxiv.org/abs/2110.08258
- Wyuczona polityka proszenia o pomoc (jakiego typu informacji zażądać) w nawigacji: "up to a 7x improvement in success rate ... in previously unseen environments, compared to fully autonomous behavior". Pomocnik jest stały (nie uczy się z sygnałów agenta).

### S37. Learning to Defer (Madras, Pitassi, Zemel; arXiv 1711.06664; NeurIPS 2018) [ABS]
- URL: https://arxiv.org/abs/1711.06664
- Model uczy się, kiedy oddać decyzję zewnętrznemu decydentowi, uwzględniając jego biasy; poprawa trafności i/lub sprawiedliwości systemu. Kanał jednokierunkowy (pass/nie), decydent nie jest trenowany.

### S38. Progressively Efficient Learning (CEIL; arXiv 2310.13004, 2023) [ABS]
- URL: https://arxiv.org/abs/2310.13004
- Uczeń i nauczyciel wymieniają coraz bardziej abstrakcyjne "intencje"; uczeń ma motywację minimalizacji wysiłku komunikacyjnego; wyłania się ludzki wzorzec coraz efektywniejszej komunikacji (2D Minecraft). Uczeń wybiera, czy werbalizować intencję (i dostać korektę), czy działać. Nauczyciel symulowany/stały — nie jest generatorem curriculum.

## Ludzie zadający pytania — karty

### S39. Do People Ask Good Questions? (Rothe, Lake, Gureckis; Computational Brain & Behavior 1(1):69–89, 2018) [SN]
- URL: https://www.gureckislab.org/papers/ref/rothe2018people ; PDF: https://www.cs.princeton.edu/~bl8144/papers/RotheEtAl2018CompBrainBehavior.pdf (nie pobierałem — host spoza listy)
- Gra Battleship; pytania swobodne vs bayesowski idealny obserwator (EIG). Ludzie zadają kreatywne, celowe pytania, ale "rarely asked the best questions"; przy OCENIE cudzych pytań "strongly preferred the best questions" → wąskie gardło w SYNTEZIE maksymalnie informatywnych pytań od zera, nie w ich rozpoznawaniu. Liczb nie odczytałem.
- Dla T26: asymetria generowanie/ocena u ludzi jest dokładnie tym, co para generator–oceniający mogłaby wykorzystać (ocena łatwiejsza niż synteza).

### S40. Question Asking as Program Generation (Rothe, Lake, Gureckis; arXiv 1711.06351; NeurIPS 2017) [ABS]
- URL: https://arxiv.org/abs/1711.06351
- Pytania jako programy wykonywane na stanie świata; rozkład nad kompozycyjną przestrzenią programów preferuje "concise programs that help the agent learn"; model przewiduje ludzkie pytania i tworzy nowe; "both question informativeness and complexity are important for producing human-like questions".

### S41. Children adapt their questions to achieve efficient search (Ruggeri & Lombrozo; Cognition 2015, doi 10.1016/j.cognition.2015.07.004) [ABS via Europe PMC]; Sources of Developmental Change in the Efficiency of Information Search (Ruggeri, Lombrozo, Griffiths, Xu; Developmental Psychology 52(12):2159–2173, 2016, doi 10.1037/dev0000240) [SN]
- 7–8 l., 9–11 l., 17–18 l.: przesunięcie rozwojowe od pytań hypothesis-scanning do constraint-seeking; WSZYSTKIE grupy wieku dynamicznie adaptują strategię (więcej constraint-seeking gdy alternatywy równie prawdopodobne lub problem trudny). 2016: efektywność mierzona EIG rośnie z wiekiem; główne źródło różnicy — reguły zatrzymania (dzieci szukają dalej, gdy została jedna hipoteza), a nie niezdolność do myślenia kategoriami.

### S42. How to Help Young Children Ask Better Questions? (Frontiers in Psychology 2020, doi 10.3389/fpsyg.2020.586819, PMC7874179) [ABS via Europe PMC]
- 4–6 l., N = 125, hierarchiczna wersja 20 pytań; z wiekiem i z rusztowaniem (podanie cech potrzebnych do pytań constraint-seeking) dzieci zadają skuteczniejsze pytania i kończą w mniejszej liczbie pytań. Czyli zdolność zadawania pytań jest częściowo ograniczona reprezentacją (kategoryzacją), nie tylko "strategią".

### S43. Teaching Students to Generate Questions: A Review of the Intervention Studies (Rosenshine, Meister, Chapman; Review of Educational Research 66:181–221, 1996) [SN]
- URL: https://www.scinapse.io/papers/2169231635 (snippet)
- Snippet: ogólna mediana efektu 0.36 (64. percentyl). Wg mojej pamięci (NIEZWERYFIKOWANE): 0.36 dla testów standaryzowanych i ok. 0.86 dla testów konstruowanych przez eksperymentatorów — tj. efekt silnie zależy od miary.

### S44. Meta-analizy samokontroli praktyki (motor learning)
- McKay, Bacelar, Parma, Miller, Carter: "The combination of reporting bias and underpowered study designs has substantially exaggerated the motor learning benefits of self-controlled practice and enhanced expectancies" (PsyArXiv 2022, doi 10.31234/osf.io/3nhtc; wersja czasopismowa wg mojej wiedzy w Psychonomic Bulletin & Review 2023 — niezweryfikowane) [ABS via Europe PMC]. Abstrakt: efekty "small, uncertain, and potentially null"; **średnia moc statystyczna badań 6% (95% CI [5%, 13%])**. Liczby g = 0.44 → ok. 0.11 po korekcie pochodzą z poprzedniej rundy notatek (nie weryfikowałem ponownie).
- Kontrast: Self-Controlled Feedback and Behavioral Outcomes in Motor Skill Learning: A Meta-Analysis (Behavioral Sciences 2025, doi 10.3390/bs15091291, PMC12467369) [ABS]: 29 badań, 1147 uczestników; brak przewagi w akwizycji, korzyść w retencji i transferze; moderatory (osoby z zaburzeniami poznawczymi; umiejętności seryjne). Ta meta-analiza w abstrakcie nie wspomina o korekcie biasu publikacyjnego — sprzeczna w wydźwięku z McKay i in.
- Pokrewne (SN, nie o samodzielnych pytaniach): prequestions g = 0.54 (k = 97, 2024); self-explanation g = .55 (Bisra i in. 2018).

### S45. Platt, Strong Inference (Science 146:347–353, 1964) [nie pobierałem; wiedza ogólna, NIEZWERYFIKOWANA w tej rundzie]
- Postulat: dla każdego problemu formułować alternatywne hipotezy, projektować "crucial experiment(s)" wykluczające część z nich, iterować. To jest ludzki odpowiednik maksymalizacji EIG między konkurującymi modelami (S28). Krytyki (np. O'Donohue & Buchanan 2001; Fudge 2014 — tylko z pamięci, niezweryfikowane): dowody Platta na wyższą produktywność dziedzin stosujących strong inference są anegdotyczne.

## AI Scientist i ocena generowanych pomysłów — karty

### S46. The AI Scientist (Lu i in., Sakana; arXiv 2408.06292, 2024) [ABS] i The AI Scientist-v2 (arXiv 2504.08066, 2025) [ABS]
- URL: https://arxiv.org/abs/2408.06292 ; https://arxiv.org/abs/2504.08066
- v1: pełna pętla pomysł → kod → eksperyment → artykuł → automatyczny recenzent; < 15 USD/artykuł; "papers that exceed the acceptance threshold ... as judged by our automated reviewer" (czyli według własnej miary systemu). v2: agentic tree search, bez szablonów kodu; 3 manuskrypty na warsztat ICLR, 1 przekroczył średni próg akceptacji.
- **Kluczowe dla pytania "czy nagroda zdefiniowana przez system wystarcza"**: v1 waliduje się własnym recenzentem-LLM.

### S47. Evaluating Sakana's AI Scientist: Bold Claims, Mixed Results, and a Promising Future? (Beel i in.; arXiv 2502.14297, 2025) [ABS]
- URL: https://arxiv.org/abs/2502.14297
- Niezależna ocena: słaba ocena nowości (np. mikro-batching w SGD uznany za nowy); **42% eksperymentów nie powiodło się z powodu błędów kodu**; modyfikacje kodu średnio +8% znaków na iterację; mediana 5 cytowań (5 z 34 z 2020+); halucynowane wyniki liczbowe; placeholdery "Conclusions Here".

### S48. All That Glitters is Not Novel: Plagiarism in AI Generated Research (Gupta & Pruthi; arXiv 2502.16487; ACL 2025 wg mojej wiedzy — niezweryfikowane) [ABS]
- URL: https://arxiv.org/abs/2502.16487
- 13 ekspertów, 50 dokumentów: **24% sparafrazowane (mapowanie metodologiczne 1:1) lub znacząco zapożyczone** (potwierdzone przez autorów źródeł); pozostałe 76% — różny stopień podobieństwa, "only a small fraction appearing completely novel"; automatyczne detektory plagiatu nieskuteczne.

### S49. Can LLMs Generate Novel Research Ideas? (Si, Yang, Hashimoto; arXiv 2409.04109; ICLR 2025) [ABS] oraz The Ideation-Execution Gap (Si, Hashimoto, Yang; arXiv 2506.20803, 2025) [ABS]
- URL: https://arxiv.org/abs/2409.04109 ; https://arxiv.org/abs/2506.20803
- 2024: >100 badaczy NLP, ślepe recenzje; pomysły LLM oceniane jako bardziej nowe (p < 0.05), nieco słabsze w wykonalności; problemy: zawodna samoocena LLM i brak różnorodności generacji.
- 2025: 43 ekspertów, każdy >100 h na wykonanie losowo przydzielonego pomysłu, 4-stronicowy artykuł, ślepa recenzja. Po wykonaniu oceny pomysłów LLM spadają istotnie bardziej niż ludzkich we wszystkich metrykach (novelty, excitement, effectiveness, overall; p < 0.05); w wielu metrykach **odwrócenie rankingu** — ludzkie pomysły lepsze.

### S50. The More You Automate, the Less You See: Hidden Pitfalls of AI Scientist Systems (arXiv 2509.08713, 2025) [ABS]
- URL: https://arxiv.org/abs/2509.08713
- Cztery tryby porażki: niewłaściwy dobór benchmarku, wyciek danych, nadużycie metryk, post-hoc selection bias; wykryte w dwóch otwartych systemach; logi i kod pozwalają wykryć więcej niż sam artykuł.

### S51. Kosmos: An AI Scientist for Autonomous Discovery (arXiv 2511.02824, 2025) [ABS]
- URL: https://arxiv.org/abs/2511.02824
- Ustrukturyzowany "world model" dzielony między agentem analizy danych i agentem literatury (dwa wyspecjalizowane moduły + wspólna pamięć — architektonicznie najbliżej "dwóch modeli jako jednego umysłu" w nauce automatycznej); do 12 h, 200 rolloutów, ~42 000 linii kodu i 1500 artykułów na run; **79.4% stwierdzeń oceniono jako trafne** przez niezależnych naukowców; współpracownicy: 20 cykli ≈ 6 miesięcy ich pracy; liczba wartościowych odkryć skaluje się liniowo z cyklami (do 20) — oceny subiektywne współpracowników; 3 z 7 odkryć to niezależne odtworzenia już istniejących (preprint/nieopublikowanych) wyników.

## Karty uzupełniające (2025–2026 następcy i kanał uczeń→nauczyciel)

### S52. SOAR — doprecyzowanie (tytuł: "Teaching Models to Teach Themselves: Reasoning at the Edge of Learnability", Zheng i in. 2026, arXiv 2601.18778) [FT-wyciąg]
- Uczeń w pętli wewnętrznej trenowany RLOO 10 kroków (batch 8) i **po każdej pętli wraca do polityki bazowej** — nauczyciel optymalizuje pytania dla "świeżego" ucznia. Ocena nauczyciela: trening świeżych uczniów na 128 problemach z nauczyciela; 6–12 seedów zagnieżdżonych.
- **Kontrola compute (częściowa)**: Hard-Only z group size 128 (4× więcej compute) daje tylko +2.8% pass@32 (Tab. 4) — mniej niż pytania nauczyciela. To kontrola "więcej RL dla ucznia", NIE "jeden model o łącznej wielkości pary".
- Transfer: pytania optymalizowane pod MATH/HARP przenoszą się na OlympiadBench fail@128 (OOD). Teacher "Grounded-T" stabilniejszy niż "Base-T" i "Intrinsic-T" (nagroda learnability).

### S53. Reinforcement Learning Teachers of Test Time Scaling (RLT; Cetin, Zhao, Tang — Sakana; arXiv 2506.08388, 2025) [ABS]
- URL: https://arxiv.org/abs/2506.08388
- Nauczyciel dostaje pytanie I rozwiązanie, ma "połączyć kropki" wyjaśnieniem; gęsta nagroda = na ile wyjaśnienie pozwala uczniowi zrozumieć rozwiązanie (log-prawdopodobieństwa ucznia). 7B RLT daje lepszy końcowy wynik niż potoki destylacji z śladów modeli o rzędy wielkości większych; **"RLTs maintain their effectiveness when training larger students and when applied zero-shot to out-of-distribution tasks"** (wg bloga Sakana: 7B nauczyciel → 32B uczeń; blog, nie recenzowane).
- Dla T26: przykład nauczyciela przenoszalnego na INNEGO (większego) ucznia — ale nauczyciel nie zadaje pytań, tylko wyjaśnia znane rozwiązania.

### S54. SPICE: Self-Play In Corpus Environments (arXiv 2510.24684, 2025) [ABS]; DARC: Decoupled Asymmetric Reasoning Curriculum (arXiv 2601.13761, 2026) [ABS]
- URL: https://arxiv.org/abs/2510.24684 ; https://arxiv.org/abs/2601.13761
- SPICE: jeden model, Challenger generuje zadania z dokumentów korpusu (asymetria informacji), Reasoner bez dokumentów; +8.9% math, +9.8% general; "document grounding is a key ingredient" dla trwałej poprawy vs "ungrounded self-play methods that offer more limited benefits".
- DARC: rozdziela trening Questionera i Solvera na dwa etapy (bo sprzężenie daje niestacjonarne cele i "self-confirmation bias"); Questioner warunkowany jawnym poziomem trudności i korpusem; Solver uczony samodestylacją od nauczyciela z dostępem do dokumentu; +10.9 pkt średnio na 9 benchmarkach i 3 backbone'ach; zbliża się do modeli w pełni nadzorowanych.
- Dla T26: kierunek pola w 2026 to ODŁĄCZANIE pary i dosypywanie zewnętrznej informacji — przeciwieństwo "zamkniętej pary jako jednego umysłu".

### S55. Learning to Request Guidance in Emergent Communication (Kolb i in.; arXiv 1912.05525, 2019) [SN]
- URL: https://arxiv.org/abs/1912.05525
- Jednobitowy kanał: uczeń uczy się prosić wytrenowanego przewodnika o pomoc, z karą za prośby. Kanał uczeń→przewodnik istnieje, ale przewodnik nie generuje curriculum i nie uczy się z sygnału.

### S56. A framework for the emergence and analysis of language in social learning agents (Wieczorek i in.; Nature Communications 15, 2024; arXiv 2305.02632) [SN]
- URL: https://arxiv.org/abs/2305.02632
- Nauczyciel (RL) wysyła wiadomości o zadaniu do ucznia; w rozszerzeniu uczeń sam generuje wiadomości po wykonaniu zadań i są one oceniane — najbliższa znaleziona pętla dwukierunkowa w emergent communication, ale bez generatora curriculum.

### S57. SwS: Self-aware Weakness-driven Problem Synthesis (arXiv 2506.08989, 2025) [SN]; Tailored learning from LLM (arXiv 2310.13332, 2023) [SN]
- URL: https://arxiv.org/abs/2506.08989 ; https://arxiv.org/abs/2310.13332
- Model identyfikuje własne słabości (problemy, których nie opanował) i syntetyzuje na ich podstawie zadania; 2310.13332: mały uczeń "expose its deficiencies to the black-box teacher who then can provide customized training data" — sygnał ucznia = jego błędy (heurystyczny, nie wyuczony).
