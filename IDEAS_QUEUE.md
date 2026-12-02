# Kolejka hipotez (min. 5; poniżej 3 → uzupełnić)

Kolejność = priorytet (potencjał falsyfikacji / koszt). Po użyciu przenieść do `findings.md` albo `DEAD_ENDS.md`.
Ostatnia aktualizacja: 2026-12-02 01:15, po Pętli Zewnętrznej nr 4 (Iteracje 1–24 zakończone).

Warunek stały od Iteracji 21: każda strona porównania ma strojenie z optimum wewnątrz siatki (`scripts/lr_bracket.py`, siatka wzmocnień w robotyce); bez tego nie ma `POTWIERDZONE`.

## W toku / prerejestrowane (kryteria w `PREREG.md`)
- **Iteracja 25 [Robotyka]** PD + kompensacja grawitacji z nauczonego modelu przy 6 stawach (moment).
- **Iteracja 26 [LLM]** zysk tablic przy d = 240 z lr strojonym osobno.
- **Iteracja 27 [LLM]** Muon + tablice trenowane 5× krócej vs baseline przy pełnym budżecie.
- **Iteracja 28 [LLM]** ta sama jakość przy ≥ 3× mniejszych FLOPs na token: mniejszy pień + tablice + Muon.

## Następne
1. **[LLM | dłuższy trening po strojeniu]** Czy zysk połączenia (0,304 bpb przy 16,4 M tokenów) zostaje przy 5× dłuższym treningu (82 M tokenów), gdy obie strony mają lr strojone pod ten budżet? Iteracja 16 (zanik zysku tablic 0,45 → 0,24) była przy niedostrojonym lr i ma status hipotezy. Warunek obalenia: zysk < 0,10 bpb albo brak separacji seedów. Od wyniku zależy eskalacja.
2. **[LLM | zmierzone wąskie gardło → src/kernels]** Rzadkie aktualizacje tablic: gradient tylko po dotkniętych wierszach (≤ 8192 z 65 536 na tablicę na krok) i leniwe momenty Adama. Krok z tablicami jest ~1,4× wolniejszy przez gęsty gradient i gęsty optymalizator. Kryterium: val bpb w granicy ±0,005 i czas kroku ≤ 1,1× modelu bez tablic.
3. **[LLM | krótki budżet, obie strony strojone]** Uzupełnienie Iteracji 27: baseline strojony pod 400 kroków vs połączenie strojone pod 400 kroków — ile wynosi zysk, gdy obie strony mają ten sam mały budżet? (Iteracja 27 porównuje 1/5 budżetu z pełnym.)
4. **[LLM | ternarne po strojeniu]** Powtórka Iteracji 1 (wagi ternarne przy równych bitach) z lr domkniętym po obu stronach i z Muonem: czy model ternarny 240 nadal bije fp96 przy równej pamięci, a przegrywa przy równych FLOPs? Iteracja 1 była przy lr 2e-3.
5. **[LLM | tablice 2-bitowe z dotrenowaniem]** Czy ≤ 5% kroków dotrenowania odzyskuje stratę kwantyzacji tablic do 2 bitów? Literatura: tak `[REPORTED]`. Tanie; pamięć tablic 2× mniejsza niż przy 4 bitach.
6. **[Wspólna | pamięć treningu]** Backprop blokowy (lokalne straty co K bloków) na bajtowym LM: szczyt pamięci aktywacji vs bpb; kontrola: gradient checkpointing. Literatura: pamięć 0,38–0,89× BP przy perplexity 21,57 vs 20,93 `[REPORTED]`. Ma sens dopiero przy modelu, w którym aktywacje dominują pamięć (d ≥ 240, ctx ≥ 512).
7. **[Robotyka | adaptacja z kilku epizodów]** Zmiana ładunku na końcówce (masa ×2): ile epizodów potrzeba, żeby (a) ponownie dopasować model świata i nauczoną kompensację, (b) przestroić PID wprost na obiekcie, do powrotu w granicę 5% wyniku sprzed zmiany? Miara: epizody do odzyskania. Tylko symulacja.
8. **[Robotyka | zero treningu wag]** Polityka przez wyszukiwanie najbliższych demonstracji + reguły korekty vs mały MLP przy 5–50 demonstracjach. Źródło: https://lacuna.tiptreesystems.com/hypothesis/correction-rules-for-cheap-robot-arms-learned-by-comparing-against-remembered-064738a9ab5dea0b
9. **[LLM | Amdahl uwagi]** Pamięć stałego rozmiaru z regułą delta zamiast uwagi. Źródło: https://lacuna.tiptreesystems.com/hypothesis/bounded-delta-rule-memory-without-tanh-bbbbdd84853f357f
10. **[LLM | energia treningu]** Trening ternarny bez wag ukrytych FP (reguła typu Bop). Prior z literatury ujemny `[REPORTED]`; niski priorytet.

## Zasady
- Pełny przegląd literatury (deep-research, kilka wątków) tylko w Pętli Zewnętrznej albo gdy kolejka spadnie poniżej 3 pozycji.
- Każdy wynik LLM podawać też na oknach „nowych” (bez dosłownych powtórzeń 32 B z treningu).
- Kluczowe twierdzenia: ≥ 3 seedy; kryteria commitowane jako `research(protocol): ...` przed pomiarem.
- Czasy kroków podawać tylko z biegów na nieobciążonej maszynie; inaczej oznaczyć jako zanieczyszczone.
