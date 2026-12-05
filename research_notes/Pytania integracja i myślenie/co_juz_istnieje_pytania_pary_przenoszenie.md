# Co już istnieje? Polowanie na prior art dla pomysłów J1–J7 (stan na 2026-12-05)

> Zadanie: dla każdego pomysłu właściciela znaleźć publikację, która robi TO SAMO (albo jak najbliżej), sprawdzić ją w tekście samej pracy (abstrakt + metoda lub wyniki) i uczciwie ocenić. Skala: **ISTNIEJE** (praca robi to samo), **ISTNIEJE CZĘŚCIOWO** (robi główną część, brakuje wymienionych elementów), **NIE ZNALAZŁEM** (po wymienionych zapytaniach nic nie robi głównej części).
>
> Głębokość czytania: **[FT]** = przeczytany fragment pełnego tekstu (abstrakt + akapity metody/wyników, ok. 3–6 tys. znaków); **[ABS]** = tylko streszczenie; **[SN]** = tylko skrót z wyszukiwarki. Wcześniejsze notatki (pytania_i_projektowanie_eksperymentow.md, integracja_dwoch_ucznow.md, kilka_prob_i_przenoszenie.md, przyroda_integracja_zbiorowa.md) traktuję jako punkt wyjścia; tu dopisuję tylko to, co nowe lub bliższe.
>
> Plik zapisywany przyrostowo (po każdym pomyśle).

## J1. Drugi model uczy się, które pytania pomagają pierwszemu — i czy ta umiejętność pytania PRZENOSI SIĘ na nowy obszar lub nowego ucznia

**Pomysł w jednym zdaniu:** model-pytający (nauczyciel, generator zadań) uczy się, jakie pytania/zadania pomagają modelowi-rozwiązującemu (uczniowi) zrobić coś wartościowego, a nauczona umiejętność pytania działa potem także dla innego ucznia albo w innej dziedzinie.

**Werdykt: ISTNIEJE CZĘŚCIOWO.** Sama pętla „pytający uczony nagrodą za postęp ucznia” istnieje i jest dobrze opisana (R-Zero, AZR, SOAR, TSCL, asymmetric self-play, POET — patrz wcześniejsze notatki). Przeniesienie wyuczonego pytającego na NOWEGO ucznia (inna architektura, inna rodzina modeli) też jest pokazane — od 2018 r. Natomiast przeniesienie pytającego na naprawdę NOWĄ DZIEDZINĘ (np. matematyka → kod → biologia) i kryterium „uczeń wynalazł coś wartościowego” (zamiast „podniósł wynik na teście”) — nie znalazłem.

**Najbliższe prace (nowe względem wcześniejszych notatek):**

1. **Learning to Teach (L2T)** — Yang Fan, Fei Tian, Tao Qin, Xiang-Yang Li, Tie-Yan Liu, ICLR 2018, arXiv 1805.03643, https://arxiv.org/abs/1805.03643 — **[FT]** (abstrakt + opis ustawień eksperymentu + wyniki 5.2).
   - Co zrobili: model-nauczyciel (polityka uczona algorytmem REINFORCE — uczenie ze wzmocnieniem, gdzie nagrodą jest wynik ucznia) wybiera, które przykłady treningowe pokazać uczniowi (sieci MLP, ResNet, LSTM). To „pytający” w wąskim sensie: wybiera dane, nie tworzy nowych pytań.
   - Przeniesienie: dwa ustawienia testu — (a) nowy uczeń o tej samej architekturze na innej połowie danych; (b) nowy uczeń o INNEJ architekturze na INNYM zbiorze: nauczyciel wytrenowany z MLP na MNIST uczy ResNet na CIFAR-10; autorzy: „one can achieve a satisfactory performance on CIFAR-10 only using roughly half of the training data”. Warunek przeniesienia według autorów: taki sam opis stanu ucznia dla nauczyciela.
   - Czego brakuje względem J1: zadanie to wybór przykładów, nie układanie pytań; „inna dziedzina” to tylko inny zbiór obrazów (MNIST → CIFAR-10), nie inna dziedzina wiedzy; miarą jest szybkość osiągnięcia dokładności, nie „wynalazek”.

2. **Socratic-Zero: Bootstrapping Reasoning via Data-Free Agent Co-evolution** — arXiv 2509.24726 (2025), https://arxiv.org/abs/2509.24726 — **[FT]** (abstrakt + ustawienia + wyniki).
   - Co zrobili: trzy modele — Teacher (Qwen3-235B, stały), Solver (uczony DPO) i Generator (Qwen3-32B, uczony naśladować strategię nauczyciela ważoną wartością pytań dla ucznia). Pytania Generatora testowano na NOWYM uczniu z innej rodziny: DeepSeek-R1-Distill-Llama-8B dostrojony na 3000 wygenerowanych pytaniach osiąga 37,72% średnio, vs 37,13% (dane od Qwen3-235B), 37,63% (Claude-4.1-Opus), 36,62% (GPT-5). Sam Solver: +20,2 pkt na 7 testach matematycznych; na GLM4-9B +17,1 pkt.
   - Czego brakuje: dziedzina jedna (matematyka); różnice wobec silnych modeli są rzędu 0,1–1 pkt bez podanego rozrzutu; Generator uczy się głównie przez naśladowanie nauczyciela, nie wyłącznie z postępu ucznia.

3. **Learning to Pose Problems: Reasoning-Driven and Solver-Adaptive Data Synthesis** — arXiv 2511.09907 (2025), https://arxiv.org/abs/2511.09907 — **[FT]** (fragmenty wyników).
   - Co zrobili: generator zadań uczony z nagrodą od rozwiązującego; średni zysk +3,4% na 10 testach; generator trenowany na MATH przenosi się na inne „zbiory nasion” (GSM8K, DAPO) — dane nadal pomagają.
   - Czego brakuje: przeniesienie tylko między zbiorami zadań matematycznych; nie sprawdzono, czy wyuczony generator pomaga innemu, nowemu uczniowi niż ten, z którym się uczył (w wersji wizualnej ten sam model był generatorem i uczniem).

