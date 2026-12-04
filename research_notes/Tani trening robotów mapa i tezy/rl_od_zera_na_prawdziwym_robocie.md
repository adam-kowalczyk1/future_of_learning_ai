# RL od zera na prawdziwym robocie: efektywność próbkowa, koszty, patologie, luki (stan na 2026-12-04)

Notatki z przeglądu literatury (bez żadnych eksperymentów). Język: polski; tytuły prac, nazwy metod i słowa kluczowe — dosłownie po angielsku.

**Legenda poziomu lektury** (podana przy każdym źródle):
- **[PEŁNY]** — przeczytany pełny tekst (arXiv HTML / strona proceedings), liczby wzięte z treści;
- **[CZĘŚĆ]** — przeczytany abstrakt + wybrane sekcje pełnego tekstu (wyszukiwanie po słowach kluczowych w pełnym tekście);
- **[ABS]** — tylko abstrakt (arXiv API / strona abs);
- **[SNIPPET]** — tylko wynik wyszukiwarki / cytat w innej pracy; traktować jako niezweryfikowane.

<!-- SEKCJE-PYTAN -->

## Katalog źródeł (tytuł, rok, miejsce, URL, co przeczytano, liczby, ograniczenia)

### A. Systemy uczone na prawdziwym robocie (lokomocja)

**[S01] A Walk in the Park: Learning to Walk in 20 Minutes With Model-Free Reinforcement Learning** — Smith, Kostrikov, Levine, 2022, arXiv:2208.07860. https://arxiv.org/abs/2208.07860 **[PEŁNY]**
- Sprzęt: Unitree A1 (12 DoF), wyłącznie czujniki pokładowe; trening na laptopie Origin EON15-X z jedną kartą NVIDIA RTX 2070.
- Algorytm: SAC z UTD = 20 + regularyzacja krytyka (DroQ: dropout + layer norm), JAX; 1000 losowych kroków na start (~1 min), potem trening synchroniczny: 20 aktualizacji krytyka + 1 aktora między każdą akcją co 0,05 s.
- Liczby: chód w < 20 000 próbek ≈ 17 min danych ≈ 20 min czasu ściennego (4 powtórzenia na płaskim podłożu; po jednym przebiegu na 4 innych terenach). Implementacja JAX z jit: 2400 aktualizacji krytyka/s (odpowiada 120 Hz); „najlepsza implementacja PyTorch” pozwalała tylko na efektywne 7,5 Hz; pierwsza wersja JAX 700 aktualizacji/s (35 kroków/s) — za mało na laptopie.
- Ablacje (symulacja MuJoCo, 10 ziaren): (i) akcje = cele pozycyjne PD w 20 Hz ograniczone do [p−o, p+o] wokół pozy nominalnej (o = [0.2, 0.4, 0.4] rad) — **bez ograniczenia przestrzeni akcji agent „cannot make any progress”**; (ii) tłumienie Kd regulatora PD silnie wpływa na uczenie (Kd=1 niestabilne, Kd=20 nie osiąga prędkości, wybrano 10); (iii) **filtr dolnoprzepustowy na celach PD pogarsza efektywność** („creates a dependency on action history that violates the Markovian assumption”); (iv) SAC UTD=1 vs UTD=20 vs REDQ vs DroQ vs sam layer norm vs sam dropout: „layer norm (even without dropout) leads to even better performance” — wniosek autorów: liczy się *jakakolwiek* odpowiednia regularyzacja umożliwiająca wysokie UTD, nie konkretna technika; (v) aktualizacja po każdym kroku lepsza niż między epizodami.
- Ograniczenia: tylko chód w przód; nagroda z estymatora prędkości (filtr Kalmana) systematycznie zaniża prędkość; w [S04] ci sami autorzy podają, że maks. prędkość osiągnięta tutaj była < 0,1 m/s; jeden przebieg na teren poza płaskim.

