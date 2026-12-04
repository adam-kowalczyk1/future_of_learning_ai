# Sterowanie adaptacyjne i sterowanie z danych jako tania alternatywa / uzupełnienie deep learningu dla ramion robotów

Stan notatek: WERSJA ROBOCZA (zapis pośredni, 2026-12-04). Notatki są uzupełniane partiami; sekcje końcowe na dole pliku.

Legenda sposobu czytania źródła:
- **[PEŁNY]** — czytałem pełny tekst (arXiv HTML), przynajmniej abstrakt + eksperymenty + ograniczenia;
- **[CZĘŚĆ]** — pełny tekst pobrany, przeczytane wybrane fragmenty (abstrakt, wyniki, ograniczenia);
- **[ABSTRAKT]** — tylko abstrakt (arXiv API);
- **[SNIPPET]** — tylko tekst wyniku wyszukiwania.

Uwaga metodyczna: wyszukiwanie odkrywcze robiłem głównie przez arXiv API (export.arxiv.org); klasyczna literatura czasopism (IEEE TAC/TRO/TCST, Automatica) jest przez sieć niedostępna — tam gdzie się na nią powołuję, robię to pośrednio (przez cytowania w pełnych tekstach arXiv) i zaznaczam to.

---

## 1. Iterative learning control (ILC) i repetitive control

### Takeaway
ILC na ramionach robotów zbiega typowo w 3–20 powtórzeń tej samej trajektorii i redukuje błąd śledzenia o rząd wielkości lub więcej, także gdy dostępny jest wyłącznie interfejs komend pozycji z niedostępną pętlą serwa; koszt obliczeniowy to jeden QP albo jedno równanie aktualizacji na próbę. Słabości: uczenie dotyczy jednej trajektorii, wysokie częstotliwości są wzmacniane przez błędy modelu (trzeba Q-filtra lub wczesnego stopu), a zaburzenia niepowtarzalne nie są kompensowane.

### Cited Findings

