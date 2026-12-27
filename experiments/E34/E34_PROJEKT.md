# E34: ramię patrzy i łapie rysik, sieć neuronowa uczona od zera w symulacji

Projekt, 2026-12-26 14:57. zmieniony 2026-12-26 15:02 (nasze metody, znikanie rysika). **Nic nie uruchomiono.** Zlecenie: ramię SO-101 ma z obrazu kamery złapać biały rysik podany ręką, gdziekolwiek on jest, na bieżąco poprawiać błędy; sieć neuronowa, bez ręcznie pisanego algorytmu.

## Zasada

Jedna mała sieć z krótką pamięcią (kilka ostatnich sekund). Co 0,1 s dostaje obraz, odczyty sześciu napędów i wiedzę o własnym ciele (niżej), oddaje mały ruch sześciu napędów. Nie dostaje położenia rysika, wymiarów ramienia z symulatora ani planu chwytu.

| Co | Kto to daje |
|---|---|
| Rozpoznanie rysika, dojazd, ustawienie i zaciśnięcie chwytaka, ponowienie próby | sieć, wyuczone od zera |
| Ocena próby w symulacji (bliżej / złapany / upuszczony / uderzona ręka) | program; zna prawdę z symulatora, sieć widzi tylko punkty |
| Bezpieczne granice ruchu, kolejność trudności | program |

Metoda: uczenie ze wzmocnieniem z obrazu (rodzina SAC). Pierwowzór: Squint (arXiv 2602.21203): SO-101 uczony od zera z obrazu, 15 min na jednej karcie RTX 3090, 96% w symulacji i 73 z 80 prób na prawdziwym ramieniu. **Różnice:** tam klocki i puszki, nieruchome, tylko kamera na nadgarstku, obraz 16×16. Cienkiego ani ruchomego przedmiotu tam nie było, więc wynik nie przenosi się wprost.

## Nasze metody w tym zadaniu

| Metoda | Co u nas pokazała | Jak jej używam |
|---|---|---|
| **Wiedza o własnym ciele** (jednostki C, E31) | po zmianach +2,4 celu na 40 ruchów wobec klasycznego serwa, po utracie napędu +3,0; POTWIERDZONE | ramię najpierw rusza się samo i uczy się, co robi każda komenda; sieć dostaje na wejściu „ten ruch przesunie mój chwytak w obrazie tak”. Po zmianie poprawia się w kilka ruchów, bez nowej nauki całej sieci |
| **Tylko różnica przewidywań** („kotwica”, E30) i douczanie ciała w trakcie życia (E33) | +4,0 celu po zmianie napędów; błąd położenia mniejszy o ok. 36%; POTWIERDZONE | ciało mówi, o ile chwytak się przesunie, a nie gdzie jest; douczane na bieżąco |
| **Zamiar i nauka na własnych porażkach** (FLOWER, E26.1C) | w świecie 2D, gdzie kredkę trzeba chwycić: 13 z 24 światów, 12 innych reguł 0 z 24. Na robocie powtarzalna sytuacja: 5 z 16 żyć zamiast 1 z 16 (NIEROZSTRZYGNIĘTE) | to samo położenie rysika powtarzane kilka razy; prawie udane próby są punktem startu następnych. Zaliczone dopiero trzymanie przez 1 s, bo wcześniej nagradzałem podrzucanie |

**Czego nie biorę, bo u nas nie pomogło:** pamięć dawnych światów (E31), odruch „stój, gdy nie widzisz” (E32), sama ciekawość (FLOWER, E26).

**Granice:**
- Wyniki C dotyczyły prowadzenia punktu na chwytaku do celu na obrazie, nie chwytania.
- C musi widzieć punkt na własnym chwytaku. W nauce dostanie go z symulatora z zakłóceniami i zasłonięciami jak w prawdziwym śledzeniu, a egzamin użyje prawdziwego śledzenia obrazu.
- Ciało nie powie, gdzie jest rysik trzymany przez człowieka. Powie tylko, gdzie jest chwytak i jak własny ruch zmienia widok z nadgarstka.

**Porównanie:** A = zwykła sieć z obrazem, odczytami i pamięcią; B = A z naszymi metodami. Te same próby i ten sam czas. Jeśli B nie jest lepsze, piszę to wprost i zostaje prostsze A.

## Gdy rysik zniknie z kadru

Nie wpisuję gotowego odruchu; sieć ma się tego nauczyć z prób, w których rysik celowo znika:

1. **Zasłoni go chwytak albo dłoń** na 0,5–2 s: dokończyć ruch na podstawie tego, co było widać przed chwilą.
2. **Ręka wyjdzie poza kadr i wróci w innym miejscu:** nie gonić na ślepo, rozejrzeć się kamerą na nadgarstku, po powrocie rysika podjechać od nowa.
3. **Rysik nie wróci:** ustawić się tak, żeby widzieć jak najwięcej, i czekać spokojnie.

