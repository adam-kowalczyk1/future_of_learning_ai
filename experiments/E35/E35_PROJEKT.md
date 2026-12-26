# E35: ramię SO-101 kręci rysikiem (Apple Pencil 1. gen.), symulacja

Prośba użytkownika z 2026-12-26: po łapaniu ramię ma „normalnie kręcić tym Apple Pencilem w jakiś fajny, cool sposób”. Ruch ma wymyślić sieć ucząca się od zera; nie piszemy go ręcznie.

## Trzy poziomy, od najłatwiejszego
1. **Śmigło:** rysik mocno w szczękach, obraca się cały nadgarstek. Zakres stawu to ok. 320°, więc nie da się kręcić bez końca.
2. **Wahadło między szczękami:** szczęki lekko puszczają i rysik obraca się w nich od rozpędu i ciężaru. Sprawdzenie geometrii (co 10°, model z D415): swobodne są tylko dwa odcinki po ok. 90°. Dalej koniec rysika uderza w chwytak albo kamerę, więc **pełny obrót między szczękami jest niemożliwy**.
3. **Podrzut z pół obrotem:** pełne kręcenie wymaga wypuszczenia rysika. Przy locie 0,42 s trzeba ok. 2,1 m/s w górę i 430°/s obrotu; czy silniki to dadzą, jeszcze nie sprawdzono.

`animacja.py` to pokaz z ruchem wpisanym ręcznie (prośba użytkownika), bez nauki i bez sił. Nie jest wynikiem ani wzorem dla sieci.

## Sonda możliwości (`czy_mozliwe.py`, ziarno 0, 40 s, 2026-12-26)
Losowe szukanie ślepych ruchów okresowych, próby po 4 s, bez żadnej nauki. Najwięcej z rysikiem utrzymanym do końca: 120°; najwięcej przed wypadnięciem: 215°. Najlepszy ruch powtórzony na 16 różnych fizykach utrzymał rysik tylko w 12% z nich.
Wniosek: wahadło między szczękami jest w tym modelu możliwe, ale ślepy ruch jest kruchy. Kąt 215° dotyczy rysika, który zaraz potem wypadł, więc nie przeczy granicy z geometrii.

## Nauka
Nagroda za kąt obrotu rysika względem chwytaka, dopóki rysik jest trzymany; kara za upuszczenie, uderzenie w stół i szarpanie. Wiele światów naraz, losowe tarcie, masa i siła silników. Najpierw nauczyciel ze stanem z symulatora, potem ewentualnie uczeń z D415. Kryteria zapiszemy osobno, przed oceną.

## Ryzyka przeniesienia
Obrót w szczękach zależy od tarcia, luzu przekładni i bardzo lekkiego docisku, którego prawdziwe serwo może nie umieć utrzymać. Potrzebuje też ruchów dużo szybszych niż bezpieczne 10°/s z procedury R1. Prawdziwe ramię: tylko po osobnej zgodzie.

## Wzór od użytkownika i co z niego wynika (2026-12-26, 19:40–19:52)
Wzór: https://www.youtube.com/shorts/wvhLQgMWFYU. Długopis robi pełne kółka między dwoma palcami, dłoń prawie stoi.
- `szukaj_ruchu.py`: ruch z bujaniem nadgarstka kręci końcami rysika ok. 0,9 obr/s (fizyka policzona, bez sieci); po dopracowaniu 10–11 z 12 nowych fizyk bez upuszczenia przez 15 s. **Użytkownik odrzucił:** nadgarstek ma się prawie nie ruszać.
- `szukaj_spokojny.py`: z karą za ruch nadgarstka 4 z 4 prób kończą się rysikiem, który się nie kręci (wynik negatywny; po ok. 5–8 pokoleń szukania, więc nie dowód niemożliwości).
- Geometria: pełny obrót między szczękami przy nieruchomym nadgarstku wymaga, by od osi obrotu do końca rysika było najwyżej ok. 58–68 mm (chwyt 10–20 mm bliżej końców palców). Połowa Apple Pencila ma 88 mm. Brakuje więc 2–3 cm: potrzebny rysik do ok. 12 cm albo dłuższe palce chwytaka [INFERRED, model z siatek i brył].

## Nauczyciel z dwoma palcami (2026-12-26, od 20:20)
Prośba użytkownika: najpierw nauczyciel, czyli dwa palce, w których rysik kręci się idealnie jak na filmie (ruchy nie muszą być te same), potem ramię odwzorowuje to u siebie. Klatki filmu obejrzane; podane przez użytkownika współrzędne zgadzają się z nimi na oko (sprawdzone m.in. 0,07 s).
- `palce.py` (CEM, ruch okresowy, bez sieci). Rysik trzymany za środek: 5 z 5 szukań stanęło na ok. pół obrotu (wynik negatywny).
- **Pionowa oś stożka i chwyt ok. 35 mm nad środkiem rysika:** wahadło stożkowe, z rachunku ok. 2 obr/s bez napędu; palce tylko uzupełniają straty. Pełne obroty także wtedy, gdy dłoń stoi, a rusza się jeden palec z jednym stawem. Start: rysik już rozpędzony.
- Ślepy ruch jest kruchy: na 24 nowych fizykach przez 5 s rysik utrzymało 10 (A), 15 (B), 3 i 0 (C) z 24, mediana 1,1–2,5 obrotu. Rysik się zsuwa, bo nic tego nie koryguje.
- Wariant D (dzisiejszy chwytak, palec tylko się otwiera i zamyka, dłoń przesuwa się do 10 mm): pół obrotu, nie kręci (jedno szukanie, 150 s; nie dowód niemożliwości).
- `nauczyciel_palce.py`: sieć ucząca się od zera (SAC), zna stan rysika, palce do ok. 200°/s, połowa prób od bezruchu. Warianty A (4 ruchy), C (2), J (jeden staw). Założenie do sprawdzenia: mały opór obrotu w styku (0,3–1,2 mm), typowy dla twardych palców, nie dla miękkiej gumy [HYPOTHESIS].
- 2026-12-26 ok. 20:40, uwaga użytkownika do filmu `palce_pierwsze_krecenie.mp4`: „prawie dobrze”, ale końcówka rysika za blisko (rozumiem: palce trzymają za blisko końca rysika; wiadomość urwana). Po powrocie: chwyt ok. 21 mm od środka (38:62 jak na filmie) zamiast 35 mm i mniejszy ślizg.
- Nauka sieci (n_A, n_C, n_J) przerwana po ok. 5 min na prośbę użytkownika („Najpierw łapanie, potem kręcenie”); wtedy umiała tylko trzymać (0 obr/s). Wagi w `logs/E35/n_*`.
