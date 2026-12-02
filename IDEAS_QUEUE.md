# Kolejka hipotez (min. 5; poniżej 3 → uzupełnić)

Kolejność = priorytet (potencjał falsyfikacji / koszt). Po użyciu przenieść do `findings.md` albo `DEAD_ENDS.md`.
Ostatnia aktualizacja: 2026-12-02 05:25, po Pętli Zewnętrznej nr 6 (zakończone: 1–31, 33–36).

Warunki stałe: (a) każda strona porównania strojona z optimum wewnątrz siatki; (b) tablice i pień mogą wymagać różnych lr; (c) ENERGIA ≠ FLOPs — przy każdym twierdzeniu o koszcie treningu podawać ruch bajtów optymalizatora i energię z `lm_train_uj_per_token`; (d) czasy tylko z nieobciążonej maszyny.

## W toku / prerejestrowane (kryteria w `PREREG.md`)
- **Iteracja 32 [LLM]** tablice przy d = 240 z rozdzielonym lr pnia i tablic.
- **Iteracja 37 [LLM | kernel]** optymalizator wierszowy (tylko użyte wiersze): jakość ±0,01 bpb przy ≥ 5× mniejszym ruchu bajtów.
- **Iteracja 38 [Robotyka, sym.]** polityka w zidentyfikowanym symulatorze z 5 i 2 epizodów.

## Następne
1. **[LLM | czyste pomiary czasu — na NIEOBCIĄŻONEJ maszynie]** Czas kroku: baseline, tablice gęsto, tablice wierszowo (MPS), Muon, połączenie, 1 warstwa. Mikrobenchmark przy obciążeniu: krok optymalizatora wierszowego 53–110 ms wobec 12 ms gęstego — mniej bajtów, więcej czasu. Bez tego pomiaru żadne twierdzenie o czasie ściennym nie jest ważne.
2. **[LLM | pełna epoka]** 95 M tokenów (11 600 kroków): baseline vs 4 warstwy + tablice + Muon vs 1 warstwa + tablice + Muon, lr z 3 punktów. Sprawdza trend zysk ~ tokeny^-0,40 (prognoza ~0,15 bpb) i czy płytki model nadal trzyma stratę 0,04. Biegi po 13–18 min — jako jawny długi test, sekwencyjnie.
3. **[LLM | kernel po stronie hosta]** Jeśli Iteracja 37 przejdzie K1, a czas kroku na MPS zostanie gorszy: tablice, momenty i aktualizacja w pamięci hosta (CPU), do GPU idą tylko odczytane wiersze (jak w COUNT). Kryterium: czas kroku ≤ gęstej aktualizacji przy tym samym bpb.
4. **[LLM | rozmiar stanu optymalizatora]** Momenty tablic to 2/3 pamięci treningu tablic. Wariant bez pierwszego momentu (β1 = 0) albo ze współdzielonym drugim momentem na wiersz (1 liczba na wiersz zamiast d): ruch 28 → 12–16 B na parametr. Kryterium: bpb ±0,01.
5. **[LLM | granica przy dłuższym budżecie]** 1 warstwa d = 32 i 0 warstw przy 5000 kroków: czy ramiona o ~20× mniejszych FLOPs nadal biją baseline przy 41 M tokenów (baseline 1,950)?
6. **[LLM | ternarne po strojeniu]** Powtórka Iteracji 1 (wagi ternarne przy równych bitach) z lr domkniętym i Muonem — pień ternarny + tablice 4-bitowe = model w całości niskobitowy.
7. **[Robotyka | 6 stawów]** Identyfikacja LS dla SO-ARM100 (moment): regresor grawitacji i bezwładności z kinematyki modelu MuJoCo (liniowy w masach i momentach statycznych), PD + kompensacja strojone w zidentyfikowanym modelu; odniesienia z Iteracji 25 (0,1132 / 0,1066). Tylko symulacja.
8. **[Robotyka | identyfikacja + reszta]** Model strukturalny + mała sieć ucząca się reszty (strefa martwa, Stribeck) na obiekcie serwa: czy schodzi poniżej 0,1090 z tych samych 10 epizodów?
9. **[Robotyka | adaptacja po zmianie ładunku]** Ile epizodów do odzyskania jakości po podwojeniu masy końcówki: ponowna identyfikacja LS (2 epizody?) vs dotrenowanie sieci-modelu vs PID z całkowaniem.
10. **[LLM | zliczenia, wczesna fuzja]** Warunek powrotu po Iteracji 31; niski priorytet (koszt +18% FLOPs, 268 MB danych, spodziewany wynik ≤ tablic uczonych).
11. **[Wspólna | pamięć treningu]** Backprop blokowy; sens dopiero przy d ≥ 240, ctx ≥ 512.

## Zasady
- Pełny przegląd literatury (deep-research, kilka wątków) tylko w Pętli Zewnętrznej albo gdy kolejka spadnie poniżej 3 pozycji.
- Każdy wynik LLM podawać też na oknach „nowych” (bez dosłownych powtórzeń 32 B z treningu).
- Kluczowe twierdzenia: ≥ 3 seedy; kryteria commitowane jako `research(protocol): ...` przed pomiarem.
- Testy z założoną strukturą (zliczenia, identyfikacja) zawsze mają warunek na danych spoza założonej klasy.
- Skrypty z długą pętlą: zapis wyniku pośredniego po każdym seedzie albo próba końcówki skryptu przed długim biegiem (lekcja z Iteracji 34).
