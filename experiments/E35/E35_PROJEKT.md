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
- **2026-12-27 ok. 00:56, powrót do kręcenia** (łapanie zaliczone, `E34_RAPORT.md`). Zmiany: chwyt 21 mm od środka (uwaga użytkownika); nagroda rośnie od małych kółek (sin² nachylenia), bo w biegach n_* poniżej 12° nie było żadnej zachęty i sieć tylko trzymała. Biegi `k_A`, `k_C`, `k_J` (ziarno 1, najwyżej 60 min, start od zera). Miernik `kreci` bez zmian: z bezruchu, bez upuszczenia przez 8 s, ≥ 1 obr/s w drugiej połowie, przy nachyleniu ponad ok. 12°.
- **Biegi `k_*` zatrzymane po ok. 13 min (wynik negatywny):** nadal samo trzymanie, 0 obr/s. `sonda_oporu.py`: bez ruchu palców rozpędzony rysik staje w ułamku sekundy (0 obrotów) przy każdym sprawdzonym chwycie i ścisku, więc sieć nie trafiała na udane kręcenie.
- **`ewolucja.py`:** jednowarstwowa sieć (15 cech stanu rysika), wagi szukane CEM. 128 nowych fizyk, 5 s, jedno ziarno na wariant.
  - Dłoń zupełnie nieruchoma (A i C, chwyt 21/28/35 mm, 12 min): obrót gaśnie, mediana 0,4–0,6 obrotu z rozpędu i ok. 0,1 z bezruchu (wynik negatywny).
  - Dłoń przesuwa się poziomo do 10 mm bez obracania (8 min), chwyt 21 mm, jeden palec stoi, drugi ma dwa ruchy (HC): z rozpędu mediana 2,1 obrotu, najlepsze 10% ponad 5,2; z bezruchu mediana 0,2, najlepsze 10% ok. 5. Oba palce ruchome (H): 0,7 i 0,2. Jeden staw (HJ): 1,0 i 0,5, ale upuszcza 88% i 60%.
