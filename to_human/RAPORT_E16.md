# Raport E16-0 i E16-1 — czy sieć sama nauczyła się wybierać doświadczenia? (2026-12-14)

Wykresy: `to_human/RAPORT_E16.html` (te same dane, słupki błędów 95%). Dane surowe: `logs/E16/main/*.json` (24 jednostki), analiza: `logs/E16/main_analiza.json`, prerejestracja: PREREG.md, Iteracja 109 + dopiski 1 i 2.

## Odpowiedź na pytanie
**Nie.** W tym układzie sieć nie nauczyła się samodzielnie wybierać doświadczeń, dzięki którym uczy się skuteczniej w nieznanym świecie niż przy losowych celach albo przy dobrze dostrojonej stałej regule. Werdykt wg prerejestracji: **ODRZUCONE** (sześć światów testowych, 24 jednostki = 12 ziaren × 2 klocki).

## Liczby główne (sukces po 300 pchnięciach w nowym świecie; start jest identyczny dla K0, K0los, E16-0, E16-1: 0,568)
| ramię | sukces po 300 |
|---|---|
| K0 (cele zadaniowe, to samo co w E15) | 0,599 |
| K0los (losowe cele) | 0,583 |
| K1 / K3 (dzieciństwo z E15; inny start: 0,536 / 0,565) | 0,583 / 0,597 |
| **E16-0** (dostrojona stała reguła wyboru doświadczeń) | 0,599 |
| **E16-1** (uczone oszacowanie wartości doświadczenia) | 0,590 |
| E16-1s (pomocnicze: uczone na „niespodziance”) | 0,505 |

- E16-1 − E16-0: **−0,009 [−0,021; +0,003]**, E16-1 − K0: **−0,009 [−0,024; +0,008]**, E16-1 − K0los: +0,007 [−0,008; +0,023] (p_Holm 1,0 / 1,0 / 0,63). Oba przedziały mieszczą się w zapisanym wcześniej marginesie ±0,03 → ODRZUCONE (efekt większy niż 3 p.p. wykluczony w tym układzie).
- **Nawet E16-0 (dostrojona stała reguła) nie bije K0:** +0,000 [−0,017; +0,017]. Na światach walidacyjnych dostrojona reguła była lepsza od „czystego kosztu” (KW 0,775 wobec 0,715; PR 0,735 wobec 0,615), ale to najlepsza z 24 konfiguracji na 8 światach, więc ta przewaga jest zawyżona wyborem i nie przeniosła się na światy testowe.
- Osobno: światy **poza zakresem** treningu (tarcie ×2, rozmiar 1,3, stół 10°): NIEROZSTRZYGNIĘTE; E16-1 − K0los +0,034 [+0,007; +0,061] (p_Holm 0,043), ale E16-1 − E16-0 +0,021 [−0,001; +0,044] (0,092) i E16-1 − K0 +0,012 [−0,006; +0,032] (0,136) — nie wszystkie trzy porównania przeszły, więc nie ma potwierdzenia. **Nowe rodzaje zmian** (inny klocek, napęd 0,85, środek masy 15 mm): E16-1 jest **gorsze** od E16-0 o −0,040 [−0,057; −0,022] i od K0 o −0,030 [−0,048; −0,010] (formalnie ODRZUCONE).

## Dlaczego sieć niczego się nie nauczyła (diagnostyka na danych treningowych)
- Etykieta „o ile spadł błąd modelu na własnych sondach po bloku 5 pchnięć” **nie dawała się przewidzieć** z cech kandydata: R² sieci wartości na walidacji epizodów −0,02…−0,09 (we wszystkich rundach, obu klockach), R² regresji grzbietowej ≈ 0 (≤ 0,0003) dla wszystkich czterech wariantów etykiety. W pilocie dwa przebiegi uczenia na tych samych pchnięciach dawały etykiety skorelowane tylko 0,29–0,59 — duża część to szum.
- Sieć uczona na „niespodziance modelu” (łatwiejsza etykieta) uczyła się dobrze (R² 0,52 KW, 0,33 PR), ale wybór wg niej **szkodzi**: −0,094 względem E16-0 [−0,110; −0,080] (ramię pomocnicze, eksploracyjne). Szukanie tego, co zaskakuje, kieruje pchnięcia w miejsca, które nie uczą (szum, krawędzie).
- Czytam to tak [INFERRED]: w tym świecie i przy tej etykiecie „wartość doświadczenia” jest ukryta w szumie; wniosek dotyczy tej konkretnej konstrukcji (jedna etykieta, 18 cech, 300 pchnięć), a nie wszystkich możliwych metod.

