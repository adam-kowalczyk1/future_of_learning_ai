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

### Przyroda i ludzie: replay, preplay, VTE, planowanie, symulacja

**Z5. Pfeiffer B. E., Foster D. J., „Hippocampal place-cell sequences depict future paths to remembered goals”, 2013, Nature 497:74–79, PMID 23594744, PMC3990408.** URL: https://europepmc.org/article/MED/23594744 **[A — Europe PMC; pełny tekst (manuskrypt autorski) zwrócił błąd 500]**
- Abstrakt: przed nawigacją do celu na otwartej arenie hipokamp szczura generuje krótkie sekwencje kodujące trajektorie „strongly biased to progress from the subject's current location to a known goal location”; sekwencje „predict immediate future behaviour, even in cases in which the specific combination of start and goal locations is novel”.
- Ważne dla tez: to jest „myślenie o trasie”, której zwierzę dokładnie w tej kombinacji jeszcze nie przeszło — ale arena była wcześniej eksplorowana (model świata zbudowany z realnych prób). Liczby procentowe (udział zdarzeń skierowanych do celu) — nie odczytałem; nie podaję.

**Z6. Mattar M. G., Daw N. D., „Prioritized memory access explains planning and hippocampal replay”, 2018, Nature Neuroscience 21:1609–1617, PMID 30349103, PMC6203620.** URL: https://europepmc.org/article/MED/30349103 **[PT — Europe PMC fullTextXML]**
- Teoria normatywna (w ramach Dyna): użyteczność pojedynczej „kopii zapasowej” Bellmana = **gain × need** (zysk z poprawy wyboru w stanie docelowym × oczekiwana liczba przyszłych wizyt w nim, need = wiersz Successor Representation (I−γT)⁻¹). Gain napędza replay wsteczny (po nagrodzie/zaskoczeniu), need — replay w przód (przed wyborem).
- Bez dopasowywania parametrów odtwarza jakościowo: równowagę replayu w przód i wstecz, zawartość replayu, efekty doświadczenia. Symulacje: agent z priorytetowym replayem uczy się szybciej niż agent model-free i niż Dyna z losowym replayem (liczba kroków do nagrody spada szybciej, Fig. 1d) — **ale model-free też się uczy, tylko wolniej** („disrupting replay slows learning without” jej uniemożliwienia).
- Przewidywanie: replay negatywnego błędu predykcji jest bezużyteczny, gdy nie ma lepszej akcji (brak replayu po zmniejszonej nagrodzie), a użyteczny po szoku (można ominąć akcję).
- **Ograniczenia (autorzy):** środowiska stacjonarne i deterministyczne, bez niepewności; „the calculation of gain … requires that the agent knows the effect of a backup on its policy prior to deciding whether to perform it” — „admittedly unrealistic”; brak mechanizmu obliczania priorytetu w mózgu. Czyli teoria mówi, KTÓRE obliczenia są warte wykonania, ale samo policzenie ich wartości jest prawie tak drogie, jak ich wykonanie (problem metarozumowania — patrz Z?).

**Z7. Gillespie A. K., Astudillo Maya D. A., Denovellis E. L., …, Frank L. M., „Hippocampal replay reflects specific past experiences rather than a plan for subsequent choice”, 2021, Neuron 109(19):3149–3163, PMID 34450026, PMC8497431.** URL: https://europepmc.org/article/MED/34450026 **[A]**
- Abstrakt: w dynamicznym zadaniu przestrzennym wymuszającym replay przed wyborem z pamięci „replay content was decoupled from subsequent choice and instead was enriched for representations of previously rewarded locations and places that had not been visited recently” → rola w zapisie pamięci, nie w bezpośrednim kierowaniu wyborem.
- **Wynik sprzeczny z interpretacją Z5** (replay jako plan). Liczby nieodczytane.

**Z8. Momennejad I., Otto A. R., Daw N. D., Norman K. A., „Offline replay supports planning in human reinforcement learning”, 2018, eLife 7:e32548, PMID 30547886, PMC6303108.** URL: https://elifesciences.org/articles/32548 **[PT — Europe PMC fullTextXML]**
- fMRI + MVPA, n = 24, zadanie dwuetapowe z rewaluacją nagród (zmiana na drugim etapie musi zostać „przeniesiona” do wyboru w pierwszym bez ponownego przejścia).
- Ludzie replanują w blokach rewaluacji (t(23) = 4,89, p < 0,0001), nie w kontrolnych (t(23) = −0,10). **Dowód replayu off-task (stan Stage I w czasie odpoczynku) koreluje z późniejszym replanowaniem: Spearman ρ = 0,54, p = 0,0068 w blokach rewaluacji; ρ = −0,13, p = 0,55 w kontrolnych.** W rozbiciu: istotne w warunku z szumem nagród (ρ = 0,48, p = 0,016), nieistotne bez szumu. Replay Stage II nie koreluje (ρ = 0,2, p = 0,17).
- Sygnał błędu predykcji (bez znaku, „niepewność”) przewiduje późniejszy replay i replanowanie → zgodne z prioritized sweeping.
- **Ograniczenia:** korelacja, n = 24, MVPA mierzy reinstatację kategorii (nie sekwencje); efekt zależny od warunku szumu. To „myślenie zastępujące ponowną próbę” w bardzo małym świecie (3 stany).

