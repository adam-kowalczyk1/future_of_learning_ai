# Sieci impulsowe (SNN) poza energią: czas i opóźnienia, pamięć neuronów adaptacyjnych, lokalne uczenie online, obliczenia zdarzeniowe — i uczciwe porównanie ze zwykłą siecią przy równym rozmiarze i koszcie (stan na 2026-12-05)

**Oznaczenia głębokości lektury:** **[PT]** pełny tekst przefiltrowany (streszczenie + akapity i tabele z wynikami i ograniczeniami); **[PT-fragm.]** pełny tekst pobrany, przeczytane streszczenie + wybrane tabele/akapity; **[A]** tylko streszczenie; **[S]** tylko fragment z wyszukiwarki (tekst wtórny); **[P]** z pamięci, niezweryfikowane. Energetyka SNN (Loihi, KUKA 53 µJ vs 3800 µJ, próg aktywności ~5,7%, serwa ~22 W) jest w `Tani trening robotów mapa i tezy/obliczenia_energia_male_sieci.md` (sekcje 4–5 i 8) — tu jej nie powtarzam. DeWolf i in. 2020 (Jaco2, Loihi) i Abadía i in. 2021 (móżdżek SNN, opóźnienia) są opisane tam i w `Tani trening robotów mapa i tezy/neuronauka_ruchu_i_robotyka_rozwojowa.md` — tu tylko odwołania.

**Zakres:** tylko literatura, bez symulacji. Wyniki służą do tez pisanych przed eksperymentem (T1/T2, T25, T27, T28/T29, kandydat T31).

**Główny wniosek całości:** Nie znalazłem ani jednej pracy, która porównuje **szybkość adaptacji po zmianie dynamiki** (opóźnienia, luzu, uszkodzenia) sieci impulsowej i zwykłej sieci rekurencyjnej **przy równym rozmiarze i koszcie obliczeń**. Tam, gdzie porównanie ze zwykłą siecią w ogóle jest, wynik to parytet (MAML-SNN ≈ MAML-CNN; SMA ≈ RMA; aktor SNN w TD3 od −10,5% do +5,8% względem ANN; model-based SNN na symulowanym ramieniu Franka ≈ niespikingowa sieć rekurencyjna) albo przegrana SNN (zależności dalekiego zasięgu: LSTM/TCN wyraźnie lepsze przy równych parametrach). To, co SNN realnie wnosi do uczenia — uczone opóźnienia, wolny stan adaptacyjny, heterogeniczne stałe czasowe, ślady kwalifikowalności — to **własności dynamiki neuronu i reguły uczenia, nie samych impulsów**; każdą z nich można dodać do zwykłej sieci. T31 bez kontroli „zwykła sieć + te same opóźnienia / stałe czasowe / ta sama reguła" nie rozstrzygnie, czy pomagają impulsy.

---

## 1. Metody treningu SNN i ich luka do zwykłych sieci (surrogate gradient, konwersja, e-prop i reguły trójczynnikowe, R-STDP); wyniki w sterowaniu i RL

### Wniosek
Surrogate gradient uczynił SNN trenowalnymi tak jak RNN (BPTT), więc dzisiejsze SNN w sterowaniu to w praktyce rekurencyjne sieci uczone backpropem, z dodatkowymi podkrokami czasowymi i większą wrażliwością na hiperparametry. Najlepsze aktory SNN w RL ciągłym (hybryda: aktor SNN + krytyk ANN) osiągają od ok. −10,5% do +5,8% nagrody TD3, a konwersja ANN→SNN traci ok. 21%. Lokalne reguły (e-prop, SuperSpike) „zbliżają się" do BPTT, ale uczą wolniej, a na trudnych zadaniach potrzebują symetrycznego sprzężenia. Nie znalazłem pracy, w której SNN uczy się z **mniejszej liczby epizodów** niż zwykła sieć o tym samym koszcie.

### Ustalenia ze źródłami
- **Neftci, Mostafa, Zenke, „Surrogate Gradient Learning in Spiking Neural Networks", IEEE Signal Processing Magazine 2019, arXiv 1901.09948** **[A]** — https://arxiv.org/abs/1901.09948. Przegląd: surrogate gradient jako elastyczny sposób trenowania SNN backpropem; brak liczb porównawczych.
- **Zenke & Ganguli, „SuperSpike: Supervised learning in multi-layer spiking neural networks", Neural Computation 2018, arXiv 1705.11146** **[A]** — https://arxiv.org/abs/1705.11146. Trójczynnikowa reguła napięciowa wyprowadzona z surrogate gradient; proste zadania rozwiązuje dowolne sprzężenie (jednolite, losowe, symetryczne), „more complex tasks require symmetric feedback". Ograniczenie: lokalność kosztuje jakość na trudniejszych zadaniach; brak porównania z ANN.
- **Bellec, Scherr, Subramoney, Hajek, Salaj, Legenstein, Maass, „A solution to the learning dilemma for recurrent networks of spiking neurons" (e-prop), Nature Communications 2020, PMC7367848** **[PT]** — https://www.ebi.ac.uk/europepmc/webservices/rest/PMC7367848/fullTextXML. Lokalne ślady kwalifikowalności (eligibility traces) × sygnał uczący z góry, bez propagacji wstecz w czasie; „It learns slower than BPTT, but tends to approximate the performance of BPTT"; złożoność O(n²) = O(S) synaps, bez przechowywania historii stanów. TIMIT: LSNN 800 neuronów (framewise) i 2400 (sekwencyjny), żaden neuron > 12 Hz. RL: Atari Pong i Fishing Derby uczone ściśle online (bieżąca klatka, bez experience replay), „competitive score" — liczby tylko na wykresach (nie wyekstrahowałem). Liczby TIMIT z preprintu (w `Oszczędny trening modeli od zera/reguly_lokalne_bez_backpropu.md`, sekcja 7): e-prop 0,629 vs BPTT 0,671 vs najlepszy LSTM 0,704; tam też e-prop dla **LSTM**: perplexity 115 vs BPTT 113 — reguła działa też dla zwykłej sieci. Ograniczenia: brak porównania z równej wielkości LSTM uczoną tą samą regułą w RL; brak liczby epizodów do zbieżności w tekście.
- **Xu i in., „Proxy Target: Bridging the Gap Between Discrete Spiking Neural Networks and Continuous Control", NeurIPS 2025, arXiv 2505.24161** **[PT]** — https://arxiv.org/abs/2505.24161. Aktor SNN (LIF, T = 5 kroków, warstwy 256×256, koder populacyjny 10 neuronów/wymiar) + krytyk ANN, TD3, 5 ziaren, MuJoCo v4. Tabela 1: ANN (TD3) — InvertedDoublePendulum 7503 ± 3713, Ant 4770 ± 1014, HalfCheetah 10857 ± 475, Hopper 3410 ± 164, Walker2d 4340 ± 383; PT-LIF — 9348 ± 1 / 5383 ± 250 / 10103 ± 607 / 3385 ± 157 / 4314 ± 423 (średni zysk względem ANN, APG, +5,84%); vanilla LIF −10,54%; pop-SAN (PopSAN) −6,66%; MDC-SAN +0,37%; ILC-SAN +4,64%; konwersja ANN→SNN −21,11%. Przyczyna niestabilności wg autorów: miękka aktualizacja sieci docelowej (target network) „conflicts with the discrete and non-differentiable dynamics of spiking neurons". Tabela 2 (energia na inferencję, nJ): ANN 281,78 (71 014 MAC) vs PT-LIF 11,09 (144 000 SOP) — **szacunek z liczby operacji** (3,97 pJ/MAC, 77 fJ/SOP), nie pomiar. Ograniczenie wg autorów: „remains at the simulation level".
- **Tang i in., „Deep Reinforcement Learning with Population-Coded Spiking Neural Network for Continuous Control" (PopSAN), CoRL 2020, arXiv 2010.09635** **[A]** — https://arxiv.org/abs/2010.09635. Hybryda aktor SNN + krytyk ANN; w notatkach energetycznych: 140× mniej energii na Loihi niż Jetson TX2 „przy tym samym poziomie nagrody". Por. ponowne uruchomienie w Proxy Target: −6,66% względem TD3.
- **„CaRe-BN: Precise Moving Statistics for Stabilizing Spiking Neural Networks in Reinforcement Learning", 2025, arXiv 2509.23791** **[A]** — https://arxiv.org/abs/2509.23791. „While ANNs can often omit BN, SNNs critically depend on it"; w RL online nieprecyzyjne statystyki BN dają „slower convergence and suboptimal policies" — dodatkowa wrażliwość SNN, której ANN nie mają.
- **„S2Act: Simple Spiking Actor", 2026, arXiv 2603.15725** **[A]** — https://arxiv.org/abs/2603.15725. Istniejące podejścia (population coding, reward modulation, hybrydy ANN-SNN) mają problemy w środowiskach stochastycznych „due to SNN sensitivity to hyperparameters and inconsistent gradient signals"; rozwiązanie autorów: trenować sieć przybliżającą ReLU i przenieść wagi do LIF w kodowaniu częstościowym — de facto trening zwykłej sieci.
- **„Spiking Neural Networks for Continuous Control via End-to-End Model-Based Learning", 2025, arXiv 2509.05356** **[PT-fragm.]** — https://arxiv.org/abs/2509.05356. Model predykcyjny + polityka, oba SNN (LIF/ALIF, surrogate gradient), symulowana Franka Panda 6-DoF ze sterowaniem momentem, 50 Hz, **7 podkroków SNN na krok sterowania**, 3 ziarna. SNN (L, 2048 neuronów/warstwę, 907 tys. param. po kompresji): skumulowana odległość 0,634, sukces 0,986, czas na celu 0,615; SNN (S, 512, 227 tys.): 0,833 / 0,964 / 0,364. Niespikingowa sieć rekurencyjna w tym samym potoku: 512 neuronów (818 tys.) 0,794 / 0,969 / 0,492; 2048 (12,7 mln) 0,691 / 0,970 / 0,601, ale błąd predykcji modelu 18,587 (trening predyktora się rozjechał); 128 (57 tys.) 1,129 / 0,864 / 0,226. Ablacje SNN: bez ALIF 0,712 / 0,992 / 0,492; bez uczonych τ 0,714 / 0,954 / 0,559. Wniosek autorów: „comparable task performance while using substantially fewer parameters". Ograniczenia: tylko symulacja; mniej parametrów, ale więcej podkroków (równego kosztu obliczeń nie raportują); 3 ziarna; największa sieć bazowa ewidentnie źle wytrenowana.
- **Ottati i in., „To Spike or Not To Spike: A Digital Hardware Perspective on Deep Learning Acceleration", 2023, arXiv 2306.15749** **[A + S]** — https://arxiv.org/abs/2306.15749. Wg wtórnego opisu: SNN uczone na układzie mniej dokładne niż uczone poza nim, a te gorsze od odpowiedników ANN; na danych statycznych SNN wymagają wielu kroków i więcej operacji niż ANN **[S]**.
- **„Embodied Synaptic Plasticity with Online Reinforcement learning" (SPORE), 2020, arXiv 2003.01431** **[A]** — https://arxiv.org/abs/2003.01431. Reguła nagrody oparta na synaptic sampling uczy sięgania i jazdy po pasie „within the course of simulated hours"; tempo uczenia i temperatura muszą być regulowane, by poprawa się utrzymała. Brak porównania z deep RL.
- **R-STDP vs deep RL** — wyszukiwanie nie dało pracy z bezpośrednim porównaniem liczby prób; prace R-STDP w robotyce (jazda po pasie) porównują się z innymi regułami biologicznymi albo startują od polityki DQN przeniesionej do SNN **[S]**.

