# Raport E17-2 — bramka akceptacji aktualizacji (2026-12-15)

Wykresy: `to_human/RAPORT_E17_2.html`. Dane: `logs/E17/e172/*.json` (1176 składowych, wszystkie 24 jednostki główne kompletne — **wyniki pełne, werdykt końcowy**), analiza: `logs/E17/analiza_e172.json`. Prerejestracja: PREREG Iteracja 113 + dopisek 1 (ramię kontrolne dodane po wynikach głównych, oznaczone jako eksploracyjne). Lokalnie na Macu, 5 procesów, 0 USD, bez AWS; skończone o 02:07, więc przed limitem 06:00 (nic nie działa w tle, stan: pliki składowych).

## Odpowiedź na główne pytanie
**Nie. Testowanie aktualizacji na świeżym bloku kontrolnym nie ogranicza szkody na stole ani nie chroni starego świata lepiej niż samo tempo ×¼; bramka działa głównie jak losowe przerzedzenie aktualizacji.** Werdykt wg prerejestracji: **NIEROZSTRZYGNIĘTE** (C2 tak; C1, C3, C4, C5 nie), a „wartość dodana bramki względem ×¼” (V): **NIE**.

## Wyniki główne (24 jednostki, ziarna 32–43; Δ = ramię − zamrożone po 300 pchnięciach)
| świat | klasa (standard) | standard | ×¼ | **bramka ×¼ (G)** | G − ×¼ |
|---|---|---|---|---|---|
| stół 14° | szkodliwy | −0,181 [−0,257; −0,108] | −0,038 [−0,094; +0,012] | **−0,064 [−0,113; −0,015]** | −0,026 [−0,081; +0,030] |
| stół 7° | szkodliwy | −0,171 [−0,243; −0,105] | −0,068 [−0,112; −0,025] | **−0,093 [−0,141; −0,050]** | −0,025 [−0,064; +0,016] |
| napęd 0,7 | obojętny | +0,023 | +0,029 | +0,041 [+0,013; +0,069] | +0,012 |
| tarcie ×3 | obojętny | +0,021 | +0,026 | +0,027 [+0,008; +0,048] | +0,001 |
| rozmiar 0,7 | korzystny | +0,120 | +0,116 | +0,138 [+0,093; +0,184] | +0,022 |
| inny klocek | korzystny | +0,188 | +0,173 | +0,189 [+0,157; +0,222] | +0,016 |

- **Stół (osobno):** bramka poprawia standard o +0,097 [+0,031; +0,169] (próg +0,10 — o włos nie), ale zostawia szkodę −0,064 i −0,093 (dolne granice −0,113 / −0,141, margines −0,05), **a względem samego ×¼ jest nieco gorsza** (−0,026 / −0,025, przedziały obejmują 0). V1 (≥ +0,03 lepiej niż ×¼) nie spełnione: górna granica +0,014 < +0,03 → „NIE”.
- **Korzyść na klocku (osobno):** zachowana (+0,189 wobec +0,188 standardu; C2 spełnione: korzyści światów korzystnych +0,163 wobec +0,154).
- **Stary świat (osobno):** nie chroniony. Stół 14°: sukces starego świata **−0,174 [−0,233; −0,117]**, błąd starej sondy +24% [+13%; +36%]; stół 7° −0,113; napęd −0,074 (błąd +29%); klocek −0,028; tarcie i rozmiar w marginesie. Dla porównania ×¼ w E17-1 miało przy stole 14° −0,171 — praktycznie to samo.
- **Łańcuchy A→B (24 jednostki, 48 łańcuchów A = stół na ramię):** deficyt startu na B po A: standard −0,163, ×¼ −0,044, **bramka −0,083 [−0,119; −0,050]**; poprawa względem standardu +0,080 [+0,031; +0,129] (próg +0,10 nie), względem ×¼ gorzej (−0,040 [−0,067; −0,013]). Gdy B = stół: koniec B względem zamrożonego standard −0,370, ×¼ −0,090, bramka −0,088 (G − ×¼ +0,002).

## Czy bramka coś selekcjonuje, czy tylko przerzedza?
- **Przerzedza:** zaakceptowano średnio 38% / 37% aktualizacji na stołach, 79% przy napędzie, 44–48% gdzie indziej (z 59 podjętych; w pierwszych 50 pchnięciach na stołach tylko 28–29%). Zaakceptowanych kroków optymalizatora ok. 1350 z 3540 zaproponowanych na stole (×¼ bez bramki: 3600), odległość wag od startu 7,2 wobec 9,3. 22% decyzji niejednoznacznych (odrzucanych).
- **Kontrola „losowe przerzedzenie” (EKSPLORACYJNIE, post hoc dobrany odsetek akceptacji):** decyzja losowa z tym samym odsetkiem akceptacji daje **to samo**: los − G: stół 14° −0,014 [−0,072; +0,038], stół 7° +0,007, napęd −0,004, tarcie +0,015, rozmiar +0,021, klocek +0,014 (wszystkie przedziały obejmują 0). Czyli test na bloku kontrolnym **nie dodaje selekcji ponad samo zmniejszenie liczby aktualizacji.**
- **Bramka ×1 (G1, eksploracyjnie):** stół −0,106 / −0,107 (standard −0,181 / −0,171, poprawa +0,075 [+0,006; +0,143] i +0,063 [+0,001; +0,133]), korzyści zachowane (klocek +0,189, rozmiar +0,148); stary świat nadal cierpi (stół 14° −0,264). Skuteczna jako przerzedzenie, nie lepsza niż ×¼ (−0,038 / −0,068).

