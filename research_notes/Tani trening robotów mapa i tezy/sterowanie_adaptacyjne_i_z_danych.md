# Sterowanie adaptacyjne i sterowanie z danych jako tania alternatywa / uzupełnienie deep learningu dla ramion robotów

Stan notatek: wersja końcowa z 2026-12-04. Przegląd wyłącznie literaturowy (żadnych symulacji ani kodu projektu). Łącznie ok. 85 źródeł (85 różnych adresów): 8 przeczytanych w pełnym tekście ([PEŁNY]), 14 z pełnym tekstem pobranym i przeczytanymi wybranymi fragmentami ([CZĘŚĆ]), reszta na poziomie abstraktu lub tekstu wyniku wyszukiwania. Cel „co najmniej 12 pełnych tekstów" jest więc spełniony tylko wtedy, gdy liczyć także lektury częściowe. Trzy wymagane sekcje końcowe są na dole pliku.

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
  - Eksperyment: UR10 (3 pierwsze DoF), wewnętrzny PID pozycji o NIEZNANYCH nastawach, **okres pętli zewnętrznej ok. 0.2 s**, 16 estymowanych parametrów dynamiki (wektor rozszerzony o tarcie Coulomba); śledzenie okręgu o promieniu 0.1 m; autorzy podają jakościowo, że dokładność jest „wyraźnie lepsza" niż konwencjonalnego sterownika kinematycznego (wykresy, brak tabeli liczb).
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
  - Otwarte problemy: w safe BO hiperparametry GP i β są zwykle ustalane ręcznie; N = 57 prac sprzętowych używa waniliowej formuły BO.

- **Data-Enabled Predictive Control: In the Shallows of the DeePC** (Coulson, Lygeros, Dörfler, 2018/2019, arXiv 1811.05890) [CZĘŚĆ] — [źródło](https://arxiv.org/abs/1811.05890) — praca źródłowa DeePC: równoważność z MPC dla deterministycznych systemów LTI; dla systemów nieliniowych i stochastycznych potrzebne regularyzacje; walidacja wyłącznie w symulacji nieliniowego quadcoptera (ósemki przez 60 s), gdzie DeePC „konsekwentnie przewyższa" sekwencję identyfikacja + MPC pod względem kosztu i naruszeń ograniczeń (autorzy: „obserwacje należy traktować ostrożnie").

- **Deep Reinforcement Learning-Enhanced Event-Triggered Data-Driven Predictive Control for a 3D Cable-Driven Soft Robotic Arm** (2026, arXiv 2606.26048) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2606.26048) — DeePC wymaga rozwiązania ograniczonego problemu optymalizacji w każdym kroku, co jest „wymagające obliczeniowo"; stąd wyzwalanie zdarzeniowe uczone przez DRL.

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

