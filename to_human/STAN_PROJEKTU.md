# Stan projektu: krytyczny audyt E1–E25 (17.12.2026)

## Najważniejsze zastrzeżenie (E25)
**Wszystkie dotychczasowe wyniki dotyczą jednej umiejętności: pchania po stole.** Robot przenosi ją na walec, piłkę i nowe cele, ale nie potrafi celowo przewrócić, podnieść ani ułożyć przedmiotu. Przy prostym przesuwaniu prawie to samo osiąga wzór bez nauki. Szczegóły: `RAPORT_E25.md`, propozycja zmiany: `E25_PROJEKT.md`.

## Co zmieniły E21–E23
Rozdziały poniżej opisują stan po E20. Ta część ma pierwszeństwo tam, gdzie się różnią.

| pytanie | stan po E20 | stan teraz |
|---|---|---|
| Czy robot sam dodaje brakującą zmienną? | nic nie pokazane | **tak, wąsko** (E21): błąd −7,0% [−9,1; −4,9], 0 z 48 zbędnych zmiennych. Stała liczba zmiennych daje to samo, a zysk w zadaniach nie osiągnął progu |
| Czy robot widzi sam? | dostawał położenie | **tak w znanym wyglądzie** (E23): z kamerą 0,512, z zaszumionymi współrzędnymi 0,495. **W nowym wyglądzie słabo:** 0,540 → 0,292 |
| Czy uczone oczy są lepsze od prostej geometrii? | nie sprawdzono | **nie:** 51% wobec 63% dobrych odczytów w nowym wyglądzie |
| Czy robot zna własne błędy? | nie sprawdzono | **wielkość tak** (zgodność 0,62), **kierunek nie** (E22-0). Czy ta wiedza pomaga bardziej niż stała ostrożność, rozstrzygnie dopiero pełny E22 |
| Czy robot odróżnia przestawioną kamerę od zmiany świata? | nie sprawdzono | **samą kamerę tak** (98%), zmianę fizyki w połowie przypadków, nieznane uszkodzenia błędnie bierze za kamerę |

**Najkrócej:** działają osobne części, ale nie ma jeszcze jednego robota, który łączy je wszystkie. Szczegóły: `RAPORT_E21.md`, `RAPORT_E22_0.md`, `RAPORT_E23.md`.

---

# Audyt E1–E20 (16.12.2026)

Tylko symulacja, jeden klocek naraz, ramię SO-ARM100 w MuJoCo. Położenie klocka robot dostaje z szumem, nie z obrazu kamery. Nic z tego audytu nie było sprawdzone na prawdziwym robocie. Liczby pochodzą z `logs/` i `findings.md`, przedziały są 95%.

## Najkrócej
- **Mamy pierwszy działający łańcuch:** losowa zabawa → mały model skutków → samodzielnie odkryta zmienna opisująca świat → planowanie → wykonanie zadania, którego robot nie ćwiczył. Każde ogniwo sprawdzono na 24 ziarnach, a wkład odkrytej zmiennej powtórzono na świeżych danych.
- **W nieznanych światach łańcuch działa słabiej (E20).** Zmienna podnosi sukces pierwszej próby z 0,55 do 0,60, na granicy zapisanego progu. Pomaga głównie tam, gdzie nowy świat przypomina znany. Prawdziwa dynamika dałaby 0,86.
- **Nasz sposób odczytywania zmiennej nie jest lepszy od zwykłej średniej z błędów.** Wartość ma pomysł jednej liczby przy zamrożonych wagach, nie nasz algorytm odczytu.
- **Łańcuch jest wąski.** Jedna umiejętność (pchanie), jeden klocek naraz, dwa światy w dzieciństwie, tylko symulacja. Planistę, opis celu i położenie klocka dostarczamy my.
- **Największa przeszkoda:** robot umie tylko jedno, czyli pchać jeden klocek w znanych warunkach. W samym pchaniu ogranicza go niedokładny model: udaje się 59% pierwszych prób, a przy prawdziwej dynamice 92%.
- **Wiele wcześniejszych wniosków upadło.** „Szkoda uczenia na pochylonym stole” była błędem symulatora, a celowe dzieciństwo, wyuczony wybór doświadczeń, bramka aktualizacji i syntetyczny dźwięk nie pomogły.

---

## 1. Co rzeczywiście udowodniliśmy
Wszystko poniżej dotyczy symulacji i pchania jednego klocka.

