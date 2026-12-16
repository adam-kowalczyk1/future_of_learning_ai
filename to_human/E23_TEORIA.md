# E23: jak robot ma zobaczyć świat (projekt teoretyczny, 16.12.2026)

Cel bez zmian: jeden system, ok. 1000 własnych interakcji, nowe zadania bez dotrenowywania. Nowe jest wejście: prawdziwy obraz RGB zamiast współrzędnych.

## Najkrócej
- **Dla jednego sztywnego klocka wystarczy pięć liczb:** położenie, kąt i dwa wymiary. Uczona reprezentacja nie ma tu czego poprawić, jeśli geometria je widzi. Przewagi uczenia spodziewam się dopiero tam, gdzie geometria zawodzi: przy innym świetle, kolorze i kształcie.
- **Najgroźniejszy jest błąd stały, nie drżenie.** W pracy o pchaniu błąd stały w próbie rzędu 4,5 mm obniżył sukces z 99% do 85%, a taki sam błąd losowany co krok nie zaszkodził ([2308.02459](https://arxiv.org/html/2308.02459), tabela III).
- **Przestawiona kamera wygląda dla robota jak nowa właściwość świata.** CREATE może wtedy utworzyć zmienną, która poprawia przewidywanie, ale opisuje oko, a nie świat. Wyprowadzenie niżej.
- **Oryginalność:** sam enkoder albo geometria to nie nowość. Nie znaleźliśmy pomiaru, kiedy błąd widzenia tworzy fałszywe zmienne ukryte w robocie.

---

## 1. Kamera w symulacji
| | nad stołem | na nadgarstku |
|---|---|---|
| mocowanie | stałe, 0,5 m nad stołem, pod kątem | na chwytaku, patrzy wzdłuż szczęk |
| obraz | 320 × 240, RGB | 320 × 240, RGB, szeroki kąt (100° w pionie) |
| zasłanianie | ramię w pozycji spoczynkowej zasłania środek stołu | szczęki zawsze w kadrze |
| pozycja do zdjęcia | ramię odsunięte w bok | ramię uniesione nad stół |

**Zakłócenia:** cień i kierunek lampy, jasność, barwa światła, szum matrycy, rozmycie, wzór na stole, przestawienie kamery względem kalibracji. Robot czeka po pchnięciu stały czas i dopiero robi zdjęcie, więc opóźnienie krótsze niż ten czas nic nie zmienia.

**Nachylenie stołu** oznacza teraz przechylenie całego stanowiska razem z kamerą. Na obrazie go nie widać, więc pozostaje naprawdę ukryte. Długość klocka już widać, dlatego nie jest ukryta.

**Czego symulacja nie oddaje:** zniekształceń szerokiego obiektywu, odblasków, prawdziwych materiałów i rozmycia w ruchu.

## 2. Co warto wyciągnąć z obrazu
| co | co daje przy pchaniu | kiedy zawodzi |
|---|---|---|
| **krawędzie** | położenie, kąt i wymiary z dokładnością poniżej piksela | gdy barwa klocka zlewa się ze stołem |
| **powierzchnie** | odróżniają górę klocka od boku i od cienia | przy jednolitym, słabym świetle |
| **punkty charakterystyczne** | działają na nieznanych kształtach | gładki klocek ma tylko rogi; kąt jest niepewny |
| **relacje** (klocek–cel, klocek–zakaz) | tego potrzebuje planista | nie mówią, jak klocek się ruszy |
| **zmiany w czasie** | pokazują, co jest przedmiotem: to, co się rusza po pchnięciu | razem z klockiem rusza się jego cień |

Wniosek: zmiany w czasie mówią **co** jest przedmiotem, krawędzie mówią **gdzie** dokładnie, a relacje są potrzebne dopiero planiście. Żadna z tych rzeczy nie wystarcza sama.

## 3. Cztery wersje wzroku i kto co wnosi
| | od programisty | czego robot uczy się sam |
|---|---|---|
| **V0** odniesienie | gotowe współrzędne z symulatora + szum | nic |
| **V1** geometria | kalibracja, zdjęcie pustego stołu, reguła barwy, kształt prostopadłościanu, wysokość klocka | nic |
| **V2** mały enkoder (130 tys. liczb) | budowa sieci, kalibracja, wyobrażone zmiany światła i koloru | co jest przedmiotem (to, co się rusza) i gdzie leży; etykiety z własnych zdjęć |
| **V3** połączenie | to samo co V1 i V2 | sieć uczy się od własnej geometrii z dzieciństwa, potem geometria mierzy to, co sieć wskaże |
| **V2N** nadzorowane, osobno | prawdziwa poza z symulatora **w nauce** | – |

Poza V0 robot w działaniu nie dostaje pozycji, kąta, segmentacji, głębi ani właściwości z symulatora. V2N pokazuje tylko, ile daje nauczyciel, i nie liczy się jako samodzielna nauka.

## 4. Jak błąd oczu przechodzi w błąd działania
Niech kamera widzi klocek przesunięty o stałe **b**. Robot celuje w punkt styku policzony z tego położenia, więc naprawdę trafia obok:

**Δs = b·n(φ)**, gdzie n(φ) to kierunek w poprzek pchnięcia.

Skutek pchnięcia zmienia się w przybliżeniu o

**Δy ≈ (∂f/∂s)·(b·n(φ)) = b_x·g₁(x) + b_y·g₂(x).**

To ma dokładnie postać modelu CREATE, czyli suma ukrytych wartości razy stałe wzory. Stąd trzy przewidywania:
1. **Stałe przesunięcie od początku życia jest nieszkodliwe dla przewidywania.** Wchodzi do części wspólnej. Szkodzi dopiero planowaniu, bo cel i strefy są w prawdziwych współrzędnych.
2. **Przesunięcie, które zmienia się w życiu, wygląda jak dwie nowe zmienne** (b_x i b_y), bo jest stałe przez wiele pchnięć i powtarza się w tym samym wzorze.
3. **Szum niezależny w każdym zdjęciu nie tworzy zmiennych,** tak samo jak w E21.

**Jak odróżnić przestawione oko od zmienionego świata?** Z samych pchnięć się nie da: oba dają taki sam rodzaj błędu. Da się przez **własne ciało**. Robot wie z kątów stawów, gdzie jest jego końcówka, i widzi ją na obrazie. Jeśli obraz końcówki jest przesunięty, zmieniło się oko. Jeśli końcówka jest na miejscu, a pchnięcia działają inaczej, zmienił się świat. Jedno zastrzeżenie: osłabiony napęd też przesuwa końcówkę.

To najciekawszy pomysł w E23. Nie sprawdzono jeszcze, czy jest nowy: znane są pokrewne metody samokalibracji kamery na podstawie widoku własnego ramienia.

## 5. Literatura
| składnik | najbliższa praca | ocena |
|---|---|---|
| nauka z własnych pchnięć | [Agrawal 2016](https://arxiv.org/abs/1606.07419), [Finn i Levine 2016](https://arxiv.org/abs/1610.00696) | **znane**, ale od 50 do ponad 100 tys. prób |
| przedmiot jako to, co się rusza | [Pathak 2018](https://arxiv.org/abs/1806.08354), [Eitel 2020](https://arxiv.org/abs/2005.09484) | **znane**; Eitel użył 1,3–2,3 tys. pchnięć, ale z gotową siecią |
| punkty kluczowe zamiast stanu | [Keypoints into the Future 2020](https://arxiv.org/abs/2009.05085) | **znane**; uczone punkty ok. 1,2 cm, prawdziwe 1,1 cm, z kamerą głębi |
| geometria + uczona część | [Kloss 2017](https://arxiv.org/abs/1710.04102) | **częściowo znane**; przy małej liczbie danych wygrywa model mieszany |
| duże modele gotowych cech | [DINO-WM 2024](https://arxiv.org/abs/2411.04983) | łamie zasadę „tylko własne doświadczenie”; nie używamy |
| kamera na dłoni a z zewnątrz | [Hsu 2022](https://arxiv.org/abs/2203.12677) | **częściowo znane**; dla pchania nie znaleziono |
| błąd stały gorszy od szumu | [2308.02459](https://arxiv.org/html/2308.02459) | **znane** |
| szum skorelowany a fałszywe zmiany | [DeCAFS 2020](https://arxiv.org/abs/2005.01379) | zasada **znana** w statystyce |
| **błąd oczu tworzy fałszywe zmienne w robocie** | – | **nie znaleziono**, pewność średnia |
| **V0–V3 z tym samym modelem ruchu i planistą przy 1000 pchnięć** | – | **nie znaleziono**, wkład pomiarowy, pewność średnia |

Przegląd objął ok. 57 prac, część tylko w streszczeniu. Trzy najważniejsze (2308.02459, Keypoints, DeCAFS) sprawdzono drugi raz.

## 6. Czego się spodziewam
1. W znanych warunkach V1 ≈ V0, V3 ≈ V1, a V2 gorsze, zwłaszcza w kącie.
2. Przy innym świetle i kolorze V1 zawodzi skokowo, a V3 nie.
3. V2 uczone z samego ruchu pomyli cień z klockiem.
4. Przestawiana kamera tworzy zmienne w świecie, w którym nic się nie zmienia.
5. Kamera na nadgarstku jest dokładniejsza z bliska, ale częściej ucina klocek.
