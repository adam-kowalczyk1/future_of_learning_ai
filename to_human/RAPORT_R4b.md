# R4b — ukryta przyczyna zmiany: model językowy z hipotezami czy klasyczna diagnoza? (Iteracja 104, 2026-12-10)

**Co sprawdzaliśmy:** ramię SO-ARM100 (w symulacji) umie pchać klocek do zadanego miejsca i obrotu. Nagle coś się psuje, a robot nie wie co. Przyczyna jest losowana z czterech:
- zmienione tarcie podkładki,
- przesunięty albo obrócony obraz z kamery,
- napęd, który nie dojeżdża do zadanego punktu,
- opóźnienie — przyczyna „niewinna", która prawie nic nie psuje i nie wymaga naprawy.

Robot ma 60 prawdziwych prób. Może w nich wykonywać ruchy-pytania (pchnięcia wybrane po to, żeby rozróżnić przyczyny) i sprawdzać się także po sukcesie. Pytania były dwa:
1. Czy robot, któremu **model językowy** pisze hipotezy i wybiera ruch-pytanie, wraca do formy lepiej niż **klasyczna diagnoza**?
2. Czy diagnoza w ogóle pomaga wobec uczniów, którzy przyczyny nie szukają?

Porównaliśmy:
- **H** — model językowy (claude-haiku-5-5) stawia hipotezy, wybiera ruch-pytanie i naprawę (badany);
- **BAYES** — klasyczna diagnoza rachunkiem prawdopodobieństwa, z tymi samymi pytaniami;
- **IDENT** — klasyczna stała procedura: dopasuj wszystkie parametry naraz;
- **C_PIEC** — pięć modeli douczanych po zmianie, bez szukania przyczyny;
- **A_KOREKTA** — reguła wpisana ręcznie + poprawka o ostatni błąd;
- **H_BEZ_PYTAN** — ten sam model językowy, ale bez ruchów-pytań;
- **POMIESZANE** — model językowy dostaje pomieszane opisy przyczyn (kontrola: nie powinno pomagać).

Dwa klocki (kwadrat, prostokąt), 12 ziaren, 48 epizodów na ucznia i klocek. Egzamin na 30 stałych celach; trafienie = błąd najwyżej 5 mm i 5°. Kryteria zapisane przed pomiarem (PREREG.md, Iteracja 104).

## Wynik

Średni odsetek trafień w ciągu 60 prób po zmianie (miara główna):

| Uczeń | Kwadrat | Prostokąt |
|---|---|---|
| Przed zmianą (uczniowie z modelem) | 0,76 | 0,72 |
| BAYES (klasyczna diagnoza) | 0,69 | 0,66 |
| IDENT (klasyczna procedura) | 0,69 | 0,66 |
| **H (model językowy)** | 0,68 | 0,66 |
| C_PIEC (bez diagnozy) | 0,63 | 0,62 |
| H_BEZ_PYTAN | 0,62 | 0,58 |
| POMIESZANE (kontrola) | 0,62 | 0,58 |
| A_KOREKTA (reguła + korekta) | 0,51 | 0,37 |

Bieg przeszedł bez błędów (168 plików wyników).

## Werdykt 1: ODRZUCONE

Model językowy nie bije klasycznej diagnozy. Różnica wobec lepszego klasyka: −0,014 na kwadracie i −0,005 na prostokącie. Do potwierdzenia potrzeba było +0,05; reguła odrzucenia to najwyżej +0,02 na obu klockach.

Klasyczna diagnoza trafniej nazywa przyczynę: 39 i 45 z 48 epizodów wobec 32 i 32 u modelu językowego. Kosztuje 0 USD i liczy się 5–10 razy szybciej.

## Werdykt 2: NIEROZSTRZYGNIĘTE

Diagnoza wobec douczania bez diagnozy: +0,060 na kwadracie i +0,043 na prostokącie. Próg wynosił +0,05 na obu klockach z ostrym warunkiem pewności. Kwadrat spełnia próg wielkości, ale nie pewności; prostokąt jest tuż pod progiem.

## Co widać poza werdyktami

1. **Pytania ruchem pomagają modelowi językowemu.** Z pytaniami jest lepszy niż bez nich o 0,054 i 0,073 (w 11 z 12 ziaren na każdym klocku). Bez pytań częściej naprawia nie to, co trzeba: w 62% i 92% epizodów wobec 35% i 44%. Na prostokącie jest wtedy gorszy nawet od ucznia, który przyczyny w ogóle nie szuka.
2. **Kontrola działa.** Model z pomieszanymi opisami przyczyn jest gorszy o 0,062 i 0,078 i trafnie nazywa przyczynę w 1 i 3 epizodach z 48.
3. **Diagnoza opłaca się tylko przy błędzie kamery.** Tam uczniowie z diagnozą trafiają w ok. 0,6 celów, a bez diagnozy w ok. 0,3. Przy tarciu, napędzie i opóźnieniu douczanie bez diagnozy jest równie dobre albo lepsze.
4. **Model językowy myli się przy napędzie.** Przy tej przyczynie robi zbędną naprawę w 10 i 9 z 12 epizodów i wypada o 0,06–0,10 gorzej niż klasycy.
5. **Sprawdzanie po sukcesie łapie mało.** Przy błędzie kamery model językowy wyłapał 10 z 36 i 4 z 22 fałszywych sukcesów.
6. **Nikt nie wrócił w pełni do formy.** Po 60 próbach najlepsi mają 0,74 (kwadrat) i 0,68 (prostokąt) wobec 0,76 i 0,72 przed zmianą.

Koszt modelu językowego: 11,25 USD, 5 h 25 min. Szacunek z pilota wynosił 12–13 USD i ok. 5 h.

Przewidywania zapisane z góry: 5 trafnych, 8 nietrafnych, 6 nie dało się sprawdzić w tym biegu. Trafne było główne: „klasyczna diagnoza dorówna modelowi językowemu" (dawałem 60%).

## Czego to nie mówi

- Wynik dotyczy jednego modelu językowego (claude-haiku-5-5, tryb oszczędny) i jednego sposobu rozmowy z nim. Mocniejszy model mógłby wypaść inaczej.
- Wszyscy uczniowie z diagnozą znali listę czterech przyczyn. Nie sprawdziliśmy przyczyny, której na liście nie ma — a tam model językowy może mieć przewagę nad klasykiem.
- Dwa warianty modelu językowego i dodatek z liczbą przyczyn nie weszły do tego biegu.
- To symulacja i jedno zadanie (pchanie) na dwóch klockach.

## Co dalej

Wersja (b), którą już wybrałeś: stół pochylony o 10°, czyli przyczyna spoza listy, bez śliskiej łaty. To właśnie przypadek, w którym klasyczna diagnoza nie ma gotowej hipotezy. Najpierw pilot; koszt i czas podam przed startem (szacunek: ok. 5 USD, ok. 2 h).
