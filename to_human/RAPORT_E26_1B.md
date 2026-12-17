# E26.1B: dlaczego robot nie rozumie podnoszenia?

17 grudnia 2026. Jeden robot roboczy (nr 144), tylko symulacja, jeden Mac, 0 USD. Etap 2 nie był uruchamiany. Wykresy torów: [RAPORT_E26_1B.html](RAPORT_E26_1B.html).

## Werdykt

**Pomysł „wystarczy model, który składa dotyki” jest ODRZUCONY.** Na tych doświadczeniach oba modele składające są gorsze od dotychczasowego, a nie lepsze o wymagane 20%.

**Najbardziej prawdopodobna przyczyna to brak doświadczenia.** W 2000 ruchach robot ani razu nie uniósł i nie utrzymał przedmiotu, a to, co przeżył przy dotyku z boku, uczy go czegoś przeciwnego. Nie dowiedliśmy jednak, że budowa modelu jest bez winy. Do tego potrzebny byłby robot, który podnoszenie przeżył.

## Wynik główny: 294 udane podniesienia nowych przedmiotów

Średni błąd położenia przedmiotu na końcu ruchu. Uniesienie „zauważone” oznacza przewidziany spód wyżej niż 15 mm.

| Model | Błąd na końcu, mm [95%] | Zauważone uniesienia |
|---|---|---|
| M0, dotychczasowy | 72,8 [70,4; 75,2] | 0 z 294 |
| M1, dodaje skutki dotyków | 83,7 [80,8; 86,5] | 0 z 294 |
| M2, dotyki jako siły w punktach | 76,6 [74,0; 79,1] | 0 z 294 |
| Kontrola: M2 z pomieszanymi dotykami | 74,2 [71,5; 76,9] | 0 z 294 |
| Kontrola: większy M0 | 71,3 [69,0; 73,5] | 0 z 294 |
| B0, reguła z **wpisanym przez nas** chwytem | **32,7** [29,4; 36,1] | 73% |
| B0 bez wpisanego chwytu | 69,3 [67,1; 71,4] | 0 z 294 |
| „Nic się nie rusza” | 68,7 [66,6; 70,9] | 0 z 294 |

- **M1 wobec M0: +15%** (o 10,9 mm gorzej [8,8; 12,8]). **M2 wobec M0: +5%** (o 3,8 mm gorzej [2,6; 5,0]).
- Żaden uczony model nie jest lepszy niż założenie, że przedmiot stoi w miejscu.
- Przewaga B0 pochodzi w całości z naszej wiedzy. Bez wpisanego chwytu znika. Reguła płaci za nią: przy innych ruchach zgłasza uniesienie, którego nie ma, w 33% przypadków.

| Kryterium zapisane przed nauką | M1 | M2 |
|---|---|---|
| 1. Błąd co najmniej 20% mniejszy niż M0 | nie | nie |
| 2. Lepszy od B0 | nie | nie |
| 3. Znane ruchy pogorszone najwyżej o 10% | nie | nie |
| 4. Lepszy od obu kontroli | nie | nie |
| 5. Lepszy niż „nic się nie rusza” | nie | nie |

**Czy zysk dała kompozycyjność, a nie liczba wag?** Nie ma zysku do wyjaśniania. Ten sam model z pomieszanymi dotykami był nawet trochę lepszy od M2.

## Znane ruchy: błąd na końcu, mm

| Model | Przesunięty (434) | Przewrócony (464) | Nic się nie stało (198) |
|---|---|---|---|
| M0 | 27,0 | 54,0 | 8,1 |
| M1 | 38,8 | 66,8 | 25,5 |
| M2 | 27,6 | 66,1 | 13,9 |
| Większy M0 | 23,8 | **52,1** | 4,9 |
| B0 bez chwytu | **23,0** | 75,5 | 1,0 |

Uczenie daje wyraźny zysk przy przewracaniu. Przy zwykłym przesunięciu prosta reguła jest równie dobra.

