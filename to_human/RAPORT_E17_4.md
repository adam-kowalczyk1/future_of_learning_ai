# Raport E17-4: czy robot sam rozpozna świat z kilku własnych pchnięć? (16.12.2026)

Wszystkie zaplanowane jednostki są policzone: prostokąt 24 ziarna, kwadrat 12 ziaren, osobno niewidziane pochylenia i budżet 1000. Kryteria zapisano przed pomiarem (PREREG, Iteracja 115). Wykresy: `to_human/RAPORT_E17_4.html`. Dane: `logs/E17/e174/`, analiza: `logs/E17/analiza_e174*.json`. Tylko symulacja, Mac, 0 USD. Przedziały 95%, jeśli nie napisano inaczej.

## Odpowiedź
> **Uzupełnienie (16.12, 04:00):** w zadaniach, w których błędu nie da się poprawić (przeszkoda, wąskie przejście), ta sama zmienna poprawia także działanie: +0,05 przy 1000 i +0,07 przy 4000 pchnięć, potwierdzone na świeżych ziarnach. Szczegóły: `to_human/RAPORT_E19.md`.

**Tak dla przewidywania, nie dla końcowego sukcesu.** Robot, któremu nikt nie powiedział, że istnieją dwa różne stoły, sam ułożył jedną liczbę opisującą warunki. Po 5 pchnięciach i bez zmiany wag odzyskuje dzięki niej **0,72 [0,69; 0,75]** przewagi modelu, który zna prawdziwy kąt stołu. **Końcowy sukces ustawiania klocka się nie poprawił** (−0,007 [−0,024; +0,009]), ale nie poprawiłaby go nawet znajomość prawdziwego kąta (+0,004 [−0,013; +0,022]). Ta liczba opisuje przy tym **spychanie klocka w dół, a nie kąt stołu**.

## Trzy sposoby rozpoznawania świata (wynik potwierdzający)
Próg: po 5 pchnięciach co najmniej połowa przewagi modelu znającego świat.

| sposób | odzyskana przewaga po 5 pchnięciach | werdykt |
|---|---|---|
| prosty estymator z błędów (EST) | 0,37 [0,34; 0,41] | **ODRZUCONE** |
| uczony enkoder historii (ENC) | 0,43 [0,40; 0,45] | **ODRZUCONE** |
| **kontekst odkryty bez etykiet (ODKRYTY)** | **0,72 [0,69; 0,75]** | **POTWIERDZONE** |
| historia pomieszana (kontrola) | 0,01 [0,00; 0,02] | brak efektu, jak powinno być |
| filtr uczony z etykietami (odniesienie) | 0,77 [0,70; 0,83] | – |

ODKRYTY dodałem po pilocie, ale przed obejrzeniem wyników głównych, z tym samym progiem i ostrzejszą poprawką (przedziały w jego werdykcie 98,3%).

---

## Odpowiedzi na osiem pytań
**1. Czy robot bez etykiet odkrywa użyteczną zmienną fizyczną?** Tak. Błąd przewidywania spada o 41% na stole poziomym i o 43% na pochylonym. Zmienna porządkuje stoły według kąta we wszystkich 24 ziarnach (korelacja 0,95, najmniej 0,94). „Użyteczna” dotyczy przewidywania.

**2. Czy działa na niewidzianych pochyleniach?** Częściowo.

| pochylenie (robot znał tylko 0° i 14°) | zmiana błędu wobec modelu bez kontekstu |
|---|---|
| 2° | −26% [−29; −22] |
| **7°** | **+18% [+14; +23]** |
| 12° | −17% [−21; −13] |
| 16° | −26% [−29; −23] |

W połowie drogi między znanymi światami kontekst **szkodzi**. Nauka na czterech kątach (0°, 4°, 10°, 14°) zmniejsza ten problem, ale go nie usuwa (7°: +13%).

**3. Czy zachowuje znaczenie po zmianie przedmiotu?** **Tak dla większości prostokątów, nie dla kwadratu i nie zawsze** (eksploracyjne, 24 ziarna, bez douczania).

| nowy przedmiot | zmiana błędu, stół 0° | zmiana błędu, stół 14° |
|---|---|---|
| prostokąt śliski | −42% | −45% |
| prostokąt mniejszy | −23% | −20% |
| prostokąt cięższy i szorstki | −41% | **+14%** |
| kwadrat | −13% | **+15%** |

Przy szorstkich klockach na pochylonym stole kontekst szkodzi, bo klocek prawie się nie zsuwa, a robot nie spotkał takiego połączenia. **Podanie prawdziwego kąta szkodzi tam jeszcze bardziej** (+41% i +39%).