- **Differentiable Iterative Learning Control for Black-Box Position-Commanded Manipulators** (2026, arXiv 2611.01220) [PEŁNY] — [źródło](https://arxiv.org/abs/2611.01220)
  - Układ: 6-DoF DOBOT CR3, WYŁĄCZNIE interfejs komend pozycji przegubów, wewnętrzne serwo niedostępne; ILC przy 100 Hz.
  - Model: różnicowy model liniowy zamkniętej pętli `y_k = A y_{k-1} + B u_k + C u_{k-1} + d` z pełnymi macierzami 6×6, identyfikowany raz przez ridge regression (α = 0.01) z **15 fizycznych prób** (3 nominalne + 6 symetrycznych kierunków zaburzeń; zaburzenia B-spline ograniczone do 0.5° pozycji). Model nie jest ponownie identyfikowany dla innych trajektorii ani prędkości.
  - Wyniki (średnia z 4 niewidzianych trajektorii 0.1 Hz, ok. 20 s, N = 2001 próbek): RMSE przegubowe/kartezjańskie **6.13° / 17.05 mm w próbie 1 → 1.65° / 4.50 mm w próbie 3** dla ILC o stałych parametrach; Diff-ILC (10 epok zewnętrznych): **0.35° / 1.06 mm w próbie 3**; oba warianty Diff-ILC **ok. 0.30° / 0.81 mm w próbie 5** (redukcja ok. 20× względem próby 1).
  - Adaptowane jest tylko 19 parametrów (wagi regularyzacji i ograniczenie korekty), gradient przez układ KKT wewnętrznego QP (OSQP).
  - Przeniesienie na szybszy ruch (0.15 Hz) bez ponownej identyfikacji: próba 3 z 2.40°/6.02 mm do 0.60°/1.45 mm.
  - Ograniczenia (autorzy): adaptacja parametrów opiera się na stałym modelu różnicowym → wrażliwość na niedopasowanie modelu; brak testów z luzem/tarciem hobby-serw; robot przemysłowy klasy cobot o wysokiej powtarzalności.

- **Industrial Robot Trajectory Tracking Using Multi-Layer Neural Networks Trained by Iterative Learning Control** (Chen & Wen, 2019; wersja czasopismowa: Robotics 10(1):50, 2021; arXiv 1903.00082) [PEŁNY] — [źródło](https://arxiv.org/abs/1903.00082)
  - Układ: ABB IRB6640-180, zewnętrzny interfejs komend pozycji EGM (4 ms), dynamika pętli wewnętrznej niedostępna, obecne opóźnienie transportowe.
  - ILC typu gradientowego bez modelu (kierunek gradientu z odpowiedzi samego układu na odwrócony w czasie błąd): błąd ℓ2 dla jednego przegubu **31.62° → 11.28° po 5 iteracjach**, po 8 iteracjach wyjście „prawie nierozróżnialne" od zadanego.
  - ILC jako GENERATOR DANYCH dla sieci: pary (trajektoria zadana, dopracowana komenda) z symulatora RobotStudio uczą sieć feedforward 2×100 neuronów (wejście 50, wyjście 25 próbek; okno 0.1 s), która aproksymuje odwrotność dynamiki pętli wewnętrznej i uogólnia na niewidziane trajektorie bez iteracji online.
  - Transfer na fizycznego robota: ILC na **20 trajektoriach** fizycznych, dostrajana tylko warstwa wyjściowa. Błąd ℓ2 przegubu 1 dla sinusoidy 8 rad/s: **58.68° (bez kompensacji) → 14.01° (sieć z symulacji) → 13.68° (po transferze)**. Trajektoria kartezjańska (kwadrat, symulacja): błąd ℓ2 w x: 3.2794 → 0.7938 m, y: 3.1475 → 0.2490 m (normy po próbkach).
  - Ograniczenia (autorzy): założenie deterministycznej, powtarzalnej dynamiki i opóźnień — „dla robotów z elastycznymi przegubami… założenie nie będzie spełnione"; potrzebny symulator wysokiej wierności; gorsze wyniki dla trajektorii niegładkich/losowych.

- **Reinforced Iterative Learning Control for elastic joint arms: Guaranteed cross-trajectory generalization under model uncertainties** (2026, arXiv 2610.28329) [PEŁNY] — [źródło](https://arxiv.org/abs/2610.28329)
  - Układ: 4-DoF ramię z series elastic actuators (podaktuowane), pomiar tylko po stronie silnika; ILC typu PD (χ0 = 0.075, χ1 = 0.2) + polityka PPO (MLP 64×64, 50 Hz), trening w symulacji z domain randomization (200 aktualizacji polityki, 64 środowiska).
  - Porównanie ilościowe na 3000 losowych trajektorii (symulacja), średni RMSE [rad], warunki nominalne: **ILC: 0.773 (iter. 0) → 0.269 (iter. 2) → 0.004 (iter. 20)**; NOILC: 0.709 → 0.244 → 0.002; **sama polityka RL: 0.279 (stałe, brak poprawy między próbami)**; RILC: 0.218 → 0.137 → 0.023.
  - Warunki z niedopasowaniem (szum wejścia N(0, 0.5) N·m): ILC iter. 20: 0.112; NOILC: 0.107; RL: 0.287; RILC: 0.071.
  - Wniosek autorów: RILC „wymienia marginalną asymptotyczną dokładność nominalną na szybką adaptację"; plateau RILC 0.018 (mediana) „z powodu aproksymacyjnej natury polityki neuronowej".
  - Robot rzeczywisty: zysk inicjalizacji G0 ∈ [3.4, 10.9] (błąd pierwszej próby RILC vs ILC), współczynniki kontrakcji ILC 0.63–0.76 na iterację, RILC 0.79–0.97.
  - Ograniczenia: zadanie to wyłącznie ruchy minimum-jerk 1 s; trening RL w symulacji; przewaga w iteracji 20 w warunkach nominalnych jest po stronie czystego ILC/NOILC.

- **Learning Dynamic Rope Manipulation Using Task-Level Iterative Learning Control** (2026, arXiv 2602.21302) [PEŁNY] — [źródło](https://arxiv.org/abs/2602.21302)
  - Układ: xArm 7, komendy i pomiar 250 Hz, motion capture Vicon 200 Hz; zadanie dynamiczne „flying knot" (0.56 s).
  - **Jedna demonstracja człowieka + uproszczony model liny; sukces na wszystkich 7 typach lin w mniej niż 10 próbach**; po nauczeniu 100% sukcesu w 40 powtórzeniach na warunek; transfer komendy między linami w 2–5 próbach.
  - Negatywne: ILC z równym ważeniem błędu na całej trajektorii zawodzi — potrzebny cel w „punkcie krytycznym"; dalsze uczenie po sukcesie degraduje komendę (wzmacnianie wysokich częstotliwości przez błędy modelu) → uczenie zatrzymywane po pierwszym sukcesie; brak modelu kolizji daje nieodwracalne korekty; kilka transferów nie powiodło się w 10 próbach.

- **Dual Iterative Learning Control for Multiple-Input Multiple-Output Dynamics with Validation in Robotic Systems** (2025, arXiv 2509.18723) [PEŁNY] — [źródło](https://arxiv.org/abs/2509.18723)
  - ILC całkowicie z danych: jednoczesne uczenie modelu i sterowania, bez modelu wstępnego i bez ręcznego strojenia.
  - Wyniki: „wiele zadań śledzenia rozwiązanych w 10–20 próbach, złożone ruchy w mniej niż 100 iteracjach". Rzeczywisty **two-link robot ze znacznym luzem przekładni (backlash) i tarciem: zbieżność w co najwyżej 50 próbach**; robot balansujący: błąd −50% w 10 próbach, −80% w 20 próbach; symulacja UR10e 6-DoF: 100–150 prób, a jedna z trzech auto-parametryzacji NIE zbiega (stagnacja przez 200 prób) — autorzy przypisują to założeniu LTI.
  - Problem identyfikacji jest nadparametryzowany: O²N parametrów przy ON ograniczeniach na próbę (O — liczba wyjść).

- **Iterative Learning Control — Gone Wild** (2022, arXiv 2210.05351) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2210.05351)
  - Teza abstraktu: entuzjazm wobec ILC „osłabł po odkryciu learning transients" w układach spełniających kryterium zbieżności asymptotycznej; stany przejściowe mogą trwać długo i mieć dużą amplitudę.

- **On the Effectiveness of Iterative Learning Control** (2021, arXiv 2111.09434) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2111.09434)
  - Abstrakt: ILC jest skuteczny empirycznie przy błędach modelu (reaktory, roboty przemysłowe, quadcoptery), a praca dostarcza teoretyczne wyjaśnienie, kiedy ILC przewyższa planowanie z błędnym modelem.

- **Neural Network-Augmented Iterative Learning Control for Friction Compensation of Motion Control Systems with Varying Disturbances** (2025, arXiv 2511.11850) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2511.11850)
  - ILC kompensuje nieliniowe tarcie, a „prosta sieć neuronowa" estymuje wysiłek ILC dla zmiennych referencji (siłownik liniowy Lorentza) — hybryda ILC + mała sieć istnieje dla mechatroniki precyzyjnej.

- **Exploring the use of deep learning in task-flexible ILC** (2023, arXiv 2303.14402) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2303.14402); **Automatic Basis Function Selection in ILC: A Sparsity-Promoting Approach Applied to an Industrial Printer** (2025, arXiv 2505.05835) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2505.05835); **A Frequency-Domain Approach for Enhanced Performance and Task Flexibility in Finite-Time ILC** (2024, arXiv 2403.02039) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2403.02039)
  - Wspólny wątek: „task flexibility" uzyskuje się przez ILC z basis functions (uczony sparametryzowany feedforward zamiast sygnału w czasie); zastosowania to drukarki przemysłowe i stoły waflowe, nie ramiona robotów.

