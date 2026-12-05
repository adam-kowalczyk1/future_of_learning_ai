# Kilka prób na nowe zadanie: przenoszenie (transfer) u ludzi i maszyn — i kiedy zawodzi (wątek B5, stan na 2026-12-05)

Status: UKOŃCZONE 2026-12-05 (zapisywane przyrostowo). Tylko literatura; nic nie uruchamiano.
Oznaczenia głębokości czytania: **[PEŁNY]** = przeczytany pełny tekst (przefiltrowany po słowach kluczowych: abstrakt + akapity z wynikami/ograniczeniami), **[ABSTRAKT]** = tylko abstrakt/strona abs, **[SNIPPET]** = tylko wynik wyszukiwarki (tekst wyszukiwarki, nie źródło), **[PAMIĘĆ — NIEZWERYFIKOWANE]** = liczba z pamięci modelu, nie sprawdzona w tej rundzie.

## Rejestr źródeł (dopisywany na bieżąco)

### S1. D'Amour et al. 2020 — "Underspecification Presents Challenges for Credibility in Modern Machine Learning"
- arXiv:2011.03395 (później JMLR 2022). URL: https://arxiv.org/abs/2011.03395 — **[PEŁNY]** (filtrowany).
- Definicja: pipeline jest *underspecified*, gdy może zwrócić wiele predyktorów o równoważnie dobrym wyniku na danych z tej samej dystrybucji (iid), które zachowują się bardzo różnie po przesunięciu dystrybucji. Wybór między nimi robią „arbitralne” decyzje (ziarno, inicjalizacja, kolejność danych).
- Protokół: 50 modeli ResNet-50 na ImageNet różniących się tylko ziarnem + 30 modeli BiT (różne ziarno fine-tuningu i inicjalizacja); wyniki na ImageNet-C (zakłócenia siły 5) różnią się między ziarnami w sposób niewidoczny w ocenie iid (Fig. 4). Dokładne wartości top-1 zostały wycięte przez filtr (były w znacznikach matematycznych) — **luka liczbowa**.
- Kluczowe sformułowanie: stress testy wywołują *zróżnicowanie* między predyktorami, a nie jednolite pogorszenie — to odróżnia underspecification od zwykłego „distribution shift”.
- Ograniczenia: brak przykładu z robotyki/sterowania; domeny: wizja, obrazowanie medyczne, NLP, EHR, genomika.

### S2. McCoy, Min, Linzen 2020 — "BERTs of a Feather Do Not Generalize Together: Large Variability in Generalization across Models with Similar Test Set Performance"
- arXiv:1911.02969 (BlackboxNLP 2020). URL: https://arxiv.org/abs/1911.02969 — **[PEŁNY]**.
- 100 instancji BERT dostrajanych na MNLI, różniących się tylko inicjalizacją głowicy klasyfikatora i kolejnością przykładów. Dokładność in-distribution: 83,6–84,8% (rozrzut 1,2 pp). Na HANS (generalizacja składniowa): dla zamiany podmiot–dopełnienie od 0,0% do 66,2%; w innej kategorii od 4% do 76%.
- Przytaczane wcześniejsze wyniki: Weber et al. 2018 — 50 instancji seq2seq, >99% in-distribution, poza dystrybucją od ~0% do >90%.
- Interpretacja autorów: wiele lokalnych minimów „równie atrakcyjnych” dla ucznia o słabym inductive bias; zmniejszenie wariancji wymaga silniejszych uprzedzeń indukcyjnych.
- Ograniczenia: NLP, nie sterowanie; jedna architektura.

### S3. Chu et al. 2025 — "SFT Memorizes, RL Generalizes: A Comparative Study of Foundation Model Post-training"
- arXiv:2501.17161 (ICML 2025). URL: https://arxiv.org/abs/2501.17161 — **[PEŁNY]**.
- Ten sam model bazowy (z pamięci Llama-3.2-Vision-11B — **[PAMIĘĆ — NIEZWERYFIKOWANE]**), dwie drogi doszkalania: SFT (naśladowanie) vs RL z nagrodą za wynik. Zadania: GeneralPoints (gra karciana „24” z wariantami reguł) i V-IRL (nawigacja w realnych ulicach z innym zapisem akcji).
- OOD (reguły): RL +3,5 pp na GP-L (11,5%→15,0%), +11,0 pp na V-IRL-L (80,8%→91,8%), +3,0 pp GP-VL, +9,3 pp V-IRL-VL. SFT: −8,1 pp GP-L (11,5→3,4), **−79,5 pp V-IRL-L (80,8→1,3)**, −5,6 pp GP-VL, −33,2 pp V-IRL-VL.
- OOD (wizualne): RL +17,6 pp GP-VL (23,6→41,2), +61,1 pp V-IRL-VL (16,7→77,8); SFT −9,9 pp i −5,6 pp.
- Zastrzeżenie samych autorów: SFT jest potrzebne, by RL w ogóle ruszyło, gdy model nie trzyma formatu wyjścia.
- Znaczenie: najbliższy znaleziony bezpośredni dowód „droga do wyniku przewiduje przeniesienie” (T29) — ale porównanie nie jest przy *dokładnie równym* wyniku in-distribution (krzywe w funkcji obliczeń), a domena to modele językowo-wizyjne, nie sterowanie ciałem.

### S4. Mandi, Abbeel, James 2022 — "On the Effectiveness of Fine-tuning Versus Meta-reinforcement Learning"
- arXiv:2206.03271 (NeurIPS 2022). URL: https://arxiv.org/abs/2206.03271 — **[PEŁNY]**.
- Teza: meta-RL walidowano „predominantly on simple environments with narrow task distributions” (warianty tego samego zadania). Gdy test to naprawdę nowe zadania (Procgen, RLBench, Atari), **multi-task pretraining + fine-tuning działa tak samo dobrze lub lepiej** niż meta-pretraining z adaptacją meta-testową, a jest prostszy i tańszy obliczeniowo.
- RLBench: 11 zadań, 5 podziałów, trening na 10, test na 1 niewidzianym (C2F-ARM, rzadka nagroda, z kilkoma demonstracjami); duży pretraining multi-task „pokonuje rzadką nagrodę” na nowym zadaniu i jest istotnie lepszy niż trening od zera.
- Ograniczenia: dokładne liczby kroków w tabelach nie zostały wyciągnięte.

### S5. Duan et al. 2017 — "One-Shot Imitation Learning"
- arXiv:1703.07326 (NeurIPS 2017). URL: https://arxiv.org/abs/1703.07326 — **[PEŁNY]** (wersja PDF, 6 s. + dodatek).
- Koszt z góry (meta-trening): **140 zadań treningowych × 1000 trajektorii = 140 000 demonstracji** (z polityki skryptowej) w symulowanym układaniu klocków (2–10 klocków); 43 zadania testowe.
- Wynik: dla łatwych zadań (mało etapów) wszystkie warianty warunkowania „prawie perfekcyjnie”; skuteczność spada z liczbą etapów; nawet skryptowa polityka-ekspert często zawodzi na najtrudniejszych. Dokładne % testowe tylko na wykresie (nieodczytane).
- W zadaniu z celami (particle reaching) architektury LSTM „wyraźnie przeuczają się” wraz z liczbą punktów orientacyjnych; uwaga (attention) poprawia generalizację.
- „One-shot” dotyczy więc nowej *konfiguracji* w obrębie rodziny układania klocków, po 140 tys. demonstracji.

### S6. Finn, Yu, Zhang, Abbeel, Levine 2017 — "One-Shot Visual Imitation Learning via Meta-Learning" (MIL)
- arXiv:1709.04905 (CoRL 2017). URL: https://arxiv.org/abs/1709.04905 — **[PEŁNY]**.
- Koszt z góry: realny PR2, umieszczanie trzymanego przedmiotu w pojemniku — **~1300 demonstracji teleoperacyjnych (1293, z czego 96 walidacyjnych) na ~100 obiektach**; test one-shot na 29 przedmiotach niewidzianych. Wcześniejsze podejścia (Duan) używały „10 000 lub więcej demonstracji”.
- Symulowane pchanie z obiektami nieznanymi: ~85% (liczba ucięta w filtrze: „with 85.”, prawdopodobnie 85,8%). Wynik real-robot z Tabeli 2 nieodczytany; z pamięci ~90% MIL vs ~25% dla LSTM/contextual — **[PAMIĘĆ — NIEZWERYFIKOWANE]**.
- Zmienne zadania = nowe obiekty/cele w tej samej rodzinie ruchu (umieść/pchnij/sięgnij), nie nowe umiejętności.

### S7. Sala & Gobet 2017 — "Does Far Transfer Exist? Negative Evidence From Chess, Music, and Working Memory Training"
- Current Directions in Psychological Science 26(6); PMC5724589. URL: https://www.ebi.ac.uk/europepmc/webservices/rest/PMC5724589/fullTextXML (Europe PMC) — **[PEŁNY]**.
- Trzy metaanalizy interwencji (szachy, muzyka, trening pamięci roboczej, WM) u dzieci/dorosłych na miarach odległych (poznawczych, szkolnych). Efekty „small to moderate”, ale **odwrotnie proporcjonalne do jakości planu badania**:
  - muzyka: d = 0,25 SD (95% CI 0,17–0,34; k = 64) vs kontrola pasywna, ale **d = 0,03 SD (CI −0,07–0,12; k = 54) vs kontrola aktywna**;
  - trening WM: 0,18 SD (k = 34) vs pasywna; **0,05 SD (CI −0,05–0,15; k = 40) vs aktywna**;
  - szachy: tylko jedno badanie z aktywną kontrolą, efekt 0,10 SD.
- Wniosek autorów: „far transfer of learning rarely occurs”. Teoretyczna podstawa: Thorndike & Woodworth 1901 (common/identical elements — przeniesienie jest funkcją wspólnych elementów) + chunking/template theory (ekspertyza szachowa = dziesiątki tysięcy wzorców specyficznych dla domeny).
- Ograniczenia: dotyczy treningów „poznawczych”, nie umiejętności ruchowych; miary dalekie to IQ/osiągnięcia szkolne.

### S8. Sala, Aksayli, Tatlidil, Tatsumi, Gondo, Gobet 2019 — "Near and Far Transfer in Cognitive Training: A Second-Order Meta-Analysis"
- Collabra: Psychology 5(1), doi:10.1525/collabra.203. URL: https://www.collabra.org/articles/10.1525/collabra.203 — **[SNIPPET]** (wynik wyszukiwarki streszczający abstrakt).
- Model 1 (k = 99): trening WM → **near transfer (pamięć) istnieje**, wielkość moderowana typem populacji. Modele 2 (k = 119) i 3 (k = 233, + gry wideo, muzyka, szachy, exergames): far transfer mały lub brak; **po kontroli placebo i publication bias ogólny efekt i prawdziwa wariancja = 0**. Autorzy nazywają brak generalizacji „inwariantem ludzkiego poznania”.
- Spór: zwolennicy treningu (np. Jaeggi i in. 2008 — WM → Raven) i późniejsze metaanalizy gier wideo akcji (Bediou i in.) — patrz sekcja sporów; tu nie czytane.