**[S02] DayDreamer: World Models for Physical Robot Learning** — Wu, Escontrela, Hafner, Goldberg, Abbeel, 2022 (CoRL 2022), arXiv:2206.14176. https://arxiv.org/abs/2206.14176 **[CZĘŚĆ]**
- Algorytm: DreamerV2 (RSSM + aktor-krytyk w wyobraźni, horyzont H=16, batch wyobraźni 16K na jednym GPU), wątek uczący oddzielony od wątku sterującego; te same hiperparametry na 4 robotach.
- Liczby: Unitree A1 — z leżenia na plecach do chodu w 1 h bez resetów, akcje = kąty silników w 20 Hz realizowane przez PD + filtr Butterwortha; po 1 h adaptacja do popchnięć w 10 min; bazowy SAC nauczył się tylko przewracać. UR5 (obraz, rzadka nagroda, dyskretne akcje, 2 Hz): 2,5 obiektu/min po 8 h. XArm („accessible low-cost 7 DOF”, sterowany ~0,5 Hz, RGB-D): 3,1 obiektu/min po 10 h. Sphero: nawigacja z pikseli < 2 h.
- Ograniczenia: wykres A1 to „a single training run”; brak ziaren; manipulacja wymaga 8–10 h; sprzęt obliczeniowy opisany tylko jako „single GPU”.

**[S03] Gait in Eight: Efficient On-Robot Learning for Omnidirectional Quadruped Locomotion** — Bohlinger i in., 2025, arXiv:2503.08375. https://arxiv.org/abs/2503.08375 **[CZĘŚĆ]**
- Sprzęt: czworonóg HoneyBadger 4.0 (MAB Robotics); trening na **MacBooku Pro M3** podłączonym Ethernetem/ROS 2 (bez dedykowanej karty NVIDIA — autorzy przeciwstawiają to [S01], [S04]).
- Algorytm: **CrossQ** (UTD = 1, BatchNorm w krytyku, bez sieci docelowych); dzięki taniej aktualizacji sterowanie 40 Hz zamiast 20 Hz.
- Liczby: 20 000 kroków = 500 s ≈ 8 min „raw training time” dla chodu w przód; 50 000 kroków dla chodu wielokierunkowego. W symulacji (10 ziaren) CrossQ osiąga dobrą politykę po 1 min, DroQ potrzebuje ~5× więcej czasu; CrossQ ma też najmniej upadków w treningu i najniższą normę zmiany akcji.
- Dwie architektury sterowania: Joint Target Prediction (szybkie, agresywne) vs Central Pattern Generators (stabilne, naturalne).
- Ograniczenia: „actual training duration is significantly longer” (ręczne resety po upadkach, odwracanie robota przy granicy pola, wyzwalacze bezpieczeństwa) — 8 min to czas czystego zbierania danych.

**[S04] Grow Your Limits: Continuous Improvement with Real-World RL for Robotic Locomotion (APRL)** — Smith, Cao, Levine, 2023, arXiv:2310.17634. https://arxiv.org/abs/2310.17634 **[CZĘŚĆ]**
- Sprzęt: Unitree Go1, laptop Origin EON15-X z RTX 2070; cele kątowe do PD (Kp=20, Kd=1), 20 Hz, + filtr dolnoprzepustowy i interpolacja akcji 500 Hz.
- Idea: *adaptive policy regularization* — miękkie ograniczenie przestrzeni akcji, które jest **luzowane w trakcie treningu** zależnie od błędu predykcji modelu dynamiki; do tego resety sieci (przeciw „early overfitting”).
- Liczby/tezy: chód od zera „in minutes”; 1,4× większa prędkość po dalszym treningu niż poprzednia praca; ~2× lepsza średnia prędkość w trudnych sytuacjach (pochylnia, materac, trawa). Autorzy: stałe, twarde ograniczenie akcji przyspiesza start, ale daje nasycenie; w [S01] maks. prędkość < 0,1 m/s. Podejście CMDP (Ha et al.) „still requires many failures”.
- Ograniczenia: jedna platforma, lokomocja; brak analizy OOD w sensie parametrów fizycznych.

### B. Systemy uczone na prawdziwym robocie (manipulacja)

