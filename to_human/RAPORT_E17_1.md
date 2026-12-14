# Raport E17-1 — potwierdzenie „tempo adaptacji ×¼” na niezależnych danych (2026-12-14)

Wykresy: `to_human/RAPORT_E17_1.html`. Dane: `logs/E17/e171/*.json` (708 składowych), analiza: `logs/E17/analiza_e171.json`. Prerejestracja: PREREG Iteracja 112 (zacommitowana przed pomiarami; kryteria, margines 0,05 i progi nie zmieniane). Lokalnie na Macu, 5 procesów, 0 USD, bez AWS. 24 jednostki (ziarna 20–31 × KW, PR), sześć nowych światów; ×⅛ tylko eksploracyjnie (12 jednostek).

## Werdykt: NIEROZSTRZYGNIĘTE — kandydat redukuje szkodę, ale jej nie usuwa
Z kryteriów C1–C5 spełnione jest tylko C2 (korzyści zachowane). C1, C3, C4 i C5 NIE przeszły. Wynik E17-0 (+0,012 na stole) był zawyżony wyborem najlepszej komórki z siatki — zgodnie z ostrzeżeniem w prerejestracji.

| świat | klasa dla standardu | standard Δ300 | kandydat ×¼ Δ300 | kand − std |
|---|---|---|---|---|
| stół 14° | szkodliwy | −0,223 [−0,300; −0,149] | **−0,049 [−0,086; −0,012]** | +0,173 [+0,106; +0,238] |
| stół 7° | szkodliwy | −0,145 [−0,215; −0,076] | **−0,045 [−0,085; −0,008]** | +0,100 [+0,038; +0,162] |
| napęd 0,7 | obojętny | +0,028 | +0,011 [−0,010; +0,032] | −0,017 |
| tarcie ×3 | obojętny | +0,013 | +0,014 [−0,007; +0,037] | +0,002 |
| rozmiar 0,7 | korzystny | +0,123 [+0,083; +0,167] | +0,114 [+0,071; +0,156] | −0,008 |
| inny klocek | korzystny | +0,201 [+0,163; +0,237] | +0,234 [+0,199; +0,270] | +0,033 [+0,005; +0,062] |

- **C1 (szkoda usunięta) — NIE:** poprawa stołu względem standardu +0,137 [+0,079; +0,194] (próg +0,10, dolna granica > 0 — to spełnione), ale kandydat nadal ma **−0,05** (dolna granica −0,086 / −0,083, margines −0,05). Szkoda jest ~4× mniejsza, nie zerowa.
- **C2 (korzyści zachowane) — TAK:** w światach korzystnych kandydat +0,174 wobec +0,162 standardu; różnica +0,012 [−0,016; +0,043].
- **C3 (brak szkody gdziekolwiek) — NIE:** łamią ją tylko oba stoły (napęd, tarcie, rozmiar, klocek są w marginesie).
- **C4 (stary świat) — NIE (we wszystkich sześciu światach):** (a) stół 14° — realna utrata wiedzy: sukces starego świata −0,171 [−0,243; −0,102] (standard −0,420), błąd starej sondy +25% [+14%; +38%]; napęd 0,7: −0,083 i błąd +30%; (b) przy tarciu ×3 (−0,017) i rozmiarze 0,7 (−0,026) estymaty są małe, ale przedział ±0,04 przy 24 jednostkach nie mieści się w marginesie −0,05 — to **ograniczenie mocy testu, nie dowód szkody**: nie umiem z tych danych orzec, że szkody nie ma ani że jest.
- **C5 (łańcuchy A→B) — NIE (na marginesie):** gdy A = stół (48 łańcuchów na ramię, 24 jednostki), deficyt startu na B: standard **−0,164 [−0,222; −0,109]**, kandydat **−0,048 [−0,082; −0,017]**; poprawa **+0,116 [+0,067; +0,163]** (próg +0,10 spełniony), lecz dolna granica deficytu kandydata −0,082 < −0,05. Po 300 pchnięciach na B kandydat jest +0,055 [+0,025; +0,085] nad zamrożonym (standard −0,014), więc koniec łańcucha jest dobry. Gdy B = stół (A obojętne): koniec B względem zamrożonego standard **−0,371**, kandydat **−0,056** [−0,108; −0,008]. **Czyli zmniejszenie tempa poprawia transfer A→B, głównie przy stole.**

