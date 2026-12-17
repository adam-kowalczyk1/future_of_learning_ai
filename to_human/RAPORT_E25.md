# Czy badamy umiejętność, czy tylko pchanie klocka? (E25, audyt i pilot)

17 grudnia 2026. Tylko symulacja, jeden Mac, 0 USD. Nic nie było trenowane. Pełne E22 i E24 nie ruszyły.

## Odpowiedź

**Na razie badamy tylko pchanie.** Robot radzi sobie z nowymi przedmiotami i celami, dopóki zadanie da się załatwić serią pchnięć po stole. Żadnej jakościowo innej czynności nie umie wykonać celowo.

Co więcej, w większości prostych przesunięć **niemal to samo osiąga wzór bez nauki** („przedmiot jedzie tam, gdzie go pcham”). Przenosi się głównie to, co sami zaprogramowaliśmy: ruch pchania i poprawianie po każdym ruchu.

## Dziewięć czynności

A: potrafi. B: ma możliwości, brakuje wiedzy. C: budowa robota na to nie pozwala.

| Czynność | Klasa | Sukces całego robota, z kamery | Dlaczego |
|---|---|---|---|
| 1. Przesunięcie walca | **A** | stojący 100%, leżący 97% | to zwykłe pchanie |
| 2. Popchnięcie piłki | **A** | 98% | piłka w symulacji szybko staje; szybko toczącej się nie sprawdzaliśmy |
| 3. Przesunięcie butelki | **między B i C** | 0% | przewraca ją przy pierwszym ruchu. Z prawdziwą fizyką ten sam planista ma 50%, więc brakuje i wiedzy, i lepszego ruchu |
| 4. Przewrócenie | **C** | nie da się zlecić | ręka robi to przypadkiem (71% losowych pchnięć wysokiego klocka), ale robot nie widzi przechyłu i nie można mu podać takiego celu |
| 5. Przyciągnięcie do siebie | **A** | 96% | pcha od tyłu, w swoją stronę. Nie chwyta i nie ciągnie |
| 6. Podniesienie | **C** | nie da się zlecić | szczęki są zawsze zamknięte, wysokość stała. Po 500 losowych pchnięciach klocek ani razu nie został w górze |
| 7. Obrócenie pokrętła | **formalnie A, ale bez wartości dowodowej** | 86% | losowe ruchy dają 71%, a wzór bez nauki 94%. Pokrętła na ścianie, które trzeba chwycić, nie obróci (C) |
| 8. Otworzenie szuflady | **między B i C** | nie mierzono z kamery | z gotowymi współrzędnymi 27%, losowo 23%. Z prawdziwą fizyką 46%. Robot zahacza rączkę przypadkiem |
| 9. Ułożenie klocków | **C** | nie da się zlecić | brak podnoszenia, a robot widzi tylko jeden przedmiot |

## Ile daje nauka

Porównanie robota z gotowymi współrzędnymi i wzoru bez nauki, 24 życia, po 4 próby:

| Zadanie | Robot | Wzór | Różnica [przedział 95%] |
|---|---|---|---|
| znany klocek, przesunięcie | 99% | 99% | 0 p.p. [−3; 3] |
| walec stojący | 98% | 95% | +3 [−1; 7] |
| piłka | 99% | 95% | +4 [0; 9] |
| walec leżący | 99% | 92% | +7 [2; 14] |
| do siebie | 96% | 82% | +14 [5; 22] |
| znany klocek, obrót | 70% | 50% | +20 [7; 31] |
| szuflada | 27% | 7% | +20 [10; 29], ale nie lepiej niż losowo: +4 [−8; 15] |
| pokrętło | 79% | 94% | **−15 [−25; −4]** |
| butelka | 1% | 0% | +1 [0; 3] |

- **Nauka pomaga, gdy liczy się kąt albo dokładny tor.** Przy zwykłym przesunięciu o 6–8 cm z tolerancją 15 mm prawie nie ma znaczenia.
- **Przy pokrętle nauka szkodzi.** Prawdopodobny powód: robot spodziewa się, że klocek odjedzie, a on tylko się obraca. Tego nie sprawdzaliśmy osobno.

## Skąd biorą się granice

| Część | Co jest dziś | Czego przez to nie ma |
|---|---|---|
| **Obserwacja** | położenie x, y, kąt i obrys jednego przedmiotu, po zakończeniu ruchu. Wysokość i kształt pudełka zakłada program | wysokości, przechyłu, prędkości, dotyku, drugiego przedmiotu, ruchomych części |
| **Działanie** | jedno pchnięcie, 3 liczby: kierunek, punkt styku, długość. Szczęka pionowa i zamknięta, wysokość 1,5 cm, stała prędkość, po każdym ruchu powrót | podnoszenia, chwytu, ciągnięcia, dotykania na innej wysokości. Ramię ma 6 stawów, a robot wybiera tylko 3 liczby |
| **Model** | 8 liczb o pchnięciu → przesunięcie i obrót na stole. Kształt przedmiotu nie jest wejściem | przechyłu, uniesienia, skutków dla drugiego przedmiotu |
| **Planista i cel** | pchnięcia z tej samej puli, cel jako położenie i kąt na stole | celów „wyżej”, „na czymś”, „przewrócone”, „otwarte” |