**[S05] SERL: A Software Suite for Sample-Efficient Robotic Reinforcement Learning** — Luo i in., 2024 (ICRA 2024), arXiv:2401.16013. https://arxiv.org/abs/2401.16013 **[CZĘŚĆ]**
- Sprzęt: Franka Panda, 2 kamery nadgarstkowe, „single Nvidia RTX 4090”. Polityka 10 Hz → regulator impedancyjny 1 kHz z *reference limiting* (ograniczenie błędu |e| ≤ Δ na warstwie czasu rzeczywistego zamiast przycinania akcji polityki).
- Algorytm: RLPD (wysokie UTD, symmetric sampling 50/50 dane wcześniejsze/online, layer norm), **ImageNet-pretrained ResNet-10** jako enkoder, 20 demonstracji teleoperowanych, nagroda z klasyfikatora binarnego, opcjonalnie forward-backward (bez resetów).
- Liczby: PCB insertion 20 min, cable routing 31 min, object relocation 105 min (dwie polityki); 100/100 sukcesów; BC na 100 demonstracjach wyraźnie gorsze (RL lepsze 1,7× / 5× / 10×). „Training time includes all computation, resets, and intended stops”.
- Ograniczenia: wymaga demonstracji i pretrenowanego enkodera (małego); randomizacja dotyczy pozy startowej ramienia (obserwacje w układzie względnym), obiekt nieruchomy — patrz [S08].

**[S06] Precise and Dexterous Robotic Manipulation via Human-in-the-Loop Reinforcement Learning (HIL-SERL)** — Luo, Xu, Wu, Levine, 2024 (Science Robotics 2025), arXiv:2410.21845. https://arxiv.org/abs/2410.21845 **[CZĘŚĆ]**
- Sprzęt: Franka (jedno/dwa ramiona), RTX 4090; polityka 10 Hz, impedancja 1000 Hz; osobny krytyk DQN dla dyskretnego chwytaka; ResNet-10 pretrenowany na ImageNet.
- Liczby: prawie 100% sukcesu po 1–2,5 h treningu; średnio +101% sukcesu i 1,8× krótszy cykl niż imitacja (HG-DAgger) przy tej samej liczbie epizodów ludzkich. Wg tabel zebranych w [S08]: IKEA side panel 20 demonstracji, 31 000/36 000 przejść, 2 h/1,75 h; cable clipping 20 demonstracji, 28 000 przejść, 1,25 h.
- **Kluczowa ablacja (Tabela 1b)**: „HIL-SERL no demo no itv” (czyli naprawdę od zera) = **0% na RAM Insertion, Dashboard Assembly i Object Flipping**; „no itv” (same demonstracje) = 48 / 0 / 100 (średnio 49%); pełny HIL-SERL = 100 / 100 / 100. Inne: Diffusion Policy (200 demonstracji) 27/18/56; IBRL 75/0/95; Residual RL 0/0/97; DAPG 8/18/72.
- Ograniczenia (autorzy): brak szerokiej randomizacji i testów generalizacji w nieustrukturyzowanym otoczeniu; niepewne skalowanie do długich horyzontów; człowiek stale w pętli (odsetek interwencji raportowany tylko jako krzywa — uwaga z [S08]).

**[S07] One Demonstration Is Enough for Real-World Robotic Reinforcement Learning (AutoSERL)** — 2026, arXiv:2607.01651. https://arxiv.org/abs/2607.01651 **[PEŁNY]**
- Sprzęt: Franka + 2× RealSense D405 (wkładanie), UR5 + dłoń Inspire + 2× D435 (wieszanie, szuflada); akcja = 6D delta pozy końcówki; rzadka binarna nagroda; epizod ≤ 300 kroków.
- Idea: jedna demonstracja zastępuje człowieka: *sliding window intervention* (ściąganie do trajektorii demonstracji przy odchyleniu > th2 = 2 cm), *safety recovery* (powrót do punktu odzysku i odtworzenie fragmentu demonstracji), **intervention termination** (wyłączenie prowadzenia, gdy epizod kończy się sukcesem przy < l_term = 10 interwencjach).
- Liczby: 6 zadań, 50/50 sukcesów po 8 min (USB, wtyczka), 25–45 min (wieszanie, szuflada); SERL z 20 demonstracjami przy tym samym czasie: 20/50, 0/50, 0/50, 6/50, 0/50, 0/50; czas do 50/50 porównywalny lub krótszy niż HIL-SERL na 5 z 6 zadań (np. 25 vs 60 min, 35 vs 70 min).
- **Ablacja istotna dla „rusztowań”**: bez *intervention termination* wynik osiąga szczyt ok. 19 500 kroków, a potem **spada** („over-reliance on external corrections”); l_term=10 lepsze niż 50. Bez mechanizmu odzysku — gorzej niż zwykły SERL. Trajektoria polityki 54 kroki vs demonstracja 99 kroków (wychodzi poza imitację).
- Ograniczenia: zadania typu „obiekt w dłoni + jeden cel”, tylko 6D delta EE; randomizacja ±3 cm tylko w jednym teście; brak danych o sprzęcie obliczeniowym.

