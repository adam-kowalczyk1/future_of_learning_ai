# Kolejka hipotez (min. 5; poniżej 3 → uzupełnić)

Kolejność = priorytet (potencjał falsyfikacji / koszt). Po użyciu przenieść do `findings.md` albo `DEAD_ENDS.md`.
Ostatnia aktualizacja: 2026-12-02 02:40, po Pętli Zewnętrznej nr 5 (zakończone: 1–28).

Warunek stały od Iteracji 21: każda strona porównania ma strojenie z optimum wewnątrz siatki; bez tego nie ma `POTWIERDZONE`. Od Iteracji 26: tablice i pień mogą wymagać różnych lr — przy porównaniach z tablicami sprawdzać rozdzielone lr.

## W toku / prerejestrowane (kryteria w `PREREG.md`)
- **Iteracja 29 [LLM]** zysk Muon + tablice w funkcji budżetu (400 / 2000 / 5000 kroków), obie strony strojone.
- **Iteracja 30 [LLM]** granica: ≥ 10× mniej FLOPs na token przy jakości baseline'u (0 warstw; 1 wąska warstwa).
- **Iteracja 31 [LLM]** tablice ZLICZEŃ n-gramów (późna fuzja) zamiast tablic uczonych.
- **Iteracja 32 [LLM]** tablice przy d = 240 z rozdzielonym lr pnia i tablic.
- **Iteracja 33 [Robotyka, sym.]** identyfikacja strukturalna najmniejszymi kwadratami z ≤ 10 epizodów zamiast sieci-modelu świata.

## Następne
1. **[LLM | głębokość × budżet]** 1 warstwa + tablice + Muon przy 5000 kroków wobec 4 warstw z Iteracji 29: czy płytki model traci, gdy trening się wydłuża? Warunek obalenia tezy „płytki wystarcza”: strata względem 4 warstw rośnie z 0,04 (2000 kroków) do > 0,08 bpb.
2. **[LLM | zliczenia + reszta przepisu]** Jeśli Iteracja 31 potwierdzona: zliczenia + Muon + mały pień przy 400 krokach — ile kroków gradientu potrzeba do jakości baseline'u, gdy statystyki krótkich kontekstów są dane z góry? Rozliczenie: dane (zliczenia czytają cały korpus) osobno od obliczeń.
3. **[LLM | zliczenia: więcej wierszy w formacie top-k]** Zliczenia nie mają stanu optymalizatora, więc 2^20 wierszy w formacie top-8 kosztuje ~28 MB na rząd; czy rzadsze kolizje przy rzędach 4 i 6 dają zysk? Literatura: 2 bity + 4× więcej wierszy = 122–126% zysku `[REPORTED]`.
4. **[LLM | czyste pomiary czasu]** Czas kroku 4 wariantów (baseline, tablice, Muon, połączenie) i wariantów z 1 warstwą na NIEOBCIĄŻONEJ maszynie; dopiero potem rzadkie aktualizacje tablic jako kernel (tylko dotknięte wiersze), jeśli tablice są zmierzonym wąskim gardłem.
5. **[LLM | ternarne po strojeniu]** Powtórka Iteracji 1 (wagi ternarne przy równych bitach) z lr domkniętym po obu stronach i Muonem.
6. **[Robotyka | identyfikacja + reszta]** Jeśli Iteracja 33 potwierdzona tylko dla dokładnej specyfikacji: model strukturalny z LS + mała sieć ucząca się RESZTY (strefa martwa, Stribeck) z tych samych epizodów; kryterium: dorównać polityce z 50 epizodów przy ≤ 10.
7. **[Robotyka | adaptacja po zmianie ładunku]** Ile epizodów do odzyskania jakości po podwojeniu masy końcówki: ponowna identyfikacja LS vs dotrenowanie sieci-modelu vs PID z całkowaniem bez strojenia.
8. **[Wspólna | pamięć treningu]** Backprop blokowy (lokalne straty co K bloków): szczyt pamięci aktywacji vs bpb; sens dopiero przy d ≥ 240, ctx ≥ 512.
9. **[LLM | Amdahl uwagi]** Pamięć stałego rozmiaru z regułą delta zamiast uwagi. Źródło: https://lacuna.tiptreesystems.com/hypothesis/bounded-delta-rule-memory-without-tanh-bbbbdd84853f357f
10. **[Robotyka | zero treningu wag]** Polityka przez wyszukiwanie najbliższych demonstracji + reguły korekty. Źródło: https://lacuna.tiptreesystems.com/hypothesis/correction-rules-for-cheap-robot-arms-learned-by-comparing-against-remembered-064738a9ab5dea0b

## Zasady
- Pełny przegląd literatury (deep-research, kilka wątków) tylko w Pętli Zewnętrznej albo gdy kolejka spadnie poniżej 3 pozycji.
- Każdy wynik LLM podawać też na oknach „nowych” (bez dosłownych powtórzeń 32 B z treningu).
- Kluczowe twierdzenia: ≥ 3 seedy; kryteria commitowane jako `research(protocol): ...` przed pomiarem.
- Czasy kroków podawać tylko z biegów na nieobciążonej maszynie; inaczej oznaczyć jako zanieczyszczone.
- Testy z założoną strukturą (zliczenia, identyfikacja) zawsze mają warunek na danych spoza założonej klasy.
