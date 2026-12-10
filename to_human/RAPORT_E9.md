# E9 — pchanie klocka bez oceny „udało się”: czy ciekawość pomaga? (Iteracja 101, 2026-12-09)

**Co sprawdzaliśmy:** ramię SO-ARM100 (w symulacji) uczy się pchać klocek do zadanego miejsca i obrotu. Nikt mu nie mówi, czy się udało — widzi tylko, gdzie klocek był przed pchnięciem i gdzie jest po. Pytanie: czy uczy się szybciej, gdy samo wybiera, co ćwiczyć, niż gdy pcha losowo?

Porównaliśmy:
- **L** — losowe pchnięcia (punkt odniesienia);
- **D** — wybiera pchnięcia tam, gdzie jego 5 modeli się nie zgadza, z zabezpieczeniami (badany);
- **LP** — sam wybiera cele tam, gdzie ostatnio robił postęp;
- **D0** — sama niezgoda 5 modeli, bez zabezpieczeń;
- **POMIESZANE** — skutki pchnięć pomieszane (kontrola: nie powinno działać);
- **HEUR** — reguła wpisana ręcznie, bez uczenia (klasyka).

Dwa klocki: kwadrat i prostokąt. 12 ziaren. Każdy uczeń dostaje 2000 pchnięć i zaczyna od zera. Co 100 pchnięć egzamin na 50 celach; trafienie = błąd najwyżej 5 mm i 5°. Na stole jest śliski róg, w którym skutku pchnięcia nie da się przewidzieć. Kryteria zapisane przed pomiarem (PREREG.md, commit 72fdd73).

## Wynik

Przy śliskim rogu, próg 5 mm i 5°:

| Uczeń | Kwadrat: średni sukces w trakcie nauki | pchnięć do 60% | po 2000 | Prostokąt: średni sukces | pchnięć do 60% | po 2000 |
|---|---|---|---|---|---|---|
| L (losowo) | 0,68 | 500 | 0,78 | 0,62 | 700 | 0,68 |
| **D (ciekawość z zabezpieczeniami)** | 0,70 | 500 | 0,82 | 0,64 | 600 | 0,75 |
| LP (własne cele) | 0,71 | 450 | 0,81 | 0,68 | 400 | 0,74 |
| D0 (sama ciekawość) | 0,60 | 650 | 0,67 | 0,58 | 700 | 0,67 |
| POMIESZANE (kontrola) | 0,06 | nigdy | 0,05 | 0,02 | nigdy | 0,03 |
| HEUR (reguła ręczna) | — | — | 0,61 | — | — | 0,32 |

„Pchnięć do 60%” to mediana z 12 ziaren; wszyscy poza kontrolą doszli do 60% w każdym ziarnie. Koszt z góry: zero (start od zera); jeden bieg to 2000 prawdziwych pchnięć, czyli ok. 84 minuty pracy ramienia.

- **D wobec L:** średni sukces większy o 0,021 (kwadrat, p = 0,029) i 0,025 (prostokąt, p = 0,014). Za mało na zapisany próg p < 0,01. Pchnięć do 60%: tyle samo na kwadracie, o 14% mniej na prostokącie (próg był 20%).
- **LP wobec L:** większy o 0,029 (p = 0,008) i 0,065 (p = 0,0002). Pchnięć do 60%: o 10% mniej na kwadracie, o 43% mniej na prostokącie.
- **D0 wobec L:** gorszy o 0,085 i 0,041. Tak samo bez śliskiego rogu, więc to nie wina szumu. D0 pcha 1,7× częściej klocek poza stół.
- **Śliski róg prawie nic nie zmienia:** bez niego wszyscy są trochę lepsi, a kolejność zostaje ta sama.
- **Modele świata nie są lepsze u „ciekawych”:** błąd przewidywania na egzaminie u D, LP i D0 nie jest mniejszy niż u L. Zysk bierze się z tego, jakie pchnięcia trafiły do danych.
- **Reguła ręczna:** przy 5 mm uczniowie ją biją (o 17–21 punktów na kwadracie, 36–42 na prostokącie). Przy 15 mm i 15° reguła ma 0,89 i 0,82, uczniowie 0,93–0,97.

## Werdykt

**NIEROZSTRZYGNIĘTE** — ciekawość z zabezpieczeniami (D) daje tylko ok. 2 punkty średniego sukcesu więcej niż losowe pchnięcia (p = 0,029 i 0,014 przy progu 0,01). Na kwadracie nie skraca nauki wcale, na prostokącie o 14%.

Obok werdyktu: własne cele według postępu (LP) spełniają kryterium na prostokącie, na kwadracie nie. Sama ciekawość bez zabezpieczeń (D0) szkodzi.

## Analiza dodatkowa (niezarejestrowana): czy 5 modeli zgodnie się myli?

Zrobiona po recenzji, bez nowych biegów. Nie zmienia werdyktu.

**Jak policzone:** dzienniki nie miały przewidywań 5 modeli przy każdym pchnięciu. Odtworzyłem je przez powtórzenie uczenia na zapisanych pchnięciach (48 biegów D0 i D). Zgodność wag z zapisanymi w biegu sprawdziłem po 250, 500 i 2000 pchnięciach: największa różnica wynosi 0.