- **VFILC: Accurate Frequency Extrapolations in Imitation Learning via Sampling Frequency ILC** (2026, arXiv 2606.20056) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2606.20056) — ILC użyte wewnątrz imitation learning do ekstrapolacji prędkości ruchu.

- **Iterative Learning Control-Informed Reinforcement Learning for Batch Process Control** (2026, arXiv 2603.15180) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2603.15180) — ILC jako informacja dla DRL w procesach wsadowych (nie robotyka).

- **Quasi-Periodic Gaussian Process Predictive Iterative Learning Control** (2026, arXiv 2602.18014) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2602.18014) — modelowanie dryfu między iteracjami (zużycie, zmiany środowiska); złożoność O(p³) zamiast O(i²p³).

### Inferences
- Dla interfejsu komend pozycji ILC działa na poziomie komendy (koryguje `q_cmd(t)`), nie wymaga momentów ani modelu dynamiki ramienia — to pasuje do SO-ARM100/Koch bez zmian sprzętowych. Dowód istnienia: DOBOT CR3 i ABB EGM. Brak dowodu dla serw hobby z luzem — najbliższy jest two-link robot z backlash w Dual ILC (50 prób zamiast 10–20).
- Liczba prób rośnie z gorszą powtarzalnością: cobot 3–5 prób, luz + tarcie do 50, symulowany 6-DoF z modelem LTI 100–150 lub brak zbieżności.
- W bezpośrednim porównaniu (RILC) zamrożona polityka RL ma RMSE ok. 70× gorsze niż ILC po 20 iteracjach w warunkach nominalnych; dodanie sieci do pętli ILC obniża błąd pierwszej próby 3–11×, ale podnosi błąd asymptotyczny.

### Gaps
- Nie znalazłem pracy z ILC na ramieniu z serwami hobby (Feetech STS3215 / Dynamixel XL) — patrz sekcja „Luki".
- Liczby z klasycznych przeglądów (Bristow, Tharayil, Alleyne 2006; Longman 2000) nie zostały zweryfikowane z tekstu źródłowego (niedostępne).

---

## 2. Sterowanie adaptacyjne dla manipulatorów (w tym pod interfejsem komend pozycji)

### Takeaway
Istnieje rygorystyczna teoria adaptacji w pętli zewnętrznej wokół niemodyfikowalnego serwa PI/PID (Wang 2016), z eksperymentem na UR10, ale zakłada ona strukturę PID bez opóźnienia i bez luzu; nowszych prac eksperymentalnych tego typu na tanich ramionach nie znalazłem.

### Cited Findings