| wniosek | dowód | siła |
|---|---|---|
| **Robot uczy się ustawiać klocek z własnych losowych pchnięć, bez pokazów** | po 1000 pchnięciach sukces 0,75–0,77, wzór bez nauki 0,61 (kwadrat) i 0,32 (prostokąt) | mocna |
| **Uczenie pochodzi z treści doświadczeń, nie z samego treningu** | prawdziwe skutki 0,78 / 0,68, skutki pomieszane 0,05 / 0,03 | mocna |
| **Jedna ukryta zmienna powstaje bez etykiet i rozpoznaje świat po 2–3 pchnięciach** | 24 ziarna, odzyskane 0,72 [0,69; 0,75] przewagi modelu znającego świat | mocna dla przewidywania |
| **Lepsze przewidywanie nie poprawiło ustawiania klocka** | nawet znajomość prawdziwego kąta dała +0,004 [−0,013; +0,022] sukcesu mimo błędu mniejszego o 53%; robot dochodzi do celu tylko trochę szybciej (−0,19 pchnięcia) | mocna |
| **Zespół 5 sieci jest lepszy niż jedna** | prostokąt 0,743 wobec 0,597, kwadrat 0,785 wobec 0,752 | mocna, ale to też 5 razy więcej wag |
| **Celowe dzieciństwo i wyuczony wybór doświadczeń nie pomagają** | +0,017 [−0,010; +0,045]; −0,019 [−0,034; −0,003] | umiarkowana, wynik negatywny |
| **Robot wykonuje nowe zadania pchania bez dodatkowej nauki** | 1000 pchnięć: 0,59 pierwszych prób i 0,87 w trzech próbach; wzór bez nauki 0,36, model niewytrenowany 0,00, prawdziwa dynamika 0,92 | mocna, ale zadania używają tej samej umiejętności |
| **Odkryta zmienna poprawia wykonanie nowych zadań** | niezależne powtórzenie: +0,050 [+0,023; +0,082] przy 1000 i +0,067 [+0,019; +0,115] przy 4000 (przedziały 98,3%); odwrócona zmienna szkodzi | mocna w dwóch znanych światach, efekt nieduży |
| **Odkryta zmienna pomaga też w nieznanych światach** (E20) | 6 nowych światów, 24 ziarna: +0,051 [+0,021; +0,084] przy 1000 i +0,086 [+0,055; +0,116] przy 4000 (98,3%) | umiarkowana: średnia na granicy progu, a bez świata „masa ×3” zostaje +0,033 [−0,001; +0,070] |
| **Jedna zmienna nie opisuje nowych światów** (E20) | odzyskuje 0,30–0,55 tego, co daje nauka od zera na miejscu, w pięciu z sześciu światów | mocna; nie wiadomo, czy brakuje zmiennej, czy różnorodności dzieciństwa |
| **Więcej doświadczenia poprawia generalizację** (E20) | 4000 zamiast 1000 pchnięć: nowe światy +0,074 [+0,048; +0,098] | mocna, ale w znanym świecie zysk jest dwa razy większy |
| **Obciążenie napędów skraca poznawanie przedmiotu tylko trochę** | błąd −2,1% [−3,0; −1,2]; jakość z 10 pchnięć po ok. 7,6 [5,4; 9,6] | umiarkowana, odczyt serw z modelu |
| **Syntetyczny dźwięk szkodzi** | błąd +4…+6% w czterech testach, 24 ziarna | mocna dla tej symulacji, nic nie mówi o prawdziwym mikrofonie |

## 2. Które wcześniejsze wnioski wymagają korekty
Pełna tabela: `KOREKTA_E9_E17.md`. Najważniejsze:
- **Obalone:** „uczenie na pochylonym stole szkodzi i niszczy starą wiedzę” (E16, E17-0/1/2). Po usunięciu błędnych danych −0,184 zmienia się w +0,032 albo +0,007.
- **Znak odwrócony:** „dzieciństwo i 300 pchnięć dorównują nauce od zera na 2300” (E15). Bez skażonego stołu −0,098 [−0,123; −0,074].
- **Podważone:** wolniejsze tempo nauki jako lekarstwo (E17-0/1) i bramka aktualizacji (E17-2). Leczyły problem, który był błędem symulatora.
- **Do replikacji:** wykrywanie stołu z własnych błędów (E17-0) i wszystko z E16, co wymaga światów ze stołem.

**Kosztowało to cztery kolejne eksperymenty.** Każdy z nich badał szczegóły zjawiska, którego nie było. Zabrakło prostego sprawdzenia, czy klocek nie przesunął się dalej, niż to fizycznie możliwe.

