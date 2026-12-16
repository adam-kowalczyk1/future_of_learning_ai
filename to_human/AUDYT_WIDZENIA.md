# Audyt widzenia robota, E9–E22 (16.12.2026)

Sprawdzony kod, bez zmian w architekturze. Prawdziwe próby pokazane oczami robota: `to_human/AUDYT_WIDZENIA.html`.

## Odpowiedź
**Robot nie widzi.** W żadnym eksperymencie z pchaniem nie ma kamery, obrazu ani rozpoznawania przedmiotów. Program odczytuje położenie klocka wprost z symulatora, dodaje losowy szum i podaje robotowi trzy liczby. Opis „szum jak z kamery” w naszym kodzie oznacza tylko to.

Wyniki E9–E22 mówią więc o uczeniu się **ruchu i planowania przy gotowym, prawie idealnym wzroku**. Nie mówią nic o widzeniu.

---

## 1. Co dokładnie robot dostaje
| kto | co dostaje | źródło |
|---|---|---|
| **model ruchu** | 8 liczb: położenie klocka (x, y), kierunek pchnięcia (2), ustawienie klocka wobec pchnięcia (2), punkt styku, długość pchnięcia | obliczone z odczytu i z własnego ruchu |
| **nauka** | 3 liczby po pchnięciu: przesunięcie do przodu, w bok i obrót | różnica dwóch odczytów |
| **planista** (od E19) | odczyt klocka, jego obrys, cel, strefy zakazane, mapa zasięgu ramienia | dokładne współrzędne od nas |

Odczyt klocka (`obs()` w `src/sim/pchanie.py:148`) to prawdziwy stan plus szum: 1,5 mm na każdą oś i 1° na kąt. Szum jest niezależny przy każdym odczycie, bez stałego przesunięcia, zgubionych klatek i zasłonięć.

| eksperymenty | co innego na wejściu |
|---|---|
| E9, E10, E15–E17, E19–E22 | tylko powyższe liczby |
| E13 (rozpoznanie) | dodatkowo odczyt dotkniętych znaczników i czas ruchu, też z symulatora |
| E14 | inna gra, w której robot dostaje symbole: cechy klocków i stan lampy. Bez obrazu |
| E18-0 | dodatkowo syntetyczny dźwięk i obciążenie napędów, policzone z sił symulatora |
| E11, E12 | w repozytorium nie ma ich wyników ani kodu uruchomieniowego, więc nie ma czego sprawdzać |

## 2. Piksele czy współrzędne?
**Współrzędne z symulatora.** W skryptach E9–E22 nie ma ani jednego wywołania renderera. Używają go tylko dwa starsze skrypty do filmów dla człowieka (`podglad.py`, `podglad_E5b.py`).

## 3. Co obliczamy za robota
1. **Wykrycie klocka, jego położenie i kąt.**
2. **Wspólny układ współrzędnych** kamery, stołu i ramienia. Kalibracja jest idealna.
3. **Osiem cech pchnięcia,** w tym wiedzę, że klocek obrócony o pół obrotu wygląda tak samo.
4. **Połączenie „przed” i „po”** w jedno doświadczenie.
5. **Chwilę, w której klocek się zatrzymał, i to, czy spadł.** Obie informacje bierzemy z prawdziwego stanu symulatora.
6. **Ruch ramienia do zadanego punktu i mapę zasięgu.**
7. **Obrys klocka.** Planista zna go dokładnie, także w nowych światach.
8. **Cel, strefy zakazane i sposób liczenia kosztu.**
9. **Rodzaj ruchu.** Robot wybiera tylko kąt, punkt styku i długość pchnięcia.
10. **Ustawienie klocka od nowa** po zepchnięciu.

Robot uczy się sam tylko jednego: jaki skutek ma pchnięcie. W E21 także tego, że w świecie coś ukrytego się zmieniło.

## 4. Czy używa wirtualnej kamery?
**Nie.** Obrazy ramienia w wersji HTML zrobiłem tylko na potrzeby tego audytu.

