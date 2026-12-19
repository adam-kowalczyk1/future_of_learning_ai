- **19:29** E27: główny bieg E27.1/E27.2 ruszył 19:29 (launchd, 5 procesów). Pilotaż E27.5/E27.6 na robocie 900 idzie w miejscu jednego wstrzymanego procesu (SIGSTOP/SIGCONT własnego procesu).
- **13:28 (19.12)** Komputer wyłączył się o 13:04 (zwykłe zamknięcie systemu z raportem „shutdown stall”, bez awarii jądra) i wstał 13:26. Przed tym: E27.3 63 z 84 żyć. Wznowienie od miejsca przerwania (gotowe pliki są pomijane).

## 19.12, 16:18 — zatrzymanie przy budżecie
- Od 13:28 do 16:18 E27.3 doszło do 80/84. Przebiegi E (niepewność łańcucha) dla robotów 2, 4, 6, 7 nie skończyły się ani przed wyłączeniem (od ok. 9:35), ani po wznowieniu (2 h 50 min przy 100% rdzenia). Inne przebiegi E trwały 9–60 min.
- [HYPOTHESIS] pętla bez nowych danych: E wybiera ruchy o największej rozbieżności łańcuchów, a takie mogą leżeć poza strefą bezpieczną; odmowa nie dodaje danych, więc licznik nie rośnie, a przy 50/100 punktach przegląd 120 kolejności powtarza się co obrót. Nie sprawdzone.
- Łączny czas obliczeń E27 ok. 8,3–8,8 h, ponad limit 8 h. Zatrzymałem własne biegi (pl.future.e27b, pl.future.e27c i ich procesy). E27.5/6 na 12 robotach i testy przyczynowe NIE zostały uruchomione (jest tylko pilotaż na robocie 900).

## 19.12, 17:39–18:04 — dołożone 2 h (zgoda użytkownika)
- E27.5/6: 264 przebiegi w 21 min; testy przyczynowe: 12 robotów w 3,5 min. Limit 2 h niewykorzystany (ok. 25 min).
- Analiza (analiza2.py; poprawka parowania dla reguły E z 8 robotów), sprawdzenie niezależne, wizualizacja, E27_RESULTS.html (poprawka skali widoku ramienia), dokumenty końcowe.
