# E28, etap 5: W5c na 8 z 12 robotów i audyt W5c

21.12.2026. Prerejestracja: dopisek 5 (`6ee7331a`, progi i tezy) i dopisek 5c (`4406b183`, dokończenie tym samym modelem i punkty kontrolne). Liczby z `logs/E28/w5c/`, `logs/E28/analiza_w5c.json`, `logs/E28/w5c/audyt.json` i `logs/E28/w5c/sprawdzenie.json`. Kluczowe liczby przeliczyłem drugi raz osobnym kodem (`sprawdzenie_w5c.py`) z zapisanych przewidywań, a nie z plików wyników.

## Krótko

- **Bieg nadal niepełny: 8 z 12 robotów** (212–219).
  - Roboty 220–223 doszły do 133–136 z 200 odcinków dzieciństwa. Zatrzymałem je przy granicy budżetu 7 h, bo GPU znowu zajął Blender. Ich punkty kontrolne są na dysku.
  - Według prerejestracji E1c, E3c, E8c i E9c są więc **NIEROZSTRZYGNIĘTE (bieg niepełny: 8/12)**. Liczby poniżej są opisowe.
- **Na 8 robotach obraz z etapu 4 się utrzymuje.** Poza zakresem dzieciństwa (T3) W5c myli się o 24,8 px (przedział 95%: 20,3–30,3), MLP o 40,3 px (37,3–41,7). W5c jest lepszy u 8 z 8 robotów.
- Gdyby zastosować progi do 8 robotów (prerejestracja tego nie przewiduje), wszystkie cztery tezy wypadłyby POTWIERDZONE.
- **Audyt (sekcja 3):**
  - Współrzędne 3D uczeń liczy sam, z własnych torów, enkoderów i dopasowanego łańcucha. Z symulatora nie dostaje geometrii, ogniskowej ani położenia kamery.
  - Zaprogramowane są: klasa modelu (łańcuch 6 przegubów, kamera otworkowa ze środkiem w środku kadru), chwila zmiany lampy i reguła cienia.
  - W5c i MLP są oceniane na tych samych 300 punktach na test, bez odrzucania trudnych punktów. Na punktach bez tekstury W5c myli się nawet mniej niż na teksturowanych.
  - **Jedno zastrzeżenie co do uczciwości:** MLP uczył się bez filtra lampy. Część przewagi W5c może pochodzić z samego filtra.
- Do modelu ciała trafia ok. 10% narożników, które uczeń sam wybrał. Na egzaminie W5c przewiduje 100% punktów, w tym ok. 52% (T0) i 41% (T3) z błędem < 10 px.

## 1. Wyniki, 8 robotów (212–219), N = 1000

Średni błąd przewidywania punktu ciała po ruchu, w pikselach (obraz 480×640). W każdej komórce: mediana po 8 robotach i 95% przedział ufności tej mediany (bootstrap, 10 000 losowań, ta sama metoda co w prerejestracji). Przedziały poza E1c są opisowe: prerejestracja ich nie wymagała.

| Uczeń | T0 (jak w dzieciństwie) | T1 (stany niewidziane) | T2 (4–6 kanałów naraz) | T3 (poza zakresem) |
|---|---|---|---|---|
| W0: punkt stoi | 56,0 [51,6; 62,3] | 61,4 [55,7; 73,7] | 57,5 [53,7; 62,3] | 59,5 [58,3; 63,1] |
| W1: MLP | 30,0 [28,0; 33,3] | 30,2 [27,9; 46,4] | 29,3 [27,8; 32,2] | 40,3 [37,3; 41,7] |
| **W5c: łańcuch z obrazu** | **19,4 [15,5; 26,4]** | **25,2 [14,4; 27,4]** | **18,8 [16,3; 30,2]** | **24,8 [20,3; 30,3]** |
| kontrola: W1, przetasowane enkodery | 57,5 [54,7; 66,4] | 62,5 [56,7; 80,1] | 59,1 [55,4; 64,3] | 63,4 [60,3; 65,9] |
| kontrola: W5c, przetasowane enkodery | 56,5 [52,9; 63,8] | 62,5 [57,2; 74,4] | 56,8 [55,8; 63,2] | 62,9 [59,7; 64,2] |


Mediana błędu na punkt (mediana po robotach), T0 / T3:
- W0: 28,9 / 33,2 px;
- W1: 16,9 / 22,3 px;
- W5c: 9,6 / 13,8 px.

