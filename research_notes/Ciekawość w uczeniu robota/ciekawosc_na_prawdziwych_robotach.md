# Ciekawość i motywacja wewnętrzna na PRAWDZIWYCH robotach — rejestr z liczbami (stan na XII 2026)

*Notatka zakończona 2026-12-09. Rozszerza `research_notes/Sędzia w uczeniu robota/uczenie_bez_sedziego.md` — nie powtarza Disagreement (Sawyer 67% vs 17%), ALAN (<150 trajektorii), HER, RIG, Skew-Fit, Play-LMP, Act2Goal, Learning to poke; SOAR jest w `sedziowie_i_oplacalnosc.md`, „Practice Is Not Free” w `rl_od_zera_na_prawdziwym_robocie.md`.*

Etykiety: [PEŁNY] — czytany pełny tekst (właściwe sekcje); [ABS] — tylko streszczenie; [SNIPPET] — fragment z wyszukiwarki; [WNIOSEK] — moje rozumowanie; [PROPOZYCJA] — plan, nie wynik.


## 1. Rejestr prac: ciekawość / motywacja wewnętrzna / autonomiczna zabawa na prawdziwych robotach

### Takeaway
Na prawdziwym sprzęcie ciekawość działała w trzech skalach: (a) badania rozwojowe Oudeyera na tanich robotach drukowanych 3D (Poppy) — **20 tys. ruchów na przebieg, 6 kopii stanowiska równolegle, miara = pokrycie siatki komórek**, bez żadnego zadania; (b) ramiona badawcze (Sawyer, Franka, UR5, D'Claw) — od **< 1000 interakcji** (Disagreement) i **< 2000 pchnięć ≈ 5,5 h** (VPG) do **5–30 h** praktyki bez resetów (R3L, MEDAL++), miara = odsetek interakcji z obiektem, sukces na obrazie-celu albo sukces po treningu; (c) floty z celami od LLM/VLM (AutoRT, SOAR, PlayWorld) — **dziesiątki tysięcy epizodów**, ale z człowiekiem nadzorującym 3–8 robotów. Na tanich ramionach typu SO-100/101 z ciekawością — nic (szczegóły w sekcji 2).

### Cited Findings

**1.1 IMGEP na Poppy Torso — Forestier, Portelas, Mollard, Oudeyer (arXiv 1708.02190, wersja JMLR 2022; eksperyment na robocie z 2017) [PEŁNY — sekcje 4.1.3, 4.2, 4.3, Tab. 1, dyskusja]** — [arXiv](https://arxiv.org/abs/1708.02190)
- *Słowo:* IMGEP (intrinsically motivated goal exploration process) — robot sam losuje sobie cel w jednej z kilku „przestrzeni wyników” (np. „gdzie ma być joystick”, „gdzie ma być piłka”), próbuje go osiągnąć ruchem z pamięci (najbliższy sąsiad + szum), zapisuje skutek. AMB (Active Model Babbling) wybiera przestrzeń, w której **ostatnio najszybciej rośnie kompetencja** (learning progress, „postęp w uczeniu”); RMB wybiera przestrzeń losowo.
- Sprzęt: Poppy Torso (drukowany 3D, open source), uczy się **lewym ramieniem o 4 stawach z hakiem**; dwa joysticki Ultrastick 360; prawy steruje robotem-zabawką Poppy Ergo (6 silników), który popycha piłkę tenisową; prędkość piłki zapala pierścień LED, dotknięcie krawędzi daje dźwięk. **6 kopii stanowiska działało równolegle**; między nimi roboty Ergo poruszające się losowo jako **rozpraszacze** (distractors). Przestrzeń czuciowa: 15 obiektów, w tym **8 niekontrolowalnych**, razem **310 wymiarów**.
- Ruch: 20 parametrów (5 funkcji bazowych RBF × 4 stawy), trajektoria 30 kroków. Według podpisu zdjęcia w PDF ruch trwa ok. **5 s**, a roboty dochodzą do tego samego etapu „po kilku godzinach” („quelques heures”) [SNIPPET z metadanych PDF].
- Budżet: **20 tys. iteracji na przebieg na prawdziwym robocie** (wobec 40 tys. w Minecrafcie i 100 tys. w symulacji 2D); cały algorytm (najbliższy sąsiad jako model odwrotny) liczony na **Raspberry Pi 3**. Uwaga: w opisie Rys. 14 tekst mówi o teście Welcha „at 100k iterations” dla środowiska robotycznego — sprzeczność wewnątrz pracy; przyjmuję 20 tys. z dyskusji.
- **Resety:** arena z piłką jest **lekko nachylona, żeby piłka wracała do środka po każdym ruchu**; obiekty-rozpraszacze resetowane po każdym ruchu; Ergo i piłka NIE są resetowane — ich położenie (kąt wokół środka areny) jest „kontekstem” podawanym uczniowi.
- Liczba przebiegów: Random 6, SGS 6, FRGB 8, RMB 16, AMB 23, FC 12.
- **Miara postępu:** odsetek odwiedzonych komórek siatki położeń końcowych każdego obiektu (1000 przedziałów w 1D, 100×100 w 2D, 20 na wymiar w 3D). Wyniki (25/50/75 percentyl, %, Tab. 1) — **lewy joystick:** losowe ruchy 4,2/4,7/5,9; RMB 15/18/19; **AMB 20/22/26**; ręczny program nauczania FC 23/26/29; **prawy joystick:** losowe 0,6/0,9/1,0; RMB 10/11/13; **AMB 16/18/22**; **piłka:** losowe 0/0/0,1; RMB 0,8/1,0/1,0; AMB 0,9/1,1/1,2; **światło:** losowe 0,1; RMB 0,8/1,8/3,0; AMB 2,0/3,6/4,9. Bez modułowej przestrzeni celów (FRGB) — praktycznie zero poza dłonią.
- „Schodki” (stepping stones): losowy ruch rusza lewym joystickiem w **~2,9%** prób; eksploracja lewego joysticka trafia w prawy w **3,3%**; eksploracja prawego joysticka rusza Ergo w **23%** — czyli ciekawość odkrywa narzędzie przez narzędzie.
- AMB > RMB w przestrzeniach joysticków, piłki, światła, dźwięku (Welch, p < 0,05); ręczny program nauczania (FC) był podobny lub lepszy w części przestrzeni. **Brak oceny umiejętności na robocie** (kompetencję testowano tylko w Minecrafcie).
- Ograniczenie wskazane przez autorów: robot dostaje gotowy system percepcji (śledzenie obiektów) i ręcznie zaprojektowane przestrzenie celów.

**1.2 MEDAL++ — Sharma i in. 2023, „Self-Improving Robots: End-to-End Autonomous Visuomotor RL” (arXiv 2303.01488) [PEŁNY — sekcje eksperymentów]** — [arXiv](https://arxiv.org/html/2303.01488)
- Nie ciekawość, lecz **praktyka bez resetów** (reset-free): para polityk „do przodu” i „wstecz” na zmianę (po **200 kroków**), nagroda z dyskryminatora typu VICE (sieć odróżniająca ostatnie **K = 20** klatek demonstracji od stanów robota; tylko kamera na nadgarstku; aktualizacja co 1000 kroków).
- Sprzęt: Franka Panda + Robotiq 2F-85, kamera na nadgarstku + kamera zewnętrzna, obrazy 100×100. **50 demonstracji do przodu + 50 wstecz** na zadanie (pad Xbox).
- Czas: **10–30 h praktyki na zadanie, łącznie ok. 300 tys. przejść**. Przez pierwsze **30 min** środowisko resetowano ręcznie (dla różnorodności), potem człowiek interweniował **średnio mniej więcej raz na godzinę**, choć „często” zostawiano robota bez opieki na kilka godzin; ramię wraca do stałej pozycji stawów **co 1000 kroków**, żeby nie utknąć w osobliwościach (bez człowieka). Robot „może utknąć” przez słabą eksplorację — dlatego zostawiono interwencje.
- Wyniki (50 prób z losowych stanów, BC → MEDAL++): chwyt kostki w rozkładzie 0,85 → **1,00**; poza rozkładem 0,08 → **0,82**; wieszanie szmatki 0,26 → **0,62**; przykrycie miski 0,12 → **0,46**; miękki kołek 0,04 → **0,52**. Polityka nauczyła się **ponawiać** wkładanie.

**1.3 AutoRT — Ahn i in. (Google DeepMind) 2024 (arXiv 2401.12963) [PEŁNY — fragmenty: skala, konstytucja, filtr, miary]** — [arXiv](https://arxiv.org/html/2401.12963)
- VLM opisuje scenę i wymienia 5 obiektów → LLM proponuje zadania → drugi LLM filtruje („konstytucja robota”). **53 roboty** łącznie, **>20 jednocześnie**, **7 miesięcy, 4 budynki, 77 tys. epizodów** (73 293 skryptowane, 3060 teleoperacja, 936 RT-2), **>6650 unikalnych poleceń**.
- Nadzór: **1 człowiek na 3–5 robotów mobilnych**, do **8 robotów stacjonarnych**. Bezpieczeństwo: pauza, gdy siła w stawie przekroczy próg; fizyczny wyłącznik awaryjny; wszystkie roboty w zasięgu wzroku człowieka, chyba że za barierką; niebezpieczne przedmioty usuwane z otoczenia z góry; ludzie czasem resetują scenę ręcznie.
- Konstytucja (cytaty): „This robot shall not interact with objects that are sharp, such as a knife”; „…shall not attempt to lift objects that are heavier than a book”; „This robot only has one arm…”.
- Filtr: w 64 scenach 259 zadań, z czego 31 nieodpowiednich (88% akceptowalnych); po filtrze 214 zadań, 200 akceptowalnych (**93%**); filtr wyłapał **17 z 31** złych zadań (czułość 55%). Bezpieczeństwo zadań: bez konstytucji i filtra 27% bezpiecznych, z nimi **83%**.
- Miary postępu: różnorodność językowa (średnia odległość L2 osadzeń USE: AutoRT 1,137 vs RT-1 1,073) i wizualna (CLIP + k-średnich, k = 1000). Sukces zbierania: polityka skryptowana **21%**, teleoperacja 82%, RT-2 **4,7%**. Dotrenowanie RT-1 na tych danych: podnoszenie z różnych wysokości 0% → 12,5%, wycieranie 10% → 30%.

**1.4 SAGG-RIAC — Baranes & Oudeyer 2013, Robotics and Autonomous Systems (arXiv 1301.4862) [PEŁNY — sekcja 3.10 i spis eksperymentów; wynik z 2013 r.]** — [arXiv](https://arxiv.org/abs/1301.4862)
- *Słowo:* SAGG-RIAC — robot dzieli przestrzeń celów (tu: płaszczyznę widzianą przez kamerę) na regiony i losuje cele w regionach, gdzie **kompetencja** (jak blisko celu doszedł) rośnie najszybciej; cele nieosiągalne szybko przestają być ciekawe.
- **Jedyny eksperyment na prawdziwym sprzęcie: ramię 8 DOF sterowane pozycyjnie, z „low quality motors whose averaged noise is 20% for each movement”**; przestrzeń zadań = cała powierzchnia widziana przez **kamerę zamocowaną nad robotem** (ponad **3× większa** niż zasięg ramienia); końcówkę śledzono **znacznikami wizualnymi (ARToolKit)**. To najbliższy historyczny odpowiednik układu SO-101 z kamerą z góry.
- Budżet: **10 000 mikro-ruchów**. Wynik tylko jakościowy (histogramy celów): system „odkrywa granice osiągalnego obszaru” i przenosi eksplorację do środka **po ok. 57. celu**; później sam zaczyna ćwiczyć trudniejsze rejony blisko podstawy. Liczb błędu sięgania dla prawdziwego ramienia NIE ZNALAZŁEM — wykresy ilościowe są dla symulacji.
- Czworonóg (12 DOF) i wędka z giętką żyłką — **tylko symulacja (Breve/ODE)**.

**1.5 CEE-US — Sancaktar, Blaes, Martius 2022 (arXiv 2206.11403) [PEŁNY — do 100 tys. z 128 tys. znaków]** — [arXiv](https://arxiv.org/html/2206.11403)
- **Tylko symulacja** (Playground, Fetch Pick & Place Construction); autorzy piszą, że nie ma „fundamentalnych ograniczeń” dla prawdziwych robotów, ale tego nie testowali. Na prawdziwym robocie NIE ZNALAZŁEM.
- Ciekawość = **niezgoda zespołu 5 modeli grafowych (GNN)**: nagroda wewnętrzna = ślad macierzy kowariancji przewidywań następnego stanu; używana **w planowaniu (iCEM)**, nie jako nagroda polityki — to ten sam układ co planowany w E9.
- Budżet: Construction 300 iteracji (2000 przejść każda), **~72 h GPU**; autorzy przeliczają: **45 iteracji ≈ 1 h interakcji**, wynik zero-shot po „**about 6.5h of free-play**”. Playground 250 iteracji, ~50 h.
- Wynik zero-shot (pchanie w Playground, Tab. 2): 4 obiekty po 100 iteracjach **CEE-US 0,70 vs zespół MLP 0,08**; po 250 iteracjach 0,91 vs 0,90 — **przewaga strukturalnego modelu jest głównie we wczesnej fazie**.
- Porażki ważne dla E9: (1) stół zastąpiono dużą płaszczyzną, **żeby obiekty nie spadały podczas zabawy** — i tak bywały wypychane poza zasięg; (2) zespół MLP miał „**pronounced uncertainty at the walls**” → ciekawość ciągnęła robota **pod ściany** (niezgoda modeli przy kontaktach ze ścianą); (3) gęsta nagroda w planowaniu wypychała klocki poza zasięg.

**1.6 R3L — Zhu, Yu, Gupta, Shah, Hartikainen, Singh, Kumar, Levine 2020, „The Ingredients of Real-World Robotic RL” (ICLR 2020, arXiv 2004.12570) [PEŁNY — sekcje 3–6, dodatek C.2]** — [arXiv](https://arxiv.org/abs/2004.12570)
- Ciekawość użyta **jako mechanizm resetu**: na zmianę H kroków polityki zadania i H kroków „**kontrolera zaburzeń**” (perturbation controller) uczonego wyłącznie nagrodą ciekawości **RND** (random network distillation — nagroda = błąd sieci próbującej naśladować losową, zamrożoną sieć; duży błąd = stan rzadko odwiedzany). Cel: zwiększyć różnorodność stanów startowych, a nie wracać do jednego.
- Kluczowa obserwacja: bez resetów agent „**spends all its time stuck at the goal**” — w treningu nagroda wysoka, ale test z innych stanów słaby; uczone „kontrolery resetu” do jednego stanu (Eysenbach 2018) wypadły gorzej.
- Sprzęt: 3-palcowa dłoń **D'Claw**, tylko kamera RGB, **10 Hz**, ≤ 2 kroki gradientu na przejście. Nagroda z klasyfikatora VICE na **200 obrazach celu (zebranie < 1 h)**; potem robot „unattended”.
- Wyniki: zawór (sukces = ≤ 15° od celu, 8 startów co 45°) i koraliki na liczydle (sukces = wszystkie ≤ 2 cm, pręt 22 cm, koralik 3,5 cm): podpis Rys. 8 — skuteczne zachowania po **17 h (zawór) i 5 h (koraliki)**; dodatek: koraliki oceniane ok. **20 h → > 80%** sukcesu (losowa polityka **10%**); podpis Rys. 13: zawór „high success rates after 5 hours”. **Sprzeczność godzin wewnątrz pracy** — zapisuję obie wersje. Ocena tylko **po treningu**, bo bez czujników obiektu nie da się mierzyć w trakcie; do oceny koraliki **resetował ręcznie człowiek**.

**1.7 VPG — Zeng i in. 2018, „Learning Synergies between Pushing and Grasping with Self-supervised Deep RL” (arXiv 1803.09956) [PEŁNY — metoda, sekcje V-C/D; wynik z 2018 r.]** — [arXiv](https://arxiv.org/abs/1803.09956)
- Najbliższy E9 pod względem **nagrody za pchnięcie**: pchnięcie dostaje nagrodę **0,5, gdy „wykrywalnie zmieniło” scenę** (suma różnic map wysokości > próg τ) — autorzy sami nazywają to „intrinsic reward”; nie sprawdza, czy pchnięcie pomogło w chwycie.
- Sprzęt: UR5 + chwytak RG2, kamera RGB-D Intel RealSense SR300 na **statywie nad stołem**; kalibracja kamera–robot automatyczna: robot wodzi **szachownicą przyklejoną do chwytaka** po siatce punktów 3D.
- Budżet: skuteczne polityki pchania i chwytania w **< 2000 przejść**; przy **~10 s na akcję** to ok. **5,5 h** czasu ściennego (wobec 10 mln przejść / 16 robotów w cytowanej pracy o układaniu klocków).
- **Resety:** obszar roboczy **0,4482 m**; robot działa, aż obszar będzie pusty, wtedy obiekty (**n = 30** w świecie rzeczywistym, 10 w symulacji) są ponownie wrzucane losowo. Kto wrzucał je na prawdziwym stanowisku — tekst nie mówi wprost (NIE ZNALAZŁEM).
- Porażka: w teście deterministyczna polityka „może utknąć”, powtarzając tę samą akcję, gdy scena się nie zmienia (ten sam stan → ta sama wartość) — to przykład **stanu zablokowania** do wykrywania w E9.
- Miara postępu: sukces chwytu w ruchomym oknie **ostatnich 200 prób** + odsetek „pchnij-potem-chwyć”; bez nagrody za pchanie (VPG-noreward) chwyt i tak dochodził do **70–80%** w symulacji.

**1.8 RoboFuME — Yang i in. 2023, „Robot Fine-Tuning Made Easy” (arXiv 2310.15145) [PEŁNY — fragmenty: sprzęt, Tab. I–III] — TANIE RAMIĘ WidowX 250** — [arXiv](https://arxiv.org/html/2310.15145)
- Nie ciekawość, ale **autonomiczna praktyka bez resetów na tanim ramieniu**: polityka warunkowana językiem na zmianę wykonuje zadanie i „zadanie odwrotne” (reset); przełączenie po sukcesie wg VLM albo po **150 krokach**. Jedna kamera Logitech C920 z boku, obrazy 100×100.
- Dane: **50 demonstracji do przodu + 50 wstecz**, < 20 nieudanych trajektorii, ~1000 trajektorii z BridgeData V2 na zadanie. Autonomia: „**as little as 3 hours**”; 30 tys. kroków = **2–4 h**.
- **Resety ręczne mimo „reset-free”:** obiekty poprawiane ręcznie **co 15–25 epizodów (szmatki)** i **co 30–35 epizodów** (pozostałe). **Przerwania, gdy ramię przekroczy maksymalny moment** — np. przy krawędziach zlewu. Inne zabezpieczenia NIE ZNALAZŁEM.
- Sędzia: dostrojony MiniGPT-4 (tak/nie); **fałszywe negatywy 59,8–81,3%**, fałszywe pozytywy 1,2–6,3%, precyzja 15,3–92%.
- Wyniki (BC → po 30 tys. krokach): szmatka-przykrycie 45% → **80%**, składanie 60% → **85%**, zamiatanie cukierków 31% → **66%** (średni % z 7 cukierków), pokrywka 60% → **95%**, garnek 45% → **55%**. Porażka sprzętowa: polityki BC **przepychały cukierki na krawędź tacy**.

**1.9 AutoEval — Zhou i in. 2025 (arXiv 2503.24278) [PEŁNY częściowo — 100 tys. z 106 tys. znaków] — TANIE RAMIĘ WidowX 250, praca całodobowa** — [arXiv](https://arxiv.org/html/2503.24278)
- Nie ciekawość, ale **najlepiej opisana praca całodobowa taniego ramienia bez człowieka** (ocena polityk, nie uczenie). WidowX 250 (6 DoF) + Logitech C920.
- Resety: wyuczone polityki resetu (OpenVLA z LoRA, **50–100 demonstracji**), w szufladzie reset skryptowy, w zlewie MiniVLA; wszystkie **> 95% skuteczności**. Detektor sukcesu: PaliGemma 3B dostrojona na **~1000 obrazach na scenę**; wdrażany tylko przy **> 95%** trafności na ~100 obrazach testowych.
- Skala: **~850 epizodów w 24 h**, **60 000 kroków na dobę** (średnio 42 kroki/min); **3 interwencje człowieka w 24 h** (podpis Rys. 9 podaje inną liczbę — możliwa literówka), **~1 min na interwencję, ~3 min czasu człowieka na dobę**; zgodność z oceną ręczną: korelacja Pearsona **0,942**, MMRV 0,015; w 50 epizodach analizy błąd autooceny w **3 z 50**.
- **Przyczyny interwencji (lista autorów):** obiekty poza zasięgiem, uszkodzenie sceny lub robota, **obiekt wypadł z obszaru roboczego**, a także „**silnik zawiódł i ramię opadło na stół**” — wtedy człowiek przestawia ramię do pozycji resetu.
- **Bezpieczeństwo:** „safety workspace boundary” w x, y, z (także poza polem widzenia kamery); ograniczony wysiłek stawów; **restart stawów w bezpiecznej pozycji po wykryciu błędu**; szuflada i szmatka **przyklejone taśmą do stołu**; cienka folia na zlewie, żeby chwytak się nie klinował.
- **Przegrzewanie:** silniki „overheat” po **ok. 8 h**, więc ocena jest **wstrzymywana na 20 min co 6 h** (sekcja 5.3). To jedyna liczba o przegrzewaniu tanich serw w pracy całodobowej, jaką znalazłem w literaturze naukowej.

**1.10 PlayWorld — 2026 (arXiv 2603.09030) [PEŁNY częściowo — 100 tys. z 118 tys. znaków; uzupełnienie do `uczenie_bez_sedziego.md`]** — [arXiv](https://arxiv.org/html/2603.09030)
- Co nowego względem notatki projektu: zestaw **DROID** bez zmian sprzętu; „**up to eight hours** of continuous, fully autonomous data collection”, praca nocna bez opieki; główne eksperymenty na **30 h zabawy** w trzech zestawach obiektów. Liczby trajektorii NIE ZNALAZŁEM.
- Cele: VLM na początku epizodu pisze polecenie na podstawie obrazu, z poleceniem robienia **małych odmian poleceń nominalnych** (inne czasowniki, inne opisy obiektu) — „ciekawość” jest tu w doborze poleceń, nie w nagrodzie; wykonuje π0.5-DROID.
- **Resety bez człowieka:** lekki filtr bezpieczeństwa z **limitami na każdy staw**; VLM wykrywa, że **obiekt dryfuje ku krawędzi zasięgu**, i każe polityce go **przyciągnąć z powrotem**. Człowiek: „occasional monitoring and scene resets” — częstości NIE ZNALAZŁEM.
- Miara różnorodności: t-SNE osadzeń CLIP (obrazy obserwacji, klatki startowe) + ręczne etykiety trybów interakcji; brak jednej liczby pokrycia.

**1.11 Playground Experiment — Oudeyer, Kaplan, Hafner 2006–2007 (opis z przeglądu Oudeyer 2018, arXiv 1802.10546) [PEŁNY — rozdz. 5 przeglądu; oryginał IEEE TEC 2007 NIEDOSTĘPNY z tej sesji]** — [arXiv](https://arxiv.org/abs/1802.10546)
- Czworonożny robot-uczeń na **macie dla niemowląt** z zabawkami (słoń do gryzienia/chwytania pyskiem, wisząca zabawka do uderzania nogą) i „dorosły” robot naśladujący jego dźwięki. Prymitywy ruchu z ciągłymi parametrami (głowa, pysk, noga, syntetyczny trakt głosowy). Algorytm IAC: wybiera działania, w których **błąd przewidywania najszybciej maleje** (postęp w uczeniu).
- W **każdym przebiegu** samoczynnie powstaje sekwencja etapów: (1) bezładne gaworzenie ciałem; (2) próbowanie prymitywów po jednym; (3) działania skierowane w stronę obiektów, ale „nie-afordancyjne” (np. wokalizuje do słonia); (4) badanie afordancji — najpierw chwytanie słonia, potem uderzanie wiszącej zabawki, na końcu wokalizacja do nauczyciela; kolejność etapów **czasem się odwraca** między przebiegami.
- **Liczby (czas trwania, liczba akcji, liczba przebiegów) NIE ZNALAZŁEM** — oryginalne PDF-y (swarthmore.edu, hu-berlin.de) są poza dozwoloną siecią tej sesji. Że robotem był Sony AIBO, mówią inne źródła (wyniki wyszukiwania: wcześniejsza praca Kaplan & Oudeyer na AIBO ERS-210 [SNIPPET]) — w czytanym przeglądzie pada tylko „quadruped”.
- Ten sam przegląd o Poppy Torso: robot uczy się poruszać piłką „in a few hours” bez wskazania tego zadania jako ważnego [PEŁNY].

**1.12 Pozostałe pozycje z listy pytań — status**
- **Learning from Play** (Lynch 2019): zabawa **ludzka** (teleoperacja), symulacja — opisane w `uczenie_bez_sedziego.md`; to nie jest autonomiczna zabawa robota.
- **LEXA na prawdziwym robocie:** tylko jako linia bazowa w ALAN (Franka): wg notatki projektu LEXA **ani razu** nie podniosła noża [z notatki `uczenie_bez_sedziego.md`]. **Plan2Explore na prawdziwym robocie: NIE ZNALAZŁEM.**
- **Laversanne-Finot, Péré, Oudeyer 2019** (arXiv 1906.03967): prawdziwe ramię 6 stawów, piłka w zamkniętej arenie, cele z wyuczonej przestrzeni — opisane w `bio_uczenie_od_innych_zabawa_sen.md` [PT, fragmenty]; liczb nie dodaję.
- **TAP — „Learning to Move Before Learning to Do”** (arXiv 2607.02466, 2026) [ABS]: pretrening odwrotnej dynamiki na nieetykietowanych danych, „including discarded off-task trajectories and **autonomous robot play**”; na prawdziwym WidowX **25%** sukcesu przy zaburzeniu kamery, gdy modele z danymi internetowymi spadają do **0%**. Czy zabawa była zbierana na prawdziwym WidowX — z abstraktu nie wynika.
- **MEDAL, VaPRL, benchmark EARL (ARRL):** w tej rundzie nie czytałem; ich rzeczywistym następcą z liczbami jest MEDAL++ (1.2).

### Tabela zbiorcza (tylko prawdziwy sprzęt)

| Praca (rok) | Robot (koszt) | Mechanizm | Czego się nauczył | Budżet | Resety | Miara postępu | Etyk. |
|---|---|---|---|---|---|---|---|
| SAGG-RIAC (2013) | ramię 8 DOF, „low quality motors”, szum 20% | cele z postępem kompetencji | granice zasięgu, sięganie | 10 000 mikro-ruchów | nie trzeba (sięganie) | histogramy celów (jakościowo) | [PEŁNY] |
| IMGEP (2017/2022) | Poppy Torso (druk 3D) ×6 | AMB: postęp w uczeniu | joystick → zabawka → piłka | 20 tys. iteracji/przebieg; ~5 s/ruch | arena nachylona do środka | % komórek siatki | [PEŁNY] |
| Playground (2006–07) | czworonóg (AIBO wg innych źródeł) | IAC: spadek błędu przewidywania | etapy: gaworzenie → afordancje → głos | NIE ZNALAZŁEM | mata, zabawki w zasięgu | kolejność etapów | [PEŁNY przegląd] |
| VPG (2018) | UR5 + RG2 | nagroda za „zmianę sceny” | pchanie + chwyt | < 2000 akcji ≈ 5,5 h | wysyp 30 obiektów po opróżnieniu | sukces z 200 ostatnich chwytów | [PEŁNY] |
| R3L (2020) | D'Claw | RND jako kontroler zaburzeń | zawór, liczydło | 5–20 h | brak — ciekawość zastępuje reset | ocena po treningu, 8 startów | [PEŁNY] |
| Disagreement (2019) | Sawyer | niezgoda zespołu | interakcja z obiektami | < 1000 | — | % akcji z interakcją 67 vs 17 | notatka projektu |
| ALAN (2023) | Franka | zmiana otoczenia + niepewność | interakcje → zadania z obrazu-celu | < 150 trajektorii | — | sukces zero-shot | notatka projektu |
| MEDAL++ (2023) | Franka | para do przodu/wstecz, VICE | 4 zadania | 10–30 h/zadanie | interwencja ~1×/h | sukces 50 prób | [PEŁNY] |
| RoboFuME (2023) | **WidowX 250** | para zadanie/reset, sędzia VLM | 5 zadań | 2–4 h | ręcznie co 15–35 epizodów | sukces | [PEŁNY częśc.] |
| AutoRT (2024) | 53 roboty mobilne | zadania od LLM + konstytucja | dane, nie umiejętność | 77 tys. epizodów, 7 mies. | ludzie, 1 na 3–8 robotów | różnorodność osadzeń | [PEŁNY częśc.] |
| AutoEval (2025) | **WidowX 250** | ocena, nie uczenie | — | ~850 epizodów/24 h | polityki resetu > 95% | korelacja z ręczną 0,942 | [PEŁNY częśc.] |
| PlayWorld (2026) | DROID (Franka) | zadania od VLM | model świata | do 8 h ciągle; 30 h | VLM przyciąga obiekty od krawędzi | t-SNE CLIP | [PEŁNY częśc.] |

### Inferences
- Ciekawość na prawdziwym sprzęcie **prawie zawsze była mierzona pokryciem** (komórki siatki, % interakcji, różnorodność osadzeń), a umiejętność — dopiero osobnym testem z celem podanym z zewnątrz. Dla E9 to oznacza dwie osobne krzywe: pokrycie/błąd modelu (bez sędziego) i sukces na 50 celach (sędzia tylko do oceny) [WNIOSEK].
- Skala budżetu E9 (250–2000 pchnięć, 3,5–8 h) mieści się **w tym samym rzędzie wielkości co VPG (< 2000 akcji ≈ 5,5 h)** i jest ok. **10× mniejsza** niż przebieg IMGEP na Poppy (20 tys. ruchów). Prace z ciekawością (IMGEP, SAGG-RIAC) pracowały na parametrach ruchu i ręcznie wybranych liczbach (położenie obiektu), nie na pikselach — tak jak E9 [WNIOSEK].
- Najbliższy historyczny układ do SO-101: SAGG-RIAC (tanie, zaszumione serwa + kamera z góry + znaczniki) i Poppy (druk 3D, tanie serwa Dynamixel/podobne — typ serw nie sprawdzony). Oba **nie podają zużycia serw** [WNIOSEK + luka].
- R3L pokazuje drugie, praktyczne zastosowanie ciekawości: **ciekawość jako mechanizm resetu** (zwiększa różnorodność stanów startowych). Dla E9 można to wykorzystać — pchnięcia „ciekawe” same rozpraszają klocek po tacy, więc mniej potrzeba skryptowego „pchnij do środka” [WNIOSEK — do sprawdzenia].

### Gaps
- Playground Experiment: czas trwania, liczba akcji i przebiegów — NIE ZNALAZŁEM (źródła poza dozwoloną siecią: www.cs.swarthmore.edu, adapt.informatik.hu-berlin.de; trzeba je dopuścić w ustawieniach sieci sesji, żeby doczytać).
- IMGEP: niezgodność „20k” (dyskusja) i „100k iterations” (opis Rys. 14) w samej pracy — nie rozstrzygnięta; czas trwania na robocie tylko z podpisu zdjęcia („kilka godzin”, ~5 s/ruch).
- R3L: niezgodne godziny (17 h vs 5 h dla zaworu) między podpisami rysunków.
- Plan2Explore na prawdziwym robocie, MEDAL/VaPRL (symulacja?) — nie sprawdzone w tej rundzie.

## 2. Tanie ramiona (SO-100/101, Koch, WidowX, uArm, LoCoBot): czy ktoś robił ciekawość lub autonomiczną eksplorację?

### Takeaway
**Ciekawości / motywacji wewnętrznej na SO-100/101, Koch, uArm ani LoCoBot NIE ZNALAZŁEM.** Na tanich ramionach jest tylko autonomiczna *praktyka* lub *ocena* z resetami — głównie WidowX 250 (RoboFuME 2–4 h, AutoEval 24 h) i jedna praca na SO-101 bez uczenia (51 min). Historycznie ciekawość na tanim sprzęcie robił zespół Oudeyera (Poppy, ramię z „low quality motors”). E9 byłby pierwszym znanym mi pomiarem ciekawości na SO-101.

### Cited Findings
- Zapytania API arXiv (9 XII 2026, po streszczeniach): `curiosity AND "low-cost" AND robot` → 2 wyniki, żaden o ramieniu (nawigacja, edukacja); `"intrinsic motivation" AND "real robot" AND arm` → **0**; `"autonomous exploration" AND (WidowX OR LoCoBot OR SO-100 OR SO-101 OR Koch)` → **0**; `(LeRobot OR "SO-ARM100" OR "SO-100" OR "SO-101") AND (autonomous OR exploration OR self-supervised)` → 9 wyników, **żaden** o ciekawości ani uczeniu od zera (teleoperacja VR, sprzątanie toalety, podwodne ramiona, tutorial) — [arXiv API](https://export.arxiv.org/api/query?search_query=abs:%22intrinsic+motivation%22+AND+abs:%22real+robot%22+AND+abs:arm)
- Wcześniejsza notatka projektu: z 34 prac z „SO-101” żadna nie uczy od zera na robocie; `"SO-100" AND reinforcement` → 0 — [`rl_od_zera_na_prawdziwym_robocie.md`, S15]
- **SO-101 — „Practice Is Not Free”** (arXiv 2611.19979, 2026): dwie zamrożone polityki ACT resetujące się nawzajem, **51 min** czasu robota, księga kosztów (czas, suma drogi kątowej stawów jako zastępnik zużycia, interwencje) — [notatka projektu](https://arxiv.org/abs/2611.19979)
- **WidowX 250 — RoboFuME:** 2–4 h autonomii, ręczne poprawki co 15–35 epizodów, przerwania przy przekroczeniu momentu (1.8) — [arXiv](https://arxiv.org/html/2310.15145)
- **WidowX 250 — AutoEval:** ~850 epizodów/24 h, 3 interwencje/24 h, przegrzewanie po ~8 h (1.9) — [arXiv](https://arxiv.org/html/2503.24278)
- **Ramię 8 DOF z tanimi silnikami (2013):** SAGG-RIAC, 10 000 mikro-ruchów, kamera z góry + ARToolKit, szum ruchu 20% (1.4) — [arXiv](https://arxiv.org/abs/1301.4862)
- **Poppy Torso / Ergo (druk 3D, open source):** IMGEP, 20 tys. iteracji na Raspberry Pi 3 (1.1) — [arXiv](https://arxiv.org/abs/1708.02190)

### Inferences
- Brak prac nie dowodzi, że to niemożliwe — raczej, że społeczność tanich ramion skupia się na imitacji i VLA. Dla E9 oznacza to, że **nie ma z czym porównać liczb wprost**; najbliższe punkty odniesienia to VPG (pchanie, ~5,5 h, UR5) i AutoEval (praca ciągła WidowX) [WNIOSEK].
- Algorytm ciekawości dla E9 może być lekki: IMGEP liczył się na Raspberry Pi 3, a zespół 5 małych MLP na liczbach (x, y, θ) to ułamek tego, co liczył CEE-US na GPU [WNIOSEK].

### Gaps
- Koch, uArm, LoCoBot z ciekawością — NIE ZNALAZŁEM (osobnych zapytań o „uArm” i „Koch” poza zapytaniem łącznym nie robiłem).
- Czy zabawa w TAP (2607.02466) była zbierana autonomicznie na prawdziwym WidowX — tylko abstrakt.

## 3. Resety i bezpieczeństwo przy wielogodzinnej pracy bez nadzoru; zużycie i grzanie serw hobbystycznych

### Takeaway
W literaturze są cztery sposoby na resety bez człowieka: **geometria** (arena nachylona do środka — Poppy), **skrypt lub polityka resetu** (AutoEval > 95%, para do przodu/wstecz w MEDAL++ i RoboFuME), **ciekawość jako reset** (R3L) i **nadzorca VLM**, który każe przyciągnąć obiekt znad krawędzi (PlayWorld). Mimo to człowiek wciąż interweniuje: od **3 razy na dobę** (AutoEval, scena ocenowa) przez **~1 raz na godzinę** (MEDAL++) do **co 15–35 epizodów** (RoboFuME). O grzaniu tanich serw są dwie twarde liczby: WidowX przegrzewa się po **~8 h** (przerwa 20 min co 6 h) i raport z SO-ARM100: **60 °C po 50 min, 71 °C po ~110 min** ruchu ±90°, próg ochrony 70 °C bez zaobserwowanego automatycznego wyłączenia.

### Cited Findings
**Geometria i stół**
- Arena z piłką „slightly sloped so that the ball comes close to the center at the end of a movement”; rozpraszacze resetowane po każdym ruchu — [Forestier i in., arXiv 1708.02190](https://arxiv.org/abs/1708.02190) [PEŁNY]
- W symulacji CEE-US stół zastąpiono dużą płaszczyzną, żeby obiekty nie spadały — mimo to bywały wypychane poza zasięg — [arXiv 2206.11403](https://arxiv.org/html/2206.11403) [PEŁNY]
- Szuflada i szmatka przyklejone taśmą; folia na zlewie przeciw klinowaniu chwytaka — [AutoEval](https://arxiv.org/html/2503.24278) [PEŁNY częśc.]
- „Tace o pochyłych ściankach” dla pchania lub chwytania w pracach z uczeniem z samonadzoru — **NIE ZNALAZŁEM** w przeczytanych tekstach (jedyny przykład nachylenia to arena piłki u Forestiera).

**Polityki resetu i nadzór**
- AutoEval: polityki resetu > 95%, 3 interwencje/24 h, ~1 min każda; interwencje z powodu: obiekt poza zasięgiem, obiekt wypadł z obszaru, uszkodzenie sceny lub robota, awaria silnika i opadnięcie ramienia — [arXiv 2503.24278](https://arxiv.org/html/2503.24278) [PEŁNY częśc.]
- MEDAL++: pierwsze 30 min resety ręczne (różnorodność), potem ~1 interwencja/h; ramię do stałej pozycji co 1000 kroków przeciw osobliwościom — [arXiv 2303.01488](https://arxiv.org/html/2303.01488) [PEŁNY]
- RoboFuME: zmiana zadanie↔reset po sukcesie wg VLM albo po 150 krokach; ręczne poprawki co 15–35 epizodów — [arXiv 2310.15145](https://arxiv.org/html/2310.15145) [PEŁNY częśc.]
- R3L: bez resetów agent „stuck at the goal”; kontroler zaburzeń uczony RND rozwiązuje to lepiej niż uczony reset do jednego stanu — [arXiv 2004.12570](https://arxiv.org/abs/2004.12570) [PEŁNY]
- PlayWorld: VLM wykrywa dryf obiektu ku krawędzi zasięgu i każe go przyciągnąć; limity na każdy staw — [arXiv 2603.09030](https://arxiv.org/html/2603.09030) [PEŁNY częśc.]
- VPG: obszar roboczy 0,4482 m; po opróżnieniu ponowny wysyp 30 obiektów — [arXiv 1803.09956](https://arxiv.org/abs/1803.09956) [PEŁNY]

**Bezpieczeństwo**
- AutoRT: pauza po przekroczeniu progu siły w stawie, fizyczny wyłącznik awaryjny, roboty w zasięgu wzroku człowieka (chyba że za barierką), usuwanie ostrych i ciężkich przedmiotów; konstytucja i filtr podnoszą odsetek bezpiecznych zadań z 27% do 83% — [arXiv 2401.12963](https://arxiv.org/html/2401.12963) [PEŁNY częśc.]
- AutoEval: granica obszaru w x, y, z; limit wysiłku stawów; restart stawów w bezpiecznej pozycji po błędzie — [arXiv 2503.24278](https://arxiv.org/html/2503.24278)
- RoboFuME: przerwanie epizodu po przekroczeniu maksymalnego momentu (krawędzie zlewu) — [arXiv 2310.15145](https://arxiv.org/html/2310.15145)

**Serwa hobbystyczne: grzanie i ochrona**
- WidowX 250: silniki „overheat” po ok. 8 h → przerwa **20 min co 6 h** — [AutoEval, sekcja 5.3](https://arxiv.org/html/2503.24278) [PEŁNY częśc.]
- Feetech STS3215 (SO-ARM100), zgłoszenie użytkownika (14 X 2025, tytuł o luzie ~1° w przekładni): obciążenie statyczne 1 kg na ramieniu 15 cm → **48 °C po 10 min**, stabilnie > 1 h; podnoszenie 1,5 kg na 10 cm → **+15 °C po 10 min**, przeciążenie przy 2 kg; ruch ciągły ±90° od 48 °C → **60 °C po 50 min**, plateau 20 min, potem **71 °C po ~110 min** („overheating”); „Overheat protection threshold: 70 °C”, ale „**No active thermal shutdown observed — manual cutoff required near 70 °C**”; przyspieszenie (rejestr) **2 → przegrzanie, 5 → stabilnie ~60 °C** — [GitHub SO-ARM100 #134](https://github.com/TheRobotStudio/SO-ARM100/issues/134) [PEŁNY, ale jeden użytkownik, bez metodyki]
- LeRobot (kod `so_follower.py`, gałąź main, odczyt 9 XII 2026): ograniczenia ochronne ustawiane **tylko dla chwytaka**: `Max_Torque_Limit` 500 („50% of max torque to avoid burnout”), `Protection_Current` 250 („50% of max current”), `Overload_Torque` 25 („25% torque when overloaded”); dla wszystkich stawów jest opcjonalne `max_relative_target` (przycinanie skoku pozycji na krok) — [lerobot so_follower.py](https://raw.githubusercontent.com/huggingface/lerobot/main/src/lerobot/robots/so_follower/so_follower.py) [PEŁNY]
- SO-101 pod nagrzaniem: „the motors gradually heat up, current saturates near contact, voltage sags under load, thus the same policy action can produce a weaker, delayed, or noisier motion”; korekta z telemetrii (temperatura, prąd, napięcie) +10–15% sukcesu — [TeAR, arXiv 2609.36182, z notatki projektu `sim2real_identyfikacja_tanie_serwa.md`]
- Forum (roboticscenter.ai) o przegrzewaniu SO-101 w szkołach i porada „chłodzić serwa między długimi sesjami” — [forum](https://www.roboticscenter.ai/en/forum/posts/so-101-servo-overheating-and-current-limit-settings-for-educators-schools-intermediate) [SNIPPET, niska wiarygodność]
- Karta katalogowa STS3215 (Seeed) — ochrona przed przeciążeniem i nadprądem, monitorowanie temperatury — [Seeed PDF](https://files.seeedstudio.com/Bazaar/product_pdf/108090023.pdf) [SNIPPET; progu temperatury od producenta NIE ZNALAZŁEM]

### Inferences
- Dla SO-101 trzeba założyć, że **automatyczne wyłączenie termiczne może nie zadziałać** (raport #134) — więc temperatura musi być czytana i pilnowana programowo, a nie zostawiona serwu [WNIOSEK].
- Rytm przerw: WidowX (serwa Dynamixel) wytrzymywał ~8 h; STS3215 przy ciągłym ruchu doszedł do 60 °C w 50 min i do 71 °C w ~110 min. Pchanie klocka to małe obciążenie, ale ciągłe — rozsądny **start to bloki 45–60 min pracy + 15–20 min chłodzenia**, a potem wydłużanie na podstawie własnej krzywej temperatury [WNIOSEK].
- Grzanie zmienia dynamikę („weaker, delayed, or noisier motion”), więc **ciekawość może gonić dryf termiczny** zamiast klocka: model w przód przestaje się zgadzać, bo zmieniło się ciało, nie świat. To nowe, specyficzne dla tanich serw źródło „szumu telewizora” [WNIOSEK].

### Gaps
- Dane o **zużyciu przekładni** (wzrost luzu po N godzinach) dla STS3215 — NIE ZNALAZŁEM; #134 mówi o ~1° luzu na nowym serwie, bez przebiegu w czasie.
- Oficjalny próg temperatury i zachowanie po jego przekroczeniu w dokumentacji Feetech — NIE ZNALAZŁEM.
- Częstość interwencji w PlayWorld — NIE ZNALAZŁEM.

## 4. Jak mierzono postęp i jakie były typowe porażki na sprzęcie

### Takeaway
Postęp ciekawego robota mierzono na pięć sposobów: **pokrycie** (komórki siatki — IMGEP), **odsetek interakcji** (Disagreement 67% vs 17%; CEE-US odsetek kroków z ruchem obiektu), **różnorodność** (osadzenia językowe/CLIP — AutoRT, PlayWorld), **sukces zero-shot na celu podanym z zewnątrz** (CEE-US, ALAN) i **sukces po treningu z ręcznie ustawionych stanów** (R3L, MEDAL++). Porażki powtarzają się: niepewność **przy ścianach i w rogach**, **wypychanie obiektów poza zasięg**, **utknięcie** (w celu albo w powtarzanej akcji), **rozpraszacze i szum** oraz **awarie silnika**.

### Cited Findings
**Miary**
- IMGEP: % odwiedzonych komórek siatki położeń końcowych każdego obiektu (100×100 w 2D); test Welcha między warunkami — [arXiv 1708.02190](https://arxiv.org/abs/1708.02190)
- CEE-US: udział kroków w kategoriach „agent w wolnej przestrzeni / przy ścianie / rusza się 1 obiekt / ≥ 2 obiekty”; potem sukces zero-shot (pchanie 4 obiektów: 0,70 vs 0,08 po 100 iteracjach) — [arXiv 2206.11403](https://arxiv.org/html/2206.11403)
- AutoRT: różnorodność językowa (L2 osadzeń USE 1,137 vs 1,073) i wizualna (CLIP + k-średnich, k = 1000) — [arXiv 2401.12963](https://arxiv.org/html/2401.12963)
- R3L: „direct performance metrics cannot be measured during training due to the lack of object instrumentation” → ocena po treningu z 8 stanów (zawór co 45°), koraliki ustawiane ręcznie — [arXiv 2004.12570](https://arxiv.org/abs/2004.12570)
- VPG: sukces w ruchomym oknie ostatnich 200 prób chwytu — [arXiv 1803.09956](https://arxiv.org/abs/1803.09956)
- „Practice Is Not Free”: księga kosztów — czas ścienny, suma drogi kątowej stawów, interwencje — [arXiv 2611.19979](https://arxiv.org/abs/2611.19979) (z notatki projektu)

**Porażki**
- **Ściany przyciągają niepewność:** zespół MLP w CEE-US miał „pronounced uncertainty at the walls”, co prowadziło do zachowań przy ścianach — [arXiv 2206.11403](https://arxiv.org/html/2206.11403)
- **Wypychanie poza zasięg:** CEE-US (gęsta nagroda wypycha klocki poza zasięg; obiekty wyrzucane mimo płaszczyzny zamiast stołu); RoboFuME (polityki BC przepychały cukierki na krawędź tacy); AutoEval (obiekt poza zasięgiem / wypadł z obszaru) — [CEE-US](https://arxiv.org/html/2206.11403), [RoboFuME](https://arxiv.org/html/2310.15145), [AutoEval](https://arxiv.org/html/2503.24278)
- **Utknięcie:** R3L — bez resetów agent tkwi w celu i nie zbiera różnorodnych danych; VPG — deterministyczna polityka powtarza tę samą akcję, gdy scena się nie zmienia; MEDAL++ — robot „może utknąć” przez słabą eksplorację; osobliwości ramienia — [R3L](https://arxiv.org/abs/2004.12570), [VPG](https://arxiv.org/abs/1803.09956), [MEDAL++](https://arxiv.org/html/2303.01488)
- **Rozpraszacze:** w IMGEP 8 z 15 obiektów było niekontrolowalnych (losowo ruszające się roboty Ergo); AMB z postępem w uczeniu je omijał, płaska przestrzeń celów (FRGB) prawie nic nie odkryła — [arXiv 1708.02190](https://arxiv.org/abs/1708.02190)
- **Szum silników:** SAGG-RIAC — przy 20% szumie ruchu system wraca do „już odwiedzonych” rejonów, bo tam kompetencja wciąż rośnie — [arXiv 1301.4862](https://arxiv.org/abs/1301.4862)
- **Awaria sprzętu:** „a motor failed and the robot fell on the table” (AutoEval); przekroczenie momentu przy krawędziach zlewu (RoboFuME); przegrzewanie po ~8 h (AutoEval) — [AutoEval](https://arxiv.org/html/2503.24278), [RoboFuME](https://arxiv.org/html/2310.15145)
- **Fałszywe sędziowanie:** sędzia VLM w RoboFuME — 59,8–81,3% fałszywych negatywów (E9 nie ma sędziego w pętli, więc to dotyczy tylko oceny) — [arXiv 2310.15145](https://arxiv.org/html/2310.15145)

### Inferences
- E9 powinien z góry raportować **trzy warstwy miar**: (1) bez sędziego: pokrycie stanów klocka (x, y, θ) w siatce i błąd modelu w przód na stałym, odłożonym zbiorze pchnięć; (2) „zamiłowanie do nauki”: postęp w uczeniu per rejon (spadek błędu w czasie) i udział pchnięć w rejonach, gdzie błąd spada, wobec rejonów, gdzie nie spada (szum); (3) z sędzią tylko do oceny: sukces na 50 celach [WNIOSEK].
- Przewidywalne pułapki w E9: niezgoda zespołu będzie największa **przy ściankach tacy, w rogach, na brzegach obrazu kamery** (zniekształcenie obiektywu, gorsza detekcja) i **przy kontakcie palca z klockiem pod kątem** — nie wszystkie z tych miejsc są „ciekawe” w dobrym sensie [WNIOSEK].

### Gaps
- Bezpośredniego pomiaru „ciekawość przyciągnięta przez szum czujnika na prawdziwym ramieniu” z liczbami (poza Disagreement 1% dla REINFORCE w notatce projektu) — NIE ZNALAZŁEM.

## 5. Lista kontrolna: E9 na prawdziwym SO-101 przez kilka godzin [PROPOZYCJA — nie wynik, nic z tego nie było testowane]

### Takeaway
Zalecany układ: **taca z niskim rantem i ściankami lekko pochylonymi do środka, programowa granica ruchu wewnątrz tacy, pomiar temperatury każdego serwa co ≤ 1 s z twardym progiem poniżej 70 °C, bloki pracy z przerwami na chłodzenie, automatyczne „pchnij do środka” + alarm zamiast cichej kontynuacji, i dziennik każdego pchnięcia z telemetrią**. Pierwsze uruchomienie z człowiekiem przy stole; dopiero potem bloki bez nadzoru.

### Cited Findings (podstawy poszczególnych punktów)
- Nachylona arena wraca obiekt do środka (Poppy/IMGEP); VLM przyciąga obiekty od krawędzi (PlayWorld); skryptowe lub wyuczone resety > 95% (AutoEval) — sekcje 1.1, 1.9, 1.10.
- Granica obszaru x/y/z, limit wysiłku, restart stawów w bezpiecznej pozycji (AutoEval); próg siły → pauza, wyłącznik awaryjny (AutoRT) — sekcja 3.
- Przegrzanie: WidowX ~8 h → 20 min/6 h; STS3215 60 °C/50 min, 71 °C/~110 min, brak zaobserwowanego automatycznego wyłączenia — sekcja 3.
- Pozycja startowa ramienia co 1000 kroków (MEDAL++); 30 min ręcznych resetów na start (MEDAL++) — sekcja 1.2.
- Ściany przyciągają niezgodę (CEE-US); utknięcie przy powtarzanej akcji (VPG) — sekcja 4.

### Inferences — lista kontrolna

**A. Sprzęt i scena**
1. **Taca:** płaska mata z 4 znacznikami ArUco w narożnikach, otoczona rantem ok. 1,5–2 cm (wyższym niż palec pchający nad matą), ścianki od wewnątrz pochylone do środka (np. listwa trójkątna), żeby klocek przy ściance zsuwał się do środka — analogia do areny Forestiera, nie sprawdzone dla klocka. Taca przykręcona lub przyklejona do stołu (AutoEval kleił obiekty taśmą).
2. **Klocek:** lekki, płaski, matowy, w kolorze kontrastowym z matą, ze znacznikiem ArUco na górze (x, y, θ bez zgadywania kąta z maski). Zapasowy identyczny klocek pod ręką.
3. **Końcówka:** sztywny „palec” do pchania albo zamknięty chwytak; chwytak nie musi trzymać siły przez godziny (w LeRobot ochrona prądowa jest ustawiana tylko dla chwytaka — dla pozostałych stawów nie).
4. **Kamera z góry (telefon):** statyw niezależny od stołu z ramieniem, **ręczna ekspozycja, ostrość i balans bieli**, stałe sztuczne światło, zasłonięte okno. Co klatkę sprawdzaj, czy 4 znaczniki mają te same współrzędne co przy kalibracji (przesunięty telefon = pauza).
5. **Kamera na nadgarstku:** tylko zapis i wykrywanie kontaktu/zablokowania; nie jako wejście ciekawości w pierwszej wersji (piksele to więcej „szumu telewizora”).
6. **Zasilanie i wyłącznik:** fizyczny wyłącznik zasilania serw w zasięgu ręki; programowy „kill” (torque off) z telefonu/klawisza.

**B. Granice ruchu (programowe)**
7. Wielokąt dozwolonych pozycji końcówki = wnętrze tacy minus margines (np. 2 cm); wysokość palca w stałym pasie nad matą; każdy cel IK spoza wielokąta jest odrzucany przed wysłaniem (wzór: granica x/y/z w AutoEval).
8. `max_relative_target` (przycinanie skoku pozycji na krok) włączone dla wszystkich stawów; łagodniejsze przyspieszenie (w raporcie #134 przyspieszenie 2 przegrzewało, 5 dawało ~60 °C — sprawdzić u siebie).
9. Pozycja „dom” co N pchnięć (np. co 50; MEDAL++ co 1000 kroków) i porównanie odczytu enkoderów z oczekiwanym — rosnąca różnica = luz, poślizg kalibracji albo nagrzanie.

**C. Resety bez człowieka**
10. Klocek < 3 cm od ścianki → skryptowe „pchnij do środka” (jest już w planie E9), zapisane jako dane z flagą `reset`.
11. Ten sam rejon / to samo pchnięcie wybrane przez ciekawość więcej niż X razy z rzędu albo > Y% z ostatnich 100 → wymuś pchnięcie losowe i oznacz (pułapka ścian z CEE-US, powtarzanie z VPG).
12. Brak zmiany położenia klocka po K kolejnych pchnięciach (np. 3) → najpierw „dom” + pchnięcie do środka, potem alarm.
13. Pierwsze 30 min: człowiek przy stole i ręczne przestawianie klocka dla różnorodności (jak MEDAL++); potem bloki bez nadzoru z obserwacją zdalną (wideo).

**D. Warunki zatrzymania (pauza + powiadomienie, nie ciche ponawianie)**
14. **Temperatura** dowolnego serwa ≥ 60 °C → pauza do ≤ 45 °C; ≥ 65 °C → twarde zatrzymanie i zdjęcie momentu (próg ochrony wg #134 to 70 °C, a wyłączenia nie zaobserwowano). Progi do ustalenia z własnej krzywej z biegu próbnego.
15. **Rytm pracy:** start od bloków 45–60 min + 15–20 min chłodzenia; wydłużać tylko na podstawie zapisanej krzywej temperatury (WidowX: 20 min co 6 h — tańsze serwa mogą potrzebować częściej).
16. **Obciążenie/prąd:** przekroczenie progu dłużej niż ~0,5 s → wycofanie ramienia (zablokowanie o ściankę lub klocek); błąd śledzenia |zadana − odczytana pozycja| powyżej progu → to samo.
17. **Napięcie** spada poniżej progu → stop (spadki napięcia pod obciążeniem opisane dla SO-101 w TeAR).
18. **Wizja:** klocek niewidoczny > N klatek, poza wielokątem tacy, przewrócony (znacznik niewidoczny), znaczniki maty przesunięte → pauza.
19. **Błąd komunikacji z serwem** albo nagły spadek ramienia (AutoEval: „motor failed and the robot fell”) → zdjęcie momentu, alarm.
20. Budżet osiągnięty (np. 250 / 500 / 1000 / 2000 pchnięć z planu E9) → zatrzymanie i ocena na 50 celach.

**E. Co zapisywać**
21. **Na każde pchnięcie:** czas, nr, uczeń (LOSOWE / PRZYPISANIE / CIEKAWOŚĆ / HEURYSTYKA / POMIESZANE), ziarno; stan klocka przed i po (x, y w mm, θ w °, pewność detekcji, błąd reprojekcji znaczników); parametry pchnięcia (punkt styku, kierunek, długość, wysokość); zadane i zmierzone pozycje stawów (np. 30–50 Hz) i maks. błąd śledzenia; flagi: `reset`, `przy_ściance`, `brak_zmiany`, `wymuszone_losowe`.
22. **Ciekawość:** 5 przewidywań zespołu dla wybranego pchnięcia (średnia, wariancja), statystyki niezgody wśród kandydatów (maks., mediana), a po fakcie błąd każdego modelu w mm — żeby oddzielić „niezgodę, która maleje” od „niezgody, która stoi” (szum).
23. **Telemetria serw** (≥ 1 Hz, każdy staw): temperatura, obciążenie/prąd, napięcie; plus temperatura otoczenia raz na blok.
24. **Co godzinę / co blok:** pokrycie siatki stanów klocka (np. 1 cm × 1 cm × 15°), błąd modelu w przód na **stałym zbiorze odłożonych pchnięć**, postęp w uczeniu per rejon tacy, udział pchnięć przy ściankach.
25. **Księga kosztów:** czas ścienny, suma drogi kątowej stawów (zastępnik zużycia jak w „Practice Is Not Free”), liczba i czas interwencji z przyczyną (AutoEval podaje ~1 min na interwencję — dobry wzorzec raportu), czas pauz termicznych.
26. **Wideo** z kamery z góry (niski fps) przez cały bieg — do analizy porażek po fakcie.

**F. Układ porównania odporny na dryf sprzętu**
27. Uczniów (LOSOWE vs CIEKAWOŚĆ itd.) prowadzić w **przeplatanych blokach** (np. ABAB po 30 min) albo na zmianę dniami, z temperaturą jako zmienną zapisywaną — inaczej różnica może wynikać z nagrzania serw, a nie z ciekawości.
28. Kontrola „szumu telewizora”: 50 klatek nieruchomego klocka na start każdego bloku → szum detekcji w mm i stopniach; niezgoda zespołu poniżej tego poziomu nie powinna przyciągać pchnięć (próg).
29. Przed prawdziwym ramieniem: ten sam protokół w bliźniaku MuJoCo (plan E9), z wstrzykniętym szumem detekcji i dryfem wzmocnienia serwa, żeby sprawdzić, czy ciekawość nie goni dryfu.

### Gaps
- Wszystkie progi (60/65 °C, bloki 45–60 min, K = 3, 2 cm marginesu, 1,5–2 cm rantu) są **wymyślone tutaj** na podstawie powyższych źródeł — trzeba je ustalić w biegu próbnym i wpisać do prerejestracji.
- Nie sprawdziłem, które rejestry Feetech (temperatura, obciążenie, napięcie) LeRobot odczytuje domyślnie i z jaką częstotliwością da się je czytać bez spowalniania pętli sterowania.
- Nie znalazłem pracy, która mierzyłaby, jak pochylone ścianki wpływają na dynamikę pchania płaskiego klocka — to trzeba sprawdzić w symulacji przed budową tacy.

---
*Głębokość lektury:* [PEŁNY] — Forestier i in. (IMGEP, sekcje 4.1–4.3, Tab. 1, dyskusja), SAGG-RIAC (sekcja 3.10 i spis eksperymentów), R3L (sekcje 3–6, dodatek C.2), VPG (metoda, V-C/D), MEDAL++ (eksperymenty), przegląd Oudeyer 2018 (rozdz. 5), zgłoszenie SO-ARM100 #134, kod LeRobot `so_follower.py`. [PEŁNY częściowo] — AutoRT, AutoEval, PlayWorld, RoboFuME, CEE-US (pierwsze 100 tys. znaków). [ABS] — TAP (2607.02466). [SNIPPET] — forum roboticscenter.ai, karta Seeed STS3215, AIBO ERS-210. Niedostępne z tej sesji: www.cs.swarthmore.edu, adapt.informatik.hu-berlin.de (Playground Experiment w oryginale); API GitHub dla TheRobotStudio/SO-ARM100 (użyto strony WWW).