Skąd sieć wie, że to dobre: punkty za ponowne zobaczenie i złapanie rysika, kara za szybki ruch na ślepo i za dotknięcie dłoni. Pamięć kilku sekund mówi jej, gdzie rysik był i w którą stronę uciekał. D415 stoi nieruchomo, więc rozglądać się może tylko kamera na nadgarstku.

## Kamery

- **D415 nieruchoma, kolor:** widzi całe miejsce pracy i mówi, gdzie jest rysik. Z ok. 0,6 m obejmuje ok. 0,8 m szerokości [z kąta 69°], więc rysik 9 mm ma ok. 7 px przy 640 px szerokości, ale tylko ok. 1,4 px przy 128 px.
- **OV9281 na nadgarstku, czarno-biała:** ostatnie centymetry, gdy chwytak zasłania rysik nieruchomej kamerze.
- Głębia D415 nieużywana: źródła podają minimum od 0,16 do 0,45 m, a na tym Macu widać na razie albo kolor, albo głębię.
- Pilotaż porówna: sama D415 wobec obu kamer.

## Etapy nauki (następny dopiero po zaliczeniu poprzedniego)

1. Rysik nieruchomy w powietrzu, trzymany przez uproszczoną dłoń, blisko chwytaka.
2. Rysik w dowolnym miejscu w zasięgu i pod różnym kątem.
3. Dłoń powoli się rusza, do 5 cm/s.
4. Rysik znika z kadru (trzy przypadki wyżej).
5. Rysik ucieka albo wypada: ramię ma spróbować jeszcze raz w tej samej próbie.
6. Rysik leży na stole.

W każdej próbie losowane: światło, tło, kolory, położenie kamer, grubość i długość rysika, tarcie, siła i opóźnienie napędów.

**„Gdziekolwiek”** znaczy: w zasięgu ramienia i pod kątem, pod którym chwytak da się ustawić. SO-101 ma 5 ruchów i chwytak, więc części ustawień nie osiągnie.

## Poprawianie błędów

1. **W trakcie ruchu:** nowa decyzja 10 razy na sekundę z nowego obrazu.
2. **Po chybieniu:** ponowna próba, ćwiczona w etapie 5.
3. **Po zmianie** (przesunięta kamera, słabszy napęd): najpierw w kilka ruchów poprawia się wiedza o ciele, potem wolniej sama sieć na swoich próbach. Porównanie: to samo ramię bez tej nauki.

## Sprawdzian (szkic; zamrożony przed egzaminem)

- Zaliczone: rysik w chwytaku przez 1 s po puszczeniu przez dłoń, bez uderzenia dłoni, w 10 s.
- Progi: etap 2 co najmniej 80%, etap 3 co najmniej 60%, etap 4 co najmniej 50% złapanych po powrocie rysika, na nowych położeniach i wyglądach, 3 niezależne nauki.
- Kontrole: ruch losowy; ta sama sieć z zasłoniętym obrazem (musi wypaść dużo gorzej, inaczej nie patrzy); w etapie 4 sieć bez pamięci.

## Ryzyka

- **Brak pierwszego chwytu.** W E26 robot w 2000 ruchach ani razu nie utrzymał uniesienia. Stąd punkty za zbliżanie, start blisko rysika i bardzo dużo prób.
- **Mały obraz gubi rysik.** Stąd druga kamera i większy obraz.
- **Biały rysik na białym tle:** może być niewidoczny nawet dla człowieka; tło będzie losowane, na prawdziwym stole potrzebne ciemniejsze.
- **Symulacja to nie rzeczywistość.** Prawdziwe ramię to osobny etap i osobna zgoda.

## Obliczenia

Zmierzone 26.12, 3 procesy naraz: obraz 64×64 bez cieni 238/s na proces (z cieniami 60/s); fizyka ok. 380 razy szybsza od rzeczywistości na 1 rdzeniu. Wąskim gardłem jest obraz. Milion obrazów przy 5 procesach to ok. 14 min samego rysowania, o ile szybkość się utrzyma; czas nauki sieci niezmierzony.

- **Pilotaż na Macu, 0 USD, do 5 procesów, limit 4 h:** scena z rysikiem i dłonią, testy, pomiar czasu nauki, etap 1 dla A i B. Jedno ziarno na wariant, więc to tylko sprawdzenie, czy działa, a nie dowód, który lepszy.
- **Bramka:** A lub B łapie w etapie 1 co najmniej 50% na nowych położeniach. Bez tego nie idę dalej, tylko opisuję przyczynę.
- **Potem** decyzja: dalej Mac czy wynajęta karta NVIDIA. Kod Squint i jego symulator wymagają NVIDIA (na Macu bez liczenia na karcie). Cena do sprawdzenia i osobnej zgody.

## Etap 2: jedyna kamera D415 na nadgarstku (dopisane 2026-12-26 ok. 16:55, nic nie uruchomiono)

