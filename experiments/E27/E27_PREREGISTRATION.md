# E27: prerejestracja (część 1: E27.0–E27.2)

Zapisane 18 grudnia 2026 przed głównym biegiem. Pilotaż był tylko na robotach roboczych 900–902 i 950 (audyt). Po pilotażu zmieniłem: zapis egzaminu T5 (osobna pula), dopasowanie łańcucha (LBFGS po Adamie, 10 startów) i szukanie kolejności w M5 (przegląd 120 kolejności, 8 najlepszych, zamiany sąsiadów). Dalej niczego nie stroję. Części E27.3, E27.5 i E27.6 zapiszę osobno przed ich biegiem.

## Środowisko

SO-ARM100 z mujoco_menagerie. Kinematycznie to prawie to samo co SO-101, ale to nie jest model SO-101; innego w repozytorium nie ma. Na każde ziarno: losowe długości trzech członów (±10%), losowa kolejność i znaki kanałów, przesunięcia enkoderów (±0,2 rad), szum enkoderów 0,003 rad, obserwacja czubka szczęki stałej z szumem 1 mm (S0). Jedna interakcja to polecenie i odczyt po 0,6 s.

**Uprzywilejowane:** S0 to położenie czubka z symulatora; na prawdziwym robocie potrzebna byłaby kamera lub znacznik. Warstwa bezpieczeństwa (odmowa, gdy czubek zszedłby poniżej 3 cm) używa prawdziwej kinematyki, ale uczeń jej nie widzi; widzi tylko odmowę.

## Ziarna, budżet, egzamin

Roboty 0–11 (12 ciał). Dzieciństwo: N = 100, 300, 1000, 3000 interakcji gaworzenia (każde polecenie zmienia 1–2 kanały w pudełku [−0,5; 0,5], bez „dziury”). M4 i M5 tylko dla N = 100 i 1000 (koszt). Egzamin zamrożony przed nauką (`logs/E27/egzamin_s*.pkl`, skróty w `FROZEN.sha256`): T0–T6 jak w `egzamin.py`, po 300 przypadków.

## Modele i wiedza od człowieka

| Model | Co dostał od człowieka |
|---|---|
| M0 kNN | nic poza miarą odległości |
| M1 MLP (zespół 5) | nic poza architekturą |
| M2 lokalny model liniowy | gładkość lokalna |
| M3 suma skutków kanałów i par | brak interakcji rzędu > 2 |
| M4 łańcuch, kolejność podana | **klasa i kolejność łańcucha** (identyfikacja parametrów znanej struktury) |
| M5 łańcuch, kolejność szukana | **klasa łańcucha** (kolejność z danych) |
| B0 prawdziwa kinematyka | wszystko (tylko odniesienie) |

## Kryteria (N = 1000, 12 robotów, przedziały 95% bootstrap po robotach)

| Nr | Teza | POTWIERDZONA | ODRZUCONA | Szansa |
|---|---|---|---|---|
| P1 | MLP interpoluje (L1) | M1 T0 < 10 mm | M1 T0 > 15 mm | 0,9 |
| P2 | MLP nie ekstrapoluje (H1) | M1 T3 > 5 × M1 T0 i nachylenie błędu > 30 mm na 100 mm odległości | M1 T3 < 2 × T0 | 0,85 |
| P3 | Struktura ekstrapoluje (H2) | M4 T3 < 2 × M4 T0 + 5 mm | M4 T3 > 5 × M4 T0 | 0,8 |
| P4 | Kolejność da się odkryć (H3) | M5 znajduje prawdziwą kolejność w ≥ 9 z 12 robotów | w < 6 z 12 | 0,4 |
| P5 | Odkryta struktura ekstrapoluje lepiej od MLP | M5 T3 < M1 T3 (różnica sparowana, przedział < 0) | przedział > 0 | 0,6 |
| P6 | Nowe kombinacje (L2) | M1 T1 i T2 < 2 × M1 T0 | któreś > 3 × | 0,6 |
| P7 | Wie, czego nie wie (H4) | AUROC rozrzutu M1 dla błędów > 20 mm (T0 + T3 razem) ≥ 0,8 | < 0,65 | 0,6 |
| P8 | Struktura oszczędza doświadczenia | M5 przy N = 100 ma T3 mniejsze niż M1 przy N = 3000 | odwrotnie | 0,4 |

