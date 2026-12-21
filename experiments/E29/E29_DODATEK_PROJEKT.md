# E29, dodatek: trzy badania zaprojektowane, nieuruchomione

21.12.2026. To projekty. Nie wchodzą w koszt etapu 1 i nic z nich nie zostało uruchomione. Kryteria to szkice do zamrożenia po pilotażach.

Wspólne zasady jak w E29:
- sam obraz, enkodery i własne komendy;
- równy budżet interakcji;
- prawda tylko do oceny;
- trzy możliwe wyniki każdej tezy: POTWIERDZONE, ODRZUCONE, NIEROZSTRZYGNIĘTE.

## Badanie M: czy robot sam odkryje, co powinien pamiętać?

**Problem.** W etapie 1 korektor E dostaje gotową paczkę na każdy ruch: zamiar, przewidywanie, ruch, skutek. To my zdecydowaliśmy, co jest warte zapamiętania.

**Pomysł.** Robot dostaje surowy strumień bez podziału i bez wyróżnionych pól. Sam uczy się, co z niego zatrzymać w małej pamięci.

**Mechanizm**
- Wejście w każdej chwili: wszystko, co robot ma, bez etykiet. Czyli wektor cech obrazu wokół punktu (z własnego kodera uczonego na dzieciństwie), enkodery, komenda, cel. Nie liczymy za niego ani „przewidywania”, ani „skutku”.
- Pamięć: m_t = f(m_{t−1}, x_t), z wąskim gardłem. Pamięć ma d liczb, d ∈ {2, 4, 8, 16, 32}, i dochodzi do niej szum.
- Cel uczenia jest jeden: przewidzieć własne przyszłe obserwacje po ruchu. Nagrody nie ma i nie ma etykiet świata.
- Co zapamiętać, wynika z ciśnienia wąskiego gardła: zostaje to, co poprawia przewidywanie.

**Jak sprawdzić, co robot zapamiętał** (tylko do oceny)
1. **Odczyt liniowy.** Czy z pamięci da się odczytać prawdziwy kąt kamery i wzmocnienia napędów, choć nikt ich nie podał?
2. **Krzywa pojemności.** Błąd po zmianie w funkcji d. Jeśli do opisania zmiany potrzeba k liczb, krzywa powinna się załamać przy d ≈ k.
3. **Przeszczep pamięci.** Pamięć z życia w świecie X wklejona robotowi w świecie Y. Decyzje powinny stać się właściwe dla X, a skuteczność w Y spaść.
4. **Wymazywanie kierunków.** Usunięcie z pamięci kierunku, który koduje kamerę, powinno szkodzić tylko po zmianie kamery.

**Porównania**

| ramię | pamięć |
|---|---|
| R | surowy strumień, pamięć uczona (badane) |
| T | paczka z etapu 1 (to, co wybraliśmy my) |
| S | suma statystyk bez kolejności (średnie i kowariancje ruch–skutek) |
| O | wyrocznia: prawdziwe parametry świata podane wprost |
| Z | bez pamięci |

**Tezy**

| teza | POTWIERDZONE | ODRZUCONE |
|---|---|---|
| M1: surowa pamięć wystarcza | R nie gorszy od T o więcej niż margines i lepszy od Z | R ≤ Z (pamięć nic nie daje) |
| M2: pamięć koduje świat | odczyt kamery i napędów z pamięci R wyraźnie ponad poziom przypadku | odczyt na poziomie przypadku przy dobrym działaniu: robot pamięta coś innego, niż sądziliśmy (to też byłby wynik) |
| M3: przeszczep działa przyczynowo | po przeszczepie decyzje zgodne ze światem dawcy | brak zmiany decyzji |

