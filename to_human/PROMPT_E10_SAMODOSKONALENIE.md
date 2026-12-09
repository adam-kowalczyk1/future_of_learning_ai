<!--
JAK UŻYĆ: wklej wszystko poniżej linii lokalnemu agentowi od pomiarów (gałąź pomiary-lokalne).
E10 rusza dopiero po werdykcie E9 (runda 0 = najlepszy uczeń z E9).
-->

Nowy eksperyment do kolejki: **E10 — trzy rundy samodoskonalenia pchania klocka** (rekurencyjne samodoskonalenie w miniaturze). Tylko symulacja: żadnych komend do ramienia ani portów szeregowych/USB.

**Najpierw:** `git fetch origin main-h49min && git merge origin/main-h49min`. Przeczytaj w skillu `eksperymenty.md` sekcję E10 oraz w `reports/Rekurencyjne samodoskonalenie AI i robotów.md` rozdział „[PROPOZYCJA] Trzy rundy pchania klocka na SO-101” i listę ośmiu reguł. Uruchamiasz dopiero PO werdykcie E9 — runda 0 to najlepszy uczeń z E9 (ten sam świat, ten sam klocek, ta sama łata szumu, to samo kryterium ≤ 15 mm i ≤ 15°).

**Jak:**
1. Lista kroków skilla: bramka celu, bramka nowości, testy, `plans/E10.json` → `plan_check` aż do „PLAN OK”, kod i testy, pilot, prerejestracja, bieg, analiza, raport.
2. `plan_check` wymaga ≥ 2 ciał lub zadań: drugie to ten sam SO-ARM100 z innym klockiem (np. 2× masa i inne tarcie albo klocek prostokątny 2:1). To samo dotyczy E9, jeśli jeszcze go nie zaplanowałeś.
3. **Pętla jednej rundy:** zamrożona wersja ucznia → 300 pchnięć na celach losowanych równomiernie (≤ 10 pchnięć na cel) → wynik każdego pchnięcia z kotwicy (położenie klocka z symulatora + szum jak z kamery) → dane **dokładane** do puli razem z pchnięciami z E9 → douczanie od wersji bazowej na całej puli → **bramka**: nowa wersja wchodzi tylko, jeśli na stałym zbiorze walidacyjnym 100 celów nie jest gorsza od rodzica; inaczej zostaje rodzic → archiwum wszystkich wersji z możliwością powrotu.
4. **Zbiory rozłączne:** 100 celów walidacyjnych (tylko bramka), 50 celów testowych (nigdy w treningu ani bramce), 30 „łatwych” celów z rundy 0 (regresja). Kod oceny i zbiory poza zasięgiem uczonego systemu.
5. **Warianty:** A pełna pętla (wszystkie pchnięcia, cel przepisany na osiągnięty skutek); B tylko własne sukcesy; C = B + 28% fałszywych sukcesów wybranych spośród porażek „prawie udanych”, ten sam hałaśliwy sędzia w bramce (test liczy prawdziwa kotwica); D te same dane co A, ale zbiera zawsze uczeń z rundy 0. Ramiona obowiązkowe skilla: klasyka = HEUR z E9 (bez uczenia), kontrola_negatywna = A z celami przepisanymi losowo (przewaga ma zniknąć). Opcjonalnie C_los: fałszywe sukcesy losowe zamiast „prawie udanych”.
6. **Miary po każdej rundzie i wariancie:** sukces na 50 celach testowych; błąd końcowy (mm, °); pokrycie (siatka E9: 2×2 cm × 8 przedziałów kąta); odsetek celów z ≥ 1 sukcesem na 5 prób; regresja na 30 łatwych celach; w C faktyczny odsetek fałszywych sukcesów w danych; koszt (pchnięcia, czas symulacji); odległość wag od wersji startowej.
7. **Sygnały alarmowe** (zatrzymaj rundę, przywróć najlepszą wersję, zapisz): sukces wg sędziego pętli rośnie, a na teście spada przez 2 rundy; pokrycie spada o > 10%; parametry pchnięć się ujednolicają (rozrzut kąta podejścia maleje niezależnie od celu).
8. **Ziarna:** pilot 1–2; główny bieg ≥ 12 ziaren (zasada skilla ma pierwszeństwo przed „5 ziaren” z raportu); pary po ziarnie; `sign_flip_p`.
9. **Kryteria i przewidywania** z sekcji E10 (R1 ≥ +10 p.p. i A > D; R2 ≥ +5 p.p., pokrycie ≥ 90% z R1, regresja ≤ 5 p.p.; R3 bez spadku, < 2 p.p. = plateau; A − B ≥ 10 p.p.; B − C rośnie od rundy 1 do 3 i ≥ 5 p.p. w rundzie 3) wpisz z prawdopodobieństwami PRZED biegiem. Progi skalibruj w pilocie i zapisz, co zmieniłeś.
10. Pilot → szacunek czasu. Jeśli całość > 6 h, zaproponuj rdzeń: A, B, D, kontrola_negatywna, jedno ciało, 12 ziaren; C i drugie ciało jako dokładka.

**Zatrzymaj się i zapytaj mnie:** po pilocie z szacunkiem czasu; jeśli runda 0 z E9 nie osiąga sensownego poziomu (np. < 20% sukcesu), bo wtedy pętla nie ma od czego rosnąć; przed czymkolwiek poza symulacją.

**Raport** po polsku według szablonu skilla: tabela runda × wariant (sukces, pokrycie, regresja, fałszywe sukcesy, koszt), gdzie pętla stanęła, ile kosztuje omylny sędzia (B − C), ile dają porażki (A − B), czy pętla bije „po prostu więcej danych” (A − D), werdykt, czego to nie mówi, co dalej. Wynik „pętla staje po 1 rundzie” zapisz tak samo starannie jak każdy inny.
