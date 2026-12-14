# Raport E17-0 — dlaczego uczenie po zmianie świata pomaga przy innym klocku, a szkodzi na stole (2026-12-14)

Wykresy: `to_human/RAPORT_E17_0.html`. Dane surowe: `logs/E17/x1..x5/*.json`, analizy: `logs/E17/analiza_*.json`. Prerejestracja: PREREG Iteracja 111 (progi i wyzwalacze zapisane przed pomiarami). Wszystko lokalnie na Macu, 0 USD, bez AWS i bez chmury. Światy i ziarna E16 służą tu tylko do diagnostyki (przedziały, nie werdykty); ziarna 20–31 i nowe wielkości zmian zostały nietknięte, do niezależnego potwierdzenia.

## Odpowiedź w kilku zdaniach
1. **Szkoda na stole to głównie za szybkie uczenie, nie zapominanie i nie sprzeczne dane.** Samo zmniejszenie tempa uczenia ×¼ (przy tych samych 60 krokach na blok) zmienia wynik na stole z −0,207 na **+0,012** [−0,035; +0,060] (uczenie minus zamrożone) i **zachowuje korzyści** na innych zmianach (średnio +0,172 wobec +0,158). To jest KANDYDAT do niezależnego potwierdzenia, nie wniosek.
2. **Szkoda powstaje bardzo szybko i jest szeroka:** po 50 pchnięciach sukces już jest o 0,18 niższy i potem się nie zmienia; błąd przewidywania rośnie nie tylko w nowym świecie (+11%, +19% na sondzie zadaniowej), ale na starym świecie ok. **trzykrotnie** (+195% [+69%; +388%]), a niezgoda zespołu sieci rośnie ok. 6,6 razy. Stół psuje model, a nie tylko „nie pomaga”.
3. **Robot może zauważyć zmianę z własnych błędów:** 5 z 6 zmian jest wykrywalnych w ≤ 20 pchnięciach (AUC ≥ 0,8, dolna granica ≥ 0,7), w tym stół (AUC 0,84 / 0,82) i inny klocek (0,84). Tarcie ×2 — nie (AUC 0,75 [0,65; 0,83]). Ale samo wykrycie **nie mówi, czy aktualizować**: stół i klocek są wykrywane równie dobrze, a uczenie na nich daje −0,19 i +0,22.
4. **Bramka „kiedy aktualizować” na razie nie jest potrzebna:** prosty kandydat (tempo ×¼) daje na 12 jednostkach średnio +0,082 po sześciu światach (baza +0,038), więcej niż oszacowany zapas bramki znającej typ świata (+0,03). Jeśli się potwierdzi, kierunek bramki zawężam do tego, czego poprawa treningu nie załatwi.

## X1: uczenie vs zamrożone wagi (24 jednostki; uczenie odtwarza K0 z E16 co do bitu)
| świat | Δ po 300 (uczenie − zamrożone) | Δ po 50 | stary świat po 300 | błąd nowy / zadaniowy / stary (zmiana względna po 300) | U |
|---|---|---|---|---|---|
| inny klocek | +0,218 [+0,182; +0,253] | +0,068 | −0,044 | −18% / −24% / +10% | +10% |
| napęd 0,85 | +0,130 [+0,098; +0,164] | +0,074 | −0,036 | −19% / −25% / +5% | +2% |
| rozmiar 1,3 | +0,074 [+0,036; +0,113] | −0,005 | −0,005 | −15% / −14% / −2% | −8% |
| środek masy | −0,025 [−0,052; +0,003] | −0,017 | −0,012 | −1% / −2% / +1% | +16% |
| tarcie ×2 | −0,001 [−0,030; +0,029] | −0,013 | −0,040 | −4% / −4% / −1% | +5% |
| **stół 10°** | **−0,194 [−0,276; −0,114]** | **−0,180** | **−0,304** | **+11% / +19% / +195%** | **+564%** |

Flagi z prerejestracji dla stołu: **N** (model gorszy w nowym świecie) — tak; **S** (utrata wiedzy o starym świecie) — tak; **P** (planista wykorzystujący błędy modelu: błędy nie rosną, sukces spada) — nie; **U↓** (zapadnięcie różnorodności) — nie, niezgoda ROŚNIE. Przewidywania: N 0,6 — trafione, S 0,5 — trafione, P 0,15 — nie, U↓ 0,25 — nie. Początkowy błąd modelu w stole jest największy (3,6 wobec 0,6–2 gdzie indziej).

## X3: tempo × liczba kroków (12 jednostek, ziarna 0–5)
Δ (uczenie − zamrożone) na stole, korzyści = średnia Δ z klocka, napędu i rozmiaru (baza 1×60: stół −0,207, korzyści +0,158):

