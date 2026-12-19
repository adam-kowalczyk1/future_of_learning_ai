# E27.3, E27.5, E27.6: wybór eksperymentów i przejście od wiedzy do działania

19 grudnia 2026. Kryteria: [E27_PREREGISTRATION.md](E27_PREREGISTRATION.md), część 2 (zapisane przed biegiem). Liczby: `logs/E27/analiza2.json` (skrypt `analiza2.py`), sprawdzone drugi raz osobnym kodem na surowych plikach `logs/E27/e27_3/`, `logs/E27/e27_5/`. Wszystko w symulacji, przy pomiarze czubka S0 (uprzywilejowanym, zob. [E27_RED_TEAM.md](E27_RED_TEAM.md)).

## Krótko

- **Przy poznawaniu ciała od zera** prawie każda reguła wyboru ruchów pomaga sieci MLP po 100 interakcjach bardziej niż ruchy losowe (najmocniej niezgoda zespołu C: −25 mm na T3). Dla modelu łańcucha różnice są małe (ok. 1,5 mm po 50 interakcjach), bo łańcuch i tak szybko się uczy.
- **Przy sięganiu do celu** wiedza o ciele z dzieciństwa wyraźnie pomaga: plan w modelu z douczaniem (D) osiąga 7,75 z 8 celów, a CMA-ES na samych prawdziwych próbach 0,25 z 8.
- **E27.6: eksperymenty pod bieżący zamiar są lepsze od eksperymentów pod wiedzę ogólną** (D6 − B6 = +2,7 celu). **Ale nie są lepsze od samego ponawiania planu z douczaniem po każdej próbie** (D6 − D = −0,67 celu). Tak przewidziała analiza matematyczna przed pilotażem: najlepszym eksperymentem dla decyzji jest zwykle sama próba.
- **Specjalizacja kosztuje:** po sięganiu model D6 myli się poza dzieciństwem o 30 mm bardziej niż model B6.

## E27.3: wybór eksperymentów przy poznawaniu ciała (12 robotów, 200 interakcji)

Reguły: A losowe ruchy, B największy błąd w okolicy, C niezgoda zespołu MLP, D postęp uczenia (zmiana błędu w okolicy), E rozstrzyganie hipotez o kolejności przegubów (niezgoda kilku łańcuchów), F niezgoda ważona bliskością celów, G plan D-optymalny dla łańcucha **z prawdziwą kolejnością** (kontrola uprzywilejowana).

Średni błąd (mm) po 50 / 100 / 200 interakcjach:

| Reguła | MLP T0 | MLP T3 | łańcuch T0 | łańcuch T3 |
|---|---|---|---|---|
| A losowe | 67,7 / 21,8 / 8,7 | 134,4 / 61,5 / 31,2 | 3,33 / 2,34 / 2,26 | 4,11 / 2,39 / 2,26 |
| B błąd | 71,5 / 30,9 / 15,1 | 130,3 / 69,0 / 27,8 | 2,52 / 2,31 / 2,28 | 2,61 / 2,30 / 2,25 |
| C niezgoda | 93,0 / 26,1 / 14,0 | 121,9 / **36,7** / **15,9** | 2,44 / 2,35 / 2,27 | 2,51 / 2,31 / 2,22 |
| D postęp | 56,1 / 26,2 / 14,3 | 128,6 / 61,1 / 32,8 | 2,49 / 2,32 / 2,25 | 2,58 / 2,31 / 2,23 |
| E hipotezy (8 robotów) | 65,0 / 23,9 / 11,7 | 119,4 / 44,7 / 19,2 | 2,38 / 2,32 / 2,26 | **2,43** / 2,29 / 2,23 |
| F niezgoda + cele | 57,1 / 19,2 / 10,4 | 127,3 / 52,9 / 30,5 | 2,42 / 2,28 / 2,26 | 2,51 / 2,28 / 2,23 |
| G D-optymalny (uprzyw.) | 76,7 / 23,2 / 14,5 | 124,2 / 41,1 / 18,2 | 2,50 / 2,27 / 2,26 | 2,50 / 2,25 / 2,22 |

Różnice parami wobec A (średnia, przedział 95%, p z testu permutacyjnego par):