**[S08] Mulligan: Performance-Guided Data Collection for Efficient On-Robot Learning** — Ankile, Dong i in. (Stanford), 2026, arXiv:2610.05882. https://arxiv.org/abs/2610.05882 **[CZĘŚĆ — wstęp, related work, dodatki K.1–K.4, tabele kosztów]**
- Najważniejsze dla nas są **tabele porównawcze i krytyka**: (i) najlepsze wyniki real-world RL uzyskano przy **centymetrowej randomizacji stanu początkowego**: HIL-SERL 8 cm/1° (ramię) lub 4 cm/10° (obiekt); ConRFT 2–3 cm; SERL 10×10–20×20 cm, ale randomizowane jest ramię przy nieruchomym obiekcie, a obserwacje są w układzie końcówki („the observation absorbs the reset by design”). (ii) W symulacji **RLPD: 84% na Square-Narrow, 0% na Square-Broad; HIL-SERL z interwencjami: 94% i 2%**. (iii) „Training time” nie jest porównywalny między pracami: HIL-SERL/ConRFT wliczają ruchy skryptowe, zamierzone postoje i obliczenia; SERL — obliczenia, resety, postoje; RL-100 sumuje 3 etapy. (iv) RL-100: 8–31,5 h robota na zadanie (np. orange juicing: 109 demonstracji + 791 epizodów offline + 990 online = 31,5 h; unscrewing 8 h). (v) ConRFT: 20–30 demonstracji, 80–120 epizodów online, 45–60 min (ale startuje z pretrenowanego VLA). (vi) własny pomiar: czas ścienny sesji ≈ 3× czas nagranej trajektorii (5,2 h sesji na 104 min trajektorii).
- Koszt obliczeń własnych: 801,5 GPU-godzin na 386 przebiegów (H100, L40S, RTX 4500 Ada, A40, A6000).
- Cytuje też: ta sama polityka może spaść z 13/20 do 0/8 „after an unrelated change to the lab”.
- Ograniczenia: praca dotyczy batch-online imitacji+wartości (nie RL od zera); tabele to kompilacja deklaracji innych autorów.

**[S09] Continuous Control with Coarse-to-fine Reinforcement Learning (CQN)** — Seo, Uruç, James, 2024 (CoRL 2024), arXiv:2407.07787. https://arxiv.org/abs/2407.07787 **[CZĘŚĆ]**
- Wartościowy (value-based) RL z dyskretyzacją „coarse-to-fine”; UR5, 20–50 demonstracji, 4 zadania; „within a few minutes of online training”; 50 lub 100 kroków aktualizacji **między epizodami** (żeby uniknąć szarpanych ruchów); pomocnicza strata BC. Symulacja RLBench: jedna karta NVIDIA L4 (72 W), 6,5 h na przebieg.
- Ograniczenia: wymaga demonstracji; wąskie rozkłady stanu początkowego (wg [S08]).

**[S10] MENTOR: Mixture-of-Experts Network with Task-Oriented Perturbation for Visual Reinforcement Learning** — Huang i in., 2024/2025 (ICML 2025), arXiv:2410.14972. https://arxiv.org/abs/2410.14972 **[CZĘŚĆ]**
- Wizualny RL **od zera na prawdziwym robocie** (Franka Panda, RealSense D435, nagroda = odległość od stanu docelowego, losowana poza startowa): Peg Insertion i Cable Routing po 3 h, Tabletop Golf 2 h; średnio 83% sukcesu vs 32% dla DrM; RTX 3090. Wariant z pretrenowanym enkoderem tylko nieznacznie lepszy (0,9/0,8 vs 0,8/0,7 na dwóch zadaniach).
- Składniki: szkielet mixture-of-experts + perturbacja wag zależna od *dormant ratio* (interpolacja wag ku losowej inicjalizacji — odmiana shrink-and-perturb).
- Ograniczenia: gęsta nagroda z pomiaru stanu; niższa przepustowość (FPS) niż bazowe; jedna platforma.