Rozrzut średniego błędu W5c na T3 między robotami: 19,7–31,4 px; u W1: 35,8–43,8 px.

| Teza (N = 1000) | Liczba na 8 robotach | Próg POTWIERDZONE / ODRZUCONE | Werdykt |
|---|---|---|---|
| E1c: W5c T3 < W1 T3 | mediana różnicy −15,8 px, przedział 95% [−20,3; −8,6]; W5c lepszy u 8 z 8 | przedział < 0 / > 0 | NIEROZSTRZYGNIĘTE (8/12) |
| E3c: W5c T3 / T0 | 1,19 [1,09; 1,43] | ≤ 3 / > 6 | NIEROZSTRZYGNIĘTE (8/12) |
| E8c: W5c T0 / W0 T0 | 0,33 [0,27; 0,52] | ≤ 0,5 / ≥ 0,75 | NIEROZSTRZYGNIĘTE (8/12) |
| E9c: kontrola, przetasowane / W0 | 1,01 [1,00; 1,04] | ≥ 0,9 / ≤ 0,6 | NIEROZSTRZYGNIĘTE (8/12) |

Jak sprawdziłem te liczby:
- Błędy przeliczone z zapisanych przewidywań zgadzają się z plikami wyników co do bitu: największa różnica 0,0 px.
- Drugi bootstrap, innym kodem (inne ziarno, 20 000 losowań), dał ten sam przedział E1c.
- Przy E8c górna granica przedziału (0,52) przekracza próg 0,5. Prerejestracja ocenia jednak samą medianę stosunku, nie przedział.

Różnice W5c − W1 na T3 dla każdego robota (px): −18,5, −20,3, −21,2, −12,6, −14,0, −8,6, −17,5, −7,0.

Przy N = 300 (pierwsze 60 odcinków tego samego dzieciństwa) przewaga jest mniejsza i niepewna. Średni błąd T0 / T3:
- W5c: 35,0 / 38,2 px;
- MLP: 34,9 / 45,6 px.

Różnica na T3: −7,1 px, przedział [−11,4; 5,9], czyli obejmuje zero. W5c potrzebuje więcej dzieciństwa niż MLP, żeby zyskać przewagę.

Kolejność przegubów z reguły zagnieżdżenia była trafiona u 5 z 8 robotów. Robot 217 miał trafioną kolejność, a wypadł najsłabiej. Robot 213 nie miał trafionej, a wypadł drugi najlepszy. Przy 8 robotach nie widzę związku.

## 2. Rysunki: co uczeń widzi i co przewiduje

1. **`logs/E28/w5c/wynik_T0_T3.svg`**: średni błąd każdego robota (kropki), mediana (kreska) i jej przedział 95% (jasny pas), osobno dla T0 i T3.
2. **`logs/E28/w5c/egzamin_T3.png`**: prawdziwe obrazy, które uczeń widzi na egzaminie T3, dla robota najlepszego (214), środkowego (212) i najgorszego (217) według W5c. Na każdym obrazie:
   - biały punkt: start punktu;
   - zielony: gdzie punkt naprawdę był po ruchu;
   - niebieski: przewidywanie W5c;
   - pomarańczowy: przewidywanie MLP.

   Widać też porażki. U robota 217 (stan 1) punkt na chwytaku przesuwa się daleko w prawo, a oba modele przewidują go w złym kierunku.
3. **`logs/E28/w5c/s{212..219}_n1000.png`**:
   - pięć klatek dzieciństwa oczami ucznia, z jego punktami pokolorowanymi członem, który sam przypisał;
   - sześć stanów egzaminu: biały start, zielona prawda, czerwony W5c, niebieski MLP.

Gdzie uczeń sam postawił punkty (co 10. odcinek, 8 robotów; kategorie z prawdy, tylko do oceny):

| miejsce | punkty |
|---|---|
| ramię | 7556 |
| przedmioty | 5616 |
| cień | 3783 |
| tło | 8258 |

Scena W5c, jak całe E28-B, nie ma lustra, wiatraczka ani trzymanego klocka (prerejestracja, część E28-B). Odbicie i elementy ruszające się razem z robotem badało tylko E28-A.

## 3. Audyt W5c (tylko odczyt plików i kodu)

### 3.1. Skąd są współrzędne 3D, którymi uczeń grupuje punkty w człony?