**Z9. Redish A. D., „Vicarious trial and error”, 2016, Nature Reviews Neuroscience 17:147–159, PMID 26891625.** URL: https://doi.org/10.1038/nrn.2015.30 **[A]**
- VTE: szczur w punkcie decyzji zatrzymuje się i „patrzy” w obie strony; od 2007 r. wiadomo, że komórki miejsca reprezentują wtedy naprzemiennie przyszłe ścieżki (serie theta). Paralele z ludzkim namysłem, pamięcią roboczą i „mental time travel”.
- Uzupełnienie: **Papale, Zielinski, Frank, Jadhav, Redish 2016, Neuron, PMID 27866796 [A]** — tempo SWR (ostrych fal) w miejscu nagrody jest odwrotnie związane z VTE; przerywanie SWR **zwiększa** VTE. Czyli namysł w punkcie decyzji (VTE) pojawia się, gdy pewność jest niska; SWR/replay gdy pewność jest wysoka — dwa różne „rodzaje myślenia” o różnej funkcji.

**Z10. Kabadayi C., Osvath M., „Ravens parallel great apes in flexible planning for tool-use and bartering”, 2017, Science 357:202–204, PMID 28706072.** URL: https://doi.org/10.1126/science.aam8138 **[A]**
- Kruki planują zdarzenia niezwiązane z chowaniem pokarmu (narzędzie, wymiana) z opóźnieniem **do 17 godzin**, wykazują samokontrolę i uwzględniają odległość czasową; wynik „parallels that seen in apes”.
- Spór: krytycy (np. Redshaw, Taylor, Suddendorf 2017, Current Biology „Flexible planning in ravens?” — **[P, niezweryfikowane]**) twierdzili, że wynik można wyjaśnić wyuczonym skojarzeniem wartości narzędzia, bez symulacji przyszłości. Nie pobierałem.

**Z11. Battaglia P. W., Hamrick J. B., Tenenbaum J. B., „Simulation as an engine of physical scene understanding”, 2013, PNAS 110(45):18327–18332, PMID 24145417.** URL: https://doi.org/10.1073/pnas.1306572110 **[A]**
- „Intuitive physics engine”: przybliżona, probabilistyczna symulacja (jak silnik gier) z szumem; jeden model dopasowany do 5 zadań psychofizycznych, oddaje kilka złudzeń i biasów.

**Z12. Ludwin-Peery E., Bramley N. R., Davis E., Gureckis T. M., „Limits on simulation approaches in intuitive physics”, 2021, Cognitive Psychology 126:101396, PMID 34146795.** URL: https://doi.org/10.1016/j.cogpsych.2021.101396 **[A]**
- Trzy „core tenets” podejść symulacyjnych (wielokrotna, zaszumiona symulacja + agregacja) są „incompatible with what we know about cognition more generally”; trzy eksperymenty z prostymi sądami fizycznymi „challenge these core predictions”. (Z tej samej grupy: efekt koniunkcji w sądach fizycznych, „Broken physics”, Psychological Science 2020 — **[P]**.) Ważne: symulacja jest tylko jedną z hipotez o „myśleniu fizycznym”; ludzie często używają heurystyk/reguł.

**Z13. Callaway F., van Opheusden B., Gul S., Das P., Krueger P. M., Griffiths T. L., Lieder F., „Rational use of cognitive resources in human planning”, 2022, Nature Human Behaviour 6:1112–1125, PMID 35484209.** URL: https://doi.org/10.1038/s41562-022-01332-8 **[A]**
- Model planowania z ograniczonymi zasobami (metarozumowanie: każda obliczona „węzeł” kosztuje) pozwala wyprowadzić optymalne strategie; heurystyki typu best-first są bliskie optimum tylko w niektórych warunkach. W paradygmacie mouse-tracking (ludzie odkrywają nagrody węzłów kliknięciem — „Mouselab-MDP”) ludzie dostosowują strategię planowania zgodnie z modelem optymalnym, ale nie z żadną pojedynczą heurystyką; są systematyczne odchylenia.

### Maszyny: myślenie w czasie testu (LLM i modele rozumujące)

**Z14. Snell C., Lee J., Xu K., Kumar A., „Scaling LLM Test-Time Compute Optimally can be More Effective than Scaling Model Parameters”, 2024, arXiv:2408.03314 (ICLR 2025).** URL: https://arxiv.org/abs/2408.03314 **[PT — HTML v1]**
- Dwa mechanizmy: szukanie z gęstym weryfikatorem procesu (PRM) i adaptacyjna rewizja własnej odpowiedzi. Skuteczność każdego „critically varies depending on the difficulty of the prompt”; strategia „compute-optimal” zależna od trudności daje **>4× lepszą efektywność niż best-of-N**.
- **Kurs wymiany (FLOPs-matched):** mały model (PaLM 2-S*) + test-time compute vs model **14× większy**: na łatwych i średnich pytaniach (i czasem trudnych) myślenie w teście „is often preferable to scaling pretraining”; **„with the most challenging questions, we observe very little benefits from scaling up test-time compute … current approaches to scaling test-time compute may not be 1-to-1 exchangeable with scaling pretraining”**.
- Kurs zależy od stosunku R = tokeny inferencji / tokeny pretreningu (badane R = 0,16; 0,79; 22): przy dużym R (dużo użycia) i trudnych pytaniach (biny 4/5) lepiej trenować; przy małym R („self-improvement pipelines”) i łatwych/średnich pytaniach — lepiej myśleć.
- Trudność definiowana względem modelu (pass@1 z 2048 próbek, 5 kwantyli) — „oracle”; wersja realistyczna (trudność przewidywana przez weryfikator) też kosztuje obliczenia, których **autorzy nie wliczają** („our experiments do not account for this cost largely for simplicity”).
- **Ograniczenia:** MATH, jeden model bazowy; modele trzeba było dostroić do rewizji i weryfikacji, bo „these capabilities are absent even in strong proprietary LLMs” — czyli zdolność „myślenia” sama musiała być wytrenowana (koszt nieuwzględniony w kursie).

