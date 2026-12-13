# E15 — dzieciństwo w świecie pchania (projekt, krytyka; bez treningów)

**Pytanie główne:** czy swobodna eksploracja przed otrzymaniem zadania przyspiesza późniejsze uczenie się jakościowo nowych zadań?

## Świat (już zbudowany, bez nowych modułów)
Ramię SO-ARM100 w MuJoCo pcha klocek po stole (`src/sim/pchanie.py`, `src/sim/pchanie_ukryte.py`, uczniowie z `scripts/E9.py`, zmiany z `scripts/R4.py` i `scripts/R4b.py`). Uczeń widzi tylko obraz z „kamery”: położenie i kąt klocka z szumem. **Ukrytych parametrów fizyki nie dostaje nigdy.** Uczy się modelu w przód (5 sieci) wyłącznie z własnych pchnięć, a cele osiąga, przeszukując ten model.

## Dwie fazy, równy łączny budżet
| faza | budżet (do ustalenia w pilocie) | co się dzieje |
|---|---|---|
| **1. „dzieciństwo” albo trening zadaniowy** | P = 2000 pchnięć na zwykłym świecie (jak w E9) | uczeń zbiera doświadczenie według swojej reguły |
| **2. seria nowych zadań** | 3 zadania × Q = 300 pchnięć | każde zadanie to inna, jakościowo różna zmiana świata; uczeń ćwiczy według tej samej reguły i się uczy |

**Ramiona (ta sama sieć, te same kroki nauki; różni się tylko wybór doświadczeń w fazie 1):**
- **K0 — zadaniowo od początku:** w fazie 1 każde pchnięcie to próba dopchnięcia klocka do losowego celu z rozkładu zadań. Uczy się na tych samych zapisach skutków.
- **K1 — dzieciństwo losowe:** losowe osiągalne pchnięcia (uczeń L z E9).
- **K3 — dzieciństwo według postępu uczenia:** własne cele tam, gdzie błąd przewidywania najszybciej spada (uczeń LP z E9).
- **Z — od zera (odniesienie):** bez fazy 1. Dwa warianty:
  - **Z0** dostaje tylko Q pchnięć na każdym zadaniu, czyli pokazuje, ile daje sama faza 2;
  - **Z+** dostaje P + Q pchnięć od razu na nowym świecie, czyli ten sam łączny budżet, ale całość na zadaniu.

W fazie 2 **wszyscy ćwiczą tak samo** (próby dopchnięcia do celów, ta sama reguła wyboru ćwiczeń). Różni ich więc tylko to, co przynieśli z fazy 1. Wyjątek: w wariancie przeszczepu niżej.

## Jakościowo różne nowe zadania (zmiany świata, uczniowi nieznane)
Każde ziarno dostaje losową kolejność trzech z pięciu zmian:
1. **dynamika:** tarcie podkładki × 2 (z R4);
2. **percepcja:** kamera przesunięta o 10 mm (z R4b);
3. **ciało:** napęd wykonuje 95% drogi (z R4b);
4. **geometria:** inny klocek, prostokąt zamiast kwadratu (z E9);
5. **grawitacja:** stół pochylony o 10° (z R4b, wersja b).

Zmiany nie kumulują się: każde zadanie startuje z wag po fazie 1 (pomiar A). Osobno badam też serię, w której wagi przechodzą z zadania na zadanie (pomiar C).

## Co mierzę, osobno
- **A. Wiedza początkowa:** sukces na 50 stałych celach przy 0 pchnięć na nowym zadaniu (zero-shot) oraz na zwykłym świecie po fazie 1.
- **B. Szybkość uczenia:** **zysk** ponad własny start: pole pod krzywą (sukces − sukces na starcie) w 300 pchnięciach, ocena co 50 pchnięć. Dodatkowo liczba pchnięć do odrobienia połowy luki między startem a sufitem zadania. Sufit to Z+ po pełnym budżecie na tym zadaniu.
- **C. Trwałość:** w serii 3 zadań z wagami przenoszonymi dalej sprawdzam, czy przewaga szybkości z zadania 1 utrzymuje się na zadaniach 2 i 3. Sprawdzam też, czy szybkość rośnie z numerem zadania, czyli czy uczeń uczy się uczyć.
- **D. Transfer wiedzy czy meta-uczenie:**
  - **Wiedza** przenosi się przez wagi modelu. Jej ślad to wyższy start (A).
  - **Strategia uczenia** to reguła wyboru ćwiczeń i jej statystyki rejonów (K3). Test **przeszczepu**: świeża sieć bez wiedzy z fazy 1 dostaje regułę wyboru ćwiczeń K3 ze statystykami z fazy 1. Jeśli uczy się nowego zadania szybciej niż świeża sieć z regułą losową, przenosi się sposób uczenia, a nie wiedza.
  - **Porównanie przy równym starcie:** zysk liczony od własnego startu i analiza zysku przy kontroli poziomu startu, liniowo po ziarnach.