### Wnioski pośrednie (moje)
- „Najlepsze SNN w RL" to hybrydy, w których krytyk (czyli ocena i przypisanie zasług) jest zwykłą siecią, a aktor SNN uczony backpropem. Pytanie „czy impulsy zmniejszają liczbę prób" nie było w tej linii stawiane; zyski i straty (−10,5% do +5,8%) mieszczą się w rozrzucie ziaren.
- Każdy krok SNN to T podkroków (5 w Proxy Target, 7 w 2509.05356). Na CPU/GPU, gdzie projekt będzie trenował, SNN o tej samej liczbie parametrów kosztuje ~T razy więcej obliczeń niż MLP. „Równy koszt" w T31 musi to uwzględnić.

### Luki
- Brak krzywych uczenia (epizody do progu) SNN vs ANN przy równym koszcie w żadnej przeczytanej pracy RL.
- Brak niezależnej replikacji PopSAN/SDDPG poza tabelą Proxy Target.

---

## 2. Czas i opóźnienia: uczone opóźnienia synaptyczne/aksonalne, kodowanie czasowe, polychronizacja, kompensacja opóźnień w sterowaniu

### Wniosek
Uczenie opóźnień szybko się rozwija (DCLS 2023/24 → DelRec 2025 → reguły trójczynnikowe online 2026) i podnosi dokładność SNN na zadaniach czasowych o kilka–kilkanaście punktów procentowych przy małej liczbie parametrów. Ale przy **równym budżecie parametrów** zwykłe sieci (LSTM, TCN, Transformer) nadal wyraźnie wygrywają na zależnościach dalekiego zasięgu (PS-MNIST: LIF+DCLS 69% vs LSTM 92% vs TCN 95%). Nie znalazłem pracy, która używa uczonych opóźnień SNN do kompensacji **opóźnienia aktuacji lub czujników w sterowaniu**; jedyny sterownik SNN odporny na opóźnienia (Abadía 2021) robi to modelem móżdżkowym, nie uczonymi opóźnieniami.

### Ustalenia ze źródłami
- **Hammouamri, Khalfaoui-Hassani, Masquelier, „Learning Delays in Spiking Neural Networks using Dilated Convolutions with Learnable Spacings", ICLR 2024, arXiv 2306.17670** **[PT]** — https://arxiv.org/abs/2306.17670. Opóźnienia jako pozycje jedynego niezerowego elementu jądra splotu 1D w czasie (DCLS), uczone backpropem offline; sieć feedforward 2–3 warstwy, vanilla LIF. Tabela 1: SHD — 95,07% ± 0,24 przy 0,2 mln param. (rekurencyjny RadLIF 94,62% przy 3,9 mln; Adaptive SRNN 90,4%; opóźnienia w stylu SLAYER 92,45–92,56% przy 0,1 mln); SSC — 80,69% przy 2,5 mln (SpikGRU 77,0% przy 0,28 mln); GSC-35 — 95,35%. „Fixed random delays help and learning them helps even more"; maks. opóźnienie 250 ms (SHD), 300 ms (SSC). Ograniczenia: brak porównania z niespikingową siecią z tymi samymi opóźnieniami (TCN/1D-conv o równych parametrach); klasyfikacja dźwięku; offline.
- **Queant, Rançon i in., „DelRec: learning delays in recurrent spiking neural networks", 2025, arXiv 2509.24852** **[PT-fragm.]** — https://arxiv.org/abs/2509.24852. Opóźnienia w połączeniach rekurencyjnych (surrogate gradient + interpolacja opóźnień niecałkowitych). SSC: 82,58% ± 0,08 (0,37 mln param., tylko opóźnienia rekurencyjne) vs DCLS 80,69% (2,5 mln), SiLIF 82,03% (0,35 mln), d-cAdLIF (Deckers i in. 2024: opóźnienia + adaptacja) 80,23% (0,7 mln), EventProp z opóźnieniami (Mészáros i in. 2025) 76,1% (~5 mln), Adaptive RSNN 74,2%. PS-MNIST: 96,21% (0,16 mln) vs Adaptive RSNN 94,30%, BRF 95,20% (69 tys.). Ograniczenia: w tabeli brak niespikingowych sieci o tej samej liczbie parametrów; offline.
- **„Three-Factor Delay Learning Rules for Spiking Neural Networks", 2026, arXiv 2601.00668** **[PT-fragm.]** — https://arxiv.org/abs/2601.00668. Opóźnienia synaptyczne i aksonalne uczone **online** regułą trójczynnikową (ślad kwalifikowalności z gaussowskim surogatem × błąd z góry). Opóźnienia: „do 20%" lepiej niż same wagi; przy podobnej liczbie parametrów wagi + opóźnienia „do 14%" lepiej; SHD — wynik zbliżony do metod offline; względem SOTA model 6,6× mniejszy, opóźnienie inferencji −67%, dokładność −2,4 pp. Ograniczenia: tylko rozpoznawanie słów kluczowych; baza = SNN bez opóźnień.
- **Mészáros i in., „Efficient Event-based Delay Learning in Spiking Neural Networks", 2025, arXiv 2501.07331** **[A]** — https://arxiv.org/abs/2501.07331. EventProp z dokładnymi gradientami względem wag i opóźnień, sieci rekurencyjne; „the duration of this intrinsic memory is limited by synaptic and membrane time constants. Delays are a powerful additional mechanism".
- **„Delays in Spiking Neural Networks: A State Space Model Approach", 2025, arXiv 2512.01906** **[A]** — https://arxiv.org/abs/2512.01906. Opóźnienia jako dodatkowe zmienne stanu dające neuronowi dostęp do skończonej historii wejścia; na SHD dorównuje innym SNN z opóźnieniami, „particular gains in smaller networks". Uwaga: to mechanizm linii opóźniającej / bufora historii, który ma też zwykła sieć z oknem wejściowym.
- **Ma, Chen, Li i in. (J. Wu), „Spiking Neural Networks for Temporal Processing: Status Quo and Future Prospects", 2025, arXiv 2502.09449** **[PT-fragm.]** — https://arxiv.org/abs/2502.09449. Tabela VI przy **równych budżetach parametrów** (PTB ~5 mln, PS-MNIST ~90 tys., binary adding ~40 tys.): LIF — PPL 129,96 / 57,45% / maks. długość T = 100; **LIF + DCLS-Delays — 89,87 / 68,98% / T = 100**; TCN (ANN) 102,20 / 95,10% / 1200; SpikingTCN 114,46 / 93,76% / 1200; **LSTM (ANN) 88,08 / 92,41% / 2400**; Gated Spiking Neuron 99,98 / 80,13% / 1200; Transformer (ANN) 112,43 / 97,64% / 2400; Spike-Driven Transformer (T_in = 4) 152,41 / 96,21% / 2400. W binary adding modele SNN (LM-H, DH-LIF) psują się od T ≈ 400, CELIF nie uczy się przy T = 2400, a „SSM and LSTM consistently achieve nearly 100% accuracy, even at … T = 2400". Wniosek autorów: „a significant gap still exists between SNNs and ANNs in modeling long-range dependencies".
- **Izhikevich, „Polychronization: computation with spikes", Neural Computation 2006** **[A]** — https://doi.org/10.1162/089976606775093882. Opóźnienia aksonalne + STDP → samoorganizujące się grupy polichroniczne (powtarzalne wzorce z precyzją ms); liczba grup „far exceeds the number of neurons" — „unprecedented memory capacity". Ograniczenie: pojemność nie została pokazana jako użyteczna pamięć w zadaniu, tym bardziej w sterowaniu.
- **Abadía, Naveros, Ros, Carrillo, Luque, „A cerebellar-based solution to the nondeterministic time delay problem in robotic control", Science Robotics 2021, DOI 10.1126/scirobotics.abf2756** **[A/S]** — https://www.ugr.es/~rcarrillo/publication/abadia2021/. Móżdżkowy sterownik SNN, adaptacyjny, podatny i odporny na zmienne opóźnienia sensomotoryczne (móżdżek kompensuje „dziesiątki ms" opóźnienia, przewidując komendy z korelacji bieżących i przeszłych sygnałów); wtórne źródło podaje porównanie ze standardową ANN na korzyść SNN przy dłuższych opóźnieniach — liczb nie potwierdziłem (szczegóły w `neuronauka_ruchu_i_robotyka_rozwojowa.md`). Mechanizm: uczenie modelu móżdżkowego (plastyczność włókno równoległe–Purkinje, działanie jak Smith predictor wg pracy pokrewnej), nie uczone opóźnienia.
- **Wyszukiwanie celowane** (`spiking neural network learnable delays reinforcement learning control task robot actuation delay`) — brak pracy łączącej uczone opóźnienia SNN z kompensacją opóźnienia aktuacji robota; najbliżej: reguła nagrody do uczenia opóźnień w rozpoznawaniu akcji, arXiv 2406.11778 **[A]** — https://arxiv.org/abs/2406.11778.