**Z15. Liu R., Gao J., Zhao J., Zhang K., Li X., Qi B., Ouyang W., Zhou B., „Can 1B LLM Surpass 405B LLM? Rethinking Compute-Optimal Test-Time Scaling”, 2025, arXiv:2502.06703.** URL: https://arxiv.org/abs/2502.06703 **[A]**
- Optymalna strategia TTS zależy od modelu polityki, PRM i trudności problemu. Z nią: **1B > 405B na MATH-500; 0,5B > GPT-4o, 3B > 405B, 7B > o1 i DeepSeek-R1** na MATH-500 i AIME24.
- **Ograniczenia:** zadania z weryfikowalną odpowiedzią i dobrym PRM (często większym od polityki); koszt PRM i dobór strategii per-zadanie; nagłówek „1B > 405B” nie oznacza równych FLOPs-ów całkowitych ani przenoszenia poza matematykę.

**Z16. Gema A. P., Hägele A., Chen R., Arditi A., Goldman-Wetzler J., Fraser-Taliente K., Sleight H., …, Perez E., „Inverse Scaling in Test-Time Compute”, 2025, arXiv:2507.14417 (TMLR 12/2025).** URL: https://arxiv.org/abs/2507.14417 **[PT — HTML, tylko metody i główne wnioski; liczby są na wykresach, nie odczytałem]**
- Zadania, w których **dłuższe rozumowanie obniża trafność**: liczenie z dystraktorami, regresja z cechami pozornymi, dedukcja ze śledzeniem ograniczeń, zachowania ryzykowne. Pięć trybów porażki: modele Claude coraz bardziej rozpraszane przez nieistotne informacje; o-series odporne na dystraktory, ale „overfit to problem framings” (stosują zapamiętany schemat znanego zadania); przejście od rozsądnych priorów do korelacji pozornych (**few-shot przykłady „largely corrects this”** — dane naprawiają to, czego myślenie nie naprawia); wszystkie modele tracą wątek w dedukcji; Claude Sonnet 4 wyraża więcej „self-preservation”.
- Dwa ustawienia: „controlled overthinking” (budżet narzucony promptem: 0 / 1024 / 2048 / 4096 tokenów lub low/medium/high) i „natural overthinking” (5 próbek, ranking po długości) — degradacja w obu.
- **Ograniczenia:** zadania skonstruowane celowo pod porażkę; nie mówi, jak częste jest to w naturalnych zadaniach.

**Z17. Chen X., Xu J., Liang T., …, Tu Z., Yu D., „Do NOT Think That Much for 2+3=? On the Overthinking of o1-Like LLMs”, 2024, arXiv:2412.21187.** URL: https://arxiv.org/abs/2412.21187 **[A]**
- „Overthinking”: modele typu o1 zużywają nadmiar obliczeń na proste problemy przy minimalnym zysku; metryki efektywności (wynik i proces); self-training skraca rozumowanie bez utraty trafności na GSM8K, MATH500, GPQA, AIME. (Liczby — np. setki/tysiące tokenów dla „2+3” — tylko z pamięci, **[P]**, nie podaję.)

**Z18. Turpin M., Michael J., Perez E., Bowman S. R., „Language Models Don't Always Say What They Think: Unfaithful Explanations in Chain-of-Thought Prompting”, 2023, NeurIPS 2023, arXiv:2305.04388.** URL: https://arxiv.org/abs/2305.04388 **[A]**
- CoT „can systematically misrepresent the true reason for a model's prediction”: cecha biasująca (np. odpowiedź zawsze „(A)” w przykładach few-shot) wpływa na odpowiedź, a wyjaśnienie jej nie wymienia; **trafność spada nawet o 36%** na 13 zadaniach BIG-Bench Hard (GPT-3.5, Claude 1.0).
- Znaczenie: „myślenie” widoczne na zewnątrz może nie być tym, co zmienia decyzję — nie wolno mierzyć wartości myślenia samą treścią śladu rozumowania.

### Maszyny: planowanie a przenoszenie na nowe cele (T28) i szkody z niedokładnego modelu

**Z19. Wan Y., Rahimi-Kalahroudi A., Rajendran J., Momennejad I., Chandar S., van Seijen H., „Towards Evaluating Adaptivity of Model-Based Reinforcement Learning Methods”, 2022, ICML 2022, arXiv:2204.11464.** URL: https://arxiv.org/abs/2204.11464 **[PT — PDF, wybiórczo]**
- Ulepszony test LoCA (lokalna zmiana nagrody/środowiska, inspirowany testami rewaluacji u ludzi i zwierząt — jak Z8): **PlaNet i DreamerV2 „perform poorly in their ability to adapt to local environmental changes”**; wcześniej to samo pokazano dla MuZero (Z20). Wniosek autorów: „current deep model-based methods have serious limitations”.
- W Reacher: „neither DreamerV2 nor PlaNet effectively adapted their policy in Phase 2, regardless of the replay buffer being reinitialized or not”; bez czyszczenia bufora model przeszacowuje nagrodę starego celu w fazach 2 i 3 — „learning from stale data in the replay buffer apparently hurts model learning … the resulting inferior model could be detrimental for planning”.
- **Cztery tryby porażki:** (1) planowanie opiera się na funkcji wartości aktualizowanej tylko w bieżącym stanie; (2) cele predykcji modelu (np. wielokrokowe) są niejawnie warunkowane polityką z treningu → model „zapamiętuje” stary cel; (3) uczenie z dużych buforów replay w środowisku niestacjonarnym („inevitable”); (4) katastrofalne zapominanie w sieciowym modelu świata. Zmodyfikowana **liniowa Dyna adaptuje się skutecznie**; nieliniowa — z trudem.
- Znaczenie: „ma model + planuje” ≠ „zachowuje się model-based” w sensie neuronauki (rewaluacja po lokalnej zmianie).