- **`s_*` (2026-12-27 ok. 01:30):** duża sieć (SAC) uczy się poprawki do małej sieci; ziarno 1, najwyżej 60 min. Miernik `kreci` bez zmian.
- **Biegi `s_*` zatrzymane po ok. 20 min:** z bezruchu 0–0,2 obr/s (niezaliczone). `od_czego.py` (mała sieć HC, 256 nowych fizyk): o kręceniu decyduje **opór skręcania w styku**. Z rozpędu: 0,3–0,6 mm → średnio 0,93 obr/s, 0,6–0,9 mm → 0,52, 0,9–1,2 mm → 0,01.
- **Korekta błędu:** wyżej napisano, że 0,3–1,2 mm to „twarde palce, nie miękka guma”. Rachunek ze styku Hertza (siła 1,6 N, 3π/16·μ·a) mówi odwrotnie: twardy plastik ok. 0,02 mm, twarda guma/TPU ok. 0,18 mm, miękka guma lub skóra ok. 0,5 mm [INFERRED, niezmierzone]. Dotychczasowe próby dotyczyły więc palców miękkich.
- **Od 2026-12-27 ok. 01:55 (`TWARDE=1`):** twarde, gładkie palce: tarcie 0,3–0,6, opór skręcania 0,02–0,2 mm. Dla ramienia oznacza to szczęki z gołego plastiku albo z twardymi nakładkami; ich prawdziwe tarcie trzeba będzie zmierzyć. Ewolucja, ziarno 2: HC, H, HJ, C, J, chwyt 21 mm.
- **Twarde palce, mała sieć (ewolucja 8 min, ziarno 2), 128 nowych fizyk, 5 s:** H z bezruchu: mediana 5,1 obrotu, trzyma do końca 25%; z rozpędu 5,7 i 41%. HC z bezruchu 4,3 i 21%, z rozpędu 4,7 i 28%. C (dłoń nieruchoma) z rozpędu 3,4 i 48%, z bezruchu 0,3 i 83%. Jeden staw (HJ, J): 0,1–1,0 obrotu, z rozpędu wypada zawsze (na razie negatywne). Pełne kółka obejrzane na klatkach filmu (`film_siec.py`, `logs/E35/mala_H.mp4`). Wada: palce zsuwają się ku krótszemu końcowi i rysik wypada.
- **`t_*` (2026-12-27 ok. 01:58):** duża sieć (SAC) uczy się poprawki do tych małych sieci, twarde palce: H, HC, C; najwyżej 60 min.
- **`t_HC`, `t_C` zatrzymane po ok. 20 min:** 0–0,14 obr/s z bezruchu (niezaliczone). `t_H` uczy się dalej.
- **Ruchy jak w SO-101 (2026-12-27 ok. 02:27):** jedna szczęka stoi, druga tylko się otwiera i zamyka, chwytak przesuwa się bez obracania. Ewolucja 10 min, ziarno 3, twarde szczęki, 128 nowych fizyk, 5 s, z bezruchu. **Przesuw do 25 mm (RD) działa:** chwyt 10 mm od środka: mediana 6,1 obrotu, trzyma 75%, co najmniej 5 obrotów i bez wypadnięcia 67%; chwyt 21 mm: 5,9, 48% i 46%. Przesuw do 10 mm (R): 0,4–0,6 obrotu, nie kręci w 10 min szukania. Uproszczenia: chwytak rusza się idealnie i natychmiast (do 0,3 m/s), szczęki to walce, brak ramienia, kamery i opóźnień, stan rysika znany z symulatora.
- **`rd_10`, `rd_21`:** duża sieć na tych małych sieciach, najwyżej 60 min.
- **`rd_10`, `rd_21` zatrzymane (ok. 03:00):** po 28 min z bezruchu 0–3%, gorzej niż mała sieć, z której startowały (poprawka 0,7 zepsuła jej ruch). `rd_10b`: poprawka zmniejszona do 0,25; równolegle dalsza ewolucja na próbach do 10 s.
- **Czy SO-101 zdąży (`czy_ramie_zdazy.py`, sama geometria, 6 przebiegów na ustawienie):** ramię może powtórzyć ruch małej sieci RD (chwyt 10 mm), obracając chwytak tylko o 4–11°, ale stawy potrzebują w szczytach ok. 200°/s (zakresy 15–30°). To granica silnika przyjęta w modelu i dużo więcej niż dzisiejszy strażnik (10°/s). Ruch sieci jest też szarpany (przyspieszenia ok. 14 m/s²). Wersja na ramię musi być wolniejsza i gładsza.
- **Nauczyciel gotowy (2026-12-27 ok. 03:43):** `t_H2` zaliczył drugi sprawdzian, 85,9% (`E35_KRYTERIA.md`). Film: `logs/E35/nauczyciel_kreci.mp4`.
- **RD (ruchy jak w SO-101), dalsza ewolucja na 10 s, ziarna 4 i 5:** z bezruchu trzyma do końca 38% i 40%, mediana ok. 10,7 obrotu. Duża sieć `rd_10b` po 45 min: 28% (gorzej niż mała). Sprawdzianu RD (ziarno 8300) jeszcze nie robię.
- **RG (od ok. 03:45):** jak RD, ale chwytak nadąża z opóźnieniem ok. 70 ms i porusza się najwyżej 0,24 m/s na oś, bliżej prawdziwego ramienia. Ewolucja 15 min, ziarno 6, chwyt 10, 16 i 21 mm.
- **RG, wynik (2026-12-27 ok. 03:59):** 128 nowych fizyk, 5 s, z bezruchu: chwyt 16 mm: mediana 4,5 obrotu, trzyma 56%; 21 mm: 4,2 i 56%; 10 mm: 3,2 i 16%. Opóźnienie ok. 70 ms i wolniejszy ruch nie blokują kręcenia. `rd_10b` skończona: 22% (niezaliczone, gorzej niż mała sieć).
- **`rg_16`, `rg_21`, `rd_21c` (od ok. 04:02):** duża sieć, dyskonto 0,99, poprawka 0,3. Kara za przesuwanie się rysika w szczękach dopiero powyżej 25 mm od zadanego miejsca; dawna (od zera) mogła zachęcać do trzymania zamiast kręcenia [HYPOTHESIS]. Równolegle dalsza ewolucja RG 16 mm na próbach do 10 s (ziarno 7).
- **`rg_16`, `rg_21`, `rd_21c` zatrzymane ok. 04:25 (negatywne):** po ok. 25 min z bezruchu kręci 8%, 5% i 2%, bez poprawy względem małych sieci.
- **Przyczyna wypadania (`jak_wypada.py`, 64 próby po 8 s, ziarno robocze 501):** w sześciu sprawdzonych układach (RG 16, RG 21, RD 21; mała i duża sieć) rysik zawsze zsuwał się w dół przez szczęki, zwykle po 4–6 s. Ani razu nie wypadł bokiem ani górą. Zaliczony nauczyciel `t_H2` też traci rysik tylko w ten sposób (15 z 64).
- **Błędy w nauce:** (1) duża sieć w wariantach R* nie widziała wysokości ani prędkości chwytaka, choć nim ruszała; (2) złagodzenie kary za ślizg do 25 mm było krokiem w złą stronę, teraz tolerancja 10 mm. Mała sieć dostała trzy wejścia: zsunięcie rysika razy kierunek obrotu (2) i wysokość chwytaka. Starsze pliki dużych sieci R* wymagają kodu sprzed tej zmiany (commit 0a06dd4d).
- **RG 16 mm, ziarno 7 (przed poprawką, 128 nowych fizyk, 10 s, z bezruchu):** trzyma 59%, mediana 8,5 obrotu. Punkt startowy dla `ewz_16_8`, `ewz_16_9` i dużej sieci `rg_16z` (od ok. 04:26); `ewz_21_8` rusza z RG 21 mm.
- **Po poprawce (04:51):** 128 nowych fizyk, 10 s, z bezruchu: RG 21/8 trzyma 70%, RG 16/8 66%, RG 16/9 54%; mediany 8,4–8,6 obrotu. Duża `rg_16z`: trzymanie 8 s 75–95% (przedtem `rg_16` 8–30%), ale kręci ≥1 obr/s najwyżej 52% (3. min), potem 5–16%: stożek zwęża się do ok. 19°, a miara liczy pełne obroty dopiero od 37°. Kara za zsuwanie przeważyła nad nagrodą za kółka. Zatrzymana.
- **`rg21a/b/c`, `rg16a` (od ok. 04:53, 45 min):** dodatkowa nagroda za obroty liczone jak w sprawdzianie (waga 2); warianty: kara za zsuwanie 0,3 / 0,15, siła poprawki 0,3 / 0,6. Zapisywana także sieć najlepsza na ziarnach roboczych (`siec_naj.pt`).
- **`rg21a/b/c`, `rg16a` skończone 05:37 (negatywne):** w ostatnim pomiarze kręci 20%, 11%, 0% i 14% z 64 prób; najlepsze chwilowe 34% (`rg21a`). Sieci kręcą szybciej, ale gubią rysik. Zsuwanie trwa ok. 5 s, a dyskonto 0,99 to horyzont ok. 2 s [INFERRED].
- **Od ok. 05:40 (45 min):** `rg21d` (dyskonto 0,997, nagroda za kółka 0,7), `rg21e` (0,997 i 2), `rg21f` (0,99 i 0,4), start z RG 21/8; ewolucja `ewd_21_10`, `ewd_16_11`: od razu próby 10 s i premia za spełnienie warunku sprawdzianu.
- **Dłuższy horyzont (06:23):** `rg21d` na 256 próbach roboczych: trzyma 72%, warunek sprawdzianu 45%; `rg21e` 41% i 31%; `rg21f` 36% i 27%. Do sprawdzianu nie dochodzi.
- **Sedno (`czy_podciaga.py`, ziarno robocze 502, 96 prób):** nauczyciel `t_H2` ma stan równowagi: przy zsunięciu 25–35 mm podciąga rysik (mediana 0,8 mm/s w górę). Sieci RG nie podciągają: rysik zjeżdża stale ok. 3–5,5 mm/s przy każdym zsunięciu. Ich 10 s to odwlekanie, nie stabilne kręcenie, i dłuższa próba skończyłaby się upadkiem [INFERRED].
- **Od ok. 06:25 (45 min):** `rg21g`, `rg21h` (nagroda za podciąganie, start z rysikiem zsuniętym do 40 mm, epizody do 12 s) i ewolucja `ewl_21_12`, `ewl_16_13` z karą za prędkość zsuwania. Pytanie: czy jedna ruchoma szczęka i ruch ramienia w ogóle potrafią podciągać rysik.
- **Podciąganie, wynik (07:10, negatywny):** `rg21g` na 256 próbach roboczych trzyma 80%, warunek sprawdzianu 25%; `rg21h` 15% i 14%. Zsuwanie wolniejsze tylko u `rg21g` na początku (1,6–2,3 mm/s przy 25–45 mm), podciągań 0–5%. Ewolucja: +2,6 i +2,8 mm/s z bezruchu, trzyma 91% (21 mm) i 82% (16 mm), warunek sprawdzianu 23% i 34%. Wolniejsze zsuwanie idzie w parze z wolniejszym kręceniem.
- **Film:** `logs/E35/ruchy_so101.mp4`, `rg21d`, 5 kolejnych prób po 10 s bez wybierania.
- **Dalej (do decyzji użytkownika):** (1) nakładki na szczęki z płytkim rowkiem, żeby rysik nie zjeżdżał (najpierw w symulacji); (2) ta sama szczęka, ale kręcenie w krótkich seriach z poprawianiem chwytu. Bez nowych biegów, dopóki nie wybierze.
