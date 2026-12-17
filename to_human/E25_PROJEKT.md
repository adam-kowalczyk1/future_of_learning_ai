# Projekt: od „pchnięcia” do ogólnego ruchu ramienia i chwytaka

Stan: etap 1 zrobiony na jednym robocie, wyniki w [RAPORT_E26_1.md](RAPORT_E26_1.md). Dalsze etapy to propozycja. Wyniki audytu i pilota są w [RAPORT_E25.md](RAPORT_E25.md).

## Co wymieniamy

| Część | Dziś | Propozycja |
|---|---|---|
| **Ruch** | jedno pchnięcie: kierunek, punkt styku, długość. Wysokość, prędkość, pionowa szczęka i powrót do spoczynku są na stałe | tor końcówki: kilka punktów, każdy to 6 liczb (x, y, z, pochylenie, obrót, rozwarcie szczęk). To wszystkie 6 stawów ramienia. Bez powrotu po każdym ruchu |
| **Obserwacja** | położenie i kąt jednego klocka, po ruchu | punkty sceny w 3D (około 64–256), kąty i obciążenie stawów, także w trakcie ruchu |
| **Model świata** | 8 liczb o pchnięciu → przesunięcie i obrót klocka | jedno prawo dla każdego punktu: jak przesunie się w ciągu 0,1–0,2 s, gdy obok przesuwa się chwytak albo inny punkt |
| **Ukryte właściwości** | zmienne tworzone przez CREATE | bez zmian: tarcie, masa, oś obrotu i prowadnica to też rzeczy, których nie widać |
| **Cel** | położenie i kąt klocka | gdzie mają się znaleźć punkty wszystkich ważnych przedmiotów, także tych, które mają zostać na miejscu. Tak samo zapisuje się przesunięcie, podniesienie, obrót, wysunięcie i ułożenie |
| **Planista** | jeden, z próbkowaniem pchnięć | ten sam, z próbkowaniem torów. Jeden koszt dla wszystkich czynności |

Pchnięcie jest szczególnym przypadkiem takiego toru, więc niczego nie tracimy.

## Dlaczego to może się przenosić między czynnościami

Dzisiejszy model zna tylko odpowiedź na pytanie „co zrobi klocek po pchnięciu”. Nowy ma znać prawo lokalne: „co robi punkt, którego coś dotyka”. Przewrócenie, przesunięcie i uniesienie to wtedy różne skutki tego samego prawa.

**To hipoteza.** Może się okazać, że model nauczony na pchaniu nie przewidzi chwytu, bo nigdy nie widział dwóch dotyków naraz.

## Jeden mechanizm uczenia

1. Robot wybiera ruch, którego skutku jest najmniej pewny, blisko czegoś, co da się poruszyć.
2. Przewiduje tor wszystkich punktów, wykonuje ruch i porównuje.
3. Poprawia ten sam model. CREATE dodaje ukrytą zmienną, gdy pomyłki się powtarzają.
4. Ruchy, które coś zmieniły, zapamiętuje. Planista zaczyna szukanie od nich.

Punkt 4 jest konieczny. W pilocie nawet planista z prawdziwą fizyką miał kłopot ze znalezieniem chwytu. Nie jest to gotowy chwyt od nas: robot korzysta tylko z własnych ruchów.

Jeden ruch daje około 20 krótkich odcinków do nauki, a nie jeden przykład. Liczba interakcji zostaje ta sama: 1000.

## Co nadal będzie zaprogramowane

Geometria ramienia (od kątów do położenia końcówki), kalibracja kamery, zamiana obrazu na punkty 3D, postać modelu i planista. Nie mamy podstaw twierdzić, że robot nauczy się tego sam.

## Jak sprawdzić, czy to nie kolejne „lepsze pchanie”

1. **Wstrzymane czynności.** Z nauki usuwamy wszystkie przypadki jednego rodzaju, na przykład uniesienia. Potem sprawdzamy, czy zamrożony model przewiduje uniesienie lepiej niż prosta reguła „dotknięty punkt jedzie z chwytakiem”.
2. **Mocna kontrola bez nauki.** Każdy wynik porównujemy z tą regułą i tym samym planistą. Bez przewagi nad nią nie mówimy o nauczonej umiejętności.
3. **Górna granica.** Ten sam planista z prawdziwą fizyką pokazuje, ile w ogóle da się osiągnąć.
4. **Jeden kod.** Żadnych wyjątków dla konkretnych czynności. Cel to tylko punkty docelowe.

Pomysł upada, jeśli przy wstrzymanej czynności model nie wygra z regułą bez nauki.

## Najbliższe znane prace

Samych składników nikt nie musi wymyślać. Opisy na podstawie streszczeń i wyników wyszukiwania, nie pełnych tekstów:

- **[HACMan](https://arxiv.org/abs/2305.03942):** ruch zapisany jako punkt styku na przedmiocie i parametry ruchu po dotknięciu. Następca, [HACMan++](https://www.arxiv.org/pdf/2407.08585), ma zestaw gotowych rodzajów ruchu, których my chcemy uniknąć.
- **[WorldPlanner](https://arxiv.org/abs/2511.03077):** model świata i planowanie nowych zadań po kilku godzinach swobodnej zabawy robotem. Najbliższy zamysłem.
- **[DINO-WM](https://openreview.net/forum?id=D5RNACOZEI):** planowanie bez dotrenowania w modelu świata na gotowych cechach obrazu.
- **[Grounded in Contact](https://arxiv.org/abs/2611.29662):** ten sam ruch może zostawić butelkę stojącą albo przewróconą, więc model nie może przewidywać średniej.

Nie znaleźliśmy w tym krótkim przeglądzie pomiaru, czy model nauczony w około 1000 własnych interakcji przewiduje **wstrzymany rodzaj czynności**. Przed większym biegiem trzeba to sprawdzić dokładniej.

## Proponowane etapy

| Etap | Co robimy | Kiedy przerywamy |
|---|---|---|
| **1. Dane i model** | jeden robot roboczy, ogólne ruchy, gotowe punkty 3D z symulatora zamiast obrazu | model nie wygrywa z regułą bez nauki nawet na znanych czynnościach |
| **2. Wstrzymana czynność** | test z punktu 1 powyżej, na przewróceniu i uniesieniu, 24 życia | brak przewagi nad regułą |
| **3. Planowanie** | dziewięć czynności, zamrożony model, jeden koszt | model przewiduje dobrze, ale planista nie znajduje ruchów |
| **4. Wzrok** | punkty 3D z kamery zamiast z symulatora | osobna decyzja, gdy etapy 1–3 się udadzą |

Etap 1 zaczyna się od gotowych punktów 3D, żeby nie mieszać dwóch pytań: czy robot rozumie i czy widzi.