| tempo | 15 kroków | 30 kroków | 60 kroków |
|---|---|---|---|
| ×1 | −0,157 | −0,190 | −0,207 (baza) |
| ×½ | −0,100 | −0,057 | −0,028 |
| ×¼ | −0,130 | **−0,015** | **+0,012** |

Czterech kandydatów spełnia regułę z prerejestracji (poprawa stołu ≥ +0,10 z dolną granicą > 0, ≥ 75% korzyści, światy obojętne nie gorsze o 0,03): ×¼ × 30, ×¼ × 60, ×½ × 30, ×½ × 60. Wg zapisanej zasady wybór: **tempo ×¼, 60 kroków** (średnia Δ po 6 światach +0,082 wobec +0,038). Dominuje tempo uczenia (przy ×1 liczba kroków nic nie ratuje); przy ×¼ potrzeba co najmniej 30 kroków (15 nie wystarcza: −0,130 — wynik niemonotoniczny, nieobjaśniony, możliwy szum). Przewidywanie „raczej liczba kroków niż tempo” było błędne. **Ograniczenia:** siatka kończy się na ×¼ (nie wiemy, czy ×⅛ jest jeszcze lepsze); 12 jednostek; wybór dokonany na tych samych danych, na których widać efekt (stąd tylko kandydat); zmiana dotyczy tempa uczenia przy adaptacji, nie uczenia dzieciństwa.

## X2: udział nowych danych we wsadzie (wyzwolone przez N i S; 12 jednostek)
| ramię | stół | inny klocek | napęd |
|---|---|---|---|
| tylko nowe dane (f = 1) | −0,362 (gorzej o 0,155) | +0,332 (lepiej o 0,120) | +0,158 (≈) |
| baza (f = 0,5) | −0,207 | +0,212 | +0,143 |
| cała pula bez wyróżniania nowych | −0,058 (lepiej o 0,148) | +0,063 (gorzej o 0,148) | +0,058 (gorzej o 0,085) |
Wniosek: **dawka dopasowania do nowych danych skaluje i korzyść, i szkodę.** Hipoteza „sprzeczne stare i nowe dane” (H2/H6) przewidywała, że same nowe dane poprawią stół — jest odwrotnie. Zmniejszenie udziału nowych danych zmniejsza szkodę, ale kosztem korzyści — tak samo jak zmniejszenie tempa, tylko mniej korzystnie.

## X5: łańcuch A→B (wyzwolone przez S; 12 jednostek; zachowaj/zA odtwarza łańcuch E16 co do bitu)
Start na B po adaptacji do A jest niższy niż z modelu bazowego o **−0,135 [−0,263; −0,033]**; odzyskanie wag bazy (reset) usuwa to z konstrukcji, a usunięcie danych A z bufora nie zmienia startu (start zależy tylko od wag). Po 300 pchnięciach na B: zachowaj wszystko −0,072 [−0,152; +0,007] względem bazy; bez danych A −0,030; reset wag −0,042; reset i bez A 0,000 — różnice w obrębie szumu przy 12 jednostkach (np. zysk z usunięcia A +0,042 [−0,008; +0,095]). **Post hoc (eksploracyjnie, 12 jednostek):** deficyt startu to prawie wyłącznie łańcuchy, w których A = stół (−0,49 na 2 jednostkach: −0,70 i −0,28), reszta −0,064. Czyli „negatywny transfer A→B” z E16 jest w dużej mierze efektem szkody ze stołu, nie odrębnym zjawiskiem. Tempo ×¼ w łańcuchu nie było testowane.

## X4: wykrywanie zmiany z własnych błędów (24 jednostki, strumienie po 60 pchnięć na nowych ziarnach; kalibracja z własnych pchnięć w starym świecie)
AUC (zmieniony vs stary) przy n = 20 pchnięciach (lepsza ze statystyk S1 = średnia log(1+niespodzianka), S2 = skumulowana reszta wzdłuż jednego kierunku): inny klocek 0,84 [0,76; 0,91] (S1), napęd 0,92 [0,89; 0,95] (S2), rozmiar 0,84 [0,80; 0,88] (S2), środek masy 0,91 [0,87; 0,95] (S1), stół 0,84 [0,78; 0,90] (S1), tarcie 0,75 [0,65; 0,83] (S2) — **tarcie nie spełnia kryterium**. Przy progu z 90. percentyla kalibracji odsetek fałszywych alarmów 12–17%, odsetek wykrytych (lepsza statystyka) w n = 20: 0,55–0,84 zależnie od świata. Przewidywanie: środek masy wykrywalny 0,2 — nie trafione (wykrywany bardzo dobrze, choć nie szkodzi zadaniu).
Eksploracyjnie (stół vs klocek+napęd, n = 40, AUC): **spójność kierunku reszty 0,79 [0,75; 0,84]**, udział pierwszej składowej 0,70, poziom niespodzianki 0,50. Czyli sam poziom błędu nie odróżnia „szkodzi” od „pomaga”, ale struktura reszt (stół = bardziej spójna, jednokierunkowa poprawka) trochę tak. To wskazówka dla przyszłej bramki, niczego nie dowodzi (post hoc; stół i napęd/klocek różnią się też amplitudą).