Wyłącznie z obliczeń ucznia (`w5z.przy_kazdym_czlonie` i `w5z.gestosc`):
1. Uczeń śledzi narożniki na własnym obrazie i ma własne enkodery.
2. Dopasowuje łańcuch 6 przegubów obrotowych do torów z pewną etykietą. Każdy tor dostaje przy tym własną głębokość. Ogniskowa kamery też jest wyuczona.
3. Dla każdego poruszonego toru i każdego członu k = 1…6 dobiera głębokość, przy której łańcuch najlepiej tłumaczy ruch tego toru. Łańcuch jest wtedy zamrożony.
4. Punkt 3D = piksel startowy toru cofnięty wzdłuż promienia kamery o tę głębokość (wyuczona ogniskowa, środek obrazu). Potem uczeń cofa ruch pierwszych k przegubów z odczytów enkoderów. Wychodzi położenie punktu w układzie członu k.
5. Człon toru to ten, przy którym punkt ma najwięcej sąsiadów (promień 2% mediany głębokości) z innych odcinków, czyli z innych póz.

Jednostki są umowne: skali całej sceny nie da się wyznaczyć z jednej kamery bez wzorca długości. Wiadomo tylko, że głębokości są dodatnie.

### 3.2. Czy uczeń sam odtwarza 3D, czy dostaje geometrię z symulatora?

Sam. W kodzie ucznia nie ma żadnego wywołania, które zwraca geometrię, maski, głębię ani pozy. Uchwyt ucznia `Zmysly` ma tylko `krok` i `obserwuj`, które zwracają:
- obraz RGB,
- zaszumione enkodery,
- komendę,
- czas.

Enkodery mają ukrytą permutację, znak, przesunięcie i skalę.

Geometria z symulatora jest używana tylko po stronie eksperymentatora:
- ustawienie kamery;
- wybór punktów egzaminu z prawdziwej maski ramienia;
- kategorie punktów (ramię, cień, przedmiot, tło) do opisu;
- prawdziwa kolejność przegubów do oceny.

Uczeń ma jednak **wbudowane założenia geometryczne**:
- ciało to łańcuch szeregowy 6 przegubów obrotowych;
- kamera jest otworkowa, bez zniekształceń;
- środek optyczny leży dokładnie w środku obrazu;
- kamera stoi nieruchomo względem podstawy przez całe dzieciństwo.

W symulatorze te założenia są dokładnie prawdziwe. Przy prawdziwej kamerze szerokokątnej (OV9281, 148°) zniekształcenia byłyby duże, a model ich nie ma.

### 3.3. Czy uczeń zna parametry kamery?

- **Położenie i orientacja kamery:** nie. Łańcuch żyje w układzie kamery, a osie i punkty na osiach są wyuczone.
- **Ogniskowa:** nie zna jej. Start to 640 px, potem wartość jest dopasowywana.
  - Wyuczone wartości: 544, 515, 633, 359, 523, 1321, 1083 i 811 px (roboty 212–219).
  - Prawdziwa wynosi 415,7 px i służy tylko do oceny.
  - Gdy głębokości punktów ramienia różnią się niewiele w porównaniu z odległością od kamery, większa ogniskowa przy większej odległości daje prawie ten sam obraz. Dlatego ogniskowa jest słabo wyznaczona i rozrzut nie dziwi.
- **Środek obrazu:** zna. Środek optyczny jest wpisany na stałe jako środek kadru. To założenie zaprogramowane, zgodne z symulatorem.

### 3.4. Czy uczeń wie, kiedy zmienia się oświetlenie?

Wie z budowy programu, a nie z własnej obserwacji.
- Na początku każdego odcinka kod dzieciństwa woła zdarzenie eksperymentatora: lampy na jedną klatkę zmieniają kierunek, potem wracają.
- Klatkę z tej chwili kod ucznia traktuje z góry jako „klatkę lampy”.
- Uczeń nie wykrywa zmiany sam i nie wie, w którą stronę przesunęła się lampa.
- W tej klatce ciało stoi, bo nie ma komendy ruchu. Dlatego przesunięcie narożnika oznacza „nie ja”.

Prawdziwy robot musiałby sam wykryć zmianę światła albo sam ją wywołać, np. włączając własną lampkę. Tego W5c nie robi.

### 3.5. Czy reguła odrzucania cieni jest zaprogramowana czy wyuczona?

