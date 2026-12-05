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

