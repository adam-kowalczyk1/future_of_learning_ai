# Algorytmy „ciekawości” (motywacji wewnętrznej) i ich zmierzone efekty — rejestr dla E9

*Ukończone 2026-12-09. Stan wiedzy: grudzień 2026. Etykiety: [PEŁNY] = czytany pełny tekst (HTML arXiv/ar5iv), właściwa sekcja lub tabela; [ABS] = tylko streszczenie (export.arxiv.org API); [SNIPPET] = fragment z wyszukiwarki; [STARSZE] = wynik sprzed 2022. [WNIOSEK] = moje rozumowanie, nie twierdzenie źródła.*

*Nie powtarzam tego, co już jest w `research_notes/Sędzia w uczeniu robota/uczenie_bez_sedziego.md` (HER, Disagreement 67%/17%/1% na Sawyerze — tu tylko wyjaśnienie, skąd 1%; ALAN; Skew-Fit; Plan2Explore z abstraktu — tu liczby z tabeli).*

**Słowniczek (raz):** *motywacja wewnętrzna* — nagroda liczona przez samego robota, nie przez sędziego; *model w przód* (forward model) — przewiduje skutek akcji: (stan, akcja) → następny stan; *model odwrotny* — (stan, pożądany skutek) → akcja; *zespół modeli* (ensemble) — kilka modeli w przód uczonych z różnych losowych startów; *niezgoda* (disagreement) — rozrzut ich przewidywań; *niepewność epistemiczna* — z braku danych (maleje z danymi); *aleatoryczna* — szum świata (nie maleje); *postęp uczenia* (learning progress, LP) — o ile spada błąd modelu w danym rejonie w czasie; *pseudo-licznik* — przybliżona liczba odwiedzin stanu z modelu gęstości; *empowerment* — ile wpływu (informacji) akcje mają na przyszłe stany; *pokrycie* (coverage) — jaka część przestrzeni została odwiedzona.

---
## 1. Ciekawość z błędu przewidywania, RND, niezgoda zespołu, Plan2Explore, VIME, liczniki, empowerment — zyski wobec eksploracji losowej i „telewizor z szumem”

### Takeaway
Wszystkie te sygnały dają **pokrycie i dane**, a mierzone zyski są ogromne tylko tam, gdzie losowa eksploracja prawie nic nie znajduje (Montezuma: 2 → 15 pokoi; Cheetah Run zero-shot: 0,78 → 784). Na szum odporna jest w teorii niezgoda zespołu (model uczy się średniej, rozrzut maleje), ale **tylko dla szumu „stacjonarnego”**: przy szumie, którego zespół nie zbiega do jednej średniej, niezgoda wypadła *gorzej niż losowo* (0,76× losowego w γ-Progress). Na stole z jednym klockiem i ruchem bez szumu wizyjnego (pozycja klocka z kamery) niezgoda jest dobrym, tanim wyborem; zysk wobec losowych pchnięć należy oczekiwać jako zysk w **liczbie pchnięć „z kontaktem”** i w **błędzie modelu w przód**, nie automatycznie w sukcesie na celach.