**[S11] EvoHIL: Self-Evolving Reward and Flow-Matched Policy Optimization for Robust Human-in-the-Loop Reinforcement Learning** — 2026, arXiv:2608.03872. https://arxiv.org/abs/2608.03872 **[CZĘŚĆ]**
- Jedyny znaleziony artykuł arXiv z **RL uczonym na prawdziwym SO-101**: HIL-RL (replay RLPD, równe próbkowanie online/prior), 2 zadania na SO-101 (candy pushing, medicine-box stowing; 30 demonstracji, kamery top/side(+wrist), 10 Hz, akcja = xyz końcówki (+chwytak), chunk H=24/E=4) oraz 4 zadania na Franka FR3. Enkoder: **pretrenowany ResNet-10**. Porównania z HIL-SERL, HG-DAgger, BC, IBRL, ACT przy zmianie oświetlenia.
- Ograniczenia: człowiek w pętli + demonstracje + pretrenowany enkoder (nie „od zera”); czasy treningu na SO-101 nie zostały przeze mnie odczytane z tabel; akcje w przestrzeni końcówki, nie surowe cele serw; koszt relightingu 6,8 h GPU na 8000 przejść (Cosmos-Transfer1).

### C. Tani sprzęt klasy SO-100 / SO-101 / Koch

**[S12] Squint: Fast Visual Reinforcement Learning for Sim-to-Real Robotics** — 2026, arXiv:2602.21203. https://arxiv.org/abs/2602.21203 **[CZĘŚĆ]**
- Wizualny SAC w ManiSkill3 (równoległa symulacja, distributional critic, obraz 16×16 „squinting”, layer norm, strojone UTD), **bez demonstracji**, 8 zadań „SO-101 Task Set” z silną randomizacją domeny; trening 15 min na jednej RTX 3090 (większość zadań < 6 min); wdrożenie zero-shot na prawdziwym 5-DoF SO-101: **73/80 = 91,3%** (SAC 65/80, PPO 50/80, DrQ-v2 8/80, BC 38/80; 10 prób/zadanie; wdrażano najlepsze z 5 ziaren). Bez color jitter: 58/80.
- Interfejs: w symulacji 10 Hz, „PD Joint Position Target Delta controller”; na robocie akcje skalowane ×0,15 i częstotliwość potrojona do 30 Hz (świadoma niezgodność sim/real). Profil czasu: 60% aktualizacje gradientowe, 38% symulacja+rendering.
- Ograniczenia: to sim-to-real, nie uczenie na robocie; „najlepsze ziarno” do wdrożenia; brak pomiaru wpływu luzu/tarcia/opóźnienia serw; 5 ziaren w symulacji.

**[S13] Practice Is Not Free: Measuring the Embodied Cost of Reset-Free Robot Practice** — 2026, arXiv:2611.19979. https://arxiv.org/abs/2611.19979 **[CZĘŚĆ — wstęp, sformułowanie, system]**
- Samodzielnie zbudowany SO-101 (serwa Feetech), dwie polityki ACT (52 M parametrów, 43 i 76 demonstracji) resetujące się nawzajem; detektor sukcesu z kamery; **księga kosztów**: czas ścienny, sumaryczna droga kątowa stawów (proxy zużycia), interwencje człowieka. Inferencja na RTX 2060 6 GB, trening na wynajętej RTX 5090 (50 h → 12 h po poprawce kodowania danych).
- Liczby: 51 min czasu robota; 36% vs 27% czasu straconego na porażki dla dwóch reguł (nieistotne statystycznie); porażki nie grupują się; walidacyjna strata rosła, gdy realny sukces rósł; efekt pokrycia: skupienie demonstracji w mniejszym obszarze 8/20 → 10/10.
- Ograniczenia: polityki **zamrożone** (brak uczenia z praktyki) — pętla RL na SO-101 wskazana jako „future work”.