- **Dynamic Modularity Approach to Adaptive Inner/Outer Loop Control of Robotic Systems** (H. Wang i in., 2016, arXiv 1603.05557) [PEŁNY] — [źródło](https://arxiv.org/abs/1603.05557)
  - Teza: „większość adaptacyjnych sterowników momentowych można przeprojektować tak, by pasowały do struktury inner/outer loop" przez nową definicję komendy prędkości (lub pozycji) — „adaptively scaled dynamic compensation"; dowód stabilności i zbieżności BEZ założenia, że pętla wewnętrzna jest „dostatecznie szybka" i bez modyfikacji sterownika niskiego poziomu.
  - Zawiera wersję „outer loop" sterownika Slotine–Li oraz composite adaptation, także dla flexible-joint.
  - Eksperyment: UR10 (3 pierwsze DoF), wewnętrzny PID pozycji o NIEZNANYCH nastawach, **okres pętli zewnętrznej ok. 0.2 s**, 16 estymowanych parametrów dynamiki + tarcie Coulomba; śledzenie okręgu o promieniu 0.1 m; autorzy podają jakościowo, że dokładność jest „wyraźnie lepsza" niż konwencjonalnego sterownika kinematycznego (wykresy, brak tabeli liczb).
  - Ograniczenia (autorzy): kompensacja dynamiczna działa z niższą częstotliwością pętli zewnętrznej — „przy szybkich procesach skutkuje to degradacją, a w skrajnych przypadkach niestabilnością"; struktura wewnętrzna musi być PI prędkości lub PID pozycji; w analizie nie ma opóźnienia transportowego ani luzu.

- **A Robust Task-Level Control Architecture for Learned Dynamical Systems** (L1-DS, 2025, arXiv 2511.09790) [CZĘŚĆ] — [źródło](https://arxiv.org/abs/2511.09790)
  - L1 adaptive control nałożony na poziomie zadania na plan z learned dynamical system (LfD), „agnostyczny względem niskopoziomowego stosu sterowania"; motywacja: „większość komercyjnych robotów to czarne skrzynki", a opóźnienia i niemodelowana dynamika tworzą „task-execution mismatch".
  - Walidacja wyłącznie symulacyjna (zbiory LASA i IROS handwriting) — brak eksperymentu sprzętowego.

- **Adaptive-Control-Oriented Meta-Learning for Nonlinear Systems** (Richards, Azizan, Slotine, Pavone, 2021, arXiv 2103.04490) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2103.04490); **Self-Supervised Meta-Learning for All-Layer DNN-Based Adaptive Control with Stability Guarantees** (2024, arXiv 2410.07575) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2410.07575)
  - Wzorzec hybrydowy: sieć uczona offline dostarcza cechy nieliniowe, a klasyczne prawo adaptacji aktualizuje online tylko współczynniki liniowe (ostatnią warstwę).

- **Bioinspired composite learning control under discontinuous friction for industrial robots** (2022, arXiv 2206.12195) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2206.12195) — composite learning dla tarcia nieciągłego; abstrakt stwierdza, że poprawa adaptacji „jest zwykle trudna, szczególnie przy tarciu nieciągłym".

- **Taming VLAs under Robot Execution Errors: Self-Compensation and Stress Testing** (2026, arXiv 2609.37334) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2609.37334) — polityki VLA zawodzą, gdy wykonany ruch odbiega od komendy (zużycie, ładunek); proponowana kompensacja w czasie wdrożenia — to ten sam problem co adaptacja pętli zewnętrznej, nazwany „execution error".

### Inferences
- Okres pętli zewnętrznej 0.2 s w eksperymencie Wanga pokazuje, że adaptacja zewnętrzna może działać przy bardzo wolnej komunikacji — ale tylko dla wolnych trajektorii (okrąg o okresie 2π s).
- Projektowy wynik „stały PD scaffold pogarsza odporność przy długim opóźnieniu i niskim tarciu lepkim" odpowiada warunkowi, którego teoria Wanga nie obejmuje (opóźnienie) — to kandydat na tezę.

### Gaps
- Brak liczb porównawczych adaptive control vs RL na tym samym ramieniu (zapytania arXiv dały 1 nietrafny wynik).
- L1 adaptive i concurrent learning na manipulatorach z komendą pozycji: zapytania arXiv zwróciły tylko prace symulacyjne lub spoza manipulacji.

---

## 3. Sterowanie z danych z małej liczby próbek (DeePC, VRFT, Bayesian optimization)

### Takeaway
Na manipulatorach DeePC był dotąd demonstrowany przy wejściach prędkościowych/siłowych i głównie w symulacji; potrzebuje setek do kilku tysięcy próbek (sekundy–minuty danych) i 2–20 ms na krok. VRFT z 3 minut danych pobudzenia daje sterownik lepszy od PID na Franka. Bayesian optimization stroi typowo mniej niż 10 parametrów w ok. 10·d eksperymentów.

### Cited Findings

