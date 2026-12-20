# E28, etap 2: obraz RGB, reguła kolejności 3. stopnia i kontrole pomiaru

20.12.2026, gałąź `pomiary-lokalne`. Prerejestracja: `E28_PREREGISTRATION.md`, dopiski 2, 2b, 2c i 3. Każdy dopisek był w commicie przed wynikami, których dotyczy. Każda liczba poniżej pochodzi z pliku w `logs/`. Koszt: 0 USD, sam Mac, najwyżej 3–4 procesy obliczeniowe naraz.

## 1. Krótko

| Część | Wynik |
|---|---|
| **H2c3**, reguła kolejności z nawiasu Liego, wielomian 3. stopnia, 24 świeże roboty (300–311 na obu platformach) | wszystkie 5 werdyktów **POTWIERDZONE**: 12/12 na każdej platformie bez szumu, przy szumie 1 mm (a nawet 5 mm), przy nieznanych skalach kanałów i przy N = 300; kontrola pomieszana 0/12 |
| **E28-A** (kontrolowalność i przynależność z obrazu, H6) | **pomiar nie zadziałał** po 4 pilotażach. Według reguły stopu H6a–H6d mają werdykt NIEROZSTRZYGNIĘTE („pomiar nie działa”). Biegu głównego nie było. Niżej tylko opis |
| **E28-B** (przewidzieć, gdzie będzie punkt ciała po ruchu, z obrazu) | moja implementacja łańcucha W5 nie przeszła sprawdzenia na danych syntetycznych, więc E1–E3 i E5 są NIEROZSTRZYGNIĘTE. MLP z obrazu (W1), kontrole i nowa reguła zagnieżdżenia (E2z): **sekcja 4** |

## 2. H2c3: reguła kolejności 3. stopnia na świeżych robotach

Uprzywilejowany pomiar XYZ czubka, jak E27.1. Wyniki: `logs/NEURON/h2c3/analiza.json`.

| Warunek | SO-ARM100 | SO-101 | Werdykt |
|---|---|---|---|
| a: N = 1000, bez szumu | 12/12 | 12/12 | POTWIERDZONE |
| b: szum XYZ 1 mm na oś | 12/12 | 12/12 | POTWIERDZONE |
| c: nieznane skale kanałów (×0,25–4, losowy znak, przesunięcie ±0,5) | 12/12 | 12/12 | POTWIERDZONE |
| d: N = 300 | 12/12 | 12/12 | POTWIERDZONE |
| k: kontrola, pomieszane XYZ | 0/12 | 0/12 | POTWIERDZONE (kontrola działa) |

Opisowo:
- szum 0,5, 2 i 5 mm: 12/12 wszędzie;
- razem (skale + 1 mm + N = 300): 12/12 na obu platformach;
- krzywa od liczby doświadczeń (SO-ARM100 / SO-101):

  | N | 50 | 100 | 200 | 300 | 500 | 1000 |
  |---|---|---|---|---|---|---|
  | trafienia | 1 / 2 | 9 / 8 | 12 / 12 | 12 / 12 | 12 / 12 | 12 / 12 |

  Wielomian 3. stopnia ma 84 współczynniki, więc poniżej ok. 100 doświadczeń reguła nie ma z czego liczyć.

**Co to znaczy.** Reguła wyznacza kolejność przegubów z samego wielomianu dopasowanego do ruchów czubka, bez dopasowywania łańcucha. Działa na świeżych robotach obu typów, przy kilku mm szumu i przy nieznanych jednostkach kanałów. Niezależność od skal wynika z rachunku (dopisek 2) i pomiar ją potwierdził. To jest właściwa nowa rzecz z iteracji 1 badań nad neuronem: algorytm na wektorach 3D, a nie nowa reprezentacja.

**Ograniczenia:**
- potrzebny jest pomiar XYZ punktu na ciele (tu uprzywilejowany);
- na torach z obrazu (2D) tej reguły nie da się użyć wprost (sekcja 4, E5).

## 3. E28-A: najpierw sprawdzenie, czy pomiar działa

Wymaganie: „najpierw potwierdź poprawność pomiaru”. Przed interpretacją każdy robot przechodzi cztery kontrole (dopisek 2):
- **W-A1:** maski oceny mają sensowny rozmiar;
- **W-A2:** zjawisko jest w obrazie ucznia, a statyczne tło stoi;
- **W-A3:** stan przejściowy różni się od końcowego co najmniej o 3 szumy enkodera, więc σ da się zmierzyć;
- **W-A4:** kod statystyk na sztucznych obrazach daje R² ≥ 0,5 w poruszanym kwadracie i 0 poza nim.