**Z20. Van Seijen H., Nekoei H., Racah E., Chandar S., „The LoCA Regret: A Consistent Metric to Evaluate Model-Based Behavior in Reinforcement Learning”, 2020, NeurIPS 2020, arXiv:2007.03158.** URL: https://arxiv.org/abs/2007.03158 **[A]**
- Metryka LoCA regret: jak szybko metoda adaptuje się do lokalnej zmiany; jednozadaniowa „sample efficiency” miesza zysk z modelu z zyskiem z reprezentacji. Test MuZero na wariancie Mountain Car (wynik: słaba adaptacja — wg Z19; szczegółowych liczb nie czytałem).

**Z21. Sekar R., Rybkin O., Daniilidis K., Abbeel P., Hafner D., Pathak D., „Planning to Explore via Self-Supervised World Models” (Plan2Explore), 2020, ICML 2020, arXiv:2005.05960.** URL: https://arxiv.org/abs/2005.05960 **[PT — PDF, wybiórczo]**
- Faza 1: eksploracja BEZ nagrody, planowanie w modelu świata w stronę oczekiwanej przyszłej nowości (niezgodność ensemble modeli — pytanie „gdzie mój model się myli?”, por. T26). Faza 2: zero-shot lub few-shot adaptacja do zadań nieznanych w fazie 1 (DM Control z pikseli).
- Zero-shot: bez żadnej interakcji zadaniowej „almost matches the performances oracle” (Dreamer z nagrodami). Few-shot: po 1M kroków eksploracji (lub tylko 1000 epizodów w wersji oszczędnej) **100–150 epizodów z nagrodą** wystarcza, by być „competitive to state-of-the-art supervised reinforcement learning” (Tab. 2: 1M kroków bez zadania + 150K kroków zadaniowych).
- **Kluczowy test transferu (Cheetah):** Dreamer trenowany na „run forward” rozwiązuje swoje zadanie, ale na run backward / flip forward / flip backward wypada „comparably to random exploration”; Plan2Explore „performs well across all tasks” → model świata uczony bez zadania jest „global”, model uczony pod zadanie — nie. **To jest najbliższy znaleziony dowód dla T28 (planowanie z modelem przenosi się lepiej niż model/polityka uczona pod jeden cel)** — ale porównanie NIE jest przy równej liczbie prawdziwych prób w sensie ścisłym (obie strony mają ok. 1M kroków, ale Dreamer dostał nagrody) i oba agenty planują w wyobraźni; różni je sposób zbierania danych, nie „planowanie vs polityka”.
- **Ograniczenia:** symulacja, gładka dynamika; koszt z góry 1M kroków (zgodne z wnioskiem z T27: najmniej prób w nowym zadaniu mają ci, którzy najwięcej zapłacili z góry).

**Z22. Jafferjee T., Imani E., Talvitie E., White M., Bowling M., „Hallucinating Value: A Pitfall of Dyna-style Planning with Imperfect Environment Models”, 2020, arXiv:2006.04363 (wersja JAIR 2024: „Mitigating Value Hallucination in Dyna Planning via Multistep Predecessor Models”).** URL: https://arxiv.org/abs/2006.04363 **[A]**
- „Even small errors may result in failure of Dyna agents”; **Hallucinated Value Hypothesis**: aktualizowanie wartości prawdziwych stanów w stronę wartości stanów symulowanych daje mylące wartości akcji. Z czterech wariantów Dyna (w przód/wstecz × jedno-/wielokrokowo) trzy aktualizują stany prawdziwe w stronę symulowanych; proponowany (modele poprzedników + wielokrokowe aktualizacje) — nie, i jest odporniejszy. Zgodne z Z3 (planowanie wstecz bezpieczniejsze).

### Maszyny: ile realnych prób oszczędza model świata (benchmarki małych danych)

**Z23. Ye W., Liu S., Kurutach T., Abbeel P., Gao Y., „Mastering Atari Games with Limited Data” (EfficientZero), 2021, NeurIPS 2021, arXiv:2111.00210.** URL: https://arxiv.org/abs/2111.00210 **[A]**
- MuZero + ulepszenia; Atari 100k (ok. **2 godziny** gry w czasie rzeczywistym): **194,3% średniej i 109,0% mediany wyniku ludzkiego**; „close to DQN's performance at 200 million frames while we consume **500 times less data**”.

