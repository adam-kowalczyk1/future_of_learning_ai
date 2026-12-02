# Kolejka hipotez (min. 5; poniżej 3 → uzupełnić)

Kolejność = priorytet (potencjał falsyfikacji / koszt). Po użyciu przenieść do `findings.md` albo `DEAD_ENDS.md`.
Ostatnia aktualizacja: 2026-12-02 10:55, po Pętli Zewnętrznej nr 9 (zakończone: 1–49).

Warunki stałe: (a) każda strona porównania strojona z optimum wewnątrz siatki; (b) tablice i pień mogą wymagać różnych lr; (c) ENERGIA ≠ FLOPs — podawać ruch bajtów i modelowaną energię; (d) CEL v3: szybkość mierzona zegarem na nieobciążonej maszynie + dokładność lepsza od dostrojonego baseline'u; (e) liczby do wpisu najpierw wypisać, potem wpisać (osobny krok).

## W toku / prerejestrowane (kryteria w `PREREG.md`)
- **Iteracja 50 [LLM | szybkość × dokładność]** narzut kroku przy równym czasie: wsad 128 / 256, 2^15 / 2^14 wierszy tablic.

## Następne
1. **[LLM | równy czas po pełnej epoce]** Budżet 588 s (czas 11 600 kroków baseline'u): 1 warstwa vs 4 warstwy z tablicami vs baseline. Przy 104 s płytki model wygrywa (1,813 vs 1,862); strata głębokości zaczyna rosnąć z tokenami (0,040 → 0,051) — czy przy długim równym czasie głębszy model odzyskuje przewagę? Koszt ~2,5 h.
2. **[LLM | realna szybkość generacji]** Generacja z pamięcią podręczną kluczy (teraz każdy token przelicza całe okno 128): opóźnienie na token dla baseline'u i wariantów z tablicami. Bez tego liczba „4,5× szybciej” dotyczy naiwnej implementacji.
3. **[Robotyka | struktura + sieć resztowa]** Obiekt D (sprzężenie stawów, poza bazą): mała sieć ucząca się reszty momentu statycznego na wierzchu identyfikacji vs sama sieć-model przy tej samej liczbie epizodów. Kryterium: zejść do ≤ 1,02 × odniesienia z ≤ 10 epizodów.
4. **[Robotyka | szybkość liczenia]** Uczenie polityki z harmonogramem lr (rozgrzewka + kosinus): czy 1000 kroków dorównuje 3000 bez harmonogramu (Iteracja 46: strata ~2%)?
5. **[LLM | model w całości niskobitowy]** Pień ternarny (powtórka Iteracji 1 z lr domkniętym i Muonem) + tablice 4-bitowe: pamięć i szybkość wnioskowania na CPU.
6. **[LLM | większy model pod celem v3]** d = 240 z Muonem + tablice przy równym czasie vs 1 warstwa d = 96: czy przepis skaluje się w górę bez utraty przewagi czasowej?
7. **[LLM | stan optymalizatora tablic]** Bez pierwszego momentu albo ze współdzielonym drugim momentem na wiersz: mniej pamięci i ruchu przy gęstej aktualizacji; kryterium bpb ±0,01 i czas kroku ≤ obecnego.
8. **[Robotyka | adaptacja po zmianie ładunku]** Ponowna identyfikacja z 2 epizodów po zmianie ładunku vs regulator bez zmian vs PID z całkowaniem.
9. **[LLM | zliczenia, wczesna fuzja]** Warunek powrotu po Iteracji 31; niski priorytet.
10. **[Wspólna | pamięć treningu]** Backprop blokowy; sens dopiero przy d ≥ 240, ctx ≥ 512.

## Zasady
- Pełny przegląd literatury (deep-research, kilka wątków) tylko w Pętli Zewnętrznej albo gdy kolejka spadnie poniżej 3 pozycji.
- Każdy wynik LLM podawać też na oknach „nowych”.
- Kluczowe twierdzenia: ≥ 3 seedy; kryteria commitowane jako `research(protocol): ...` przed pomiarem.
- Testy z założoną strukturą zawsze mają warunek na danych spoza założonej klasy.
- Pętle w powłoce: argumenty jawnie, bez zmiennych z kilkoma słowami (zsh ich nie rozdziela).
