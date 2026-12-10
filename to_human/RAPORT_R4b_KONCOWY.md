# R4b — raport końcowy: czy model językowy pomaga robotowi dojść, co się zepsuło? (2026-12-10)

**Status: R4b zamknięte** decyzją użytkownika (2026-12-10), bez dodatku z kilkoma przyczynami naraz.

## Wniosek końcowy

1. **Pętla z kamerą wyrównuje przyczyny spoza listy:** pochylenie stołu, przesunięty środek masy, inny rozmiar klocka. Robot widzi, gdzie klocek wylądował, i poprawia kolejnym pchnięciem, więc nie musi znać przyczyny.
   - Dla **pochylenia o 10°** to wynik pełnego biegu (12 ziaren).
   - Dla **środka masy i rozmiaru** to tylko darmowe rozpoznanie na 2 ziarnach, więc wskazówka, nie wynik.
   - **Prawdopodobny wyjątek: klocek mniejszy o 30%.** W rozpoznaniu trafienia spadły z 0,63 do 0,47 (kwadrat) i z 0,75 do 0,53 (prostokąt), na obu ziarnach i obu klockach. Tego pętla chyba nie wyrównuje.
2. **Deklaracja „żadna z listy" jest źle skalibrowana u obu uczniów, każdego w inną stronę.** Model językowy mówi ją za rzadko, BAYES za często, a żaden nie odróżnia dobrze przyczyny spoza listy od przyczyny z listy:

| Uczeń mówi „żadna z listy", gdy… | …to prawda (stół) | …to nieprawda (przyczyna z listy) |
|---|---|---|
| Model językowy | 8 z 48 (17%) | 6 z 48 (12%) |
| BAYES | 46 z 48 (96%) | 35 z 48 (73%) |

U BAYES to częściowo skutek strojenia: próg wypadł na brzegu sprawdzanego zakresu.

**Co sprawdzaliśmy:** ramię (w symulacji) umie pchać klocek do celu. Nagle coś się zmienia, a robot nie wie co. Ma 60 prób, żeby wrócić do formy. Czy robot, któremu model językowy podpowiada hipotezy i ruchy-pytania, radzi sobie lepiej niż robot z klasyczną diagnozą? Zrobiliśmy dwa biegi:

1. **Bieg główny:** przyczyna jest jedną z czterech znanych (tarcie, kamera, napęd, opóźnienie).
2. **Wersja (b):** przyczyną jest pochylony o 10° stół, którego nie ma na liście. Robot może powiedzieć „żadna z listy" i nic nie naprawiać.

W obu: dwa klocki, 12 ziaren, kryteria zapisane przed pomiarem.

## Wynik

Średni odsetek trafień w ciągu 60 prób po zmianie. **Kolumn z obu biegów nie wolno porównywać ze sobą**, bo to różne światy (wersja (b) jest bez śliskiej łaty).

| Uczeń | Bieg główny: kwadrat / prostokąt | Wersja (b), stół: kwadrat / prostokąt |
|---|---|---|
| Przed zmianą | 0,76 / 0,72 | 0,83 / 0,71 |
| BAYES (klasyczna diagnoza) | 0,69 / 0,66 | 0,78 / 0,69 |
| IDENT (klasyczna procedura) | 0,69 / 0,66 | 0,75 / 0,69 |
| **H (model językowy)** | 0,68 / 0,66 | 0,77 / 0,67 |
| C_PIEC (bez szukania przyczyny) | 0,63 / 0,62 | 0,78 / 0,70 |

## Werdykt

- **Bieg główny, model językowy wobec klasyki: ODRZUCONE.** Różnica −0,014 i −0,005; do potwierdzenia trzeba było +0,05.
- **Bieg główny, diagnoza wobec braku diagnozy: NIEROZSTRZYGNIĘTE.** Diagnoza daje +0,060 i +0,043, tuż przy progu.
- **Wersja (b), model językowy wobec klasyki: ODRZUCONE.** Różnica −0,006 i −0,021.

Werdykt wersji (b) jest słabszy, niż brzmi. **Pochylony stół prawie nie szkodzi:** robot bez diagnozy traci 0,05 na kwadracie i 0,02 na prostokącie, czyli mniej niż zapisany próg. Ten świat po prostu nie odróżnia uczniów. Pilot to zapowiadał.

## Czego się dowiedzieliśmy

1. **Klasyczna diagnoza wystarcza.** Dorównuje modelowi językowemu w obu biegach, kosztuje 0 USD i liczy się kilka razy szybciej.
2. **Ruchy-pytania pomagają modelowi językowemu.** Bez nich wypada o 0,05–0,07 gorzej i częściej naprawia nie to, co trzeba.
3. **Diagnoza opłaca się głównie przy błędzie kamery.** Inne zmiany robot wyrównuje sam, kolejnymi pchnięciami.
4. **Nikt nie rozpoznał przyczyny spoza listy.** Model językowy powiedział „żadna" w 1 z 24 epizodów na kwadracie i 7 z 24 na prostokącie; zwykle obwiniał tarcie albo opóźnienie. BAYES mówił „żadna" prawie zawsze, ale także przy przyczynach z listy, więc to nie rozpoznanie.
5. **Pomyłka w nazwie mało kosztuje,** dopóki robot nie zaczyna naprawiać czegoś, co działa. Widać to u IDENT na kwadracie: prawie zawsze „naprawiał" i stracił 0,04 wobec ucznia bez diagnozy. To obserwacja poza werdyktem.

Koszt modelu językowego: 11,25 USD (bieg główny) i 3,74 USD (wersja (b)).

## Czego to nie mówi

- Wynik dotyczy jednego modelu językowego (claude-haiku-5-5, tryb oszczędny).
- W wersji (b) była jedna przyczyna spoza listy i okazała się za słaba. Z innych sprawdzonych na 2 ziarnach (większe pochylenie, środek masy, rozmiar, masa) jedynym sensownym kandydatem na mocniejszy test byłby mniejszy klocek.
- To symulacja i jedno zadanie: pchanie klocka.

## Co dalej

R4b jest zamknięte. Następny krok to Pracownia, etap 1.