## Eksploracyjnie: ×⅛ (12 jednostek, nie wchodzi do werdyktu)
Stół 14°: ×⅛ +0,002 [−0,050; +0,058] wobec ×¼ −0,060 na tych samych jednostkach; stół 7°: −0,050 wobec −0,082; ale inny klocek +0,165 wobec +0,220 (traci ok. 5 p.p. korzyści), napęd +0,022, rozmiar +0,143 wobec +0,122. Stary świat nadal cierpi (stół 14° −0,123, napęd −0,097). **Wniosek:** mniejsze tempo to **regulator dawki** — szkoda i korzyść maleją razem (podobnie jak w X2 przy udziale nowych danych); żadne tempo nie daje korzyści klocka bez szkody stołu. Łańcuchy: A = stół, deficyt startu ×⅛ −0,066 (n = 12), nie lepiej niż ×¼.

## Krzywa adaptacji i liczba interakcji
Siatka 0, 1, 5, 10, 25, 50, 100, 200, 300; aktualizacje co 5 pchnięć po 60 kroków (60·⌊t/5⌋ kroków; przy t = 1 zero aktualizacji). Szum oceny: SD różnicy dwóch ocen tych samych wag (t = 1 vs 0) na jednostkę i świat 0,04–0,11, więc pojedyncze punkty krzywej mają błąd ±0,02–0,04 po 24 jednostkach.
- **Szkoda zaczyna się natychmiast:** na stole standard ma Δ = −0,09 już po 5 interakcjach (jeden blok aktualizacji), −0,11 po 10 (stół 14°); kandydat opóźnia i łagodzi (najgłębiej −0,137 w 50. pchnięciu na stole 14°, potem częściowo wraca do −0,049). Wykrycie zmiany z błędów (E17-0, X4) potrzebuje ok. 20 pchnięć, więc **szkoda następuje wcześniej, niż robot zdąży zmianę zauważyć**.
- **Korzyść narasta wolno:** inny klocek (kandydat): pierwszy punkt z Δ ≥ +0,05 po **25** interakcjach, **t½ = 100** [50; 100], **t₉₀ = 300** [200; 300] (Δ = 0,076 / 0,152 / 0,181 / 0,234 po 25 / 100 / 200 / 300 — wciąż rośnie na końcu); rozmiar 0,7: +0,05 po **50**, t½ = 50 [5; 200], t₉₀ = 200 [25; 300]. Standard ma podobny przebieg (klocek: t½ 100, t₉₀ 200).
- **Odpowiedź:** do **skutecznej adaptacji w światach, gdzie ona pomaga, potrzeba realnie 100–300 własnych pchnięć** (połowa zysku po ok. 100, ok. 90% po 200–300), z pierwszymi mierzalnymi zyskami po 25–50. Tam, gdzie nie pomaga (napęd 0,7, tarcie ×3), nie dała nic w 300 interakcjach; tam, gdzie szkodzi (stół), pierwsze 5–10 interakcji już wystarcza, by zaszkodzić.
- **Interakcje vs aktualizacje:** zapisane razem: liczba kroków optymalizatora dla t = 300 to 3600 dla wszystkich ramion tempa; odległość wag od startu przy t = 300 jest ok. 2× mniejsza dla ×¼ (8–9 wobec 15–18), a Δ rośnie z odległością w korzystnych światach i maleje w stołach (wykres w raporcie HTML). Tempo zmienia „ile wagi się rusza na interakcję”, nie liczbę interakcji.