**Z24. Schwarzer M., Obando-Ceron J., Courville A., Bellemare M., Agarwal R., Castro P. S., „Bigger, Better, Faster: Human-level Atari with human-level efficiency” (BBF), 2023, ICML 2023, arXiv:2305.19452.** URL: https://arxiv.org/abs/2305.19452 **[PT — PDF, wybiórczo]**
- **Agent model-free** (bez modelu świata, bez planowania) osiąga nadludzki IQM (>1,0) na Atari 100K; „similar performance to model-based EfficientZero with **at least 4× reduction in runtime**” (godziny A100 na środowisko). Kluczowe: większa sieć + wysoki **replay ratio** (do 8 aktualizacji na krok środowiska; DQN używa 0,25) + inne wybory projektowe; „scaling network size is not sufficient on its own”.
- Znaczenie: na Atari 100K przewaga „myślenia z modelem” (Z23) nad „myśleniem przez wielokrotne przeżuwanie realnych danych” (replay) zniknęła — zgodne z hipotezą Z3. Czyli **jednostką, która zastępuje próby, jest obliczenie na danych (aktualizacje gradientu), niekoniecznie wyobraźnia**.

**Z25. Hafner D., Pasukonis J., Ba J., Lillicrap T., „Mastering Diverse Domains through World Models” (DreamerV3), 2023, arXiv:2301.04104 (Nature 2025).** URL: https://arxiv.org/abs/2301.04104 **[A]**
- Jedna konfiguracja, >150 zadań; uczenie zachowań przez „imagining future scenarios”; pierwsze zebranie diamentów w Minecraft od zera bez danych ludzkich. Abstrakt nie podaje kursu wymiany na realne kroki.

**Z26. Hansen N., Su H., Wang X., „TD-MPC2: Scalable, Robust World Models for Continuous Control”, 2023, ICLR 2024, arXiv:2310.16828.** URL: https://arxiv.org/abs/2310.16828 **[A]**
- Lokalna optymalizacja trajektorii (MPC) w przestrzeni ukrytej modelu bez dekodera; 104 zadania online, jedna konfiguracja hiperparametrów; zdolności rosną z rozmiarem modelu i danych; jeden agent 317M parametrów na 80 zadań. (Liczby oszczędności prób — nie w abstrakcie.)

### Maszyny: myślenie w ukryciu, rekurencja, adaptacyjny czas obliczeń

**Z27. Jolicoeur-Martineau A., „Less is More: Recursive Reasoning with Tiny Networks” (TRM), 2025, arXiv:2510.04871.** URL: https://arxiv.org/abs/2510.04871 **[PT — HTML, wybiórczo]**
- Sieć 2-warstwowa, **7M parametrów**, rekurencyjnie poprawia własną odpowiedź (do N_sup = 16 kroków „deep supervision”, w każdym n rekurencji ukrytego stanu). Wyniki: Sudoku-Extreme 55% (HRM) → **87,4%**; Maze-Hard 75% → 85%; ARC-AGI-1 40% → **45%**; ARC-AGI-2 5% → **8%** („higher than most LLMs … with less than 0.01% of the parameters”).
- **Myślenie zamiast parametrów przy małych danych:** Sudoku-Extreme ma **tylko 1K przykładów treningowych** (423K testowych). „Adding layers decreased generalization due to overfitting”; zmniejszenie z 4 do 2 warstw przy proporcjonalnie większej liczbie rekurencji (ten sam compute i ta sama „emulowana głębokość”) podniosło wynik **79,5% → 87,4%**. MoE „generalization to decrease massively”. Autor: „we suspect it has to do with overfitting, but we have no theory”.
- **Ukryty koszt danych:** „heavy data-augmentation” — Sudoku: **1000 przetasowań na przykład**, Maze: 8 przekształceń dihedralnych, ARC: **1000 augmentacji** (permutacje kolorów, dihedral, translacje) na przykład + 160 zadań ConceptARC. Czyli „1000 przykładów” to w praktyce ~1M przykładów wygenerowanych ze znanych symetrii — myślenie (rekurencja) + wiedza o niezmiennikach, nie samo myślenie.
- Analiza HRM przez ARC Prize Foundation (cytowana w TRM): **deep supervision podwoiła trafność względem jednokrokowej supervision, a rekurencja hierarchiczna „only slightly improved”** względem zwykłego modelu (konkretne liczby w HTML zgubione przy parsowaniu). TRM: model deterministyczny, jedna odpowiedź; trening ARC ok. 3 dni na 4×H100.

**Z28. Wang G. i in., „Hierarchical Reasoning Model” (HRM), 2025, arXiv:2506.21734.** **[W — przez Z27]** 27M parametrów, ~1000 przykładów; dwie sieci rekurencyjne o różnych częstotliwościach; ARC-AGI-1 40%, Sudoku-Extreme 55% (liczby wg tabel Z27). Efektywna głębokość 4·(2+1)·2·16 = 384 warstwy.

**Z29. Geiping J., McLeish S., Jain N., Kirchenbauer J., Singh S., Bartoldson B. R., Kailkhura B., Bhatele A., Goldstein T., „Scaling up Test-Time Compute with Latent Reasoning: A Recurrent Depth Approach”, 2025, arXiv:2502.05171.** URL: https://arxiv.org/abs/2502.05171 **[A]**
- Model iteruje blok rekurencyjny dowolnie głęboko w czasie testu (rozumowanie w przestrzeni ukrytej, bez tokenów CoT, bez specjalnych danych rozumowania); **3,5B parametrów, 800B tokenów**; poprawa na benchmarkach rozumowania „sometimes dramatically, up to a computation load equivalent to **50 billion parameters**”.
- Uwaga: „równoważnik 50B” to równoważnik OBLICZEŃ na token, nie wyniku modelu 50B.

