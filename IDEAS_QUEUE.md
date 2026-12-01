# Kolejka hipotez (min. 5; poniżej 3 → uzupełnić)

Kolejność = priorytet (potencjał falsyfikacji / koszt). Po użyciu przenieść do `findings.md` albo `DEAD_ENDS.md`.
Ostatnia aktualizacja: 2026-12-01 21:40, po Pętli Zewnętrznej nr 2 (Iteracje 1–14 zakończone).

## W toku / prerejestrowane (kryteria w `PREREG.md`)
- **Iteracja 15 [LLM | uczenie ciągłe]** stronicowanie tablic: zamrożony pień + świeża tablica na domenę (`scripts/run_iter15.sh`).
- **Iteracja 16 [LLM | skalowanie]** tablice n-gramów przy 2,5× dłuższym treningu na enwik8, 3 seedy (`scripts/run_iter16.sh`).

## Następne
1. **[Robotyka | więcej stopni swobody] → Iteracja 17.** Model świata + polityka w wyobraźni na modelu prawdziwego ramienia w MuJoCo (SO-101 / SO-ARM100 z mujoco_menagerie albo repozytorium producenta; pobrać do osobnego katalogu), 5–6 stopni swobody, opóźnienie 50 ms, budżet 50 epizodów. Kontrole: PID-50, PID strojony losowym przeszukiwaniem, PID strojony w modelu świata. Warunek obalenia: polityka nie bije PID strojonego w modelu przy tym samym budżecie danych. To atak na najsłabszy punkt dowodów robotyki (jedno zadanie, 2 stopnie swobody).
2. **[LLM | zmierzone wąskie gardło → src/kernels]** Rzadkie aktualizacje tablic n-gramów (tylko dotknięte wiersze, leniwe momenty Adama): krok z tablicami jest dziś 1,4–1,5× wolniejszy od fp96 przez gęsty optymalizator. Kryterium: ten sam val bpb (±0,005) przy czasie kroku ≤ 1,1× fp96.
3. **[LLM | większy model]** Czy zysk tablic utrzymuje się dla d = 240–384 na enwik8 (model, dla którego szerokość już „kupiła” część pojemności)? Kontrola: ten sam model bez tablic przy równych FLOPs. Od wyniku zależy decyzja o eskalacji (`to_human/SCALING_ESCALATION.md`).
4. **[LLM | dotrenowanie tablic 2-bit]** Czy ≤5% kroków dotrenowania odzyskuje stratę tablic 2-bitowych (1,6773 vs 1,6636 na stronach man)? Literatura: tak `[REPORTED]`.
5. **[Robotyka | regulator pośredni]** PD + kompensacja grawitacji z NAUCZONEGO modelu + predyktor opóźnienia (kilkanaście działań na krok): czy zamyka lukę 0,142 → 0,102 między PID strojonym w modelu a polityką neuronową? Kryterium prostoty.
6. **[LLM | energia treningu]** Trening ternarny bez wag ukrytych FP (reguła typu Bop). Prior z literatury ujemny: mała aktualizacja wymaga licznika o wysokiej rozdzielczości `[REPORTED]`. Źródło pomysłu: https://lacuna.tiptreesystems.com/hypothesis/bit-flip-proximal-steps-curvature-corrected-binary-training-without-latent-def3488f45a89eab
7. **[Wspólna | pamięć treningu]** Backprop blokowy (K = 2 bloki, lokalne straty) na bajtowym LM: szczyt pamięci aktywacji vs bpb; kontrola: gradient checkpointing. Literatura: pamięć 0,38–0,89× BP przy perplexity 21,57 vs 20,93 `[REPORTED]`.
8. **[LLM | uczenie ciągłe bez etykiety domeny]** Jeśli Iteracja 15 potwierdzi stronicowanie: wybór strony tablic bez etykiety (np. po stracie każdej strony na ostatnich 64 bajtach). Kontrola: wybór z etykietą (górna granica) i losowy.
9. **[Robotyka | zero treningu wag]** Polityka przez wyszukiwanie najbliższych demonstracji + reguły korekty vs mały MLP przy 5–50 demonstracjach. Źródło: https://lacuna.tiptreesystems.com/hypothesis/correction-rules-for-cheap-robot-arms-learned-by-comparing-against-remembered-064738a9ab5dea0b
10. **[LLM | Amdahl uwagi]** Pamięć stałego rozmiaru z regułą delta zamiast uwagi. Źródło: https://lacuna.tiptreesystems.com/hypothesis/bounded-delta-rule-memory-without-tanh-bbbbdd84853f357f
11. **[Wspólna | bez backpropu]** Warm-start predictive coding w strumieniu. Prior z literatury ujemny (50 zamiast 100 iteracji; epoka 3,3–7,2× dłuższa niż BP) `[REPORTED]`. Tani test falsyfikujący, niski priorytet.

## Zasady
- Pełny przegląd literatury (deep-research, kilka wątków) tylko w Pętli Zewnętrznej albo gdy kolejka spadnie poniżej 3 pozycji.
- Każdy wynik LLM podawać też na oknach „nowych” (bez dosłownych powtórzeń 32 B z treningu).
- Kluczowe twierdzenia: ≥ 3 seedy; kryteria commitowane jako `research(protocol): ...` przed pomiarem.