4. **Model-Based Meta Automatic Curriculum Learning (MM-ACL)** — Zifan Xu, Yulin Zhang, Shahaf S. Shperberg, Reuth Mirsky i in., CoLLAs 2023, PMLR v232, https://proceedings.mlr.press/v232/xu23a.html — **[ABS]**.
   - Co zrobili: „meta-nauczyciel” uczy się przewidywać, o ile poprawi się uczeń na jednym zadaniu, gdy ćwiczy inne, i na tej podstawie układa programy nauki dla NOWYCH zadań docelowych z tej samej rodziny (grid-world, nawigacja wizualna); lepsza wydajność próbkowa niż inne metody.
   - Czego brakuje: przeniesienie w obrębie jednej rodziny zadań; bez liczb w streszczeniu.

5. Już znane z wcześniejszych notatek (dla kompletności): Meta-ACL (Portelas i in. 2020, nauczyciel przenosi doświadczenie na nowych uczniów o innym ciele), Visual Curiosity (przeniesienie pytającego na nowy system wzrokowy: AUC 0,59 vs 0,33 losowo), RLT (nauczyciel 7B uczony nagrodą za zrozumienie ucznia, użyty dla innych i większych uczniów). Narvekar & Stone (ICML 2020, „curriculum policy” uogólniająca się na niewidziane zadania docelowe) — znam tylko ze skrótu wyszukiwarki **[SN]**.

**Czego nadal nikt nie zrobił:** nikt nie pokazał, że pytający wyuczony z jednym uczniem w jednej DZIEDZINIE (np. matematyka) zadaje lepsze niż losowe/heurystyczne pytania nowemu uczniowi w innej dziedzinie (np. kod, fizyka), z miarą „uczeń znalazł coś nowego i wartościowego”, a nie wynikiem na stałym teście.

## J2. Uczeń (rozwiązujący) sam uczy się, jakie sygnały wysłać pytającemu, ZANIM ten zapyta

**Pomysł w jednym zdaniu:** rozwiązujący nie czeka biernie, aż pytający go zmierzy, tylko uczy się wysyłać pytającemu własne komunikaty (o czym nie wie, co mu się prawie udaje, gdzie jest niepewny), a treść tych komunikatów jest wyuczona tak, by pytający zadawał potem lepsze pytania.

**Werdykt: NIE ZNALAZŁEM** (pracy, która robi główną część: wyuczony komunikat ucznia do GENERATORA PYTAŃ/PROGRAMU NAUKI, z treścią ponad „pomóż mi”, oceniany po tym, czy poprawia pytania). Znalazłem trzy kawałki, każdy robi inną część — żaden nie łączy ich w jedno.

**Najbliższe prace:**

1. **Socratic Students: Teaching Language Models to Learn by Asking Questions** — arXiv 2512.13102 (2025, wersje do 2026), https://arxiv.org/abs/2512.13102 — **[FT]** (abstrakt + opis protokołu + wyniki).
   - Co zrobili: model-uczeń rozwiązuje zadanie (GSM8K, HumanEval) i może zadawać pytania silniejszemu modelowi-nauczycielowi, który daje wskazówki, ale nigdy odpowiedzi. Uczeń uczy się TREŚCI pytań (metoda ODQS: kilka kandydatów pytania, każdy sprawdzony po wyniku Pass@k ucznia, potem DPO — uczenie z par „lepsze/gorsze”). Wynik: Pass@5 do +54,7% (matematyka) i +22,9% (kod); ten sam wynik o 3 tury szybciej.
   - Co pasuje do J2: komunikat idzie od ucznia do nauczyciela, ma treść (nie tylko „pomóż”) i jest wyuczony po skutku.
   - Czego brakuje: nauczyciel jest STAŁY (nie uczy się z komunikatów i nie układa programu nauki — tylko odpowiada); komunikat dotyczy bieżącego zadania, a nie tego, czego uczeń nie wie ogólnie; brak sygnału „zanim zapytają” — to klasyczne proszenie o pomoc z treścią.

2. **MAGELLAN: Metacognitive predictions of learning progress guide autotelic LLM agents in large goal spaces** — Loris Gaven, Thomas Carta, Clément Romac, Cédric Colas, Sylvain Lamprier, Olivier Sigaud, Pierre-Yves Oudeyer; ICML 2025 (PMLR 267), arXiv 2502.07709, https://arxiv.org/abs/2502.07709 — **[ABS]** + skrót wyszukiwarki o mechanizmie.
   - Co zrobili: agent-LLM uczy się przewidywać WŁASNE kompetencje i postęp w nauce dla setek celów (także nowych, z podobieństwa znaczeń); te przewidywania trafiają do selektora celów, który wybiera cele proporcjonalnie do przewidywanego postępu. Tylko z MAGELLAN agent opanowuje całą dużą, zmieniającą się przestrzeń celów (Little-Zoo).
   - Co pasuje do J2: wyuczony „raport ucznia o sobie” zasila układanie programu nauki.
   - Czego brakuje: odbiorca raportu nie jest uczącym się pytającym (to prosta reguła „wybieraj cel o największym postępie”); raport jest uczony, by był TRAFNY, a nie by pomagał pytającemu; uczeń i „pytający” to jeden system.

3. **LeCTR** (Omidshafiei i in. 2019, arXiv 1805.07830 — już w notatkach) i **Kolb i in.** (arXiv 1912.05525) — uczeń uczy się, KIEDY poprosić o radę (1 bit). **Emergent Communication in a Multi-Modal, Multi-Step Referential Game** (Evtimova, Drozdov, Kiela, Cho; ICLR 2018, arXiv 1705.10369) — **[ABS]**: wymiana wiadomości w OBIE strony między nadawcą i odbiorcą, długość rozmowy rośnie z trudnością — ale to gra w rozpoznawanie obiektu, nie para nauczyciel–uczeń z programem nauki.
4. Uczenie nauczyciela z BIERNEJ informacji zwrotnej ucznia (nie wyuczony komunikat): **Learning to Teach with Student Feedback / Interactive Knowledge Distillation** (Liu, Sun, Qiu, Huang; arXiv 2109.04641) **[SN]**, MetaDistil („BERT Learns to Teach”, arXiv 2106.04570) **[SN]**, Montessori-Instruct, L2T (J1) — nauczyciel odczytuje wynik/gradient ucznia; uczeń niczego nie „mówi”.

