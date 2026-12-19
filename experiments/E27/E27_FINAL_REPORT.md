# E27: czy robot sam poznaje własne ciało? Raport końcowy

19 grudnia 2026, wieczór. Tylko symulacja MuJoCo (model SO-ARM100, bo modelu SO-101 w repozytorium nie ma), 12 robotów o różnych ciałach, 0 USD, bez fizycznego ramienia. Obliczenia trwały łącznie ok. 9 h: 8 h z pierwotnego budżetu, po których przerwałem, i ok. 25 min z 2 h dołożonych przez użytkownika.

**Najkrócej:** robot z modelem typu „łańcuch przegubów”, który dał mu człowiek, sam znajduje kolejność i parametry swoich przegubów. Przewiduje wtedy ruchy, których nigdy nie wykonał, z błędem ok. 5 mm (sieć bez takiej struktury myli się o 72 mm). Tę wiedzę wykorzystuje do sięgania do celów (7,75 z 8 celów wobec 0,25 bez modelu). Zmianę geometrii ciała odrabia w 5–25 interakcjach, a zmiany napędów nie. Wszystko to przy idealnym pomiarze położenia czubka prosto z symulatora, którego prawdziwy robot nie ma. **Nie jest to inteligencja ani odkrywanie anatomii od zera.**

## Co zrobione, a co tylko zaplanowane

| Część | Stan | Dokument |
|---|---|---|
| Przegląd literatury | zrobione | [E27_LITERATURE_REVIEW.md](E27_LITERATURE_REVIEW.md) |
| Audyt wcześniejszych eksperymentów | zrobione | [E27_PREVIOUS_EXPERIMENTS_AUDIT.md](E27_PREVIOUS_EXPERIMENTS_AUDIT.md) |
| Hipotezy L0–L7, prerejestracja (3 części, przed wynikami) | zrobione | [E27_HYPOTHESES.md](E27_HYPOTHESES.md), [E27_PREREGISTRATION.md](E27_PREREGISTRATION.md) |
| Audyt przestrzeni działań (729 kombinacji) | zrobione | [E27_ACTION_SPACE_AUDIT.md](E27_ACTION_SPACE_AUDIT.md) |
| Audyt obserwacji | zrobione | [E27_OBSERVATION_AUDIT.md](E27_OBSERVATION_AUDIT.md) |
| E27.0/E27.1 odkrywanie ciała, uogólnianie (M0–M5, B0, egzamin T0–T6) | zrobione, 12 robotów | [E27_BODY_DISCOVERY.md](E27_BODY_DISCOVERY.md), [E27_GENERALIZATION.md](E27_GENERALIZATION.md) |
| E27.2 zmiana ciała (8 zmian, kontrola bez zmiany) i E27.4 pamięć (13 wariantów) | zrobione, 12 robotów | [E27_BODY_ADAPTATION.md](E27_BODY_ADAPTATION.md) |
| E27.3 wybór eksperymentów (A–G) | zrobione; reguła E u 8 z 12 robotów | [E27_ACTIVE_EXPERIMENTATION.md](E27_ACTIVE_EXPERIMENTATION.md) |
| E27.5 wiedza → sięganie, E27.6 eksperymenty pod zamiar | zrobione, 12 robotów | jw. |
| Testy przyczynowe | zrobione, 12 robotów | [E27_CAUSAL_ANALYSIS.md](E27_CAUSAL_ANALYSIS.md) |
| Red team | zrobione | [E27_RED_TEAM.md](E27_RED_TEAM.md) |
| Strona z prawdziwymi przebiegami | zrobione | [E27_RESULTS.html](E27_RESULTS.html) |
| **Nie zrobione:** obserwacja S2 z kamery, użycie znaczników S1, T8 (ponowna adaptacja po powrocie), druga zmiana ciała (L7), orientacja chwytaka w egzaminie, regresja symboliczna, czas i historia jako wejście, drugi rodzaj ciała | tylko zaplanowane | [E27_NEXT_DIRECTION.md](E27_NEXT_DIRECTION.md) |

## Werdykty

| Część | POTWIERDZONE | ODRZUCONE | NIEROZSTRZYGNIĘTE |
|---|---|---|---|
| E27.1 | P1–P8 (wszystkie) | – | – |
| E27.2/E27.4 | A4, A5 | A1 | A2, A3, A6 |
| E27.3 | Q1, Q2, Q4 (z zastrzeżeniem 8 robotów) | – | Q3 |
| E27.5/E27.6 | R1, R2, R3, R5, R6 | R4 | – |
| testy przyczynowe | Ka, Kc, Kf | Kb, Kh | (e, g bez werdyktu) |