- **RoKON: Efficient and Adaptive Data-Enabled Predictive Control for Robotic Manipulation** (2026, arXiv 2610.35458) [PEŁNY] — [źródło](https://arxiv.org/abs/2610.35458)
  - TYLKO symulacja MuJoCo (Franka Research 3 pcha klocek po powierzchniach o zmiennym tarciu); wejście to siła pchania 0–8 N, Ts = 0.03 s, T_ini = 2, N = 5.
  - Dane: trajektoria offline **T = 300 próbek (9 s)**, bufor 294–350 kolumn Hankela.
  - Wyniki (RMSE prędkości, cały przebieg): Stribeck MPC 0.01766 m/s (nie dociera do trzeciej powierzchni), Linear DeePC 0.01331, RoKDeePC 0.01552, Windowed DeePC 0.02029, **RoKON 0.00602**; czas kroku: Linear DeePC 2.76 ms, RoKON 3.81 ms, RoKDeePC 14.44 ms, MPC 7.20 ms.
  - Autorzy: „DeePC dopiero niedawno zaczął być rozważany dla systemów robotycznych"; oryginalny RoKDeePC potrzebował ok. 0.6 s na aktualizację przy okresie próbkowania 2 ms.

- **Data-Enabled Neighboring Extremal: Case Study on Model-Free Trajectory Tracking for Robotic Arm** (2025, arXiv 2504.07292) [CZĘŚĆ] — [źródło](https://arxiv.org/abs/2504.07292)
  - Rzeczywisty 7-DoF KINOVA Gen3; wejścia: 7 prędkości kątowych przegubów (±π/6 rad/s), wyjście: poza końcówki (6) — czyli DeePC uczy się głównie kinematyki różniczkowej, nie dynamiki z momentami.
  - Dane: **50 trajektorii × 100 punktów, Ts = 0.1 s (500 s danych)**, mosaic-Hankel matrix.
  - Czas obliczeń (tabela): DeePC 20.02 ms vs DeeNE 2.04 ms (i 3.03 ms vs 0.39 ms w innym scenariuszu).

- **Passive iFIR filters for data-driven velocity control in robotics** (2026, arXiv 2603.29882) [PEŁNY] — [źródło](https://arxiv.org/abs/2603.29882)
  - VRFT + ograniczenia pasywności; sterownik iFIR = PID + człon FIR (200 współczynników co 1 ms), 1 kHz, Franka Research 3.
  - **3 minuty danych pobudzenia (multisine 10 składowych, 1–10 rad/s), trening 93 s** (298 s dla MIMO rzędu 200); **41% niższy NRMSE** odpowiedzi skokowej niż PID strojony VRFT w przestrzeni przegubów; do **74.5% redukcji błędu** w kartezjańskim śledzeniu prędkości przy najbardziej wymagającym modelu odniesienia.
  - Symulacje z nieliniowościami (MuJoCo): osobne przypadki dry friction (τc = 0.04 N·m) i backlash; iFIR ma niższy NRMSE niż PID i niż „PID + residual" (MLP z 500 przeszłymi błędami na wejściu).
  - Wynik negatywny dla małej sieci rezydualnej: residual o ograniczeniu 40 N poprawia PID w przypadku 35 cm, ale POGARSZA w 16 i 25 cm („zgodne z overfittingiem"); residual 2 N wprowadza trwałą oscylację; czas dopasowania PID+residual ok. 20–25 s vs iFIR ok. 4 s vs PID < 1 s; sieć rezydualna może łamać pasywność.
  - Ograniczenia (autorzy): ręcznie dobierany model odniesienia; brak adaptacji online w przestrzeni roboczej; „projekt liniowy, co pokazuje oczywiste ograniczenia wobec złożonych nieliniowości manipulatora"; zbyt wolne modele odniesienia są zdominowane przez stiction.

- **A Decade of Bayesian Optimization for Controller Tuning and Robot Learning: Tutorial, Review, and Future Prospects** (2026, arXiv 2609.09403) [CZĘŚĆ] — [źródło](https://arxiv.org/abs/2609.09403)
  - Przegląd **110 prac ze strojeniem online na sprzęcie**; „zdecydowana większość przykładów sprzętowych optymalizuje mniej niż 10 parametrów", podczas gdy literatura high-dimensional BO w symulacji operuje na ponad 100 wymiarach.
  - Zalecenia: d + 4 punkty początkowe (d + 1 może wystarczyć w zadaniach deterministycznych); przykład benchmarku: d = 4 (cart-pole), budżet 10·d = 40 ewaluacji; jako obowiązkowy baseline Sobol sampling.
  - Kontrast z RL: model-free DRL „typowo wymaga milionów interakcji", a BO redukuje przestrzeń „z tysięcy lub milionów wag do typowo mniej niż dziesięciu interpretowalnych parametrów".
  - Otwarte problemy: w safe BO hiperparametry GP i β są zwykle ustalane ręcznie; 57 ze 110 zastosowań używa waniliowej formuły BO.

- **Choose Wisely: Data-driven Predictive Control for Nonlinear Systems Using Online Data Selection** (Select-DPC, 2025, arXiv 2503.18845) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2503.18845) — w każdym kroku używa tylko najbardziej relewantnych danych, co niejawnie linearyzuje dynamikę „w przestrzeni trajektorii".

- **Direct Data-Driven Predictive Control for a Three-dimensional Cable-Driven Soft Robotic Arm** (2025, arXiv 2510.08953) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2510.08953); **Velocity-Form Data-Enabled Predictive Control of Soft Robots under Unknown External Payloads** (2025, arXiv 2510.04509) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2510.04509) — DeePC na miękkich ramionach; nieznany ładunek powoduje offset error, stąd forma prędkościowa.

- **Feedback-Linearised Trajectory Tracking via Model-Informed Robust Geometric DDPC** (2026, arXiv 2611.23215) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2611.23215) — DDPC na manipulatorze po feedback linearisation z modelu mechanicznego (wymaga sterowania momentem).

- **DeePC vs. Koopman MPC for Pasteurization: A Comparative Study** (2026, arXiv 2604.00524) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2604.00524) — porównanie dwóch rodzin predykcji z danych na procesie przemysłowym (nie robot).