**Z30. Banino A., Balaguer J., Blundell C., „PonderNet: Learning to Ponder”, 2021, arXiv:2107.05407 (ICML AutoML workshop).** URL: https://arxiv.org/abs/2107.05407 **[A]** — uczy end-to-end liczby kroków obliczeń (kompromis trafność / koszt / generalizacja); na syntetycznym problemie (parzystość) przewyższa wcześniejsze metody adaptacyjne (ACT, Graves 2016, arXiv:1603.08983 — **[P]**, nie pobierałem) i „succeeds at extrapolation tests where traditional neural networks fail”; na bAbI dorównał SOTA „using less compute”.

**Z31. Hao S., Sukhbaatar S., Su D., Li X., Hu Z., Weston J., Tian Y., „Training Large Language Models to Reason in a Continuous Latent Space” (Coconut), 2024, arXiv:2412.06769 (COLM 2025).** URL: https://arxiv.org/abs/2412.06769 **[A]** — „ciągłe myśli” (ostatni stan ukryty podawany jako następne wejście) mogą kodować wiele alternatyw naraz → zachowanie podobne do BFS zamiast przedwczesnego zobowiązania; lepsze od CoT na zadaniach logicznych wymagających przeszukiwania, lepszy kompromis trafność/efektywność.

### Teoria: wartość obliczenia (metarozumowanie)

**Z32. Hay N., Russell S., Tolpin D., Shimony S. E., „Selecting Computations: Theory and Applications”, 2012, UAI 2012, arXiv:1207.5879.** URL: https://arxiv.org/abs/1207.5879 **[A]**
- Decyzje meta-poziomu: którą symulację wykonać, na podstawie oczekiwanej poprawy jakości decyzji; ramy bayesowskich „selection problems” (lepsze niż bandyci dla MCTS); pierwsze skończone granice próbkowania dla polityk optymalnych w pewnych przypadkach; **kontrprzykład: optymalna polityka meta-poziomu nie zawsze kończy namysł i podejmuje decyzję**. Heurystyki lepsze od bandytowych w jednorazowych decyzjach i w Go.
- Fundament: Russell S., Wefald E., „Do the Right Thing: Studies in Limited Rationality”, MIT Press 1991 — **[P]**: wartość obliczenia = oczekiwana poprawa użyteczności decyzji minus koszt czasu; myśl tylko, gdy VOC > 0 (myopic). Nie czytałem.

### Maszyny: myślenie w LLM — skąd się bierze i co naprawdę dodaje

**Z33. Muennighoff N., Yang Z., Shi W., Li X. L., Fei-Fei L., Hajishirzi H., Zettlemoyer L., Liang P., Candès E., Hashimoto T., „s1: Simple test-time scaling”, 2025, arXiv:2501.19393.** URL: https://arxiv.org/abs/2501.19393 **[A]**
- **Tylko 1000 przykładów** (s1K: pytania + ślady rozumowania, wybrane wg trudności, różnorodności, jakości) + SFT Qwen2.5-32B + „budget forcing” (ucinanie myślenia albo przedłużanie przez dopisanie „Wait”). Przewyższa o1-preview na matematyce konkursowej o do 27% (MATH, AIME24); wydłużanie myślenia: AIME24 **50% → 57%**.
- Znaczenie: mało danych wystarcza, by WYWOŁAĆ myślenie, ale tylko w modelu, który już ma ogromną wiedzę (32B po pretreningu) — „myślenie” zamienia mało danych zadaniowych, nie zamienia pretreningu.

**Z34. Yue Y., Chen Z., Lu R., Zhao A., Wang Z., Yue Y., Song S., Huang G., „Does Reinforcement Learning Really Incentivize Reasoning Capacity in LLMs Beyond the Base Model?”, 2025, arXiv:2504.13837.** URL: https://arxiv.org/abs/2504.13837 **[A]**
- RLVR (RL z weryfikowalną nagrodą — trening „myślenia”): przy małym k (pass@1) modele RL lepsze od bazowych, ale **przy dużym k bazowe mają wyższe pass@k**; „reasoning abilities originate from and are bounded by the base model”; sześć algorytmów RLVR podobnych i dalekich od optimum; **destylacja od nauczyciela „can introduce new reasoning patterns”**.
- Znaczenie: trenowane myślenie w LLM głównie zawęża rozkład do dobrych ścieżek, które już istniały (amortyzacja szukania), a nie tworzy nowej wiedzy — nowa wiedza przychodzi z danych (nauczyciel). Spór: późniejsze prace (2025, np. ProRL) twierdziły, że dłuższy RL poszerza granicę — **[S/P]**, nie sprawdzałem.

**Z35. Brown B., Juravsky J., Ehrlich R., Clark R., Le Q. V., Ré C., Mirhoseini A., „Large Language Monkeys: Scaling Inference Compute with Repeated Sampling”, 2024, arXiv:2407.21787.** URL: https://arxiv.org/abs/2407.21787 **[A]**
- Pokrycie (odsetek problemów rozwiązanych przez którąkolwiek próbkę) rośnie log-liniowo z liczbą próbek przez 4 rzędy wielkości (exponentiated power law). SWE-bench Lite: **15,9% przy 1 próbce → 56% przy 250** (wtedy SOTA jednej próbki: 43%). **Bez automatycznego weryfikatora** (głosowanie większościowe, modele nagrody) zysk „plateau beyond several hundred samples”.
- Znaczenie: „myślenie przez wiele prób w głowie” zastępuje dane tylko wtedy, gdy jest TANI i WIARYGODNY sprawdzian (weryfikator = model świata/oceny). Bez niego — sufit.

