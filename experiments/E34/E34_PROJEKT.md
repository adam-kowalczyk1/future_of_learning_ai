# E34: ramię patrzy i łapie rysik, sieć neuronowa uczona od zera w symulacji

Projekt, 2026-12-26 14:57. **Nic nie uruchomiono.** Zlecenie: ramię SO-101 ma z obrazu kamery złapać biały rysik podany ręką, gdziekolwiek on jest, na bieżąco poprawiać błędy; sieć neuronowa, bez ręcznie pisanego algorytmu.

## Zasada

Jedna mała sieć. Co 0,1 s dostaje obraz i odczyty sześciu napędów, oddaje mały ruch sześciu napędów. Nie dostaje położenia rysika, modelu ramienia ani planu chwytu.

| Co | Kto to daje |
|---|---|
| Rozpoznanie rysika, dojazd, ustawienie i zaciśnięcie chwytaka, ponowienie próby | sieć, wyuczone od zera |
| Ocena próby w symulacji (bliżej / złapany / upuszczony / uderzona ręka) | program; zna prawdę z symulatora, sieć widzi tylko punkty |
| Bezpieczne granice ruchu, kolejność trudności | program |

Metoda: uczenie ze wzmocnieniem z obrazu (rodzina SAC). Pierwowzór: Squint (arXiv 2602.21203): SO-101 uczony od zera z obrazu, 15 min na jednej karcie RTX 3090, 96% w symulacji i 73 z 80 prób na prawdziwym ramieniu. **Różnice:** tam klocki i puszki, nieruchome, tylko kamera na nadgarstku, obraz 16×16. Cienkiego ani ruchomego przedmiotu tam nie było, więc wynik nie przenosi się wprost.

## Kamery

- **D415 nieruchoma, kolor:** widzi całe miejsce pracy i mówi, gdzie jest rysik. Z ok. 0,6 m obejmuje ok. 0,8 m szerokości [z kąta 69°], więc rysik 9 mm ma ok. 7 px przy 640 px szerokości, ale tylko ok. 1,4 px przy 128 px.
- **OV9281 na nadgarstku, czarno-biała:** ostatnie centymetry, gdy chwytak zasłania rysik nieruchomej kamerze.
- Głębia D415 nieużywana: źródła podają minimum od 0,16 do 0,45 m, a na tym Macu widać na razie albo kolor, albo głębię.
- Pilotaż porówna: sama D415 wobec obu kamer.

## Etapy nauki (następny dopiero po zaliczeniu poprzedniego)

1. Rysik nieruchomy w powietrzu, trzymany przez uproszczoną dłoń, blisko chwytaka.
2. Rysik w dowolnym miejscu w zasięgu i pod różnym kątem.
3. Dłoń powoli się rusza, do 5 cm/s.
4. Rysik ucieka albo wypada: ramię ma spróbować jeszcze raz w tej samej próbie.
5. Rysik leży na stole.

W każdej próbie losowane: światło, tło, kolory, położenie kamer, grubość i długość rysika, tarcie, siła i opóźnienie napędów.

**„Gdziekolwiek”** znaczy: w zasięgu ramienia i pod kątem, pod którym chwytak da się ustawić. SO-101 ma 5 ruchów i chwytak, więc części ustawień nie osiągnie.

## Poprawianie błędów

1. **W trakcie ruchu:** nowa decyzja 10 razy na sekundę z nowego obrazu.
2. **Po chybieniu:** ponowna próba, ćwiczona w etapie 4.
3. **Nauka na własnych błędach:** po zmianie (przesunięta kamera, cieńszy rysik, słabszy napęd) sieć dalej uczy się na swoich próbach. Porównanie: ta sama sieć zamrożona.

## Sprawdzian (szkic; zamrożony przed egzaminem)

- Zaliczone: rysik w chwytaku przez 1 s po puszczeniu przez dłoń, bez uderzenia dłoni, w 10 s.
- Progi: etap 2 co najmniej 80%, etap 3 co najmniej 60%, na nowych położeniach i wyglądach, 3 niezależne nauki.
- Kontrole: ruch losowy; ta sama sieć z zasłoniętym obrazem (musi wypaść dużo gorzej, inaczej nie patrzy).

## Ryzyka

- **Brak pierwszego chwytu.** W E26 robot w 2000 ruchach ani razu nie utrzymał uniesienia. Stąd punkty za zbliżanie, start blisko rysika i bardzo dużo prób.
- **Mały obraz gubi rysik.** Stąd druga kamera i większy obraz.
- **Biały rysik na białym tle:** może być niewidoczny nawet dla człowieka; tło będzie losowane, na prawdziwym stole potrzebne ciemniejsze.
- **Symulacja to nie rzeczywistość.** Prawdziwe ramię to osobny etap i osobna zgoda.

## Obliczenia

Zmierzone 26.12, 3 procesy naraz: obraz 64×64 bez cieni 238/s na proces (z cieniami 60/s); fizyka ok. 380 razy szybsza od rzeczywistości na 1 rdzeniu. Wąskim gardłem jest obraz. Milion obrazów przy 5 procesach to ok. 14 min samego rysowania, o ile szybkość się utrzyma; czas nauki sieci niezmierzony.

- **Pilotaż na Macu, 0 USD, do 5 procesów, limit 3 h:** scena z rysikiem i dłonią, testy, pomiar czasu nauki, etap 1.
- **Bramka:** etap 1 co najmniej 50% na nowych położeniach. Bez tego nie idę dalej, tylko opisuję przyczynę.
- **Potem** decyzja: dalej Mac czy wynajęta karta NVIDIA. Kod Squint i jego symulator wymagają NVIDIA (na Macu bez liczenia na karcie). Cena do sprawdzenia i osobnej zgody.
