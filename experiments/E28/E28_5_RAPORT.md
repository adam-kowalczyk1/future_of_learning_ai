# E28.5: raport

21.12.2026. Projekt: `E28_5_PROJEKT.md`. Kryteria zamrożone przed egzaminami w dopiskach 6, 7 i 8 (`E28_PREREGISTRATION.md`). Wyniki zakończonego E28 (dopiski 5–5e) bez zmian. Pliki wyników: `logs/E28/e285/`.

## Krótko

- **Wybór ruchu (część 3):** robot z modelem ciała wyuczonym z obrazu (W5c) wybiera lepszą z dwóch komend w **88%** przypadków, zanim cokolwiek wykona.
  - Dla porównania: MLP z tym samym filtrem 78%, klasyczne serwo wizualne 54%, losowo 47%, prawdziwa geometria 100%.
  - W5c wygrywa też tam, gdzie prosta reguła „ruszaj w stronę celu” się myli (80–85% trafnych wyborów), i w nowych konfiguracjach.
- **Samodzielne dochodzenie do celu:** tu W5c **przegrywa** z klasycznym serwem wizualnym (20 px od celu wobec 9 px). Serwo poprawia się po każdym kroku, a W5c nie poprawia swojego modelu.
- **Filtr lampy (część 1):** przewaga łańcucha nad MLP nie bierze się z samego filtra; na świeżych robotach −9 px przy równym filtrze. Łańcuch potrzebuje jednak filtra, bez niego nie jest lepszy od MLP.
- **Zmiany światła (część 4):** uczeń sam je wykrywa (czułość 99,5%, bez fałszywych alarmów). Ręczna informacja o chwili zmiany lamp nie jest potrzebna.
- **Geometria (część 2):** wewnętrzna geometria ucznia **nie jest prawdziwa**.
  - Błędna ogniskowa i proporcje członów; dobrze odtwarza tylko układ podstawy, barku i łokcia.
  - Po przesunięciu kamery uczeń dobrze zgaduje jej obrót, ale przewidywania są 2–3 razy gorsze niż przed zmianą.
- **Nieruchoma podstawa (część 5):** przyczyna znaleziona, prosta naprawa nie wystarcza.

**Bilans 13 tez zamrożonych przed egzaminami:** 7 POTWIERDZONE (D1–D4, H1, H4a, H4b), 5 ODRZUCONE (D5, H5a, H2a, H2b, H2d), 1 NIEROZSTRZYGNIĘTE (H5b).

## 1. Część 3: wybór między dwiema przyszłościami, potem samodzielne sięganie

### Zadanie

- **Co dostaje robot:** obraz RGB, odczyty enkoderów, zaznaczony punkt na chwytaku, cel wskazany na obrazie i dwie komendy A i B.
- **Decyzja:** przed wykonaniem robot przewiduje zamrożonym modelem, gdzie trafi punkt po A i po B, i wybiera.
- **Ewaluacja:** niezależny ewaluator wykonuje obie gałęzie w MuJoCo z identycznego stanu. Obraz na starcie obu gałęzi zgadza się co do piksela, stawy co do bitu.
- **Podział danych:** skutki trafiają do osobnego słownika, którego kod decyzji nie czyta.

**Skala:** 12 robotów (212–223, modele z etapu 5 odtworzone co do bitu), 960 świeżych par, po 80 na robota (20 na komórkę). Mediana odległości startu od celu to 81 px, a mediana różnicy między A i B to 41 px.

### Werdykty (przedziały 98,75% dla różnic, jednostka: robot)

