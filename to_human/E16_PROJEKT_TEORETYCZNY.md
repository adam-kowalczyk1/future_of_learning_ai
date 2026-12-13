# E16 — jak zastąpić ręcznie zaprojektowaną regułę „learning progress” mechanizmem, którego system uczy się sam (projekt i krytyka, bez implementacji)

Stan: analiza teoretyczna. Nic nie jest zaimplementowane ani wytrenowane. Oznaczenia: **[ZNANE]** opisane w literaturze, **[MOŻE ORYGINALNE]** kombinacja, której nie znalazłem (po kilku przeszukaniach Lacuna; mogłem coś przeoczyć), **[SPEKULACJA]** bez podstaw empirycznych.

## 0. Co dokładnie jest „ręczne” w E9/E15
W LP/K3 człowiek zadał: (a) podział świata na 16 rejonów, (b) miarę postępu (spadek kosztu osiągnięcia celu w ostatnich 10 próbach × brak kompetencji), (c) rozkład wyboru rejonu (proporcjonalnie do postępu, 20% losowo), (d) cel jako punkt w rejonie, (e) wybór pchnięcia przez przeszukanie modelu. Uczy się tylko model w przód. **Reguła wyboru doświadczeń jest stała i niewyuczona.** E16 pyta, jak to zastąpić czymś, czego system uczy się sam, i czy to cokolwiek poprawi.

## 1. Propozycje (od najprostszej)
**P-A. Polityka eksploracji uczona jak zwykła polityka (RL na nagrodzie „zysk wiedzy”).**
- Wejście: stan klocka i skrót własnej wiedzy (np. niepewność modelu w okolicy). Wyjście: pchnięcie albo cel.
- Nagroda: spadek błędu modelu na stałym, własnym zbiorze kontrolnym po nauczeniu się na tym pchnięciu. [ZNANE: Plan2Explore, *Adapting Behaviour via Intrinsic Reward*, *Is Curiosity All You Need?*; w wersji uczonej „zysku z uczenia”: meta-gradienty i ewolucja nagród wewnętrznych — *Found by Search, Broken by a Shortcut* 2026 pokazuje, że wyszukane nagrody wewnętrzne przenoszą się słabo i bywają oszukiwane.]
- Zaleta: najbliżej tego, co mamy. Wada: nagroda jest wciąż ręcznie wybrana (zysk wiedzy), a „zysk” może być oszukany (ruch, który psuje zbiór kontrolny).

**P-B. Uczona metapolityka w kontekście (sieć sekwencyjna czyta własną historię, jak RL² albo ICPE).**
- Jedna sieć dostaje cały przebieg (pchnięcia, skutki) i wybiera następne pchnięcie; uczona na wielu światach z nagrodą za jakość wiedzy na końcu epizodu. Eksploracja i uczenie „w głowie” nie wymagają osobnego modułu. [ZNANE: Duan 2016, Wang 2016 (RL²), ICPE ICLR 2026 dla eksperymentów, Raventós 2023 o progu różnorodności zadań.]
- Wada: to właśnie ta budowa nie korzystała z pojedynczych odpowiedzi w Pracowni (E14). Wymaga bardzo wielu światów (wiele zmian fizyki na epizod).

**P-C. Uczony predyktor „wartości doświadczenia” (głowa, która przewiduje, ile model się nauczy z danego pchnięcia).**
- Mała sieć uczona, żeby przewidywać spadek błędu modelu po dodaniu pchnięcia; wybór pchnięć o największej przewidywanej wartości. To uczona wersja LP: zamiast „rejonów” sieć uczy się ciągłej mapy postępu. [ZNANE w pokrewnych postaciach: wartość informacji z modelu (BALD, EIG), LP z funkcją aproksymowaną; MAX, Plan2Explore.]
- Zaleta: łatwa do przetestowania wprost wobec LP z E9. Wada: potrzebuje własnego sygnału uczącego (spadek błędu jest szumny).

**P-D. Uczenie sposobu aktualizowania wiedzy (uczona reguła nauki / uczony optymalizator).**
- Zamiast stałych 12 kroków Adama sieć mała (lub hiper-sieć) proponuje zmianę wag modelu po każdym pchnięciu, uczona na wielu światach, by po kilku pchnięciach model był dobry. [ZNANE: Andrychowicz 2016, Li i Malik 2017, Metz (learned optimizers), „Can learned optimization make RL less difficult” 2024, „Discovering General RL Algorithms” 2023.]
- Wada: ciężkie, wymaga rodziny światów, ma sens dopiero po P-B lub P-C.

