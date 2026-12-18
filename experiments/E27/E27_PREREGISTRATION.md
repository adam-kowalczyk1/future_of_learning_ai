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