| teza | wynik | werdykt |
|---|---|---|
| D1: trafność wyboru W5c > każda uczciwa kontrola | W5c 0,88; najbliższa kontrola to MLP z tym samym filtrem, 0,78: +0,10 [0,03; 0,16], 11/12 robotów | **POTWIERDZONE** |
| D2: rzeczywista redukcja odległości | W5c +11,0 px, MLP z filtrem +6,1: różnica +5,4 px [2,4; 10,1] | **POTWIERDZONE** |
| D3: pary trudne | trafność W5c, przedział 95%: [0,71; 0,86] | **POTWIERDZONE** |
| D4: konfiguracje nowe | W5c − MLP z filtrem +0,15 [0,03; 0,23] | **POTWIERDZONE** |
| D5: samodzielne sięganie | W5c kończy 20,2 px od celu, klasyczne serwo wizualne 9,4: różnica +4,1 px [0,8; 16,0] na korzyść serwa | **ODRZUCONE** |

**Trafność wyboru, mediana po robotach**

| uczeń | wszystkie | znane, łatwe | znane, trudne | nowe, łatwe | nowe, trudne |
|---|---|---|---|---|---|
| **W5c** | **0,88** | 0,97 | **0,85** | 0,95 | **0,80** |
| MLP, ten sam filtr | 0,78 | 0,95 | 0,70 | 0,75 | 0,65 |
| MLP bez filtra | 0,78 | 0,95 | 0,70 | 0,80 | 0,72 |
| klasyczne serwo wizualne | 0,54 | 0,95 | 0,10 | 0,97 | 0,10 |
| bez obrazu (same enkodery) | 0,64 | 0,80 | 0,50 | 0,70 | 0,65 |
| bez komend (sam obraz) | 0,49 | 0,55 | 0,50 | 0,50 | 0,55 |
| losowo | 0,47 | 0,47 | 0,45 | 0,53 | 0,45 |
| W5c uczony na przetasowanych enkoderach | 0,52 | 0,50 | 0,45 | 0,53 | 0,55 |
| W5c z zamienionymi komendami A i B | 0,12 | 0,03 | 0,15 | 0,05 | 0,20 |
| W5c uczony na 300 zamiast 1000 interakcji | 0,79 | 0,85 | 0,70 | 0,90 | 0,70 |
| *prawdziwa geometria (uprzywilejowana)* | *1,00* | *1,00* | *1,00* | *1,00* | *1,00* |
| *prawdziwy kierunek lokalny (uprzywilejowany)* | *0,50* | *1,00* | *0,00* | *1,00* | *0,00* |

- **Pary trudne** są tak dobrane, że prawdziwa lokalna reguła kierunku wybiera źle. Serwo wizualne to właśnie taka reguła (Jakobian z ruchów próbnych), więc trafia tam w 10% par. W5c trafia w 80–85%, bo liczy pełny ruch łańcucha, a nie samo przybliżenie lokalne.
- **Zamienione komendy** odwracają decyzje (0,12). Decyzja zależy więc przyczynowo od komend.
- **Model uczony na przetasowanych enkoderach** decyduje na poziomie przypadku (0,52).

**Skutek decyzji** (mediana po robotach; dodatnia redukcja = punkt bliżej celu niż na starcie)

| uczeń | redukcja odległości, px | strata wobec lepszej komendy, px | strata w 3D, mm |
|---|---|---|---|
| W5c | +11,0 | 2,9 | 7,8 |
| MLP z filtrem | +6,1 | 9,0 | 14,7 |
| serwo wizualne | −4,8 | 19,5 | 27,1 |
| losowo | −16,8 | 29,6 | 43,5 |
| prawdziwa geometria | +14,8 | 0,0 | 7,7 |

**Cel 2D a pozycja 3D**
- W 17,5% par komenda lepsza w 2D jest gorsza w 3D.
- Cel podany jednym pikselem nie mówi, na jakiej głębokości ma być chwytak. To przypadek nierozróżnialny, a nie błąd ucznia.
- Nawet prawdziwa geometria, wybierając po 2D, trafia w 3D tylko w 85% par. W5c trafia w 83%, czyli prawie przy tym suficie.