## Pierwsze 50 pchnięć (EKSPLORACYJNIE; „szkodliwa” aktualizacja = błąd sondy zadaniowej kandydata > 1,05 × modelu bieżącego; „dobra” = mniejszy)
- **Szkodliwych pojedynczych aktualizacji jest bardzo mało:** na stole 14° 10 z 216 bloków do t = 50 (4,6%; 90% z nich odrzucono), na stole 7° tylko 2 (50% odrzucono). **Szkoda stołu jest skumulowana, nie blokowa:** większość pojedynczych aktualizacji obniża błąd sondy zadaniowej (101 „dobrych” z 216), a mimo to po wielu z nich sukces i stary świat spadają. Test na 5 świeżych pchnięciach nie ma czego wyłapać blok po bloku.
- **Dobre aktualizacje bramka blokuje na ślepo:** zablokowano 66% dobrych na stole 14° i 7° (do t = 50), 45% dobrych na klocku, 33% przy napędzie. Siła statystyki bramki (−względna różnica błędów na bloku kontrolnym) względem prawdziwej poprawy sondy zadaniowej: ρ Spearmana 0,27 (stół 14°), 0,19 (stół 7°), 0,11 (klocek), 0,05–0,26 gdzie indziej — słaba. Pięć pchnięć kontrolnych jest zbyt małą próbką.
- **Czy niższy błąd predykcji przekłada się na sukces:** częściowo. ρ między względną zmianą błędu sondy zadaniowej a Δ sukcesu (po jednostkach, światach i punktach t ≥ 5): **−0,31** (t ≤ 50: −0,23); zależne od świata: stół 7° −0,46, klocek −0,41, rozmiar −0,24, stół 14° −0,15, napęd −0,07, tarcie +0,03. Czyli niższy błąd zwykle idzie z lepszym sukcesem, ale słabo i nierówno — nie wystarcza jako jedyny sygnał decyzji.

## Co odrzucone, co ocalone
- **Odrzucone:** hipoteza, że walidacja aktualizacji na własnych świeżych pchnięciach (5 pchnięć, reguła R1) wybiera dobre aktualizacje i usuwa szkodę stołu; hipoteza, że chroni stary świat.
- **Ocalone:** (1) bramka nie szkodzi korzyści (C2); (2) nominalna poprawa stołu względem standardu (+0,097) — ale to efekt zmniejszenia dawki, nie selekcji; (3) tempo ×¼ pozostaje najlepszym prostym ustawieniem (E17-1 i tu: stół −0,038 / −0,068, korzyści pełne).
- **Ograniczenia:** blok kontrolny 5 pchnięć (z góry wybrany) daje bardzo szumną decyzję; bramka ma opóźnienie o jeden blok i 59 decyzji; margines 0,05 przy 24 jednostkach jest bliski szerokości przedziałów (jak w E17-1, C4 przy tarciu/rozmiarze nie wymaga uwagi, ale przy innych światach tak); jedna reguła (R1) i jedno tempo, bez dostrajania (zgodnie z zakazem); losowe przerzedzenie dobrane post hoc.

## Zasoby (lokalnie)
1176 składowych, 17,1 h procesów, ok. 3 h 27 min zegarowo (22:40–02:07) przy 5 procesach; składowa bramki ok. 90 s (tyle samo co ramiona zwykłe + kopie modelu); szczytowa pamięć jednego procesu 1,19 GB; interakcje ramion 388 800 pchnięć (limit 300 na zmianę wliczał kontrolne — bramka nie zużywa dodatkowych); kroki optymalizatora zaakceptowane 2,51 mln, zaproponowane przez bramki 2,04 mln. Stan co 15 minut: `logs/E17/monitor_e172.log`.

## Czy to przybliża jeden robot na ~1000 własnych interakcjach i nowe zadania bez dotrenowywania?
Negatywnie, ale informatywnie. Wiemy już, że (a) prosty regulator dawki (tempo ×¼) robi więcej niż testowanie aktualizacji, (b) szkoda jest skumulowana i nie widać jej w pojedynczych blokach własnych obserwacji, (c) nic z dotychczasowych mechanizmów nie chroni starego świata przy stole (−0,17). Bez poznania **dlaczego** model nie może zmieścić obu światów (konflikt w wagach czy brak zmiennej kontekstowej) kolejne reguły akceptacji są zgadywaniem.

## Jeden następny eksperyment (czeka na decyzję; E18 nie rozpoczęty)
**E17-3: diagnostyka reprezentacji, bez nowego mechanizmu.** Czy ten sam model w ogóle potrafi opisać jednocześnie stary świat i stół, jeśli uczyć go na połączonych danych naraz (oracle: dane bazowe + 300 pchnięć stołu, bez kolejności), z tą samą liczbą kroków? Jeśli tak (sukces w obu światach ≈ zamrożony w starym i ≥ standard w stole), problemem jest **ścieżka sekwencyjnej aktualizacji / interferencja** (kierunek: zarządzanie pamięcią, powtórki); jeśli nie, problemem jest **brak zmiennej kontekstowej w reprezentacji** (kierunek: wewnętrzna reprezentacja fizyczna, którą wskazywała spójność reszt AUC 0,79 w E17-0). To jedno proste porównanie rozstrzyga kierunek; koszt ok. 1–1,5 h na Macu (24 jednostki × stoły + klocek jako kontrola).