Zaprogramowana: narożnik, który w klatce lampy przesunął się o ≥ 1 px, jest odrzucany z całego odcinka. Próg 1 px dobrałem ręcznie na robotach pilotażowych 198–199, z diagnostyką korzystającą z prawdy. Na robotach 212–223 nic nie stroiłem.

Na diagnostyce (robot 199, N = 300) reguła odrzuca:

| rodzaj punktu | odrzucone |
|---|---|
| cienie | 84,6% |
| ramię | 7,1% |
| przedmioty | 12,1% |
| tło | 41,6% |

Na 8 robotach test lampy odrzucił 30,3% narożników (mediana).

Zaprogramowane są też inne progi:
- **etykiety ruchu** (RUSZ 4 px, STOI 0,6 px, duża zmiana enkodera 0,1, „żadna” 0,005): ustalone na danych syntetycznych;
- **promień sąsiedztwa i próg liczby sąsiadów** do wyboru członu: ustalone na pilotach;
- **kontrola śledzenia „w przód i z powrotem”**: 3 px.

### 3.6. Czy liczba członów i ich kolejność są znane przed nauką?

- **Liczba przegubów:** zaprogramowana. Łańcuch ma dokładnie 6 przegubów, po jednym na kanał enkodera. Uczeń wie więc, że każdy kanał obraca jeden przegub.
- **Kolejność kanałów w łańcuchu:** wyuczona przez każdego robota, ale zaprogramowaną regułą zagnieżdżenia. Kanał, przy którego zmianie rusza się więcej punktów, leży bliżej podstawy. Trafiona u 5 z 8 robotów; dla pozostałych 4 nieznana, bo bieg niepełny.
- **Przypisanie punktu do członu (k = 0…6):** wyuczone z gęstości w 3D (3.1).

### 3.7. Czy W5c i MLP są oceniane na tych samych punktach?

Tak, i żaden punkt egzaminu nie jest odrzucany.
- U każdego robota w każdym teście jest 300 punktów. Prawda jest ta sama dla wszystkich uczniów (`te_same_punkty`: prawda u wszystkich 8 robotów).
- Średnia liczy się po wszystkich punktach.
- W5c daje przewidywanie każdemu punktowi, także takiemu, którego nigdy nie śledził: bierze najbliższe punkty swojego modelu ciała.
- Liczba przewidywań W5c równych „punkt stoi” (zapas na pusty model): 0.

Czy W5c nie zyskuje na trudnych punktach? Sprawdziłem dwa podziały.
- **Bez tekstury:** punkty egzaminu, w których uczeń nie wybrałby narożnika (odpowiedź Shi–Tomasi < 1% maksimum obrazu), pierwsze 6 stanów T0 i T3 u każdego robota, razem 184 punkty, średni błąd w px:

| punkty | n | W0 | W1 | W5c |
|---|---|---|---|---|
| bez tekstury | 108 | 61,2 | 41,9 | 20,9 |
| z teksturą | 76 | 61,8 | 37,6 | 28,2 |

W5c nie zyskuje na pomijaniu trudnych punktów. Na punktach, których nigdy by nie śledził, myli się nawet mniej, bo przewiduje je z sąsiednich punktów modelu ciała.
- **Według prawdziwego członu (T3):** średni błąd w px, mediana po robotach:

| prawdziwy człon | W0 | W1 | W5c |
|---|---|---|---|
| 0 (podstawa, nie rusza się) | 0,0 | 11,5 | 10,9 |
| 1 | 13,5 | 21,2 | 11,6 |
| 2 | 21,5 | 24,1 | 13,0 |
| 3 | 54,8 | 27,9 | 19,2 |
| 4 | 88,2 | 42,7 | 26,9 |
| 5 | 136,0 | 87,8 | 41,1 |
| 6 (szczęka) | 133,1 | 83,1 | 43,2 |

Słabość W5c: rusza punkty, które stoją. Na podstawie myli się o 11 px, gdzie „punkt stoi” daje 0. Na połowie punktów z najmniejszym ruchem W5c ma 12,4 px, a „punkt stoi” 9,9 px. Za to w ćwiartce z największym ruchem W5c ma 40,6 px, MLP 92,2, a „punkt stoi” 161,5.

Na pojedynczych punktach W5c jest lepszy od MLP w 69% (T0) i 70% (T3) przypadków.