## Odpowiedzi na 13 pytań

**1. Co robot odkrył sam?**
Kolejność swoich przegubów (u 12 z 12 robotów, a dokładnie tę samą u 10 z 12) oraz osie i położenia przegubów w obrębie modelu łańcucha. Do tego to, który kanał nie rusza czubkiem (szczęka), jak polecenia przekładają się na odczyty enkoderów i, po zmianie ciała, jaki nowy kształt ma ramię albo o ile przesunął się pomiar. Przy sięganiu znalazł też sam, jakie polecenia prowadzą do celu.

**2. Co dał człowiek?**
Klasę modelu „łańcuch sześciu przegubów obrotowych, jeden kanał na przegub”. Do tego dokładne XYZ czubka z symulatora w układzie podstawy (idealny pomiar), warstwę bezpieczeństwa, listę możliwych rodzajów zmian ciała do diagnozy, sposób gaworzenia z wyciętą „dziurą” (wyciętą na podstawie prawdziwej kolejności kanałów), cele do sięgania wybrane jako osiągalne i wszystkie reguły wyboru eksperymentów. Model M4 i reguła G znały prawdziwą kolejność, ale były to kontrole, a nie uczniowie.

**3. Czy to tylko interpolacja?**
Dla sieci MLP tak: w znanym obszarze myli się o 3,1 mm, a poza nim o 72 mm, i to rośnie z odległością (71 mm na każde 100 mm). Dla modelu łańcucha nie: 2,7 mm w znanym obszarze i 4,9 mm poza nim.

**4. Czy ekstrapoluje?**
Tak, model łańcucha, z błędem ok. 5 mm, ale dlatego, że struktura podana przez człowieka zgadza się ze światem. To ekstrapolacja przez trafne założenie, a nie przez odkrycie praw ruchu. Sam model napędów (polecenie → kąt) ekstrapoluje słabo (0,014 → 0,041 rad), więc przewidywanie „z samego polecenia” poza znanym obszarem jest gorsze: 25,7 mm.

**5. Czy rozpoznaje zmianę ciała?**
Wykrywa każdą z 8 zmian (w 1–16 interakcji), ale równie często alarmuje bez zmiany: u 11 z 12 robotów (A1 ODRZUCONE). W tej postaci nie odróżnia więc zmiany od szumu. To błąd kalibracji progu, który zrobiłem ja.

**6. Czy ją bada?**
Częściowo. Po alarmie porównuje kilka hipotez o rodzaju zmiany i trafia w 53% (A2 NIEROZSTRZYGNIĘTE). Zmianę długości najczęściej myli z przesunięciem kamery (22 z 24). Nie wykonuje specjalnych ruchów, żeby rozstrzygnąć hipotezy: diagnoza opiera się na zwykłych gaworzeniach.

**7. Czy ocenia granice swojej wiedzy?**
Sieć MLP tak, dobrze: jej niepewność (rozrzut kopii) odróżnia duże błędy od małych z AUROC 0,97. Robot nie ocenia natomiast granic swojego ciała (zasięgu). Zna tylko odmowy warstwy bezpieczeństwa. Reguła E w E27.3 prawdopodobnie przez to utknęła u 4 robotów: wybierała ruchy, których jej odmawiano [HYPOTHESIS].

**8. Czy używa wiedzy w nowym zadaniu?**
Tak. Z modelem z dzieciństwa (1000 ruchów) i douczaniem po każdej próbie sięga do 7,75 z 8 celów. Bez modelu (CMA-ES na samych próbach) do 0,25, a losowo do 0. Lepsza od niego jest tylko prawdziwa kinematyka (8 z 8).

**9. Czy doświadczenie przyspiesza naukę?**
Tak, w dwóch sensach. Dłuższe dzieciństwo zmniejsza liczbę prób przy sięganiu (77 → 51 interakcji). Model łańcucha uczony wcześniej odrabia zmianę geometrii w 5–25 interakcjach, podczas gdy nauka od zera daje po tylu interakcjach błąd 39–89 razy większy. Nie sprawdziłem, czy **druga** zmiana idzie szybciej niż pierwsza (L7).