- **Do doprecyzowania:** „zmienna rozpoznaje świat po 2–3 pchnięciach” (E17-4). W E20 przy 1000 pchnięciach dzieciństwa kolejne obserwacje nie poprawiają przewidywania, a w światach pośrednich (7°, tarcie 0,6) zmienna zwiększa błąd o 19%.

## 3. Jakie błędy symulatora mogły wpłynąć na wyniki
| błąd lub uproszczenie | skutek | stan |
|---|---|---|
| łata o prawie zerowym tarciu na pochylonym, nieskończonym stole | zjazdy na dziesiątki metrów, 4–5% danych ze stołu | naprawione: nowe światy bez łaty, automatyczna kontrola danych |
| położenie klocka podane z szumem, bez kamery | zawyża skuteczność; nie mierzymy błędów widzenia | otwarte |
| tarcie opisane jedną liczbą dla całego blatu | prawdziwe blaty są niejednorodne | otwarte |
| obciążenie serw z modelu (E18) | niesprawdzone na naszym ramieniu | otwarte |
| dźwięk syntetyczny, głośność zależna od nacisku z założenia (E18) | wynik mówi o założonym dźwięku, nie o mikrofonie | otwarte |
| ściany i przeszkody jako strefy zakazane, nie bryły (E19) | robot nie zderza się z niczym naprawdę | otwarte |

Kontrola `src/sim/kontrola_danych.py` przejrzała 1,5 mln zapisanych przejść i wykrywa dawny błąd. Nie wykryje błędów, które wyglądają fizycznie poprawnie.

## 4. Co daje realną wartość
- **Własne doświadczenie zapisane w małym modelu skutków.**
- **Zespół kilku sieci** (za cenę liczby wag).
- **Planowanie kilku pchnięć naprzód na tym modelu.** W E19 planowanie 4 pchnięć zamiast 1 podniosło sukces z 0,28 do 0,59. Planistę napisaliśmy my, robot się go nie nauczył.
- **Odkryty kontekst:** poprawia przewidywanie (E17-4), a w zadaniach z ograniczeniami także działanie (+0,05…+0,07, E19-R). W zwykłym ustawianiu klocka nie pomaga. W nieznanych światach +0,05 przy 1000 i +0,09 przy 4000 pchnięciach (E20).
- **Nauka w docelowym świecie.** 1000 pchnięć na miejscu daje 0,75, a 4000 pchnięć w innych światach 0,68 (E20).
- **Mieszanie starych danych z nowymi** w każdej porcji nauki. Nauka jeden świat po drugim obniża sukces w starym świecie o 0,123, mieszana o 0,000.
- **Szybka pętla przy napędzie i trening z losowym opóźnieniem** (wcześniejsze badania ramienia).

## 5. Co można usunąć bez utraty skuteczności
- sterowanie ciekawością (+0,02 wobec losowych pchnięć, nierozstrzygnięte),
- „celowe dzieciństwo” z E15 i wyuczony wybór doświadczeń z E16,
- bramka aktualizacji z E17-2: losowe odrzucanie działa tak samo,
- hipotezy modelu językowego (11,25 USD, nie lepsze od klasycznej metody),
- uczony enkoder historii (ENC): więcej wag, kilka razy dłuższa nauka i gorsze rozpoznawanie niż ODKRYTY,
- osobne pchnięcia diagnostyczne przed zadaniem: 5 zamiast 0 daje +0,013 [−0,008; +0,035] (E20),
- obecny filtr ODKRYTEGO: prosta średnia błędów jest co najmniej tak dobra w zadaniach i lepsza w przewidywaniu (E20),
- adaptacja wag małą liczbą kroków: −0,01 [−0,03; +0,01] (E20),
- dźwięk z E18: 144 dodatkowe liczby na pchnięcie, 86 kB surowych danych i większy błąd.

## 6–8. Rozmiar, szybkość i koszt doświadczenia
| | wartość |
|---|---|
| model bez kontekstu | 5 sieci × 5126 = **25 630 liczb**, ok. 0,1 MB |
| model z odkrytym kontekstem | 5 × 5190 = **25 950 liczb**, ok. 0,1 MB |
| aktualizacja kontekstu po pchnięciu | 0,1–0,5 ms |
| ocena 512 możliwych pchnięć | ok. 1,5 ms |
| plan 4 pchnięć naprzód (E19) | ok. 32 ms na decyzję |
| interakcje w dzieciństwie | 1000 albo 4000 losowych pchnięć |
| rozpoznanie nowego świata | 2–3 pchnięcia |