Jedno zastrzeżenie dotyczy uczciwości porównania z MLP. **MLP (W1) uczy się na wszystkich torach dzieciństwa, bez filtra lampy.** W5c dostaje tory po teście lampy. W raporcie etapu 4 napisałem, że oba uczą się „na tych samych torach”. To prawda co do dzieciństwa, ale nie co do filtra. Część przewagi W5c może więc pochodzić z samego filtra, a nie ze struktury łańcucha. Rozstrzygnęłoby to dopiero „W1 na torach po teście lampy”, czyli nowy trening. Nie zrobiłem go, bo nie wolno było zaczynać nowego eksperymentu (propozycja w sekcji 5).

### 3.8. Ile punktów W5c zatrzymuje i umie przewidzieć?

Z narożników, które uczeń sam wybrał w dzieciństwie (N = 1000, 200 odcinków), mediana po 8 robotach:

| etap | % narożników (zakres po robotach) |
|---|---|
| narożniki wybrane przez ucznia | 100 |
| tor przeżył cały odcinek (kontrola w przód i z powrotem) | 47,1 (44,4–51,5) |
| przeszły test lampy | 69,7 (66,5–72,7) |
| przeżył cały odcinek i przeszedł test lampy | 35,1 (33,3–40,3) |
| poruszył się (≥ 1,5 px) i przeszedł test lampy (tory przerwane też się liczą) | 25,3 (23,6–26,5) |
| użyte do dopasowania łańcucha (pewna etykieta) | 2,9 (2,6–3,2) |
| w modelu ciała | 10,4 (2,6–11,5) |

Dwa ostatnie wiersze to osobne gałęzie, nie kolejne sita:
- **do dopasowania łańcucha:** tory z pewną etykietą;
- **do modelu ciała:** tory z jednoznacznym członem i dobrym dopasowaniem.

Na egzaminie W5c daje przewidywanie 100% punktów. Odsetek punktów przewidzianych z błędem < 10 px (mediana po robotach):

| uczeń | T0 | T3 |
|---|---|---|
| W0: punkt stoi | 30% | 27% |
| W1: MLP | 34% | 29% |
| W5c | 52% | 41% |

### 3.9. Wiedza zaprogramowana, wyuczona i pochodząca z symulatora

| Zaprogramowane (ja, przed nauką) | Wyuczone (uczeń, z danych) | Z symulatora lub od eksperymentatora |
|---|---|---|
| klasa modelu: łańcuch szeregowy 6 przegubów obrotowych, jeden na kanał | kolejność kanałów w łańcuchu (regułą zagnieżdżenia) | obrazy RGB 480×640 |
| kamera otworkowa bez zniekształceń, środek optyczny w środku kadru, kamera nieruchoma | osie i punkty na osiach przegubów, skala każdego kanału | zaszumione enkodery (z ukrytą permutacją, znakiem, przesunięciem i skalą), komendy, czas |
| śledzenie: narożniki Shi–Tomasi, przepływ DIS, kontrola „w przód i z powrotem” 3 px | ogniskowa kamery | program ruchów w dzieciństwie (eksperymentator zna prawdziwą permutację kanałów, żeby ominąć „dziurę” w zakresie ruchu) |
| moment zmiany lampy (start odcinka) i reguła cienia (≥ 1 px) | głębokość każdego toru | zdarzenie lampy: zmiana kierunku lamp na jedną klatkę |
| etykiety ruchu i ich progi, reguła zagnieżdżenia, reguła gęstości, 8 startów dopasowania | człon każdego toru, chmura punktów modelu ciała | ustawienie kamery (z losowym drganiem dla każdego robota) |
| sposób przewidywania na egzaminie (najbliższe punkty modelu, najbliższe kamerze) | wagi MLP (W1) | prawda tylko do oceny: punkty egzaminu z maski ramienia, kategorie punktów, prawdziwe człony, prawdziwa kolejność, prawdziwa ogniskowa |

Program ruchów w dzieciństwie korzysta z prawdziwej permutacji kanałów. Uczeń jej nie dostaje, ale dane, które zbiera, są przez nią ukształtowane. Tak było od etapu 2, dla wszystkich uczniów jednakowo.

W pliku `w5c.py` jest też starsza funkcja `W5c` (człony z grup sztywnego ruchu), a opis na początku pliku wciąż mówi o grupach. Bieg jej nie używa: `robot()` woła `uczen_W5c`, czyli W5z z członem z gęstości (dopisek 5).

## 4. Czego to nie mówi