| Pilotaż | Zmiana przed nim | W-A1 | W-A2 | W-A3 | Co nie działało |
|---|---|---|---|---|---|
| 2 (198, 199) | kamera z boku, 480×640, DIS bez wygładzania (dopisek 1) | nie | tak | nie | ramię ok. 5 tys. px; rozjazd stanu tylko 1,2 szumu |
| 3 (198, 199) | kamera bliżej, klatka przejściowa po 1/30 s (dopisek 2b) | tak | nie | 198: nie (2,5) | tło 3,8–6,5%: błąd mojej definicji tła; serwo SO-101 prawie u celu po 33 ms |
| 4 (198, 199) | definicja tła poprawiona, kamera 100 kl./s (dopisek 2c) | tak | **199: nie (1,02% przy progu 1%)** | tak (8,8 i 10,4) | — |

Wcześniej, przed pilotażem 2, sztuczne obrazy (W-A4) wykryły błąd w kodzie R²: stojące łaty dostawały R² = 1 z powodu szumu numerycznego. Poprawione.

Reguła stopu z dopisku 2c, zapisana przed pilotażem 4: „jeśli którykolwiek robot nie przejdzie W-A1–W-A3, bez biegu głównego”. Robot 199 przekroczył próg tła o 0,02 punktu procentowego, więc **biegu głównego E28-A nie było**:
- H6a, H6a-k1, H6a-k2, H6b, H6c i H6d: **NIEROZSTRZYGNIĘTE (pomiar nie działa)**. To nie jest porażka mechanizmu;
- plik: `logs/E28/analiza_e28a_stop.json`.

**Opisowo, z pilotażu 4** (robot 198 przeszedł wszystkie kontrole; robot 199 przeszedł W-A1 i W-A3). To dwa roboty, czyli sprawdzenie działania, a nie tendencja.

| Mapa ucznia | IoU z ramieniem | cień ramienia w mapie | odbicie w mapie | wiatraczek w mapie | klocek trzymany w mapie | niezależny klocek poza mapą |
|---|---|---|---|---|---|---|
| K z fazy Gabora (198 / 199) | 0,006 / 0,000 | 0% / 1% | 17% / 48% | 71% / 45% | 0% / 0% | 99% / 99% |
| K z przepływu (198 / 199) | 0,17 / 0,12 | 76% / 71% | 51% / 56% | 53% / 24% | 11% / 18% | 86% / 97% |
| K z pomieszanymi komendami | 0 / 0 | 0 | 0 | 0 | 0 | 100% |
| B (przynależność) | 0 / 0 | 0 | 0 | 9% / 0% | 0 | 100% |

Co widać:
1. **Mapa z fazy nie znajduje samego ramienia** (IoU ≤ 0,03 we wszystkich 4 pilotażach), za to łapie odbicie i wiatraczek. Te poruszają się w obrazie o mało pikseli, a ramię o dużo. Faza filtru o długości fali λ przestaje być liniowa w przesunięciu, gdy przesunięcie przekracza ok. λ/2 (2–8 px). Tak więc neuron fazowy w tej postaci „widzi” tylko ruchy rzędu ułamka długości fali (to wyjaśnienie [INFERRED], nie mierzyłem go osobno). To zgadza się z wnioskiem z H0 i H1: dostaje się to samo co z bazy sinusoidalnej, wraz z jej granicą liniowości.
2. Klasyczny przepływ obejmuje więcej ramienia, ale też głównie cień (71–76%). Kontrolowalność bez przynależności nie oddziela cienia, czego się spodziewałem.
3. Mapa B jest prawie pusta, bo filtr „σ > 0” odrzuca niemal wszystko. Na dwóch robotach nie da się powiedzieć, czy to granica mechanizmu, czy pomiaru.

**Punkty wybrane przez ucznia** (wymóg 3; 400 narożników na jego pierwszym obrazie; kategorie z masek, tylko do oceny):

| | tło | ramię | cień ramienia | odbicie | klocek trzymany | wiatraczek | niezależny klocek |
|---|---|---|---|---|---|---|---|
| wszystkie (198 / 199) | 160 / 155 | 128 / 114 | 37 / 41 | 56 / 71 | 13 / 11 | 6 / 8 | 0 / 0 |
| w jego mapie K | 28 / 26 | 1 / 0 | 1 / 1 | 20 / 48 | 0 / 0 | 5 / 7 | 0 / 0 |

Obrazy: `logs/E28/e28a/pilot4/s198_komenda.png`, `s199_enkoder.png`. Na każdym jest obraz ucznia, jego mapy K, B, K z przepływu i prawdziwe kategorie.

## 4. E28-B: przewidzieć, gdzie będzie punkt ciała po ruchu, z obrazu RGB

**Świat:** SO-101, cienie włączone, kamera z boku (dopisek 1) z nieznanym uczniowi przesunięciem ±3 cm i obrotem ±4°.

