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