### S9. Braun, Aertsen, Wolpert, Mehring 2009 — "Motor task variation induces structural learning"
- Current Biology 19(4); PMC2669412. URL: https://www.ebi.ac.uk/europepmc/webservices/rest/PMC2669412/fullTextXML — **[PEŁNY]**.
- Dwie hipotezy szybkiego uczenia nowego zadania: (a) bliskość parametrów starego i nowego rozwiązania; (b) **structural learning** — układ ruchowy uczy się niskowymiarowej struktury (kowariancji parametrów sterowania) i potem przeszukuje tylko tę podprzestrzeń.
- Protokół: 800 prób sięgania z **losowo zmienianą rotacją wzrokowo-ruchową** (kąt z U(−90°, +90°), zmiana co 8 prób) vs kontrola bez transformacji (oraz grupa „random linear” — losowe transformacje liniowe innej struktury). Potem stała rotacja +60°: grupa random rotation uczy się szybciej (przewaga w pierwszych ~10 próbach); przewaga nie wynika z bliskości ostatnio widzianych kątów (r² < 0,07 i < 0,001; średni poprzedni kąt −12°, czyli na niekorzyść).
- Następnie −60° (przeciwna rotacja): kontrola i random linear mają typową interferencję anterogradową; grupa random rotation — **istotnie mniejsza interferencja** (p < 0,01; dla błędu skumulowanego p < 0,001).
- Znaczenie: ludzki odpowiednik „oddzielenia wiedzy ogólnej (struktura) od parametru zadania” — T28. Przeniesienie jest specyficzne dla struktury (random linear nie pomagał na rotację).
- Ograniczenia: proste sięganie w płaszczyźnie, małe grupy (dokładne N nieodczytane), zadanie testowe leży *na* wyuczonej strukturze — nie testuje dalekiego przeniesienia.

### S10. Czyż 2021 — "Variability of Practice, Information Processing, and Decision Making — How Much Do We Know?"
- Frontiers in Psychology 12:639131; PMC7933225. URL: https://www.frontiersin.org/articles/10.3389/fpsyg.2021.639131 — **[PEŁNY]** (przegląd, nie metaanaliza).
- Hipoteza zmienności ćwiczeń (Schmidt 1975, schema theory) „testowana w wielu badaniach, ale **nie potwierdzona jednoznacznie**” (Van Rossum 1987, 1990). Największa niespójność: wiek — u dzieci zmienność częściej pomaga, u dorosłych wyniki „co najmniej niejednoznaczne, czasem sprzeczne” (Shapiro & Schmidt 1982). Interpretacja: zmienność pomaga przy *tworzeniu* schematu, mniej przy dopasowaniu parametrów do istniejącego programu.
- Metaanaliza contextual interference (Brady 2004): w badaniach stosowanych efekt mały, **Cohen's d = 0,19**.
- Ograniczenia: przegląd narracyjny; liczby metaanaliz pośrednie.

### S11. Allen, Smith, Tenenbaum 2020 — "Rapid trial-and-error learning with simulation supports flexible tool use and physical reasoning"
- PNAS 117(47); arXiv:1907.09620. URL: https://arxiv.org/abs/1907.09620 — **[PEŁNY]** (wersja arXiv).
- Gra Virtual Tools (2D fizyka, umieść jedno z 3 narzędzi, by doprowadzić piłkę do celu). Ludzie: średnio **4,5 próby na poziom (sd 2,5; zakres średnich 1,5–9,4)**, średni odsetek rozwiązań 81% (sd 19%; od 31% do 100%). „Zazwyczaj nie rozwiązują w pierwszej próbie, ale też nie potrzebują więcej niż 5–10 prób.”
- Model SSUP (Sample, Simulate, Update): priorytety akcji zorientowane na obiekty + wewnętrzny symulator fizyki + aktualizacja po każdej próbie — odtwarza krzywe ludzi na 20–30 poziomach.
- Znaczenie dla T28: „próby jako pytania” + model świata → kilka prób na nowe zadanie; ale *koszt z góry* to cała życiowa wiedza o fizyce (nieliczona), a model dostaje gotowy symulator.
- Ograniczenia: 2D, brak sterowania ciałem; porównanie z deep RL w filtrze nieodczytane.