**Kalibracja pewności** (960 par; pewność = Φ(margines przewidywania / własny błąd z dzieciństwa))
- W5c: AUROC 0,82, ECE 0,085; średnia pewność 0,95 przy trafności 0,87, czyli lekkie przeszacowanie.
- MLP z filtrem: AUROC 0,74, ECE 0,128.
- Pewność W5c dobrze porządkuje, które decyzje są trafne, ale jest trochę za wysoka.

**Jakość modelu a decyzje**
- Im gorszy błąd modelu ciała na egzaminie T3 u danego robota, tym gorsze jego decyzje (Spearman −0,69, 12 robotów).
- Ten sam robot uczony na 300 zamiast 1000 interakcji traci 9 p.p. trafności.

### Sięganie: generowanie ruchu zamiast wybierania

Każdy uczeń ma ≤ 4 własne kroki ze śledzeniem punktu i wspólną regułę stopu. 144 cele, mediana po robotach:

| uczeń | błąd 2D po 1 kroku | końcowy błąd 2D | cele osiągnięte (≤ 10 px) | końcowy błąd 3D |
|---|---|---|---|---|
| W5c | 22,4 px | 20,2 px | 44% | 71 mm |
| MLP z filtrem | 38,5 px | 34,2 px | 29% | 92 mm |
| serwo wizualne (+12 interakcji próbnych na cel) | 26,3 px | **9,4 px** | 56% | 65 mm |
| prawdziwa geometria | 23,4 px | 2,0 px | 84% | 50 mm |
| jeden losowy ruch | 129 px | 129 px | 6% | 208 mm |

- **W5c lepiej wybiera, serwo lepiej dochodzi.**
  - W jednym kroku W5c jest najlepszy z uczniów.
  - Potem serwo co krok poprawia własny kierunek na podstawie tego, co zobaczyło, i zbiega. W5c nie poprawia swojego modelu i zostaje z jego stałym błędem.
- **Naturalny następny krok** (nieuruchomiony): W5c wybiera kierunek, a pętla typu serwo poprawia błąd resztkowy.
- **Błąd 3D** jest duży u wszystkich, także przy prawdziwej geometrii. Cel w jednym pikselu nie wyznacza pozycji w przestrzeni.

### Rysunek: alternatywne przyszłości

[`logs/E28/e285/cz3/przyszlosci_8.png`](../../logs/E28/e285/cz3/przyszlosci_8.png): 8 par, po 2 na komórkę. W każdym wierszu:
- **po lewej:** obraz ucznia przed decyzją; biały punkt to chwytak teraz, czerwony krzyż to cel, niebieskie A i B to przyszłości przewidziane przez W5c (gruba linia = wybór), pomarańczowe to MLP;
- **w środku i po prawej:** prawdziwy obraz po A i po B, zielony punkt to prawdziwy skutek, w nagłówku odległość 2D i 3D.

Jest też przypadek, w którym W5c wybrał źle (robot 217). W ostatnim wierszu widać typowy błąd MLP w nowej konfiguracji: przewiduje prawie brak ruchu.

## 2. Część 1: czy przewaga W5c nad MLP bierze się z filtra lampy?

**Eksploracyjnie, roboty 212–223 (już oglądane, bez werdyktu)** (`cz1.json`), T3, przedział 95%:

| porównanie | różnica, px |
|---|---|
| W5c − MLP, oba z filtrem | **−17,0 [−20,2; −9,7]**, 12/12 |
| W5c − MLP, oba bez filtra | +2,9 [−0,6; +7,1] |
| filtr dla MLP | −0,9 [−1,6; 0,0] |
| filtr dla W5c | −21,0 [−22,7; −17,2] |

- Zastrzeżenie z etapu 5 jest wyjaśnione: brak filtra w MLP prawie nic nie zmieniał, bo z filtrem MLP poprawia się o niecały 1 px.
- Struktura łańcucha **potrzebuje** filtra. Bez niego nie jest lepsza od MLP. Przewaga W5c to połączenie struktury i filtra, a nie sam filtr.

**Potwierdzenie na 12 świeżych robotach 224–235** (pakiet A, N = 1000, T3; przedziały 98,75%)

