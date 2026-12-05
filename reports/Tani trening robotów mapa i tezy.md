# Biologia dyktuje tezy dla taniego ramienia

W przejrzanej literaturze nie znaleziono ani jednej publikacji, w której sterowanie ramienia klasy SO-ARM100 / SO-101 / Koch byłoby uczone od zera metodą prób i błędów bezpośrednio na sprzęcie; najtańsze udokumentowane drogi to dziś pomiar własności serwa zamiast szerokiego losowania fizyki, poprawianie komendy między powtórzeniami tego samego ruchu (3–20 powtórzeń) i małe polityki naśladujące ok. 100 demonstracji. Biologia podpowiada architekturę, którą tanie serwo już ma: szybka, lokalna stabilizacja siedzi na obwodzie (mięsień i rdzeń kręgowy; w ramieniu — pętla pozycyjna wewnątrz serwa), a wolny ośrodek wysyła rzadkie nastawy z wyprzedzeniem i najpierw uczy się przewidywać, a dopiero potem sterować. Dotychczasowy wynik projektu — stały regulator PD wokół uczonej sieci kosztuje 6–9% poza zakresem fizyki z treningu — jest **CZĘŚCIOWO ZNANY** i ma poważne zastrzeżenie: w symulatorze projektu człon PD jest opóźniony razem z siecią, a w prawdziwym serwie pętla działa przed opóźnieniem magistrali, więc na sprzęcie znak efektu może być odwrotny. Raport formułuje 23 tezy uporządkowane od zasad biologicznych; pięciu najlepszych kandydatów to położenie pętli względem opóźnienia (T1), jedna liczba tłumienia wyjaśniająca stratę (T2), uczenie między powtórzeniami jako najtańszy punkt odniesienia (T11), cztery harmonogramy pomocy (T7) i miękkość serwa jako zmienna uczenia (T3). Trzy tezy da się sprawdzić bez nowego treningu, na już istniejących biegach projektu (T2, T21, T22). **Żadna teza nie jest potwierdzona — nic nie zostało uruchomione.** Dowody są nierówne: większość źródeł czytano we fragmentach lub ze streszczeń, wiele kluczowych prac z 2026 r. to nierecenzowane preprinty, a „nie znalazłem" opiera się zwykle na jednym–dwóch zapytaniach.

**Jak czytać oznaczenia.** Przy liczbach, których nie potwierdzono w pełnym tekście, zostają znaczniki z notatek, ujednolicone do czterech: **[PT]** — czytano fragmenty pełnego tekstu (wyniki, ograniczenia; prawie nigdy całość); **[ABS]** — tylko streszczenie pracy (w części notatek zapisywane jako [A]); **[SNIP]** — tylko skrót zwrócony przez wyszukiwarkę, źródła nie otwierano (w części notatek [S]); **[P]** — z pamięci, niezweryfikowane. Liczba bez znacznika pochodzi z fragmentu pełnego tekstu. Oceny nowości mają trzy stopnie: ZNANE, CZĘŚCIOWO ZNANE, NIE ZNALAZŁEM — ten ostatni znaczy „nie pojawiło się w wypisanych zapytaniach", a nie „nie istnieje". Litery g, d, δ i SMD oznaczają wielkość efektu w badaniach na ludziach (umownie: 0,2 mały, 0,5 średni, 0,8 duży); metaanaliza to zbiorcze przeliczenie wielu badań; p to szansa, że taki wynik wyszedłby z samego przypadku; preprint to praca udostępniona przed recenzją.

## Mapa dziedziny: ustalone jest niewiele, sporne są wzmocnienia i losowanie fizyki, niezmierzone — tanie serwa

Najpierw kilka pojęć, bez których dalsza część jest nieczytelna.

| Pojęcie | Jedno proste zdanie |
|---|---|
| polityka (policy) | Przepis — zwykle mała sieć neuronowa — który z tego, co robot widzi i czuje, wylicza następną komendę. |
| reinforcement learning (RL) | Uczenie metodą prób i błędów: robot próbuje, dostaje ocenę liczbową (nagrodę) i poprawia politykę. |
| imitation learning / behavior cloning (BC) | Uczenie przez naśladowanie: polityka kopiuje ruchy pokazane przez człowieka. |
| od zera (from scratch) | Bez demonstracji, bez gotowych wytrenowanych modeli i bez wcześniejszego treningu w symulatorze. |
| serwo pozycyjne | Silniczek z przekładnią i własną elektroniką, któremu podaje się kąt docelowy; jak tam dojechać, decyduje samo. |
| regulator PD | Najprostszy automat: pcha tym mocniej, im dalej do celu (P), i hamuje tym mocniej, im szybciej się zbliża (D). |
| wzmocnienie (gain, K_P, K_D) | Liczba mówiąca, jak mocno regulator reaguje; duże wzmocnienie = sztywno, małe = miękko. |
| luz (backlash), tarcie lepkie (viscous friction), opóźnienie (delay) | Luz to martwy ruch przekładni przy zmianie kierunku; tarcie lepkie to opór rosnący z prędkością, który działa jak naturalny hamulec; opóźnienie to czas między wysłaniem komendy a jej skutkiem. |
| symulator i sim-to-real | Trening w komputerowym modelu robota i przeniesienie wyniku na prawdziwy sprzęt. |
| domain randomization (DR) | Losowanie własności fizyki w symulatorze przy każdej próbie, żeby polityka nie przywykła do jednych. |
| poza zakresem (out-of-distribution, OOD) | Warunki, których w treningu nie było — np. dłuższe opóźnienie niż kiedykolwiek losowano. |
| ziarno (seed) | Numer losowości; ten sam trening z innym ziarnem daje nieco inną politykę, więc wynik trzeba powtarzać na wielu ziarnach. |
| residual policy | Sieć, która nie steruje sama, tylko dodaje poprawkę do gotowego regulatora. |

### Co jest ustalone

