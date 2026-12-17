# FLOWER: prerejestracja

Zapisane 17 grudnia 2026 przed głównym biegiem. Po pierwszym wyniku nie zmieniam kryteriów, kodu ani listy metod. Wcześniej był tylko pilotaż na ziarnach roboczych 0 i 900–903, po którym: obniżyłem próg sukcesu z 0,15 do 0,10, CMA-ES losuje do pierwszego śladu i doszedł rywal Z.

## Pytanie

Czy uczeń, któremu na początku **nigdy** nie wychodzi, umie się nauczyć realizować zamiar? Jeśli tak, to która informacja z porażek mu w tym pomaga?

## Świat

Ręka o nieznanym działaniu, kredka, kartka (2D). Jedna próba to ruch przez 6 punktów po 3 liczby (dwa silniki i siła palców). Cel to gotowy obrazek 12×12. Błąd celu: 0 = taki sam rysunek, 1 = pusta kartka. Sukces: poniżej 0,10 (kreska średnio o ok. 0,08 od wzoru, kartka ma 2,2).

| Tryb | Co trzeba zrobić |
|---|---|
| W | kredka jest w ręce i zawsze pisze: błąd celu widać od razu |
| S | kredka leży: podejść z otwartymi palcami, zamknąć je przy niej, trzymać z dobrą siłą i rysować |
| L | jak S, a obok leży listek, który po dotknięciu skacze losowo (pułapka na ciekawość) |
| H | jak S, ale kredkę trzeba trafić trzy razy dokładniej |

W trybie S los zostawia jakikolwiek ślad w ok. 3% prób i w 20 000 prób ani razu nie osiąga celu (12 światów roboczych).

## Uczniowie: 400 prób, 24 ziarna (światy 0–23), te same światy i cele

Wszyscy mają te same obserwacje, ten sam mały model świata, ten sam sposób zmieniania własnych prób i 20 pierwszych prób losowych. A los; A2 los wokół własnych prób; B błąd przewidywania; B2 niezgoda modeli (ciekawość z E26); C postęp modelu; D prosto do celu; E własne cele i postęp kompetencji; F porażki → oczekiwana poprawa, a po 10 próbach bez poprawy na zmianę z rzadkimi skutkami; F0 to samo bez wyjścia z zastoju; N tylko rzadkie skutki; G CMA-ES; Z poprawianie jednej z 5 najlepszych własnych prób, bez modelu; H hindsight; P jak Z, ale z podcelami od człowieka (punkt odniesienia, nie kandydat).

**Co dajemy z zewnątrz wszystkim:** cel, miarę podobieństwa rysunków, położenia ręki, kredki i listka, wiedzę, że skutki zależą od odległości. Metody E, F i N dostają też podział skutku na rzeczy (ręka, kredka, listek, ślad). **Czego nikt nie dostaje** (poza P): że kredkę trzeba najpierw chwycić, jaki nacisk jest dobry, pokazu, ruchu do celu, podcelów.

## Miary

Główna: najlepszy błąd celu w 400 próbach. Dalej: sukces, próby do pierwszego śladu i sukcesu, 6 nowych rysunków bez żadnej próby (ten sam planista i model uczony od zera na próbach z życia), błąd wiedzy na ruchach losowych i na ruchach, które rysują, czas obliczeń. Pary po ziarnie, przedziały bootstrap 95%, test losowych znaków. Siedem głównych porównań z poprawką Holma, poziom 0,05.

## Kryteria