| teza / porównanie | różnica, px | werdykt |
|---|---|---|
| H1: W5c − MLP, oba z filtrem | **−9,3 [−23,6; −6,9]**, 11/12 | **POTWIERDZONE** |
| W5c − MLP, oba bez filtra | +2,3 [−2,5; +9,7] | opisowo |
| filtr dla MLP | −0,9 [−2,1; +0,1] | opisowo |
| filtr dla W5c | −18,2 [−24,0; −10,3] | opisowo |

Mediany średnich błędów na T3:

| uczeń | T3, px |
|---|---|
| W5c z filtrem | 26,7 |
| W5c bez filtra | 44,7 |
| MLP z filtrem | 41,1 |
| MLP bez filtra | 41,8 |
| punkt stoi | 62,1 |

- Wynik z robotów 212–223 powtórzył się na nowych. Przewaga jest mniejsza: −9 zamiast −17 px. Na 4 z 12 nowych robotów W5c wypada słabo (T3 33–44 px).
- Kolejność członów trafiona 9/12.

## 3. Część 4: samodzielne wykrywanie zmiany oświetlenia

**Pytanie:** czy można usunąć ręczną informację „teraz zmieniają się lampy”?

Uczeń stoi na początku odcinka przez 3 klatki, a eksperymentator zmienia lampy na jednej z nich, wylosowanej. Uczeń nie wie, na której.

| teza | wynik (12 robotów) | werdykt |
|---|---|---|
| H4a: wykrywanie zmiany, prawda tylko do oceny | czułość 0,995, precyzja 1,00 (mediany; najsłabszy robot: czułość 0,98) | **POTWIERDZONE** |
| H4b: W5c z własnym wykrywaniem nie gorszy niż z podaną chwilą | T3: −2,5 px [−4,4; −0,3], czyli nawet trochę lepszy (10/12) | **POTWIERDZONE** |

- **Wyuczone:**
  - granica „obraz się zmienił / nie zmienił”;
  - próg przesunięcia narożnika, mediana 1,30 px [1,27; 1,34], zamiast ręcznego 1 px.
- **Zaprogramowane:** zasada „zmiana obrazu, gdy stoję, to nie ja” i samo okno nieruchome na początku odcinka.
- **Ograniczenia:**
  - zmiana lamp zawsze przypadała w oknie, w którym uczeń stał; zmiana w trakcie ruchu nie była badana;
  - renderer nie ma szumu, więc precyzja 1,00 może być zbyt optymistyczna dla prawdziwej kamery.

## 4. Część 5: nieruchoma podstawa

**Dlaczego robot przewiduje ruch własnej podstawy?** Przyczyna znaleziona w kodzie i danych:
1. Do nauki trafiają tylko tory, które ruszyły się o ≥ 1,5 px.
2. Model ciała przypisuje punkty wyłącznie członom 1–6; klasy „nieruchome” nie ma.
3. W chmurze modelu są punkty leżące na podstawie, błędnie przypisane do ruchomego barku. Do punktów egzaminu na podstawie najbliżej (mediana 1,9 px w pilotażu) leżą właśnie one.

**Czy uczeń może sam odkryć części nieruchome?** Próba W5c_S: piksele, które nigdy się nie ruszyły, choć zmieniały się ≥ 2 kanały, wchodzą do modelu jako „nieruchome”. Każdy robot znalazł ich 371–510.

| teza | wynik | werdykt |
|---|---|---|
| H5a: błąd W5c_S na prawdziwych punktach podstawy ≤ 2 px | 5,7 px (W5c: 7,1; „punkt stoi”: 0) | **ODRZUCONE** |
| H5b: bez szkody dla reszty | T0 +0,2 px [−0,1; +1,3], T3 +0,3 px [−0,1; +0,9] | **NIEROZSTRZYGNIĘTE** (T0 przekracza próg 1 px) |