## Kontrole z Twojej listy
- **Zamrożone wagi po zmianie świata** (K0, nauka minus zamrożenie, po 300 pchnięciach): klocek **+0,218**, napęd +0,130, rozmiar +0,074, tarcie −0,001, środek masy −0,025, **stół 10° −0,194 [−0,277; −0,112]**. Czyli dalsza nauka w niektórych warunkach rzeczywiście **pogarsza** wynik (stół pochylony), w innych bardzo pomaga (inny klocek, napęd). Podobnie dla K1.
- **Negatywny transfer w serii A→B:** po adaptacji do świata A start na świecie B jest niższy niż start z modelu bazowego o 0,10 (K0), 0,09 (E16-0), 0,07 (E16-1); wszystkie przedziały poniżej zera. Doświadczenie z poprzednią zmianą przeszkadza, a wybór doświadczeń tego nie usuwa (różnic między ramionami nie testowałem formalnie).
- **Zapominanie starego świata** (zmiana sukcesu w świecie sprzed zmiany po 300 pchnięciach; średnia, eksploracyjnie): K0 −0,074, E16-0 −0,078, E16-1 −0,050, E16-1s −0,120. E16-1 zapomina nominalnie mniej, ale to niezarejestrowane porównanie.
- **Start / szybkość / wynik końcowy osobno:** start taki sam z konstrukcji; pole przyrostu K0 0,015, E16-0 0,015, E16-1 0,012, K1 0,032 (artefakt niższego startu, jak w E15); wynik końcowy jak w tabeli.
- **Koszt:** adaptacja ok. 61 s procesu na składową dla wszystkich ramion (300 pchnięć każde). Z góry: strojenie E16-0 = 57 600 pchnięć (75 min KW, 88 min PR); trening E16-1 = 47 520 pchnięć w 144 epizodach (27 min KW, 33 min PR) + walidacja rund; ponadto dzieciństwo K1/K3 z E15 (2000 pchnięć + nauka). Za ten koszt nie dostajemy żadnej poprawki wyniku.

## Uczciwe zastrzeżenia
- Zmiany protokołu **przed** biegiem głównym, tylko z danych treningowych/pilotowych (wszystkie w PREREG): dopisek 1 (wybór wariantu etykiety po R² na treningu, dodane ramię pomocnicze E16-1s) i dopisek 2 (zakresy światów treningowych poszerzone ku większym zmianom, bo łagodne zmiany nie dawały nauce nic do roboty). Pierwsza próba treningu z dawnymi zakresami: `logs/E16/pierwsze_swiaty_tr/`.
- Po zakończeniu 10 pierwszych jednostek uruchomiłem skrypt analizy tylko jako sprawdzenie kodu; żadna decyzja nie zależała od tego wyniku (bieg i kryteria były już ustalone).
- Światy testowe są trudniejsze niż treningowe (start po zmianie 0,35–0,68 zależnie od świata, a przy zmianach treningowych ze skanu 0,59–0,81), a „rozmiar 1,3” leży po drugiej stronie 1,0 niż rozmiar treningowy (0,6–0,8). ODRZUCONE znaczy: efekt ≥ 0,03 wykluczony **w tym układzie** (jedna architektura sieci, 300 pchnięć, 2 klocki, 6 światów), nie „uczenie wyboru doświadczeń jest niemożliwe”.
- E16-2 i E16-3 nie ruszone; architektury nie rozbudowywałem.

## Co dalej (do wyboru)
1. Lepsza etykieta niż spadek błędu w bloku (np. horyzont kilkudziesięciu pchnięć, wiele powtórzeń tego samego doświadczenia w celu odszumienia) — najtańsze, odpowiada wprost na wniosek „etykieta to szum”.
2. Przejść do E16-2 (wartość doświadczenia z oszacowaniem niepewności), choć E16-1 nie dało sygnału.
3. Zostawić ścieżkę uczenia doświadczeń; skupić się na wniosku z kontroli zamrożonych wag (kiedy nauka szkodzi — stół) i interferencji A→B.