## Kontrole
- **POMIESZANE:** faza 1 jak K1, ale skutki przypisane innym pchnięciom. Wiedza z dzieciństwa powinna wtedy zniknąć.
- **„Zmiana zerowa”:** faza 2 na zwykłym świecie. Pokazuje, ile z „szybkości” to po prostu dalsza nauka tego samego.

## Statystyka i werdykt (zapisane z góry)
- 12 ziaren na klocek (KW, PR), pary po ziarnie.
- Test permutacyjny różnicy w B, uśrednionej po zadaniach. Porównania: K3 − K0, K1 − K0, K3 − K1 i K3 − Z+, z korektą Holma.
- **POTWIERDZONE:** K3 albo K1 ma zysk B większy niż K0 przy p < 0,05 po korekcie, i ta przewaga utrzymuje się w zadaniu 3 serii (C).
- **ODRZUCONE:** tylko gdy przedział 95% różnicy B leży cały w progu równoważności ±0,02 pola.
- **NIEROZSTRZYGNIĘTE:** wszystko inne. Wynik negatywny opisuję jako ograniczenie tej metody, świata i budżetu.

## Ryzyko powtórzenia E9 i R4 — i co nowego
**Co już wiemy:**
- E9: LP i losowe pchnięcia przy nauce jednego świata od zera; LP lepsze od losowych (+0,03 i +0,07 pola).
- R4: powrót po zmianie tarcia uczniów uczonych na danych losowych; przewaga pięciu modeli to wyższy poziom, a nie szybszy powrót.
- R4 103b: dane ze starej podkładki pomagały bardziej niż 2000 pchnięć od zera na nowej.

**Co powtarzamy (i używamy jako sprawdzenia, nie jako wyniku):**
- K1 i K3 w fazie 1 to dokładnie L i LP z E9 (2000 pchnięć, łata szumu włączona). Ich wagi po 2000 pchnięciach są zapisane dla 12 ziaren × 2 klocki, więc fazy 1 dla wiedzy nie trzeba liczyć od nowa. Ale statystyk rejonów LP E9 nie zapisywał, więc do testu przeszczepu K3 trzeba powtórzyć fazę 1 z ich zapisem: te same ziarna, wagi powinny wyjść identyczne jak w E9, co będzie sprawdzeniem;
- zysk po tarciu × 2 dla K1 to prawie R4.

**Czego dowiemy się nowego:**
1. czy **sposób** zbierania doświadczenia przed zadaniem (zadaniowy, losowy, według postępu) zmienia **szybkość** późniejszego uczenia, a nie tylko poziom startowy. R4 miał tylko dane losowe, a E9 nie miał późniejszych zadań;
2. czy to działa przy **jakościowo różnych** zmianach (percepcja, ciało, geometria, grawitacja), a nie tylko przy tarciu;
3. **rozdzielenie wiedzy od strategii uczenia** przez test przeszczepu, czego dotąd nie mierzyliśmy;
4. **trwałość i uczenie się uczenia w serii zadań:** czy szybkość rośnie z numerem zadania.

**Krytyka uczciwie:**
- W tym świecie strategia uczenia (K3) jest regułą wybraną przeze mnie, a nie wyuczoną. Przeszczep może więc pokazać tylko, czy przenoszą się statystyki rejonów, a nie „mechanizm uczenia wymyślony przez system”. Pytanie o samodzielne tworzenie mechanizmów zostaje tu otwarte.
- K0 w tym świecie różni się od K1 głównie rozkładem danych. Efekty mogą być małe, rzędu tych z E9 (+0,02–0,07).
- Sufit Z+ zależy od zadania: przy tarciu × 2 kwadrat ma niski sufit (R4 103b).

## Koszt (szacunek przed pilotem)
- **Faza 1:** K0 od nowa (24 biegi po 2000 pchnięć) i K3 powtórzone z zapisem statystyk (24 biegi). K1 i POMIESZANE z zapisanych wag E9.
- **Faza 2:** 2 klocki × 12 ziaren × ok. 8 ramion i wariantów × 3 zadania × 300 pchnięć, plus seria z przenoszeniem wag.
- Z czasu R4 (8,5 h pracy procesów za 384 biegi po 350 pchnięć) wychodzi rząd 20–30 h pracy procesów, czyli przy 4 procesach ok. 6–8 h na Macu. Dokładny czas podam po pilocie (1–2 ziarna).
- 0 USD, bez AWS.