### Inferences
- DeePC na ramieniu z komendą pozycji i luzem nie ma (w znalezionych źródłach) demonstracji sprzętowej; najbliższe to wejście prędkościowe (Kinova) i siłowe (symulacja Franka).
- VRFT/iFIR jest najtańszym „uczeniem sterownika z danych" z gwarancją: 3 min danych + ok. 1.5 min obliczeń na CPU, bez symulatora.

### Gaps
- Brak znalezionych liczb dla iterative feedback tuning i extremum seeking na ramionach (zapytania arXiv: 1 i 3 wyniki, brak eksperymentów na manipulatorach).

---

## 4. Koopman / EDMD / SINDy

### Takeaway
Przegląd Koopmana w robotyce deklaruje wysoką efektywność danych względem sieci, ale przyznaje brak gwarancji zbieżności modelu z wejściami, problem doboru lifting functions i otwarty status systemów hybrydowych (kontakt, luz).

### Cited Findings

- **Koopman Operators in Robot Learning** (przegląd, 2024, arXiv 2408.04200) [CZĘŚĆ] — [źródło](https://arxiv.org/abs/2408.04200)
  - Deklarowane zalety: „wymaga tylko ograniczonej liczby pomiarów w porównaniu z większością metod opartych na NN"; liniowy model w przestrzeni podniesionej pozwala użyć LQR/MPC (wypukły QP).
  - Ograniczenia w tekście: EDMD aproksymuje rzut operatora na span słownika, a „bez modelu systemu nie da się oszacować dolnej granicy wymiaru słownika dla zadanej dokładności"; „nawet gdy wymiar stanu podniesionego dąży do nieskończoności, nie można ogólnie wnioskować o zbieżności trajektorii modelu lifted linear do trajektorii systemu nieliniowego" (dla systemów z wejściem); minimalizacja residuum EDMD przy uczonym słowniku „niekoniecznie prowadzi do podprzestrzeni bliskiej niezmienniczej"; modele bilinear dają niewypukłe MPC.
  - Otwarte kierunki wymienione przez autorów: ograniczenia w przestrzeni Koopmana, dobór częstotliwości próbkowania, fine/dexterous manipulation (kontakt), systemy hybrydowe z wejściami, niegaussowska niepewność cech.

- **Koopman NMPC: Koopman-based Learning and Nonlinear Model Predictive Control of Control-affine Systems** (2021, arXiv 2105.08036) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2105.08036) — abstrakt: popularne modele lifted linear „nie potrafią uchwycić nieliniowych efektów aktuacji właściwych wielu systemom robotycznym".

- **Koopman Meets Limited Bandwidth: Effect of Quantization on Data-Driven Linear Prediction and Control of Nonlinear Systems** (2025, arXiv 2501.07714) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2501.07714) — bada wpływ kwantyzacji danych na identyfikację Koopmana (istotne dla enkoderów 12-bit serw hobby).

- **MoK: A Mixture of Koopman Operators for Learning Visuomotor Policies** (2026, arXiv 2612.00968) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2612.00968) — polityka Koopmana: krok = jedno mnożenie macierz–wektor; pojedynczy operator nie ogranicza wzmocnienia błędu w jednym kroku → dryf predykcji; stąd mieszanina operatorów.

### Gaps
- Liczby danych dla Koopman/SINDy na ramionach — do uzupełnienia (Bruder 2019, Kaiser 2018) w kolejnej partii.

---

## 5. Porównania bezpośrednie (klasyczne / z danych vs deep RL)

### Cited Findings