- Uczeń potrafi wskazać punkty, które nie reagują na komendy, ale to nie wystarcza: błędnie przypisane punkty ruchome i tak wygrywają na podstawie.
- Reguła zaprogramowana „brak punktu modelu blisko = stoi” (W5c_R) wyraźnie szkodzi: T3 +7,6 px [3,0; 13,1].
- **Przypadek nierozróżnialny:** z samych komend i obrazu nie da się odróżnić własnej nieruchomej podstawy od nieruchomego stołu. Uczeń może odkryć, że coś się nie rusza, ale nie to, że jest jego.
- **Następny krok** (nieuruchomiony): usuwać z chmury punkty sprzeczne z dowodem nieruchomości, zamiast tylko dodawać nieruchome.

## 5. Część 2: czy wewnętrzna geometria jest prawdziwa?

Prawda pochodzi z osobnej instancji MuJoCo i służy tylko do oceny. Skala sceny jest z jednej kamery nierozróżnialna, więc porównuję tylko wielkości od niej niezależne.

**1. Czy błędna ogniskowa jest kompensowana głębokością? Nie w pełni.** H2a: **ODRZUCONE** (12 świeżych robotów).
- Wyuczona ogniskowa: 418–1514 px wobec prawdziwej 416; mediana błędu ok. ×1,5.
- Iloraz ogniskowa / głębokość, który przy słabej perspektywie decyduje o obrazie, też myli się, w medianie ×1,4.

**2. Czy odzyskuje proporcje członów? Tylko częściowo.** H2b: **ODRZUCONE**.
- Kąty między kolejnymi osiami, mediana błędu:

  | para osi | błąd |
  |---|---|
  | podstawa–bark | 2,8° |
  | bark–łokieć | 4,7° |
  | łokieć–nadgarstek | 14° |
  | nadgarstek–obrót nadgarstka | 41° |

- Stosunek ramię / przedramię: mediana błędu ok. ×2,2.
- U części robotów cały układ osi jest skręcony względem kamery o 20–50°, mimo dobrych kątów między pierwszymi osiami. Pasuje to do znanej niejednoznaczności jednej kamery przy słabej perspektywie, ale tego nie sprawdzałem osobno.

**3. Czy różne parametry dają prawie ten sam obraz? Tak** (opisowo, roboty 212–223).
- 9 z 12 robotów ma co najmniej dwa prawie równie dobre dopasowania.
- Ich ogniskowe różnią się ×1,3, a stosunek ramię / przedramię ×3,3 (mediany).
- Przewidywane obrazy różnią się tylko o 0,6 px.

**4. Czy geometria generalizuje na nową perspektywę?** H2d: **ODRZUCONE**. Kamera obrócona o 20–30° i przysunięta albo odsunięta; uczeń szacuje tylko jej położenie.

| uczeń, średni błąd w nowym widoku (mediana, px) | T0 | T3 |
|---|---|---|
| W5c sprzed zmiany, stary widok | 21,4 | 26,7 |
| W5c bez dostosowania | 62,0 | 67,3 |
| W5c po oszacowaniu kamery, 5 interakcji | 61,3 | 64,8 |
| 10 interakcji | 55,9 | 64,7 |
| 20 interakcji | **50,7** | **65,2** |
| MLP douczony, 20 interakcji | 71,5 | 85,9 |
| W5c od zera, 20 interakcji | 93,5 | 103,5 |
| punkt stoi | 94,8 | 105,2 |

- **Kryterium** (T0 ≤ 1,25 × sprzed zmiany) nie osiągnął żaden z 12 robotów. Błąd T0 po 20 interakcjach jest 1,8–3,4 raza większy niż przed zmianą.
- **Sam obrót kamery** uczeń odtworzył dobrze: mediana błędu kąta 3,2°, najgorszy 16°.
- Czyli: położenie kamery da się odzyskać z 20 ruchów, ale wewnętrzna geometria jest zbyt błędna, żeby przewidywania się przeniosły. To zgodne z odrzuceniem H2a i H2b.
- W5c po oszacowaniu kamery jest jednak lepszy od douczonego MLP: T3 −24,9 px [−46,3; −10,7].