**Ryzyko.** Jeden robot widzi mało różnych światów, a sieć uczy się używać pamięci dopiero przy dużej różnorodności (nasz E0, [ContextWorld 2026](https://arxiv.org/abs/2612.01530)). Dlatego Badanie M ma sens dopiero po etapie 1, gdy będzie wiadomo, czy brakuje architektury, czy doświadczeń.

**Koszt.** Ok. 4 h (12 robotów, 5 ramion, życia jak w etapie 1), 0 USD.

## Badanie R: czy robot sam odkryje elementarne ruchy i moment ich końca?

**Problem.** W E29 jeden „ruch” to jedna zmiana komendy, która trwa 1,2 s, bo tak ustaliliśmy. Długość i koniec ruchu są zaprogramowane.

**Pomysł.** Robot wysyła komendy co klatkę (30 razy na sekundę). Sam ma odkryć:
- powtarzalne kawałki ruchu;
- kiedy kawałek się kończy;
- jak je łączyć;
- jak je zmieniać zależnie od sytuacji.

**Mechanizm: słownik ruchów z własnych nagrań**
1. **Materiał.** Nagrania z własnego życia: komendy i ruch punktów w obrazie klatka po klatce.
2. **Koder.** Okno nagrania → kod z (kilka liczb) + długość. Dekoder: kod i bieżąca sytuacja → ciąg komend. Sytuacja wchodzi do dekodera, więc ten sam kod może dać inny ciąg komend w innej pozie albo po zmianie napędów.
3. **Koniec ruchu.** Osobna głowa przewiduje co klatkę, czy bieżący kawałek się skończył. Nie dajemy jej etykiet końca. Uczy się z tego, że po końcu dalszy ciąg przestaje być przewidywalny z samego kodu.
4. **Ile ruchów.** Słownik rośnie tylko wtedy, gdy nowy kod obniża błąd odtworzenia na odłożonych nagraniach (ta sama reguła co w E21).
5. **Łączenie.** Planer wybiera ciąg kodów, a nie komend.

To jest powrót do naszego pomysłu z tokenami, z jedną różnicą: nie zakładamy z góry dyskretnego słownika. Najpierw sprawdzamy, czy powtarzalne kawałki w ogóle istnieją w nagraniach.

**Testy**

| pytanie | pomiar | kontrola |
|---|---|---|
| Czy kawałki są powtarzalne? | to samo cięcie nagrań przy różnych ziarnach uczenia (zgodność granic) | cięcie co stałą liczbę klatek; cięcie losowe |
| Czy koniec jest odkryty, a nie narzucony? | granice pokrywają się z fizycznymi zdarzeniami: zatrzymaniem, zmianą kierunku punktu (prawda tylko do oceny) | granice losowe o tym samym rozkładzie długości |
| Czy da się je łączyć? | nowy ruch po ścieżce z 4 punktów: liczba interakcji do kryterium z planowaniem na kodach i na surowych komendach | słownik losowy tej samej wielkości |
| Czy zmieniają się z sytuacją? | po zmianie napędów ten sam kod daje inne komendy, ale ten sam skutek w obrazie | dekoder bez wejścia sytuacji |
| Przyczynowość | wyłączenie jednego kodu szkodzi wybiórczo zadaniom, które go używały | wyłączenie losowego kodu |

**Tezy.** R1: granice lepsze niż stałe i losowe. R2: planowanie na kodach wymaga mniej interakcji niż na surowych komendach. R3: wyłączenie kodu szkodzi wybiórczo.

**Co już istnieje.** [SPIRE 2026](https://arxiv.org/abs/2611.14840), [CABRA 2026](https://openreview.net/forum?id=qPRbaqMTnX), opcje w uczeniu ze wzmocnieniem, DMP, synergie mięśniowe. Mechanizm nie jest nowy. Nowy byłby pomiar na jednym robocie, z samego obrazu, z kontrolami przyczynowymi.

**Ryzyko.** Punkt po prostu jedzie do celu, więc w nagraniach może nie być żadnej struktury do odkrycia. Wtedy wynik „brak powtarzalnych kawałków” jest poprawnym wynikiem negatywnym dla tego zadania, a nie dla pomysłu. Żeby struktura mogła powstać, zadania muszą jej wymagać: ścieżki, omijanie, powroty.

**Koszt.** Ok. 6 h: sterowanie co klatkę jest droższe, do tego nowe zadania. 0 USD.

## Badanie U: czy robot odkryje własne ograniczenia i znajdzie inny sposób?

**Sytuacja.** W trakcie życia jeden napęd przestaje działać. Robotowi nikt o tym nie mówi. Dwie wersje:
- **zablokowany:** przegub stoi w miejscu;
- **bezwładny:** przegub nie trzyma (trudniejsza, dochodzi grawitacja).

Komenda dla tego kanału nadal jest przyjmowana, tylko nic nie robi.

**Czy cel jest wtedy w ogóle osiągalny?** Ramię ma 6 kanałów, a cel w obrazie to 2 liczby, więc zwykle zostaje wiele innych kombinacji. Ewaluator sprawdza to prawdziwą geometrią i dzieli cele na trzy grupy:
1. osiągalne bez zmiany sposobu (zepsuty napęd i tak nie był potrzebny);
2. osiągalne tylko inną kombinacją napędów;
3. nieosiągalne.

Najciekawsza jest grupa 2. Grupa 3 sprawdza, czy robot przestaje próbować.

**Co robot musi odkryć sam**
1. **Że coś przestało działać.** Sygnał: komenda poszła, a enkoder tego kanału się nie zmienił. Robot ma to zauważyć z własnych danych, bez wbudowanej reguły „sprawdź każdy kanał”.
2. **Że to trwałe.** Jedno potknięcie to nie awaria.
3. **Że ten sam skutek da się osiągnąć inaczej.** Do tego wystarczy model, który wie, jak każdy kanał przesuwa punkt, i planer, który omija kanał bez wpływu.
4. **Czego już nie da się zrobić.** Mapa własnych możliwości: które cele przestały być osiągalne.

**Ramiona**

| ramię | co robi |
|---|---|
| A | zamrożony W5c (nie wie o awarii) |
| B | serwo: Jakobian uczony na bieżąco; kolumna zepsutego kanału powinna sama spaść do zera |
| C | W5c + serwo |
| E | uczony korektor z etapu 1 |
| Eh | E z osobną, uczoną mapą „który kanał dziś na co wpływa” (czułość skutku na każdy kanał, uczona online) |
| O | wyrocznia: wie, który napęd nie działa |
| L | ten sam robot bez awarii (górna granica) |

**Miary**
- Cele z grupy 2 osiągnięte przy równym budżecie.
- Liczba interakcji od awarii do pierwszego celu z grupy 2.
- Zmarnowane ruchy: ile komend robot nadal wysyła na martwy kanał po 10, 20 i 40 interakcjach.
- Samowiedza: przed próbą robot ocenia, czy cel jest osiągalny. Porównanie z prawdą: trafność i kalibracja na grupach 1–3.
- Po naprawie napędu: czy robot zauważa, że kanał znowu działa, i ile ruchów to trwa.

**Tezy**

| teza | POTWIERDZONE | ODRZUCONE |
|---|---|---|
| U1: robot znajduje inny sposób | na grupie 2 badany wariant lepszy od A i nie gorszy od O o więcej niż margines | nie lepszy od A |
| U2: przestaje używać martwego kanału | udział komend na martwy kanał spada poniżej połowy poziomu sprzed awarii w 20 interakcjach | bez spadku |
| U3: wie, czego nie może | ocena osiągalności lepsza niż przypadek na grupach 2 i 3 | na poziomie przypadku |
| U4: zauważa naprawę | wraca do używania kanału w 20 interakcjach | nie wraca w 40 |

**Testy przyczynowe**
- **Fałszywa awaria.** Enkoder pokazuje brak ruchu, choć napęd działa. Robot kierujący się enkoderem powinien dać się nabrać. Robot kierujący się obrazem nie powinien.
- **Podmiana historii** między światem z awarią i bez niej (jak w etapie 1): czy decyzja o omijaniu kanału idzie za historią.
- **Awaria innego kanału niż w treningu.** Odróżnia zapamiętanie jednej awarii od ogólnej umiejętności.

**Moje przewidywania:** U1 dla serwa (B, C) 0,7, bo martwa kolumna Jakobianu powstaje sama. Dla uczonego korektora E 0,35. U3 0,3.

**Co już istnieje.** Adaptacja po uszkodzeniu to znany temat: Cully i in. 2015 („Robots that can adapt like animals”, Nature) używali mapy zachowań przygotowanej w symulatorze; RMA i pokrewne uczą się na losowanych awariach. Tu robot nie ma mapy z symulatora ani treningu na awariach. Ma tylko własne dzieciństwo.

**Koszt.** Ok. 3,5 h. Symulator trzeba obejść tak jak przy zmianie napędów: ewaluator podmienia komendę kanału na stałą, więc zamrożony kod zostaje bez zmian. Wersja „bezwładna” wymaga zmiany w symulatorze, czyli osobnej zgody.

## Proponowana kolejność

1. **Badanie U** (utrata napędu). Najtańsze, używa gotowego kodu etapu 1 i odpowiada na pytanie, które interesuje Cię najbardziej.
2. **Badanie M** (pamięć), jeśli etap 1 pokaże, że korektor w ogóle korzysta z historii.
3. **Badanie R** (elementarne ruchy). Najdroższe i najbardziej ryzykowne, wymaga nowych zadań.