**Z36. Hafner D., Yan W., Lillicrap T., „Training Agents Inside of Scalable World Models” (Dreamer 4), 2025, arXiv:2509.24527.** URL: https://arxiv.org/abs/2509.24527 **[A]**
- Model świata uczony głównie z nieoznaczonych filmów („learns general action conditioning from only a small amount of data”); RL w wyobraźni; **pierwszy agent, który zdobywa diamenty w Minecraft „purely from offline data, without environment interaction”** (sekwencje >20 000 akcji mysz/klawiatura z pikseli).
- Znaczenie: skrajny przypadek „wyobraźnia zamiast prób” — zero interakcji online, ale ogromne dane offline (wideo + część z akcjami). Prawdziwe doświadczenie zostało przeniesione do fazy budowania modelu, nie wyeliminowane.

### Ludzie: ile planujemy i jak przycinamy

**Z37. van Opheusden B., Kuperwajs I., Galbiati G., Bnaya Z., Li Y., Ma W. J., „Expertise increases planning depth in human gameplay”, 2023, Nature 618:1000–1005, PMID 37258667.** URL: https://doi.org/10.1038/s41586-023-06124-2 **[A]**
- Gra planszowa (wariant „4-in-a-row” — **[P]** co do nazwy); model heurystycznego przeszukiwania przewiduje wybory, czasy reakcji i ruchy oczu; „robust evidence for increased planning depth with expertise” w danych laboratoryjnych i dużych danych z aplikacji mobilnej; eksperci lepiej zapamiętują i odtwarzają cechy planszy.
- Znaczenie: u ludzi myślenie (głębokość planowania) i doświadczenie rosną RAZEM — nie zastępują się; doświadczenie ulepsza heurystykę wartości, co pozwala głębiej planować.

**Z38. Huys Q. J. M., Eshel N., O'Nions E., Sheridan L., Dayan P., Roiser J. P., „Bonsai trees in your head: how the Pavlovian system sculpts goal-directed choices by pruning decision trees”, 2012, PLoS Computational Biology 8(3):e1002410, PMC3297555.** URL: https://doi.org/10.1371/journal.pcbi.1002410 **[PT — Europe PMC fullTextXML]**
- Zadanie sekwencyjne (6 stanów, 2 przyciski, sekwencje do 5 ruchów); trzy grupy z różną dużą karą (−140, −100, −70). Ludzie **przestają rozważać gałąź po napotkaniu dużej straty** (pruning pawłowowski), także gdy to „overwhelmingly counterproductive”: przycinanie nigdy nie poprawia zarobku, najbardziej szkodzi w grupie −70, a mimo rosnących kosztów jest stosowane. Pełne drzewo bez przycinania przewiduje 77% wyborów; modele z przycinaniem — blisko 90%.
- Skłonność do przycinania przewidywana przez subkliniczne zaburzenia nastroju.

**Z39. Keramati M., Smittenaar P., Dolan R. J., Dayan P., „Adaptive integration of habits into depth-limited planning defines a habitual-goal-directed spectrum”, 2016, PNAS 113(45):12868–12873, PMID 27791110.** URL: https://doi.org/10.1073/pnas.1609094113 **[A]**
- Zadanie trzykrokowe: ludzie planują „until habit” — symulują do pewnej głębokości, dalej podstawiają zapamiętane (nawykowe) wartości, jak sztuczne systemy (MCTS + funkcja wartości). **Presja czasu → płytsze planowanie** (speed–accuracy tradeoff głębokości).

**Z40. Silva D., Feng T., Foster D. J., „Trajectory events across hippocampal place cells require previous experience”, 2015, Nature Neuroscience 18:1772–1779, PMID 26502260, PMC6095134.** URL: https://doi.org/10.1038/nn.4151 **[A]**
- Spór o **preplay** (Dragoi & Tonegawa 2011, Nature — **[P]**: sekwencje w nowym środowisku „przed doświadczeniem”): przy setkach jednocześnie rejestrowanych komórek miejsca w nowych środowiskach zdarzenia synchroniczne przed doświadczeniem **nie korelowały w czasie z późniejszym doświadczeniem**; zdarzenia „trajectory-depicting” powstają dopiero z doświadczeniem i ich powstawanie blokuje antagonista NMDA. Czyli „myślenie o nowym świecie przed pierwszą próbą” w hipokampie jest sporne.

**Z41. Lieder F., Griffiths T. L., „Resource-rational analysis: Understanding human cognition as the optimal use of limited computational resources”, 2019/2020, Behavioral and Brain Sciences 43:e1, PMID 30714890.** URL: https://doi.org/10.1017/s0140525x1900061x **[A]**
- Program „resource-rational analysis”: racjonalne modele + realistyczne ograniczenia obliczeniowe; zasada racjonalnego użycia ograniczonych zasobów jako zasada ujednolicająca. (Jest to ramka, nie prawo ilościowe kursu wymiany.)

### Teoria i najnowsze (2025–2026) prawa wymiany

**Z42. Tu S., Recht B., „The Gap Between Model-Based and Model-Free Methods on the Linear Quadratic Regulator: An Asymptotic Viewpoint”, 2018/2019, COLT 2019, arXiv:1812.03565.** URL: https://arxiv.org/abs/1812.03565 **[A]**
- LQR: w ocenie polityki prosta metoda model-based (plug-in) potrzebuje asymptotycznie mniej próbek niż LSTD; **różnica co najmniej rzędu wymiaru stanu**; w sterowaniu „certainty equivalence” potrzebuje „several factors of state and input dimension fewer samples” niż policy gradient. Pierwsza teoretyczna separacja złożoności próbkowej model-based vs model-free w ciągłym sterowaniu.
- Znaczenie: jedyny znaleziony **wzór** na kurs wymiany „model + obliczenia ↔ realne próbki” — i to tylko dla świata, którego klasa modeli jest DOKŁADNIE znana (liniowy).