## 5. Rozdzielczość, FPS i opóźnienie
| | stan obecny |
|---|---|
| rozdzielczość | brak obrazu; odpowiednikiem jest szum 1,5 mm i 1° |
| liczba odczytów | **2 na pchnięcie**: przed i po. Pchnięcie z powrotem ramienia trwa w symulacji średnio 2,7 s (18 pchnięć z odtworzonych prób), czyli ok. 0,7 odczytu na sekundę |
| opóźnienie | 0; odczyt jest natychmiastowy, gdy klocek już stoi |
| obraz w trakcie ruchu | brak, robot nie wie, co działo się między odczytami |

To ma dobrą stronę: klocek stoi podczas odczytu, więc prawdziwa kamera nie musi być szybka.

## 6. Co przestałoby działać po podłączeniu prawdziwej kamery do SO-101
**Nie zadziałałoby od razu:**
- **Cały odczyt klocka.** Nie mamy programu, który z obrazu robi położenie i kąt.
- **Wspólny układ współrzędnych.** Trzeba skalibrować kamerę, stół i ramię. Kamera na nadgarstku rusza się razem z ramieniem.
- **Wykrywanie, że klocek stanął albo spadł.** Dziś mówi to symulator.
- **Obrys klocka, cel i strefy zakazane.** Trzeba je zmierzyć albo rozpoznać.
- **Ustawianie klocka po zepchnięciu.** W symulatorze dzieje się samo.

**Działałoby gorzej:**
- **Szum byłby inny.** Prawdziwe błędy utrzymują się w czasie: stałe przesunięcie, cień, zniekształcenie obiektywu. E21 pokazało, że przy takim szumie robot zawsze tworzy zbędną zmienną (24 z 24 żyć).
- **Nauczony model ruchu.** Powstał na fizyce symulatora i modelu ramienia SO-ARM100. Na prawdziwym ramieniu robot musiałby zebrać doświadczenia od nowa.
- **Pozycja końcówki.** W symulatorze ruch ramienia jest dokładny, z wyjątkiem napędu, który sami osłabiamy. Luzy i ugięcia nie są modelowane.

**Zostałoby bez zmian,** gdyby ktoś dostarczył x, y i kąt z podobną dokładnością: nauka skutków, planista i mechanizm CREATE. Nie sprawdziłem tego na sprzęcie.

**Kamera OV9281 (czarno-biała, szeroki kąt 148°):** z wysokości 20 cm jeden piksel w środku obrazu to ok. 0,4 mm na stole. To szacunek z parametrów przy założeniu 1280 pikseli szerokości i równomiernej skali kątowej. Rozdzielczość nie powinna więc być główną przeszkodą. Trudniejsze będą zniekształcenie, kalibracja i zasłanianie przez chwytak. Nie wiem, czy kamera na nadgarstku widzi cały stół z pozycji spoczynkowej.

## 7. Świat oczami robota
`to_human/AUDYT_WIDZENIA.html`: cztery prawdziwe próby z E21 krok po kroku. Obok siebie jest widok dla człowieka, mapa planisty i osiem liczb modelu ruchu. Wynik każdej odtworzonej próby zgadza się z zapisem. To pierwsze ziarno, pierwszy świat i pierwsza konfiguracja, bez wybierania udanych; dwie próby są udane, dwie nie.

---

## Co z tego wynika dla wcześniejszych wniosków
- **Nachylenie stołu i długość klocka są „ukryte” tylko przez nasz wybór.** Nachylamy grawitację, a nie stół. Prawdziwa kamera mogłaby zobaczyć i przechył, i długość. Ukryte z natury są tarcie, masa i siła napędu. Dla E20 i E21 to ograniczenie, które trzeba dopisać do wniosków.
- **Niespójność:** w światach z czterema właściwościami planista zna długość klocka z obrysu, a model ruchu jej nie dostaje i musi ją odgadnąć.
- **Werdykty się nie zmieniają.** Dotyczą porównań robotów z tym samym wejściem.
- **Nazewnictwo:** w raportach nie należy pisać, że robot „widzi” klocek. Dokładniej: „dostaje jego położenie z szumem”.

## Jak sprawdzono
Przeszukałem skrypty E9–E22 i kod świata pod kątem renderera, obrazu i odczytów stanu oraz odtworzyłem cztery próby. Kod audytu: `scripts/AUDYT_widzenie.py`, dane: `logs/AUDYT/widzenie.json`.