**10. Co jest nowe wobec literatury?**
Mało. Kolejność przegubów z samych obserwacji czubka, model łańcucha z identyfikacją parametrów, eksperymenty według niepewności i douczanie po próbie są znane (Bongard 2006, Sturm 2009, Hu 2025, planowanie eksperymentów Elfvinga). Nowy jest raczej pomiar: **na tych samych 12 robotach, przy równej liczbie interakcji, eksperymenty skierowane na bieżący zamiar są lepsze od eksperymentów pod wiedzę ogólną (+2,7 celu), ale gorsze od samego działania z douczaniem (−0,67 celu)**. Przewidziałem to z analizy matematycznej przed pilotażem. Do tego koszt specjalizacji: +30 mm błędu poza dzieciństwem.

**11. Jakie są alternatywne wyjaśnienia?**
(a) Ekstrapoluje założenie człowieka, a nie odkrycie robota. (b) MLP przegrywa, bo ReLU ekstrapoluje liniowo, co jest znaną własnością. (c) Wszystko działa, bo pomiar czubka jest idealny. (d) Przewaga reguł nad losowymi ruchami w E27.3 po 50 interakcjach pochodzi z dwóch robotów, u których los wypadł źle. (e) Wynik E w E27.3 może być zawyżony przez odpadnięcie 4 robotów. (f) Brak adaptacji do zmian napędów może wynikać z mojego słabego modelu napędów, a nie z ograniczenia podejścia.

**12. Co odrzucić?**
- Twierdzenie, że robot „wykrywa zmianę ciała”: przy obecnym detektorze nie (A1).
- Twierdzenie, że osobne eksperymenty pod zamiar są lepsze od zwykłego działania z douczaniem (R4).
- Twierdzenie, że adaptacja nie szkodzi pamięci starego ciała: raczej szkodzi (A6, 4 z 8 zmian > 4 razy gorzej).
- Każde twierdzenie o prawdziwym robocie albo o kamerze: tego nie mierzyłem.

**13. Jedno następne badanie?**
**To samo E27.1 przy obserwacji z obrazu (S2):** czubek wykrywany na renderowanym obrazie z kamery o nieznanym położeniu, bez głębi. Pytanie: czy robot nadal sam znajdzie kolejność przegubów i ekstrapoluje, gdy musi przy okazji nauczyć się rzutowania kamery? To rozstrzyga, czy cały wynik E27 przeżyje zejście z idealnego pomiaru. Szczegóły: [E27_NEXT_DIRECTION.md](E27_NEXT_DIRECTION.md).

## Błędy i wyniki negatywne (zachowane)

- Detektor zmian z progiem liczonym na danych treningowych: fałszywe alarmy 11 z 12.
- Model napędów nie odrabia zmian wzmocnienia, masy i opóźnienia.
- Reguła E w E27.3 utknęła u 4 robotów, pewnie w pętli odmów.
- Testy przyczynowe e i g okazały się puste z definicji, a progi Kb i Kh źle dobrane.
- Pilotaż: usunąłem egzaminy w trakcie pilotażu, przez co jego część była nieważna i trzeba ją było powtórzyć. Raz zgubiłem wyjście uruchomionego skryptu, raz zatrzymałem zły proces. Cele sięgania przecinały się z egzaminem; poprawione przed głównym biegiem.
- Komputer dwa razy się wyłączył (9:15 i 13:04). Dane przetrwały, bo biegi są wznawialne.
- Budżet obliczeń przekroczony: ok. 9 h wobec 8 h, za zgodą użytkownika na dodatkowe 2 h.

## Liczby sprawdzone niezależnie

Na surowych plikach, osobnym kodem: wyniki E27.5/6 wszystkich reguł (średnie liczby celów, D6 − D: gorsze w 12 z 24 par, lepsze w 1), skład robotów w regule E (0, 1, 3, 5, 8, 9, 10, 11), mediany testów przyczynowych i licznik 8 z 12 w Kh. Do tego E27.1 z plików `logs/E27/e27_1/s*_n1000.json`: MLP 3,13 / 72,3 mm, M5 2,7 / 4,9 mm, prawdziwa kinematyka 1,6 / 1,65 mm (T0 / T3), dokładnie ta sama kolejność u 10 z 12 robotów. Liczby E27.2 pochodzą z `logs/E27/analiza.json` i teraz drugi raz ich nie przeliczałem.