| Nr | Teza | POTWIERDZONA, jeśli | ODRZUCONA, jeśli | Daję szansę |
|---|---|---|---|---|
| K1 | Da się zdobyć kompetencję od zera sukcesów (S) | F ma sukces w ≥ 50% światów i mniejszy błąd niż A (cały przedział < 0) | sukces F < 25% | 0,45 |
| K2 | Treść porażek działa przyczynowo (S) | dla F i dla Z: pełna pamięć lepsza od tasowanej (przedział < 0), a tasowana nie lepsza od A | któraś tasowana nie jest gorsza od pełnej | 0,85 |
| K3 | Model świata daje coś ponad pamięć prób (S) | F lepsze od Z i od G (przedziały < 0) | F nie lepsze od Z lub G (dolna granica zysku < 0,02) | 0,7 |
| K4 | Sama ciekawość nie wystarcza (S) | F lepsze od B, B2 i C, każde o ≥ 0,10 | któraś ciekawość nie gorsza od F | 0,9 |
| K5 | Gdy błąd celu widać od razu (W), klasyczna metoda wystarcza | G nie gorsze od F o więcej niż 0,03 (cały przedział) | G gorsze o > 0,03 (cały przedział) | 0,4 |
| K6 | Liczy się widoczność etapu pośredniego (S) | F z zasłoniętą kredką gorsze od F (przedział > 0) | przedział obejmuje 0 | 0,85 |
| K7 | Wyjście z zastoju przez rzadkie skutki pomaga (S, L, H razem) | F lepsze od F0 (przedział < 0) | przedział cały ≥ −0,02 | 0,35 |

Wszystko pomiędzy: NIEROZSTRZYGNIĘTE.

**Dodatkowe przewidywania** (bez poprawki, opisowe): B2 ma lepszą wiedzę niż A, ale nie lepsze rysunki (0,5); listek szkodzi B i B2 bardziej niż F (0,6); P nie jest dużo lepsze od F (0,5).

## Testy przyczynowe (S, 24 ziarna, F i Z)

Do pamięci trafia wynik innej próby (tasowana); pamięć tylko 5 ostatnich prób (krotka); o celu wiadomo tylko „udało się / nie” (tak_nie); nie widać kredki (ukryj). Osobno F dostaje 100 prób na nowy rysunek: od zera albo z pamięcią życia F, A, B2 lub z pamięcią potasowaną; oraz to samo w ciele o zmienionych silnikach i progach siły (zmiana 0,3).

## Transfer do robota z E26

**Warunek uruchomienia:** w S metoda Z lub F jest lepsza od A (przedział < 0). To nie jest etap 2 E26: nie uczę żadnego modelu i nie ruszam egzaminu E26.1B.

Życie jak w E26 (te same przedmioty, ten sam zakres ruchów), zmienia się tylko reguła wyboru następnego ruchu: ślepy; zmiana własnego ruchu bez kryterium; **zamiar** „przedmiot ma być wysoko” (zmiana jednego z 10 ruchów, które podniosły spód najwyżej); kamień (rzadkie skutki); oba; pomieszany (zamiar z potasowaną pamięcią). Trzy sytuacje: jak w E26 (przedmiot zostaje, gdzie upadł, nowy co 20 ruchów); powtarzalna (odstawiany w to samo miejsce); jeden przedmiot przez całe życie (tu także CMA-ES). 16 ziaren, 2000 ruchów, główny odczyt po 1000.

Człowiek podaje tu zamiar (wysokość przedmiotu) i to, że liczy się także chwilowe uniesienie. Nie podaje chwytu, ściskania ani kolejności.

| Nr | Teza | POTWIERDZONA, jeśli | ODRZUCONA, jeśli | Daję szansę |
|---|---|---|---|---|
| R1 | Pamięć częściowych uniesień prowadzi do podniesienia | w sytuacji „jeden” zamiar daje ≥ 1 uniesienie w 1000 ruchach w ≥ 50% żyć i więcej niż ślepy oraz pomieszany (przedziały > 0) | mniej niż 25% żyć | 0,5 |
| R2 | Trzeba móc powtórzyć próbę w tej samej sytuacji | zamiar: „jeden” − „e26” > 0 (cały przedział) | przedział obejmuje 0 | 0,6 |
| R3 | To umiejętność, a nie jeden trik | 5 najlepszych ruchów unosi nowe przedmioty w ≥ 20% prób i częściej niż u ślepego (przedział > 0) | < 5% | 0,15 |

Uniesienie = spód przedmiotu po 0,5 s bezruchu ponad 15 mm wyżej niż na początku.