**[S14] NeuralActuator: Neural Actuation Modeling for Robot Dynamics and External Force Perception** — 2026, arXiv:2607.11734. https://arxiv.org/abs/2607.11734 **[CZĘŚĆ]**
- Model aktuatora (Transformer, 1,44 M parametrów, 0,25 ms inferencji) uczony przez różniczkowalną symulację z trajektorii poz, bez pomiaru momentu; platformy: OpenManipulator-X, **SO-101 z serwami STS3215**, Franka. Teza: przybliżenie τ = K_t·I zawodzi na tanich serwach przez „gearbox friction, hysteresis, backlash, current saturation, and thermal drift”.
- Ograniczenia: nie jest to RL; pokazuje jednak, że identyfikacja aktuatora tanich serw jest aktywnym tematem w 2026 r.

**[S15] Lista prac arXiv zawierających „SO-101” (zapytanie API 2026-12-04)** — https://export.arxiv.org/api/query?search_query=all:%22SO-101%22 **[ABS/tytuły]**
- 34 trafienia; przytłaczająca większość to imitacja/VLA (ACT, Diffusion Policy, SmolVLA, π0.5, GR00T), benchmarki (SO-101 Bench, ArmnetBench, LeBox, RoboColosseum), bezpieczeństwo i inferencja na brzegu (np. „Bimanual Manipulation Within an 8 GB Budget … Entry-Level Jetson”, „vla.simd: Efficient CPU Inference”). Prace z RL: tylko [S11] (HIL-RL), [S12] (sim-to-real), [S13] (praktyka bez uczenia). Zapytanie `all:"SO-100" AND all:reinforcement` → 0 trafień; `all:"SO-ARM100" OR all:"SO100" OR all:"SO101"` → 13 trafień, żadnego o RL od zera.

### D. Algorytmy o wysokiej efektywności próbkowej (głównie symulacja)

**[S16] Efficient Online Reinforcement Learning with Offline Data (RLPD)** — Ball, Smith, Kostrikov, Levine, 2023 (ICML 2023), arXiv:2302.02948. https://arxiv.org/abs/2302.02948 **[CZĘŚĆ]**
- Trzy składniki: wysokie UTD, symmetric sampling (50% danych offline w każdym batchu), LayerNorm w krytyku („bounds the values and prevents catastrophic overestimation”), + duży zespół krytyków (random ensemble distillation jak w REDQ). Bez pretreningu offline: „run online RL from scratch with offline data included in a replay buffer”. Do 2,5× lepiej niż wcześniejsze wyniki; autorzy podkreślają, że część wyborów projektowych jest **zależna od środowiska**.
- Ograniczenia: symulacja; na prawdziwym robocie użyty dopiero w [S05]/[S06]; porażka przy szerokim rozkładzie startowym wg [S08].

**[S17] Dropout Q-Functions for Doubly Efficient Reinforcement Learning (DroQ)** — Hiraoka i in., 2021 (ICLR 2022), arXiv:2110.02034. https://arxiv.org/abs/2110.02034 **[ABS + fragmenty]**
- Mały zespół Q z dropoutem i layer norm; efektywność próbkowa porównywalna z REDQ (UTD=20) przy koszcie obliczeń zbliżonym do SAC. REDQ (Chen i in., 2021, arXiv:2101.05982 — **[z pamięci/cytowań, nie czytano]**): zespół N=10, minimum po losowym podzbiorze, UTD=20.

**[S18] CrossQ: Batch Normalization in Deep Reinforcement Learning for Greater Sample Efficiency and Simplicity** — Bhatt i in., 2019/2024 (ICLR 2024), arXiv:1902.05605. https://arxiv.org/abs/1902.05605 **[ABS + fragmenty]**
- UTD = 1, BatchNorm liczony na połączonym batchu (s,a) i (s′,a′), bez sieci docelowych, szersze warstwy krytyka; dorównuje/przewyższa REDQ i DroQ (UTD=20) przy wielokrotnie mniejszym koszcie. Autorzy wprost: wyższe UTD = „higher wallclock time and energy consumption”. Prawdziwy robot wskazany jako praca przyszła (zrealizowane w [S03]).