**Zapytania (WebSearch, dosłownie):** „bidirectional emergent communication teacher student agents student learns to send messages to teacher curriculum reinforcement learning”; „"Learning to Teach with Student Feedback" knowledge distillation teacher updated with student feedback”; „MAGELLAN metacognitive predictions of learning progress guide autotelic LLM agents goal curriculum”; „self-play LLM solver generates natural language feedback to the proposer about its weaknesses, proposer conditions next questions on solver's report”; „student language model learns to ask the teacher model questions to improve its own learning, reinforcement learning, student-initiated interaction 2025”; „machine teaching where the learner communicates its state or uncertainty to the teacher, learned learner-to-teacher message improves teaching, two-way cooperative teaching neural agents”. Plus zapytania z wcześniejszej notatki (pytania_i_projektowanie_eksperymentow.md, Pytanie 4).

**Czego nadal nikt nie zrobił:** nikt nie uczy ucznia wysyłać UCZĄCEMU SIĘ pytającemu wiadomości o własnym stanie (z nagrodą za to, że następne pytania pytającego bardziej mu pomagają) i nie sprawdza tego przeciw kontrolom: kanał przecięty, kanał z szumem, kanał z ręczną heurystyką (np. lista błędów).

## J3. Para z wyuczoną współpracą zachowuje się jak jeden rozwijający się umysł — test: czy bije JEDEN model tej samej łącznej wielkości i obliczeń (z kontrolą „kanał przecięty” i „wiadomości-placebo”)

**Pomysł w jednym zdaniu:** jeśli dwa współpracujące modele naprawdę tworzą „jeden umysł”, to para powinna wygrać z pojedynczym modelem o tej samej sumie parametrów i tym samym budżecie obliczeń, a przewaga powinna zniknąć po przecięciu kanału albo po podmianie wiadomości na bezsensowne.

**Werdykt: NIE ZNALAZŁEM** pracy z parą pytający–rozwiązujący (albo nauczyciel–uczeń), w której byłaby kontrola „jeden model o tej samej łącznej wielkości i tym samym compute”, a tym bardziej z kontrolami „kanał przecięty” i „placebo”. Znalazłem natomiast nowe, mocne wyniki w sąsiednim ustawieniu (wiele agentów LLM bez wyuczonej współpracy, równy budżet tokenów), które idą PRZECIW przewadze pary, oraz jedno wprost przyznanie autorów, że tej kontroli nie zrobili.

**Najbliższe prace:**

1. **Single-Agent LLMs Outperform Multi-Agent Systems on Multi-Hop Reasoning Under Equal Thinking Token Budgets** — Tran, Kiela; arXiv 2604.02460 (2026), https://arxiv.org/abs/2604.02460 — **[ABS]**.
   - Co zrobili: porównanie jednego agenta z kilkoma układami wielu agentów przy RÓWNYM budżecie tokenów rozumowania, trzy rodziny modeli (Qwen3, DeepSeek-R1-Distill-Llama, Gemini 2.5). Wynik: jeden agent „consistently match or outperform” układy wieloagentowe; wiele zgłaszanych zysków to „unaccounted computation and context effects”. Argument teoretyczny: nierówność przetwarzania danych (każde przekazanie wiadomości może tylko gubić informację). Przewidywanie: wiele agentów zyskuje dopiero, gdy pojedynczy gorzej korzysta z kontekstu albo gdy wydaje się więcej obliczeń.
   - Czego brakuje względem J3: modele nie UCZĄ SIĘ współpracy (to te same zamrożone modele w różnych rolach); kontrola dotyczy tokenów, nie łącznej liczby parametrów; brak przecięcia kanału i placebo.

2. **Goldilocks RL: Tuning Task Difficulty to Escape Sparse Rewards for Reasoning** — arXiv 2602.14868 (2026), https://arxiv.org/abs/2602.14868 — **[FT]** (abstrakt + fragment ograniczeń).
   - Co zrobili: osobna sieć-„Selector” (0,6B) uczy się przewidywać, które pytania są dla modelu (do 7B) „w sam raz”; do 78% mniej kroków optymalizacji niż zwykłe GRPO.
   - Ważne dla J3: autorzy sami piszą, że trzeba dopiero ustalić, „whether curriculum gains persist after all Selector costs are included” — czyli pełnej kontroli kosztu drugiego modelu nie ma.

3. Z wcześniejszych notatek (bez zmian): **Tool-R0** (osobne wagi > wspólne o 17,42 pp, ale osobne = 2× parametrów), **SOAR** (4× compute dla samego ucznia daje tylko +2,8% pass@32 — kontrola compute ucznia, nie łącznej wielkości), **PACE 2026** i prace o debacie (po wyrównaniu budżetu zysk z wielu agentów zwykle znika). **PasoDoble** (arXiv 2511.11881) i **SQLM** — w skrótach wyszukiwarki brak kontroli równej wielkości **[SN]**.

**Zapytania (WebSearch, dosłownie):** „two-model proposer solver versus single model with same total parameters and compute matched baseline ablation self-play reasoning”; „multi-agent LLM system versus single larger model equal parameter count equal FLOPs controlled comparison communication ablation random messages”; „teacher student curriculum reinforcement learning baseline "same number of parameters" single agent compute-matched control teacher network overhead”. Plus zapytania z integracja_dwoch_ucznow.md (L4) i pytania_i_projektowanie_eksperymentow.md (Pytanie 7).

**Czego nadal nikt nie zrobił:** nikt nie wytrenował pary pytający–rozwiązujący i jednocześnie jednego modelu o tej samej sumie parametrów i tym samym łącznym budżecie obliczeń (trening + wnioskowanie), z dodatkowymi warunkami „kanał przecięty” i „wiadomości zastąpione szumem/przetasowane”. Najnowsze dane z układów wieloagentowych przewidują raczej wynik negatywny — to też wartościowe do sprawdzenia.

