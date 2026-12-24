# E32: czy robot może nie gubić z oczu punktu, którym steruje?

Projekt z 24.12.2026. **Nic nie zostało uruchomione w symulatorze.** Kryteria poniżej to szkic. Zamrożę je w prerejestracji po pilotażu, przed pierwszym wynikiem na nowych robotach.

## Krótko

- **Diagnoza się zmieniła.** Raport E31 polecał skracać ruchy, bo długie psują śledzenie. Zapisy pokazują coś innego: najczęściej punkt znika, bo zasłania go ramię. Dopóki go widać, model myli się zwykle o ok. 2 px.
- **Samo skracanie ruchów raczej nie pomoże.** Na 100 px drogi punkt ginie podobnie często przy ruchach średnich i długich.
- **Pomysł:** robot patrzy także w trakcie ruchu. Gdy śledzenie staje się niepewne, od razu wraca do ostatniego miejsca, w którym punkt było widać, w ramach tego samego ruchu. Następny ruch planuje w inną stronę.
- **Najpierw tani test sufitu bez sieci neuronowej.** Jeśli to zachowanie nie pomaga nawet z bezbłędnym okiem, egzamin się nie odbywa.
- **Koszt:** 0 USD, bez pobierania i bez uczenia nowych sieci widzenia. Szacunek ok. 6,5 h dla 16 nowych robotów albo ok. 5,5 h dla 12.
- **Moje przewidywanie:** szansa ok. 0,45, że nowe zachowanie wyraźnie pobije najlepsze widzenie z E31.

## 1. Co mówią zapisy E31

Analiza po fakcie, 6 robotów części z kamerą i 12 robotów części z idealnym pomiarem. Program: [diagnoza.py](diagnoza.py), wynik: `logs/E32/diagnoza.log`.

| BootsTAPIR 512 w pętli | Punkt widoczny | Punkt niewidoczny |
|---|---|---|
| Ruchy | 376 | 104 |
| Mediana błędu | 2,3 px | 22,3 px |
| Błąd ponad 10 px | 22% | 67% |
| Model uważa się za pewny | 76% | 19% |

1. **Pierwszą rzeczą, która psuje nieudany cel, jest najczęściej zniknięcie punktu:** 21 z 46 celów. Błąd przy widocznym punkcie zaczyna 13, a 12 nie ma dużego błędu pomiaru wcale.
2. **Punkt znika głównie za ramieniem.** Z 761 zniknięć tylko 21% to wyjście poza kadr.
3. **Model zwykle wie, że zgubił punkt.** Gdy jest pewny, a punkt widać, myli się o ponad 10 px w 3% przypadków.
4. **Cofnięcie działa, ale jest drogie.** Po powrocie punkt znów widać w 89% przypadków. Cofnięcia i ruchy niepewne zabrały jednak 156 z 480 ruchów.
5. **„Idealny pomiar” z E31 widzi przez ramię.** Ma 6,5 celu, ale tylko 4,5 z punktem widocznym po każdym ruchu. BootsTAPIR ma odpowiednio 4,75 i 4,0. Prawdziwa kamera może więc nigdy nie dojść do 6,5.

| Długość ruchu | 0–20 px | 20–40 | 40–80 | 80–120 | 120–200 | ponad 200 |
|---|---|---|---|---|---|---|
| Punkt ginie w jednym ruchu | 3% | 6% | 11% | 14% | 23% | 49% |
| Punkt ginie na 100 px drogi | 50% | 20% | 20% | 14% | 15% | 15% |

Krótszy ruch jest bezpieczniejszy, ale trzeba ich więcej. To zależność, nie dowód przyczyny: małe ruchy robot robi zwykle blisko celu.

**Czego zapisy nie mówią:** pewność modelu zapisałem tylko na końcu ruchu. Nie wiadomo, czy spada odpowiednio wcześnie w jego trakcie. To pierwsza rzecz do sprawdzenia w pilotażu.

## 2. Co już istnieje

Prace czytałem tylko w streszczeniach.