**Uczenie od zera na prawdziwym robocie działa szybko w chodzie, a w precyzyjnej manipulacji nie rusza bez pomocy człowieka.** Czworonóg uczy się chodzić w 20 minut na laptopie ([arXiv:2208.07860](https://arxiv.org/abs/2208.07860)), a we wszystkich kierunkach w 8 minut ([arXiv:2503.08375](https://arxiv.org/abs/2503.08375)); natomiast w jedynym bezpośrednim porównaniu z wyłączaniem składników (ablacji) dla precyzyjnej manipulacji wariant bez demonstracji i bez interwencji człowieka ma 0% sukcesu na trzech zadaniach ([arXiv:2410.21845](https://arxiv.org/abs/2410.21845)). Przy szerokim rozrzucie pozycji startowych najlepsze metody załamują się w symulacji z 84–94% do 0–2% ([arXiv:2610.05882](https://arxiv.org/abs/2610.05882)).

**Tam, gdzie własności sprzętu da się zmierzyć, pomiar wygrywa z szerokim losowaniem.** Kilka–kilkanaście przejazdów identyfikacyjnych (system identification — dopasowanie parametrów modelu do pomiarów) zamyka większość luki między symulatorem a sprzętem, a poszerzanie losowania ponad niepewność pomiaru pogarsza wynik ([arXiv:2606.22062](https://arxiv.org/abs/2606.22062)). Dla serw Dynamixel istnieje otwarta, recenzowana procedura: ok. 100 logów po 6 s na serwo zmniejsza błąd symulacji 1,5–2,9× względem prostego modelu tarcia ([arXiv:2410.08650](https://arxiv.org/abs/2410.08650)).

**Poprawianie komendy między powtórzeniami jest tanie i stare.** Iterative learning control (ILC) — metoda, w której po każdym powtórzeniu tego samego ruchu poprawia się komendę o zmierzony błąd — zbiega na ramionach w 3–20 powtórzeń także wtedy, gdy dostępny jest tylko interfejs komend pozycji ([arXiv:2611.01220](https://arxiv.org/abs/2611.01220), [arXiv:1903.00082](https://arxiv.org/abs/1903.00082)); przy luzie przekładni potrzeba do 50 prób ([arXiv:2509.18723](https://arxiv.org/abs/2509.18723)).

**Na SO-101 mała polityka naśladująca dogania duży model przy ok. 100 demonstracjach — w jednym badaniu.** ACT (mała polityka przewidująca od razu cały kawałek ruchu) trenowana dla jednego zadania osiąga 93% wobec 75% dostrojonego dużego modelu π0.5 (p = 0,07), a przy 25–50 demonstracjach przegrywa ([arXiv:2610.37170](https://arxiv.org/abs/2610.37170)). Ten sam checkpoint (zapisany stan wytrenowanej polityki) testowany dwa razy różni się tam średnio o 2 sukcesy na 10, a rozróżnienie polityk różniących się o ok. 9 punktów procentowych wymaga rzędu 500 prób na politykę ([arXiv:2503.10966](https://arxiv.org/abs/2503.10966)).

**Po stronie biologii najmocniej stoją trzy rzeczy.** Po pierwsze, ciało nie zamyka pętli sztywności przez długie opóźnienie: mięsień reaguje bez opóźnienia, odruch rdzeniowy po 20–50 ms, a ośrodki wyższe wysyłają nastawy z wyprzedzeniem — w symulacji mięśnia wcześniejsze napięcie podnosi odrzuconą energię zaburzenia z 15% do 68% ([Izzi i in. 2023](https://doi.org/10.1038/s41598-023-31179-6)). Po drugie, mózg przewiduje stan ręki z wyprzedzeniem ok. 138 ± 19 ms ([Miall i in. 2007](https://doi.org/10.1371/journal.pbio.0050316)). Po trzecie, dorosły dostraja ruch do nowych warunków dwoma procesami naraz — szybkim i nietrwałym oraz wolnym i trwałym ([Smith i in. 2006](https://pmc.ncbi.nlm.nih.gov/articles/PMC1463025/)); z parametrów tego modelu wynika stała czasowa ok. 1,6 próby dla procesu szybkiego i ok. 36 prób dla wolnego.

### Co jest sporne

**Czy lokalna pętla PD pomaga, czy szkodzi przy opóźnieniu.** Przy 20 ms opóźnienia obserwacji polityka z pętlą PD przeżywa w 93,5% przebiegów, a sterująca wprost momentem w 3,3% ([arXiv:2611.19153](https://arxiv.org/abs/2611.19153)); gdy jednak opóźnienie obejmuje samą pętlę PD, robot Cassie upada już przy 10 ms ([arXiv:1803.05580](https://arxiv.org/abs/1803.05580)), a tani czworonóg z serwami na jednej magistrali bez uwzględnienia opóźnienia 20–60 ms w treningu — według jego autorów — połamałby sobie nogi od drgań ([arXiv:2409.14721](https://arxiv.org/abs/2409.14721)). Notatki godzą te wyniki jednym zdaniem: znak zależy od tego, czy opóźnienie leży przed pętlą, czy w niej.

**Sztywno czy miękko.** RL od zera uczy się w każdym reżimie wzmocnień, ale wzmocnienia sztywne i przetłumione psują przeniesienie na sprzęt, choć dają najlepsze dopasowanie modelu ([arXiv:2604.02523](https://arxiv.org/abs/2604.02523)); jedni autorzy uznają losowanie wzmocnień za zbędne ([arXiv:2011.02404](https://arxiv.org/abs/2011.02404)), inni za konieczne ([arXiv:2510.07094](https://arxiv.org/abs/2510.07094)).

**Czy losować fizykę szeroko.** Losowanie masy, bezwładności i wzmocnień nie poprawiło odporności czworonoga, pomogło tylko losowanie opóźnienia (tolerancja 17 → 41 ms) ([arXiv:2011.02404](https://arxiv.org/abs/2011.02404)); szerokie losowanie pogarsza śledzenie bez zysku odporności ([arXiv:2612.03747](https://arxiv.org/abs/2612.03747)); zarazem jedyny transfer RL na SO-101 uznaje je za konieczne i osiąga 91,3% na sprzęcie, ale przy bardzo powolnych ruchach ([arXiv:2602.21203](https://arxiv.org/abs/2602.21203)).

**Czy wczesne warunki treningu zostawiają trwały ślad.** Sieci głębokie mają „okresy krytyczne": deficyt we wczesnej fazie trwale obniża wynik ([arXiv:1711.08856](https://arxiv.org/abs/1711.08856)); inni pokazują, że stratę da się w dużej mierze usunąć cyklicznym tempem uczenia ([arXiv:2510.09687](https://arxiv.org/abs/2510.09687)). W RL spór wygląda tak samo: nieodwracalne przeuczenie wczesnych danych ([arXiv:2205.07802](https://arxiv.org/abs/2205.07802)) kontra rozbieganie się ocen wartości usuwalne normalizacją ([arXiv:2403.05996](https://arxiv.org/abs/2403.05996)).

**Mały model od zera czy duży dostrajany.** Poza wynikiem z poprzedniego akapitu cztery inne porównania na SO-101 (50–160 demonstracji, trudniejsze zadania) wygrywają średnio duże modele, przy niskich bezwzględnych sukcesach 15–55%, więc próg „100 demonstracji wystarczy" nie jest ogólny ([arXiv:2607.24481](https://arxiv.org/abs/2607.24481), [arXiv:2606.08881](https://arxiv.org/abs/2606.08881)).

**Po stronie biologii sporne jest prawie wszystko, co dotyczy „zasad dobrej praktyki".** Szczegóły w sekcji o kierunkach odradzanych; tu wystarczy, że efekty rzadszej informacji zwrotnej, samodzielnego wyboru ćwiczeń i snu maleją lub znikają po korekcie na stronniczość publikacji.

### Czego nikt nie zmierzył

**RL od zera bezpośrednio na ramieniu klasy SO-100 / SO-101 / Koch — nie znaleziono.** Zapytanie `all:"SO-101"` w arXiv zwraca 34 prace, niemal wyłącznie o naśladowaniu i dużych modelach; RL pojawia się tylko z demonstracjami i człowiekiem w pętli albo jako transfer z symulatora. Dla ramienia Koch nie znaleziono żadnej pracy sim-to-real.

**Recenzowana identyfikacja serwa STS3215 (napęd SO-100/SO-101) — nie znaleziono**; biblioteka BAM ma dla niego tylko najprostszy model, a liczby o luzie pochodzą z repozytoriów społecznościowych [SNIP].

**Mapa „opóźnienie × tarcie" dla polityk uczonych — nie znaleziono.** Prace przemiatają parametry pojedynczo; teoria sterowania przewiduje interakcję, ale nikt jej nie zmierzył dla sieci.

**Położenie pętli stabilizującej względem opóźnienia jako zmienna doświadczalna — nie znaleziono.** W pełnym tekście najważniejszej pracy o wzmocnieniach słowa „delay" i „latency" nie padają ani razu (sprawdzone zliczeniem w notatkach) ([arXiv:2604.02523](https://arxiv.org/abs/2604.02523)).

**Kruchość polityk naśladujących przy zmianie dynamiki na serwach hobbystycznych — nie zmierzona.** Na droższych ramionach polityka ucząca się komend spada z 98% do 18% na drugim egzemplarzu tego samego robota i do 0% przy wzmocnieniu × 1,5 ([arXiv:2606.24049](https://arxiv.org/abs/2606.24049)).

**Energia treningu na prawdziwym robocie — zero pomiarów.** Dżule istnieją tylko dla samego wykonywania polityki ([arXiv:2608.15502](https://arxiv.org/abs/2608.15502)).

**Prawa ludzkiego uczenia się ruchu w uczeniu robotów — prawie nietestowane.** Jedyny rygorystyczny przeszczep to adaptacja siły i sztywności na drogim robocie sterowanym momentem [SNIP]; standardowe algorytmy deep RL (RL z sieciami głębokimi) zachowują się przy lustrzanym odwróceniu jakościowo inaczej niż ludzie ([arXiv:2208.10892](https://arxiv.org/abs/2208.10892)) [ABS + PT częściowo].

## Słownik: to samo zjawisko ma do pięciu nazw, zależnie od tego, kto o nim pisze

Tabela służy do dalszego szukania. Pierwsza kolumna mówi po ludzku, o co chodzi; pozostałe podają dosłowne hasła angielskie używane przez poszczególne społeczności. Puste pole znaczy, że notatki nie odnotowały własnej nazwy.

| Zjawisko po ludzku | Robotyka i RL | Uczenie maszynowe (teoria sieci) | Teoria sterowania | Neuronauka | Psychologia uczenia się ruchu |
|---|---|---|---|---|---|
| Pomoc w trakcie nauki — zostawiona albo wycofywana | residual RL, residual policy learning, control prior, base controller, jump-start RL, decaying action priors, assistive force curriculum | product-of-experts debiasing, kickstarting, teacher–student, privileged learning | feedforward + feedback, inner loop / cascade control | feedback error learning (FEL) | scaffolding, contingent tutoring, guidance hypothesis, assist-as-needed, slacking hypothesis, training wheels |
| Wczesne warunki zostawiają trwały ślad | primacy bias, warm-start damage, plasticity loss | critical learning periods, loss of plasticity, gradient starvation, simplicity bias, shortcut learning, path dependence, greedy learner | — | critical period, sensitive period | expertise reversal effect, challenge point framework |
| Skutek komendy przychodzi z opóźnieniem | action delay, observation delay, latency randomization, delay-aware MDP, action chunking, real-time chunking | — | dead time, transport delay, delay margin, phase margin, Smith predictor | sensorimotor delay, efference copy, forward model, preflex, long-latency reflex | intermittent control |
| Napęd sztywny albo miękki | PD gains, action space design, variable impedance, joint position vs torque policy | — | high-gain feedback, effective damping, gain scheduling | co-contraction, impedance control, short-range stiffness, reflex gain | coactivation (u niemowląt) |
| Działa w warunkach, których nie było w treningu | sim-to-real gap, reality gap, dynamics shift, actuation shift, domain randomization | OOD generalization, underspecification, accuracy on the line | robust stability, stability margins, uncertainty set, matched/unmatched uncertainty | — | transfer test, generalization function, retention |
| Szybkie dostrojenie do zmienionych warunków | Rapid Motor Adaptation (RMA), online system identification, test-time adaptation, in-context adaptation | meta-learning, fast and slow weights | adaptive control, MRAC, L1 adaptive control, disturbance observer (DOB) | sensorimotor adaptation, internal model, cerebellar adaptive filter | two-rate model, savings, aftereffect, error-based learning, spontaneous recovery |
| Poprawa między powtórzeniami tego samego ruchu | learned feedforward, command pre-compensation | — | iterative learning control (ILC), repetitive control, run-to-run control, Q-filter | trial-by-trial adaptation, error sensitivity, negative image | practice, knowledge of results (KR) |
| Różnorodność treningu | domain randomization, curriculum, automatic DR | data augmentation, interleaving | persistency of excitation | motor variability, structural learning | variability of practice, contextual interference, desirable difficulties, schema theory |
| Celowe „kręcenie się" w poszukiwaniu lepszego ruchu | exploration noise, colored noise, gSDE, parameter-space noise | node perturbation | excitation trajectory, dither | LMAN (generator zmienności u ptaków), general movements | motor babbling, motor variability as exploration |
| Ruch z gotowych kawałków | action chunking, movement primitives (DMP), CPG-RL, trajectory generator | — | feedforward, open-loop control | central pattern generator (CPG), muscle synergies, motor primitives | chunking |
| Utrwalanie i zapominanie | policy distillation, experience replay, resets | catastrophic forgetting, generative replay, shrink and perturb | forgetting factor | systems consolidation, hippocampal replay, synaptic homeostasis | offline gains, reactive inhibition, spacing effect |
| Uczenie od innych | behavior cloning, DAgger, recovery and correction data, compounding errors | covariate shift, causal confusion, copycat problem | — | action observation network | observational learning, overimitation, motionese |
| Niedokładny napęd | backlash, hysteresis, Stribeck friction, actuator network, actuator gap | — | dead zone, stiction, limit cycle / hunting, stick-slip | signal-dependent noise | — |
| Poznawanie własnego ciała | system identification, real2sim, active probing, test-time calibration | — | SysID, optimal experiment design, Fisher information | body schema, myoclonic twitches, contingency detection | affordance perception |
| Lepiej w treningu nie znaczy lepiej potem | sim success ≠ real success, policy selection | validation loss vs success, model selection under shift | performance–robustness trade-off | — | learning–performance distinction |

## Wynik projektu jest częściowo znany, a na prawdziwym serwie jego znak może się odwrócić

**Werdykt: CZĘŚCIOWO ZNANE.** Składniki wyniku są w literaturze znane osobno i pod różnymi nazwami; ich połączenia — a zwłaszcza efektu kolejności dla klasycznego regulatora ocenianego poza zakresem fizyki z treningu — notatki nie znalazły w 55 wypisanych zapytaniach. Zastrzeżenia do samego werdyktu: przeszukiwano wyszukiwarką ogólną, bo interfejs arXiv zwracał puste odpowiedzi, a literatura o uczeniu się ruchu u ludzi była w tym wątku dostępna prawie wyłącznie ze skrótów.

Wynik projektu, dla porządku: wyłącznie symulacja, ramię o dwóch stawach sterowane momentem, uczenie gradientem przez symulator różniczkowalny (czyli taki, przez który da się policzyć, jak zmiana polityki zmienia wynik), losowana fizyka, 12 ziaren na pomiar. Stały regulator PD dodany do uczonej sieci przyspiesza start; w zakresie fizyki z treningu kończy remisem; poza zakresem zostawia politykę gorszą o 6–9% (+9,1% przy 600 krokach, +7,1% przy 1200, +5,7% przy 2400). Strata siedzi w komórce „długie opóźnienie × małe tarcie lepkie" (+14% przy 600 krokach), poza nią rusztowanie jest lepsze o 2–5%. Włączenie PD dopiero w połowie treningu odzyskuje jedną trzecią do połowy straty, bez istotności statystycznej (p = 0,18 przy 2400 krokach).

| Część wyniku | Status | Najbliższe źródło | Czym się różni |
|---|---|---|---|
| (A) Rusztowanie przyspiesza start i nie daje zysku końcowego w zakresie | **ZNANE** | Residual Policy Learning: ten sam sukces końcowy przy ok. 10× mniejszej liczbie danych ([arXiv:1812.06298](https://arxiv.org/abs/1812.06298)); CORE-RL: mniejsza wariancja uczenia kosztem obciążenia polityki końcowej ([arXiv:1905.05380](https://arxiv.org/abs/1905.05380)) | Tam RL bez modelu; w projekcie gradient przez symulator |
| (B) Stałe rusztowanie zostawia politykę mniej odporną poza zakresem | **CZĘŚCIOWO ZNANE** | α-RPO (metoda, w której gotowy regulator jest stopniowo wyłączany; wyścigi modeli samochodów): na torach treningowych remis (49,84 s wobec 49,92 s), na niewidzianych statyczny residual 58,03 s wobec 51,78 s dla samej sieci ([arXiv:2603.12960](https://arxiv.org/abs/2603.12960)); „Tune to Learn": sztywne, przetłumione wzmocnienia nie szkodzą w symulacji, szkodzą w transferze (błąd 0,043 wobec 0,010) ([arXiv:2604.02523](https://arxiv.org/abs/2604.02523)) | „Poza zakresem" to geometria toru albo luka symulator–sprzęt, nie siatka parametrów dynamiki; 5 ziaren i brak testów istotności w α-RPO. Są wyniki przeciwne: residual na regulatorze predykcyjnym utrzymuje wynik pod nieznanym ładunkiem, gdzie sama sieć zawodzi ([arXiv:2507.18138](https://arxiv.org/abs/2507.18138)) |
| (C) Strata siedzi przy długim opóźnieniu i małym tarciu lepkim | Mechanizm **ZNANY** w teorii sterowania; pomiaru dla polityk uczonych **NIE ZNALAZŁEM** | Opóźnienie δt w pętli PD odejmuje od tłumienia δt·K_P: K_D^eff = K_D − δt·K_P ([arXiv:2607.24079](https://arxiv.org/abs/2607.24079)) | Nikt nie pokazał, że polityka z członem PD przegrywa z polityką bez niego akurat w tym rogu ani że strata skaluje się z δt·K_P względem tłumienia |
| (D) Późne włączenie pomocy odzyskuje część straty | **NIE ZNALAZŁEM** dla regulatora w uczeniu sterowania | Okresy krytyczne w sieciach: wczesny deficyt szkodzi trwale, „late deficits have a negligible effect" ([arXiv:2308.12221](https://arxiv.org/abs/2308.12221)); czas podania pomocy przez nagrodę w RL ([arXiv:2208.04832](https://arxiv.org/abs/2208.04832)) [ABS] | Tam „pomoc" to dane albo nagroda, nie regulator w pętli; wszystkie znalezione harmonogramy w robotyce idą odwrotnie — pomoc od początku, potem wygaszana ([arXiv:2310.05714](https://arxiv.org/abs/2310.05714), [arXiv:2204.02372](https://arxiv.org/abs/2204.02372)) |

To samo zdanie, które opisuje wynik projektu, pada w literaturze o rehabilitacji z robotem: fizyczna asysta „changes the dynamics of the task so that the task learned is not the target task" ([Marchal-Crespo i Reinkensmeyer 2009](https://pmc.ncbi.nlm.nih.gov/articles/PMC2710333/)). Różnica jest istotna: człowieka testuje się potem bez pomocy, a w projekcie pomoc zostaje na stałe.

### Zastrzeżenie zweryfikowane w kodzie projektu: regulator jest po złej stronie opóźnienia

Koordynator sprawdził w `src/sim/arm.py` (funkcja `rollout`), że w symulatorze projektu **całe sterowanie u, łącznie z członem PD, jest liczone z bieżącej obserwacji i przykładane dopiero po `delay` krokach po 10 ms** (zakres treningowy 4–6 kroków; poza zakresem 2, 3, 7, 8, 9). Człon PD jest więc opóźniony razem z siecią. W prawdziwym serwie hobbystycznym jest inaczej: pętla pozycyjna działa wewnątrz serwa, na świeżym odczycie, **przed** opóźnieniem magistrali.

To rozróżnienie pokrywa się dokładnie ze sporem opisanym w mapie: pętla PD na świeżym stanie jest jedynym nieopóźnionym sprzężeniem i pomaga (93,5% wobec 3,3%), pętla PD na stanie opóźnionym traci tłumienie i szkodzi. **Na prawdziwym ramieniu znak efektu może więc być odwrotny niż w symulatorze projektu.** Wynik projektu opisuje dziś układ „regulator za opóźnieniem", a nie serwo hobbystyczne. Trzy konsekwencje: po pierwsze, żaden wniosek o SO-ARM100 z niego nie wynika, dopóki nie zostanie rozdzielone położenie opóźnienia (teza T1); po drugie, wynik pozostaje wartościowy jako pomiar tego, co się dzieje, gdy poprawkę typu PD liczy komputer po drugiej stronie magistrali — a tak właśnie działa każda „zewnętrzna pętla" dopisana w oprogramowaniu; po trzecie, biologia unika dokładnie tej konstrukcji, którą projekt zmierzył.

Dwa dalsze ograniczenia, zapisane w podsumowaniu projektu: efekt maleje z długością treningu i nie wiadomo, czy nie zniknie; efektu kolejności nie było dla innej pomocy (kompensacji grawitacji włączanej później — Iteracja 61), a korelacji między ziarnami „lepszy w zakresie = gorszy poza nim" (r = −0,85 przy 600 krokach) nie wolno czytać jako wymiany sterowanej długością treningu (Iteracja 85, odrzucona).

## Dwadzieścia trzy tezy uporządkowane od biologii — żadna nie została uruchomiona

Tezy są pogrupowane według zasady biologicznej, z której wynikają. Każda ma tę samą kartę: zasada z dowodem, stan robotyki, ocena nowości z informacją o sile dowodu braku, przewidywanie, test, kontrole, wynik obalający, koszt i ryzyko, oraz wątki notatek, które podsunęły ją niezależnie (skróty: *rusztowania, RL-real, sim2real, odporność, sterowanie, imitacja, obliczenia, otwarte, neuro* — dziewięć wątków robotycznych; *bio-maszyneria, bio-dorośli, bio-niemowlęta, bio-zwierzęta, bio-inni* — pięć biologicznych).

**Reguły wspólne dla wszystkich testów.** Po pierwsze, cztery pomiary zamiast jednego: szybkość nauki, wynik po przerwie lub po wyzerowaniu szybkiej części, szybkość ponownej nauki i wynik poza zakresem — u ludzi efekty zmieniają znak między tymi fazami. Po drugie, przy efektach rzędu kilku procent co najmniej 24 ziarna i próg ustalony przed uruchomieniem. Po trzecie, każda teza „struktura pomaga" dostaje ramię z obcą lub błędną strukturą o tej samej liczbie parametrów, bo w jednym z badań konektom (mapa połączeń nerwowych) robaka sterował ciałem muchy, gdy obok była uczona warstwa ([Brunton i in. 2026](https://elifesciences.org/reviewed-preprints/111516)) [ABS]. Po czwarte, klasyczny punkt odniesienia dostaje ten sam cel, te same dane do strojenia i ten sam podgląd przyszłej trajektorii co metoda uczona — po wyrównaniu tych trzech asymetrii przewagi RL nad klasyką okazały się „znacznie mniejsze niż publikowano" ([arXiv:2506.17832](https://arxiv.org/abs/2506.17832)). Koszty podane niżej to szacunki autora raportu, nie liczby z notatek; jednostką jest „iteracja", czyli dwa ramiona × 12 ziaren × 600 kroków w obecnym symulatorze projektu.

### Grupa A. Szybka pętla przy mięśniu, wolny mózg daleko — sześć tez o opóźnieniu

Biologia nie rozwiązuje opóźnień jedną warstwą. Mięsień odpowiada natychmiast (preflex — reakcja samej sprężystości i lepkości mięśnia, zanim zadziała jakikolwiek nerw), ale tylko na małe odchyłki; odruch rdzeniowy po 20–50 ms; odruch przez korę po 50–100 ms używa już modelu kończyny; a najdokładniejsze korekty wymagają przewidywania. Ośrodki wyższe nie wysyłają sił, tylko nastawy tych pętli — rzadko i z wyprzedzeniem. Dla ramienia z serwami pozycyjnymi odpowiedniki są gotowe: kąt docelowy to „punkt równowagi", współczynnik P serwa to sztywność odruchu, D to lepkość, a wszystko to leży wewnątrz opóźnienia magistrali.

#### T1. Położenie pętli względem opóźnienia odwraca znak efektu rusztowania

| Pole | Treść |
|---|---|
| Zasada biologiczna | Ciało trzyma sztywność i tłumienie po tej stronie opóźnienia, po której jest mięsień. W symulacji mięśnia wcześniejsze napięcie podnosi odrzuconą energię zaburzenia z 15% do 68% ([Izzi i in. 2023](https://doi.org/10.1038/s41598-023-31179-6)) [PT, jeden mięsień]; wzmocnienie odruchu pozycyjnego rośnie z tłumieniem otoczenia ([de Vlugt i in. 2002](https://doi.org/10.1007/s00422-002-0311-8)) [SNIP]; ta sama pętla odruchowa przy długiej drodze i wysokim wzmocnieniu wpada w drgania ok. 5,4 ± 0,9 Hz ([Hidler i Rymer 1999](https://ieeexplore.ieee.org/document/788469)) [SNIP, liczba ze źródła wtórnego]. |
| Robotyka: co wiadomo, czego brakuje | PD na świeżym stanie ratuje politykę przy opóźnionej obserwacji: 93,5% wobec 3,3% ([arXiv:2611.19153](https://arxiv.org/abs/2611.19153)); PD objęte opóźnieniem przewraca robota przy 10 ms ([arXiv:1803.05580](https://arxiv.org/abs/1803.05580)). Brakuje eksperymentu, który tę samą pętlę przenosi z jednej strony opóźnienia na drugą. |
| Nowość | **NIE ZNALAZŁEM.** Dowód braku umiarkowany jak na ten przegląd: dwa zapytania wyszukiwarki w wątku biologicznym, zliczenie słów „delay/latency" w trzech pełnych tekstach (zero wystąpień w każdym) oraz zapytania wątku o rusztowaniach; do tej samej luki doszły niezależnie trzy wątki. |
| Przewidywanie | Gdy ta sama para (K_P, K_D) liczy się na świeżym stanie, ramię „PD + sieć" nie przegrywa z samą siecią poza zakresem w komórce „długie opóźnienie × małe tarcie"; gdy liczy się na stanie opóźnionym (jak dziś w projekcie), przegrywa. Granica straty leży w pobliżu opóźnienia τ ≈ (K_D + b)/K_P, gdzie b to tarcie lepkie. |
| Test zabójczy | Układ 2 × 2: {PD przed opóźnieniem, PD za opóźnieniem} × {sama sieć, PD + sieć}, te same ziarna (24), ta sama siatka opóźnienie × tarcie. Wymaga nowego treningu ramion „PD przed". Krok wstępny bez treningu: liniowy model jednego stawu z opóźnieniem i policzona granica stabilności dla obu położeń. |
| Kontrole | Negatywna: opóźnienie zerowe — oba położenia stają się identyczne, różnica musi zniknąć. Klasyka: sam dostrojony PD w obu położeniach oraz odruch „wyślij cel", którego w projekcie nie udało się pobić przy dobrze nastrojonej pętli serwa (ślepy zaułek 17/17b). |
| Wynik obalający | Rusztowanie przegrywa poza zakresem w obu położeniach albo znak nie zależy od położenia; granica straty daleko od przewidywanej. |
| Koszt i ryzyko | Ok. 2–4 iteracje. Ryzyko: model serwa w symulatorze nie ma luzu, nasycenia ani profilu prędkości; efekt rzędu kilku procent. |
| Wątki | rusztowania (teza 3), bio-maszyneria (L1), neuro (teza 1), bio-zwierzęta (tabela: preflex), sim2real (spór 11). |

#### T2. Jedna liczba — efektywne tłumienie — wyjaśnia, gdzie rusztowanie szkodzi (do sprawdzenia na istniejących biegach)

| Pole | Treść |
|---|---|
| Zasada biologiczna | Opóźniony odruch wolno wzmacniać tylko na tyle, na ile pozwala hamulec bez opóźnienia ([de Vlugt i in. 2002](https://doi.org/10.1007/s00422-002-0311-8)) [SNIP]. W balansowaniu kijem najkrótszy kij, jaki da się utrzymać, rośnie z kwadratem opóźnienia ([Kovacs i in. 2019](https://europepmc.org/article/PMC/PMC6894588)) [ABS]. |
| Robotyka: co wiadomo, czego brakuje | Wzór pierwszego rzędu: K_D^eff = K_D − δt·K_P ([arXiv:2607.24079](https://arxiv.org/abs/2607.24079)) [PT, wyprowadzenie]. Pomiaru dla polityk uczonych z członem PD i bez — brak. |
| Nowość | Mechanizm **ZNANY** (podręcznik sterowania); pomiar dla polityk uczonych **NIE ZNALAZŁEM** (sześć zapytań w dwóch wątkach: cztery w wyszukiwarce, dwa w arXiv). |
| Przewidywanie | Jedna zmienna z = b + K_D − δt·K_P wyjaśnia stratę rusztowania na gęstej siatce (opóźnienie δt, tarcie b) lepiej niż δt i b osobno; strata znika tam, gdzie z jest wyraźnie dodatnie. |
| Test zabójczy | Bez nowego treningu: ocenić istniejące polityki obu ramion na gęstszej siatce i dopasować dwa modele regresji. |
| Kontrole | Negatywna: ta sama analiza dla ramienia „sama sieć" — zmienna z nie powinna tam nic wyjaśniać, bo w pętli nie ma K_P ani K_D. Klasyka: sam PD bez sieci powinien odtworzyć podręcznikową granicę. |
| Wynik obalający | Model z jedną zmienną z nie ma wyższego R² niż model z δt i b osobno. Wariant z krótkim treningiem: strata nie maleje po obniżeniu K_P albo podniesieniu K_D o δt·K_P. |
| Koszt i ryzyko | Minuty do godziny obliczeń. Ryzyko: wzór jest przybliżeniem dla małych opóźnień; przy 7–9 krokach po 10 ms może przestać obowiązywać, co zastrzegają też jego autorzy. |
| Wątki | rusztowania (teza 2), odporność (L3), sim2real (L2), bio-maszyneria (wnioskowanie 2). |

#### T3. Miękkość serwa jest zmienną uczenia: dawka, losowanie, a najlepiej nastawa „raz na ruch"

| Pole | Treść |
|---|---|
| Zasada biologiczna | Sztywność to pokrętło, nie stała: w górę po zaskoczeniu, potem w dół; ustawiana rzadko i z wyprzedzeniem. Wzmocnienie szybkich odpowiedzi rośnie zawsze, gdy zmienia się dynamika, i opada z nauką (F(3,27) = 22,5; [Franklin i in. 2012](https://doi.org/10.1152/jn.01123.2011)) [PT częściowo]; mięsień jest nastawiany 54 ms przed kontaktem ([Izzi i in. 2023](https://doi.org/10.1038/s41598-023-31179-6)); niemowlę zaczyna sięgać z „zablokowanym" łokciem i uruchamia go ok. 6. miesiąca ([Berthier i Keen 2006](https://europepmc.org/article/MED/16341854)) [ABS]. |
| Robotyka: co wiadomo, czego brakuje | RL od zera uczy się w każdym reżimie wzmocnień, transfer psują sztywne i przetłumione ([arXiv:2604.02523](https://arxiv.org/abs/2604.02523)); polityka ze wzmocnieniem 160 zamiast 40 nie przenosi się na robota i znosi pchnięcie 18 ± 6 N zamiast 50 ± 7 N ([arXiv:2011.02404](https://arxiv.org/abs/2011.02404)); sztywność wybierana przez politykę co krok bije sterowanie pozycyjne ([arXiv:2502.09436](https://arxiv.org/abs/2502.09436)) [ABS]. Brakuje: opóźnienia jako zmiennej, wariantu „raz na ruch", harmonogramu sterowanego postępem, serw z luzem. |
| Nowość | **CZĘŚCIOWO ZNANE.** Zmienna sztywność jako akcja jest znana; dawka wzmocnienia rusztowania, nastawy raz na ruch i harmonogram „sztywno → miękko" przy opóźnieniu — NIE ZNALAZŁEM (po jednym–dwóch zapytaniach w siedmiu wątkach; żadne nie było wyczerpujące). |
| Przewidywanie | (a) Strata poza zakresem rośnie monotonicznie z K_P rusztowania (×0,25, ×0,5, ×1). (b) Losowanie K_P i K_D o ±50% na epizod zmniejsza stratę w komórce krytycznej co najmniej o połowę. (c) Nastawy wybierane raz na ruch są przy długim opóźnieniu nie gorsze od wybieranych co krok, a obie lepsze od stałych. |
| Test zabójczy | Symulacja, pięć ramion × 12 ziaren, równy budżet kroków. |
| Kontrole | Negatywna: losowanie w tym samym stopniu parametru spoza pętli (np. skali nagrody). Klasyka: ręczny harmonogram wzmocnień z reguły τ·K_P < K_D + b (T2). |
| Wynik obalający | Brak monotoniczności w (a); strata nie spada w (b); wariant „co krok" wygrywa albo stałe nastawy nie są gorsze w (c). |
| Koszt i ryzyko | 3–5 iteracji. Ryzyko: możliwość programowania wzmocnień w serwach STS3215 notatki podają tylko z pamięci [P]; efekt wzmocnień może ujawniać się dopiero na sprzęcie, nie w symulatorze. |
| Wątki | rusztowania (4, 10), sim2real (L4, L8), neuro (7), bio-dorośli (L11), bio-niemowlęta (L4), bio-maszyneria (L3), imitacja (L8). |

#### T4. Wolniej znaczy odporniej: rzadkie decyzje i ruch spowolniony proporcjonalnie do opóźnienia

| Pole | Treść |
|---|---|
| Zasada biologiczna | Kto ma wolne nerwy, ten poprawia rzadziej i rusza się wolniej. Człowiek balansujący wahadłem wykonuje ok. 2–3 korekty na sekundę ([Loram i in.](https://repository.tudelft.nl/record/uuid:2c878f5b-67b6-4863-b3d8-830b064b6cf3)) [SNIP]; opóźnienia czuciowo-ruchowe rosną z masą ciała jak M^0,21, a większe zwierzęta ruszają się wolniej ([More i Donelan 2018](https://doi.org/10.1098/rspb.2018.0613)) [ABS]. |
| Robotyka: co wiadomo, czego brakuje | Czworonóg ANYmal: polityka 5–10 Hz znosi 90 ms opóźnienia napędu, polityka 200 Hz tylko 20 ms ([arXiv:2209.14887](https://arxiv.org/abs/2209.14887)) [ABS + fragmenty]; obniżenie częstotliwości polityki ze 100 do 10 Hz zmniejsza awarie od drgań z 21,8% do 5,0% ([arXiv:2604.02523](https://arxiv.org/abs/2604.02523)). Brakuje: serw pozycyjnych, układu „sieć + PD", siatki rozmiar × częstotliwość × opóźnienie. |
| Nowość | **CZĘŚCIOWO ZNANE** — w chodzie znane; na ramieniu z serwami pozycyjnymi NIE ZNALAZŁEM (trzy zapytania wyszukiwarki, jedno w arXiv z dwoma trafieniami nie na temat). |
| Przewidywanie | Polityka decydująca najwyżej 10 razy na sekundę traci mniej przy dwukrotnie dłuższym opóźnieniu serwa niż polityka 50 Hz; wynik zależy od stosunku opóźnienie / czas ruchu, a nie od opóźnienia bezwzględnego. |
| Test zabójczy | Symulacja z modelem serwa (opóźnienie, luz, limit prędkości); ta sama mała polityka przy 5, 10, 25 i 50 Hz; dodatkowo parametr skali czasu trajektorii. |
| Kontrole | Negatywna: ten sam przegląd częstotliwości przy opóźnieniu zerowym — przewaga wolnej polityki musi zniknąć. Klasyka: najgładsza trajektoria do celu (minimum-jerk) wysłana do serwa bez żadnej sieci. |
| Wynik obalający | Szybka polityka jest co najmniej tak samo odporna albo wynik zależy od opóźnienia bezwzględnego. |
| Koszt i ryzyko | 2–3 iteracje. Ryzyko: w zadaniach powolnych nie ma czego poprawiać ponad „wyślij cel" (ślepy zaułek 17/17b), więc potrzebne zadanie z zapasem — szybkie śledzenie albo zmienny ładunek. |
| Wątki | neuro (6, 8), obliczenia (L2, L8), rusztowania (8), bio-maszyneria (skalowanie opóźnień), otwarte (L7). |

#### T5. Najpierw przewiduj, potem steruj: kilka minut „gaworzenia ruchowego" przed jakąkolwiek polityką

| Pole | Treść |
|---|---|
| Zasada biologiczna | Mózg najpierw uczy się przewidywać skutki własnych ruchów. Móżdżek wyprzedza stan ręki o 138 ± 19 ms ([Miall i in. 2007](https://doi.org/10.1371/journal.pbio.0050316)) [PT]; „prediction precedes control" ([Flanagan i in. 2003](https://flanaganlab.com/home/projects/prediction-precedes-control-in-motor-learning)) [SNIP — późniejsze prace podają, że rzadko to udokumentowano]; niemowlę wykrywa związek „mój ruch → skutek" w ok. minutę, zrywami ok. 3,2 s i pauzami ok. 3,5 s ([Sloan i in. 2023](https://europepmc.org/article/PMC/PMC10523583)) [PT]; skurcze mięśni we śnie dostrajają odruchy rdzeniowe ([Petersson i in. 2003](https://europepmc.org/article/MED/12840761)) [ABS]. |
| Robotyka: co wiadomo, czego brakuje | Ok. 50 s losowych ruchów po wykryciu zmiany przywraca 0,98 sukcesu przy 250 ms opóźnienia — w symulacji, dla zamrożonego dużego modelu ([arXiv:2611.20244](https://arxiv.org/abs/2611.20244)); dla taniego ramienia z luzem istnieje tylko wariant ciężki: 2–3 h losowych komend i 12 kamer ([arXiv:2407.08722](https://arxiv.org/abs/2407.08722)). Brakuje testu kolejności przy opóźnieniu jako zmiennej i RL od zera na serwach. |
| Nowość | **CZĘŚCIOWO ZNANE** — modele świata (wyuczone symulatory skutków własnych komend) i motor babbling (losowe ruchy, z których układ poznaje własne ciało) są znane; kolejność „predyktor → polityka" na serwach pozycyjnych: NIE ZNALAZŁEM (trzy zapytania; zapytania o „prediction precedes control" w robotyce nie wykonano, więc dowód braku jest słaby). |
| Przewidywanie | Przewaga wariantu „3 min gaworzenia → predyktor »stan teraz« → polityka" nad „polityka z samą historią komend" rośnie z opóźnieniem. Pobudzenie „zryw–pauza" daje w 30 s mniejszy błąd oszacowania opóźnienia i luzu niż ciągły szum. |
| Test zabójczy | Symulacja z modelem serwa, równy łączny czas robota, przemiatanie opóźnienia; na sprzęcie wystarczy 5 minut danych z jednego ramienia. |
| Kontrole | Negatywna: predyktor uczony na danych z pomieszaną kolejnością czasową (te same parametry, zero informacji). Klasyka: model „pierwszy rząd + opóźnienie" dopasowany najmniejszymi kwadratami i klasyczny Smith predictor (regulator, który odejmuje znane opóźnienie, licząc na modelu). |
| Wynik obalający | Przewaga nie rośnie z opóźnieniem; brak skrócenia czasu do progu sukcesu. |
| Koszt i ryzyko | 2–3 iteracje. Ryzyko: opóźnienie magistrali jest zmienne, a predyktor o stałym opóźnieniu jest kruchy; więcej ruchu nie znaczy szybszej nauki nawet u niemowląt — te, które ruszały nogami więcej, zaczynały chodzić później (n = 12; [Smith i in. 2015](https://europepmc.org/article/PMC/PMC4570357)) [PT]. |
| Wątki | bio-maszyneria (L6), bio-niemowlęta (L6, L7, L8), bio-zwierzęta (L5), otwarte (L2), sterowanie (L8). |

#### T6. Gotowy wzorzec ruchu w otwartej pętli plus mała poprawka — odpowiednik generatora rytmu dla ramienia

| Pole | Treść |
|---|---|
| Zasada biologiczna | Sygnał bazowy nie przechodzi przez opóźnione czucie; czucie go tylko koryguje (central pattern generator, CPG — obwód w rdzeniu, który sam wytwarza rytm chodu). Dowód liczbowy pochodzi już z robotów wzorowanych na tej zasadzie: z generatorem rytmu chód udaje się w 100% do 60 ms opóźnienia czujników, a przy 90 ms w 55–71% wobec 8% dla zwykłej sieci ([arXiv:2212.14400](https://arxiv.org/abs/2212.14400)) [PT]. |
| Robotyka: co wiadomo, czego brakuje | Oscylatory z dziesiątkami parametrów są odporniejsze na szum i awarie czujników niż RL bez losowania fizyki ([arXiv:2310.05808](https://arxiv.org/abs/2310.05808)). Dla manipulatora z opóźnieniem jako zmienną — brak. Łączenie gotowych wzorców ruchu (movement primitives) z RL istnieje od dawna [P]. |
| Nowość | **CZĘŚCIOWO ZNANE**; dowód braku słaby (dwa zapytania; istnienie prac o wzorcach + RL podane z pamięci). |
| Przewidywanie | Przy długim opóźnieniu wariant „generator najgładszej trajektorii + poprawka o ograniczonej amplitudzie" ma mniejszy rozrzut między ziarnami i wyższą odporność poza zakresem niż wysyłanie kątów stawów wprost. |
| Test zabójczy | Symulacja, siatka opóźnień, dwa ramiona × 12 ziaren. |
| Kontrole | Negatywna: „obca struktura" — generator o błędnym rytmie z tym samym uczonym interfejsem. Klasyka: sam generator + serwo. |
| Wynik obalający | Brak przewagi przy długim opóźnieniu albo obca struktura równie dobra. |
| Koszt i ryzyko | 2 iteracje. Ryzyko: struktura daje stabilniejszy start, ale niższy sufit — z generatorem rytmu zero upadków w symulacji, lecz wolniejszy chód ([arXiv:2503.08375](https://arxiv.org/abs/2503.08375)). |
| Wątki | bio-maszyneria (L7), neuro (tabela zbiorcza), RL-real (spór 7), bio-zwierzęta (L11). |

### Grupa B. Pomoc, która nie rozleniwia — cztery tezy o rusztowaniu i kolejności

U ludzi pomoc działa, gdy zadanie jest ponad siły ucznia, i przestaje działać albo szkodzi, gdy uczeń dojrzał (expertise reversal effect — odwrócenie korzyści z pomocy wraz z wprawą). W rehabilitacji z robotem sformułowano „slacking hypothesis": człowiek, któremu maszyna pomaga, zmniejsza własny wysiłek. W robotyce uczącej wszystkie znalezione schematy pomoc wycofują; projekt zmierzył przypadek, którego nikt nie bada — pomoc zostaje na stałe i jest oceniana poza zakresem.

#### T7. Cztery harmonogramy pomocy i odporność poza zakresem: od początku, późno, wygaszana, nigdy

| Pole | Treść |
|---|---|
| Zasada biologiczna | Pomoc dopasowana do poziomu ucznia. Prowadzenie ręki przez robota pomaga mniej sprawnym, a wzmacnianie błędu — sprawniejszym (N = 20; [Milot i in. 2010](https://link.springer.com/article/10.1007/s00221-009-2014-z)) [SNIP]. Zarazem w metaanalizie 144 badań rusztowanie daje g = 0,46 bez różnicy między pomocą wygaszaną, dodawaną i stałą ([Belland i in. 2017](https://doi.org/10.3102/0034654316670999)) [PT] — biologia przewiduje tu więc także wynik zerowy. |
| Robotyka: co wiadomo, czego brakuje | Stała, duża siła wspomagająca uzależnia; lekarstwem jest losowe wyłączanie jej z prawdopodobieństwem 0,2 ([arXiv:2506.23125](https://arxiv.org/abs/2506.23125)); bez wyłączenia prowadzenia wynik spada po szczycie ([arXiv:2607.01651](https://arxiv.org/abs/2607.01651)); wygaszenie bazy usuwa stratę na nowych torach ([arXiv:2603.12960](https://arxiv.org/abs/2603.12960)). Brakuje ramienia „pomoc dodana późno" i oceny poza zakresem dynamiki. |
| Nowość | **NIE ZNALAZŁEM.** Najmocniejszy dowód braku w całym przeglądzie — 55 zapytań w wątku o rusztowaniach plus zapytania czterech innych wątków — ale nadal na poziomie wyszukiwarki ogólnej, bez pełnych tekstów literatury o uczeniu się ruchu. |
| Przewidywanie | W komórce krytycznej strata poza zakresem układa się: „od początku na stałe" > „wygaszana" ≈ „włączona w połowie" ≈ „nigdy". Pomoc tylko w pierwszych 20% treningu zostawia tę samą stratę co stała; pomoc tylko w ostatnich 20% — nie. Losowe wyłączanie pomocy w 20% epizodów zmniejsza stratę o połowę przy niezmienionym wyniku w zakresie. |
| Test zabójczy | Sześć ramion × 24 ziarna, 600 i 2400 kroków, w tym wariancie symulatora, który wskaże T1. |
| Kontrole | Negatywna: ten sam harmonogram dla pomocy niezależnej od błędu (kompensacja grawitacji, dla której Iteracja 61 nie znalazła efektu kolejności). Klasyka: sam najlepiej dostrojony PD. |
| Wynik obalający | Przedział ufności różnicy „późno − od początku" w komórce krytycznej obejmuje zero przy 24 ziarnach; albo strata zależy tylko od łącznego czasu pomocy, a nie od położenia okna. |
| Koszt i ryzyko | 6–12 iteracji. Ryzyko: efekt maleje z treningiem (5,7% przy 2400 krokach), a efekt kolejności był dotąd nieistotny (p = 0,18); gdy zadanie jest nieosiągalne bez pomocy, ramię „nigdy" w ogóle nie ruszy — humanoid nie wstaje bez siły ciągnącej ([arXiv:2502.08378](https://arxiv.org/abs/2502.08378)). |
| Wątki | rusztowania (1, 5, 9), RL-real (L3), otwarte (L5), imitacja (L7), bio-inni (L4, L10), bio-niemowlęta (tabela), neuro (3). |

#### T8. Pomoc jako nauczyciel, nie proteza: poprawka PD ma z czasem zamilknąć

| Pole | Treść |
|---|---|
| Zasada biologiczna | Feedback error learning (FEL): to, co dziś koryguje odruch, jutro ma robić sterowanie z wyprzedzeniem — i wtedy odruch milknie. Stabilność takiego uczenia nakłada warunek na wzmocnienia odruchu ([Nakanishi i Schaal 2004](https://is.mpg.de/am/publications/nakanishi_nn_2004)) [SNIP]. Robot kroczący Morti uczy się chodu w godzinę, minimalizując samą aktywność odruchów korekcyjnych, i zyskuje 42% efektywności bez osobnej kary za energię ([Ruppert i Badri-Spröwitz 2022](https://doi.org/10.1038/s42256-022-00505-4)). U ludzi rola odpowiedzi odruchowej jako sygnału uczącego jest sporna ([Albert i Shadmehr 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC4846676)) [SNIP]. |
| Robotyka: co wiadomo, czego brakuje | FEL zmierzono w śledzeniu trajektorii; wysokie wzmocnienie jest potrzebne na starcie, żeby powstały dane, a potem zmniejsza zysk z uczenia ([arXiv:1710.02513](https://arxiv.org/abs/1710.02513)). Nikt nie mierzył wpływu wzmocnienia na odporność polityki poza zakresem. |
| Nowość | **CZĘŚCIOWO ZNANE** — FEL to klasyka sterowania adaptacyjnego; pytanie o odporność polityki uczonej: NIE ZNALAZŁEM (trzy zapytania). |
| Przewidywanie | Wariant, w którym komenda PD jest karana lub przepisywana do sieci aż do zera pod koniec treningu, zachowuje przyspieszenie startu i ma mniejszą stratę poza zakresem niż stała suma „PD + sieć". |
| Test zabójczy | Dwa ramiona × 24 ziarna na istniejącej siatce poza zakresem. |
| Kontrole | Negatywna: ta sama kara nałożona na losowy sygnał o równej wielkości. Klasyka: liniowy FEL (model odwrotny uczony sygnałem PD) oraz ILC z T11. |
| Wynik obalający | Wariant z milknącym PD nie zmniejsza straty poza zakresem. |
| Koszt i ryzyko | 2 iteracje. Ryzyko: w prawdziwym serwie pętli wewnętrznej nie da się wyciszyć; do zera może dążyć tylko poprawka liczona na komputerze. |
| Wątki | neuro (1, 2), rusztowania (sekcja o FEL), obliczenia (L7), bio-zwierzęta (L6), sterowanie (feedforward z danych). |

#### T9. Kolejność ma znaczenie tylko wtedy, gdy pomoc i sieć konkurują o ten sam błąd

| Pole | Treść |
|---|---|
| Zasada biologiczna | Dwa systemy uczące się z tego samego błędu podbierają go sobie: im większa świadoma strategia, tym mniej zostaje dla uczenia nieświadomego ([Albert i in. 2022](https://doi.org/10.7554/eLife.65361)) [PT częściowo]. W sieciach to samo nazywa się konkurencją źródeł: wczesna przewaga jednej ścieżki jest trwała, a efekt rośnie z głębokością od 2 do 13 warstw ([arXiv:2308.12221](https://arxiv.org/abs/2308.12221)). |
| Robotyka: co wiadomo, czego brakuje | Nie testowano. Projekt widzi efekt kolejności dla PD (pomoc zależna od błędu) i nie widzi go dla kompensacji grawitacji (pomoc zależna tylko od stanu) — to zgodne z zasadą, ale nie było zaplanowanym testem. |
| Nowość | **NIE ZNALAZŁEM**; dowód słaby (trzy zapytania wyszukiwarki i dwa zapytania arXiv z zerem trafień). |
| Przewidywanie | Z dwóch pomocy o tej samej wielkości momentu efekt kolejności wystąpi tylko dla tej zależnej od błędu śledzenia; różnica „od początku" − „późno" rośnie z głębokością sieci (1 wobec 3–4 warstw ukrytych). |
| Test zabójczy | Układ 2 × 2 (rodzaj pomocy × kolejność) × 2 głębokości, 24 ziarna. |
| Kontrole | Negatywna: pomoc zależna tylko od stanu jest tu wbudowaną kontrolą negatywną. Klasyka: kompensacja grawitacji ze zidentyfikowanego modelu + PD, bez sieci. |
| Wynik obalający | Efekt kolejności dla obu pomocy albo dla żadnej; brak wzrostu z głębokością. |
| Koszt i ryzyko | 4–8 iteracji. Ryzyko: sam efekt kolejności nie jest jeszcze potwierdzony, więc test może nie mieć czego rozkładać. |
| Wątki | rusztowania (6, 7), bio-dorośli (L3), bio-inni (L4), wynik własny projektu (Iteracja 61). |

#### T10. Trwały ślad czy kiepska optymalizacja: zerowanie tempa uczenia jako test mechanizmu

| Pole | Treść |
|---|---|
| Zasada biologiczna | Zamknięte okno uczenia da się czasem otworzyć małymi krokami: dorosła sowa osiąga 53% zakresu młodych przy treningu przyrostowym wobec ok. 9% bez niego ([Linkenhoker i Knudsen 2002](https://europepmc.org/article/MED/12239566)) [ABS + SNIP]; u ptaków śpiewających okno zamyka łączna ilość praktyki, nie wiek ([Hayase i in. 2018](https://europepmc.org/article/PMC/PMC6152990)) [PT]. |
| Robotyka i uczenie maszynowe: co wiadomo, czego brakuje | Spór opisany w mapie: trwała strata po wczesnym deficycie ([arXiv:1711.08856](https://arxiv.org/abs/1711.08856)) kontra usuwalna cyklicznym tempem uczenia ([arXiv:2510.09687](https://arxiv.org/abs/2510.09687)). Nikt nie sprawdził, czy zerowanie naprawia politykę zepsutą wczesną pomocą. |
| Nowość | **NIE ZNALAZŁEM**; dowód słaby (zapytanie arXiv o „critical learning period" i RL dało zero trafień; w wątku biologicznym bez osobnego zapytania). |
| Przewidywanie | Zerowanie tempa uczenia albo ostatniej warstwy w chwili wyłączenia PD odzyskuje mniej niż połowę straty poza zakresem — czyli ślad jest w tym, czego sieć się nauczyła, a nie w samym przebiegu optymalizacji. |
| Test zabójczy | Ramię „PD tylko wcześnie" z zerowaniem i bez, 24 ziarna. |
| Kontrole | Negatywna: to samo zerowanie w ramieniu „sama sieć" — nie powinno nic poprawić. Klasyka: stały PD. |
| Wynik obalający | Zerowanie odzyskuje całość straty — wtedy „okres krytyczny" jest tu zbędnym pojęciem, a T7 sprowadza się do strojenia optymalizatora. |
| Koszt i ryzyko | 2 iteracje. Ryzyko: patologie opisane dla RL z osobną siecią oceniającą mogą nie dotyczyć treningu gradientem przez symulator. |
| Wątki | RL-real (L3-B), otwarte (L5), bio-inni (L13), bio-zwierzęta (L4, L9). |

### Grupa C. Szybka kalibracja, wolne utrwalanie — cztery tezy o poprawianiu się między próbami

Dorosły człowiek dostraja ruch do nowego obciążenia w kilka–kilkadziesiąt prób, ucząc się z błędu; trwałość daje dopiero wolniejszy proces. Zwierzęta trzymają świeżą poprawkę w szybkim, kasowalnym module i przepisują ją powoli: u ptaka śpiewającego poprawka powstaje w godzinach, a do obwodu wykonawczego trafia w ciągu doby ([Andalman i Fee 2009](https://europepmc.org/article/MED/19597157)) [ABS]. Inżynierskim odpowiednikiem uczenia z błędu „próba po próbie" jest ILC — i to on, a nie sieć, jest najtańszym znanym uczniem.

#### T11. Uczenie między powtórzeniami na komendzie pozycji — najtańszy uczeń i punkt odniesienia dla wszystkiego innego

| Pole | Treść |
|---|---|
| Zasada biologiczna | Poprawka po każdej próbie, proporcjonalna do błędu. Z parametrów modelu dwóch szybkości wynika stała czasowa ok. 1,6 próby dla procesu szybkiego i ok. 36 prób dla wolnego ([Smith i in. 2006](https://pmc.ncbi.nlm.nih.gov/articles/PMC1463025/)). |
| Robotyka: co wiadomo, czego brakuje | ILC zbiega w 3–20 powtórzeń ([arXiv:2611.01220](https://arxiv.org/abs/2611.01220)), przy luzie do 50 ([arXiv:2509.18723](https://arxiv.org/abs/2509.18723)); przy niedopasowanym modelu ILC po 20 próbach ma błąd 0,112 rad wobec 0,287 rad polityki RL ([arXiv:2610.28329](https://arxiv.org/abs/2610.28329)); liniowy filtr komendy dopasowany z 3 minut danych bije PID na ramieniu Franka ([arXiv:2603.29882](https://arxiv.org/abs/2603.29882)). Dla serw hobbystycznych nie ma żadnych liczb. |
| Nowość | Metoda **ZNANA** od dekad; na serwach hobbystycznych z luzem i opóźnieniem magistrali **NIE ZNALAZŁEM** (dwa zapytania wyszukiwarki, dwa w arXiv — 37 i 2 trafienia, żadne o serwach hobby; czasopisma IEEE i Automatica nieprzeszukane). |
| Przewidywanie | (a) ILC z filtrem wygładzającym obniża błąd śledzenia co najmniej 5× względem „wyślij cel" w najwyżej 10 powtórzeniach przy fizyce nominalnej i w 5 próbach odzyskuje co najmniej połowę jakości utraconej w rogu „długie opóźnienie × małe tarcie", bez ponownego treningu. (b) Mała sieć (do 10 tys. parametrów) uczona na komendach z ILC dla 20 trajektorii bije na nowych trajektoriach liniowy filtr dopasowany do tych samych danych. |
| Test zabójczy | Istniejąca symulacja serwa pozycyjnego; potem jedno prawdziwe ramię i 10–50 powtórzeń jednego ruchu. |
| Kontrole | Negatywna: ILC z celowo błędnym przesunięciem w czasie — błąd powinien rosnąć, co potwierdza czułość pomiaru. Klasyka: ILC sam jest klasyką; dodatkowo liniowy filtr z 3 minut pobudzenia i odruch „wyślij cel". |
| Wynik obalający | (a) Zysk mniejszy niż 2× albo błąd rośnie między próbami przy luzie z zakresu treningowego. (b) Filtr liniowy jest równie dobry — wtedy sieć jest zbędna. |
| Koszt i ryzyko | Minuty na procesorze, bez karty graficznej. Ryzyko: ILC uczy się jednej trajektorii i nie kompensuje zaburzeń niepowtarzalnych; błędy modelu potrafią rozhuśtać robota i go uszkodzić ([arXiv:1807.01918](https://arxiv.org/abs/1807.01918)); dodanie sieci do pętli ILC pogarsza dokładność końcową (0,023 rad wobec 0,004 rad) ([arXiv:2610.28329](https://arxiv.org/abs/2610.28329)). |
| Wątki | sterowanie (L1, L2, L3, L6), bio-dorośli (tempo adaptacji), bio-zwierzęta (tabela: odejmowanie własnych skutków), RL-real (L8: brak trywialnej linii bazowej). |

#### T12. Krok poprawki jak u człowieka: proporcjonalny dla małych błędów, stały dla dużych, większy, gdy błąd się powtarza

| Pole | Treść |
|---|---|
| Zasada biologiczna | Ludzie uczą się proporcjonalnie tylko z małych błędów (do ok. 6°), z większych — stałą porcją (n = 96, η² = 0,33; [Kim i in. 2018](https://doi.org/10.1038/s42003-018-0021-y)) [PT]; tempo uczenia rośnie, gdy kolejne błędy mają ten sam znak ([Herzfeld i in. 2014](https://doi.org/10.1126/science.1253138)) [ABS + SNIP], nawet 20-krotnie ([Gonzalez Castro i in. 2014](https://doi.org/10.1016/j.cub.2014.03.049)) [ABS]. Sterowanie adaptacyjne robi odwrotnie: ignoruje małe błędy (strefa martwa). |
| Robotyka: co wiadomo, czego brakuje | Uczenie kroku uczenia testowano na protezie ręki tylko w przewidywaniu sygnałów, z wynikiem porównywalnym z dobrze dobranym krokiem stałym ([arXiv:1908.05751](https://arxiv.org/abs/1908.05751)) [ABS]. Na tanim ramieniu duże błędy są często „cudze" (kolizja, zgubiony pakiet), a małe „własne" (dryf, luz) — tego rozróżnienia nikt nie testował. |
| Nowość | **NIE ZNALAZŁEM** jako testu zasady; dowód słaby (dwa zapytania arXiv z zerem trafień, jedno wyszukiwarki; zapytania o nasycone prawa aktualizacji w literaturze sterowania adaptacyjnego nie wykonano). |
| Przewidywanie | Przy 5% prób z wstrzykniętym dużym błędem poprawka nasycona kończy z niższym błędem niż liniowa i niż poprawka ze strefą martwą. Krok rosnący przy zgodnych znakach kolejnych błędów zmniejsza skumulowany błąd względem najlepszego kroku stałego w co najmniej jednym z dwóch reżimów: zaburzenie utrzymuje się z prawdopodobieństwem 0,9 albo 0,1. |
| Test zabójczy | Symulacja jednego stawu z przełączanym obciążeniem; co najmniej 10 powtórzeń każdego wariantu; na sprzęcie jeden staw z doczepianym ciężarkiem. |
| Kontrole | Negatywna: krok zmieniany losowo, o tej samej średniej. Klasyka: ILC ze stałym krokiem i współczynnikiem zapominania oraz adaptacja ze strefą martwą. |
| Wynik obalający | Błąd końcowy poprawki nasyconej nie jest niższy od obu pozostałych; krok zależny od zgodności znaków nie wygrywa w żadnym z dwóch reżimów. |
| Koszt i ryzyko | Godziny na procesorze. Ryzyko: po stronie ludzi trzy konkurencyjne wyjaśnienia nasycenia (twardy limit, konkurencja ze świadomą strategią, różnice indywidualne), więc „kształt ludzki" nie jest prawem. |
| Wątki | bio-dorośli (L1, L2), sterowanie (ILC, współczynnik zapominania). |

#### T13. Dwie skale czasu z rozpoznawaniem kontekstu: szybki, kasowalny adapter i wolna baza; przy luzie kontekstem jest kierunek dojścia

| Pole | Treść |
|---|---|
| Zasada biologiczna | Szybkie ponowne uczenie (savings) i trwała pamięć to różne mechanizmy: część ulotna zanika w 60 s i daje 2–3× szybsze ponowne uczenie, a po 24 h zostaje tylko część trwała ([Hadjiosif i in. 2023](https://doi.org/10.1371/journal.pbio.3001799)) [PT częściowo]. Mózg wnioskuje, w jakim kontekście jest, i po 1–2 próbach starego kontekstu przywraca całą starą kompensację — „evoked recovery" ([Heald i in. 2021](https://doi.org/10.1038/s41586-021-04129-3)) [ABS + SNIP]. Kontekstem bywa ruch poprzedzający: efekt przekracza 60% ([Howard i Franklin 2015](https://doi.org/10.1371/journal.pone.0131268)) [ABS]. |
| Robotyka: co wiadomo, czego brakuje | Szybki moduł poprawek dołożony do zamrożonej polityki podnosi wynik pod umiarkowanymi usterkami nawet o 53–66% — tylko w symulacji, z dużymi rozrzutami ([arXiv:2602.07227](https://arxiv.org/abs/2602.07227)); ograniczony kanał poprawek uczony na bieżąco skraca powrót po zmianie dynamiki o 20–87% ([arXiv:2603.07775](https://arxiv.org/abs/2603.07775)). Brakuje testów przewidywań: savings ≠ retencja, evoked recovery, okresowe przepisywanie poprawki do bazy z zerowaniem adaptera. |
| Nowość | **CZĘŚCIOWO ZNANE** — architektury o dwóch skalach czasu są znane; trzy przewidywania biologiczne NIE ZNALAZŁEM (ok. dziewięć zapytań arXiv z zerem trafień i trzy wyszukiwarki; interfejs arXiv bywał zawodny, więc zera są słabym dowodem). |
| Przewidywanie | (i) Ustawienia adaptera dające najszybszą ponowną adaptację są inne niż te, które dają największą kompensację po 10 minutach przerwy. (ii) Adapter wnioskujący o kontekście po dwóch próbach starego obciążenia odtwarza pełną kompensację w próbach bez informacji o błędzie; adapter jednostanowy — nie. (iii) Przy luzie osobne poprawki dla kierunku dojścia „z lewej" i „z prawej" dają mniejszy błąd niż jedna tablica przesunięć. |
| Test zabójczy | Sekwencje warunków A → B → A (obciążenie albo luz) w symulacji; na sprzęcie jeden staw z ciężarkiem. |
| Kontrole | Negatywna: etykieta kontekstu pomieszana losowo. Klasyka: rekurencyjne najmniejsze kwadraty ze współczynnikiem zapominania oraz odwrotność luzu przełączana kierunkiem ruchu (backlash inverse). |
| Wynik obalający | Te same ustawienia maksymalizują i szybkość ponownej adaptacji, i retencję; brak różnicy między adapterami w próbach bez informacji o błędzie; kontekst kierunku nie zmniejsza błędu. |
| Koszt i ryzyko | 2–4 iteracje. Ryzyko: trzy prace o savings dają częściowo sprzeczne obrazy; szybki moduł może „zjadać" błąd wolnemu (T9) i blokować trwałe uczenie. |
| Wątki | bio-dorośli (L4, L5, tabela), neuro (5), bio-inni (L11), bio-zwierzęta (L3), odporność (L5). |

#### T14. Przy luzie wynik trzeba przypisać do ruchu naprawdę wykonanego albo do własnego, znanego szumu — nie do komendy

| Pole | Treść |
|---|---|
| Zasada biologiczna | Uczenie z samej informacji „udało się / nie udało" działa tylko wtedy, gdy celowe próbowanie jest duże względem nieznanego szumu wykonania ([Therrien i in. 2016](https://doi.org/10.1093/brain/awv329)) [PT częściowo]. Ptak śpiewający ma osobny, wyłączalny generator zmienności — jego wyłączenie natychmiast obniża zmienność śpiewu ([Ölveczky i in. 2005](https://europepmc.org/article/PMC/PMC1069649)) [PT] — i wzmacnia tylko odchylenia pochodzące z tego generatora ([Zai i in. 2026](https://europepmc.org/article/PMC/PMC12829137)) [PT]. |
| Robotyka: co wiadomo, czego brakuje | Podanie polityce naśladującej pary „komenda + wykonanie" podnosi sukces z 8/20 do 16/20 — na ramionach bez istotnego luzu ([arXiv:2602.08776](https://arxiv.org/abs/2602.08776)). Na serwie z luzem różnica komenda–wykonanie zawiera histerezę (zależy od kierunku, z którego przegub przyszedł) i nikt nie sprawdził, co wtedy działa. |
| Nowość | **NIE ZNALAZŁEM** dla luzu; dowód słaby (dwa zapytania arXiv z zerem trafień, dwa wyszukiwarki). Dwa wątki biologiczne dają tu różne recepty — pomiar je rozstrzygnie. |
| Przewidywanie | (a) Uczenie z akcji zmierzonej enkoderem i uczenie z samego wstrzykniętego szumu biją uczenie z akcji zadanej, a przewaga rośnie z wielkością luzu. (b) Z tych dwóch wariantów mniejszy błąd końcowy daje wstrzyknięty, znany szum. |
| Test zabójczy | Strojenie kilku parametrów kompensatora jednego stawu przez 200 prób, trzy sposoby przypisania wyniku, mały i duży luz. |
| Kontrole | Negatywna: przypisanie wyniku do losowego zaburzenia o tej samej wariancji. Klasyka: strojenie tych samych parametrów optymalizacją bayesowską (oszczędne strojenie metodą kolejnych prób), zwykle ok. 10 prób na parametr ([arXiv:2609.09403](https://arxiv.org/abs/2609.09403)). |
| Wynik obalający | (a) Przewaga nie rośnie z luzem. (b) Estymator ze zmierzonego odchylenia jest równy lub lepszy. |
| Koszt i ryzyko | Godziny na procesorze; na sprzęcie jeden staw. Ryzyko: enkoder serwa ma własny szum i ziarnistość; przy małym luzie różnic nie będzie. |
| Wątki | bio-dorośli (L9), bio-zwierzęta (L2), imitacja (L2, L10). |

### Grupa D. Praktyka: dużo, krótko, różnorodnie i z tanim błędem — trzy tezy z rozwoju niemowląt

Niemowlę uczące się chodzić robi ok. 2368 kroków i 17 upadków na godzinę ([Adolph i in. 2012](https://europepmc.org/article/MED/23085640)) [ABS], w krótkich, samodzielnie zaczynanych odcinkach, a upadek prawie nic je nie kosztuje. Notatki ostrzegają jednak przed naiwnym odczytaniem: sama ilość ruchu słabo przewiduje sprawność, a „różnorodność wygrywa" nie powtórzyła się w deep RL jako uogólnianie na nowe przeszkody ([arXiv:2507.06426](https://arxiv.org/abs/2507.06426)).

#### T15. Zmienność w jednej rodzinie zaburzeń i warunki „otaczające" test zamiast szerokiego losowania wszystkiego

| Pole | Treść |
|---|---|
| Zasada biologiczna | Po 800 próbach z losowo zmienianym kątem obrotu ludzie szybciej uczą się nowego kąta i mniej mylą przeciwne kąty; grupa ćwicząca inną rodzinę zaburzeń nie zyskuje (p < 0,01; [Braun i in. 2009](https://doi.org/10.1016/j.cub.2009.01.036)) [PT]. Dla dynamiki uogólnianie to interpolacja: pomaga, gdy warunki treningowe otaczają test, nie pomaga większa ich liczba w środku ([Mattar i Ostry 2007](https://doi.org/10.1152/jn.00576.2007)) [ABS]. Losowa kolejność ćwiczeń poprawia transfer w laboratorium (0,75), a w warunkach stosowanych słabo (0,34, nieistotne) ([Czyż i in. 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11349744/)). |
| Robotyka: co wiadomo, czego brakuje | Losowanie fizyki nie daje żadnej gwarancji poza zakresem, a pomiar wygrywa z szerokością ([arXiv:2606.22062](https://arxiv.org/abs/2606.22062)). Brakuje: kolejności blokowej kontra losowej przy równym budżecie, pomiaru mylenia przeciwnych zaburzeń, rozmieszczenia warunków „wokół" testu. |
| Nowość | **CZĘŚCIOWO ZNANE** — losowanie fizyki i meta-uczenie (uczenie się, jak szybko się uczyć) są gęsto zajęte; trzy wymienione braki NIE ZNALAZŁEM (ok. pięć zapytań arXiv z zerem trafień, trzy wyszukiwarki). |
| Przewidywanie | (a) Te same wartości fizyki podawane losowo co epizod spowalniają naukę, ale dają lepszy wynik poza zakresem niż podawane w długich blokach. (b) Ta sama liczba warunków rozstawiona na brzegu zakresu obejmującego test bije większą liczbę warunków w środku. (c) Sama różnorodność zadań (cele, starty, prędkości) bez losowania fizyki nie kupuje odporności na zmienioną fizykę. |
| Test zabójczy | Symulacja, równy budżet kroków, ocena na istniejącej siatce poza zakresem. |
| Kontrole | Negatywna: zmienność w innej rodzinie zaburzeń (przesunięcia zamiast wzmocnień), jak u Brauna. Klasyka: identyfikacja z 5 epizodów i polityka dla zidentyfikowanej fizyki — w projekcie dorównała polityce z 50 epizodów. |
| Wynik obalający | (a) Losowa kolejność nie poprawia transferu. (b) Rozstaw nie ma znaczenia. (c) Różnorodność zadań istotnie zwiększa pole pod krzywą „sukces a wielkość zmiany fizyki". |
| Koszt i ryzyko | 4–6 iteracji. Ryzyko: u ludzi efekt słabnie poza laboratorium; okolica losowania fizyki jest tłoczna, więc nowość wymaga ponownego sprawdzenia przed startem. |
| Wątki | bio-dorośli (L8, tabela), neuro (4), bio-niemowlęta (L1), bio-inni (L12), odporność (L4), sim2real (L5). |

#### T16. Tani błąd i krótkie próby: mała kara, epizody o losowej długości

| Pole | Treść |
|---|---|
| Zasada biologiczna | Błąd jest tani i nie uczy ostrożności: tylko 4% upadków kończy się płaczem, a upadek nie zmienia dalszego zachowania ([Han i Adolph 2021](https://europepmc.org/article/MED/33278863)) [ABS]; połowa odcinków chodzenia 13-miesięcznych dzieci ma najwyżej 3 kroki ([Cole i in. 2016](https://europepmc.org/article/MED/26497472)) [ABS]. W 12 500 symulacjach robota zerowa kara za upadek dała najlepszą naukę i uogólnianie ([Ossmy i in. 2023/2024](https://europepmc.org/article/MED/37750490)) [ABS]. |
| Robotyka: co wiadomo, czego brakuje | Praktyka RL idzie odwrotnie — duże kary za przerwanie epizodu [SNIP]; wyniki dla harmonogramów długości epizodu są sprzeczne [SNIP]. Dla manipulatora nikt nie powiązał wielkości kary z odpornością. |
| Nowość | **NIE ZNALAZŁEM** dla manipulatora; dowód słaby (po jednym zapytaniu wyszukiwarki na każdą część). |
| Przewidywanie | (a) Im niższa kara za naruszenie limitów i kolizję (pięć poziomów od zera), tym lepsza odporność poza zakresem — zależność monotoniczna. (b) Długość epizodu losowana z rozkładu „bez pamięci" o tej samej średniej poprawia dokładność zatrzymania w celu i odporność na zmianę opóźnienia. |
| Test zabójczy | Symulacja, równy budżet, reszta bez zmian. |
| Kontrole | Negatywna: przeskalowanie całej nagrody o ten sam czynnik — zmienia skalę, nie zmienia względnej ceny błędu. Klasyka: stała długość epizodu ze standardową karą. |
| Wynik obalający | Zależność niemonotoniczna albo o odwrotnym znaku; brak poprawy w (b). |
| Koszt i ryzyko | 3–5 iteracji. Ryzyko: jedyny test wprost dotyczył chodu i strojenia gotowego silnika chodu; na sprzęcie błąd trzeba najpierw uczynić tanim inżynieryjnie (limit prądu, mała prędkość). |
| Wątki | bio-niemowlęta (L2, L3, tabela). |

#### T17. Małe kroki otwierają zastygłą politykę, a uwalnianie przegubów pomaga tylko w trudnym zadaniu

| Pole | Treść |
|---|---|
| Zasada biologiczna | Dorosła sowa przyswaja dużą zmianę tylko małymi krokami (53% zakresu młodych wobec ok. 9%; [Linkenhoker i Knudsen 2002](https://europepmc.org/article/MED/12239566)) [ABS + SNIP]. U ludzi stopniowe wprowadzanie zaburzenia podnosi przeniesienie na inną sytuację z 40% do 60% ([Kluzik i in. 2008](https://doi.org/10.1152/jn.90334.2008)) [ABS] — wynik sporny. Niemowlęta opanowują ramię od barku ku dłoni, a w modelach sieciowych taka progresja pomaga tylko w zadaniach trudnych ([Ivanchenko i Jacobs 2003](https://europepmc.org/article/MED/12959665)) [ABS]. |
| Robotyka: co wiadomo, czego brakuje | Utrata zdolności uczenia maleje przy zmianach stopniowych ([arXiv:2602.09234](https://arxiv.org/abs/2602.09234)); wyniki „rozwoju ciała" u robotów są niespójne — rozwój zakresu ruchu przegubów nie poprawił uczenia ([arXiv:2003.07195](https://arxiv.org/abs/2003.07195)). Brakuje stopniowania zakłóceń dla polityki robota z pomiarem transferu i uwalniania przegubów we współczesnym RL na manipulatorze. |
| Nowość | **CZĘŚCIOWO ZNANE** — harmonogramy trudności są powszechne; dwa wymienione braki NIE ZNALAZŁEM (dwa zapytania wyszukiwarki, dwa arXiv). |
| Przewidywanie | (a) Zmiana napędu (sztuczne opóźnienie albo skala wzmocnienia) rozłożona na cztery kroki daje po zbieżności niższy błąd końcowy niż jeden skok przy tej samej liczbie prób, a powrót do warunków pierwotnych trwa krócej niż pierwsza adaptacja. (b) Zamrożenie trzech przegubów nadgarstka do progu sukcesu pomaga w zadaniu trudnym (pozycja i orientacja), a nie pomaga w łatwym (sama pozycja). |
| Test zabójczy | (a) Istniejąca symulacja. (b) Symulowany model ramienia 6-stawowego, dwa zadania. |
| Kontrole | Negatywna: te same kroki w losowej kolejności. Klasyka: ponowna identyfikacja po skoku i przeliczenie sterowania z wyprzedzeniem. |
| Wynik obalający | Brak przewagi kroków nad skokiem; zysk z zamrażania taki sam w obu zadaniach albo żaden. |
| Koszt i ryzyko | 3–4 iteracje. Ryzyko: spór po stronie ludzi; kolejność „od barku ku dłoni" może wyłaniać się sama, więc narzucanie jej bywa zbędne. |
| Wątki | bio-zwierzęta (L4), bio-dorośli (L7), bio-niemowlęta (L5), neuro (3, 9). |

### Grupa E. Od innych bierze się kształt ruchu, z własnej praktyki — dynamikę: dwie tezy o demonstracjach

Samo patrzenie przenosi formę ruchu, słabo wynik i nietrwale dynamikę: w metaanalizie efekt obserwacji to 0,77 dla formy i 0,17 dla wyniku ([Ashford i in. 2006](https://doi.org/10.3200/jmbr.38.3.185-205)) [ABS], a ślad dynamiki zdobyty patrzeniem jest po 24 h niewykrywalny ([Mangos i in. 2024](https://doi.org/10.1152/jn.00425.2023)) [ABS].

#### T18. Demonstracje dają geometrię; odporność na obciążenie daje dopiero kilkadziesiąt własnych prób

| Pole | Treść |
|---|---|
| Zasada biologiczna | Jak wyżej: demonstracja nie niesie informacji o tym, jak ciało zachowa się pod innym obciążeniem. Jedna demonstracja wystarcza natomiast 14-miesięcznemu dziecku do odtworzenia czynności po tygodniu ([Meltzoff 1988](https://doi.org/10.1037/0012-1649.24.4.470)) [ABS]. |
| Robotyka: co wiadomo, czego brakuje | Polityka naśladująca komendy jest krucha na dynamikę: 98% → 18% na drugim egzemplarzu, 0% przy wzmocnieniu × 1,5 — na ramieniu Franka ([arXiv:2606.24049](https://arxiv.org/abs/2606.24049)). Jedna demonstracja plus prowadzona własna praktyka daje 50/50 tam, gdzie metoda z 20 demonstracjami ma 0–6/50 na pięciu z sześciu zadań — na droższym robocie ([arXiv:2607.01651](https://arxiv.org/abs/2607.01651)). Na serwach hobbystycznych nikt tego nie zmierzył. |
| Nowość | **CZĘŚCIOWO ZNANE** — łączenie naśladowania z własną praktyką jest znane; krzywa „ile własnych prób kupuje odporność dynamiczną" na serwach hobbystycznych: NIE ZNALAZŁEM (cztery zapytania wyszukiwarki i trzy arXiv w wątku o imitacji; w wątku biologicznym bez osobnego zapytania). |
| Przewidywanie | (a) Mała polityka naśladująca wytrenowana przy fizyce nominalnej traci co najmniej 10 punktów procentowych sukcesu przy wzmocnieniu × 0,5 lub × 1,5, podwojonym luzie, opóźnieniu o 3 kroki dłuższym albo ładunku o 50% większym. (b) Do odzyskania wyniku pod obciążeniem wystarcza najwyżej 30 własnych prób bez nowych demonstracji. |
| Test zabójczy | Symulacja z parametrami serw z własnej identyfikacji; na sprzęcie 50 demonstracji i do 100 prób. |
| Kontrole | Negatywna: ta sama liczba własnych prób bez obciążenia (równy koszt obliczeń). Klasyka: ponowna identyfikacja i liniowy adapter komendy. |
| Wynik obalający | (a) Spadek mniejszy niż 10 punktów w każdym warunku. (b) Krzywa sukcesu pod obciążeniem nie nasyca się do 30 prób. |
| Koszt i ryzyko | 2–3 iteracje w symulacji. Ryzyko: symulator SO-101 zachowuje ranking polityk, ale zawyża sukces o 9–31 punktów ([arXiv:2610.36420](https://arxiv.org/abs/2610.36420)) [SNIP]; uczenie na własnych próbach i poprawki rezydualne nie dały mierzalnej poprawy nad naśladowaniem na symulowanym SO-101 ([arXiv:2611.12676](https://arxiv.org/abs/2611.12676)). |
| Wątki | bio-inni (L14, L9), bio-dorośli (tabela: obserwacja), imitacja (L1, L9), RL-real. |

#### T19. Błąd i poprawkę w demonstracji warto zostawić — z etykietą; poziomy demonstratorów mieszać tylko z bitem jakości

| Pole | Treść |
|---|---|
| Zasada biologiczna | Dzieci, które widziały błąd i poprawkę, osiągają potem cel także własnym sposobem; te, którym błąd wycięto, tylko kopiują (N = 140; [Chung i Huang 2025](https://doi.org/10.1016/j.jecp.2025.106338)) [ABS]. Oglądanie eksperta i nowicjusza uczy lepiej niż dwóch ekspertów ([Rohbanfard i Proteau 2011](https://doi.org/10.1007/s00221-011-2882-x)) [ABS] — ale obserwator wie, kto jest kim. |
| Robotyka: co wiadomo, czego brakuje | Dane typu „powrót i korekta" dały ok. 10× oszczędność demonstracji ([arXiv:2509.07953](https://arxiv.org/abs/2509.07953)); zwykłe mieszanie operatorów kosztuje o 13% więcej demonstracji, niż wynika z sumy części ([arXiv:2611.11947](https://arxiv.org/abs/2611.11947)) [symulacja]; z warunkiem jakości dane mieszane dają 90,0% wobec 56,7% ([arXiv:2610.26455](https://arxiv.org/abs/2610.26455)); dane skażone zrzucają sukces z 93,3% do 3,3% ([arXiv:2606.10229](https://arxiv.org/abs/2606.10229)). Brakuje testu na tych samych nagraniach i porównania „z etykietą kontra bez" przy równej liczbie demonstracji. |
| Nowość | **CZĘŚCIOWO ZNANE**; dwa wymienione braki NIE ZNALAZŁEM (dwa zapytania wyszukiwarki, wyniki tylko z jednego regionu). |
| Przewidywanie | (a) Pełne nagrania ze znacznikiem fazy „poprawka" częściej odzyskują po ręcznym przesunięciu obiektu niż te same nagrania z wyciętym błędem. (b) 25 dobrych i 25 gorszych demonstracji z jednym bitem jakości na wejściu bije ten sam zbiór bez bitu przy przesuniętym starcie. |
| Test zabójczy | 30–50 nagrań na jednym ramieniu albo zaszumiony ekspert skryptowy w symulacji. |
| Kontrole | Negatywna: bit jakości przypisany losowo. Klasyka: same demonstracje eksperta, przycięte z bezruchu. |
| Wynik obalający | Brak różnicy w (a) lub (b). |
| Koszt i ryzyko | Kilka godzin nagrywania. Ryzyko: wymaga kamery i polityki z obrazu — poza najtańszym reżimem; przy parze ramion bez napędu po stronie prowadzącej płynne przejęcie sterowania jest trudne. |
| Wątki | bio-inni (L1, L2), imitacja (L9). |

### Grupa F. Co liczyć, żeby się nie oszukać — cztery tezy o pomiarze i koszcie

Literatura o uczeniu się ruchu u ludzi przeszła w ostatnich latach bolesną korektę: to, co poprawia wykonanie w trakcie ćwiczeń, nie musi zostawać, a „zyski po przerwie" okazały się w dużej mierze artefaktem pomiaru. Dla taniego ramienia wynika z tego kilka tanich kontroli, z których dwie da się wykonać na już istniejących biegach.

#### T20. „Zysk po przerwie" i „plateau" to stan serw, nie uczenie: zamrożona polityka jako termometr

| Pole | Treść |
|---|---|
| Zasada biologiczna | Poprawę po przerwie w pełni wyjaśnia ustąpienie zmęczenia, bez udziału utrwalania (efekty od −0,11 do −1,41 zależnie od rozkładu pracy i przerw; [Gupta i Rickard 2022](https://doi.org/10.1038/s41539-022-00140-z)) [PT]; „mikrozyski" w przerwach znikają w teście porównywalnym ([Das i in. 2025](https://doi.org/10.1073/pnas.2509233122)) [PT]. |
| Robotyka: co wiadomo, czego brakuje | Serwa hobbystyczne nagrzewają się i zmieniają tarcie oraz moment w trakcie sesji; korekta komend z odczytów temperatury, prądu i napięcia poprawia sukces pod nagrzaniem o 10–15% ([arXiv:2609.36182](https://arxiv.org/abs/2609.36182)) [liczba przytoczona w notatkach z wyszukania słów, niesprawdzona w źródle]. Ten sam checkpoint testowany dwa razy różni się o 2 sukcesy na 10 ([arXiv:2610.37170](https://arxiv.org/abs/2610.37170)). Nikt nie traktuje stanu serw jako zakłócenia pomiaru krzywej uczenia. |
| Nowość | **NIE ZNALAZŁEM** jako kontroli krzywych uczenia; dowód słaby (jedno zapytanie arXiv i przeszukanie słów w notatkach). |
| Przewidywanie | Miara wykonania zamrożonej polityki wykonywanej bez przerwy przez 30 minut, a potem po 10 minutach przerwy, zmienia się o więcej niż rozrzut między próbami. |
| Test zabójczy | 40 minut jednego ramienia, zero treningu. |
| Kontrole | Negatywna: ta sama procedura w symulatorze, gdzie nie ma stanu cieplnego — dryf musi być zerowy. Klasyka: zamrożony odruch „wyślij cel" jako drugi termometr. |
| Wynik obalający | Brak dryfu — wtedy krzywym uczenia na ramieniu można ufać bez korekty. |
| Koszt i ryzyko | Znikomy. To kontrola, która powinna poprzedzać każde twierdzenie o uczeniu na sprzęcie. |
| Wątki | bio-dorośli (L15), bio-inni (tabela, poz. 19), sim2real, otwarte (moc statystyczna). |

#### T21. Ziarna lepsze w zakresie są gorsze poza nim — więc „wybierz najlepsze w zakresie" wybiera najmniej odporne (do sprawdzenia na istniejących biegach)

| Pole | Treść |
|---|---|
| Zasada biologiczna | To, co najszybciej poprawia wykonanie, nie jest tym, co zostaje: szybkie ponowne uczenie i trwała pamięć mają różne źródła ([Hadjiosif i in. 2023](https://doi.org/10.1371/journal.pbio.3001799)). W psychologii nazywa się to „learning–performance distinction". |
| Robotyka: co wiadomo, czego brakuje | Tylko obserwacje jakościowe: transfer różni się między ziarnami przy „virtually identical" wyniku w treningu ([arXiv:2011.01891](https://arxiv.org/abs/2011.01891)). Ujemnej korelacji między ziarnami dla polityk sterowania nie opisano; w projekcie wynosi r = −0,85 przy 600 krokach. |
| Nowość | **NIE ZNALAZŁEM** — jedno z lepiej sprawdzonych „nie znalazłem" (trzy zapytania arXiv, trzy wyszukiwarki). |
| Przewidywanie | W puli co najmniej 30 ziaren tej samej konfiguracji korelacja rang między kosztem w zakresie a kosztem w rogu poza zakresem jest ujemna przy 600 krokach (przedział ufności nie obejmuje zera), a reguła „weź ziarno najlepsze w zakresie" daje poza zakresem wynik gorszy niż wybór losowy. |
| Test zabójczy | Bez nowego treningu: trzy rozłączne zestawy po 12 ziaren przy 600 krokach już istnieją (Iteracje 83, 84, 86). |
| Kontrole | Negatywna: ta sama korelacja liczona dla komórki poza zakresem, w której rusztowanie nie szkodzi, oraz test z losowym przestawieniem ziaren. Klasyka: nie ma odpowiednika; punktem odniesienia jest wybór po zapasie opóźnienia (T22). |
| Wynik obalający | Przedział ufności obejmuje zero albo znak odwraca się między zestawami ziaren. |
| Koszt i ryzyko | Minuty. Ryzyko: przy 2400 krokach korelacja w projekcie znika, więc może to być własność polityk niedotrenowanych; Iteracja 85 odrzuciła już czytanie tej korelacji jako wymiany przyczynowej. |
| Wątki | odporność (L1, L7), wynik własny projektu. |

#### T22. Zapas opóźnienia zmierzony w zakresie przewiduje odporność poza zakresem lepiej niż wynik w zakresie (do sprawdzenia na istniejących biegach)

| Pole | Treść |
|---|---|
| Zasada biologiczna | Układy żywe działają blisko twardej granicy opóźnienia, a o tym, jak blisko, decyduje szum czucia: ludzie balansujący kijem są 2–3,5× gorsi od idealnego opóźnionego regulatora ([Kovacs i in.](https://europepmc.org/article/PMC/PMC8889188)) [SNIP]. |
| Robotyka: co wiadomo, czego brakuje | Tolerancja opóźnienia rozciąga się poza trening: losowanie do 20 ms daje tolerancję ok. 41 ms ([arXiv:2011.02404](https://arxiv.org/abs/2011.02404)); dla innych parametrów takiej rezerwy nie widać. Nikt nie użył zapasu stabilności jako predyktora odporności polityki uczonej. |
| Nowość | **NIE ZNALAZŁEM** (dwa zapytania arXiv — sześć trafień o samym szacowaniu zapasów, żadne nie używa ich do przewidywania odporności — i trzy wyszukiwarki). |
| Przewidywanie | Największe dodatkowe opóźnienie i największy mnożnik komendy, przy których koszt nie przekracza progu — oba zmierzone w fizyce nominalnej — szeregują ziarna według kosztu poza zakresem z korelacją rang powyżej 0,5 i robią to lepiej niż sam koszt w zakresie. Dodatkowo tolerancja opóźnienia sięga co najmniej 1,5× górnej granicy treningu, a tolerancja tarcia lepkiego mniej niż 1,2× dolnej. |
| Test zabójczy | Bez nowego treningu: sama ocena istniejących polityk. |
| Kontrole | Negatywna: zapas przypisany ziarnom losowo. Klasyka: zapas opóźnienia policzony z liniowego modelu jednego stawu dla samego PD. |
| Wynik obalający | Korelacja nie przekracza 0,5 albo nie jest lepsza niż dla kosztu w zakresie; krzywe degradacji obu parametrów mają ten sam kształt po przeskalowaniu szerokością zakresu. |
| Koszt i ryzyko | Godzina obliczeń. Ryzyko: Iteracja 81 pokazała, że tani wczesny wskaźnik nie przewiduje rankingu po pełnym treningu (korelacja −0,26); zapas może okazać się równie kruchy. |
| Wątki | odporność (L2, L4, L8), bio-maszyneria (L8), RL-real (L4). |

#### T23. Dżule na umiejętność: przy małej polityce rachunek zdominują serwa i czas robota, nie obliczenia

| Pole | Treść |
|---|---|
| Zasada biologiczna | Ciało oszczędza na sterowaniu, przerzucając pracę na mechanikę: model ramienia z mięśniami potrzebuje 67,5 bita informacji sterującej na sekundę wobec 310,3 dla napędu momentowego ([Haeufle i in. 2020](https://doi.org/10.3389/frobt.2020.00077)) [PT, symulacja; miara informacji, nie energii]. |
| Robotyka: co wiadomo, czego brakuje | Nie ma ani jednego pomiaru energii treningu polityki na prawdziwym robocie; przewagi układów neuromorficznych rzędu tysięcy razy kurczą się do 2–3 razy po doliczeniu mocy jałowej ([arXiv:2303.08778](https://arxiv.org/abs/2303.08778)). |
| Nowość | **NIE ZNALAZŁEM** — do tej samej luki doszły niezależnie trzy wątki (łącznie ok. pięć zapytań wyszukiwarki i cztery arXiv). |
| Przewidywanie | Dla polityk poniżej miliona parametrów energia serw zużyta podczas zbierania danych przekracza energię obliczeń treningu. |
| Test zabójczy | Watomierz na zasilaniu komputera i osobny na zasilaczu serw; ta sama umiejętność uczona dwiema metodami. |
| Kontrole | Negatywna: pomiar jałowy (ramię i komputer włączone, bez uczenia) odjęty od wyniku. Klasyka: ta sama umiejętność uzyskana identyfikacją i ILC (T11). |
| Wynik obalający | Udział obliczeń w energii uczenia przekracza 50%. |
| Koszt i ryzyko | Dwa watomierze i kilka godzin. Ryzyko: projekt już raz utożsamił obliczenia z energią i musiał to skorygować; wynik zależy od konkretnego komputera. |
| Wątki | obliczenia (L1, L9), RL-real (L5), imitacja (L4), bio-maszyneria (koszt energii). |

### Kolejność: trzy sprawdzenia bez treningu, potem bramka T1, potem najtańszy punkt odniesienia

Uszeregowanie jest oceną autora raportu, opartą na trzech kryteriach: czy teza rozstrzyga, co znaczą dotychczasowe wyniki; ile kosztuje; jak mocny jest dowód, że nikt jej nie sprawdził. **Pięciu najlepszych kandydatów to T1, T2, T11, T7 i T3. Tezy do sprawdzenia bez nowego treningu, na już istniejących biegach projektu, to T2, T21 i T22.**

| Kolejność | Teza | Dlaczego w tym miejscu | Nowy trening? |
|---|---|---|---|
| Na już | **T2** — efektywne tłumienie wyjaśnia stratę | Daje liczbowe wyjaśnienie wyniku projektu i regułę doboru wzmocnień; jeśli upadnie, mechanizm straty jest inny, niż zakładają trzy wątki | Nie — istniejące polityki, gęstsza siatka oceny |
| Na już | **T21** — ujemna korelacja między ziarnami i reguła wyboru | Jedno z lepiej sprawdzonych „nie znalazłem"; 36 ziaren przy 600 krokach już jest | Nie |
| Na już | **T22** — zapas opóźnienia jako predyktor odporności | Jeśli działa, zastępuje drogie oceny poza zakresem tanim pomiarem w zakresie | Nie |
| 1 | **T1** — położenie pętli względem opóźnienia | Bramka: rozstrzyga, czy wynik projektu mówi cokolwiek o prawdziwym serwie; od niej zależy, w którym wariancie symulatora testować grupę B | Tak, ok. 2–4 iteracje |
| 2 | **T11** — ILC na komendzie pozycji | Najtańszy klasyczny punkt odniesienia; bez niego żadna teza „sieć pomaga" nie przejdzie reguły porównania z klasyką | Nie (ILC to nie trening sieci); część (b) tak |
| 3 | **T7** — cztery harmonogramy pomocy | Jedyny składnik wyniku projektu z oceną NIE ZNALAZŁEM po 55 zapytaniach; T9 i T10 są jej rozwinięciami mechanizmu | Tak, 6–12 iteracji |
| 4 | **T3** — miękkość serwa jako zmienna uczenia | Zbiega się w niej siedem wątków; daje praktyczną regułę nastaw | Tak, 3–5 iteracji |
| 5 | **T5** — najpierw predyktor | Najkrótsza droga do pierwszego kontaktu ze sprzętem: 5 minut danych | Tak, 2–3 iteracje |
| Przed każdą pracą na ramieniu | **T20** — zamrożona polityka jako termometr | 40 minut, zero treningu; bez niej krzywe uczenia na sprzęcie są niewiarygodne | Nie |

**Uwaga koordynatora (sprawdzone w repozytorium, 2026-12-04 23:44 UTC).** Wagi wytrenowanych polityk z Iteracji 81–87 nie zostały zapisane — skrypty `scripts/arm_*.py` zapisują tylko wyniki liczbowe, a plików `*.pt` nie ma. „Bez nowego treningu" znaczy więc mniej, niż sugeruje tabela: **T21** da się policzyć w całości z zapisanych wyników na ziarno; **T2** tylko w rozdzielczości już zapisanych wyników na pojedyncze ramiona testowe (`logs/arm_resid_power.json`: pola `per_arm_nn` i `per_arm_pd`; `logs/arm_order.json`: pole `grid`), bez gęstszej siatki; **T22** oraz gęsta siatka dla T2 wymagają ponownego wytrenowania polityk (minuty obliczeń na procesorze, ale jest to uruchomienie symulacji, więc czeka na decyzję właściciela projektu).

Do sprawdzeń „na już" warto dołączyć dwie rzeczy, które nie są tezami, tylko higieną. Krzywe uczenia należy dopasowywać dla pojedynczych ziaren, nie dla średniej: w 7910 seriach uczenia 475 osób prawo potęgowe okazało się artefaktem uśredniania, a pojedynczy uczeń poprawia się wykładniczo ([Heathcote i in. 2000](https://doi.org/10.3758/BF03212979)) [ABS]. Liniowy model jednego stawu z opóźnieniem (krok wstępny T1) da się policzyć na papierze, zanim ruszy jakikolwiek trening.

### Rezerwa: kandydaci scaleni z notatek, ale nierozwinięci do pełnej karty

| Kandydat | Skąd (zasada, wątki) | Stan sprawdzenia w notatkach |
|---|---|---|
| Poprawka mnożnikowa („wyprzedzenie ∝ prędkość") przenosi się na ruch 1,7× szybszy, tablica przesunięć nie | U ludzi ruch o 69% szybszy dostaje o 74% większą siłę kompensującą ([Joiner i in. 2011](https://doi.org/10.1152/jn.00884.2009)) [ABS]; bio-dorośli L6, L12 | NIE ZNALAZŁEM (jedno zapytanie arXiv, jedno wyszukiwarki); w sterowaniu to zwykłe sprzężenie od prędkości — nowość wątpliwa |
| Aftereffect — błąd o przeciwnym znaku po zdjęciu zaburzenia — jako tania diagnostyka tego, co zmieniło dostrajanie | bio-dorośli L13 | NIE ZNALAZŁEM (jedno zapytanie) |
| Koszt liczony tylko w zmiennych zadania (minimum intervention) ogranicza nawroty w strefie luzu | bio-dorośli L16 | NIE ZNALAZŁEM (jedno zapytanie); zasada ma kontrprzykłady u ludzi |
| Okno uczenia modułu poprawek przesunięte o zmierzone opóźnienie | W móżdżku okno plastyczności ok. 120 ms odpowiada opóźnieniu sygnału błędu ([Suvrathan i in. 2016](https://doi.org/10.1016/j.neuron.2016.10.022)) [ABS]; bio-maszyneria L4 | NIE ZNALAZŁEM (jedno zapytanie) |
| Szybka adaptacja udaje się tylko dla zmian „zgodnych" z wyuczonymi wzorcami | Małpy uczą się zmian wewnątrz wzorców aktywności w jednej sesji, poza nimi dopiero w dni ([Sadtler i in. 2014](https://europepmc.org/article/PMC/PMC4393644)) [ABS + SNIP]; bio-maszyneria L5 | NIE ZNALAZŁEM (jedno zapytanie) |
| Jeden mały uczeń na staw plus ręczne reguły koordynacji | Zasada patyczaka; w symulacji sześcionóg uczy się tak szybciej ([arXiv:2005.11164](https://arxiv.org/abs/2005.11164)); bio-zwierzęta L7 | NIE ZNALAZŁEM dla stawów ramienia (jedno zapytanie) |
| Wyłącz uczenie, gdy sygnał oceny zawodzi | Ogłuszony ptak psuje śpiew, a usunięcie obwodu uczącego go chroni ([Brainard i Doupe 2000](https://europepmc.org/article/MED/10783889)) [ABS]; bio-zwierzęta L8 | Luka niesprawdzona zapytaniem robotycznym |
| Szum eksploracji skorelowany w czasie pomaga dopiero przy opóźnieniu i luzie | bio-niemowlęta L9, neuro (10) | Interakcji NIE ZNALAZŁEM; sam efekt w idealnych symulatorach jest mały (niżej) |
| Mikrosonda 1 s przed ruchem zamiast biernej historii obserwacji | Dzieci z ciężarkami oceniają możliwości krótką eksploracją przed próbą ([Adolph i Avolio 2000](https://europepmc.org/article/MED/10884014)) [ABS]; bio-niemowlęta L8, L10, otwarte L2, L4 | CZĘŚCIOWO ZNANE (sondy i adaptacja z historii są zajęte) |
| Własne próby robota przed demonstracjami | U starszych uczniów samodzielne próby przed instrukcją dają g = 0,36, u najmłodszych szkodzą ([Sinha i Kapur 2021](https://doi.org/10.3102/00346543211019105)) [ABS]; bio-inni L9 | NIE ZNALAZŁEM (jedno zapytanie) |
| Celowane powtórki trudnych fragmentów i faza „snu" jako zabieg na odporność | Reaktywacja pamięci we śnie: g = 0,29 ([Hu i in. 2020](https://doi.org/10.1037/bul0000223)) [ABS]; bio-inni L6, L7, bio-zwierzęta L9 | NIE ZNALAZŁEM (po jednym zapytaniu); patrz zastrzeżenia o śnie niżej |
| Liczba aktualizacji na próbkę danych a odporność poza zakresem | RL-real L2, L7 | NIE ZNALAZŁEM (cztery zapytania arXiv z zerem trafień) |
| Gradient przez symulator kontra zwykły RL pod tym samym losowaniem fizyki | Jedyne porównanie wypada na niekorzyść gradientu ([arXiv:2411.19732](https://arxiv.org/abs/2411.19732)); sim2real L3, L6 | NIE ZNALAZŁEM dla ramienia (trzy zapytania) |
| Rozrzut parametrów sześciu serw jednego ramienia kontra typowy zakres losowania | otwarte L3, sim2real L1, L7 | NIE ZNALAZŁEM (trzy zapytania); wymaga sprzętu |
| Interfejs komendy (kąt bezwzględny, przyrost, poprawka nad PD, wzmocnienia z sieci) jako główna zmienna odporności | otwarte L1, imitacja L10, RL-real L6 | CZĘŚCIOWO ZNANE (13 przestrzeni akcji zbadano dla transferu nominalnego: [arXiv:2312.03673](https://arxiv.org/abs/2312.03673)) |
| Mała sieć wystarcza do wykonania, ale nie do nauki; okresowe przepisywanie do mniejszej sieci | obliczenia L3, neuro (11) | NIE ZNALAZŁEM krzywej „sukces a liczba parametrów" dla ramienia (trzy zapytania) |

## Dokąd literatura odradza iść: moment na tanich serwach, szerokie losowanie i podręcznikowe „zasady praktyki"

Lista obejmuje trzy rodzaje ostrzeżeń: wyniki negatywne, efekty, które maleją lub znikają po korekcie, oraz obszary już zajęte.

### Po stronie robotyki

**Sterowanie prądem lub momentem na tanich serwach.** Transfer bez dostrajania zawiódł; to pętla pozycyjna serwa jest warunkiem przeniesienia, bo „chowa" błędy modelu ([arXiv:2304.13653](https://arxiv.org/abs/2304.13653)) [PT]. Ta sama pętla odbiera zarazem pole do poprawy uczonej polityce.

**Uczenie nad dobrze nastrojoną pętlą serwa w zadaniach powolnych.** W projekcie model świata z polityką w wyobraźni i PID strojony 13 000 epizodów nie pobiły odruchu „wyślij cel" (ślepe zaułki 17 i 17b); na symulowanym SO-101 uczenie na własnych próbach i poprawki rezydualne nie dały mierzalnej poprawy nad naśladowaniem ([arXiv:2611.12676](https://arxiv.org/abs/2611.12676)). Pytanie warte zadania brzmi „gdzie zapas się pojawia" — przy szybkości, obciążeniu, kontakcie — a nie „czy istnieje".

**Mała sieć dopisana do PID bez ograniczeń.** Pogarsza śledzenie w dwóch z trzech konfiguracji i wprowadza trwałe drgania ([arXiv:2603.29882](https://arxiv.org/abs/2603.29882)).

**Szerokie losowanie fizyki „na wszelki wypadek".** Pogarsza śledzenie bez zysku odporności ([arXiv:2612.03747](https://arxiv.org/abs/2612.03747)); z testowanych parametrów pomagało tylko losowanie opóźnienia ([arXiv:2011.02404](https://arxiv.org/abs/2011.02404)).

**Symulator różniczkowalny jako droga do odporności.** W jedynym bezpośrednim porównaniu polityka uczona gradientem przez fizykę była mniej odporna na zmianę parametrów niż zwykły RL ([arXiv:2411.19732](https://arxiv.org/abs/2411.19732)); transferu takiej polityki na ramię manipulacyjne nie znaleziono. To dotyczy wprost metody treningu używanej w projekcie.

**Uczenie poprawek napędu siecią na danych ze sprzętu.** Wymagało ponad 400 nagrań i kosztowało dwa uszkodzone roboty ([arXiv:2502.01143](https://arxiv.org/abs/2502.01143)).

**Zerowanie sieci na sprzęcie.** Zerowanie części sieci pomaga w symulacji, ale na robocie wywołuje załamanie wyników ([arXiv:2310.20287](https://arxiv.org/abs/2310.20287)).

**Układy neuromorficzne (procesory naśladujące impulsy nerwowe) i reguły uczenia bez wstecznej propagacji (uczenie sieci bez standardowego algorytmu liczenia poprawek) jako oszczędność dla taniego ramienia.** Przewaga energetyczna na poziomie całego systemu to ok. 2–3 razy ([arXiv:2303.08778](https://arxiv.org/abs/2303.08778)), a przy serwach pobierających dziesiątki watów nie ma znaczenia; sieci uczone regułami lokalnymi ustępują standardowemu RL na trzech zadaniach lokomocji i nie mają żadnego rachunku kosztów ([arXiv:2603.22512](https://arxiv.org/abs/2603.22512)).

**Sterowanie predykcyjne wprost z danych (DeePC) i modele Koopmana (zamiana układu nieliniowego na większy liniowy) na przegubie z luzem.** Koszt obliczeń rośnie sześciennie z liczbą danych ([arXiv:2511.22952](https://arxiv.org/abs/2511.22952)), a układy z luzem i kontaktem przegląd Koopmana uznaje za otwarte ([arXiv:2408.04200](https://arxiv.org/abs/2408.04200)). Notatki przewidują tu wynik negatywny.

**Wyścig na benchmarku LIBERO (popularnym zestawie symulowanych zadań testowych) i wybór modelu po stracie walidacyjnej (błędzie na odłożonych danych).** Wyniki powyżej 90% spadają do 0% po drobnych zmianach zadania ([arXiv:2510.03827](https://arxiv.org/abs/2510.03827)), a strata walidacyjna nie przewiduje sukcesu na robocie ([arXiv:2611.00283](https://arxiv.org/abs/2611.00283)).

**Polityki dyfuzyjne i duże modele jako „tania" droga.** Diffusion Policy (polityka wytwarzająca ruch przez stopniowe odszumianie) na tanim sprzęcie dała 0/10 po 200 tys. kroków ([arXiv:2608.03938](https://arxiv.org/abs/2608.03938)); recepta dostrajania dużego modelu zmienia wynik bardziej niż liczba demonstracji (4/110 wobec 130/200) ([arXiv:2610.37170](https://arxiv.org/abs/2610.37170)); mały model SmolVLA nie powtarza własnych wyników w testach niezależnych — 78,3% u autorów ([arXiv:2506.01844](https://arxiv.org/abs/2506.01844)), 15,0% i ostatnie miejsce w niezależnym benchmarku ([arXiv:2607.24481](https://arxiv.org/abs/2607.24481)).

**Obszary już zajęte.** Adaptacja z historii obserwacji (rodzina RMA) jest gęsto obsadzona, a daleko poza zakresem bywa gorsza od zwykłej polityki — 1956,5 wobec 3054,1 przy dziesięciokrotnym tarciu, jedno zadanie, preprint ([arXiv:2602.06326](https://arxiv.org/abs/2602.06326)). Odporność dużych modeli na zmianę napędu zajęły jesienią 2026 r. trzy prace ([arXiv:2610.18843](https://arxiv.org/abs/2610.18843), [arXiv:2611.28308](https://arxiv.org/abs/2611.28308), [arXiv:2609.37334](https://arxiv.org/abs/2609.37334)) — z jawnie przyznaną słabością: jedna oś naraz, symulacja, prawie żadnego sprzętu. To jest miejsce, w którym symulator i jedno tanie ramię mogą dać pomiar, którego te prace nie mają.

### Po stronie biologii

**Guidance hypothesis w wersji „rzadsza informacja zwrotna uczy lepiej".** Metaanalizy nie znajdują istotnego efektu: g = 0,21 dla retencji odroczonej i 0,06 dla natychmiastowej, różnica nieistotna (p = 0,47) ([metaanaliza 1](https://www.scapps.org/jems/index.php/1/article/view/2529), [metaanaliza 2](https://www.aminer.org/pub/623008115aee126c0fa6459b/meta-analysis-of-the-reduced-relative-feedback-frequency-effect-on-motor-learning)) [SNIP]. Hipoteza pozostaje dobrym źródłem pytań, nie argumentem.

**Samodzielny wybór ćwiczeń (self-controlled practice).** Efekt g = 0,44 spada do 0,107 po korekcie na stronniczość publikacji, przy średniej mocy badań 6% ([McKay i in. 2022](https://doi.org/10.31234/osf.io/3nhtc)) [ABS]. Nie należy zakładać zysku z „autonomii" ucznia.

**Sen jako wzmacniacz umiejętności ruchowej.** Po uwzględnieniu artefaktów pomiaru nie ma dowodu wzmocnienia ([Pan i Rickard 2015](https://doi.org/10.1037/bul0000009)) [ABS]; „mikrozyski" w przerwach znikają w teście porównywalnym ([Das i in. 2025](https://doi.org/10.1073/pnas.2509233122)) [PT]. Każdy „zysk z fazy offline" u robota trzeba mierzyć osobnym testem w stałych warunkach (T20).

**Filar motywacyjny (skupienie na efekcie, oczekiwania).** Po korekcie efekty wynoszą g = 0,01–0,15 ([McKay i in. 2024](https://doi.org/10.1037/bul0000451)) [ABS].

**Losowa kolejność ćwiczeń poza laboratorium.** Transfer 0,75 w laboratorium, 0,34 i nieistotny w warunkach stosowanych ([Czyż i in. 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11349744/)). T15 testuje ten efekt świadomie jako niepewny.

**„Różnorodność wygrywa" jako uogólnianie na nowe.** W deep RL trening pod konkretny test wygrywał na każdej przeszkodzie, a szeroki trening nie uogólniał się na szczeliny i mosty ([arXiv:2507.06426](https://arxiv.org/abs/2507.06426)) [PT].

**Wrodzona struktura jako przyspieszacz uczenia.** W jedynym miejscu, gdzie to zmierzono, struktura podnosi punkt startu i nie zmienia przebiegu uczenia ([Shuvaev i in. 2024](https://europepmc.org/article/PMC/PMC11420173)) [PT]; sieci zaprojektowane tak, by działać bez strojenia wag, po strojeniu nie mają przewagi ([arXiv:1906.04358](https://arxiv.org/abs/1906.04358)) [PT].

**Szum eksploracji wzorowany na niemowlętach.** Najlepszy tylko w 1 z 24 warunków ([arXiv:2606.16590](https://arxiv.org/abs/2606.16590)) [PT]; w innym badaniu barwa szumu pod koniec treningu nie zmienia wyniku mimo 30 ziaren ([arXiv:2611.11868](https://arxiv.org/abs/2611.11868)) [PT częściowo].

**Napinanie mięśni jako odpowiedź na opóźnienie.** Spontaniczne napinanie nie koreluje z sukcesem (P = 0,58), a efekt nakazanego widać dopiero po ok. 85 ms, czyli przez odruch, nie przez sprężystość ([Crevecoeur i Scott 2014](https://doi.org/10.1371/journal.pcbi.1003869)) [PT]. „Sztywniej" nie jest biologiczną receptą na opóźnienie.

**Rozwój ciała i narzucona kolejność uwalniania przegubów.** Wyniki u robotów są niespójne ([arXiv:2003.07195](https://arxiv.org/abs/2003.07195)); stąd T17 przewiduje zysk tylko w zadaniu trudnym.

**Ptak śpiewający jako wzór oszczędności.** Jego uczenie kosztuje ponad 60 000 serii śpiewu ([Hayase i in. 2018](https://europepmc.org/article/PMC/PMC6152990)) [PT]; z tej analogii można brać architekturę (osobny generator zmienności, dwustopniowe utrwalanie), nie obietnicę małej liczby prób.

**Dosłowne przenoszenie „mowy do ucznia" i mieszania demonstratorów.** Wolne demonstracje z pauzami szkodzą politykom naśladującym — przyspieszanie i usuwanie pauz utrzymuje lub podnosi sukces ([arXiv:2506.05064](https://arxiv.org/abs/2506.05064)); gorsze demonstracje bez etykiety szkodzą, a ich odfiltrowanie daje 15–35 punktów procentowych ([arXiv:2503.03707](https://arxiv.org/abs/2503.03707)).

**Samo wygaszanie pomocy jako sedno rusztowania.** W 144 badaniach harmonogram wygaszania nie zmieniał efektu ([Belland i in. 2017](https://doi.org/10.3102/0034654316670999)) [PT]; w RL harmonogram podawania demonstracji „does not make a large difference" ([arXiv:2408.01258](https://arxiv.org/abs/2408.01258)) [SNIP]. To realny kontrargument wobec T7 — dlatego T7 ma zapisany wynik obalający, a nie tylko oczekiwany.

## Ograniczenia: płytka lektura, preprinty z 2026 r. i „nie znalazłem" po jednym zapytaniu

**Głębokość czytania jest mała.** Czternaście wątków obejmuje łącznie ponad tysiąc pozycji źródłowych (z powtórzeniami między wątkami), ale w całości przeczytano kilkanaście prac. Typowy wątek: 60–95 źródeł, z czego kilkanaście–kilkadziesiąt czytane we fragmentach pełnego tekstu (akapity z wynikami i ograniczeniami wybrane słowami kluczowymi), reszta ze streszczeń lub ze skrótów wyszukiwarki. W wątkach biologicznych pełne teksty czytano wyłącznie wybiórczo — żadnej pracy od początku do końca. Liczby oznaczone [ABS] i [SNIP] mogą być zniekształcone; pozycje [P] pochodzą z pamięci i nie powinny wejść do żadnej tezy bez sprawdzenia.

**Kluczowe podpory to nierecenzowane preprinty z 2026 r.** Dotyczy to między innymi pracy o wygaszanej bazie (α-RPO), systematycznego badania wzmocnień („Tune to Learn"), wzoru na efektywne tłumienie, wyniku 93,5% wobec 3,3% przy opóźnionej obserwacji, jedynego badania SO-101 z przedziałami ufności oraz trzech prac o odporności dużych modeli na zmianę napędu. Werdykt „częściowo znane" opiera się więc w dużej części na źródłach, które mogą się jeszcze zmienić. Nazwy konferencji i część nazwisk w notatkach podano z pamięci.

**Płatne czasopisma były niedostępne.** Nie przeszukano bezpośrednio IEEE (TAC, TRO, TCST) ani Automatica — a tam mieści się klasyczna literatura o ILC, sterowaniu adaptacyjnym i luzie; klasyczne prace o uczeniu się ruchu (Nature, Science, Neuron, Psychological Bulletin) znane są ze streszczeń; strony PubMed Central blokowała weryfikacja CAPTCHA; recenzji z OpenReview nie czytano. Tezy T11–T13 są przez to szczególnie narażone na to, że odpowiedź już istnieje w literaturze sterowania.

**„Nie znalazłem" opiera się zwykle na jednym–dwóch zapytaniach.** Wyjątkiem jest wątek o rusztowaniach (55 zapytań). Interfejs wyszukiwania arXiv wielokrotnie zwracał puste odpowiedzi i źle dzieli nazwy z łącznikiem („SO-100" dawało zero trafień mimo istnienia prac), więc zero trafień jest słabą przesłanką; wyszukiwarka ogólna zwracała wyniki z jednego regionu. Przed prerejestracją każdej tezy potrzebne jest jeszcze jedno, wąskie sprawdzenie — szczególnie tam, gdzie karta mówi „dowód słaby" albo „zapytania nie wykonano".

**Przeniesienia z biologii to wnioskowania, nie ustalenia.** Kolumny „pomysł dla taniego ramienia" w notatkach i wszystkie przewidywania w tym raporcie są dziełem autorów notatek i raportu. Dane o ludziach pochodzą z małych grup (zwykle 10–24 osoby) i pojedynczych laboratoriów, a po korekcie na stronniczość publikacji typowe efekty mają 0,2–0,5 odchylenia standardowego; część wyników, na których stoją tezy (pamięć błędów, stopniowe wprowadzanie zaburzeń, nasycenie poprawki), jest sporna po stronie samej biologii, co zaznaczono w kartach.

**Sam wynik projektu jest wąski.** Jedno ramię o dwóch stawach, jeden symulator, efekt kilku procent malejący z treningiem, nic na sprzęcie — oraz człon PD po tej stronie opóźnienia, po której w prawdziwym serwie go nie ma.

**Ograniczenia tej syntezy.** Z każdej notatki przeczytano w całości streszczenie i sekcje końcowe (słowa kluczowe, wyniki negatywne, luki, tabele zbiorcze), a do środkowych katalogów źródeł sięgano wybiórczo po liczby i adresy; szczegóły zapisane tylko w środku notatek mogły zostać pominięte. Scalenie kandydatów z czternastu wątków w 23 tezy, ich uszeregowanie i szacunki kosztów są oceną autora raportu. Wiele twierdzeń jakościowych z notatek pominięto, bo nie miały adresu źródła.

**Nic nie zostało uruchomione.** Żadna teza nie jest potwierdzona ani obalona; progi liczbowe w przewidywaniach są propozycjami do ustalenia przed eksperymentem, nie wartościami z literatury.

## Wnioski: serwo jest rdzeniem kręgowym ramienia, a tania klasyka — pierwszym sędzią każdej tezy

Najważniejsza zmiana w rozumieniu dotyczy tego, czym jest tanie ramię. W dotychczasowych wynikach projektu wewnętrzna pętla serwa występowała jako przeszkoda („brak zapasu ponad odruch") albo nie było jej wcale, bo regulator modelowano po stronie komputera. Biologia i spór w literaturze o znak efektu PD wskazują co innego: serwo hobbystyczne jest gotowym „rdzeniem kręgowym" — jedyną częścią układu, która działa bez opóźnienia — a pytanie badawcze brzmi, co wolny uczeń powinien do niego wysyłać: jak rzadko, z jakim wyprzedzeniem, z jaką miękkością i z jaką poprawką po każdej próbie. Wynik 6–9% daje się w tym świetle czytać jako pomiar kosztu budowania pętli po złej stronie magistrali — czyli ostrzeżenie przed każdą „zewnętrzną pętlą" dopisaną w oprogramowaniu, a nie własność serw. To odczytanie jest hipotezą, którą rozstrzyga T1, nie ustaleniem.

Druga zmiana dotyczy tego, jak korzystać z biologii. Literatura o uczeniu się ruchu sama przechodzi korektę: efekty praktyki opisywane w podręcznikach kurczą się po uwzględnieniu stronniczości publikacji, a przenoszą się dobrze tylko te zasady, które mają mechanizm i liczbę — budżet tłumienia przy opóźnieniu, dwie skale czasu, nasycenie poprawki, wyprzedzenie predykcji. To one dały tezy z jednoznacznym przewidywaniem. Z tego wynika prosta reguła na dalszą pracę: każda teza musi najpierw przegrać albo wygrać z identyfikacją i poprawianiem między powtórzeniami, bo jeśli tania klasyka robi to samo w dziesięciu próbach, to pytanie nie dotyczyło uczenia.

## Dopisane po przeglądzie: dwie tezy właściciela projektu o uczniu, który zadaje pytania ruchem (2026-12-05 10:14 UTC)

Obie tezy zaproponował właściciel projektu po przeczytaniu raportu i strony „Uczenie rozłożone na części”. Spisał je koordynator w formacie kart T1–T23. **Nic nie zostało uruchomione.** Sprawdzenie nowości było celowo lekkie: trzy zapytania wyszukiwarki ogólnej (tylko skróty wyników, bez otwierania prac) i przeszukanie własnych notatek; dlatego wszystkie nowe odnośniki mają znacznik [SNIP], a „nie znalazłem” jest tu słabsze niż w reszcie raportu.

Punkt wyjścia: trzej uczniowie ze strony objaśniającej różnią się tylko sygnałem (kierunek poprawki, sama ocena, nic). Czwarty uczeń dostaje dodatkowe prawo: może wybrać następną próbę nie po to, żeby poprawić wynik, tylko po to, żeby dowiedzieć się, **dlaczego** się pomylił. Przykład właściciela: SO-101 pisze „o” i zostawia 2 mm szczeliny. Przyczyną może być luz po zmianie kierunku (wtedy końcówka przez chwilę stoi, także z pisakiem w powietrzu) albo ugięcie pisaka od tarcia o papier (wtedy efekt maleje po uniesieniu pisaka). Milimetrowy ruch powrotny w powietrzu rozróżnia te dwa wyjaśnienia, choć nie daje żadnego punktu za ładne pismo.

#### T24. Ruch-pytanie: po błędzie uczeń wybiera próbę, która najlepiej rozróżnia dwa wyjaśnienia tego błędu

| Pole | Treść |
|---|---|
| Zasada biologiczna | Krótka eksploracja przed próbą pozwala ocenić własne możliwości na bieżąco: dzieci obciążone ołowianymi ciężarkami dostosowywały decyzje w jednej sesji, a eksploracja na platformie startowej przewidywała trafność (Adolph i Avolio 2000) [ABS, z notatek o niemowlętach]. W badaniach nad ludźmi zysk informacji i poczucie wpływu na otoczenie przewidują sukces uczenia się, a szeroka, nieukierunkowana eksploracja — nie ([badanie porównujące nagrody wewnętrzne](https://journalpub.escholarship.org/cognitivesciencesociety/article/49690/galley/37652/download)) [SNIP]. |
| Robotyka: co wiadomo, czego brakuje | Dobieranie pobudzeń do identyfikacji to klasyka (optimal experiment design); sam luz ma gotowe procedury pomiaru, np. z czujnikiem tylko po stronie silnika ([arXiv:1802.06246](https://arxiv.org/abs/1802.06246)) [SNIP]; jest aktywny dobór eksperymentów do identyfikacji układów nieliniowych ([arXiv:2506.21754](https://arxiv.org/abs/2506.21754)) [SNIP]. Najbliżej pomysłu: Causal Curiosity — agent sam odkrywa zachowania-eksperymenty, które uwydatniają jeden czynnik przyczynowy, a tłumią pozostałe, i ta wiedza poprawia transfer ([arXiv:2010.03110](https://arxiv.org/abs/2010.03110)) [SNIP]; GalilAI — test diagnostyczny przed działaniem w nieznanych warunkach ([arXiv:2110.15489](https://arxiv.org/abs/2110.15489)) [SNIP]. Z przeglądu: krótka sonda jednej osi z kompensacją komend odzyskuje 42,8% → 76,3% (PEA, [arXiv:2611.28308](https://arxiv.org/abs/2611.28308)), ale sonda jest tam stała, nie wybierana. Brakuje porównania przy równym budżecie „powtarzaj / próbuj losowo / wybierz próbę rozróżniającą” na ramieniu z serwami, mierzonego pierwszą próbą **nowego** ruchu. |
| Nowość | **CZĘŚCIOWO ZNANE.** Wybór eksperymentu maksymalizującego różnicę przewidywań konkurujących modeli to znana idea statystyki i identyfikacji; agent projektujący własne eksperymenty jest opisany. Zestawienia z kontrolą „losowe próby” i miarą transferu na tanim ramieniu NIE ZNALAZŁEM — dowód braku słaby (trzy zapytania, same skróty). |
| Przewidywanie | Dwie części, obie ustalone przed pomiarem. (a) Na ćwiczonym „o” uczeń pytający nie jest lepszy od ucznia, który tylko powtarza, a może być gorszy — bo część budżetu wydał na ruchy bez punktów. (b) Na pierwszej próbie nowej litery ma mniejszy błąd toru niż obaj pozostali; sednem jest przewaga nad uczniem próbującym **losowo**. |
| Test zabójczy | Symulacja jednej, potem dwóch osi z dwoma mechanizmami: luz (martwy ruch po zmianie kierunku) i ugięcie proporcjonalne do tarcia przy kontakcie. Cztery światy: sam luz, samo ugięcie, oba naraz, żaden. Trzej uczniowie z tym samym budżetem (czas, droga końcówki, liczba klatek kamery): powtarzający, próbujący losowo, wybierający próbę o najbardziej różnych przewidywaniach dwóch wyjaśnień. Po ćwiczeniu „o” jedna próba nowej litery; miara: średnia odległość śladu od wzoru na całej długości kreski. Co najmniej 24 ziarna, progi zapisane wcześniej. |
| Kontrole | Negatywna 1: świat bez luzu i bez ugięcia — przewaga musi zniknąć. Negatywna 2: uczeń pytający dostaje dwa wyjaśnienia nieistotne (np. dryf kamery i opóźnienie) — nie powinien wygrać. Klasyka: uczeń powtarzający to w praktyce poprawianie między powtórzeniami (T11), a obok niego **stała procedura pomiaru luzu** (dojazd do punktu z dwóch stron) wykonana raz na początku w tym samym budżecie. |
| Wynik obalający | Uczeń pytający nie jest lepszy od losowo próbującego na nowej literze; albo jest lepszy tylko na ćwiczonym „o”; albo stała procedura pomiarowa dorównuje wyborowi adaptacyjnemu — wtedy „wymyślanie ruchu” nie jest potrzebne, wystarczy dobra lista pomiarów. |
| Koszt i ryzyko | Lekka symulacja, minuty obliczeń na procesorze. Ryzyka: (1) dwa wyjaśnienia podaje człowiek — to wiedza z góry, której koszt trzeba zapisać, tak jak przy każdej „wrodzonej strukturze”; (2) założenie, że obie przyczyny dają identyczny ślad na zdjęciu, trzeba sprawdzić, bo jeśli różnią się już w kształcie szczeliny, próba dodatkowa jest zbędna; (3) na sprzęcie: rozdzielczość kamery wobec 2 mm oraz to, po której stronie przekładni serwo mierzy położenie — jeśli po stronie wyjścia, część luzu widać bez kamery. |
| Powiązania | T14 (wynik przypisywać do ruchu naprawdę wykonanego), T20 (termometr stanu serw), T11 (punkt odniesienia); kandydaci rezerwowi: aktywna mikropróba przed ruchem (wątek o niemowlętach), mikropróby jednego stawu w czasie bezczynności (wątek o zwierzętach). |

#### T25. Co warto pamiętać: robot sam odkrywa brakujący fragment przeszłości z par „ta sama komenda, inny skutek”

| Pole | Treść |
|---|---|
| Zasada biologiczna | U ludzi pamięć ruchu jest indeksowana tym, co było tuż przed nim i co jest planowane tuż po: dwa przeciwne zaburzenia, które normalnie się znoszą, da się opanować jednocześnie, jeśli każde wiąże się z innym planem dalszego ruchu (Sheahan, Franklin i Wolpert 2016) [ABS]; kierunek ruchu poprzedzającego działa jak kontekst o efekcie zawsze powyżej 60% (Howard i Franklin 2015) [ABS]. Oba wpisy z notatek o uczeniu ruchu u dorosłych, gdzie odpowiednika w robotyce nie znaleziono. |
| Robotyka: co wiadomo, czego brakuje | Polityki z pamięcią istnieją od dawna: sieć sama uczy się, co zapisać, żeby przewidzieć późniejszą obserwację — przykład pędzla, który wygląda tak samo przed zanurzeniem w farbie i po nim ([arXiv:1507.01273](https://arxiv.org/abs/1507.01273)) [SNIP]; nowsze polityki uczą się, kiedy i co przywołać z historii ([arXiv:2604.18933](https://arxiv.org/abs/2604.18933)) [SNIP]. W teorii sterowania luz i histereza mają gotowe modele ze stanem wewnętrznym. Z pamięci koordynatora, niezweryfikowane [P]: metody z lat 90. (U-Tree, „utile distinction memory”) rozróżniały fragmenty historii tylko tam, gdzie zmieniało to przewidywanie skutków. Brakuje jawnej procedury dla ramienia: para rozbieżna → kandydat na cechę do zapamiętania → sprawdzenie celowym dojazdem do tego samego punktu z dwóch stron → zachowaj tylko, jeśli pomaga w kolejnych ruchach — porównanej z oknem historii przy tych samych danych. |
| Nowość | **CZĘŚCIOWO ZNANE.** Mechanizm ogólny (pamięć tam, gdzie historia zmienia przewidywanie) jest znany; połączenia z weryfikacją ruchem i kryterium przeniesienia na nowy ruch NIE ZNALAZŁEM — dowód braku bardzo słaby (jedno zapytanie i pamięć). Styka się z T13, gdzie kierunek dojścia jest kontekstem podanym z góry; tu robot ma go znaleźć sam. |
| Przewidywanie | Przewidywanie końca ruchu z jedną odkrytą cechą („czy właśnie zmieniłem kierunek”) dochodzi blisko wyniku wyroczni, której tę cechę podano, po wyraźnie mniejszej liczbie ruchów niż sieć z oknem kilku ostatnich komend. W świecie bez luzu procedura niczego nie zapamiętuje. Odkryta cecha pomaga także przy pierwszym „a” po ćwiczeniu „o”. |
| Test zabójczy | Jedna oś z luzem w symulacji, losowe krótkie ruchy, kamera lub czujnik końcówki. Czterej uczniowie: bez pamięci; z oknem k ostatnich komend (k od 1 do 8, standard); odkrywający cechę z par rozbieżnych; wyrocznia z bitem kierunku. Krzywa: błąd przewidywania końca ruchu w funkcji liczby ruchów. Potem ruchy o innej amplitudzie i prędkości oraz wersja dwuosiowa z nową literą. |
| Kontrole | Negatywna 1: świat bez luzu — liczba „odkrytych” cech ma wynosić zero (liczone fałszywe odkrycia). Negatywna 2: pary rozbieżne wyłącznie z szumu kamery — kandydat nie może przejść sprawdzenia ruchem. Klasyka: gotowy model luzu z jedną liczbą, dopasowany metodą najmniejszych kwadratów przez inżyniera, który wie, że to luz; odkrywanie ma się do niego zbliżyć, a wiedzę z góry po stronie klasyki trzeba zapisać jako koszt. |
| Wynik obalający | Okno historii dorównuje przy tej samej liczbie ruchów; albo odkryta cecha nie przenosi się na nowy ruch; albo procedura „odkrywa” cechy w świecie bez luzu. |
| Koszt i ryzyko | Minuty obliczeń na procesorze. Ryzyka: (1) jeden bit może nie wystarczyć — stan luzu jest ciągły (położenie wewnątrz martwej strefy), więc po krótkim ruchu powrotnym luz bywa skasowany tylko częściowo; (2) zbiór kandydatów na cechy trzeba ograniczyć z góry, inaczej to zwykłe przeszukiwanie cech pod inną nazwą; (3) szum kamery rodzi fałszywe pary. |
| Powiązania | T13 (kontekst = kierunek dojścia), T14, T12; T24 korzysta z wyjaśnień podanych przez człowieka, T25 pyta, czy robot może dojść do nich sam. |

**Kolejność proponowana przez koordynatora.** T25 na jednej osi jest najtańsza i od niej właściciel chce zacząć; T24 warto robić po niej, bo jeśli robot nie potrafi nawet przy podanych wyjaśnieniach wygrać z losowymi próbami, odkrywanie własnych wyjaśnień ma małe szanse. Przed prerejestracją którejkolwiek: pełniejsze sprawdzenie nowości (otwarcie prac oznaczonych [SNIP], hasła *optimal experiment design for model discrimination*, *active system identification*, *causal curiosity*, *hidden state discovery*, *hysteresis state*).

### Zasada ogólna stojąca za T24 i T25: uczenie się zadawania pytań (2026-12-05 10:17 UTC)

Właściciel projektu doprecyzował, że celem nie jest jedno urządzenie, tylko zasada o szerokim zastosowaniu. Jego sformułowanie: najciekawszą rzeczą, której umysł może się nauczyć, jest zadawanie samemu sobie coraz lepszych pytań; drugi model odkrywa, jakie pytania pomagają pierwszemu wymyślić coś wartościowego, a pierwszy uczy się, jakie sygnały warto podsunąć drugiemu, zanim ten zapyta — i ta wyuczona współpraca sprawia, że dwa modele zachowują się jak jeden rozwijający się umysł. Ramię jest w tym ujęciu tylko najtańszym miejscem, w którym zasadę da się obalić. Sprawdzenie nowości: dwa zapytania wyszukiwarki, same skróty [SNIP]. **Nic nie zostało uruchomione.**

#### T26. Umiejętność pytania jest osobną, przenośną umiejętnością: pytający wyuczony w jednych światach pomaga uczniowi w świecie, którego nie widział

| Pole | Treść |
|---|---|
| Zasada biologiczna | Jak w T24: u ludzi zysk informacji przewiduje sukces uczenia się, a nieukierunkowana eksploracja — nie [SNIP]. Przestroga z przeglądu: korzyść z samodzielnego wyboru ćwiczeń kurczy się po korekcie na wybiórcze publikowanie (g = 0,44 → 0,107), a u robotów wybór celów „z ciekawości” dorównuje losowemu, gdy nie ma celów niewykonalnych — więc przewaga pytań nie jest dana z góry. |
| Co wiadomo, czego brakuje | Pierwsza połowa pomysłu jest aktywnie badana. Nauczyciel wybierający zadania tam, gdzie krzywa uczenia ucznia jest najbardziej stroma ([arXiv:1707.00183](https://arxiv.org/abs/1707.00183)) [SNIP]; nauczyciel uogólniający się na nowych uczniów i podobne zadania ([Xu i in. 2023](https://proceedings.mlr.press/v232/xu23a/xu23a.pdf)) [SNIP]; w 2026 r. kopia modelu jako nauczyciel układa zadania dla kopii-ucznia i jest nagradzana jego postępem na trudnych problemach, a nagroda oparta na prawdziwym postępie jest stabilniejsza od nagród wewnętrznych, które prowadzą do zapaści różnorodności pytań ([arXiv:2601.18778](https://arxiv.org/abs/2601.18778)) [SNIP]; polityka zadawania pytań przenosząca się na nowe otoczenia i nowy układ wzrokowy ([Yang i in. 2018](https://proceedings.mlr.press/v87/yang18a.html)) [SNIP]; agent, który musi nauczyć się zadawać właściwe pytania, żeby uogólniać ([arXiv:2209.04665](https://arxiv.org/abs/2209.04665)) [SNIP]. Z pamięci koordynatora, niezweryfikowane [P]: pomysł dwóch sieci, z których jedna jest nagradzana za postęp uczenia drugiej, sięga prac o sztucznej ciekawości z początku lat 90. Drugiej połowy — ucznia, który uczy się, co samemu podsunąć pytającemu, zanim ten zapyta — w jednym zapytaniu NIE ZNALAZŁEM. |
| Nowość | Pytający nagradzany postępem ucznia: **ZNANE**. Przenoszenie umiejętności pytania między światami: **CZĘŚCIOWO ZNANE**. Wyuczone podsuwanie sygnałów przez ucznia i pomiar, czy para przewyższa jeden model o tej samej wielkości: **NIE ZNALAZŁEM** — dowód braku bardzo słaby. |
| Przewidywanie | (a) Pytający wyuczony na światach A zadaje w nieznanym świecie B pierwsze pytania lepsze niż losowe i lepsze niż stała lista inżyniera. (b) Uczeń, który może wysłać pytającemu krótką wiadomość o własnej niepewności, uczy się szybciej niż uczeń milczący. (c) Para przewyższa pojedynczy model o tej samej łącznej liczbie parametrów i tym samym budżecie prób. |
| Test zabójczy | Rodzina małych światów z ukrytą przyczyną błędu (najprościej: jedna oś z luzem, ugięciem, opóźnieniem albo tarciem — po jednym lub dwóch naraz). Pytający wybiera próbę, uczeń przewiduje jej wynik i się poprawia; pytający jest nagradzany poprawą ucznia na ruchach, których nie było w ćwiczeniu. Po treningu na części światów — świat z przyczyną, której pytający nie widział. Miara: poprawa ucznia na jedno pytanie. Dopiero gdy zasada przetrwa tu, powtórzenie w świecie zupełnie innego rodzaju (np. zagadki tekstowe), bo teza mówi o zasadzie, nie o ramieniu. |
| Kontrole | Pytania losowe; stała lista pomiarów ułożona przez inżyniera; wybór według prostej reguły „tam, gdzie błąd spada najszybciej”; **jeden model o tej samej wielkości i budżecie** (czy potrzebna jest współpraca, czy tylko pojemność); uczeń milczący wobec ucznia podsuwającego sygnały. Negatywna: światy bez ukrytej przyczyny — przewaga ma zniknąć. Druga negatywna: pytający nagradzany wyłącznie postępem na ćwiczonych ruchach — powinien wypaść gorzej poza nimi. |
| Wynik obalający | W nieznanym świecie pytający nie bije pytań losowych (nauczył się odpowiedzi, nie pytania); albo jeden model o tej samej wielkości dorównuje parze; albo wiadomości ucznia nic nie zmieniają. |
| Koszt i ryzyko | Pierwsza wersja: lekka symulacja, ale trening pytającego to pętla w pętli, więc wyraźnie droższa niż T24 i T25. Ryzyka opisane w literaturze: pytający uczy się zadawać pytania łatwe albo takie, na które nie ma odpowiedzi (szum przyciąga ciekawość); para zamyka się we własnej grze, jeśli „wartościowe” nie jest mierzone na świecie zewnętrznym; wartość pytania ujawnia się późno, więc trudno ją przypisać. Zdanie „dwa modele zachowują się jak jeden rozwijający się umysł” nie ma na razie miary — testowalne są tylko punkty (a)–(c). |
| Powiązania | T24 to przypadek z dwoma wyjaśnieniami podanymi przez człowieka; T25 to przypadek, w którym uczeń sam znajduje, co warto wiedzieć. Jeśli T24 padnie z pytaniami losowymi jako rywalem, T26 w tej rodzinie światów nie ma sensu uruchamiać. |