## Gdzie w ruchu zaczyna się pomyłka

Średnia z 294 udanych podniesień. Do 4. sekundy chwytak zjeżdża i się zamyka, potem jedzie w górę.

| Czas | 2,4 s | 4,0 s | 4,4 s | 4,8 s | 5,3 s |
|---|---|---|---|---|---|
| Prawdziwa wysokość spodu | 0 | 0 | 18 | 61 | 64 mm |
| Przewidziana przez M0 | −1 | −2 | −2 | −1 | −1 mm |
| Przewidziana przez B0 | 0 | 0 | 17 | 52 | 54 mm |

Najazd i zamknięcie szczęk modele przewidują znośnie. Całkiem zawodzą w chwili, gdy chwytak rusza w górę.

## Czy w doświadczeniach w ogóle jest potrzebna informacja?

| Co robot przeżył w 2000 ruchach | Kroków po 0,05 s | Ruchów |
|---|---|---|
| dotyk przedmiotu | 11 426 | 1058 |
| obie szczęki z przeciwnych stron | 164 | 52 |
| ściskanie i jednoczesna jazda w górę | **9** | **6** |
| przedmiot uniesiony i utrzymany do końca | 0 | 0 |

**Doświadczenie mówi robotowi coś odwrotnego.** Gdy chwytak dotykał boku i jechał w górę, przedmiot w życiach robota jechał z nim średnio tylko w 5%. W udanych podniesieniach jedzie w 88%. W dodatku w tych dziewięciu krokach ściskania przedmiot wyraźnie pojechał razem z chwytakiem tylko w dwóch.

Modele nauczyły się więc tego, co widziały. Po ściśnięciu i ruszeniu w górę przewidują −0,2 mm na krok, a prawda to +2,3 mm.

**Druga, słabsza przyczyna: wejście modelu niewyraźnie pokazuje chwyt** (sprawdzone już po wynikach, więc to tylko wskazówka). Podczas podnoszenia obie szczęki są blisko przedmiotu (dalsza o 0,5 mm), ale tylko w około 20% kroków widać, że naciskają z przeciwnych stron.

**Próba składania wewnątrz doświadczeń.** Usunięcie z nauki wszystkich 52 ruchów z dotykiem dwustronnym nie zmieniło M0 (73,0 wobec 72,8 mm). To także wskazuje, że te ruchy niczego o podnoszeniu nie nauczyły.

## Jak trafiły moje przewidywania

| Przewidywanie | Szansa | Wynik |
|---|---|---|
| sukces M1 / M2 | 0,03 / 0,07 | nie / nie |
| M2 co najmniej 20% lepszy od M0 | 0,2 | nie |
| kryterium 3 niespełnione | 0,8 | tak |
| wszystkie uczone gorsze od B0 z chwytem | 0,9 | tak |
| przyczyna: brak doświadczenia | 0,7 | najbardziej prawdopodobna, nie dowiedziona |

## Ograniczenia

- Jeden robot i dwa jego życia. Wynik nic nie mówi o innych robotach.
- Mamy dowód, że doświadczeń brakuje. Nie mamy dowodu, że z dobrymi doświadczeniami ten sam model by sobie poradził.
- Przetestowaliśmy dwa modele składające, z jedną rundą strojenia. Inny model tego typu mógłby wypaść inaczej.
- Położenia punktów pochodzą z symulatora, nie z kamery.

## Co dalej

Nie dokładać warstw. Najpierw sprawdzić, jaki sposób wybierania ruchów sprawi, że robot **sam** przeżyje uniesienie. Temu służy nocny eksperyment [FLOWER](../experiments/FLOWER/NIGHT_FINAL_REPORT.md).

Kryteria: [PREREG.md](../PREREG.md), iteracja 129. Liczby: `logs/E26/1B/analiza.json`, `przyczyna.json`, `pokrycie.json`, `widocznosc.json`. Główne liczby przeliczone niezależnie z `wyniki.json`.