## J4. Przyrodnicze warunki „dwóch w jedno” (wspólny los: selekcja i kopiowanie CAŁYCH par; wąskie gardło rozmnażania; nieodwracalna wzajemna zależność) zastosowane do dwóch UCZĄCYCH SIĘ modeli

**Pomysł w jednym zdaniu:** zamiast samej wspólnej funkcji straty, dać parze uczących się modeli „wspólny los” jak w przyrodzie — w populacji par wybierać i kopiować całe pary, zaczynać nowe pary z jednej „komórki” (wąskie gardło) i doprowadzić do zależności, której nie da się odwrócić — i sprawdzić, czy wtedy para staje się jednym „indywiduum”.

**Werdykt: NIE ZNALAZŁEM** (eksperymentu, w którym dwa modele uczące się w trakcie życia są poddane warunkom przejścia w indywidualność i porównane z samą wspólną stratą, z miarą wzajemnej zależności). Istnieją natomiast trzy częściowe kawałki: (a) ewolucja sieci neuronowych robotów w zespołach przy selekcji na poziomie zespołu i klonalnych zespołach (bez uczenia w ciągu życia), (b) uczący się agenci RL z selekcją grupową JEDNEGO modułu, (c) kopiowanie całych par uczących się sieci jako narzędzie strojenia (bez badania integracji).

**Najbliższe prace:**

1. **Genetic Team Composition and Level of Selection in the Evolution of Cooperation** — Markus Waibel, Laurent Keller, Dario Floreano; IEEE Transactions on Evolutionary Computation 2009, https://infoscience.epfl.ch/record/111745 — **[SN]** (pełny tekst zablokowany przez proxy; opis z wyszukiwarki).
   - Co zrobili: zespoły robotów ze sterownikami w postaci sieci neuronowych, ewoluowane w czterech warunkach: zespoły jednorodne genetycznie (klony — odpowiednik „wąskiego gardła”) lub różnorodne × selekcja na poziomie osobnika lub CAŁEGO ZESPOŁU (odpowiednik „wspólnego losu”). Wynik: najlepsza kombinacja zależy od tego, ile kosztownej współpracy wymaga zadanie; gdy współpraca jest kosztowna (altruistyczna), wygrywają zespoły klonalne z selekcją zespołową.
   - Co pasuje do J4: dokładnie dwa z trzech warunków przyrodniczych (wspólny los przez selekcję całej grupy; klonalność) przetestowane na sieciach neuronowych z kontrolami.
   - Czego brakuje: sieci nie UCZĄ SIĘ w trakcie życia (tylko ewolucja wag); członkowie zespołu są zwykle identyczni (brak podziału ról pytający/rozwiązujący); brak warunku „nieodwracalnej zależności” i brak porównania z „wspólną stratą” uczoną gradientem.

2. **Evolving Intrinsic Motivations for Altruistic Behavior** — Jane X. Wang, Edward Hughes, Chrisantha Fernando, Wojciech M. Czarnecki, Edgar A. Duéñez-Guzmán, Joel Z. Leibo; AAMAS 2019, arXiv 1811.05931, https://arxiv.org/abs/1811.05931 — **[FT]** (abstrakt + opis metody).
   - Co zrobili: agenci uczący się RL (szybka skala czasu) mają dwa moduły: sieć polityki i sieć nagrody wewnętrznej. Na wolnej skali (ewolucja) polityki są wybierane według WŁASNEGO wyniku, a wspólna sieć nagrody — według SUMY wyników całej grupy 5 graczy („shared reward network evolution”, inspirowane selekcją wielopoziomową); porównanie z „assortative matchmaking” (dobieranie współpracujących ze współpracującymi) i z samym PBT. Wynik: współpraca w dylematach społecznych (Cleanup, Harvest) lepsza niż w kontrolach.
   - Co pasuje do J4: uczące się sieci + selekcja na poziomie grupy jako źródło współpracy.
   - Czego brakuje: na poziomie grupy wybierany jest tylko jeden wspólny moduł, a nie cała para/grupa; brak wąskiego gardła i nieodwracalnej zależności; celem jest altruizm w dylemacie, nie „jeden umysł”.

3. **Population Based Training of Neural Networks** — Max Jaderberg i in. (DeepMind), arXiv 1711.09846 (2017), https://arxiv.org/abs/1711.09846 — **[FT]** (sekcja 4.3 o GAN).
   - Co zrobili: populacja 45 GAN-ów (każdy = para generator + dyskryminator uczonych razem); co pewien czas słabsze pary są zastępowane kopiami lepszych: „all parameters – the hyperparameters, weights of the generator, and weights of the discriminator – are copied”. Wynik: Inception score 6,80 vs 6,39 najlepszej linii bazowej.
   - Co pasuje do J4: to dosłownie „selekcja i kopiowanie całych par uczących się modeli” w trakcie uczenia.
   - Czego brakuje: to narzędzie strojenia hiperparametrów; nikt nie porównał kopiowania całych par z kopiowaniem modułów osobno ani nie mierzył, czy pary stają się od siebie zależne (np. spadek wyniku po zamianie partnera).

4. **Emergent Collective Reproduction via Evolving Neuronal Flocks (VitaNova)** — arXiv 2409.13254 (ALIFE 2024), https://arxiv.org/abs/2409.13254 — **[ABS]**: agenci z sieciami neuronowymi (ewoluowanymi) tworzą stada, które zaczynają się rozmnażać jako całość — symulacja przejścia w indywidualność, ale bez uczenia w ciągu życia i bez par z podziałem ról.
5. **Design for an Individual: Connectionist Approaches to the Evolutionary Transitions in Individuality** — Watson, Levin, Buckley; Frontiers in Ecology and Evolution 2022, https://doi.org/10.3389/fevo.2022.823588 — **[SN]**: praca teoretyczna (hipoteza „warunki przejścia = warunki uczenia funkcji nierozkładalnych”), bez eksperymentu — zgodnie z wcześniejszą notatką.

