# E29, etap 1: prerejestracja

21.12.2026, 13:52 wg zegara systemowego. Zamrożone po pilotażach na robotach 198–199, przed jakimkolwiek wynikiem na robotach 212–235. Kod: `e29.py`, `e29_analiza.py`, `sprawdzenie_e29.py` w wersji z tego commitu. Projekt: `E29_PROJEKT.md`. Plan: `plans/E29.json` (walidator: PLAN OK).

Zgoda użytkownika: etap 1, limit 5 h obliczeń, 0 USD, ≤ 5 procesów. Trzy dodatkowe badania (`E29_DODATEK_PROJEKT.md`) są tylko zaprojektowane.

## Co zmieniłem względem projektu po pilotażach (przed egzaminem)

1. **Dwa warunki widzenia zamiast jednego.**
   - Pilotaż z własnym śledzeniem punktu (198–199, 3 okresy): robot gubi punkt o 10–36 px (mediana), czyli więcej niż próg trafienia 10 px. Wszystkie warianty są przy podłodze: 0–3 trafione cele na okres.
   - Dlatego **warunek główny (I)** to uprzywilejowany, idealny pomiar położenia punktu: ewaluator podaje prawdziwy piksel. Mierzy samą korektę ruchu. Reszta bez przywilejów: model ciała z własnych obrazów, bez XYZ i geometrii.
   - **Warunek W** (własne śledzenie z obrazu) idzie na podzbiorze: warianty A, B, C, E, roboty 224–235, okresy P0 i dwie pierwsze zmiany. Pokazuje koszt widzenia. Bez werdyktów.
   - Ponowne odnajdywanie punktu dopasowaniem fragmentu obrazu nie poprawiło śledzenia w pilotażu, więc jest wyłączone.
2. **24 roboty zamiast 12** w warunku I (212–235; modele W5c z E28 i E28.5, odtworzone co do bitu). Życie z idealnym pomiarem liczy się w kilkanaście sekund, więc stać nas na większą próbę.
3. **B (klasyczne serwo).** Start Jakobianu z regresji na dzieciństwie dawał błąd 67–99 px, więc go odrzuciłem. B to teraz: cały Jakobian obrazu w filtrze Kalmana, 6 ruchów próbnych na początku życia (liczone w budżecie), stan przechodzi między celami. Wersja z ruchami próbnymi przy każdym celu wypadła w pilotażu gorzej (11 wobec 17 trafionych).
4. **D (W5c uczony online).** Gradientem uczą się tylko parametry globalne: położenie modelu względem kamery (6), ogniskowa, skale kanałów (6), mapa komenda → enkoder. Bez powtórki dzieciństwa. To my wybraliśmy tę listę parametrów, znając rodzaje zmian.
5. **E (uczony korektor).** Jedna głowa zamiast zespołu 5. Brak wariantu E_pop (życia innych robotów): roboty mają różne ukryte odwzorowania kanałów, więc to byłoby inne pytanie.
6. **Bliźniak E bez zmian wchodzi już do etapu 1**, żeby odróżnić uczenie się uczenia od zwykłej praktyki.

## Świat, życie, budżet

- **Zadanie:** doprowadzić zaznaczony punkt chwytaka do celu w obrazie. Cel to piksel tego punktu przy wylosowanej komendzie, więc jest osiągalny.
- **Życie:** 9 okresów po 40 interakcji:
  - P0: świat z dzieciństwa;
  - Z1–Z4: cztery zmiany (kamera K1, napędy N1, kamera K2, napędy N2), w kolejności z kwadratu łacińskiego;
  - R0: powrót do świata z dzieciństwa;
  - R1: powrót do pierwszej zmiany;
  - X1: niewidziana kombinacja widzianych składników (jedna z kamer K1/K2 z jednymi z napędów N1/N2);
  - X2: nowa kamera i nowe napędy naraz.