### S12. Yu et al. 2019 — "Meta-World: A Benchmark and Evaluation for Multi-Task and Meta Reinforcement Learning"
- CoRL 2019; arXiv:1910.10897. URL: https://arxiv.org/abs/1910.10897 — **[PEŁNY]**.
- Protokoły: ML1 (zmiana celu/pozycji w obrębie jednego zadania — „bliskie”), ML10/ML45 (5 zadań testowych *nowych*, trening na 10/45 zadaniach „celowo wybranych o podobnej strukturze”).
- Tabela 1 (średni maks. sukces, 10 ziaren): ML10 meta-train/meta-test — MAML 44,4%/31,6%; RL² 86,9%/35,8%; PEARL 23,2%/13%. ML45 — MAML 40,7%/**39,9%**; RL² 70%/33,3%; PEARL 14,5%/22%. MT10: multi-task SAC 68,3%; MT50: 38,5%.
- Autorzy: nawet meta-trening ma „considerable room for improvement” — optymalizacja w meta-uczeniu jest trudniejsza. RL² ma wyraźną lukę train→test (86,9→35,8) = meta-overfitting.
- Koszt z góry: dziesiątki milionów kroków na metodę (dokładne liczby w dodatku, nieodczytane) — **[luka]**.

### S13. Rakelly et al. 2019 — PEARL: "Efficient Off-Policy Meta-Reinforcement Learning via Probabilistic Context Variables"
- ICML 2019; arXiv:1903.08254. URL: https://arxiv.org/abs/1903.08254 — **[PEŁNY]** (filtrowany; główne liczby z abstraktu).
- Oddziela wnioskowanie o zadaniu (zmienna ukryta z) od sterowania; „20–100× lepsza sample efficiency” meta-treningu niż wcześniejsze metody. Zwykłe RL: „miliony interakcji na zadanie”.
- Niespójność: ten sam PEARL w Meta-World ML10 osiąga tylko 13% na zadaniach testowych (S12) — świetny na wąskich rozkładach (zmiana prędkości/kierunku biegu), słaby przy nowych zadaniach.

### S14. Lee, Goldt, Saxe 2021 — "Continual Learning in the Teacher-Student Setup: Impact of Task Similarity"
- ICML 2021; arXiv:2107.04384. URL: https://arxiv.org/abs/2107.04384 — **[PEŁNY]** (filtrowany).
- Analitycznie (sieci dwuwarstwowe, nauczyciel–uczeń): przy zadaniach zależnych od podobnych cech **pośrednie podobieństwo zadań daje największe zapominanie** (potwierdza empirię Ramasesh i in. 2020 na CIFAR). Rozdzielają podobieństwo „cech” (wejście→ukryta) i „odczytu” (ukryta→wyjście): wpływ na transfer i zapominanie jest złożony, czasem niesymetryczny.
- Znaczenie dla T28: krzywa „koszt vs odległość zadania” nie musi być monotoniczna; w sieciach współdzielonych pośrednia odległość może kosztować najwięcej (interferencja) — przewidywanie do jawnego zapisania.

### S15. Vosylius & Johns 2024/2025 — "Instant Policy: In-Context Imitation Learning via Graph Diffusion"
- ICLR 2025; arXiv:2411.12633. URL: https://arxiv.org/abs/2411.12633 — **[PEŁNY]** (filtrowany).
- Nowe zadanie z **1–2 demonstracji bez douczania** (in-context). Koszt z góry: trening na „praktycznie nieskończonej” puli *pseudo-demonstracji* (proceduralne trajektorie w symulacji, spójne semantycznie w obrębie zadania) — nie ludzkie demonstracje. Kontekst: zwykłe BC „hundreds or thousands of demonstrations per task”.
- Ograniczenia (autorzy): wymaga posegmentowanych chmur punktów; brak koloru/semantyki; krótkie zadania (Markov); wrażliwość na jakość i próbkowanie demonstracji; brak omijania kolizji; za mała precyzja dla ciasnych tolerancji i bogatych kontaktów.
- Znaczenie: reprezentacja grafowa *względna* (punkty obiektu względem chwytaka) jest tu wbudowanym uprzedzeniem — wspiera T30.

### S16. Lin et al. 2024 — "Data Scaling Laws in Imitation Learning for Robotic Manipulation"
- ICLR 2025; arXiv:2410.18647. URL: https://arxiv.org/abs/2410.18647 — **[PEŁNY]** (filtrowany).
- >40 000 demonstracji (UMI) i >15 000 przebiegów na prawdziwym robocie; Diffusion Policy. Generalizacja na nowe obiekty/otoczenia rośnie **mniej więcej potęgowo z liczbą *różnych* otoczeń i obiektów**; liczba demonstracji na otoczenie powyżej progu prawie nic nie daje („Diversity is all you need”).
- Przepis: 32 otoczenia × 1 obiekt × 50 demonstracji (≈1600 demo) → ~90% sukcesu w nowym otoczeniu z nowym obiektem; dla dwóch nowych zadań: 4 osoby, jedno popołudnie → ~90% w 8 nowych otoczeniach/obiektach.
- Ograniczenie kluczowe: autorzy **wprost nie badają przeniesienia między zadaniami** („would require … thousands of tasks”). To przeniesienie *w obrębie zadania* (bliskie/średnie).
- Znaczenie dla T29/T15: zmienność w obrębie czynności, nie liczba powtórzeń, decyduje o przeniesieniu (zgodne z schema theory u ludzi, S10, i structural learning, S9).

### S17. Simeonov, Du et al. 2022 — "Neural Descriptor Fields: SE(3)-Equivariant Object Representations for Manipulation"
- ICRA 2022; arXiv:2112.05124. URL: https://arxiv.org/abs/2112.05124 — **[PEŁNY]** (filtrowany).
- Reprezentacja SE(3)-ekwiwariantna (gwarantowana niezmienniczość względem przesunięć i obrotów 3D) — **~5–10 demonstracji** wystarcza do pick-and-place nowych egzemplarzy kategorii w dowolnych pozach 6-DoF; >85% sukcesu na 3 zadaniach przy 10 demo, także na realnym robocie.
- Koszt z góry: samonadzorowany autoenkoder 3D trenowany na kształtach z kategorii (liczba kształtów nieodczytana — **[luka]**). Niezmienniczość obrotu jest „za darmo” (architektura), ale niezmienniczość *kształtu* tylko w obrębie kategorii.
- Znaczenie dla T30: najmocniejszy znaleziony dowód, że zapis względny/ekwiwariantny daje przeniesienie na nowe pozy bez dodatkowych prób.

### S18. Raghu, Raghu, Bengio, Vinyals 2020 — "Rapid Learning or Feature Reuse? Towards Understanding the Effectiveness of MAML"
- ICLR 2020; arXiv:1909.09157. URL: https://arxiv.org/abs/1909.09157 — **[ABSTRAKT]**.
- MAML działa głównie przez **ponowne użycie cech (feature reuse)**, nie „szybkie uczenie”: ANIL (pętla wewnętrzna tylko w głowicy zadaniowej) dorównuje MAML w few-shot klasyfikacji i RL; wynik na zadaniach testowych „entirely determined by the quality of the learned features”; można usunąć nawet głowicę (NIL).
- Znaczenie dla T28: empiryczne wsparcie dla rozdziału „wiedza ogólna (ciało/cechy) | mała część zadaniowa” — ale zarazem dowód, że „few-shot” = jakość wspólnej reprezentacji z drogiego meta-treningu.

### S19. Tian, Wang, Krishnan, Tenenbaum, Isola 2020 — "Rethinking Few-Shot Image Classification: a Good Embedding Is All You Need?"
- ECCV 2020; arXiv:2003.11539. URL: https://arxiv.org/abs/2003.11539 — **[ABSTRAKT]**.
- Zwykła reprezentacja (nadzorowana lub samonadzorowana) na zbiorze meta-treningowym + liniowy klasyfikator **pokonuje** ówczesne metody meta-uczenia few-shot. Spójne z S4 (Mandi) i S18.

### S20. Geirhos et al. 2020 — "Shortcut Learning in Deep Neural Networks"
- Nature Machine Intelligence 2, 665–673; arXiv:2004.07780. URL: https://arxiv.org/abs/2004.07780 — **[ABSTRAKT]**.
- Skróty = reguły decyzyjne dobre na standardowych testach, które nie przenoszą się na trudniejsze warunki. Autorzy wskazują analogie w psychologii porównawczej, edukacji i lingwistyce — „wspólna cecha systemów uczących się, biologicznych i sztucznych”.
- Znaczenie dla T29: nazwa zjawiska „ten sam wynik, inna wiedza” po stronie ML; perspektywa, nie nowe pomiary.

### S21. de Haan, Jayaraman, Levine 2019 — "Causal Confusion in Imitation Learning"
- NeurIPS 2019; arXiv:1905.11979. URL: https://arxiv.org/abs/1905.11979 — **[ABSTRAKT]**.
- Behavioral cloning jest nieprzyczynowe; pod przesunięciem dystrybucji (własne błędy polityki) pojawia się „causal misidentification”: **więcej informacji na wejściu może dać gorszą politykę** (np. polityka uczy się z sygnału, który jest skutkiem akcji eksperta). Występuje w benchmarkach sterowania i jeździe. Naprawa: celowane interwencje (interakcja ze środowiskiem lub pytania do eksperta).
- Znaczenie dla T29 i „prób jako pytań” (T24/T26): interwencje = próby-pytania rozstrzygające, który model przyczynowy jest prawdziwy. Robotyczny przypadek „ten sam wynik na danych demonstracji, inne zachowanie w pętli”.

### S22. Yosinski, Clune, Bengio, Lipson 2014 — "How transferable are features in deep neural networks?"
- NeurIPS 2014; arXiv:1411.1792. URL: https://arxiv.org/abs/1411.1792 — **[ABSTRAKT]**.
- Jedna z niewielu prac mierzących **przeniesienie jako funkcję odległości zadań**: przenośność cech maleje, gdy rośnie odległość zadania bazowego od docelowego (podział ImageNet na klasy „naturalne/sztuczne”), ale nawet cechy z odległego zadania są lepsze niż losowe. Dwa źródła spadku: specjalizacja wyższych warstw i trudność optymalizacji po rozcięciu współzaadaptowanych neuronów.

### S23. Wang, Walters, Platt et al. 2022 — "On-Robot Learning With Equivariant Models"
- CoRL 2022; arXiv:2203.04923. URL: https://arxiv.org/abs/2203.04923 — **[ABSTRAKT]**.
- Equivariant SAC uczony **wyłącznie na fizycznym robocie** (bez symulatora i danych offline): kilka nietrywialnych zadań manipulacji w **< 1–2 godziny** czasu zegarowego. Niezmienniczość obrotu wbudowana w sieć = mniej prób.
- Koszt z góry ≈ 0 danych (tylko projekt architektury) — rzadki przypadek uczciwej przewagi „za darmo”, ale tylko dla symetrii, które są w zadaniu naprawdę obecne.

### S24. Liang et al. 2023 — "Code as Policies: Language Model Programs for Embodied Control"
- ICRA 2023; arXiv:2209.07753. URL: https://arxiv.org/abs/2209.07753 — **[ABSTRAKT]**.
- LLM pisze kod polityki, składając gotowe API percepcji i prymitywów sterowania; uczenie nowych poleceń przez few-shot prompting (kilka przykładów polecenie→kod). Generalizacja na nowe polecenia przez *ponowne złożenie* prymitywów.
- Koszt z góry: pretrening LLM na kodzie (ogromny, poza budżetem robota) + ręcznie napisane prymitywy. Granica: nowe zadanie musi dać się wyrazić złożeniem istniejących prymitywów — nowy *ruch* (np. inna dynamika) jest poza zasięgiem.

### S25. Dittadi et al. 2022 — "Generalization and Robustness Implications in Object-Centric Learning"
- ICML 2022; arXiv:2107.00637. URL: https://arxiv.org/abs/2107.00637 — **[ABSTRAKT]**.
- Reprezentacje object-centric są „generally robust” na zmiany dotyczące pojedynczego obiektu (nowy kolor, tekstura, kształt), ale przy mniej strukturalnych zmianach (okluzje, kadrowanie, więcej obiektów) odporność „varies significantly across models and distribution shifts”. Wsparcie dla T30 tylko częściowe.

### S26. Cobbe et al. 2019 — "Quantifying Generalization in Reinforcement Learning" (CoinRun)
- ICML 2019; arXiv:1812.02341. URL: https://arxiv.org/abs/1812.02341 — **[PEŁNY]** (PDF, grep).
- „Agents that have mastered ten levels in a video game often fail catastrophically when first encountering the eleventh.” Agenci przeuczają się na „zaskakująco dużych” zbiorach poziomów; wykresy train vs test dla 10²–10⁴ poziomów po 256 mln kroków; luka maleje z liczbą poziomów, głębszą siecią (IMPALA-CNN), L2, dropout, augmentacją, batch norm. Dokładny próg (z pamięci ~16 000 poziomów wciąż z luką) — **[PAMIĘĆ — NIEZWERYFIKOWANE]**.
- Znaczenie dla T29: 100% na zbiorze treningowym nie mówi nic o nowym poziomie; to samo co r = −0,85 w projekcie (lepiej w zakresie treningu ↔ gorzej poza).

### S27. Lake, Ullman, Tenenbaum, Gershman 2017 — "Building Machines That Learn and Think Like People"
- Behavioral and Brain Sciences 40, e253; arXiv:1604.00289. URL: https://arxiv.org/abs/1604.00289 — **[PEŁNY]** (PDF, grep).
- Frostbite: DQN trenowany na **200 mln klatek na grę ≈ 924 godziny gry (~38 dni), ~500× więcej doświadczenia** niż profesjonalny gracz (~2 h na grę); DQN mimo to < 10% poziomu ludzkiego w Frostbite. „Even non-professional humans can grasp the basics of the game after just a few minutes of play.”
- Zastrzeżenie samych autorów: człowiek „likely had prior experience with some of the games” — uczciwe porównanie musi liczyć wiedzę z góry człowieka (życie, inne gry).
- Tsividis i in. 2017 („Human learning in Atari”) — badanie ludzi na Frostbite itd.; nieczytane w tej rundzie (**[luka]**).

### S28. Proteau — specificity of learning/practice (Proteau 1992; Proteau & Carnahan 2001; Mackrous & Proteau 2007; krytyka: Bennett & Davids 1997; Elliott i in. 1995)
- **[SNIPPET]** (wyszukiwarka streszczająca abstrakty/listy referencji), np. https://informahealthcare.com/doi/ref/10.1080/02701367.2001.10608971 ; https://www.springermedizin.de/specificity-of-practice-results-from-differences-in-movement-pla/25613894
- Hipoteza: uczenie wiąże się ze źródłem informacji najbardziej zapewniającym dokładność podczas ćwiczeń (np. widok ręki); usunięcie lub dodanie tego źródła po treningu pogarsza celowanie, **i szkodliwość rośnie z ilością ćwiczeń** (Proteau 1992).
- Proteau & Carnahan 2001: zabranie widoku ręki daje duży wzrost błędu niezależnie od ilości wcześniejszej praktyki z widokiem. Mackrous & Proteau 2007: efekt wynika z użycia w transferze tego samego planu ruchu co w nabywaniu.
- Krytyka: Bennett & Davids 1997 — *dodanie* wzroku nie szkodziło, a nawet zmniejszało błąd kierunku (niezgodne z mocną wersją); Elliott i in. 1995 — wyniki „not consistent with a strong specificity of learning position”.
- Liczby (wielkości efektów) niezweryfikowane — **[luka]**.

### S29. Adolph 2000 — "Specificity of Learning: Why Infants Fall Over a Veritable Cliff"
- Psychological Science 11(4), 290–295. URL: https://psychology.ecu.edu/wp-content/pv-uploads/sites/216/2019/03/Adolph-2000.pdf — **[SNIPPET]**.
- 9-miesięczne niemowlęta, ta sama sesja, dwie postawy: **w siadzie** precyzyjnie oceniały szczeliny i unikały zbyt szerokich; **w czworakowaniu** (nowsza postawa) wpadały w szczeliny niemożliwe do przekroczenia. Wiedza o granicach własnego ciała nie przenosi się między postawami; podobne efekty dla zboczy i przejścia czworakowanie→chodzenie (Adolph, inne prace).
- Znaczenie dla T28/T27: „model własnego ciała” u niemowląt jest specyficzny dla układu sterowania (postawy), nie ogólny — przeniesienie między „ciałami” trzeba zdobyć osobno.

### S30. Krakauer, Pine, Ghilardi, Ghez 2000 — "Learning of Visuomotor Transformations for Vectorial Planning of Reaching Trajectories"
- J Neuroscience 20(23), 8916–8924. URL: https://www.jneurosci.org/content/jneuro/20/23/8916.full.pdf — **[SNIPPET]** (+ przeglądy cytujące).
- Adaptacja do **rotacji** generalizuje się na inne odległości i konfiguracje ramienia, ale **nie na inne kierunki**; adaptacja **wzmocnienia (gain)** generalizuje się na wszystkie kierunki. Późniejszy model populacyjny: szerokość strojenia ~23° (wg przeglądu; Tanaka, Sejnowski, Krakauer 2009 — **[SNIPPET]**).
- Znaczenie dla T30: nawet ludzki mózg nie dostaje przeniesienia na obroty „za darmo” w adaptacji ruchowej — to, co się przenosi, zależy od tego, w jakich współrzędnych zapisano poprawkę (wektor kierunkowy vs skala).

### S31. Driskell, Willis, Copper (Cooper) 1992 — "Effect of Overlearning on Retention" (metaanaliza)
- J Applied Psychology 77(5), 615–622. **[SNIPPET]** (przez Rohrer i in. 2005 i Wikipedię), np. https://en.wikipedia.org/wiki/Overlearning
- Overlearning ma umiarkowany efekt na retencję; moderatory: stopień nadmiernego ćwiczenia, typ zadania, długość okresu retencji. **Przewaga maleje z dłuższym okresem retencji**; większość badań ≤ 1 tydzień, żadne > 4 tygodnie. Rohrer i in. 2005 (zadania poznawcze): korzyść zanika w długim okresie. Wg Wikipedii zadania fizyczne vs poznawcze różnią się (niepewne, źródło wtórne).
- Brak metaanalizy wpływu overlearning na *przeniesienie* (nie znaleziono) — **[luka]**. Shibata i in. 2017 (Nat Neurosci, PMC5323354; **[ABSTRAKT/tytuł]**): overlearning „hyperstabilizes a skill” — chroni przed interferencją kolejnego uczenia (pełny tekst niedostępny w Europe PMC REST).

### S32. Harlow 1949 — "The Formation of Learning Sets"
- Psychological Review 56, 51–65. **[SNIPPET]** (np. https://psyc.franklin.uga.edu/sites/default/files/inline-files/Harlow.pdf ; Medin 1972).
- „Learning to learn”: małpy rozwiązujące setki problemów dyskryminacji obiektów osiągają pod koniec ok. **90% trafień w pierwszej próbie** każdego nowego problemu (wg przeglądu wtórnego; ściśle: chodzi zwykle o próbę 2, bo w próbie 1 wybór jest losowy — sprzeczność do sprawdzenia w oryginale). Koszt z góry: setki problemów (z pamięci ~344 problemy — **[PAMIĘĆ — NIEZWERYFIKOWANE]**).
- Biologiczny wzorzec „meta-treningu”: kilka prób na nowe zadanie dopiero po długiej serii zadań *tej samej struktury*.

### S33. Barnett & Ceci 2002 — "When and where do we apply what we learn? A taxonomy for far transfer"
- Psychological Bulletin 128(4), 612–637. URL: https://pubmed.ncbi.nlm.nih.gov/12081085/ — **[SNIPPET]**.
- Taksonomia: *treść* (co przenoszone: specyficzność umiejętności, rodzaj zmiany wyniku, wymagania pamięciowe) i *kontekst* (gdzie i kiedy: dziedzina wiedzy, kontekst fizyczny, czasowy, funkcjonalny, społeczny, modalność). Liczba wymiarów „9” niepotwierdzona w snippecie. Kluczowa teza: **szacowanie jednego efektu dalekiego przeniesienia jest błędne** wobec tej złożoności.
- Znaczenie dla T28: „odległość zadania” jest wielowymiarowa — oś X krzywej trzeba zdefiniować operacyjnie (np. które wymiary: ciało, cel, obiekt, dynamika, czas).

### S34. Shepard 1987 — "Toward a Universal Law of Generalization for Psychological Science"
- Science 237, 1317–1323. **[SNIPPET]** (Wikipedia + preprinty cytujące, np. https://arxiv.org/abs/2306.08564).
- Prawdopodobieństwo uogólnienia odpowiedzi z bodźca A na B **maleje wykładniczo z odległością w przestrzeni psychologicznej** (wyprowadzone teoretycznie dla idealnego obserwatora; dane od ludzi i zwierząt, także pszczół — Cheng 2000). Krytyka: dowody głównie z niskowymiarowych sztucznych bodźców; 2024 — 605 019 ocen podobieństwa naturalnych obrazów wspiera prawo (Marjieh i in.); w części danych lepiej pasuje Gauss.
- Znaczenie dla T28: gotowy kształt krzywej „przeniesienie vs odległość” (wykładniczy spadek) — ale *odległość jest mierzona w przestrzeni wewnętrznej ucznia*, nie w parametrach zadania. To kluczowe dla definicji osi X.

### S35. Liu, Gao et al. 2025 — "What Can RL Bring to VLA Generalization? An Empirical Study"
- NeurIPS 2025; arXiv:2505.19789 (v4). URL: https://arxiv.org/abs/2505.19789 — **[PEŁNY]** (filtrowany).
- OpenVLA, pick-and-place w symulacji. SFT skalowane od kilkuset do 64 tys. trajektorii (~1,26 mln przejść); **plateau ok. 16 tys. trajektorii** zarówno w dystrybucji, jak i na nowych obiektach/stołach.
- RL (PPO) od rozgrzanego modelu: wyprzedza najlepsze SFT-16k na OOD po ~0,4 mln kroków środowiska; **przy zbieżności porównywalny z SFT-16k w ustawieniu treningowym, a o 42,6% lepszy na nieznanych obiektach i stołach.** Wymiary: duży zysk w „Execution” (zmienione stany początkowe, zakłócenia w trakcie), umiarkowany w „Semantics”, równo w „Vision”.
- Ograniczenia (autorzy): demonstracje z planera ruchu (mniej zmienne niż ludzkie), tylko pick-and-place, tylko symulacja.
- Znaczenie: **najbliższy robotyczny dowód T29** — ten sam (porównywalny) wynik w dystrybucji, różne przeniesienie zależnie od drogi (naśladowanie vs próby i błędy). Ale „42,6% lepszy” — z tekstu nie wynika, czy względnie czy w punktach procentowych (**[luka]**).

### S36. Black et al. 2024 — "π0: A Vision-Language-Action Flow Model for General Robot Control"
- arXiv:2410.24164 (Physical Intelligence). URL: https://arxiv.org/abs/2410.24164 — **[PEŁNY]** (grep).
- Koszt z góry: VLM PaliGemma (pretrening internetowy) + **~10 000 godzin demonstracji z 7 konfiguracji robotów i 68 zadań** + OXE, DROID, Bridge. Koszt „nowej umiejętności” przez fine-tuning: **od ~5 godzin danych (najprostsze zadania) do 100+ godzin (najtrudniejsze)**.
- Autorzy: pretrening „often attains a larger improvement over the model trained from scratch”, ale też: „the strongest prior models are the ones that are trained entirely from scratch on the target tasks” — dla wcześniejszych modeli pretrening w zręcznej manipulacji bywał bezużyteczny.
- Znaczenie: w erze modeli bazowych „kilka prób” nadal znaczy godziny demonstracji na nowe zadanie zręcznościowe.

### S37. Tripuraneni, Jordan, Jin 2020 — "On the Theory of Transfer Learning: The Importance of Task Diversity"
- NeurIPS 2020; arXiv:2006.11650. URL: https://arxiv.org/abs/2006.11650 — **[ABSTRAKT]**.
- Zadania postaci f_j ∘ h (wspólna reprezentacja h + mała część zadaniowa f_j). Dla *różnorodnych* zadań treningowych: koszt nauczenia h na t zadaniach ~ C(H) + t·C(F); przy dobrym h **koszt nowego zadania skaluje się tylko z C(F)** (złożoność części zadaniowej).
- Znaczenie: formalny odpowiednik T28 („liczba prób = to, czego uczeń jeszcze nie wie” ≈ C(F), jeśli nowe zadanie leży na wspólnym h). Warunek: zadanie testowe musi dzielić h; wymagana „task diversity” w treningu. Teoria dla uczenia nadzorowanego, nie RL z eksploracją.

### S38. Ijspeert, Nakanishi, Hoffmann, Pastor, Schaal 2013 — "Dynamical Movement Primitives: Learning Attractor Models for Motor Behaviors"
- Neural Computation 25, 328–373. URL: https://infoscience.epfl.ch/record/185437/files/neco_a_00393.pdf — **[SNIPPET]** (+ prace cytujące).
- DMP: ruch jako atraktor; po nauczeniu z jednej demonstracji ruch jest **samopodobny przy zmianie celu, punktu startu i skali czasu bez zmiany nauczonych wag** — uogólnienie na nowe cele i tempo „za darmo” z budowy równań (zapis względny: cel − start, czas fazowy).
- Granice: skalowanie przez (g − y0) zawodzi, gdy cel ≈ start (małe zmiany celu → ogromne przyspieszenia); klasyczne DMP potrafią „przeskalować” ruch nienaturalnie; obrót kierunku ruchu wymaga osobnego zapisu (wspomniane w literaturze modyfikacji). Nowy *rodzaj* ruchu wymaga nowej demonstracji.
- Znaczenie dla T30: istniejący inżynierski przykład „zapis względny → przeniesienie na nowy cel i tempo w 0 prób”, z dobrze opisanymi miejscami awarii.

### S39. Motor equivalence — Raibert 1977 (pismo różnymi efektorami), Bernstein 1967; krytyka: Hughes, Beanland, Danielson, Jacobson
- **[SNIPPET]**: https://link.springer.com/doi/10.1007/BF00419834 ; https://ccs.fau.edu/hbblab/pdfs/ordered/2002-kelso-zanone-learning-across-effectors.pdf
- Klasyczny dowód (Raibert 1977: palindrom pisany ręką, ramieniem, długopisem w zębach i przy stopie; Merton 1972) — „uderzające podobieństwo kształtu” — wspiera ideę programu ruchowego niezależnego od efektora (Schmidt 1975).
- Krytyka (Hughes i in.): **większość dorosłych nie potrafi pisać czytelnie ustami ani stopą**, wbrew wcześniejszym relacjom (pojedynczy autor-demonstrator vs grupa). Kelso & Zanone 2002 (tytuł: uczenie przenoszone między efektorami — wzorce koordynacji przenoszą się na inne kończyny) — **[SNIPPET, tylko tytuł]**.
- Znaczenie dla T30: niezmienniczość kształtu względem rozmiaru i efektora jest częściowa — przenosi się *plan przestrzenny*, nie wykonanie.

### S40. Gick & Holyoak 1980 "Analogical problem solving" i 1983 "Schema induction and analogical transfer"
- Cognitive Psychology 12, 306–355 i 15, 1–38. **[SNIPPET]** (przez Gentner & Rattermann i in.), np. https://deepblue.lib.umich.edu/handle/2027.42/23210
- 1980: po przeczytaniu historii o generale (analog) większość osób **nie korzysta spontanicznie** z analogii przy problemie promieniowania Dunckera; z ogólną podpowiedzią „historia może pomóc” ok. **75%** rozwiązuje (porażka *dostępu*, nie przechowania). Pokrewne dane (1983/wizualne): bez podpowiedzi ~7%, po podpowiedzi ~60% — **[SNIPPET, kontekst niepewny]**.
- 1983: jeden analog — żadna manipulacja nie dała abstrakcji schematu; **dwa analogi + porównanie** → częściej powstaje schemat; jakość schematu silnie przewiduje przeniesienie. Liczby ~20% (jeden analog) vs ~50% (dwa) — **[PAMIĘĆ — NIEZWERYFIKOWANE]** (podane przez wyszukiwarkę jako „z pamięci”).
- Znaczenie dla T28/T29: przeniesienie wymaga (a) rozpoznania, że stara wiedza pasuje (problem *dostępu*), (b) abstrakcji z ≥ 2 przykładów — odpowiednik „zmienności w obrębie czynności”.

### S41. Katona 1940 "Organizing and Memorizing"; Hilgard, Irvine, Whipple 1953
- **[SNIPPET]** (np. https://informahealthcare.com/doi/ref/10.1080/00223980.1957.9713058).
- Katona: uczenie przez zrozumienie zasady vs zapamiętanie sekwencji (zadania z zapałkami, sztuczki karciane) — zrozumienie lepsze w przeniesieniu. Hilgard i in. 1953 (sztuczki karciane): **grupa „zrozumienia” potrzebowała więcej czasu na początkowe nauczenie, retencja po nocy równa, przeniesienie lepsze** — potwierdzenie „generalizacji Katony”. Dokładne liczby niezweryfikowane.
- Znaczenie dla T29: klasyczny ludzki odpowiednik „ten sam wynik, inna wiedza” — i od razu koszt: droga przez model jest *droższa* na starcie.

### S42. Yao et al. 2023 — "Bilateral transfer of motor performance as a function of motor imagery training: a systematic review and meta-analysis"
- Frontiers in Psychology 14:1187175. URL: https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2023.1187175/full — **[SNIPPET]**.
- 9 artykułów (z 728). Trening wyobrażeniowy daje transfer na drugą kończynę vs brak ćwiczeń: ES = 0,78 (CI 0,57–0,98); **nie różni się od treningu fizycznego** (ES = −0,02). Kierunek: dominująca→niedominująca ES = 0,67, odwrotnie ES = 0,87 (bez istotnej różnicy). Mała baza, efekty w jednostkach ES, nie w %.
- Znaczenie dla T30/T27: przeniesienie między kończynami istnieje i może pochodzić z planu (wyobrażenie) bez ruchu — wspiera rozdział „plan/zapis przestrzenny | wykonanie”.

### S43. Tsividis, Pouncy, Xu, Tenenbaum, Gershman 2017 — "Human Learning in Atari"
- AAAI Spring Symposium 2017. URL: https://dspace.mit.edu/handle/1721.1/112620 — **[SNIPPET]**.
- Najlepsze sztuczne agenty potrzebują setek godzin gry; ludzie uczą się tych gier w minutach; w Frostbite ludzie przewyższają nawet asymptotyczny DDQN. Parafraza Davidson & Lake 2020: „15 minut pozwala ludziom dorównać modelom trenowanym przez ponad 100 godzin” — wtórna.

### S44. Horst & Samuelson 2008 — "Fast mapping but poor retention by 24-month-old infants"
- Infancy 13(2), 128–157. **[SNIPPET]** (przez prace cytujące, np. Europe PMC).
- 24-miesięczne dzieci poprawnie wybierają nowy obiekt dla nowej nazwy („fast mapping”), ale **po 5 minutach retencja na poziomie przypadku**; zapamiętanie tylko przy natychmiastowym nazwaniu ostensywnym. Replikacja: 24 mies. — brak retencji; 30 mies. — retencja po krótkim opóźnieniu (Bion, Borovsky, Fernald).
- Znaczenie: „jednorazowe” uczenie u ludzi to często poprawny *wybór w chwili* (wnioskowanie przez wykluczenie), a nie trwała wiedza — rozróżnienie, które trzeba wpisać w kryterium „opanowania” w T28.

---

## Pytanie 1. Ludzie: przeniesienie bliskie vs dalekie, specyficzność ćwiczeń, zmienność, overlearning, analogia, eksperci, przeniesienie między kończynami i skalami

### Takeaway
Bliskie przeniesienie u ludzi jest solidne, a dalekie po kontroli placebo i publication bias wynosi praktycznie zero (Sala & Gobet). W ruchu przenosi się to, co dzieli *strukturę* (Braun 2009), a nie to, co jest „blisko” w parametrach. Bardzo długie ćwiczenie w stałych warunkach może zawężać umiejętność (Proteau, Adolph), ale ta „specyficzność” jest sporna. Zmienność ćwiczeń pomaga wyraźnie u dzieci, a u dorosłych niejednoznacznie (d ≈ 0,19 w badaniach stosowanych).

### Cited Findings
- Muzyka → odległe miary poznawcze: d = 0,25 vs kontrola pasywna (k = 64), **d = 0,03 vs aktywna (k = 54)**; trening WM: 0,18 (k = 34) vs **0,05 (k = 40)**; szachy: jedno badanie z aktywną kontrolą, 0,10 — [Sala & Gobet 2017](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC5724589/fullTextXML)
- Metaanaliza drugiego rzędu (k = 99/119/233): near transfer z treningu WM istnieje; far transfer po korekcie placebo i publication bias = 0 (efekt i prawdziwa wariancja) — [Sala i in. 2019, snippet](https://www.collabra.org/articles/10.1525/collabra.203)
- Thorndike & Woodworth 1901 (identical/common elements): bliskie przeniesienie częste, dalekie rzadkie; wiedza eksperta szachowego to dziesiątki tysięcy wzorców specyficznych dla domeny — [Sala & Gobet 2017](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC5724589/fullTextXML)
- Jednego efektu „far transfer” nie da się sensownie oszacować; przeniesienie ma wymiary treści i kontekstu — [Barnett & Ceci 2002, snippet](https://pubmed.ncbi.nlm.nih.gov/12081085/)
- 800 prób z losową rotacją (−90°…+90°) przyspiesza naukę +60° i zmniejsza interferencję przy −60° (p < 0,01; p < 0,001); losowe transformacje *innej* struktury nie pomagają — [Braun i in. 2009](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC2669412/fullTextXML)
- Specificity of learning: usunięcie/dodanie źródła informacji po treningu szkodzi, szkoda rośnie z praktyką (Proteau 1992); krytyka: dodanie wzroku nie szkodziło (Bennett & Davids 1997), wyniki niezgodne z mocną wersją (Elliott i in. 1995) — [snippet](https://informahealthcare.com/doi/ref/10.1080/02701367.2001.10608971)
- Niemowlęta oceniają granice ciała w siadzie, ale wpadają w szczeliny w czworakowaniu (ta sama sesja) — [Adolph 2000, snippet](https://psychology.ecu.edu/wp-content/pv-uploads/sites/216/2019/03/Adolph-2000.pdf)
- Hipoteza zmienności ćwiczeń (schema theory) nie potwierdzona jednoznacznie: częściej u dzieci, u dorosłych „equivocal… contradictory”; contextual interference w badaniach stosowanych d = 0,19 (Brady 2004) — [Czyż 2021](https://www.frontiersin.org/articles/10.3389/fpsyg.2021.639131)
- Overlearning: umiarkowany efekt na retencję, malejący z długością okresu retencji; brak badań > 4 tyg. — [Driskell i in. 1992 przez Wikipedię/Rohrer, snippet](https://en.wikipedia.org/wiki/Overlearning); overlearning „hyperstabilizes a skill” (ochrona przed interferencją) — [Shibata i in. 2017, tytuł/abstrakt](https://europepmc.org/article/PMC/PMC5323354)
- Analogia: spontanicznie większość nie korzysta z analogu, z podpowiedzią ok. 75% rozwiązuje (1980); dwa analogi + porównanie → schemat, którego jakość przewiduje przeniesienie (1983) — [Gick & Holyoak, snippet](https://deepblue.lib.umich.edu/handle/2027.42/23210)
- Adaptacja do rotacji wzrokowo-ruchowej przenosi się na inne odległości i konfiguracje ramienia, ale **nie na inne kierunki** (strojenie ~23° w modelu późniejszym); adaptacja wzmocnienia — na wszystkie kierunki — [Krakauer i in. 2000, snippet](https://www.jneurosci.org/content/jneuro/20/23/8916.full.pdf)
- Bilateral transfer: trening wyobrażeniowy ES = 0,78 vs brak ćwiczeń, równy treningowi fizycznemu; kierunek bez znaczenia (0,67 vs 0,87); 9 badań — [Yao i in. 2023, snippet](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2023.1187175/full)
- Motor equivalence (pismo różnymi efektorami, Raibert 1977) — sporne: większość dorosłych nie pisze czytelnie ustami/stopą — [snippet](https://link.springer.com/doi/10.1007/BF00419834)
- Eksperci: przewaga ekspertów oparta na wzorcach domenowych (chunking) — nie przenosi się poza domenę — [Sala & Gobet 2017](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC5724589/fullTextXML). Klasyczne liczby Chase & Simon 1973 (przewaga mistrza znika przy losowych układach) — **[PAMIĘĆ — NIEZWERYFIKOWANE]**; Gobet & Simon 1996 podobno znaleźli małą resztkową przewagę — **[PAMIĘĆ — NIEZWERYFIKOWANE]**.

### Inferences
- „Odległość zadania” w T28 nie może być mierzona w parametrach zadania (kąt, pozycja), tylko w tym, czy nowe zadanie leży na *strukturze* już wyuczonej (Braun: losowe rotacje pomagają na +60°, losowe transformacje liniowe nie; Krakauer: rotacja nie generalizuje po kierunkach, gain tak).
- Przewidywanie T28 dla zadań „bez wspólnej struktury” (koszt jak od zera) ma mocne poparcie u ludzi (far transfer ≈ 0). Przewidywanie dla zadań „bliskich” też ma poparcie. Najsłabiej opisany jest środek krzywej.
- U ludzi wiedza o ciele (Adolph) bywa specyficzna dla układu sterowania; „model ciała” jako wiedza ogólna sam w sobie trzeba przenosić.

### Gaps
- Brak metaanalizy schema theory/variability of practice z ostatnich 10 lat (znaleziono tylko przegląd narracyjny 2021 i Brady 2004 przez cytat).
- Brak danych o wpływie overlearning na *przeniesienie* (tylko retencja i stabilizacja).
- Liczby Gick & Holyoak (spontaniczne %) i Harlow (% w próbie 2) nie zweryfikowane u źródła (DeepBlue/gwern niedostępne lub nie próbowane).

## Pytanie 2. Roboty i ML: one-shot imitation, meta-RL i jego granice, prymitywy i składanie, przeniesienie vs odległość, reprezentacje dające niezmienniczość

### Takeaway
„One-shot” u robotów działa w obrębie wąskiej rodziny zadań i po dużym koszcie z góry (140 000 demo — Duan; ~1300 demo — Finn; 10 000 h — π0; nieskończona symulacja — Instant Policy). Meta-RL na naprawdę nowych zadaniach nie jest lepszy od zwykłego pretreningu z fine-tuningiem (Mandi 2022; Meta-World ML10/ML45: 13–40% sukcesu na testowych). Najtańsze uczciwe zyski daje architektura z wbudowaną symetrią/zapisem względnym (NDF 5–10 demo dla dowolnych póz; equivariant SAC 1–2 h na realnym robocie; DMP nowe cele i tempo bez prób).

### Cited Findings
- 140 zadań × 1000 trajektorii meta-treningu; na łatwych zadaniach „prawie perfekcyjnie”, spadek z liczbą etapów — [Duan i in. 2017](https://arxiv.org/abs/1703.07326)
- ~1300 demonstracji na ~100 obiektach → one-shot na 29 nowych obiektach (PR2); wcześniejsze metody ≥ 10 000 demo — [Finn i in. 2017](https://arxiv.org/abs/1709.04905)
- Meta-World ML10 test: MAML 31,6%, RL² 35,8% (trening 86,9%), PEARL 13%; ML45 test: MAML 39,9%, RL² 33,3%, PEARL 22% — [Yu i in. 2019](https://arxiv.org/abs/1910.10897)
- PEARL: 20–100× lepsza sample efficiency meta-treningu na standardowych (wąskich) benchmarkach — [Rakelly i in. 2019](https://arxiv.org/abs/1903.08254)
- Na różnych zadaniach (Procgen, RLBench, Atari) multi-task pretraining + fine-tuning ≥ meta-RL, taniej — [Mandi i in. 2022](https://arxiv.org/abs/2206.03271)
- MAML = feature reuse; ANIL/NIL dorównują — [Raghu i in. 2020](https://arxiv.org/abs/1909.09157); dobra reprezentacja + liniowy klasyfikator > meta-learning — [Tian i in. 2020](https://arxiv.org/abs/2003.11539)
- Teoria: koszt nowego zadania ~ C(F) przy dobrej wspólnej reprezentacji wyuczonej na różnorodnych zadaniach — [Tripuraneni i in. 2020](https://arxiv.org/abs/2006.11650)
- Przenośność cech maleje z odległością zadań, ale nawet odległe > losowe — [Yosinski i in. 2014](https://arxiv.org/abs/1411.1792); pośrednie podobieństwo zadań → największe zapominanie (nie-monotoniczność) — [Lee, Goldt, Saxe 2021](https://arxiv.org/abs/2107.04384)
- Generalizacja w obrębie zadania rośnie potęgowo z liczbą różnych otoczeń/obiektów; powyżej progu liczba demo nie pomaga; 32 otoczenia × 50 demo → ~90%; przeniesienie między zadaniami nie badane — [Lin i in. 2024](https://arxiv.org/abs/2410.18647)
- In-context imitation z 1–2 demo, trening na pseudo-demonstracjach; ograniczenia: krótkie zadania, brak bogatych kontaktów — [Vosylius & Johns 2025](https://arxiv.org/abs/2411.12633)
- SE(3)-ekwiwariantne NDF: 5–10 demo, >85% na nowych egzemplarzach w dowolnych pozach — [Simeonov i in. 2022](https://arxiv.org/abs/2112.05124)
- Equivariant SAC: nauka na realnym robocie w < 1–2 h — [Wang i in. 2022](https://arxiv.org/abs/2203.04923)
- DMP: samopodobieństwo przy zmianie celu, startu i skali czasu bez zmiany wag; awarie przy cel ≈ start — [Ijspeert i in. 2013, snippet](https://infoscience.epfl.ch/record/185437/files/neco_a_00393.pdf)
- Code as Policies: nowe polecenia przez ponowne złożenie prymitywów przez LLM (few-shot prompting) — [Liang i in. 2023](https://arxiv.org/abs/2209.07753)
- Object-centric: odporne na zmiany pojedynczego obiektu, niestabilne przy okluzjach/kadrowaniu/liczbie obiektów — [Dittadi i in. 2022](https://arxiv.org/abs/2107.00637)
- π0: pretrening ~10 000 h z 7 robotów/68 zadań; fine-tuning nowego zadania 5 h – 100+ h — [Black i in. 2024](https://arxiv.org/abs/2410.24164)

### Inferences
- Wynik „kilka prób” w ML to prawie zawsze: (wspólna reprezentacja wyuczona drogo) + (mała część zadaniowa). To dokładnie rozdział, który postuluje T28 — ale literatura pokazuje, że korzyść znika, gdy test wychodzi poza rozkład zadań meta-treningowych (Mandi, Meta-World).
- Jedyna klasa „przeniesienia za darmo” bez kosztu danych to symetrie wbudowane w zapis (ekwiwariancja, zapis względem celu w DMP, grafy względne). To wspiera T30, ale tylko w zakresie symetrii, które zadanie naprawdę ma.
- Brakuje w robotyce pracy, która narysowałaby krzywą „liczba prób do kryterium vs odległość zadania” z jawną miarą odległości (znaleziono tylko Yosinski — klasyfikacja obrazów; Lee/Goldt/Saxe — teoria, zapominanie).

### Gaps
- Dokładne koszty meta-treningu (kroki) Meta-World i PEARL nieodczytane (w dodatkach).
- Brak znalezionej pracy robotycznej mierzącej koszt nowego zadania jako funkcję zdefiniowanej odległości zadań (zapytania niżej, w „Luki i kandydaci”).

## Pytanie 3. „Ten sam wynik, inna wiedza”: underspecification, shortcut learning, ziarna, robotyka; czy droga do wyniku przewiduje przeniesienie

### Takeaway
Tak, jest silny i powtarzalny zbiór dowodów: modele o niemal identycznym wyniku w dystrybucji różnią się dramatycznie poza nią (BERT: 83,6–84,8% vs 0–66% na HANS; ResNet-50 × 50 ziaren na ImageNet-C). Dwa świeże wyniki pokazują, że *droga* (RL vs naśladowanie) przewiduje przeniesienie przy porównywalnym wyniku w dystrybucji (VLA: +42,6% OOD dla RL; Chu: SFT −79,5 pp, RL +11 pp OOD). U ludzi klasyczny odpowiednik: zrozumienie vs zapamiętanie (Katona; Hilgard 1953).

### Cited Findings
- 100 × BERT: MNLI 83,6–84,8%; HANS (zamiana podmiot–dopełnienie) 0,0–66,2%; inna kategoria 4–76%; Weber 2018: >99% iid, OOD ~0–>90% — [McCoy i in. 2020](https://arxiv.org/abs/1911.02969)
- Underspecification: wiele predyktorów równoważnych iid, różnych pod stress testami; wybór przez ziarno/inicjalizację; 50 × ResNet-50, 30 × BiT — [D'Amour i in. 2020](https://arxiv.org/abs/2011.03395)
- Shortcut learning: reguły dobre na benchmarku, nieprzenośne; analogie u zwierząt i uczniów — [Geirhos i in. 2020](https://arxiv.org/abs/2004.07780)
- Causal confusion w imitacji: więcej informacji → gorsza polityka; naprawa przez interwencje — [de Haan i in. 2019](https://arxiv.org/abs/1905.11979)
- CoinRun: agenci „mastered ten levels… fail catastrophically… eleventh”; przeuczenie przy dużych zbiorach poziomów — [Cobbe i in. 2019](https://arxiv.org/abs/1812.02341)
- RL vs SFT na VLA: porównywalne w treningu, RL o 42,6% lepszy na nowych obiektach/stołach; SFT plateau ~16k trajektorii — [Liu i in. 2025](https://arxiv.org/abs/2505.19789)
- RL vs SFT na VLM: OOD reguły RL +3,5/+11,0 pp, SFT −8,1/−79,5 pp; SFT potrzebne do stabilizacji formatu przed RL — [Chu i in. 2025](https://arxiv.org/abs/2501.17161)
- Ludzie: grupa „zrozumienia” uczy się dłużej, retencja po nocy równa, przeniesienie lepsze (Hilgard i in. 1953, rozszerzenie Katony 1940) — [snippet](https://informahealthcare.com/doi/ref/10.1080/00223980.1957.9713058)

### Inferences
- Projektowe r = −0,85 (ziarna lepsze w zakresie fizyki treningowej są gorsze poza nim) ma w literaturze dwa możliwe wyjaśnienia, które T29 musi rozdzielić: (a) underspecification — różnica wynika z przypadku (ziarno), nie z drogi; (b) specjalizacja/overfitting — im lepsze dopasowanie do wąskiego zakresu, tym gorzej poza nim (CoinRun, Proteau). Oba dają ujemną korelację; tylko (b) przewiduje, że korelacja utrzyma się przy *kontrolowanej* ilości treningu.
- Najmocniejsza wersja T29 („droga > wynik”) ma wsparcie w modelach dużych (VLA, VLM). W małych politykach ruchowych (projekt) bezpośredniego testu nie znaleziono.

### Gaps
- Brak znalezionej pracy robotycznej porównującej przy *dokładnie* równym 100% w zadaniu źródłowym liczbę prób do kryterium na zadaniach podobnych dla różnych dróg (imitacja / RL / model-based). Liu 2025 jest najbliżej, ale mierzy sukces OOD zero-shot, nie liczbę prób.
- Nie znaleziono badania, które mierzy rozrzut ziaren (underspecification) obok efektu drogi — więc nie wiadomo, czy efekt drogi przekracza szum ziaren.

## Pytanie 4. Few-shot w mózgu i poznaniu: ile prób potrzebuje człowiek, learning to learn, structural learning, fast mapping

### Takeaway
Ludzie rozwiązują nowe zadania fizyczne w średnio 4,5 próby (Virtual Tools) i łapią podstawy gry Atari w minuty (DQN: 924 h), ale ten wynik stoi na nieliczonej wiedzy z całego życia. Learning sets (Harlow) i structural learning (Braun) pokazują, że „kilka prób” u naczelnych pojawia się dopiero po długiej serii zadań tej samej struktury — biologiczny odpowiednik meta-treningu. Fast mapping to szybki wybór, a nie szybka trwała wiedza.

### Cited Findings
- Virtual Tools: średnio 4,5 próby (sd 2,5; 1,5–9,4) na poziom, 81% rozwiązanych; model SSUP (priorytety obiektowe + symulacja + aktualizacja) odtwarza ludzi — [Allen i in. 2020](https://arxiv.org/abs/1907.09620)
- DQN 200 mln klatek ≈ 924 h ≈ 500× doświadczenia gracza; < 10% poziomu ludzkiego w Frostbite; ludzie łapią podstawy „po kilku minutach” — [Lake i in. 2017](https://arxiv.org/abs/1604.00289); ludzie przewyższają asymptotyczny DDQN w Frostbite — [Tsividis i in. 2017, snippet](https://dspace.mit.edu/handle/1721.1/112620)
- Learning sets: pod koniec serii ~90% trafień na początku nowego problemu — [Harlow 1949, snippet](https://psyc.franklin.uga.edu/sites/default/files/inline-files/Harlow.pdf)
- Structural learning: ekspozycja na losowe parametry jednej struktury przyspiesza nowe zadanie tej struktury — [Braun i in. 2009](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC2669412/fullTextXML)
- Fast mapping 24 mies.: trafny wybór, retencja po 5 min na poziomie przypadku — [Horst & Samuelson 2008, snippet](https://pmc.ncbi.nlm.nih.gov/articles/PMC3314248)
- Prawo uogólnienia: wykładniczy spadek z odległością w przestrzeni psychologicznej — [Shepard 1987, snippet](https://en.wikipedia.org/wiki/Universal_law_of_generalization)

### Inferences
- Ludzkie „kilka prób” to: (model świata/ciała zbudowany wcześniej) + (próby jako hipotezy do sprawdzenia, SSUP). To dokładnie mechanizm T28 + T24/T26 — ale ludzki koszt z góry jest nieznany i ogromny; porównanie „człowiek 5 prób vs robot 10⁶” jest nieuczciwe bez tego kosztu.
- Kryterium „opanowania” musi rozróżniać sukces chwilowy (fast mapping, one-shot w chwili) od trwałego (retencja, odporność).

### Gaps
- Nie znaleziono pomiaru liczby prób ludzi na *nowe narzędzie ruchowe* (prawdziwe sterowanie ciałem, nie 2D-puzzle) w funkcji podobieństwa do znanych narzędzi.

## Pytanie 5. Uczciwy koszt: ile prób/obliczeń przed fazą „few-shot”

### Takeaway
Każdy przeczytany wynik „few-shot/one-shot” ma koszt z góry o 2–6 rzędów większy niż faza few-shot. Gdzie porównano uczciwie, prostszy pretrening + fine-tuning wypada równie dobrze lub lepiej (Mandi; Tian; Raghu).

### Cited Findings
- Tabela kosztów (liczby z przeczytanych prac):

| Praca | Faza „few-shot” | Koszt z góry | Zakres nowego zadania |
|---|---|---|---|
| Duan 2017 | 1 demonstracja | 140 zadań × 1000 trajektorii = 140 000 demo | nowe układy klocków |
| Finn 2017 (MIL) | 1 demonstracja wideo | ~1300 demo teleop., ~100 obiektów | nowe obiekty, ten sam ruch |
| Meta-World 2019 | kilka epizodów adaptacji | dziesiątki mln kroków (nieodczytane) | ML45: 22–40% sukcesu |
| PEARL 2019 | kilka epizodów | „20–100× mniej” niż wcześniejsze meta-RL (nadal miliony) | wąskie rozkłady |
| Instant Policy 2025 | 1–2 demo | nieskończona pula pseudo-demo w symulacji | krótkie zadania pick/place itp. |
| NDF 2022 | 5–10 demo | autoenkoder 3D na kształtach kategorii | nowe pozy i egzemplarze |
| Equivariant SAC 2022 | 1–2 h na realnym robocie | ~0 (architektura) | zadania z symetrią |
| Lin 2024 | 0 (zero-shot nowe otoczenie) | ~1600 demo (32 × 50) na zadanie | nowe otoczenie/obiekt, to samo zadanie |
| π0 2024 | 5 h – 100+ h danych | VLM + ~10 000 h robotów | nowe zadania zręcznościowe |
| Liu 2025 (RL VLA) | 0 (OOD zero-shot) | 16k trajektorii SFT + RL ~0,4 mln kroków+ | nowe obiekty/stoły |
| Ludzie, Virtual Tools | ~4,5 próby | całe życie (nieliczone) | nowy poziom 2D |
| Ludzie, Atari | minuty | całe życie + inne gry (nieliczone) | nowa gra |

### Inferences
- Uczciwa miara dla projektu: łączny budżet = koszt z góry + Σ (próby na nowe zadania). Few-shot opłaca się dopiero po N* zadaniach, gdzie N* = koszt z góry / oszczędność na zadanie. Żadna przeczytana praca nie podaje N* wprost.

### Gaps
- Brak prac raportujących N* (punkt zwrotu) ani krzywej łącznego budżetu vs liczba zadań.

## Tabela: rodzaj przeniesienia → ludzie → maszyny → znaczenie dla T28, T29, T30

| Rodzaj przeniesienia | Ludzie: dowód i liczby | Maszyny: dowód, liczby i koszt z góry | Znaczenie dla T28 / T29 / T30 |
|---|---|---|---|
| **Bliskie** (ten sam ruch/struktura, nowy parametr: cel, pozycja, tempo, obiekt tej samej kategorii) | Trening WM → near transfer istnieje (Sala 2019, k = 99). Structural learning: szybsza nauka +60° po 800 losowych rotacjach, mniejsza interferencja (Braun 2009). Adaptacja wzmocnienia przenosi się na wszystkie kierunki (Krakauer 2000). Bilateral transfer ES = 0,78 (Yao 2023). | DMP: nowy cel/tempo w 0 prób (Ijspeert 2013). NDF: 5–10 demo, >85%, dowolne pozy (autoenkoder z góry). Lin 2024: ~90% w nowym otoczeniu po 32 × 50 demo. MIL: 1 demo po ~1300. Meta-World ML1 (zmiana celu) — „room for improvement”. | T28: tu krzywa powinna być najniżej — mocne poparcie, ale tylko gdy uczeń *ma* strukturę (Braun). T30: zapis względny/ekwiwariantny daje to bez prób (NDF, DMP, Equivariant SAC). T29: różnice dróg widoczne już tu (Liu 2025: „Execution” OOD). |
| **Średnie** (ta sama rodzina, inny przebieg/kolejność, inny kierunek, inna postawa, nowe zadanie podobne strukturalnie) | Rotacja nie przenosi się na inne kierunki (~23° strojenia). Niemowlęta: siad → czworakowanie brak przeniesienia (Adolph 2000). Analogia: spontanicznie rzadko, z podpowiedzią ~75% (Gick & Holyoak 1980); 2 analogi → schemat (1983). Proteau: zmiana źródła informacji psuje, szkoda rośnie z praktyką (sporne). | Meta-World ML10/ML45 test: 13–40% (RL² trening 86,9% → test 35,8%). Duan: skuteczność spada z liczbą etapów (140 000 demo). Mandi: meta-RL ≈ fine-tuning. Pośrednie podobieństwo = największe zapominanie (Lee/Goldt/Saxe 2021; Ramasesh 2020). π0: 5–100+ h na nowe zadanie. | T28: tu przewidywanie jest najbardziej ryzykowne — krzywa może być nie-monotoniczna (interferencja). T29: tu droga do 100% powinna mieć największy wpływ (Chu: SFT −79,5 pp vs RL +11 pp). T30: niezmienniczość pomaga tylko dla symetrii obecnych w zadaniu; zmiana dynamiki (masa, długość ogniwa) nie jest symetrią. |
| **Dalekie** (inna struktura: inna dziedzina, inne cele, inny typ ruchu) | Muzyka/WM/szachy → poznanie: d = 0,03–0,10 z aktywną kontrolą; po korekcie = 0 (Sala & Gobet 2017, 2019). Eksperci: wiedza = wzorce domenowe. Pismo stopą/ustami — w większości nieczytelne (Hughes i in.). | Lin 2024 wprost wyłącza przeniesienie między zadaniami („thousands of tasks”). Yosinski 2014: odległe cechy gorsze, ale > losowe. CoinRun: porażka na 11. poziomie po 10. Code as Policies: tylko jeśli nowe zadanie da się złożyć z istniejących prymitywów (koszt: pretrening LLM). | T28: przewidywanie „tyle co od zera” ma najmocniejsze poparcie (ludzie i maszyny). Ostrzeżenie: nawet tu cechy „> losowe” (Yosinski) — więc „dokładnie jak od zera” może być za mocne; lepiej „nie mniej niż X% kosztu od zera”. T29/T30: brak danych. |

## Słowa kluczowe i nazwy zjawisk
- **Ludzie:** near/far transfer; identical (common) elements theory (Thorndike & Woodworth 1901); taxonomy for far transfer (Barnett & Ceci 2002: content/context); specificity of practice / specificity of learning hypothesis (Proteau); variability of practice hypothesis; schema theory (Schmidt 1975); contextual interference effect; overlearning; hyperstabilization; analogical transfer, access failure, schema induction, analogical encoding (Gick & Holyoak; Gentner); learning sets / learning to learn (Harlow 1949); structural learning (Braun, Wolpert); generalization of visuomotor adaptation, directional tuning width; motor equivalence (Bernstein; Raibert); generalized motor program; bilateral transfer / cross-education / interlimb transfer; fast mapping vs slow mapping; universal law of generalization (Shepard 1987); chunking/template theory; rapid trial-and-error learning, Sample-Simulate-Update (SSUP).
- **Maszyny:** one-shot imitation learning; meta-imitation learning (MIL); in-context imitation learning (ICIL), pseudo-demonstrations; meta-RL (MAML, RL², PEARL), meta-overfitting, narrow task distributions, ML1/ML10/ML45; feature reuse vs rapid learning (ANIL/NIL); multi-task pretraining + fine-tuning baseline; task diversity (Tripuraneni); transferability vs task distance; task similarity & catastrophic forgetting (intermediate similarity worst); data scaling laws in imitation learning (diversity > quantity); dynamic movement primitives (DMP); options; compositional/modular policies; code as policies, language model programs; SE(3)-equivariance, Neural Descriptor Fields, equivariant SAC; object-centric representations; generalist robot policy / VLA (π0, OpenVLA).
- **Ten sam wynik, inna wiedza:** underspecification; stress tests; shortcut learning; causal confusion / causal misidentification; seed variance in OOD generalization (BERTs of a feather); overfitting in RL (CoinRun); „SFT memorizes, RL generalizes”; understanding vs rote memorization (Katona 1940).

## Wyniki negatywne i spory
1. **Far transfer u ludzi ≈ 0** po kontroli jakości (Sala & Gobet 2017; Sala i in. 2019). Spór: zwolennicy treningów (Jaeggi i in. 2008 — WM → Raven; metaanalizy gier akcji, np. Bediou i in. 2018 — **nieczytane w tej rundzie, [luka]**). Gobet & Sala 2022 proponują przekierować badania na near transfer (snippet).
2. **Meta-RL nie bije prostego pretreningu** na naprawdę nowych zadaniach (Mandi 2022); MAML działa przez feature reuse (Raghu 2020); dobry embedding > meta-learning (Tian 2020). Meta-World: nawet meta-trening słabo zbiega (MAML 44,4% train na ML10).
3. **PEARL**: 20–100× wydajniejszy na wąskich benchmarkach, a na ML10 tylko 13% na testowych — najsłabszy z trzech.
4. **Variability of practice u dorosłych** niejednoznaczne lub sprzeczne; contextual interference w badaniach stosowanych d = 0,19 (Czyż 2021, Brady 2004).
5. **Specificity of learning** (Proteau) zakwestionowane w wersji mocnej: dodanie wzroku nie szkodzi (Bennett & Davids 1997), Elliott i in. 1995.
6. **Motor equivalence** w piśmie: klasyczna demonstracja (Raibert 1977) nie replikuje się w grupie dorosłych (Hughes i in.).
7. **Fast mapping**: szybkie przypisanie bez retencji po 5 min u 24-miesięcznych (Horst & Samuelson 2008; replikacje).
8. **Overlearning**: przewaga w retencji maleje z czasem (Driskell i in. 1992; Rohrer i in. 2005); brak danych o przeniesieniu.
9. **π0**: dla wcześniejszych modeli „najsilniejsze są te trenowane od zera na docelowych zadaniach” — pretrening nie zawsze pomaga.
10. **Duan 2017**: nawet skryptowy ekspert często zawodzi na najtrudniejszych zadaniach; LSTM przeuczają się wraz z liczbą celów.
11. **Object-centric**: odporność niestabilna przy niestrukturalnych zmianach (Dittadi 2022).
12. **SFT jako warunek RL**: Chu 2025 — bez SFT RL nie startuje (model nie trzyma formatu), więc „RL generalizuje” zależy od wcześniejszej imitacji.

## Niespójności i sprzeczności
**Między pracami**
- *Kształt krzywej odległości.* Shepard 1987 i Yosinski 2014: przeniesienie maleje (wykładniczo/monotonicznie) z odległością. Lee, Goldt, Saxe 2021 i Ramasesh 2020: **pośrednie** podobieństwo daje największe zapominanie (nie-monotoniczność). Braun 2009: o szybkości decyduje przynależność do struktury, nie bliskość parametrów (hipoteza bliskości odrzucona). → T28 musi wybrać: oś X = odległość w parametrach czy w strukturze/reprezentacji; i dopuścić garb pośrodku.
- *PEARL* (20–100× wydajniejszy; Rakelly 2019) vs Meta-World (13% test na ML10; Yu 2019).
- *Harlow*: przegląd wtórny mówi o 90% „na pierwszej próbie” nowego problemu, co jest logicznie niemożliwe (w próbie 1 wybór jest losowy) — chodzi zapewne o próbę 2. Do weryfikacji u źródła.
- *Proteau*: szkoda z praktyki rośnie (1992) vs dodanie wzroku pomaga (Bennett & Davids 1997).
- *Gick & Holyoak*: ~75% z podpowiedzią (1980, wg Gentner) vs 7% → 60% (inne badanie z serii) — liczby z różnych eksperymentów mieszane w źródłach wtórnych.

**Między nagłówkami few-shot a ukrytym kosztem z góry**
- „One-shot” Duan = 140 000 demo z góry; „one-shot visual” Finn = ~1300 demo; „instantly from one or two demonstrations” (Instant Policy) = nieskończona symulacja; „few-shot prompting” (Code as Policies) = pretrening LLM + ręczne prymitywy; π0 „nowa umiejętność” = 10 000 h + 5–100 h fine-tuningu.
- „Few-shot” MAML = jakość cech z meta-treningu (Raghu) — nie szybkie uczenie się w czasie testu.
- Ludzie (4,5 próby; „minuty” w Atari) — koszt z góry nieliczony; Lake i in. sami zaznaczają, że gracz „likely had prior experience”.

**Między ludźmi a maszynami**
- *Zmienność:* u maszyn różnorodność otoczeń/obiektów jest „far more important” niż liczba demo, z prawem potęgowym (Lin 2024); u dorosłych ludzi efekt zmienności ćwiczeń niejednoznaczny, contextual interference d = 0,19. Możliwe wyjaśnienie: dorośli już *mają* schemat (Czyż: zmienność pomaga przy tworzeniu schematu, nie przy dopasowaniu parametrów), maszyny uczą się od zera → przewidywanie: korzyść ze zmienności maleje z wcześniejszą wiedzą ucznia.
- *Niezmienniczość obrotu:* u maszyn „za darmo” z ekwiwariantnej architektury (NDF, Equivariant SAC); u ludzi adaptacja rotacji nie przenosi się po kierunkach (Krakauer 2000), a pismo innym efektorem jest w większości nieczytelne. Mózg nie wygląda na system z wbudowaną pełną ekwiwariancją ruchu — T30 nie może się powoływać na „tak robi mózg” bez zastrzeżeń.
- *Far transfer:* zgodność — u ludzi ≈ 0, u maszyn brak dowodów (Lin wprost nie bada, Mandi: meta-RL nie pomaga ponad pretrening).
- *Droga do wyniku:* zgodność kierunku — ludzie: zrozumienie > zapamiętanie przy przeniesieniu, ale droższe na starcie (Hilgard 1953); maszyny: RL > SFT przy OOD, ale RL wymaga SFT na start (Chu) i jest droższy w krokach.
- *Specyficzność z długiej praktyki:* u ludzi sporna (Proteau vs Bennett & Davids); u maszyn dobrze udokumentowana (CoinRun; underspecification) i zgodna z projektowym r = −0,85 — ale u maszyn ta sama korelacja może wynikać z szumu ziaren (D'Amour, McCoy), nie z ilości praktyki.

## Luki i kandydaci na tezy
Każda pozycja: rozumowanie → użyte zapytania → jedna linia taniego, falsyfikowalnego testu (NIE uruchamiać).

**L1. Krzywa T28 może mieć garb (nie-monotoniczność) dla ucznia ze wspólnymi wagami, a nie mieć go dla ucznia z rozdzieloną wiedzą.**
- Rozumowanie: Lee/Goldt/Saxe 2021 + Ramasesh 2020 — pośrednie podobieństwo → największa interferencja; Tripuraneni 2020 — przy rozdziale h | f koszt nowego zadania ~ C(f). Rozdział (zamrożone h + mała głowica) powinien usuwać garb.
- Zapytania: arXiv 2107.04384; WebSearch „Shepard 1987 universal law of generalization exponential psychological distance”; arXiv 1411.1792; arXiv 2006.11650.
- Test: ramię 2-DoF w symulacji, źródło = rotacja 0°, cele = rotacje 0–180° co 15°; próby do kryterium dla (a) pełnego douczania, (b) zamrożone cechy + głowica; obalenie, jeśli obie krzywe są monotoniczne i pokrywają się w granicach rozrzutu ziaren.

**L2. Oś X w T28 powinna być odległością w reprezentacji ucznia, nie w parametrach zadania.**
- Rozumowanie: Shepard — uogólnienie zależy od odległości w przestrzeni psychologicznej; Braun — struktura, nie bliskość; Krakauer — rotacja vs gain generalizują różnie przy tej samej „odległości” parametrycznej.
- Zapytania: Europe PMC `TITLE:"structural learning" AND AUTH:"Braun"`; WebSearch „Krakauer 2000 generalization visuomotor rotation learning narrow directional tuning trained direction”.
- Test: 20 zadań pochodnych; korelacja prób do kryterium z (a) odległością parametrów, (b) odległością reprezentacji (CKA/kąt podprzestrzeni) po zadaniu źródłowym; obalenie, jeśli |r(a)| ≥ |r(b)|.

**L3. T29 przy równym 100%: droga przez próby-pytania/RL daje mniej prób na zadaniach podobnych niż droga przez naśladowanie — efekt większy niż rozrzut ziaren.**
- Rozumowanie: Liu 2025 (+42,6% OOD przy równym ID), Chu 2025; ale McCoy/D'Amour — rozrzut ziaren może być tej samej wielkości.
- Zapytania: WebSearch „"What Can RL Bring to VLA Generalization" empirical study out-of-distribution SFT”; arXiv 2501.17161, 1911.02969, 2011.03395.
- Test: 10 ziaren × 2 drogi (BC z demonstracji vs RL) do 100% na sięganiu; próby do kryterium na 5 zadaniach podobnych; obalenie, jeśli różnica między drogami < odchylenia między ziarnami w obrębie drogi.

**L4. Projektowe r = −0,85 to specjalizacja z ilości treningu, a nie tylko szum ziaren.**
- Rozumowanie: CoinRun i Proteau (specyficzność rośnie z praktyką) vs underspecification (losowy wybór predyktora). Tylko specjalizacja przewiduje odwrócone U przeniesienia w funkcji dodatkowego treningu po kryterium.
- Zapytania: arXiv 1812.02341; WebSearch „Proteau specificity of learning hypothesis vision manual aiming extended practice removal of vision”; WebSearch „Driskell Willis Copper 1992 overlearning meta-analysis effect size retention decline”.
- Test: zapisz punkty kontrolne przy 1×, 2×, 4×, 8× liczby prób do kryterium; zmierz koszt przeniesienia na 5 zadań bliskich; obalenie, jeśli koszt maleje monotonicznie z dodatkowym treningiem.

**L5. Zmienność w obrębie jednej czynności (przy tym samym budżecie prób) obniża krzywą T28 dla zadań bliskich i średnich — bardziej dla ucznia od zera niż dla ucznia z gotowym schematem.**
- Rozumowanie: Lin 2024 (różnorodność ≫ liczba), Braun 2009 (losowe parametry → struktura), Czyż 2021 (u dorosłych słabo — schemat już jest).
- Zapytania: Europe PMC `TITLE:"variability of practice" AND (meta-analysis OR review)`; arXiv 2410.18647.
- Test: ten sam budżet prób, stałe vs losowe pozycje/tempo celu; próby do kryterium na nowych pozycjach i obrotach; obalenie, jeśli różnica ≤ rozrzut ziaren.

**L6. T30 daje przeniesienie „za darmo” tylko dla symetrii obecnych w zadaniu (przesunięcie, obrót celu), a nie dla zmian dynamiki (długość ogniwa, masa).**
- Rozumowanie: NDF/Equivariant SAC/DMP — zyski z symetrii geometrycznych; Krakauer — u ludzi rotacja lokalna, gain globalny; DMP — awarie skalowania.
- Zapytania: arXiv 2112.05124, 2203.04923; WebSearch „Ijspeert 2013 dynamical movement primitives generalization new goal temporal scaling spatial scaling invariance”; WebSearch „motor equivalence handwriting different effectors Raibert 1977 same style arm hand foot mouth”.
- Test: to samo zadanie z wejściem bezwzględnym XY vs względnym (cel − chwytak, w układzie ciała); zero-shot na przesuniętych/obróconych celach i na zmienionej długości ogniwa; obalenie, jeśli zapis względny nie poprawia przesunięć/obrotów albo poprawia też zmianę długości ogniwa (wtedy mechanizm jest inny niż symetria).

**L7. Uczciwy budżet: few-shot opłaca się dopiero po N* = koszt_z_góry / oszczędność_na_zadanie zadaniach; T28 powinna raportować N*.**
- Rozumowanie: tabela kosztów (Duan 140 000 demo, π0 10 000 h itd.); Mandi — prostszy pretrening tak samo dobry; żadna praca nie podaje N*.
- Zapytania: arXiv 1703.07326, 1709.04905, 2410.24164, 2206.03271, 1910.10897.
- Test: w symulacji zmierz koszt etapu ogólnego (model ciała) i próby na 10 kolejnych zadań vs uczenie każdego od zera; obalenie T28 w wersji praktycznej, jeśli łączny budżet nie spada poniżej sumy „od zera” po 10 zadaniach.

**L8. Problem dostępu: uczeń z wiedzą ogólną nie wykorzysta jej bez „podpowiedzi”, który moduł/strukturę zastosować (Gick & Holyoak).**
- Rozumowanie: ludzie — 75% z podpowiedzią vs mało spontanicznie; maszyny — Meta-World ML10/45 wymaga identyfikacji zadania z doświadczenia (słabe wyniki); próby-pytania (T24/T26) mogą pełnić rolę „podpowiedzi”.
- Zapytania: WebSearch „Gick Holyoak 1980 radiation problem percent solved without hint analogical transfer”; WebSearch „Gick Holyoak 1983 schema induction analogical transfer two analogs comparison percent spontaneous transfer”.
- Test: ten sam uczeń z biblioteką prymitywów, z jawnym identyfikatorem zadania vs bez niego (musi wywnioskować z 1–3 prób); obalenie, jeśli różnica w próbach do kryterium ≤ 1 próba.

**L9. Robotyczny odpowiednik structural learning: losowe parametry jednej struktury w treningu (np. losowa rotacja/wzmocnienie mapowania akcji) przyspieszają naukę nowego parametru i zmniejszają interferencję przy parametrze przeciwnym.**
- Rozumowanie: Braun 2009 (ludzie); w ML odpowiednik to meta-RL na wąskim rozkładzie — działa (PEARL, ML1), ale nie mierzono interferencji.
- Zapytania: Europe PMC `TITLE:"structural learning" AND AUTH:"Braun"`; arXiv 1903.08254.
- Test: polityka sięgania trenowana ze stałym mapowaniem vs z losową rotacją mapowania; potem +60° i −60°; obalenie, jeśli grupa losowa nie jest szybsza na +60° ani nie ma mniejszej interferencji przy −60°.

### Pełna lista użytych zapytań (do odtworzenia)
- WebSearch: „Sala Gobet second-order meta-analysis near and far transfer cognitive training Collabra”; „Gick Holyoak 1980 radiation problem percent solved without hint analogical transfer”; „Adolph 2000 specificity of learning infants sitting crawling gap posture”; „Proteau specificity of learning hypothesis vision manual aiming extended practice removal of vision”; „Driskell Willis Copper 1992 overlearning meta-analysis effect size retention decline”; „Krakauer 2000 generalization visuomotor rotation learning narrow directional tuning trained direction”; „Harlow 1949 formation of learning sets monkeys object discrimination problems percent correct trial 2”; „Barnett Ceci 2002 "when and where do we apply what we learn" taxonomy far transfer nine dimensions”; „Shepard 1987 universal law of generalization exponential psychological distance”; „Katona 1940 organizing and memorizing learning by understanding versus memorization transfer matchstick problems”; „bilateral transfer motor skill meta-analysis interlimb transfer magnitude percent”; „"What Can RL Bring to VLA Generalization" empirical study out-of-distribution SFT”; „Gick Holyoak 1983 schema induction analogical transfer two analogs comparison percent spontaneous transfer”; „Ijspeert 2013 dynamical movement primitives generalization new goal temporal scaling spatial scaling invariance”; „motor equivalence handwriting different effectors Raibert 1977 same style arm hand foot mouth”; „Tsividis 2017 human learning in Atari humans reach DQN performance minutes Frostbite experiment”; „Horst Samuelson 2008 fast mapping slow learning retention 24-month-olds novel words five minutes”.
- Europe PMC REST (search): `TITLE:"far transfer" AND AUTH:"Sala"`; `TITLE:"structural learning" AND AUTH:"Braun"`; `TITLE:"overlearning" AND AUTH:"Shibata"`; `TITLE:"rapid trial-and-error learning"`; `TITLE:"variability" AND TITLE:"generalization" AND AUTH:"Raviv"` (Raviv i in. 2022 TiCS — bez pełnego tekstu); `TITLE:"variability of practice" AND (meta-analysis OR review)`. Pełne teksty: PMC5724589, PMC2669412, PMC7933225 (PMC7703630 i PMC5323354 — brak pełnego tekstu przez REST).
- arXiv (pełny tekst html/pdf): 2011.03395, 1911.02969, 2501.17161, 2206.03271, 1703.07326, 1709.04905, 1907.09620, 1910.10897, 1903.08254, 2107.04384, 2411.12633, 2410.18647, 2112.05124, 1604.00289, 1812.02341, 2505.19789, 2410.24164. arXiv (abstrakty): 1909.09157, 2004.07780, 1905.11979, 1411.1792, 2203.04923, 2209.07753, 2003.11539, 2107.00637, 2006.11650.

### Bilans czytania
- Pełny tekst (filtrowany): 20 (S1–S7, S9–S17, S26, S27, S35, S36). Abstrakt: 9 (S18–S25, S37). Snippet: 15 (S8, S28–S34, S38–S44). Razem 44 źródła.
- Liczby oznaczone **[PAMIĘĆ — NIEZWERYFIKOWANE]**: MIL realny robot ~90% vs ~25%; CoinRun ~16 000 poziomów; Harlow ~344 problemy; Gick & Holyoak 1983 ~20% vs ~50%; Chase & Simon / Gobet & Simon (ekspert vs losowe układy).