## Co odrzucone, co ocalone (wyniki negatywne wprost)
- **Odrzucone:** hipoteza, że samo obniżenie tempa uczenia usuwa szkodę na stole (ona jest ~4× mniejsza, ale istotna i przekracza praktyczny margines); hipoteza, że kandydat chroni stary świat (nie chroni przy stole 14° i napędzie 0,7).
- **Ocalone (potwierdzone na nowych ziarnach i wielkościach):** (1) kierunek i duża część efektu: poprawa stołu +0,137 [+0,079; +0,194] względem standardu; (2) zachowanie korzyści (C2); (3) poprawa transferu A→B przy A = stół o +0,116; (4) szkoda stołu jest rosnąca w nasileniu zmiany (7° −0,145, 14° −0,223 przy standardzie).
- **Ograniczenia:** wybór ×¼ pochodzi z E17-0; margines 0,05 przy 24 jednostkach jest bliski szerokości przedziału (stąd niemożność orzeczenia w światach obojętnych); jedna architektura (zespół 5 sieci); jeden budżet 300 pchnięć; eval 50 celów z szumem; napęd 0,7 okazał się „obojętny” dla standardu mimo dużego spadku zerowego strzału w E16 przy 0,85 — nie badałem dlaczego.

## Zasoby (lokalnie)
708 składowych, 12,3 h procesów (suma), ok. 2 h 35 min zegarowo przy 5 procesach (czas składowej: zamrożone 60 s, uczenie 79–81 s, ×⅛ 95 s, łańcuch 32 s); szczytowa pamięć jednego procesu 1,04 GB; interakcje ramion 216 000 pchnięć, kroków uczenia 1,94 mln. Stan co 15 minut: `logs/E17/monitor_e171.log`.

## Czy to przybliża jeden robot na ok. 1000 interakcjach i nowe zadania bez dotrenowywania?
Tylko w ograniczonym sensie. Zyskaliśmy: bezpieczniejszą i nadal skuteczną adaptację (tempo ×¼ jest bezpieczniejszy domyślny wybór niż ×1) oraz liczby kosztu — 100–300 pchnięć na zmianę, więc przy 1000 interakcji starczy na kilka zmian, ale nie na wiele. Czego nie zyskaliśmy: zero-shot (zamrożone modele na stole 14° i innym klocku nadal słabe), ochrony starej wiedzy (przy stole utrata −0,17 nawet z ×¼) ani sposobu, by robot wiedział z góry, czy aktualizacja pomoże, bo szkoda pojawia się w pierwszych 5–10 interakcjach, a wykrycie zmiany wymaga ok. 20.

## Jeden następny eksperyment (czeka na Twoją decyzję; E18 nie rozpoczęty)
**E17-2: akceptacja aktualizacji po sprawdzeniu na wstrzymanych własnych pchnięciach.** Dane pokazują, że tempo jest tępym regulatorem dawki; szkoda stołu widać jednak jako wzrost błędu na NOWYCH własnych obserwacjach (E17-0: +11% błąd nowego świata, niezgoda ×6,6). Prosta reguła: po każdym bloku 5 pchnięć zachowaj aktualizację tylko jeśli błąd na kilku wstrzymanych, niedawno zebranych własnych pchnięciach (nieużytych do tego bloku) nie wzrósł o więcej niż próg; w przeciwnym razie cofnij blok. Używa wyłącznie własnych obserwacji, bez parametrów symulatora, a mierzy dokładnie to, czego brakuje: czy da się zachować korzyść klocka (~+0,2) i usunąć szkodę stołu, bez dobierania tempa. To mała zmiana mechanizmu (cofnięcie wag) — dlatego pytam. Kryteria jak w E17-1 (margines 0,05, nowe niezależne ziarna 32–43, te same światy), koszt ok. 3 h na Macu. Alternatywa bez nowego mechanizmu: diagnostyka, czy szkoda wynika z kilku pierwszych bloków (rozgrzewka), ale to też zmiana harmonogramu.
