# E6b — jak uodpornić szybką drogę na spóźnioną klatkę z kamery (Iteracja 100, 2026-12-09)

**Co sprawdzaliśmy:** w dokładce do E6 sieć sterująca ramieniem z obrazu traciła przewagę, gdy klatka z kamery docierała później niż w treningu (40–80 ms zamiast 20 ms). Tu uczyłem ją od nowa na dwa sposoby i sprawdziłem, czy trzyma się w całym zakresie 20–80 ms:

- **samo losowanie** — w treningu opóźnienie klatki jest za każdym razem inne (20, 40, 60 albo 80 ms);
- **losowanie + znaczniki** — to samo, a sieć dostaje dodatkowo to, co klasyczne sterowanie ma zawsze: kąty ramienia z chwili zrobienia klatki i wiek klatki.

Planista (wolna droga, raz na sekundę) został bez zmian z E6. 12 ziaren, dwa ciała (C1 — proste ramię, C2 — SO-100). Kryteria zapisane przed pomiarem (PREREG.md, commit 98f1f66).

## Wynik

Błąd śledzenia ruchomego obiektu (mniej = lepiej, mediana z 12 ziaren):

| opóźnienie klatki | 20 ms | 40 ms | 60 ms | 80 ms |
|---|---|---|---|---|
| C1 losowanie + znaczniki | 0,061 | 0,070 | 0,079 | 0,093 |
| C1 samo losowanie | 0,084 | 0,089 | 0,105 | 0,139 |
| C1 sieć z E6 (uczona przy 20 ms) | 0,056 | 0,105 | 0,217 | 0,304 |
| C1 sam planista | 0,301 | 0,308 | 0,306 | 0,302 |
| C1 jedna sieć | 0,228 | 0,224 | 0,228 | 0,242 |
| C1 klasyka | **0,036** | **0,049** | **0,060** | **0,073** |
| C2 losowanie + znaczniki | 0,038 | 0,043 | 0,054 | 0,062 |
| C2 samo losowanie | 0,052 | 0,050 | 0,055 | 0,072 |
| C2 sieć z E6 (uczona przy 20 ms) | 0,034 | 0,143 | 0,301 | 0,415 |
| C2 sam planista | 0,222 | 0,226 | 0,230 | 0,235 |
| C2 jedna sieć | 0,159 | 0,168 | 0,181 | 0,192 |
| C2 klasyka | 0,039 | 0,048 | 0,057 | 0,070 |

Pogrubione: klasyka na C1, lepsza od każdej sieci we wszystkich ziarnach. Na C2 różnice między klasyką a siecią ze znacznikami nie są rozstrzygnięte.

Koszt: 0 nowych prób na ramieniu; uczenie szybkiej drogi 4800 kroków na ziarno (C1 ok. 55 min, C2 ok. 2 h 40 min na bieg), razem 88 godzin pracy procesów.

## Werdykt: POTWIERDZONE

Sieć z losowaniem i znacznikami **utrzymuje przewagę w całym zakresie 20–80 ms** na obu ciałach.

- **Wobec planisty i jednej sieci:** jej błąd to 17–31% błędu planisty i 24–38% błędu jednej sieci, przy każdym opóźnieniu, we wszystkich 12 ziarnach (próg: najwyżej 80%).
- **Wobec samego losowania:** średni błąd jest niższy o 26% na C1 (12 z 12 ziaren) i o 13% na C2 (10 z 12 ziaren; próg: co najmniej 10%). Na C2 przewaga jest wyraźna tylko przy 20 ms.
- **Pętla jest znów stabilna:** przy stojącym obiekcie błąd rośnie od 20 do 80 ms tylko o 15–21%. U sieci z E6 rósł 17–26 razy.

Trzy rzeczy, które warto wiedzieć obok werdyktu:

- **Samo losowanie też wystarcza**, żeby utrzymać przewagę nad planistą i jedną siecią przy każdym opóźnieniu. Dawałem temu 35% szans. Znaczniki są dodatkiem, nie warunkiem.
- **Odporność kosztuje.** Przy 20 ms sieć z E6, strojona na to jedno opóźnienie, jest lepsza: sieć ze znacznikami ma tam błąd większy o 10% (C1) i 13% (C2), samo losowanie o ok. 50%.
- **Klasyka dalej wygrywa na C1** (błąd niższy o 29%, we wszystkich 12 ziarnach). Na SO-100 jest równa sieci ze znacznikami.

**Czy sieć naprawdę korzysta ze znaczników:** tak. Gdy w ocenie podmieniłem je na bezużyteczne wartości, błąd wzrósł 2,5 raza na C1 i 5 razy na C2.

## Co to znaczy dla prawdziwego ramienia

- Szybką drogę warto uczyć z losowanym opóźnieniem kamery. Wtedy nie trzeba znać go dokładnie przed treningiem.
- Zapisywanie kątów ramienia z chwili klatki i wieku klatki daje dodatkowy zysk, na SO-100 niewielki.
- Na sprzęcie wiek klatki trzeba zmierzyć. W symulacji sieć zna go dokładnie.

## Czego to nie mówi

- Nie liczyłem dwóch dodatków spoza rdzenia: uczenia przy jednym opóźnieniu 60 ms („znamy kamerę”) i prób po zmianie opóźnienia. Dwóch przewidywań nie da się więc ocenić.
- Zakres to 20–80 ms przy stałych 50 klatkach na sekundę. Opóźnienie prawdziwej OV9281 nie jest zmierzone.
- Obraz jest sztuczny, jak w E6.
- Planista i jedna sieć były uczone tylko przy 20 ms. W dokładce prawie nie reagowały na opóźnienie klatki, ale losowania nie dostały.
- Bieg był przerwany na 47 minut i wznowiony; czasy uczenia pochodzą z komputera dzielonego z innymi biegami.

## Co dalej

Jedna propozycja: **zmierzyć opóźnienie całego toru kamery OV9281** (z Twojego Terminala, bo moja powłoka nie ma dostępu do kamery). To jedyna liczba, której brakuje, żeby wiedzieć, czy 20–80 ms to właściwy zakres.

Dodatki E6b (ok. 4 godziny liczenia) mogę doliczyć, jeśli napiszesz „tak”. Werdyktu nie zmienią.

Pliki: `findings.md` (sekcja 1zn), `logs/E6b/analysis_main.json`, `PREREG.md` (Iteracja 100), `scripts/E6b.py`, `scripts/E6b_analyze.py`.
