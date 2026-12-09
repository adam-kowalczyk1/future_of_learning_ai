# Forget-Me-Not (2026) — długa pamięć wzrokowa humanoida; związek z T25/T30b (2026-12-09)

Źródło: post Nico Bohlingera (X, 9.12.2026, przez api.fxtwitter.com) i praca arXiv 2612.12774 (HTML, [PEŁNY, fragmenty]).

- Problem: polityki RL na obrazie głębi pamiętają zwykle < 1 s; humanoid musi pamiętać sekundy–minuty (zasłonięty widok, powrót po kamieniach, których już nie widać).
- Metoda: Transformer-XL nad zakodowanymi obserwacjami; pamięć 200 wpisów: krótkie okno świeżych + wpisy długoterminowe wybierane po skumulowanej uwadze (pomysł z KV-cache LLM: H2O, A2SF), nie FIFO; każdy wpis ma wiek i znacznik pozy z wyuczonego „odometru” (mały GRU na propriocepcji); głowice pomocnicze przewidują wysokości terenu (uprzywilejowana informacja kształtuje pamięć).
- Wyniki (symulacja, wg autorów): kamienie — prawie 100% w zakresie 2–10 kamieni i do 18, > 85% przy 20 (2× dłużej niż w treningu); powyżej 20 spadek, gdy 160 slotów długoterminowych się zapełnia; wszystkie bazowe < 20% przy 10 kamieniach. Czekanie: ~100% w zakresie 0–30 s, ok. 80% przy 60 s. GRU/LSTM/Mamba-2/DeltaNet o tej samej liczbie parametrów (~6,5–6,7 mln) wyraźnie gorsze na końcu zakresu („ściśnięcie całej przeszłości w stały stan nie wystarcza”).
- Koszt: 25,2 mld kroków symulacji na zadanie, 8× L40S, 50–65 h (MJX/Warp, 8192 równoległych środowisk).
- Prawdziwy robot: Unitree G1 z przednią kamerą głębi — kamienie w przód, czekanie, powrót po niewidocznych kamieniach albo z pudłem zasłaniającym widok; śledzenie ruchu do 10 min z mniejszym dryfem.

Związek z projektem [WNIOSEK]: to wprost T25 („robot sam odkrywa, co zapamiętać”: wybór wpisów po uwadze) i T30b („gdzie jestem”: znacznik pozy przy każdym wspomnieniu). Dla SO-101: zapamiętać położenie płytki zanim nadgarstek ją zasłoni (już proponowane w raporcie o modelach językowych) i nie trzymać całej historii obrazów w kontekście modelu językowego, tylko wybrane wpisy (koszt rósł z długością epizodu).


## Spójność ze SLEEP (2026-12-09 18:32 UTC) [WNIOSEK]
Forget-Me-Not = pamięć robocza w obrębie epizodu (aktywacje, bufor 200 wpisów, wybór po uwadze, znaczniki pozy, czyszczona przy resecie, wagi bez zmian). SLEEP = pamięć długotrwała między sesjami (wagi, konsolidacja w nocy). Uzupełniają się: bufor Forget-Me-Not może decydować, co trafia do nocnej konsolidacji. Zasady łączenia w `eksperymenty.md`, sekcja E11b/E11c.
