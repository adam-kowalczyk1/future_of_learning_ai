<!--
JAK UŻYĆ: wklej wszystko poniżej linii lokalnemu agentowi od pomiarów (gałąź pomiary-lokalne).
R4b rusza dopiero po werdykcie R4.
-->

Nowy eksperyment do kolejki: **R4b — robot sam zadaje sobie pytania i stawia hipotezy, także po sukcesie**. Tylko symulacja: żadnych komend do ramienia ani portów szeregowych/USB.

**Najpierw:** `git fetch origin main-h49min && git merge origin/main-h49min`. Przeczytaj w skillu (`eksperymenty.md`) sekcję R4b razem z akapitem „Pytania także po sukcesie” oraz sekcję R4. Uruchamiasz dopiero PO werdykcie R4 (ten sam świat, te same klocki, ten sam próg).

**Świat.** Jak w R4, ale przyczyna zmiany jest UKRYTA i losowana z czterech: (1) tarcie podkładki ×0,5 albo ×2; (2) klocek 2× cięższy; (3) błąd kalibracji kamery — pomiar położenia przesunięty o 5–10 mm albo obrócony o 3°; (4) opóźnienie napędu +3 kroki. Kolejność przyczyn losowana przed startem i identyczna dla wszystkich wariantów przy danym ziarnie. Różne przyczyny wymagają różnych napraw (kalibracja z ciała jak w E7, długość pchnięcia, wolniejszy ruch), więc diagnoza ma znaczenie.

**Biblioteka ruchów-pytań** (każdy liczy się jako prawdziwa próba): lekkie pchnięcie w znanym miejscu; dotknięcie końcówką znacznika o znanym położeniu (wykrywa błąd kalibracji); ruch bez klocka z pomiarem czasu dojścia (wykrywa opóźnienie); pchnięcie dwa razy dłuższe (odróżnia masę od tarcia).

**Uczniowie:**
- A_KOREKTA i C_PIĘĆ — jak w R4 (bez diagnozy).
- BAYES (klasyka diagnozy, bez modelu językowego): rozkład prawdopodobieństwa po 4 przyczynach, wybór ruchu-pytania o największym oczekiwanym zysku informacji, potem naprawa dla najbardziej prawdopodobnej przyczyny. To jest uczciwy rywal dla dialogu.
- H (badany): po porażce model językowy dostaje TEKSTOWY zapis ostatnich prób (liczby, nie obrazy) i pisze 2–4 hipotezy z przewidywaniem wyniku ruchu-pytania; druga rola (krytyk) wybiera ruch-pytanie, który najlepiej obali najbardziej prawdopodobną hipotezę; po wyniku — odrzucenie niezgodnych hipotez i naprawa. Po SUKCESIE: „czy na pewno?” (sprawdzenie innym źródłem: drugi widok / dotknięcie klocka końcówką) i „dlaczego się udało?” (powtórka z celem przesuniętym o 5 mm). Pytanie po sukcesie zawsze, gdy sukces był zaskoczeniem albo ledwo przekroczył próg; w pozostałych przypadkach co 5. sukces.
- H_BEZ_PYTAŃ: hipotezy, ale bez ruchu-pytania (naprawa według najbardziej prawdopodobnej).
- H_BEZ_PO_SUKCESIE: jak H, ale bez pytań po sukcesie.
- H_JEDEN: jeden model w obu rolach (autor i krytyk), ten sam budżet tokenów co H.
- POMIESZANE (kontrola_negatywna): H z zapisami prób pomieszanymi między epizodami — przewaga ma zniknąć.

**Model językowy:** ten sam model i tryb myślenia we wszystkich wariantach H (zapisz identyfikator); wywołania przez CLI z wymuszonym schematem JSON (jak w panelu SO-101); zapisuj przy każdym wywołaniu tokeny, koszt i opóźnienie; identyczne zapytania z pamięci podręcznej. W pilocie policz koszt całości i **zapytaj mnie przed biegiem głównym, jeśli przekracza 20 USD albo 6 h** — zaproponuj wtedy rdzeń (np. A, BAYES, H, H_BEZ_PYTAŃ, mniej ziaren dla wariantów z modelem językowym).

**Miary:** prawdziwe próby do odzyskania skuteczności (WLICZAJĄC ruchy-pytania i pytania po sukcesie); odsetek trafnie rozpoznanych przyczyn; liczba złapanych fałszywych sukcesów; koszt pytań po sukcesie w ruchach; wynik na celach testowych drobnie przesuniętych (odporność); koszt modelu (USD, sekundy). Cele testowe wylosowane przed startem i identyczne dla wszystkich.

**Przewidywania do prerejestracji (wpisz prawdopodobieństwa):** przy jednej możliwej przyczynie H ≈ A; przewaga H rośnie z liczbą przyczyn; BAYES może dorównać H (wtedy wniosek: diagnoza pomaga, ale model językowy nie jest do niej potrzebny); pytania po sukcesie łapią fałszywe sukcesy wspólnego błędu czujnika (przyczyna 3) i poprawiają odporność, kosztem dodatkowych ruchów.

**Jak:** pełna lista kroków skilla — bramka celu, bramka nowości, testy, `plans/R4b.json` → `plan_check` aż do „PLAN OK”, kod i testy, pilot, prerejestracja, bieg, analiza, raport. Zapisuj przy każdej próbie przewidywania wszystkich modeli i hipotezy (pełny tekst) — nie odtwarzaj ich potem.

**Zatrzymaj się i zapytaj mnie:** po pilocie z czasem i kosztem; jeśli BAYES w pilocie rozpoznaje przyczyny prawie bezbłędnie (wtedy H nie ma czego poprawiać — zaproponuj trudniejsze przyczyny); przed czymkolwiek poza symulacją.

**Raport** po polsku według szablonu skilla. Wynik „dialog nie pomaga” zapisz tak samo starannie jak każdy inny.
