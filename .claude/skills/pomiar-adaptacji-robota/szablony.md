# Szablony

## Prerejestracja (dopisz na końcu `PREREG.md`, godzinę weź z polecenia `date`)

```
## Iteracja N — E<k>: <pytanie jednym zdaniem> (<data i godzina>)
Teza z raportu: T… ; plan: plans/E<k>.json (walidacja: PLAN OK)
Bramka nowości: najbliższe prace …; czym się różni …
Ciała: …; zadanie przed zmianą: …; zadanie po zmianie: …; odległość zadań: …
Zmiany: … (przewidziane: …; nieprzewidziane: …)
Uczniowie: … (rola, koszt z góry)
Miara: próby do kryterium; kryterium …; sustain …; budżet po zmianie …; cenzurowanie jak w src/analysis/trials.py
Ziarna: pilot …, główne …; pary po ziarnie i zmianie
Werdykt: POTWIERDZONE jeśli …; ODRZUCONE jeśli …; inaczej NIEROZSTRZYGNIĘTE
Przewidywania z góry (p): …
Co widziałem w pilocie: …
Znane ograniczenia przed startem: …
```

## Wiersz `results.tsv`

`iter | commit | domena | jakosc | flops_vram | energia | dane | status | opis` — w kolumnie jakości: mediany prób do kryterium z przedziałami dla każdego ucznia i zmiany oraz p; w kolumnie danych: koszt z góry; status `keep` albo `discard`.

## Raport dla użytkownika (po polsku, prosto)

```
Co sprawdzaliśmy: <jedno zdanie bez żargonu>
Wynik: <tabela uczeń × zmiana → mediana prób (przedział), ile ziaren osiągnęło kryterium, koszt z góry>
Werdykt: <POTWIERDZONE / ODRZUCONE / NIEROZSTRZYGNIĘTE> — <dlaczego, jednym zdaniem z liczbą>
Czego to nie mówi: <ograniczenia: symulacja, ciała, zakres zmian>
Co dalej: <jedna propozycja>
```
