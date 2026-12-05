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