- **Zmiany:** kamera obrócona o 15–35° wokół pola pracy i odsunięta ×0,85–1,15; napędy: wykonana komenda = g ⊙ c + b, g ∈ [0,6; 1,4], b ∈ [−0,1; 0,1]. Zmiany nie są zapowiadane.
- **Równy budżet:** każda wysłana komenda liczy się (ruchy próbne i zablokowane też). 40 na okres, ≤ 8 na cel, krok ≤ 0,4 na kanał. Te same starty i cele dla wszystkich wariantów.
- **Koniec celu:** odległość według ucznia ≤ 5 px albo 8 ruchów.

## Warianty i ustawienia (strojone tylko na 198–199, warunek I, 3 okresy, suma trafionych celów)

| wariant | opis | siatka → wybór |
|---|---|---|
| A | zamrożony W5c | — |
| B | serwo: Jakobian w filtrze Kalmana, bez modelu ciała | szum procesu 400 / 2500 / **10 000** / 40 000 / 160 000: 14 / 15 / 17 / 16 / 17 |
| C | W5c + liniowa reszta w filtrze Kalmana | 25 / 100 / **400** / 2500: 7 / 9 / 9 / 6 |
| D | W5c uczony po każdej interakcji | krok 1e-4 / **3e-4** / 1e-3 / 3e-3: 10 / 10 / 7 / 3 (optimum na krawędzi siatki: mniejszy krok zbliża D do A) |
| E | uczony korektor z historii (GRU 64, sen 3000 + 300 kroków po każdym okresie) | 3 ustawienia snu: 8 / 5 / 9, w granicach szumu; zostaje domyślne |
| E0 | E bez bazy W5c | jak E |
| Eaug | E + nagrania sztucznie przekształcone (11 sztucznych światów; wariant-sufit z wiedzą człowieka o rodzajach zmian) | jak E |
| Ebliz | E, którego życie nie zawiera zmian w okresach Z1–Z4 (ta sama praktyka i sen) | jak E |

## Miary

- **Główna:** G = liczba celów naprawdę osiągniętych (≤ 10 px według prawdy) w 40 interakcjach okresu.
- **Rozkład błędu** (na ruch):
  - widzenie: odległość punktu ucznia od prawdziwego;
  - przewidywanie: przewidziane przesunięcie wobec prawdziwego;
  - sterowanie: ile planer sam zostawił do celu.
- **Koszt:** czas decyzji, uczenia w ruchu i snu, liczba kroków uczenia, dane, z których korzysta wariant.

## Tezy główne

Warunek I, 24 roboty, pary po robocie, bootstrap mediany różnic (rng(0), 10 000), przedział 99% (Bonferroni na 5).

Trzy możliwe wyniki. POTWIERDZONE: cały przedział po stronie efektu. ODRZUCONE: cały przedział poniżej najmniejszego ważnego efektu δ, czyli wynik negatywny. NIEROZSTRZYGNIĘTE: wszystko inne. Brak istotnej przewagi sam w sobie niczego nie obala.

| teza | miara | POTWIERDZONE | ODRZUCONE (δ) |
|---|---|---|---|
| P1: robot nauczył się poprawiać błędy | E − A, średnie G z okresów zmian | przedział > 0 | przedział < +0,5 celu |
| P2: W5c + serwo lepsze od samego serwa | C − B, okresy zmian | przedział > 0 | przedział < +0,5 celu |
| P3: historia steruje decyzją i jej skutkiem | E, sondy: redukcja odległości przy zgodnej pamięci minus przy podmienionej (px) | przedział > 0 | przedział < +5 px |
| P4: uczenie się uczenia | E − bliźniak bez zmian, okres X2 | przedział > 0 | przedział < +1 cel |
| P5: brak zapominania | E, G(R0) − G(P0) | przedział > −1 cel | przedział < −1 cel |

Mniej niż 24 roboty: wszystko NIEROZSTRZYGNIĘTE.

**Sonda historii (P3).** Po życiu, poza budżetem; uczeń się z niej nie uczy. W każdym z czterech światów zmian 4 cele. Ten sam stan i cel, decyzja raz z pamięcią po tym świecie, raz z pamięcią po bliźniaczym świecie (K1↔K2, N1↔N2). Obie decyzje wykonane naprawdę z identycznego startu. Raportuję zmianę decyzji, zmianę przewidywania i zmianę skutku.