**Dopisek 2026-12-09 (dodatkowa blokada po błędzie znalezionym w strojeniu R4):** sprawdziłem, czy do powtórzonego uczenia weszły wszystkie zapisane pchnięcia. We wszystkich 48 biegach weszły (razem 95 884 pchnięcia, 1991–2000 na bieg), a odtworzenie ma wiersz dla każdego zapisanego pchnięcia od 25. w górę. Dwa biegi powtórzyłem w całości z tą blokadą w kodzie: wynik identyczny z wcześniejszym, różnica wag 0. Liczby z analizy zgodności zostają bez zmian. Plik: `logs/E9/zgodnosc_blokada.json`. Brakujące do 2000 pchnięcia to próby, w których z bieżącego położenia klocka ramię nie miało żadnego wykonalnego pchnięcia (próba liczy się do budżetu, klocek wraca na losowe miejsce; pchnięcia zrzucające klocek ze stołu są zapisane) — zgadza się to z licznikiem biegu we wszystkich 120 biegach; średnio na bieg (kwadrat / prostokąt): L 3,5 / 2,7; D 1,3 / 1,1; LP 0,9 / 1,3; D0 4,1 / 3,3; POMIESZANE 3,5 / 2,7.

**Jak często duży błąd poprzedzała niska rozbieżność modeli (dolna połowa).** 0,50 = rozbieżność nic nie mówi; 0 = zawsze ostrzega.

| Uczeń, klocek | górne 10% błędu | błąd > 10 mm | błąd > 20 mm |
|---|---|---|---|
| D0, kwadrat | 0,41 | 0,44 | 0,38 |
| D0, prostokąt | 0,33 | 0,45 | 0,42 |
| D, kwadrat | 0,18 | 0,21 | 0,16 |
| D, prostokąt | 0,33 | 0,39 | 0,34 |

**Krzywa kalibracji** — średni błąd położenia (mm) w 5 równych przedziałach rozbieżności, od najmniejszej do największej (cały bieg, poza śliskim rogiem):

| Uczeń, klocek | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| D0, kwadrat | 8,4 | 8,5 | 8,5 | 8,8 | 12,0 |
| D0, prostokąt | 9,3 | 9,3 | 9,3 | 9,7 | 11,7 |
| D, kwadrat | 3,8 | 4,2 | 4,6 | 5,4 | 8,7 |
| D, prostokąt | 6,2 | 6,3 | 6,5 | 7,2 | 9,6 |

- **Tak, modele często mylą się zgodnie.** Od 16% do 45% dużych błędów zdarzyło się przy niskiej rozbieżności.
- **Większa rozbieżność znaczy większy błąd dopiero w najwyższym przedziale.** W czterech niższych błąd jest prawie taki sam.
- **Związek jest słaby:** korelacja rozbieżności z błędem (Spearman) poza rogiem to 0,13–0,49. W śliskim rogu na początku nauki u D0 nie ma jej wcale (−0,02 i −0,12; tylko 5–8 biegów miało tam dość pchnięć).
- **Przewidziany przez model szum ostrzega lepiej:** pod koniec nauki korelacja z błędem 0,43–0,63.

Zastrzeżenie: to pchnięcia, które uczeń sam wybrał, a progi „niska” i „duży” liczę wewnątrz każdego biegu.

## Czego to nie mówi

- To symulacja: jeden stół, dwa klocki, pchanie zamkniętym chwytakiem, położenie klocka znane z małym szumem (1,5 mm, 1°), bez kamery.
- Egzamin co 100 pchnięć, więc „pchnięć do 60%” ma dokładność 100.
- Zespół ma zawsze 5 modeli; 3 i 10 nie mierzyłem.
- Czas obliczeń na wybór pchnięcia z tego biegu jest nieporównywalny (dzielony procesor: L ok. 1–2 ms, pozostali 4–8 ms). Osobny pomiar na wolnym procesorze (2026-12-10 01:36 UTC, jeden proces naraz): losowy wybór z jedną siecią ok. 0,4 ms, wybór z pięcioma sieciami 1,5–1,8 ms na pchnięcie — na obu klockach. To ok. 4 razy więcej obliczeń, ale nadal bez znaczenia wobec czasu samego pchnięcia.
- Bieg był wstrzymany na 47 minut i wznowiony; gotowe wyniki się nie zmieniły. W przerwie, na prośbę, podałem częściowy obraz kwadratu — analiza końcowa szła według zapisanych kryteriów.

## Co dalej

R4 w symulacji (zmiana tarcia podkładki): prosta korekta o ostatni błąd wobec jednego modelu wobec pięciu modeli. Wynik powyżej podpowiada, żeby mierzyć tam oba sygnały — rozbieżność modeli i przewidziany szum. Wcześniej kończy się pilot E10 (runda 0 = uczeń LP po 250 pchnięciach, sukces 0,53).

Pliki: `logs/E9/analysis_main.json`, `logs/E9/zgodnosc_modeli.json`; wpis `findings.md` 1zm.
