<!--
JAK UŻYĆ: wklej wszystko poniżej linii lokalnemu agentowi od pomiarów (gałąź pomiary-lokalne).
Kolejność: najpierw pilne analizy (G⁺ „dwa rodzaje zera”, R4 1 vs 5 modeli, E1 błąd przy celu), naprawa niedouczenia mózgów na T0, E13 — potem ten eksperyment.
-->

Nowy eksperyment do kolejki: **E11P — Alicja i Bob w Pracowni** (rywalizacja, która tworzy trudność). Tylko symulacja / wersja tekstowa: żadnych komend do ramienia ani portów szeregowych/USB.

**Najpierw:** `git fetch origin main-h49min && git merge origin/main-h49min`. Przeczytaj w skillu (`eksperymenty.md`) sekcję „E11P — Alicja i Bob w Pracowni” oraz E11 (wersja z pchaniem).

**Warunek wstępny:** Bob to mózg z etapu 3, który na T0 (znane prawa) naprawdę nauczył się gry — blisko ucznia bayesowskiego. Jeśli po naprawie niedouczenia żaden mózg tego nie osiąga, zatrzymaj się i napisz; E11P wtedy nie ma sensu.

**Pomysł:** Alicja wymyśla prawa (w szerszym języku niż gramatyka G: G + nowe prymitywy, np. symetria, relacje między wierszami, liczenie), Bob je odgaduje. Alicja dostaje punkty, gdy Bob odgaduje z wysiłkiem (pasmo prób, np. 8–30) albo robi postęp na danym typie praw; nic — za prawo nieodgadnione albo zbyt łatwe. Sprawdzian „da się odgadnąć”: uczeń bayesowski znający język Alicji osiąga kryterium w budżecie.

**Najważniejszy zakaz:** rodziny testowe T4 i G⁺ NIE mogą należeć do języka Alicji (rotacja + test nowości przez kompresję). Inaczej Bob widzi test w treningu.

**Ramiona (ta sama liczba partii i czas obliczeń):** BOB_Z_ALICJA (badany), BOB_LOSOWE (prawa losowane z tego samego języka), BOB_PROGRAM (rosnąca głębokość), BOB_ALICJA_POMIESZANA (kontrola negatywna). Druga rodzina zadań: „Lampa przyczyn”.

**Miary i przewidywania:** jak w skillu — osobno T0…T4 i G⁺, indeks pokrycia, czy trudność praw Alicji rośnie, koszt. Przewidywanie: przewaga na T2–T4; na G⁺ tylko jeśli G⁺ da się złożyć z prymitywów języka Alicji.

**Jak:** pełna lista kroków skilla (bramka celu, bramka nowości, plan → plan_check, testy, pilot, prerejestracja, bieg, raport). Wszystko na Macu, 0 USD, bez modelu językowego. Szacunek czasu po pilocie. **Zapytaj mnie** po pilocie (czas), przed czymkolwiek płatnym i przed czymkolwiek poza symulacją. Raport po polsku według szablonu skilla. Wynik „rywalizacja nie pomaga” zapisz tak samo starannie jak każdy inny.