**Trzy rzeczy rozróżniane osobno:**
- **szybsza adaptacja:** w okresach zmian G w interakcjach 21–40 minus G w 1–20;
- **zapamiętanie sytuacji:** (E − bliźniak na R1) − (E − bliźniak na X2), czyli dodatkowa przewaga w sytuacji już widzianej;
- **uczenie się uczenia:** E − bliźniak na X2 (nowe wartości, niewidziana kombinacja); X1 pośrodku.

**Opisowo (95%, bez werdyktu):** pozostałe pary wariantów, sondy dla B, C, D, E0, Eaug, cele znane i nowe, warunek W, rozkład błędu, koszt.

**Bramka 1:** etap 2 ma sens, gdy P1 POTWIERDZONE albo Eaug − A > 0 (95%) na okresach zmian.

## Pilotaż (198–199, opisowo; nie służył do progów)

- **Próba generalna, warunek I, mediany G w okresach P0, Z1–Z4, R0, R1, X1, X2:**

  | wariant | G |
  |---|---|
  | A | 3; 0,5; 1; 1; 0,5; 5,5; 0; 1; 0 |
  | B | 1,5; 4; 3; 4,5; 2,5; 5,5; 1; 3; 2 |
  | C | 4; 0,5; 0; 1; 1; 2,5; 0,5; 0,5; 0,5 |
  | E | 2,5; 0,5; 1; 1; 1,5; 2,5; 1,5; 0; 0,5 |
  | bliźniak E | 2,5; 4; 2,5; 3,5; 4,5; 4,5; 1; 1; 0,5 |

- **Zamrożony W5c** nawet z idealnym pomiarem punktu myli się w przewidywaniu o ok. 30–40 px na ruch i nie zbiega do celu.
- **Warunek W** (robot 198): 0–3 trafione cele na okres u wszystkich.

**Przewidywania po pilotażu** (zapisane przed egzaminem): P1 POTWIERDZONE 0,15; P2 POTWIERDZONE 0,05 (spodziewam się, że samo serwo wygra); P3 0,2; P4 0,1; P5 0,6.

## Budżet

- Zużyte do tej chwili: ok. 58 min (testy 6, pilotaże 31 + 7 + 14).
- Bieg główny: warunek I ok. 65 min, warunek W ok. 50 min, 4 procesy naraz. Twardy limit biegu: 200 min. Punkt kontrolny po każdym okresie życia.
- Razem najwyżej ok. 4,3 h z 5 h.

## Dopisek 1 (21.12, 15:25 wg zegara systemowego): luka w planerze i diagnoza po fakcie

**Napisane po obejrzeniu wyników warunku I.** Kryteria, werdykty P1–P5 i ich dane zostają bez zmian.

- **Luka (mój błąd):** projekt przewidywał w planerze karę za duży ruch, ρ‖a‖². W `e29.py` jej nie ma i prerejestracja tego nie odnotowała. Warianty z planerem CEM (A, C, D, E, E0, Eaug, bliźniak) poruszają naraz wszystkimi kanałami prawie maksymalnym krokiem. Serwo (B) robi najmniejszy wystarczający ruch.
- **Skutek:** porównania z B, także P2, mieszają jakość modelu ze sposobem planowania. Porównania między wariantami CEM (P1, P3, P4, P5) mają ten sam planer.
- **Diagnoza** (`e29_diag.py`, eksploracyjna, bez werdyktu): A, C i E z karą na tych samych 24 robotach, tych samych celach i zmianach, 9 okresów, w tym samym budżecie. Porównanie z zapisanym B.
- **Siła kary** wybrana tylko na 198–199, okresy P0–Z4, suma trafień A + C + E: ρ = 30: 37; 100: 44; **300: 52**. Najlepsza wartość leży na krawędzi siatki.
- **Drugie zastrzeżenie:** na X2 zarówno E, jak i bliźniak trafiają 0 celów. P4 jest formalnie ODRZUCONE według zamrożonej reguły, ale przy takiej podłodze test nie mógł pokazać uczenia się uczenia. Reguła powinna była wymagać wyniku powyżej podłogi. Reguły nie zmieniam; w raporcie opiszę to wprost.