**[S19] Bigger, Regularized, Optimistic: scaling for compute and sample-efficient continuous control (BRO)** — Nauman i in., 2024 (NeurIPS 2024), arXiv:2405.16158. https://arxiv.org/abs/2405.16158 **[ABS + fragmenty]**
- Duży regularyzowany krytyk (BroNet, ~4,92 M parametrów; 26,31 M nie pomaga), optymistyczna eksploracja, okresowe resety, wysoki replay ratio; 40 zadań (DMC, MetaWorld, MyoSuite), 1 M kroków, 10 ziaren; ~25% szybszy zegarowo niż TD-MPC2; „BRO (Fast)” ma koszt zegarowy zwykłego SAC. Tezy: „algorithmic improvements matter less as the scale increases”; skalowanie aktora nie pomaga. Ograniczenie (autorzy): większy model → większa pamięć i problem z inferencją w czasie rzeczywistym przy wysokiej częstotliwości sterowania.

**[S20] SimBa: Simplicity Bias for Scaling Up Parameters in Deep Reinforcement Learning** — Lee i in., 2024 (ICLR 2025), arXiv:2410.09754. https://arxiv.org/abs/2410.09754 **[ABS + fragmenty]** — normalizacja obserwacji statystykami bieżącymi (RSNorm) + blok rezydualny + layer norm; poprawia SAC, TD-MPC2, PPO, METRA; brak eksperymentów na robocie.

**[S21] Hyperspherical Normalization for Scalable Deep Reinforcement Learning (SimbaV2)** — Lee i in., 2025 (ICML 2025), arXiv:2502.15280. https://arxiv.org/abs/2502.15280 **[ABS + fragmenty]**
- Normalizacja hipersferyczna wag i cech + dystrybucyjny krytyk ze skalowaniem nagrody; 57 zadań (MuJoCo, DMC, MyoSuite, HumanoidBench), 1 M próbek; przy UTD=1 przewyższa TD-MPC2 (0,749 przy UTD=1), Simba (0,818 przy UTD=8) i BRO (0,807 przy UTD=8). **Skaluje się z UTD bez resetów; reset lekko pogarsza** (Simba bez resetu nasyca się). Brak robota.

**[S22] TD-MPC2: Scalable, Robust World Models for Continuous Control** — Hansen, Su, Wang, 2023 (ICLR 2024), arXiv:2310.16828. https://arxiv.org/abs/2310.16828 **[ABS + fragmenty]**
- 104 zadania online, jeden zestaw hiperparametrów; UTD = 1 (dla porównania autorzy podają, że DreamerV3 używa UTD = 512 i ~20 M parametrów); domyślnie 5 M parametrów; agent wielozadaniowy 317 M parametrów = 33 GPU-dni (5 M = 4,2 GPU-dnia na 80 zadaniach). Brak eksperymentów na robocie w tej pracy.

### E. Patologie treningu z wysokim replay ratio

**[S23] The Primacy Bias in Deep Reinforcement Learning** — Nikishin, Schwarzer, D'Oro, Bacon, Courville, 2022 (ICML 2022), arXiv:2205.07802. https://arxiv.org/abs/2205.07802 **[CZĘŚĆ]**
- Definicja: skłonność do nadmiernego polegania na wczesnych interakcjach i ignorowania późniejszych. Eksperyment *heavy priming*: SAC intensywnie trenowany na pierwszych 100 przejściach w quadruped-run „is unable to learn even after collecting hundreds of thousands of new transitions” (10 przebiegów). Lekarstwo: okresowy reset ostatnich warstw (lub całych sieci) przy zachowaniu bufora; SPR +40% przy 4 aktualizacjach/krok; SAC najlepszy przy replay ratio 32, gdzie resety dają > +100%.
- Ograniczenia: Atari 100k i DMC; reset powoduje chwilowe załamanie wyników (istotne dla robota — patrz pytanie 3).

**[S24] The Dormant Neuron Phenomenon in Deep Reinforcement Learning** — Sokar, Agarwal, Castro, Evci, 2023 (ICML 2023), arXiv:2302.12902. https://arxiv.org/abs/2302.12902 **[CZĘŚĆ]**
- Miara: neuron jest τ-dormant, gdy jego znormalizowana średnia aktywacja ≤ τ; odsetek rośnie w trakcie treningu i z replay ratio. Lekarstwo ReDo (recykling uśpionych neuronów) — lepsze niż resety i weight decay dla DQN (17 gier Atari, 5 przebiegów).

