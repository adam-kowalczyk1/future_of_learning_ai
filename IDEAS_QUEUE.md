# Kolejka hipotez (min. 5; poniżej 3 → uzupełnić)

Kolejność = priorytet (potencjał falsyfikacji / koszt). Po użyciu przenieść do `findings.md` albo `DEAD_ENDS.md`.
Ostatnia aktualizacja: 2026-12-01 19:30, po przeglądzie literatury i Iteracji 3.

## W toku
- **Iteracja 1 [LLM | energia]** wagi ternarne przy równych bitach — biegi w tle (`logs/iter01_run.log`).
- **Iteracja 2 [Robotyka | model świata]** model świata + wyobraźnia vs PID przy 50 ms — w tle (`logs/iter02_run.log`).
- **Iteracja 4 [LLM | pamięć zamiast arytmetyki]** zliczanie z dokładnymi licznikami — w tle (`logs/iter04_run.log`).

## Następne
1. **[Robotyka | OOD] → Iteracja 5.** Polityka z modelu świata vs PID bez ponownego strojenia na zaburzonym obiekcie (masa ×1,5 i ×2, tarcie ×0,5 i ×2, opóźnienie 30/80 ms, szum ×5), potem adaptacja 10 epizodów. Skrypt gotowy: `experiments/arm_ood.py` (wymaga `logs/iter02_arm.json`). Kontrola: PID-oracle i PD + kompensacja wg modelu nominalnego. Warunek obalenia: polityka gorsza od PID-oracle na ≥ połowie zaburzeń.
2. **[LLM | hybryda pamięć + sieć]** Jeśli Iteracja 4 potwierdzi siłę zliczania: logarytm p z modelu zliczającego jako wejście/prior logitów małego Transformera (sieć uczy się tylko reszty). Metryka: tokeny i FLOPs do progu bpb vs sam Transformer. Kontrola: Transformer o tych samych FLOPs bez prioru; sam model zliczający. Źródło: tablica n-gramów w rekordzie #92 modded-nanogpt `[REPORTED]`.
3. **[LLM | energia i pamięć treningu]** Trening ternarny BEZ wag ukrytych FP (reguła typu Bop: trit + pęd niskobitowy, flip po przekroczeniu progu) vs QAT/STE. Literatura: trening BitNet zawsze trzyma wagi ukryte FP i nikt nie raportuje jego kosztu; DQT dorównuje dopiero przy 8 bitach `[REPORTED]`. Źródło pomysłu: https://lacuna.tiptreesystems.com/hypothesis/bit-flip-proximal-steps-curvature-corrected-binary-training-without-latent-def3488f45a89eab
4. **[Wspólna | pamięć treningu]** Backprop blokowy (K = 2 bloki, lokalne straty) na bajtowym LM: szczyt pamięci aktywacji vs bpb. Literatura: jedyna rodzina bez globalnego backpropu bliska BP w skali (perplexity 21,57 vs 20,93 przy pamięci 0,38–0,89×) `[REPORTED]`. Kontrola: pełny backprop przy tych samych tokenach; gradient checkpointing jako prostsza alternatywa.
5. **[LLM | ciągłe uczenie]** `trunk_lr_mult = 0.1` w mikro-skali na dwóch domenach korpusu (man sekcja 1 vs 3). Literatura: 97,3% retencji, liczby samoraportowane `[REPORTED]`. Kontrola: lr jednolite; przeplatanie danych (wg literatury 100,1%).
6. **[LLM | rekurencja przy równych BITACH]** Jeden blok ternarny powtórzony k razy vs stos k bloków o tej samej liczbie bitów. Uwaga: przy równych FLOPs rekurencja przegrywa wg literatury (patrz `DEAD_ENDS.md`), więc pytanie dotyczy wyłącznie pamięci.
7. **[Robotyka | zero treningu]** Polityka przez wyszukiwanie najbliższych demonstracji (bez uczenia wag) + reguły korekty luzów vs mały MLP-BC przy 5–50 demonstracjach. Źródło: https://lacuna.tiptreesystems.com/hypothesis/correction-rules-for-cheap-robot-arms-learned-by-comparing-against-remembered-064738a9ab5dea0b
8. **[LLM | Amdahl uwagi]** Po ternaryzacji wag rośnie udział iloczynów aktywacja × aktywacja; pamięć stałego rozmiaru z regułą delta zamiast uwagi. Źródło: https://lacuna.tiptreesystems.com/hypothesis/bounded-delta-rule-memory-without-tanh-bbbbdd84853f357f
9. **[Wspólna | bez backpropu]** Warm-start predictive coding w strumieniu (T_relax 20 → 1–2). Prior z literatury ujemny: jedyny pomiar to 50 zamiast 100 iteracji, a epoka PC trwa 3,3–7,2× dłużej niż BP `[REPORTED]`. Tani test falsyfikujący, niski priorytet.
10. **[Robotyka | dynamika ciągłoczasowa]** Polityka CfC vs MLP z historią akcji w tym samym modelu świata. Prior z literatury słaby: w NCP głowa CNN to ~97% parametrów, brak niezależnej replikacji `[REPORTED]`. Uruchomić tylko, jeśli Iteracja 5 pokaże wrażliwość na opóźnienie.

## Zasada użycia przeglądu literatury
Pełny przegląd (deep-research, kilka wątków) tylko w Pętli Zewnętrznej albo gdy kolejka spadnie poniżej 3 pozycji; w zwykłej iteracji wystarczą notatki w `research_notes/` i pojedyncze wyszukiwania.
