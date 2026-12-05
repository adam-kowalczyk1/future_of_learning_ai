# Weryfikacja kluczowych twierdzeń literaturowych raportu „Tani trening robotów: mapa i tezy” (stan na 2026-12-05)

Status: W TOKU — plik zapisywany przyrostowo. Sekcje podsumowania, tabeli zbiorczej, poprawek i niespójności zostaną uzupełnione na końcu.

Metoda: dla każdej pracy pobrano `arxiv.org/abs/<id>` (tytuł, autorzy, data, abstrakt) i `arxiv.org/html/<id>` (pełny tekst HTML), a następnie przefiltrowano akapity i wiersze tabel zawierające liczby i słowa kluczowe z twierdzenia. „Głębokość” oznacza, ile tekstu faktycznie przeczytano.

---

## Notatki robocze per twierdzenie

### 1. α-RPO, arXiv:2603.12960 — POTWIERDZONE (z istotnymi zastrzeżeniami)

- Praca istnieje: „Efficient Real-World Autonomous Racing via Attenuated Residual Policy Optimization”, Trumpp, Hoornaert, Theile, Caccamo, v1 13 marca 2026. — [arXiv abs](https://arxiv.org/abs/2603.12960)
- Tabela I (sekcja V-A, „Simulated racing results, showing a subset of 7 training and 6 testing racetracks”), kolumny FTG / Stanley / DRL / BCD / RPL / α-RPO:
  - „Average Train” — total race time: 67.74 / 53.85 / **49.92 (DRL)** / 48.31 / **49.84 (RPL)** / **46.24 (α-RPO)**; collisions per lap: 0.01 / 0.00 / 0.04 / 0.00 / 0.01 / 0.00.
  - „Average Test” — total race time: 66.00 / 53.67 / **51.78 (DRL)** / 50.44 / **58.03 (RPL)** / **47.11 (α-RPO)**; collisions per lap: 0.00 / 0.00 / **0.07** / 0.06 / **0.22** / **0.00**. — [arXiv HTML, Tab. I](https://arxiv.org/html/2603.12960)
- Ewaluacja: „against-the-clock races that finish after completion of 5 laps … if a crash happens … a 5-second penalty is added … Per-racetrack results are averaged over 10 different starting positions … mean values from 5 independent training runs with different seeds” (sekcja V-3). Brak testów istotności w tekście (słowo „significant” pada tylko opisowo). — [arXiv HTML, §V-3](https://arxiv.org/html/2603.12960)
- Głębokość: sekcje V (Evaluation, Benchmark, Tab. I, Lap Results) przeczytane; reszta przejrzana nagłówkami.
- Zastrzeżenia pominięte w raporcie:
  1. Liczby to **czas całego wyścigu (5 okrążeń) w symulacji**, nie czas okrążenia, i **zawierają karę 5 s za każdą kolizję**. Dla RPL na torach testowych 0,22 kolizji/okr. × 5 okr. × 5 s ≈ 5,5 s kary, dla DRL 0,07 × 25 ≈ 1,75 s. Po odjęciu kar różnica RPL vs DRL kurczy się z ~6,3 s do ~2,5 s (szacunek własny z wartości średnich, nie liczba z pracy). Strata statycznego residualu poza zakresem to więc w dużej części **kolizje**, nie wolniejsza jazda.
  2. „Unseen” = inna **geometria toru w symulacji**, nie inna dynamika; średnie liczone na podzbiorze 7 torów treningowych i 6 testowych (pełne wyniki w dodatku C).
  3. α-RPO wygrywa także na torach treningowych (46,24 s), więc „remis” dotyczy tylko RPL vs DRL; baza (Stanley) jest regulatorem mapowym (uprzywilejowanym), a α-RPO wygasza ją do zera.
  4. 5 ziaren, odchylenia standardowe tylko na wykresach, brak testu istotności — raport to odnotowuje poprawnie.

### 2. „Tune to Learn”, arXiv:2604.02523 — CZĘŚCIOWO (liczby się zgadzają, ale kontekst i jedno porównanie są opisane nieprecyzyjnie; brak potwierdzenia RSS 2026)

- Praca istnieje: „Tune to Learn: How Controller Gains Shape Robot Policy Learning”, Bronars, Park, Agrawal (MIT), v1 2 kwietnia 2026. Komentarz arXiv nie wymienia RSS ani żadnego venue; w pełnym tekście brak „Robotics: Science” i „RSS 2026” (RSS występuje tylko jako skrót „RunningStandardScaler”). — [arXiv abs](https://arxiv.org/abs/2604.02523)
- RL ≥99%: Tab. I (sekcja V-B): „For each task, we verify that **at least one successful policy can be discovered** in every gain configuration **given appropriate environment shaping**. A checkmark indicates that gain regimes corresponding to **four corner extremes** in Fig. 2 yield working controllers (99%+ success rate).” — [arXiv HTML, Tab. I](https://arxiv.org/html/2604.02523)
- „Agnostic”: praca sama tak pisze — „Reinforcement learning (RL) from scratch is agnostic to gain setting, **as long as the remaining hyperparameters are tuned to be compatible with the given gain setting**” (Wstęp, punkt 2). Wynik V-B-III: „Sample efficiency and training stability are comparable across gain regimes”, z wyjątkiem „compliant, underdamped regime on G1 Track-Velocity, where only one viable configuration was found”. Autorzy przyznają też, że krajobraz optymalizacji zależy od wzmocnień bez spójnego trendu. — [arXiv HTML, §I, §V-B](https://arxiv.org/html/2604.02523)
- 0,043 vs 0,010: Tabela VIII (dodatek A-I-1, „Statistical Significance Analysis”): „Joint-Reach (no DR) 0.043 0.010”, gdzie 0,043 to średni błąd trajektorii w regionie **stiff-overdamped 𝒢^SO**, a 0,010 to średnia **dla całej reszty siatki wzmocnień 𝒢∖𝒢^SO** (nie dla jednego „miękkiego” ustawienia). Pozostałe warunki: Joint-Reach z DR 0,060 vs 0,018; EE-Reach bez DR 0,198 vs 0,123; jednostronny Mann-Whitney z Bonferronim, p = 1,9·10⁻³⁶ / 1,7·10⁻²⁰ / 3,5·10⁻³⁶. Błąd = MSE pozycji **plus prędkości** (Eq. 11), średnio z 30 przebiegów na robocie **Franka Research 3**, zadania sięgania. — [arXiv HTML, App. A-I-1, Tab. VIII; §IV-C](https://arxiv.org/html/2604.02523)
- Mechanizm: „The dominant failure mode is high-frequency oscillation, which persists even with domain randomization … the low-level controller itself is stable under smooth commands; the oscillation only appears during closed-loop policy execution” (Result V-C). — [arXiv HTML, §V-C](https://arxiv.org/html/2604.02523)
- Częstotliwość polityki: „the fraction of jitter failures across the full gain grid drops from 21.8% at 100 Hz to 5.0% at 10 Hz, with the sharpest reduction occurring between 50 Hz and 20 Hz” (Result V-C-III); polityki dla 10/20/50/100 Hz **trenowane od nowa** i uruchamiane na prawdziwym robocie, z parametrami SysID z 50 Hz (dodatek A-H). — [arXiv HTML, §V-C-III, App. A-H](https://arxiv.org/html/2604.02523)
- Słowa „delay” i „latency”: 0 wystąpień w pełnym tekście HTML (potwierdza stwierdzenie raportu z wiersza 61).
- SysID: „System identification achieves the lowest modeling error under stiff and overdamped gains” (Result V-C-I) — raport to oddaje poprawnie.
- Głębokość: wstęp, V-B, V-C, dodatki A-H i A-I-1 przeczytane; reszta nagłówkami.
- Zastrzeżenia pominięte: (a) 99%+ dotyczy **czterech narożników siatki** i istnienia **co najmniej jednej** udanej polityki po strojeniu kształtowania środowiska/hiperparametrów, nie „każdego reżimu” przy tych samych ustawieniach; (b) 0,043 vs 0,010 to region vs reszta siatki, w jednym z trzech warunków (bez DR, przestrzeń stawów), jednostka to MSE pozycji+prędkości; (c) sim-to-real badano tylko na zadaniach sięgania Franki (1 kHz pętla wewnętrzna, 50 Hz polityka), nie na tanich serwach; (d) symulacja fizyki 100 Hz vs 1 kHz na sprzęcie — autorzy sami wskazują to jako źródło luki; (e) venue RSS 2026 niepotwierdzone w źródle.

### 3. arXiv:2607.24079, K_D^eff = K_D − δt·K_P — POTWIERDZONE (wzór), ale kontekst zastosowania różni się od użycia w raporcie

- Praca istnieje: „Effective Parameters, Real Behavior: Renormalization for Robotics — From Infinite Electron Mass to Sim-to-Real Gap”, Sun, Guo, Ren, Yi, Yang, v1 27 lipca 2026. — [arXiv abs](https://arxiv.org/abs/2607.24079)
- Sekcja 2 „PD Control at Finite Simulation Frequency”: „At a finite simulation frequency, the joint state used by the controller is slightly behind the continuously evolving state. We represent this difference by a **small effective delay δt, where δt ∝ 1/f_sim**.” Dynamika: J q̈ = K_P[q_d − q(t−δt)] + K_D[q̇_d − q̇(t−δt)]; rozwinięcie Taylora pierwszego rzędu q(t−δt) = q − δt q̇ + O(δt²), q̇(t−δt) = q̇ − δt q̈ + O(δt²). Wynik (Eq. 9–11): „**K_D^eff = K_D − δt K_P**”, „**J^eff = J − δt K_D**” oraz człon feedforward δt K_P q̇_d. — [arXiv HTML, §2](https://arxiv.org/html/2607.24079)
- Wniosek praktyczny autorów: w symulatorze wpisać K_D^sim = K_D^real + δt K_P^real + O(δt²) i J^sim = J^measured + δt K_D^real; „The precise magnitude of δt depends on the simulator implementation”; „A few gains and inertia parameters may become insufficient when compliance, friction, **delay**, and history dependence are all important.” — [arXiv HTML, §2](https://arxiv.org/html/2607.24079)
- Głębokość: cała sekcja 2 przeczytana; dodatek A (wyprowadzenie wielostawowe) nieprzeczytany.
- Warunki przybliżenia pominięte w raporcie: (a) δt jest **małe** (rozwinięcie pierwszego rzędu, pominięte O(δt²)); (b) δt to **efektywne opóźnienie wynikające z dyskretyzacji symulatora**, nie zmierzone opóźnienie komunikacji serwa — przeniesienie na fizyczne opóźnienie rzędu dziesiątek ms jest ekstrapolacją raportu; (c) opóźnienie dotyczy **pomiaru stanu wewnątrz pętli PD** (q i q̇ opóźnione o to samo δt); (d) ta sama poprawka zmienia też efektywną bezwładność (J − δt K_D) — raport podaje tylko połowę wyniku; (e) autorzy nie mierzą tego na politykach uczonych. Raport poprawnie oznacza to jako „wyprowadzenie” i „brak pomiaru dla polityk uczonych”.