- **To 8 robotów, a nie 12**, więc werdyktów nie ma. Przedziały ufności są tu szersze, niż byłyby przy 12.
- **Porównanie z MLP nie jest w pełni czyste:** MLP uczył się bez filtra lampy (3.7).
- **Założenia W5c są w symulatorze dokładnie prawdziwe:** kamera otworkowa, środek obrazu, nieruchoma kamera. Prawdziwa kamera je złamie.
- **Chwilę zmiany światła daje uczniowi program**, a nie jego własne oko (3.4).
- **Ogniskowa wychodzi od 359 do 1321 px, przy prawdziwej 416.** Model 3D ucznia jest więc spójny wewnętrznie i dobrze przewiduje obraz, ale nie jest wierną geometrią sceny.
- **Rzecz, która porusza się razem z ciałem** (trzymany przedmiot, element sztywno przymocowany do chwytaka), byłaby dla tej metody nieodróżnialna od ciała: test lampy jej nie odrzuci, a gęstość 3D przypisze ją do członu. W scenie W5c takich rzeczy nie ma, więc tego tu nie mierzę.

## 5. Co dalej (propozycje, nic nie uruchomione)

1. **Dokończenie robotów 220–223 z punktów kontrolnych** (133–136/200 odcinków). Model i progi bez zmian, jak w dopisku 5c. Przy wolnym GPU ok. 30 min, przy zajętym 60–90 min. Wymaga Twojej zgody na czas ponad 7 h. Dopiero wtedy werdykty z 12 robotów.
2. **Kontrola uczciwości: W1 na torach po teście lampy.** Ten sam MLP, te same tory co W5c. Mówi, ile przewagi W5c daje sam filtr. To nowy trening, więc najpierw dopisek do prerejestracji.
3. **Wykrywanie zmiany światła przez samego ucznia** (albo zmiana światła wywołana przez niego) zamiast chwili podanej przez program. To już nowy eksperyment.

## 6. Przebieg biegu, błędy, koszt

| kiedy (wg zegara systemowego) | co |
|---|---|
| 20.12, 17:29:18 | start dokończenia 216–223 (launchd, 4 naraz) |
| 18:01:20 | wstrzymałem własne procesy: GPU zajęte w 100% przez inne programy, symulacja szła ok. 1 odcinek na minutę |
| 19:22 | restart komputera zabił wstrzymane procesy; punkty kontrolne 216–219 (34–37/200 odcinków) przetrwały |
| 20:52 | nowe zadanie czeka na wolne GPU (< 40% przez 3 minuty) |
| 21.12, 00:13:46 | GPU wolne, start; 216–219 wznowione z punktów kontrolnych |
| 00:44 | 216–219 gotowe, start 220–223 od zera |
| ok. 00:55 | Blender znów zajmuje GPU (88–98%); tempo spada z ok. 7 do 2,2 odcinka na minutę |
| 00:59 | przesunąłem własny limit z 01:33:46 na 01:38:46 (w granicy 7 h) |
| 01:30:26 | zatrzymałem 220–223 zaraz po ich trzecim punkcie kontrolnym, bo do limitu nie zdążyłyby do następnego |

**Punkty kontrolne zadziałały.**
- Wznowienie 216–219 odtworzyło świat od początku. Enkodery zgadzały się bit w bit z zapisanymi: przy niezgodności program przerwałby się z „odtworzenie rozjechane”, a w logu nie ma żadnego błędu.
- Wyniki 216–219 mieszczą się w zakresie robotów 212–215.
- Ograniczenie: w `dane_s216…219.npz` pole `czas_sym_s` obejmuje tylko część po wznowieniu.

**Błędy i odstępstwa.**
- Nie zamknąłem żadnego Twojego programu.
- Jedyna zmiana w trakcie: przesunięcie i potem wcześniejsze użycie mojego własnego limitu czasu. Model, progi i kod ucznia bez zmian.
- Korekta raportu etapu 4: zdanie, że W1 i W5c uczą się „na tych samych torach”, było nieścisłe (3.7).

**Koszt obliczeń:**
- przed tym poleceniem: 4,9 h;
- teraz: test punktu kontrolnego ok. 4 min, bieg 17:29–18:01 32 min, bieg 00:13:46–01:30:26 77 min, analiza, audyt, kontrola i rysunki ok. 1 min;
- **razem ok. 6,8 h z 7 h**, najwyżej 4 procesy robotów naraz, 0 USD.
