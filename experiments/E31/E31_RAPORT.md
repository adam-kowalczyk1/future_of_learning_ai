# E31: gotowe śledzenie punktów i pamięć relacji

24.12.2026. Kryteria zapisane przed egzaminem: [E31_PREREGISTRATION.md](E31_PREREGISTRATION.md), commity `0aaf79d6` i `7fedf247` (widzenie). Tylko symulacja, koszt 0 USD, ok. 4,2 h z 5 h (22.12 7:56–10:23 i 24.12 od 15:04).

## Krótko

- **Pamięć wcześniejszych relacji nie pomogła.** Po powrocie do znanego świata robot z pamięcią trafia tyle samo co robot bez niej: −0,25 celu na 40 ruchów. Zysk co najmniej 0,5 celu w tym teście jest odrzucony.
- **Nawet pamięć idealna, z podpowiedzią, co i kiedy przywołać, nie dała wyraźnego zysku** (+0,06 [−0,6; 0,8]). Słabe wybieranie wspomnień nie jest więc jedynym problemem.
- **Same jednostki relacji działają.** Biją klasyczne serwo o 2,4 celu po zmianach i o 3,0 po utracie napędu.
- **Gotowe śledzenie punktów mierzy dokładniej, ale przewagi w celach nie udało się rozstrzygnąć.** Dawne śledzenie 3,0 celu, najlepsze gotowe 4,75, idealny pomiar 6,5 (tylko 6 robotów).
- **Teoria:** jednostka może korzystać z innych jednostek, ale samo układanie ich w poziomy nic nie dodaje.

## 1. Pamięć relacji (12 nowych robotów 236–247, idealny pomiar punktu)

Mediana celów na 40 ruchów:

| Wariant | Dom | Powrót do domu | Powrót do 1. zmiany | Znane zmiany w nowej kombinacji | Całkiem nowy świat | Utrata napędu | Wszystkie okresy po domu |
|---|---|---|---|---|---|---|---|
| A. Klasyczne serwo | 2,5 | 3,5 | 3,25 | 3,25 | 3,0 | 3,0 | 3,2 |
| B. Model + serwo z E30 | 6,0 | 6,0 | 4,0 | 3,5 | 3,25 | 4,75 | 4,6 |
| C. Jednostki bez trwałej pamięci | 7,0 | 7,5 | 4,25 | 3,5 | 3,5 | 7,5 | 5,7 |
| D. Jednostki z pamięcią całej listy | 6,75 | 6,75 | 4,5 | 3,5 | 3,25 | 6,5 | 5,5 |
| E. Jednostki same wybierają wspomnienia | 7,25 | 7,75 | 5,75 | 4,25 | 3,5 | 6,0 | 5,6 |
| D z przetasowaną pamięcią | 7,0 | 7,75 | 4,75 | 3,5 | 2,75 | 6,75 | 5,5 |
| E z przetasowaną pamięcią | 7,25 | 7,75 | 5,25 | 3,5 | 2,75 | 7,25 | 5,6 |
| *Sufit: przywołanie podpowiedziane* | 7,0 | 8,0 | 5,5 | 4,5 | 3,75 | 7,0 | 6,2 |

Median z tabeli nie należy odejmować: werdykty liczą różnice u tego samego robota. Przy powrocie do 1. zmiany E ma w tabeli o 1,5 celu więcej niż C, a mediana różnic u robotów wynosi 0,0 [−1,75; 1,75].