Dwie rzeczy przenoszą się naprawdę: model pchania na inne przedmioty i planowanie do nowego celu. To generalizacja w obrębie jednej umiejętności.

## Ogólny ruch zamiast pchnięcia

Sprawdziliśmy, czy ramię w ogóle ma te czynności w zasięgu, gdy zamiast pchnięcia wybiera **tor chwytaka przez 6 punktów** (położenie, pochylenie, obrót, rozwarcie szczęk).

Jeden planista i jeden koszt dla wszystkich czynności. Cel to tylko miejsca, w których mają się znaleźć punkty przedmiotu. Planista dostał **prawdziwą fizykę, więc to górna granica, a nie wynik robota**.

| Czynność | Znaleziony ruch | Błąd na końcu w kolejnych układach [mm] |
|---|---|---|
| walec | 4 z 4 | 0,2 · 0,2 · 0,1 · 1,1 |
| piłka | 4 z 4 | 0,4 · 0,6 · 0,5 · 0,5 |
| butelka | 4 z 4 | 0,6 · 1,2 · 0,1 · 0,1 |
| przewrócenie | 4 z 4 | 0,1 · 0,1 · 1,1 · 0,4 |
| do siebie | 4 z 4 | 0,7 · 0,4 · 0,6 · 0,2 |
| podniesienie | 0 z 4 | 44,2 · 43,9 · 44,4 · 46,3 |
| pokrętło | 4 z 4 | 0,0 · 0,1 · 0,1 · 0,0 |
| szuflada | 4 z 4 | 0,3 · 0,4 · 0,4 · 0,1 |
| ułożenie dwóch klocków | 0 z 4 | 10,6 · 23,3 · 3,9 · 26,4 |

W układaniu klocek dwa razy trafił na właściwą wysokość i miejsce, ale chwytak odepchnął dolny klocek i trzymał górny w powietrzu. Nie liczymy tego jako wieży. Cel musi więc opisywać wszystkie przedmioty, a nie tylko jeden.

Planista znalazł ruch we wszystkich układach dla 7 z 9 czynności. Sukces to średni błąd poniżej 15 mm. Podniesienie jest fizycznie możliwe: ręcznie zadany chwyt podniósł klocek w 47 ze 168 ustawień. Przy samym podnoszeniu planista go jednak nie znalazł, choć sprawdzał około 18 tysięcy ruchów na układ. Sama ogólna przestrzeń ruchu więc nie wystarczy.

**Druga ważna liczba: na 10 000 ruchów na oślep klocek został uniesiony 2 razy.** Poruszony był w 46% ruchów, a wysoki przedmiot przewrócony w 79%. Przy 1000 losowych interakcji robot najpewniej ani razu nie zobaczy uniesienia. Musi więc sam szukać ciekawych ruchów, zamiast machać losowo.

## Propozycja

Szczegóły: [E25_PROJEKT.md](E25_PROJEKT.md). W skrócie:

1. **Ruch:** tor chwytaka zamiast pchnięcia. Pchnięcie jest jego szczególnym przypadkiem.
2. **Obraz świata:** punkty sceny w 3D zamiast „położenia klocka”.
3. **Jeden model:** co dzieje się z punktem, gdy obok przesuwa się chwytak albo inny punkt.
4. **Cel:** gdzie mają się znaleźć punkty. Tak samo dla podniesienia, szuflady i układania.
5. **Nauka:** robot wybiera ruchy, których skutku nie jest pewien, i zapamiętuje te, które coś zmieniły.

**Test, który może ten pomysł obalić:** usuwamy z nauki wszystkie uniesienia i sprawdzamy, czy zamrożony model przewidzi je lepiej niż reguła „dotknięty punkt jedzie z chwytakiem”. Jeśli nie, nadal mamy zbiór osobnych sztuczek, a nie wspólną wiedzę.

## Zastrzeżenia

- To pilot i rozpoznanie. Nie ma tu werdyktu „potwierdzone”.
- Użyliśmy 24 robotów z E23, ale światy i cele są nowe. Przed każdym zadaniem robot robi 5 pchnięć rozpoznawczych; jego wagi się nie zmieniają.
- Stół jest płaski, a z przedmiotem zderzają się tylko szczęki, nie całe ramię.
- Szuflada i pokrętło leżą na stole, w zasięgu palca. Prawdziwe są trudniejsze.
- Sędzia szuflady nie sprawdzał, czy nadal siedzi ona w szafce. Powtórzyliśmy wszystkie próby: z 66 otwarć 52 było prawidłowych (robot 20 z 96, losowo 15 z 96, prawdziwa fizyka 10 z 24). Reszta to szuflada wyrwana albo przekrzywiona.
- „Znany klocek, obrót” ma 69,8%, czyli tuż pod progiem klasy A (70%). Według zapisanych reguł wpada do B.
- Pierwszy bieg układania był nieważny: klocki przenikały się z powodu błędu w naszym świecie. Poprawiliśmy go, dodaliśmy test i powtórzyliśmy ten punkt.
- Po pierwszych próbach zwiększyliśmy planiście liczbę sprawdzanych ruchów, tak samo dla wszystkich czynności.

Kryteria: [PREREG.md](../PREREG.md), iteracja 126. Dane: `logs/E25/analiza.json`.
