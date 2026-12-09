<!--
JAK UŻYĆ: wklej wszystko poniżej linii lokalnemu agentowi od pomiarów (gałąź pomiary-lokalne).
-->

Dwa zadania, oba tylko w symulacji i bez ruszania ramienia. Najpierw `git fetch origin main-h49min && git merge origin/main-h49min` i przeczytaj w `reports/Jedna architektura uczącego się SO101.md` sekcję „Po recenzji” oraz w skillu (`eksperymenty.md`) sekcję R4.

**Zadanie 1 — od razu, bez nowych biegów: czy 5 modeli zgodnie się myli?**
Z dzienników E9 (przewidywania 5 modeli przy każdym pchnięciu) policz dla uczniów D0 i D:
- rozkład rozbieżności modeli przed każdym pchnięciem i rzeczywisty błąd przewidywania tego pchnięcia;
- jak często duże błędy (np. górne 10% błędu) były poprzedzone NISKĄ rozbieżnością (dolne 50%) — to jest „zgodna pomyłka”;
- korelację rozbieżności z rzeczywistym błędem (Spearman), osobno w łacie szumu i poza nią, osobno na początku (pierwsze 250 pchnięć) i na końcu uczenia.
Zapisz w `logs/E9/zgodnosc_modeli.json` i krótki opis w raporcie. Bez prerejestracji, ale oznacz jako analizę dodatkową, niezarejestrowaną. Nie zmieniaj werdyktu E9.

**Zadanie 2 — po werdykcie E9: R4 w symulacji (zmiana tarcia przy pchaniu).**
Pełna lista kroków skilla: plan `plans/R4.json` → `plan_check` aż do „PLAN OK” → kod i testy → pilot → prerejestracja → bieg → raport.
- Świat jak w E9; zmiana = inne tarcie podkładki (np. ×0,5 i ×2), dwa klocki jako dwa ciała.
- Uczniowie: A_KOREKTA (kolejne pchnięcie poprawione o ostatni zmierzony błąd, bez modelu), B_JEDEN (jeden model polecenie → przesunięcie), C_PIĘĆ (pięć modeli, wybór próby po rozbieżności), POMIESZANE (kontrola). Ten sam budżet prawdziwych pchnięć po zmianie. Mały test dodatkowy na jednym ziarnie: C z 3 i z 10 modelami.
- Jedna konkretna decyzja uczona przez model: długość i kierunek kolejnego pchnięcia po zmianie tarcia — A robi to regułą, B i C modelem.
- Cele testowe wylosowane PRZED startem i identyczne dla wszystkich wariantów.
- Miary: próby do odzyskania skuteczności (próg z dokładności pomiaru w symulacji, jak w E9: 5 mm i 5°), błąd na celach testowych, wynik po powrocie na starą podkładkę, dla C — odsetek dużych błędów poprzedzonych zgodą modeli.
- Pilot → szacunek czasu → pytanie do mnie, jeśli > 6 h.

**Na później (nie teraz):** SmolVLA jako czwarty wariant R4 dopiero na prawdziwym ramieniu — potrzebuje obrazu z kamery (nasza symulacja go nie renderuje) i ok. 50 pokazów, a nie mamy ramienia-lidera. Nie rób też niczego z EEG, E11b ani E11c.

Tylko symulacja: żadnych komend do ramienia ani portów szeregowych/USB. Raport po polsku według szablonu skilla.