**[S25] Overestimation, Overfitting, and Plasticity in Actor-Critic: the Bitter Lesson of Reinforcement Learning** — Nauman i in., 2024 (ICML 2024), arXiv:2403.00514. https://arxiv.org/abs/2403.00514 **[CZĘŚĆ]**
- > 60 wariantów agentów off-policy, 14 zadań z 2 benchmarków. Wnioski: skuteczność konkretnej regularyzacji **zależy od zadania**; layer norm redukuje przeszacowanie skuteczniej niż techniki projektowane do tego celu (Clipped Double Q); pełne resety parametrów wpływają na wskaźniki przeszacowania i przeuczenia bardziej niż metody celowane; dobrze zregularyzowany zwykły SAC rozwiązuje zadania „dog”.

**[S26] Dissecting Deep RL with High Update Ratios: Combatting Value Divergence** — Hussing, Voelcker i in., 2024 (RLC 2024), arXiv:2403.05996. https://arxiv.org/abs/2403.05996 **[CZĘŚĆ]**
- **Spór z [S23]**: powtarzają eksperyment priming i twierdzą, że problemem nie jest nieodwracalne przeuczenie, lecz **dywergencja funkcji wartości** (zawyżone Q także na danych w rozkładzie; przewidywanie akcji OOD + momentum Adama); „contrary to prior work, we find that it is not impossible to learn” po primingu — trwa to tylko bardzo długo. Lekarstwo: unit-ball normalization cech (OFN) pozwala uczyć się przy wysokim UTD **bez resetów**.

**[S27] Revisiting Plasticity in Visual Reinforcement Learning: Data, Modules and Training Stages** — Ma i in., 2023 (ICLR 2024), arXiv:2310.07418. https://arxiv.org/abs/2310.07418 **[CZĘŚĆ]**
- Trzy tezy: (1) data augmentation jest niezbędna do utrzymania plastyczności; (2) wąskim gardłem jest plastyczność **krytyka**; (3) **„without timely intervention in the early stage, the critic's plasticity loss becomes catastrophic and irrecoverable”**, natomiast gdy plastyczność zostanie odzyskana wcześnie, późniejsze interwencje nie są potrzebne („plasticity loss in the later stages is not a critical concern”) — eksperyment z włączaniem/wyłączaniem DA w wybranych krokach. Metoda Adaptive RR: niski replay ratio na początku, wyższy po odzyskaniu plastyczności krytyka.
- To najbliższy w literaturze RL odpowiednik „okresów krytycznych”; dotyczy wizualnego RL w symulacji (DMC), nie odporności OOD.

**[S28] Plasticity Loss in Deep Reinforcement Learning: A Survey** — Klein i in., 2024 (wersja v3: kwiecień 2026), arXiv:2411.04832. https://arxiv.org/abs/2411.04832 **[CZĘŚĆ]**
- Ujednolicona definicja, > 50 strategii łagodzenia w taksonomii (resety nieukierunkowane i ukierunkowane, regularyzacja wag i rangi cech, normalizacje, aktywacje, architektury…); wnioski: luki w praktykach ewaluacji; „general regularization techniques often outperform domain-specific interventions”; replay ratio to „arguably the most important hyperparameter affecting plasticity loss”. Synonimy: *capacity loss*, *trainability loss*, *generalization gap* (Berariu i in. 2021), *warm-start problem*.
- W przeszukanych fragmentach nie znalazłem żadnego odniesienia do robotów fizycznych (słowo „robot” występuje tylko w bibliografii/URL).

**[S29] A Study of Plasticity Loss in On-Policy Deep Reinforcement Learning** — Juliani, Ash, 2024 (NeurIPS 2024), arXiv:2405.19153. https://arxiv.org/abs/2405.19153 **[CZĘŚĆ]**
- Plastyczność w PPO przy trzech rodzajach przesunięcia rozkładu (gridworld, Montezuma, ProcGen); mierzą wynik na danych widzianych **i niewidzianych** (generalizacja). Final-layer reset zawodzi; pomagają metody „regeneracyjne” (soft shrink+perturb, L2, regenerative regularization/L2-init); ReDo najsłabszy z nich. Łączą zjawisko z *warm-start problem* (Ash & Adams 2020: modele rozgrzane uczą się szybciej, ale gorzej generalizują).

<!-- KATALOG-DALEJ -->