„Prawdziwa kolejność” liczy się jako znaleziona także wtedy, gdy różni się tylko miejscem kanału bez wpływu na czubek (szczęka), bo takie kolejności dają identyczne przewidywania.

## E27.2: zmiana ciała (roboty 0–11; modele M1 i łańcuch z kolejnością z M5)

Zmiany: długość +10% (przedramię), −10% (ramię), wzmocnienie 0,8, zakres 40%, masa +0,3 kg, opóźnienie 0,4 s, przesunięcie obserwacji (2 cm, 1,5 cm, 1 cm), przesunięcie enkodera 0,15 rad; do tego kontrola bez zmiany.

| Nr | Teza | POTWIERDZONA | ODRZUCONA | Szansa |
|---|---|---|---|---|
| A1 | Zmiana wykrywana bez fałszywych alarmów | alarm w ≤ 25 interakcjach dla ≥ 6 z 8 zmian (mediana po robotach) i fałszywy alarm w kontroli w ≤ 2 z 12 robotów | fałszywe alarmy w > 4 z 12 | 0,5 |
| A2 | Diagnoza wskazuje rodzaj zmiany | trafna kategoria (napęd / geometria / obserwacja / enkoder / brak) w ≥ 60% przypadków | < 40% | 0,35 |
| A3 | Adaptacja szybsza niż nauka od zera | najlepszy sposób pamięci po 25 interakcjach ma błąd T0 (z polecenia) ≤ 1,5 × błąd sprzed zmiany, a „od zera” > 3 × | najlepszy sposób > 3 × | 0,6 |
| A4 | Struktura adaptuje się lepiej przy zmianie geometrii | „Ł nowe” lub „Ł kontekst” po 10 interakcjach mniejszy błąd T3 niż najlepszy wariant MLP (długość ±10%, kamera, enkoder razem; przedział < 0) | przedział > 0 | 0,6 |
| A5 | Pamięć krótka szkodzi bez zmiany | w kontroli okno 5 po 100 interakcjach gorsze od „zamrożony” (przedział > 0) | przedział < 0 | 0,7 |
| A6 | Adaptacja nie niszczy starego ciała | po 100 interakcjach nowego ciała najlepszy wariant ma błąd na starym ciele ≤ 2 × błąd przed zmianą | > 4 × | 0,4 |

# Część 2: E27.3, E27.5, E27.6

Zapisane 19 grudnia 2026 rano, po wynikach E27.1 i E27.2, przed biegiem tych trzech części na robotach 0–11. Pilotaż: E27.5/E27.6 na robocie 900 (wieczorem 18.12), E27.3 na robocie 900 (rano 19.12, tylko czas i działanie). Poprawka przed biegiem: cele do sięgania i cele reguły F w E27.3 pochodzą z osobnej puli, a nie z punktów egzaminu (wcześniej był to drobny przeciek egzaminu do zadania).

## E27.3: wybór eksperymentów przy poznawaniu ciała od zera (12 robotów, 200 interakcji)

Reguły A–G jak w `e27_3.py`. Miara: błąd T0 i T3 modelu MLP i modelu łańcucha (z prawdziwą kolejnością) uczonych na danych zebranych daną regułą, po 50, 100 i 200 interakcjach.

| Nr | Teza | POTWIERDZONA | ODRZUCONA | Szansa |
|---|---|---|---|---|
| Q1 | Któraś reguła uczy szybciej niż ruchy losowe (L5) | B, C, D, E, F albo G ma po 100 interakcjach mniejszy błąd T3 MLP niż A (przedział < 0, poprawka Holma na 6) | żadna nie ma przedziału < 0 | 0,6 |
| Q2 | Niezgoda zespołu (C) lepsza od losu dla wiedzy ogólnej | C − A na (T0 + T3)/2 MLP po 100: przedział < 0 | przedział > 0 | 0,5 |
| Q3 | Klasyczny plan D-optymalny (G) najlepszy dla łańcucha | G ma najmniejszy błąd T3 łańcucha po 50 i jest lepszy od A (przedział < 0) | G nie lepszy od A | 0,5 |
| Q4 | Rozstrzyganie hipotez o ciele (E) pomaga łańcuchowi | E − A na T3 łańcucha po 50: przedział < 0 | przedział > 0 | 0,35 |

## E27.5 i E27.6: sięganie do celu (12 robotów; dzieciństwo 100 i 1000; 8 celów po 24 interakcje)