**P-E. Pamięć epizodyczna (powtórka i pobieranie podobnych doświadczeń).**
- Model dostaje dostęp do przechowanych przypadków (pchnięcie → skutek) z poprzednich światów i wybiera te, które pasują do obecnego stanu, np. przez pobieranie najbliższych sąsiadów. [ZNANE: Neural Episodic Control, *Latent learning: episodic memory complements parametric learning* 2025 — dokładnie o doświadczeniach używanych elastycznie w nowych zadaniach.]
- Dla nas: po zmianie świata pamięć pozwoliłaby zobaczyć, które stare przypadki jeszcze pasują, a które zmieniły się. To jest naturalny test „wiedza kontra strategia”.

**P-F. Model świata i eksperymenty wyobrażone.**
- Zanim ramię wykona pchnięcie, sieć sprawdza w modelu (5 sieci) kilkaset kandydatów i wybiera ten z największą spodziewaną informacją (u nas to już robi reguła D z E9, ale niewyuczona). Wyobrażenie pozwala zrobić „eksperyment” bez kosztu prawdziwego pchnięcia. [ZNANE: Dyna, Dreamer, Plan2Explore (planowanie w wyobraźni z niepewnością), *COUNTERMEM* 2026 dla agentów językowych.]
- Ryzyko: model, który nie zna zmiany świata, wyobraża złe skutki (pułapka błędnego modelu).

**P-G. Dwie współpracujące warstwy: szybka intuicyjna i wolniejsza rozumująca.**
- Szybka: sieć polityki wybierająca pchnięcie w ułamku sekundy. Wolna: sieć (lub model językowy) tworząca hipotezy o zmianie świata i proponująca eksperymenty rozróżniające, jak w R4b (tam było to zapisane ręcznie, rozstrzygnięte kodem). [ZNANE: R4b u nas; dwuprocesowe architektury (Kahneman w ML, „System 2” w sieciach); *MemDuet* 2026 (dwuprocesowa pamięć); nasze wyniki: pętla z kamerą wyrównuje przyczyny spoza listy.]
- Wada: model językowy kosztuje; ten w Pracowni nie wymyślał praw spoza listy (G⁺, 0 z 12).

**P-H. Samodzielne formułowanie celów poznawczych (system stawia sobie pytania, nie tylko pchnięcia).**
- Cel to nie punkt w przestrzeni, ale hipoteza do sprawdzenia („czy skutek zależy od punktu styku?”), a nagroda to jej rozstrzygnięcie. [ZNANE w części: *Unsupervised Learning of Efficient Exploration: Pre-training Adaptive Policies via Self-Imposed Goals* ICLR 2026; IMGEP; *GREMLIN* 2026 (generowanie środowisk do meta-uczenia).] **[MOŻE ORYGINALNE]**: cele jako hipotezy o strukturze świata (a nie stany), uczone razem z narzędziem sprawdzania ich w wyobraźni.

## 2. Krytyka i porównanie z prostymi rozwiązaniami
1. **Prosty punkt odniesienia najpierw.** Zanim zbudujemy cokolwiek uczonego, trzeba sprawdzić **stałą regułę o parametrach strojonych na wielu światach** (np. wagi rejonów, 20% losowych, długość serii) wobec LP z E9. Jeśli strojenie 3–4 stałych daje tyle samo co P-C, uczona wersja jest zbędna.
2. **E14 stawia poprzeczkę.** Nasze sieci w Pracowni nie korzystały z pojedynczej odpowiedzi ani wyniku próby (poza kontrolą C). Uczona eksploracja (P-B/P-C) bez umiejętności wykorzystania informacji będzie uczyć się „pytać o to, co nie pomaga”. **Wniosek: najpierw P-E lub P-F (mechanizm wykorzystania), potem uczona eksploracja.**
3. **Nagroda to najsłabsze miejsce** (zob. *Found by Search…*). Każda uczona eksploracja jest tylko tak dobra, jak jej nagroda. „Zysk wiedzy” da się oszukać na wiele sposobów (łatwy zbiór kontrolny, nieprzewidywalne zjawiska). Stąd kontrola „pułapka z losową lampą” w E15-D.
4. **Inspiracja biologiczna nie jest tu argumentem.** Ciekawość u zwierząt i dzieci obejmuje struktury, których nie modelujemy (zabawa, naśladowanie, opiekun). Nie zakładam, że naśladowanie ich da lepszy wynik niż prosta metoda; to trzeba zmierzyć.
5. **Meta-uczenie wymaga różnorodności światów.** Tu mamy 5–7 typów zmian, a w literaturze progi różnorodności są rzędu tysięcy zadań. Przy kilku zmianach uczona eksploracja nauczy się co najwyżej tych kilku. To samo zastrzeżenie dotyczy wniosków z E15.

