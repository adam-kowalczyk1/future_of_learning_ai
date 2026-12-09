<!--
JAK UŻYĆ: wklej wszystko poniżej linii lokalnemu agentowi od pomiarów (gałąź pomiary-lokalne).
-->

Nowy eksperyment do kolejki: **E9 — robot uczy się pchać klocek bez żadnej oceny „udało się” i sam wybiera ćwiczenia (ciekawość)**. Tylko symulacja: żadnych komend do ramienia ani portów szeregowych/USB.

**Najpierw:** `git fetch origin main-h49min && git merge origin/main-h49min`. Przeczytaj w skillu `eksperymenty.md` sekcję E9 razem z „E9 — doprecyzowanie po przeglądzie ciekawości” (ona obowiązuje), `research_notes/Ciekawość w uczeniu robota/interpretacja_zasad_nagradzania.md` i — jeśli już jest — `reports/Ciekawość w uczeniu robota.md`.

**Kolejność:** dokończ to, co liczysz (E5b, wpisy, raport). Potem E9, przed E8.

**Jak:**
1. Lista kroków skilla od początku: bramka celu, bramka nowości, testy, `plans/E9.json` → `plan_check` aż do „PLAN OK”, kod i testy, pilot, prerejestracja, bieg, analiza, raport.
2. Świat: SO-ARM100 w MuJoCo + klocek z tarciem na stole (dodaj do sceny; `src/` bez zmian domyślnych ścieżek, nowy kod w `scripts/E9*.py` i `src/sim/` jako nowy plik). Test, że pchnięcie przez IK faktycznie przesuwa klocek i że stan klocka z szumem pomiaru zgadza się z symulatorem. Łata szumu w jednym rogu (tarcie losowane przy każdym pchnięciu).
2a. `plan_check` wymaga ≥ 2 ciał lub zadań: drugie to ten sam SO-ARM100 z innym klockiem (np. 2× masa i inne tarcie albo klocek prostokątny 2:1).
3. Uczniowie i miary dokładnie jak w „doprecyzowaniu”: L, D0, D, LP, HEUR, POMIESZANE, oraz L_abs i D_abs. Uczenie wszystkich tylko przez przypisanie z perspektywy czasu — żadnej etykiety sukcesu w uczeniu. Zapisz w prerejestracji, że LP używa odległości od celu przy wyborze celów (sędzia geometryczny poziomu 1).
4. Każdy wybór pchnięcia logowany: stan, parametry, przewidywania 5 modeli, rejon, czy w łacie szumu.
5. Ocena na 50 celach co 100 pchnięć, do 2000; 12 ziaren; pary po ziarnie; `sign_flip_p`. L uczy się tym samym modelem co D i LP (to jest kontrola ciekawości). Przy POMIESZANYCH sprawdzaj błąd modelu wobec przewidywania samej średniej, nie spadek niezgody.
6. Pilot (1–2 ziarna) → szacunek czasu. Jeśli całość > 6 h, zaproponuj rdzeń: L, D, LP, HEUR, POMIESZANE, łata szumu włączona, 12 ziaren; L_abs/D_abs jako dokładka.
7. Przewidywania z „doprecyzowania” wpisz z prawdopodobieństwami PRZED biegiem. Główna teza do rozstrzygnięcia: czy przewaga ciekawości rośnie, gdy jest łata szumu, i czy LP omija łatę lepiej niż D0.

**Zatrzymaj się i zapytaj mnie:** po pilocie z szacunkiem czasu; jeśli pilot pokaże, że pchnięcie w symulacji nie przesuwa klocka sensownie; przed czymkolwiek poza symulacją.

**Raport** po polsku według szablonu skilla: co sprawdzaliśmy, tabela (uczeń × budżet → sukces, pchnięcia do kryterium, odsetek w łacie szumu, pokrycie), werdykt, czego to nie mówi, co dalej. Wynik „ciekawość nie pomaga” zapisz tak samo starannie jak każdy inny.