**4. Czy poprawia przewidywanie przyszłych działań?** Tak, mierzone na 400 odłożonych pchnięciach na każdy stół.

**5. Czy poprawia skuteczność zadaniową?** Końcowego sukcesu nie. Robot dochodzi do celu **nieco szybciej**: w najwyżej 3 pchnięciach kończy o 0,023 [0,010; 0,035] zadań więcej, średnio o 0,14 pchnięcia krócej. Znajomość prawdziwego kąta daje odpowiednio 0,040 i 0,19. Zadanie pozwala na 10 pchnięć i po każdym robot widzi klocek, więc zwykła poprawka naprawia gorsze przewidywanie.

**6. Ile interakcji potrzeba do rozpoznania zmiany?** **Dwóch do trzech.** Zmienna przechodzi połowę drogi po 1 pchnięciu, najwyżej po 2, we wszystkich ziarnach.

| pchnięcia po niezapowiedzianej zmianie | 0 | 1 | 2 | 3 | 5 |
|---|---|---|---|---|---|
| błąd wobec modelu bez kontekstu | +99% | +11% | −26% | −36% | −41% |

Tuż po zmianie robot jest więc **dwa razy gorszy** niż model bez kontekstu, bo jest pewny starego świata.

**7. Czy działa przy zamrożonych wagach?** Tak. Zmienia się tylko jedna liczba. Skrót wag przed oceną i po niej jest identyczny.

**8. Czy jest odporna na szum?** **Umiarkowanie.** Odzyskana przewaga spada z 0,72 do 0,46 [0,41; 0,50] przy szumie ×2 (3 mm i 2°) i do 0,27 [0,22; 0,32] przy szumie ×3. Zmienna dalej pomaga, ale wymaga dokładnego pomiaru położenia.

---

## Próby obalenia (eksploracyjne)
24 ziarna, wagi zamrożone, po 5 pchnięciach. Każdy wiersz porównuję z właściwym kontekstem tego samego modelu.

| zmiana | błąd przewidywania | koszt po jednym ruchu | sukces zadania |
|---|---|---|---|
| kontekst z drugiego świata | +240% | +9,0 | **−0,092 [−0,110; −0,075]** |
| kontekst losowy | +114% | – | – |
| kontekst usunięty | +71% | +3,4 | −0,021 [−0,036; −0,006] |
| **prosta średnia błędów zamiast zmiennej** | **+5% [+3; +9]** | – | – |
| goły dryf klocka, bez modelu | +38% | – | – |

Koszt to odległość od celu w milimetrach plus odchyłka w stopniach. Właściwy kontekst daje 21,3, model bez kontekstu 24,6, model znający kąt 20,5.

- **Robot naprawdę używa zmiennej przy decyzjach.** Podmiana kontekstu zmienia wybrane pchnięcie w 78% sytuacji i pogarsza sukces.
- **Pojedyncze pchnięcia są lepsze**, ale kolejne poprawki zacierają tę różnicę.
- **Prosta statystyka prawie wystarcza.** Średni błąd z 5 pchnięć odzyskuje 0,65 przewagi wobec 0,72. Trzeba tylko mieć już model, który umie z takiej liczby skorzystać, a ten powstał dzięki odkrytej zmiennej. Sam złożony filtr wnosi więc niewiele.

## Co naprawdę reprezentuje odkryta zmienna (eksploracyjne)
W dzieciństwie tarcie było stałe, więc kąta i zsuwania nie dało się odróżnić. Osobny test zmienia jedno i drugie niezależnie (12 ziaren).

| stół 14° i tarcie | 0,27 | 0,30 (znane) | 0,40 | 0,60 |
|---|---|---|---|---|
| wartość zmiennej | +0,69 | +0,55 | +0,07 | −0,26 |
| zmiana błędu | −48% | −44% | **+9%** | **+19%** |

Na stole poziomym zmienna wynosi ok. −0,6 przy każdym tarciu.

- **Opisuje dryf, nie kąt.** Dryf wyjaśnia 0,89 jej zmienności, a kąt 0,68 (różnica 0,22 [0,18; 0,25]).
- **Czy odróżnia przyczyny?** Nie. Szorstki klocek na stromym stole wygląda dla niej jak łagodniejszy stół.
- **Masa:** zmienna na nią nie reaguje. To poprawne, bo przy wolnym pchaniu masa prawie nie zmienia ruchu.
- **Krótszy ruch napędu:** zmienna się przesuwa, jakby zmienił się stół, i błąd rośnie o 6–9%. Nawet najlepsza jej wartość prawie nie pomaga. Tu brakuje drugiej zmiennej.
- **Stół pochylony w drugą stronę:** błąd spada o 30%, choć robot tego nie widział. Przewidywałem brak poprawy, więc się pomyliłem.