| Para | MLP T3 po 100 | łańcuch T3 po 50 |
|---|---|---|
| C − A | −24,9 [−31,0; −18,7], p = 0,0004 | −1,59 [−3,05; −0,49] |
| G − A | −20,4 [−26,4; −14,1], p = 0,0003 | −1,60 [−3,11; −0,42] |
| E − A (8 robotów) | −17,2 [−26,3; −6,4], p = 0,034 | −2,05 [−4,00; −0,56] |
| F − A | −8,6 [−13,0; −4,3], p = 0,005 | −1,60 [−3,05; −0,45] |
| D − A | −0,5 [−12,0; 11,5], p = 0,94 | −1,53 [−2,93; −0,40] |
| B − A | +7,4 [−1,4; 16,5], p = 0,15 | −1,50 [−2,96; −0,37] |

### Werdykty

| Nr | Teza | Werdykt | Dlaczego |
|---|---|---|---|
| Q1 | Któraś reguła uczy szybciej niż ruchy losowe | **POTWIERDZONE** | G, C i F mają przedziały < 0 na MLP T3 po 100. Najmniejsze p = 0,0003, a po poprawce Holma na 6 porównań 0,0018 |
| Q2 | Niezgoda zespołu (C) lepsza od losu dla wiedzy ogólnej | **POTWIERDZONE** | C − A na (T0 + T3)/2 po 100: −10,3 [−15,7; −5,2] |
| Q3 | Plan D-optymalny (G) najlepszy dla łańcucha | **NIEROZSTRZYGNIĘTE** | G jest lepszy od A, ale nie najlepszy: po 50 interakcjach E ma 2,43 mm, a G 2,50 mm. Wszystkie reguły poza A są w granicach 0,2 mm od siebie |
| Q4 | Rozstrzyganie hipotez o ciele (E) pomaga łańcuchowi | **POTWIERDZONE, ze słabym punktem** | E − A = −2,05 [−4,00; −0,56]. Ale tylko 8 z 12 robotów: u 4 robotów reguła E się nie skończyła (niżej). Przewaga wszystkich reguł nad A po 50 pochodzi głównie z dwóch robotów, u których losowe ruchy dały zły łańcuch (7,4 i 10,0 mm). |

### Reguła E utknęła u 4 robotów

U robotów 2, 4, 6 i 7 reguła E nie skończyła 200 interakcji w ponad 3 godziny (inne roboty: 9–60 min). [HYPOTHESIS] E wybiera ruchy, przy których łańcuchy najbardziej się nie zgadzają. Takie ruchy leżą często poza strefą bezpieczną, więc warstwa bezpieczeństwa ich odmawia i robot nie dostaje nowych danych. Model nie uczy się, czego mu odmówiono, więc przy następnym wyborze trafia w ten sam obszar. Nie sprawdzałem tego, bo budżet się skończył. Wynik E z 8 robotów może być więc **zawyżony przez dobór**, bo odpadły roboty, na których E działało najgorzej.

## E27.5 i E27.6: sięganie do celu

12 robotów, dzieciństwo 100 albo 1000 ruchów, 8 celów (4 w obszarze dzieciństwa, 4 poza nim), na każdy cel do 24 interakcji. Sukces to czubek bliżej niż 10 mm od celu. Liczba osiągniętych celów z 8, średnio z 12 robotów:

| Reguła | Co robi | dzieciństwo 100 | dzieciństwo 1000 |
|---|---|---|---|
| A | losowe polecenia | 0,00 | 0,00 |
| Bc | CMA-ES na prawdziwych próbach, bez modelu | 0,08 | 0,25 |
| C | plan w modelu zamrożonym | 3,58 | 5,83 |
| D | plan w modelu, douczanie po każdej próbie | **7,42** | **7,75** |
| Fj | lokalny Jakobian (Broyden) od najbliższego punktu | 5,92 | 7,00 |
| G | prawdziwa kinematyka (uprzywilejowana) | 7,92 | 8,00 |
| B6 | eksperymenty pod wiedzę ogólną, potem plan | 3,42 | 5,08 |
| C6 | eksperymenty według niezgody zespołu, potem plan | 3,33 | 5,83 |
| **D6** | **eksperymenty pod bieżący zamiar** (niepewność skutku planu), potem plan | 6,50 | 7,33 |
| E6 | jak D6, ale bez douczania po eksperymencie | 2,25 | 5,33 |
| F6 | jak D6, ale z przemieszanymi wynikami eksperymentów | 0,58 | 1,25 |

Średnia liczba interakcji (porażka liczona jako 25 na cel): D 77 → 51 po dłuższym dzieciństwie, D6 114 → 77, G 21.

