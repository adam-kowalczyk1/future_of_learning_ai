# „Myślenie” jako zasób uczenia się: kiedy wewnętrzne obliczenia (planowanie, wyobraźnia, symulacja, replay, rozumowanie w czasie testu) zastępują prawdziwe próby lub dane — u zwierząt, ludzi i maszyn — wątek B1 (stan na 2026-12-05)

Notatka robocza dla wątku „jakieś myślenie” (prośba właściciela). Buduje na tezach T26 (umysł zadający sobie lepsze pytania), T27 (model własnego ciała → mało prób po uszkodzeniu) i T28 (liczba prób = to, czego uczeń jeszcze nie wie); tych tez nie badam od nowa. Tylko literatura; nic nie uruchamiałem.

**Oznaczenia głębokości czytania (jak w notatkach B4):** **[PT]** = pełny tekst czytany wybiórczo filtrem słów kluczowych (abstrakt + akapity z wynikami/ograniczeniami); **[A]** = tylko abstrakt; **[S]** = tylko fragment z wyszukiwarki; **[W]** = liczba podana wtórnie przez inną pracę, niesprawdzona w oryginale; **[P]** = z pamięci, NIEZWERYFIKOWANE.

**Dostęp:** arXiv PDF → `pdftotext` działał; pozostałe — patrz przy źródłach.

---

## Karty źródeł (numeracja Z1…)

### Maszyny: planowanie z modelem, wymiana „trening ↔ myślenie”

**Z1. Jones A. L., „Scaling Scaling Laws with Board Games”, 2021, arXiv:2104.03113.** URL: https://arxiv.org/abs/2104.03113 **[PT]**
- AlphaZero na grze Hex przy różnych rozmiarach planszy; wydajność przy stałym budżecie obliczeń maleje przewidywalnie z rozmiarem gry.
- **Kurs wymiany trening ↔ szukanie w czasie testu:** „for each additional 10× of train-time compute, about 15× of test-time compute can be eliminated, down to a floor of a single-node tree search” (Fig. 9, plansza 9×9); zależność liniowa w log-obliczeniach. Wszystkie główne wyniki użyły drzewa 64 węzłów w ewaluacji (tak samo jak w treningu); większe drzewo w teście „can substantially improve the performance” (Fig. 8, wydajność danego snapshotu jest sigmoidalna w budżecie testowym, drzewa 1–512 węzłów).
- Agent z 2× większym budżetem obliczeń wygrywa ok. 2/3 partii (analogia „puli losowych strategii”).
- Interpretacja autora: optymalizacja w teście dotyczy jednej próbki, a trening musi optymalizować cały rozkład — dlatego test-time compute jest „tańszy”, ale nie nieskończenie.
- **Ograniczenia:** jedna gra (Hex, deterministyczna, idealny symulator — model świata jest DOKŁADNY), tylko plansze ≤9×9 dla kalibracji Elo (MoHex = 0 Elo); autor sam pisze, że gładkość „could plausibly be a property unique to Hex”. Kurs 10×↔15× dotyczy obliczeń, nie prawdziwych prób (samorozgrywka jest darmowa) — to nie jest kurs „myślenie ↔ doświadczenie”.

**Z2. Janner M., Fu J., Zhang M., Levine S., „When to Trust Your Model: Model-Based Policy Optimization” (MBPO), 2019, NeurIPS 2019, arXiv:1906.08253.** URL: https://arxiv.org/abs/1906.08253 **[PT]**
- Teoria: granica zwrotów (Theorem 4.1) z błędem modelu ε_m i przesunięciem polityki ε_π; przy pełnych wyobrażonych rolloutach błędy się składają — człon „scaling quadratically with the effective horizon, 1/(1−γ)”. Wzięta dosłownie granica dla rolloutów długości k jest maksymalna przy **k = 0, „corresponding to not using the model at all”** — teoria jest zbyt pesymistyczna; autorzy ratują ją empirycznym pomiarem, jak błąd modelu rośnie z przesunięciem polityki.
- Praktyka: krótkie rollouty modelem odgałęzione od prawdziwych stanów. **„MBPO’s performance on the Ant task at 300 thousand steps is the same as that of SAC at 3 million steps”** (≈10× mniej prawdziwych kroków); Hopper i Walker2d to odpowiednik 14 i 40 minut symulacji w czasie rzeczywistym.
- Ablacje: (a) SAC z tak samo wysoką liczbą kroków gradientu na próbkę (G = 20–40), ale bez danych z modelu, „does marginally speed up learning” — model jest potrzebny; (b) **rollout długości 1 „retains much of the benefit”**, „single-step model rollouts provide a baseline that is surprisingly difficult to beat”; model wystarcza na 200-krokowe rollouty, ale uczą gorzej; **500-krokowe „are too inaccurate for effective learning”**.
- **Ograniczenia:** symulowana lokomocja MuJoCo (gładka dynamika), 5 seedów; zysk „order of magnitude” tylko „on some tasks”.