Czasy zmierzone na procesorze M1 Max. Jedno pchnięcie trwa sekundy, więc obliczenia nie są ograniczeniem. **1000 pchnięć na prawdziwym robocie to kilka godzin pracy**, bo przy założonych 10–15 s na pchnięcie z odstawieniem klocka wychodzi 3–4 godziny (szacunek, niezmierzone).

**Cel 1000 interakcji jest osiągnięty tylko częściowo.** Przy 1000 pchnięciach odkryta zmienna odzyskuje 0,27 [0,21; 0,32] przewagi w przewidywaniu, a przy 4000 aż 0,72. W nowych zadaniach pomaga już przy 1000, ale mało. Sukces ustawiania prostokąta rośnie z 0,61 do 0,75, a nowych zadań z ok. 0,60 do ok. 0,68 (średnia z dwóch biegów).

## 9. Jak daleko jesteśmy od generalizacji na nowe czynności
**Na nowe cele: blisko. Na nowe rodzaje ruchu: daleko.**

| poziom | stan |
|---|---|
| nowy cel i nowe zakazy, ta sama umiejętność, znany świat | **działa:** 0,59 pierwszych prób, 0,87 w trzech próbach (E19) |
| to samo w świecie rozpoznanym samodzielnie spośród znanych | **działa trochę lepiej dzięki odkrytej zmiennej:** +0,05…+0,07 (E19-R) |
| to samo w nieznanych warunkach (inne tarcie, kąt, klocek) | **częściowo:** 0,60 pierwszych prób przy 1000 i 0,68 przy 4000; prawdziwa dynamika 0,86 (E20) |
| dwa przedmioty, popychanie jednego drugim | nie: model zna stan jednego klocka |
| chwytanie, podnoszenie, używanie narzędzi | nie: robot ma jedną umiejętność |
| prawdziwy robot z kamerą | nie sprawdzono |

- **Skąd bierze się ta generalizacja:** z planowania na modelu, nie z samej sieci. Sam planista bez wiedzy osiąga 0, a wyuczony model planujący jeden ruch 0,28.
- **Dlaczego tu dokładność pomaga, a w E17-4 nie:** przy ustawianiu klocka robot poprawia każdy błąd następnym pchnięciem. Przy ścianie jeden błąd kończy próbę.
- **Niewygodne porównania:** prosty wielomian na tych samych 1000 pchnięciach osiąga 0,51, a model z 200 pchnięć 0,46.

