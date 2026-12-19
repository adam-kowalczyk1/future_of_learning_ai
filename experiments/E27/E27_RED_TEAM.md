# E27: red team, czyli co może podważyć wnioski

19 grudnia 2026. Spisane po E27.1–E27.3, przed końcem E27.5/6. Każdy punkt zawiera: co jest nie tak, czego dotyczy i jak bardzo osłabia wniosek. Szczegóły obserwacji są w [E27_OBSERVATION_AUDIT.md](E27_OBSERVATION_AUDIT.md).

## Najpoważniejsze

1. **Pomiar czubka jest uprzywilejowany (S0).** Robot dostaje współrzędne XYZ czubka prosto z MuJoCo, z szumem 1 mm, w układzie podstawy. To idealny zewnętrzny system śledzenia z pełną głębią i znanym położeniem „kamery”. S2 (obraz) nie powstało, a S1 (znaczniki) nie jest używane. **Dotyczy wszystkich wyników.** Każda liczba E27 to górna granica tego, co dałoby się osiągnąć na prawdziwym SO-101.
2. **Klasę modelu podał człowiek.** M4 i M5 zakładają łańcuch sześciu obrotowych przegubów, jeden kanał na przegub. Robot sam znajduje kolejność, osie i długości, ale nie to, że jest łańcuchem. W kategoriach Bongarda: to **identyfikacja parametrów i dyskretny wybór kolejności w znanej strukturze**, a nie odkrycie topologii. Symbolicznej regresji ani przeszukiwania topologii nie uruchomiłem.
3. **M4 zna prawdziwą kolejność przegubów.** Liczby M4 (2,7/5,2 mm) są więc kontrolą uprzywilejowaną, a nie wynikiem ucznia. Wynikiem ucznia jest M5 (2,7/4,9 mm), który kolejność musi znaleźć sam. To samo dotyczy modelu oceniającego w E27.3 (łańcuch z prawdziwą kolejnością) i reguły G.
4. **Dziurę w dzieciństwie wyciął projektant na podstawie prawdziwej kolejności kanałów.** Robot dostaje dane już bez niej. Nie jest to przeciek do modelu, ale egzamin T1/T3 („poza znanym obszarem”) jest zdefiniowany wiedzą, której uczeń nie ma.
5. **Detektor zmian ciała jest źle skalibrowany.** Próg CUSUM liczyłem z błędów na danych treningowych, a te są mniejsze niż na nowych ruchach. Dlatego wystąpiły fałszywe alarmy u 11 z 12 robotów bez zmiany. Wniosek „wykrywa każdą zmianę w 1–16 interakcjach” nic nie znaczy bez naprawy kalibracji (A1 ODRZUCONE).
6. **„Zmiana kamery” jest najłatwiejszą możliwą zmianą:** stałe przesunięcie współrzędnych o [20, −15, 10] mm, bez obrotu, skali i zniekształceń. Szybkie dojście do 4,4 mm po 5 interakcjach nie przenosi się na prawdziwą kamerę.
7. **Model napędów jest za słaby.** Ridge na wielomianie polecenia i poprzedniego odczytu nie odrabia zmian wzmocnienia, masy i opóźnienia. Wynik „robot nie dostosowuje się do zmian napędu” może dotyczyć mojego modelu napędów, a nie granicy podejścia.

## Średnie

8. **Brak czasu i dłuższej historii jako wejścia.** Każda interakcja to 0,6 s do ustalenia pozycji. Modele uczą się tylko pozycji ustalonych, więc nie ma w tym dynamiki ani opóźnień na poziomie ruchu.
9. **Diagnoza zmiany wybiera z listy hipotez napisanej przez człowieka.** BIC porównuje przesunięcie obserwacji, enkoder kanału, geometrię i napęd. Robot nie wymyśla nowej hipotezy. 53% trafnych diagnoz to wynik wyboru z menu.
10. **Model SO-ARM100 zamiast SO-101.** W repozytorium nie ma modelu SO-101. Geometria jest podobna, ale nie identyczna.
11. **Kolizje wyłączone, serwa idealne.** Pozycyjne serwa MuJoCo (kp = 50) nie mają luzów, histerezy, przegrzewania ani tarcia statycznego prawdziwych STS3215.
12. **Ponowne dostosowanie po powrocie do starego ciała (T8) nie zostało zrobione.** A6 („pamięta stare ciało”) oceniłem tylko pośrednio.
13. **Orientacja chwytaka nie była mierzona na egzaminie.** Mierzyłem tylko położenie czubka.
14. **Cztery przebiegi E27.3 (reguła E, roboty 2, 4, 6, 7) nie skończyły się.** Stały ponad 3 h każdy. [HYPOTHESIS] Reguła E wybiera ruchy, których odmawia warstwa bezpieczeństwa, więc nie zbiera nowych danych i powtarza ten sam przegląd. Wyniki E są z 8 robotów, a nie z 12. Jeśli hipoteza jest prawdziwa, to sama w sobie jest wynikiem: **ciekawość bez wiedzy o granicach ciała może utknąć.**
15. **Komputer dwa razy się wyłączył (9:15 i 13:04).** Biegi zapisują każdy wynik osobno i wznawiają od miejsca przerwania, więc dane nie przepadły. Przebiegi przerwane w trakcie zaczęły się jednak od nowa, z tym samym ziarnem, więc są powtarzalne.
16. **Budżet obliczeń przekroczony.** Limit 8 h minął przy ok. 8,5 h. Użytkownik dołożył 2 h na E27.5/6 i testy przyczynowe.

## Słabsze, ale do odnotowania

17. **Cele sięgania wybrała prawdziwa symulacja jako osiągalne.** Robot nie musi sam ocenić, czy cel jest w zasięgu (poza T6 w E27.1).
18. **Jedna rodzina ciał.** Wszystkie 12 robotów to ten sam SO-ARM100 ze zmienionymi długościami ±10%, przetasowanymi kanałami i przesunięciami. Polecenie wymagało co najmniej dwóch rodzajów ciał, a to jest jeden.
19. **Pilotaż E27.5/6 na robocie 900 był na starych celach**, które częściowo pokrywały się z egzaminem. Przed głównym biegiem przeniosłem cele do osobnej puli. Liczby z pilotażu nie wchodzą do werdyktów.
20. **Hiperparametry M5** (liczba startów, LBFGS, przegląd 120 kolejności) ustaliłem na robotach pilotażowych, nie na egzaminie, i zamroziłem przed głównym biegiem (FROZEN.sha256). Szukałem ich jednak dość długo, bo w pilotażu M5 często się mylił, więc jest tu ryzyko dopasowania do rodziny ciał.

## Alternatywne wyjaśnienia głównego wyniku E27.1

Wynik: łańcuch M5 ekstrapoluje (T3 4,9 mm), a MLP nie (72 mm).

- **To, co ekstrapoluje, to założenie człowieka, nie odkrycie robota.** Model „łańcuch obrotowy” ekstrapoluje, bo świat jest łańcuchem obrotowym. Robot dokonał tylko wyboru spośród 120 kolejności i dopasował 6 osi i długości. To najprostsze wyjaśnienie i w dużej mierze prawdziwe.
- **MLP przegrywa, bo ReLU ekstrapoluje liniowo** (Xu i in. 2021). To znana własność, a nie nowy wynik.
- **Wsparcie za tym, że kolejność to coś więcej niż ozdobnik:** M3 (sieć addytywna par kanałów) i M2 (lokalny Jakobian) też nie ekstrapolują (148 i 182 mm). Sama „struktura” bez łańcucha obrotów nie wystarcza.
