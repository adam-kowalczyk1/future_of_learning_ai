<!--
JAK UŻYĆ: wklej wszystko poniżej linii agentowi, który prowadził test LLM na SO-101.
Podstawa: reports/Modele językowe na SO101 po teście.md (gałąź main-h49min).
-->

Przygotuj i poprowadź drugą sesję z modelami sterującymi SO-101. Cel: sprawdzić osobno każdą poprawkę i porównać Opus 5.5 z Fable 5.2 w identycznych warunkach. Najpierw `git fetch origin main-h49min && git merge origin/main-h49min` na gałęzi `raport-llm-so101` i przeczytaj `reports/Modele językowe na SO101 po teście.md`.

**Bezpieczeństwo (obowiązkowe, przed każdym etapem z ruchem):** wyłącznik zasilania w zasięgu ręki operatora; ograniczony moment WSZYSTKICH osi, nie tylko chwytaka; nikt (zwłaszcza dzieci) w zasięgu ramienia, gdy napęd jest włączony; model językowy nie jest zabezpieczeniem. Przed każdym etapem z ruchem zapytaj mnie o zgodę i poczekaj na „tak”.

**Zasada pomiaru:** jedna zmiana naraz; ten sam test przed i po. Test podstawowy: 20 stałych położeń płytki na macie (zapisz je zdjęciem i współrzędnymi), wynik x/20 i minuty na płytkę. Liczby z logów; zapisuj w dzienniku model, tryb myślenia, tokeny, koszt i opóźnienie z KAŻDEJ odpowiedzi oraz obrazy wysłane do modelu.

**Etap 0 — bez ruchu ramienia**
1. Homografia maty: 4 znaczniki ArUco na rogach maty → przeliczenie piksel kamery z góry → mm na płaszczyźnie maty (z poprawką na wysokość przedmiotu).
2. Na 20 zdjęciach z płytkami w znanych miejscach (linijka) zmierz błąd w mm: (a) model podaje mm sam, (b) model wskazuje piksel, homografia liczy mm.
3. Narzędzie-sonda: model podaje piksel, sterownik odsyła tekstem etykietę i (x, y, z) w mm.

**Etap 1 — ruch powolny, za zgodą**
4. Kalibracja wysokości maty dotykiem: końcówka schodzi w 4–9 punktach do oporu (zatrzymanie już istnieje); dopasuj płaszczyznę; podawaj modelowi wysokość maty w danym miejscu.
5. Stan chwytaka po każdym zamknięciu: końcowe położenie szczęki i prąd serwa → „trzyma / pusto”. Test: 20 zamknięć (10 z płytką, 10 pustych), cel ≥ 19/20 poprawnych rozpoznań.

**Etap 2 — chwyt pod modelem, za zgodą**
6. Krok `pick(piksel)` bez modelu w pętli: ustawienie nad celem z homografii → wyśrodkowanie kamerą z nadgarstka → zejście do oporu → zamknięcie → sprawdzenie → do 3 ponowień. Dodaj `place(piksel)` i `push(piksel, kierunek)`.
7. Test: 20 położeń płytki, x/20 i minuty na płytkę; porównaj z chwytem sterowanym przez model krok po kroku. Opcjonalnie potem cienkie końcówki szczęk („paznokcie”) i ten sam test.

**Etap 3 — uczciwe porównanie modeli, za zgodą**
8. Zamrożony układ: te same 3 kamery (obrazy pomniejszone o połowę), ten sam prompt, narzędzia z etapów 0–2, kontekst = stały prompt (z pamięcią podręczną) + krótki stan tekstowy prowadzony przez kod + tylko bieżące obrazy.
9. Oba modele w trybie `high` (nie `max`), limit 120–180 s na wywołanie.
10. 3 zadania (przenieś rolkę; ułóż słowo z płytek; przenieś płytkę do pola) × 10 stałych układów startowych; w każdej parze kolejność modeli losowana monetą; ocena z końcowego zdjęcia przez osobę, która nie wie, który model działał.
11. Stop epizodu: 60 wywołań, 15 min albo 5 $. Reguła powtórki po awarii sprzętu ustalona przed startem i zapisana.

**Raport:** `to_human/RAPORT_SO101_SESJA2.md` na `raport-llm-so101` — tabele dla każdego etapu (przed / po), porównanie modeli z liczbą prób w każdej komórce, porażki według kategorii z raportu z sesji 1, co nie zostało zrobione i dlaczego. Usuń z logów klucze i dane osobowe; klatki wycięte do samej maty. Na koniec odpisz mi 5–8 zdaniami po polsku.