| Teza | Wynik (przedział 99,6%) | Werdykt |
|---|---|---|
| J1: jednostki lepsze od serwa | +2,4 [0,6; 4,0] | **POTWIERDZONE** |
| J2: jednostki lepsze od modelu z serwem z E30 | +1,4 [−0,7; 2,6] | **NIEROZSTRZYGNIĘTE** |
| J3: jednostki lepsze od serwa po utracie napędu | +3,0 [0,5; 6,25] | **POTWIERDZONE** |
| M1: przypominanie, cała lista (D > C) | −0,25 [−1,4; 0,25] | **ODRZUCONE** |
| M2: przypominanie, osobny wybór (E > C) | −0,25 [−1,0; 0,4] | **ODRZUCONE** |
| M3: mniejszy błąd w pierwszych 5 ruchach znanego świata | błąd ×1,07 [0,92; 2,8] | **ODRZUCONE** |
| M4: osobny wybór lepszy od całej listy (E > D) | +0,1 [−0,25; 0,9] | **NIEROZSTRZYGNIĘTE** |
| M5: generalizacja na nową kombinację znanych zmian | błąd ×0,89 [0,55; 1,06] | **NIEROZSTRZYGNIĘTE** |
| M6: szybsze uczenie całkiem nowego świata | −0,5 [−1,25; 0,5] | **NIEROZSTRZYGNIĘTE** |
| M7: liczy się treść wspomnień (E > E przetasowane) | +0,3 [0,0; 0,8] | **NIEROZSTRZYGNIĘTE** |
| M8: pamięć nie szkodzi | −0,15 [−0,8; 0,3] | **NIEROZSTRZYGNIĘTE** |
| M9: sufit, idealne przywołanie pomaga | +0,06 [−0,6; 0,8] | **NIEROZSTRZYGNIĘTE** |

**Trzy pojęcia osobno:**
- **Przypominanie:** brak zysku co najmniej 0,5 celu. Błąd na starcie też nie spadł o wymagane 10%.
- **Generalizacja:** błąd w nowej kombinacji znanych zmian spadł o 11%, ale przedział obejmuje brak zysku. To jedyne miejsce ze śladem korzyści. Opisowo E ma tam też +0,75 celu [0,25; 2,0] nad wersją z przetasowaną pamięcią, jednak to jedno z wielu porównań bez kryterium.
- **Szybsze uczenie nowego:** brak oznak. Mediana jest po złej stronie.

### Dlaczego pamięć nie pomogła (po fakcie, tylko opis)

1. **Wersja „bez pamięci” też coś pamięta.** Może wrócić do stanu z dzieciństwa, więc powrót do domu ma za darmo. Trwała pamięć mogła pomóc dopiero przy powrocie do 1. zmiany i w kombinacjach.
2. **Pamięć często przywołuje złe wspomnienie.** W całkiem nowym świecie E sięga po wspomnienie w pierwszych 5 ruchach w 71% okresów, choć żadne nie pasuje. W znanych światach błąd E w pierwszych 3 ruchach jest ok. dwa razy większy niż C (1,37 wobec 0,67 długości ruchu).
3. **Pamięć całej listy reaguje za późno.** D sięga po wspomnienie w pierwszych 5 ruchach tylko w 23% powrotów.
4. **Zostaje błąd, którego pamięć nie usuwa.** W ruchach 11–40 wszystkie warianty mylą się nadal o ok. połowę długości ruchu, także z idealnym przywołaniem.
5. **Po utracie napędu robot dalej próbuje nim ruszać.** U C 34% nieudanych celów kończy się prawie bez ruchu punktu mimo zmian komendy; w innych okresach 9–15%.

## 2. Widzenie

### Porównanie na identycznych nagraniach (pilotaż, 20 nagrań, 96 końców ruchu)

| Metoda | Licencja | Mediana błędu | Błąd dla widocznego punktu | Czas na M1 Max |
|---|---|---|---|---|
| BootsTAPIR 512 | Apache 2.0 | 6,4 px | 3,6 px | 0,57 s na ruch (6 klatek) |
| BootsTAPIR 256 | Apache 2.0 | 8,5 px | 5,4 px | 0,20 s na ruch (6 klatek) |
| CoTracker3 | niekomercyjna | 7,3 px | 4,5 px | ok. 0,3 s na okno klatek |
| TAPNext++ (tylko 10 nagrań) | Apache 2.0 | 9,2 px | 6,9 px | 0,58 s na klatkę |
| Dawne śledzenie | – | 5,7 px | 4,5 px | 0,74 s na ruch (36 klatek) |
| XFeat | Apache 2.0 | 27,5 px | 14,2 px | nie mierzono osobno |