**Zapytania (WebSearch, dosłownie):** „Waibel Keller Floreano genetic team composition level of selection evolution of cooperation neural controllers robots”; „evolutionary transition in individuality simulation neural network agents pairs become one unit group selection artificial life learning agents”; „"Evolving intrinsic motivations for altruistic behavior" Wang Hughes Leibo shared reward network multi-level selection assortative matchmaking”; „symbiogenesis merging two neural networks into one individual evolutionary algorithm mutual dependence irreversible "major transitions" deep learning agents experiment”; „Watson Mills Buckley simulation evolutionary transitions individuality "social niche construction" OR "symbiotic" neural network learning model experiment pairs”. Europe PMC: „floreano keller emergence communication robots”.

**Czego nadal nikt nie zrobił:** nikt nie wziął populacji PAR uczących się modeli (np. pytający + rozwiązujący) i nie porównał „wspólna strata” vs „wspólna strata + selekcja i kopiowanie całych par” vs „+ start nowej pary z jednego rodzica” vs „+ nieodwracalne usunięcie zdolności, którą dostarcza partner”, mierząc wynik ORAZ zależność (spadek po zamianie partnera). Elementy techniczne już istnieją (PBT kopiuje całe pary GAN), więc taki eksperyment jest tani.

## J5. Liczba prób na nowe zadanie = to, czego uczeń jeszcze o nim nie wie; więc próby do kryterium rosną z odległością zadania

**Pomysł w jednym zdaniu:** uczeń, który opanował jedno zadanie na 100%, potrzebuje na zadanie podobne tylko tyle prób, ile wynosi brakująca mu wiedza; jeśli to prawda, wykres „próby do kryterium” od „jawnej miary odległości zadań” powinien rosnąć.

**Werdykt: ISTNIEJE CZĘŚCIOWO.** Taki wykres i taka teoria istnieją w uczeniu nadzorowanym sieci głębokich (klasyfikacja obrazów): czas douczania do progu straty rośnie z jawnie zdefiniowaną odległością zadań, a odległość jest zdefiniowana właśnie jako „ilość informacji, którą sieć musi dopisać”. Brakuje wersji z kilkoma próbami, z robotem/sterowaniem i z rodziną zadań o stopniowanej odległości od zadania opanowanego na 100%.

**Najbliższe prace:**

1. **Dynamics and Reachability of Learning Tasks** — Alessandro Achille, Glen Mbeng, Stefano Soatto; arXiv 1810.02440 (2018/2019), https://arxiv.org/abs/1810.02440 — **[FT]** (abstrakt, wstęp, sekcje 7.1–7.2, podpisy rycin).
   - Co zrobili: teoria — prawdopodobieństwo przejścia od rozwiązania zadania A do rozwiązania B rozkłada się na część „statyczną” (odległość informacyjna) i „dynamiczną” (łatwość przejścia ścieżką); wynika z tego, że „the expected time of convergence scales with the difference in complexities between tasks”. Eksperyment 7.2: macierz 8 zbiorów (CIFAR-10, CIFAR-100, MNIST, Fashion-MNIST, odwrócone Fashion, litery, podzbiory „natural/artificial”), ResNet-18: dla każdej pary „zadanie źródłowe → docelowe” liczba epok douczania do progu straty oraz wyliczona odległość („reachability”). Ryc. 2 (prawa): wykres rozrzutu „liczba kroków do zbieżności” vs „task complexity distance”. Obserwacje: podobne zadania są blisko; łatwiej przejść od zadania złożonego do prostszego pokrewnego niż odwrotnie (odległość jest NIESYMETRYCZNA); niektóre przejścia w ogóle nie dochodzą do progu.
   - Co pasuje do J5: dokładnie oś Y = koszt do kryterium, oś X = jawna miara odległości zdefiniowana jako brakująca informacja.
   - Czego brakuje: to tysiące kroków SGD, nie „garść prób”; zadania to zbiory obrazów, nie warianty czynności ruchowej; zadanie źródłowe nie jest „opanowane na 100%” w sensie zachowania; brak robotyki i uczenia ze wzmocnieniem. Współczynnika korelacji nie odczytałem (tylko opis ryciny).

2. **An Information-Geometric Distance on the Space of Tasks** — Yansong Gao, Pratik Chaudhari; ICML 2021, arXiv 2011.00613, https://arxiv.org/abs/2011.00613 — **[FT]** (abstrakt + wstęp).
   - Co zrobili: „coupled transfer distance” — długość najkrótszej ścieżki wag przy płynnym przekształcaniu zadania źródłowego w docelowe; „correlates strongly with the difficulty of fine-tuning” na zbiorach obrazów.
   - Ważna uwaga z tej pracy: „Task distances in the literature often depend upon quantities such as the number of epochs of finetuning to reach a certain accuracy” — czyli w części literatury odległość zadań jest DEFINIOWANA przez liczbę epok do kryterium. Dla J5 to pułapka: taki wykres byłby tautologią. Test J5 musi mieć miarę odległości niezależną od kosztu uczenia.
   - Czego brakuje: jak wyżej (nadzorowana klasyfikacja obrazów, brak „kilku prób”).

3. **Task similarity measures for transfer in reinforcement learning task libraries** — Carroll, Seppi; IJCNN 2005, https://scholarsarchive.byu.edu/facpub/1007 — **[SN]**: w RL zaproponowano miary podobieństwa zadań, m.in. dT oparte na „transfer time”, oraz miary z polityk, wartości Q i nagród; wniosek: żadna miara nie jest najlepsza dla wszystkich metod przeniesienia. Znów: miara oparta na czasie przeniesienia jest okrężna względem J5.
4. Z wcześniejszych notatek (kilka_prob_i_przenoszenie.md): Lee, Goldt, Saxe 2021 (podobieństwo zadań w ustawieniu nauczyciel–uczeń: zapominanie i przeniesienie zależą od podobieństwa NIEMONOTONICZNIE — najgorzej przy pośrednim), Krakauer 2000 (u ludzi przeniesienie rotacji wzrokowo-ruchowej maleje z kątem) — nadal bez odpowiednika robotycznego „próby do kryterium vs odległość”.