### Werdykty

| Nr | Teza | Wynik | Werdykt |
|---|---|---|---|
| R1 | Wiedza o ciele pomaga w nowej umiejętności | D − Bc (1000) = +7,5 [6,9; 7,9]; D − A = +7,75 | **POTWIERDZONE** |
| R2 | Dłuższe dzieciństwo zmniejsza liczbę prób | interakcje D: 1000 − 100 = −26 [−36; −17] | **POTWIERDZONE** |
| R3 | Eksperymenty pod zamiar lepsze niż pod wiedzę ogólną | D6 − B6 = +2,67 [2,0; 3,4]; D6 − C6 = +2,33 [1,7; 3,0] | **POTWIERDZONE** |
| R4 | Osobny eksperyment pod zamiar lepszy niż ponawianie planu | D6 − D = −0,67 [−1,12; −0,29]; D6 gorsze w 12 z 24 par, lepsze w 1 | **ODRZUCONE** |
| R5 | Liczy się treść eksperymentów | F6 − D6 = −6,0 [−6,5; −5,5]; E6 − D6 = −3,1 [−3,8; −2,5] | **POTWIERDZONE** |
| R6 | Specjalizacja kosztuje wiedzę ogólną | błąd T3 po celach: D6 − B6 = +30,3 mm [24,8; 35,8] | **POTWIERDZONE** |

Dodatkowo, bez progów: model zamrożony jest gorszy od douczanego (C − D = −1,9 celu), a lokalny Jakobian jest nieco gorszy od D (−0,75).

## Co z tego wynika dla hipotezy z E27.6

Hipoteza z polecenia: kompetencja rośnie szybciej, gdy problemy z realizacją zamiaru kierują kolejnymi eksperymentami poznawczymi.

1. **W porównaniu z eksperymentami „pod wiedzę ogólną” to się potwierdza** (R3): przy tej samej liczbie interakcji eksperymenty skierowane na niepewność skutku bieżącego planu dają o 2–3 cele więcej.
2. **W porównaniu z samym działaniem z douczaniem się nie potwierdza** (R4). Próba planu jest zarazem najlepszym eksperymentem dla tej decyzji (optymalność c, Elfving 1952; [notatki/e27_6_matematyka.md](notatki/e27_6_matematyka.md)). Osobny eksperyment zużywa interakcję, a uczy o tym samym. Przewidziałem to przed pilotażem; szansa R4 wynosiła 0,15.
3. **Przewaga pochodzi z treści eksperymentów, a nie z samego wyboru** (R5): przemieszane wyniki (F6) prawie całkowicie niszczą umiejętność, a brak douczania (E6) daje mniej niż połowę.
4. **Specjalizacja ma koszt** (R6): model douczany pod cele gorzej przewiduje ruchy poza dzieciństwem. Model z B6 poprawia się ogólnie (T3 79 → 39 mm), a model z D6 słabiej (79 → 68 mm).
5. **Warunki, w których osobny eksperyment mógłby się opłacić** (próba droga albo niebezpieczna, cel nieosiągalny) w tym zadaniu nie wystąpiły: próba kosztuje tyle samo co eksperyment, a cele wybrano jako osiągalne. Tego nie sprawdzałem.

## Porównanie z AOE (arXiv 2612.28265)

AOE pokazuje poprawę z 69,2% do 84,6% po jednej rundzie, ale tam eksperymenty i poprawki proponuje model językowy, a struktura symulatora jest podana. Tutaj uczeń sam wybiera eksperymenty we własnym, wyuczonym modelu. Wspólna idea, czyli błąd modelu liczy się tam, gdzie wpływa na decyzję, **działa także bez modelu językowego** (R3). Ale u nas najprostsza jej wersja („wykonaj plan i doucz się na wyniku”) wystarcza i jest lepsza niż osobne eksperymenty. Czy w AOE osobne eksperymenty dają więcej niż samo ponawianie, nie wiem: nie czytałem tej części pracy dokładnie [NOT VERIFIED].

## Ograniczenia

- Pomiar czubka S0 (uprzywilejowany), jedna rodzina ciał, cele wybrane jako osiągalne.
- Reguła G i model oceniający w E27.3 znają prawdziwą kolejność przegubów.
- Wyniki E w E27.3 z 8 robotów zamiast 12.
- Wyniki z pilotażu na robocie 900 nie wchodzą do werdyktów.