**Uczeń:**
- dostaje tylko RGB, zaszumione enkodery, własne komendy i czas;
- **sam wybiera punkty:** do 300 narożników Shi–Tomasi na swoim obrazie co 5 interakcji. Bez masek, głębi, geometrii i kalibracji (wymóg 2);
- śledzi je własnym przepływem DIS co 1/30 s.

**Egzamin:** punkt zapytania na ramieniu (losuje go oceniający), prawda z kotwicy 3D przypiętej do członu. 300 przypadków na zestaw na robota. Roboty 200–211; N = 300 i 1000.

**Czego nie było w biegu głównym i dlaczego** (dopisek 3, przed biegiem):
- W pilotażu łańcuch z obrazu (W5) był niewiele lepszy od „punkt stoi”, nawet z prawdziwą kolejnością (W4).
- Na sztucznych torach z prawdziwego łańcucha tej samej klasy moja implementacja nie odzyskuje łańcucha, gdy nie zna członu każdego punktu (najlepsza mediana straty ok. 5,3 wobec 0,27 przy znanym członie).
- To błąd implementacji ucznia. Dlatego **E1, E2, E3: NIEROZSTRZYGNIĘTE (implementacja)**, a nie ODRZUCONE.
- **E5: NIEROZSTRZYGNIĘTE**, bo reguła nawiasu Liego wymaga wektorów 3D, a tory obrazu są 2D.

**Wyniki** (mediana po 12 robotach ze średnich błędów, piksele w obrazie 480×640; `logs/E28/analiza_e28b.json`):

| Uczeń | N | T0 (jak w dzieciństwie) | T1 (stany nigdy niewidziane) | T2 (4–6 kanałów naraz) | T3 (poza zakresem) |
|---|---|---|---|---|---|
| W0: punkt stoi | — | 62,3 | 56,8 | 57,5 | 63,3 |
| W1: MLP (u, e₀, e₁) → Δu | 300 | 38,0 | 35,9 | 36,6 | 49,7 |
| W1 | 1000 | **33,9** | **33,7** | **33,0** | **43,7** |
| kontrola: tylko obraz (piksel + wygląd łaty, bez enkoderów) | 1000 | 59,1 | 52,7 | 55,7 | 61,5 |
| kontrola: przetasowane enkodery | 1000 | 67,0 | 64,7 | 63,4 | 73,0 |

| Nr | Teza | Wynik | Werdykt |
|---|---|---|---|
| E4 | MLP z obrazu nie ekstrapoluje (W1 T3 > 3 × T0) | T3/T0 = 1,26 (mediana stosunków; próg ODRZUCONE < 1,5) | **ODRZUCONE** |
| E2z (nowa, dopisek 3) | reguła zagnieżdżenia daje dokładną kolejność 6 kanałów z obrazu, N = 1000 | **12/12** (N = 300: 11/12) | **POTWIERDZONE** |

Co to znaczy:
1. **Reguła zagnieżdżenia działa z samego obrazu.** Uczeń liczy, jaką część swoich punktów porusza każdy kanał. Przegub bliżej podstawy niesie więcej ciała. Kolejność wszystkich 6 przegubów, łącznie z chwytakiem, wyszła dokładnie u 12 z 12 świeżych robotów. Uczeń nie dostał XYZ, masek, geometrii, kalibracji ani numeracji kanałów. Policzenie tego trwa sekundy. Z metod sprawdzonych w tym projekcie to najtańsza droga do budowy ciała z obrazu.
2. **E4 odrzucone, ale nie dlatego, że MLP jest dobry.** W1 przy N = 1000 myli się o 34 px już na T0, a punkt, który stoi, o 62 px. Stosunek T3/T0 jest mały, bo mianownik jest duży. W E27, z XYZ, MLP miał 3 mm na T0 i 67–72 mm na T3. Z obrazu W1 jest słaby wszędzie, więc nie ma się czego „zepsuć” poza zakresem. Moje przewidywanie (0,8 dla E4) było błędne.
3. **Niewykonane wcześniej kombinacje ruchów** (wymóg 6): W1 na T1 (33,7) i T2 (33,0) nie jest gorszy niż na T0 (33,9). Dzieciństwo na pewno ich nie zawierało: 0 poleceń w dziurze i najwyżej 2 kanały naraz, sprawdzone w plikach. Poza zakresem (T3) błąd rośnie o 29%.
4. **Kontrole działają:**
   - bez enkoderów (sam obraz) uczeń jest na poziomie „punkt stoi” (59 wobec 62 px na T0);
   - z przetasowanymi enkoderami jest gorszy niż „punkt stoi” (67 px).

   Cała przewaga W1 bierze się więc z powiązania własnych komend i enkoderów z ruchem w obrazie, a nie z samego wyglądu.