**Zapytania (WebSearch, dosłownie):** „task distance predicts number of fine-tuning steps or samples needed to transfer, plot transfer cost versus task distance, Achille information complexity of learning tasks distance”; „reinforcement learning robot adaptation episodes to criterion increase with task dissimilarity, sample complexity of transfer as function of task similarity measured empirically”; „Carroll Seppi 2005 task similarity measures transfer reinforcement learning task libraries transfer time correlation; Ammar 2014 automated measure of MDP similarity jumpstart”.

**Czego nadal nikt nie zrobił:** nie znalazłem pracy w robotyce/sterowaniu, która bierze ucznia opanowanego na 100% na jednym zadaniu, tworzy rodzinę zadań o stopniowanej, NIEZALEŻNIE zdefiniowanej odległości (np. kąt rotacji, długość ogniwa) i rysuje liczbę prób do kryterium (w skali kilku–kilkudziesięciu prób) od tej odległości — ani takiej, która sprawdza, czy koszt odpowiada „brakującej informacji”.

## J6. Dwóch uczniów na tym samym 100% na jednym zadaniu przenosi się różnie — zależnie od tego, JAK tam doszli

**Pomysł w jednym zdaniu:** ustalić ten sam wynik na zadaniu źródłowym, a różnić drogę (zapamiętana sekwencja vs model ciała i zadania; naśladowanie vs RL vs uczenie z modelem świata) i zmierzyć liczbę prób do kryterium na podobnych nowych zadaniach.

**Werdykt: ISTNIEJE CZĘŚCIOWO.** Istnieje ustandaryzowany protokół w RL, który robi dokładnie rdzeń J6 dla JEDNEJ pary dróg: najpierw agent uczy się zadania A do zbieżności (polityka ≈ optymalna), potem zadanie zmienia się lokalnie (B), i mierzy się, jak szybko agent przestawia się na B — porównując metody z modelem świata i bez niego (LoCA). Brakuje: porównania naśladowanie vs RL przy wyrównanym wyniku na zadaniu źródłowym, rodziny wielu podobnych nowych zadań i miary w liczbie prób do kryterium (LoCA mierzy „żal” — skumulowaną stratę).

**Najbliższe prace:**

1. **The LoCA Regret: A Consistent Metric to Evaluate Model-Based Behavior in Reinforcement Learning** — Harm van Seijen, Hadi Nekoei, Evan Racah, Sarath Chandar; NeurIPS 2020, arXiv 2007.03158, https://arxiv.org/abs/2007.03158 — **[FT]** (abstrakt + sekcja 3.1–3.2).
   - Co zrobili: dwa zadania z tą samą dynamiką i lokalnie inną nagrodą (nagroda w T1: 4 w A, 1 w B; w T2: 2 w obu). Faza 1: agent jest trenowany na A, „until all of its internal representations have converged” (czyli ten sam, prawie optymalny wynik źródłowy). Faza 2: agent widzi tylko lokalną zmianę. Faza 3: mierzy się, jak szybko polityka przechodzi z πA na πB („LoCA regret”). Wzorowane na testach neuronaukowych odróżniających zachowanie „z modelem” od „nawykowego”. Wynik: metoda z dokładnym modelem i planowaniem ma zerowy żal, nawet jeśli uczyła się modelu wolno; metoda bez modelu (Sarsa(λ)) — duży żal niezależnie od jakości reprezentacji; MuZero (Mountain Car) pokazuje słabe zachowanie „z modelem”.
   - Co pasuje do J6: wyrównany (zbieżny) wynik na zadaniu źródłowym + różna droga uczenia + szybkość przystosowania do podobnego, innego zadania.
   - Czego brakuje: tylko jedna zmiana zadania (lokalna nagroda), nie rodzina zadań o różnej odległości; brak drogi „naśladowanie”; małe środowiska (siatka, Mountain Car); miarą jest skumulowany żal, nie liczba prób do kryterium.

2. **Towards Evaluating Adaptivity of Model-Based Reinforcement Learning Methods** — Yi Wan, Ali Rahimi-Kalahroudi, Janarthanan Rajendran, Ida Momennejad, Sarath Chandar, Harm van Seijen; ICML 2022, arXiv 2204.11464, https://arxiv.org/abs/2204.11464 — **[ABS]**.
   - Co zrobili: poprawiony protokół LoCA; znane metody z modelem świata (PlaNet, DreamerV2) słabo przystosowują się do lokalnych zmian — mimo że „mają model”; zmodyfikowana liniowa Dyna przystosowuje się dobrze. Wniosek ważny dla J6: sama nazwa drogi („model-based”) nie gwarantuje szybkiego przeniesienia — liczy się, czy wiedza jest naprawdę użyta w planowaniu.

3. **Posterior Behavioral Cloning: Pretraining BC Policies for Efficient RL Finetuning** — Andrew Wagenmaker, Perry Dong, Raymond Tsao, Chelsea Finn; arXiv 2512.16911 (2025), https://arxiv.org/abs/2512.16911 — **[ABS]**.
   - Co zrobili: dwie drogi naśladowania (zwykłe BC — dopasowanie akcji demonstratora — vs PostBC — model rozkładu zachowań demonstratora) przy wyniku po pretreningu „no worse” niż BC; PostBC daje skuteczniejsze douczanie RL (teoria: zwykłe BC może nie pokrywać akcji demonstratora).
   - Czego brakuje: douczanie dotyczy zwykle tego samego zadania/wdrożenia, nie rodziny nowych podobnych zadań; brak porównania z drogą RL lub „modelem ciała”.

4. Z wcześniejszych notatek: Chu i in. 2025 (SFT vs RL, poza rozkładem: SFT −79,5 pp, RL +11 pp), Liu i in. 2025 (VLA: RL +42,6% poza rozkładem przy porównywalnym wyniku w rozkładzie), McCoy 2020 i D'Amour 2020 (ten sam wynik, różne uogólnienie między ziarnami) — wszystkie mierzą wynik od razu (zero prób), nie liczbę prób do kryterium.

**Zapytania (WebSearch, dosłownie):** „policies with equal success on training task but trained by behavior cloning versus reinforcement learning, compare number of fine-tuning episodes to adapt to a new related task”; arXiv API: id 2007.03158, 2204.11464, 2512.16911. Plus zapytania z kilka_prob_i_przenoszenie.md (L3).