| Nr | Teza | POTWIERDZONA | ODRZUCONA | Szansa |
|---|---|---|---|---|
| R1 | Wiedza o ciele pomaga w nowej umiejętności (L6) | D (dzieciństwo 1000) osiąga więcej celów niż CMA-ES na prawdziwych próbach (Bc) i niż los (przedziały > 0) | D nie lepsze od Bc | 0,85 |
| R2 | Dłuższe dzieciństwo zmniejsza liczbę prób | D: suma interakcji do sukcesu (porażka = 25) przy 1000 mniejsza niż przy 100 (przedział < 0) | przedział > 0 | 0,6 |
| R3 | Eksperymenty pod bieżący zamiar lepsze od eksperymentów pod wiedzę ogólną (E27.6) | D6 osiąga więcej celów niż B6 i niż C6 (oba przedziały > 0), przy obu długościach dzieciństwa razem | D6 nie lepsze od B6 | 0,75 |
| R4 | Osobny eksperyment pod zamiar daje więcej niż samo ponawianie planu | D6 osiąga więcej celów niż D (przedział > 0) | D6 nie lepsze od D (górna granica ≤ 0) | 0,15 |
| R5 | To treść eksperymentów, a nie sam ich wybór | F6 (wyniki przemieszane) i E6 (bez douczania) osiągają mniej celów niż D6 (przedziały < 0) | któreś nie gorsze | 0,8 |
| R6 | Specjalizacja kosztuje wiedzę ogólną | po wszystkich celach błąd T3 modelu D6 większy niż B6 (przedział > 0) | przedział < 0 | 0,5 |

Jednostka: robot; przedziały 95% bootstrap po robotach. Wynik każdej reguły to liczba osiągniętych celów z 8.

# Część 3: testy przyczynowe (`przyczyny.py`)

Zapisane 19 grudnia 2026 ok. 17:45, w trakcie biegu E27.5/6, **przed uruchomieniem testów przyczynowych** (ruszają po E27.5/6). Do tej pory progów nie było; uzupełniam je teraz, bez wglądu w wyniki. Roboty 0–11, model łańcucha z kolejnością z M5 (E27.1) i MLP, dzieciństwo 1000. Jednostka: robot; mediana po robotach i przedział 95% bootstrap.

| Nr | Teza | POTWIERDZONA | ODRZUCONA |
|---|---|---|---|
| Ka | Wiedza nie siedzi w pojedynczym doświadczeniu | usunięcie jednego najbliższego doświadczenia zmienia przewidywanie łańcucha o < 1 mm i MLP o < 2 mm (mediana) | mediana powyżej progu |
| Kb | Model używa treści doświadczeń lokalnie | podmiana skutków 50 doświadczeń (+3 cm) zmienia przewidywania blisko co najmniej 3 razy bardziej niż daleko (oba modele, mediana ilorazu) **i** sięganie do celu w tym obszarze pogarsza się o > 10 mm (mediana) | któryś warunek niespełniony |
| Kc | Model korzysta z par polecenie–skutek, a nie z samego rozkładu skutków | tasowanie skutków daje błąd T0 ≥ 10 razy większy niż bez tasowania (oba modele, mediana) | mniej niż 10 razy |
| Kf | Model ignoruje kanał bez wpływu na czubek (szczęka) | losowa wartość enkodera szczęki zmienia przewidywanie łańcucha o < 1 mm (mediana); MLP raportuję bez progu | ≥ 1 mm |
| Kh | Ta sama wiedza i różne wyniki jednego eksperymentu dają różne decyzje, każda lepsza w swoim świecie | średnia różnica decyzji > 0,02 rad **i** u co najmniej 9 z 12 robotów każdy bliźniak sięga lepiej w swoim świecie niż drugi bliźniak | któryś warunek niespełniony |

**Bez werdyktu (opisowo):** e i g. W kodzie „wyzerowany kontekst” to po prostu model sprzed adaptacji, a „zapamiętany stary kontekst” to model sprzed zmiany. Są więc równe tym wartościom z definicji i nic nie testują ponad E27.2. Wykryłem to przy czytaniu kodu przed biegiem i zostawiam bez zmian w implementacji. W testach b i h decyzję wykonuje prawdziwe ciało przez uprzywilejowaną funkcję `katy`, więc oceniają one decyzję modelu, a nie pełny łańcuch sterowania.
