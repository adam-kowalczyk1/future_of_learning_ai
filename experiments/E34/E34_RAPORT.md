# E34: ramię SO-101 łapie biały rysik z obrazu kamer (symulacja)

## Etap 1: dwie kamery (nieruchoma kolorowa i czarno-biała na nadgarstku)

Sprawdzian 2026-12-26 17:53–18:02, raz, na końcowej wadze `logs/E34/ruch3/siec_egzamin.pt`, po 1000 nowych prób na warunek, ziarno 5000. Progi zapisane przed pierwszą oceną ucznia (`E34_KRYTERIA.md`, commit 9bf87432).

| Sprawdzian | Wynik (95%) | Próg | |
|---|---|---|---|
| S1 blisko | 68,3% (65,4–71,2) | 50% | zaliczony |
| S2 gdziekolwiek w zasięgu | 75,8% (73,1–78,5) | 80% | **niezaliczony** |
| S3 dłoń do 5 cm/s | 74,1% (71,4–76,8) | 60% | zaliczony |
| S4 rysik znika na 0,5–2 s | 71,6% (68,8–74,4) | 50% | zaliczony |
| Zasłonięte obrazy | 0,0% (0 z 1000) | najwyżej połowa S2 | zaliczony: sieć naprawdę patrzy |
| 20°/s (bez progu, warunek gotowości) | 71,2% (68,4–74,0) | działa | działa |

**Wniosek: sieć łapie, ale główny próg S2 nie jest spełniony.** W S2: 13,5% prób kończy uderzenie w dłoń (zawsze zanim dłoń puści rysik), 5,3% upuszczenie, 5,4% brak chwytu w 12 s. Odsetki policzone drugi raz, osobno, z plików npz: zgodne.

Ograniczenia: jedno ziarno nauki, tylko symulacja; w S2 było 4 „wybuchy” fizyki na 1000 prób, liczone jako niezaliczone. Kamery z etapu 1 nie są docelowe.
Wcześniejsze nieudane podejście: `uczen1` (1–2%, oczy i ruch uczone naraz, za mało kroków). Przebieg: `budzet.md`.

## Etap 2: jedyna kamera D415 na nadgarstku

Ustawienie dopasowane do prawdziwej klatki z ramienia; szczegóły w `E34_PROJEKT.md`.

Sprawdzian 2026-12-26, raz, na końcowej wadze `logs/E34/d415_r1/siec_egzamin.pt`, po 1000 nowych prób na warunek, ziarno 6000, do 20 s na próbę. Progi zapisane wcześniej (`E34_KRYTERIA_2.md`, commit 91337bd6).

| Sprawdzian | Wynik (95%) | Próg | |
|---|---|---|---|
| S2 gdziekolwiek w zasięgu | 64,3% (61,3–67,3) | 80% | **niezaliczony** |
| S3 dłoń do 5 cm/s | 58,2% (55,1–61,3) | 60% | **niezaliczony** |
| Zasłonięty obraz | 0,1% (1 z 1000) | najwyżej połowa S2 | zaliczony: sieć naprawdę patrzy |
| 20°/s (bez progu, warunek gotowości) | 56,4% (53,3–59,5) | podawane | |

**Wniosek: sieć z jedną kamerą D415 łapie w większości prób, ale oba progi są niespełnione; nie nadaje się jeszcze na prawdziwe ramię.** W S2: 13,4% uderzenie w dłoń, 10,4% upuszczenie bez uderzenia, 11,8% koniec czasu bez puszczenia rysika przez dłoń, 0,1% inne. Odsetki policzone drugi raz z plików npz: zgodne. Program sprawdzianu podał też 19 „wybuchów” fizyki w S2. Jedno ziarno nauki, tylko symulacja.

### Diagnoza po niezaliczonym sprawdzianie (`diagnoza.py`, `diag_oczy.py`, ziarna robocze 7101 i 7102)
- Na tych samych 250 próbach nauczyciel łapie 94,8%, uczeń 58,0%. Zadanie jest więc wykonalne.
- Zawodzi patrzenie: gdy to nauczyciel kieruje ramieniem, oczy `d415_r1` mylą się (mediana) o 3 mm do 3 cm od rysika, 16 mm przy 3–6 cm, 32 mm przy 6–12 cm, choć rysik na klatkach jest wyraźny. Oczy z samego etapu patrzenia: 2, 13 i 27 mm.
- Nowe i znane wyglądy otoczenia dają podobny błąd, więc to nie wygląd jest główną przyczyną.
- 73% klatek pokazywało rysik już do 3 cm od chwytu, a nauka patrzenia trwała 18 min.

### Drugi sprawdzian: większe oko i dłuższa nauka (`d415_r2`)
2026-12-27 ok. 00:42–00:52, raz, na końcowej wadze `logs/E34/d415_r2/siec_egzamin.pt`, po 1000 nowych prób na warunek, ziarno 6100. Progi te same co poprzednio, zapisane przed nauką (`E34_KRYTERIA_2.md`, commit 6d003639).

| Sprawdzian | Wynik (95%) | Próg | |
|---|---|---|---|
| S2 gdziekolwiek w zasięgu | 85,5% (83,3–87,7) | 80% | **zaliczony** |
| S3 dłoń do 5 cm/s | 80,4% (77,9–82,9) | 60% | **zaliczony** |
| Zasłonięty obraz | 0,0% (0 z 1000) | najwyżej połowa S2 | zaliczony: sieć naprawdę patrzy |
| 20°/s (bez progu, warunek gotowości) | 83,0% (80,7–85,3) | podawane | |

**Wniosek: w symulacji sieć z jedną kamerą D415 spełnia wszystkie zapisane progi.** Mediana czasu udanej próby w S2: 4,9 s (przy 20°/s 7,3 s). Porażki w S2: 5,8% uderzenie w dłoń, 6,5% upuszczenie bez uderzenia, 2,2% inne (głównie koniec czasu). W S3 uderzenia w dłoń: 8,8%. Odsetki policzone drugi raz z plików npz: zgodne. „Wybuchy” fizyki: 4 w S2, 7 w S3, 9 przy 20°/s, liczone jako niezaliczone.

Ograniczenia: jedno ziarno nauki, tylko symulacja. Zmieniono naraz trzy rzeczy (większe oko, inny dobór klatek, dłuższa nauka), więc nie wiadomo, która pomogła. Pierwszy wynik (64,3% i 58,2%) zostaje. Przed prawdziwym ramieniem brakuje: przejściówki z prawdziwych enkoderów i klatek na wejścia sieci, uzgodnienia ograniczenia prędkości ze strażnikiem (dziś 10°/s, sieć sprawdzona przy 20°/s), masy D415 i osobnej zgody użytkownika.