- **safe-control-gym: a Unified Benchmark Suite for Safe Learning-based Control and Reinforcement Learning** (2021, arXiv 2109.06325; IEEE RA-L 2022) [CZĘŚĆ] — [źródło](https://arxiv.org/abs/2109.06325)
  - Symulacja (cart-pole, quadrotor 2D): nieuczony GP-MPC z modelem a priori o parametrach zawyżonych o 150% osiąga jakość, którą PPO i SAC dorównują dopiero po **ok. 10³ s danych symulacyjnych**; GP-MPC zbiega do optimum przy „mniej więcej jednej dziesiątej (lub mniej) danych".
  - Odporność: LQR i GP-MPC są mniej wrażliwe na niepewność parametrów (długość wahadła) niż model-free RL, ale NIE są odporniejsze na szum wejścia; GP-MPC cierpi przez niższą częstotliwość sterowania (wybraną ze względu na czas obliczeń).
  - Zastrzeżenie autorów: optymalne strojenie hiperparametrów było poza zakresem pracy.

- **Reaching the Limit in Autonomous Racing: Optimal Control versus Reinforcement Learning** (Song i in., Science Robotics 2023, arXiv 2310.10943) [CZĘŚĆ] — [źródło](https://arxiv.org/abs/2310.10943)
  - Wyścigi dronów, symulacja z modelem nominalnym: trajectory tracking 4.92 s / 44% sukcesu, contouring control 5.03 s / 76%, RL 5.14 s / 100%; z modelem realistycznym: OC 0% i 20% sukcesu, RL 100%. Świat rzeczywisty: RL 5.35 s vs MPCC 5.8 s vs śledzenie z obniżonym ciągiem 6.12 s.
  - Teza: „RL nie wygrywa dlatego, że lepiej optymalizuje cel, lecz dlatego, że optymalizuje lepszy cel" (cel zadaniowy zamiast śledzenia trajektorii) + domain randomization; trening „w minutach na standardowej stacji roboczej".
  - Zastrzeżenie: wynik dotyczy zadania, w którym dekompozycja planowanie/śledzenie ogranicza OC; nie jest to porównanie na ramieniu.

- RILC (wyżej, arXiv 2610.28329): na ramieniu SEA w symulacji czyste ILC po 20 próbach ma RMSE 0.004 rad vs 0.279 rad zamrożonej polityki PPO.

---

- **Leveling the Playing Field: Carefully Comparing Classical and Learned Controllers for Quadrotor Trajectory Tracking** (2025, arXiv 2506.17832) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2506.17832)
  - Trzy asymetrie faworyzujące RL we wcześniejszych porównaniach: (1) dostęp do definicji zadania jako funkcji celu, (2) reprezentatywne dane do optymalizacji parametrów, (3) informacja feedforward o przyszłej trajektorii. Po ich usunięciu „różnice między klasami sterowników są znacznie mniejsze niż wcześniej publikowano"; geometric control ma niższy błąd ustalony niż RL (dalsza część abstraktu ucięta w API).

- **Rich State Observations Empower Reinforcement Learning to Surpass PID: A Drone Ball Balancing Study** (2025, arXiv 2509.21122) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2509.21122) — symulacja; przewaga RL nad starannie strojonym PID wynika „nie z lepszego strojenia ani nieliniowego odwzorowania, lecz z wykorzystania bogatszych obserwacji stanu".