### Wnioski pośrednie (moje)
- Opóźnienie synaptyczne d to w czasie dyskretnym pobranie wejścia sprzed d kroków; sieć z uczonymi opóźnieniami to rzadka sieć z oknem historii (TCN z jednym niezerowym wagiem na synapsę). Zysk DCLS to przewaga nad **SNN bez pamięci**, nie nad zwykłą siecią z oknem; przy równych parametrach TCN i LSTM są lepsze (Ma i in. 2025).
- Dla T1/T2 (opóźnienie aktuacji 40–90 ms przy 50 Hz = 2–5 kroków) problemem nie jest „pamiętanie dawno", tylko **przewidywanie skutku już wysłanych komend**. Robi to model wewnętrzny (Smith predictor, móżdżek) albo historia akcji na wejściu — bez impulsów. Uczone opóźnienia mogłyby co najwyżej same dobrać, który fragment historii akcji jest ważny.

### Luki
- Brak pracy: uczone opóźnienia SNN vs zwykła sieć z historią akcji przy zmianie opóźnienia aktuacji.
- Ablacji DCLS (stałe losowe vs uczone opóźnienia) nie odczytałem liczbowo — tylko wykres.

---

## 3. Pamięć w neuronach adaptacyjnych (LSNN, ALIF), uczenie się uczenia; związek z ukrytym stanem (kierunek dojazdu przy luzie)

### Wniosek
Adaptacja progu (ALIF, τ_a 100–700 ms w przeczytanych pracach) daje SNN pamięć krótkotrwałą bliską LSTM przy równej liczbie parametrów i **stabilniejszy trening** niż LSTM w oryginalnych ustawieniach (sMNIST: LSNN 94,2% ± 0,3 vs LSTM średnio 79,8% ± 26,6, maks. 98,5%). Bez adaptacji sieć LIF zawodzi (60,9%; w RL z ukrytą prędkością Pendulum −942 vs GRU −181). Pamięć ALIF jest jednak **zanikająca**, a w RL z częściową obserwowalnością działające SNN dodają bramki jak w GRU. Stan typu „kierunek ostatniego dojazdu" (zatrzask trzymany dowolnie długo) nie pasuje naturalnie do pamięci zanikającej.

### Ustalenia ze źródłami
- **Bellec, Salaj, Subramoney, Legenstein, Maass, „Long short-term memory and learning-to-learn in networks of spiking neurons" (LSNN), NeurIPS 2018, arXiv 1803.09574** **[PT]** — https://arxiv.org/abs/1803.09574. Tab. S1 (sMNIST, piksel 1 ms, liczba parametrów dobrana do LSTM): LSTM 128 jednostek, 67 850 param. — średnia z 12 przebiegów 79,8% ± 26,6, maks. 98,5%; zwykła RNN 128 — 71,3% ± 24,5, maks. 89%; LSNN 100 adaptacyjnych + 120 zwykłych, 12% połączeń (8185 aktywnych z 68 210) — 94,2% ± 0,3, maks. 94,7%; LSNN w pełni połączona (68 210) — 92,0% ± 0,7; LIF 220 bez adaptacji — 60,9% ± 2,7. Tab. S2 (piksel 2 ms): LSTM 48,2% ± 39,9 (maks. 98,0%), LSNN 93,8% ± 5,8 (maks. 96,4%), LIF 34,6%. τ_a = 700 ms (sMNIST), 200 ms (TIMIT). TIMIT: LSNN 300 + 100 adaptacyjnych, 20% połączeń — błąd 33,2% vs „mean error around 40%" z 200 przebiegów LSTM o różnych hiperparametrach. Meta-RL: agent LSNN w pętli zewnętrznej uczy się eksplorować arenę, zapamiętać pozycję celu i potem iść najkrótszą drogą — przy **stałych wagach** (adaptacja w stanie sieci). Ograniczenia: najlepszy LSTM lepszy; duża wariancja LSTM sugeruje problem z hiperparametrami, nie pojemnością; trening BPTT + DEEP R, nie reguła lokalna; meta-RL bez porównania z LSTM tej samej wielkości.
- **Qin i in., „GRSN: Gated Recurrent Spiking Neurons for POMDPs and MARL", AAAI 2025, arXiv 2404.15597** **[PT]** — https://arxiv.org/abs/2404.15597. POMDP (CartPole/Pendulum z ukrytą prędkością -V lub pozycją -P): MLP 21,6 / 21,2 / −1502,8 / −1380,1; GRU 200,0 / 196,7 / −181,3 / −203,5; zwykły LIF (paradygmat TAP: jeden krok neuronu na krok RL) 200,0 / 152,2 / −942,4 / −824,8; GRSN 200,0 / 199,9 / −189,4 / −195,8. SMAC (QMIX): GRSN ≈ GRU (np. 27m_vs_30m 96,4% vs 79,4% zwycięstw). Energia „~49,1% mniej" — szacunek w pJ z liczby operacji. Ograniczenia: pamięć osiągnięta przez **dodanie bramek** (mechanizm GRU) do neuronu impulsowego; równość parametrów nie raportowana wprost.
- **Yin, Corradi, Bohté, „Accurate and efficient time-domain classification with adaptive spiking recurrent neural networks", Nature Machine Intelligence 2021, arXiv 2103.12593** **[A]** — https://arxiv.org/abs/2103.12593. Adaptacyjne SRNN „exceeds the performance of standard classical RNNs and approaches that of the best modern ANNs"; „theoretically one to three orders of magnitude more computationally efficient compared to RNNs" — szacunek z operacji.
- **He i in. [autorzy P], „Comparing SNNs and RNNs on Neuromorphic Vision Datasets: Similarities and Differences", Neural Networks 2020, arXiv 2005.02183** **[PT-fragm.]** — https://arxiv.org/abs/2005.02183. Ujednolicone BPTT, strata, struktura, hiperparametry. Wnioski autorów: SNN zwykle lepsze od vanilla RNN, ale LSTM z „rate-coding-inspired loss" dorównuje lub lekko przewyższa SNN; „the extra membrane potential path of SNNs also brings longer-term memory than vanilla RNNs"; SNN wyraźnie lepsze tylko przy **małej rozdzielczości czasowej i rzadkich zdarzeniach**; przy dużej rozdzielczości autorzy rekomendują LSTM; samo-rekurencja neuronu SNN zmniejsza liczbę parametrów i operacji. Ograniczenie: klasyfikacja wizji zdarzeniowej (N-MNIST, DVS Gesture).
- **Perez-Nieves, Leung, Dragotti, Goodman, „Neural heterogeneity promotes robust learning", Nature Communications 2021, PMC8490404** **[PT-fragm.]** — https://www.ebi.ac.uk/europepmc/webservices/rest/PMC8490404/fullTextXML. Uczone, zróżnicowane stałe czasowe: na najbardziej złożonych czasowo zadaniach słuchowych dokładność „improved by a factor of around 15–20%", na N-MNIST bez zmian; koszt +0,23% parametrów (SHD), O(n) zamiast O(n²) jak przy dokładaniu neuronów; SHD 82,7% przy 128 neuronach (Cramer i in. 83,2% przy 1024 + augmentacja); trening „more stable and robust". Ograniczenia: SNN homogeniczna vs heterogeniczna, nie vs ANN; jeden trening „several days".
- **arXiv 2509.05356** **[PT-fragm.]** (sekcja 1) — w sterowaniu ramieniem usunięcie ALIF pogarsza skumulowaną odległość 0,634 → 0,712 i czas na celu 0,615 → 0,492 (sukces 0,986 → 0,992 — bez zmiany); τ_ada = 100 ms (uczona).