- **Wiele punktów naraz:** nie poprawia położenia. Niezgoda między punktami dobrze wykrywa błąd (0,92, gdzie 1 to ideał, a 0,5 to zgadywanie).
- **Dryf:** po 1, 3 i 5 ruchach BootsTAPIR 512 ma 2,5, 6,5 i 8,3 px, a dawne śledzenie 3,8, 5,3 i 7,4 px.
- **Ponowne odnalezienie punktu:** BootsTAPIR 512 w 4 z 9 przypadków, CoTracker3 w 2 z 9.
- **Nagrania z E30 okazały się za łatwe.** Obecny robot robi ruchy 100–340 px, a tam były to zwykle 33 px. Pierwsza próba w pętli dała 0 celów, więc przed egzaminem poprawiłem płynność ruchu i zachowanie przy niskiej pewności.

### Egzamin w pętli sterowania (6 robotów 236–241, bez przyszłych klatek)

| Pomiar | Cele na 40 ruchów | Mediana błędu | Najgorsze 10% ponad | Pokrycie | Fałszywe „trafiłem” |
|---|---|---|---|---|---|
| Idealny | 6,5 | 0 px | 0 px | 100% | 0 z 72 |
| BootsTAPIR 512 | 4,75 | 3,5 px | 72 px | 100% | 12 z 66 |
| BootsTAPIR 512 z samooceną | 3,5 | 2,2 px | 54 px | 80% | 2 z 44 |
| Dawne śledzenie | 3,0 | 11,1 px | 106 px | 100% | 19 z 50 |

| Teza | Wynik | Werdykt |
|---|---|---|
| W1: gotowy model z samooceną lepszy od dawnego śledzenia | +0,75 [−2,0; 3,0] | **NIEROZSTRZYGNIĘTE** |
| W2: samoocena pomaga | −1,0 [−3,0; 0,5] | **NIEROZSTRZYGNIĘTE** |
| W3: widzenie wystarcza (najwyżej 0,5 celu gorzej od ideału) | −3,0 [−5,5; 0,0] | **NIEROZSTRZYGNIĘTE** |

- **Samoocena poprawia uczciwość, a nie wynik.** Fałszywych trafień jest mniej, ale 15% ruchów idzie na cofanie się.
- **Długie ruchy psują śledzenie.** Przy ruchach ponad 120 px pomiar mieści się w 10 px tylko w 21–50% przypadków, zależnie od metody.
- **Pamięci z obrazem z kamery nie sprawdziłem.** Zapisana reguła wymagała 70% wyniku idealnego, a wyszło 54%.

## 3. Hierarchia relacji (teoria, bez treningu)

Całość z literaturą i sprawdzeniem liczbowym: [HIERARCHIA.md](../../research_notes/jednostka/HIERARCHIA.md).

- **Jednostka jako wejście innej jednostki:** możliwe. Daje coś nowego tylko wtedy, gdy jednostki się mnożą, gdy między poziomami jest własny czujnik albo gdy jedna jednostka służy wielu sytuacjom.
- **Stabilność:** układ, w którym każda jednostka uczy się tylko lokalnie, może się rozpaść przy trzech i więcej poziomach. Wspólna suma to naprawia.
- **Przypisywanie przyczyn:** bez osobnego czujnika lub własnego eksperymentu nie wiadomo, który poziom się zmienił.
- **Liczba relacji:** osobne pamiętanie zmian kamery i napędów wymaga K + N wspomnień zamiast K·N.
- **Zapominanie:** osobne wspomnienia chronią przed nadpisaniem, ale im ich więcej, tym łatwiej o fałszywe przywołanie.
- **Powstawanie, zanikanie i łączenie:** da się opisać jedną regułą kosztu. Nie ma dowodu, że samo prowadzi do dobrej struktury.
- **Elementarne ruchy:** robot może je odkryć sam, ale zależą od tego, co obserwuje. Nie są uniwersalnym alfabetem.

**Co E31 mówi o tej teorii.** Teoria przewidywała, że przypomnienie zajmie 2–6 ruchów, a nauka od zera co najmniej 12. W symulacji ta przewaga nie zamieniła się w trafienia. To argument przeciwko budowaniu teraz kolejnych poziomów, ale nie dowód, że hierarchia nigdy nie pomoże.

## 4. Ograniczenia i odstępstwa