## 6. Przypadki nierozróżnialne

- **Głębokość celu podanego jednym pikselem:** 17,5% par ma konflikt 2D/3D.
- **Skala globalna** sceny z jednej kamery.
- **Ogniskowa wobec głębokości** przy słabej perspektywie.
- **Własna nieruchoma podstawa wobec nieruchomego stołu**, oceniana samą kontrolowalnością.
- **Cień ramienia przy stałym oświetleniu.**

## 7. Co zaprogramowane, co wyuczone, co z symulatora (dodatki E28.5)

| | co |
|---|---|
| zaprogramowane | reguła wyboru „bliżej celu po przewidywaniu”; planer CEM i reguła stopu przy sięganiu; „zmiana obrazu, gdy stoję, to nie ja”; zasada, że punkty nieruchome dostają człon 0 |
| wyuczone z własnych danych | model ciała; mapa komenda → enkoder; granica i próg wykrywania zmian światła; skala pewności (własny błąd z dzieciństwa); położenie kamery w części 2d |
| z symulatora, tylko do oceny | punkt na chwytaku (maska), cel z wylosowanej konfiguracji, obie gałęzie, 3D, prawdziwa geometria (kontrola uprzywilejowana) |

## 8. Czego to nie mówi

- **Wybór A/B** sprawdzono na robotach 212–223, które były już oglądane w etapie 5. Świeże były pary, a nie roboty. Modele i kryteria zamrożono wcześniej.
- **Pary bez kontaktu z przedmiotami.** Ewaluator odrzucał pary, w których gałąź trąciła klocek, bo wtedy starty nie byłyby identyczne.
- **Serwo wizualne** dostało na każdy cel 12 dodatkowych interakcji próbnych, których W5c nie potrzebuje.
- **Cele tylko 2D,** podane jednym pikselem.
- **Zmiana lamp** zawsze w oknie nieruchomym; renderer bez szumu.
- **Tylko symulacja,** jedna kamera bez zniekształceń.

## 9. Przebieg, budżet, błędy

**Oś czasu (21.12)**

| kiedy | co |
|---|---|
| 08:32–08:44 | część 1 i zapis modeli (tylko CPU; modele zgodne z etapem 5 co do bitu) |
| 08:38–08:43 | pilotaż części 3 (198, 199; 48 par) |
| 08:46 | dopisek 6, commit `6c1bd82d` |
| 08:47–09:18 | egzamin części 3 (212–223) |
| 09:02 | dopisek 7, commit `924dc868` |
| 09:17–11:01 | pakiet A na 224–235 z geometrią |
| 09:33 | dopisek 8, commit `b9498143` |
| 11:02–11:12 | część 2d na 224–235 |

**Koszt:** ok. 3,2 h obliczeń z 4,5 h, 0 USD (`logs/E28/e285/budzet.md`). Bez zamykania innych programów.

**Zmiany po pilotażach, zapisane przed egzaminami**
- **Identyczny start gałęzi:** w pilotażu obraz startowy różnił się w paru pikselach, bo klocki jeszcze osiadały. Teraz świat osiada 3 s, a para liczy się tylko przy starcie identycznym co do piksela.
- **Reguła stopu przy sięganiu** dla wszystkich ramion.
- **Próg wykrywania zmian światła:** pierwotny wyszedł 0,03 px i model był pusty. Zamieniony na podział Otsu.
- **Szacowanie położenia kamery:** pierwsza wersja pogarszała wyniki. Druga dopasowuje model ciała do obrazu.

**Mój błąd:** test szacowania kamery uruchomiłem 7 procesami naraz, gdy pakiet A zajmował 4. Przez ok. 20 s przekroczyłem limit 5 procesów. Potem pilnowałem limitu.

**Zabezpieczenia:** punkty kontrolne dzieciństwa co 15 min, zapis sesji po każdej parze i celu, strażniki limitu czasu.