## 10. Co jest potencjalnie nowe, a co znane
| element | ocena |
|---|---|
| model skutków + planowanie + zmiana opisu celu | **znane** ([Visual Foresight](https://arxiv.org/abs/1812.00568), [PETS](https://arxiv.org/abs/1805.12114)) |
| wnioskowanie ukrytego kontekstu z historii | **znane** ([CaDM](https://arxiv.org/abs/2005.06800), [PEARL](https://arxiv.org/abs/1903.08254), [RMA](https://arxiv.org/abs/2107.04034)) |
| ukryta zmienna z algorytmu EM z rzadkimi zmianami | **znane składniki** (modele przełączające się); ich użycie przy tak małym budżecie może być wkładem inżynierskim |
| rozpoznanie świata przy zamrożonych wagach, mała sieć | **bardzo blisko istniejącej pracy** ([AP-SysID](https://arxiv.org/abs/2612.07122), poniżej 60 tys. wag, 23 prawdziwe interakcje) |
| rozłożenie na części: co poprawia przewidywanie, a co działanie, z górną granicą i kontrolami falsyfikującymi | **potencjalnie wartościowe** jako praca metodologiczna; E17-4 i E19-R razem pokazują, **kiedy** lepsze przewidywanie zmienia się w lepsze działanie: gdy błędu nie da się poprawić |
| dowód, że jeden błąd symulatora udawał „katastrofalne zapominanie” i jak go wykryć | **potencjalnie wartościowe** jako przestroga, jeśli znajdziemy to w innych środowiskach |
| robot sam dodaje zmienną, gdy wykryje jej brak, i rozdziela przyczyny działaniem, przy ~1000 interakcjach | **nic jeszcze nie pokazane** (E21, projekt). Samo pytanie jest znane od [HiP-MDP 2013](https://arxiv.org/abs/1308.3513); nowa może być wersja bez zapowiedzi zmian i z kontrolą zbędnych zmiennych |

Nie twierdzę, że któryś element jest nowy na pewno. Przegląd był ukierunkowany, nie wyczerpujący.

---

## Krytyczny przegląd literatury
### Prace, które podważają nasz kierunek
- **Pchanie jednego przedmiotu jest w dużej mierze rozwiązane.** [Bauza, Hogan, Rodriguez 2018](https://arxiv.org/abs/1807.09904) uzyskali na prawdziwym robocie sterowanie złożonym torem po ok. 10 punktach danych, a ok. 200 wystarczało, by dorównać modelowi analitycznemu. My używamy 1000–4000. Ich zadanie i pomiar położenia są inne, ale samo „mało interakcji” nie jest tu przewagą.
- **Lepsze przewidywanie nie musi dawać lepszego działania.** [Lambert i in. 2020](https://arxiv.org/abs/2002.04523) opisali dokładnie to, co zobaczyliśmy w E17-4: jakość przewidywania jednego kroku i jakość sterowania mogą się rozejść. Nasz wynik jest potwierdzeniem znanego zjawiska, nie odkryciem.
- **Niski błąd przewidywania nie dowodzi, że model korzysta z historii.** [ContextWorld](https://arxiv.org/abs/2612.01530) pokazuje, że modele uczone w jednym świecie prawie nie używają wcześniejszych obserwacji, a nauka w wielu światach pomaga nierówno. Dlatego w E17-4 są testy z podmianą i usunięciem kontekstu.
- **Planista wykorzystuje błędy modelu.** [Planners Exploit Deterministic Error](https://arxiv.org/abs/2611.11780) pokazuje na modelach o obniżonej precyzji, że liczy się nie wielkość błędu, lecz to, czy jest stały: planista przesuwa się ku ruchom, którym ten błąd sprzyja. Nasz model też ma stały błąd, więc to możliwa, niesprawdzona przyczyna straty wobec prawdziwej dynamiki.
- **Przyczyn nie da się rozdzielić samą obserwacją.** [Locatello i in. 2019](http://proceedings.mlr.press/v97/locatello19a.html) dowodzą tego bez dodatkowych założeń. Nasza zmienna też skleiła kąt z tarciem.
- **Duże modele mogą być prostszą drogą.** [V-JEPA 2](https://arxiv.org/abs/2506.09985) po obejrzeniu wideo i 62 godzinach danych robota wykonuje podnoszenie i odkładanie w nowych miejscach z sukcesem 65–80%. To więcej niż pchanie klocka, ale wymaga ogromnego uczenia wstępnego.
- **Skala nie gwarantuje praw fizyki.** [Kang i in. 2025](https://openreview.net/forum?id=DLlVjZQ7vD) pokazują, że modele wideo poza zakresem danych naśladują najbliższy przykład. To argument za małym systemem z działaniem, ale nie dowód, że nasz zrobi to lepiej.

### Prace, od których warto się uczyć
| obszar | praca | co z niej wynika |
|---|---|---|
| identyfikacja układu, aktywna percepcja | [ASID 2024](https://arxiv.org/abs/2404.12308) | celowe ruchy badawcze dały na prawdziwym robocie 6/9 wobec 0/9 i 7/10 wobec 3/10; aktywne pytanie opłaca się, gdy właściwość trudno zauważyć |
| małe modele z kontekstem | [AP-SysID](https://arxiv.org/abs/2612.07122) | najbliższy konkurent; trzeba się z nim porównać przed jakimkolwiek twierdzeniem o nowości |
| robotyka rozwojowa | [IMGEP](https://jmlr.org/papers/v23/21-0808.html) | robot sam stawia sobie cele; u nas cele z ciekawości nie pomogły |
| samodzielne umiejętności | [Diversity Is All You Need](https://openreview.net/forum?id=SJx63jRqFm), [Causal Curiosity](http://proceedings.mlr.press/v139/sontakke21a.html) | różnorodność zachowań bez nagrody; wymaga wielu interakcji |
| łączenie znanych elementów | [COSMOS](https://arxiv.org/abs/2310.12690), [Factored World Models](https://arxiv.org/abs/2202.05333) | osobny opis każdego przedmiotu pomaga w nowych układach; nasz model zna tylko jeden przedmiot |
| samodoskonalący się robot | [EmbodiedRSI](https://arxiv.org/abs/2610.10498) | na SO-101 z 46% do 71,3%, ale z gotowymi dużymi modelami |
| wiele zmysłów | [Tilt-Bot](https://arxiv.org/abs/2007.01851), [ManiWAV](https://arxiv.org/abs/2406.19464), [Hearing Touch](https://arxiv.org/abs/2405.08576) | dźwięk pomaga, gdy kontakt jest niewidoczny; w pchaniu zysk był mały (błąd 0,180 → 0,159) |

Liczby z prac podaję za ich autorami, nie sprawdzałem ich sam.