- Pamięć badałem z **idealnym pomiarem punktu**, którego prawdziwy robot nie ma. W części z kamerą robot dostawał prawdziwe położenie punktu na starcie każdego celu.
- Widzenie: tylko 6 robotów i 2 rodzaje zmian. Brak rozstrzygnięcia nie oznacza, że metody są równe.
- Wnioski o pamięci dotyczą tego robota, tego zadania i 40 ruchów na świat. Przy umiejętnościach, których nauka trwa setki ruchów, może być inaczej.
- Cztery werdykty leżą blisko granicy. Przy 200 innych losowaniach statystycznych utrzymały się J1 w 195, J3 w 193, M2 w 191 i M3 w 195. Pozostałe tezy o pamięci dały ten sam werdykt we wszystkich 200.
- Roboty 236–247 były zarezerwowane dla etapu 2 E29, który się nie odbył.
- Program egzaminu zmieniłem w trakcie części o pamięci (tylko gałąź z obrazem). Powtórzone życie robota 236 wyszło identyczne co do cyfry.
- O 9:48 pierwszego dnia zmieniłem kolejność prac, żeby część z kamerą miała więcej robotów. Widziałem już wtedy kilka jej wyników. Kryteriów nie zmieniałem.
- Limit 5 procesów przekroczyłem dwa razy pierwszego dnia: na ok. 15 s (9) i ok. 45 s (6). Każde zadanie ma też proces pomocniczy symulatora, który pracuje na zmianę z głównym.
- Praca była przerwana na dwa dni i komputer się restartował. Dzieciństwa czterech robotów ruszyły z punktów kontrolnych.

## 5. Kontrola

- Pamięć: 192 z 192 przebiegów (12 robotów, 8 wariantów, 2 zestawy celów). Każdy okres ma dokładnie 40 ruchów. Widzenie: 24 z 24.
- Osobny program policzył trafienia od nowa z surowych położeń. Mediany wszystkich 15 tez są zgodne.
- W M6 górny koniec przedziału wyszedł mu 1,0 zamiast 0,5. To szum losowania: milion losowań daje 0,5, a werdykt jest ten sam przy obu wartościach.
- Program kontrolny rozszerzyłem po zamrożeniu o M3 i M5 (dla nich porównuje tylko mediany). Kryteriów to nie zmienia.

Dane: `logs/E31/analiza.json`, `sprawdzenie.txt`, `czulosc.log`, `dlaczego.log`, `opoznienie.log`, `budzet.md`.

## 6. Rekomendacja

1. **Najpierw widzenie, bo tu jest największa strata: u tego samego robota od 1 do 3 celów mniej niż z idealnym pomiarem (6,5).** Najtańszy następny test: robot sam skraca ruch, gdy śledzenie jest niepewne, zamiast się cofać, z co najmniej 12 robotami. Do tego ponowne odnajdywanie punktu po zgubieniu.
2. **Potem martwy napęd.** Jednostka porównuje komendę z enkoderem, więc może sama wykryć, że napęd nie odpowiada, i wyłączyć go z planowania. Dotyczy to ok. jednej trzeciej nieudanych celów po utracie napędu.
3. **Pamięć i hierarchię odłożyć.** Wrócić do nich przy zadaniu, którego nauka jest droga (setki ruchów) i w którym części zadania się powtarzają. Najpierw sprawdzić sam sufit: jeśli idealne przywołanie nie pomaga, nie budować reszty.

**Dopisek z 24.12.2026, po analizie do projektu E32 (wyniki i werdykty bez zmian).** Punkt 1 rekomendacji był zbyt prosty. Punkt gubi się głównie wtedy, gdy zasłoni go ramię, a krótsze ruchy raczej same tego nie naprawią. Poza tym idealny pomiar widzi przez ramię, więc 6,5 celu nie jest uczciwym sufitem dla kamery. Szczegóły: [E32_PROJEKT.md](../E32/E32_PROJEKT.md).

**Dopisek 2 z 24.12.2026, po kontroli w E32 (werdykty bez zmian).** Warianty nie dostały w 100% tych samych celów: w części o pamięci 1–6% celów różniło się od celów wariantu C, w części z kamerą 1 z 94. Dobór celu zależy minimalnie od stanu symulatora po poprzednim celu. To dodatkowy szum w porównaniach; reguła losowania była dla wszystkich ta sama. Liczby: `logs/E32/cele_zgodnosc.log`.