### Wnioski pośrednie (moje)
- Dla T25 (luz: o pozycji decyduje kierunek ostatniego dojazdu) potrzebny stan to jeden bit trzymany **do następnego nawrotu stawu** — od ułamka sekundy do wielu sekund. ALIF przechowuje informację przez ~τ_a; po kilku τ_a ślad zanika. Bramka (GRU) albo podanie znaku ostatniej komendy na wejście trzyma bit bez zaniku. Literatura nie daje powodu, by sądzić, że SNN „sama odkryje" ten bit lepiej niż GRU; daje natomiast powód (LSNN vs LSTM: wariancja), by sprawdzić, czy SNN z adaptacją uczy się go **stabilniej**.
- Meta-RL z LSNN to literaturowy odpowiednik T27/T28 („adaptacja w stanie, bez zmiany wag"), ale ten sam efekt jest znany dla LSTM (Wang i in. 2016; Duan i in. 2016 **[P]**) — impulsy nie są warunkiem.

### Luki
- Brak pracy z ALIF/LSNN w RL z ukrytym stanem fizycznym (luz, tarcie, histereza) i brak porównania pamięci ALIF z GRU przy różnych czasach trzymania bitu.
- Nie sprawdziłem, czy LSTM w LSNN-2018 był strojony (wariancja ± 26,6 sugeruje, że nie).

---

## 4. Uczenie online i na układzie dla robotów; szybkość adaptacji po zmianie dynamiki; odporność

### Wniosek
Uczenie na układzie dla prawdziwego ramienia istnieje w dwóch formach: (a) adaptacyjna poprawka do istniejącego regulatora (Loihi, reguła PES: DeWolf 2020 — Jaco2; ramię na wózku 2022), porównana tylko z PD/PID lub wersją bez adaptacji; (b) meta-uczona plastyczność (SMA 2023, czworonóg w symulacji; MAML-SNN 2022, klasyfikacja), gdzie wynik względem zwykłej sieci to **parytet**. Nie znalazłem pomiaru „liczby prób do odzyskania sprawności po zmianie" dla SNN vs zwykła sieć. Twierdzenia o odporności (heterogeniczność, uszkodzenie neuronów) nie są porównane z równą ANN.

### Ustalenia ze źródłami
- **DeWolf i in., „Nengo and low-power AI hardware for robust, embedded neurorobotics", Frontiers in Neurorobotics 2020, arXiv 2007.10227** — opis i liczby w `obliczenia_energia_male_sieci.md`, sekcja 8 **[PT-fragm., poprzednia sesja]**: adaptacja 1000 neuronów na Loihi, Jaco2 z nieznanym ciężarem; błąd względem PD (100%): PID 39,1%, adaptacja na CPU 37,6%, GPU 36,2%, Loihi 26,7%; opóźnienie pętli PD 2,91 ms, Loihi 3,08 ms, GPU 4,38 ms; porównanie tylko z PD/PID.
- **„Adaptive control of a wheelchair mounted robotic arm with neuromorphically integrated velocity readings and online-learning", Frontiers in Neuroscience 2022, PMC9559600** **[PT-fragm.]** — https://www.ebi.ac.uk/europepmc/webservices/rest/PMC9559600/fullTextXML. Loihi, NEF, reguła PES (prescribed error sensitivity); stan ramienia z całkowania odczytów akcelerometru przez neurony; ładunek 2 kg; 100 losowych celów; potrzebne: reprezentacja 1D, długie stałe synaptyczne i „sufficient neural resources (N > 1,000)". Ankieta 10 opiekunów: ramię < 2500 USD (90% wolałoby < 1000 USD). Ograniczenia: porównanie z brakiem adaptacji, nie z nieimpulsowym regulatorem adaptacyjnym; błędy tylko na wykresach.
- **„Synaptic Motor Adaptation: A Three-Factor Learning Rule for Adaptive Robotic Control in Spiking Neural Networks" (SMA), 2023, arXiv 2306.01906** **[PT-fragm.]** — https://arxiv.org/abs/2306.01906. Czworonóg w symulacji; reguła trójczynnikowa meta-optymalizowana gradientem, by zmiany wag w trakcie działania przybliżały osadzenie informacji uprzywilejowanej (jak RMA). Autorzy: „performs similarly to state-of-the-art motor adaptation algorithms"; w wyekstrahowanej tabeli 1 (kolumny nieczytelne po konwersji PDF; warunki: tarcie, wzmocnienie D, ładunek, szum) wartości SMA i RMA leżą w tym samym przedziale, nieadaptacyjna SNN niżej — przypisania wartości do warunków nie jestem pewien. Bez członu stabilizującego „the weight dynamics are unstable". Ograniczenia: symulacja; brak przewagi nad RMA; brak liczby kroków do adaptacji w odczytanym fragmencie.
- **Stewart & Neftci, „Meta-learning Spiking Neural Networks with Surrogate Gradient Descent", 2022, arXiv 2201.10777** **[PT-fragm.]** — https://arxiv.org/abs/2201.10777. MAML (jeden krok wewnętrzny), 1-shot 5-way, ta sama architektura (3 warstwy splotowe + liniowa): Double N-MNIST — SNN 98,23% ± 1,12 vs CNN 98,35% ± 1,26 vs FOMAML-SNN 92,63% ± 0,74; Double ASL-DVS — SNN 96,04% ± 2,31 vs CNN 94,97% ± 1,63 vs FOMAML-SNN 94,27% ± 0,6. „MAML on SNNs tend to match or outperform non-spiking MAML on event-based datasets"; meta-uczenie daje „fast learning without the requirement of high precision weights or gradients". Ograniczenia: klasyfikacja; CNN dostała zdarzenia zsumowane do obrazu statycznego (mniej informacji czasowej) — mimo to parytet.
- **Stewart, Orchard, Shrestha, Neftci, „Online few-shot gesture learning on a neuromorphic processor" (SOEL), IEEE 2020** **[S]** — https://par.nsf.gov/servlets/purl/10212649. Loihi uczy się gestów online z kilku przykładów, wyniki „comparable to the models simulated on a conventional processor".
- **„Emulating Brain-like Rapid Learning in Neuromorphic Edge Computing", 2024, arXiv 2408.15800** **[A/S]** — https://arxiv.org/abs/2408.15800. Meta-trening hiperparametrów plastyczności do uczenia jednorazowego przez różniczkowalną symulację sprzętu, przenoszony na układ neuromorficzny.
- **„FireFly-P: FPGA-Accelerated Spiking Neural Network Plasticity for Robust Adaptive Control", 2026, arXiv 2601.21222** **[A]** — https://arxiv.org/abs/2601.21222. Plastyczność SNN na FPGA Cmod A7-35T: 8 µs na inferencję + aktualizację, 0,713 W, ~10 tys. LUT. Ograniczenie: w streszczeniu brak porównania jakości adaptacji z ANN.
- **„Learning the Plasticity: Plasticity-Driven Learning Framework in Spiking Neural Networks" (PDLF), 2023, arXiv 2308.12063** **[A + S]** — https://arxiv.org/abs/2308.12063. Uczenie reguł plastyczności zamiast wag; wg wtórnego opisu agenci z plastycznością odzyskują sprawność po czasowym uszkodzeniu neuronów **[S]**. Ograniczenie: symulowane agenty, brak porównania z ANN.
- **„CBMC-V3: A CNS-inspired Control Framework Towards Agile Manipulation with SNN", 2025, arXiv 2511.04109** **[A]** — https://arxiv.org/abs/2511.04109. Pięć modułów SNN (kora, móżdżek, wzgórze, pień, rdzeń); symulacja i komercyjne ramię; „outperforms the baseline" — w streszczeniu nie podano, czym jest baseline.
- **„Sequence Learning and Consolidation on Loihi using On-chip Plasticity", 2022, arXiv 2205.00643** **[A]** — https://arxiv.org/abs/2205.00643. Pamięć sekwencji przez STDP na Loihi i konsolidacja „offline" do osobnego modułu predykcji, by predykcja nie zakłócała uczenia — pokazuje koszt lokalności: potrzeba dodatkowej architektury, żeby uczyć się i przewidywać jednocześnie.

### Wnioski pośrednie (moje)
- Najmocniejszy kandydat na mechanizm T27 w tej literaturze to **meta-uczona reguła lokalna** (SMA, MAML-SNN, Hebbian meta-learning z sekcji 5 notatek energetycznych). We wszystkich trzech przypadkach ta sama zasada działa w zwykłej sieci i wynik względem niej jest równy — decyduje meta-trening rodziny zmian, nie impulsy.
- Adaptacja on-chip DeWolfa i ramienia na wózku to regulator adaptacyjny z bazą funkcji (NEF ≈ losowe cechy) i regułą typu LMS (PES). Nieimpulsowy odpowiednik (cechy RBF/losowe + LMS) jest klasyczny i tani; tego porównania brak.

### Luki
- Brak pomiaru liczby prób do adaptacji po zmianie dynamiki dla SNN vs ANN o równym koszcie.
- Brak testu odporności na usunięcie neuronów SNN vs ANN tej samej wielkości w sterowaniu.

---

## 5. Obliczenia i sensoryka zdarzeniowa: kamery zdarzeniowe, pętle „tylko przy zmianie", zmierzone opóźnienia

### Wniosek
Kamery zdarzeniowe i przetwarzanie na układzie skracają opóźnienie percepcji (3,5 ms całkowitego opóźnienia unikania przeszkód u drona; wizja 20 kHz na Loihi vs 1 kHz na CPU), ale zysk liczy się tylko przy szybkich zjawiskach. Autorzy pracy z Loihi piszą, że przy opóźnieniu napędu 100–150 ms szybkość SNN „jest niewykorzystana"; analiza percepcji drona pokazuje przewagę kamery zdarzeniowej tylko przy dużych prędkościach. Dla taniego ramienia z opóźnieniem magistrali rzędu dziesiątek ms i powolnymi serwami ten zysk praktycznie znika.

### Ustalenia ze źródłami
- **Vitale, Renner, Nauer, Scaramuzza, Sandamirskaya, „Event-driven Vision and Control for UAVs on a Neuromorphic Chip", ICRA 2021, arXiv 2108.03694** **[PT-fragm.]** — https://arxiv.org/abs/2108.03694. DVS → SNN na Loihi (estymacja kąta horyzontu) → regulator PD w SNN z adaptacją on-chip (ΔW = W ± δR(t)). Wizja 20 kHz na Loihi vs 1 kHz na CPU; śledzenie do 1200°/s z mniejszym błędem niż pętla z CPU, ale **przy niskich prędkościach estymacja SNN gorsza** (parametry strojone pod duże prędkości); z adaptacją RMSE CPU-PD i SNN-PD „similar", SNN „slightly increased error"; „The delay of the motor plant of the drone is on the order of 100-150ms, thus the speed of our SNN controller is under-exploited on this relatively slow system."
- **Falanga i in., „Dynamic obstacle avoidance for quadrotors with event cameras", Science Robotics 2020** **[S]** — https://www.zora.uzh.ch/entities/publication/a37f45b7-b5cc-45ea-b2c3-6c3191fb4928. Całkowite opóźnienie percepcji 3,5 ms wobec „tens of milliseconds" dla klasycznej percepcji.
- **Falanga, Kim, Scaramuzza, „How Fast is Too Fast? The Role of Perception Latency in High-Speed Sense and Avoid", RA-L 2019** **[S]** — https://spectrum.ieee.org/event-camera-helps-drone-dodge-thrown-objects-2650278507. Wg omówienia: przy umiarkowanych prędkościach różnica między kamerą klasyczną a zdarzeniową „not all that significant"; przykład: dron o stosunku ciągu do ciężaru 20 — maksymalna bezpieczna prędkość ok. 12% wyższa z kamerą zdarzeniową.
- **Paredes-Vallés i in., „Fully neuromorphic vision and control for autonomous drone flight", Science Robotics, arXiv 2303.08778** — w notatkach energetycznych (sekcja 4): 200 Hz, 7–27 µJ na inferencję; warstwa sterowania ewoluowana w symulatorze.
- **„Biologically Inspired Event-Based Perception and Sample-Efficient Learning for High-Speed Table Tennis Robots", 2026, arXiv 2604.04618** **[A]** — https://arxiv.org/abs/2604.04618. Detekcja piłki wprost ze strumienia zdarzeń + „human-inspired" curriculum od małych do dużych prędkości dla oszczędności prób. Oszczędność prób pochodzi z curriculum; streszczenie nie wspomina SNN w polityce.
- **He i in. 2020** (sekcja 3) — przewaga SNN nad LSTM na danych zdarzeniowych tylko przy małej rozdzielczości czasowej i rzadkich zdarzeniach.

### Wnioski pośrednie (moje)
- Dla „głównie bezczynnego" ramienia obliczanie tylko przy zmianie oszczędza obliczenia, ale (a) energia sieci i tak jest pomijalna wobec ~22 W serw, (b) tę samą oszczędność daje zwykła sieć wywoływana zdarzeniowo (send-on-delta, event-triggered control) — impulsy nie są do tego potrzebne.
- Opóźnienie pętli SO-101 jest zdominowane przez magistralę i serwa (dziesiątki ms), więc skrócenie obliczeń z ~1 ms do ~0,1 ms nie zmienia marginesu fazy w T1/T2.

### Luki
- Brak pracy z kamerą zdarzeniową i powolnym ramieniem z serwami pozycyjnymi; brak pomiaru zysku percepcji zdarzeniowej przy opóźnieniu napędu 40–90 ms.

---

## 6. Biologia: co wnoszą czas impulsu i STDP do uczenia ruchu (móżdżek, reguły czasowe włókien pnących); czy modele częstościowe to oddają

### Wniosek
Najbardziej konkretny wynik biologiczny to **reguła czasowa plastyczności dopasowana do opóźnienia sygnału błędu**: w flocculus plastyczność włókno równoległe → komórka Purkinjego jest wąsko dostrojona do odstępu ~120 ms, który kompensuje opóźnienie dotarcia błędu (włókno pnące); w VOR porównanie z sygnałem sprzed ~100 ms musi być realizowane subkomórkowym śladem kwalifikowalności, nie obwodem opóźniającym. To **ślad kwalifikowalności z opóźnionym oknem**; nie wymaga impulsów — model częstościowy z jądrem śladu przesuniętym o d to oddaje. Precyzyjne wzorce czasowe (polichronizacja) dają dużą pojemność, ale nie znalazłem dowodu, że są potrzebne w uczeniu ruchu.

### Ustalenia ze źródłami
- **Suvrathan i in., „Timing Rules for Synaptic Plasticity Matched to Behavioral Function", Neuron 2016, PMC5165237** **[A]** — https://doi.org/10.1016/j.neuron.2016.10.022. „In the flocculus, associative plasticity in vitro and in vivo is narrowly tuned for an interval of ∼120 ms, which compensates for the specific processing delay for error signals to reach the flocculus during oculomotor learning"; w vermis różne komórki dostrojone do różnych odstępów.
- **Raymond & Lisberger, J Neurosci 1998 (18(21):9112)** **[S]** — https://www.jneurosci.org/content/jneuro/18/21/9112.full.pdf. Uczenie VOR wymaga porównania odpowiedzi włókien pnących z sygnałami przedsionkowymi sprzed ~100 ms; „the 100 msec delay must be implemented by a subcellular 'eligibility' trace rather than by neural circuits that delay the vestibular inputs".
- **„A Forward Model at Purkinje Cell Synapses Facilitates Cerebellar Anticipatory Control", 2017, arXiv 1701.07775** **[A + S]** — https://arxiv.org/abs/1701.07775. Ślad kwalifikowalności splatający historię wejść z błędem przez model sterowanego układu (zamiast prostej koincydencji) — rozwiązanie problemu opóźnień transportu i latencji.
- **„Cerebellar learning using perturbations", bioRxiv 053785 (wersja czasopismowa: eLife 2018 [P])** **[S]** — https://www.biorxiv.org/content/10.1101/053785.full.pdf. W tym modelu sygnałem błędu jest **częstość** włókien pnących (perturbacje + ślad), nie dokładny czas impulsu.
- **Izhikevich 2006** (sekcja 2) — polichronizacja: STDP + opóźnienia aksonalne → pojemność większa niż liczba neuronów; brak zadania ruchowego.
- **Abadía i in. 2021** (sekcja 2) — sterownik robotyczny oparty na tej biologii odporny na zmienne opóźnienia; liczby niepotwierdzone.

### Wnioski pośrednie (moje)
- Dla T1/T2 biologia podsuwa konkretny tani mechanizm: **przy opóźnieniu aktuacji d uczyć z pary (wejście sprzed d, błąd teraz)** — opóźniony ślad kwalifikowalności. Da się go wpiąć w zwykły regulator adaptacyjny (LMS/FEL) bez impulsów.
- Spór „czas impulsu vs częstość" w móżdżku jest otwarty (perturbacje: częstość; Suvrathan: timing reguły). Dla projektu ważny jest **czas reguły**, który w modelu częstościowym jest parametrem jądra śladu.

### Luki
- Nie czytałem pełnych tekstów Suvrathan 2016 ani Raymond & Lisberger 1998; szerokości okien poza „~120 ms" i „~100 ms" niezweryfikowane.

---

## 7. Krytyki: brak przewagi przy równym koszcie, energia liczona z operacji, problemy benchmarków, replikacja SNN-RL

### Wniosek
Krytyki są spójne: przy równym rozmiarze i uczciwym treningu zwykłe sieci rekurencyjne dorównują SNN na danych zdarzeniowych (LSTM z dopasowaną stratą) i wyprzedzają je na zależnościach dalekiego zasięgu; popularne benchmarki neuromorficzne słabo mierzą przetwarzanie czasowe; energia SNN w pracach RL jest niemal zawsze szacowana z liczby operacji przy założonych kosztach jednostkowych, które same przesądzają wynik.

### Ustalenia ze źródłami
- **Ma i in. 2025, arXiv 2502.09449** **[PT-fragm.]** (sekcja 2) — narzędzie Segregated Temporal Probe (STP: STBP / SDBP / NoTD odcinają ścieżki czasowe) ujawnia „critical limitations" benchmarków neuromorficznych w ocenie przetwarzania czasowego; luka SNN–ANN w zależnościach dalekiego zasięgu.
- **He i in. 2020, arXiv 2005.02183** **[PT-fragm.]** (sekcja 3) — przy ujednoliconym treningu LSTM dorównuje SNN.
- **Ottati i in. 2023, arXiv 2306.15749** **[A + S]** (sekcja 1) — wg wtórnego opisu na zadaniach czasowych efektywność SNN „comparable" z układami ANN.
- **„Comparison of Artificial and Spiking Neural Networks on Digital Hardware", Frontiers in Neuroscience 2021, PMC8055931** **[S]** — https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8055931/. Pyta, czy SNN z kodowaniem częstościowym oszczędza energię „for the same work done" na tym samym sprzęcie cyfrowym (wniosek liczbowy niezweryfikowany).
- **„Reconsidering the energy efficiency of spiking neural networks", arXiv 2409.08290** — w notatkach energetycznych (sekcja 4): uczciwa baza = QNN równoważna funkcjonalnie; próg aktywności ~5,7% przy T = 5.
- **Proxy Target 2025** **[PT]** (sekcja 1) — SNN wykonuje 144 000 SOP wobec 71 014 MAC sieci ANN (2× więcej operacji), a „25× mniej energii" wynika z założenia 77 fJ/SOP vs 3,97 pJ/MAC.
- **GRSN 2025** **[PT]** (sekcja 3) — „~49% mniej energii", również szacunek z operacji.

### Wnioski pośrednie (moje)
- W przeczytanej literaturze SNN-RL nie ma tabeli, w której SNN i ANN mają **równy koszt obliczeń na krok sterowania** na tym samym sprzęcie ogólnego przeznaczenia; porównania są „przy tej samej architekturze warstw", co dla SNN oznacza T-krotnie więcej kroków.

### Luki
- Nie znalazłem wątków recenzji OpenReview krytykujących konkretne prace SNN-RL (wyszukiwanie zwróciło tylko prace).

---

## Tabela: co miałyby dać impulsy → dowód i liczby → czy porównano ze zwykłą siecią przy równym koszcie → znaczenie dla tez

| Co miałyby dać impulsy | Dowód i liczby | Porównanie ze zwykłą siecią przy równym koszcie? | Znaczenie dla T1, T25, T27, T28, T31 |
|---|---|---|---|
| Uczone opóźnienia (synaptyczne/aksonalne) | DCLS: SHD 95,07% (0,2 mln param.); DelRec: SSC 82,58% (0,37 mln), PS-MNIST 96,21%; reguła trójczynnikowa online: do +14% przy podobnej liczbie param. vs same wagi | **Tak, raz, na niekorzyść SNN**: Ma i in. 2025 (równe param.): PS-MNIST LIF+DCLS 68,98% vs LSTM 92,41% vs TCN 95,10%; binary adding T 100 vs 2400 | T1/T2: brak pracy z opóźnieniem aktuacji; mechanizm = okno historii, dostępne też dla ANN. T31: kontrola musi mieć ANN z tymi samymi opóźnieniami/historią akcji |
| Pamięć w neuronach adaptacyjnych (ALIF/LSNN) | sMNIST: LSNN 94,2% ± 0,3 vs LSTM 79,8% ± 26,6 (maks. 98,5%) vs LIF 60,9%; τ_a 100–700 ms | **Tak, przy równych parametrach** (LSNN 2018): stabilniej, niższe maksimum; RL POMDP: LIF −942 vs GRU −181; z bramkami (GRSN) ≈ GRU | T25: pamięć zanikająca (τ_a) vs zatrzask kierunku dojazdu — przewagi nie widać; ewentualnie stabilność treningu |
| Heterogeniczne stałe czasowe | +15–20% na zadaniach słuchowych, +0,23% param. | Nie (SNN vs SNN) | T25/T31: zwykła sieć też może mieć uczone stałe czasowe — kontrola konieczna |
| Lokalna reguła online (e-prop, trójczynnikowa) | e-prop ≈ BPTT, uczy wolniej; pamięć O(n²) niezależna od długości sekwencji; e-prop dla LSTM 115 vs BPTT 113 PPL | Pośrednio: reguła działa też dla LSTM; brak porównania w RL przy równym koszcie | T31: „reguła lokalna" nie jest cechą impulsów; T27: adaptacja bez bufora historii |
| Szybka adaptacja przez meta-uczoną plastyczność | SMA ≈ RMA (czworonóg, sym.); MAML-SNN 98,23% vs MAML-CNN 98,35% (1-shot) | **Tak — parytet** | T27/T28: mechanizmem jest meta-trening rodziny zmian, nie impulsy |
| Adaptacja na układzie (Loihi) dla prawdziwego ramienia | Jaco2: błąd 26,7% vs PID 39,1% (PD = 100%); ramię na wózku: N > 1000 neuronów | Nie — tylko PD/PID/bez adaptacji | T27: dowód wykonalności, nie przewagi; brak nieimpulsowego regulatora adaptacyjnego jako kontroli |
| Jakość polityki RL (aktor SNN) | Proxy Target: −10,54% (vanilla LIF) do +5,84% (PT-LIF) vs TD3; konwersja −21,11% | Ta sama architektura warstw, ale SNN T = 5 (więcej obliczeń) | T28: brak dowodu na mniej prób; SNN-RL bardziej wrażliwe na hiperparametry (CaRe-BN, S2Act) |
| Model-based SNN na ramieniu 6-DoF (sym.) | 907 tys. param.: sukces 0,986, czas na celu 0,615 vs niespikingowa 818 tys.: 0,969 / 0,492 | Param. ±10%, ale SNN 7 podkroków; 3 ziarna | T31: najbliższy wzorzec porównania „równe param."; brak równego kosztu |
| Niskie opóźnienie, obliczenia zdarzeniowe | Loihi 20 kHz vs CPU 1 kHz; dron 3,5 ms; ale napęd 100–150 ms → „under-exploited" | Nie (CPU vs Loihi, nie sieć vs sieć) | T1/T2: zysk znika przy opóźnieniu serw dziesiątek ms |
| Kompensacja opóźnień przez móżdżek SNN | Abadía 2021: odporność na zmienne opóźnienia (liczby niepotwierdzone) | Wg wtórnego źródła tak, na korzyść SNN (niezweryfikowane) | T1/T2: warto doczytać; mechanizm (model wewnętrzny) nie wymaga impulsów |
| Okno czasowe plastyczności = opóźnienie błędu (biologia) | Flocculus ~120 ms; VOR ~100 ms, ślad subkomórkowy | Nie dotyczy (biologia) | T1/T2/T27: tani mechanizm „opóźniony ślad kwalifikowalności" do testu w zwykłej sieci |
| Pojemność pamięci (polichronizacja) | Grup polichronicznych więcej niż neuronów | Nie | Brak związku z zadaniem — nie do tez |
| Odporność (uszkodzenie neuronów, szum) | PDLF: odzysk po uszkodzeniu [S]; heterogeniczność: stabilniejszy trening | Nie | T27: twierdzenie niesprawdzone przy równej ANN |

---

## Słowa kluczowe i nazwy zjawisk

- **Trening SNN:** surrogate gradient (SG, SGL), pseudo-derivative, SuperSpike, BPTT / STBP (Spatio-Temporal Backpropagation), SDBP, NoTD, EventProp (exact gradients), SLAYER, ANN-SNN conversion, rate coding, population coding (PopSAN, pop-SAN), spiking actor network (SAN) + ANN critic, hybrid actor-critic, SDDPG, Proxy Target, CaRe-BN, S2Act, TAP (temporal alignment paradigm), synaptic operations (SOPs) vs MACs, APG (average performance gain).
- **Reguły lokalne:** e-prop (random / symmetric / adaptive e-prop), eligibility trace, three-factor learning rule, learning signal, neuromodulation, R-STDP (reward-modulated STDP), STDP, PES (prescribed error sensitivity), NEF (Neural Engineering Framework), SPORE (synaptic sampling), RTRL, OSTL / OTTT **[P]**.
- **Czas i opóźnienia:** synaptic delay, axonal delay, DCLS (Dilated Convolution with Learnable Spacings), DelRec, recurrent delays, delay learning, polychronization / polychronous groups, synfire braids, temporal coding, coincidence detection, long-range dependencies, binary adding, PS-MNIST, SHD / SSC / GSC, Segregated Temporal Probe (STP).
- **Pamięć neuronu:** LIF, ALIF / AdLIF / cAdLIF / d-cAdLIF / SE-adLIF / SiLIF, spike-frequency adaptation (SFA), adaptive threshold, LSNN, DEEP R (rewiring), adaptive SRNN, RadLIF, SpikGRU, GRSN (gated recurrent spiking neuron), BRF, heterogeneous time constants, PLIF, learning-to-learn (L2L), meta-RL.
- **Adaptacja:** on-chip learning, on-chip plasticity, motor adaptation (RMA, SMA), MAML / FOMAML, few-shot online learning (SOEL), plasticity-driven learning (PDLF), differentiable plasticity (SpikePropamine), Hebbian meta-learning, memory consolidation on Loihi.
- **Zdarzeniowość:** event camera / DVS (dynamic vision sensor), event-driven control, send-on-delta / event-triggered control, perception latency, Loihi / Loihi 2, SpiNNaker, FPGA SNN accelerator (FireFly-P).
- **Biologia:** climbing fibre, parallel fibre–Purkinje cell plasticity, flocculus, vermis, VOR adaptation, timing rule of plasticity, subcellular eligibility trace, forward model at Purkinje synapses, cerebellar perturbation learning, Marr–Albus–Ito, cerebellar Smith predictor.

## Wyniki negatywne i spory

- **Zależności dalekiego zasięgu:** przy równych parametrach SNN (także z uczonymi opóźnieniami) przegrywają z LSTM/TCN/SSM (PS-MNIST 68,98% vs 92–95%; binary adding T = 100 vs 2400) — Ma i in. 2025.
- **Pamięć bez bramek nie wystarcza:** zwykły LIF w RL z ukrytą prędkością: Pendulum-V −942 vs GRU −181 (GRSN); LIF bez adaptacji na sMNIST 60,9% (LSNN 2018). Spór: czy SNN „z bramkami" jest jeszcze SNN, czy GRU z binarnym wyjściem.
- **Uczciwe porównanie z LSTM:** He i in. 2020 — LSTM z dopasowaną stratą dorównuje SNN; przewaga SNN tylko przy rzadkich zdarzeniach i małej rozdzielczości czasowej.
- **SNN-RL jest niestabilne:** sieć docelowa w TD3 „destabilizuje" trening SNN (Proxy Target); SNN „critically depend" na BN (CaRe-BN); „sensitivity to hyperparameters" (S2Act). Vanilla LIF −10,54%, konwersja −21,11% względem TD3.
- **Lokalność kosztuje:** e-prop uczy wolniej niż BPTT; SuperSpike — trudne zadania wymagają symetrycznego sprzężenia; uczenie STDP na Loihi wymaga osobnego modułu konsolidacji, żeby przewidywać bez zakłócania uczenia (2205.00643).
- **Parytet tam, gdzie jest uczciwa kontrola:** SMA ≈ RMA; MAML-SNN ≈ MAML-CNN; model-based SNN ≈ niespikingowa sieć rekurencyjna.
- **Zdarzeniowość przy wolnym napędzie:** Vitale 2021 — przy opóźnieniu napędu 100–150 ms szybkość SNN niewykorzystana; przy małych prędkościach estymacja SNN gorsza niż CPU; Falanga 2019 — przewaga kamery zdarzeniowej tylko przy dużych prędkościach.
- **Uczenie na układzie:** SNN uczone na układzie mniej dokładne niż poza nim, a te gorsze od ANN (Ottati 2023, **[S]**).

## Niespójności i sprzeczności

- **Nagłówek a tabela (Proxy Target 2025):** abstrakt — „the first approach that enables SNNs with simple LIF neurons to surpass their ANN counterparts". Tabela: zysk +5,84% pochodzi głównie z InvertedDoublePendulum, gdzie ANN ma 7503 ± 3713 (co najmniej jedno ziarno się nie nauczyło), a SNN 9348 ± 1; na HalfCheetah (10103 vs 10857) i Hopper (3385 vs 3410) SNN jest gorsza, na Walker2d praktycznie równa. „Up to 32% higher performance" w abstrakcie to poprawa względem innych SNN, nie względem ANN.
- **Energia z założeń vs liczba operacji (Proxy Target):** SNN wykonuje 2× więcej operacji (144 000 SOP vs 71 014 MAC), a deklarowana ~25× niższa energia wynika wyłącznie z założonych kosztów 77 fJ/SOP vs 3,97 pJ/MAC. Sprzeczne z analizą 2409.08290 (próg aktywności ~5,7% wobec QNN) i z Ottati 2023 (efektywność porównywalna na zadaniach czasowych) oraz z jedynymi pomiarami (po doliczeniu mocy jałowej ~2–3×, notatki energetyczne).
- **Replikacja PopSAN:** oryginał (2020) — „ten sam poziom nagrody" co ANN; ponowne uruchomienie w Proxy Target (2025) — średnio −6,66% względem TD3 (np. Hopper 2772 ± 1263, Walker2d 3307 ± 1514 — duża wariancja).
- **LSNN 2018 — maksima vs średnie:** tekst zestawia LSNN 94,7% / 96,4% z LSTM 98,5% / 98,0% (maksima), a średnie LSTM to 79,8% ± 26,6 i 48,2% ± 39,9 — LSTM niestabilny w tych ustawieniach. TIMIT: LSNN 33,2% porównano ze **średnim** błędem ~40% z 200 przebiegów LSTM o różnych hiperparametrach, nie z najlepszym LSTM.
- **DeWolf 2020 — ten sam algorytm, różny wynik na różnym sprzęcie:** adaptacja na Loihi 26,7% błędu vs ta sama adaptacja na CPU 37,6% i GPU 36,2%. Skoro algorytm jest ten sam, różnica wynika z implementacji (częstotliwość/opóźnienie pętli, kwantyzacja; opóźnienie Loihi 3,08 ms vs GPU 4,38 ms), więc „przewaga Loihi" nie jest przewagą impulsów jako takich; w czytanym fragmencie autorzy tej różnicy nie rozkładają.
- **Ten sam mechanizm, różne liczby:** DCLS-Delays na PS-MNIST: 68,98% (Ma i in., ~90 tys. param., feedforward) vs DelRec 96,21% (0,16 mln, opóźnienia rekurencyjne) — wynik zależy od architektury i budżetu, więc „opóźnienia wystarczą" zależy od tego, gdzie się je umieści.
- **„Mniej parametrów" vs „mniej obliczeń" (2509.05356):** SNN chwalona za mniej parametrów, ale wykonuje 7 podkroków na krok sterowania; największa sieć bazowa ma błąd predykcji 18,587 (vs ~0,02 u pozostałych), więc była źle wytrenowana — porównanie „przy dużym rozmiarze" nie jest wiarygodne.
- **MAML SNN vs CNN:** parytet mimo nierównej informacji (CNN dostaje zdarzenia zsumowane do obrazu) — albo czas zdarzeń nie był potrzebny w tych zadaniach, albo SNN go nie wykorzystuje; praca tego nie rozstrzyga.
- **Vitale 2021:** „szybsze i lepsze sterowanie" vs własne dane — przy niskich prędkościach estymacja SNN gorsza, a z adaptacją RMSE SNN nieco większy niż CPU-PD.
- **Deklaracje energii bez pomiaru:** Yin 2021 („1–3 rzędy"), GRSN („~49%"), Proxy Target („~25×") — wszystkie z liczby operacji.

## Luki i kandydaci na tezy

Każdy test jest jednolinijkowy, tani (symulator projektu, CPU) i ma kontrolę „zwykła sieć tej samej wielkości i tego samego kosztu obliczeń na krok sterowania" (koszt = mnożenia na krok, z uwzględnieniem T podkroków SNN). Żadnego nie uruchamiałem.

1. **Rozbicie T31 na czynniki (opóźnienia / wolny stan / reguła lokalna / impulsy).**
   Rozumowanie: wszystkie mechanizmy przypisywane SNN istnieją też w zwykłych sieciach (TCN / historia akcji, uczone stałe czasowe, e-prop dla LSTM). Jedyna praca z równymi parametrami i szerokim przeglądem (Ma i in. 2025) pokazuje przewagę ANN; prace z parytetem (SMA, MAML) wskazują na meta-trening. Bez rozbicia czynnikowego T31 nie odróżni „impulsy pomagają" od „opóźnienia pomagają".
   Zapytania użyte: `spiking neural network reinforcement learning continuous control comparison equal parameters ANN 2025`; `spiking neural networks no advantage over ANN same architecture comparison critique temporal tasks`; `learnable synaptic delays spiking neural network 2025 recurrent delays`.
   Test: po zmianie opóźnienia aktuacji 40 → 90 ms zmierzyć epizody do odzyskania 90% zwrotu dla SNN (ALIF + uczone opóźnienia + e-prop) vs GRU o równych parametrach i mnożeniach na krok (a) bez, (b) z uczonymi tapami opóźnień na wejściu akcji, (c) z e-prop/diagonalnym RTRL — T31 obalona, jeśli GRU (b) lub (c) adaptuje się co najmniej tak szybko.

2. **T25: pamięć zanikająca ALIF nie wystarcza do zatrzaśnięcia kierunku dojazdu przy luzie.**
   Rozumowanie: ALIF trzyma informację przez ~τ_a (100–700 ms w literaturze), a kierunek dojazdu trzeba trzymać do następnego nawrotu (dowolnie długo); w RL z ukrytym stanem czysty LIF zawodzi (GRSN), a działające SNN dodają bramki.
   Zapytania użyte: `adaptive LIF spiking neurons partially observable reinforcement learning memory`; arXiv: LSNN 1803.09574.
   Test: staw z luzem w symulatorze, czasy postoju między nawrotami 0,2–5 s; błąd pozycjonowania LSNN (τ_a = 0,2 s i 2 s) vs GRU o równych parametrach i mnożeniach vs MLP z wejściem „znak ostatniej komendy" — teza potwierdzona, jeśli błąd LSNN rośnie z czasem postoju powyżej τ_a, a GRU nie.

3. **T1/T2/T27: opóźniony ślad kwalifikowalności (reguła móżdżkowa ~100–120 ms) przyspiesza adaptację przy opóźnieniu aktuacji — także bez impulsów.**
   Rozumowanie: w móżdżku okno plastyczności jest dopasowane do opóźnienia błędu (Suvrathan 2016; Raymond & Lisberger 1998); to własność reguły, nie impulsu; adaptacja on-chip (DeWolf, ramię na wózku) używa PES bez takiego przesunięcia.
   Zapytania użyte: `cerebellum eligibility trace climbing fiber delay rate model spike timing not required motor learning model`; Europe PMC `TITLE:"Timing rules for synaptic plasticity matched to behavioral function"`.
   Test: poprawka adaptacyjna LMS/FEL ze stałymi cechami RBF w zwykłej sieci i ta sama poprawka w SNN (PES, te same cechy i koszt), każda z jądrem śladu przesuniętym o d = opóźnienie aktuacji vs nieprzesuniętym — liczba prób do 90% redukcji błędu po zmianie masy/opóźnienia; teza obalona, jeśli przesunięcie nie skraca adaptacji w żadnej z sieci.

4. **T27/T28: szybka adaptacja wynika z meta-treningu rodziny uszkodzeń, nie z impulsów.**
   Rozumowanie: SMA ≈ RMA, MAML-SNN ≈ MAML-CNN, Hebbian meta-learning (notatki energetyczne) — wszystkie z meta-treningiem; brak pracy, w której SNN bez meta-treningu adaptuje się szybciej.
   Zapytania użyte: `online few-shot learning spiking neural network Loihi meta-learning surrogate gradient Stewart Neftci`; `spiking neural network robot adaptation after damage few trials plasticity 2025`; `Loihi on-chip learning robot arm adaptation 2024 online plasticity neuromorphic control`.
   Test: MAML (1–3 kroki wewnętrzne) na rodzinie uszkodzeń stawu (spadek wzmocnienia, dodany luz) dla SNN vs GRU o równych parametrach i mnożeniach, każda z meta-treningiem i bez — błąd po 1, 3, 10 próbach; teza potwierdzona, jeśli różnica „z vs bez meta-treningu" jest wielokrotnie większa niż różnica „SNN vs GRU".

5. **T1/T2: obliczenia zdarzeniowe nie poprawiają tłumienia pętli przy opóźnieniu serw rzędu dziesiątek ms.**
   Rozumowanie: Vitale 2021 — opóźnienie napędu 100–150 ms czyni szybkość SNN „niewykorzystaną"; Falanga 2019 — przewaga percepcji zdarzeniowej tylko przy dużych prędkościach; w SO-101 dominuje magistrala i serwo.
   Zapytania użyte: `event-driven neuromorphic closed-loop control latency Loihi drone horizon tracking Vitale PD controller`; `event camera quadrotor obstacle avoidance latency milliseconds Falanga Science Robotics`.
   Test: w symulatorze z opóźnieniem 40–90 ms porównać przeregulowanie i błąd śledzenia polityki MLP wywoływanej okresowo (50 Hz) vs zdarzeniowo (send-on-delta) vs SNN zdarzeniowej o tym samym koszcie — teza obalona, jeśli któraś wersja zdarzeniowa zmniejsza przeregulowanie bardziej niż rozrzut ziaren.

6. **T28: trening SNN-RL wymaga więcej prób z powodu niestabilności (więcej nieudanych ziaren).**
   Rozumowanie: Proxy Target, CaRe-BN, S2Act opisują niestabilność SNN w RL; PopSAN w replikacji ma wariancję ± 1263–1514; prace używają 3–5 ziaren.
   Zapytania użyte: `openreview spiking reinforcement learning reviewers energy estimate SOPs not measured fair comparison ANN baseline`; `reward-modulated STDP robot learning trials comparison deep reinforcement learning sample efficiency`.
   Test: TD3/SAC na zadaniu sięgania w symulatorze, 10 ziaren, aktor SNN (T = 5) vs aktor MLP o równej liczbie mnożeń na krok — odsetek ziaren poniżej progu i mediana epizodów do progu; teza obalona, jeśli SNN nie ma więcej nieudanych ziaren.

7. **Odporność na uszkodzenie neuronów (składnik T27) — niesprawdzona przy równej ANN.**
   Rozumowanie: twierdzenia o odporności SNN pochodzą z porównań SNN–SNN (PDLF, heterogeniczność) albo z deklaracji.
   Zapytania użyte: `spiking neural network robot adaptation after damage few trials plasticity 2025`.
   Test: po wytrenowaniu usunąć losowo 10/20/30% neuronów ukrytych w SNN i w GRU o równych parametrach i mnożeniach, zmierzyć spadek zwrotu i liczbę prób do odzyskania 90% przy douczaniu tą samą regułą — teza „SNN odporniejsze" obalona, jeśli krzywe się pokrywają.

Pozostałe luki bez kandydatów: pełne liczby Abadía 2021 (PDF autorski na digibug.ugr.es niedostępny tą drogą); krzywe Atari z e-prop (tylko wykresy); ablacja DCLS stałe vs uczone opóźnienia (tylko wykres); brak recenzji OpenReview prac SNN-RL.

---

### Wykaz źródeł i głębokość lektury (skrót)
- Pełny tekst filtrowany **[PT]**: LSNN 1803.09574; e-prop PMC7367848; DCLS 2306.17670; Proxy Target 2505.24161; GRSN 2404.15597.
- Pełny tekst, fragmenty **[PT-fragm.]**: DelRec 2509.24852; three-factor delays 2601.00668; Ma i in. 2502.09449; He i in. 2005.02183; Perez-Nieves PMC8490404; ramię na wózku PMC9559600; Vitale 2108.03694; SMA 2306.01906; MAML-SNN 2201.10777; model-based SNN 2509.05356.
- Streszczenia **[A]**: Neftci 1901.09948; SuperSpike 1705.11146; Yin 2103.12593; Ottati 2306.15749; PopSAN 2010.09635; CaRe-BN 2509.23791; S2Act 2603.15725; SPORE 2003.01431; EventProp-delays 2501.07331; Delays-SSM 2512.01906; delay RL w rozpoznawaniu akcji 2406.11778; Izhikevich 2006; Suvrathan 2016; forward model Purkinje 1701.07775; FireFly-P 2601.21222; PDLF 2308.12063; CBMC-V3 2511.04109; tenis stołowy 2604.04618; rapid learning 2408.15800; sekwencje na Loihi 2205.00643.
- Fragmenty z wyszukiwarki **[S]**: Abadía 2021; Falanga 2020 i 2019; Raymond & Lisberger 1998; perturbacje w móżdżku (bioRxiv 053785); SOEL 2020; PMC8055931.
- Z wcześniejszych notatek projektu: DeWolf 2020 (2007.10227), Paredes-Vallés (2303.08778), 2409.08290.