### Cited Findings
**ICM — Pathak i in. 2017 [STARSZE] [PEŁNY]** (błąd przewidywania modelu w przód w przestrzeni cech uczonych modelem odwrotnym)
- VizDoom, wariant „very sparse”: A3C bez ciekawości i wariant przewidujący piksele **nigdy nie dochodzą do celu**, ICM osiąga „perfect score” w części losowych przebiegów (sekcja 4.1; liczba odsetka zgubiona w wersji HTML — w PDF jest; NIE ZWERYFIKOWAŁEM wartości) — [arXiv 1705.05363](https://arxiv.org/abs/1705.05363)
- Bez żadnej nagrody w Mario agent przechodzi **> 30% poziomu 1**; zatrzymuje się na dziurze w 38% poziomu, która wymaga konkretnej sekwencji **15–20 naciśnięć** — ciekawość nie przeskakuje „wąskich gardeł” wymagających długiej precyzyjnej sekwencji — [1705.05363](https://arxiv.org/abs/1705.05363)
- Odporność na szum **niezależny od agenta**: 40% obrazu zastąpione białym szumem — ICM „succeeds most of the times”, model pikselowy się gubi (Fig. 6). To szum, na który agent nie wpływa; cechy z modelu odwrotnego go ignorują — [1705.05363](https://arxiv.org/abs/1705.05363)

**Large-scale curiosity — Burda i in. 2018 [STARSZE] [PEŁNY]**
- 54 środowiska bez nagrody zewnętrznej; „surprisingly good” zgodność ciekawości z punktacją gier; losowe cechy wystarczają w wielu grach, cechy uczone lepiej uogólniają — [1808.04355](https://arxiv.org/abs/1808.04355)
- Dosłowny „telewizor z szumem”: labirynt Unity + telewizor przełączany akcją agenta → „the presence of the TV **drastically slows down learning**”, choć przy bardzo długim biegu agenci „sometimes” wracają do nagrody (Fig. 6) — [1808.04355](https://arxiv.org/abs/1808.04355)

**RND — Burda i in. 2018 [STARSZE] [PEŁNY]** (błąd sieci przewidującej wyjście stałej, losowej sieci — miara nowości stanu, nie dynamiki)
- Tabela 1 (średni wynik końcowy, polityka RNN): Montezuma **RND 8 152 vs PPO 2 497 vs „Dynamics” (ciekawość z modelu dynamiki) 400**; Venture 1 859 / 0 / 1 712; Private Eye 8 666 / 105 / 33; Pitfall −3 / 0 / 0; Gravitar 3 906 / 3 426 / 3 371; Solaris 3 282 / 3 387 / 3 246 — [1810.12894](https://arxiv.org/abs/1810.12894)
- Dłuższy bieg: 1024 środowiska równoległe → średnio **10 070**; jeden przebieg odwiedził wszystkie **24 pokoje** — [1810.12894](https://arxiv.org/abs/1810.12894)
- RND jest odporne na szum dynamiki z założenia (przewiduje funkcję deterministyczną stanu), ale autorzy sami opisują porażkę: przy „sticky actions” agent **oscyluje między dwoma pokojami**, bo nie da się przewidzieć, czy krok przekroczy granicę — „manifestation of the noisy TV problem”; podobnie w Private Eye i Pitfall (sekcja 3.x) — [1810.12894](https://arxiv.org/abs/1810.12894)
- Autorzy RND rozkładają błąd przewidywania na 4 źródła: (1) mało danych (pożądane), (2) stochastyczność celu (→ noisy TV), (3) brak informacji w klasie modeli, (4) nieudana optymalizacja; tylko (1) powinno być nagrodą; jako rozwiązanie (2)–(3) wskazują **mierzenie poprawy modelu** (Schmidhuber 1991, Oudeyer 2007) — sekcja 2.2.1 — [1810.12894](https://arxiv.org/abs/1810.12894)

**Pseudo-liczniki — Bellemare i in. 2016 [STARSZE] [PEŁNY]**
- Montezuma: po 50 mln klatek agent z bonusem widział **15 pokoi, agent bez bonusu 2**; średni wynik 2 461 (50 mln) → **3 439** (100 mln); 24 pokoje na poziomie 1 — [1606.01868](https://arxiv.org/abs/1606.01868)
- Bez domieszki zwrotu Monte-Carlo agent z bonusem „explores significantly more”, ale wynik szybko się psuje (sieć nie utrzymuje funkcji wartości) — eksploracja ≠ wykonanie — [1606.01868](https://arxiv.org/abs/1606.01868)

**Disagreement — Pathak, Gandhi, Gupta 2019 [STARSZE] [PEŁNY]**
- Zespół **5 modeli** w przód; na prawdziwym robocie przewidywanie w cechach ResNet-18 wstępnie uczonego na ImageNet (sekcja 3) — [1906.04161](https://arxiv.org/abs/1906.04161)
- Dlaczego odporna na szum (sekcja 2.2): przy losowym następnym stanie każdy model uczy się **średniej**, więc rozrzut zespołu maleje; błąd przewidywania wobec konkretnych losowych stanów **pozostaje wysoki** → agent z błędem przewidywania „forever curious”. Potwierdzone: Noisy MNIST, Unity z telewizorem (bez telewizora obie metody podobnie, z telewizorem niezgoda lepsza), Atari ze „sticky actions” — [1906.04161](https://arxiv.org/abs/1906.04161)
- **Skąd 1% na Sawyerze** (sekcja 4.3 B1–B2): porównanie robota zmienia naraz **dwie rzeczy** — sygnał (niezgoda vs błąd przewidywania) **i optymalizator** (różniczkowanie przez model vs REINFORCE). Już w symulacji MuJoCo z jednym obiektem wersja różniczkowalna uczyła się „order of magnitude faster than REINFORCE”. Autorzy **nie podają przyczyny** zapaści do 1% („it seems that REINFORCE-based curiosity policy just collapses”) — NIE ZNALAZŁEM wyjaśnienia w tekście. Ewaluacja: checkpoint po 700 interakcjach, 80 kroków, 3 obiekty testowe, reset co 10 kroków; obiekty wymieniane ręcznie co 100 interakcji — [1906.04161](https://arxiv.org/abs/1906.04161)

**Plan2Explore — Sekar i in. 2020 [STARSZE] [PEŁNY]** (planowanie w modelu świata ku *przyszłej* niezgodzie zespołu; potem zero-shot: nagroda zadania podstawiona w modelu)
- Tabela 1, zero-shot po 3,5 mln kroków bez nagrody (kolejność: Plan2Explore / ciekawość ICM-owa / losowo / MAX / „Retrospective” / Dreamer z nagrodą = wyrocznia): Cheetah Run **784 / 496 / 0,78 / 0,76 / 9,1 / 889**; Hopper Hop **433 / 390 / 12 / 17 / 41 / 337**; Pendulum Swingup **793 / 57 / 17 / 749 / 1,4 / 829**; Cartpole Swingup Sparse **603 / 325 / 95 / 9 / 181 / 790**; Reacher Easy **531 / 416 / 229 / 242 / 231 / 544**; Acrobot Swingup 280 / 220 / 107 / 64 / 111 / 408 — [2005.05960](https://arxiv.org/abs/2005.05960)
- Tylko symulacja DM Control, wejście obrazowe — [2005.05960](https://arxiv.org/abs/2005.05960)

**MAX — Shyam i in. 2019 [STARSZE] [PEŁNY częściowo]** (zespół modeli w przód; planowanie, by zaobserwować to, w czym modele się nie zgadzają; dywergencja Jensena-Rényi)
- W łańcuchu z losowo zamienionymi akcjami: „at least an **order of magnitude** more efficient than strong baselines”; ma osobny test „stochastic trap” (Fig. 1d); w Ant Maze metody aktywne (MAX, TVAX) eksplorują szybciej niż reaktywne (bonus liczony po fakcie) — [1810.12162](https://arxiv.org/abs/1810.12162)

**γ-Progress — Kim i in. 2020 (ICML) [STARSZE] [PEŁNY]** — ważny kontrprzykład dla niezgody
- Tabela 1 (stosunek końcowej jakości modelu świata do polityki losowej; >1 = lepiej niż losowo): świat „mieszany” — γ-Progress **7,83**, δ-Progress 2,2, RND 1,25, **Disagreement 0,62**, Adversarial (błąd przewidywania) 0,62; świat „z szumem” — 13,79 / 2,46 / 0,85 / **0,76** / 0,59 — [2007.07853](https://arxiv.org/abs/2007.07853)
- Tabela 2 (tryby porażki na 8 zachowaniach): fiksacja na szumie — **Disagreement 7/8**, RND 4/8, Adversarial 8/8, γ-Progress 0/8; „obojętność” (nuda, brak zainteresowania czymkolwiek) — δ-Progress 7/8, Random 8/8. Wyjaśnienie autorów: dla ich zachowań-szumów „a world model ensemble **does not collectively converge to a single mean prediction**”, więc niezgoda uznaje szum za bardzo ciekawy — [2007.07853](https://arxiv.org/abs/2007.07853)

**CEE-US — Sancaktar, Blaes, Martius 2022 (NeurIPS) [PEŁNY częściowo]** — najbliższy odpowiednik E9 w symulacji
- Zespół grafowych sieci (GNN; węzeł = obiekt), niezgoda = ślad macierzy kowariancji przewidywań; planowanie ku niezgodzie (iCEM); potem **zero-shot** zadania przez planowanie w nauczonym modelu: popychanie, układanie, przewracanie, pick&place, rzut — [2206.11403](https://arxiv.org/abs/2206.11403)
- Construction, zadanie „przesuń wszystkie obiekty do celu”: po **100 iteracjach** swobodnej zabawy CEE-US **70%** sukcesu, ten sam algorytm z płaskim MLP zamiast GNN **8%**; po 250 iteracjach oba równe; **45 iteracji = 1 h** interakcji, więc wynik w Construction to ok. **6,5 h** zabawy od zera — [2206.11403](https://arxiv.org/abs/2206.11403)
- Wniosek autorów: struktura modelu (obiektowa) decyduje o **szybkości**, nie o pułapie — [2206.11403](https://arxiv.org/abs/2206.11403)

**VIME — Houthooft i in. 2016 [STARSZE] [ABS]**: zysk informacyjny o dynamice w bayesowskiej sieci; „significantly better” niż heurystyki (ε-greedy, szum Gaussa) w ciągłym sterowaniu z rzadką nagrodą; liczb z tabel nie odczytałem (HTML niedostępny) — [1605.09674](https://arxiv.org/abs/1605.09674)

**AMA — Mavor-Parker i in. 2022 [ABS]**: osobne przewidywanie średniej i wariancji następnego stanu; nagroda obniżana tam, gdzie wariancja aleatoryczna wysoka; omija „action-dependent stochastic traps”, które unieruchamiają zwykłą ciekawość — [2102.04399](https://arxiv.org/abs/2102.04399)

**URLB — Laskin i in. 2021 [PEŁNY częściowo]**: porównanie 8 metod bez nagrody (ICM, Disagreement, RND = „wiedzowe”; APT, ProtoRL = „danych”; SMM, DIAYN, APS = „kompetencji”) na DM Control; wniosek: „make progress but are not able to solve URLB” — [2110.15191](https://arxiv.org/abs/2110.15191)

**Empowerment** — NIE ZNALAZŁEM (w tym przebiegu) pracy z liczbowym porównaniem empowerment wobec eksploracji losowej na manipulacji stołowej; nie czytałem Mohamed & Rezende 2015 ani nowszych. Zostawiam jako lukę.

### Inferences
- [WNIOSEK] Zysk ciekawości w Disagreement 2019 (67% vs 17%) był zyskiem w **częstości kontaktu**, bo losowe akcje w przestrzeni bezwzględnej rzadko trafiały w obiekt. W E9, jeśli pchnięcie jest parametryzowane **względem klocka** (punkt startu przy klocku), kontakt jest prawie pewny i ta przewaga znika z definicji; zostaje tylko przewaga w wyborze *rzadkich skutków* (obrót, duże przesunięcie, krawędź stołu). Spodziewam się więc **małego** zysku w pchnięciach do kryterium, a wyraźniejszego w błędzie modelu w przód na rzadkich skutkach.
- [WNIOSEK] Odporność niezgody na szum zależy od tego, czy członkowie zespołu zbiegają do tej samej średniej. Przy małej liczbie danych i szumie zależnym od miejsca (np. poślizg przy krawędzi, klocek „kołyszący się” na rogu) mogą nie zbiec — wtedy niezgoda zachowuje się jak błąd przewidywania (γ-Progress: 7/8 fiksacji na szumie). Rozwiązanie z literatury: zespół probabilistyczny (każdy model przewiduje średnią i wariancję, nagroda = rozrzut średnich, wariancja aleatoryczna odjęta — AMA) albo bramka postępu uczenia (RND §2.2.1, γ-Progress).
- [WNIOSEK] Zapaść do 1% na Sawyerze nie dowodzi, że błąd przewidywania „nie działa na robocie” — porównanie myli sygnał z optymalizatorem (REINFORCE vs gradient przez model). W E9 polityka nie jest potrzebna: przy jednym kroku (jedno pchnięcie) można wprost ocenić niezgodę dla setek kandydatów i wziąć najlepszego — to omija problem REINFORCE całkowicie.

### Gaps
- Dokładne liczby VIME (tabele) i AMA — HTML niedostępny/nieczytany; tylko [ABS].
- Brak liczbowego porównania empowerment na manipulacji.
- Rozmiar zespołu w CEE-US — w odczytanym tekście symbol bez wartości (NIE ZNALAZŁEM liczby).

---
## 2. Ciekawość z postępu uczenia (IAC/R-IAC, SAGG-RIAC, IMGEP, MAGELLAN, ALP-GMM, TSCL) wobec błędu przewidywania i losowych celów

### Takeaway
„Wybieraj to, w czym najszybciej się poprawiasz” wygrywa z losowym wyborem celów **wyraźnie, gdy duża część przestrzeni jest nieosiągalna** (ALP-GMM 14,9% vs RIAC 8,6% przy przewadze zadań niewykonalnych; γ-Progress 7,8–13,8× lepszy model świata niż polityka losowa, gdy niezgoda i RND wypadają *poniżej* losowej). Największy pojedynczy zysk w IMGEP daje jednak nie sam postęp, lecz **eksploracja w przestrzeni skutków/celów z podziałem na obiekty** (Magnet Tool: losowe akcje 0%, płaskie losowe cele 11%, modułowe losowe cele 36%, modułowe z postępem 61%, ręczny program 67%). Postęp uczenia jest jedynym z badanych sygnałów, który sam wykrywa rejony nieosiągalne i z nich rezygnuje.

### Cited Findings
**SAGG-RIAC — Baranes & Oudeyer 2013 [STARSZE] [ABS]**
- Wybór celów maksymalizujący **postęp kompetencji** „statistically significantly more efficient than selecting tasks randomly” i niż „standard active motor babbling”; „exploration in the task space can be a lot faster than exploration in the actuator space” (ramię redundantne, czworonóg, wędka); architektura „discovers which parts of its task space it can learn to reach and which part it cannot” — [1301.4862](https://arxiv.org/abs/1301.4862)

**IMGEP / AMB — Forestier, Portelas, Mollard, Oudeyer 2017 (JMLR 2022) [STARSZE wersja 2017; PEŁNY]**
- Tabela 1, eksploracja = % odwiedzonych komórek siatki w przestrzeni skutków (mediana; warunki: Rdm = losowe parametry ruchu, SGS = zawsze jeden cel wybrany przez inżyniera, Flat = losowe cele w jednej płaskiej przestrzeni, RMB = losowy wybór przestrzeni-obiektu, **AMB = wybór przestrzeni-obiektu wg postępu uczenia**, FC = ręczny program od łatwych do trudnych):
  - Symulacja 2D, Magnet Tool: **0 / 0 / 11 / 36 / 61 / 67**
  - Minecraft, Pickaxe: 6 / 7 / 15 / 35 / 45 / 51; Blocks: 3 / 3 / 11 / 77 / 84 / 100; Cart (liczba różnych skutków): 0 / 0 / 0 / 162 / 360 / 787
  - **Prawdziwy robot** (Torso + joysticki + zabawka), lewy joystick: 4,7 / 3,3 / 0,1 / 18 / 22 / 26; prawy: 0,9 / 0,4 / 0 / 11 / 18 / 17; Ergo: 0,3 / 0,1 / 0 / 1,5 / 1,7 / 1,7 — [1708.02190](https://arxiv.org/abs/1708.02190)
- Robot: 6–23 przebiegów na warunek; środowisko „high-dimensional and noisy”, z rozpraszaczami (sekcja 4.3.1) — [1708.02190](https://arxiv.org/abs/1708.02190)

**ALP-GMM — Portelas i in. 2019 (CoRL) [STARSZE] [PEŁNY]** (nauczyciel losuje parametry środowiska tam, gdzie *bezwzględny* postęp ucznia jest największy; mieszanina Gaussów)
- Stump Tracks, krótkie roboty (większość przestrzeni niewykonalna), % opanowanych torów po 20 mln kroków: **ALP-GMM 14,9%**, Covar-GMM 10,6%, RIAC 8,6%; wszystkie nauczyciele z postępem „significantly superior to Random (p<0,001)” — [1910.07224](https://arxiv.org/abs/1910.07224)
- Domyślne roboty: ALP-GMM **80%** vs ręczny program (Oracle) **68%** na końcu (p<0,02); Oracle lepszy na początku, bo zna „nisze postępu” — [1910.07224](https://arxiv.org/abs/1910.07224)
- Hexagon Tracks (wysokowymiarowo, z wymiarami nieistotnymi): 32 ziarna (25 dla Random), 80 mln kroków; tylko Oracle i ALP-GMM zawsze kończą z dodatnim wynikiem — [1910.07224](https://arxiv.org/abs/1910.07224)

**TSCL — Matiisen i in. 2017 [STARSZE] [ABS]**: nauczyciel wybiera podzadania o największym nachyleniu krzywej uczenia (i te, gdzie wynik spada — zapominanie); labirynt Minecraft „could not be solved at all” bez programu, a z programem nauka „an order of magnitude faster than uniform sampling of subtasks” — [1707.00183](https://arxiv.org/abs/1707.00183)

**γ-Progress — Kim i in. 2020 [STARSZE] [PEŁNY]** — postęp uczenia vs błąd przewidywania / RND / niezgoda — liczby w sekcji 1 (7,83× i 13,79× losowej vs 0,62× i 0,76× dla niezgody); δ-Progress (postęp liczony między modelem bieżącym a sprzed δ kroków) był „obojętny” w 7/8 zachowań — zbyt słaby sygnał; geometryczna mieszanka dawnych modeli rozwiązała oba tryby porażki — [2007.07853](https://arxiv.org/abs/2007.07853)

**MAGELLAN — 2025 (autorzy z grupy Flowers/Oudeyera wg pamięci, nie sprawdzone) [PEŁNY częściowo]** (agent LLM sam przewiduje swoją kompetencję i postęp na celach opisanych językiem)
- Agent: **Flan-T5 248 M** dostrajany RL (SAC-GLAM); środowisko tekstowe Little-Zoo z dużą przestrzenią celów (w tym niemożliwych); 8 ziaren; ewaluacja na 64 celach na kategorię — [2502.07709](https://arxiv.org/abs/2502.07709)
- „MAGELLAN is the **only method without expert-defined grouping** to obtain an SR of at least **90% in all categories**”; wariant z eksperckim podziałem celów (EK-Online-ALP) uczy się **szybciej**, bo losuje grupy i łatwo odrzuca cele niemożliwe — [2502.07709](https://arxiv.org/abs/2502.07709)

**OMNI — Zhang i in. 2023 [PEŁNY częściowo]** — porównanie postępu z losowym wyborem zadań (Crafter, 100 mln kroków, 10 ziaren): losowo **4 zadania** opanowane (3 „ciekawe”), średni sukces 0,030; postęp uczenia **55 zadań** (9 ciekawych), średni sukces 0,42; różnice istotne (p<1e-3) — [2306.01711](https://arxiv.org/abs/2306.01711)

**Interleaved multitask + LP — 2025 [ABS]**: przełączanie zadań przewidywania skutków (symulowany manipulator) wg postępu uczenia i „energii” sieci — lepsza średnia dokładność niż losowe przeplatanie i nauka po kolei; bez liczb w streszczeniu — [2504.00707](https://arxiv.org/abs/2504.00707)

### Inferences
- [WNIOSEK] W E9 „przestrzeń celów” (x, y, θ klocka) jest mała, ciągła i jedna (jeden obiekt) — główny zysk IMGEP (modułowość po obiektach) nie wystąpi. Zostaje zysk SAGG-RIAC: **losowanie celów w przestrzeni skutków zamiast losowania parametrów pchnięcia** — losowe pchnięcia dają skutki skupione wokół małych przesunięć; cele losowane równomiernie po stole wymuszają skutki rzadkie.
- [WNIOSEK] Postęp uczenia ma przewagę dokładnie tam, gdzie E9 ma ryzyko: rejony nieosiągalne (klocek poza zasięgiem ramienia, przy krawędzi, obroty > możliwe jednym pchnięciem). Ale postęp potrzebuje **wielu prób na rejon**, zanim jego oszacowanie jest wiarygodne — przy budżecie 250–2000 pchnięć i siatce np. 4×4×4 = 64 rejonów to tylko 4–30 pchnięć na rejon. Stąd sugestia: postęp jako **bramka** (wyłącz rejon, gdzie błąd nie spada po k próbach), a nie jako jedyny sygnał.
- [WNIOSEK] Uwaga metodologiczna: kompetencja w IMGEP/SAGG-RIAC to odległość osiągniętego skutku od **samodzielnie wybranego** celu, liczona z własnej kamery. To nie jest zewnętrzna etykieta sukcesu, ale jest tym samym pomiarem, którym E9 ocenia sukces. Jeśli E9 dopuszcza go do wyboru celów, trzeba to zapisać w prerejestracji jako odstępstwo od „bez sędziego” (sędzia poziomu 1, geometryczny).

### Gaps
- Pełny tekst IAC/R-IAC (Oudeyer, Kaplan, Hafner 2007, IEEE TEC) i Forestier JMLR 2022 (wersja czasopismowa) — nie czytane; liczby z wersji arXiv 2017.
- Liczba „Random” w ALP-GMM (Stump Tracks) — w tekście tylko p-wartość, liczba na wykresie; NIE ZNALAZŁEM w tekście.
- Bezpośredniego porównania „postęp uczenia vs niezgoda zespołu” na **pchaniu klocka** NIE ZNALAZŁEM.

---
## 3. Generowanie celów i ciekawość prowadzona przez LLM/VLM (OMNI, ELLM, OMNI-EPIC, MAGELLAN, SENSEI, IVE, TacEx)

### Takeaway
LLM/VLM dodaje **filtr „ciekawości po ludzku”** w ogromnych, dyskretnych przestrzeniach zadań, gdzie większość zadań jest nudna lub niemożliwa (OMNI: AI2-THOR 13 zadań vs mniej dla LP i losowego; IVE: 4,1–7,8× większa entropia odwiedzonych stanów niż RL). Koszt: dziesiątki godzin GPU na przebieg i zapytania do dużego modelu; zysk znika, gdy przestrzeń celów jest mała i geometryczna — jak w E9.

### Cited Findings
- **OMNI [PEŁNY częściowo]**: w AI2-THOR (kuchnia), gdy model językowy w trybie zero-shot proponuje nowe zadania, agent opanowuje **13 (CI 11–17)** zadań i „significantly outperforms both Uniform sampling and the LP baseline” (p<1e-3, Fig. 5); koszt przebiegu: ok. **33 h (Crafter) i 60 h (BabyAI)** na GPU A10 24 GB z 30 vCPU — [2306.01711](https://arxiv.org/abs/2306.01711)
- **ELLM — Du i in. 2023 [ABS]**: nagroda za osiąganie celów zaproponowanych przez LLM na podstawie opisu stanu; Crafter i Housekeep; „better coverage of common-sense behaviors” i „usually match or improve” wyniki na zadaniach docelowych — zastrzeżenie autorów: „usually”, nie zawsze — [2302.06692](https://arxiv.org/abs/2302.06692)
- **OMNI-EPIC — 2024 [ABS]**: model językowy pisze **kod** nowych środowisk i funkcji nagrody („learnable and interesting”); wynik opisowy („explosive creativity”), bez liczbowego porównania w streszczeniu — [2405.15568](https://arxiv.org/abs/2405.15568)
- **MAGELLAN 2025** — patrz sekcja 2 (LLM jako *przewidywacz własnego postępu*, nie jako źródło ciekawości) — [2502.07709](https://arxiv.org/abs/2502.07709)
- **SENSEI — 2025 (grupa Martiusa wg pamięci, nie sprawdzone) [PEŁNY częściowo]**: nagroda „ciekawości semantycznej” destylowana z adnotacji VLM + niepewność modelu świata; więcej interakcji z istotnymi obiektami niż Plan2Explore i RND (Fig. 6; liczb nie odczytałem); wersja z ogólnym promptem działa podobnie jak z opisem eksperta — [2503.01584](https://arxiv.org/abs/2503.01584)
- **IVE — 2025 [ABS]**: VLM buduje graf sceny, „wyobraża” nowe układy, sprawdza wykonalność, wykonuje sekwencje umiejętności; stół w symulacji i **na prawdziwym robocie**; **4,1–7,8×** większa entropia odwiedzonych stanów niż bazowe RL; zebrane dane dają polityki „closely match or exceed” uczone na ludzkich demonstracjach — [2505.07815](https://arxiv.org/abs/2505.07815)
- **TacEx — 2026 [ABS]**: krytyka niezgody wprost z manipulacji: metody niezgody „can also reward uncertainty in functionally irrelevant transitions, such as **erratic motions in free space**”; rozwiązanie — rozkład niepewności modelu na kanały zmysłów i kierowanie ciekawości na **kanał dotyku** — [2609.40134](https://arxiv.org/abs/2609.40134)

### Inferences
- [WNIOSEK] Dla E9 LLM nie ma czego filtrować: cele to trójki liczb, wszystkie równie „ciekawe” semantycznie. Jedyna sensowna rola — wolny planista wybierający **który klocek/gdzie** w późniejszych zadaniach wieloobiektowych (zgodnie z `uczenie_bez_sedziego.md`). Do E9 nie dodawać.
- [WNIOSEK] TacEx daje lekcję wprost dla E9: ograniczyć niezgodę do **kanału klocka** (przewidywane Δx, Δy, Δθ klocka), nie do stanu ramienia — inaczej robot będzie „ciekawy” własnych ruchów w powietrzu. W E9 model w przód i tak przewiduje tylko klocek, co ten problem w dużej mierze usuwa.

### Gaps
- Liczby ELLM (Crafter: liczba osiągnięć) i OMNI-EPIC — tylko [ABS].
- Koszt zapytań (liczba wywołań LLM, $) w OMNI/ELLM — NIE ZNALAZŁEM w odczytanych fragmentach.
- Prace 2026 o ciekawości prowadzonej przez LLM na prawdziwym ramieniu z liczbą prób — poza TacEx (2026, [ABS]) NIE ZNALAZŁEM.

---
## 4. Aktywne uczenie modelu ciała i identyfikacja układu (wybór najbardziej pouczającej akcji)

### Takeaway
Wybór akcji „tam, gdzie modele się nie zgadzają / gdzie informacja Fishera największa” działa i jest stary (Bongard 2006: 15 modeli, ok. 16 cykli), ale twardych liczb „o ile mniej prób niż losowo” jest mało: MAX „co najmniej rząd wielkości” w łańcuchu; ASID 2024 — parametr ustalony z jednej aktywnej trajektorii daje 0° przechyłu pręta wobec 12,4° po losowej eksploracji i 2/3–3/3 udanych prób na prawdziwym robocie wobec 0/3 dla losowania fizyki.

### Cited Findings
- **Bongard, Zykov, Lipson 2006 (Science) [STARSZE] [SNIPPET + notatka projektu, liczby wtórne]**: cykl: akcja → synteza **15** kandydackich modeli siebie → następna akcja = ta, przy której modele najbardziej się nie zgadzają w przewidywanych odczytach czujników; źródła prasowe podają **15 lub 16** cykli (sprzeczność, nierozstrzygnięta) — [Cornell Chronicle](https://news.cornell.edu/node/277052), [phys.org](https://phys.org/news82910066.html). Wg notatki projektu `model_siebie_i_schemat_ciala.md` (cytującej pracę przeglądową): tylko **ok. połowa przebiegów** dała poprawny model; w symulacji ta sama grupa potrzebowała **600–1500** testów (Bongard & Lipson 2005). Pełny tekst niedostępny (gwern.net i static.ias.edu nie odpowiadają z tej sesji).
- **MAX 2019 [STARSZE] [PEŁNY częściowo]**: zespół modeli w przód, akcje planowane ku niezgodzie; „at least an order of magnitude more efficient than strong baselines” w łańcuchu z losowo zamienionymi akcjami; osobny test pułapki stochastycznej (Fig. 1d) — [1810.12162](https://arxiv.org/abs/1810.12162)
- **ASID — Memmel, Wagenmaker, Zhu, Yin, Fox, Gupta 2024 [PEŁNY częściowo]**: polityka eksploracji uczona w symulatorze tak, by trajektoria miała maksymalną informację Fishera o nieznanych parametrach (tarcie, bezwładność), potem identyfikacja i trening zadania w poprawionym symulatorze. Symulacja, balansowanie pręta, przechył w stopniach (mniej = lepiej), bezwładność „left”: **losowa eksploracja 12,44 ± 19,6**, Kumar 2019 13,70, losowanie fizyki (DR) 26,69, **ASID + SysID 0,00 ± 0,0**; uderzanie kulą, sukces %: losowa 10,62, DR 8,75 (wartość ASID w odczycie ucięta). **Prawdziwy robot**, balansowanie pręta z przesuniętą masą: **DR 0/3, 0/3, 0/3; ASID 2/3, 1/3, 3/3** (Tab. 2) — [2404.12308](https://arxiv.org/abs/2404.12308)
- **CEE-US 2022** (sekcja 1): aktywne zbieranie danych ku niezgodzie zespołu GNN → model wystarczający do zero-shot pchania 70% po 100 iteracjach (ok. 2,2 h) — [2206.11403](https://arxiv.org/abs/2206.11403)
- **SAGG-RIAC 2013** (sekcja 2): aktywne uczenie **modelu odwrotnego** przez wybór celów wg postępu — istotnie lepsze niż „active motor babbling” — [1301.4862](https://arxiv.org/abs/1301.4862)

### Inferences
- [WNIOSEK] Dla E9 najbliższy wzór to połączenie ASID (jedno-krokowe, informacyjne pytanie o parametry tarcia klocka) i Disagreement (wybór spośród kandydatów bez RL). Jeśli tarcie klocka o stół jest główną niewiadomą, 5–20 „pchnięć-pytań” może wystarczyć do identyfikacji, a reszta budżetu idzie na pokrycie stołu.

### Gaps
- Liczby „o ile mniej próbek niż losowo” dla aktywnej identyfikacji modelu ciała na prawdziwym ramieniu (poza ASID 2024) — NIE ZNALAZŁEM. Pełny tekst Bongard 2006 niedostępny.

---
## 5. Oderwanie i wykolejenie (Go-Explore), zapaść ciekawości

### Takeaway
Ciekawość z bonusem malejącym po odwiedzinach gubi drogę do granicy eksploracji („oderwanie”) i nie potrafi do niej wrócić bez wykonania długiej, precyzyjnej sekwencji („wykolejenie”) — na symulowanym ramieniu kontrolny agent z licznikami **nie znalazł żadnej nagrody**, bo nie umiał niezawodnie chwycić. Zapaść do 1% w Disagreement 2019 nie ma wyjaśnienia w źródle; najprostsze wyjaśnienie to optymalizator REINFORCE + niestacjonarna nagroda + nieusuwalny szum obrazu.

### Cited Findings
- **Definicje (Ecoffet i in. 2021, Nature; arXiv 2004.12919) [PEŁNY]**: *detachment* (oderwanie) = „losing track of interesting areas to explore from”; w metodach ciekawości, bo „the intrinsic reward is lowered each time a state is visited”, więc po pewnym czasie nie ma zachęty, by wrócić; szczególnie przy wielu granicach naraz — agent zapomina drogę do jednej z nich, a nagrody wewnętrznej już tam nie ma. *Derailment* (wykolejenie) = nieudany powrót do obiecującego stanu przed eksploracją, bo eksploracyjny szum psuje drogę (przy dużej entropii polityka nie wraca, przy małej nie eksploruje) — [2004.12919](https://arxiv.org/abs/2004.12919)
- **Robotyka (ten sam artykuł, dodatek „Derailment in robotics”) [PEŁNY]**: ramię (9 stawów) ma włożyć obiekt do jednej z 4 półek (2 za zamkniętymi drzwiczkami); kontrolny agent z **licznikową motywacją wewnętrzną** „completely fails to discover any rewards”, mimo tej samej reprezentacji stanu i porównywalnego budżetu klatek; przyczyna wg autorów: wykolejenie — nie umie niezawodnie chwycić obiektu — [2004.12919](https://arxiv.org/abs/2004.12919)
- **Go-Explore, Atari [STARSZE] [ABS]**: Montezuma średnio **> 43 000** pkt (ok. 4× poprzedni najlepszy wynik), z wiedzą dziedzinową > 650 000; Pitfall ok. 60 000 — [1901.10995](https://arxiv.org/abs/1901.10995)
- **Zapaść 1% (Disagreement 2019) [PEŁNY]**: zob. sekcja 1 — źródło nie podaje przyczyny; zmieniono jednocześnie sygnał i optymalizator; w symulacji z jednym obiektem gradient przez model był „order of magnitude faster than REINFORCE” — [1906.04161](https://arxiv.org/abs/1906.04161)
- **Fiksacja na szumie jako forma zapaści [PEŁNY]**: γ-Progress — niezgoda 7/8, RND 4/8, błąd przewidywania 8/8 zachowań-szumów kończy się fiksacją; δ-Progress odwrotnie: 7/8 „obojętności” — [2007.07853](https://arxiv.org/abs/2007.07853)

### Inferences
- [WNIOSEK] Trzy mechanizmy, które razem tłumaczą 1% na Sawyerze (żaden nie jest potwierdzony przez autorów): (1) REINFORCE ma ogromną wariancję gradientu przy ~700 próbach; (2) nagroda wewnętrzna jest niestacjonarna (maleje, gdy model się uczy) — polityka goni ruchomy cel; (3) w cechach ResNet z prawdziwej kamery błąd przewidywania nie spada do zera nawet bez interakcji (szum czujnika RGBD, oświetlenie), więc ruchy „obok” obiektu dają podobną nagrodę jak dotyk — sygnał nie odróżnia kontaktu od szumu.
- [WNIOSEK] W E9 oderwanie i wykolejenie są słabe: każde pchnięcie zaczyna się od aktualnego położenia klocka, a „powrót” do stanu to po prostu odłożenie klocka (reset w symulacji, ręka człowieka lub pchnięcie powrotne na sprzęcie). Za to grozi **„zjazd klocka do krawędzi”**: ciekawe pchnięcia przy krawędzi zrzucają klocek ze stołu → reset → strata pchnięć. To jest odpowiednik wykolejenia dla E9 i trzeba go liczyć.

### Gaps
- Wyjaśnienia autorów zapaści 1% — NIE ZNALAZŁEM (ani w tekście, ani na stronie projektu; strony projektu nie sprawdzałem).

---
## 6. Przepis praktyczny dla E9: który sygnał, ile modeli, jak nie marnować pchnięć, co mierzyć

### Takeaway
Rekomendacja: **niezgoda zespołu 5 probabilistycznych modeli w przód, liczona tylko na skutku dla klocka, wybierana spośród kandydatów osiągalnych, z 20–30% domieszką losowych pchnięć i bramką postępu** (rejon, w którym błąd nie spada, jest wyłączany). Porównywać z losowymi pchnięciami i z losowaniem celów w przestrzeni skutków (goal babbling). Przewidywana kolejność w liczbie pchnięć do kryterium: goal babbling z bramką ≈ niezgoda z bramką < sama niezgoda < losowe — z małymi różnicami (rzędu 1,2–1,5×, [WNIOSEK]) przy parametryzacji pchnięcia względem klocka.

### Cited Findings (podstawy przepisu)
- 5 modeli w zespole: Disagreement 2019 (sekcja 3) — [1906.04161](https://arxiv.org/abs/1906.04161); niezgoda jako ślad macierzy kowariancji: CEE-US (równ. 6) — [2206.11403](https://arxiv.org/abs/2206.11403)
- Wybór akcji jednokrokowy, bez RL, przez maksymalizację niezgody (różniczkowanie lub przeszukanie): Disagreement 2019 §2.3 — [1906.04161](https://arxiv.org/abs/1906.04161)
- Oddzielenie niepewności aleatorycznej (wariancja przewidziana przez model) od epistemicznej: AMA — [2102.04399](https://arxiv.org/abs/2102.04399)
- Bramka postępu przeciw szumowi i rejonom nieosiągalnym: γ-Progress (Tab. 1–2) — [2007.07853](https://arxiv.org/abs/2007.07853); SAGG-RIAC (wykrywa, czego nie da się osiągnąć) — [1301.4862](https://arxiv.org/abs/1301.4862); ALP-GMM (przewaga rośnie z udziałem zadań niewykonalnych) — [1910.07224](https://arxiv.org/abs/1910.07224)
- Losowanie celów w przestrzeni skutków > losowanie parametrów ruchu: SAGG-RIAC — [1301.4862](https://arxiv.org/abs/1301.4862); IMGEP Tab. 1 (Flat/RMB/AMB vs Rdm) — [1708.02190](https://arxiv.org/abs/1708.02190)
- Model obiektowy przyspiesza (70% vs 8% po 100 iteracjach): CEE-US — [2206.11403](https://arxiv.org/abs/2206.11403)
- Kierować ciekawość na kanał obiektu/kontaktu, nie na ruch w powietrzu: TacEx 2026 — [2609.40134](https://arxiv.org/abs/2609.40134)

### Inferences — rekomendowany projekt ciekawości w E9 [WNIOSEK w całości]

**Wspólne dla wszystkich wariantów.** Stan: (x, y, θ) klocka (+ ewentualnie odległość od krawędzi). Akcja: pchnięcie względem klocka — kąt podejścia φ, przesunięcie punktu styku wzdłuż boku s, długość d. Model w przód przewiduje tylko (Δx, Δy, Δθ) klocka. Ten sam budżet: 250 / 500 / 1000 / 2000 pchnięć; ten sam model odwrotny/planista do testu na 50 celach (≤ 10 pchnięć na cel), jak w E9. 12 ziaren.

**Wariant L — LOSOWE (kontrola, już w E9).** φ, s, d losowane równomiernie spośród **osiągalnych** (filtr IK ramienia + klocek po pchnięciu na stole wg prostego modelu geometrycznego). Bez filtra osiągalności losowe przegrywa z powodów nieciekawych.

**Wariant D — NIEZGODA z bramką (PRZYPISANIE+CIEKAWOŚĆ z E9, doprecyzowane).**
1. Zespół **5** małych MLP (2×64), każdy przewiduje średnią i log-wariancję (Δx, Δy, Δθ); różne losowe starty i bootstrap danych.
2. Co pchnięcie: wylosuj **256–1024** kandydatów osiągalnych; wynik kandydata = ślad kowariancji **średnich** zespołu (epistemiczna) − λ · średnia przewidziana wariancja (aleatoryczna), λ ≈ 1; weź najlepszego.
3. **20–30%** pchnięć losowych (ochrona przed zawężeniem danych i do nieobciążonej oceny).
4. **Bramka postępu:** siatka 4×4 położeń × 4 przedziały kąta klocka; jeśli w rejonie błąd na ostatnich k = 5 pchnięciach nie spadł wobec poprzednich 5, mnożnik wyniku rejonu × 0,1 na następne 50 pchnięć.
5. Kara za ryzyko zjazdu: kandydaci, po których przewidywane położenie klocka jest < 3 cm od krawędzi, odrzuceni.

**Wariant G — CELE W PRZESTRZENI SKUTKÓW z postępem (SAGG-RIAC/IMGEP w miniaturze).** Losuj cel (x*, y*, θ*) z rejonu o największym |postępie| (ALP: |błąd teraz − błąd przed| odległości osiągniętej od celu), 20% celów równomiernie; model odwrotny proponuje pchnięcie, dodaj mały szum. Uwaga: używa odległości od celu przy *wyborze celów* (geometryczny sędzia poziomu 1) — oznaczyć w prerejestracji jako odstępstwo od „żadnej etykiety”; uczenie modeli dalej tylko przez przypisanie po fakcie.

**Kontrola „telewizor z szumem” (nowe, tylko w symulacji).** W jednym rogu stołu łata z losowym tarciem (μ losowane co pchnięcie z szerokiego zakresu) albo losowym obrotem klocka. Mierzyć odsetek pchnięć wybranych w tej łacie: losowe ≈ udział pola łaty; niezgoda bez bramki — przewiduję wyraźnie więcej; z bramką i odjęciem aleatorycznej — blisko losowego. To jest bezpośredni test tego, czy D unika marnowania pchnięć.

**Przewidywana kolejność (do wpisania z prawdopodobieństwami):**
- Błąd modelu w przód na odłożonym zbiorze pchnięć (zbiór stały, zebrany raz równomiernie po osiągalnych pchnięciach, osobno warstwa „rzadkich skutków”: |Δθ| > 30°, |Δ| > 8 cm): **D < G < L** (niższy = lepiej); największa różnica na warstwie rzadkich skutków.
- Pokrycie stołu (odsetek komórek 2 × 2 cm × 8 przedziałów kąta, w których klocek był): **G > D > L**.
- Pchnięcia do kryterium (np. ≥ 60% sukcesu na 50 celach): **G ≈ D < L**, różnica ≤ 1,5×; jeśli różnica < 10% przy 12 ziarnach — wynik „ciekawość nie pomaga przy pchnięciu względem klocka”, co też jest ważne (zgodne z wnioskiem z sekcji 1).
- Ramię dodatkowe, żeby sprawdzić, skąd zysk: L i D w **bezwzględnej** przestrzeni akcji (punkt startu gdziekolwiek na stole) — tu przewiduję dużą przewagę D (jak 67% vs 17% kontaktu), co pokaże, że zysk ciekawości bierze się z trafiania w obiekt.

**Co mierzyć (poza miarami E9):** (1) pchnięcia do kryterium; (2) pokrycie stołu i kątów; (3) błąd modelu w przód na odłożonych pchnięciach, ogółem i na rzadkich skutkach; (4) pchnięcia zmarnowane: klocek poza stołem / poza zasięgiem / ruch < 2 mm; (5) odsetek pchnięć w łacie szumu; (6) czas obliczeń na wybór pchnięcia (na sprzęcie musi być ≪ czas pchnięcia).

### Gaps
- Rozmiar zespołu: poza „5” w Disagreement 2019 nie sprawdziłem badań czułości (3 vs 5 vs 10) — NIE ZNALAZŁEM w tym przebiegu; zalecam 5 z kontrolą 3 i 10 na jednym ziarnie.
- Dane o stochastyczności pchania płaskich obiektów (np. zbiór MIT „More than a million ways to be pushed”) — nie sprawdzałem w tym przebiegu; ich liczby pomogłyby ustawić siłę łaty szumu.
- Żadna przeczytana praca nie mierzyła ciekawości na SO-100/101 (zgodne z `uczenie_bez_sedziego.md`).