| Praca | Co robi | Różnica |
|---|---|---|
| [Visibility Maximization Controller, 2022](https://arxiv.org/abs/2202.12557) | ramię samo unika zasłaniania celu; więcej widoczności kosztuje inne miary | sterownik optymalizuje linię widzenia do celu; tu robot nie zna swojej geometrii i ma jedną nieskalibrowaną kamerę |
| [Occlusion-Free IBVS, 2023](https://arxiv.org/abs/2309.03476) | utrzymuje punkty w kadrze i z dala od przeszkód z zadanym prawdopodobieństwem | ograniczenia zasłaniania są wpisane w sterownik |
| [Active Observation, 2026](https://arxiv.org/abs/2611.30658) | przy zasłonięciu zatrzymuje ramię, a drugie ramię szuka lepszego widoku | potrzebuje drugiego ramienia i kamery z głębią |

**Mechanizm nie jest nowy.** Nowy może być najwyżej pomiar: jedna nieruchoma kamera, robot bez znanej geometrii, równy budżet ruchów i kontrola z przypadkowym zatrzymywaniem.

## 3. Nowe zachowanie („stop”)

Ruch trwa jak dotąd 36 klatek, a obraz jest oglądany co 6 klatek.

1. Po każdym spojrzeniu model podaje położenie punktu i swoją pewność.
2. Przy pewności poniżej 0,5 robot kieruje komendę do ostatniego spojrzenia, w którym był pewny. Robi to w pozostałych klatkach tego samego ruchu, więc nie płaci dodatkowym ruchem.
3. Jeśli na końcu jest pewny, uczy się z tego, co naprawdę wykonał. Jeśli nie, nie uczy się i następny ruch poświęca na powrót.
4. Zapamiętuje kierunek zmiany komend, który skończył się zgubieniem. Do końca tego celu planer unika go, jeśli może przesunąć punkt innymi napędami.

Robot nie dostaje informacji o zasłonięciu, geometrii ani zmianie świata. Próg 0,5 zostaje z E31.

## 4. Warianty

Wszystkie mają ten sam uczący się sterownik (C z E31), te same roboty, cele i 40 ruchów na okres.

| Wariant | Co widzi i robi | Po co |
|---|---|---|
| **S** | BootsTAPIR 512 + stop | badany |
| **T** | BootsTAPIR 512, zawsze ufa pomiarowi | najlepsze widzenie z E31, bez nowego zachowania |
| **K** | BootsTAPIR 512; przy niepewności podstawia własne przewidywanie i jedzie dalej | klasyczny sposób na brak pomiaru |
| **L** | jak S, ale pewność pochodzi z wylosowanych zapisów pilotażu | kontrola: tyle samo zatrzymań, w przypadkowych chwilach |
| **O** | prawdziwe położenie, tylko gdy punkt widać, + stop | sufit: bezbłędne oko, które nie widzi przez ramię (uprzywilejowany) |
| **I** | prawdziwe położenie zawsze | odniesienie do E31 (uprzywilejowany) |

Pomijam dawne śledzenie: w E31 było najsłabsze i najwolniejsze. Porównanie z nim (W1 z E31) pozostaje więc nierozstrzygnięte. Pomijam też osobny model do odnajdywania punktu, bo w E31 XFeat był dużo gorszy, a sam powrót przywracał widoczność w 89% przypadków.

## 5. Tezy i kryteria (szkic)

Miara główna: cele naprawdę osiągnięte (≤ 10 px) na 40 ruchów, średnia z czterech okresów po zmianach (Z1–Z4). Jednostką jest robot. Najmniejszy ważny efekt: 0,5 celu.

| Teza | Treść | Szansa |
|---|---|---|
| **V1 (główna)** | stop pomaga: S > T | 0,45 |
| V2 | liczy się, kiedy robot się zatrzymuje: S > L | 0,6 |
| V3 | oko wystarcza: S nie gorsze od O o więcej niż 0,5 celu | 0,35 |
| V4 | mniej fałszywych „trafiłem”: udział u S niższy niż u T o co najmniej 5 punktów procentowych | 0,6 |

- **POTWIERDZONE** (V1, V2): przedział 99% powyżej zera i mediana co najmniej 0,5 celu.
- **ODRZUCONE** (V1, V2): cały przedział poniżej 0,5 celu.
- **NIEROZSTRZYGNIĘTE:** wszystko inne.
- V3 używa reguły `niegorszy` z E30. V4 stosuje układ V1 z progiem 5 punktów.
- Przedział 99% zamiast 99,6%, bo tezy są cztery, a nie piętnaście.

**Tylko opisowo:** S wobec K, I wobec O (cena niewidzenia przez ramię), częstość gubienia, czas do odnalezienia punktu, liczba utkniętych celów i czas liczenia.

**Jak czytać wyniki:**

| Wynik | Wniosek |
|---|---|
| S > T i S > L | pomaga reagowanie na własną niepewność |
| S > T, bez różnicy S i L | pomaga samo częstsze zatrzymywanie, niekoniecznie wyczucie niepewności |
| O wyraźnie lepsze od S | zachowanie jest dobre, ale zawodzi model śledzenia |
| O nie lepsze od T | przy jednej kamerze to zachowanie nie wystarcza; następny krok to druga kamera lub inny punkt widzenia |

## 6. Przebieg i bramki

| Etap | Co | Roboty | Szacunek |
|---|---|---|---|
| 0 | Kod i testy. Śledzenie klatka po klatce musi dać to samo co paczką (różnica do 0,5 px). Na zapisanych nagraniach: czy pewność spada, zanim ruch się skończy | nagrania z E31 | 20 min |
| 1 | **Bramka sufitu:** O wobec T na okresach Z1 i Z2 (T jest już policzone w E31) | 236–241 | 15 min |
| 2 | Pilotaż S: dwie wersje, z unikaniem kierunku i bez niego. Wybór jednej, zapis pewności dla L | 236–241 | 30 min |
| 3 | Prerejestracja, zamrożenie kodu, wysłanie na GitHub | – | 10 min |
| 4 | Dzieciństwo nowych robotów, potem egzamin | 248–263 | ok. 5 h |
| 5 | Analiza, niezależna kontrola, raport | – | 20 min |

- **Stop po etapie 1**, jeśli mediana O − T jest mniejsza niż 0,5 celu. Wtedy raportuję wynik negatywny pilotażu i kończę. Przy 6 robotach bramka wyłapie tylko wyraźną porażkę.
- **Stop po etapie 0**, jeśli śledzenie klatka po klatce nie zgadza się z paczką i nie da się tego naprawić.
- Roboty 236–241 były już w egzaminie widzenia E31, więc służą tu tylko do strojenia.
- **Reguła czasu:** egzamin idzie w kolejności numerów robotów. Liczą się roboty z kompletem sześciu wariantów, co najmniej 12. O końcu decyduje zegar, nie wyniki. Przy mniej niż 12 robotach nie ma werdyktów.
- Najwyżej 5 zadań naraz, z tego 3 z siecią. Punkty kontrolne co 15 minut w dzieciństwie; każdy bieg egzaminu zapisuje się osobno.

## 7. Ile robotów

Szansa na POTWIERDZONE w V1, zależnie od prawdziwego zysku. Rozrzut między robotami 0,7–1,0 celu to moje oszacowanie z 6 robotów E31, przeliczone z dwóch okresów na cztery.

| Prawdziwy zysk | 12 robotów | 16 robotów |
|---|---|---|
| 0,75 celu | 36–66% | 49–73% |
| 1,0 celu | 62–90% | 74–96% |
| 1,5 celu | 95–100% | 98–100% |

**Polecam 16 robotów.** E31 nie rozstrzygnął widzenia, bo robotów było za mało. Zysk 0,5 celu może pozostać nierozstrzygnięty nawet przy 16.

Czas w tabeli etapów wynika z pomiarów E31: dzieciństwo zajmuje ok. 33 min na robota, a dwa okresy z BootsTAPIR ok. 4 min. Wariant S liczy każde spojrzenie osobno i będzie wolniejszy; jego czasu jeszcze nie zmierzyłem.

## 8. Ograniczenia

- Robot dostaje prawdziwe położenie punktu na starcie każdego celu, jak w E31.
- Symulator czeka, aż model policzy obraz. BootsTAPIR 512 potrzebuje ok. 0,3 s na spojrzenie, czyli ok. 1,9 s na ruch. Prawdziwe ramię musiałoby ruszać się wolniej albo użyć mniejszego modelu.
- Niektóre cele mogą wymagać przejścia punktu za ramieniem. Zachowanie „stop” może wtedy utknąć. Dlatego liczę utknięte cele.
- Jedno ramię, jedna kamera i jeden rodzaj zadania.

## 9. Czego potrzebuję

Zgody na uruchomienie: 0 USD, najwyżej 5 procesów, wyłącznie symulacja, limit 6,5 h dla 16 robotów (albo 5,5 h dla 12).