**Czego nadal nikt nie zrobił:** nie znalazłem pracy, która doprowadza ucznia trzema drogami (naśladowanie, RL, model ciała/świata) do TEGO SAMEGO 100% na jednym zadaniu ruchowym i mierzy liczbę prób do kryterium na kilku podobnych zadaniach o rosnącej odległości, z rozrzutem między ziarnami jako punktem odniesienia.

## J7. Sieci impulsowe (SNN) dla UCZENIA, nie dla energii: uczone opóźnienia synaptyczne na opóźnienie wykonania ruchu; neurony adaptacyjne jako pamięć ukrytego stanu; lokalne reguły uczenia do szybkiej adaptacji po uszkodzeniu — każde porównane ze zwykłą siecią o tym samym rozmiarze i koszcie

**Pomysł w jednym zdaniu:** sprawdzić, czy trzy cechy sieci impulsowych (sieci, w których neurony wysyłają krótkie impulsy w czasie, jak w mózgu) dają przewagę w sterowaniu i adaptacji, gdy kontrolą jest zwykła sieć o równej liczbie parametrów i obliczeń.

**Werdykt: NIE ZNALAZŁEM** pracy, która robi którąkolwiek z trzech rzeczy w sterowaniu/adaptacji Z kontrolą „zwykła sieć o równym rozmiarze i compute”. Potwierdza to wniosek osobnego wątku (sieci_impulsowe_poza_energia.md). Dopisuję tylko to, co sprawdziłem dodatkowo.

**Najbliższe prace według mechanizmu:**

1. **Uczone opóźnienia a opóźnienie wykonania ruchu** — brak pracy. Uczone opóźnienia (DCLS, Hammouamri i in., ICLR 2024; DelRec 2025; reguły trójczynnikowe 2026) testowano na zadaniach rozpoznawania sekwencji (mowa), nie na sterowaniu z opóźnionym napędem (szczegóły w osobnej notatce).

2. **Neurony z pamięcią jako pamięć ukrytego stanu w sterowaniu:**
   - **GRSN: Gated Recurrent Spiking Neurons for POMDPs and MARL** — Qin i in., AAAI 2025, arXiv 2404.15597 — **[FT] w osobnej notatce**: zadania z ukrytą prędkością lub pozycją (CartPole, Pendulum); kontrolą jest zwykła sieć rekurencyjna GRU i MLP (np. Pendulum-V: GRU −181,3, GRSN −189,4, zwykły LIF −942,4). Czego brakuje: równość parametrów i obliczeń nie jest raportowana; pamięć pochodzi z BRAMEK dodanych do neuronu (mechanizm GRU), a nie z adaptacji progu.
   - **Spiking Neural Networks for Continuous Control via End-to-End Model-Based Learning** — arXiv 2509.05356 (2025) — **[FT-fragm.] w osobnej notatce**: usunięcie neuronów adaptacyjnych (ALIF) pogarsza sterowanie ramieniem — ale porównanie jest wewnątrz SNN, nie ze zwykłą siecią.

3. **Lokalne reguły uczenia do szybkiej adaptacji po uszkodzeniu:**
   - **SpikePropamine: Differentiable Plasticity in Spiking Neural Networks** — Samuel Schmidgall, Julia Ashkanazy, Wallace Lawson, Joe Hays; Frontiers in Neurorobotics 2021, arXiv 2106.02681, https://arxiv.org/abs/2106.02681 — **[FT]** (abstrakt + opis eksperymentów).
     - Co zrobili: gradientem uczą jednocześnie stałych wag i parametrów reguł plastyczności (BCM, Oja, wersje z neuromodulacją) w SNN; zadanie skojarzeń z szumem (stała SNN zawodzi, plastyczna rozwiązuje) i chód Half-Cheetah z nowymi warunkami (szum akcji ±30%, robot przewrócony) — „near-minimal degradation”.
     - Czego brakuje: kontrolą jest SNN BEZ plastyczności, nie zwykła sieć; „nowe warunki” to szum, nie uszkodzenie nogi; brak liczby prób do odzyskania sprawności.
   - **Synaptic Motor Adaptation (SMA)** — Schmidgall, Hays, arXiv 2306.01906 (2023) — **[FT-fragm.] w osobnej notatce**: reguła trójczynnikowa w SNN czworonoga, wynik „similar” do metod RMA (zwykłe sieci) — parytet, bez kontroli równego compute i bez uszkodzeń.
   - Najbliższy NIEIMPULSOWY odpowiednik: **Bio-Inspired Plastic Neural Networks for Zero-Shot Out-of-Distribution Generalization in Complex Animal-Inspired Robots** — Binggwong Leung, Worasuchad Haomachai, Joachim Winther Pedersen, Sebastian Risi, Poramate Manoonpong; arXiv 2503.12406 (2025), https://arxiv.org/abs/2503.12406 — **[ABS]** (+ skrót wyszukiwarki o kontrolach). Zwykła sieć z regułą Hebba (lokalna zmiana wag w trakcie działania) na prawdziwych robotach 18-DOF i 16-DOF; przenosi się z symulacji na robota bez douczania i radzi sobie z nierównym terenem i USZKODZENIEM (1–2 nogi); według skrótu wyszukiwarki porównana z siecią bez plastyczności i z LSTM. To pokazuje, że „lokalna reguła → odporność na uszkodzenie” da się uzyskać BEZ impulsów — więc kontrola „zwykła sieć z tą samą regułą lokalną” jest dla J7 konieczna.

**Zapytania (WebSearch, dosłownie):** „SpikePropamine OR "Meta-SpikePropamine" differentiable neuromodulated plasticity spiking neural network robot damage adaptation compared with non-spiking network”; „spiking actor network partially observable continuous control velocities removed adaptive threshold neurons versus LSTM equal number of parameters”; „spiking neural network robot recovers after leg damage online local plasticity rule faster than equivalent artificial neural network same size comparison”. Plus wszystkie zapytania osobnego wątku (sieci_impulsowe_poza_energia.md).