**Punkty wybrane przez ucznia** (wymóg 3): co 10. odcinek, 12 robotów, 40 245 punktów; kategorie wyłącznie do oceny.

| ramię | przedmioty (klocki, pudełko) | cień | tło | odbicie |
|---|---|---|---|---|
| 11 531 (28,7%) | 8 252 (20,5%) | 5 584 (13,9%) | 14 878 (37,0%) | — (w E28-B nie ma lustra; odbicie liczone w E28-A, sekcja 3) |

Uczeń wybiera narożniki wszędzie, gdzie jest struktura obrazu, a nie tylko na sobie. Około 14% jego punktów leży na cieniach, które ruszają się razem z nim. Na obrazach dzieciństwa są zaznaczone na zielono jako „poruszone”, tak jak ramię.

**Do obejrzenia** (wymóg 4):
- `logs/E28/e28b/s{200..211}_n{300,1000}.png`:
  - prawdziwe obrazy ucznia z dzieciństwa po 0, 10, 59, 100 i 199 odcinkach, z jego punktami (zielone: poruszone, białe: stojące);
  - egzamin: biały start, zielona prawda, niebieskie przewidywanie W1;
- `s*_przewidywania.npz`: wszystkie przewidywania i prawdy;
- pliki `dane_s*.npz` (tory, wygląd, enkodery, obrazy) i `egzamin_s*.pkl` zostają lokalnie, poza gitem;
- podgląd na żywo: `experiments/E28/podglad.py`.

## 5. Czego uczeń nie może rozpoznać z tego, co widzi (wymóg 8)

Tych przypadków nie liczę jako porażki. Wskazuję je, bo z dostępnych obserwacji są nierozróżnialne:

| Zjawisko | Dlaczego nierozróżnialne |
|---|---|
| **klocek trzymany sztywno** | kinematycznie jest częścią ostatniego członu: każdą statystyką ruchu jest ciałem |
| **wiatraczek sterowany prawdziwym kątem łokcia** (wariant A2) | ruch jest deterministyczną funkcją stanu ciała, a uczeń nie ma czujnika, który odróżniłby „część mnie” od „czegoś przyczepionego mechanicznie” |
| **odbicie w lustrze** | sterowalne, idzie za stanem, nie zależy od lampy. Odróżnić go może dopiero spójność z jednym łańcuchem w 3D (lustrzane odbicie łańcucha), a działającego W5 nie mam |
| **cień przy stałym oświetleniu** (E28-B) | rusza się razem z ciałem. Odróżnić go może tylko zmiana lampy (zdarzenie świata, jak w E28-A) albo niesztywność (model łańcucha, którego nie mam) |
| **skala sceny** | jedna kamera bez kalibracji: przewidywania mogą być tylko w pikselach, rozmiar ramienia w metrach jest nieobserwowalny |
| **człon punktu, którego kanał nie ruszał się w danym odcinku** | z 5 interakcji nie wynika, czy punkt niesie przegub, którego uczeń w tym czasie nie użył. Na tym utknęło dopasowanie W5 na danych syntetycznych |

## 6. Koszt, błędy, co dalej

**Koszt:**
- ok. 2 h obliczeń ściennych (09:09–11:01) z budżetu 7 h, 0 USD;
- najwyżej 3–4 procesy obliczeniowe naraz;
- bieg główny E28-B: 3 roboty naraz, ok. 54 min.

**Błędy i wyniki negatywne, zachowane:**
- Kod R² dawał R² = 1 stojącym łatom (wykryte przez kontrolę syntetyczną).
- Definicja tła w W-A2 była błędna.
- Pierwsze ustawienia E28-A nie pozwalały zmierzyć σ.
- W5 nie działa nawet na danych syntetycznych.
- E4 odrzucone wbrew mojemu przewidywaniu.
- Dwa razy wpisałem w dopisek godzinę z głowy zamiast z zegara (09:50 → 09:10, 09:30 → 09:14). Obie poprawione przed kolejnymi commitami; kolejność commitów i wyników bez zmian.
- Do gita trafiło 55 MB surowych danych pilotażu, a pliki biegu głównego zostają lokalnie.

**Co dalej (propozycje):**
1. **W5 od nowa:** człon punktu z reguły zagnieżdżenia (działa 12/12), dłuższe odcinki, żeby każdy kanał zdążył się ruszyć, wiele startów LBFGS. Najpierw sprawdzenie na danych syntetycznych, potem świeże roboty.
2. **E28-A z mapą K z przepływu i z dłuższymi odcinkami σ.** Pomiar trzeba sprawdzić od nowa, bo próg tła ma tylko 0,02 punktu procentowego zapasu.
3. **Reguła zagnieżdżenia przy zmianie ciała** (np. odwrócony kanał, nowy przegub) jako tani detektor zmiany budowy.