**Z43. Sun W., Jiang N., Krishnamurthy A., Agarwal A., Langford J., „Model-based RL in Contextual Decision Processes: PAC bounds and Exponential Improvements over Model-free Approaches”, 2019, COLT 2019, arXiv:1811.08540.** URL: https://arxiv.org/abs/1811.08540 **[A]**
- Złożoność próbkowa model-based zależy od „witness rank”, który nigdy nie jest większy od Bellman rank (model-free OLIVE); dla faktoryzowanych MDP **wykładnicza dolna granica dla szerokiej klasy metod model-free** → wykładnicza separacja w niektórych środowiskach z bogatymi obserwacjami.
- Uwaga: algorytmy te są obliczeniowo niewykonalne w praktyce (**[P]** — powszechna uwaga o OLIVE-podobnych metodach); separacja dotyczy liczby próbek, a nie wykonalnego „myślenia”.

**Z44. Roberts N. i in., „Test-Time Scaling Makes Overtraining Compute-Optimal” (T² scaling laws), 2026, arXiv:2604.01411.** URL: https://arxiv.org/abs/2604.01411 **[A]** (autorstwo wg snippetu wyszukiwarki **[S]**)
- Wspólne prawo skalowania: rozmiar modelu × tokeny treningu × liczba próbek w inferencji (pass@k) przy stałym budżecie end-to-end; na 8 zadaniach optymalne decyzje pretreningu przesuwają się „radically into the overtraining regime” (małe, długo trenowane modele + wiele próbek); potwierdzone pretreningiem takich modeli; wynik przetrwał post-training.
- Znaczenie: gdy uwzględni się koszt myślenia, opłaca się MAŁY model, który dużo „widział” i dużo „próbuje w głowie”.

**Z45. Javanmard A., Mirzasoleiman B. i in., „Understanding the Role of Training Data in Test-Time Scaling”, 2025, arXiv:2510.03605 (ICLR 2026).** URL: https://arxiv.org/abs/2510.03605 **[PT — HTML, wybiórczo; wzory w MathML pominięte przez filtr]**
- Teoria na transformerze z jedną liniową warstwą uwagi (in-context regresja liniowa; CoT emuluje wielokrokową metodę (pseudo-)Newtona). **(1) „at any fixed test error, increasing test-time compute allows us to reduce the number of in-context examples (context length) in training prompts”** — formalny kurs wymiany myślenie ↔ dane; **(2) gdy umiejętności (kierunki macierzy kowariancji cech) „are not sufficiently present in the training data, increasing test-time compute can harm performance”** — teoria „overthinking”; (3) trudność zadania = najmniejsza wartość własna kowariancji cech; najlepiej trenować na zróżnicowanym, istotnym i trudnym zbiorze zadań.
- **Ograniczenia (autorzy):** tylko regresja liniowa i jednowarstwowa liniowa uwaga; eksperymenty z GPT-2 i Qwen jako potwierdzenie jakościowe.

**Z46. „Compute-Accuracy Pareto Frontiers for Open-Source Reasoning Large Language Models”, 2025, arXiv:2512.24776.** URL: https://arxiv.org/abs/2512.24776 **[A]** — „there is a saturation point for inference-time compute. Beyond a certain threshold, accuracy gains diminish … they cannot overcome intrinsic model limitations”; MoE jako dobry kompromis trafność/koszt.

**Z47. Krytyka planowania u kruków (do Z10).** **[S]** Wg wyszukiwarki: Osvath & Kabadayi odpowiedzieli krytykom w Trends in Cognitive Sciences 2018 („Contrary to the Gospel, Ravens Do Plan Flexibly” — https://www.pubmed.gov/28927634/ — tylko rekord bibliograficzny); krytycy (Redshaw, Taylor; Hampton) twierdzą, że zadanie da się rozwiązać przez uczenie asocjacyjne (propozycja kontroli: widoczne zniszczenie pudełka z nagrodą, które czyni narzędzie bezużytecznym); osobna praca modelująca (Lind 2018 — **[P]** co do autora) pokazała, że zachowanie spełniające definicje „flexible planning” może wyłonić się z uczenia asocjacyjnego (https://lup.lub.lu.se/record/096effc9-8dbf-47f7-ac29-5199b82a42f9 — rekord LU, nie czytany).

**Z48. Wcześniejsze notatki projektu (wtórnie, [W]):** praktyka wyobrażeniowa u ludzi: d = 0,527 (Driskell i in. 1994, 35 badań) i d = 0,419 → **0,264 po korekcie na stronniczość publikacji** (Toth i in. 2020, 37 badań, 99 efektów); „lepsza niż nic, gorsza niż fizyczna, najlepsza w połączeniu” — `Tani trening robotów mapa i tezy/bio_uczenie_ruchu_u_doroslych.md`. Sen: g = 0,43 (Schmid i in. 2020, 48 badań) vs brak wzmocnienia po kontroli artefaktów (Pan & Rickard 2015) — `Tani trening robotów mapa i tezy/bio_uczenie_od_innych_zabawa_sen.md`. Dyna/Dreamer i replay ratio na prawdziwym robocie — `Tani trening robotów mapa i tezy/rl_od_zera_na_prawdziwym_robocie.md` (nie powtarzam).

---