## 3. Moja kolejność (minimum nowego kodu, maksimum informacji)
1. **E16-0: strojona stała reguła** (siatka na wagach rejonów i serii na zmianach z puli, wzorowana na E15-B i E15-D) — punkt odniesienia dla wszystkich uczonych wersji.
2. **E16-1: uczona głowa „wartość doświadczenia” (P-C)** na 100–200 światach (losowe zmiany tarcia, masy, środka masy, rozmiaru): czy uczona mapa postępu bije LP i strojoną stałą na nowych zmianach.
3. **E16-2: pamięć epizodyczna (P-E) jako wsparcie P-C**: sieć wybiera doświadczenia, a pamięć mówi, które stare przypadki jeszcze pasują.
4. **E16-3 (dopiero po 1–2): wolna warstwa z hipotezami (P-G/P-H)** — zastąpić ręczny słownik przyczyn z R4b hipotezami generowanymi przez małą sieć.
- Czego **nie** robić: P-D (uczony optymalizator) i P-B (pełne RL² w kontekście) przed pozytywnym wynikiem 1–2; są drogie i trudne do zdiagnozowania.

## 4. Co znane, co potencjalnie oryginalne, co spekulacja
| element | status |
|---|---|
| uczona polityka eksploracji z nagrodą „zysk wiedzy” (P-A, P-C) | **[ZNANE]**, w wielu odmianach; u nas nowa jest ocena na jakościowo różnych zmianach i z równym budżetem |
| meta-uczenie w kontekście (P-B) | **[ZNANE]** |
| pamięć epizodyczna do elastycznego ponownego użycia (P-E) | **[ZNANE]** |
| eksperymenty wyobrażone w modelu świata (P-F) | **[ZNANE]** |
| dwuwarstwowość z hipotezami i sprawdzaniem (P-G) | **[ZNANE]** w odmianach; nasza wersja z kodem jako sędzią nie została porównana z uczoną |
| cele jako hipotezy o strukturze świata, uczone razem z ich sprawdzaniem (P-H) | **[MOŻE ORYGINALNE]** |
| że uczona eksploracja da „coraz skuteczniejsze mechanizmy poznawania” bez żadnej ręcznej reguły | **[SPEKULACJA]**; E14 i E15 nie pokazały nawet, że przeniesienie nauczonej strategii działa |

Źródła (Lacuna): [Found by Search, Broken by a Shortcut](https://lacuna.tiptreesystems.com/work/found-by-search-broken-by-a-shortcut-transfer?utm_source=claude&utm_medium=mcp), [Can In-Context Learning Support Intrinsic Curiosity?](https://lacuna.tiptreesystems.com/work/can-in-context-learning-support-intrinsic-curiosity?utm_source=claude&utm_medium=mcp), [Adapting Behaviour via Intrinsic Reward](https://lacuna.tiptreesystems.com/work/adapting-behaviour-via-intrinsic-reward-a-survey/version/art_5b4f70c46e9d445388fb92e2d5f963cb?utm_source=claude&utm_medium=mcp), [Is Curiosity All You Need?](https://lacuna.tiptreesystems.com/work/is-curiosity-all-you-need-on-the-utility/version/art_e79cbf52302d4df5ac6aeff56945d906?utm_source=claude&utm_medium=mcp), [Can Learned Optimization Make RL Less Difficult?](https://lacuna.tiptreesystems.com/work/can-learned-optimization-make-reinforcement-learning-less-dhuu/version/art_2de5a18b042841e6870f7472b13cff9a?utm_source=claude&utm_medium=mcp), [Discovering General RL Algorithms with Adversarial Environment Design](https://lacuna.tiptreesystems.com/work/discovering-general-reinforcement-learning-algorithms-fwe4/version/art_13b4756b265a4c26967470edecd57214?utm_source=claude&utm_medium=mcp), [Latent learning: episodic memory complements parametric learning](https://lacuna.tiptreesystems.com/work/latent-learning-episodic-memory-complements-parametric/version/art_e5592f65be4a494dbecc9efae43479f4?utm_source=claude&utm_medium=mcp), [MemDuet](https://lacuna.tiptreesystems.com/work/memduet-learning-dual-process-memory-for-long-context?utm_source=claude&utm_medium=mcp), [GREMLIN](https://lacuna.tiptreesystems.com/work/gremlin-generating-random-environments-for-meta-learning?utm_source=claude&utm_medium=mcp), [Unsupervised Learning of Efficient Exploration: Pre-training Adaptive Policies via Self-Imposed Goals](https://lacuna.tiptreesystems.com/work/unsupervised-learning-of-efficient-exploration-pre-training/version/art_27d3579b82364cf3b043b304406d5661?utm_source=claude&utm_medium=mcp), [In-Context Learning for Pure Exploration](https://lacuna.tiptreesystems.com/work/in-context-learning-for-pure-exploration-7hux/version/art_73cab7f681064950b7b27c47df15f4f3?utm_source=claude&utm_medium=mcp), [Pretraining task diversity…](https://lacuna.tiptreesystems.com/work/pretraining-task-diversity-and-the-emergence/version/art_4a8d9672376b4b329b09ddb55d6a54bb?utm_source=claude&utm_medium=mcp).