Decyzja użytkownika: „Ja chciałem, żeby ta nowa D415 była na nadgarstku i była jedyną.” Kolejność też od użytkownika: najpierw dokończyć i sprawdzić wersję z dwiema kamerami.

- Kolor, pole widzenia 69° × 42° i migawka krocząca wg specyfikacji Intela; obudowa ok. 99 × 20 × 23 mm. Masa do zważenia (w wynikach wyszukiwania nie potwierdzona). Uchwytu dla SO-101 pod D415 nie znaleziono; są pod D405 i D435.
- Geometria (600 losowych startów, ziarno 31, bez zasłaniania, kamera w miejscu i kierunku obecnej kamery na nadgarstku): na starcie choć kawałek rysika jest w kadrze D415 w 9,8% prób, ponad połowa rysika w 3,3%. Dla obecnego obiektywu w symulacji: 16,8% i 9,3%.
- Wniosek: ramię musi najpierw samo się rozejrzeć. Obecny nauczyciel tego nie uczy, bo zna położenie rysika od razu. Potrzebny nowy nauczyciel, nagradzany też za trzymanie rysika w kadrze, i uczeń, który szuka, gdy nic nie widzi.
- Przed nauką: masa i kształt kamery w fizyce, położenie wg prawdziwego uchwytu (do czasu zdjęcia: miejsce obecnej kamery, z szerszym losowaniem), osobne kryteria zapisane przed oceną.

### D415: miejsce ze zdjęcia i pochylenie (2026-12-26 17:00)

- Użytkownik przysłał zdjęcie: D415 jest zamocowana w miejscu starej kamery. Porównanie ze zdjęciem „na oko”: ten sam kierunek patrzenia, ok. 1–2 cm wyżej. Do potwierdzenia jedną klatką z D415 (gdzie w kadrze są szczęki).
- W fizyce dodana obudowa (zderza się) i masa 72 g, niepotwierdzona, do zważenia. Kod: `scena.model(d415=True)`, `swiat2.py` (nauczyciel zna tylko to, co kamera już pokazała).
- Sama geometria, 1500 położeń, ziarno 33, bez zasłaniania: rysik w kadrze w pozie chwytu 37%, na starcie 5%. Po pochyleniu kamery o 25° bardziej w dół: 82% i 11%. O 40°: 88% i 17%.

### D415: ustawienie z prawdziwej klatki (2026-12-26 17:42)

- Nagranie z D415 na ramieniu (12 s, 1280×720, 15 klatek/s, USB 2 przez hub; plik tylko lokalnie). Obrys szczęk dopasowany w symulacji: biała szczęka zgodna w 96%, czarna w 73% (prawdziwa jest grubsza). Obiektyw koloru jest ok. 3 cm w bok od środka chwytaka, kamera patrzy o ok. 12° bardziej w dół, niż przyjęto ze zdjęcia.
- Geometria od nowa (1200 położeń, ziarno 33): rysik w kadrze w pozie chwytu 45%, blisko 26%, na starcie 8%. Pochylona o 10° więcej: 69%, 34%, 10%. Uczymy z ustawieniem, jakie jest.
- Prawdziwe tło jest trudniejsze niż w symulacji: podkładka z gęstym jasno-czarnym wzorem, biała kartka, biała szczęka. Przed nauką ucznia trzeba losować wzorzyste tła.

## Przejście na prawdziwe ramię (2026-12-27, ok. 10:21; nic jeszcze nie ruszyło)
- **Etap A, podgląd bez silników:** `podglad_ramie.sh` (`na_ramie.py`), uruchamia człowiek w Terminalu. Sieć `d415_r2` patrzy przez prawdziwą D415 i czyta kąty; pokazuje kółko tam, gdzie widzi rysik, i ruch, który by zrobiła. Na atrapie wysłane tylko odczyty zbiorcze (0x82), żadnego zapisu. Na nagraniu z 26.12 bez rysika sieć mówi „nie widzę” (wyjątek: pierwsza ciemna klatka, dziś pomijana).
- **Kąty:** kierunki sześciu stawów zgodne z krokiem 3 procedury R1; chwytak +45°. Zera pozostałych stawów przyjęte za wspólne [INFERRED], sprawdzi je podgląd.
- **Prędkość:** w symulacji przy 10°/s (dzisiejszy limit strażnika) 77,0% i 76,5% złapanych (ziarno robocze 7102, po 200 prób, limit 40 s, mediana ok. 11,5 s). Limitu prędkości nie trzeba podnosić.
- **Otwarte przed etapem B (silniki):** strażnik pozwala na ±8° od pozy włączenia, a sieć potrzebuje większego zakresu; ramię startuje z podpórki, a sieć z pozy gotowości; masa D415 na nadgarstku. Każda zmiana i każde uruchomienie silników za osobną zgodą użytkownika.