## Co zaprogramowaliśmy, a co odkrył model
| element | skąd |
|---|---|
| istnieje dokładnie jedna ukryta zmienna, liczba od −1 do +1 | my |
| zmienia się rzadko, średnio raz na 40 pchnięć | my (zgodne z prawdziwym przebiegiem dzieciństwa) |
| błędy zapisane w układzie stołu, więc „w dół” to jeden kierunek | my |
| punkt startowy: główny kierunek błędów modelu bez kontekstu | my (metoda), robot (dane) |
| w dzieciństwie zmienia się tylko jedna rzecz | my (dobór światów) |
| które chwile należą do tego samego świata | **model** |
| co zmienna znaczy dla skutków pchnięcia | **model** |
| kolejność światów, także niewidzianych | **model** |

**Podaliśmy dużo struktury.** Robot nie odkrył, że potrzebuje zmiennej, ani ile ich jest. Wypełnił treścią miejsce, które dla niego przygotowaliśmy.

## Kontrole i słabe punkty
- **Kwadrat.** Ma duże tarcie i prawie nie odczuwa pochylenia, więc nie ma czego rozpoznawać (znajomość kąta: błąd +2%). Kontekst go lekko psuje: błąd +4% i +5%.
- **Budżet 1000 (eksploracyjnie).** Odzyskana przewaga spada do **0,27 [0,21; 0,32]**, a sukces nie rośnie (−0,024 [−0,050; +0,002]). Uczony enkoder odzyskuje mniej (0,22), ale jako jedyny poprawia sukces: +0,028 [+0,005; +0,051], a gdy kontekst liczy w trakcie zadania, +0,041 [+0,024; +0,058]. To jedno z wielu porównań bez poprawki, więc wymaga powtórzenia.
- **Ograniczenie 0,15 m z E17-3.** Dotyczyło 1906 skutków na stole i 2 w starym świecie. Robot mógłby z tego rozpoznać świat, ale nie musiał: trafność rozpoznania po 5 pchnięciach bez tych przejść spada tylko z 96,4% do 96,0% (prostokąt) i z 79,6% do 75,8% (kwadrat). W E17-4 nic nie jest obcinane, a klocek nigdy nie przesunął się dalej niż 0,114 m.
- **Uczony enkoder korzysta ze skutków, nie z samych ruchów.** Gdy w historii podmieniłem skutki na przewidywane, przewaga znikła (błąd +4–5%).

## Replikacja E17-1: „szkoda uczenia na stole” była błędem danych
| standardowa nauka, 300 pchnięć, 24 pary | pierwotne dane | zjazdy obcięte | zjazdy pominięte |
|---|---|---|---|
| stoły: zmiana sukcesu | −0,184 [−0,250; −0,119] | +0,032 [+0,012; +0,050] | +0,007 [−0,011; +0,027] |
| stary świat: zmiana sukcesu | −0,322 [−0,420; −0,230] | −0,005 [−0,028; +0,022] | −0,007 [−0,031; +0,019] |

Skutki tej korekty dla wcześniejszych badań: `KOREKTA_E9_E17.md`.

## Koszt
| | wartość |
|---|---|
| dzieciństwo | 4000 własnych pchnięć |
| wagi (5 sieci) | 25 950 liczb, 101 kB (bez kontekstu 25 630) |
| aktualizacja kontekstu | poniżej 1 ms (podobny filtr z etykietami: 0,5 ms) |
| ocena 512 możliwych pchnięć | 1,5 ms |
| nauka odkrytej zmiennej | ok. 1 minuta na ziarno |

## Co z tego wynika
- **Najwięcej warty jest sam mechanizm:** mała sieć, brak etykiet, rozpoznanie po 2–3 pchnięciach i stałe wagi.
- **Nie pomaga on jeszcze robotowi działać.** W tym zadaniu przewidywanie nie jest wąskim gardłem. To znane zjawisko ([Lambert i in. 2020](https://arxiv.org/abs/2002.04523)).
- **Następne pytanie:** czy kontekst zaczyna się opłacać w trudniejszych, mniej wybaczających zadaniach. Sprawdza to E20, gotowe do uruchomienia po Twojej zgodzie.
