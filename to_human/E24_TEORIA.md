# Czy robot może sam odkryć własne ciało i otoczenie? (dokument teoretyczny, 16.12.2026)

Tylko analiza. Nic nie zaimplementowano i nie uruchomiono żadnego treningu. Oznaczenia: **[Ź]** źródło, **[W]** wniosek własny, jeszcze niesprawdzony.

## Najkrócej
1. **Tak, w dużej części.** Losowe polecenia pozwalają rozdzielić trzy rzeczy: to, co rusza się zawsze z robotem, to, co rusza się tylko po kontakcie, i to, co od niego nie zależy. Każda z tych umiejętności jest znana osobno, część od 2003 roku.
2. **Nie znaleźliśmy** pracy, która łączy je wszystkie z rozpoznawaniem, *co* się zmieniło (oko, ramię czy świat), przy ok. 1000 własnych prób i bez gotowego modelu ramienia. Pewność średnia.
3. **Nie wszystko da się odkryć.** Część zmian daje identyczne obserwacje i żadna metoda ich nie rozróżni bez dodatkowego ruchu albo czujnika.
4. **Nasza samokalibracja z E23 ma dwie luki:** nie odróżni przestawionej kamery od zgiętej końcówki ani od przesuniętego zera serwa. Nie była na to sprawdzana.
5. **Wyuczony mechanizm raczej nie wygra dokładnością.** Może wygrać tylko tam, gdzie program zakłada coś nieprawdziwego.

---