## Co odrzucone, co zostaje
- **Odrzucone jako wystarczające wyjaśnienie:** zapominanie samo (stary błąd rośnie, ale redukcja tempa usuwa szkodę bez usuwania uczenia); sprzeczne stare i nowe dane (X2); planista wykorzystujący błędy (P nie zachodzi); zapadnięcie niezgody (U rośnie).
- **Zgodne z danymi (bez rozstrzygnięcia między sobą):** za duży krok aktualizacji względem trudności zmiany (stół ma największy początkowy błąd 3,6, więc największe gradienty — dużo aktualizacji o stałym kroku wyrzuca wagi daleko od bazowych; niezgoda zespołu rośnie, bo pięć sieci rozjeżdża się w różne strony); ewentualnie brak zmiennej kontekstowej. Tego dalej nie rozróżniłem — nie było w prerejestracji.

## Zasoby (lokalnie, Mac)
Interakcje ramion: X1 43 200 pchnięć, X2 21 600, X3 172 800, X5 28 800 (po 300 na ramię), strumienie X4 109 440; sondy pomiarowe 100 pchnięć na świat i jednostkę (osobno). Suma czasu procesów: X1 7,0 h, X2 0,46 h, X3 4,7 h, X4 0,93 h, X5 0,59 h (razem ok. 13,7 h procesów w ok. 1 h 45 min zegarowo, 8 procesów równolegle). Czas jednej składowej X1 87 s (ocena skuteczności na 50 celach to większość; samo 300 pchnięć z nauką ok. 9 s). **Równoległość** (ta sama składowa, 1/2/5/10 procesów): czas jednej składowej 8,8 / 8,7 / 9,3 / 20,0 s, efektywność 1,00 / 1,01 / 0,95 / 0,44; przepustowość praktycznie płaska od 5 do 10 procesów (rdzenie wydajne), więc 8 procesów to rozsądny kompromis. Szczytowa pamięć jednego procesu 0,4–0,74 GB; suma RSS procesów python do 5,0 GB; wolna pamięć systemu nie spadła poniżej 47% (limit 75% użycia spełniony); średnie obciążenie systemowe do 43 (na komputerze działają też inne procesy). Stan co 15 minut: `logs/E17/monitor.log`.

## Czy kolejny krok przybliża nas do transferu po 1000 własnych interakcji i nowych zadań bez dotrenowywania?
Częściowo, i uczciwie: **tak dla odporności adaptacji, nie dla generalizacji bez dotrenowywania.** Jeśli kandydat tempo ×¼ się potwierdzi, usuwa jedną realną przeszkodę: aktualizacja po nowej zmianie nie psuje już modelu i nie niszczy wiedzy o starym świecie (przy stole), więc można kumulować doświadczenia (ważne przy 1000 interakcji) bez bramki. Nie ruszyliśmy jednak niczego, co dawałoby zero-shot na nowe zadania: model bazowy zamrożony na stole ma 0,63, na innym klocku 0,32. Adaptacja nadal wymaga 300 pchnięć na zmianę.

## Jeden następny eksperyment (czekam na decyzję)
**E17-1: niezależne potwierdzenie kandydata „tempo adaptacji ×¼” na zarezerwowanych danych**: ziarna bazowe 20–31 × oba klocki, nowe wielkości zmian (stół 7° i 14°, napęd 0,7, tarcie ×3, rozmiar 0,7, inny klocek), ramiona: baza 1× / kandydat ×¼ × 60 / zamrożone, plus łańcuch A→B z kandydatem, oraz jedna brakująca komórka siatki (×⅛), tylko jako eksploracja. Kryteria z góry: poprawa stołu 7° i 14° ≥ +0,10 względem bazy z dolną granicą > 0, korzyści ≥ 75% bazy, brak szkody w obojętnych. Koszt szacunkowo ok. 2–3 h na Macu. Jeśli potwierdzi, zamykam kierunek bramki jako niepotrzebny na teraz i wracam do generalizacji; jeśli nie, wracam do X1–X5 z hipotezą kontekstu.