- **Trajectory Optimization for Unknown Constrained Systems using Reinforcement Learning** (2019, arXiv 1903.05751) [ABSTRAKT] — [źródło](https://arxiv.org/abs/1903.05751) — 6-DoF ramię w trybie position-controlled; RL z trajektorią referencyjną lepszy od „model-free PID"; abstrakt nie podaje, jak strojono PID.

---

## 6. Gaussian-process i learning-based MPC / model-based RL

### Takeaway
PILCO nauczył tanie ramię na serwach hobby (bez sprzężenia pozycji) układania klocków w ok. 50 s interakcji na sterownik, ale przy sterowaniu 2 Hz i z zewnętrzną kamerą głębi; skalowanie GP do wyższych wymiarów i częstotliwości jest ograniczeniem.

### Cited Findings

- **Learning to Control a Low-Cost Manipulator using Data-Efficient Reinforcement Learning** (Deisenroth, Rasmussen, Fox; RSS 2011) [CZĘŚĆ — PDF z roboticsproceedings.org] — [źródło](https://www.roboticsproceedings.org/rss07/p08.pdf)
  - Sprzęt: ramię Lynxmotion ($370), 6 serw hobby sterowanych szerokością impulsu (0.75–2.25 ms), „niedokładne i bez sprzężenia pozy"; stan z kamery głębi typu Kinect (<$120, 30 Hz); sterowanie u ∈ R⁴ (4 serwa); **częstotliwość sterowania i dyskretyzacja 2 Hz**.
  - Dane: „wymagany czas interakcji to tylko **50 s na sterownik i 230 s łącznie**"; z wykorzystaniem sekwencyjnej natury zadania (transfer między klockami) **90 s** zamiast 230 s (55 s na sterownik w innym ustawieniu).
  - Ograniczenia: polityka uczona osobno dla każdego klocka; sterowanie bardzo wolne (2 Hz); koszt obliczeń uczenia polityki w GP (autorzy wspominają o narzucie obliczeniowym, liczby nie wyciągnąłem).

- **Deep Reinforcement Learning in a Handful of Trials using Probabilistic Dynamics Models** (PETS; Chua i in., NeurIPS 2018, arXiv 1805.12114) [ABSTRAKT] — [źródło](https://arxiv.org/abs/1805.12114) — „8 i 125 razy mniej próbek niż Soft Actor Critic i Proximal Policy Optimization" na half-cheetah przy tej samej wydajności asymptotycznej (symulacja).

- **Model-Based Policy Search Using Monte Carlo Gradient Estimation with Real Systems Application** (MC-PILCO, 2021, arXiv 2101.12115) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2101.12115) — GP + gradient Monte Carlo; lepsza efektywność danych niż inne GP-MBRL na cart-pole; zastosowany na rzeczywistych układach z częściowo mierzalnym stanem (podkreślona konieczność modelowania układu pomiarowego i estymatorów). Powiązane: **Learning Control from Raw Position Measurements** (VF-MC-PILCO, 2023, arXiv 2301.13183) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2301.13183) — stan „velocity-free" z historii pozycji i wejść, gdy prędkości nie da się mierzyć (sytuacja serw hobby).

- **Model-Based Policy Search for Automatic Tuning of Multivariate PID Controllers** (2017, arXiv 1703.02899) [ABSTRAKT] — [źródło](https://arxiv.org/abs/1703.02899) — PILCO rozszerzony do strojenia sprzężonych regulatorów PID wyłącznie z danych.

- **Neural-Fly Enables Rapid Learning for Agile Flight in Strong Winds** (Science Robotics 2022, arXiv 2205.06908) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2205.06908) — reprezentacja (baza cech) uczona offline z **12 minut danych lotu**; online tylko composite adaptation współczynników liniowych — wzorzec „mała sieć + klasyczna adaptacja" (quadrotor, nie ramię).

---

## 7. Strojenie sterowników przez Bayesian optimization — liczby eksperymentów (uzupełnienie sekcji 3)

- **Automatic LQR Tuning Based on Gaussian Process Global Optimization** (Marco i in., ICRA 2016, arXiv 1605.01950) [CZĘŚĆ] — [źródło](https://arxiv.org/abs/1605.01950) — 7-DoF ramię (Kuka LWR robota Apollo) balansujące wahadło; problem 2D: najlepszy sterownik po **20 iteracjach** (każda to eksperyment), startowy sterownik z modelu nominalnego destabilizował układ; problem 4D: po **46 iteracjach**, wynik ok. 31.7% lepszy niż w 2D.
- **Data-efficient Auto-tuning with Bayesian Optimization: An Industrial Control Study** (2018, arXiv 1812.06325) [ABSTRAKT + fragment] — [źródło](https://arxiv.org/abs/1812.06325) — przepustnica; BO „osiąga wynik równy lub lepszy niż strojenie ręczne przy małej liczbie eksperymentów" (dokładnej liczby nie wyciągnąłem).
- **Bayesian Optimization with Safety Constraints: Safe and Automatic Parameter Tuning in Robotics** (SafeOpt, 2016, arXiv 1602.04450) [ABSTRAKT] — [źródło](https://arxiv.org/abs/1602.04450) — osobne ograniczenia bezpieczeństwa; motywacja: sterowniki o wysokim wzmocnieniu mają niski błąd, ale przeregulowują i łamią ograniczenia wejścia.

---

## 8. ILC na miękkich / podatnych ramionach (uzupełnienie sekcji 1)

- **Iterative Learning Control for Fast and Accurate Position Tracking with an Articulated Soft Robotic Arm** (Hofer, Spannagl, D'Andrea, 2019, arXiv 1901.10187) [ABSTRAKT + fragment PDF] — [źródło](https://arxiv.org/abs/1901.10187) — norm-optimal ILC równolegle z feedbackiem, zawory przełączające; skoki zadanej o 60° w 0.2 s; **RMS błędu 13° → poniżej 2° w mniej niż 30 iteracjach**.
- **A Fast and Reliable Pick-and-Place Application with a Spherical Soft Robotic Arm** (2020, arXiv 2011.04624) [CZĘŚĆ] — [źródło](https://arxiv.org/abs/2011.04624) — ILC redukuje błąd maksymalny w α z 5.5° do 1.4° i w β z 4.2° do 0.9° **po 25 iteracjach**.
- **Optimizing Execution of Dynamic Goal-Directed Robot Movements with Learning Control** (Koç, Maeda, Peters, 2018, arXiv 1807.01918) [ABSTRAKT + fragment] — [źródło](https://arxiv.org/abs/1807.01918) — adaptacyjny, „ostrożny" ILC z kowariancją modelu na 7-DoF Barrett WAM (napęd linkowy) w tenisie stołowym; tekst stwierdza, że ILC z niedokładnym modelem bez miary niepewności „może nie być monotoniczny w praktyce" (fale przechodzące przez trajektorię, ryzyko uszkodzenia robota), a metoda Broydena jest „zbyt wrażliwa na szum czujników".

---

## 9. Modele serw hobby i hybrydy z ekstremum seeking (kontekst sprzętowy)

- **Extended Friction Models for the Physics Simulation of Servo Actuators** (2024, arXiv 2410.08650) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2410.08650) — „standardowe modele serwonapędów nie oddają złożonej dynamiki tarcia"; identyfikacja z trajektorii na stanowisku wahadłowym, walidacja na czterech serwach i manipulatorach 2R, „istotna poprawa względem modelu Coulomb-Viscous".
- **NeuralActuator: Neural Actuation Modeling for Robot Dynamics and External Force Perception** (2026, arXiv 2607.11734) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2607.11734) — na tanich platformach przybliżenie τ = K_t·I „staje się zawodne z powodu tarcia, histerezy, luzu i efektów termicznych".
- **Planning for Change: Reinforcement Learning Combined with Bounded Extremum Seeking for Robotic Control under Distribution Shift** (2026, arXiv 2604.01142) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2604.01142) — polityki DDPG (pushing, pick-and-place) łączone przy wdrożeniu z bounded extremum seeking dla odporności poza rozkładem treningowym.

---

(dalsze sekcje i trzy sekcje końcowe zostaną dopisane w kolejnych zapisach)
