# Kilka prób na nowe zadanie: przenoszenie (transfer) u ludzi i maszyn — i kiedy zawodzi (wątek B5, stan na 2026-12-05)

Status: W TOKU (plik zapisywany przyrostowo). Tylko literatura; nic nie uruchamiano.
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
- Ten sam model bazowy (Llama-3.2-Vision-11B wg pracy), dwie drogi doszkalania: SFT (naśladowanie) vs RL z nagrodą za wynik. Zadania: GeneralPoints (gra karciana „24” z wariantami reguł) i V-IRL (nawigacja w realnych ulicach z innym zapisem akcji).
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