**Z3. van Hasselt H., Hessel M., Aslanides J., „When to use parametric models in reinforcement learning?”, 2019, NeurIPS 2019, arXiv:1906.05243.** URL: https://arxiv.org/abs/1906.05243 **[PT]**
- Teza: experience replay to też „planowanie” — „use more computation without additional data to improve predictions and behaviour”. Hipoteza: gdy model służy tylko do generowania fikcyjnych przejść z obserwowanych stanów dla reguły skądinąd model-free, replay powinien być równie dobry lub lepszy.
- Wynik (Atari, reżim 100k interakcji): podrasowany „data-efficient Rainbow” **dorównał SimPLe po 70 000 interakcji, ok. 25% lepiej przy 100 000, lepszy w 17 z 26 gier**; przy tym 3,2 mln odtworzonych próbek vs 15,2 mln próbek z modelu w SimPLe.
- Mechanizm szkody: w Dyna z aproksymacją funkcji planowanie „can, perhaps surprisingly easily, lead to catastrophic learning updates”; planowanie w przód z kiepskim modelem aktualizuje PRAWDZIWY stan zmyślonym przejściem; **planowanie wstecz** aktualizuje stan zmyślony, więc jest mniej szkodliwe przy niedokładnym modelu (przykład four-rooms: backward szybciej niż forward).
- **Ograniczenia:** porównanie z jednym modelem (SimPLe); późniejsze metody (EfficientZero, DreamerV3) wyprzedziły oba — patrz Z?; wniosek dotyczy użycia modelu „tylko do fikcyjnych przejść z obserwowanych stanów”, nie planowania w czasie decyzji.

**Z4. Hamrick J. B., Friesen A. L., Behbahani F., Guez A., Viola F., Witherspoon S., Anthony T., Buesing L., Veličković P., Weber T., „On the role of planning in model-based deep reinforcement learning”, 2021, ICLR 2021, arXiv:2011.04021.** URL: https://arxiv.org/abs/2011.04021 **[PT]**
- Ablacje MuZero w 8 zadaniach (DM Control: Acrobot, Cheetah, Humanoid; Atari: Ms. Pacman, Hero; Minipacman; Sokoban; Go 9×9).
- **Gdzie planowanie pomaga:** względem wariantu „One-Step” — szukanie tylko do celów uczenia („Learn”) → 68,5% siły pełnego agenta; tylko do wyboru akcji w treningu („Data”) → 66,7%; oba („Learn+Data”) → 90,3%; plus szukanie w ewaluacji → 100% (mediany, N = 80). Czyli **większość zysku z planowania to zysk w UCZENIU (cele + lepszy rozkład danych), a nie w decyzji w teście**.
- Płytkie drzewa z prostymi rolloutami Monte-Carlo wystarczają „except in the most difficult reasoning tasks”; większy budżet szukania pomaga, ale „too many simulations have a detrimental effect in many” środowiskach. Nawet z idealnym symulatorem 25/125/625 symulacji dają medianowo **~2 punkty procentowe** zysku.
- **Szkoda:** BFS zamiast MCTS → „catastrophic drop in performance with any amount of search”, także z prawdziwym symulatorem — źródłem błędu jest funkcja wartości poza rozkładem polityki („compounding error in the transition model is not the only source of error”).
- **Transfer (T28):** agenci Minipacman trenowani na 5/10/100 labiryntach, test na nowych: z modelem wyuczonym „very slight gains … up to 125 simulations”, potem ostry spadek (składanie się błędów modelu); z idealnym symulatorem lepiej, zwłaszcza przy małej liczbie labiryntów treningowych, ale plateau „at a much lower value than what would be obtained by training the agent directly on the task”. Wniosek autorów: „Planning alone is insufficient to drive strong generalization”.
- **Ograniczenia:** jedna rodzina algorytmów (MuZero), zadania z gęstym treningiem (miliony kroków), nie mierzono reżimu małej liczby prób.