- **Leveling the Playing Field: Carefully Comparing Classical and Learned Controllers for Quadrotor Trajectory Tracking** (2025, arXiv 2506.17832) [CZĘŚĆ] — [źródło](https://arxiv.org/abs/2506.17832)
  - Trzy asymetrie faworyzujące RL we wcześniejszych porównaniach: (1) dostęp do definicji zadania jako funkcji celu, (2) reprezentatywne dane do optymalizacji parametrów, (3) informacja feedforward o przyszłej trajektorii. Po ich usunięciu „różnice między klasami sterowników są znacznie mniejsze niż wcześniej publikowano"; obie klasy są „mniej więcej na równi w większości ewaluacji".
  - Geometric control ma niższy błąd ustalony, RL lepszy stan przejściowy → GC lepszy w zadaniach wolniejszych, RL tam, gdzie potrzebna większa zwinność.
  - Wcześniejsze prace porównywały RL z ręcznie strojonym sterownikiem (często strojonym do zawisu) albo z PID bez informacji o przyszłej referencji.
  - Koszt RL: tolerancja pozycji w nagrodzie zmniejszana o połowę co 50 mln kroków (0.8 → 0.1), czyli trening rzędu co najmniej 150 mln kroków symulacji (wniosek z harmonogramu, nie liczba podana wprost).
  - Ograniczenie: quadrotor z ramieniem, nie manipulator.

- **Reinforcement learning based compensation methods for robot manipulators** (Pane, Nageshrao, Kober, Babuška; Engineering Applications of AI 78, 2019) [SNIPPET] — [źródło](https://repository.tudelft.nl/record/uuid:f8288f92-b1a8-42ae-8208-cbf4da569efe) — 6-DoF UR5; kompensacja RL jako DODATEK do istniejącego sterownika, porównana z PD, MPC i ILC na ścieżkach kwadrat/okrąg/powierzchnia 3D; streszczenie mówi o „znacznej poprawie", liczb nie uzyskałem (pełny tekst niedostępny).

- **Rich State Observations Empower Reinforcement Learning to Surpass PID: A Drone Ball Balancing Study** (2025, arXiv 2509.21122) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2509.21122) — symulacja; przewaga RL nad starannie strojonym PID wynika „nie z lepszego strojenia ani nieliniowego odwzorowania, lecz z wykorzystania bogatszych obserwacji stanu".

- **Trajectory Optimization for Unknown Constrained Systems using Reinforcement Learning** (2019, arXiv 1903.05751) [ABSTRAKT] — [źródło](https://arxiv.org/abs/1903.05751) — 6-DoF ramię w trybie position-controlled; RL z trajektorią referencyjną lepszy od „model-free PID"; abstrakt nie podaje, jak strojono PID.

---

## 6. Gaussian-process i learning-based MPC / model-based RL

### Takeaway
PILCO nauczył tanie ramię na serwach hobby (bez sprzężenia pozycji) układania klocków w ok. 50 s interakcji na sterownik, ale przy sterowaniu 2 Hz i z zewnętrzną kamerą głębi; skalowanie GP do wyższych wymiarów i częstotliwości jest ograniczeniem.

### Cited Findings

- **Learning to Control a Low-Cost Manipulator using Data-Efficient Reinforcement Learning** (Deisenroth, Rasmussen, Fox; RSS 2011) [CZĘŚĆ — PDF z roboticsproceedings.org] — [źródło](https://www.roboticsproceedings.org/rss07/p08.pdf)
  - Sprzęt: ramię Lynxmotion ($370), 6 serw hobby sterowanych szerokością impulsu (0.75–2.25 ms), „niedokładne i bez sprzężenia pozy"; stan z kamery głębi typu Kinect (<$120, 30 Hz); sterowanie u ∈ R⁴ (4 serwa); **częstotliwość sterowania i dyskretyzacja 2 Hz**.
  - Dane: „wymagany czas interakcji to tylko **50 s na sterownik i 230 s łącznie**"; z wykorzystaniem sekwencyjnej natury zadania (transfer między klockami) **90 s** zamiast 230 s (w tekście pada też 55 s na sterownik dla innego wariantu — kontekstu nie odczytałem w pełni).
  - Ograniczenia: polityka uczona osobno dla każdego klocka; sterowanie bardzo wolne (2 Hz); koszt obliczeń uczenia polityki w GP (autorzy wspominają o narzucie obliczeniowym, liczby nie wyciągnąłem).

- **Deep Reinforcement Learning in a Handful of Trials using Probabilistic Dynamics Models** (PETS; Chua i in., NeurIPS 2018, arXiv 1805.12114) [ABSTRAKT] — [źródło](https://arxiv.org/abs/1805.12114) — „8 i 125 razy mniej próbek niż Soft Actor Critic i Proximal Policy Optimization" na half-cheetah przy tej samej wydajności asymptotycznej (symulacja).

- **Model-Based Policy Search Using Monte Carlo Gradient Estimation with Real Systems Application** (MC-PILCO, 2021, arXiv 2101.12115) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2101.12115) — GP + gradient Monte Carlo; lepsza efektywność danych niż inne GP-MBRL na cart-pole; zastosowany na rzeczywistych układach z częściowo mierzalnym stanem (podkreślona konieczność modelowania układu pomiarowego i estymatorów). Powiązane: **Learning Control from Raw Position Measurements** (VF-MC-PILCO, 2023, arXiv 2301.13183) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2301.13183) — stan „velocity-free" z historii pozycji i wejść, gdy prędkości nie da się mierzyć (sytuacja serw hobby).

- **Model-Based Policy Search for Automatic Tuning of Multivariate PID Controllers** (2017, arXiv 1703.02899) [ABSTRAKT] — [źródło](https://arxiv.org/abs/1703.02899) — PILCO rozszerzony do strojenia sprzężonych regulatorów PID wyłącznie z danych.

- **Neural-Fly Enables Rapid Learning for Agile Flight in Strong Winds** (Science Robotics 2022, arXiv 2205.06908) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2205.06908) — reprezentacja (baza cech) uczona offline z **12 minut danych lotu**; online tylko composite adaptation współczynników liniowych — wzorzec „mała sieć + klasyczna adaptacja" (quadrotor, nie ramię).

---

## 7. Strojenie sterowników przez Bayesian optimization — liczby eksperymentów (uzupełnienie sekcji 3)

- **Automatic LQR Tuning Based on Gaussian Process Global Optimization** (Marco i in., ICRA 2016, arXiv 1605.01950) [CZĘŚĆ] — [źródło](https://arxiv.org/abs/1605.01950) — 7-DoF ramię (Kuka LWR robota Apollo) balansujące wahadło; problem 2D: najlepszy sterownik po **20 iteracjach** (każda to eksperyment na robocie); problem 4D: sterownik początkowy destabilizował układ, po **46 iteracjach** wynik ok. 31.7% lepszy niż w eksperymentach 2D z długim wahadłem.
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

## 10. Koopman / SINDy — liczby danych (uzupełnienie sekcji 4)

- **Modeling and Control of Soft Robots Using the Koopman Operator and Model Predictive Control** (Bruder i in., RSS 2019, arXiv 1902.02827) [CZĘŚĆ] — [źródło](https://arxiv.org/abs/1902.02827) — pneumatyczne miękkie ramię; oba MPC w pętli zamkniętej przy 10 Hz, horyzont 2.5 s (N_h = 25); średni błąd śledzenia **K-MPC 1.26 cm vs 2.45 cm** dla MPC na liniowym modelu state-space; zadania o długości 90–300 s. Ilości danych identyfikacyjnych nie wyciągnąłem.
- **Sparse identification of nonlinear dynamics for model predictive control in the low-data limit** (Kaiser, Kutz, Brunton, 2018, arXiv 1711.05501) [CZĘŚĆ] — [źródło](https://arxiv.org/abs/1711.05501) — w przykładzie z porównaniem modeli długości danych treningowych najlepszego modelu każdego typu: **m(DMDc) = 20, m(SINDYc) = 85, m(NN) = 10³** (jednostki jak w pracy; rząd 10–50× mniej danych dla SINDYc niż dla sieci); przy podobnej jakości sterowania czas wykonania MPC z SINDYc jest **37× krótszy** niż z siecią neuronową; autorzy proponują DMDc jako model tymczasowy po nagłej zmianie dynamiki, zanim wytrenuje się SINDy. Przykłady są symulacyjne (układy niskowymiarowe), nie ramiona.
- **RDS-DeePC: Robust Data Selection for Data-Enabled Predictive Control via Sensitivity Score** (2025, arXiv 2511.22952) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2511.22952) — dwa otwarte problemy DeePC: złożoność obliczeniowa rosnąca sześciennie z rozmiarem danych i degradacja przy zanieczyszczonych danych. **Atlas-DeePC** (2026, arXiv 2611.18266) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2611.18266) — dla systemów nieliniowych kombinacje liniowe zapisanych trajektorii „mogą nie spełniać dynamiki systemu". **An Online Adaptation Strategy for Direct Data-driven Control** (2023, arXiv 2304.03386) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2304.03386) — fundamental lemma działa dla systemów „liniowych i słabo nieliniowych"; dla silniejszych nieliniowości reprezentację trzeba aktualizować online.

---

## 11. Movement primitives jako niskowymiarowa przestrzeń uczenia

### Takeaway
Policy search w przestrzeni parametrów DMP na prawdziwych robotach to dziesiątki prób (rząd 75–100), nie miliony kroków; metody black-box źle skalują się z wymiarem polityki.

### Cited Findings
- **Policy Search for Motor Primitives in Robotics** (Kober & Peters, Machine Learning 2011; wersja NeurIPS 2008) [SNIPPET] — [źródło](https://link.springer.com/content/pdf/10.1007/s10994-010-5223-6.pdf) — PoWER na prawdziwym Barrett WAM (Ball-in-a-Cup, Underactuated Swing-Up): inicjalizacja przez imitation z demonstracji kinestetycznej, potem poprawa przez RL. Liczby epizodów nie zweryfikowałem w tekście; przegląd **A Survey of Behavior Learning Applications in Robotics** (2019, arXiv 1906.01868) [SNIPPET] — [źródło](https://arxiv.org/abs/1906.01868) — wg tekstu wyniku wyszukiwania podaje „udane zachowanie po 75 epizodach" dla ball-in-a-cup (nie potwierdziłem, której pracy dotyczy).
- Praca warsztatowa DMP + Bayesian optimisation (rzuty i przewracanie na prawdziwym robocie) [SNIPPET] — [źródło](https://www.birmingham.ac.uk/Documents/college-eps/metallurgy/tigworkshop/4.pdf) — 80 prób optymalizacji + 10 prób weryfikacyjnych z najlepszymi parametrami.
- **Dimensionality Reduction and Prioritized Exploration for Policy Search** (2022, arXiv 2203.04791) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2203.04791) — black-box optimization „nie skaluje się dobrze z rosnącym wymiarem polityki, co prowadzi do wysokiego zapotrzebowania na próbki".
- **Active Contextual Entropy Search** (2015, arXiv 1511.04211) [ABSTRAKT] — [źródło](https://arxiv.org/abs/1511.04211) — contextual policy search dla movement primitives przez BO; wyniki tylko symulacyjne.
- **Dynamic Movement Primitives in Robotics: A Tutorial Survey** (Saveriano i in., 2021/2023, arXiv 2102.03861) [SNIPPET] — [źródło](https://arxiv.org/abs/2102.03861) — PoWER i DMP zastosowane do zadań dynamicznych (ball-in-a-cup, pancake flipping — Kormushev 2010); liczby prób w snippetach brak.

### Gaps
- Dokładne liczby prób PI2/PoWER z prac źródłowych (strony TU Darmstadt/Springer niedostępne) — niezweryfikowane.

---

## 12. Feedforward uczony z danych: inverse dynamics, korekta referencji, residual RL

### Cited Findings
- **Real-Robot Deep Reinforcement Learning: Improving Trajectory Tracking of Flexible-Joint Manipulator with Reference Correction** (Pavlichenko & Behnke, 2022, arXiv 2203.07051) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2203.07051) — sterownik PĘTLI ZEWNĘTRZNEJ (ograniczone korekty referencji) uczony deep RL off-policy **w mniej niż dwie godziny bezpośrednio na prawdziwym robocie** (7-DoF Baxter); poprawia śledzenie względem sterownika producenta i uogólnia na niewidziany ładunek. Liczb błędu w abstrakcie brak.
- **Neural-Learning Trajectory Tracking Control of Flexible-Joint Robot Manipulators with Unknown Dynamics** (Chen & Wen, 2019, arXiv 1908.03269) [ABSTRAKT] — [źródło](https://arxiv.org/abs/1908.03269) — dwa podejścia do kompensacji feedforward przy serwie przegubowym: (a) ILC z gradientem z modelu forward dynamics (RNN), (b) dynamic inversion; gdy dynamika jest ściśle właściwa lub nieminimalnofazowa „np. z powodu opóźnień", stabilna odwrotność jest NIEPRZYCZYNOWA — stąd bi-directional RNN.
- **Stability-aware Residual Reinforcement Learning Framework for Robotic Manipulator Disturbance Compensation** (2026, arXiv 2609.21307) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2609.21307) — disturbance observer + residual RL z ograniczeniem akcji wyprowadzonym z analizy ISS; 6-DoF: **27.8% redukcji błędu śledzenia na sprzęcie (zero-shot sim-to-real)**, 38.0% przy zakłóceniu drganiami podstawy.
- **MIMO ILC for Precision SEA robots using Input-weighted Complex-Kernel Regression** (2020, arXiv 2010.04487) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2010.04487) — lokalne modele MIMO z complex GP regression; ok. **90% poprawy precyzji pozycjonowania** robota SEA (blisko granicy powtarzalności).
- **Iteratively Learning Muscle Memory for Legged Robots to Master Adaptive and High Precision Locomotion** (2025, arXiv 2507.13662) [ABSTRAKT + SNIPPET] — [źródło](https://arxiv.org/abs/2507.13662) — ILC + „torque library" przechowująca nauczone profile dla różnych prędkości/terenów (Cassie, A1); wg snippetu redukcja błędów przegubowych do 85% w ciągu kilku sekund.
- **On the Role of Models in Learning Control: Actor-Critic Iterative Learning Control** (2020, arXiv 2007.00430) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2007.00430) — actor-critic uczy parametry feedforward z basis functions bez jawnego modelu; na drukarce osiąga ten sam sygnał feedforward co metody model-based.
- **Real-time local Gaussian process model learning** (Nguyen-Tuong, Seeger, Peters; NIPS 2008 / Advanced Robotics 2009) [SNIPPET] — [źródło](https://proceedings.nips.cc/paper_files/paper/2008/file/01161aaa0b6d1345dd8fe4e481144d84-Paper.pdf) — LGP dokładniejszy niż LWPR, zbliżony do GPR i ν-SVR; z modelem uczonym online śledzenie na Barrett WAM lepsze niż z modelem rigid-body. Wielkości redukcji błędu ani minut danych nie znalazłem.
- Herceg, Kulić, Petrović (warsztat ICRA 2013) [SNIPPET] — [źródło](https://www.ias.informatik.tu-darmstadt.de/uploads/Research/ICRA2013/Herceg.pdf) — GP regression uczy odwzorowania (stan przegubów, planowana trajektoria) → referencja pozycji dla lekkich ramion sterowanych pozycyjnie, bez znajomości szczegółów serwa; tylko wstępne wyniki symulacyjne.
- **Data Driven Approach to Input Shaping for Vibration Suppression in a Flexible Robot Arm** (2025, arXiv 2506.14405) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2506.14405) — parametry input shapera strojone przez interpolację zmierzonych drgań resztkowych w przestrzeni roboczej.
- **Design and Experimental Validation of Sensorless 4-Channel Bilateral Teleoperation for Low-Cost Manipulators** (2025, arXiv 2507.06174) [ABSTRAKT, ucięty] — [źródło](https://arxiv.org/abs/2507.06174) — większość tanich systemów opiera się na jednostronnym sterowaniu pozycją bez sprzężenia siłowego; praca dotyczy bezczujnikowej teleoperacji bilateralnej na tanich manipulatorach.

### Inferences
- „Korekta referencji w pętli zewnętrznej" jest wspólnym mianownikiem ILC na poziomie komendy (Diff-ILC), sieci-odwrotności (Chen & Wen), RL z ograniczoną korektą (Pavlichenko) i adaptacji Wanga; różnią się tylko tym, co generuje korektę i ile danych potrzeba: 3–20 prób (ILC) vs poniżej 2 godzin (deep RL na robocie).

---

## 13. Projektowanie eksperymentu: excitation trajectories, active learning

### Cited Findings
- **Momentum Model-based Minimal Parameter Identification of a Space Robot** (2018, arXiv 1809.00367) [SNIPPET] — [źródło](https://arxiv.org/abs/1809.00367) — trajektoria jednoprzedziałowa: liczba uwarunkowania macierzy regresji ok. 10¹⁸ (pobudza tylko część parametrów); po dodaniu zoptymalizowanych przedziałów ok. 249.
- **Excitation Trajectory Optimization for Dynamic Parameter Identification Using Virtual Constraints in Hands-on Robotic System** (2024, arXiv 2401.16566) [SNIPPET] — [źródło](https://arxiv.org/abs/2401.16566) — condition number jest najbardziej uniwersalnym kryterium, ale trudnym obliczeniowo (niewypukły, okresowy); autorzy optymalizują tańsze górne ograniczenie.
- **A Convex Optimization-based Dynamic Model Identification Package for the da Vinci Research Kit** (2019, arXiv 1902.10875) [SNIPPET] — [źródło](https://arxiv.org/abs/1902.10875) — okresowe trajektorie szeregu Fouriera minimalizujące condition number macierzy regresji parametrów bazowych.
- Prace o kryteriach Sweversa (1997 i późniejsze) [SNIPPET, pośrednio] — [źródło](https://core.ac.uk/download/357214712.pdf) — kryterium condition number; późniejsze kryterium dało mniejsze przedziały niepewności estymat.
- **Sampling-Based System Identification with Active Exploration for Legged Robot Sim2Real Learning** (2025, arXiv 2505.14266) [ABSTRAKT] — [źródło](https://arxiv.org/abs/2505.14266) — domain randomization „często opiera się na heurystykach i może dawać zbyt konserwatywne polityki"; proponowana celowana identyfikacja z aktywną eksploracją.
- **Dynamic Parameter Identification of a Curtain Wall Installation Robotic Arm** (2025, arXiv 2507.17136) [SNIPPET] — [źródło](https://arxiv.org/abs/2507.17136) — trajektorie muszą być dość długie i o dostatecznej amplitudzie, by odpowiedź dynamiczna była wyraźna.

### Gaps
- Żadne ze znalezionych źródeł nie podaje, ILE danych oszczędza trajektoria optymalna względem losowej lub typowej persistently exciting (potwierdzone też przez wynik wyszukiwania).

---

## Słowa kluczowe i nazwy zjawisk

Hasła wyszukiwania (angielskie, dosłownie) i nazwy tego samego zjawiska w różnych społecznościach:

- **Uczenie między powtórzeniami**: iterative learning control (ILC), repetitive control (RC), learning control, betterment process (Arimoto), norm-optimal ILC (NOILC), P-type / PD-type / D-type ILC, model-based ILC, data-driven ILC (DDILC), terminal ILC, task-level ILC, point-to-point ILC, run-to-run control (procesy wsadowe), batch-to-batch control, iterative feedback tuning, „muscle memory" / torque library, practice-based learning.
- **Uogólnienie ILC poza jedną trajektorię**: basis-function ILC, task-flexible ILC, learned feedforward, parameterized feedforward, rational basis functions, TAIL-ILC (task analogy imitation learning), ILC-trained neural network, amortized ILC (moje określenie — brak ustalonej nazwy), collective ILC.
- **Problemy ILC**: learning transients, monotonic convergence, Q-filter / robustness filter, zero-phase filtering, high-frequency amplification, iteration-varying / trial-varying / non-repetitive disturbances, non-minimum phase, stable inversion, non-causal learning.
- **Pętla zewnętrzna wokół serwa**: inner/outer loop control, position-commanded / position-controlled robot, black-box low-level controller, closed architecture, external motion command interface (EGM, RSI, LLI), kinematic control, resolved motion rate control, reference correction, reference governor, command shaping / command pre-compensation, setpoint feedforward, dynamic inversion of inner loop, execution error / task-execution mismatch (społeczność VLA/LfD), actuator net, actuator modeling.
- **Adaptacja**: adaptive control, Slotine–Li adaptive controller, adaptive computed torque, MRAC, L1 adaptive control, composite adaptation, concurrent learning, composite learning, time-delay control / time-delay estimation (TDE), disturbance observer (DOB), periodic-disturbance observer, adaptive friction compensation, backlash inverse, dead-zone inverse, adaptive-control-oriented meta-learning, online adaptation of last layer.
- **Sterowanie z danych**: data-driven control, direct vs indirect data-driven control, Willems' fundamental lemma, behavioral systems theory, persistency of excitation, Hankel matrix, mosaic-Hankel, DeePC (data-enabled predictive control), DDPC, RoKDeePC (kernelized), Select-DPC, data-driven LQR, VRFT (virtual reference feedback tuning), iFIR, extremum seeking, Bayesian optimization controller tuning, SafeOpt, entropy search, auto-tuning.
- **Modele z danych**: Koopman operator, EDMD, DMDc, lifting functions / observables / dictionary, bilinear Koopman, deep Koopman, SINDy / SINDYc / SINDy-MPC, sparse regression, system identification, base inertial parameters, excitation trajectory, optimal experiment design, condition number criterion, active exploration.
- **GP i MBRL**: PILCO, MC-PILCO, deep PILCO, GP-MPC, cautious MPC, PETS, MPPI, learning-based MPC, safe learning-based control, velocity-free state.
- **Prymitywy ruchu**: dynamic movement primitives (DMP), ProMP, motor primitives, PoWER, PI2, CMA-ES, black-box policy search, contextual policy search, episodic policy search.
- **Feedforward z danych**: inverse dynamics learning, LWPR, local Gaussian process (LGP), feedback error learning (FEL), input shaping, residual learning, residual RL, physics-guided neural network feedforward.
- **Uczciwe porównania**: asymmetric comparison, feedforward information asymmetry, tuned baseline, geometric control vs RL, optimal control vs RL, safe-control-gym.

---

## Wyniki negatywne i spory

1. **ILC nie jest monotoniczne „za darmo".** Abstrakt „Iterative Learning Control — Gone Wild" mówi o „learning transients" o dużej amplitudzie mimo spełnionego kryterium zbieżności ([2210.05351](https://arxiv.org/abs/2210.05351)); Koç i in. pokazują niemonotoniczność ILC z niedokładnym modelem i ryzyko uszkodzenia robota ([1807.01918](https://arxiv.org/abs/1807.01918)); w rope ILC dalsze uczenie po sukcesie psuje komendę, więc uczenie jest zatrzymywane po pierwszym sukcesie ([2602.21302](https://arxiv.org/abs/2602.21302)).
2. **ILC bez modelu nie zawsze zbiega na 6-DoF.** W Dual ILC jedna z trzech auto-parametryzacji stagnuje przez 200 prób w symulacji UR10e; układy z luzem potrzebują do 50 prób ([2509.18723](https://arxiv.org/abs/2509.18723)).
3. **Dodanie sieci do pętli ILC pogarsza dokładność asymptotyczną.** RILC: 0.023 rad vs 0.004 rad (ILC) i 0.002 rad (NOILC) po 20 iteracjach w warunkach nominalnych; zysk jest w pierwszej próbie i przy niedopasowaniu modelu ([2610.28329](https://arxiv.org/abs/2610.28329)).
4. **Zamrożona polityka RL nie dorównuje ILC w śledzeniu.** W tej samej pracy polityka PPO ma RMSE 0.279 rad i nie poprawia się między próbami; cytowane tam prace stwierdzają, że sama polityka RL „nie wystarcza do śledzenia wysokiej precyzji" bez warstw korekcyjnych ([2610.28329](https://arxiv.org/abs/2610.28329)).
5. **Mała sieć rezydualna na PID może szkodzić.** PID + residual MLP pogarsza śledzenie w 2 z 3 konfiguracji (overfitting), wprowadza trwałą oscylację przy małym ograniczeniu i może łamać pasywność ([2603.29882](https://arxiv.org/abs/2603.29882)).
6. **Sieć wyuczona na ILC z symulatora traci na sprzęcie.** Chen & Wen: poprawa na fizycznym robocie jest mniejsza niż w symulatorze; dostrojenie warstwy wyjściowej na 20 trajektoriach zmienia błąd tylko z 14.01° na 13.68°; metoda zakłada deterministyczną, powtarzalną dynamikę ([1903.00082](https://arxiv.org/abs/1903.00082)).
7. **Samo uczenie nadzorowane z trajektorii nie wystarcza (spór).** Według tekstu wyniku wyszukiwania autorzy guided policy search stwierdzają, że użycie zbioru trajektorii jako zbioru treningowego jest „niewystarczające" i trajektorie trzeba iteracyjnie dopasowywać do polityki ([1501.05611](https://arxiv.org/pdf/1501.05611v1)) [SNIPPET]; Chen & Wen twierdzą przeciwnie dla odwzorowania feedforward (bez sprzężenia) ([1903.00082](https://arxiv.org/abs/1903.00082)). Różnica: polityka ze sprzężeniem vs filtr feedforward.
8. **Spór RL vs sterowanie klasyczne.** Song i in.: RL wygrywa z optimal control w wyścigach dronów, bo optymalizuje lepszy cel ([2310.10943](https://arxiv.org/abs/2310.10943)); „Leveling the Playing Field": po usunięciu trzech asymetrii różnice są „znacznie mniejsze niż publikowano", geometric control ma niższy błąd ustalony, RL lepszy stan przejściowy ([2506.17832](https://arxiv.org/abs/2506.17832)); studium drone ball balancing: przewaga RL nad PID wynikała z bogatszych obserwacji, nie z lepszego strojenia ([2509.21122](https://arxiv.org/abs/2509.21122)).
9. **Metody model-based nie są odporniejsze na wszystko.** safe-control-gym: LQR i GP-MPC lepiej znoszą niepewność parametrów, ale nie szum wejścia; GP-MPC ogranicza niska częstotliwość sterowania ([2109.06325](https://arxiv.org/abs/2109.06325)).
10. **Adaptacja w pętli zewnętrznej ma limit prędkości.** Wang: kompensacja dynamiczna wykonywana z wolniejszą pętlą zewnętrzną „degraduje, a w skrajnych przypadkach destabilizuje" przy szybkich ruchach; teoria nie obejmuje opóźnienia ani luzu ([1603.05557](https://arxiv.org/abs/1603.05557)).
11. **Koopman: deklaracje efektywności danych bez gwarancji.** Przegląd przyznaje brak zbieżności modelu lifted linear dla systemów z wejściem i otwarty status systemów hybrydowych z wejściami ([2408.04200](https://arxiv.org/abs/2408.04200)); modele lifted linear nie oddają nieliniowej aktuacji ([2105.08036](https://arxiv.org/abs/2105.08036)).
12. **DeePC: koszt i nieliniowość.** Złożoność rośnie sześciennie z danymi ([2511.22952](https://arxiv.org/abs/2511.22952)); predyktor liniowy zawodzi przy zmianie tarcia (RoKON: Linear DeePC 0.02502 m/s na trzeciej powierzchni vs 0.01084) ([2610.35458](https://arxiv.org/abs/2610.35458)); demonstracje na ramionach używają wejść prędkościowych lub są symulacyjne.
13. **BO skaluje się słabo na sprzęcie.** Większość ze 110 zastosowań sprzętowych stroi mniej niż 10 parametrów ([2609.09403](https://arxiv.org/abs/2609.09403)).
14. **PILCO na tanim ramieniu działał przy 2 Hz** z zewnętrzną kamerą; to nie jest sterowanie śledzące o niskiej latencji ([RSS 2011](https://www.roboticsproceedings.org/rss07/p08.pdf)).
15. **VRFT/iFIR jest liniowy** — autorzy sami wskazują „oczywiste ograniczenia" wobec nieliniowości manipulatora i dominację stiction przy wolnych modelach odniesienia ([2603.29882](https://arxiv.org/abs/2603.29882)).

---

## Luki i kandydaci na tezy

Zastrzeżenie: „nie znalazłem" oznacza brak trafień w podanych zapytaniach, nie dowód nieistnienia. arXiv API czasem zwracało puste odpowiedzi; literatura IEEE/Automatica poza arXiv nie była przeszukiwana bezpośrednio.

### L1. ILC na poziomie komendy pozycji dla ramienia z serwami hobby (luz, tarcie, opóźnienie magistrali)
- Rozumowanie: ILC na poziomie komendy działa na cobotach i robotach przemysłowych o wysokiej powtarzalności (3–8 prób, [2611.01220](https://arxiv.org/abs/2611.01220), [1903.00082](https://arxiv.org/abs/1903.00082)); przy luzie przekładni potrzeba do 50 prób ([2509.18723](https://arxiv.org/abs/2509.18723)). Dla serw klasy STS3215/Dynamixel nie ma liczb.
- Zapytania: WebSearch `iterative learning control low-cost robot arm hobby servo Dynamixel backlash tracking error reduction iterations` (brak wyników sprzętowych dla serw hobby); WebSearch `"iterative learning control" "SO-100" OR "SO-101" OR "LeRobot" OR "Koch" OR "Feetech" OR "STS3215" tracking` (brak trafień); arXiv API `abs:"iterative learning control" AND (abs:robot OR abs:manipulator OR abs:arm)` (37 wyników, żaden o serwach hobby); arXiv API `(abs:"low-cost" OR abs:"hobby" …) AND (manipulator …) AND (… "iterative learning")` (2 wyniki, nietrafne).
- Tani test falsyfikowalny (nie wykonywać teraz): w istniejącej symulacji serwa pozycyjnego uruchomić ILC z Q-filtrem na `q_cmd` z modelem różnicowym z ≤15 prób; teza: RMSE śledzenia ≥5× niższe niż „wyślij cel" w ≤10 próbach przy fizyce nominalnej; obalona, jeśli zysk <2× lub błąd rośnie między próbami przy luzie w zakresie treningowym.

### L2. ILC jako nauczyciel małej sieci feedforward („amortized ILC") vs RL / world model przy równym budżecie prób
- Rozumowanie: istnieją Chen & Wen (robot przemysłowy, dane z symulatora producenta), TAIL-ILC (symulacja mechatroniki, [2303.14402](https://arxiv.org/abs/2303.14402)), sieć + ILC dla tarcia ([2511.11850](https://arxiv.org/abs/2511.11850)) oraz — wg opisu w [2610.28329](https://arxiv.org/abs/2610.28329) — Ma i in. 2023 (ILC offline jako generator danych dla sieci, robot z elementami elastycznymi). Nie znalazłem: porównania z RL przy równym koszcie, oceny poza zakresem fizyki treningowej, ani tanich ramion.
- Zapytania: WebSearch `"iterative learning control" update as supervision for neural network policy "trial-to-trial" generalize across trajectories robot learning from ILC corrections amortized`; arXiv API `all:"iterative learning control" AND all:"neural network" AND all:robot` (3 wyniki); arXiv API `abs:"iterative learning control" AND (abs:"reinforcement learning" OR abs:"policy")` (5 wyników).
- Tani test: ILC na 20 trajektoriach → MLP ≤10 tys. parametrów (okno `q_des` → `q_cmd`); teza: na niewidzianych trajektoriach MLP bije „wyślij cel" i liniowy prefiltr FIR dopasowany do tych samych par; obalona, jeśli FIR (least squares) jest równie dobry lub lepszy — wtedy sieć jest zbędna.

### L3. Adaptacja między próbami zamiast domain randomization w rogu „długie opóźnienie × niskie tarcie lepkie"
- Rozumowanie: projekt zmierzył, że stały PD scaffold szkodzi właśnie tam. W RILC przy niedopasowaniu ILC po 20 próbach ma 0.112 rad vs 0.287 rad polityki RL ([2610.28329](https://arxiv.org/abs/2610.28329)); stabilna odwrotność przy opóźnieniu jest nieprzyczynowa ([1908.03269](https://arxiv.org/abs/1908.03269)), co ILC naturalnie obsługuje (korekta z przesunięciem w czasie). Nie znalazłem badań ILC przy zmiennym opóźnieniu magistrali na tanich ramionach.
- Zapytania: jak w L1 oraz WebSearch `adaptive control "position-controlled" robot "outer loop" servo time delay backlash … Dynamixel experiment`.
- Tani test: w tym rogu fizyki 5 prób ILC z identyfikowanym przesunięciem czasowym; teza: ILC odzyskuje ≥50% utraconej jakości względem warunków nominalnych bez ponownego treningu polityki; obalona, jeśli pojawia się learning transient (błąd rośnie w próbach 2–5) lub zysk <10%.

### L4. Sterowanie adaptacyjne w pętli zewnętrznej przy interfejsie komend pozycji z opóźnieniem i luzem
- Rozumowanie: jedyna rygorystyczna praca to Wang 2016 (UR10, okres 0.2 s, bez opóźnienia i luzu w analizie) ([1603.05557](https://arxiv.org/abs/1603.05557)); L1-DS jest tylko symulacyjne ([2511.09790](https://arxiv.org/abs/2511.09790)); time-delay control z Dynamixelem dotyczy narzędzia, nie ramienia ([2605.31405](https://arxiv.org/abs/2605.31405)).
- Zapytania: arXiv API `abs:"adaptive control" AND (abs:manipulator OR abs:"robot arm") AND (abs:"position-controlled" OR abs:"position controlled" OR abs:"position command" OR abs:"outer loop" OR abs:"outer-loop")` (2 wyniki); arXiv API `abs:"L1 adaptive" AND (abs:manipulator OR abs:robot)` (3 wyniki, żaden sprzętowy na ramieniu); arXiv API `abs:"concurrent learning" AND abs:adaptive AND (abs:manipulator OR abs:robot)` (3 wyniki, nietrafne); WebSearch jak w L3.
- Tani test: zastąpić stały PD scaffold feedforwardem o 3–5 parametrach na przegub (wzmocnienie, opóźnienie, grawitacja, Coulomb) aktualizowanych recursive least squares (identyfikacja LS w projekcie już działa); teza: wersja adaptacyjna nie pogarsza odporności w rogu z L3, a stała pogarsza; obalona, jeśli wersja adaptacyjna jest tam nie lepsza niż brak scaffoldu.

### L5. DeePC na ramieniu z serwami hobby i komendą pozycji
- Rozumowanie: demonstracje DeePC na ramionach to wejścia prędkościowe (Kinova, [2504.07292](https://arxiv.org/abs/2504.07292)), symulacja (RoKON, [2610.35458](https://arxiv.org/abs/2610.35458)) i miękkie ramiona ([2510.08953](https://arxiv.org/abs/2510.08953)). Luz to histereza, której predyktor LTI nie reprezentuje — stąd oczekiwany wynik NEGATYWNY.
- Zapytania: WebSearch `"data-enabled predictive control" OR "DeePC" Dynamixel OR "hobby servo" OR "low-cost robot arm" OR "SO-100" OR "position-controlled" manipulator experiment` (brak trafień); arXiv API `(abs:DeePC OR abs:"data-enabled predictive control") AND (abs:robot OR abs:manipulator OR abs:arm)` (13 wyników, żaden o serwach hobby).
- Tani test: regularyzowany DeePC z ≤300 próbkami na przegub vs „wyślij cel" + odwrotność modelu pierwszego rzędu z opóźnieniem z LS; teza negatywna: DeePC nie wygrywa przy luzie powyżej progu z zakresu treningowego i kosztuje >10× więcej obliczeń na krok; obalona, jeśli DeePC wygrywa o ≥20% RMSE.

### L6. VRFT / prefiltr FIR na poziomie komendy (3 minuty danych) jako najtańszy „uczony" baseline
- Rozumowanie: iFIR z 3 minut danych bije PID na Franka przy sterowaniu momentem ([2603.29882](https://arxiv.org/abs/2603.29882)); odpowiednika na poziomie komendy pozycji dla tanich ramion nie znalazłem. To naturalny baseline dla reguły projektu „porównuj z najlepszą tanią metodą klasyczną".
- Zapytania: arXiv API `(abs:"virtual reference feedback tuning" OR abs:VRFT OR abs:"iterative feedback tuning") AND (abs:robot OR abs:manipulator OR abs:servo)` (1 wynik — iFIR); WebSearch `position-controlled robot arm learned feedforward command pre-compensation inner servo loop … "position command" learning inverse`.
- Tani test: dopasować least squares prefiltr FIR (20–200 współczynników) z 3 min pobudzenia multisine; teza: redukcja RMSE względem „wyślij cel" ≥30% przy koszcie treningu <2 min CPU; obalona, jeśli <10% albo jeśli zysk znika poza zakresem fizyki treningowej szybciej niż dla polityki uczonej.

### L7. Kiedy mała sieć rezydualna pomaga, a kiedy szkodzi
- Rozumowanie: wynik negatywny iFIR (overfitting, oscylacje) ([2603.29882](https://arxiv.org/abs/2603.29882)) vs pozytywny residual RL z ograniczeniem ISS (27.8%) ([2609.21307](https://arxiv.org/abs/2609.21307)) i RILC. Niezbadane: czy o wyniku decyduje źródło etykiet (dane z pobudzenia vs komendy zbieżnego ILC) i twarde ograniczenie amplitudy.
- Zapytania: arXiv API `(abs:backlash OR abs:"dead zone") AND abs:adaptive AND (abs:manipulator OR abs:"robot arm" OR abs:servo)` (6 wyników); WebSearch z L2.
- Tani test: ta sama mała sieć uczona (a) na danych pobudzenia, (b) na parach z ILC; teza: tylko (b) poprawia względem prefiltru liniowego na walidacji poza zakresem; obalona, jeśli (a) ≥ (b).

### L8. Ile danych oszczędza zaprojektowane pobudzenie przy identyfikacji parametrów serwa
- Rozumowanie: źródła podają poprawę liczby uwarunkowania (10¹⁸ → 249, [1809.00367](https://arxiv.org/abs/1809.00367)), ale nie oszczędność danych względem trajektorii losowych.
- Zapytania: WebSearch `optimal excitation trajectories robot dynamic identification condition number reduces data needed persistently exciting comparison random trajectories manipulator`; arXiv API `(abs:"excitation trajectory" OR … "optimal experiment design") AND (abs:manipulator OR abs:robot) AND abs:identification` (7 wyników); arXiv API `(abs:"active learning" OR abs:"active exploration" OR abs:"dual control") AND (abs:"system identification" …) AND (abs:robot OR abs:manipulator)` (2 wyniki).
- Tani test: błąd parametrów (wzmocnienie, opóźnienie, grawitacja) w funkcji liczby próbek dla multisine o zoptymalizowanej liczbie uwarunkowania vs losowych skoków zadanej; teza: ≥2× mniej próbek do tego samego błędu; obalona, jeśli <1.3×.

### L9. Koopman / EDMD dla przegubu z luzem i kwantyzacją
- Rozumowanie: przegląd wymienia systemy hybrydowe z wejściami jako otwarte ([2408.04200](https://arxiv.org/abs/2408.04200)); wpływ kwantyzacji jest badany osobno ([2501.07714](https://arxiv.org/abs/2501.07714)); brak prac o serwach z luzem. Parametryczna identyfikacja LS w projekcie już działa, więc oczekiwany wynik negatywny dla EDMD.
- Zapytania: arXiv API `abs:Koopman AND (abs:manipulator OR abs:"robot arm" OR abs:"robotic arm")` (56 wyników, przejrzane 16 najnowszych — żaden o luzie/serwach hobby); arXiv API `(abs:SINDy OR abs:"sparse identification") AND (abs:manipulator OR abs:robot) AND abs:control` (10 wyników).
- Tani test: EDMD (wielomiany + delay embedding) vs model „pierwszy rząd + opóźnienie + luz" z LS przy tej samej liczbie próbek; teza negatywna: EDMD ma większy błąd predykcji 1 s w przód; obalona, jeśli EDMD jest lepszy o ≥20%.

### L10. Protokół uczciwego porównania (trzy asymetrie) zastosowany do tanich ramion
- Rozumowanie: „Leveling the Playing Field" pokazuje, że przewagi RL kurczą się, gdy baseline dostaje ten sam cel, te same dane do strojenia i tę samą informację feedforward ([2506.17832](https://arxiv.org/abs/2506.17832)); dla manipulatorów nie znalazłem standardowego benchmarku RL vs strojony PID/MPC w dopasowanych warunkach. Strojenie baseline można ograniczyć do ok. 10·d ewaluacji BO z baseline Sobol ([2609.09403](https://arxiv.org/abs/2609.09403)).
- Zapytania: WebSearch `comparison reinforcement learning versus PID MPC robot manipulator trajectory tracking benchmark "classical" tuned baseline wins`; arXiv API `abs:"adaptive control" AND abs:"reinforcement learning" AND (abs:manipulator OR abs:"robot arm") AND (abs:comparison OR abs:compared OR abs:benchmark)` (1 wynik, nietrafny).
- Tani test: powtórzyć dotychczasowe porównanie projektu, dając baseline'owi podgląd przyszłej referencji (feedforward) i strojenie na tych samych danych; teza: przewaga metody uczonej nad baseline maleje o ≥50%; obalona, jeśli pozostaje bez zmian.

