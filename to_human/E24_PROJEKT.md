# E24: minimalny eksperyment samodzielnego odkrywania ciała (projekt, 17.12.2026)

**Tylko projekt. Nic nie zaimplementowano i nie uruchomiono.** Teoria: [E24_TEORIA.md](E24_TEORIA.md). To nie jest jeszcze prerejestracja: progi trzeba zamrozić po pilocie technicznym i po Twojej zgodzie.

## Pytanie
Czy robot, który nie dostaje modelu ramienia, kalibracji ani etykiet, z ok. 200 własnych ruchów sam rozdzieli **ciało, cień, przedmiot i tło**, i czy ta wiedza do czegoś mu służy?

Zaczynamy od małego E24-0. Pełna wersja z 1000 interakcji, pchaniem i rozpoznawaniem zmian ma sens tylko wtedy, gdy E24-0 się powiedzie.

## Co robot dostaje, a czego nie
| dostaje | nie dostaje |
|---|---|
| dwa obrazy RGB 320 × 240: znad stołu i z nadgarstka | modelu ramienia i liczby jego części |
| wysłane polecenia i odczyt pięciu stawów | kalibracji kamer |
| zasadę: „części ruszają się sztywno, a wpływ rozchodzi się przez kontakt” | masek, położenia klocka i lampy |
| to, że polecenia losuje sam | informacji, że istnieje cień |

**Odczyt stawów trzeba dodać do symulatora.** Dziś robot go nie ma i przez to nie odróżnia słabego napędu od złego odczytu.

## Budżet: 200 interakcji (1 = jeden ruch zakończony zdjęciem z obu kamer)
| ruchy | ile | po co |
|---|---|---|
| bez ruchu | 20 | co zmienia się samo |
| jeden staw naraz, w powietrzu | 75 | części ciała i ich kolejność |
| wszystkie stawy naraz, w powietrzu | 45 | geometria i odłożone pozycje do testu |
| pchnięcia klocka | 40 | przedmiot i kontakt |
| dotknięcie i cofnięcie ręki | 20 | co popycha, a co nie |

## Ramiona (te same ruchy i te same zdjęcia)
| | co robi | po co |
|---|---|---|
| **W** wspólna | geometria, obraz, stawy i skutki uczone razem | badana |
| **K** kolejna | te same części, uczone jedna po drugiej | czy wspólna nauka coś daje |
| **R** równania | śledzone punkty i geometria, bez sieci poza opisem wyglądu | najmocniejszy prosty przeciwnik |
| **J** lokalny związek polecenie–obraz | znana metoda | prosty punkt odniesienia |
| **1 oko** | jak W, tylko kamera nad stołem | czy własna zmiana perspektywy jest potrzebna |
| **X** przetasowane polecenia | jak W | kontrola: nie powinna nic odkryć |
| **P** program | nasz model ramienia i kalibracja | górne odniesienie |

## Testy, które mogą obalić hipotezę
| test | jeśli robot naprawdę odkrył ciało | co obala hipotezę |
|---|---|---|
| **1. Przetasowane polecenia** | ciało znika | X znajduje ciało równie dobrze: wystarczał sam ruch |
| **2. Cudze ramię** na obrazie, sterowane innymi poleceniami | nie jest uznane za własne | jest uznane: robot rozpoznaje wygląd, a nie siebie |
| **3. Cień** przy przesuniętej lampie i z drugiego widoku | nie należy do ciała | należy do ciała w więcej niż 10% swojej powierzchni |
| **4. Plamka na obrazie** sterowana poleceniami, ale bez wpływu na klocek | „sterowane, ale nie ciało” | jest uznana za ciało |
| **5. Nowe pozycje i nowe ustawienie kamery** | przewiduje, gdzie będzie ręka | działa tylko blisko zapamiętanych zdjęć, jak najbliższy sąsiad |
| **6. Przemalowane ramię** | ciało nadal rozpoznane po ruchu | znika: było tylko kolorem |
| **7. Doczepiony patyk, potem zdjęty** | ciało rośnie i wraca | nie zmienia się |
| **8. Uszkodzona reprezentacja** (podmieniona na losową tej samej wielkości) | zadanie wypada gorzej | bez różnicy: robot jej nie używał |
| **9. Sieć z losowymi wagami** i ten sam odczyt | wypada dużo gorzej | wypada podobnie: wynik robił odczyt, a nie nauka |

Testy 2 i 4 są najtrudniejsze. **Nie wystarczy przejść większości:** porażka w 1, 2, 3 albo 5 oznacza, że słowa „odkrył ciało” są nieuzasadnione.

## Wstępne progi (do zamrożenia po pilocie)
- **Ciało:** zgodność z prawdziwą maską (IoU) W ≥ 0,70 i W − X ≥ 0,30.
- **Cień:** najwyżej 10% powierzchni cienia uznane za ciało, a w ramieniu „1 oko” istotnie więcej.
- **Przestrzeń:** błąd położenia ręki w nowych pozycjach ≤ 5 mm i mniejszy niż u najbliższego sąsiada.
- **Warto się uczyć:** W nie gorsze od R. Jeśli R jest równie dobre, wybieram R i piszę, że uczenie nie było potrzebne.
- **Wspólnie czy po kolei:** W − K z przedziałem powyżej zera. Inaczej brak dowodu na korzyść ze wspólnej nauki.

12 świeżych ziaren, jednostka = ziarno. Prawdziwe maski i położenia tylko do oceny.

## Moje przewidywania
| | szansa |
|---|---|
| W odkrywa ciało (pierwszy próg) | 0,7 |
| cień poprawnie odrzucony przy dwóch oczach | 0,6 |
| cień mylony z ciałem przy jednym oku | 0,7 |
| W przechodzi test cudzego ramienia | 0,75 |
| R nie gorsze od W | **0,55** |
| W lepsze od K | 0,25 |
| wszystkie cztery testy krytyczne zdane | 0,35 |

## Koszt i ryzyko
- **Kod:** odczyt stawów, jednoczesny obraz z dwóch kamer, drugie ramię, plamka i patyk. To większość pracy.
- **Czas obliczeń:** nie mam podstaw do rzetelnego szacunku przed pilotem. 0 USD, Mac.
- **Największe ryzyko:** śledzenie tych samych punktów na gładkim, szarym ramieniu. Jeśli zawiedzie w pilocie, trzeba dodać znaczniki, a to osłabia twierdzenie o samodzielności.
- **Symulacja jest łatwiejsza od świata:** czyste tło, jedna lampa, brak odblasków.

## Czy to byłoby nowe?
Samo odkrywanie ciała: **nie**. Uczony z obrazu kształt całego robota pokazano np. w [Full-Body Visual Self-Modeling 2021](https://arxiv.org/abs/2111.06389) i [Teaching Robots to Build Simulations of Themselves 2023](https://arxiv.org/abs/2311.12151). Możliwy wkład to **zestaw testów obalających** (cień, cudze ramię, plamka, uszkodzenie reprezentacji) przy stałym, małym budżecie ruchów. Takiego zestawu nie znaleźliśmy, pewność niska do średniej: przed prerejestracją potrzebny jest osobny przegląd.

**Pełny E24 nie ruszy bez Twojej decyzji.**