**Czego nadal nikt nie zrobił:** nikt nie porównał SNN z uczonymi opóźnieniami / neuronami adaptacyjnymi / lokalną regułą z ZWYKŁĄ siecią o tej samej liczbie parametrów i obliczeń (i z tą samą informacją: historią akcji, tą samą regułą lokalną) na zadaniu sterowania z opóźnieniem napędu, ukrytym stanem fizycznym lub uszkodzeniem, mierząc liczbę prób do odzyskania sprawności.

## Tabela podsumowująca J1–J7

| Pomysł | Werdykt | Najbliższa praca (głębokość) | Co w niej jest | Czego brakuje do „to samo” |
|---|---|---|---|---|
| J1. Pytający uczy się, co pomaga uczniowi, i to się PRZENOSI | ISTNIEJE CZĘŚCIOWO | Learning to Teach, ICLR 2018 [FT]; Socratic-Zero 2025 [FT] | Nauczyciel z MLP/MNIST uczy ResNet na CIFAR-10 (~połowa danych); generator pytań pomaga nowemu uczniowi z innej rodziny (37,72%) | Przeniesienie do innej DZIEDZINY wiedzy; miara „wynalazku”, nie wyniku na teście |
| J2. Uczeń sam wysyła pytającemu wyuczone sygnały | NIE ZNALAZŁEM | Socratic Students 2025 [FT]; MAGELLAN, ICML 2025 [ABS]; LeCTR | Uczeń uczy się TREŚCI pytań do stałego nauczyciela (Pass@5 do +54,7%); agent uczy się przewidywać własny postęp dla prostego selektora celów | Odbiorca uczący się (generator pytań); nagroda za lepsze przyszłe pytania; kontrole kanału |
| J3. Para > jeden model tej samej wielkości i compute (+ kanał przecięty, placebo) | NIE ZNALAZŁEM | Tran & Kiela 2026 [ABS]; Goldilocks 2026 [FT]; Tool-R0, SOAR | Przy równym budżecie tokenów jeden agent ≥ wielu; autorzy Goldilocks: nie wiadomo, czy zysk przetrwa po doliczeniu kosztu selektora | Para z WYUCZONĄ współpracą; równa suma parametrów; kanał przecięty; placebo |
| J4. Warunki przyrody (wspólny los, wąskie gardło, nieodwracalna zależność) dla dwóch uczących się modeli | NIE ZNALAZŁEM | Waibel, Keller, Floreano 2009 [SN]; Wang i in. AAMAS 2019 [FT]; PBT 2017 [FT] | Ewolucja sieci robotów: klonalne zespoły × selekcja zespołowa; RL + selekcja grupowa modułu nagrody; PBT kopiuje całe pary GAN | Uczenie w trakcie życia + kopiowanie całych par jako zmienna eksperymentalna; wąskie gardło; miara zależności po zamianie partnera |
| J5. Próby do kryterium rosną z odległością zadania | ISTNIEJE CZĘŚCIOWO | Achille, Mbeng, Soatto 2018 [FT]; Gao & Chaudhari, ICML 2021 [FT] | Epoki douczania do progu straty vs jawna, niesymetryczna odległość zadań (8 zbiorów obrazów, ResNet-18) | Garść prób; robot/sterowanie; rodzina zadań o stopniowanej odległości od zadania opanowanego na 100%; miara odległości niezależna od kosztu |
| J6. Ten sam wynik, różna droga → różna liczba prób na podobnych zadaniach | ISTNIEJE CZĘŚCIOWO | LoCA regret, NeurIPS 2020 [FT]; Wan i in., ICML 2022 [ABS]; PostBC 2025 [ABS] | Trening do zbieżności na A, lokalna zmiana na B, szybkość przestawienia: z modelem świata vs bez (Sarsa, MuZero, PlaNet, DreamerV2) | Droga „naśladowanie”; wiele podobnych zadań o różnej odległości; liczba prób do kryterium |
| J7. SNN dla uczenia (opóźnienia, neurony adaptacyjne, reguły lokalne) vs zwykła sieć równego rozmiaru | NIE ZNALAZŁEM | GRSN, AAAI 2025; SpikePropamine 2021 [FT]; Leung i in. 2025 (bez impulsów) [ABS] | POMDP: GRSN ≈ GRU; plastyczna SNN vs nieplastyczna SNN; zwykła sieć z regułą Hebba radzi sobie z uszkodzeniem nóg na prawdziwym robocie | Kontrola zwykłej sieci o równym rozmiarze i compute (z tą samą regułą/informacją); opóźnienie napędu; próby do odzyskania sprawności |

## Uwagi o metodzie i ograniczeniach tej rundy
- Pełnych tekstów nie udało się pobrać dla: Waibel i in. 2009 (infoscience.epfl.ch — połączenie odrzucone przez proxy; nie ponawiałem); Floreano i in. 2007 „Evolutionary conditions for the emergence of communication in robots” (Current Biology) — nie znalazłem rekordu w Europe PMC, więc w tekście jej NIE cytuję jako zweryfikowanej.
- Liczby podaję tylko z przeczytanych fragmentów; tam, gdzie widziałem tylko streszczenie lub skrót wyszukiwarki, zaznaczam to w nawiasie.
- „NIE ZNALAZŁEM” oznacza wynik negatywny po wymienionych zapytaniach (plus zapytaniach z wcześniejszych notatek), a nie dowód, że takiej pracy nie ma.
- Najważniejsze NOWE ustalenia względem wcześniejszych notatek: (1) J1 — przeniesienie pytającego na nowego ucznia jest pokazane od 2018 r. (L2T), więc nowością może być tylko przeniesienie między dziedzinami; (2) J5 — wykres „koszt douczania vs jawna odległość zadań” istnieje w uczeniu nadzorowanym (Achille i in.), więc nowość J5 leży w „garści prób”, sterowaniu i niezależnej mierze odległości; (3) J6 — protokół LoCA jest gotowym wzorcem eksperymentu (trening do zbieżności → lokalna zmiana → szybkość przestawienia); (4) J4 — PBT już kopiuje całe pary uczących się sieci, więc eksperyment J4 jest technicznie prosty; (5) J3 — nowe dane z 2026 r. przy równym budżecie przemawiają raczej PRZECIW przewadze pary.
