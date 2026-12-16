# E23, pilot: robot patrzy kamerą (16.12.2026)

**To sprawdzenie działania na jednym ziarnie, a nie wynik naukowy.** Wszystko w symulacji, 0 USD, bez fizycznego ramienia. Interaktywny podgląd: [E23_WIZUALIZACJA.html](E23_WIZUALIZACJA.html).

## Najkrócej
- **Cały tor działa:** obraz RGB → położenie klocka → CREATE → plan → pchnięcie. Robot nie dostaje współrzędnych z symulatora.
- **Geometrię można wyłączyć po dzieciństwie.** Mała sieć nauczona na jej odczytach radzi sobie sama, także w ciepłym świetle, w którym geometria nie widzi nic.
- **Sieć nie jest lepsza wszędzie.** Zielony klocek geometria widzi zawsze, a sieć dobrze odczytuje go tylko w 40–50% zdjęć. Szarego nie widzi dobrze żadna wersja.
- **Przestawiona kamera potrafi oszukać robota:** w jednym z dwóch żyć powstała zmienna, która nic w świecie nie opisywała. Po spojrzeniu na własną końcówkę nie powstała w żadnym z dwóch.

## Wersje wzroku
- **V1:** klasyczna geometria, niczego się nie uczy.
- **V3:** sieć wskazuje klocek, geometria go mierzy. Sieć uczyła się od V1.
- **V3S:** ta sama sieć całkiem sama.
- **V2:** sieć ucząca się tylko z tego, co się rusza.
- **V2N:** sieć z nauczycielem z symulatora. Pokazuje, ile daje taki nauczyciel, i nie liczy się jako samodzielna nauka.

## Udział dobrych odczytów (błąd poniżej 5 mm i 10°, kamera nad stołem)
| warunki | V1 | V3 | V3S | V2N |
|---|---|---|---|---|
| jak w dzieciństwie | 100% | 100% | 100% | 97% |
| ciepłe światło | **0%** | 100% | 97% | 93% |
| szary klocek | 0% | 35% | 50% | 53% |
| zielony klocek | 100% | **40%** | 50% | 57% |
| elipsa | 57% | 98% | 45% | 35% |
| przestawiona kamera, bez samokalibracji | 0% | 0% | 0% | 0% |
| średnia z 14 nowych warunków | 75% | 84% | 81% | 80% |

Samodzielna V2 jest znacznie słabsza: 4,3 mm i 18° błędu już w znanych warunkach, bo bierze cień za część klocka.

## Odpowiedzi na osiem pytań (na razie tylko wstępne)
1. **Czy V1 można wyłączyć po dzieciństwie?** Regułę szukania klocka tak. V3 nadal używa naszej kalibracji i pomiaru bryły, a V3S już tylko kalibracji.
2. **Czy uczeń może przewyższyć nauczyciela?** W ciepłym świetle i na elipsie tak, na zielonym klocku nie. Sieć dostaje przy nauce wyobrażone zmiany światła, a V1 nie, więc porównanie nie było w pełni uczciwe. W pełnym biegu dojdzie geometria dostrojona na tych samych zmianach.
3. **Ile interakcji potrzeba?** W znanych warunkach V3 działa już po 10 pchnięciach (95–100%), a V3S po 100. Dodatkowe zdjęcia tej samej sceny pomagają głównie przy najmniejszej liczbie pchnięć. Szary klocek nie poprawia się wyraźnie nawet po 1000.
4. **Czy robot odróżni przestawione oko od zmienionego świata?** W pilocie tak: samą przestawioną kamerę wskazał w 12 z 12 prób. Bez patrzenia na końcówkę nie rozpoznał jej ani razu.
5. **Kombinacje zmian:** kamerę, ramię i przedmiot wykrywa w 92–100%. **Fizykę słabo: 42–75%.** Przy czterech zmianach naraz wskazał wszystko trafnie w 6 z 12 prób.
6. **Fałszywe zmienne:** bez samokalibracji 1 z 2 żyć, z nią 0 z 2. Za mało na wniosek.
7. **Cały robot (18 prób na wersję):** V0 39%, V1 50%, V3 39%, V3S 44%. Te różnice są zbyt małe, by cokolwiek znaczyć. W ciepłym świetle V1 0% (nie widział klocka na żadnym zdjęciu), V3 56%, V3S 39%.
8. **Podgląd:** obraz, kontur, mapa sieci, plan z niepewnością i prawdziwy ruch są w pliku HTML.

## Koszt
| | V1 | V2 i V3S | V3 |
|---|---|---|---|
| czas na zdjęcie, jeden rdzeń | 21 ms | 15 ms | 30 ms |
| pamięć sieci | – | 0,52 MB | 0,52 MB |
| nauka | – | 150–245 s na GPU Maca | 150–245 s na GPU Maca |

## Błędy pilota, które poprawiam w planie
- **Spojrzenia na końcówkę nie były liczone.** To ok. 260 ruchów na życie, czyli ćwierć budżetu.
- **Sieć uczyła się z osobnych 300 pchnięć,** więc robot miał razem więcej niż 1000 interakcji.
- **Test zmian był za łatwy:** program sprawdzał tylko te zmiany, które ma w swoim modelu. Dochodzi zgięta końcówka i przesunięte zero serwa.
- **Obraz jest za ładny.** Nie ma zniekształceń obiektywu, odblasków ani prawdziwych materiałów, więc 0,5 mm nie przenosi się na prawdziwą kamerę.

## Co dalej
Prerejestracja jest w `PREREG.md`, Iteracja 124: cztery osobne pytania z progami, 24 świeże ziarna, szacunkowo 8–12 h na Macu, 0 USD. **Pełny bieg nie ruszył i czeka na Twoją decyzję.** Przedtem trzeba jeszcze dopisać i sprawdzić część kodu.