## 1. Co wnosi π1
[Publikacja z 16.12.2026](https://www.pi.website/blog/pi1). Przeczytałem stronę; raportu technicznego w PDF nie.

| | π1 | my |
|---|---|---|
| pomysł | ruchy robota są w nauce od początku, na równi z obrazem, filmem i językiem | to samo, od pierwszego ruchu |
| model | 8 mld parametrów | ok. 0,13 mln (sieć z pilota E23) |
| dane | „duże i różnorodne”, liczby na stronie brak | 1000 własnych interakcji |
| nauczyciele | dane robotów, filmy, język, uczenie ze wzmocnieniem | nikt |

**Co można przenieść [W]:**
- **Polecenie jest częścią obserwacji, a nie dodatkiem.** Reprezentacja ma od początku odpowiadać na pytanie „co się zmieni, jeśli to zrobię”.
- **Przewidywanie obrazu po ruchu jako gęsta informacja zwrotna.** W π1 usunięcie tej części obniża wynik w krótkich zadaniach z 49,9 do ok. 44–45 sukcesów na godzinę [Ź]. U nas jedno pchnięcie daje trzy liczby, a obraz po nim tysiące punktów, choć bardzo od siebie zależnych.

**Czego przenieść się nie da:** uogólniania, które bierze się ze skali. Na stronie nie ma nic o odkrywaniu własnego ciała ani o nauce z małej liczby własnych prób. Użycie gotowych wag π1 złamałoby zasadę „tylko własne doświadczenie”.

**Wniosek [W]:** przy 1000 interakcji skalę trzeba zastąpić strukturą. Najtańsza to: „świat składa się z części, część porusza się razem, a wpływ rozchodzi się przez kontakt”.

## 2. Trzy rodzaje rzeczy i jak je rozpoznać
Robot wysyła polecenie **u** wylosowane niezależnie od tego, co widzi. Losowość jest tu kluczowa: dzięki niej związek między poleceniem a zmianą obrazu jest przyczynowy, a nie przypadkowy.

| rodzaj | definicja | test |
|---|---|---|
| **ciało** | zmiana zależy od u także wtedy, gdy nic nie dotyka niczego | zmianę wycinka obrazu da się przewidzieć z u, a po przetasowaniu poleceń już nie |
| **pośrednio sterowane** | zmiana zależy od u tylko wtedy, gdy ciało jest blisko | brak związku w ruchu swobodnym, związek po zbliżeniu |
| **niezależne** | zmiana nie zależy od u nigdy | brak związku w obu przypadkach; do tego próby bez ruchu |

**Przetasowanie poleceń** daje gotowy rozkład wyników przypadkowych, więc próg fałszywych odkryć można ustalić bez danych uprzywilejowanych.

**Trzy pułapki tej definicji [W]:**
- **Cień ramienia rusza się jak ciało.** Samo sterowanie ich nie odróżni. Odróżnia kontakt: cień niczego nie popycha.
- **Trzymany przedmiot staje się ciałem.** Widziano to w [MAVRIC](https://arxiv.org/abs/1912.13360) i [Ego-Foresight](https://arxiv.org/abs/2407.01570) [Ź]. Rozstrzyga puszczenie.
- **Nietknięty przedmiot to tło.** Robot może odkryć tylko to, czego dotknął.

## 3. Wspólna nauka z pięciu sygnałów
Dla każdej interakcji robot ma: obraz przed, polecenie u, odczyt stawów q, obraz po i błąd własnego przewidywania. Propozycja jednego celu nauki [W]:

**obraz po ≈ przesuń(obraz przed, ciało: J(x,q)·Δq; przedmiot: ruch sztywny zależny od kontaktu; reszta: nic)**

| sygnał | co rozstrzyga |
|---|---|
| obraz przed i po | co się ruszyło i czy razem |
| polecenie | czy to moja sprawka |
| odczyt stawów | czy ramię zrobiło to, co kazałem |
| błąd przewidywania | gdzie model jest zły; jego **wzór** podpowiada, co się zmieniło |

**Ile prób potrzeba na samo ciało? [W]** Łańcuch pięciu stawów i kamera to ok. 34 nieznane liczby. Pięć śledzonych punktów dodaje 15, razem 49. Jedna pozycja ramienia daje 10 równań, więc teoretyczne minimum to 5 pozycji, a rozsądne kilkanaście. Najtrudniejsze jest śledzenie tych samych punktów, a nie liczba równań. Dla porównania [Kemp i Edsinger](https://people.csail.mit.edu/edsinger/doc/kemp_edsinger_vizdev_icdl06.pdf) potrzebowali mniej niż 2 minut danych, a [MAVRIC](https://arxiv.org/abs/1912.13360) 100 poleceń [Ź].

**Wniosek dla budżetu:** ciało poznaje się tanio, ruchami w powietrzu. Droga jest fizyka pchania.

## 4. Sześć umiejętności
| umiejętność | jak mogłaby powstać | najbliższa praca | ocena |
|---|---|---|---|
| 1. własne ciało | test przetasowanych poleceń | Kemp 2006, MAVRIC, [DIJE 2025](https://arxiv.org/abs/2507.00446) | **znane** |
| 2. granice przedmiotów | co rusza się razem po kontakcie | [Fitzpatrick i Metta 2003](https://people.csail.mit.edu/paulfitz/pub/royal02grounding.pdf), [Pathak 2018](https://arxiv.org/abs/1806.08354) | **znane** |
| 3. kontakt i przyczyny | ruch, którego nie tłumaczy samo ciało | [Reichlin 2023](https://arxiv.org/abs/2309.05346), [Seitzer 2021](https://arxiv.org/abs/2106.03443) | **częściowo znane** |
| 4. zmiana sensora | przesuwa się też nieruchome tło | [Kalib](https://arxiv.org/abs/2408.10562), [HECK 2026](https://arxiv.org/abs/2611.41721) | **znane**, z modelem robota |
| 5. zmiana mechaniki | ciało nie staje tam, gdzie zwykle, tło stoi | [Bongard 2006](https://static.ias.edu/pitp/archive/2012files/Resilient_Machines%28Science06%29.pdf), [Sturm 2009](https://cvai.cit.tum.de/_media/spezial/bib/sturm09jp.pdf), [PEA 2026](https://arxiv.org/abs/2611.28308) | **znane** |
| 6. zmiana fizyki | ciało i tło bez zmian, inny skutek pchnięć | nasze E17–E21, HiP-MDP | **znane** |
| **1–6 w jednym mechanizmie, z przypisaniem przyczyny** | wzór błędu przewidywania | [Ni 2026](https://arxiv.org/abs/2606.19590): aktywne rozróżnianie usterek, ale z gotowej listy modeli | **nie znaleziono**, pewność średnia |

[Reichlin](https://arxiv.org/abs/2309.05346) jest najbliżej pytania głównego: dowodzi, że gdy przedmiot rusza się tylko po dotknięciu, położenia robota i przedmiotu da się wyznaczyć z dokładnością do stałego przesunięcia. Pokazano to w symulacji z jednym przedmiotem, w jednym ze środowisk na 10 000 prób [Ź].

## 5. Czego nie da się rozróżnić
Dostępne są tylko: obraz przed, polecenie, odczyt stawów i obraz po.

| A | B | dlaczego wyglądają tak samo | co rozstrzyga |
|---|---|---|---|
| ruch kamery | odwrotny ruch całej sceny z robotem | obraz zależy tylko od położenia względnego | nic, i nie ma to znaczenia dla działania |
| przestawiona kamera | zgięta lub wymieniona końcówka | przy stałym ustawieniu dłoni obie przesuwają końcówkę na obrazie | obrót dłoni, nieruchome tło |
| kamera obrócona wokół podstawy | przesunięte zero pierwszego serwa | ramię obraca się na obrazie tak samo | punkt na stole lub podstawie |
| powiększenie obrazu | inna odległość kamery | prawie to samo przy płaskiej scenie | ruch w górę i w dół |
| cały świat 2× większy | kamera 2× dalej | brak miary długości w obrazie | znana długość członu ramienia |
| słabszy napęd | zły odczyt stawów | końcówka staje w tym samym miejscu | porównanie polecenia, odczytu i obrazu |
| przesunięcie oczu b | niecentralny środek masy klocka | oba zmieniają punkt styku | obrót klocka: b zostaje w układzie stołu, środek masy obraca się z klockiem |
| większa masa | większe tarcie | wolne pchnięcie prawie od nich nie zależy; w E21 znikało tylko 10–14% niepewności | szybkie pchnięcie albo pomiar siły |
| dwa stykające się przedmioty | jeden większy | ruszają się razem | pchnięcie z innej strony |
| dowolnie wymieszane zmienne ukryte | zmienne „czyste” | to samo przewidywanie ([Locatello](https://arxiv.org/abs/1811.12359) [Ź]) | zmiana jednej rzeczy naraz |

Poza ostatnim wierszem to wnioski własne, w większości zgodne z listą z przeglądu literatury.

**Najważniejsze [W]:** część tych par rozstrzyga nie lepsza sieć, lecz **lepiej dobrany ruch**: próba bez ruchu, pojedynczy staw w powietrzu, obrót dłoni, pchnięcie wolne i szybkie. Jeśli coś tu może być nowe, to wybór ruchu, który rozdziela możliwe przyczyny. Sama zasada jest znana (Bongard 2006).

**Uwaga o naszym symulatorze:** robot nie dostaje dziś odczytu stawów. „Słabszy napęd” to w naszym kodzie ramię, które nie dochodzi do zadanej pozycji i o tym nie wie. Gdyby miał wiarygodne enkodery, odczytałby to bez kamery, dzieląc odczyt przez polecenie. To trzeba ustalić przed eksperymentem, bo inaczej jedna z umiejętności jest trywialna.

## 6. Ile naprawdę kosztuje samokalibracja
Samokalibracja z E23 nie używa pchnięć, ale nie jest darmowa:

| | ruchy | zdjęcia |
|---|---|---|
| wzorzec w dzieciństwie | 10 | 10 |
| każde sprawdzenie | 10 | 10 |
| jedno życie z pilota (zmiana co 25–55 pchnięć, ok. 25 sprawdzeń) | **ok. 260** | ok. 260 |

To ok. jedna czwarta budżetu 1000 interakcji. Pilot E23 tego nie odjął, więc jego porównanie z wersją bez samokalibracji faworyzuje samokalibrację.

**Zasada na przyszłość:** 1 interakcja = 1 polecenie ruchu zakończone zdjęciem, niezależnie od tego, czy coś popchnęło. Pchnięcia, zdjęcia, sekundy i droga ramienia są raportowane osobno. Wliczają się też sprawdzenia, które nic nie wykryły.

## 7. Minimalny eksperyment (propozycja)
**Pytanie:** czy mechanizm wyuczony z własnych ruchów rozpoznaje i naprawia zmiany równie dobrze jak zaprogramowany, przy tym samym budżecie 1000 interakcji?

| robot | co wie od programisty | czego uczy się sam |
|---|---|---|
| **N** bez sprawdzania | kalibracja z montażu | fizyka pchania |
| **P** program z E23 | budowa ramienia, model kamery, lista zmian | wygląd końcówki |
| **J** prosty punkt odniesienia | nic o ramieniu | lokalny związek polecenie–ruch obrazu |
| **U** wyuczony | tylko zasada z rozdziału 3 | ciało, przedmiot, kontakt i wzory własnych błędów |
| **U+** | jak U | jak U, i sam wybiera ruchy sprawdzające |
| **X** kontrola | jak U | polecenia przetasowane: nie powinien odkryć ciała |

Wszyscy dostają te same 1000 interakcji, te same pozycje i te same zdjęcia. Tylko U+ wybiera ruchy sam, więc korzyść z wyboru jest mierzona osobno.

**Zmiany:**
- *z listy programu:* kamera, napęd, przedmiot, fizyka;
- *spoza listy:* zgięta końcówka, przesunięte zero jednego serwa, inna ogniskowa, zasłonięta końcówka;
- *brak zmiany:* żeby policzyć fałszywe alarmy;
- *para z definicji nierozróżnialna* (rozdział 5). Dobry robot powinien powiedzieć „nie wiem”, a nie zgadywać.

**Miary:** trafność rozpoznania (tablica pomyłek), błąd mapy po naprawie, fałszywe zmienne w CREATE, sukces pierwszej próby, pełny koszt. Maski ciała i przedmiotu z symulatora służą tylko do oceny.

**Wstępne progi, do zapisania przed pomiarem:**
1. *Ciało odkryte:* zgodność z prawdziwą maską ≥ 0,7, a w kontroli X nie lepsza od przypadku.
2. *U nie gorszy od P* na zmianach z listy: różnica trafności z dolną granicą powyżej −0,10.
3. *U lepszy od P* na zmianach spoza listy: ≥ +0,15 i dolna granica powyżej zera.
4. *Całość się opłaca:* sukces pierwszej próby nie spada wobec N, mimo że ruchy sprawdzające zabrały część pchnięć.

**Co obaliłoby pomysł:** J wypada tak samo jak U (uczenie niepotrzebne), U przegrywa z P także poza listą albo koszt sprawdzania przewyższa zysk.

**Moje przewidywania:** próg 1: 0,75; próg 2: 0,35; próg 3: 0,4; próg 4: 0,35; J nie gorszy od U: 0,45.

## 8. Ocena oryginalności
| element | ocena |
|---|---|
| samowykrycie ciała, kalibracja kamery, pomiar napędu, każde osobno | **brak nowości** |
| jeden wyuczony mechanizm: trzy rodzaje rzeczy i przypisanie przyczyny, do 1000 prób | **nie znaleziono**, pewność średnia |
| uczciwa krzywa: dokładność wobec pełnego kosztu ruchów, wyuczony wobec zaprogramowanego | **nie znaleziono**, pewność średnia; wkład pomiarowy |
| odpowiedź „tego nie da się rozróżnić” jako część oceny | **nie sprawdzono osobno** |
| wybór ruchu rozdzielającego przyczyny | zasada **znana** |

Przegląd objął ok. 55 prac, wiele tylko w streszczeniu. „Nie znaleziono” nie znaczy „nie istnieje”. Oryginałów Tsaia–Lenza i Hyvärinena nie czytano.

## 9. Co to zmienia w E23
- **Prerejestracja E23 musi wliczać ruchy kalibracyjne do 1000 interakcji.**
- **Trzeba dodać dwie zmiany, których nasz program może nie rozpoznać:** zgiętą końcówkę i przesunięte zero serwa. Bez nich test rozróżniania jest zbyt łatwy.
- Reszta czeka na decyzję o E24.

---

# Rozwinięcie (noc 16/17.12.2026): wspólna nauka, cień i obalanie hipotezy
Nadal sama teoria. Minimalny eksperyment jest osobno: [E24_PROJEKT.md](E24_PROJEKT.md).

## 10. Cień czy ciało? Tak, da się je rozróżnić bez etykiet
Cień spełnia definicję ciała z rozdziału 2: rusza się po każdym poleceniu. Różni je **geometria**, a nie sterowalność.

| próba | cień | ciało | nasza geometria (E23) |
|---|---|---|---|
| **zmiana perspektywy** | leży na stole, więc między dwoma widokami przesuwa się dokładnie tak jak stół | wystaje nad stół, więc przesuwa się inaczej | kamera o 5 cm w bok: końcówka 4,5 cm nad stołem odbiega o 3,3 piksela, cień o 0 |
| **zmiana oświetlenia** | przesuwa się przy tej samej pozycji ramienia | stoi w miejscu | lampa o 30 cm: cień o 11 pikseli, końcówka o 0 |
| **kontakt** | przechodzi przez klocek i nic się nie dzieje | popycha klocek | bez liczby |
| **zasłanianie** | przyciemnia tło, wzór stołu widać dalej | zakrywa tło | bez liczby |

Liczby policzyłem z geometrii naszej wirtualnej kamery i lampy, bez żadnego uczenia (`logs/E23/cien_geometria.json`). Zasada dla perspektywy jest znana w widzeniu komputerowym: punkty na płaszczyźnie łączy jedno przekształcenie, a punkty ponad nią od niego odstają.

**Kto ma zmienić perspektywę lub światło? [W]** Robot nie rusza lampą ani kamerą nad stołem. Ma jednak kamerę na nadgarstku, którą rusza sam:
- w obrazie z nadgarstka **chwytak stoi w miejscu** mimo ruchu ramienia, a cień i stół się przesuwają;
- w obrazie znad stołu jest odwrotnie: chwytak się rusza, a stół stoi.

Część ciała, do której przymocowana jest kamera, to więc jedyna rzecz, która rusza się po poleceniu w jednym widoku i stoi w drugim. **Własny ruch zastępuje zewnętrzną zmianę perspektywy.** To najciekawszy pomysł tego dokumentu i jeszcze nic go nie potwierdza.

**Gdzie to zawiedzie:**
- **Tuż nad stołem.** Na wysokości pchania (1,5 cm) końcówka odbiega tylko o 1 piksel przy kamerze przesuniętej o 5 cm. W punkcie dotyku końcówka i cień są w tym samym miejscu.
- **Lampa tuż przy kamerze.** Cień chowa się za ramieniem i robot go nie zobaczy.
- **Gładki stół bez wzoru.** Robot nie ma na czym zmierzyć, jak przesuwa się stół.
- **Trzymany przedmiot** też stoi w obrazie z nadgarstka. Dopóki jest trzymany, zachowuje się jak ciało.

**Cień może się też przydać:** odstęp między końcówką a cieniem mówi, jak wysoko jest ręka (31 pikseli na 4,5 cm, 10 na 1,5 cm). To **znane**: [Fitzpatrick i Torres-Jara 2004](https://people.csail.mit.edu/paulfitz/pub/fitzpatrick04power.pdf) wykrywali tak zbliżający się dotyk.

**Literatura:** rozdzielanie obiektu i cienia na podstawie wspólnego ruchu jest **znane** ([Yacoob i Davis 2006](https://umiacs.umd.edu/node/13171)), podobnie rozdzielanie ich z wielu widoków. Robota, który sam odrzuca swój cień jako część ciała dzięki własnej zmianie perspektywy, **nie znaleźliśmy**. Szukałem krótko, pewność niska.

## 11. Wspólna nauka geometrii, obrazu, czucia własnych stawów i skutków działań
| część | co przewiduje | z czego się uczy | co wnosi do pozostałych |
|---|---|---|---|
| **geometria** | gdzie w przestrzeni jest każdy punkt ciała dla danych kątów | oba widoki naraz | mówi, co jest nad stołem, a co na nim |
| **obraz** | jak wyglądają części ciała i przedmiot | to, co porusza się razem | wskazuje punkty do geometrii |
| **czucie stawów** | gdzie ramię naprawdę stanęło | polecenie i odczyt | oddziela słaby napęd od przestawionej kamery |
| **skutki działań** | ruch klocka po kontakcie | 1000 własnych pchnięć | potwierdza, co jest ciałem: ciało popycha |

**Dlaczego wspólnie, a nie po kolei? [W]** Każda część rozstrzyga niejasność innej. Sam obraz myli cień z ciałem, a sama geometria nie wie, które punkty są moje. **Ryzyko:** błąd jednej części psuje pozostałe. W E21 więcej ukrytych zmiennych poprawiało przewidywanie i jednocześnie pogarszało działanie. Dlatego projekt porównuje naukę wspólną z nauką po kolei, zamiast zakładać, że wspólna jest lepsza.

**Najprostsza wersja, która może wystarczyć:** śledzone punkty i równania geometrii, bez sieci poza opisem wyglądu. Jeśli wygra z siecią, należy wybrać ją.

## 12. Co znaczy „robot odkrył reprezentację ciała”
Sama dobra maska ramienia nie wystarcza, bo może powstać z koloru albo z pamięci zdjęć. Hipoteza jest prawdziwa tylko wtedy, gdy reprezentacja jednocześnie:
1. **zależy od własnych poleceń,** a nie od samego ruchu;
2. **jest przestrzenna:** działa dla pozycji i widoków, których robot nie widział;
3. **jest używana:** po jej uszkodzeniu robot działa gorzej;
4. **zmienia się z ciałem:** rośnie po doczepieniu narzędzia i maleje po jego zdjęciu.

Każdy punkt ma w projekcie test, który może go obalić.
