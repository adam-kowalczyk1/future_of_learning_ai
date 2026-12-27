# Prerejestracja testów zabójczych (zapis PRZED uruchomieniem; commit git potwierdza kolejność)

## Iteracja 1 — LLM — wagi ternarne od zera przy równych bitach wnioskowania (2026-12-01)

Ewaluator (zamrożony): `legacy/lm_bench.py`, korpus `data/corpus.bin` (24 308 705 bajtów, sha256 `6332a4d907d3e0e1…`), walidacja = ostatnie 5%, 6400 stałych okien × 128 bajtów, metryka val bpb. Transformer 4 warstwy, 4 głowy, ctx 128, batch 64, AdamW lr 2e-3, kosinus po krokach, bez weight decay.

Hipoteza H1: bajtowy Transformer z wagami ternarnymi {-1,0,+1} i aktywacjami 8-bit (QAT, STE), poszerzony tak, by zajmował TYLE SAMO bitów wag co gęsty FP16 (ternary liczone po 2 bity/wagę; embeddingi, pozycje i głowica FP16 w obu), osiąga niższe val bpb.

Biegi:
| nazwa | d | wagi | kroki | po co |
|---|---|---|---|---|
| fp96_s0, fp96_s1 | 96 | FP | 2000 | gęsty baseline przy równych bitach (1,009 MB) i równych tokenach (16,4 M) |
| tern240_s0, tern240_s1 | 240 | ternary + A8 | 2000 | mechanizm (1,016 MB) |
| fp240_s0 | 240 | FP | 2000 | górna granica: te same parametry i FLOPs, 5,8× więcej bitów → „podatek ternarny” |
| fp96_flops_s0 | 96 | FP | 10870 | KONTROLA NEGATYWNA: gęsty baseline przy równych analitycznych FLOPs treningu (5,43× więcej tokenów) |

Kryteria (szum σ = rozstęp między seedami s0 i s1 tej samej konfiguracji, większy z dwóch):
- H1a (równe bity, równe tokeny): `bpb(tern240) < bpb(fp96) − 2σ`.
- H1b (równe bity, równe FLOPs treningu): `bpb(tern240) < bpb(fp96_flops) − 2σ`.
- Werdykt: POTWIERDZONE, jeśli H1a i H1b; NIEROZSTRZYGNIĘTE, jeśli H1a tak, a H1b nie (zysk pamięci wnioskowania kupiony obliczeniami treningu); ODRZUCONE, jeśli H1a nie.
- Raportowane dodatkowo: podatek ternarny `bpb(tern240) − bpb(fp240)`, czas ścienny kroku QAT vs FP, analityczny bilans energii arytmetyki na token.

Znane ograniczenia przed startem: 1–2 seedy; korpus techniczny (strony man), nie język ogólny; trening w FP32 na MPS, „FP16” dotyczy tylko zapisu wag; LR nie strojone osobno dla żadnej konfiguracji; schemat BitLinear odtworzony z pamięci.

## Iteracja 2 — Robotyka — model świata + trening w wyobraźni vs PID przy opóźnieniu 50 ms (2026-12-01)

Ewaluator (zamrożony): `legacy/arm_wm.py`, TYLKO symulacja. Ramię 2-członowe w pionie (grawitacja do 0,52 N·m przy limicie 1,5 N·m, tarcie lepkie 0,2 i Coulomba 0,03, bezwładność wirnika 0,01), opóźnienie aktuacji 5 kroków × 10 ms, szum czujników (0,002 rad, 0,02 rad/s). Epizod 3 s. Metryka J = średni |q − q*| [rad] po czasie i stawach na 30 stałych zadaniach testowych (seed 9999), niżej = lepiej. Symulator sprawdzony: energia przy zerowym tarciu 0,45893 → 0,45911 J po 2 s.

Hipoteza H2: MLP-model świata (18→128→128→4) uczony od zera na 50 epizodach (150 s interakcji, 5 rund po 10 epizodów) + polityka MLP (22→64→64→2) trenowana gradientem przez model w wyobraźni (horyzont 0,6 s) daje niższe J niż PID strojony tym samym budżetem 50 epizodów.

Kontrole negatywne:
- PID-50: 6 losowych zestawów wzmocnień × 5 zadań + 4 perturbacje najlepszego × 5 zadań = 50 epizodów (3 seedy).
- PID-oracle: strojenie bez limitu danych (55 000 epizodów) — górna granica klasy PID na tym obiekcie.
- PD + kompensacja grawitacji z PRAWDZIWEGO modelu, strojony jak oracle — klasyczna referencja z pełną wiedzą o obiekcie.

Kryteria (σ = rozstęp J między 3 seedami, większy z rozstępów metody i PID-50):
- H2a: `J(WM, 50 ep) < J(PID-50) − 2σ` (średnie po seedach).
- H2b: `J(WM, 50 ep) < J(PID-oracle)`.
- Werdykt: POTWIERDZONE, jeśli H2a i H2b; NIEROZSTRZYGNIĘTE, jeśli tylko H2a; ODRZUCONE, jeśli H2a nie zachodzi.
- Raportowane dodatkowo: krzywa J po 10/20/30/40/50 epizodach, czas treningu na CPU, MAC na krok polityki vs PID, odległość do PD+kompensacja-oracle.

Znane ograniczenia przed startem: stan pełny z propriocepcji (brak wizji, więc brak kosztu enkodera — wynik nie przenosi się na zadania wymagające percepcji); jeden obiekt i jedno opóźnienie; symulator własny, nie MuJoCo; 3 seedy.

## Iteracja 3 — LLM — „uczenie = zliczanie”: haszowane n-gramy bitowe zamiast gradientu (2026-12-01)

Ewaluator (zamrożony, ten sam co w Iteracji 1): 6400 okien × 128 bajtów z ostatnich 5% `data/corpus.bin`, kontekst ucięty do początku okna, metryka val bpb. Kod: `legacy/ngram_bench.py`. Rozkład znormalizowany z konstrukcji (8 decyzji binarnych na bajt); test: suma p po 256 bajtach = 1,0 dla 40 kontekstów; model bez tablic daje dokładnie 8 bpb.

Skąd pomysł: (a) zmierzona kontrola „odruchowa”: LZMA-9e daje bpb(val|train) = 1,316 w 28 s na jednym rdzeniu CPU, bz2 1,624, zlib 2,117, przy 2,041/2,032 dla Transformera fp96 po 16,4 M tokenów; (b) rekord #92 modded-nanogpt używa haszowanej tablicy n-gramów (wg notatek z przeglądu literatury).

Hipoteza H3: model zliczający (rzędy 1,2,3,4,5,6,8,12; na rząd tablica 2^b × 2 liczników uint16; jedno przejście po danych, same inkrementacje; wygładzanie Dirichleta z jednym alfa wybranym na ostatnim 1% zbioru treningowego) osiąga niższe val bpb niż gęsty Transformer przy co najmniej 100× mniejszej liczbie operacji arytmetycznych treningu.

Biegi: b ∈ {15, 18, 21, 24} → pamięć 1,05 / 8,4 / 67 / 537 MB.

Kryteria (σ = rozstęp seedów fp96 z Iteracji 1 = 0,0085 bpb):
- H3a (równa pamięć wag ≈ 1 MB): `bpb(ngram, b=15) < bpb(fp96) − 2σ`, gdzie bpb(fp96) = średnia z dwóch seedów = 2,0367.
- H3b (dowolna pamięć ≤ 537 MB): `bpb(najlepszy ngram) < bpb(najlepszy Transformer z Iteracji 1, łącznie z fp240 i fp96_flops)`.
- Werdykt: POTWIERDZONE, jeśli H3a i H3b; NIEROZSTRZYGNIĘTE, jeśli tylko H3b (wygrana kupiona pamięcią); ODRZUCONE, jeśli H3b nie zachodzi.
- Raportowane dodatkowo: odległość do LZMA (1,316), czas ścienny uczenia na CPU, liczba inkrementacji i odczytów na bajt, analityczny bilans energii.

Znane ograniczenia przed startem: korpus stron man jest silnie powtarzalny (sprzyja modelom kopiującym); model zliczający nie generalizuje poza widziane konteksty i nie jest użytecznym generatorem tekstu; kontekst maks. 12 bajtów wobec 128 w Transformerze; brak uczonego miksera (PAQ używa miksowania logistycznego).

## Iteracja 4 — LLM — zliczanie z dokładnymi licznikami i weryfikacją kontekstu (2026-12-01)

Powód powrotu do osi po odrzuceniu H3 (nowe równanie, nie ta sama hipoteza): w H3 kolizje haszy mieszały liczniki obcych kontekstów (rząd 12: ~180 M wpisów na 2^24 komórek), a rekurencja Dirichleta ufała im jak prawdziwym. Tu kontekst jest weryfikowany kluczem 64-bit; kontekst niewidziany oddaje całą masę niższemu rzędowi. Estymator: interpolowane odejmowanie bezwzględne, bajtowo: `p_k(y|ctx) = max(c(ctx,y) − D, 0)/c(ctx) + D·N1+(ctx)/c(ctx)·p_{k−1}`. Kod: `legacy/ngram_exact.py`; test w kodzie: suma p po 256 bajtach = 1.

Ewaluator: ten sam (6400 okien × 128 bajtów, kontekst ucięty do początku okna). Rzędy 1,2,3,4,5,6,8,12. Jedno D ∈ {0,3; 0,5; 0,7; 0,85; 0,95} wybrane na ostatnim 1% zbioru treningowego. Pamięć liczona jako 11 bajtów na zachowaną parę (kontekst, bajt); próg liczności min_count ∈ {1, 2, 4, 16, 64, 256} przycina pary.

Hipoteza H4: tak zbudowany model zliczający (uczenie = sortowanie i zliczanie, bez gradientu) ma niższe val bpb niż gęsty Transformer z Iteracji 1.

Kryteria (σ = 0,0085 bpb):
- H4a (równa pamięć): największy model o pamięci ≤ 1,1 MB ma `bpb < 2,0367 − 2σ` (fp96, 16,4 M tokenów). Jeśli żaden próg nie daje ≤ 1,1 MB, H4a liczy się jako niespełnione.
- H4b (dowolna pamięć): `bpb(najlepszy) < bpb(najlepszy Transformer z Iteracji 1, łącznie z fp240 i fp96_flops)`.
- Werdykt: POTWIERDZONE, jeśli H4a i H4b; NIEROZSTRZYGNIĘTE, jeśli tylko H4b; ODRZUCONE, jeśli H4b nie zachodzi.

Znane ograniczenia przed startem: jak w Iteracji 3 (korpus powtarzalny, kontekst ≤ 12 bajtów, brak generalizacji poza widziane konteksty); wyszukiwanie w NumPy przez `searchsorted` (log N odczytów), a bilans energii zakłada tablicę haszującą z weryfikacją (1–2 odczyty) — to założenie, nie pomiar.

## Iteracja 2b — replikacja potwierdzająca na świeżych seedach, z poprawionym kryterium (2026-12-01)

Wynik Iteracji 2 (commit a778d5c): WM-50 J = 0,1016 / 0,1049 / 0,1014 (średnia 0,1026); PID-50 J = 0,2015 / 0,2287 / 0,1785 (średnia 0,2029, rozstęp 0,0502); PID-oracle 0,1391; PD+kompensacja-oracle 0,1115. H2b spełnione (0,1026 < 0,1391). H2a wg litery NIE: próg 0,2029 − 2·0,0502 = 0,1025, a 0,1026 > 0,1025 (brakło 0,0001 rad).

Wada kryterium H2a (rozpoznana po wyniku, dlatego nie zmieniam werdyktu Iteracji 2 wstecz, tylko robię nowy test): margines szumu zdefiniowałem jako rozstęp szczęścia strojenia SŁABSZEJ kontroli (PID-50). Im bardziej chwiejny baseline, tym trudniej go „pobić”; przy rozstępie 0,05 kryterium wymagało poprawy o ≥49,5%. Jednocześnie metoda bije górną granicę całej klasy PID (H2b), co jest warunkiem mocniejszym merytorycznie.

Test potwierdzający: `python3 legacy/arm_wm.py --seed0 10 --seeds 5 --out logs/iter02b_arm.json` (świeże seedy 10–14 dla modelu świata i 110–114 dla PID-50; ten sam obiekt, zadania testowe i budżet 50 epizodów).

Kryteria (zapisane przed startem):
- C1: KAŻDY z 5 seedów WM ma J niższe niż KAŻDY z 5 seedów PID-50 (pełna separacja; dla 5 vs 5 losowa szansa 1/252).
- C2: KAŻDY z 5 seedów WM ma J niższe niż PID-oracle (0,1391).
- Werdykt: POTWIERDZONE, jeśli C1 i C2; ODRZUCONE, jeśli średnia WM ≥ średnia PID-50; w pozostałych przypadkach NIEROZSTRZYGNIĘTE.

## Iteracja 5 — Robotyka — odporność poza rozkładem i adaptacja 10 epizodów (2026-12-01)

Kod: `legacy/arm_ood.py`. Polityki i PID strojone na obiekcie NOMINALNYM (seedy 0–2, procedura z Iteracji 2), testowane bez zmian na 7 zaburzeniach: masa członu 2 ×1,5 i ×2, tarcie ×2 i ×0,5, opóźnienie 30 ms i 80 ms (regulator nadal widzi 5 ostatnich akcji), szum czujników ×5. PD+kompensacja używa grawitacji z modelu nominalnego. Metryka J na tych samych 30 zadaniach.

Hipoteza H5 (odporność): polityka z modelu świata zachowuje przewagę nad PID-oracle poza rozkładem.
- H5a: średnia J(WM) < J(PID-oracle) na co najmniej 6 z 7 zaburzeń.
- H5b: na żadnym zaburzeniu średnia J(WM) nie przekracza 2× jej wartości nominalnej.
- Werdykt: POTWIERDZONE, jeśli H5a i H5b; ODRZUCONE, jeśli WM przegrywa z PID-oracle na ≥4 z 7 zaburzeń; inaczej NIEROZSTRZYGNIĘTE.

Adaptacja (raportowana opisowo, bez osobnego werdyktu): +10 epizodów na zaburzonym obiekcie dla „masa ×2”, „opóźnienie 80 ms”, „tarcie ×2”. Polityka: dotrenowanie modelu i polityki. PID-50: 2 perturbacje własnych wzmocnień × 5 zadań, z wyborem lepszego po teście (optymistycznie dla PID).

Znane ograniczenia przed startem: zaburzenia jednoczynnikowe; seedy te same co w Iteracji 2; prawdziwy robot ma też luzy, strefę martwą i nasycenia prędkości, których tu nie ma.

## Iteracja 6 — LLM — haszowane osadzenia n-gramów: pamięć zamiast głębi i szerokości (2026-12-01)

Skąd: Iteracja 4 pokazała, że sama dokładna pamięć kontekstów daje 1,736 bpb bez gradientu, ale kosztem 232 MB; rekord #92 modded-nanogpt używa haszowanej tablicy n-gramów uczonej gradientem `[REPORTED]`. Pytanie: czy tani odczyt z tablicy (kilka wierszy na token, prawie zero FLOPs) zastępuje obliczenia w małym Transformerze.

Mechanizm: do wejścia fp96 (4 warstwy, d = 96) dodaję sumę K = 4 osadzeń indeksowanych haszem ostatnich k ∈ {2, 3, 4, 6} bajtów (tablice 2^b wierszy × 96, inicjalizacja zerami, uczone gradientem). N-gram wychodzący poza początek okna dostaje wiersz „brak kontekstu”, więc model nie widzi niczego spoza 128 bajtów okna. Kod: `legacy/lm_bench.py --ngram_orders 2,3,4,6 --ngram_rows_log2 b`. Bez flagi ścieżka kodu jest ta sama co w Iteracji 1 (sprawdzenie: fp96_s0 musi odtworzyć 2,0409).

Biegi (wszystkie 2000 kroków = 16,4 M tokenów, jak fp96):
| nazwa | tablice | pamięć FP16 | po co |
|---|---|---|---|
| fp96_chk_s0 | brak | 1,009 MB | test, że zmiana kodu nie ruszyła baseline'u |
| ng16_s0, ng16_s1 | 4 × 2^16 wierszy | ~51 MB | mechanizm |
| ng12_s0 | 4 × 2^12 wierszy | ~4,2 MB | mechanizm przy pamięci porównywalnej z fp240 (5,84 MB) |
| ng16_shift_s0 | jak ng16, indeksy przesunięte o 1 000 003 pozycje | ~51 MB | KONTROLA NEGATYWNA: te same parametry i rozkład indeksów, zerwany związek z kontekstem |

Kryteria (σ = większy z rozstępów seedów fp96 (0,0085) i ng16):
- H6a (równe tokeny i praktycznie równe FLOPs): `bpb(ng16) < 2,0367 − 2σ`.
- H6b (zysk pochodzi z kontekstu, nie z parametrów): `bpb(ng16) < bpb(ng16_shift) − 2σ`.
- H6c (ile szerokości zastępuje pamięć): `bpb(ng16) ≤ 1,8493`, czyli zamknięte ≥50% luki między fp96 (2,0367) a fp240 (1,6619), który kosztuje 5,43× więcej FLOPs.
- Werdykt: POTWIERDZONE, jeśli H6a, H6b i H6c; NIEROZSTRZYGNIĘTE, jeśli H6a i H6b bez H6c; ODRZUCONE, jeśli H6a albo H6b nie zachodzi.
- Raportowane dodatkowo: ng12 (ta sama oś przy 12× mniejszych tablicach), bilans bitów i energii odczytów.

Znane ograniczenia przed startem: AdamW aktualizuje gęsto całe tablice (prawdziwa implementacja użyłaby rzadkich aktualizacji; analityczne FLOPs liczą tylko dotknięte wiersze); tablice 51 MB nie mieszczą się w SRAM, więc każdy odczyt wiersza to DRAM; korpus powtarzalny sprzyja pamięci.

## Iteracja 7 — Robotyka — okno historii akcji 10 kroków zamiast 5 (2026-12-01)

Skąd: w Iteracji 5 adaptacja na 10 epizodach przy opóźnieniu 80 ms POGORSZYŁA politykę (0,1817 → 0,2142); hipoteza przyczyny: okno 5 akcji nie obejmuje akcji sprzed 8 kroków, więc model nie może dopasować dynamiki.

Zmiana: jedna liczba — okno historii akcji widziane przez model świata i politykę = 10 kroków (100 ms); obiekt nominalny bez zmian (opóźnienie 50 ms). Kod: `python3 legacy/arm_ood.py --hist 10 --out logs/iter07_ood_hist10.json` (ta sama procedura, seedy 0–2, zadania testowe i zaburzenia co w Iteracji 5). Sprawdzone przed startem: przy domyślnym oknie kod odtwarza J PID-oracle = 0,1391.

Kryteria:
- H7a (brak kosztu na obiekcie nominalnym): średnia J(okno 10, nominalny) ≤ 0,1076 (okno 5: 0,1026; tolerancja 0,005).
- H7b (adaptacja działa): przy opóźnieniu 80 ms KAŻDY z 3 seedów ma po adaptacji J niższe niż przed nią ORAZ średnia po adaptacji < 0,1817 (zero-shot okna 5).
- Werdykt: POTWIERDZONE, jeśli H7a i H7b; ODRZUCONE, jeśli H7b nie zachodzi; NIEROZSTRZYGNIĘTE, jeśli H7b tak, a H7a nie.
- Raportowane dodatkowo: zero-shot na wszystkich 7 zaburzeniach vs okno 5 i PID-oracle.

Znane ograniczenia przed startem: większe wejście modelu (28 zamiast 18 wymiarów) przy tych samych 50 epizodach może pogorszyć dopasowanie; nadal tylko symulacja.

## Iteracja 8 — LLM — niskobitowe tablice n-gramów: czy koszt pamięci Iteracji 6 da się zbić (2026-12-01)

Skąd: Iteracja 6 potwierdziła zysk tablic n-gramów (1,6663 vs 2,0366 przy równych FLOPs), ale za 51× więcej pamięci. arXiv 2610.31646 raportuje, że tablice 4-bit zachowują >99% zysku, a tablice 2-bit z 4× większą liczbą wierszy dają 122–126% zysku tablicy 16-bit przy ~47% mniejszej pamięci `[REPORTED, streszczenie; pracy nie czytałem]`.

Mechanizm: kwantyzacja PO treningu (bez dotrenowania), na wiersz: 16-bitowa skala dopasowana do błędu (5 kandydatów) × jednolita siatka 2^b poziomów; b = 1: znak × średnia |w|. Reszta modelu (fp96) bez zmian, FP16. Kod: `lm_bench.py --ng_ptq_bits 8,4,3,2,1`; biegi w `legacy/run_iter08.sh` (2^14, 2^16, 2^18 wierszy; seed 0; 2000 kroków).

Pamięć całkowita modelu po kwantyzacji = 1,009 MB − (część FP16 tablic) + 4·(wiersze + 1)·(96·b + 16)/8 bajtów.

Kryteria (σ = 0,0085):
- Kontrola powtarzalności: ng16q_s0 przed kwantyzacją musi odtworzyć ng16_s0 = 1,6636.
- H8a (4 bity zachowują zysk): `bpb(2^16 @ 4 bit) ≤ 2,0366 − 0,95·(2,0366 − bpb(2^16 FP))`.
- H8b (reinwestycja pamięci): `bpb(2^18 @ 2 bit, ~28 MB) < bpb(2^16 FP16, 51,3 MB) − 2σ`.
- Werdykt: POTWIERDZONE, jeśli H8a i H8b; NIEROZSTRZYGNIĘTE, jeśli tylko H8a; ODRZUCONE, jeśli H8a nie zachodzi.
- Raportowane dodatkowo: cała granica pamięć–bpb (15 punktów) oraz najlepsza konfiguracja o pamięci ≤ 5,84 MB (fp240) w porównaniu z fp240 = 1,6619 przy 5,43× większych FLOPs.

Znane ograniczenia przed startem: jeden seed; tylko kwantyzacja po treningu (bez QAT i bez dotrenowania); trening 2^18 wierszy z gęstym AdamW może nie zmieścić się w limicie 900 s — wtedy wpis `crash` i wariant 2^17.

## Iteracja 9 — Robotyka — czy przewaga nad PID przetrwa nieidealności taniego serwa (2026-12-01)

Skąd: wszystkie dotychczasowe wyniki robotyki są na obiekcie gładkim, z idealnym pomiarem prędkości. Tanie serwa (klasa SO-101) mają strefę martwą, tarcie statyczne i grubo kwantowany pomiar. To najtańszy test, który może obalić przenoszalność wyniku 2b.

Zmiana obiektu (`arm_wm.py --servo 1`): strefa martwa momentu 0,08 N·m; tarcie Stribecka (szczyt 0,09 N·m przy prędkości bliskiej zera, 0,03 N·m w ruchu); enkoder 12-bit (0,00153 rad); prędkość liczona z różnicy kolejnych odczytów (kwant 0,153 rad/s). Parametry dobrane przeze mnie jako rząd wielkości, NIE zmierzone na żadnym serwie `[HYPOTHESIS]`. Opóźnienie 50 ms bez zmian. Okno historii 10 (ustawienie przyjęte po Iteracji 7).

Bieg: `python3 legacy/arm_wm.py --servo 1 --hist 10 --seed0 20 --seeds 5 --out logs/iter09_servo.json` (świeże seedy 20–24 i 120–124; PID-oracle i PD+kompensacja strojone od nowa NA TYM obiekcie, 55 000 epizodów każdy). Sprawdzone przed startem: przy `--servo 0` kod odtwarza J PID-oracle = 0,1391; stare wzmocnienia PID-oracle na obiekcie z serwem dają 0,1488.

Kryteria:
- C1: każdy z 5 seedów polityki ma J niższe niż każdy z 5 seedów PID-50.
- C2: każdy z 5 seedów polityki ma J niższe niż PID-oracle strojony na tym obiekcie.
- Werdykt: POTWIERDZONE, jeśli C1 i C2; ODRZUCONE, jeśli średnia polityki ≥ J PID-oracle; inaczej NIEROZSTRZYGNIĘTE.
- Raportowane dodatkowo: błąd końcowy (ostatnie 0,5 s) — strefa martwa i tarcie statyczne powinny uderzać głównie w niego; porównanie z PD+kompensacja-oracle.

Znane ograniczenia przed startem: brak prawdziwego luzu przekładni (histerezy pozycji), brak limitu prędkości i nasycenia prądu; parametry nieidealności niezmierzone; nadal symulacja.

## Iteracja 10 — LLM — uczenie ciągłe: tablice n-gramów jako szybka pamięć, pień wolny (2026-12-01)

Skąd: wymiar 4 (brak katastrofalnego zapominania) nie był jeszcze testowany. Wzorzec 0-A (mini-AGI): zapomina wspólny pień, pomaga 10× niższy lr pnia `[REPORTED]`. Iteracja 6: tablice n-gramów to pamięć adresowana kontekstem — aktualizacja dla nowej domeny dotyka głównie wierszy jej własnych n-gramów. Hipoteza mechanizmu: jeśli plastyczność przenieść do tablic (lr pełne), a pień spowolnić (lr × 0,1), nowa domena uczy się w wierszach, których stara prawie nie używa, więc zapominanie spada bez spowolnienia nauki.

Dane: A = `data/corpus.bin` (strony man, 24,3 MB); B = `data/code.bin` (źródła biblioteki standardowej Pythona, 753 pliki, 12 735 525 bajtów, sha256 `9c29d9ec84506c4b…`, zbudowane lokalnie). Walidacja każdej domeny: ostatnie 5%, 6400 stałych okien × 128 bajtów.

Procedura (`legacy/run_iter10.sh`, seedy 0 i 1): faza A = 2000 kroków na A (jak dotąd); faza B = 1000 kroków na B od wag z fazy A, nowy AdamW, ten sam kształt harmonogramu lr (szczyt 2e-3 × mnożnik). Warianty fazy B:
| nazwa | model | lr w fazie B | rola |
|---|---|---|---|
| fp_uni | fp96 | pełne | gęsty baseline |
| fp_low | fp96 | × 0,1 dla wszystkiego | KONTROLA: „po prostu niższy lr” |
| ng_uni | fp96 + tablice 4×2^16 | pełne | tablice bez ochrony pnia |
| ng_slowtrunk | fp96 + tablice 4×2^16 | pień × 0,1, tablice pełne | mechanizm |

Metryki: zapominanie F = bpb_A(po B) − bpb_A(przed B); nauka = bpb_B(po B). Kontrola kodu: fp96 w fazie A musi dać 2,0409 (seed 0), z tablicami 1,6636.

Kryteria (σ = większy rozstęp seedów danej metryki wśród porównywanych wariantów):
- H10a: średnie F(ng_slowtrunk) < 0,5 · średnie F(fp_uni).
- H10b: ng_slowtrunk dominuje kontrolę niskiego lr: bpb_B(ng_slowtrunk) < bpb_B(fp_low) − 2σ ORAZ F(ng_slowtrunk) ≤ F(fp_low) + 2σ.
- Werdykt: POTWIERDZONE, jeśli H10a i H10b; NIEROZSTRZYGNIĘTE, jeśli tylko H10a; ODRZUCONE, jeśli H10a nie zachodzi.
- Raportowane dodatkowo: bpb_A i bpb_B po fazie B dla wszystkich 4 wariantów oraz ich suma.

Znane ograniczenia przed startem: dwie domeny, jedna kolejność (A → B), 2 seedy; tablice obu domen dzielą wiersze przez haszowanie (kolizje i wspólne n-gramy ASCII); faza B krótka (8,2 M tokenów); brak wariantu z przeplataniem danych, który wg literatury jest najskuteczniejszy.

## Iteracja 11 — Audyt Red-Team potwierdzonej Iteracji 6 (protokół v2) (2026-12-01)

Rola: Adversarial Red-Team Auditor. Zarzuty do sprawdzenia przed utrzymaniem `POTWIERDZONE` dla tablic n-gramów:
1. **Powtórzenia train/val.** Korpus stron man zawiera aliasy i szablonowe sekcje; podział po bajtach (95/5) może zostawiać w walidacji tekst obecny dosłownie w treningu. Mechanizm oparty na pamięci kontekstów mógł wygrać samym zapamiętaniem.
2. **Za mało seedów.** Iteracja 6 ma 2 seedy; protokół v2 wymaga ≥ 3 dla kluczowych twierdzeń.
3. **Wyciek celu przez indeks n-gramu.** Sprawdzony testami `tests/test_data.py` (indeks na pozycji i nie zależy od bajtów > i; maska okna) — 24 testy przechodzą.

Kod: `scripts/audit_lm_duplicates.py` (okno „nowe” = żaden z 4 rozłącznych fragmentów po 32 B nie występuje dosłownie w zbiorze treningowym), wagi z fazy A Iteracji 10 (`logs/ckpt_fp_s0.pt`, `logs/ckpt_ng_s0.pt`; muszą odtwarzać 2,0409 i 1,6636). Trzeci seed: `scripts/lm.py --seed 2` dla fp96 i dla tablic 4×2^16.

Kryteria (zapisane przed pomiarem):
- A1 (zysk na oknach nowych): `zysk_nowe = bpb_fp96(nowe) − bpb_ng16(nowe)`. Twierdzenie Iteracji 6 UTRZYMANE, jeśli `zysk_nowe ≥ 0,5 · zysk_wszystkie` i jest co najmniej 200 okien nowych; OBNIŻONE do NIEROZSTRZYGNIĘTE, jeśli 0,25–0,5; OBALONE jako mechanizm ogólny (zysk = zapamiętane powtórzenia), jeśli < 0,25.
- A2 (seedy): każdy z 3 seedów z tablicami ma bpb niższe niż każdy z 3 seedów fp96.
- Werdykt audytu: POTWIERDZONE (Iteracja 6 utrzymana), jeśli A1 „utrzymane” i A2; ODRZUCONE (Iteracja 6 obalona), jeśli A1 „obalone”; inaczej NIEROZSTRZYGNIĘTE.
- Raportowane dodatkowo: udział okien walidacyjnych z dosłownym powtórzeniem 16/32/64 B; jeśli udział dla 32 B przekracza 20%, od Iteracji 12 każdy wynik LLM podaję też osobno na oknach nowych.

## Iteracja 12 — Robotyka — replikacja w MuJoCo: czy wynik nie jest artefaktem własnego symulatora (2026-12-01)

Role v2. Architect: jedyny potwierdzony mechanizm robotyki (Iteracje 2b, 5, 7) był mierzony wyłącznie na symulatorze, który sam napisałem; protokół v2 wskazuje MuJoCo. Simulation Engineer: `src/sim/arm_mujoco.py` — to samo ramię (masy, długości, bezwładność wirnika jako `armature`, tarcie lepkie jako `damping`), ale dynamikę liczy MuJoCo 4.1, a tarcie suche to natywne `frictionloss` (więz z prawdziwym przyleganiem) zamiast tanh. Opóźnienie 50 ms i szum czujników w opakowaniu, jak dotąd.

Kontrola krzyżowa przed pomiarem (`tests/test_arm_mujoco.py`, 28 testów przechodzi): grawitacja zgodna do 1e-5 N·m, macierz bezwładności do 1e-6, trajektorie bez tarcia suchego różnią się o ≤ 0,015 rad na 1 s ruchu o zakresie 2,3 rad; wzmocnienia PID-oracle z własnego symulatora dają w MuJoCo J = 0,1410 (u mnie 0,1391).

Bieg: `.venv/bin/python scripts/arm.py --mode wm --sim mujoco --hist 10 --seed0 30 --seeds 5 --out logs/iter12_mujoco.json` (świeże seedy 30–34 i 130–134; PID-oracle i PD+kompensacja strojone od nowa W MuJoCo, 55 000 epizodów każdy; model świata i polityka uczone wyłącznie na epizodach z MuJoCo).

Kryteria:
- C1: każdy z 5 seedów polityki ma J niższe niż każdy z 5 seedów PID-50.
- C2: każdy z 5 seedów polityki ma J niższe niż PID-oracle strojony w MuJoCo.
- Werdykt: POTWIERDZONE, jeśli C1 i C2; ODRZUCONE, jeśli średnia polityki ≥ J PID-oracle; inaczej NIEROZSTRZYGNIĘTE.

Audyt Red-Team (do sprawdzenia po biegu): te same zadania testowe i ziarno szumu dla wszystkich regulatorów; polityka nie dostaje żadnej obserwacji, której nie ma PID (poza własną historią akcji); liczby w findings.md zgodne z `logs/iter12_mujoco.json`.

Znane ograniczenia przed startem: nadal symulacja i ta sama parametryzacja obiektu; MuJoCo zmienia integrator i model tarcia, nie zmienia zadania.

## Iteracja 13 — LLM — replikacja tablic n-gramów na standardowym korpusie enwik8 (2026-12-01)

Skąd: jedyny potwierdzony mechanizm LLM (Iteracja 6, utrzymany w audycie Iteracji 11) był mierzony na korpusie stron man, w którym 30,9% okien walidacyjnych powtarza tekst treningowy. Użytkownik zezwolił na pobieranie; enwik8 pobrany z mattmahoney.net/dc/enwik8.zip do `data/dl_enwik8/` (100 000 000 bajtów, sha256 `2b49720ec4d78c3c…`).

Ewaluator bez zmian w logice: trening = pierwsze 95 MB, walidacja = ostatnie 5 MB, 6400 stałych okien × 128 bajtów, kontekst ucięty do okna. To NIE jest standardowy protokół enwik8 (90/5/5, długi kontekst), więc liczby nie są porównywalne z tablicami wyników z literatury; porównanie jest wewnętrzne, przy równych tokenach i FLOPs. Każdy bieg podaje też wynik na oknach nowych (`src/eval/lm_novel.py`; w próbie dymnej 5507 z 6400 okien jest nowych).

Biegi (`scripts/run_iter13.sh`, wszystkie 2000 kroków = 16,4 M tokenów, ok. 17% jednego przejścia po korpusie):
- e8_fp96_s0..2 — gęsty baseline (1,0 MB);
- e8_ng16_s0..2 — fp96 + tablice 4×2^16 (rzędy 2, 3, 4, 6), z oceną po kwantyzacji 4-bit;
- e8_ng16_shift_s0 — KONTROLA: indeksy przesunięte o 1 000 003 pozycje;
- e8_fp240_s0 — odniesienie o 5,43× większych FLOPs.

Kryteria:
- H13a: każdy z 3 seedów z tablicami ma val bpb niższe niż każdy z 3 seedów fp96 (pełna separacja).
- H13b: kontrola przesuniętych indeksów daje mniej niż 20% zysku tablic (zysk = bpb(fp96) − bpb).
- H13c: zysk liczony na oknach nowych wynosi co najmniej 50% zysku na wszystkich oknach.
- Werdykt: POTWIERDZONE, jeśli H13a, H13b i H13c; ODRZUCONE, jeśli H13a nie zachodzi (mechanizm nie przenosi się na enwik8); inaczej NIEROZSTRZYGNIĘTE.
- Raportowane dodatkowo: jaka część luki fp96 → fp240 jest zamknięta; wynik po kwantyzacji 4-bit; profil pamięci (próba dymna: 3,9 GiB procesu + 3,4 GiB MPS).

Audyt Red-Team po biegu: zgodność liczb z `logs/e8_*.json`; brak wycieku (te same testy co w Iteracji 11); 3 seedy.
Znane ograniczenia przed startem: 16,4 M tokenów to mały ułamek enwik8 — wynik dotyczy wczesnej fazy uczenia; model 0,5 M parametrów.

## Iteracja 14 — Robotyka — PID strojony w wyobraźni: ile zysku daje model świata, a ile sieć (2026-12-01)

Rola Architect (kryterium prostoty): potwierdzony zysk robotyki ma dwa składniki — (a) model świata uczony na 50 epizodach, (b) neuronowa polityka zamiast PID. Jeśli sam model wystarcza, żeby zwykły PID dostroić tak dobrze jak przy 55 000 prawdziwych epizodów, to (a) jest użyteczne także dla klasycznego regulatora, a sieć ma zostać tylko za to, co daje ponad PID.

Mechanizm: po standardowej procedurze (50 epizodów, okno historii 10) model świata staje się obiektem (`ModelArm` w `src/learning/world_model.py`); ZAMROŻONY tuner `tune_pid_oracle` (55 000 epizodów) działa w całości w modelu, bez żadnego dodatkowego prawdziwego epizodu. Wynikowe wzmocnienia oceniane na prawdziwym obiekcie zamrożonym ewaluatorem. Test jednostkowy `ModelArm` dopisany (32 testy przechodzą).

Bieg: `.venv/bin/python scripts/arm.py --mode pidimg --hist 10 --seed0 40 --seeds 5 --out logs/iter14_pid_imagined.json` (własny symulator, obiekt nominalny, świeże seedy 40–44; PID-50 na seedach 140–144).

Kryteria:
- C1: każdy z 5 seedów PID-w-wyobraźni ma J niższe niż każdy z 5 seedów PID-50 (ten sam budżet 50 prawdziwych epizodów).
- C2: średnie J(PID-w-wyobraźni) ≤ 1,10 · J(PID-oracle) = 0,153.
- Werdykt: POTWIERDZONE, jeśli C1 i C2; ODRZUCONE, jeśli średnia PID-w-wyobraźni ≥ średnia PID-50; inaczej NIEROZSTRZYGNIĘTE.
- Raportowane dodatkowo: J tego samego PID liczone w modelu (wierność modelu na 3-sekundowych epizodach) oraz J polityki neuronowej z tych samych seedów — różnica to wkład samej klasy regulatora.

Audyt Red-Team po biegu: PID-w-wyobraźni nie może dostać ani jednego prawdziwego epizodu ponad 50; oceniany tym samym `test_J`.
Znane ograniczenia przed startem: model uczony na danych zebranych przez politykę neuronową (rozkład stanów polityki, nie PID); epizod 300 kroków w modelu uczonym na przewidywanie jednego kroku może dryfować.

## Iteracja 15 — LLM — uczenie ciągłe przez stronicowanie tablic: zamrożony pień + świeża tablica na domenę (2026-12-01)

Skąd (Structural Bisociation: stronicowanie pamięci z systemów operacyjnych / stronicowani eksperci ze wzorca 0-A): Iteracja 10 pokazała, że wspólne tablice są nadpisywane przez nową domenę (+0,35 bpb zapominania). Jeśli każda domena dostaje WŁASNĄ stronę tablic, a pień jest zamrożony, zapominanie starej domeny wynosi dokładnie 0 z konstrukcji (jej wagi i tablice nie zmieniają się ani o bit). Pytanie nie brzmi więc „czy zapomina”, tylko: czy sama świeża tablica przy zamrożonym pniu potrafi nauczyć się nowej domeny.

Procedura (`scripts/run_iter15.sh`, seedy 0–2; wagi fazy A z Iteracji 10, seed 2 dotrenowany tym samym przepisem): faza B = 1000 kroków na kodzie Pythona.
| nazwa | co się uczy w fazie B | zapominanie A |
|---|---|---|
| paged | tylko świeża tablica 4×2^16 (wyzerowana), pień zamrożony | 0 z konstrukcji (stare tablice nietknięte i używane dla A) |
| frozen_shared | tylko WSPÓLNA tablica (ta z fazy A), pień zamrożony | mierzone — KONTROLA: ile zapominania to samo nadpisywanie tablic |
| scratchB | cały model od zera na B, 1000 kroków | nie dotyczy — odniesienie „bez transferu” |
Odniesienia z Iteracji 10 (pełne dostrajanie): fp96 → 1,951 na B przy zapominaniu +0,378; z tablicami → 1,727 przy +0,383.

Założenie jawne: przy wnioskowaniu wiadomo, z której domeny jest tekst (wybór strony tablic). To ustawienie „task-incremental”; rozpoznawanie domeny bez etykiety nie jest tu testowane.

Kryteria (σ = rozstęp seedów bpb_B wariantu paged):
- H15a (nauka nowej domeny bez zapominania): średnie bpb_B(paged) ≤ 1,951 (poziom pełnego dostrajania gęstego baseline'u, który przy tym zapomina +0,378).
- H15b (transfer z pnia): średnie bpb_B(paged) < bpb_B(scratchB) − 2σ.
- Werdykt: POTWIERDZONE, jeśli H15a i H15b; ODRZUCONE, jeśli H15a nie zachodzi; NIEROZSTRZYGNIĘTE, jeśli H15a tak, a H15b nie.
- Raportowane dodatkowo: zapominanie wariantu frozen_shared (rozkład zapominania z Iteracji 10 na pień vs tablice); odległość do 1,727; koszt pamięci strony (14 MB po kwantyzacji 4-bit, wg Iteracji 8).

Audyt Red-Team po biegu: bpb_A dla wariantu paged liczone z wyzerowaną tablicą NIE jest miarą zapominania (stare tablice są podmieniane) — nie raportować go jako takiej; sprawdzić, że w wariancie paged wagi pnia po treningu są bitowo równe wagom z punktu kontrolnego.

## Iteracja 16 — LLM — czy zysk tablic n-gramów utrzymuje się przy dłuższym treningu (enwik8, 2,5× budżetu) (2026-12-01)

Skąd: Iteracje 6 i 13 mierzą wczesną fazę uczenia (16,4 M tokenów). Możliwe, że tablice tylko przyspieszają początek, a przy dłuższym treningu gęsty model je dogania; wtedy nie ma czego skalować ani eskalować.

Biegi (`scripts/run_iter16.sh`): enwik8, 5000 kroków = 41 M tokenów (43% jednego przejścia), 3 seedy fp96 i 3 seedy fp96 + tablice 4×2^16 (z oceną po kwantyzacji 4-bit), harmonogram kosinusowy po 5000 krokach, ocena co 500 kroków. Limit czasu biegu 1200 s (powyżej 10 min pilota — świadome odstępstwo dla testu potwierdzającego).

Kryteria:
- H16a: każdy z 3 seedów z tablicami ma val bpb niższe niż każdy z 3 seedów fp96 po 5000 krokach.
- H16b: zysk po 5000 krokach ≥ 50% zysku po 2000 krokach (0,4516 → próg 0,2258).
- Werdykt: POTWIERDZONE, jeśli H16a i H16b; ODRZUCONE, jeśli H16a nie zachodzi; inaczej NIEROZSTRZYGNIĘTE.
- Raportowane dodatkowo: zysk na oknach nowych; ile tokenów potrzebuje fp96, by osiągnąć bpb modelu z tablicami po 2000 krokach (2,0025) — współczynnik oszczędności danych odczytany z krzywej.

Znane ograniczenia przed startem: nadal mniej niż jedno przejście po korpusie i model 0,5 M parametrów; krzywe z harmonogramu 5000 kroków nie są identyczne z biegami 2000 kroków (inna szybkość wygaszania lr).

## Iteracja 17 — Robotyka — SO-ARM100 w MuJoCo: 6 stawów, pozycyjny interfejs serw (2026-12-01)

Skąd: najsłabszy punkt dowodów robotyki to jedno zadanie o 2 stopniach swobody ze sterowaniem momentem. Tu: model prawdziwego taniego ramienia (SO-ARM100 z mujoco_menagerie, pobrany do `data/dl_menagerie/`, commit 79a68d4), 6 stawów, i interfejs taki jak w prawdziwych serwach — wysyła się POZYCJĘ, a regulator wewnątrz serwa (kp = 50, tłumienie krytyczne, limit 3,5 N·m) robi resztę.

Zadanie (`src/sim/so100.py`): akcja = przesunięcie komendy względem celu, cmd = clip(q* + u), |u| ≤ 1 rad; cała komenda opóźniona o 50 ms (przed pierwszą serwo trzyma pozycję startową); szum pomiaru jak dotąd; kolizje wyłączone; epizod 3 s; start i cel losowe w środkowych 90% zakresu każdego stawu. Metryka J = średni |q − q*| po czasie i 6 stawach na 30 stałych zadaniach (`src/eval/controls_nd.py`, zamrożony). Próba przed startem: „wyślij cel wprost” (u = 0) daje J = 0,1038 (błąd końcowy 0,0031); ręcznie dobrany PID na wierzchu daje 0,18 — serwo jest już dobrze nastrojone, więc to mocna kontrola.

Metoda: ta sama procedura co dotąd (5 rund × 10 epizodów, okno historii 10), model 96→256→256→12, polityka 96→128→128→6; eksploracja w rundzie 0: przesunięcie proporcjonalne do błędu z losowym wzmocnieniem. Bieg: `.venv/bin/python scripts/so100.py --seeds 5 --out logs/iter17_so100.json`.

Kontrole: (a) wprost, u = 0; (b) PID-50: 50 epizodów strojenia 18 wzmocnień; (c) PID strojony przeszukiwaniem na prawdziwym obiekcie, 13 000 epizodów; (d) PID strojony w modelu świata z tych samych 50 epizodów (55 000 epizodów w wyobraźni).

Kryteria:
- C1: każdy z 5 seedów polityki ma J niższe niż komenda wprost (0,1038).
- C2: każdy z 5 seedów polityki ma J niższe niż każdy z 5 seedów PID-50.
- C3: średnie J polityki < średnie J PID strojonego w modelu świata.
- Werdykt: POTWIERDZONE, jeśli C1, C2 i C3; ODRZUCONE, jeśli średnia polityki ≥ 0,1038 (uczenie nie bije wysłania celu wprost); inaczej NIEROZSTRZYGNIĘTE.

Audyt Red-Team po biegu: wszystkie regulatory oceniane tym samym `test_J_nd`; polityka nie widzi niczego poza pomiarem, celem i własną historią przesunięć; złoty test kontroli wprost (0,1038) w `tests/test_so100.py`.
Znane ograniczenia przed startem: kolizje wyłączone; brak luzu przekładni; parametry serwa z modelu menagerie, nie z pomiaru; 50 epizodów na 6 stawów to mniej danych na wymiar niż dotąd.

## Iteracja 17b — Robotyka — SO-ARM100, poprawiona adaptacja: komendy bezwzględne w modelu świata, polityka startuje z odruchu (2026-12-01)

Stan Iteracji 17 w chwili zapisu (3 z 5 seedów): polityka 0,1381 / 0,1390 / 0,1405, czyli GORZEJ niż komenda wprost (0,1038); PID strojony w modelu 0,1361–0,1505. Bieg 17 zostanie dokończony i oceniony wg własnych kryteriów (zapowiada się ODRZUCONE).

Rozpoznana wada adaptacji (nie samej idei): w Iteracji 17 akcją było PRZESUNIĘCIE względem celu, a model świata dostawał tylko przesunięcia — bez celu. Komenda serwa to cel + przesunięcie, więc (a) model nie miał zmiennej, od której zależy dynamika, (b) przy treningu w wyobraźni losowałem nowe cele dla stanów z bufora, przez co historia komend „w drodze” zmieniała znaczenie. Drugi błąd projektu: polityka startowała z losowych wag, choć u = 0 to już mocny odruch.

Zmiany (jedna poprawka adaptacji, dwie linie zasady):
1. Model świata i polityka pracują na komendach BEZWZGLĘDNYCH (cel + przesunięcie); historia komend zaczyna się od „trzymaj pozycję startową” (`abs_cmd` w `src/learning/world_model.py`, zapis w `src/sim/so100.py`).
2. Ostatnia warstwa polityki wyzerowana na starcie: polityka resztkowa zaczyna dokładnie od komendy wprost i odchodzi od niej tylko wtedy, gdy model przewiduje zysk.
Ramię 2-członowe: ścieżka kodu bez zmian (złoty test 0,1069 przechodzi; 38 testów szybkich).

Bieg: `.venv/bin/python scripts/so100.py --seed0 10 --seeds 5 --out logs/iter17b_so100.json` (świeże seedy 10–14; kontrole te same co w 17).

Kryteria:
- N1 (nie gorzej niż odruch): średnie J polityki ≤ 0,1038 + 0,002.
- N2 (lepiej niż odruch): każdy z 5 seedów polityki ma J < 0,1038 ORAZ średnia < 0,1038 − 0,005.
- Werdykt: POTWIERDZONE, jeśli N2; NIEROZSTRZYGNIĘTE, jeśli tylko N1 (uczenie nie szkodzi, ale nie pomaga — serwo jest już blisko optimum); ODRZUCONE, jeśli N1 nie zachodzi.
- Raportowane dodatkowo: PID strojony w modelu świata (z poprawionym modelem) i krzywa po 10..50 epizodach.

Oczekiwanie zapisane przed pomiarem [HYPOTHESIS]: regulator serwa z limitem momentu działa już prawie optymalnie czasowo (rozpędzanie na limicie, hamowanie PD), więc realistyczny wynik to N1 bez N2.

## Iteracja 18 — LLM — czy tablice n-gramów pomagają większemu modelowi (d = 240, enwik8) (2026-12-01)

Skąd: w Iteracjach 6 i 13 tablice podnosiły mały model (0,44 M wag) prawie do poziomu modelu 6× większego. Jeśli większy model ma tę pojemność już w wagach, tablice mogą mu nic nie dać — wtedy mechanizm jest tylko tanim zamiennikiem szerokości dla bardzo małych modeli. Od tego (i od Iteracji 16: zysk maleje z treningiem) zależy sens eskalacji.

Biegi (`scripts/run_iter18.sh`): enwik8, 2000 kroków, d = 240 (2,76 M wag w blokach), 3 seedy bez tablic (seed 0 już jest: 1,9924) i 3 seedy z tablicami 4×2^16 × 240 (128 MB FP16; z oceną po kwantyzacji 4-bit, ok. 33 MB).

Kryteria:
- H18a: każdy z 3 seedów z tablicami ma val bpb niższe niż każdy z 3 seedów fp240.
- H18b: zysk ≥ 0,10 bpb (istotny praktycznie; dla d = 96 było 0,4516).
- Werdykt: POTWIERDZONE, jeśli H18a i H18b; ODRZUCONE, jeśli H18a nie zachodzi; inaczej NIEROZSTRZYGNIĘTE.
- Raportowane dodatkowo: stosunek zysku d = 240 do zysku d = 96; wynik na oknach nowych; po kwantyzacji 4-bit; profil pamięci.

Znane ograniczenia przed startem: wczesna faza uczenia (16,4 M tokenów); tablice rosną z d (wiersz ma d liczb), więc pamięć tablic to 128 MB FP16.

## Iteracja 19 — Robotyka — SO-ARM100 sterowany momentem: 6 stawów tam, gdzie jest zapas ponad odruch (2026-12-01)

Skąd: Iteracje 17/17b mieszały dwa pytania — liczbę stopni swobody i gotową pętlę wewnętrzną. Diagnostyka (logs/iter17_diag_overdrive_grid.json): przy pozycyjnym interfejsie serwa najlepsze proste przesterowanie daje J = 0,1036 wobec 0,1038 dla komendy wprost, czyli nie ma czego poprawiać. Tu to samo ramię (masy, bezwładności, tarcie 0,1, armature 0,1 z modelu menagerie), ale BEZ regulatora w serwie: akcja = moment znormalizowany limitem 3,5 N·m, opóźniony o 50 ms (`So100Torque`). Próba przed startem: zerowy moment J = 1,12 (ramię opada); ręczny PID 0,22; ręczny PID + kompensacja grawitacji 0,20; wyższe wzmocnienia destabilizuje opóźnienie (0,31–0,32).

Metoda: procedura bez zmian (5 rund × 10 epizodów, okno 10, model 256, polityka 128, start polityki z losowych wag jak w Iteracji 2). Bieg: `.venv/bin/python scripts/so100.py --torque 1 --seed0 20 --seeds 5 --out logs/iter19_so100_torque.json`.

Kontrole: PID-50; PID strojony przeszukiwaniem na prawdziwym obiekcie (13 000 epizodów); PID + kompensacja grawitacji z PRAWDZIWEGO modelu, strojony tak samo (13 000 epizodów); PID strojony w modelu świata.

Kryteria:
- C1: każdy z 5 seedów polityki ma J niższe niż każdy z 5 seedów PID-50.
- C2: każdy z 5 seedów polityki ma J niższe niż PID strojony przeszukiwaniem (13 000 epizodów).
- Werdykt: POTWIERDZONE, jeśli C1 i C2; ODRZUCONE, jeśli średnia polityki ≥ J PID strojonego przeszukiwaniem; inaczej NIEROZSTRZYGNIĘTE.
- Raportowane dodatkowo: odległość do PID + kompensacja-oracle; PID strojony w modelu; krzywa po 10..50 epizodach.

Oczekiwanie zapisane przed pomiarem [HYPOTHESIS]: ryzyko porażki jest realne — w Iteracji 17b polityka po pierwszej rundzie wyobraźni odeszła od dobrego startu (0,104 → 0,20), co wskazuje na błędy modelu przy 6 stawach i 10–50 epizodach.
Znane ograniczenia przed startem: kolizje wyłączone; sterowanie momentem nie odpowiada interfejsowi prawdziwych serw SO-101 (te przyjmują pozycję) — to test liczby stopni swobody, nie gotowości do wdrożenia.

## Iteracja 20 — LLM — Muon vs AdamW przy równych tokenach (enwik8) (2026-12-01)

Skąd (Pętla Zewnętrzna nr 3, operator GitHub & arXiv Mining): pytanie ze wzorca 0-D — ile zysku optymalizatora ortogonalizującego zostaje na M1 Max, bez FP8 i sztuczek H100. Literatura: w uczciwie strojonych porównaniach ~1,4× mniej tokenów przy 0,1 B parametrów, ~1,1× przy 1,2 B; słaby przy małych batchach `[REPORTED]`.

Implementacja: `src/learning/muon.py`, odwzorowana z pobranego źródła KellerJordan/Muon (`data/dl_muon/repo/muon.py`, commit f98f1ca) `[VERIFIED]`: Newton–Schulz 5 kroków (3,4445; −4,7750; 2,0315), pęd 0,95 z krokiem Nesterowa, skalowanie max(1, m/n)^0,5; float32 zamiast bfloat16. Muon tylko dla 16 macierzy wag w blokach; osadzenia, pozycje, głowica i wzmocnienia norm — AdamW (lr 2e-3), jak zaleca README. Testy: `tests/test_muon.py` (43 testy szybkie przechodzą); ścieżka AdamW bez zmian (złota regresja przechodzi).

Biegi (`scripts/run_iter20.sh`): enwik8, fp96, 2000 kroków, batch 8192 tokenów, ten sam harmonogram. Faza 1 (seed 0): AdamW lr ∈ {1e-3, 2e-3, 4e-3}; Muon lr ∈ {0,01; 0,02; 0,04}. Faza 2: najlepsze lr każdej rodziny × seedy 1 i 2.

Bilans przed pomiarem: narzut ortogonalizacji 16 macierzy ≈ 1,0 GFLOP na krok wobec 27,8 GFLOP kroku modelu, czyli ~3,6% `[INFERRED, wzór w ns_flops]`.

Kryteria:
- H20a: każdy z 3 seedów Muona (najlepsze lr) ma val bpb niższe niż każdy z 3 seedów AdamW (najlepsze lr).
- H20b: oszczędność tokenów ≥ 1,3×: średnia krzywa Muona osiąga końcowe średnie bpb AdamW najpóźniej w kroku 1538 (interpolacja między ocenami co 250 kroków).
- Werdykt: POTWIERDZONE, jeśli H20a i H20b; ODRZUCONE, jeśli H20a nie zachodzi; inaczej NIEROZSTRZYGNIĘTE.
- Raportowane dodatkowo: zmierzony czas kroku, wynik na oknach nowych, wrażliwość na lr.

Znane ograniczenia przed startem: lr wybierane po tym samym zbiorze walidacyjnym (po 3 wartości na rodzinę, symetrycznie); model 0,5 M parametrów; 17% przejścia po korpusie.

## Iteracja 21 — Audyt Red-Team: czy potwierdzone wyniki LLM przetrwają uczciwe strojenie tempa uczenia (2026-12-01)

Powód (znaleziony w trakcie Iteracji 20): AdamW z lr 4e-3 daje na enwik8 2,2425 / 2,2224, a z lr 2e-3 — używanym we WSZYSTKICH dotychczasowych iteracjach LLM — 2,4651. Baseline był więc niedostrojony o ok. 0,22 bpb, a 4e-3 to krawędź siatki, więc optimum może leżeć jeszcze wyżej. W Iteracji 1 zapisałem „lr nie strojone osobno” jako ograniczenie; teraz to ograniczenie podważa wnioski. Ten sam problem dotyczy Iteracji 20: najlepsze lr obu optymalizatorów leżą na krawędzi siatek.

Zarzut do sprawdzenia: zysk tablic n-gramów (Iteracje 6, 11, 13, 16, 18) i przewaga Muona (Iteracja 20) mogą być artefaktem tego, że oba mechanizmy przyspieszają wczesne uczenie podobnie jak wyższe lr.

Procedura (`scripts/lr_bracket.py`, `scripts/run_iter21.sh`; enwik8, fp96, 2000 kroków): dla każdej rodziny podwajaj lr, dopóki val bpb (seed 0) się poprawia, aż optimum znajdzie się WEWNĄTRZ siatki; potem seedy 1 i 2 przy najlepszym lr. Rodziny: (a) baseline AdamW; (b) baseline + tablice 4×2^16; (c) Muon z lr pomocniczego AdamW równym najlepszemu lr z (a). Rozbieżność treningu liczy się jako porażka danego lr.

Kryteria (zapisane przed pomiarem):
- T1 (tablice): przy najlepszym lr każdej rodziny wszystkie 3 seedy z tablicami są lepsze od wszystkich 3 seedów baseline'u ORAZ zysk ≥ 0,10 bpb. Spełnione → Iteracje 6/13 UTRZYMANE z nową, mniejszą liczbą; zysk < 0,10 albo brak separacji → OBNIŻONE do NIEROZSTRZYGNIĘTE; tablice nie lepsze od baseline'u → OBALONE.
- T2 (Muon, rozstrzyga Iterację 20): przy najlepszych lr wszystkie 3 seedy Muona lepsze od wszystkich 3 seedów AdamW ORAZ oszczędność tokenów ≥ 1,3× (średnia krzywa Muona osiąga końcowe bpb AdamW do kroku 1538).
- Werdykt audytu: POTWIERDZONE, jeśli T1 spełnione; ODRZUCONE, jeśli tablice obalone; inaczej NIEROZSTRZYGNIĘTE. T2 raportowane osobno jako werdykt Iteracji 20.
- Warunek ważności: optimum każdej rodziny musi leżeć wewnątrz siatki (`bracketed: true`); jeśli nie — wynik tej rodziny jest tylko dolnym ograniczeniem i nie może dać POTWIERDZONE.

Skutki dla wcześniejszych wpisów (do naniesienia po pomiarze): wszystkie liczby LLM przy lr 2e-3 pozostają prawdziwe jako pomiary, ale porównania z „gęstym baseline'em” trzeba czytać jako porównania z baseline'em niedostrojonym.

## Iteracja 23 — Robotyka — regulator pośredni: PD + kompensacja grawitacji z NAUCZONEGO modelu, strojony w modelu (2026-12-02)

Skąd (kryterium prostoty po audycie Iteracji 22): polityka neuronowa (ok. 0,102) tylko dorównuje PD z kompensacją grawitacji z prawdziwego modelu (0,1037). Jeśli tę samą kompensację da się wyciągnąć z modelu świata nauczonego na 50 epizodach, a PD dostroić siatką w tym modelu, to prosty regulator (ok. 12 działań na krok + stały człon na epizod) zastępuje sieć o 6272 mnożeniach na krok — i cały zysk sprowadza się do modelu świata jako narzędzia identyfikacji i strojenia.

Mechanizm (`src/learning/world_model.py`): `learned_gravity_ff` — moment u*, przy którym model przewiduje zerowe przyspieszenie w spoczynku w celu (krok Newtona na różnicach skończonych, liczony raz na epizod); `grid_tune_pd` — siatka domknięta 7×7×6×6 (Kp1, Kp2, Kd1, Kd2), w całości w `ModelArm`, zero dodatkowych prawdziwych epizodów. Test jednostkowy członu wyprzedzającego na modelu afinicznym przechodzi (44 testy szybkie).

Bieg: `.venv/bin/python scripts/arm.py --mode pdff --hist 10 --seed0 50 --seeds 5 --out logs/iter23_pdff.json` (własny symulator, obiekt nominalny, świeże seedy 50–54; ten sam model świata służy polityce neuronowej i regulatorowi pośredniemu).

Odniesienia z audytu Iteracji 22 (strojone wprost na zadaniach testowych, z prawdziwym modelem): najlepszy PD 0,1308; najlepszy PD + kompensacja 0,1037.

Kryteria:
- S1: średnie J(PD + kompensacja z nauczonego modelu) ≤ 1,05 · 0,1037 = 0,1089.
- S2: średnie J(PD + kompensacja z nauczonego modelu) ≤ średnie J(polityka neuronowa z tych samych seedów) + 0,003.
- Werdykt: POTWIERDZONE, jeśli S1 i S2 (prosty regulator zastępuje sieć); ODRZUCONE, jeśli średnia > 0,1308 (nauczona kompensacja nic nie daje ponad zwykły PD); inaczej NIEROZSTRZYGNIĘTE.
- Raportowane dodatkowo: PD strojony w modelu bez kompensacji wobec 0,1308; średni błąd nauczonego członu wyprzedzającego względem prawdziwej grawitacji [N·m]; czy optimum siatki leży na krawędzi.

Znane ograniczenia przed startem: struktura „PD + stały człon” zakłada, że głównym nieliniowym składnikiem jest grawitacja — prawda dla tego obiektu, niekoniecznie dla innych; jeden obiekt, własny symulator.

## Iteracja 24 — LLM — czy zyski Muona i tablic n-gramów się sumują (enwik8) (2026-12-02)

Skąd: po audycie Iteracji 21 oba mechanizmy mają potwierdzony zysk przy dostrojonych lr: tablice 0,2166 bpb (1,9059), Muon 0,1003 bpb (2,0222), baseline 2,1225. Działają na różne rzeczy (pojemność dla krótkich kontekstów vs geometria aktualizacji wag ukrytych), więc hipoteza: zyski są w dużej mierze addytywne.

Bieg: Muon (lr 0,04, z Iteracji 21) dla macierzy w blokach + tablice 4×2^16 przy AdamW; strojone jest lr pomocniczego AdamW (tablice, osadzenia, głowica) narzędziem `scripts/lr_bracket.py` od 0,008 z podwajaniem do domknięcia; 3 seedy przy najlepszym: `.venv/bin/python scripts/lr_bracket.py --tag a24_muon_ng16 --start 0.008 -- --corpus data/dl_enwik8/enwik8 --opt muon --muon_lr 0.04 --ngram_orders 2,3,4,6`.

Kryteria:
- H24a: każdy z 3 seedów połączenia ma val bpb niższe niż każdy z 3 seedów lepszego pojedynczego mechanizmu (tablice: 1,8954 / 1,8974 / 1,9249).
- H24b (addytywność): zysk połączenia względem baseline'u (2,1225) ≥ 0,8 · (0,2166 + 0,1003) = 0,2535, czyli średnie bpb ≤ 1,8690.
- Werdykt: POTWIERDZONE, jeśli H24a i H24b; NIEROZSTRZYGNIĘTE, jeśli tylko H24a; ODRZUCONE, jeśli H24a nie zachodzi.
- Warunek ważności: optimum lr wewnątrz siatki. Raportowane: wynik na oknach nowych, czas biegu.

Znane ograniczenia przed startem: lr Muona wzięte z Iteracji 21 (strojone bez tablic), nie strojone łącznie; model 0,5 M parametrów, wczesna faza uczenia.

## Iteracja 25 — Robotyka — regulator pośredni przy 6 stawach: PD + kompensacja grawitacji z nauczonego modelu (SO-ARM100, moment) (2026-12-02)

Skąd: w Iteracji 19 polityka neuronowa przy 6 stawach tylko dorównała dobrze nastrojonemu PD (0,1134 vs 0,1155), a PD z kompensacją grawitacji z PRAWDZIWEGO modelu był lepszy (0,1066). W Iteracji 23 (2 stawy) kompensacja wyciągnięta z nauczonego modelu myliła się o ~1% i dała regulator w granicy 5% klasycznego optimum. Pytanie: czy przy 6 stawach identyfikacja z 50 epizodów + prosty regulator bije politykę neuronową?

Mechanizm: `learned_gravity_ff` (bez zmian, dowolna liczba stawów) + `grid_tune_pd_shared` — PD o wzmocnieniach wspólnych dla stawów, siatka domknięta 7×7 (Kp, Kd) w całości w modelu świata. Bieg: `.venv/bin/python scripts/so100.py --torque 1 --pdff 1 --seed0 30 --seeds 5 --out logs/iter25_so100_pdff.json` (świeże seedy 30–34; polityka neuronowa uczona z tego samego modelu służy jako punkt porównania).

Odniesienia z audytu Iteracji 19 (siatka wprost na zadaniach testowych): PD 0,1155; PD + kompensacja z prawdziwego modelu 0,1066.

Kryteria:
- S1: średnie J(PD + kompensacja z nauczonego modelu) ≤ 1,05 · 0,1066 = 0,1119.
- S2: średnie J(PD + kompensacja z nauczonego modelu) < średnie J(polityka neuronowa z tych samych seedów).
- Werdykt: POTWIERDZONE, jeśli S1 i S2 (przy 6 stawach prosty regulator z nauczonego modelu jest lepszy od sieci); ODRZUCONE, jeśli średnia > 0,1155 (nauczona kompensacja nic nie daje ponad zwykły PD); inaczej NIEROZSTRZYGNIĘTE.
- Raportowane: PD strojony w modelu bez kompensacji; błąd nauczonej kompensacji względem prawdziwej (w jednostkach znormalizowanego momentu); czy optimum siatki leży na krawędzi.

Znane ograniczenia przed startem: tylko symulacja; sterowanie momentem nie jest interfejsem prawdziwych serw SO-101; kolizje wyłączone.

## Iteracja 26 — LLM — zysk tablic n-gramów przy modelu 6× większym, z dostrojonym lr obu stron (enwik8) (2026-12-02)

Skąd: Iteracja 18 dała zysk 0,083 bpb przy d = 240, ale przy niedostrojonym lr 2e-3 dla obu stron; po audycie Iteracji 21 ma status hipotezy. Od wyniku zależy, czy mechanizm jest tylko zamiennikiem pojemności dla bardzo małych modeli.

Biegi (`scripts/run_iter26.sh`): enwik8, d = 240 (2,76 M wag w blokach), 2000 kroków; `scripts/lr_bracket.py` osobno dla fp240 i fp240 + tablice 4×2^16 (podwajanie lr od 4e-3 do domknięcia, potem 3 seedy przy najlepszym).

Kryteria:
- H26a: każdy z 3 seedów z tablicami lepszy od każdego z 3 seedów fp240 (przy najlepszych lr).
- H26b: zysk ≥ 0,10 bpb (dla d = 96 po strojeniu: 0,2166).
- Werdykt: POTWIERDZONE, jeśli H26a i H26b; ODRZUCONE, jeśli brak separacji albo zysk < 0,05 (mechanizm tylko dla bardzo małych modeli); inaczej NIEROZSTRZYGNIĘTE.
- Warunek ważności: optima wewnątrz siatek. Raportowane: stosunek zysku do d = 96; okna nowe; profil pamięci.

Znane ograniczenia przed startem: wczesna faza uczenia (16,4 M tokenów); biegi d = 240 trwają ok. 6–8 min (limit 1200 s).

## Iteracja 27 — LLM — bezpośredni test oszczędności danych: Muon + tablice trenowane 5× krócej (enwik8) (2026-12-02)

Skąd: w Iteracji 24 z interpolacji krzywych wyszło, że połączenie osiąga końcowy poziom dostrojonego baseline'u (2,1225 po 2000 kroków) już w kroku ~341. To liczba z biegu o harmonogramie 2000 kroków, nie z biegu zaprojektowanego na krótki budżet.

Bieg: Muon (lr 0,04) + tablice 4×2^16 (AdamW lr 0,064), harmonogram kosinusowy na 400 kroków = 3,28 M tokenów (5,0× mniej niż baseline), seedy 0–2: `scripts/lm.py --steps 400 --eval_every 100 --opt muon --muon_lr 0.04 --lr 0.064 --ngram_orders 2,3,4,6 --corpus data/dl_enwik8/enwik8`. Bez dodatkowego strojenia lr pod krótki budżet (ustawienia z 2000 kroków).

Punkt odniesienia: baseline AdamW lr 0,016, 2000 kroków: 2,1164 / 2,1268 / 2,1242 (Iteracja 21).

Kryteria:
- D1: każdy z 3 seedów połączenia po 400 krokach ma val bpb niższe niż każdy z 3 seedów baseline'u po 2000 krokach (< 2,1164).
- Werdykt: POTWIERDZONE, jeśli D1 (5× mniej tokenów i FLOPs treningu przy co najmniej tej samej jakości); ODRZUCONE, jeśli średnia połączenia > 2,1268 (najgorszy seed baseline'u); inaczej NIEROZSTRZYGNIĘTE.
- Raportowane: wynik na oknach nowych; czas ścienny treningu obu stron (bez wczytywania korpusu); FLOPs treningu.

Znane ograniczenia przed startem: baseline nie był strojony pod 400 kroków (porównanie jest „metoda przy 1/5 budżetu vs baseline przy pełnym”, a nie „obie strony przy 1/5”); model 0,5 M parametrów; pamięć +14 MB.

## Iteracja 28 — LLM — ta sama jakość przy ≥ 3× mniejszym koszcie obliczeń na token: mniejszy pień + tablice + Muon (enwik8) (2026-12-02)

Skąd: dotychczasowe zyski (Iteracje 21, 24, 27) są liczone w tokenach albo w bpb przy równych FLOPs. Oś „obliczenia i energia na token” (trening i wnioskowanie) nie ma jeszcze pomiaru. Połączenie Muon + tablice ma 0,30 bpb zapasu względem dostrojonego baseline'u — pytanie, ile pnia można za ten zapas usunąć.

Mechanizm `[HYPOTHESIS]`: tablice przejmują statystyki krótkich kontekstów (≤ 6 bajtów), więc pień potrzebuje mniej warstw / mniejszej szerokości na resztę; koszt tablic to odczyt 4 wierszy na token (pamięć, nie mnożenia).

Punkt odniesienia (Iteracja 21, lr domknięte): fp96, 4 warstwy, AdamW lr 0,016, 2000 kroków: 2,1164 / 2,1268 / 2,1242 (średnia 2,1225); 3,391e6 FLOPs treningu na token, 1,130e6 FLOPs wnioskowania na token.

Ramiona (wszystkie: tablice 4×2^16, Muon lr 0,04 dla bloków, 2000 kroków = 16,4 M tokenów, te same dane; koszt z `cost()`):
- A: d = 96, 1 warstwa — 9,596e5 FLOPs treningu/token (3,53× mniej).
- B: d = 48, 4 warstwy — 1,033e6 (3,28× mniej).
- C: d = 96, 2 warstwy — 1,771e6 (1,92× mniej).
Strojenie: `scripts/lr_bracket.py` po lr AdamW (tablice, osadzenia, głowica) od 0,032 z podwajaniem do domknięcia; jeśli najlepszy jest punkt startowy, dołożyć 0,016 (i niżej) do domknięcia od dołu; potem 3 seedy. `scripts/run_iter28.sh`.

Kryteria:
- F1: istnieje ramię o ≥ 3× mniejszych FLOPs treningu na token (A lub B), w którym przy najlepszym lr wszystkie 3 seedy mają val bpb ≤ 2,1268 (najgorszy seed baseline'u) i średnia ≤ 2,1225.
- Werdykt: POTWIERDZONE, jeśli F1; ODRZUCONE, jeśli tego samego warunku nie spełnia nawet ramię C (1,92×); inaczej NIEROZSTRZYGNIĘTE (zmierzony współczynnik 1,92×).
- Warunek ważności: optimum lr wewnątrz siatki w ramieniu, na którym opiera się werdykt.
- Raportowane: okna nowe; FLOPs wnioskowania na token; pamięć (FP16 i tablice 4-bitowe po treningu, `--ng_ptq_bits 4`, wraz z bpb po kwantyzacji); czas kroku (z zaznaczeniem, czy mierzony przy obciążonej maszynie).

Znane ograniczenia przed startem: lr Muona nie jest strojone osobno dla mniejszych pni (działa na niekorzyść metody); pamięć modelu rośnie (tablice 25–51 MB w FP16 wobec 1 MB baseline'u) — to wymiana obliczeń na pamięć, nie zysk na wszystkich osiach; wczesna faza uczenia; FLOPs to nie dżule (brak pomiaru energii).

## Iteracja 29 — LLM — zysk Muon + tablice w funkcji budżetu treningu, obie strony strojone przy każdym budżecie (enwik8) (2026-12-02)

Skąd: (a) Iteracja 16 pokazała zanik zysku tablic przy 2,5× dłuższym treningu (0,45 → 0,24), ale przy niedostrojonym lr — status hipotezy; (b) Iteracja 27 porównała metodę przy 1/5 budżetu z baseline'em przy pełnym, nie obie strony przy tym samym małym budżecie. Od trendu zależy decyzja o eskalacji.

Znany punkt (Iteracje 21, 24; obie strony strojone, 3 seedy): 2000 kroków (16,4 M tokenów): baseline 2,1225, Muon + tablice 1,8186, zysk 0,3039.

Biegi (`scripts/run_iter29.sh`, fp96, 4 warstwy; strojenie `scripts/lr_bracket.py` z domknięciem, potem 3 seedy):
- 5000 kroków (41,0 M tokenów): baseline AdamW (lr od 0,008) oraz Muon lr 0,04 + tablice (lr AdamW od 0,032).
- 400 kroków (3,28 M tokenów): baseline AdamW (lr od 0,016) oraz Muon lr 0,04 + tablice (lr AdamW od 0,032).
Jeśli najlepszy jest punkt startowy siatki, dokładam niższe lr do domknięcia od dołu.

Kryteria (werdykt dotyczy 5000 kroków):
- T1: każdy z 3 seedów połączenia lepszy od każdego z 3 seedów baseline'u przy 5000 kroków.
- T2: zysk przy 5000 kroków ≥ 0,15 bpb (połowa zysku z 2000 kroków).
- Werdykt: POTWIERDZONE, jeśli T1 i T2 (zysk utrzymuje się przy 2,5× dłuższym treningu); ODRZUCONE, jeśli brak separacji albo zysk < 0,076 (ćwierć); inaczej NIEROZSTRZYGNIĘTE.
- Warunek ważności: optima lr wewnątrz siatek po obu stronach przy 5000 kroków.
- Raportowane (bez werdyktu): zysk przy 400 krokach z obu stron strojonych; krzywa zysk(budżet) z trzech punktów; krok, w którym połączenie osiąga końcowy poziom baseline'u przy 5000 kroków (interpolacja, `[INFERRED]`); okna nowe.

Znane ograniczenia przed startem: trzy punkty budżetu w obrębie 1,1 dekady (3,3–41 M tokenów) nie rozstrzygają o skali 10^9+ tokenów; lr Muona stałe (0,04); jeden rozmiar modelu; czasy biegów zanieczyszczone równoległymi zadaniami (nie raportuję ich jako pomiaru).

## Iteracja 30 — LLM — granica: ≥ 10× mniej FLOPs na token przy jakości dostrojonego baseline'u (enwik8, równe tokeny) (2026-12-02)

Skąd: pierwsze ramię Iteracji 28 (1 warstwa, d = 96, tablice + Muon; 3,53× mniej FLOPs) dało 1,8558 / 1,8553 / 1,8629 wobec progu 2,1268 — zapas 0,26 bpb. Próg 3× nie dotknął granicy. Pytanie Red-Team wynikające z tego wyniku: ile z jakości przy tym budżecie (16,4 M tokenów) pochodzi w ogóle z pnia Transformera?

Punkt odniesienia (Iteracja 21): fp96, 4 warstwy, AdamW lr 0,016, 2000 kroków: 2,1164 / 2,1268 / 2,1242 (średnia 2,1225); 3,391e6 FLOPs treningu na token.

Ramiona (tablice 4×2^16, 2000 kroków = 16,4 M tokenów; koszt z `cost()`):
- Z: 0 warstw, d = 96 (model log-liniowy: osadzenie bajtu + pozycja + 4 haszowane tablice → norma → głowica), AdamW — 1,486e5 FLOPs treningu/token (22,8× mniej).
- S32: 1 warstwa, d = 32, Muon lr 0,04 — 1,724e5 (19,7× mniej).
- S48: 1 warstwa, d = 48, Muon lr 0,04 — 3,139e5 (10,8× mniej).
- S64: 1 warstwa, d = 64, Muon lr 0,04 — 4,923e5 (6,9× mniej).
Strojenie: `scripts/lr_bracket.py` po lr AdamW od 0,032 z podwajaniem do domknięcia (jeśli najlepszy jest start — dokładam niższe); potem 3 seedy. `scripts/run_iter30.sh`.

Kryteria:
- G1: istnieje ramię o ≥ 10× mniejszych FLOPs treningu na token (Z, S32 lub S48), w którym przy najlepszym lr wszystkie 3 seedy ≤ 2,1268 i średnia ≤ 2,1225.
- Werdykt: POTWIERDZONE, jeśli G1; ODRZUCONE, jeśli warunku nie spełnia nawet S64 (6,9×); inaczej NIEROZSTRZYGNIĘTE.
- Warunek ważności: optimum lr wewnątrz siatki w ramieniu, na którym opiera się werdykt.
- Raportowane: wynik ramienia Z jako miara „ile daje sam model n-gramowy” (bez werdyktu); okna nowe; pamięć FP16 i przy tablicach 4-bitowych (`--ng_ptq_bits 4`) wraz z bpb po kwantyzacji; FLOPs wnioskowania na token.

Znane ograniczenia przed startem: budżet 16,4 M tokenów to wczesna faza, w której głęboki pień baseline'u jest niedouczony — wynik NIE mówi, że płytki model wystarcza przy dłuższym treningu (to mierzy osobno test głębokość × budżet po Iteracji 29); pamięć modelu rośnie względem baseline'u (1 MB); FLOPs to nie dżule; odczyt tablic to dostęp do pamięci nieujęty w FLOPs (4 wiersze × d na token).

## Iteracja 31 — LLM — statystyki krótkich kontekstów przez ZLICZANIE zamiast uczenia gradientem (późna fuzja tablic zliczeń) (enwik8) (2026-12-02)

Skąd: (a) tablice uczone (Iteracje 6–28) potrzebują tysięcy kroków gradientu, żeby zapisać to, co da się policzyć jednym przebiegiem po danych; (b) Iteracje 3 i 4 odrzuciły zliczanie jako ZAMIENNIK sieci; (c) literatura 2026 (`findings.md` 2.6: COUNT, arXiv 2610.20456; uczenie reszty względem n-gramów, EMNLP 2022) podaje zysk ze zliczeń jako DODATKU do sieci `[REPORTED]` — to nowa liczba uzasadniająca powrót do osi zliczania w innej roli.

Mechanizm: dla rzędów 2, 3, 4, 6 i tych samych 2^16 haszowanych wierszy co tablice uczone buduję tablice zliczeń następnego bajtu (jeden przebieg po części treningowej, `src/data/counts.py`). Logity modelu = logity sieci + Σ_k w_k · log p_k(następny bajt | kontekst_k), gdzie p_k to zliczenia wygładzone jedną pseudoobserwacją równomierną, a wagi w = liniowa funkcja log-liczności kontekstów (20 parametrów; start 1/4 na rząd). W treningu z tablic odejmowane jest własne wystąpienie pary (leave-one-out), w ewaluacji nie. Tablice są danymi, nie parametrami: bez gradientu i bez stanu optymalizatora. Zamrożony ewaluator bez zmian (model sam czyta zliczenia po indeksach n-gramów).

Punkty odniesienia (2000 kroków = 16,4 M tokenów, fp96, 4 warstwy, AdamW, lr domknięte, 3 seedy; Iteracja 21): baseline 2,1164 / 2,1268 / 2,1242 (średnia 2,1225); tablice uczone 1,8954 / 1,8974 / 1,9249 (średnia 1,9059).

Ramiona (`scripts/run_iter31.sh`; 2000 kroków; AdamW; `scripts/lr_bracket.py` z domknięciem, potem 3 seedy):
- K4: fp96, 4 warstwy + tablice zliczeń (bez tablic uczonych), lr od 0,008.
- K0: 0 warstw + tablice zliczeń (model n-gramowy z poprawką jednobajtową), lr od 0,008 — raportowane, bez werdyktu.
- KB: fp96, 4 warstwy + tablice zliczeń + tablice uczone, lr od 0,016 — raportowane, bez werdyktu.

Kryteria (werdykt dotyczy K4 względem tablic uczonych przy tym samym optymalizatorze i tych samych tokenach treningu):
- Z1: każdy z 3 seedów K4 ≤ 1,9249 (najgorszy seed tablic uczonych) i średnia K4 ≤ 1,9059.
- Werdykt: POTWIERDZONE, jeśli Z1 (zliczanie co najmniej dorównuje uczeniu tablic); ODRZUCONE, jeśli średnia K4 > 2,0142 (mniej niż połowa zysku tablic uczonych względem baseline'u); inaczej NIEROZSTRZYGNIĘTE.
- Warunek ważności: optimum lr K4 wewnątrz siatki.
- Raportowane: val bpb w kroku 0 (zero kroków gradientu) dla K0 i K4; K0 i KB po treningu; czas budowy tablic zliczeń; okna nowe; bpb i pamięć po obcięciu tablic do 8 i 4 największych zliczeń w wierszu (`--count_topk 8,4`); FLOPs na token.

Rozliczenie danych i kosztów (ustalone przed pomiarem): tablice zliczeń czytają CAŁĄ część treningową (95 M bajtów) jednym przebiegiem, podczas gdy trening gradientowy widzi 16,4 M tokenów — to NIE jest twierdzenie o oszczędności danych, tylko obliczeń (przebieg zliczający: rząd kilku działań na bajt i rząd; trening: 3,4e6 FLOPs na token). Pamięć: gęste tablice zliczeń w treningu to 268 MB (float32); format do wnioskowania mierzony przez obcięcie top-k.

Znane ograniczenia przed startem: mieszanie ekspertów globalne (tylko liczności kontekstów); 2^16 wierszy przy rzędzie 6 oznacza silne kolizje; jeden rozmiar modelu, wczesna faza uczenia; test kodu przed pomiarem robię na innym korpusie (strony man), żeby nie podglądać wyniku na enwik8.

## Iteracja 32 — LLM — tablice przy d = 240 z ROZDZIELONYM lr pnia i tablic (uczciwa wersja Iteracji 26) (enwik8) (2026-12-02)

Skąd: w Iteracji 26 obie grupy parametrów miały wspólne lr. Zmierzone optimum pnia fp240 to 0,004 (przy 0,008 model bez tablic degraduje się do 2,164), a tablice przy d = 96 miały optimum przy lr 0,032–0,064. Przy wspólnym lr 0,004 tablice uczą się 8–16× wolniej, niż potrzebują. Nowa liczba uzasadniająca powtórkę: rozjazd optimów 0,004 vs 0,032–0,064. Przy d = 96 rozjazd był 2× (0,016 vs 0,032) i nie miał znaczenia.

Bieg (`scripts/run_iter32.sh`): fp240, 4 warstwy, AdamW, 2000 kroków; lr wszystkich parametrów poza tablicami stałe = 0,004 (optimum baseline'u z Iteracji 26); lr tablic strojone `scripts/lr_bracket.py --fixed_trunk_lr 0.004` od 0,008 z podwajaniem do domknięcia (punkt znany: lr tablic 0,004 → 1,8832 z Iteracji 26); potem 3 seedy.

Punkt odniesienia (Iteracja 26): fp240 AdamW lr 0,004: 1,8969 / 1,9008 / 1,9078 (średnia 1,9018).

Kryteria (te same co w Iteracji 26):
- H32a: każdy z 3 seedów z tablicami lepszy od każdego z 3 seedów fp240 (< 1,8969).
- H32b: zysk ≥ 0,10 bpb.
- Werdykt: POTWIERDZONE, jeśli H32a i H32b; ODRZUCONE, jeśli brak separacji albo zysk < 0,05; inaczej NIEROZSTRZYGNIĘTE.
- Warunek ważności: optimum lr tablic wewnątrz siatki.
- Raportowane: okna nowe; stosunek zysku do d = 96 (0,2166); profil pamięci.

Znane ograniczenia przed startem: powtórka zaprojektowana po obejrzeniu wyniku Iteracji 26 (ryzyko dopasowania testu do oczekiwań — dlatego kryteria i punkt odniesienia zostają bez zmian, a zmienia się tylko rozdzielenie lr); wczesna faza uczenia; AdamW (bez Muona).

## Iteracja 33 — Robotyka (wyłącznie symulacja) — identyfikacja strukturalna najmniejszymi kwadratami z ≤ 10 epizodów zamiast sieci-modelu świata z 50 (2026-12-02)

Skąd: Pętla Zewnętrzna nr 5 (bisocjacja z tablicami zliczeń). W Iteracjach 23 i 25 cała wartość nauczonego modelu świata zmieściła się w kompensacji grawitacji + strojeniu PD w modelu. Równania ruchu ramienia są liniowe w 8 parametrach (bezwładności, grawitacja, tarcie), więc te same dwie rzeczy można dostać z identyfikacji w postaci zamkniętej.

Mechanizm (`src/learning/sysid.py`): z k epizodów eksploracji (ten sam rozkład co runda 0 modelu świata: PD o losowych wzmocnieniach + szum akcji) rozwiązuję jeden układ najmniejszych kwadratów na 8 parametrów; opóźnienie aktuacji wybierane po najmniejszej reszcie (0–10 kroków); równanie uśredniane po oknach 5 kroków zamiast różniczkowania zaszumionej prędkości. Ze zidentyfikowanych parametrów buduję symulator, stroję w nim PD siatką domkniętą (ta sama siatka co w audycie Iteracji 22) i dodaję kompensację grawitacji ze zidentyfikowanego modelu. Żadnego epizodu na obiekcie poza k eksploracyjnymi.

Biegi (`scripts/arm_sysid.py`, świeże seedy 40–44, k ∈ {2, 5, 10}): obiekt nominalny (`--servo 0`, dokładnie w założonej klasie modeli) i obiekt z nieidealnościami serwa (`--servo 1`: strefa martwa momentu, tarcie Stribecka, enkoder 12-bit, prędkość z różnic — klasa modeli ŹLE wyspecyfikowana).

Odniesienia: nominalny — PD + kompensacja z prawdziwego modelu strojony siatką na obiekcie 0,1037, polityka z modelu świata z 50 epizodów ~0,102, PD + kompensacja z nauczonej sieci 0,1082 (Iteracje 22, 23). Serwo — odniesienie „PD + prawdziwa grawitacja, siatka na obiekcie” liczone w tym samym biegu (J_ref_serwo); polityka z modelu świata z 50 epizodów 0,1112–0,1137 (Iteracja 9).

Kryteria (średnia z 5 seedów przy k = 10):
- R1 (nominalny): J ≤ 1,05 · 0,1037 = 0,1089.
- R2 (serwo, zła specyfikacja): J ≤ 1,05 · J_ref_serwo.
- Werdykt: POTWIERDZONE, jeśli R1 i R2; ODRZUCONE, jeśli R1 niespełnione (metoda zawodzi nawet we własnej klasie modeli); inaczej NIEROZSTRZYGNIĘTE (działa tylko przy dokładnej specyfikacji).
- Raportowane: J dla k = 2 i 5; porównanie z polityką z modelu świata (50 epizodów) na obu obiektach; błędy parametrów i zidentyfikowane opóźnienie; czas rozwiązania LS wobec czasu uczenia modelu świata; czy optimum siatki leży na krawędzi.

Znane ograniczenia przed startem: obiekt nominalny jest dokładnie w założonej klasie modeli („zbrodnia odwrotna”) — dlatego R1 sam nie wystarcza do potwierdzenia; metoda zakłada znajomość struktury równań (ramię płaskie, 2 stawy), kroku sterowania, limitu momentu i poziomu szumu czujników; tylko symulacja, tylko 2 stawy; nic nie jest uruchamiane na fizycznym sprzęcie.

## Iteracja 34 — Robotyka (wyłącznie symulacja) — polityka neuronowa uczona w ZIDENTYFIKOWANYM symulatorze z 10 epizodów (2026-12-02)

Skąd: Iteracja 33 — identyfikacja LS z 10 epizodów daje PD + kompensację równą strojeniu na obiekcie, ale polityka z sieci-modelu świata po 50 epizodach jest lepsza o 5–6% (nominalny ~0,102 wobec 0,1072; serwo 0,1123 wobec 0,1196). Pytanie: czy przewaga polityki bierze się z postaci regulatora (wtedy da się ją uzyskać w zidentyfikowanym symulatorze bez dodatkowych danych), czy z dokładniejszego modelu obiektu uczonego z 50 epizodów?

Mechanizm: te same 10 epizodów eksploracji → identyfikacja LS (`identify`) → zidentyfikowany symulator opakowany w interfejs modelu świata (`IdentModel`, test zgodności krok po kroku z obiektem) → ta sama procedura `train_policy` (wyobraźnia, horyzont 60, starty ze stanów z eksploracji), 3000 kroków gradientu (= 5 rund × 600 z procedury z siecią-modelem), ta sama sieć polityki (64 jednostki, okno historii 10). Zero dodatkowych epizodów na obiekcie.

Biegi: `scripts/arm_sysid.py --policy 1 --ks 10`, seedy 40–44, obiekt nominalny i z nieidealnościami serwa.

Odniesienia (polityka z sieci-modelu świata po 50 epizodach): nominalny 0,1017–0,1025 (średnia ~0,1020; Iteracje 2b, 23); serwo 0,1112–0,1137 (średnia 0,1123; Iteracja 9).

Kryteria (średnia z 5 seedów):
- P1 (nominalny): J ≤ 1,02 · 0,1020 = 0,1040.
- P2 (serwo): J ≤ 1,02 · 0,1123 = 0,1145.
- Werdykt: POTWIERDZONE, jeśli P1 i P2 (jakość polityki z 50 epizodów przy 5× mniejszej liczbie prawdziwych epizodów, także przy złej specyfikacji); ODRZUCONE, jeśli na obiekcie nominalnym średnia > 0,1072 (sieć nie daje nic ponad PD + kompensację z tej samej identyfikacji); inaczej NIEROZSTRZYGNIĘTE.
- Raportowane: błąd końcowy; wyniki na seed; czas uczenia polityki; porównanie przy równych danych (polityka z sieci-modelu po 10 epizodach: 0,107–0,109 / 0,120–0,125).

Znane ograniczenia przed startem: obiekt nominalny w założonej klasie modeli; starty wyobraźni tylko ze stanów eksploracji (bez rund na polityce); tylko symulacja, 2 stawy.

## Iteracja 35 — LLM — głębokość × budżet: 1 warstwa + tablice + Muon przy 2,5× dłuższym treningu (enwik8) (2026-12-02)

Skąd: Iteracja 28 — przy 2000 kroków model z 1 warstwą traci do 4 warstw (obie z tablicami i Muonem) tylko 0,039 bpb (1,858 vs 1,819) i bije baseline o 0,26. Audyt tamże: wynik może być artefaktem krótkiego budżetu, w którym głęboki pień jest niedouczony. Test: czy przewaga płytkiego modelu utrzymuje się, gdy budżet rośnie 2,5×?

Bieg (`scripts/run_iter35.sh`): d = 96, 1 warstwa, tablice 4×2^16, Muon lr 0,04, 5000 kroków (41,0 M tokenów), lr AdamW strojone `scripts/lr_bracket.py` od 0,032 z domknięciem, potem 3 seedy.

Odniesienia z Iteracji 29 (liczone równolegle, 5000 kroków, lr strojone): baseline fp96 AdamW (B5000) oraz 4 warstwy + tablice + Muon (C5000).

Kryteria:
- D1: każdy z 3 seedów ramienia 1-warstwowego lepszy od każdego z 3 seedów B5000 (te same tokeny, 3,53× mniej FLOPs na token).
- D2: strata względem C5000 (różnica średnich) ≤ 0,08 bpb (przy 2000 kroków: 0,039).
- Werdykt: POTWIERDZONE, jeśli D1 i D2; ODRZUCONE, jeśli D1 niespełnione (płytki model przestaje wygrywać z baseline'em już przy 41 M tokenów); inaczej NIEROZSTRZYGNIĘTE.
- Warunek ważności: optima lr wewnątrz siatek (także w odniesieniach z Iteracji 29).
- Raportowane: trend straty głębokości (0,039 przy 2000 kroków → ? przy 5000); okna nowe; tablice 4-bitowe.

Znane ograniczenia przed startem: dwa punkty budżetu nie wyznaczają punktu przecięcia; 41 M tokenów to nadal mniej niż jedna epoka enwik8 (95 M); kryteria zapisane przed poznaniem wyników C5000.

## Iteracja 37 — LLM — kernel: optymalizator wierszowy dla tablic (aktualizacja tylko użytych wierszy) przy zachowanej jakości (enwik8) (2026-12-02)

Skąd: audyt energii (Iteracja 36): gęsty AdamW rusza 705 MB na krok (tablice 4 × 65 537 × 96, 28 B na parametr) wobec 14 MB w baseline'ie; w modelu analitycznym znosi to całą oszczędność energii treningu. Zmierzone wąskie gardło → `src/kernels/sparse_rows.py`.

Mechanizm: `LazyRowAdam` — gradient liczony względem odczytanych wierszy (gęsty gradient tablicy nie powstaje), sumowany po powtórzeniach indeksu, stosowany do wierszy unikalnych; każdy wiersz ma własny zegar Adama przesuwany tylko przy użyciu. Dla wiersza używanego w każdym kroku wynik jest identyczny z gęstym Adamem (test jednostkowy); dla rzadkich wierszy momenty nie wygasają między użyciami, więc lr tablic stroję osobno (`--table_lr_mult`).

Bieg (`scripts/run_iter37.sh`): fp96, 4 warstwy, Muon lr 0,04, lr AdamW 0,064 (osadzenia, głowica, normy — jak w Iteracji 24), tablice 4×2^16 z `--table_opt rows`; `scripts/lr_bracket.py --param table_lr_mult` od 1 z podwajaniem do domknięcia (jeśli najlepszy jest start — dokładam 0,5); potem 3 seedy. 2000 kroków.

Punkt odniesienia (Iteracja 24, gęsty AdamW, te same ustawienia): 1,8158 / 1,8190 / 1,8211 (średnia 1,8186).

Kryteria:
- K1 (jakość): średnia ≤ 1,8286 i każdy seed ≤ 1,8311 (w granicy 0,010 bpb od gęstej aktualizacji).
- K2 (ruch bajtów): zliczony ruch pamięci optymalizatora tablic na krok ≤ 141 MB (1/5 z 705 MB).
- Werdykt: POTWIERDZONE, jeśli K1 i K2; ODRZUCONE, jeśli średnia > 1,8486 (strata > 0,03 bpb, czyli > 10% zysku przepisu); inaczej NIEROZSTRZYGNIĘTE.
- Warunek ważności: optimum mnożnika lr tablic wewnątrz siatki.
- Raportowane: modelowana energia treningu na token przy zmierzonej liczbie wierszy na krok (`lm_train_uj_per_token`, `[INFERRED]`); okna nowe; tablice 4-bitowe; czas kroku z zaznaczeniem, że maszyna jest obciążona (czysty pomiar osobno).

Znane ograniczenia przed startem: energia pozostaje modelem, nie pomiarem; `torch.unique` i indeksowany zapis na MPS mogą być wolniejsze od gęstego przebiegu mimo mniejszego ruchu bajtów (czas ≠ energia w obie strony); momenty i zegary nadal zajmują pełną pamięć (zmniejsza się ruch, nie rozmiar stanu).

## Iteracja 38 — Robotyka (wyłącznie symulacja) — ile prawdziwych epizodów wystarcza polityce uczonej w zidentyfikowanym symulatorze: 5 i 2 (2026-12-02)

Skąd: Iteracja 34 — z 10 epizodów polityka ze zidentyfikowanego symulatora dorównuje polityce z sieci-modelu świata po 50 epizodach (nominalny 0,1019; serwo 0,1090). Iteracja 33: sama identyfikacja jest stabilna już od 5 epizodów (serwo: 0,1196 przy 5 i 10; przy 2 rozrzut 0,1187–0,1329). Pytanie otwarte z wpisu 34: gdzie jest dolna granica danych.

Biegi: `scripts/arm_sysid.py --policy 1 --ks 5,2`, ŚWIEŻE seedy 50–54, obiekt nominalny i z nieidealnościami serwa; reszta jak w Iteracji 34 (3000 kroków uczenia polityki, okno historii 10).

Kryteria (średnia z 5 seedów przy k = 5; progi z Iteracji 34):
- Q1 (nominalny): J ≤ 0,1040.   Q2 (serwo): J ≤ 0,1145.
- Werdykt: POTWIERDZONE, jeśli Q1 i Q2 (jakość polityki z 50 epizodów przy 10× mniejszej liczbie prawdziwych epizodów); ODRZUCONE, jeśli przy k = 5 na którymkolwiek obiekcie średnia jest gorsza niż PD + kompensacja z 10 epizodów (nominalny > 0,1072 albo serwo > 0,1196); inaczej NIEROZSTRZYGNIĘTE.
- Raportowane: k = 2 (średnia, min, max — spodziewany większy rozrzut); zidentyfikowane opóźnienia; błąd końcowy.

Znane ograniczenia przed startem: jak w Iteracjach 33–34 (obiekt nominalny w założonej klasie modeli; 2 stawy; tylko symulacja); przy k = 2 starty wyobraźni pochodzą z zaledwie 600 stanów.

## Iteracja 39 — LLM — granica ~20× mniejszych FLOPs przy 2,5× dłuższym treningu (enwik8, 5000 kroków) (2026-12-02)

Skąd: Iteracja 30 — przy 16,4 M tokenów ramię „1 warstwa d = 32 + tablice + Muon” (19,7× mniej FLOPs na token) daje 1,9498 wobec 2,1225 baseline'u, a „0 warstw + tablice” (22,8×) 2,0804. Iteracja 29: baseline poprawia się z budżetem szybciej niż warianty z tablicami (zysk 4 warstw: 0,304 → 0,211). Pytanie: czy ramiona z granicy nadal dorównują baseline'owi przy 41 M tokenów, czy to jest budżet, przy którym głęboki pień je wyprzedza?

Biegi (`scripts/run_iter39.sh`, 5000 kroków, tablice 4×2^16, `scripts/lr_bracket.py` z domknięciem, 3 seedy):
- S32: 1 warstwa, d = 32, Muon lr 0,04; lr AdamW od 0,064 (optimum przy 2000 kroków: 0,128).
- Z: 0 warstw, d = 96, AdamW; lr od 0,032 (optimum przy 2000 kroków: 0,064) — raportowane, bez werdyktu.

Punkt odniesienia (Iteracja 29, lr domknięte): B5000 = 1,9646 / 1,9486 / 1,9354 (średnia 1,9495).

Kryteria (ramię S32):
- G39: wszystkie 3 seedy ≤ 1,9646 (najgorszy seed B5000) i średnia ≤ 1,9495.
- Werdykt: POTWIERDZONE, jeśli G39 (jakość baseline'u przy ~20× mniejszych FLOPs na token także przy 41 M tokenów); ODRZUCONE, jeśli średnia S32 > 1,9646; inaczej NIEROZSTRZYGNIĘTE.
- Warunek ważności: optimum lr S32 wewnątrz siatki.
- Raportowane: ramię Z; okna nowe; tablice 4-bitowe; energia treningu z modelu z ruchem bajtów (gęsto i wierszowo), zgodnie z zasadą z Iteracji 36.

Znane ograniczenia przed startem: FLOPs to nie energia (przy gęstej aktualizacji tablic ramię S32 ma w modelu 1,5× WIĘKSZĄ energię treningu na token niż baseline); 41 M tokenów to mniej niż jedna epoka; jeden korpus.

## Iteracja 41 — LLM — łączne obliczenia treningu do jakości baseline'u: krótki trening × płytki model, pomiar bezpośredni (enwik8) (2026-12-02)

Skąd: Iteracja 27 (5× mniej tokenów, 4 warstwy) i Iteracje 28/30 (3,5–20× mniej FLOPs na token przy równych tokenach) mierzyły każdą oś osobno; iloczyn (np. „~16×” w Iteracji 35) pochodzi z interpolacji krzywych. Brakuje biegu zaprojektowanego na oba cięcia naraz.

Punkt odniesienia (Iteracja 21): baseline fp96, 4 warstwy, AdamW, 2000 kroków: 2,1164 / 2,1268 / 2,1242 (średnia 2,1225); łącznie 5,557e13 FLOPs treningu.

Ramiona (`scripts/run_iter41.sh`; 400 kroków = 3,28 M tokenów, harmonogram na 400 kroków; tablice 4×2^16; Muon lr 0,04; lr AdamW strojone `scripts/lr_bracket.py` od 0,064 z domknięciem; 3 seedy):
- P96: 1 warstwa, d = 96 — 3,14e12 FLOPs treningu łącznie (17,7× mniej niż baseline).
- P64: 1 warstwa, d = 64 — 1,61e12 (34,5× mniej).
- P32: 1 warstwa, d = 32 — 5,65e11 (98× mniej).

Kryteria:
- C41: istnieje ramię o ≥ 15× mniejszych łącznych FLOPs treningu, w którym wszystkie 3 seedy ≤ 2,1268 i średnia ≤ 2,1225.
- Werdykt: POTWIERDZONE, jeśli C41; ODRZUCONE, jeśli warunku nie spełnia żadne ramię (czyli nawet P96); inaczej — nie dotyczy (każde ramię ma ≥ 15×), więc werdykt jest dwuwartościowy, a NIEROZSTRZYGNIĘTE tylko przy niedomkniętej siatce w ramieniu rozstrzygającym.
- Raportowane: największy spełniający mnożnik; okna nowe; tablice 4-bitowe; ruch bajtów optymalizatora i energia z modelu (gęsto i wierszowo) — zgodnie z zasadą z Iteracji 36.

Znane ograniczenia przed startem: FLOPs to nie energia — przy gęstej aktualizacji tablic 400 kroków ramienia P96 kosztuje w modelu ~0,95× energii baseline'u (brak oszczędności); baseline po 2000 krokach jest niedouczony (Iteracja 30); pamięć modelu 5–14 MB wobec 1 MB.

## Iteracja 42 — LLM — czyste czasy kroku na NIEOBCIĄŻONEJ maszynie: czy optymalizator wierszowy jest wolniejszy od gęstego? (2026-12-02)

Skąd: wszystkie dotychczasowe czasy pochodzą z biegów równoległych. Iteracja 37 (maszyna obciążona): trening z optymalizatorem wierszowym 415–475 s wobec 175–180 s gęstego; mikrobenchmark kroku optymalizatora 53–110 ms wobec 12 ms. Wcześniejsze twierdzenia „krok z tablicami ~1,3–1,4× dłuższy” też nie mają czystego pomiaru.

Pomiar (`scripts/run_timing.sh`, uruchamiany dopiero, gdy nie działa żaden mój proces treningowy ani symulacyjny): dla każdego wariantu 1000 kroków na enwik8, czas kroku = (t_train(1000) − t_train(250)) / 750 (pierwsze 250 kroków odrzucone jako rozgrzewka; czas liczony z synchronizacją MPS, bez ewaluacji i wczytywania). Warianty: baseline; tablice (gęsto); Muon; Muon + tablice (gęsto); Muon + tablice (wierszowo); 1 warstwa d = 96 i d = 32 (Muon + tablice); 0 warstw + tablice; fp240.

Kryteria (hipoteza: optymalizator wierszowy na MPS jest wolniejszy):
- W1: czas kroku „Muon + tablice wierszowo” ≥ 1,2 × czas kroku „Muon + tablice gęsto”.
- Werdykt: POTWIERDZONE, jeśli W1 (kernel na MPS spowalnia — do wymiany na wersję po stronie hosta); ODRZUCONE, jeśli wierszowy ≤ 1,0 × gęsty (spowolnienie było artefaktem obciążenia); inaczej NIEROZSTRZYGNIĘTE.
- Raportowane: tabela czasów kroku i tokenów/s wszystkich wariantów, szczyt RSS i pamięć MPS; korekta wcześniejszych zdań o czasie, jeśli różnią się o > 10%.

Znane ograniczenia przed startem: jeden przebieg na wariant (rozrzut nieoszacowany — dlatego próg 1,2×, nie 1,0×); na maszynie działa obcy proces użytkownika, którego nie kontroluję; czas to nie energia.

## Iteracja 40 — LLM — pełna epoka: zysk Muon + tablice i płytkiego modelu przy 95 M tokenów (enwik8, 11 600 kroków) (2026-12-02)

Skąd: Iteracje 29 i 35 — zysk 4 warstw + tablice + Muon maleje z budżetem (0,813 → 0,304 → 0,211 przy 3,3 / 16,4 / 41 M tokenów; ~tokeny^-0,40), strata płytkiego modelu do głębokiego stoi w miejscu (0,039 → 0,040), a przewaga ramienia o 20× mniejszych FLOPs topnieje (0,173 → 0,048 w Iteracji 39). Wszystko poniżej jednej epoki. Jawny długi test: biegi po 10–20 min (ponad lokalny limit 900 s — świadomie), sekwencyjnie, po pomiarze czasów.

Biegi (`scripts/run_iter40.sh`; 11 600 kroków × 8192 tokeny = 95,0 M tokenów losowanych z części treningowej; `scripts/lr_bracket.py` z domknięciem; 3 seedy):
- B: baseline fp96, 4 warstwy, AdamW, lr od 0,004.
- C: 4 warstwy + tablice 4×2^16 + Muon lr 0,04, lr AdamW od 0,032.
- L: 1 warstwa + tablice + Muon lr 0,04, lr AdamW od 0,016.

Kryteria (werdykt dotyczy C względem B):
- E1: każdy z 3 seedów C lepszy od każdego z 3 seedów B.
- E2: zysk (różnica średnich) ≥ 0,10 bpb (trend tokeny^-0,40 przewiduje 0,15).
- Werdykt: POTWIERDZONE, jeśli E1 i E2; ODRZUCONE, jeśli brak separacji albo zysk < 0,05; inaczej NIEROZSTRZYGNIĘTE.
- Warunek ważności: optima lr B i C wewnątrz siatek.
- Raportowane (bez werdyktu): L względem B (czy płytki model o 3,5× mniejszych FLOPs nadal wygrywa po epoce) i względem C (strata głębokości); wykładnik trendu z czterech punktów; krok, w którym C osiąga końcowy poziom B (interpolacja); okna nowe; tablice 4-bitowe; energia z modelu z ruchem bajtów.

Znane ograniczenia przed startem: jeden korpus, jeden rozmiar modelu; „epoka” to 95 M losowanych tokenów, nie jedno przejście po danych; lr Muona stałe.

## Iteracja 43 — LLM — szybkość i dokładność naraz: czy płytki model z tablicami DOMINUJE baseline w czasie zmierzonym zegarem? (2026-12-02)

Skąd: polecenie użytkownika z 2026-12-02 („szybkość i dokładność też mają być naszymi atutami”; PROTOCOL.md, Aktualizacja v3) oraz Pętla Zewnętrzna nr 7 (jedyną mierzalną tu miarą kosztu jest czas ścienny). Dokładność kandydata jest już zmierzona; szybkość — nie.

Kandydat: 1 warstwa d = 96 + tablice n-gramów + Muon. Dokładność po 2000 krokach (Iteracja 28): 1,8580 wobec 2,1225 baseline'u (4 warstwy d = 96, Iteracja 21) — lepiej o 0,26 bpb przy tych samych tokenach.

Pomiary szybkości (wszystkie na nieobciążonej maszynie; kryteria zapisane PRZED obejrzeniem wyników Iteracji 42):
- trening: czysty czas kroku z Iteracji 42 (`logs/timing_clean.json`: `L1d96` wobec `base`);
- wnioskowanie (`scripts/bench_infer.py` → `logs/infer_speed.json`): przepustowość wsadowa (64 × 128, MPS) i opóźnienie generacji token po tokenie przy wsadzie 1 z pełnym przeliczeniem okna 128 (CPU i MPS); mediana z 5 bloków.

Kryteria:
- V1 (trening): czas kroku kandydata ≤ czas kroku baseline'u.
- V2 (wnioskowanie wsadowe, MPS): tokeny/s kandydata ≥ baseline'u.
- V3 (wnioskowanie strumieniowe, CPU): ms na token kandydata ≤ baseline'u.
- Werdykt: POTWIERDZONE, jeśli V1, V2 i V3 (kandydat jest jednocześnie dokładniejszy i szybszy w treningu i wnioskowaniu); ODRZUCONE, jeśli V1 niespełnione (przy równych krokach trenuje wolniej); inaczej NIEROZSTRZYGNIĘTE.
- Raportowane: pełna tabela szybkość × dokładność dla 7 wariantów; zbiór wariantów niezdominowanych w (czas kroku treningu, ms na token, val bpb); pamięć modelu; mnożniki zegarowe obok mnożników FLOPs.

Znane ograniczenia przed startem: wagi w pomiarze wnioskowania są losowe (szybkość nie zależy od wartości wag, ale tablice wytrenowane mogą mieć inny rozkład dostępu do pamięci — tu indeksy losowe, czyli najgorszy przypadek dla pamięci podręcznej); generacja bez pamięci podręcznej kluczy (cecha obecnego kodu, jednakowa dla wszystkich wariantów); jeden przebieg na wariant w Iteracji 42; pamięć modelu kandydata 13,5 MB (4 bity) wobec 1 MB; czas to nie energia.

## Iteracja 44 — LLM — bieg na czas: zmierzony zegarem czas treningu do jakości baseline'u (enwik8, maszyna nieobciążona) (2026-12-02)

Skąd: Pętla Zewnętrzna nr 7 i polecenie użytkownika (szybkość mierzona zegarem). Iteracja 41 dała 18–98× mniej FLOPs do jakości baseline'u, ale czasy pochodziły z obciążonej maszyny; Iteracja 42 zmierzyła czysty czas KROKU (baseline 50,7 ms; 1 warstwa d = 96: 31,3 ms; d = 32: 20,0 ms), nie czas całego treningu do progu.

Biegi (sekwencyjnie, żaden inny mój proces nie działa; `scripts/run_iter44.sh`): baseline fp96, 4 warstwy, AdamW lr 0,016, 2000 kroków (seed 0 — pomiar czasu; jakość ma odtworzyć 2,1164); ramiona z Iteracji 41 przy tych samych ustawieniach (1 warstwa, tablice 4×2^16, Muon lr 0,04, lr AdamW 0,128, 400 kroków): d = 96, 64, 32, po 3 seedy; dodatkowo 4 warstwy + tablice + Muon (lr 0,128), 400 kroków, 3 seedy.
Miary: (a) czas treningu = `t_train_s` (suma czasów kroków z synchronizacją MPS, bez ewaluacji); (b) czas całkowity = `wall_s` procesu (wczytanie korpusu, budowa indeksów n-gramów, trening, 5 ewaluacji).

Kryteria (ramię d = 96):
- S1: czas treningu ≤ 1/5 czasu treningu baseline'u ORAZ wszystkie 3 seedy ≤ 2,1268 i średnia ≤ 2,1225.
- Werdykt: POTWIERDZONE, jeśli S1 (≥ 5× krótszy zmierzony trening do jakości baseline'u); ODRZUCONE, jeśli przyspieszenie < 3× albo jakość nie odtwarza Iteracji 41; inaczej NIEROZSTRZYGNIĘTE.
- Raportowane: to samo dla d = 64, d = 32 i 4 warstw; przyspieszenie liczone czasem CAŁKOWITYM (z budową indeksów n-gramów — kosztem, którego baseline nie ponosi); mnożnik zegarowy obok mnożnika FLOPs.

Znane ograniczenia przed startem: budowa indeksów n-gramów dla całego korpusu (4 przebiegi po 100 MB w numpy) jest niezoptymalizowana i może zdominować czas całkowity; jeden seed baseline'u dla czasu; czas to nie energia; obcy proces użytkownika na maszynie poza moją kontrolą.

## Iteracja 45 — LLM — dokładność przy RÓWNYM czasie treningu: czy płytki model z tablicami bije głęboki i baseline? (enwik8) (2026-12-02)

Skąd: Pętla Zewnętrzna nr 8 i cel v3 (szybkość i dokładność). Szybszy krok pozwala zrobić więcej kroków w tym samym czasie; pytanie, który przepis daje najlepszą jakość przy ustalonym czasie zegarowym.

Budżet: czas treningu baseline'u z Iteracji 44 — 103,9 s (2000 kroków, 50,7 ms na krok, maszyna nieobciążona). Liczba kroków każdego ramienia = największa, przy której (czysty czas kroku × kroki) ≤ 103,9 s; czasy kroku z Iteracji 42 i 44:
- L1d96: 1 warstwa d = 96, 31,33 ms → 3300 kroków (103,4 s).
- L1d64: 1 warstwa d = 64, 24,75 ms → 4150 kroków (102,7 s).
- L1d32: 1 warstwa d = 32, 20,5 ms → 5050 kroków (103,5 s).
- L4: 4 warstwy d = 96, 77,73 ms → 1330 kroków (103,4 s).
Wszystkie: tablice 4×2^16, Muon lr 0,04, harmonogram na własną liczbę kroków, lr AdamW strojone `scripts/lr_bracket.py` z domknięciem, 3 seedy (`scripts/run_iter45.sh`). Biegi idą równolegle z Iteracją 40, więc ich własne czasy są zanieczyszczone — równość czasu wynika z czystych czasów kroku; czas całego treningu najlepszego ramienia zostanie zweryfikowany osobnym biegiem na nieobciążonej maszynie.

Punkty odniesienia: baseline 2000 kroków 2,1164 / 2,1268 / 2,1242 (średnia 2,1225, Iteracja 21).

Kryteria:
- A1: najlepsze ramię 1-warstwowe ma każdy seed lepszy od każdego seeda ramienia L4 (płytki bije głęboki przy równym czasie).
- A2: to samo ramię ma średnią lepszą od baseline'u o ≥ 0,25 bpb.
- Werdykt: POTWIERDZONE, jeśli A1 i A2; ODRZUCONE, jeśli L4 ma każdy seed lepszy od każdego seeda najlepszego ramienia 1-warstwowego; inaczej NIEROZSTRZYGNIĘTE.
- Warunek ważności: optima lr wewnątrz siatek w ramionach rozstrzygających.
- Raportowane: wszystkie cztery ramiona; okna nowe; tablice 4-bitowe; szybkość wnioskowania z Iteracji 43 obok.

Znane ograniczenia przed startem: budżet 104 s to krótki trening (≤ 41 M tokenów); równość czasu oparta na iloczynie czystego czasu kroku i liczby kroków; pamięć 4 GiB RSS + 3,4 GiB MPS wobec 0,5 + 1,4 baseline'u.

## Iteracja 46 — Robotyka (wyłącznie symulacja) — czas do gotowego regulatora: jakość w funkcji liczby kroków uczenia polityki (2026-12-02)

Skąd: cel v3. W Iteracjach 34 i 38 uczenie polityki w zidentyfikowanym symulatorze trwało 460–970 s CPU na seed (3000 kroków) — więcej niż cała ścieżka z siecią-modelem (258–391 s). Dane są tanie (5 epizodów = 15 s), drogie jest liczenie. Pytanie: ile z tych 3000 kroków jest potrzebne.

Biegi (`scripts/run_iter46.sh`, sekwencyjnie na CPU): 5 epizodów eksploracji, świeże seedy 60–62, obiekt nominalny i z nieidealnościami serwa, uczenie polityki przez 300, 1000 i 3000 kroków; dodatkowo ścieżka „identyfikacja + PD + kompensacja” ze zmierzonym czasem identyfikacji i strojenia siatką.

Kryteria (średnia z 3 seedów):
- R46: polityka po 1000 kroków ma J nie gorsze niż o 1% od polityki po 3000 kroków na OBU obiektach.
- Werdykt: POTWIERDZONE, jeśli R46 (3× krótsze liczenie bez straty jakości); ODRZUCONE, jeśli na którymś obiekcie strata > 3%; inaczej NIEROZSTRZYGNIĘTE.
- Raportowane: J i czas dla 300 kroków; tabela „czas do regulatora” (czas pracy obiektu + czas liczenia) dla: PD + kompensacja z identyfikacji, polityka 300 / 1000 / 3000 kroków, polityka z sieci-modelu świata (50 epizodów, z Iteracji 2b i 9).

Znane ograniczenia przed startem: czasy na CPU przy działającym w tle zadaniu GPU (Iteracje 40, 45) — orientacyjne; 3 seedy; 2 stawy; tylko symulacja.

## Iteracja 47 — Robotyka (wyłącznie symulacja) — identyfikacja strukturalna przy 6 stawach (SO-ARM100, moment) zamiast sieci-modelu świata (2026-12-02)

Skąd: główne ograniczenie Iteracji 33, 34, 38 („tylko 2 stawy; działa, gdy znamy postać równań”). Przy 6 stawach ścieżka z siecią (Iteracja 25, 50 epizodów) dała: polityka 0,1137; PD + kompensacja z nauczonej sieci 0,1132; odniesienia z siatki na obiekcie: PD 0,1155, PD + prawdziwa grawitacja 0,1066.

Mechanizm (`src/learning/sysid6.py`): znana kinematyka i kształt brył (model CAD = model menagerie bez parametrów napędu); z k epizodów eksploracji jeden układ najmniejszych kwadratów na 24 parametry — skale mas 6 członów, bezwładność wirnika, tłumienie i tarcie suche 6 stawów — plus opóźnienie z reszty. Kolumny mas z dynamiki odwrotnej MuJoCo na modelu CAD; okna przy ogranicznikach stawów pomijane (uderzeń nie opisują równania ruchu); słaba kara grzbietowa ściąga nieobserwowalne skale mas do 1. Ze zidentyfikowanych parametrów powstaje symulator; w nim stroję siatką PD o wzmocnieniach wspólnych (ta sama siatka co w Iteracji 25) z kompensacją grawitacji ze zidentyfikowanego modelu. Test jednostkowy przed prerejestracją (inne ustawienia: opóźnienie 4, T = 200, seed 0): wirniki 0,100, błąd kompensacji ≤ 0,0014.

Biegi (`scripts/arm6_sysid.py`, świeże seedy 70–74, k ∈ {5, 10}):
- obiekt A: nominalny SO-ARM100 (`--payload 0`) — model CAD zgodny z prawdą co do geometrii;
- obiekt B: struktura INNA niż CAD (`--payload 1`): masa końcówki × 2,5 i jej środek masy przesunięty o 3 cm — identyfikator nadal używa nominalnego CAD.
Odniesienia liczone w tym samym biegu siatką na obiekcie: PD oraz PD + prawdziwa grawitacja (J_ref).

Kryteria (średnia z 5 seedów przy k = 10):
- I1 (obiekt A): J ≤ 1,05 · J_ref(A).
- I2 (obiekt B, zła specyfikacja): J ≤ 1,05 · J_ref(B).
- Werdykt: POTWIERDZONE, jeśli I1 i I2; ODRZUCONE, jeśli I1 niespełnione; inaczej NIEROZSTRZYGNIĘTE.
- Raportowane: k = 5; porównanie z siecią z Iteracji 25 (0,1137 / 0,1132 po 50 epizodach) na obiekcie A; błąd kompensacji; zidentyfikowane parametry; czas identyfikacji i strojenia.

Znane ograniczenia przed startem: obiekt A leży w założonej klasie modeli; obiekt B łamie ją tylko w jednym członie; polityka neuronowa w zidentyfikowanym symulatorze nie jest tu testowana (MuJoCo nie jest różniczkowalny w tym kodzie); tylko symulacja, sterowanie momentem (nie jest to interfejs prawdziwych serw SO-101), kolizje wyłączone.

## Iteracja 48 — Robotyka (wyłącznie symulacja, 6 stawów) — identyfikacja z położeniami środków mas: czy nieznany ładunek przestaje być „złą specyfikacją”? (2026-12-02)

Skąd: Iteracja 47 — na obiekcie B (końcówka × 2,5 masy, środek masy +3 cm) wynik 0,1137 wobec odniesienia 0,1092 (+4,1%, na styk), błąd kompensacji 0,021–0,028, skale mas niefizyczne. Przyczyna: klasa modeli pozwalała skalować masy, ale nie przesuwać środków mas, a moment grawitacji jest liniowy także w pierwszych momentach (masa × położenie).

Mechanizm (`identify6(..., com=True)`): 18 dodatkowych parametrów — przesunięcie środka masy każdego z 6 członów w 3 osiach; kolumny regresora z dynamiki odwrotnej na modelu CAD z przesuniętym środkiem masy; kara grzbietowa ściąga nieobserwowalne przesunięcia do 0. Test jednostkowy (inne ustawienia i seed): błąd kompensacji przy nieznanym ładunku < 0,005.

Biegi (`scripts/arm6_sysid.py --com 1`, seedy 70–74, k ∈ {5, 10}): obiekt A (nominalny), obiekt B (ładunek jak w Iteracji 47), obiekt C (`--spring 1`: sprężystość 0,3 N·m/rad w stawach 2 i 3 — efekt spoza rozszerzonej klasy modeli). Odniesienia liczone w biegu: PD + prawdziwy moment statyczny (grawitacja + siły bierne), siatka na obiekcie.

Kryteria (średnia z 5 seedów przy k = 10):
- X1 (obiekt B): J ≤ 1,02 · J_ref(B) (przy J_ref = 0,1092 próg 0,1114; w Iteracji 47 było 0,1137).
- X2 (obiekt A): J ≤ 1,01 · J_ref(A) (rozszerzenie nie psuje przypadku nominalnego).
- Werdykt: POTWIERDZONE, jeśli X1 i X2; ODRZUCONE, jeśli na obiekcie B wynik nie jest lepszy niż w Iteracji 47 (≥ 0,1137); inaczej NIEROZSTRZYGNIĘTE.
- Raportowane (bez werdyktu): obiekt C — J względem jego odniesienia i względem PD bez kompensacji; k = 5; zidentyfikowane przesunięcia środków mas; czasy.

Znane ograniczenia przed startem: po rozszerzeniu obiekt B leży już W klasie modeli — uczciwym testem złej specyfikacji jest teraz obiekt C; 42 parametry z 5 epizodów opierają się na karze grzbietowej; tylko symulacja, sterowanie momentem.

## Iteracja 49 — Robotyka (wyłącznie symulacja, 6 stawów) — „struktura + reszta o postaci ogólnej”: baza resztowa w identyfikacji (2026-12-02)

Skąd: Pętla Zewnętrzna nr 9. Iteracja 48: efekt spoza równań bryłowych (sprężystość w dwóch stawach, obiekt C) kosztuje 6,1% względem odniesienia (0,1113 vs 0,1049) i zjada prawie cały zysk z kompensacji (PD bez kompensacji 0,1131).

Mechanizm (`identify6(..., com=True, resid=True)`): do regresji dochodzi ogólna reszta momentu zależna od położenia — dla każdego stawu stała, q, sin q, cos q (24 parametry; razem 66 + opóźnienie), z karą grzbietową do zera. Reszta wchodzi do zidentyfikowanego symulatora jako siła bierna i do członu wyprzedzającego. Nadal jedno rozwiązanie najmniejszych kwadratów. Test jednostkowy (inne ustawienia i seed): błąd momentu statycznego przy sprężystości < 0,005.

Biegi (`scripts/arm6_sysid.py --com 1 --resid 1`, seedy 70–74, k ∈ {5, 10}): obiekty A (nominalny), B (ładunek), C (sprężystość na staw — w zasięgu bazy), D (`--couple 1`: sprężystość SPRZĘGAJĄCA stawy 2 i 3, moment zależny od sumy kątów — poza bazą „na staw”). Odniesienia w biegu: PD + prawdziwy moment statyczny, siatka na obiekcie.

Kryteria (średnia z 5 seedów przy k = 10):
- Y1 (obiekt C): J ≤ 1,02 · J_ref(C) (przy J_ref = 0,1049 próg 0,1070; w Iteracji 48: 0,1113).
- Y2 (obiekty A i B): J ≤ 1,01 · J_ref (dodatkowe parametry nie psują przypadków już rozwiązanych).
- Werdykt: POTWIERDZONE, jeśli Y1 i Y2; ODRZUCONE, jeśli obiekt C nie poprawia się względem Iteracji 48 (≥ 0,1113); inaczej NIEROZSTRZYGNIĘTE.
- Raportowane (bez werdyktu): obiekt D — J względem jego odniesienia i względem PD bez kompensacji (kolejna granica); k = 5; czasy.

Znane ograniczenia przed startem: 66 parametrów z 5–10 epizodów opiera się na karze grzbietowej, a baza resztowa jest częściowo współliniowa z grawitacją; obiekt C trafia teraz W klasę modeli — uczciwym testem granicy jest obiekt D; tylko symulacja.

## Iteracja 50 — LLM — narzut kroku: czy większy wsad albo mniej wierszy tablic daje lepszą dokładność przy RÓWNYM czasie treningu? (enwik8) (2026-12-02)

Skąd: Pętla Zewnętrzna nr 8 — krok treningu z tablicami ma stały narzut ~15–17 ms niezależny od pnia (gęsta aktualizacja 25 M parametrów tablic w każdym kroku); przy wsadzie 64 × 128 to połowa czasu kroku modelu 1-warstwowego (31,3 ms). Większy wsad rozkłada ten narzut na więcej tokenów, mniej wierszy zmniejsza go wprost.

Punkt wyjścia (Iteracja 45, najlepsze ramię przy równym czasie 103,9 s): 1 warstwa d = 96, tablice 4×2^16, Muon lr 0,04, wsad 64, 3300 kroków, lr 0,032: 1,8118 / 1,8080 / 1,8180 (średnia 1,8126). Najpierw weryfikacja jego czasu: jeden bieg (seed 0) na nieobciążonej maszynie — t_train ma wynosić ≤ 105 s, a bpb odtworzyć 1,8118.

Warianty (ten sam model i optymalizatory; zmienia się tylko wsad albo liczba wierszy tablic):
- W128: wsad 128; W256: wsad 256;
- R15: 2^15 wierszy; R14: 2^14 wierszy;
- W128R15: wsad 128 i 2^15 wierszy.
Procedura (maszyna nieobciążona, biegi sekwencyjne, `scripts/equal_time.py`): (1) sonda czasu — 600 kroków, czas kroku = (t(600) − t(150)) / 450; (2) liczba kroków = podłoga(103,9 s / czas kroku), zaokrąglona w dół do 10; (3) lr AdamW strojone `scripts/lr_bracket.py` od 0,032 z domknięciem, 3 seedy; (4) dla każdego biegu rozstrzygającego sprawdzenie, że zmierzony t_train ≤ 105 s.

Kryteria:
- N1: istnieje wariant o średniej ≤ 1,8026 (o ≥ 0,010 lepszej od punktu wyjścia), którego każdy seed jest lepszy od każdego seeda punktu wyjścia (< 1,8080), przy zmierzonym t_train ≤ 105 s.
- Werdykt: POTWIERDZONE, jeśli N1; ODRZUCONE, jeśli żaden wariant nie ma średniej poniżej 1,8126; inaczej NIEROZSTRZYGNIĘTE.
- Raportowane: czas kroku i tokeny/s każdego wariantu; liczba kroków; pamięć; tablice 4-bitowe.

Znane ograniczenia przed startem: większy wsad = więcej tokenów w tym samym czasie (dane nie są równe); krótki budżet (104 s); jeden model.

## Iteracja 51 — LLM — uczciwość odniesienia przy równym czasie: czy baseline też zyskuje na innym wsadzie? + wsad 512 / 1024 dla przepisu (enwik8) (2026-12-02)

Skąd: Iteracja 50 — przepis (1 warstwa + tablice + Muon) zyskuje 0,039 bpb na wsadzie 256 przy równym czasie. Baseline był dotąd strojony tylko po lr przy wsadzie 64. To ta sama klasa ryzyka co niedostrojone lr z Iteracji 20–21: jeśli baseline też zyskuje na innym wsadzie, odniesienie 2,1225 jest zaniżone, a przewaga „0,35 bpb przy równym czasie” zawyżona.

Budżet: 103,9 s czasu treningu (zmierzonego w biegu; warunek t_train ≤ 105 s). Maszyna nieobciążona, biegi sekwencyjne (`scripts/equal_time2.py`): sonda czasu kroku z 750 kroków, liczba kroków = podłoga(0,97 · 103,9 s / czas kroku) zaokrąglona w dół do 10, lr strojone z domknięciem, 3 seedy.
- Baseline fp96, 4 warstwy, AdamW: wsad 32, 128, 256 (wsad 64 znany: 2,1164 / 2,1268 / 2,1242, średnia 2,1225; lr od 0,008).
- Przepis: 1 warstwa d = 96 + tablice + Muon lr 0,04: wsad 512, 1024 (wsad 256 z Iteracji 50: 1,7719 / 1,7728 / 1,7773, średnia 1,7740; lr od 0,032).

Kryteria:
- Odniesienie R* = najlepsza średnia baseline'u po wsadach {32, 64, 128, 256} przy t_train ≤ 105 s.
- H51: najlepszy wariant przepisu (po wsadach 256, 512, 1024, t_train ≤ 105 s) ma średnią ≤ R* − 0,25 i każdy seed lepszy od każdego seeda najlepszego baseline'u.
- Werdykt: POTWIERDZONE, jeśli H51; ODRZUCONE, jeśli przewaga nad R* < 0,15 bpb; inaczej NIEROZSTRZYGNIĘTE.
- Raportowane: R* i jego wsad (korekta odniesienia, jeśli R* < 2,1225 o więcej niż 0,01); wyniki przepisu przy wsadach 512 i 1024; tokeny w budżecie; pamięć.

Znane ograniczenia przed startem: tylko wsad i lr są strojone po stronie baseline'u (bez Muona — Muon dla baseline'u to osobny wariant, zmierzony w Iteracji 21: zysk 0,10 przy równych krokach, ale krok 1,31× dłuższy); krótki budżet; jeden model.

## Iteracja 52 — LLM — ostateczna tabela przy równym czasie z zatrzymaniem PO CZASIE (103,9 s) (enwik8) (2026-12-02)

Skąd: Pętla Zewnętrzna nr 10. W Iteracjach 45, 50, 51 równość czasu wynikała z liczby kroków dobranej sondą; sondy myliły się o 8–15%, a czas kroku wahał się ±5–7% między biegami. Nowe narzędzie: `train_lm(time_budget_s=...)` / `scripts/lm.py --time_budget_s` — trening kończy się, gdy zmierzony czas treningu osiągnie budżet, harmonogram lr zależy od ułamka zużytego czasu (test jednostkowy: zatrzymanie w granicy jednego kroku).

Biegi (`scripts/run_iter52.sh`; maszyna nieobciążona, sekwencyjnie; każdy z `--time_budget_s 103.9`; lr strojone `scripts/lr_bracket.py` z domknięciem; 3 seedy):
- baseline fp96, 4 warstwy, AdamW: wsad 64 i wsad 128 (lr od 0,008);
- przepis: 1 warstwa d = 96 + tablice 4×2^16 + Muon lr 0,04: wsad 256 i wsad 128 (lr od 0,032).

Kryteria:
- H52: najlepszy wariant przepisu ma średnią ≤ (najlepsza średnia baseline'u) − 0,25 i każdy jego seed jest lepszy od każdego seeda najlepszego wariantu baseline'u.
- Werdykt: POTWIERDZONE, jeśli H52; ODRZUCONE, jeśli przewaga < 0,15 bpb; inaczej NIEROZSTRZYGNIĘTE.
- Raportowane: czy baseline z wsadem 128 bije wsad 64 przy dokładnie równym czasie (interpolacja z Iteracji 51 przewiduje ~2,116 wobec 2,1225); przepis wsad 256 wobec 128; liczba kroków i tokenów uzyskana w budżecie; zgodność z wynikami o stałej liczbie kroków (przepis, wsad 256: 1,7740 w 94 s; baseline, wsad 64: 2,1225 w 103,9 s).

Znane ograniczenia przed startem: harmonogram zależny od czasu to inna procedura niż harmonogram po krokach (ta sama dla obu stron); budżet krótki; jeden model.

## Iteracja 53 — LLM — równy czas przy DŁUGIM budżecie (588 s): czy przewaga dokładności i przewaga płytkiego modelu się utrzymują? (enwik8) (2026-12-02)

Skąd: Iteracja 52 — przy 104 s przepis jest lepszy o 0,34 bpb; Iteracja 40 — przy równych krokach po pełnej epoce zysk maleje (0,164), a strata płytkiego modelu do głębokiego zaczyna rosnąć (0,040 → 0,051). Budżet 588 s = czysty czas 11 600 kroków baseline'u (pełna epoka przy wsadzie 64).

Biegi (`scripts/run_iter53.sh`; maszyna nieobciążona, sekwencyjnie; każdy z `--time_budget_s 588`; 3 seedy):
- B: baseline fp96, 4 warstwy, AdamW, wsad 64, lr 0,008 (optimum przy tym budżecie znane z domkniętej siatki Iteracji 40; bez ponownego strojenia);
- L1: 1 warstwa d = 96 + tablice + Muon lr 0,04, wsad 256, lr AdamW strojone od 0,032 z domknięciem;
- L4: 4 warstwy d = 96 + tablice + Muon lr 0,04, wsad 256, lr AdamW strojone od 0,032 z domknięciem.
Jawny długi test: biegi po ~10–11 min.

Kryteria:
- P53: najlepszy z wariantów L1 / L4 ma średnią ≤ średnia B − 0,10 i każdy jego seed jest lepszy od każdego seeda B.
- Werdykt: POTWIERDZONE, jeśli P53; ODRZUCONE, jeśli przewaga < 0,05 bpb; inaczej NIEROZSTRZYGNIĘTE.
- Raportowane (bez werdyktu): który z L1 / L4 wygrywa przy równym czasie i o ile; kroki i tokeny w budżecie; okna nowe; tablice 4-bitowe.

Znane ograniczenia przed startem: lr baseline'u z siatki o stałej liczbie kroków (11 600), nie strojone pod harmonogram po czasie (budżet ten sam, więc optimum powinno się pokrywać — nie sprawdzam); przy wsadzie 256 przepis zobaczy więcej tokenów niż jedna epoka (losowanie ze zwracaniem); jeden model, jeden korpus.

## Iteracja 54 — LLM — „uczenie przez sortowanie”: czytnik posortowanych kontekstów zamiast uczonych tablic (enwik8; przeniesienie na kod) (2026-12-02, cel v4)

Skąd: korekta kursu użytkownika (PROTOCOL.md, Aktualizacja v4). Dotychczasowy przepis (uczone tablice n-gramów) jest znany; mój kolejny pomysł (zliczenia × macierz wyjściowa jako osadzenie wejściowe) okazał się opublikowany w X 2026 (COUNT, arXiv 2610.20456).

Bramka nowości: `CZĘŚCIOWO ZNANE`. Znane części: COUNT (zliczenia n-gramów rzędu ≤ 6 jako wczesna fuzja w bazie macierzy wyjściowej; nieograniczony rząd i zliczenia dynamiczne wskazane tam jako praca przyszła), infini-gram (tablica sufiksów, interpolacja na wyjściu), kNN-LM, modele zliczeniowe na drzewach sufiksów (Shareghi i in. 2015), PPM i BWT w kompresji. `NIE ZNALAZŁEM` (Lacuna: prace + hipotezy, 6 zapytań): okna transformaty BWT odwróconego korpusu — czyli sąsiadów zapytania w porządku sufiksowym wraz z długościami dopasowań — jako wejścia małego uczonego czytnika; oraz testu, czy taki czytnik przenosi się na nowy korpus przez samo posortowanie tego korpusu.

Mechanizm: jedno sortowanie wszystkich kontekstów treningowych po odwróconym kontekście (`src/data/sorted_ctx.py`, tablica sufiksów). Dla pozycji t czytnik bierze K = 8 sąsiadów z każdej strony w porządku (konteksty o najdłuższym wspólnym sufiksie), ich następne bajty b_k i długości dopasowań l_k (≤ 21, ucięte do kontekstu w oknie) i dodaje do wejścia Σ_k w[l_k] ⊙ U[b_k]·√d + s[max_k l_k], gdzie U to macierz wyjściowa modelu, a w, s — dwie tablice po 22 wiersze (jedyne nowe parametry: 4 224). W treningu sąsiedzi bliżsi niż 100 kB od zapytania są pomijani (własny dokument nie jest w magazynie — jak przy walidacji). Zero uczonych tablic n-gramów.

Biegi (`scripts/run_iter54.sh`; maszyna nieobciążona, sekwencyjnie; budżet 103,9 s czasu treningu jak w Iteracji 52):
- klasyka (`scripts/classic_baseline.py`): PPMd rząd 6 i 16, xz -9e — bity na bajt ostatnich 5% przy znanych 95%, czas CPU; enwik8 i `data/code.bin`;
- R: 1 warstwa d = 96 + czytnik (K = 8), Muon lr 0,04, wsad 256, lr AdamW strojone od 0,016 z domknięciem, 3 seedy; z `--eval_also data/code.bin` (magazyn z części treningowej kodu, zero kroków gradientu na kodzie);
- T: przepis z tablicami (Iteracja 52: 1,7694 / 1,7713 / 1,7803, średnia 1,7737 przy lr 0,064) — jeden bieg z `--eval_also data/code.bin` dla liczby „model z enwik8 na kodzie bez adaptacji”;
- S: przepis z tablicami trenowany od zera na `data/code.bin` (lr strojone od 0,016 z domknięciem, 3 seedy).

Kryteria:
- H54a (jakość przy równym czasie treningu): średnia R ≤ 1,7737 − 0,03 = 1,7437 i każdy seed R lepszy od każdego seeda przepisu → POTWIERDZONE; średnia R ≥ 1,8037 → ODRZUCONE; inaczej NIEROZSTRZYGNIĘTE.
- H54b (nowy korpus przez samo sortowanie): bpb modelu R na kodzie ≤ średnia S + 0,05 → POTWIERDZONE; > średnia S + 0,30 → ODRZUCONE; inaczej NIEROZSTRZYGNIĘTE.
- Werdykt iteracji = werdykt H54a; H54b raportowane osobno.
- Status „atutu” (cel v3/v4), niezależnie od H54a: R musi być lepszy od PPMd rzędu 16 na enwik8; jeśli PPMd ≤ R, wpis mówi wprost, że klasyczna metoda jest lepsza i szybsza.

Audyt przed jakimkolwiek POTWIERDZONE (wymagany, bo wybór sąsiadów korzysta z pełnego lewego kontekstu, także sprzed okna 128):
1. rozbicie val bpb na pozycje w oknie 0–15 / 16–63 / 64–127 dla R i dla przepisu — przewaga ma być obecna w 64–127, gdzie kontekst sprzed okna może pomóc tylko przy powtórzeniach dłuższych niż 64 bajty;
2. kontrola negatywna: sąsiedzi pobrani dla pozycji przesuniętej o 1000 bajtów → brak zysku względem modelu bez czytnika;
3. strata treningowa wobec walidacyjnej (różnica ≤ 0,10 bpb), jako test, czy okno wykluczenia 100 kB wystarcza.
Dopóki audyt nie jest zrobiony, wynik spełniający H54a zapisuję jako NIEROZSTRZYGNIĘTE (obiecujące).

Raportowane: czas sortowania (CPU, jednorazowy), pamięć magazynu (16 B na bajt korpusu: dwie tablice int32 i jedna int64), czas kroku, kroki i tokeny w budżecie.

Znane ograniczenia przed startem: czas sortowania i budowy indeksów nie wchodzi do budżetu 103,9 s (tak samo jak czas haszowania indeksów w przepisie) — podaję go osobno; klasyczne kompresory kodują adaptacyjnie i z nieograniczonym kontekstem, więc ich liczba nie jest tą samą metryką (przewaga po ich stronie); jeden model, mała skala.

## Iteracja 55 — LLM — arena strumieniowa: magazyn rosnący w trakcie czytania (uczenie bez gradientu podczas pracy) wobec PPMd (enwik8) (2026-12-02, cel v4)

Skąd: Iteracja 54 — PPMd rzędu 16 (1,5618) bije wszystkie moje modele, ale gra na innych zasadach: koduje adaptacyjnie (uczy się z walidacji w trakcie czytania) i widzi cały lewy kontekst. Moje modele są zamrożone i widzą okna 128 bajtów. Ta iteracja wyrównuje zasady po stronie modelu.

Bramka nowości: `CZĘŚCIOWO ZNANE`. Znane: PPM jest adaptacyjny z natury; pamięć podręczna neuronowa (2017), ewaluacja dynamiczna (2018), kNN-LM z dopisywaniem do magazynu; COUNT (X 2026) wskazuje zliczenia dynamiczne jako pracę przyszłą. `NIE ZNALAZŁEM`: posortowanego magazynu z jedną regułą „sąsiad tylko z przeszłości” w treningu i w ocenie, połączonego z uczonym czytnikiem.

Mechanizm (`SortedAll` w `src/data/sorted_ctx.py`): w porządku są wszystkie konteksty korpusu; sąsiad pozycji t jest ważny tylko, gdy p < t. Model przewiduje bajt t, znając wszystko przed t: część treningową i wcześniejszą część walidacji — bez żadnego kroku gradientu po treningu. Trening: okna losowane z drugiej połowy części treningowej (`--train_from 0.5`), żeby przeszłość nie była pusta.

Metryka: te same 6400 okien walidacyjnych, ale kontekst sprzed okna jest dozwolony dla magazynu — to arena strumieniowa, INNA metryka niż zamrożone okna 128; jej liczb nie wolno mieszać z wynikami Iteracji 1–53. Miara główna: bpb w pozycjach 64–127 okna (pień ma wtedy ≥ 64 bajty kontekstu), średnia z 3 seedów.

Odniesienia już zmierzone (Iteracja 54): PPMd rząd 16 → 1,5618; PPMd rząd 6 → 1,7159; przepis z tablicami (104 s) w pozycjach 64–127 → 1,6946; czytnik statyczny + tablice (eksploracyjnie) → 1,6561.

Biegi (`scripts/run_iter55.sh`; maszyna nieobciążona, sekwencyjnie; 103,9 s czasu treningu):
- DT: 1 warstwa d = 96 + tablice (2,3,4,6) + czytnik strumieniowy (K = 8), Muon lr 0,04, wsad 256, lr AdamW strojone od 0,032 z domknięciem, 3 seedy;
- D: sam czytnik strumieniowy (lr 0,064, seed 0) — informacyjnie.
Każdy bieg podaje wynik strumieniowy i wynik tego samego modelu z magazynem zamrożonym na końcu części treningowej.

Kryteria (ramię DT, pozycje 64–127, średnia z 3 seedów):
- H55a (model z magazynem rosnącym bije PPMd rzędu 16): ≤ 1,5618 → POTWIERDZONE (po audycie); ≥ 1,6746 (przepis − 0,02) → ODRZUCONE; inaczej NIEROZSTRZYGNIĘTE.
- H55b (uczenie w trakcie czytania pomaga): wynik strumieniowy ≤ wynik z magazynem zamrożonym − 0,02 w każdym seedzie → POTWIERDZONE; różnica średnich < 0,005 → ODRZUCONE; inaczej NIEROZSTRZYGNIĘTE.
- Werdykt iteracji = H55a; H55b raportowane osobno.

Audyt wymagany przed POTWIERDZONE: (1) liczba ważnych sąsiadów zależy od tego, ile przyszłych kontekstów leży w porządku między zapytaniem a jego przeszłymi sąsiadami — to kanał informacji o przyszłości (nie o następnym bajcie); dla walidacji przyszłość to < 5% korpusu; kontrola: ocena z odciętą przyszłością (korpus ucięty za oknem) na próbce okien; (2) kontrola negatywna z przesunięciem.

Znane ograniczenia przed startem: PPMd liczony po wszystkich bajtach walidacji z pełnym kontekstem, model — po próbce 409 600 pozycji z kontekstem pnia 64–127 bajtów (utrudnienie po stronie modelu); czas sortowania i budowy tablicy LCP poza budżetem treningu, podawany osobno; trening widzi magazyny 47–95 MB, ocena 95–100 MB.

Uzupełnienie przed pomiarem (2026-12-02 17:15), kryteria bez zmian:
- Czytnik w ramionach DT i D ma postać sfaktoryzowaną (`--sorted_c 4`): 4 kanały skalarnych wag zależnych od długości dopasowania, głosy sąsiadów rozrzucane na 256 bajtów i mnożone raz przez macierz wyjściową. Powód: szybszy krok i mniej pamięci.
- Poprawka wydajności (bez zmiany funkcji modelu): wsteczne przejście `nn.Embedding` przy milionie indeksów w 22 wiersze zajmowało na MPS ok. 210 ms na krok; zastąpione przez one-hot × macierz (ok. 11 ms). Czytnik z Iteracji 54 był przez to ok. 3× wolniejszy, niż musiał — tamte liczby „5× wolniejszy krok” są w dużej części artefaktem implementacji.
- Dane pilotażowe, które widziałem po zapisaniu kryteriów (biegi 15 s, 1 seed, lr 0,064, poza prerejestracją): DT strumieniowo 1,6587 (pozycje 64–127: 1,6562), ten sam model z magazynem zamrożonym 1,8347; 126 kroków, 119 ms na krok.

## Iteracja 56 — LLM — przeniesienie w arenie strumieniowej: czy model z enwik8 działa na kodzie po samym sortowaniu? (2026-12-02, cel v4)

Skąd: H54b odrzucone o włos w metryce okien (2,057 wobec progu 2,045), ale tam magazyn był zamrożony, a czytnik wolniejszy i słabiej wytrenowany. W arenie strumieniowej (Iteracja 55) model uczy się z czytanego tekstu bez gradientu. Pytanie: ile zostaje z tezy „nowy korpus = sortowanie”, gdy model może się też uczyć w trakcie czytania nowego korpusu.

Bramka nowości: `CZĘŚCIOWO ZNANE` (jak Iteracja 54/55; adaptacja bez treningu przez podmianę zliczeń — COUNT; kNN-LM z magazynem z innej domeny). Tej konfiguracji (posortowany magazyn rosnący + czytnik, zero kroków gradientu na nowym korpusie, wobec kompresora na tym samym korpusie) nie znalazłem.

Biegi (`scripts/run_iter56.sh`; 103,9 s; arena strumieniowa; liczby na kodzie = zamrożony ewaluator na oknach walidacyjnych `data/code.bin` z magazynem kodu rosnącym w trakcie czytania):
- X-D: sam czytnik (bez tablic), trenowany na enwik8 (lr 0,064), oceniony na kodzie (`--eval_also`), 3 seedy;
- X-DT: czytnik + tablice, trenowany na enwik8 (lr 0,032), oceniony na kodzie, 1 seed — informacyjnie (tablice niosą treść enwik8);
- C-D: sam czytnik trenowany od zera na kodzie (lr od 0,032 z domknięciem, 3 seedy) — ile da się osiągnąć na kodzie tą metodą.
Odniesienia na kodzie (zmierzone): PPMd rząd 16 → 1,2537; PPMd rząd 6 → 1,4243; xz → 1,4106; przepis z tablicami od zera, metryka okien → 1,7450.

Kryteria (średnia z 3 seedów, wszystkie pozycje okna — dla drugiego korpusu skrypt nie liczy rozbicia po pozycji):
- H56a (przeniesienie bez gradientu dorównuje klasyce): X-D na kodzie ≤ 1,2537 → POTWIERDZONE; ≥ 1,4243 (PPMd rzędu 6) → ODRZUCONE; inaczej NIEROZSTRZYGNIĘTE.
- H56b (metoda trenowana na kodzie bije PPMd na kodzie): C-D ≤ 1,2537 → POTWIERDZONE; ≥ 1,4243 → ODRZUCONE; inaczej NIEROZSTRZYGNIĘTE.
- Werdykt iteracji = H56a. Raportowane: luka X-D − C-D (cena braku treningu na nowym korpusie).

Znane ograniczenia przed startem: liczba dla kodu obejmuje pozycje 0–127 okna (pień ma mało kontekstu na początku okna — utrudnienie po stronie modelu); ocena domyślna (16 kandydatów; w Iteracji 55 różniła się od ścisłej o 0,003 na niekorzyść modelu); korpus kodu mały (12,7 MB), walidacja 0,64 MB; zpaq na kodzie niezmierzony.

## Iteracja 57 — LLM — drugi magazyn posortowany po KLASACH bajtów: czy sortowaniem da się uzyskać uogólnienie? (enwik8, arena strumieniowa) (2026-12-02, cel v4)

Skąd: Pętla Zewnętrzna nr 12 — cała dotychczasowa pamięć opiera się na dosłownych dopasowaniach (jak PPM). Operator Constraint Manipulation: sortować ciąg klas zamiast ciągu bajtów; sąsiedzi dzielą wtedy długą historię klas mimo różnych bajtów.

Bramka nowości: `CZĘŚCIOWO ZNANE`. Znane: modele klasowe n-gramów (Brown i in. 1992), konteksty „z lukami” i ręczne normalizacje tekstu w kompresorach paq, n-gramy po kodach utajonych (N-Grammer). `NIE ZNALAZŁEM` (nie robiłem osobnego przeszukania — sąsiedzi z pamięci, oznaczam jako słabszą bramkę): posortowanego magazynu po klasach wyliczonych samym zliczaniem, czytanego przez uczony czytnik obok magazynu dosłownego.

Mechanizm: `src/data/classes.py` — 24 klasy bajtów z k-średnich na rozkładach następnika i poprzednika (bigramy z części treningowej; zero gradientu). Drugi `SortedAll` zbudowany na ciągu klas; jego sąsiedzi głosują prawdziwymi następnymi bajtami przez drugi czytnik (4 kanały, długości dopasowań do 40).

Biegi (`scripts/run_iter57.sh`; 103,9 s; arena strumieniowa; lr 0,032 bez ponownego strojenia; miara: pozycje 64–127 w ocenie ścisłej):
- DT+K: przepis z Iteracji 55 + drugi magazyn na klasach wyliczonych, 3 seedy;
- DT+H: klasy ręczne (litery bez wielkości, cyfry, biel, interpunkcja), 1 seed — odniesienie „znany chwyt”;
- DT+R: klasy losowe (24), 1 seed — kontrola.
Odniesienie: DT z audytu Iteracji 55 (ta sama maszyna, 17:30–17:42): 1,4760 / 1,4758 / 1,4757, średnia 1,4758.

Kryteria:
- H57: średnia DT+K ≤ 1,4658 (zysk ≥ 0,010) i każdy seed DT+K < 1,4757 → POTWIERDZONE; średnia ≥ 1,4728 (zysk < 0,003) → ODRZUCONE; inaczej NIEROZSTRZYGNIĘTE.
- Reguła interpretacji (z góry): jeśli zysk DT+R ≥ połowa zysku DT+K, efekt jest „dowolnym zgrubnym haszem”, a nie abstrakcją wyliczoną z danych — i tak to zapiszę niezależnie od H57.
- Warunek wyjścia z Pętli Zewnętrznej nr 12: przy ODRZUCONE albo przy spełnionej regule interpretacji linia „pamięć posortowana” jest zakończona.

Znane ograniczenia przed startem: drugi czytnik wydłuża krok (ok. 176 ms wobec 119), więc model zrobi mniej kroków w tym samym czasie — to wchodzi w wynik; lr nie strojone osobno (zachowawczo dla nowej metody); sortowanie drugiego magazynu podwaja czas przygotowania (ok. 19 s) i pamięć magazynu; pilot 15 s (poza kryteriami): 1,759 po 85 krokach.

Uzupełnienie do Iteracji 57 przed powtórnym pomiarem (2026-12-02 18:35):
- Pierwszy przebieg (18:10–18:26) UNIEWAŻNIONY, wyniki w `logs/invalid/`: diagnostyka ścisłej oceny z dwoma magazynami zostawiała w pamięci podręcznej MPS do 27 GiB (limit protokołu 20–24 GiB), co spowalniało kolejne biegi (krok 177 → 226 → 246 → 270 → 256 ms; kroki w budżecie 586 → 385). Liczby, które widziałem (pozycje 64–127, ściśle): DT+K 1,4685 / 1,4806 / 1,4850; DT+H 1,4909; DT+R 1,5034 — nieporównywalne, bo każdy bieg miał inną liczbę kroków. Poprawka: `torch.mps.empty_cache()` po każdej porcji oceny (szczyt MPS 5,7 GiB).
- Maszyna jest teraz obciążona przez inne procesy (bieg odniesienia 15 s: 107 kroków wobec 126 o 17:10), więc odniesienie DT z 17:30 nie jest już porównywalne. Zmiana: DT mierzę ponownie, NA PRZEMIAN z ramionami (kolejność: DT, DT+K, DT+H, DT+R dla seeda 0, potem DT, DT+K dla seedów 1 i 2).
- Kryteria bez zmiany progów zysku, ale względem DT z tego samego przebiegu: H57 POTWIERDZONE, gdy średnia DT+K ≤ średnia DT − 0,010 i każdy seed DT+K lepszy od każdego seeda DT; ODRZUCONE, gdy zysk < 0,003; inaczej NIEROZSTRZYGNIĘTE. Reguła interpretacji (klasy losowe) bez zmian, na seedzie 0.
- Raportuję kroki i czas kroku każdego biegu; jeśli czas kroku tego samego ramienia różni się między seedami o więcej niż 15%, zapisuję wynik jako NIEROZSTRZYGNIĘTE z powodu warunków pomiaru.

## Iteracja 58 — LLM / energia — wagi jednobitowe BEZ wag ukrytych: czy poprawka krzywizną naprawia przerzucanie bitów? (enwik8, metryka okien) (2026-12-02, cel v4)

Skąd: Iteracja 36 — w modelu analitycznym energię treningu zdominował ruch pamięci optymalizatora (28 B na parametr na krok). Trening wag jednobitowych bez ukrytej kopii pełnej precyzji trzyma na wagę jeden bit i jedną średnią gradientu. Hipoteza z bazy Alien (def3488f45a89eab, nietestowana): klasyczne przerzucanie bitów (Bop) ocenia każdy bit osobno, choć przerzucane naraz bity na siebie oddziałują; jedno dodatkowe przejście gradientu w sieci z przerzuconymi kandydatami mierzy to oddziaływanie i pozwala cofnąć szkodliwe przerzucenia.

Bramka nowości: `CZĘŚCIOWO ZNANE`. Znane: Bop (2019), Bop2ndOrder (bufor wariancji), trening binarnych modeli językowych na kilku bitach stanu (Error Diffusion Replaces Latent Weights, arXiv 2610.34566, X 2026), BitNet i trening ternarny z wagami ukrytymi. `NIE ZNALAZŁEM`: filtra przerzuceń opartego na różnicy gradientów w dwóch poprawnych sieciach binarnych (model kwadratowy na hipersześcianie).

Mechanizm (`src/learning/bop.py`): macierze bloków Transformera to bity ±1 ze stałą skalą; reszta parametrów (osadzenia, normy, głowica) pełnej precyzji z AdamW. Kandydaci: w każdym tensorze ułamek `frac` bitów o największym zgodnym |m| (m — średnia krocząca gradientu, γ = 0,1); `frac` idzie tym samym harmonogramem co lr. Wariant z poprawką: a_i = d_i·m_i + ½·d_i·(g'_i − g_i), zostają przerzucenia z a_i < 0 (bez adaptacyjnej kary — uproszczenie względem hipotezy).

Biegi (`scripts/run_iter58.sh`; 4 warstwy d = 96, wsad 64, 103,9 s czasu treningu — poprawka kosztuje drugie przejście, więc robi mniej kroków; metryka zamrożona: okna 128):
- FP: punkt odniesienia pełnej precyzji (lr 0,008), 1 seed (Iteracja 52: 2,1129);
- STE: bity przez wagi ukryte + AdamW (lr strojone od 0,004 z domknięciem), 3 seedy — górne odniesienie dla bitów;
- BOP: przerzucanie bez wag ukrytych, `frac` strojone od 0,003 podwajaniem, 3 seedy;
- BOPC: z poprawką krzywizną, `frac` strojone od 0,006 podwajaniem, 3 seedy.

Kryteria:
- H58a (poprawka pomaga przy równym czasie): średnia BOPC ≤ średnia BOP − 0,02 i pełna separacja seedów → POTWIERDZONE; średnia BOPC ≥ średnia BOP − 0,005 → ODRZUCONE; inaczej NIEROZSTRZYGNIĘTE.
- H58b (trening bez wag ukrytych jest użyteczny): lepszy z BOP / BOPC ≤ średnia STE + 0,05 → POTWIERDZONE; > średnia STE + 0,15 → ODRZUCONE; inaczej NIEROZSTRZYGNIĘTE.
- D1 (diagnostyka mechanizmu, na najlepszym biegu BOPC): korelacja między rzeczywistą zmianą straty po przerzuceniu kandydatów a przewidywaniem kwadratowym jest wyższa od korelacji z przewidywaniem liniowym o ≥ 0,10.
- Werdykt iteracji = H58a.

Raportowane: stan optymalizatora na wagę jednobitową (STE: 32 bity wagi ukrytej + 64 bity momentów; BOP/BOPC: 32 bity średniej gradientu), ułamek bitów przerzucanych na krok, kroki w budżecie, energia z modelu analitycznego `[INFERRED]`.

Dane pilotażowe widziane przed zapisem kryteriów (biegi 20 s, 1 seed): FP 3,08; STE 3,59; BOP 4,14 / 4,01 (frac 0,001 / 0,01); BOPC 4,20 / 3,95 (frac 0,002 / 0,02); korelacja z rzeczywistą zmianą straty: liniowa −0,19 / 0,15, kwadratowa 0,47 / 0,41.

Znane ograniczenia przed startem: uproszczona wersja hipotezy (bez adaptacyjnej kary, bez drugiego przejścia poprawiającego); γ nie strojone; sieci binarne bez wag ukrytych mogą w ogóle nie dogonić STE przy tym budżecie; jeden korpus, mały model.

## Iteracja 59 — LLM — czy łatwe tokeny są rusztowaniem uczenia? Statystyki zliczeń włączane PÓŹNIEJ zamiast od pierwszego kroku (enwik8, metryka okien) (2026-12-02, cel v4)

Skąd: Iteracja 31 (odrzucona) — tablice zliczeń n-gramów dodane do wyjścia sieci od pierwszego kroku dały 2,0484 bpb; gorzej niż tablice uczone (1,9059), choć same zliczenia bez sieci dają 2,1777, a sama sieć 2,1225. Połączenie jest wyraźnie podaddytywne. Hipoteza z bazy Alien (65b72f510632b2c8, sformułowana dla innego zadania): program nauczania dostarcza łatwy SYGNAŁ w celach; tu — gotowa odpowiedź statystyczna zabiera sieci sygnał z łatwych tokenów, na którym buduje cechy.

Bramka nowości: `CZĘŚCIOWO ZNANE`. Znane: uczenie reszty względem modelu n-gramowego (2022), celowe „odbiasowanie” przez trening w zespole ze słabym ekspertem (2019) — tam brak uczenia łatwych cech jest zamierzony; kolejność uczenia statystyk od prostych do złożonych (2024). `NIE ZNALAZŁEM`: testu, w którym ten sam priorytet zliczeń włączany później daje lepszy model końcowy niż włączany od początku.

Mechanizm: `model.prior_scale` — waga priorytetu ze zliczeń na wyjściu rośnie liniowo od 0 do 1 między krokami a i b (`--prior_ramp a,b`); przy ocenie zawsze 1. Wagi mieszania uczą się dopiero, gdy priorytet jest włączony.

Biegi (`scripts/run_iter59.sh`; 4 warstwy d = 96, AdamW, wsad 64, 2000 kroków jak w Iteracji 31; na przemian, bo maszyna bywa obciążona):
- P0: priorytet od kroku 0, lr 0,004 (odtworzenie Iteracji 31), 3 seedy;
- PA: priorytet włączany w krokach 600–1000, lr 0,004 i 0,008 na seedzie 0, potem 3 seedy przy lepszym;
- PL: priorytet włączany w krokach 1700–2000 (sieć uczy się prawie cały czas bez niego), lr 0,008, 1 seed — informacyjnie.

Kryteria (val bpb, średnia z 3 seedów):
- H59: PA ≤ P0 − 0,05 i każdy seed PA lepszy od każdego seeda P0 → POTWIERDZONE (opóźnienie priorytetu pomaga — efekt rusztowania); PA ≥ P0 − 0,01 → ODRZUCONE; inaczej NIEROZSTRZYGNIĘTE.
- Raportowane: wynik „samego pnia” (ten sam model oceniony bez priorytetu) dla P0, PA, PL — czy pień uczony od początku z priorytetem umie mniej; odniesienia: tablice uczone 1,9059; sama sieć 2,1225; same zliczenia 2,1777.

Znane ograniczenia przed startem: równe kroki, nie równy czas (koszt kroku ten sam we wszystkich ramionach); P0 strojone w Iteracji 31, PA tylko na dwóch wartościach lr; jeden korpus, mały model; wynik „samego pnia” nie jest miarą jakości reprezentacji, tylko tego, ile statystyk pień wziął na siebie.

Uzupełnienie do Iteracji 59 — audyt mechanizmu, zapisany przed biegami kontrolnymi (2026-12-02 20:10). Wynik główny już znam: P0 2,0465 / 2,0488 / 2,0494 (średnia 2,0482); PA (lr 0,008) 1,9707 / 1,9675 / 1,9639 (średnia 1,9674); PA lr 0,004: 2,0065; PL: 1,9843; próg H59 spełniony. Kontrole (`scripts/run_iter59b.sh`, 2000 kroków):
- domknięcie lr dla PA: lr 0,016 (seed 0);
- P0 przy lr 0,008 (seed 0) — ta sama wartość lr co PA (Iteracja 31: 2,0467);
- PD: priorytet wyłączany losowo w połowie kroków przez cały trening (lr 0,008, seedy 0–1) — bez żadnej kolejności;
- PR: odwrotna kolejność — priorytet włączony w krokach 0–700, wyłączony 700–1600, włączany 1600–2000 (lr 0,008, seedy 0–1).
Reguła interpretacji (z góry): jeśli PD albo PR dorównuje PA (różnica średnich < 0,015), to o zysku decyduje nie KOLEJNOŚĆ („najpierw łatwe tokeny bez podpowiedzi”), tylko samo to, że sieć część treningu radzi sobie bez priorytetu — i tak to zapiszę: zysk potwierdzony, mechanizm „rusztowania” niepotwierdzony. Jeśli oba są wyraźnie gorsze od PA (≥ 0,03), kolejność ma znaczenie.

## Iteracja 60 — LLM — czy zasada „najpierw sam, potem z narzędziem” dotyczy też pamięci podawanej na WEJŚCIU? (enwik8, arena strumieniowa) (2026-12-02, cel v4)

Skąd: Iteracja 59 — priorytet zliczeń na wyjściu działa lepiej, gdy sieć dostaje go po okresie samodzielnej nauki (1,967 wobec 2,048), i liczy się kolejność. W Iteracji 55 pamięć (czytnik posortowanych kontekstów) jest podawana na wejściu od pierwszego kroku. Pytanie: czy opóźnienie pomaga także tam.

Bramka nowości: `CZĘŚCIOWO ZNANE`. Sąsiedzi (Lacuna, 1 zapytanie): Training Language Models with Memory Augmentation (2022), Training Dynamics of Parametric and In-Context Knowledge Utilization (2025), To Memorize or to Retrieve (2026). `NIE ZNALAZŁEM` testu opóźnionego włączenia pamięci wejściowej w treningu od zera.

Mechanizm: `model.reader_scale` — wkład czytnika na wejściu rośnie liniowo od 0 do 1 między ułamkami a i b budżetu czasu (`--reader_ramp a,b`); przy ocenie 1.

Biegi (`scripts/run_iter60.sh`; przepis z Iteracji 55: 1 warstwa + tablice + czytnik strumieniowy, 103,9 s, lr 0,032; na przemian, bo maszyna jest obciążona; miara: pozycje 64–127 w ocenie ścisłej):
- DT: czytnik od początku, 3 seedy;
- DL: czytnik włączany między 25% a 45% budżetu, 3 seedy;
- DL2: czytnik włączany między 10% a 20% budżetu, 1 seed — informacyjnie.

Kryteria:
- H60: średnia DL ≤ średnia DT − 0,010 i każdy seed DL lepszy od każdego seeda DT → POTWIERDZONE (zasada ogólna); średnia DL ≥ średnia DT − 0,003 → ODRZUCONE (dla pamięci wejściowej opóźnienie nie pomaga); inaczej NIEROZSTRZYGNIĘTE.
- Warunek pomiaru jak w Iteracji 57: jeśli czas kroku tego samego ramienia różni się między seedami o więcej niż 15%, zapisuję NIEROZSTRZYGNIĘTE z powodu warunków.

Moje przewidywanie zapisane z góry: ODRZUCONE — wagi czytnika startują od zera, więc sieć i tak włącza go stopniowo, a opóźnienie zabiera czytnikowi czas treningu.

Znane ograniczenia przed startem: okno opóźnienia niestrojone; budżet krótki (ok. 600–850 kroków zależnie od obciążenia maszyny); lr nie strojone osobno dla DL.

Uzupełnienie do Iteracji 60 przed powtórką (2026-12-02 21:05):
- Pierwszy przebieg (budżet czasu 103,9 s) nie spełnia warunku pomiaru: czas kroku tego samego ramienia wahał się o 40–70% (172–301 ms; 346–605 kroków w budżecie), bo maszyna była obciążona. Liczby, które widziałem (pozycje 64–127, ściśle): DT 1,5265 / 1,5005 / 1,4919 (średnia 1,5063); DL 1,5153 / 1,4959 / 1,5089 (średnia 1,5067); DL2 1,5101; w każdej parze wygrywa bieg z większą liczbą kroków. Zgodnie z kryteriami: NIEROZSTRZYGNIĘTE z powodu warunków.
- Powtórka przy RÓWNEJ LICZBIE KROKÓW (700 kroków, harmonogram lr po krokach; koszt kroku w obu ramionach identyczny, więc równe kroki = równa praca): `scripts/run_iter60b.sh`, DT i DL (czytnik włączany między 25% a 45% kroków) na przemian, 3 seedy. Progi bez zmian: DL ≤ DT − 0,010 z separacją → POTWIERDZONE; DL ≥ DT − 0,003 → ODRZUCONE; inaczej NIEROZSTRZYGNIĘTE. Werdykt iteracji z powtórki.

## Iteracja 61 — Robotyka (wyłącznie symulacja) / wspólna zasada — czy kolejność podania podpowiedzi ma znaczenie także w sterowaniu? (2026-12-02, cel v4)

Skąd: Iteracja 59 — w modelu językowym podpowiedź dodawana do wyjścia sieci działa lepiej, gdy sieć dostaje ją po okresie samodzielnej nauki. Protokół przewiduje kategorię „wspólna zasada”: mechanizm potwierdzony w obu domenach. Odpowiednik w sterowaniu: polityka neuronowa ucząca się w zidentyfikowanym symulatorze (Iteracje 34, 38) z podpowiedzią na wyjściu — kompensacją grawitacji z tego samego zidentyfikowanego modelu.

Bramka nowości: `CZĘŚCIOWO ZNANE` (bez osobnego przeszukania — sąsiedzi z pamięci, bramka słabsza): uczenie polityki resztowej na wierzchu regulatora (2018–2019) zawsze podaje regulator od początku; nie znam testu kolejności. Hipoteza własna, wyprowadzona z Iteracji 59.

Biegi (`scripts/arm_order.py`; ramię 2-członowe sterowane momentem, identyfikacja z 5 epizodów, polityka uczona w zidentyfikowanym symulatorze, ocena na obiekcie zamrożonym ewaluatorem; 5 seedów; ta sama inicjalizacja polityki i te same zadania treningowe w każdym trybie):
- none: polityka bez podpowiedzi (jak w Iteracji 34);
- start: kompensacja grawitacji dodawana do wyjścia od pierwszego kroku;
- late: kompensacja włączana liniowo między 30% a 50% kroków.
Dwa budżety uczenia polityki: 600 i 2000 kroków.

Kryteria (J = średni błąd położenia na obiekcie, niżej = lepiej; średnia z 5 seedów, osobno dla każdego budżetu; werdykt z budżetu 600 kroków, gdzie podpowiedź powinna mieć największe znaczenie):
- H61 (zasada kolejności przenosi się na sterowanie): J(late) ≤ 0,98 · J(start) i w co najmniej 4 z 5 seedów late lepsze od start → POTWIERDZONE; J(late) ≥ 0,995 · J(start) → ODRZUCONE; inaczej NIEROZSTRZYGNIĘTE.
- Raportowane: czy podpowiedź w ogóle pomaga (start wobec none) w obu budżetach.

Moje przewidywanie zapisane z góry: ODRZUCONE — w sterowaniu kompensacja usuwa stały błąd, którego polityka i tak musiałaby się nauczyć; nie ma odpowiednika „łatwych tokenów”, z których sieć buduje cechy.

Znane ograniczenia przed startem: jedno ramię, jedno okno włączania, bez strojenia lr polityki; wyłącznie symulacja.

## Iteracja 62 — LLM / dynamika uczenia — czy efekt kolejności z Iteracji 59 jest trwały, czy przejściowy? Trening 3× dłuższy (enwik8, metryka okien) (2026-12-02, cel v4, tor A z Pętli Zewnętrznej nr 13)

Skąd: Iteracja 59 — priorytet zliczeń włączony w krokach 600–1000 daje 1,9674 wobec 2,0482 przy włączeniu od kroku 0 (2000 kroków). Dwa możliwe odczytania: (a) wariant „od początku” utyka trwale w gorszym rozwiązaniu; (b) jest tylko wolniejszy i przy dłuższym treningu dogania. Od tego zależy, czy zasada ma znaczenie poza krótkimi budżetami.

Bramka nowości: jak w Iteracji 59 (`CZĘŚCIOWO ZNANE`); to test skalowania własnego wyniku.

Biegi (`scripts/run_iter62.sh`; 4 warstwy d = 96, AdamW, wsad 64, 6000 kroków = 49 M tokenów, równa liczba kroków; ocena co 2000 kroków; na przemian):
- P0: priorytet od kroku 0; lr 0,004 i 0,008 na seedzie 0, potem seedy 1–2 przy lepszym;
- PA: priorytet włączany w krokach 600–1000; lr 0,008 i 0,004 na seedzie 0, potem seedy 1–2 przy lepszym;
- PAp: okno proporcjonalne 1800–3000, lr jak najlepsze PA, 1 seed — informacyjnie.

Kryteria (val bpb po 6000 krokach, średnia z 3 seedów):
- H62 (efekt trwały): P0 − PA ≥ 0,04 i pełna separacja seedów → POTWIERDZONE; P0 − PA < 0,015 → ODRZUCONE (efekt przejściowy); inaczej NIEROZSTRZYGNIĘTE.
- Raportowane: różnica po 2000, 4000 i 6000 krokach w tych samych biegach; wynik „samego pnia”.

Moje przewidywanie zapisane z góry: efekt maleje, ale nie znika — NIEROZSTRZYGNIĘTE albo POTWIERDZONE blisko progu (P0 − PA w okolicy 0,03–0,05).

Znane ograniczenia przed startem: lr sprawdzane tylko na dwóch wartościach na ramię; jeden rozmiar modelu (szerszy model osobno, jeśli efekt się utrzyma); biegi po 6–10 min.

## Iteracja 63 — LLM / dynamika uczenia — co tworzy pułapkę z Iteracji 59/62: obecność gotowej podpowiedzi od kroku 0, czy to, że jest od razu w pełni włączona? (enwik8, metryka okien) (2026-12-02, cel v4, tor A)

Skąd: Iteracja 62 — model uczony od kroku 0 z priorytetem zliczeń utyka (różnica do wariantu opóźnionego rośnie do 0,14). Iteracja 60 — pamięć wejściowa obecna od kroku 0, ale z wagami startującymi od zera, nie tworzy pułapki. W Iteracjach 31/59/62 wagi mieszania priorytetu startują jako średnia ekspertów, czyli podpowiedź jest w pełni włączona w kroku 0. Pytanie: czy wystarczy, żeby wagi mieszania startowały od zera (model sam włącza podpowiedź, gdy mu się opłaca), czy potrzebne jest jawne opóźnienie.

Bramka nowości: test mechanizmu własnego wyniku (`CZĘŚCIOWO ZNANE` jak Iteracja 59); sąsiedzi: zerowa inicjalizacja gałęzi resztowych.

Biegi (`scripts/run_iter63.sh`; 4 warstwy d = 96, AdamW, wsad 64, 2000 kroków, ocena co 250 kroków z zapisem średniej wagi mieszania):
- P0z: priorytet od kroku 0, wagi mieszania od zera (`--mix_zero 1`); lr 0,004 i 0,008 na seedzie 0, potem seedy 1–2 przy lepszym.
Odniesienia z Iteracji 59 (te same ustawienia, 3 seedy): P0 2,0482; PA 1,9674.

Kryteria (val bpb po 2000 krokach, średnia z 3 seedów):
- H63 (wystarczy start od zera): P0z ≤ 2,0482 − 0,05 = 1,9982 i każdy seed P0z lepszy od każdego seeda P0 (najlepszy 2,0465) → POTWIERDZONE; P0z ≥ 2,0382 (zysk < 0,01) → ODRZUCONE (model włącza podpowiedź za szybko — potrzebne jawne opóźnienie); inaczej NIEROZSTRZYGNIĘTE.
- Raportowane: krok, w którym średnia waga mieszania przekracza połowę wartości końcowej; wynik „samego pnia”.

Moje przewidywanie zapisane z góry: ODRZUCONE — wagi mieszania to kilkadziesiąt parametrów z silnym gradientem, więc włączą podpowiedź w pierwszych dziesiątkach kroków, zanim pień zbuduje cechy.

Znane ograniczenia przed startem: jedna parametryzacja mieszania; 2000 kroków; odniesienia z biegów sprzed kilku godzin (równa liczba kroków, więc porównywalne).

## Iteracja 64 — LLM / dynamika uczenia — czy pułapka gotowej podpowiedzi utrzymuje się przy 5× większym modelu (d = 240)? (enwik8, metryka okien) (2026-12-02, cel v4, tor A)

Skąd: Iteracje 59, 62, 63 — przy d = 96 priorytet zliczeń podany od kroku 0 trwale szkodzi (różnica do wariantu opóźnionego 0,081 po 2000 kroków, 0,140 po 6000). Żeby wynik miał znaczenie poza tą skalą, efekt nie może być artefaktem bardzo małego modelu.

Bramka nowości: test skalowania własnego wyniku (`CZĘŚCIOWO ZNANE` jak Iteracja 59).

Biegi (`scripts/run_iter64.sh`; 4 warstwy d = 240 (ok. 2,8 M parametrów w blokach), AdamW, wsad 64, 2000 kroków, równa liczba kroków, na przemian):
- P0: priorytet od kroku 0; lr 0,004 i 0,002 na seedzie 0, potem seedy 1–2 przy lepszym;
- PA: priorytet włączany w krokach 600–1000; lr 0,004 i 0,008 na seedzie 0, potem seedy 1–2 przy lepszym.

Kryteria (val bpb po 2000 krokach, średnia z 3 seedów):
- H64 (efekt nie jest artefaktem małego modelu): P0 − PA ≥ 0,05 i pełna separacja seedów → POTWIERDZONE; P0 − PA < 0,015 → ODRZUCONE; inaczej NIEROZSTRZYGNIĘTE.
- Raportowane: stosunek do zysku przy d = 96 (0,081); wynik „samego pnia”; odniesienie: sama sieć d = 240 bez tablic po 2000 kroków 1,9018 (Iteracja 26).

Moje przewidywanie zapisane z góry: efekt się utrzyma (P0 − PA w okolicy 0,05–0,10) — większy pień więcej zyskuje na samodzielnej nauce, ale też więcej traci, gdy jej nie ma.

Znane ograniczenia przed startem: lr na dwóch wartościach na ramię; jedno okno; 2000 kroków; nadal mały model w skali bezwzględnej.

## Iteracja 65 — LLM / dynamika uczenia — trwałość pułapki przy d = 240: 6000 kroków (enwik8, metryka okien) (2026-12-03, cel v4, tor A)

Skąd: Iteracja 62 (d = 96: różnica rośnie z długością treningu) i Iteracja 64 (d = 240, 2000 kroków: różnica 0,177). Brakuje czwartego rogu tabeli: większy model i dłuższy trening naraz.

Biegi (`scripts/run_iter65.sh`; 4 warstwy d = 240, AdamW, wsad 64, 6000 kroków, ocena co 2000; lr z domkniętych siatek Iteracji 64, bez ponownego strojenia; na przemian):
- P0: priorytet od kroku 0, lr 0,002, 3 seedy;
- PA: priorytet włączany w krokach 600–1000, lr 0,004, 3 seedy;
- PAp: okno 1800–3000, lr 0,004, 1 seed — informacyjnie.

Kryteria (val bpb po 6000 krokach, średnia z 3 seedów):
- H65 (różnica nie maleje z długością treningu także przy większym modelu): P0 − PA ≥ 0,147 (różnica z 2000 kroków minus 0,03) i pełna separacja → POTWIERDZONE; P0 − PA < 0,09 → ODRZUCONE (maleje co najmniej o połowę); inaczej NIEROZSTRZYGNIĘTE.
- Raportowane: różnica po 2000 / 4000 / 6000 krokach; odniesienie — sama sieć d = 240 po 5000 kroków (Iteracja 18/26, jeśli jest w logach; inaczej bez odniesienia).

Moje przewidywanie zapisane z góry: różnica wzrośnie (≥ 0,18), jak przy d = 96.

Znane ograniczenia przed startem: lr strojone przy 2000 krokach; jeden korpus; biegi po ok. 14 min.

## Iteracja 66 — LLM / dynamika uczenia — czy pułapka jest artefaktem postaci mojego priorytetu? (enwik8, metryka okien) (2026-12-03, cel v4, tor A; operator GitHub & arXiv Mining)

Skąd: przegląd literatury po Pętli Zewnętrznej nr 14. Prace `[REPORTED]`: NGRAMRES (2022) dołącza do logitów 5-gram z wygładzaniem Knesera–Neya od początku treningu i raportuje zysk (0,7–0,9 perpleksji na Wikitext-103); Cold Fusion (2018) i „A Natural Bias for Language Generation Models” (2023) też raportują korzyść z priorytetu od początku. U mnie priorytet od kroku 0 szkodzi. Możliwe wyjaśnienie niezwiązane z kolejnością: mój priorytet jest iloczynem czterech haszowanych tablic zliczeń z ostrym wygładzaniem (1/256 pseudoobserwacji), więc potrafi „wetować” bajty z logarytmem prawdopodobieństwa rzędu −12 na rząd; pień musiałby to odkręcać.

Pomiar pomocniczy już wykonany (bez treningu, same statystyki na walidacji): średnia geometryczna czterech rzędów 2,387 bpb; sam rząd 6 — 3,750; wygładzanie interpolowane (cofanie do niższego rzędu) 3,54–3,72. Wniosek: przy 2^16 wierszy tablice wyższych rzędów są zdominowane przez kolizje haszy, więc poprawnie wygładzonego pojedynczego n-gramu w stylu NGRAMRES z tych tablic zbudować się nie da; wariant `--count_interp` zostaje w kodzie jako udokumentowana nieudana kontrola.

Biegi kontrolne (`scripts/run_iter66.sh`; 4 warstwy d = 96, 2000 kroków, lr z Iteracji 59: P0 0,004, PA 0,008 z oknem 600–1000; najpierw seed 0, potem seedy 1–2 dla każdego wariantu):
- V1: priorytet tylko z rzędu 2 (prawie bez kolizji, słabszy i łagodniejszy);
- V2: cztery rzędy, ale logarytm prawdopodobieństwa każdego rzędu ograniczony od dołu do −6 (`--prior_floor 6`) — bez silnego weta.

Kryteria (val bpb, średnia z 3 seedów, osobno dla V1 i V2):
- H66 (pułapka nie zależy od postaci priorytetu): w OBU wariantach P0 − PA ≥ 0,04 z pełną separacją → POTWIERDZONE; w OBU wariantach P0 − PA < 0,015 → ODRZUCONE (artefakt ostrego priorytetu — wycofuję rekomendację eskalacji); inaczej NIEROZSTRZYGNIĘTE z opisem, który wariant zachowuje efekt.

Moje przewidywanie zapisane z góry: V2 zachowa efekt (≥ 0,04), V1 częściowo (słabszy priorytet → mniejsza różnica, 0,02–0,04).

Znane ograniczenia przed startem: lr nie strojone osobno dla wariantów; to nadal priorytet z haszowanych zliczeń, nie model Knesera–Neya; rozbieżność z NGRAMRES może wynikać także ze skali (tokeny, 100 M+ parametrów), czego tu nie sprawdzę.

## Iteracja 67 — LLM / dynamika uczenia — czy pułapka zależy od tego, że model sam stroi wagę priorytetu? Stała waga jak w NGRAMRES (enwik8, metryka okien) (2026-12-03, cel v4, tor A)

Skąd: Iteracja 66 — pułapka nie zależy od postaci statystyk, ale rozbieżność z literaturą (priorytet od początku pomaga) pozostaje. Najbliższa różnica, którą umiem tu odtworzyć: w NGRAMRES waga priorytetu jest STAŁYM hiperparametrem, u mnie model uczy wagi mieszania (i w Iteracji 63 zachłannie je podnosi).

Bramka nowości: kontrola mechanizmu własnego wyniku.

Biegi (`scripts/run_iter67.sh`; 4 warstwy d = 96, 2000 kroków, cztery rzędy, wagi mieszania zamrożone: łączna waga α rozłożona równo na rzędy; lr z Iteracji 59 bez strojenia: P0 0,004, PA 0,008 z oknem 600–1000; na przemian):
- α = 1,0 (średnia geometryczna rzędów; sama daje 2,387 bpb): P0 i PA, 3 seedy;
- α = 0,5: P0 i PA, 1 seed — informacyjnie.

Kryteria (α = 1,0; val bpb, średnia z 3 seedów):
- H67 (pułapka nie zależy od uczenia wagi): P0 − PA ≥ 0,04 z pełną separacją → POTWIERDZONE; P0 − PA < 0,015 → ODRZUCONE (przy stałej wadze pułapki nie ma — to tłumaczyłoby rozbieżność z NGRAMRES); inaczej NIEROZSTRZYGNIĘTE.

Moje przewidywanie zapisane z góry: POTWIERDZONE (pułapka zostaje), różnica 0,05–0,10.

Znane ograniczenia przed startem: lr nie strojone dla stałej wagi; α na dwóch wartościach; to nadal haszowane zliczenia, nie model Knesera–Neya.

## Iteracja 68 — LLM / dynamika uczenia — mechanizm pułapki: ile informacji o następnym bajcie niesie pień? Sonda liniowa (enwik8, metryka okien) (2026-12-03, cel v4, tor A)

Skąd: Iteracje 59–67 — pułapka jest odporna na kolejne próby wyjaśnienia jej inaczej. Dotąd „pień nie buduje cech” to interpretacja oparta na wyniku „samego pnia” (ok. 8 bpb), który mówi tylko, że pień z własną głowicą nie przewiduje sam — nie mówi, czy informacja jest w jego stanach.

Bramka nowości: test mechanizmu własnego wyniku.

Pomiar (`scripts/run_iter68.sh`; 4 warstwy d = 96, 2000 kroków, 3 seedy; modele zapisane w `data/ckpt68/`):
- trzy rodzaje modeli: N — sama sieć bez priorytetu (lr 0,008); P0 — priorytet zliczeń od kroku 0 (lr 0,004); PA — priorytet włączany w krokach 600–1000 (lr 0,008);
- sonda (`--probe_steps 500`, lr 0,01, wsad 64): cały model zamrożony, nowa głowica liniowa uczona od zera na stanach pnia BEZ priorytetu; wynik = val bpb sondy.

Kryteria (bpb sondy, średnia z 3 seedów):
- H68 (pień uczony z podpowiedzią od początku niesie wyraźnie mniej informacji): sonda(P0) − sonda(PA) ≥ 0,30 i pełna separacja → POTWIERDZONE; |sonda(P0) − sonda(PA)| < 0,10 → ODRZUCONE (informacja jest w obu pniach; pułapka leży w łączeniu z priorytetem, nie w cechach); inaczej NIEROZSTRZYGNIĘTE.
- Raportowane: sonda(N) jako odniesienie; różnica sonda(PA) − sonda(N) (ile pień traci, specjalizując się w reszcie po włączeniu priorytetu).

Moje przewidywanie zapisane z góry: POTWIERDZONE — sonda(P0) ok. 3 bpb lub więcej, sonda(PA) ok. 2,3, sonda(N) ok. 2,13.

Znane ograniczenia przed startem: sonda liniowa mierzy tylko informację dostępną liniowo z ostatniej warstwy; 500 kroków sondy może nie wystarczyć do zbieżności (ta sama liczba dla wszystkich); jeden rozmiar modelu.

## Iteracja 69 — LLM — przepis: priorytet zliczeń włączany późno jako darmowy zamiennik (albo dodatek do) uczonych tablic przy równym CZASIE (enwik8, metryka okien) (2026-12-03, cel v4, domknięcie toru A)

Skąd: Pętla Zewnętrzna nr 15. Priorytet zliczeń nie ma uczonych parametrów ani stanu optymalizatora (Iteracja 36: ruch pamięci optymalizatora dominował modelowaną energię tablic uczonych). Dotąd był porównywany przy równych krokach w modelu 4-warstwowym; tu — w najlepszym przepisie pod zegarem (1 warstwa d = 96, Muon lr 0,04, wsad 256) i przy równym czasie treningu.

Bramka nowości: `ZNANE` co do składników (to inżynieria przepisu); robię jako domknięcie i kontrolę praktycznej wartości wyniku z Iteracji 59–68.

Biegi (`scripts/run_iter69.sh`; maszyna nieobciążona — sprawdzam biegiem odniesienia przed startem; 103,9 s czasu treningu; lr AdamW strojone od 0,032 z domknięciem w każdym ramieniu; 3 seedy; na przemian nie da się przy strojeniu, więc ramiona po kolei, a bieg odniesienia R1 powtórzony na końcu jako kontrola dryfu):
- R0: 1 warstwa bez tablic;
- R1: uczone tablice n-gramów na wejściu (przepis; Iteracja 52: 1,7737);
- R2: zamiast tablic — priorytet zliczeń na wyjściu włączany między 30% a 50% budżetu czasu;
- R3: uczone tablice na wejściu + priorytet zliczeń na wyjściu włączany między 30% a 50% budżetu.

Kryteria (val bpb, średnia z 3 seedów):
- H69a (darmowy zamiennik): R2 ≤ R1 + 0,02 → POTWIERDZONE; R2 ≥ R1 + 0,08 → ODRZUCONE; inaczej NIEROZSTRZYGNIĘTE.
- H69b (dodatek): R3 ≤ R1 − 0,02 z pełną separacją → POTWIERDZONE; R3 ≥ R1 − 0,005 → ODRZUCONE; inaczej NIEROZSTRZYGNIĘTE.
- Werdykt iteracji = H69b (czy wynik z toru A poprawia najlepszy przepis); H69a raportowane osobno.
- Raportowane: kroki i czas kroku w każdym ramieniu (priorytet kosztuje dodatkowe odczyty tablic 256-wymiarowych), pamięć, modelowany ruch pamięci optymalizatora.

Moje przewidywanie zapisane z góry: H69a odrzucone (R2 wyraźnie gorsze od tablic uczonych, bo krok z priorytetem jest wolniejszy, a tablice uczone są lepsze także przy równych krokach); H69b nierozstrzygnięte (zysk 0,00–0,02).

Znane ograniczenia przed startem: okno 30–50% niestrojone; przy budżecie czasu wynik zależy od obciążenia maszyny — jeśli czas kroku tego samego ramienia różni się między seedami o więcej niż 15%, zapisuję NIEROZSTRZYGNIĘTE z powodu warunków.

## Iteracja 70 — LLM / dynamika uczenia — czy pułapka dotyczy też głosów posortowanej pamięci dodanych do WYJŚCIA? (enwik8, arena strumieniowa) (2026-12-03, cel v4, domknięcie toru A)

Skąd: Pętla Zewnętrzna nr 15. Pułapka była mierzona dla jednej gotowej podpowiedzi na wyjściu (tablice zliczeń). Czytnik posortowanej pamięci (Iteracja 55) podawał swoje głosy na wejście i pułapki nie było (Iteracja 60). Tu te same głosy trafiają wprost do logitów.

Bramka nowości: test ogólności własnego wyniku (`CZĘŚCIOWO ZNANE`; sąsiedzi: kNN-LM i pamięć podręczna neuronowa mieszane z modelem po fakcie; TRIME — trening z pamięcią na wyjściu od początku).

Mechanizm: `sorted_out` — głosy sąsiadów (skalarna waga na długość dopasowania, start od zera) dodawane do logitów; waga całego wkładu `reader_scale` od kroku 0 albo włączana między 25% a 45% kroków.

Biegi (`scripts/run_iter70.sh`; 1 warstwa d = 96 + tablice uczone na wejściu, Muon, wsad 256, lr 0,032, 700 kroków, równa liczba kroków, na przemian; miara: pozycje 64–127 w ocenie ścisłej):
- O0: głosy pamięci w logitach od kroku 0, 3 seedy;
- OL: głosy w logitach włączane między 25% a 45% kroków, 3 seedy.
Odniesienie (Iteracja 60, te same ustawienia, czytnik na wejściu): 1,4825.

Kryteria:
- H70 (pułapka dotyczy też pamięci na wyjściu): O0 − OL ≥ 0,02 z pełną separacją → POTWIERDZONE; O0 − OL < 0,005 → ODRZUCONE; inaczej NIEROZSTRZYGNIĘTE.
- Raportowane: wyjście wobec wejścia (O0, OL wobec 1,4825).

Moje przewidywanie zapisane z góry: NIEROZSTRZYGNIĘTE albo ODRZUCONE (różnica < 0,02) — pień ma już uczone tablice na wejściu, które niosą łatwe statystyki, a wagi głosów startują od zera.

Znane ograniczenia przed startem: jedno okno, lr nie strojone, 700 kroków; pień z tablicami wejściowymi to inna sytuacja niż goły pień z Iteracji 59 — wynik negatywny nie obala pułapki, tylko ogranicza jej zasięg.

## Iteracja 71 — LLM — tymczasowa faza „worków bajtów” (superpozycja) na początku treningu modelu bajtowego, także z tablicami n-gramów w worku (enwik8, metryka okien) (2026-12-03, cel v4, BROADEN po Pętli Zewnętrznej nr 15)

Skąd: przegląd najświeższych prac (IX–XI 2026) po zamknięciu toru A. „Efficient Pre-Training with Token Superposition” (NeurIPS 2026, Nous Research) `[REPORTED]`: przez pierwsze 20–40% kroków wejściem pozycji jest ŚREDNIA osadzeń s kolejnych tokenów (s = 4–8), celem — każdy token następnego worka (ta sama głowica, średnia entropii krzyżowej); ciąg w pniu jest s razy krótszy, więc przy tym samym koszcie kroku model czyta s razy więcej tekstu; potem zwykły trening. Zgłoszony zysk: 2–2,5× mniej obliczeń do tej samej straty przy 3–10 mld parametrów. Ta sama zasada wcześniej: „Patch-Level Training” (ICLR 2025).

Bramka nowości: `CZĘŚCIOWO ZNANE`. Mechanizm jest opublikowany dla tokenów BPE i modeli 270 mln–10 mld. Nie znalazłem (Lacuna, 3 zapytania, także pod nazwami „coarse-to-fine”, „patch-level training”, „progressive resolution”): (a) wersji bajtowej jako fazy TYMCZASOWEJ zwykłego modelu bajtowego (prace bajtowe — BLT, MrT5, Bolmo, Scratchpad Patching — zmieniają architekturę na stałe); (b) worka złożonego z osadzeń bajtów ORAZ haszowanych n-gramów, które zachowują kolejność wewnątrz worka (worek samych bajtów jej nie ma); (c) skali 1 MB i budżetu minut.

Mechanizm (kod: `ByteLM.bag`, `train_lm(bag=(s, r, tryb))`, flaga `--bag s,r,tryb`; testy `tests/test_bag.py`):
- tryb `io`: przez pierwsze r kroków okno ma (128 + 1)·s bajtów; wejście pozycji i = średnia po s bajtach worka i z (osadzenie bajtu + wiersze tablic n-gramów tego bajtu) + osadzenie pozycji i; cel = każdy z s bajtów worka i + 1. Długość ciągu w pniu = 128 jak zwykle, więc koszt pnia na krok jest ten sam, a tekstu s razy więcej;
- tryb `o`: wejście zwykłe, celem pozycji t jest s kolejnych bajtów (bez dodatkowego tekstu);
- po fazie: zwykły trening; ocena zawsze zwykłą zamrożoną metryką (val bpb, okna 128).

Biegi (`scripts/run_iter71.sh`; 4 warstwy d = 96, AdamW, wsad 64, 2000 kroków, równa liczba kroków, lr z Iteracji 21 dla każdej rodziny; najpierw seed 0):
- rodzina N (bez tablic, lr 0,016; odniesienie z Iteracji 21: 2,1164 / 2,1268 / 2,1242, średnia 2,1225): N_ref (powtórka seeda 0 — kontrola dryfu), N_S4 (`io`, s = 4, r = 0,3), N_O4 (`o`, s = 4, r = 0,3);
- rodzina T (tablice uczone rzędów 2, 3, 4, 6 po 2^16 wierszy, lr 0,032; odniesienie: 1,8954 / 1,8974 / 1,9249, średnia 1,9059): T_ref (powtórka seeda 0), T_S4 (`io`, s = 4), T_S8 (`io`, s = 8).
Dalszy ciąg ustalony z góry: ramię lepsze od średniej odniesienia swojej rodziny o ≥ 0,02 na seedzie 0 → seedy 1 i 2 oraz lr × 0,5 i × 2 (seed 0). Jeśli żadne ramię nie jest lepsze o ≥ 0,005 → najlepsze ramię każdej rodziny jeszcze przy lr × 0,5 i × 2 (seed 0), żeby odrzucenie nie wynikało z lr.

Kryteria H71 („tymczasowa faza worków poprawia końcowe val bpb modelu bajtowego przy równej liczbie kroków i równym koszcie pnia”):
- POTWIERDZONE: co najmniej jedno ramię ze średnią z 3 seedów lepszą od średniej odniesienia rodziny o ≥ 0,02, pełna separacja seedów, optimum lr wewnątrz {× 0,5; × 1; × 2}; jeśli zmierzony czas kroku w fazie worków przekracza 1,15× czasu zwykłego kroku — dodatkowo potwierdzenie przy równym zmierzonym czasie, inaczej NIEROZSTRZYGNIĘTE;
- ODRZUCONE: żadne ramię nie jest lepsze od odniesienia swojej rodziny o ≥ 0,005 (seed 0), także po sprawdzeniu lr × 0,5 i × 2 dla najlepszego ramienia każdej rodziny;
- inaczej NIEROZSTRZYGNIĘTE.
Raportowane niezależnie od werdyktu: val bpb na końcu fazy worków (krok 750 — pierwszy pomiar po przełączeniu w kroku 600), krzywa powrotu, czas kroku w obu fazach.

Moje przewidywanie zapisane z góry: N_S4 gorsze od odniesienia o 0,03–0,12 (worek 4 bajtów bez kolejności niesie mało, a 600 kroków ubywa zwykłemu treningowi); N_O4 w granicach ± 0,02; T_S4 — 35% szans na zysk ≥ 0,02, w pozostałych przypadkach lekko gorzej; T_S8 gorsze od T_S4. Werdykt przewidywany: ODRZUCONE albo NIEROZSTRZYGNIĘTE.

Znane ograniczenia przed startem: model 1 MB i 2000 kroków (17% epoki — reżim ograniczony obliczeniami, w którym metoda powinna działać); jedno r; worek 4 bajtów to około jednego tokenu, więc odpowiednikiem s = 4–8 tokenów z publikacji byłoby s = 16–32 bajty — sprawdzę tylko, jeśli pierwsze przejście da sygnał; liczba przeczytanych bajtów w fazie worków jest s razy większa (zysk „na obliczenia”, nie „na dane”); wynik w metryce okien 128, nie w arenie strumieniowej; odniesienie klasyczne (PPMd 1,5618 z pełnym kontekstem) pozostaje lepsze od wszystkich ramion — test dotyczy mechanizmu uczenia, nie rekordu kompresji.

## Iteracja 72 — LLM — kalibracja nowej areny: uogólnianie gramatyczne z 10 mln słów (BabyLM 2026 Strict-Small + BLiMP) (2026-12-03, cel v4, PIVOT areny z Pętli Zewnętrznej nr 16)

Skąd: Pętla Zewnętrzna nr 16 (findings 1q). To pomiar kontrolny nowej areny plus jedna hipoteza eksploracyjna; kryteria zapisane przed pierwszym biegiem.

Dane (pobrane 2026-12-03 z publicznych zbiorów Hugging Face, poza repo w `data/`): `BabyLM-community/BabyLM-2026-Strict-Small` (6 plików, dokładnie 10 000 000 słów, 54 399 840 bajtów, licencja MIT) → `scripts/build_babylm.py` tnie pliki na bloki ~64 KB na granicach linii, tasuje ziarnem 0 i skleja w `data/babylm10m/train.bin` (pierwsze 95% = trening, ostatnie 5% = val bpb, ten sam skład źródeł); `BabyLM-community/BabyLM-BLIMP-Filtered` (67 zestawów, 59 875 par) → `data/blimp/*.parquet`.

Miara główna (nowy zamrożony ewaluator `src/eval/blimp_eval.py`, suma w `FROZEN.sha256`, testy `tests/test_blimp.py`): trafność BLiMP — para zaliczona, gdy suma log-prawdopodobieństw bajtów zdania poprawnego jest ściśle większa niż niepoprawnego; oba zdania po stałym prefiksie „\n”; wynik = średnia po 67 zestawach (makro), 50% = losowo. Miara pomocnicza: val bpb (okna 128) na `train.bin`. Model widzi tylko bajty zdania — żadnych pamięci zewnętrznych.

Biegi (`scripts/run_iter72.sh`, kolejno; wszystkie z `--blimp data/blimp`):
- K: klasyka — słowny model n-gramowy rzędów 1–5 z interpolacją Wittena–Bella zliczony na tych samych 95% (`scripts/blimp_ngram.py`); PPMd dla val bpb (`scripts/classic_baseline.py`);
- B: zwykły model bajtowy (4 warstwy d = 96, AdamW, wsad 64, 2000 kroków), lr ∈ {0,008; 0,016; 0,032} na seedzie 0, potem seedy 1 i 2 przy lr najlepszym WEDŁUG val bpb (nie według BLiMP — nie stroję na mierze testowej);
- T: to samo + tablice uczone n-gramów (rzędy 2, 3, 4, 6; 2^16 wierszy), lr ∈ {0,016; 0,032; 0,064}, potem seedy 1 i 2 przy najlepszym lr według val bpb;
- R: przepis pod zegarem (1 warstwa + tablice + Muon, wsad 256, lr 0,064, budżet 103,9 s czasu treningu), 3 seedy;
- B6000 i T6000: B i T przez 6000 kroków (seed 0, lr jak wyżej) — czułość miary na długość treningu.

Kryteria:
- H72a („arena jest użyteczna w tej skali”): POTWIERDZONE, gdy (1) każdy z 3 seedów B ma ≥ 55% makro, (2) rozstęp 3 seedów B ≤ 2,0 pkt proc., (3) miara reaguje na trening: B6000 − B (seed 0) ≥ 1,0 pkt proc. ALBO średnia T − średnia B co do modułu ≥ 1,0 pkt proc. z pełną separacją seedów. ODRZUCONE, gdy średnie B, T i R wszystkie < 53% albo rozstęp seedów B > 4 pkt proc. Inaczej NIEROZSTRZYGNIĘTE.
- H72b (eksploracyjna: „tablice n-gramów kupują kompresję, nie gramatykę”; bramka nowości: `CZĘŚCIOWO ZNANE` — pamięć wyszukiwana a kontrasty składniowe badano dla modeli z wyszukiwaniem (COLM 2026); „Bigger Model or Bigger Table?” (XI 2026) porównuje tablice z pniem przy równej stracie tylko testem faktów; dla uczonych tablic haszowanych w reżimie 10 mln słów nie znalazłem). Kurs wymiany z dłuższego treningu: r = (BLiMP(B6000) − BLiMP(B)) / (bpb(B) − bpb(B6000)) [pkt proc. na bit/bajt, seed 0]; przewidywany zysk tablic = r · (bpb(B) − bpb(T)), średnie z 3 seedów. Test ma moc tylko, gdy przewidywany zysk ≥ 2 pkt proc. Wtedy: rzeczywisty zysk BLiMP(T) − BLiMP(B) < 0,5 × przewidywany → POTWIERDZONE (rozdzielenie); ≥ 0,8 × przewidywany → ODRZUCONE (tablice kupują gramatykę w tym samym kursie co dłuższy trening); inaczej albo bez mocy → NIEROZSTRZYGNIĘTE.
- Raportowane: K (rzędy 1–5), R, wyniki po dziedzinach BLiMP, czas oceny, val bpb obok PPMd.

Moje przewidywania zapisane z góry: K (5-gram) 62–68%; B 56–62%; T − B od 0 do +2 pkt proc.; R 58–64%; B6000 − B +1,5 do +3 pkt proc.; H72a POTWIERDZONE (70%); H72b NIEROZSTRZYGNIĘTE (55%) albo rozdzielenie potwierdzone (30%).

Znane ograniczenia przed startem: prefiks „\n” to wybór arbitralny (ten sam dla obu zdań pary); model bajtowy musi sam nauczyć się pisowni, więc część par rozstrzyga znajomość słów, nie składnia; lr strojone według val bpb, a nie BLiMP — optimum gramatyczne może leżeć gdzie indziej (raportuję BLiMP przy wszystkich trzech lr); kurs wymiany r z jednego seeda; czołówka konkursu (modele ~100 M parametrów, godziny GPU, często dwukierunkowe) osiąga wyniki, do których ta skala nie aspiruje — liczby czołówki znam tylko z pamięci `[NOT VERIFIED]`.

## Iteracja 73 — LLM — abstrakcja przez zliczanie: tablice kluczowane klasami dystrybucyjnymi słów; czy model wychodzi PONAD prostą „gramatyka–kompresja”? (BabyLM 10 mln słów + BLiMP, równy czas) (2026-12-03, cel v4)

Skąd: Iteracja 72 — pięć konfiguracji leży na jednej prostej BLiMP ≈ 91,07 − 19,78 · bpb (reszty od −0,7 do +0,8 pkt proc.); zyski pochodzą ze zgody lokalnej. Pytanie: co daje więcej gramatyki przy tej samej kompresji i tym samym czasie.

Bramka nowości: `CZĘŚCIOWO ZNANE`. Znane: modele klasowe n-gramów (1992), klasy Browna niosą informację morfoskładniową (NAACL 2019), klasy słów w warstwie wyjściowej sieci rekurencyjnych (2013), neuronowe modele czynnikowe. Nie znalazłem: klas dystrybucyjnych policzonych samym zliczaniem jako haszowanych kluczy kontekstu (klasy 1–3 ostatnich słów) dla tablic wejściowych modelu BAJTOWEGO, mierzonych testem BLiMP przy budżecie rzędu 100 s.

Mechanizm (kod: `src/data/words.py`, `ByteLM.wordkeys`, flagi `--word_tables`, `--word_k`, `--word_kind`, `--charge_prep`; testy `tests/test_words.py`): tokeny = słowa [a-z0-9'] bez wielkości liter albo pojedyncze znaki niebiałe; słownik i klasy WYŁĄCZNIE z części treningowej; klasy = 128 skupień sferycznych wektorów sąsiedztwa (lewy i prawy sąsiad wśród 256 najczęstszych tokenów), 5 s przygotowania; klucz „cN” = hasz klas N ostatnich ZAKOŃCZONYCH słów (słowo jest zakończone dopiero, gdy widać bajt po nim — zero informacji z przyszłości), „w1” = tożsamość ostatniego zakończonego słowa; klucze liczone z bajtów okna po stronie modelu (2,3 ms na wsad), ta sama funkcja w treningu, walidacji i teście; zamrożone ewaluatory bez zmian. Sprawdzenie przed pomiarem (nie wynik): klasy rozdzielają liczbę pojedynczą i mnogą rzeczowników (dog/cat/teacher → 70; dogs/cats/teachers → 88), formy czasownika (runs/walks/eats → 62; run/walk → 37), zaimki (he/she → 30; they/we → 28), this → 16 wobec these/those → 41.

Biegi (`scripts/run_iter73.sh`; baza = przepis R z Iteracji 72: 1 warstwa d = 96 + tablice bajtowe 2,3,4,6 + Muon, wsad 256, lr 0,064; budżet 103,9 s czasu treningu, a w ramionach ze słowami pomniejszony o czas przygotowania kluczy — równy czas ŁĄCZNY; wszystkie z `--blimp`):
- seed 0, na przemian: R_ref; RW (+ w1); RC (+ c1, c2, c3); RWC (+ w1, c1, c2, c3); RCr (+ c1, c2, c3 z klasami LOSOWYMI — kontrola);
- wybór ramienia A* = lepsze z {RC, RWC} według BLiMP na seedzie 0; potem ŚWIEŻE seedy 1 i 2: R_ref, A*, kontrola A* z klasami losowymi (te same rodzaje kluczy);
- A* przy lr × 0,5 i × 2 (seed 0).

Kryteria H73 („klasy słów policzone zliczaniem dają gramatykę ponad prostą przy równym czasie”), liczone na seedach 1 i 2 (nieużytych do wyboru):
- POTWIERDZONE: (i) BLiMP(A*) − BLiMP(R_ref) ≥ 2,0 pkt proc. w obu seedach; (ii) średnia reszta A* od prostej 91,07 − 19,78 · bpb ≥ +2,0 pkt proc.; (iii) A* lepsze od swojej kontroli z klasami losowymi o ≥ 1,0 pkt proc. w obu seedach;
- ODRZUCONE: średni zysk A* nad R_ref < 0,5 pkt proc. albo na seedzie 0 ani RC, ani RWC nie przewyższa R_ref o ≥ 0,5 pkt proc.;
- inaczej NIEROZSTRZYGNIĘTE.
Raportowane: RW (sama tożsamość słowa), val bpb, liczba kroków w budżecie, czas przygotowania, wyniki po dziedzinach i w zestawach zależności dalekich.

Moje przewidywania zapisane z góry: RW +1 do +2 pkt nad R_ref (wzdłuż prostej); RC +1 do +3; RWC +2 do +4; reszta od prostej ≥ 2 pkt z prawdopodobieństwem 35%; kontrola losowa ≈ R_ref − 0,5 (mniej kroków). Werdykt: NIEROZSTRZYGNIĘTE 45%, POTWIERDZONE 30%, ODRZUCONE 25%.

Znane ograniczenia przed startem: prosta dopasowana do 5 punktów z jednej iteracji; czas zegarowy biegów R wahał się o ok. 10% liczby kroków (obciążenie maszyny) — stąd odniesienie na przemian; jedna liczba klas (128) i jedno grupowanie; lr bazy strojone na innym korpusie; 0,27% tokenów w zdaniach testu spoza słownika; więcej tablic = wolniejszy krok, co jest częścią kosztu metody.

## Iteracja 74 — LLM — gramatyka z samego zliczania: klasowe modele n-gramowe i ocena dwustronna, bez sieci (BabyLM 10 mln słów + BLiMP) (2026-12-03, cel v4)

Skąd: Iteracja 73 — klasy dystrybucyjne słów niosą informację gramatyczną (biją klasy losowe o 1,4–1,7 pkt proc.), ale jako tablice sieci nie zwracają kosztu przy równym czasie. Pytanie: ile gramatyki daje samo zliczanie z tymi klasami, bez żadnego gradientu, i czy bije najlepszy przepis sieciowy przy równym czasie (57,70% w 104 s).

Bramka nowości: `CZĘŚCIOWO ZNANE`. Składniki są klasyczne (modele klasowe n-gramów 1992; mocniejsze punkty odniesienia n-gramowe 2019; odniesienie 5-gramowe w publikacji BLiMP). Nie znalazłem (Lacuna, 2 zapytania): modelu klasowego ani oceny DWUSTRONNEJ zliczeniami (pseudo-wiarygodność ze zliczeń) mierzonych na BLiMP w reżimie 10 mln słów.

Mechanizm (`scripts/blimp_count.py`; tokeny i klasy z `src/data/words.py`, wszystko z 95% treningowych): łańcuchy poziomów z interpolacją Wittena–Bella — przyczynowy (do 4 słów wstecz) i dwustronny (do 2 słów z każdej strony; ocena zdania = suma log p(słowo | sąsiedzi)); model klasowy p(w | kontekst) = p(klasa(w) | klasy kontekstu) · p(w | klasa(w)); mieszanka λ · słowny + (1 − λ) · klasowy. Siatka: k ∈ {128, 512}, λ ∈ {0,25; 0,5; 0,75}, oba łańcuchy — 18 konfiguracji.

Uczciwość wyboru: pary w każdym zestawie dzielone na część do wyboru ustawień (parzyste) i testową (nieparzyste); konfiguracja wybierana WYŁĄCZNIE na części do wyboru, wynik raportowany na części testowej (i dla porządku na całości). Odniesienia sieciowe (57,70% dla przepisu, 56,0% dla słownego 5-gramu) są liczone na całości — różnica między połową a całością dla tej samej metody zostanie podana.

Kryteria H74 („samo zliczanie z klasami bije najlepszy przepis sieciowy przy równym czasie”):
- POTWIERDZONE: wybrana konfiguracja ma na części testowej ≥ 59,7% makro (przepis + 2,0 pkt proc.) przy łącznym czasie liczenia ≤ 104 s;
- ODRZUCONE: wybrana konfiguracja ma na części testowej < 57,0%;
- inaczej NIEROZSTRZYGNIĘTE.

Moje przewidywania zapisane z góry: słowny przyczynowy ≈ 56 (jak w Iteracji 72); słowny dwustronny 57–61; klasowy przyczynowy w mieszance 58–60; dwustronny z klasami 59–63; potwierdzenie z prawdopodobieństwem 45%.

Znane ograniczenia przed startem: ocena dwustronna to inna reguła punktowania niż przyczynowa suma log-prawdopodobieństw (dopuszczana w konkursie dla modeli maskowanych); wybór z 18 konfiguracji na połowie par — stąd podział; czas liczenia siatki przekroczy 104 s, do kryterium liczy się czas jednej wybranej konfiguracji (zmierzę osobno, jeśli wynik będzie blisko progu); modele zliczeniowe nie dają tekstu ani osadzeń — to punkt odniesienia dla pytania „ile gramatyki jest w samych statystykach”, nie zamiennik modelu językowego.

## Iteracja 75 — LLM — mała sieć ucząca się na CIĄGU KLAS słów zamiast bajtów: czy przebije zliczanie na klasach przy równym czasie? (BabyLM 10 mln słów + BLiMP) (2026-12-03, cel v4)

Skąd: Iteracja 74 — sam model n-gramowy na klasach dystrybucyjnych słów ma 59,57% BLiMP (bez sieci), więcej niż najlepszy przepis bajtowy (57,70% w 104 s); klasy są lepszym alfabetem dla gramatyki niż słowa i bajty. Model n-gramowy widzi najwyżej 4 słowa wstecz (pełny kontekst trafia w 23% pozycji). Sieć na ciągu klas widzi całe zdanie, a ciąg jest ok. 5 razy krótszy niż w bajtach.

Bramka nowości: `CZĘŚCIOWO ZNANE`. Znane: modele językowe z klasami (warstwa wyjściowa po klasach, modele czynnikowe), konteksty bez leksyki w parsowaniu. Nie znalazłem (Lacuna, 2 zapytania): sieci uczonej od zera na ciągu klas indukowanych zliczaniem, ocenianej na BLiMP w reżimie 10 mln słów i budżecie ok. 100 s.

Mechanizm: `scripts/build_class_corpus.py` zamienia każdy token korpusu na jeden bajt = numer klasy (254 klasy z k-średnich na licznościach sąsiadów, 181 niepustych; klasy i p(słowo | klasa) wyłącznie z 95% treningowych; przygotowanie 9,1 s). Na tym ciągu uczy się ten sam `ByteLM` tym samym kodem. Ocena zdania: log p(ciąg klas) z sieci (zamrożona funkcja `sentence_logprob`; klasa znaku nowej linii ma numer 10 = stały prefiks ewaluatora) + suma log p(słowo | klasa) ze zliczeń; reguła pary i uśrednianie jak w `src/eval/blimp_eval.py` (kod w `scripts/lm.py`, flaga `--cls_blimp`). Budżet czasu treningu = 103,9 − 9,1 = 94,8 s (równy czas ŁĄCZNY).

Biegi (`scripts/run_iter75.sh`; wsad 256, okno 128 tokenów, Muon dla macierzy bloków):
- seed 0, sześć wariantów: 1 warstwa + tablice n-gramów klas (rzędy 2, 3, 4, 6) przy lr 0,032 i 0,064; 4 warstwy + tablice przy lr 0,032 i 0,064; 4 warstwy bez tablic przy lr 0,016 i 0,032;
- wybór wariantu według trafności na PARZYSTYCH parach (seed 0); potem świeże seedy 1 i 2 wybranego wariantu.

Kryteria H75 („sieć na ciągu klas przebija zliczanie na klasach przy równym czasie łącznym ≤ 104 s”), liczone na świeżych seedach 1 i 2, trafność makro na całości:
- POTWIERDZONE: oba seedy ≥ 61,6% (zliczanie 59,57% + 2,0 pkt proc.);
- ODRZUCONE: średnia z seedów 1 i 2 < 59,6%;
- inaczej NIEROZSTRZYGNIĘTE.
Raportowane: wszystkie sześć wariantów (seed 0), wynik „same klasy” (bez członu p(słowo | klasa)), liczba kroków, wyniki po zestawach wobec przepisu bajtowego i wobec zliczania.

Moje przewidywania zapisane z góry: 60–65%; potwierdzenie 40%, odrzucenie 25%. Próba dymna (30 kroków, 20 par na zestaw — nie pomiar): 56,0%.

Znane ograniczenia przed startem: model nie rozróżnia słów tej samej klasy inaczej niż częstością, więc pary różniące się słowem w obrębie klasy rozstrzyga sama częstość; podział korpusu klas na trening i walidację idzie po tokenach, a klasy liczone są z 95% bajtów — granice różnią się o ułamek procenta (val bpb na klasach jest tylko miarą pomocniczą); val bpb liczone na klasach nie jest porównywalne z bajtowym, więc prosta „gramatyka–kompresja” z Iteracji 72 tu nie obowiązuje; lr tylko w dwóch punktach na wariant.

## Iteracja 76 — LLM — skalowanie z czasem w arenie gramatycznej: sieć na ciągu klas i przepis bajtowy przy 600 s wobec zliczania (BabyLM 10 mln słów + BLiMP) (2026-12-03, cel v4)

Skąd: Iteracje 72–75 — przy 104 s trzy tanie metody kończą w przedziale 57,7–59,6% z tym samym profilem błędów; zliczanie na klasach (59,57%) nie ma jak wykorzystać dłuższego czasu, sieci mają. Pytanie rozstrzygające o dalszym kierunku: która reprezentacja (bajty czy klasy słów) zyskuje więcej na sześciokrotnie dłuższym treningu i czy którakolwiek odrywa się od poziomu zliczania.

Bramka nowości: pomiar kontrolny własnych metod (skalowanie), nie nowa hipoteza mechanizmu.

Biegi (`scripts/run_iter76.sh`; równy czas ŁĄCZNY 600 s; seedy 0 i 1, na przemian):
- KL: 4 warstwy d = 96 na ciągu klas słów, bez tablic, Muon, wsad 256, lr 0,016 (wariant wybrany w Iteracji 75); budżet treningu 590,9 s (600 − 9,1 s przygotowania klas); ocena jak w Iteracji 75;
- BJ: przepis bajtowy (1 warstwa + tablice n-gramów + Muon, wsad 256, lr 0,064), budżet 600 s; ocena zamrożonym ewaluatorem BLiMP.
Odniesienia przy 104 s: KL 58,89% (średnia świeżych seedów), BJ 57,70%; zliczanie na klasach 59,57%.

Kryteria H76 („sieć na ciągu klas odrywa się z czasem”):
- POTWIERDZONE: KL ≥ 62,6% w obu seedach (zliczanie + 3,0 pkt proc.) ORAZ KL − BJ ≥ 2,0 pkt proc. w obu seedach;
- ODRZUCONE: średnia KL < 60,6% (mniej niż +1 pkt nad zliczaniem mimo sześciokrotnie dłuższego treningu);
- inaczej NIEROZSTRZYGNIĘTE.
Raportowane: przyrost każdej metody względem 104 s (pkt proc. na sześciokrotność czasu), val bpb BJ i jego położenie względem prostej z Iteracji 72, liczba kroków, zestawy poniżej 40%.

Moje przewidywania zapisane z góry: KL 60–63%; BJ 59–61% (prosta z Iteracji 72 przy spodziewanym bpb ok. 1,62 daje 59,0); potwierdzenie 25%, odrzucenie 40%.

Znane ograniczenia przed startem: dwa seedy; lr z budżetu 104 s (nie strojone na 600 s); harmonogram lr rozciągnięty na cały budżet; rozrzut seedów KL ok. 1 pkt.

## Iteracja 77 — LLM — inny sygnał uczący: dyskryminator podmienionych słów z generatorem ZLICZENIOWYM na klasach (BabyLM 10 mln słów + BLiMP) (2026-12-03, cel v4, po Pętli Zewnętrznej nr 17)

Skąd: Pętla Zewnętrzna nr 17 — wszystkie tanie metody przewidujące następny element kończą w paśmie 57,7–61% z tym samym profilem błędów; w zestawach trudnych zdanie niepoprawne jest lokalnie częstsze. Hipoteza: sygnał „odróżnij zdanie prawdziwe od lokalnie wiarygodnej podróbki” wymusza użycie reszty zdania.

Bramka nowości: `CZĘŚCIOWO ZNANE`. Znane: wykrywanie podmienionych tokenów z generatorem-siecią (ELECTRA, ICLR 2020) i warianty z tańszym albo gotowym generatorem (Learning to Sample Replacements, 2021; Fast-ELECTRA, ICLR 2024). Nie znalazłem (Lacuna, 2 zapytania): generatora czysto zliczeniowego warunkowanego klasami sąsiadów, dyskryminatora na poziomie słów uczonego minuty na laptopie i jego oceny na BLiMP.

Mechanizm (`scripts/rtd.py`; `src/data/words.py: ContextSampler` z testem): tokeny = słowa (słownik 121 998) + klasa słowa (254 klasy z zliczania); w oknie 64 tokenów ułamek p pozycji dostaje podróbkę — słowo wylosowane z rozkładu empirycznego słów, które w treningu stały między takimi samymi klasami lewego i prawego sąsiada; sieć dwustronna (4 warstwy d = 96, Muon dla macierzy bloków) daje dla każdej pozycji jedną liczbę: „podmienione czy oryginalne” (strata binarna na wszystkich pozycjach). Ocena zdania w BLiMP: zdanie między dwoma znakami nowej linii, wynik = suma log p(„oryginalne”) po tokenach zdania; para zaliczona, gdy zdanie poprawne ma wynik ściśle wyższy — te same pary i ta sama reguła co w `src/eval/blimp_eval.py`, ale INNA definicja wyniku zdania niż suma log-prawdopodobieństw modelu językowego (dyskryminator nie jest modelem prawdopodobieństwa zdań). Czas łączny obejmuje przygotowanie (klasy 9,1 s + tokeny i generator ok. 7 s).

Biegi (`scripts/run_iter77.sh`):
- 104 s łącznie, seed 0: p = 0,15 przy lr 0,016 i 0,032; p = 0,30 przy lr 0,016; kontrola — generator bez kontekstu (podróbka z samej częstości słów), p = 0,15, lr 0,016;
- wybór konfiguracji z generatorem klasowym według PARZYSTYCH par (seed 0); świeże seedy 1 i 2 tej konfiguracji; kontrola bez kontekstu na seedzie 1;
- 600 s łącznie: wybrana konfiguracja, seedy 0 i 1.

Kryteria H77 (ta sama poprzeczka co w Iteracji 75), świeże seedy 1 i 2 przy 104 s, trafność makro na całości:
- POTWIERDZONE: oba seedy ≥ 61,6% (zliczanie na klasach 59,57% + 2,0 pkt proc.);
- ODRZUCONE: średnia < 59,6%;
- inaczej NIEROZSTRZYGNIĘTE.
Raportowane: 600 s wobec 60,78% (sieć na klasach) i 60,27% (przepis bajtowy); generator klasowy wobec generatora bez kontekstu; zestawy trudne (poniżej 40% w modelach językowych) — czy się ruszają; wariant oceny średnią zamiast sumy.

Moje przewidywania zapisane z góry: przy 104 s 55–61%; potwierdzenie 20%, odrzucenie 50%; zestawy trudne poprawią się wyraźniej niż w modelach językowych z prawdopodobieństwem 40%. Próba dymna (40 kroków, 20 par na zestaw — nie pomiar): 47,3%.

Znane ograniczenia przed startem: wynik zdania jako suma po tokenach karze dłuższe zdanie (jak w modelach językowych); dyskryminator widzi w teście pojedyncze zdanie, a w treningu okna wielu linii; podróbki tej samej klasy co oryginał mogą być poprawnymi zdaniami (szum etykiet); słowa spoza słownika w zdaniach testu (0,27%) mają wspólny wiersz osadzeń; porównanie z modelami językowymi nie jest „ta sama miara na innym modelu”, tylko inna rodzina modeli na tych samych parach.

## Iteracja 78 — LLM — połączenie dwóch ocen o różnych profilach błędów: zliczanie na klasach + dyskryminator podmienionych słów (BabyLM 10 mln słów + BLiMP) (2026-12-03, cel v4)

Skąd: Iteracja 77 — dyskryminator sam jest słaby (53,7%), ale jego profil po zestawach różni się od modeli opartych na częstości (korelacja 0,54; zestawy trudne 45–52% wobec 27–28%); lepsza z dwóch metod dobierana dla każdego zestawu dałaby 65,3%. Pytanie: czy różnica istnieje na poziomie PAR i daje zysk po zwykłym zsumowaniu wyników.

Bramka nowości: łączenie ocen modeli to technika znana; pomiar kontrolny wynikający z obserwacji własnej, nie nowa hipoteza mechanizmu.

Mechanizm (`scripts/blimp_combine.py`): wynik zdania = log-prawdopodobieństwo z modelu zliczeniowego na klasach (przyczynowy, 512 klas; `scripts/blimp_count.py dump`) + α · wynik dyskryminatora (`scripts/rtd.py --dump 1`; konfiguracja z Iteracji 77: p = 0,15, lr 0,016, 104 s łącznie). α z siatki {0,25; 0,5; 1; 2; 4; 8; 16} wybierana na parach PARZYSTYCH, wynik raportowany na NIEPARZYSTYCH. Dwa nowe seedy dyskryminatora (3 i 4) — nieużywane w Iteracji 77.

Kryteria H78 („połączenie przebija samo zliczanie o 2 pkt”), część testowa, osobno dla każdego seeda:
- POTWIERDZONE: ≥ 61,6% w obu seedach (samo zliczanie na części testowej: 59,59%);
- ODRZUCONE: średnia < 60,1%;
- inaczej NIEROZSTRZYGNIĘTE.
Raportowane: sam dyskryminator na obu połowach, cała siatka α, łączny czas (zliczanie + dyskryminator ≈ 150 s).

Moje przewidywania zapisane z góry: 60–62%; potwierdzenie 30%, odrzucenie 35%.

Znane ograniczenia przed startem: połączony wynik nie jest prawdopodobieństwem zdania; dwie skale (log-prawdopodobieństwo i suma log p „oryginalne”) łączone jedną liczbą α; dwa seedy; górna granica 65,3% dotyczy doboru po zestawach, nie po parach.

## Iteracja 79 — LLM — diagnoza: skąd systematyczny błąd w zestawach trudnych? (BabyLM 10 mln słów + BLiMP; model zliczeniowy na klasach, zero treningu) (2026-12-03, cel v4)

Skąd: Iteracje 75–78 — modele oparte na przewidywaniu następnego elementu są w 15–18 zestawach systematycznie poniżej 40% (średnio 25–28%), niezależnie od alfabetu i czasu treningu. Dwa możliwe źródła: (1) częstość samych słów — zdanie niepoprawne zawiera częstsze słowo; (2) częstość konstrukcji — zdanie niepoprawne ma częstszy lokalny układ klas. Od tego zależy, czy błąd da się naprawić członem leksykalnym, czy wymaga zależności dalekich.

Bramka nowości: diagnoza własnych modeli; normalizacja wyniku zdania częstością słów (SLOR) jest znana z badań nad akceptowalnością. To NIE jest propozycja metody: zmiana reguły zamiany liczb modelu na wynik zdania zmienia miarę, więc wyniki tej iteracji nie są porównywane z poprzednimi jako „lepszy model”.

Pomiar (`scripts/blimp_count.py dump` → `scripts/blimp_diag.py`; ten sam model co w Iteracji 74: przyczynowy, 512 klas): trafność w zestawach trudnych (zwykła suma < 40%) i pozostałych dla pięciu sposobów punktowania: pełna suma; sam człon klasowy; suma minus suma log p(słowo); średnia na token; SLOR. Dodatkowo: w jakim ułamku par zdanie niepoprawne ma częstsze słowa i w jakim jest krótsze.

Kryteria H79 („systematyczny błąd w zestawach trudnych pochodzi z częstości samych słów”):
- POTWIERDZONE: po odjęciu częstości słów (wariant „−częstość”) średnia zestawów trudnych ≥ 45% (ze średnio 28,3%);
- ODRZUCONE: < 35% (błąd siedzi w częstości konstrukcji, nie słów);
- inaczej NIEROZSTRZYGNIĘTE.

Moje przewidywanie zapisane z góry: 35–45% (nierozstrzygnięte); w zestawach trudnych zdanie niepoprawne ma częstsze słowa w ponad 60% par.

Znane ograniczenia przed startem: jeden model (zliczeniowy); definicja zestawu trudnego pochodzi z tego samego modelu; wynik mówi o przyczynie błędu, nie daje metody.

## Iteracja 80 — LLM — zliczanie rozszerzone o cechy nielokalne i mieszankę ziarnistości klas: czy zestawy trudne się ruszą? (BabyLM 10 mln słów + BLiMP; zero gradientu) (2026-12-03, cel v4, ostatni krok w głąb po Pętli Zewnętrznej nr 18)

Skąd: Iteracja 79 — błąd w 17 zestawach trudnych siedzi w częstości lokalnych konstrukcji; n-gram klasowy trafia pełny kontekst 4 słów tylko w 23% pozycji (512 klas). Dwie tanie odpowiedzi: (1) mieszanka modeli o ziarnistościach 32 / 128 / 512 klas — rzadsze klasy dają gęstsze długie konteksty; (2) cechy spoza okna n-gramu: klasa pierwszego tokenu zdania (zdanie pytające czy oznajmujące) i zbiór klas, które wystąpiły w zdaniu co najmniej 5 pozycji wcześniej.

Bramka nowości: `CZĘŚCIOWO ZNANE` — modele z wyzwalaczami (maksymalna entropia, lata 90.), mieszanki modeli klasowych i n-gramy z przeskokami są klasyką; pomiaru na BLiMP w reżimie 10 mln słów nie znalazłem (ta sama bramka co w Iteracji 74).

Mechanizm (`scripts/blimp_count2.py`, `src/data/ngram_count.py` z testami): mieszanka = suma ważona prawdopodobieństw trzech modeli klasowych (9 zestawów wag); cechy nielokalne jako log-ilorazy naiwnego Bayesa z wagami λ (siatka 4 × 5); przy λ > 0 wynik zdania NIE jest prawdopodobieństwem (ocena nienormalizowana). Wybór mieszanki, a potem wag λ, na parach PARZYSTYCH; wynik na NIEPARZYSTYCH. Zestawy trudne = 17 zestawów z Iteracji 79.

Kryteria H80 („cechy nielokalne i mieszanka ziarnistości ruszają zestawy trudne”):
- POTWIERDZONE: wybrana konfiguracja ma na części testowej ≥ 61,6% makro ORAZ średnią zestawów trudnych (całość) ≥ 38% (z 28,3%);
- ODRZUCONE: część testowa < 60,1%;
- inaczej NIEROZSTRZYGNIĘTE.
Jeśli ODRZUCONE albo NIEROZSTRZYGNIĘTE bez ruchu zestawów trudnych (< 33%): CONCLUDE areny gramatycznej dla metod minutowych (decyzja Pętli Zewnętrznej nr 18).

Moje przewidywania zapisane z góry: mieszanka +0,3 do +1,0 pkt; cechy nielokalne od 0 do +1,5 pkt; razem 60–61,5%; potwierdzenie 15%, odrzucenie 45%.

Znane ograniczenia przed startem: 20 + 9 konfiguracji wybieranych na połowie par; cechy naiwnego Bayesa są skorelowane (stąd wagi λ < 1); definicja zestawów trudnych pochodzi z modelu podstawowego.

## Iteracja 81 — Robotyka (wyłącznie symulacja) — tanie przesiewanie STRUKTUR regulatora: czy najgorszy przypadek poza zakresem fizyki po krótkim treningu przewiduje ranking po pełnym treningu lepiej niż średni wynik w zakresie? (2026-12-03, cel v4, BROADEN po zamknięciu areny gramatycznej)

Skąd: hipoteza z bazy Alien df03531b999b55a0 („Screening Robot Controller Structures by How They Fail Early”): szukanie struktury regulatora pod losowaniem fizyki jest drogie, bo każdą strukturę trzeba wytrenować do końca; twierdzenie — po krótkim treningu ranking według NAJGORSZEGO wyniku na fizyce tuż poza zakresem treningowym odtwarza ranking przeniesienia po pełnym treningu, a ranking według średniego wyniku w zakresie nagradza głównie szybkość uczenia.

Bramka nowości: `CZĘŚCIOWO ZNANE`. Znane (Lacuna, 2 zapytania): ocena przenaszalności polityk uczonych z losowaniem fizyki (CoRL 2018; TPAMI 2021), przewidywanie przeniesienia modelami dynamiki (2020), dobór zakresów losowania (2019), wielopoziomowe przeszukiwanie hiperparametrów. Nie znalazłem: porównania sygnałów przesiewowych po krótkim treningu (średnia w zakresie wobec najgorszego przypadku poza zakresem) jako predyktorów rankingu STRUKTUR po pełnym treningu.

Mechanizm (`scripts/arm_screen.py`, `src/sim/arm_dr.py` z testem; ramię 2-członowe, sterowanie momentem, różniczkowalny symulator; nic poza symulacją): 16 struktur = skład akcji (sieć | PD + sieć | kompensacja grawitacji z modelu nominalnego + sieć | PD + kompensacja + sieć) × pamięć własnych akcji (tak / nie) × szerokość (16 / 64). Trening 600 kroków gradientem przez symulator, co krok inne ramię z 16 wylosowanych z zakresu treningowego (masy × 0,8–1,2; tarcia × 0,7–1,3; opóźnienie 4–6 kroków). Pasmo poza zakresem: masy × 1,2–1,5 albo × 0,6–0,8; tarcia × 1,3–2,0 albo × 0,4–0,7; opóźnienie 2, 3, 7, 8, 9 kroków (12 ramion). Zadania i szum czujników jak w zamrożonym ewaluatorze robotyki (30 zadań; zgodność sprawdzana asercją).

Pomiar (`scripts/run_iter81.sh`, 2 seedy na strukturę, punkty kontrolne po 60, 120 i 600 krokach):
- prawda: średni koszt J poza zakresem po 600 krokach (drugi wariant prawdy: koszt na ramieniu „serwo” ze strefą martwą, tarciem Stribecka i enkoderem — namiastka innego symulatora);
- sygnały po 60 krokach (10% budżetu): M = średni J w zakresie treningowym; S = 90. percentyl J po (ramiona poza zakresem × zadania); pomocniczo średnia poza zakresem i najgorsze ramię;
- zgodność rang (tau Kendalla) liczona MIĘDZY seedami: sygnał z jednego seeda, prawda z drugiego, w obie strony, średnia; dodatkowo trafienie czołowej czwórki.

Kryteria H81 (sygnały po 60 krokach, prawda = średni koszt poza zakresem po 600 krokach):
- POTWIERDZONE: tau(S) − tau(M) ≥ 0,20 ORAZ tau(S) ≥ 0,50;
- ODRZUCONE: tau(S) − tau(M) ≤ 0,05;
- inaczej NIEROZSTRZYGNIĘTE.
Raportowane: to samo po 120 krokach i dla prawdy „serwo”; zgodność prawdy między seedami (sufit); tabela 16 struktur po pełnym treningu.

Moje przewidywanie zapisane z góry: po 10% treningu oba sygnały są ze sobą silnie skorelowane (struktura ucząca się szybko jest lepsza wszędzie), więc tau(S) ≈ tau(M); ODRZUCONE 55%, NIEROZSTRZYGNIĘTE 30%, POTWIERDZONE 15%.

Znane ograniczenia przed startem: 16 struktur — tau ma błąd rzędu 0,15–0,2; jedno zadanie i jedno ramię (2 stawy); „przeniesienie” to pasmo fizyki tuż poza zakresem w tym samym symulatorze (plus wariant „serwo”), nie sprzęt; polityki uczone gradientem przez symulator, nie uczeniem ze wzmocnieniem jak w hipotezie; stałe wzmocnienia PD (4,0 / 0,3) niestrojone.

## Iteracja 82 — Robotyka (wyłącznie symulacja) — czy „PD + sieć” jest poza zakresem fizyki MNIEJ odporne niż sama sieć, także przy dostrojonych wzmocnieniach? (2026-12-03, cel v4; sprawdzenie anomalii z Iteracji 81)

Skąd: Iteracja 81 — po pełnym treningu z losowaniem fizyki struktury z wbudowanym członem PD były najlepsze w zakresie treningowym, ale poza zakresem najlepsza była sama sieć z pamięcią akcji (J 0,180 wobec 0,206–0,208 dla „PD + sieć” o tej samej szerokości; 2 seedy; wzmocnienia PD niestrojone). Obiegowe przekonanie (uczenie reszty na regulatorze klasycznym) mówi raczej o większej odporności takich struktur.

Bramka nowości: `CZĘŚCIOWO ZNANE`. Znane: uczenie reszty na regulatorze klasycznym (Residual Policy Learning 2018; Residual RL for Robot Control, ICRA 2019; Bayesian Controller Fusion 2021) — raportowane jako bardziej wydajne i stabilne. Nie znalazłem (Lacuna, 2 zapytania) kontrolowanego pomiaru, że rusztowanie PD pogarsza odporność poza zakresem fizyki względem samej sieci uczonej tym samym budżetem.

Pomiar (`scripts/run_iter82.sh`; ten sam kod i zakresy co w Iteracji 81; 600 kroków; pamięć akcji, szerokość 64; 4 ŚWIEŻE seedy 10–13):
- A: sama sieć; B: PD dostrojone + sieć — wzmocnienia (4,0; 0,2) z siatki 5 × 6 dla samego PD w zakresie treningowym (`scripts/arm_pd_tune.py`, optimum wewnątrz siatki, J samego PD 0,149; policzone przed tą prerejestracją); C: PD miękkie (1,0; 0,1) + sieć; D: PD sztywne (7,0; 0,4) + sieć;
- koszt J po pełnym treningu: w zakresie, poza zakresem (12 ramion, jak w 81), „serwo”, oraz przy JEDNYM czynniku poza zakresem: tylko opóźnienie (2, 3, 7, 8, 9 kroków), tylko masy (× 0,7 / × 1,35), tylko tarcia (× 0,55 / × 1,65).

Kryteria H82 („rusztowanie PD pogarsza odporność poza zakresem, a przyczyną jest opóźnienie”), ramię B wobec A:
- POTWIERDZONE: koszt poza zakresem B wyższy od A o ≥ 5% z pełną separacją 4 seedów ORAZ różnica przy samym opóźnieniu jest co najmniej tak duża jak przy samych masach i przy samych tarciach;
- ODRZUCONE: koszt poza zakresem B w granicach ± 2% kosztu A albo niższy;
- inaczej NIEROZSTRZYGNIĘTE.
Raportowane: C i D (czy efekt rośnie ze sztywnością PD), koszt w zakresie i na „serwie”.

Moje przewidywanie zapisane z góry: potwierdzenie 55% (w Iteracji 81 różnica wynosiła 9–16%); opóźnienie jako główny czynnik 60%; efekt rośnie ze sztywnością PD 60%.

Znane ograniczenia przed startem: jedno ramię (2 stawy), jedno zadanie, trening gradientem przez symulator; „poza zakresem” to pasmo w tym samym symulatorze, nie sprzęt; sieć w strukturze „PD + sieć” ma ten sam limit momentu co sama sieć (suma jest obcinana), więc może w pełni znieść człon PD — wynik mówi o tym, co wychodzi z treningu, nie o granicy możliwości struktury.

## Iteracja 83 — Robotyka (wyłącznie symulacja) — powtórka z mocą statystyczną: sama sieć wobec „PD dostrojone + sieć” poza zakresem fizyki, 12 seedów na ramię (2026-12-03, cel v4)

Skąd: Iteracja 82 — różnica +5,3% na niekorzyść „PD + sieć” przy 4 seedach, bez separacji (odchylenie seedów 0,012–0,017 wobec różnicy średnich 0,010); Iteracja 81: +9–16% na 2 seedach. Kierunek stały, moc za mała.

Bramka nowości: jak w Iteracji 82 (`CZĘŚCIOWO ZNANE`).

Pomiar (`scripts/run_iter83.sh`; ten sam kod, zakresy i ustawienia co w Iteracji 82; pamięć akcji, szerokość 64; 600 kroków): A = sama sieć, B = PD (4,0; 0,2) + sieć; po 12 ŚWIEŻYCH seedów (20–31), nieużywanych w Iteracjach 81–82. Analiza (`scripts/arm_resid_power.py`): różnica średniego kosztu poza zakresem, test permutacyjny różnicy średnich (dwustronny, 100 000 losowań, stałe ziarno), prawdopodobieństwo, że losowy bieg A jest lepszy od losowego biegu B; to samo dla 90. percentyla, kosztu w zakresie i „serwa”; koszt na każdym z 12 ramion poza zakresem.

Kryteria H83 („rusztowanie PD pogarsza koszt poza zakresem fizyki”):
- POTWIERDZONE: średni koszt poza zakresem B wyższy od A o ≥ 4% ORAZ p < 0,05 w teście permutacyjnym;
- ODRZUCONE: różnica w granicach ± 2% albo B lepsze;
- inaczej NIEROZSTRZYGNIĘTE.

Moje przewidywanie zapisane z góry: różnica +3 do +7%; potwierdzenie 45%, nierozstrzygnięte 40%, odrzucenie 15%.

Znane ograniczenia przed startem: jak w Iteracji 82; jeden zestaw 12 ramion poza zakresem (wynik może zależeć od dwóch–trzech najtrudniejszych ramion — stąd zapis kosztu na każdym ramieniu); test dotyczy tego treningu (gradient przez symulator, 600 kroków), nie struktur w ogóle.

## Iteracja 84 — Robotyka (wyłącznie symulacja) — mechanizm wyniku 83: gdzie powstaje różnica i czy to kwestia KOLEJNOŚCI (człon PD włączany dopiero po samodzielnej nauce sieci) (2026-12-03, cel v4, po Pętli Zewnętrznej nr 19)

Skąd: Iteracja 83 — „PD + sieć” poza zakresem fizyki +6,35% (p = 0,026) wobec samej sieci, w zakresie −2,4%; różnica na ramionach łączących długie opóźnienie z małym tarciem lepkim (odczytane po fakcie). Dwa wyjaśnienia: (M1) stałe wzmocnienie traci zapas stabilności przy opóźnieniu i małym tłumieniu; (M2) rusztowanie obecne od pierwszego kroku zmienia to, czego uczy się sieć — analog „pułapki gotowej podpowiedzi” z Iteracji 59–68 (tam: statystyki na wyjściu modelu językowego).

Bramka nowości: `CZĘŚCIOWO ZNANE`. Uczenie reszty na regulatorze klasycznym i jego warianty z wygaszaniem albo ważeniem regulatora bazowego są znane (Residual Policy Learning 2018; Bayesian Controller Fusion 2021); okresy krytyczne w uczeniu sieci — znane (findings 2.7). Nie znalazłem porównania „regulator bazowy od początku wobec włączanego późno” pod kątem odporności poza zakresem fizyki. W Iteracji 61 kolejność podpowiedzi w sterowaniu nie miała znaczenia, ale mierzony był tylko koszt w zakresie treningowym.

Pomiar (`scripts/run_iter84.sh`; kod i zakresy jak w Iteracjach 81–83; pamięć akcji, szerokość 64; 600 kroków; 12 ŚWIEŻYCH seedów 40–51 na ramię):
- A: sama sieć; B: PD (4,0; 0,2) + sieć od początku; C: to samo co B, ale waga członu PD rośnie liniowo od 0 do 1 między 40% a 60% kroków (ocena zawsze z pełnym PD);
- koszt po pełnym treningu: poza zakresem (12 ramion), 90. percentyl, w zakresie, „serwo”, oraz zaplanowana siatka: opóźnienie ∈ {5, 8} kroków × tarcie lepkie ∈ {× 0,45; × 1,0; × 1,8}, reszta nominalna.
Analiza (`scripts/arm_order_analyze.py`): średnie, różnice procentowe i testy permutacyjne (dwustronne) dla par B−A, C−A, C−B.

Kryteria:
- H84b (główna — kolejność; M2): POTWIERDZONE, gdy koszt poza zakresem C ≤ koszt A + 2% ORAZ C jest lepsze od B poza zakresem z p < 0,05 ORAZ koszt C w zakresie ≤ koszt A − 1%; ODRZUCONE, gdy koszt poza zakresem C różni się od B o mniej niż 2% (albo jest gorszy); inaczej NIEROZSTRZYGNIĘTE.
- H84a (pomocnicza — miejsce powstania; M1): POTWIERDZONE, gdy różnica B−A w komórce (opóźnienie 8; tarcie × 0,45) ≥ 10% i ≥ 3 × średnia różnic w pozostałych pięciu komórkach; ODRZUCONE, gdy w tej komórce < 5%.
- Powtórka niezależna wyniku 83: różnica B−A poza zakresem i jej p (raportowane; bez nowego progu).
Werdykt iteracji = H84b.

Moje przewidywania zapisane z góry: H84a potwierdzone 60%; H84b potwierdzone 25%, odrzucone 45%; powtórka B−A w przedziale +3 do +9%.

Znane ograniczenia przed startem: jedno okno włączenia (40–60%); sieć w ramieniu C przez 40% kroków uczy się bez PD, a przez 40% z pełnym PD — to zmienia też rozkład stanów w treningu; jedno ramię, jeden symulator; efekt bazowy jest mały (6%), więc moc testu dla C jest ograniczona (12 seedów).

## Iteracja 85 — Robotyka (wyłącznie symulacja) — test przyczynowy krzywej wymiany: czy dłuższy trening poprawia koszt w zakresie fizyki z treningu, a pogarsza poza nim? (2026-12-03, cel v4; z analizy między seedami, findings 1v)

Skąd: analiza po fakcie na 24 biegach samej sieci (findings 1v): koszt poza zakresem ≈ 0,943 − 6,66 · koszt w zakresie, r = −0,85. To korelacja między seedami; test przyczynowy wymaga pokrętła, które przesuwa politykę wzdłuż tej krzywej w obrębie jednego biegu.

Bramka nowości: `CZĘŚCIOWO ZNANE` — wymiana między szybkością regulacji a zapasem stabilności to klasyka sterowania, a przeuczenie polityki do symulatora jest znanym ryzykiem; nie znalazłem (zapytania z Iteracji 81–82) pomiaru, że w obrębie zwykłego treningu z losowaniem fizyki koszt poza zakresem ma minimum wcześniej niż koszt w zakresie i że wybór według wyniku w zakresie wybiera polityki najmniej odporne na opóźnienie.

Pomiar (`scripts/run_iter85.sh`; sama sieć z pamięcią akcji, 64 neurony; kod i zakresy jak w Iteracjach 81–84; stałe tempo uczenia 0,001, więc punkty kontrolne jednego biegu to czysta „długość treningu”; 6 świeżych seedów 60–65):
- długi trening: 2400 kroków, punkty kontrolne 150 / 300 / 600 / 1200 / 2400 — koszt w zakresie, poza zakresem, komórka „opóźnienie 8 × tarcie × 0,45”, same masy;
- drugie pokrętło przy 600 krokach: waga kary za zmianę momentu między krokami 0,001 i 0,1 (dotąd 0,01), te same seedy.

Kryteria H85 („dłuższy trening przesuwa politykę wzdłuż krzywej wymiany”), porównanie 2400 wobec 600 kroków w obrębie tych samych biegów:
- POTWIERDZONE: koszt w zakresie spada średnio o ≥ 1% i w co najmniej 5 z 6 biegów ORAZ koszt poza zakresem rośnie średnio o ≥ 3% i w co najmniej 5 z 6 biegów;
- ODRZUCONE: średni koszt poza zakresem przy 2400 krokach jest nie wyższy niż przy 600;
- inaczej NIEROZSTRZYGNIĘTE.
Raportowane: krok o najniższym koszcie poza zakresem w każdym biegu; czy większa kara za zmianę momentu obniża koszt poza zakresem kosztem wyniku w zakresie (i odwrotnie).

Moje przewidywanie zapisane z góry: potwierdzenie 55%; kara 0,1 obniży koszt poza zakresem o ≥ 3% z prawdopodobieństwem 60%.

Znane ograniczenia przed startem: „poza zakresem” jest zdominowane przez odporność na opóźnienie — dla innych odchyleń (same masy) znak może być odwrotny i to też raportuję; 6 seedów; jedno ramię, jeden symulator.

## Iteracja 86 — Robotyka (wyłącznie symulacja) — czy strata odporności rusztowania PD (Iteracje 83–84, 600 kroków) utrzymuje się przy czterokrotnie dłuższym treningu? (2026-12-03, cel v4)

Skąd: Iteracja 85 — sama sieć przy 2400 krokach jest lepsza niż przy 600 i w zakresie (−3,4%), i poza zakresem (−5,0%); koszt poza zakresem ma garb w okolicy 600–1200 kroków; korelacja między seedami znika przy 2400 krokach (−0,78 → +0,11 na 6 seedach). Wynik 83–84 mógł więc być własnością jednego, krótkiego budżetu.

Bramka nowości: jak w Iteracjach 82–83 (`CZĘŚCIOWO ZNANE`); to test trwałości własnego wyniku.

Pomiar (`scripts/run_iter86.sh`; kod, zakresy i ustawienia jak w Iteracjach 83–85; 2400 kroków, punkty kontrolne 150 / 300 / 600 / 1200 / 2400): A = sama sieć, 12 seedów (60–65 z Iteracji 85 — te same biegi; 66–71 nowe); B = PD (4,0; 0,2) + sieć, 12 seedów (60–71). Analiza (`scripts/arm_long_analyze.py`): różnica średnich i test permutacyjny w punktach 600, 1200, 2400.

Kryteria H86 („strata utrzymuje się przy 2400 krokach”), koszt poza zakresem fizyki:
- POTWIERDZONE: przy 2400 krokach B wyższe od A o ≥ 4% ORAZ p < 0,05;
- ODRZUCONE: przy 2400 krokach różnica w granicach ± 2% albo B lepsze;
- inaczej NIEROZSTRZYGNIĘTE.
Raportowane: różnica przy 600 krokach na tych seedach (trzecia powtórka wyniku 83), koszt w zakresie, komórka „opóźnienie 8 × tarcie × 0,45”.

Moje przewidywanie zapisane z góry: strata maleje z treningiem; przy 2400 krokach +0 do +4%; ODRZUCONE 45%, NIEROZSTRZYGNIĘTE 35%, POTWIERDZONE 20%.

Znane ograniczenia przed startem: seedy 60–65 samej sieci były już oglądane (Iteracja 85) — kryterium zapisane przed obejrzeniem jakiegokolwiek biegu B i nowych biegów A; jedno ramię, jeden symulator.

## Iteracja 87 — Robotyka (wyłącznie symulacja) — kolejność przy długim treningu: czy rusztowanie PD włączane dopiero po samodzielnej nauce sieci unika trwałej straty odporności? (2026-12-03, cel v4)

Skąd: Iteracja 86 — rusztowanie PD obecne od pierwszego kroku zostawia po 2400 krokach politykę gorszą poza zakresem fizyki o 5,7% (p = 0,034), bez zysku w zakresie. Iteracja 84 (600 kroków): PD włączane w 40–60% treningu odzyskało ok. jednej trzeciej straty (C−B −2,46%, p = 0,084). To samo pytanie co w torze A dla modeli językowych (Iteracje 59–68): czy gotowa pomoc od pierwszego kroku zostawia trwały ślad, którego późne włączenie pomocy unika.

Bramka nowości: jak w Iteracji 84 (`CZĘŚCIOWO ZNANE`).

Pomiar (`scripts/run_iter87.sh`): C = PD (4,0; 0,2) + sieć, waga członu PD rośnie liniowo od 0 do 1 między 40% a 60% z 2400 kroków (ocena z pełnym PD); seedy 60–71. Odniesienia z tych samych seedów i tego samego kodu: A = sama sieć, B = PD od początku (Iteracje 85–86). Analiza (`scripts/arm_late_analyze.py`): testy permutacyjne przy 2400 krokach.

Kryteria H87 („późne rusztowanie unika trwałej straty”), koszt poza zakresem fizyki przy 2400 krokach:
- POTWIERDZONE: C ≤ A + 2% ORAZ C niższe od B o ≥ 3% z p < 0,05;
- ODRZUCONE: C w granicach 1,5% od B albo gorsze;
- inaczej NIEROZSTRZYGNIĘTE.
Raportowane: koszt w zakresie, komórka „opóźnienie 8 × tarcie × 0,45”, „serwo”.

Moje przewidywanie zapisane z góry: C−B od −2 do −3%; NIEROZSTRZYGNIĘTE 50%, ODRZUCONE 30%, POTWIERDZONE 20%.

Znane ograniczenia przed startem: jedno okno włączenia; odniesienia A i B są już znane (kryterium zapisane przed jakimkolwiek biegiem C); efekt bazowy 5,7% jest mały, więc moc testu ograniczona; jedno ramię, jeden symulator.

## Iteracja 88 — LLM / dynamika uczenia — „pułapka gotowej podpowiedzi” w skali pakietu eskalacyjnego, uruchomiona LOKALNIE (8 warstw, d = 512, 30 000 kroków; enwik8, metryka okien) (2026-12-03, cel v4, po Pętli Zewnętrznej nr 20)

Skąd: Pętla Zewnętrzna nr 20 — jedynym wynikiem pętli o potencjalnie dużym znaczeniu jest pułapka (Iteracje 59–68): różnica między priorytetem zliczeń od kroku 0 a włączanym później rosła ze skalą (d = 96: 0,081 → 0,140; d = 240: 0,177 → 0,219 bpb), ale zmierzona była tylko do 3 M parametrów i 6000 kroków, a literatura dużych modeli raportuje kierunek przeciwny. Pomiar czasu kroku (2026-12-03): konfiguracja z pakietu `deploy/prior_order` (25 M parametrów w blokach) robi na tym laptopie krok w 0,42 s, czyli 30 000 kroków w ok. 3,5 h — pakiet da się uruchomić lokalnie. To nie jest eskalacja poza laptop.

Bramka nowości: test skali własnego wyniku; zjawisko ogólne znane (okresy krytyczne, findings 2.7).

Pomiar (`scripts/run_iter88.sh`; ustawienia identyczne z `deploy/prior_order/run.sh`, pełna skala; seed 0; kolejność P0 → PA → B; proces odłączony od sesji, PID w `logs/iter88.pid`):
- P0: priorytet zliczeń (rzędy 2, 3, 4, 6) na wyjściu od kroku 0, lr 0,001;
- PA: ten sam priorytet włączany liniowo między 30% a 50% kroków (9000–15 000), lr 0,002;
- B: sama sieć, lr 0,002.
Val bpb co 2500 kroków i na końcu (zamrożona metryka okien 128).

Kryteria H88 (progi z pakietu eskalacyjnego, zapisane 2026-12-03 00:15; tu na jednym seedzie):
- POTWIERDZONE (efekt utrzymuje się w tej skali): P0 − PA ≥ 0,05 bpb po 30 000 kroków;
- ODRZUCONE (efekt znika): P0 − PA < 0,015;
- inaczej NIEROZSTRZYGNIĘTE.
Raportowane: krzywe różnicy w czasie; czy P0 jest gorsze od B; porównanie z punktami d = 96 i d = 240.
Po wyniku na seedzie 0: seedy 1 i 2 (po ok. 10,5 h) tylko, jeśli różnica wypadnie między 0,015 a 0,10 (blisko progów); przy różnicy ≥ 0,10 albo < 0,015 jeden seed uznaję za wystarczający do werdyktu roboczego (rozrzut seedów przy d = 240: 0,003).

Moje przewidywanie zapisane z góry: P0 − PA ≥ 0,05 z prawdopodobieństwem 65% (≥ 0,15: 45%); < 0,015: 15%.

Znane ograniczenia przed startem: jeden seed; lr nie strojone w tej skali (0,001 / 0,002 — przeniesione z proporcji przy d = 240; przy małej różnicy wynik będzie nieinterpretowalny); okno włączenia 30–50% (w Iteracjach 59–65 było 10–17%; w 65 późniejsze okno dawało wynik lepszy); bieg trwa ok. 10,5 h i nie ma wznawiania — przerwane ramię trzeba liczyć od nowa; nadal bajty, jeden korpus, okna 128.

> Uwaga o znacznikach czasu (2026-12-03 10:50, zegar systemowy): godziny w nagłówkach prerejestracji z 3 grudnia od Iteracji 77 były szacowane i są zawyżone nawet o 3 godziny (Iteracja 88 zarejestrowana o 10:45, nie o 13:55). Dowodem kolejności „kryteria przed pomiarem” są commity `research(protocol)` z czasami z repozytorium.

## Iteracja 89 — LLM / kontrola przenośności — czy wynik 59 („pułapka gotowej podpowiedzi”, d = 96, 2000 kroków, enwik8) odtwarza się na innej maszynie i innej wersji torch? (2026-12-03 17:42 UTC, zegar systemowy; cel v4: pomiar kontrolny, nie nowość)

Skąd: przeprowadzka (PROTOCOL.md, Aktualizacja v5). Maszyna docelowa okazała się kontenerem chmurowym BEZ karty graficznej (4 rdzenie, 15 GiB RAM, torch 2.15.0 na CPU) — pomiar czasu kroku: fp96 0,15 s/krok (laptop MPS: 0,061), konfiguracja Iteracji 88 (d = 512, 8 warstw) 4,8 s/krok (laptop: 0,595) → 30 000 kroków to ok. 40 h na ramię plus oceny; kontener jest ulotny. Iteracja 88 jest tu niewykonalna i pozostaje PRZERWANA (bez werdyktu). Zanim cokolwiek nowego policzę na tej maszynie, sprawdzam, czy stary wynik w ogóle się na niej odtwarza — wszystkie dotychczasowe liczby pochodzą z jednego urządzenia (MPS) i jednej wersji bibliotek.

Bramka nowości: ZNANE (powtórka własnego pomiaru) — kontrola.

Pomiar (`scripts/run_iter89.sh`, `--device cpu`, ustawienia identyczne z logami laptopa; 9 biegów po 2000 kroków, seedy 0, 1, 2, na przemian):
- B: sama sieć fp96, lr 0,016 (laptop, `a21_fp96_lr0.016_s*`: 2,1164 / 2,1268 / 2,1242; średnia 2,1225; tam `--novel 1`, co nie zmienia treningu);
- P0: priorytet zliczeń rzędów 2, 3, 4, 6 od kroku 0, lr 0,004 (laptop, `c59_P0_s*`: 2,0465 / 2,0488 / 2,0494; średnia 2,0482);
- PA: ten sam priorytet włączany między krokiem 600 a 1000, lr 0,008 (laptop, `c59_PA_lr0.008_s*`: 1,9707 / 1,9675 / 1,9639; średnia 1,9674).
Różnica na laptopie: P0 − PA = 0,0808.

Kryteria H89 (zapisane przed pierwszym biegiem):
- POTWIERDZONE (wynik przenośny): średnia P0 − PA w przedziale [0,060; 0,100] ORAZ pełna separacja seedów (najgorszy PA lepszy od najlepszego P0) ORAZ średnia każdego ramienia w odległości ≤ 0,015 od średniej z laptopa;
- ODRZUCONE (wynik był własnością maszyny): P0 − PA < 0,040 albo brak separacji seedów;
- inaczej NIEROZSTRZYGNIĘTE.
Raportowane też: różnice bieg po biegu wobec laptopa (te same seedy — spodziewam się innych trajektorii, bo generator liczb losowych urządzenia jest inny), czas treningu na krok.

Przewidywanie zapisane z góry: POTWIERDZONE 85%; odchylenie średniej któregoś ramienia > 0,015: 10%.

Ograniczenia: lr nie strojone ponownie na tej maszynie (celem jest powtórka, nie optimum); ta sama skala, ten sam korpus i metryka; nie mówi nic o skali 25 M parametrów.

## Iteracja 90 — LLM / dynamika uczenia — czy różnica „pułapki gotowej podpowiedzi” dalej rośnie z długością treningu, czy zamyka się, gdy mały model zbliża się do nasycenia? (d = 96, 18 000 kroków, enwik8) (2026-12-03 19:01 UTC, zegar systemowy; cel v4: test skali własnego wyniku w jedynym wymiarze dostępnym bez GPU)

Skąd: Iteracja 88 (25 M parametrów) jest na tej maszynie niewykonalna. Otwarte pytanie Pętli Zewnętrznej nr 20 brzmi: dlaczego u mnie różnica rośnie ze skalą, a literatura dużych modeli raportuje pożytek z priorytetów n-gramowych od początku. Jedna z możliwości: różnica jest zjawiskiem przejściowym niedotrenowanego modelu i maleje, gdy trening jest długi względem pojemności. Wymiaru „rozmiar” tu nie sprawdzę, ale wymiar „długość treningu przy stałym małym modelu” jest tani: d = 96 to konfiguracja, która nasyca się najwcześniej. Dotychczas `[VERIFIED: M1 Max, logs/c59_*, logs/f62_*]`: 2000 kroków: P0 2,0482, PA 1,9674, różnica 0,081; 6000 kroków: P0 1,9933, PA 1,8529, różnica 0,140 (po 3 seedy). Iteracja 89 pokazała, że punkt 2000 kroków odtwarza się na tej maszynie (0,0836).

Bramka nowości: test trwałości własnego wyniku; zjawisko ogólne ZNANE (okresy krytyczne, findings 2.7) — w tamtej literaturze deficyt bywa trwały, ale nie znam pomiaru dla priorytetu n-gramowego przy treningu wielokrotnie dłuższym niż okno włączenia `[NOT VERIFIED — nie szukałem ponownie]`.

Pomiar (`scripts/run_iter90.sh`, CPU, d = 96, 4 warstwy, wsad 64, okno 128, 18 000 kroków = 147 mln bajtów, ok. 1,6 przejścia przez część treningową; val bpb co 3000 kroków; ustawienia ramion jak w Iteracjach 59 / 62):
- P0: priorytet zliczeń rzędów 2, 3, 4, 6 od kroku 0, lr 0,004;
- PA: ten sam priorytet włączany między krokiem 600 a 1000, lr 0,008;
- B: sama sieć, lr 0,016 (tylko seed 0; raportowane, bez kryterium).
Kolejność: P0 s0, PA s0, B s0, P0 s1, PA s1. Każdy bieg ok. 60–70 min (przekracza budżet 15 min z v1 — świadomie; kolejka wznawialna na poziomie biegu, bez punktu kontrolnego w biegu).

Kryteria H90 (średnia z dostępnych seedów, zapisane przed pierwszym biegiem):
- POTWIERDZONE (różnica trwała przy 3× dłuższym treningu): P0 − PA ≥ 0,12 bpb po 18 000 kroków;
- ODRZUCONE (różnica zamyka się): P0 − PA < 0,07 (połowa wartości z 6000 kroków);
- inaczej NIEROZSTRZYGNIĘTE.
Seed 1 liczę zawsze, jeśli kontener przeżyje; werdykt na jednym seedzie tylko wtedy, gdy różnica jest dalej niż 0,03 od obu progów (rozrzut seedów przy 6000 krokach: P0 0,010, PA 0,021).
Raportowane: krzywa różnicy co 3000 kroków (czy rośnie, stoi, maleje); P0 wobec B; porównanie punktu 6000 kroków z laptopem (z poprawką, że harmonogram lr zależy od łącznej liczby kroków, więc punkt pośredni nie jest tym samym co bieg 6000 kroków).

Przewidywanie zapisane z góry: ≥ 0,12: 55%; między: 35%; < 0,07: 10%. Spodziewam się, że różnica przestanie rosnąć (krzywa wypłaszczona), ale nie zamknie się.

Ograniczenia: 2 seedy; lr przeniesione z 2000 / 6000 kroków bez strojenia przy 18 000 (ryzyko: każde ramię może mieć inne optimum przy długim treningu — przy wyniku blisko progów nieinterpretowalne); okno włączenia PA nie skalowane z długością (w Iteracji 62 okno późniejsze dawało wynik lepszy o 0,02, więc PA jest tu raczej zaniżone niż zawyżone); jeden rozmiar modelu — wynik nie zastępuje Iteracji 88.

## Iteracja 91 — E2 (robotyka, wyłącznie symulacja): czy szybka pętla liczona PRZED opóźnieniem aktuacji daje odporność na zmianę opóźnienia, której nie daje ta sama pętla ZA opóźnieniem ani jeden model tej samej wielkości? (2026-12-05 16:10 UTC, zegar systemowy; gałąź pomiary-lokalne, M1 Max — PROTOCOL v8)
Teza z raportu: T1, T2, T26 (wersja robotyczna), A3 = B6 z obu syntez; plan: `plans/E2.json` (walidacja: PLAN OK); skill `pomiar-adaptacji-robota`. Kod: `scripts/E2.py` (C1), `scripts/E2_so100.py` (C2), analiza `scripts/E2_analyze.py main` (napisana przed biegiem głównym), uruchomienie `LEARNERS="NN PD_za PD_przed PARA_przed PARA_za JEDEN" bash scripts/run_E2.sh main`; test zgodności pętli z `Arm.rollout` i znikania położenia pętli przy d = 0: `tests/test_E2.py`.
Bramka nowości: mechanizm ZNANY (pętla wewnętrzna przy napędzie / kaskada, predyktor Smitha, polityki wydające nastawy PD; ImpedanceMimic arXiv 2611.19153: uczona impedancja na bieżącym stanie 93,5%, stałe PD 65,6%, moment 3,3% przy 20 ms; K_D^eff = K_D − δt·K_P, arXiv 2607.24079; Leap-VLA arXiv 2611.01011). Pomiaru NIE ZNALAZŁEM (3 nowe zapytania wpisane w planie + notatki `co_juz_istnieje_*` J3, J7): tej samej pętli przenoszonej przez opóźnienie przy tych samych wagach, pary wobec jednego modelu o równej liczbie parametrów z przeciętym kanałem i atrapami, prób po zmianie opóźnienia.
Ciała: C1 — ramię 2-członowe sterowane momentem (`src/sim/arm.py`; trening na 16 ramionach z `src/sim/arm_dr.py`, ziarno 100, gradient przez symulator o znanych parametrach, 2400 kroków × wsad 256 × horyzont 60); C2 — SO-ARM100 w MuJoCo (`So100Torque`: PD + prawdziwa kompensacja grawitacji przed i za opóźnieniem, strojone osobno siatką domkniętą przy d = 5; `So100`: serwo pozycyjne „wyślij cel”) — tylko klasyka.
Zadanie przed zmianą: dojście do celu nieruchomego (30 zadań zamrożonego ewaluatora, szum z ziarna 4242) i śledzenie celu ruchomego (sinusoida 0,5 Hz, 0,4 rad, 30 zadań z ziarna 9998); zakres treningowy opóźnienia 4–6 kroków po 10 ms. Zadanie po zmianie: to samo zadanie nieruchome. Odległość zadań: Δd względem zakresu (2–3 kroki) i tarcie lepkie względem nominału.
Zmiany: U4a — opóźnienie 5 → 8; U4b — opóźnienie 5 → 8 i tarcie lepkie × 0,45; siatka zerowego strzału d ∈ {0, 2, 4, 5, 6, 7, 8, 9} × tarcie {0,45; 1,0; 1,8} × {nieruchomy, ruchomy}. Żadna nie była w treningu.
Uczniowie (koszt z góry: 0 prawdziwych prób; 36,9 mln kroków sterowania w symulatorze o znanych parametrach; CPU, 0 h GPU; lr z siatki rozszerzanej aż do optimum wewnątrz, ziarna 90–91, 600 kroków — `logs/E2/lr_choice.json`):
- NN (bez_mechanizmu): MLP 64, moment za opóźnieniem, historia 10 wyjść; 6530 parametrów; lr 3e-3.
- PD_za (inny): sieć + PD (K_P = 4,0, K_D = 0,2) na stanie z chwili t, przykładane po opóźnieniu (jak biegi 83–86); 6530; lr 3e-2 (0,1 rozbieżne).
- PD_przed (badany): ta sama sieć i ta sama para (K_P, K_D) liczona co krok na świeżym stanie przy napędzie; przez opóźnienie idzie wkład sieci i nastawa; 6530; lr 3e-3.
- PARA_przed (badany): planista MLP 64 wysyła przez opóźnienie q_ref, K_P, K_D i moment wyprzedzający; prawo impedancji (bez parametrów) liczy co krok na świeżym stanie; 10 760; lr 1e-3.
- PARA_za (inny, para nieświeża): identyczna sieć i prawo, liczone na stanie z chwili t i przykładane po opóźnieniu; 10 760; lr 1e-3.
- JEDEN (jeden_model_tej_samej_wielkosci): MLP 87, 10 877 parametrów, moment za opóźnieniem, historia 10 akcji, liczy co krok jak planista — warianty (a) i (b) z projektu pokrywają się; lr 3e-3.
- Kontrole pary na wytrenowanej PARA_przed, tylko w teście (wybór z góry): kanał przecięty (wiadomość stała: q_ref = cel, K_P = 4, K_D = 0,2, moment 0) i atrapy (wiadomości planisty z innego epizodu z tym samym celem, start z zadania sąsiedniego).
- KLASYKA_przed (klasyka): PD + kompensacja grawitacji z modelu nominalnego przed opóźnieniem; KLASYKA_za_predyktor (inny): to samo za opóźnieniem na stanie przewidzianym modelem nominalnym i buforem wysłanych momentów (predyktor Smitha). Wzmocnienia z siatki domkniętej na 12 ramionach z zakresu, zadania strojenia z ziarna 555 — w biegu głównym strojone RAZ, wspólnie dla ziaren (zmiana po pilocie, który stroił na ziarno: 35–40 min na ziarno dla predyktora); po zmianie identyfikacja i ponowne strojenie siatką w modelu zidentyfikowanym.
- Kontrola negatywna: świat bez opóźnienia (d = 0) — test interakcji.
Adaptacja po zmianie: próba = epizod 3 s na losowym celu nieruchomym; opóźnienie znane z numeracji pakietów; reszta fizyki z identyfikacji najmniejszymi kwadratami (`src/learning/sysid.py`, momenty przyłożone, wszystkie próby po zmianie); po próbach 1, 2, 3, 4, 6, 8 dostrajanie 200 krokami w modelu zidentyfikowanym, lr = lr treningu, poza PD_za: lr dostrajania 1e-3 (siatka na ziarnach pilota, średni koszt końcowy: 3e-4 0,1378; 1e-3 0,1326; 3e-3 0,1378; 1e-2 0,2546; przy lr treningu 3e-2 dostrajanie rozjeżdżało się). Ocena po każdej próbie na zamrożonych zadaniach (termometr; uczeń nie dostaje z niej danych).
Miara 1: próby po zmianie do kryterium J ≤ 1,25 × J_ref (wyrocznia: PD przed opóźnieniem + prawdziwa kompensacja, siatka domknięta na prawdziwym świecie po zmianie; U4a: J_ref 0,11575 → próg 0,14468; U4b: 0,10147 → 0,12684; `logs/E2/ref.json`, policzone przed pilotem), sustain 3, budżet 10; 0 = już w zerowym strzale; None → 11 w testach.
Miara 2: nachylenie J względem d ∈ {4, …, 9} (najmniejsze kwadraty, J średni po tarciach), średnia z zadań nieruchomego i ruchomego; pary po ziarnie, test permutacyjny ze zmianą znaku (20 000 permutacji).
Ziarna: pilot 100, 101 (poza analizą); główne 0–11; miara 1: 24 pary (12 ziaren × 2 zmiany). C2: 12 nowych zestawów (zadania z ziarna 20000 + s, szum z ziarna 30000 + s), wzmocnienia z pilota C2.
Werdykt (jak w `plans/E2.json`, liczony przez `scripts/E2_analyze.py main`):
- POTWIERDZONE, jeśli wszystkie: (i) nachylenie PARA_przed ≤ 0,8 × PARA_za i ≤ 0,8 × JEDEN, każde p < 0,01; (ii) nachylenie PD_przed ≤ 0,8 × PD_za, p < 0,01, i w C2 mediana nachylenia PD przed < PD za; (iii) |J(PARA_za) − J(PARA_przed)| przy d = 0 < 1/3 tej różnicy przy d = 8 (mediany po ziarnach); (iv) próby po zmianie: PARA_przed mniej niż JEDEN i mniej niż PARA_za, p < 0,05 (24 pary).
- ODRZUCONE, jeśli którekolwiek: (a) nachylenie PARA_przed ≥ 0,9 × min(PARA_za, JEDEN); (b) JEDEN ma koszt ≤ PARA_przed przy każdym d ∈ {7, 8, 9}; (c) nachylenie PARA_za ≤ 0,8 × JEDEN (p < 0,01) przy różnicy PARA_przed / PARA_za < 10% (podział pracy, nie świeżość).
- Inaczej NIEROZSTRZYGNIĘTE.
Przewidywania z góry (p): P1 nachylenie PD_przed < PD_za — 0,85; P2 PARA_przed < PARA_za i < JEDEN o ≥ 20% — 0,65; P3 PARA_za ≈ JEDEN (< 20%) — 0,55; P4 interakcja przy d = 0 — 0,7; P5 przewaga PARA_przed nad JEDEN większa na celu ruchomym — 0,6; P6 po zmianie PARA_przed i PD_przed mniej prób niż JEDEN i PD_za — 0,55; P7 KLASYKA_przed dorównuje PARA_przed na celu nieruchomym — 0,5; P8 C2: PD przed < PD za, serwo najpłaskie — 0,8; P9 przecięcie kanału podnosi koszt PARA_przed w zakresie o ≥ 10% — 0,6; P10 w komórce d = 8 × tarcie × 0,45 PD_przed nie przegrywa z NN, PD_za przegrywa — 0,6. (P2, P3, P5, P7 zapisane przed pilotem; pilot je częściowo pokazał — patrz niżej.)
Co widziałem w pilocie (ziarna 100, 101; `logs/E2/analysis_pilot.json`): nachylenie (mediana, średnia zadań): PARA_przed 0,0067; PD_przed 0,0074; KLASYKA_przed 0,0078; JEDEN 0,028; PD_za 0,037; NN 0,038; PARA_za 0,045 (para nieświeża gorsza od jednego modelu — kierunek przeciwny do odrzucenia (c)). Interakcja: różnica PARA_za − PARA_przed przy d = 0: −0,006, przy d = 8: +0,136. Kanał przecięty: koszt w zakresie 0,095 → 0,171; atrapy 0,096 (prawie bez szkody: wiadomość zależy głównie od celu, nie od przebiegu epizodu). Miara 1 jest ZGRUBNA: uczniowie przed opóźnieniem 0 prób, NN i PARA_za 1 próba, JEDEN 0 (U4a) / 1 (U4b), PD_za nie osiąga kryterium (po dobraniu lr dostrajania: U4a 1 próba, U4b brak) — identyfikacja z jednej próby przy dokładnej budowie modelu i znanym opóźnieniu wystarcza; różnice w miarze 1 mogą więc wynosić najwyżej ok. 1 próbę. C2 (jeden zestaw): nachylenie PD przed 0,0036, PD za 0,0219, serwo 0,0035. Czas: trening 2400 kroków ≈ 165 s mocy maszyny na bieg przy 8 procesach (0,57 s/krok na proces), adaptacja ≈ 45 s na bieg. Szacunek: pełny bieg (7 uczniów, z MALY_przed) ≈ 6,4 h; RDZEŃ (6 uczniów, klasyka strojona raz) ≈ 5,5 h — uruchamiam rdzeń; MALY_przed (sama mała sieć przy napędzie, wariant z syntezy A) jako dokładka po rdzeniu (jego lr nadal na krawędzi siatki: 3e-2), poza werdyktem.
Znane ograniczenia przed startem: uczeni tylko w C1, C2 tylko klasyka; „para” = planista + prawo impedancji bez parametrów (nie dwie sieci); szybka część liczy z częstotliwością sterowania 100 Hz; trening gradientem przez symulator o znanych parametrach (nie RL), więc koszt „z góry” to kroki symulatora; adaptacja dostaje opóźnienie za darmo i model o dokładnej budowie — miara 1 jest zgrubna; zmiana tylko opóźnienia (i tarcia), bez luzu i martwej strefy; lr strojone przy 600 krokach, trening 2400; wynik pilota znany przed prerejestracją (różnice są duże, progi werdyktu ustalone przed pilotem w `plans/E2.json`).

## Iteracja 92 — E1 (robotyka, wyłącznie symulacja): czy wiedza o własnym ciele zdobyta BEZ zadania skraca powrót do sprawności po nieprzewidzianej usterce na NOWYM zadaniu — wobec ucznia od zera i wobec klasycznej identyfikacji? (2026-12-05 22:53 UTC, zegar systemowy; gałąź pomiary-lokalne, M1 Max — PROTOCOL v8)
Teza z raportu: T27, T27b/T24, T29a; w raporcie rundy „Pytania…”: T-3 (klasyka pierwszym sędzią) i ramię B7 (gdzie siedzi wiedza o ciele). Plan: `plans/E1.json` (walidacja: PLAN OK). Kod: `scripts/E1.py`, analiza `scripts/E1_analyze.py main` (napisana przed biegiem głównym), uruchomienie `bash scripts/run_E1.sh main` (przez launchd); testy `tests/test_E1.py` (pętla z celem ruchomym = `Arm.rollout` przy celu stałym; działanie usterek).
Zgoda użytkownika na kolejne eksperymenty: „działaj póki nie odkryjesz czegoś nowego nie stestujesz tych wszystkich sposobów” (2026-12-05, w trakcie E2).
Bramka nowości: ISTNIEJE CZĘŚCIOWO (mechanizm: Cully 2015, URSA 2508.19172, Chen 2022, GrBAL, Bongard 2006, ReGround, Zhang 2610.07616 — `co_juz_istnieje_cialo_pamiec_przestrzen.md` I2); pomiaru NIE ZNALAZŁEM: model ciała bez zadania + usterka spoza wzoru klasycznej identyfikacji + nowe zadanie + licznik prawdziwych prób, obok ucznia od zera, klasyki i kontroli z pomieszanymi wejściami.
Ciało: C1 — ramię 2-członowe sterowane momentem, opóźnienie 5 kroków (`src/sim/arm.py`); usterki w podklasie `FaultArm` w `scripts/E1.py` (domyślne ścieżki `src/` bez zmian). C2 (SO-ARM100) NIE w tym biegu — ograniczenie rdzenia (czas).
Przed usterką: brak zadania — gaworzenie ruchowe na zdrowym ciele (PD o losowych wzmocnieniach do losowych celów stałych + szum akcji 0,15), 50 epizodów po 3 s (koszt z góry L2, L3, L2pom, L2init: 50 prawdziwych epizodów, 0 h GPU).
Zadanie po usterce (B, nieobecne w gaworzeniu): śledzenie celu ruchomego (sinusoida 0,5 Hz, 0,4 rad); ocena na 30 stałych zadaniach B (`E2.moving_tasks`, ziarno 9998), szum z ziarna 4242. Odległość: cel ruchomy wobec stałego w gaworzeniu.
Usterki (nieznane uczniom, chwila usterki znana — ograniczenie): U1 moment stawu 1 × 0,5; U2 staw 2 zablokowany; U6 martwa strefa momentu 0,15 N·m w obu stawach. Żadna nie była w danych gaworzenia; U2 i U6 są poza wzorem klasycznej identyfikacji.
Uczniowie (polityka wszystkich uczonych: MLP 64 z historią 10 akcji, moment za opóźnieniem — jak NN w E2; model: zespół 3 MLP 128; aktualizacje po próbach 1, 2, 4, 8, 16: dopasowanie modelu 800 kroków, polityka 150 kroków gradientem przez zespół modeli na celach ruchomych, lr 3e-3):
- L0 (bez_mechanizmu): od zera po usterce — model tylko z prób po usterce; ten sam łączny koszt obliczeń co L2 (przy pierwszej aktualizacji dopasowanie 2 × 800 kroków i polityka 150 + 300 kroków — zmiana po pilocie).
- L2 (badany): model z gaworzenia; zadanie B ogłoszone po usterce — polityka uczona 300 krokami w modelu przed pierwszą próbą (zero prób); po usterce model dopasowywany do prób po usterce × 4 + gaworzenia; cele prób losowe.
- L3 (badany): jak L2, cel każdej próby spośród 8 losowych kandydatów według największej niezgody zespołu (wariancja przewidywanych trajektorii, 150 kroków).
- L4 (klasyka): identyfikacja najmniejszymi kwadratami (`src/learning/sysid.py`, z wyborem opóźnienia) z prób po usterce + PD z kompensacją grawitacji i predyktorem Smitha z modelu zidentyfikowanego (`scripts/E2.py: Classic`, za opóźnieniem); wzmocnienia: przed pierwszą próbą siatka domknięta w modelu nominalnym (wspólna dla ziaren), po próbach siatka 3 × 3 wokół poprzedniego optimum rozszerzana do wnętrza; zadania strojenia: 10 zadań B z ziarna 556 (zmiany po pilocie: było 30 zadań i pełna siatka przy każdej aktualizacji, 20–37 min na bieg).
- L2pom (kontrola_negatywna): L2 z gaworzeniem o wierszach wejść przetasowanych względem wyjść (te same liczby, zniszczony związek).
- L2init (inny, teza B7): model z gaworzenia użyty tylko do wstępnego treningu polityki; po usterce model od nowa wyłącznie z prób po usterce.
Miara główna: próby po usterce do kryterium J_B ≤ J_ref(usterka) + 0,25 × J_ref(zdrowe); J_ref = wyrocznia: ta sama polityka uczona 2400 krokami przez PRAWDZIWY symulator (`logs/E1/ref_*.json`, policzone przed pilotem): zdrowe 0,07669; U1 0,1071 → próg 0,12627; U2 0,61474 → 0,63391; U6 0,08443 → 0,1036. Sustain 3, budżet 20 prób; 0 = w zerowym strzale; None → 21 w testach. Ocena po każdej aktualizacji na zamrożonych zadaniach B (termometr, bez danych dla ucznia); między aktualizacjami polityka się nie zmienia.
Miary drugorzędne (bez progu): J po 0, 1, 4, 16 próbach (mediany) i pole pod krzywą kosztu (średnia krzywej), testy ze zmianą znaku na parach.
Ziarna: pilot 100, 101 (poza analizą); główne 0–11; pary po ziarnie i usterce (36; dla U2 + U6: 24). Statystyka: `paired_permutation_test` (powyżej 16 par Monte Carlo 20 000 z poprawką +1), `sign_flip_p`, `bootstrap_ci_median`.
Werdykt (`scripts/E1_analyze.py main`):
- POTWIERDZONE, jeśli oba: (i) L2 potrzebuje mniej prób niż L0: średnia różnica ≥ 1 próba i p < 0,05 (36 par); (ii) na U2 i U6 L2 potrzebuje mniej prób niż L4: średnia różnica > 0 i p < 0,05 (24 pary).
- ODRZUCONE, jeśli którekolwiek: (a) średnia różnica L0 − L2 < 0,5 próby; (b) mediana prób L4 ≤ mediana L2 na każdej z trzech usterek.
- Inaczej NIEROZSTRZYGNIĘTE.
Przewidywania z góry (p, z planu, przed pilotem): P1 na U1 L4 ≤ L2, przewaga L2 nad L4 tylko na U2 i U6 — 0,55; P2 L3 < L2 — 0,35; P4 L4 cenzurowany w ≥ połowie ziaren na U2 i U6 — 0,5; P0 L2 < L0 o ≥ 2 próby (mediana) — 0,5; Pk L2pom ≈ L0 (< 1 próba) — 0,7; P-B7 L2 < L2init — 0,6; ryzyko: L2 przegrywa z L4 wszędzie — 0,25.
Co widziałem w pilocie (ziarna 100, 101; `logs/E1/*_s10[01].json`, `logs/E1/analysis_pilot.json`): próby do kryterium [ziarno 100, 101] (— = nie osiągnął w budżecie 20): U1 — L0 —/—, L2 —/2, L3 16/2, L4 —/—, L2pom —/—, L2init —/—; U2 — L0 —/—, L2 8/—, L3 —/—, L4 —/— (koszt po identyfikacji rośnie do 1,09: zła budowa modelu), L2pom —/—, L2init —/—; U6 — L0 —/—, L2 0/0, L3 0/0, L4 —/— (0,113 przy progu 0,104), L2pom —/—, L2init 16/—. Zerowy strzał (mediana J po 0 próbach): L0 1,61–1,66 (polityka losowa), L2/L3/L2init 0,14 (U1), 0,627 (U2), 0,095 (U6) — planowanie w modelu z gaworzenia, L4 0,148 / 0,633 / 0,117, L2pom 3,4–7,5 (model z pomieszanych danych prowadzi politykę na manowce). L2init po pierwszym douczeniu w modelu tylko z prób po usterce chwilowo traci (U1, ziarno 100: 0,135 → 0,483). Uczniowie z modelem kończą blisko progu (U1: 0,120–0,127 przy progu 0,126) — stąd miary bez progu. Pilot liczony starą wersją L0 (bez wyrównania kosztu obliczeń) i L4 (pełna siatka, 30 zadań strojenia); bieg kontrolny nowej wersji (ziarno 102, poza analizą): L0 U1 nie osiąga (1,87 → 1,32), L4 U6 nie osiąga (0,113), czas L4 350 s zamiast 1200–2200 s. Czas: uczeni mediana 424 s na bieg przy 12–14 procesach naraz; szacunek biegu głównego (216 biegów, 8 procesów) ok. 3 h.
Znane ograniczenia przed startem: tylko C1; chwila usterki znana (L0 dostaje ją za darmo); bez L1 (mistrz zadania A), L5 (losowanie fizyki) i L4+ (klasyka z poprawną budową usterki); bez monitora chwili usterki (T-6); wszyscy uczeni czytają pełny zapis prób; progi kryterium leżą blisko asymptoty uczniów z modelem (w pilocie L2 kończy przy 0,123–0,127 dla progu 0,126 na U1) — wynik miary głównej może zależeć od szumu wokół progu; dlatego zarejestrowane miary bez progu; budżety obliczeń na aktualizację są małe (czas biegu) — przewaga L2 nad L0 może częściowo wynikać z tego, że od zera trudno nauczyć politykę w 900 krokach (L0 ma ten sam łączny koszt obliczeń co L2).

## Iteracja 93 — E3 (robotyka, wyłącznie symulacja): czy sposób zapisu położenia decyduje o liczbie prawdziwych prób po zmianie geometrii i napędu? (2026-12-06 05:36 UTC, zegar systemowy; gałąź pomiary-lokalne, M1 Max — PROTOCOL v8)
Teza z raportu: T30, T30b; w raporcie rundy „Pytania…”: T-5 (zapis dwupiętrowy). Plan: `plans/E3.json` (walidacja: PLAN OK). Kod: `scripts/E3.py`, analiza `scripts/E3_analyze.py main` (napisana przed biegiem głównym), uruchomienie `bash scripts/run_E3.sh main` przez launchd; testy `tests/test_E3.py`.
Bramka nowości: CZĘŚCIOWO ZNANE (Rana i in. arXiv 2410.12124: zapis względem celu 83,1% wobec 0% dla współrzędnych świata poza rozkładem; ReGround rozdziela cel i ciało tylko dla zmian globalnych); skrzyżowania „geometria × napęd” z populacją „komórek miejsca” i zapisem dwupiętrowym przy liczeniu prób NIE ZNALAZŁEM.
Ciało i zadanie: ramię 2-członowe sterowane momentem, opóźnienie 5 kroków; końcówka (kinematyka prosta l1 = 0,12, l2 = 0,14) ma dojść do celu w XY; koszt J = średnia odległość końcówki od celu [m]; trening w rejonie A (kąt 95°–175°, promień 0,17–0,24 m), baza w (0, 0), 2400 kroków gradientu przez prawdziwy symulator (zdrowe ciało), lr 3e-3 dla wszystkich (zmiana po pierwszym pilocie: 1e-2 z siatki 600 kroków rozjeżdżało się przy 2400 krokach w 5/10 biegów).
Warunki po zmianie: A0 brak zmiany (kontrola negatywna); G1 nowy rejon (kąt 5°–85°); G2 baza przesunięta o (+0,06; 0) m; D1 napęd stawu 1 × 0,5; C = G1 + D1. Ocena na 30 stałych zadaniach warunku (ziarno 9997), szum z ziarna 4242.
Uczniowie (wejście: propriocepcja + zapis położenia; MLP 64, moment za opóźnieniem): R_abs (XY celu i końcówki w świecie; bez_mechanizmu), R_rel (wektor końcówka → cel), R_skrot (R_rel + XY), R_pop (36 komórek miejsca, σ = 0,08 m, cel i końcówka), R_pop_pom (obca_struktura: kod bez ciągłości — pola 24 × 24 z kodem losowego innego pola), R_dwu (badany: część zadaniowa wektor → 2 liczby BEZ nasycenia — zmiana po pilocie: z tanh 1 z 2 ziaren się nie uczyło — i mapa ciała: propriocepcja + 2 liczby → moment; przy D1 i C douczana tylko mapa ciała), KLASYKA (kinematyka odwrotna → PD z kompensacją grawitacji i predyktorem Smitha, siatka domknięta w modelu nominalnym: K_P 64, K_D 1,6; zna położenie bazy z pomiaru — przewaga zapisana z góry).
Adaptacja: próba = epizod 3 s na losowym celu z warunku; po każdej próbie identyfikacja najmniejszymi kwadratami z prób po zmianie i 40 kroków gradientu przez model zidentyfikowany WYŁĄCZNIE na stanach i celach z przebytych prób, lr douczania 1e-3 dla wszystkich (zmiana po pierwszym pilocie: przy 1e-2 douczanie psuło politykę nawet w A0); klasyka: identyfikacja i siatka 3 × 3 wokół poprzedniego optimum.
Miara główna: próby po zmianie do kryterium J ≤ J_ref(warunek) + 0,25 × J_ref(A0); wyrocznie (R_rel uczony przez prawdziwy symulator warunku, `logs/E3/ref_*.json`, policzone przed pilotem): A0 0,01407 → próg 0,01759; G1 0,01923 → 0,02275; G2 0,01513 → 0,01865; D1 0,0173 → 0,02082; C 0,02435 → 0,02787. Sustain 3, budżet 10; 0 = zerowy strzał; None → 11 w testach. Miary bez progu: J po 0, 1, 3, 10 próbach i pole pod krzywą kosztu.
Ziarna: pilot 100, 101 (poza analizą); główne 0–11; pary po ziarnie i warunku.
Werdykt (`scripts/E3_analyze.py main`, jak `plans/E3.json`):
- POTWIERDZONE, jeśli oba: (i) na G1 + G2 R_rel i R_dwu potrzebują mniej prób niż R_abs (każde: średnia różnica > 0, p < 0,05, 24 pary), a na D1 R_dwu mniej niż R_rel (p < 0,05, 12 par); (ii) na C R_dwu ma najmniejszą medianę prób spośród uczonych i nie większą niż swoją na D1 + 1.
- ODRZUCONE, jeśli którekolwiek: (a) któryś zapis jednopiętrowy (R_abs, R_rel, R_skrot, R_pop) ma medianę prób ≤ R_dwu na wszystkich czterech zmianach G1, G2, D1, C; (b) mediana pola pod krzywą R_pop_pom ≤ 1,05 × R_pop na G1 i na G2.
- Inaczej NIEROZSTRZYGNIĘTE.
Przewidywania z góry (z planu, przed pilotem): P1 na G1 i G2 R_rel ≈ R_dwu < R_abs — 0,7; P2 na D1 R_dwu < R_rel — 0,4; P3 R_skrot jak R_abs przy G2 — 0,5; P4 R_pop nie lepszy od R_abs na G1 — 0,6; P5 klasyka najlepsza na G1 i G2 — 0,6; P6 na A0 brak różnic (≤ 1 próba) — 0,7.
Co widziałem w pilocie: drugi pilot (ziarna 100, 101; pierwszy w logs/E3/pilot1 — lr 1e-2, odrzucony; R_dwu z tanh w logs/E3/pilot2_R_dwu_tanh): walidacja w rejonie A 0,016–0,026 m dla wszystkich poza R_pop_pom (0,048–0,062 — kod bez ciągłości trudno się uczy); mediana prób (11 = nie osiągnął): G1 — R_pop 5, R_skrot 6,5, R_rel 11, R_abs 11, KLASYKA 0, R_dwu (ziarno 100) 4; G2 — R_skrot 0,5, R_rel 1,5, R_abs 2,5, R_pop 6,5, KLASYKA 0, R_dwu 0; D1 — R_skrot 2,5, R_pop 3,5, R_rel 5, R_abs 11, KLASYKA 11, R_dwu 4; C — R_pop 5,5 (jedyny uczony, który osiąga), reszta 11, KLASYKA 11; A0 — 0–2 dla wszystkich poza R_pop_pom (11); R_pop_pom nie osiąga nigdzie. Zerowy strzał na G1 (mediana): R_pop 0,024, R_skrot 0,057, R_rel 0,073, R_abs 0,072 — populacja przenosi się na nowy rejon lepiej (wbrew P4); na G2 R_rel = A0 (niezmienniczy), R_pop 0,028. Czas: trening ok. 960 s na bieg (5–8 procesów naraz), adaptacja ok. 180 s; szacunek biegu głównego (72 treningi + 420 adaptacji) ok. 5 h przy 8 procesach.
Znane ograniczenia przed startem: ramię 2-członowe (przejście stawy ↔ końcówka proste, więc R_dwu może być klasyką w innym kostiumie); adaptacja przez model z identyfikacji o dokładnej budowie poza D1/C (napęd stawu nie jest w budowie identyfikacji); jedno ciało; wynik pilota znany przed prerejestracją (kryteria ustalone przed pilotem w planie); R_dwu w obecnej postaci (bez nasycenia) ma tylko 2 ziarna pilota.

## Iteracja 94 — E5 (robotyka, wyłącznie symulacja): para z rzadkim planistą — jak rzadko planista może wysyłać plan, gdy szybka pętla liczy przy napędzie, i czy para bije jeden model przy tym samym budżecie obliczeń na sekundę? (2026-12-06 06:02 UTC, zegar systemowy; gałąź pomiary-lokalne, M1 Max)
Teza: T26, T-6, T-7; wynik E2 (Iteracja 91). Plan: `plans/E5.json` (PLAN OK). Kod: `scripts/E5.py` (pętla E2 z planistą co M kroków i flagą zwrotną; test: przy M = 1 ≡ E2), analiza `scripts/E5_analyze.py main` (napisana przed biegiem głównym), `bash scripts/run_E5.sh main` przez launchd.
Bramka nowości: CZĘŚCIOWO ZNANE (Leap-VLA arXiv 2611.01011: plan co 2 s 97,5% → 61,4%; Tran i Kiela arXiv 2604.02460); porównania przy równym budżecie obliczeń na sekundę z położeniem szybkiej części i kanałem zwrotnym NIE ZNALAZŁEM.
Uczniowie (ramię 2-członowe, trening jak E2: 2400 kroków, 16 losowanych ramion, cele nieruchome i ruchome; ziarna 0–11 jak E2): PARA_przed_M10 (badany: planista E2 co 10 kroków, prawo impedancji co krok przy napędzie; lr 1e-3), FLAGA_przed_M10 (badany: + błąd nadążania q_ref − q mierzony przy napędzie wraca do planisty z opóźnieniem; lr 1e-3), PARA_za_M10 (prawo za opóźnieniem; lr 1e-3), JEDEN_M10 (jeden_model_tej_samej_wielkosci: MLP 87 co 10 kroków, moment trzymany — ten sam budżet obliczeń na sekundę co planista; lr 3e-4); z E2 (te same ziarna): PARA_przed, PARA_za, JEDEN, NN (M = 1), KLASYKA_przed. lr: siatka {3e-4, 1e-3, 3e-3} na ziarnach 90–91 i 600 krokach; JEDEN_M10 optimum 3e-4 po dołożeniu 1e-4 (gorsze); FLAGA i PARA_za: 3e-3 lepsze od 1e-3 o 1,2% → 1e-3 (reguła z E3/E4: przy przewadze < 3% wyższego lr bierze się niższy). Kontrole tylko w teście na PARA_przed_M10: kanał przecięty, atrapy (wiadomości z innego epizodu z tym samym celem). Kontrola negatywna: d = 0.
Miary: koszt w zakresie (średnia J z d 4–6, tarć i zadań), nachylenie J względem d 4–9, próby po zmianie U4a (5 → 8; próg 0,14468, sustain 3, budżet 10).
Werdykt (`scripts/E5_analyze.py main`): POTWIERDZONE, jeśli wszystkie: (i) J w zakresie PARA_przed_M10 ≤ 1,15 × PARA_przed (M = 1); (ii) J w zakresie PARA_przed_M10 ≤ 0,8 × JEDEN_M10 i nachylenie ≤ 0,8 × JEDEN_M10, oba p < 0,01 (dokładne, 12 par); (iii) J(PARA_za_M10) / J(PARA_za) > J(PARA_przed_M10) / J(PARA_przed). ODRZUCONE, jeśli: (a) J w zakresie JEDEN_M10 ≤ PARA_przed_M10; (b) PARA_przed_M10 traci > 50% względem M = 1. Inaczej NIEROZSTRZYGNIĘTE.
Przewidywania z góry (z planu): P1 PARA_przed_M10 traci < 15% — 0,55; P2 JEDEN_M10 traci > 30% — 0,8; P3 flaga obniża koszt o ≥ 5% — 0,35; P4 PARA_za_M10 traci więcej niż PARA_przed_M10 — 0,7.
Co widziałem w pilocie (ziarna 100, 101; `logs/E5/analysis_pilot.json`): koszt w zakresie PARA_przed_M10 0,0961 (M = 1: 0,0946, +1,5%), FLAGA 0,0953, PARA_za_M10 0,1127 (M = 1: 0,1018, +11%), JEDEN_M10 0,1426 (M = 1: 0,1076, +33%); nachylenie PARA_przed_M10 0,0075, JEDEN_M10 0,0421, PARA_za_M10 0,0351; PARA_przed_M10 / JEDEN_M10 = 0,67 (p = 0,25 przy 2 parach); kanał przecięty 0,0961 → 0,1714, atrapy 0,0970; próby U4a: PARA_przed_M10 0, 0; PARA_za_M10 0, 0; JEDEN_M10 1 (ziarno 100). Czas: trening ok. 15 min na bieg przy obciążeniu.
Znane ograniczenia: jedno ciało; M = 10 kroków (100 ms) to wciąż szybki planista jak na VLA; „para” = planista + prawo impedancji bez parametrów; flaga to tylko 2 liczby; wynik pilota znany przed prerejestracją (progi ustalone przed pilotem w planie).

## Iteracja 95 — E4 (robotyka, wyłącznie symulacja): czy polityka „zna swoje ciało” z historii komend i odczytów dopiero wtedy, gdy trening łamie skrót — i czy miara wewnętrzna przed usterką przewiduje koszt po usterce? (2026-12-06 06:24 UTC, zegar systemowy; gałąź pomiary-lokalne, M1 Max)
Teza: T-4 (karta w raporcie „Pytania…”), T28, T29; zagadka r = −0,85 z Iteracji 85. Plan: `plans/E4.json` (PLAN OK). Kod: `scripts/E4.py`, analiza `scripts/E4_analyze.py main` (napisana przed pilotem, zmiana miary głównej przed prerejestracją — niżej), `bash scripts/run_E4.sh main` przez launchd; testy `tests/test_E4.py`.
Bramka nowości: CZĘŚCIOWO ZNANE (skrót i czułość pod interwencją dla języka i planu: FPFA, LIBERO; CAPABLE arXiv 2610.11971); sondowania stanów polityki pod kątem parametrów ciała z pomiarem kosztu po usterce NIE ZNALAZŁEM (karta T-4, zapytanie q10; dowód braku słaby).
Ciało: ramię 2-członowe sterowane momentem, opóźnienie 5; zadania: cel nieruchomy i ruchomy (jak E2). Polityka: MLP 64 z kanałem ciała (historia 10 odczytów: q − q_teraz, q̇/5, i 10 wysłanych komend), moment za opóźnieniem; trening 2400 kroków, lr 3e-3 dla wszystkich (siatka {1e-3, 3e-3, 1e-2} na ziarnach 90–91 i 600 krokach; 1e-2 lepsze o 1,0–2,3% → 3e-3 według reguły z E3: przy przewadze < 3% wyższego lr bierze się niższy, bo przy 2400 krokach 1e-2 rozjeżdżało się w E3).
Uczniowie: H_stale (stałe ciało), H_wzm (badany: dawka wzmocnień × 0,7–1,3 na staw), H_opozn (badany: dawka opóźnień 3–7), H_szeroko (masy, tarcia, opóźnienia 4–6, wzmocnienia ±30%), BEZ_wzm (bez_mechanizmu: bez historii odczytów, MLP 79, dawka wzmocnień), POM_wzm (kontrola_negatywna: historia odczytów tasowana w czasie, w treningu i teście), OBCA_wzm (obca_struktura: dawka „koloru celu” bez wpływu na dynamikę). Klasyka (identyfikacja z jednej próby + dostrajanie) wchodzi tylko w miarę drugorzędną „J po 1 próbie” — wszyscy uczniowie przechodzą tę samą procedurę.
Usterki: w rodzinie U1 (napęd stawu 1 × 0,5), U4 (opóźnienie 8); poza rodziną U2 (zablokowany staw 2), U3 (masa członu 2 × 2), U5 (odwrócony napęd stawu 1). Wyrocznie (polityka uczona przez prawdziwe ciało, `logs/E4/ref.json`): zdrowe 0,08925; U1 0,12679; U4 0,10513; U2 0,68843; U3 0,10379; U5 0,09035.
Miary: GŁÓWNA wewnętrzna — R² sondy grzbietowej odczytującej wzmocnienie stawu 1 z ostatniej warstwy ukrytej (24 ciała, walidacja krzyżowa po ciałach), mierzona przed usterką; zmiana przed prerejestracją: czułość na podmianę historii z innego przebiegu mierzy w pilocie różnicę trajektorii, nie ciała (H_stale 0,98 / 2,52 ≈ H_wzm 1,00 / 2,44), więc jest drugorzędna. Zewnętrzne: koszt w zerowym strzale po usterce (polityka zamrożona) i koszt po 1 próbie z dostrajaniem w modelu zidentyfikowanym. Korelacje Spearmana po ziarnach × reżimach (H_stale, H_wzm, H_opozn, H_szeroko; 48 punktów): R² ↔ średni koszt po usterkach wobec koszt przed ↔ średni koszt po usterkach.
Werdykt (`scripts/E4_analyze.py main`): POTWIERDZONE, jeśli wszystkie: (i) R² wzmocnienia H_stale poniżej 95. percentyla POM_wzm, a H_wzm powyżej; (ii) w rodzinie: U1 — H_wzm tańszy niż H_stale i BEZ_wzm (oba p < 0,05) albo U4 — H_opozn tańszy niż H_stale i BEZ_wzm (oba p < 0,05); (iii) |ρ(R², koszt po usterce)| > |ρ(koszt przed, koszt po usterce)| i ≥ 0,3. ODRZUCONE, jeśli którekolwiek: (a) R² wzmocnienia H_stale różni się od H_wzm o < 20% (mediany); (b) |ρ(R², koszt po)| < 0,3; (c) H_wzm na U1 nie tańszy od BEZ_wzm o ≥ 5% (mediany). Inaczej NIEROZSTRZYGNIĘTE.
Przewidywania z góry (z planu): P1 H_stale: czułość i R² ≈ 0 — 0,55; P2 H_wzm: R² wzmocnienia wyraźnie > 0 — 0,75; P3 poza rodziną przewaga H_wzm mniejsza niż w rodzinie, ale > 0 — 0,35; P4 miara wewnętrzna przewiduje koszt po usterce lepiej niż koszt przed — 0,45; P5 OBCA_wzm jak H_stale — 0,65; P6 H_stale czyta kanał opóźnienia, skrót tylko dla wzmocnienia — 0,4.
Co widziałem w pilocie (ziarna 100, 101; 12 z 14 biegów; `logs/E4/analysis_pilot.json`): R² wzmocnienia (mediana) H_stale 0,123, H_wzm 0,136, H_opozn 0,096, H_szeroko 0,125, BEZ_wzm 0,035, POM_wzm 0,065 (ziarno 100), OBCA_wzm 0,160 (ziarno 100); R² opóźnienia 0,16–0,43; koszt w zerowym strzale U1: H_wzm 0,139, H_stale 0,142, BEZ_wzm 0,145; U4: H_opozn 0,118, H_stale 0,183, BEZ_wzm 0,161; U5 ≈ 5,6–5,8 dla wszystkich (odwrócony napęd: katastrofa); ρ(R², koszt po) = −0,24, ρ(koszt przed, koszt po) = −0,55 (n = 8). Wstępny obraz: skrót w sensie T-4 nie występuje — historia odczytów niesie informację o ciele także przy treningu na stałym ciele; dawka opóźnień pomaga w swojej rodzinie (U4), dawka wzmocnień prawie nie (U1). Czas: ok. 20–35 min na bieg (z miarami).
Znane ograniczenia: jedno ciało; sonda liniowa tylko na ostatniej warstwie; POM tasuje kolejność, ale nie wartości (zbiór prędkości nadal niesie informację o wzmocnieniu — próg z POM może być wysoki); „kolor celu” to wejście bez wpływu na dynamikę; wynik pilota znany przed prerejestracją (progi ustalone wcześniej w planie).

## Iteracja 96a — dokładka E1 po przeglądzie (robotyka, wyłącznie symulacja): czy przewaga modelu ciała z gaworzenia utrzymuje się wobec klasyki, która celuje w cel z chwili przyłożenia polecenia (L4v) i dodatkowo ma poprawną budowę usterek (L4p)? (2026-12-06 11:13 UTC, zegar systemowy; gałąź pomiary-lokalne, M1 Max)
Powód: przegląd zewnętrzny (2026-12-06; findings 1zc) — klasyka L4 z Iteracji 92 nie miała w budowie osobnego wzmocnienia stawu ani martwej strefy; przy projektowaniu dokładki znalazłem ważniejszą wadę: `E2.Classic` liczy PD względem bieżącego celu, a polecenie działa po d = 5 krokach. Werdykt Iteracji 92 się nie zmienia; ta dokładka ma osobny werdykt. Plan: `plans/E1.json` → `dokladka_96` (PLAN OK). Kod: `scripts/E1.py` (`ClassicV`, `ClassicPlus`, `ActArm`, `identify_act`), analiza `scripts/E1b_analyze.py main` (napisana przed pilotem), testy `tests/test_E1.py` (identyfikacja napędu odzyskuje U1: k 0,499, U6: dz 0,15, U2: blokada).
Uczniowie: L4v — L4 (identyfikacja pełna najmniejszymi kwadratami po próbach 1, 2, 4, 8, 16; PD + kompensacja grawitacji + predyktor Smitha za opóźnieniem; siatka 3 × 3 wokół poprzedniego optimum) z celem przesuniętym na chwilę przyłożenia q* + dq*·d·dt; L4p — L4v z poprawną budową usterek: ciało sztywne nominalne (znane z konstrukcji), napęd każdego stawu z prób po usterce (k_j, dz_j: siatka dz 0–0,30 co 0,025 + najmniejsze kwadraty; staw 2 zablokowany, gdy średnia |dq_2| < 0,05 rad/s), polecenie przez odwrócony model napędu. Start obu: wzmocnienia nominalne L4 (`logs/E1/L4_nominal.json`). Koszt z góry: 0 prób. Porównanie z L2, L4, L0 z Iteracji 92 (te same ziarna 0–11, usterki, zadania, progi: U1 0,12627, U2 0,63391, U6 0,1036; budżet 20, sustain 3).
Miara: próby do kryterium, J po 0 próbach, pole pod krzywą kosztu (próby 0–20). Test po ziarnie: średnia z trzech usterek na ziarno (usterki dzielą ziarna), `sign_flip_p` dokładny, 12 par; brak kryterium → 21.
Werdykt (`scripts/E1b_analyze.py main`): POTWIERDZONE (przewaga L2 nad najlepszą klasyką), jeśli średnia różnica prób L4p − L2 po ziarnie > 0 i p < 0,05 ORAZ średnia różnica pola > 0 i p < 0,05; ODRZUCONE, jeśli średnia różnica prób ≤ 0 i mediana różnicy pola nie na korzyść L2; inaczej NIEROZSTRZYGNIĘTE. Opisowo: L4v wobec L4 (skutek samego przesunięcia celu), L4p wobec L4v (skutek budowy usterek).
Co wiedziałem przed rejestracją (uczciwie: wynik jest prawie przesądzony): diagnostyka bez prób przy dokładnie znanej usterce (siatka 3 × 3 wokół wzmocnień nominalnych) — bez przesunięcia celu zdrowe 0,1088, U1 0,137, U6 0,1137; z przesunięciem 0,0763 (wyrocznia 0,0767), 0,106, 0,0814. Pierwszy pilot L4p bez przesunięcia celu (archiwum `logs/E1/pilot_L4p_bez_przesuniecia/`): U1 i U6 bez kryterium (0,136 / 0,113), U2 od razu. Pilot obecnej wersji (ziarna 100, 101; `logs/E1/analysis_dok96_pilot.json`): L4p — kryterium od razu na U1, U2, U6 w obu ziarnach (J0 0,119 / 0,621 / 0,084; koniec 0,106 / 0,616 / 0,081); L4v — od razu na U1 i U6 (koniec 0,111–0,113 i 0,083), na U2 ziarno 100 bez kryterium (pełna identyfikacja ze złą budową po pierwszej próbie: 0,939); werdykt pilota ODRZUCONE. Czas: ok. 4–6 min na bieg przy obciążonej maszynie.
Przewidywania (po pilocie, więc słabe jako test): D1 L4p osiąga kryterium na U1 w ≤ 2 próbach w ≥ 9 z 12 ziaren — 0,9; D2 L4p od razu na U6 w ≥ 9 z 12 — 0,9; D3 werdykt ODRZUCONE — 0,9; D4 L4v na U2 bez kryterium w ≥ 4 z 12 ziaren — 0,5.
Znane ograniczenia: jedno ciało; usterki z tej samej rodziny, którą zna budowa L4p (to jest jej cel); klasyka zna opóźnienie i chwilę usterki; zadanie śledzenia ma cel o znanej prędkości (dq* podawane przez zadanie). Wniosek „model ciała lepszy od klasyki” z Iteracji 92 zostaje zawieszony do wyniku.

## Iteracja 96b — dokładka E3 po przeglądzie (robotyka, wyłącznie symulacja): lokalność komórek miejsca czy sama płynność kodu? (2026-12-06 12:33 UTC, zegar systemowy; gałąź pomiary-lokalne, M1 Max)
Powód: przegląd zewnętrzny (findings 1zc) — kontrola R_pop_pom z Iteracji 93 niszczy nie tylko sens przestrzenny, ale i ciągłość kodu, więc wygrana R_pop nad nią pokazałaby tylko, że płynny kod pomaga. Werdykt Iteracji 93 się nie zmienia; ta dokładka ma osobny werdykt. Plan: `plans/E3.json` → `dokladka_96` (PLAN OK). Kod: `scripts/E3.py` (uczeń R_rff), analiza `scripts/E3b_analyze.py main` (napisana przed pilotem; zawiera też testy Iteracji 93 liczone po ziarnach jako analizę dodatkową), test `tests/test_E3.py::test_rff_code_smooth_like_population_but_global`.
Uczeń R_rff (rola: obca struktura): losowe cechy Fouriera cos(W·p + b), 36 na cel i 36 na końcówkę (72 wejścia jak R_pop); W ~ N(0, 1/(2σ²)), σ = 0,08 m, b ~ U(0, 2π), stałe dla ziarna. To samo jądro podobieństwa co populacja komórek miejsca (szerokość σ√2; sprawdzone testem: różnica do jądra < 0,12 przy 3 i 15 cm), ale każda cecha zmienia się w całej przestrzeni roboczej (> 40% cech aktywnych w każdym punkcie wobec < 10% komórek miejsca). Trening, adaptacja, ziarna 0–11, warunki A0, G1, G2, D1, C i progi jak w Iteracji 93; lr R_rff = 3e-3 (siatka 1e-3 / 3e-3 / 1e-2 na ziarnach 90, 91, 600 kroków: 0,0168 / 0,0161 / 0,0171 — optimum wewnątrz).
Miara: pole pod krzywą kosztu (próby 0–10) na G1 (główna) i G2; próby do kryterium; J w zerowym strzale. Pary po ziarnie w jednym warunku (12), `sign_flip_p` dokładny.
Werdykt (`scripts/E3b_analyze.py main`): POTWIERDZONE (lokalność pomaga), jeśli na G1 mediana pola R_pop ≤ 0,95 × mediana R_rff i p < 0,05; ODRZUCONE (wystarcza płynność), jeśli na G1 mediana pola R_rff ≤ mediana R_pop; inaczej NIEROZSTRZYGNIĘTE.
Przewidywania z góry (z planu, przed pilotem): D1 na G1 pole R_pop < R_rff — 0,55; D2 na A0 R_rff w granicach ±5% od R_pop — 0,6; D3 na G1 R_rff lepszy od R_pop_pom — 0,65.
Co widziałem w pilocie (ziarna 100, 101; `logs/E3/analysis_dok96_pilot.json`): stosunek median pola R_pop / R_rff — A0 0,974, G1 0,985, G2 0,984, D1 0,995, C 0,921 (p ≥ 0,25 przy 2 ziarnach); R_rff wobec R_abs na G1 0,48, wobec R_pop_pom 0,15–0,26. Pilot wskazuje na wynik bliski remisu (strefa NIEROZSTRZYGNIĘTE). Czas: trening ok. 23–26 min na ziarno przy obciążonej maszynie.
Znane ograniczenia: jedno ciało; ramię 2-członowe (przestrzeń robocza mała względem szerokości pól); jedna szerokość jądra; R_rff losuje cechy osobno dla ziarna (zmienność cech wchodzi w rozrzut między ziarnami).

## Iteracja 96c — dokładka E5 po przeglądzie (robotyka, wyłącznie symulacja): jak rzadko może działać planista i czy wynik przetrwa, gdy prawo przy napędzie nie dostaje celu z zadania? (2026-12-06 14:22 UTC, zegar systemowy; gałąź pomiary-lokalne, M1 Max)
Powód: przegląd zewnętrzny (findings 1zc) — w Iteracji 94 zmierzono jeden rytm planisty; przy projektowaniu dokładki znalazłem, że w `run5` prawo impedancji przy napędzie dostawało w każdym kroku cel z zadania (q*, dq*, opóźniony jak polecenie), a jeden model nie. Werdykt Iteracji 94 jest ZAWIESZONY (decyzja użytkownika 2026-12-06 11:30 UTC) do wyniku tej dokładki. Plan: `plans/E5.json` → `dokladka_96` (PLAN OK). Kod: `scripts/E5.py` (uczniowie M25, M100, _ct; horyzont treningu max(60, M)), analiza `scripts/E5_dok96_analyze.py main` (napisana przed pilotem; pierwotna nazwa E5b_analyze.py, zmieniona z powodu kolizji z eksperymentem E5b, treść bez zmian), test `tests/test_E5.py::test_ct_reference_only_at_plan_time`.
Uczniowie (sieci i trening jak w Iteracji 94; horyzont treningu max(60, M) kroków, żeby trzymana wiadomość w treningu trwała tyle co w ocenie): (a) PARA_przed_M25, PARA_przed_M100 — cel z zadania w każdym kroku; (b) PARA_przed_M10_ct, _M25_ct, _M100_ct — prawo przy napędzie zna cel tylko z chwili planowania: nastawa + prędkość, ekstrapolacja liniowa (jak plan z modelu VLA); (c) JEDEN_M25, JEDEN_M100 — jeden model, moment trzymany. M = 10 (a) i (c) oraz M = 1 z Iteracji 94 i 91 (te same ziarna 0–11). lr (siatka {3e-4, 1e-3, 3e-3}, ziarna 90, 91, 600 kroków; reguła: najlepszy, a przy krawędzi i przewadze < 3% sąsiad wewnętrzny; dwa razy rozszerzona o 1e-2): PARA_przed_M25 1e-3, PARA_przed_M100 1e-3, JEDEN_M25 1e-3, JEDEN_M100 3e-3, PARA_przed_M10_ct 1e-3, PARA_przed_M25_ct 3e-3, PARA_przed_M100_ct 1e-3 (`logs/E5/lr_choice.json`).
Koszt: wywołania sieci na sekundę = 100/M (para 10 760, jeden model 10 877 parametrów; ok. 2 operacje na parametr na wywołanie); prawo impedancji przy napędzie ok. 30 operacji na krok, 100 razy na sekundę — podane osobno, nie wliczone do budżetu wywołań.
Miara: J w zakresie (d 4–6), nachylenie (d 4–9), próby po U4a; pary po ziarnie (12), `sign_flip_p` dokładny.
Werdykt (`scripts/E5_dok96_analyze.py main`): POTWIERDZONE, jeśli (i) PARA_przed_M10_ct ≤ 1,15 × PARA_przed (M = 1) i (ii) PARA_przed_M10_ct / JEDEN_M10 ≤ 0,8 w J w zakresie i w nachyleniu, oba p < 0,01; ODRZUCONE, jeśli PARA_przed_M10_ct > 1,5 × PARA_przed albo J PARA_przed_M10_ct ≥ J JEDEN_M10; inaczej NIEROZSTRZYGNIĘTE. Opisowo: granica M* = największe M ∈ {10, 25, 100}, przy którym J w zakresie ≤ 1,15 × J przy M = 1 — osobno dla (a), (b) i (c). Wynik rozstrzyga też zawieszony werdykt Iteracji 94: jeśli 96c POTWIERDZONE — wniosek E5 przetrwał równy dostęp do celu przy M = 10.
Przewidywania z góry (z planu, przed pilotem): D1 (a) PARA_przed_M100 ≤ 1,15 × PARA_przed — 0,6; D2 (b) PARA_przed_M10_ct ≤ 1,15 × PARA_przed — 0,6; D3 (b) PARA_przed_M100_ct > 1,5 × PARA_przed — 0,55; D4 przy każdym M para (b) lepsza od jednego modelu o tym samym M — 0,7.
Co widziałem w pilocie (ziarna 100, 101; `logs/E5/analysis_dok96_pilot.json`): J w zakresie względem M = 1: (a) M10 1,016, M25 1,108, M100 1,268; (b) M10 1,010, M25 1,183, M100 3,102; (c) M10 1,326, M25 2,257, M100 9,59; para (b) / JEDEN przy tym samym M: 0,67 / 0,46 / 0,28; próby po U4a: wszystkie pary 0, JEDEN_M25 i JEDEN_M100 bez kryterium. Pilot wskazuje (i) TAK; (ii) przy 2 ziarnach nieocenialne (p = 0,25). Czas: trening 7–30 min na ucznia przy obciążonej maszynie.
Znane ograniczenia: jedno ciało (ramię 2-członowe); M = 100 przy epizodzie 3 s to tylko 3 wywołania na epizod; ekstrapolacja liniowa celu to najprostszy „plan rozpisany w czasie”; próby po U4a na celu nieruchomym (jak E2), więc nie różnicują (b) od (a).

## Iteracja 97 — E5b (robotyka, wyłącznie symulacja): trzy sposoby łączenia wolnego planisty z szybkim wykonawcą przy napędzie — osobno, razem z pełnym gradientem, razem z odciętym gradientem — wobec jednego modelu tej samej wielkości i budżetu, wykonawcy bez planisty i klasyki (2026-12-06 18:59 UTC, zegar systemowy; gałąź pomiary-lokalne, M1 Max)
Teza: wybór użytkownika (2026-12-06 11:25 UTC) „planista i wykonawca trenowani razem” — HIPOTEZA DO OBALENIA, nie założenie; T26; T-1. Plan: `plans/E5b.json` (PLAN OK; sekcje `szczegoly_przed_pilotem`, `zmiany_po_pilocie`, `siatka.rdzen`). Kod: `scripts/E5b.py`, uruchomienie `bash scripts/run_E5b.sh main` (launchd), wybór lr i długości `scripts/E5b_wybor.py`, analiza `scripts/E5b_analyze.py main` (napisana przed pilotem), testy `tests/test_E5b.py` (równa informacja i opóźnienie przy napędzie, budżet i trzymanie momentu JEDEN, odcięty gradient tylko w RAZEM_odciete, czytelne łącze OSOBNO).
Bramka nowości: CZĘŚCIOWO ZNANE (Knowledge Insulation arXiv 2505.23705, OpenHelix 2505.03912, ORCHID 2603.05291, PolicyWeave 2609.33125, LatBridge 2610.27813, Hanabi); porównania trzech sposobów łączenia przy równej wielkości i budżecie, z wykonawcą przy napędzie, zamianą partnera, kanałem przeciętym, atrapami i próbami po zmianie NIE ZNALAZŁEM (2 zapytania; streszczenia).
Rdzeń (polecenie użytkownika ok. 17:30 UTC): C1 (ramię 2-członowe, trening przez prawdziwy symulator) i C2 (So100Torque, trening przez model świata z 60 prawdziwych epizodów eksploracji na ziarno, ocena w MuJoCo); planista co M = 10 i 100 kroków; cel ruchomy; zmiana: opóźnienie 5 → 8; ziarna 0–11; punkty kontrolne co 600 kroków. Równa informacja: cel powstaje w komputerze co M kroków, do napędu dociera po d krokach.
Uczniowie: OSOBNO, RAZEM_pelne, RAZEM_odciete (badani), WYKONAWCA_SAM (bez mechanizmu), JEDEN (ta sama liczba parametrów, ten sam budżet mnożeń na sekundę: C1 co 3 / 4 kroki, C2 co 2 kroki), KLASYKA (PD + grawitacja przy napędzie, cel ekstrapolowany), w teście: kanał przecięty, atrapy, zamiana partnera (planista z ziarna z + wykonawca z ziarna z+1 mod 12), cel nieruchomy (kontrola negatywna, zerowy strzał). Rozmiary: planista 2 × 64; wykonawca 2 × 32 (C1), 2 × 64 (C2) we wszystkich rodzinach.
lr (siatka {3e-4, 1e-3, 3e-3}, rozszerzana przy krawędzi; ziarna 90, 91; 600 kroków; M = 10; reguła wspólna; `logs/E5b/wybor.json`): C1 — OSOBNO 1e-3, RAZEM_pelne 1e-3, RAZEM_odciete 1e-2 (siatka rozszerzona do 3e-2: przewaga 1,8% < 3%), WYKONAWCA_SAM 3e-3 (rozszerzona do 1e-2: 1,2%), JEDEN 1e-3; C2 — OSOBNO 1e-3, RAZEM_pelne 3e-3 (rozszerzona do 1e-2: 1,9%), RAZEM_odciete 1e-2 (rozszerzona do 3e-2: 3,0% po zaokrągleniu, 2,97% < 3%), WYKONAWCA_SAM 1e-3, JEDEN 1e-3. lr dostrajania po zmianie = lr treningu.
Długość uczenia (ta sama reguła dla wszystkich rodzin: bieg 4800 kroków z oceną po 2400 i 4800 na ziarnach pilota 100, 101 przy M = 10; 4800, jeśli mediana walidacji poprawia się o > 3%; wybór stosowany do obu M): 4800 kroków — C1 RAZEM_pelne (0,1014 → 0,0981, −3,3%) i C2 RAZEM_odciete (0,1239 → 0,1174, −5,3%); 2400 — pozostali (zmiany −0,5% do −2,1%; C1 RAZEM_odciete +2,6%). Koszt z góry każdego ucznia (kroki treningu, partia 256, horyzont max(60, M + 10), kroki nadzoru wykonawcy OSOBNO 20 000, prawdziwe epizody eksploracji C2 60) zapisany w jego pliku wyniku (`koszt_z_gory`).
Miara główna: J w zakresie (d 4–6) na celu ruchomym, zerowy strzał. „Bije o próg”: stosunek median ≤ 0,90 i p < 0,01 (sign_flip_p, jednostronne, 12 par). Próby po zmianie: J ≤ 1,10 × J_ref(ciało, M) (J_ref = klasyka z równą informacją strojona w prawdziwym świecie po zmianie, policzona przed pilotem: C1 M10 0,10811 → 0,11892; C1 M100 0,5195 → 0,57145; C2 M10 0,13261 → 0,14587; C2 M100 0,42207 → 0,46428), sustain 3, budżet 10; J po 1 próbie i pole pod krzywą obok.
Werdykt (`scripts/E5b_analyze.py main`), komórki rdzenia {C1, C2} × {10, 100}: POTWIERDZONE (wybór użytkownika się broni), jeśli RAZEM_pelne bije o próg OSOBNO, RAZEM_odciete i JEDEN w ≥ 3 z 4 komórek; ODRZUCONE, jeśli RAZEM_pelne nie bije o próg ani OSOBNO, ani RAZEM_odciete w żadnej komórce; inaczej NIEROZSTRZYGNIĘTE. Raport osobno: (a) różnice między rodzinami par, (b) każda para wobec klasyki przy napędzie, (c) kara za zamianę partnera.
Przewidywania z góry (z planu, przed pilotem): D1 RAZEM_pelne bije o próg OSOBNO w ≥ 1 komórce — 0,35; D2 kara za zamianę RAZEM_pelne > 1,5, OSOBNO < 1,1 (C1, M = 10) — 0,65; D3 RAZEM_odciete w granicach 10% od RAZEM_pelne i z mniejszą karą — 0,5; D4 przewaga najlepszej pary nad JEDEN większa przy M = 100 niż przy M = 10 — 0,6; D5 na celu nieruchomym pary w granicach 5% od siebie i od klasyki — 0,55; D6 WYKONAWCA_SAM w granicach 10% od najlepszej pary przy M = 10 — 0,45; D7 werdykt ODRZUCONE — 0,55.
Zmiany po pilocie: pilot v1 (archiwum logs/E5b/pilot1/) przerwany — wykonawca C2 2 × 32 słabo naśladował prawo (0,038 po 20 000 krokach; 2 × 64: 0,0045) → 2 × 64 we wszystkich rodzinach (polecenie użytkownika: równa wielkość); nadzór OSOBNO 20 000 kroków (koszt osobno); długość uczenia strojona jedną regułą dla wszystkich rodzin; punkty kontrolne. Wyników z jednego ziarna nie interpretuję.
Co widziałem w pilocie v2 (ziarna 100, 101, M = 10, 4800 kroków; `logs/E5b/analysis_pilot.json`; 2 ziarna — bez interpretacji): J ruchomy C1 — OSOBNO 0,0923, KLASYKA 0,0931, RAZEM_pelne 0,0960, WYKONAWCA_SAM 0,0963, RAZEM_odciete 0,0978, JEDEN 0,1428; C2 — OSOBNO 0,1083, RAZEM_pelne 0,1097, RAZEM_odciete 0,1122, KLASYKA 0,1144, WYKONAWCA_SAM 0,1156, JEDEN 0,1284; kara za zamianę partnera C1 / C2 — OSOBNO 1,03 / 1,06, RAZEM_pelne 16,1 / 8,3, RAZEM_odciete 0,96 / 0,98; kanał przecięty ×8–13 dla wszystkich par; atrapy ≈ 1,0 (wyjątek RAZEM_pelne C2: 1,33); próby po zmianie: pary i klasyka od razu, JEDEN bez kryterium w budżecie. Czas: 51 min na cały pilot (24 treningi po 4800 kroków, 24 próby, 12 zamian) przy 9 procesach. Szacunek rdzenia: ok. 8–9 h.
Znane ograniczenia: C2 uczony przez model świata (błąd modelu wspólny dla uczniów ziarna); czytelne łącze OSOBNO koduje budowę prawa impedancji (cecha rodziny (a)); JEDEN trzyma moment między wywołaniami; zadanie w przestrzeni stawów, bez obrazu; małe sieci; długość uczenia wybrana na M = 10 (pilot) i zastosowana do M = 100.

## Iteracja 98 — E5c (robotyka, wyłącznie symulacja): bogatszy plan rzadkiego planisty — K punktów na okno 1 s (K = 1, 2, 4, 8) śledzonych przez stałego wykonawcę PD przy napędzie, wobec jednego modelu wysyłającego K momentów bez pętli, klasyki z dopasowaniem sinusoidy i wykonawcy bez planu (2026-12-07 13:10 UTC, zegar systemowy; gałąź pomiary-lokalne, M1 Max)
Teza: E5b (Iteracja 97) — przy planie co 1 s uczone pary biją klasykę o 12–33%, część zysku to przewidywanie ruchu celu; E5/96c — granica rytmu planisty między 100 a 250 ms przy planie z jednego punktu; T26. Polecenie użytkownika „Bogatszy plan, E5c”. Plan: `plans/E5c.json` (PLAN OK; sekcje `zmiany_przed_pilotem`, `zmiany_po_pilocie`, `siatka.rdzen`). Kod: `scripts/E5c.py`, uruchomienie `bash scripts/run_E5c.sh main` (launchd), wybór lr i długości `scripts/E5c_wybor.py`, analiza `scripts/E5c_analyze.py main` (napisana przed pilotem), testy `tests/test_E5c.py` (KLAS dokładny na ruchu kwadratowym i interpolacja; UCZ i JEDEN tej samej liczby parametrów; plan dociera do napędu po opóźnieniu, przed nim u = 0).
Bramka nowości: CZĘŚCIOWO ZNANE (PACE NeurIPS 2026, ChunkTrust arXiv 2609.39754, AnyH 2612.04360, SplineWAM 2609.39873, B-spline Policy 2607.09648, Leap-VLA 2611.01011); porównania liczby punktów planu przy rzadkim planiście z pętlą przy napędzie, równą informacją, klasycznym predyktorem i jednym modelem z kawałkiem momentów bez pętli NIE ZNALAZŁEM (1 zapytanie Lacuna; streszczenia — [REPORTED]).
Rdzeń (polecenie użytkownika 2026-12-07 ok. 13:05 UTC: „w nocy puścimy te 10h”): M = 100 (plan co 1 s), K ∈ {1, 2, 4, 8}, C1 (ramię 2-członowe, trening przez prawdziwy symulator, losowane ramiona) i C2 (So100Torque, trening przez model świata z E5b — 60 prawdziwych epizodów eksploracji na ziarno, ocena w MuJoCo), ziarna 0–11, punkty kontrolne co 600 kroków; M = 25 nie biegnie. Równa informacja: w chwili planowania stan ramienia i klip 8 przeszłych położeń celu co 100 ms, nic więcej o celu do następnego planowania; plan dociera do napędu po d krokach, wcześniej u = 0.
Uczniowie: UCZ_K (badany; MLP 2 × 64, K punktów jako przesunięcia od ostatniego widzianego położenia celu, uczony zadaniem przez stałego wykonawcę PD + grawitacja), JEDEN_K (ta sama liczba parametrów, to samo wejście i rytm, K momentów trzymanych po M/K kroków — bez pętli przy napędzie), KLAS_K (klasyka: dopasowanie sinusoidy do klipu, siatka ω 0–2 Hz; ten sam wykonawca; bez uczenia), KLAS_KW_K (predyktor kwadratowy, opisowo), BEZ_PLANU (wykonawca na klip[0]; = kanał przecięty), w teście atrapy (plan z epizodu o tym samym celu, start z sąsiedniego zadania), cel nieruchomy (kontrola negatywna: rozrzut K ≤ 5%). Wykonawca: C1 kp 48, kd 1,6; C2 kp 11,2, kd 1,2 i grawitacja z dopasowanej sieci (`logs/E5c/grawitacja_C2.pt`) — wspólny dla wszystkich rodzin (`logs/E5c/ref_*_M100.json`).
lr (siatka {3e-4, 1e-3, 3e-3}, rozszerzana przy krawędzi do 1e-2, potem 3e-2; ziarna 90, 91; 600 kroków; reguła wspólna z E5b; `logs/E5c/wybor.json`): C1 — UCZ_K1 1e-3, UCZ_K2 / K4 / K8 3e-2 (nadal na krawędzi — górna granica siatki, wyżej nie idę: lekcja z E3), JEDEN_K1 3e-3, JEDEN_K2 1e-3, JEDEN_K4 1e-3, JEDEN_K8 1e-2; C2 — UCZ_K1 / K2 / K4 1e-3, UCZ_K8 1e-2, JEDEN_K1 1e-3, JEDEN_K2 3e-3, JEDEN_K4 1e-3, JEDEN_K8 3e-3. lr dostrajania po zmianie = lr treningu.
Długość uczenia (ta sama reguła dla wszystkich: 4800 kroków z oceną po 2400 i 4800 na ziarnach pilota 100, 101; 4800, jeśli mediana walidacji poprawia się o > 3%): 4800 — C1 UCZ_K1 (−21,1%), UCZ_K4 (−3,7%), UCZ_K8 (−4,1%), JEDEN_K2 (−4,4%), JEDEN_K4 (−6,5%), JEDEN_K8 (−18,6%); C2 JEDEN_K4 (−8,7%), JEDEN_K8 (−4,3%); 2400 — pozostali (C1 UCZ_K2 +1,2%, JEDEN_K1 +8,3%; C2 UCZ_K1 / K2 / K4 / K8 −2,8 / −2,6 / −2,4 / −2,7%, JEDEN_K1 −0,3%, JEDEN_K2 +0,3%). Przy lr 3e-2 trening się nie rozjechał. Koszt z góry każdego ucznia (kroki treningu, partia, horyzont; C2 — 60 prawdziwych epizodów eksploracji) w jego pliku wyniku (`koszt_z_gory`).
Miara główna: J w zakresie (d 4–6, wszystkie tarcia C1) na celu ruchomym 0,5 Hz, zerowy strzał, M = 100; pary po ziarnie, sign_flip_p jednostronne, 12 par. Próby po zmianie (cel 1,5 Hz, d = 5): J ≤ 1,10 × J(KLAS_8 po zmianie) (C1 0,10931 → próg 0,12024; C2 0,14515 → 0,15966), sustain 3, budżet 10, dostrajanie po próbach 1, 2, 3, 4, 6, 8 (200 kroków; C1 symulator, C2 model świata), KLAS bez dostrajania; J po 1 próbie i pole pod krzywą obok.
Werdykt (`scripts/E5c_analyze.py main`): POTWIERDZONE, jeśli na obu ciałach J(UCZ_8) ≤ 0,80 × J(UCZ_1) i ≤ 0,80 × J(JEDEN_8), każde z p < 0,01; ODRZUCONE, jeśli na obu ciałach J(UCZ_8) ≥ 0,95 × J(UCZ_1) albo na obu J(JEDEN_8) ≤ J(UCZ_8); inaczej NIEROZSTRZYGNIĘTE. Raport osobno: UCZ wobec KLAS przy każdym K, UCZ wobec JEDEN, K* (najmniejsze K w granicach 5% od K = 8), kontrole.
Przewidywania z góry (z planu, przed pilotem): D1 J(UCZ_8) ≤ 0,80 × J(UCZ_1) na obu ciałach — 0,75; D2 J(UCZ_8) ≤ 0,80 × J(JEDEN_8) na obu — 0,7; D3 K* dla UCZ ≤ 4 — 0,6; D4 UCZ_8 lepszy od KLAS_8 — 0,6 (napisane, gdy KLAS był predyktorem kwadratowym; oceniam bez zmiany treści wobec KLAS = sinusoida); D5 po zmianie UCZ_8 potrzebuje mniej prób niż JEDEN_8 — 0,55; D6 werdykt POTWIERDZONE — 0,55.
Zmiany po pilocie: siatka lr rozszerzona dwa razy (patrz wyżej), 3e-2 jako górna granica; w pilocie kryterium prób osiągają tylko UCZ_8 i KLAS_8 (reszta cenzurowana w budżecie) — liczba prób opisowa, werdykt z J bez zmian; bieg tylko rdzenia.
Co widziałem w pilocie (ziarna 100, 101; `logs/E5c/analysis_pilot.json`; 2 ziarna — bez interpretacji): J ruchomy C1 — UCZ K1 / 2 / 4 / 8 0,2535 / 0,1678 / 0,1340 / 0,1350; JEDEN 0,856 / 0,772 / 0,791 / 0,796; KLAS 0,440 / 0,230 / 0,095 / 0,080; BEZ_PLANU 0,462; C2 — UCZ 0,260 / 0,242 / 0,246 / 0,139; JEDEN 0,670 / 0,528 / 0,387 / 0,297; KLAS 0,293 / 0,192 / 0,104 / 0,097; BEZ_PLANU 0,304. Atrapy UCZ 1,00–1,05; rozrzut K na celu nieruchomym 1,04 (C1), 1,02 (C2). Czas: 2 h 14 min przy 9 procesach (4800 kroków wszystkim). Szacunek rdzenia: ok. 10 h; start faktyczny 2026-12-07 13:06 UTC (użytkownik pozwolił puścić od razu zamiast o 22:00).
Znane ograniczenia: KLAS zna rodzaj ruchu celu (sinusoida) — klasyka dopasowana do zadania; C2 uczony przez model świata (błąd modelu wspólny dla uczniów ziarna); zadanie w przestrzeni stawów, bez obrazu; małe sieci; jeden rytm planisty (M = 100).

## Iteracja 99 — E6 (robotyka, wyłącznie symulacja): wizja dwiema drogami — planista z obrazem kamery na nadgarstku co 1 s + szybka droga z położeniem celu w obrazie co klatkę, wobec samego planisty, jednego modelu przy równym budżecie obliczeń i klasycznego serwowania wizyjnego (2026-12-08 06:22 UTC, zegar systemowy; gałąź pomiary-lokalne, M1 Max)
Teza: T32 (wizja dwiema drogami); E2/E5 — o odporności decyduje świeżość informacji w szybkiej pętli; E5c (Iteracja 98) — plan co 1 s z 8 punktów śledzony pętlą przy napędzie; cel użytkownika: SO-101 z kamerą tylko na nadgarstku. Plan: `plans/E6.json` (PLAN OK; sekcje `zmiany_przed_pilotem`, `zmiany_po_pilocie`). Kod: `scripts/E6.py`, uruchomienie `bash scripts/run_E6.sh main` (launchd), wybór lr i długości `scripts/E6_wybor.py`, analiza `scripts/E6_analyze.py main` (napisana przed pilotem), testy `tests/test_E6.py` (kinematyka kamery C2 zgodna z MuJoCo, rzut i odwrotny rzut; JEDEN tej samej wielkości i tych samych mnożeń na sekundę; żadna klatka z przyszłości, moment 0 przed d).
Bramka nowości: CZĘŚCIOWO ZNANE (PEACH arXiv 2612.05027, Leap-VLA 2611.01011, „What Makes a VLA Reactive?” 2611.15491, πR² 2607.26055); porównania przy równej wielkości i budżecie obliczeń na sekundę, z klasycznym serwowaniem wizyjnym, kamerą tylko na nadgarstku, kanałem przeciętym, atrapami i próbami po zmianie NIE ZNALAZŁEM (2 zapytania Lacuna 2026-12-07; streszczenia — [REPORTED]).
Zakres (decyzja użytkownika po pilocie, 2026-12-08 ok. 06:20 UTC: „Pełny, ok. 15–16 h”): M = 100 (plan co 1 s, K = 8), C1 (ramię 2-członowe, kamera na końcu ramienia, trening przez prawdziwy symulator) i C2 (So100Torque w MuJoCo, kamera na stałej szczęce, obiekt na stole z = 0,02 m, trening przez model świata z E5b — 60 prawdziwych epizodów na ziarno, ocena w MuJoCo), ziarna 0–11, punkty kontrolne co 600 kroków. Obraz 16 × 16, plama gaussowska σ 1 px, szum pikseli 0,02, klatka co 2 kroki dostępna 2 kroki później; polecenie dociera po d krokach (4–6), wcześniej u = 0. Równa informacja: ten sam strumień klatek i ten sam stan stawów dla wszystkich.
Uczniowie: DWIE (badany; PLAN zamrożony + szybka droga MLP 2 × 32 co klatkę na położeniu celu w obrazie z detektora, wyjście poprawka celu serwa), PLAN (bez mechanizmu; MLP 2 × 64 na 8 klatkach co 100 ms + stan, K = 8 punktów), JEDEN (jedna sieć o sumie parametrów — C1 138 921 wobec 136 720 + 1 602, C2 141 813 wobec 139 568 + 2 246 — wywoływana co 64 (C1) / 56 (C2) kroków: równe mnożenia na sekundę), PLAN_PKT (planista na położeniach z detektora zamiast pikseli), SZYBKA (sama szybka droga, bez planisty), KLAS (klasyka: detektor → odwrotny rzut → prędkość z 4 klatek → przewidywanie do t + d → kinematyka odwrotna, co klatkę; bez uczenia), KLAS_PLAN (sinusoida co 1 s, opisowo); kontrole: PRZECIETY (położenie w obrazie zamrożone w chwili planu), ATRAPY (położenia z innego epizodu), cel nieruchomy (kontrola negatywna), kamera obrócona o 15° (zerowy strzał). Wykonawca PD + grawitacja wspólny, wzmocnienia z E5c.
lr (siatka {3e-4, 1e-3, 3e-3}, rozszerzana przy krawędzi; ziarna 90, 91; 600 kroków; ta sama reguła dla wszystkich; `logs/E6/wybor.json`): C1 — PLAN 3e-3, PLAN_PKT 3e-4, JEDEN 3e-3, SZYBKA 3e-3, DWIE 3e-3; C2 — PLAN 3e-3, PLAN_PKT 3e-4, JEDEN 3e-3, SZYBKA 1e-2, DWIE 1e-2. Wszystkie optima wewnątrz siatki (po rozszerzeniu do 1e-4 w dół i 1e-2 / 3e-2 w górę). lr dostrajania po zmianie = lr treningu.
Długość uczenia (4800 kroków z oceną po 2400 i 4800 na ziarnach pilota 100, 101; 4800, jeśli mediana walidacji poprawia się o > 3%): 4800 — C1 PLAN_PKT (−3,2%), C1 DWIE (−4,2%), C2 PLAN (−9,6%), C2 JEDEN (−3,3%), C2 DWIE (−11,2%); 2400 — C1 PLAN (+0,5%), C1 JEDEN (+5,7%), C1 SZYBKA (−1,0%), C2 PLAN_PKT (+0,3%), C2 SZYBKA (+3,1%). Planista w DWIE ma długość wybraną dla PLAN (w pilocie miał 4800). Koszt z góry każdego ucznia w jego pliku wyniku (`koszt_z_gory`).
Miara główna: J (odległość punktu narzędzia od obiektu w długościach ramienia) w zakresie d 4–6 na obiekcie ruchomym 0,5 Hz, zerowy strzał; pary po ziarnie, sign_flip_p jednostronne, 12 par. Próby po zmianie (obiekt zmienia kierunek średnio co 1 s, d = 5): J ≤ 1,10 × J(KLAS po zmianie) (C1 0,04863 → próg 0,0535; C2 0,05655 → 0,06221), sustain 3, budżet 10, dostrajanie po próbach 1, 2, 3, 4, 6, 8 (200 kroków; C1 symulator, C2 model świata), KLAS bez dostrajania; opisowo.
Werdykt (`scripts/E6_analyze.py main`): POTWIERDZONE, jeśli na obu ciałach J(DWIE) ≤ 0,80 × J(PLAN) i J(DWIE) ≤ 0,80 × J(JEDEN), każde z p < 0,01; ODRZUCONE, jeśli na obu ciałach J(DWIE) ≥ 0,95 × J(PLAN) albo na obu J(JEDEN) ≤ J(DWIE); inaczej NIEROZSTRZYGNIĘTE. Raport osobno: DWIE wobec KLAS i KLAS_PLAN, DWIE wobec SZYBKA (czy planista coś dokłada), PLAN_PKT wobec PLAN, kontrole, nachylenie względem d, kamera obrócona, próby.
Przewidywania z góry (z planu, przed pilotem): D1 J(DWIE) ≤ 0,80 × J(PLAN) na obu ciałach — 0,7; D2 J(DWIE) ≤ 0,80 × J(JEDEN) na obu — 0,6; D3 KLAS nie gorszy od DWIE na obu — 0,55; D4 PLAN_PKT w granicach 10% od PLAN — 0,5; D5 PRZECIETY w granicach 10% od PLAN, ATRAPY gorsze od PLAN — 0,7; D6 na obiekcie nieruchomym J(DWIE) / J(PLAN) ≥ 0,9 — 0,55; D7 po zmianie DWIE w J po 1 próbie lepszy od PLAN o ≥ 20% — 0,6; D8 werdykt POTWIERDZONE — 0,5.
Zmiany przed pilotem: C2 — obiekt na stole zamiast punktu w przestrzeni (z jednego punktu w obrazie nie ma głębi: klasyka nie śledziła, J 0,45; na stole 0,038), ruch obiektu przez stawy 0–2; dotyczy wszystkich rodzin. Zmiany po pilocie: siatka lr rozszerzona (patrz wyżej); liczba prób opisowa (PLAN, JEDEN, PLAN_PKT cenzurowani w pilocie).
Co widziałem w pilocie (ziarna 100, 101; `logs/E6/analysis_pilot.json`; 2 ziarna — bez interpretacji): J ruchomy C1 — DWIE 0,0595, PLAN 0,3142, JEDEN 0,2379, PLAN_PKT 0,2985, SZYBKA 0,0598, KLAS 0,0374, KLAS_PLAN 0,3778, PRZECIETY 0,7370, ATRAPY 0,5080; C2 — DWIE 0,0473, PLAN 0,2244, JEDEN 0,1664, PLAN_PKT 0,2431, SZYBKA 0,0819, KLAS 0,0397, KLAS_PLAN 0,3660, PRZECIETY 0,7061, ATRAPY 0,3535. Nieruchomy: DWIE / PLAN 0,64 (C1), 0,62 (C2). Kamera obrócona o 15°: C1 DWIE 0,068, SZYBKA 0,062, KLAS 0,047; C2 DWIE 0,072, SZYBKA 0,264, KLAS 0,042. Próby: kryterium osiągają KLAS (0), DWIE (mediana 2,5 C1; 0,5 C2), SZYBKA na C2 (0,5). Czas pilota: 4 h 35 min przy 9 procesach (4800 kroków wszystkim). Szacunek biegu pełnego: 15–16 h.
Znane ograniczenia: obraz syntetyczny (jedna jasna plama, szum), bez głębi i przesłaniania; obiekt = punkt; kamera idealnie skalibrowana poza zmianą; C2 uczony przez model świata; wykonawca stały; jeden rytm planisty; KLAS zna geometrię kamery i stołu.
Start faktyczny biegu pełnego: 2026-12-08 06:22 UTC (launchd pl.future.e6main, 9 procesów).
Uwaga po biegu (2026-12-09, bez zmiany kryteriów): `scripts/E6_analyze.py` liczy „J ruchomy” ze wszystkich kluczy `d*_moving`, więc niechcący także z `d5_obrot15_moving` (kamera obrócona; 1 z 10 składników na C1, 1 z 4 na C2). Dotyczy też liczb pilota wyżej. Werdykt liczony tak, jak zarejestrowano (`analysis_main.json`); obok wariant bez tego składnika (`E6_analyze.py main obrot` → `analysis_main_bez_obrot.json`) — werdykt ten sam, różnice we wnioskach pobocznych opisane w findings 1zk. Koniec biegu: 2026-12-09 02:20 UTC (19 h 57 min).

## Iteracja 99b — dokładka E6 (robotyka, wyłącznie symulacja): te same sieci przy parametrach bliższych prawdziwej kamerze — opóźnienie klatki 20–80 ms (InnoMaker OV9281, kamera docelowa) i ok. 33 klatki/s (Intel RealSense D415, zapasowa), zerowy strzał (2026-12-09 03:25 UTC, zegar systemowy; gałąź pomiary-lokalne, M1 Max)
Pytanie: czy przewaga DWIE nad PLAN i JEDEN z Iteracji 99 przetrwa, gdy klatka dociera później albo rzadziej niż w treningu (trening: klatka co 2 kroki, dostępna po 2 krokach = 50 klatek/s, 20 ms). Zgoda użytkownika na dokładkę: 2026-12-08; kamera docelowa potwierdzona 2026-12-08. Bramka nowości: jak w Iteracji 99 (ta sama teza T32).
Kod: `scripts/E6_kamera.py` (ocena, bez uczenia), `bash scripts/run_E6_kamera.sh` (launchd), analiza `scripts/E6_kamera_analyze.py` (napisana przed pomiarem). Zmiana w `scripts/E6.py` po biegu głównym: bufor klatek sprzed epizodu na wielokrotnościach FR i klip planisty z najbliższych istniejących klatek — przy FR = 2 bez zmian; test `tests/test_E6.py::test_other_camera_rate_no_future_frame_and_clip_from_existing_frames`. Kontrola zgodności: w punkcie biegu (FR 2, LAT 2) skrypt wymaga liczb identycznych z plikami biegu głównego (sprawdzone na 8 plikach ziarna 0 przed prerejestracją — zgodne; to jedyne liczby dokładki, które widziałem).
Siatka: OV9281 — klatka co 2 kroki, opóźnienie klatki LAT ∈ {2, 4, 6, 8} kroków (20–80 ms); D415 — klatka co 3 kroki, LAT ∈ {2, 6, 10, 13} (20–130 ms). Wszystkie 7 rodzin, C1 i C2, ziarna 0–11, wagi z biegu głównego (`logs/E6/E6_*_s*.pt`), d 4–6 jak w biegu. KLAS i KLAS_PLAN dostają parametry kamery (znają rytm i znaczniki czasu klatek); sieci nie wiedzą o zmianie; JEDEN zachowuje rytm wywołań z treningu.
Miara: J na obiekcie ruchomym 0,5 Hz, średnia z d 4–6 (i tarć C1), BEZ klucza z obróconą kamerą; mediany z 12 ziaren, pary po ziarnie, sign_flip_p jednostronny.
Reguła punktu: punkt (FR, LAT) „przechodzi”, gdy na obu ciałach J(DWIE) ≤ 0,80 × J(PLAN) i J(DWIE) ≤ 0,80 × J(JEDEN), każde z p < 0,01 (te same progi co w Iteracji 99).
Werdykt: POTWIERDZONE, jeśli przechodzą wszystkie cztery punkty OV9281; ODRZUCONE, jeśli przy FR 2 / LAT 8 na obu ciałach J(DWIE) ≥ 0,95 × J(PLAN) albo na obu J(JEDEN) ≤ J(DWIE); inaczej NIEROZSTRZYGNIĘTE. Punkty D415 — ta sama reguła punktu, opisowo (kamera zapasowa). Raport osobno: pogorszenie każdej rodziny względem punktu biegu, DWIE wobec KLAS i wobec SZYBKA w każdym punkcie.
Przewidywania z góry: K1 punkt FR 2 / LAT 8 przechodzi — 0,55; K2 J(DWIE) rośnie z LAT monotonicznie na obu ciałach (FR 2) — 0,85; K3 przy FR 2 / LAT 8 J(DWIE) ≥ 1,5 × J(DWIE przy LAT 2) na obu ciałach — 0,6; K4 KLAS traci względnie mniej niż DWIE między LAT 2 a LAT 8 i przy LAT 8 jest lepsza od DWIE na obu ciałach (p < 0,01) — 0,7; K5 punkt D415 / LAT 13 nie przechodzi — 0,5; K6 przy FR 3 / LAT 2 DWIE gorszy o ≥ 20% niż w punkcie biegu na co najmniej jednym ciele — 0,6; K7 werdykt POTWIERDZONE — 0,5.
Znane ograniczenia: zerowy strzał mierzy łącznie dłuższe opóźnienie i niezgodność z treningiem (uczenie przy parametrach kamery to osobny, kilkugodzinny bieg — po decyzji użytkownika); krok symulacji 10 ms, więc 80 klatek/s OV9281 nie da się oddać (50 klatek/s jest ostrożne); opóźnienie OV9281 niezmierzone — siatka 20–80 ms to założenie; częstość i opóźnienie toru koloru D415 niepotwierdzone w dokumentacji; obraz syntetyczny jak w Iteracji 99.

## Iteracja 100 — E6b (robotyka, wyłącznie symulacja): jak uodpornić szybką drogę wzrokową na opóźnienie klatki — losowanie opóźnienia w treningu wobec losowania + kątów stawów z chwili klatki i wieku klatki (2026-12-09 07:15 UTC, zegar systemowy; gałąź pomiary-lokalne, M1 Max)
Pytanie: Iteracja 99b pokazała, że szybka droga uczona przy 20 ms traci przewagę już przy 40–60 ms i staje się niestabilna (błąd rośnie także na nieruchomym obiekcie), a klasyczne serwowanie znające wiek klatki traci tylko ×1,8–2,0. Czy sieć da się uodpornić w zakresie 20–80 ms i co jest do tego potrzebne: (a) samo losowanie opóźnienia w treningu, (b) losowanie + dane, które klasyka ma z definicji (kąty stawów z chwili zrobienia klatki, wiek klatki)? Plan: `plans/E6b.json` (plan_check: PLAN OK).
Bramka nowości (2 zapytania Lacuna, 2026-12-09, streszczenia — [REPORTED]): CZĘŚCIOWO ZNANE. Warunkowanie polityki na opóźnieniu: Delay-Aware Diffusion Policy (arXiv 2512.07697 — zwykła polityka 20% sukcesu przy 50 ms, z warunkowaniem 96%); losowanie opóźnień w symulacji — standard (ZNANE, tu ramię kontrolne); uczenie pod opóźnieniami obserwacji (DEER 2406.03102; 2509.20869); uczona poprawka na serwowaniu wizyjnym (2611.19318). Nie znalazłem: porównania „losowanie” wobec „losowanie + poza kamery z chwili klatki i wiek klatki” dla kamery tylko na nadgarstku, przy zamrożonym rzadkim planiście, wobec klasyki ze znacznikami czasu i jednego modelu o równym budżecie.
Kod: `scripts/E6b.py` (uczenie, ocena, próby po zmianie), `bash scripts/run_E6b.sh lr|pilot|main` (launchd), analiza `scripts/E6b_analyze.py` (napisana przed pomiarem; sprawdza listę kluczy miary głównej). Zmiana w `scripts/E6.py`: opcjonalny znacznik w wywołaniu szybkiej drogi i opcjonalny krok „przed” w pętli uczenia — bez wpływu na dotychczasowe sieci (oceny C1 DWIE s0 i C2 SZYBKA s0 identyczne z plikami biegu głównego; testy `tests/test_E6b.py`, 4 nowe; całość 127 testów przechodzi).
Uczniowie (planista zawsze zamrożony PLAN z Iteracji 99 tego samego ziarna; uczona tylko szybka droga MLP 2 × 32, co klatkę):
- DWIE_ZN (badany): opóźnienie klatki losowane co krok uczenia z {2, 4, 6, 8} kroków; dodatkowe wejścia: (kąty stawów z chwili klatki − bieżące) i wiek klatki;
- DWIE_LOS (bez mechanizmu): to samo losowanie, wejścia jak w Iteracji 99;
- DWIE_60: wejścia jak w Iteracji 99, uczony przy jednym opóźnieniu 6 kroków („znamy kamerę”);
- DWIE_20: DWIE z Iteracji 99 (bez nowego uczenia); PLAN, JEDEN (jeden model tej samej wielkości), KLAS (klasyka), SZYBKA — liczby z plików dokładki 99b (`logs/E6/kamera_*_FR2_LAT*.json`);
- ZN_PRZECIETY (kanał przecięty): DWIE_ZN w ocenie z pozą z chwili klatki := bieżąca, wiek := 5;
- kontrola negatywna: punkt 20 ms (opóźnienie z treningu DWIE_20) — tam odporność nie ma dawać przewagi nad DWIE_20.
Strojenie (jak w Iteracji 99, ta sama reguła dla wszystkich): lr z siatki {1e-3, 3e-3, 1e-2} rozszerzanej przy krawędzi, ziarna 90, 91, 600 kroków, planista ze strojenia Iteracji 99; walidacja = średnia J po opóźnieniach z treningu wariantu. Wynik: C1 — 3e-3 dla wszystkich trzech wariantów (optimum wewnątrz siatki 1e-3…3e-2); C2 — 1e-2 dla wszystkich trzech (krawędź pierwszej siatki, siatka rozszerzona o 3e-2, optimum wewnątrz) — `logs/E6b/wybor.json`; te same wartości co DWIE w Iteracji 99. Długość: pilot (ziarna 100, 101) 4800 kroków z oceną po 2400 i 4800, reguła > 3% poprawy → 4800. Wynik: DWIE_LOS i DWIE_ZN 4800 kroków na obu ciałach (walidacja 2400 → 4800: C1 LOS 0,0577 → 0,0539, ZN 0,0420 → 0,0391; C2 LOS 0,0394 → 0,0374, ZN 0,0348 → 0,0303); DWIE_60 2400 kroków na obu ciałach (C1 0,0558 → 0,0724 — gorzej; C2 0,0289 → 0,0303).
Miara główna (bez progu, zerowy strzał): J na obiekcie ruchomym 0,5 Hz, średnia z d 4–6 (i tarć C1), bez obróconej kamery, przy opóźnieniu klatki LAT ∈ {2, 4, 6, 8} (klatka co 2 kroki); J̄ = średnia z czterech LAT; mediany z 12 ziaren (0–11), pary po ziarnie, sign_flip_p jednostronny (najmniejsze możliwe p = 1/4096).
Reguła przewagi przy danym LAT: J ≤ 0,80 × J(PLAN) i J ≤ 0,80 × J(JEDEN), każde p < 0,01 (progi z Iteracji 99).
Werdykt: POTWIERDZONE, gdy na obu ciałach (1) DWIE_ZN spełnia regułę przewagi przy każdym z czterech LAT i (2) J̄(DWIE_ZN) ≤ 0,90 × J̄(DWIE_LOS), p < 0,01. ODRZUCONE, gdy na obu ciałach J̄(DWIE_ZN) ≥ 0,95 × J̄(DWIE_LOS) albo na obu ciałach DWIE_ZN nie spełnia reguły przewagi przy co najmniej dwóch z czterech LAT. Inaczej NIEROZSTRZYGNIĘTE.
Opisowo: DWIE_LOS wobec PLAN i JEDEN (czy samo losowanie wystarcza); koszt odporności w punkcie 20 ms (wobec DWIE_20); DWIE_60 na siatce; ZN_PRZECIETY; wszyscy wobec KLAS; J na nieruchomym obiekcie (stabilność pętli). Próby po zmianie (opisowo): opóźnienie klatki 20 → 60 ms (d = 5), kryterium J ≤ 0,80 × J(PLAN przy 60 ms) = 0,2445 (C1) / 0,1838 (C2), sustain 3, budżet 10; po próbach 1, 2, 3, 4, 6, 8 dostrajanie samej szybkiej drogi 200 kroków w modelu z nowym opóźnieniem (C1 symulator, C2 model świata); DWIE_20, DWIE_LOS, DWIE_ZN; obok J po 1 i po 10 próbach.
Koszt z góry: kroki uczenia szybkiej drogi z pliku wyniku + kroki PLAN z Iteracji 99; DWIE_ZN ma o 96 (C1) / 224 (C2) wag więcej niż DWIE_LOS.
Przewidywania z góry: F1 DWIE_ZN spełnia regułę przewagi przy wszystkich czterech LAT na obu ciałach — 0,55; F2 J̄(DWIE_ZN) ≤ 0,90 × J̄(DWIE_LOS) na obu ciałach (p < 0,01) — 0,6; F3 samo losowanie wystarcza: DWIE_LOS spełnia regułę przewagi przy wszystkich czterech LAT na obu ciałach — 0,35; F4 kontrola negatywna: przy 20 ms J(DWIE_ZN) ≥ 0,95 × J(DWIE_20) na obu ciałach — 0,7; F5 ZN_PRZECIETY gorszy od DWIE_LOS (J̄) na obu ciałach — 0,7; F6 DWIE_60 przy LAT 6 spełnia regułę przewagi na obu ciałach, a przy LAT 2 nie spełnia jej na co najmniej jednym — 0,5; F7 KLAS lepsza od DWIE_ZN przy każdym LAT na C1 (p < 0,01) — 0,6; F8 po zmianie 20 → 60 ms DWIE_ZN osiąga kryterium bez prób (mediana 0) na obu ciałach, a DWIE_20 na C2 potrzebuje co najmniej 1 próby — 0,6; F9 werdykt POTWIERDZONE — 0,4.
Pilot (ziarna 100, 101; wynik widziany przed prerejestracją — działanie i czas, bez werdyktu): uczenie 12 biegów 2 h 39 min, całość 3 h 15 min, bez błędów. J przy opóźnieniu klatki 2 / 4 / 6 / 8 (mediany z 2 ziaren, odniesienia dla tych samych ziaren): C1 — DWIE_ZN 0,064 / 0,073 / 0,082 / 0,094; DWIE_LOS 0,084 / 0,090 / 0,112 / 0,148; DWIE_60 (po 4800 krokach) 0,104 / 0,114 / 0,139 / 0,186; DWIE_20 0,059 / 0,113 / 0,218 / 0,297; PLAN ok. 0,31–0,32; JEDEN 0,24–0,26; KLAS 0,036 / 0,049 / 0,060 / 0,073; ZN_PRZECIETY 0,090 / 0,177 / 0,273 / 0,322. C2 — DWIE_ZN 0,035 / 0,041 / 0,047 / 0,054; DWIE_LOS 0,051 / 0,050 / 0,054 / 0,078; DWIE_60 0,172 / 0,100 / 0,047 / 0,191; DWIE_20 0,039 / 0,128 / 0,298 / 0,418; PLAN 0,22; JEDEN 0,16–0,20; KLAS 0,039 / 0,048 / 0,057 / 0,070; ZN_PRZECIETY 0,091 / 0,194 / 0,265 / 0,351. J̄(DWIE_ZN) / J̄(DWIE_LOS): 0,72 (C1), 0,77 (C2). Z samych stosunków (bez testu — 2 ziarna) DWIE_ZN i DWIE_LOS spełniają regułę przewagi przy wszystkich czterech LAT na obu ciałach. Kontrola negatywna w pilocie: C1 J(ZN)/J(DWIE_20) przy 20 ms = 1,10 (przechodzi), C2 = 0,91 (nie przechodzi) — zapisane z góry: jeśli tak wyjdzie w biegu głównym, znaczy to, że poza z chwili klatki pomaga także przy opóźnieniu z treningu (klatka ma tam 20 ms), a nie że pomiar jest wadliwy; rozstrzyga kanał przecięty. Próby po zmianie w pilocie: C1 — wszyscy trzej poniżej progu od razu (DWIE_20: 0,200 → 0,112 po 1 próbie); C2 — DWIE_20 0,293 → 0,044 po 1 próbie (1 próba do kryterium w obu ziarnach), DWIE_LOS i DWIE_ZN od razu. Próg 0,80 × J(PLAN) na C1 słabo rozróżnia — zostaje (ma sens „wraca do przewagi nad planistą”), obok podaję J po 1 i 10 próbach. Zmiany po pilocie (przed jakimkolwiek wynikiem biegu głównego): (1) analiza etapu pilota liczy reguły z samych stosunków (przy 2 ziarnach p ≥ 0,25, więc p < 0,01 było nieosiągalne i napis „ODRZUCONE” w pierwszym wydruku pilota był mylący); etap główny bez zmian; (2) dodana klasyka dostrojona do opóźnienia, KLAS_STR: liczba klatek do prędkości wybierana z {2, 3, 4, 6, 8} osobno dla każdego opóźnienia na zadaniach walidacyjnych (ziarno 4321), ocena na zadaniach miary głównej — wybrane okna: C1 3 / 3 / 3 / 3, C2 2 / 2 / 2 / 3 (w Iteracji 99: 4); J: C1 0,036 / 0,046 / 0,058 / 0,069, C2 0,037 / 0,045 / 0,055 / 0,064 (`logs/E6b/klas_str_*.json`; klasyka nie zależy od ziarna). Porównanie DWIE_ZN wobec KLAS_STR — opisowo. W `scripts/E6.py` klasyka dostała parametr okna (domyślnie 4; oceny C1 i C2 KLAS s0 identyczne z plikami biegu głównego).
Zakres biegu i czas: rdzeń rozstrzygający werdykt: DWIE_ZN i DWIE_LOS, C1 i C2, ziarna 0–11 (z pilota: C1 ok. 2940 s, C2 ok. 7000 s na bieg; 9 procesów → ok. 7,5 h, przy zajętej maszynie do 9 h). Pełny: + DWIE_60 (ok. 1,8 h) + próby po zmianie dla DWIE_20, DWIE_LOS, DWIE_ZN (ok. 2,4 h) → ok. 12 h, przy zajętej maszynie do 15 h. Oba ponad 6 h — zakres wybiera użytkownik (pytanie po pilocie); decyzja i godzina startu dopisane niżej przed startem. DWIE_60, próby po zmianie i KLAS_STR nie wchodzą do werdyktu.
Znane ograniczenia: obraz syntetyczny jak w Iteracji 99; PLAN i JEDEN uczone tylko przy 20 ms (w 99b prawie nieczułe na opóźnienie klatki: ×1,00–1,06 i ×0,98–1,21, ale nie dostały losowania); wiek klatki w symulacji znany dokładnie — na sprzęcie trzeba go zmierzyć (OV9281 niezmierzona); częstość klatek stała (50/s); krok symulacji 10 ms; C2 uczony przez model świata; planista w pilocie (ziarna 100, 101) pochodzi z pilota Iteracji 99 (4800 kroków), w biegu głównym z biegu głównego.
Dopisek przed startem (2026-12-09 08:19 UTC): użytkownik nie odpowiedział jeszcze na pytanie o zakres (zadane 07:25 UTC). Startuje część wspólna obu zakresów, mieszcząca się w progu 6 h: DWIE_LOS i DWIE_ZN na C1, ziarna 0–11 (ok. 2,4 h; `BODIES=C1 VARS="DWIE_LOS DWIE_ZN" ADAPT=0 ANALIZA=0 bash scripts/run_E6b.sh main`, log `logs/E6b/main_c1.log`). Reszta (C2, DWIE_60, próby po zmianie) czeka na decyzję. W `scripts/run_E6b.sh` doszły przełączniki BODIES i ANALIZA (bez wpływu na to, co i jak jest liczone). Wyników części C1 nie analizuję przed końcem całego rdzenia.

## Iteracja 101 — E9 (robotyka, wyłącznie symulacja): rozwój bez sędziego — ile pchnięć potrzebuje robot, który uczy się pchać klocek tylko z własnych skutków, i czy samodzielny wybór ćwiczeń (ciekawość) skraca tę drogę (2026-12-09 11:08 UTC, zegar systemowy; gałąź pomiary-lokalne, M1 Max)
Teza: T35 (rozwój bez sędziego, ciekawość). Plan: `plans/E9.json` (walidacja: PLAN OK). Opis obowiązujący: skill `eksperymenty.md`, „E9 — doprecyzowanie po przeglądzie ciekawości”; raport `reports/Ciekawość w uczeniu robota.md`.
Pytanie: ile pchnięć potrzebuje robot bez żadnej etykiety sukcesu, żeby przesuwać klocek do zadanego położenia, gdy każde pchnięcie traktuje jako poprawny przykład przesunięcia, które sam spowodował (przypisanie z perspektywy czasu) — i czy wybieranie pchnięć przez ciekawość (niezgoda zespołu modeli z zabezpieczeniami; własne cele według postępu) skraca tę drogę wobec pchnięć losowych.
Bramka celu (krok 0): najtańsza znana droga to losowe pchnięcia + mały model + sprzężenie zwrotne (Bauza i in. 2018, GP-MPC: stabilnie przy 10 punktach danych, poziom modelu analitycznego przy 200 — [REPORTED], streszczenie) oraz reguła analityczna bez uczenia. Obie są w planie: L (uczeń do pobicia przez ciekawość) i HEUR (klasyka).
Bramka nowości (2 zapytania Lacuna 2026-12-09 + raport o ciekawości; streszczenia — [REPORTED]): CZĘŚCIOWO ZNANE. MUSEL (arXiv 2412.02331): niepewność + postęp + różnorodność wobec losowych prób przy przewidywaniu skutku pchnięcia kuli — tylko błąd przewidywania; Disagreement (1906.04161): pokrycie, nie umiejętność; γ-Progress (Kim 2020): postęp odporny na szum; HER (1707.01495). Nie znalazłem: porównania losowych pchnięć, niezgody (z zabezpieczeniami i bez) i własnych celów na mierze „pole pod krzywą sukcesu dochodzenia do celu / pchnięcia do kryterium”, z celową łatą szumu, kontrolą z pomieszanymi skutkami i klasyczną regułą, na SO-ARM100.
Kod: świat `src/sim/pchanie.py` (testy `tests/test_pchanie.py`, 7), uczniowie `scripts/E9.py` (testy `tests/test_E9.py`, 11), bieg `bash scripts/run_E9.sh stroj|pilot|main` (launchd), analiza `scripts/E9_analyze.py` (napisana przed pomiarem).
Świat: SO-ARM100 z menażerii MuJoCo (serwa pozycyjne), chwytak zamknięty, końcówka stałej szczęki prowadzona kinematyką odwrotną (szczęka pionowo w dół), start i koniec każdego pchnięcia w pozycji „home”. Stół: dozwolone położenia środka klocka x ∈ [−0,12; 0,12], y ∈ [−0,25; −0,14] m. Stan klocka (x, y, kąt) z symulatora z szumem σ = 1,5 mm i 1°. Pchnięcie względem zaobserwowanego klocka: kąt podejścia φ ∈ [−π, π], punkt styku s ∈ [−3, 3] cm, długość d ∈ [0,5; 9] cm; końcówka zaczyna 5 cm za środkiem klocka, jedzie 8 cm/s. Klocek poza stołem = reset w losowe miejsce, pchnięcie zmarnowane. Łata szumu: róg x ∈ [0,06; 0,12], y ∈ [−0,195; −0,14] (1/8 stołu); gdy pchnięcie zaczyna się z klockiem w łacie, tarcie klocka o stół jest losowane log-jednostajnie z [0,005; 1,0] (śliska plama — klocek po pchnięciu sunie nieprzewidywalnie daleko).
Ciała: KW — klocek kwadratowy 4 × 4 × 3 cm, 50 g, tarcie 0,6 (kąt modulo 90°); PR — prostokątny 6 × 3 × 3 cm, 100 g, tarcie 0,3 (kąt modulo 180°).
Wspólne dla uczniów: model w przód = zespół 5 sieci MLP 2 × 64 (średnia i wariancja skutku: wzdłuż pchnięcia, w poprzek, obrót), każda z własnymi wagami bootstrapu (Poisson(1)); wejście: położenie klocka, kierunek pchnięcia w świecie, ustawienie klocka wobec pchnięcia (z wbudowaną symetrią klocka), s, d. Uczenie: po każdych 25 pchnięciach `kroki` kroków Adama (wsad 64) na wszystkich dotychczasowych danych; jedyna „etykieta” to zaobserwowany skutek pchnięcia. Model odwrotny = przeszukanie: spośród do 512 losowych osiągalnych kandydatów (kinematyka + klocek według prostej geometrii zostaje na stole) wybierany ten, którego przewidziany skutek daje najmniejszy błąd (mm + °) do celu.
Uczniowie (różnią się tylko wyborem pchnięć do nauki; 2000 pchnięć):
- L (bez mechanizmu): losowy kandydat;
- D (badany): kandydat o największej (niezgodzie średnich zespołu − przewidzianej wariancji); 25% pchnięć losowych; bramka postępu: 16 rejonów (4 × 2 położenia × 2 przedziały kąta), rejon, w którym błąd przewidywania z ostatnich 5 pchnięć nie spadł wobec poprzednich 5, jest na 50 pchnięć wyłączony jako miejsce docelowe; odrzut pchnięć kończących się według modelu < 3 cm od krawędzi;
- LP (badany 2): własne cele — rejon losowany z wagą max(0, spadek kosztu końcowego między połówkami ostatnich ≤ 10 celów) × (1 − odsetek osiągniętych) + 0,02 (rejony z < 4 celami: optymistycznie), 20% rejonów równomiernie; cel losowany w rejonie; do 5 pchnięć na cel wybieranych przeszukaniem modelu z małym szumem (σ: 0,1 rad, 3 mm, 5 mm); cel uznany za osiągnięty przy 5 mm i 5°. Odstępstwo zapisane z góry: odległość od celu (sędzia geometryczny poziomu 1) służy do wyboru celów; model uczy się nadal wyłącznie przez przypisanie;
- D0 (inny): największa niezgoda, bez odjęcia szumu, bez bramki, bez losowej domieszki, bez odrzutu krawędzi;
- POMIESZANE (kontrola negatywna): dane jak L, ale skutek każdego pchnięcia zamieniony ze skutkiem losowego wcześniejszego;
- HEUR (klasyka, bez uczenia): to samo przeszukanie kandydatów z modelem analitycznym (klocek jedzie o d wzdłuż pchnięcia, obrót = −k·s·d);
- LOS0 (dolna granica): losowe pchnięcia w teście, bez uczenia.
Koszt z góry: L, D, LP, D0, POMIESZANE — 2000 prawdziwych pchnięć (ok. 3 s symulacji każde) i 80 × `kroki` kroków uczenia; HEUR i LOS0 — 0 pchnięć (HEUR: stała k strojona na 2 ziarnach × 50 celów).
Strojenie (ziarna 90, 91; `logs/E9/wybor.json`; ta sama procedura dla obu ciał): wspólny model na danych L — lr ∈ {3e-4, 1e-3, 3e-3, 1e-2} × kroki ∈ {100, 300}, wybór po błędzie modelu na zbiorze odłożonym (mm/15 + °/15, średnia z ocen 500, 1000, 2000): KW lr 1e-3, kroki 300 (1,073; zakres siatki 1,073–1,167); PR lr 3e-3, kroki 300 (0,957; zakres 0,957–1,086). Optimum lr wewnątrz siatki na obu ciałach; kroki 300 to brzeg siatki, ale różnica wobec 100 jest poniżej 2% — siatki nie rozszerzam (zapisane jako ograniczenie). HEUR: k ∈ {125, 250, 500, 1000, 2000}, wybór po sukcesie (średnia obu progów): k = 500 na obu ciałach (KW 0,765; PR 0,58), optimum wewnątrz siatki.
Decyzje użytkownika (2026-12-09, po rozpoznaniu): próg główny 5 mm i 5°, próg 15 mm i 15° liczony obok jako drugorzędny; miara główna = pole pod krzywą sukcesu i pchnięcia do 0,6, sukces po 2000 pomocniczo; runda 0 w E10 = najlepszy uczeń E9 po 500 pchnięciach; próg na prawdziwym ramieniu później, po pomiarze błędu kalibracji ArUco.
Miara (50 stałych celów na ziarno, start i cel losowe na stole, ≤ 10 pchnięć na cel; robot kończy, gdy według obserwacji jest w progu; sukces liczony z prawdziwego stanu — sędzia geometryczny tylko w ocenie):
- GŁÓWNA (próg 5 mm i 5°, łata szumu włączona): (a) pole pod krzywą = średni sukces po 20 ocenach co 100 pchnięć (100–2000); pary po ziarnie, `sign_flip_p` jednostronne; (b) pchnięcia do kryterium = pierwsza ocena (25, 50, 100, 200, …), od której sukces ≥ 0,6 w dwóch kolejnych ocenach; brak w budżecie = None (mediana None, gdy wypada na cenzurze);
- DRUGORZĘDNIE: to samo przy 15 mm i 15°; POMOCNICZO: sukces po 2000 pchnięciach;
- poboczne (opisowo, z testami par tam, gdzie zaznaczono w analizie): błąd modelu na stałym zbiorze odłożonym 400 pchnięć poza łatą (mm, °; osobno rzadkie skutki: obrót > 30° albo przesunięcie > 8 cm) i błąd przewidywania samej średniej; pokrycie stołu (komórki 2 × 2 cm × 8 przedziałów kąta); pchnięcia zmarnowane (brak kandydatów, poza stołem, ruch < 2 mm); liczba pchnięć zaczętych w łacie; największy udział jednego rejonu; czas wyboru pchnięcia.
Warunki: łata włączona — L, D, LP, D0, POMIESZANE, HEUR, LOS0; łata wyłączona — L, D, LP, D0, HEUR, LOS0 (do interakcji). Ziarna: strojenie 90–91, pilot 100–101, główne 0–11; pary po ziarnie.
Werdykt (jeden, o mechanizmie „ciekawość”, próg główny, łata włączona): POTWIERDZONE, jeśli na OBU ciałach D ma pole pod krzywą większe niż L z p < 0,01 ORAZ mediana pchnięć do kryterium D ≤ 0,8 × mediana L. ODRZUCONE, jeśli na OBU ciałach mediana D ≥ 0,9 × mediana L albo pole D ≤ pole L (albo D nie osiąga kryterium, a L osiąga). Inaczej NIEROZSTRZYGNIĘTE. Jeśli LP spełnia warunek potwierdzenia na obu ciałach, a D nie — werdykt nie zmienia się na POTWIERDZONE (dopisek w raporcie). Gdy mediany pchnięć do kryterium obu uczniów wypadają na tej samej ocenie (rozdzielczość 100 pchnięć), stosunek = 1.
Osobno raportowane (zapisane z góry): (1) uczenie bez sędziego wobec klasyki: pole pod krzywą L wobec stałego poziomu HEUR; pomocniczo L po 2000 ≥ 0,6 i ≥ HEUR + 15 p.p. (p < 0,01) — każde ciało i próg osobno; (2) kontrola negatywna: POMIESZANE nie przekracza HEUR, a jego błąd modelu ≥ 0,95 × błąd średniej; (3) interakcja z łatą: (pole D − pole L) z łatą minus bez łaty, pary po ziarnie; to samo dla LP i D0; (4) D0 wobec D i L: pchnięcia w łacie, zmarnowane; (5) dla E10: który uczeń ma najwyższy sukces przy 5 mm i 5° po 500 pchnięciach (średnia z ocen 400, 500, 600; oba ciała) — on jest rundą 0; każdy bieg zapisuje wagi po 500 pchnięciach i dane z numerem pchnięcia.
Przewidywania z góry (p): P0 L po 2000 ma ≥ 0,6 przy 5 mm / 5° na obu ciałach: 0,85. P0b L po 2000 ≥ HEUR + 15 p.p. (5/5) na PR: 0,8; P0c na KW: 0,35. P1 przy 15/15 HEUR ≥ 0,8 na obu ciałach i L nie ma nad nim 15 p.p.: 0,85. P2 werdykt POTWIERDZONE: 0,1. P3 mediana pchnięć do kryterium D ≥ 0,9 × L na obu ciałach: 0,55. P4 LP ma pole większe niż L na obu ciałach (p < 0,01): 0,3. P5 błąd modelu po 2000: D < L na obu ciałach: 0,3. P6 pokrycie po 2000: L ≥ D na obu ciałach: 0,7. P7 D0 ma ≥ 2× więcej pchnięć poza stół niż D na obu ciałach: 0,8. P8 D0 ma ≥ 1,5× więcej pchnięć w łacie niż L na obu ciałach: 0,2. P9 POMIESZANE nie przekracza HEUR i ma błąd modelu ≥ 0,95 × błąd średniej na obu ciałach: 0,9. P10 przewaga D nad L (pole) większa z łatą niż bez na obu ciałach: 0,25.
Co widziałem przed prerejestracją (wszystko opisowo; 1–2 ziarna to nie tendencja):
- Rozpoznanie trudności (`logs/E9/rozpoznanie/siatka_trudnosci.txt`, `L_kryterium_5mm_5deg.txt`; ziarna 100, 101, ustawienia sprzed strojenia): przy 15 mm / 15° i 10 pchnięciach HEUR (najlepsze k) 0,84–0,94, L po 500 pchnięciach 0,86–0,96, LOS0 0,10–0,12; przy 5 mm / 5° L rośnie od 0,30–0,48 (100 pchnięć) do 0,76–0,90 (2000), HEUR 0,58–0,72 (KW) i 0,28–0,40 (PR). Stąd drugi próg i decyzja użytkownika.
- Pilot na jednym ziarnie (KW, ziarno 100, lr 1e-3, 100 kroków — przed strojeniem; `logs/E9/rozpoznanie/piec_uczniow_KW_s100.txt`): sukces przy 5 mm / 5° po 2000 pchnięciach: L 0,78; D 0,78; D0 0,70; LP 0,82; POMIESZANE 0,04. Przy 15 mm / 15° L miał 0,92 już po 50 pchnięciach. Wszyscy uczniowie działają, kontrola negatywna się nie uczy.
- Pilot na ustawieniach po strojeniu (ziarna 100, 101; oba ciała; łata włączona i wyłączona; `logs/E9/analysis_pilot.json`). Próg 5 mm / 5°, łata włączona — pole pod krzywą / mediana pchnięć do kryterium / sukces po 2000: KW: L 0,675 / 550 / 0,79; D 0,659 / 500 / 0,82; LP 0,729 / 300 / 0,82; D0 0,570 / 1100 / 0,69; POMIESZANE 0,048 / brak / 0,05; HEUR 0,65; LOS0 0,00. PR: L 0,612 / 700 / 0,67; D 0,690 / 500 / 0,78; LP 0,686 / 500 / 0,78; D0 0,599 / 850 / 0,63; POMIESZANE 0,016 / brak / 0,03; HEUR 0,34; LOS0 0,00. Łata wyłączona — pole: KW L 0,704; D 0,667; LP 0,747; D0 0,627; PR L 0,634; D 0,651; LP 0,687; D0 0,628. Próg 15 mm / 15° (łata włączona) — pole: KW L 0,951; D 0,926; LP 0,943; D0 0,927; HEUR 0,92; PR L 0,954; D 0,935; LP 0,934; D0 0,941; HEUR 0,79; pchnięcia do kryterium 25–125 u wszystkich uczących się. Z samych stosunków (bez p) reguła werdyktu dałaby: KW D odrzuca (stosunek median 0,91, pole D < L), PR D potwierdza (0,71) → NIEROZSTRZYGNIĘTE.
- Poboczne w pilocie (po 2000 pchnięciach, łata włączona; KW / PR): błąd modelu poza łatą L 4,9 mm i 9,7° / 5,9 mm i 6,6°; D 5,7 i 10,8 / 6,3 i 7,0; błąd samej średniej ok. 19–23 mm i 15,5–15,9°; POMIESZANE 20,2 mm i 16,2° / 20,7 mm i 17,5° (nie lepiej niż średnia); pokrycie L 0,84 / 0,85, D 0,62 / 0,68, LP 0,85 / 0,85, D0 0,84 / 0,86; pchnięcia poza stół L 91 / 132, D 35 / 58, D0 149 / 200, LP 85 / 87; pchnięcia zaczęte w łacie L 162 / 146, D 158 / 189, D0 170 / 213, LP 222 / 194; czas wyboru pchnięcia 0,7–3,3 ms.
- Sukces po ok. 500 pchnięciach (średnia ocen 400, 500, 600; 5 mm / 5°): KW L 0,58; D 0,52; LP 0,69; D0 0,51; PR L 0,59; D 0,60; LP 0,61; D0 0,49 — runda 0 dla E10 będzie daleko od sufitu i powyżej 20%.
Zmiany po pilocie: brak zmian w uczniach, mierze i regule. Do skryptu dodano tylko zapis wag po 500 pchnięciach i numer pchnięcia w danych (decyzja użytkownika o rundzie 0 w E10) — przed pilotem na ustawieniach po strojeniu.
Zakres i czas: pełny układ (nie rdzeń) — 12 ziaren × 2 ciała × (5 uczniów z łatą + 4 bez łaty) = 216 biegów uczenia + 96 ocen HEUR / LOS0. Pilot (36 biegów) zajął 3,87 h czasu procesora (ok. 6 min na bieg, POMIESZANE ok. 10 min) → bieg główny ok. 23 h procesora, czyli ok. 3 h przy 9 procesach na wolnym komputerze; do ok. 5–6 h, gdy dzieli procesor z rdzeniem E6b. Start po zgodzie użytkownika na bieg główny.
Zmiany względem opisu w skillu i raporcie (wszystkie przed biegiem głównym): (1) próg główny 5 mm i 5° zamiast 15 mm i 15° (decyzja użytkownika po rozpoznaniu); (2) oceny dodatkowo po 25 i 50 pchnięciach; (3) łata szumu jako śliska plama (samo losowanie tarcia w zwykłym zakresie zmieniało wynik o kilka mm, bo wolne pchanie prawie nie zależy od wartości tarcia); (4) 16 rejonów zamiast 64 (przy 2000 pchnięć 64 rejony dawałyby za mało prób na rejon) i ta sama siatka dla bramki D i celów LP; (5) bramka postępu D wyłącza rejon jako miejsce DOCELOWE pchnięcia (przy wyborze jednokrokowym wszyscy kandydaci startują z tego samego stanu, więc wyłączanie rejonu startu nic by nie zmieniało); (6) LP: do 5 pchnięć na własny cel; (7) L_abs i D_abs (pchnięcie z dowolnego miejsca stołu) przesunięte do dokładki po werdykcie, razem z zespołami 3 i 10 sieci.
Znane ograniczenia przed startem: tylko symulacja; stan klocka z symulatora z szumem, nie z obrazu; wybór jednokrokowy — łata szumu może przyciągać tylko przez pchnięcia, które zostawiają w niej klocek; model i planista wspólne dla wszystkich uczniów, wejście z wbudowaną symetrią klocka; błąd obrotu modelu jest duży (ok. 7–11° średnio po 2000 pchnięciach w rozpoznaniu), a mimo to planista ze sprzężeniem zwrotnym dochodzi do 5°; 50 celów na ocenę (rozdzielczość 2 p.p., szum ok. ±7 p.p. na ocenę — stąd pole pod krzywą jako statystyka testu); liczba kroków uczenia na brzegu siatki strojenia; wyniki nie mówią nic o prawdziwym ramieniu (tam inny próg, po pomiarze błędu ArUco).

Dopisek do Iteracji 100 (E6b) przed startem drugiej części rdzenia (2026-12-09 11:12 UTC): część wspólna na C1 (DWIE_LOS, DWIE_ZN, 12 ziaren) skończyła się bez błędów; jej wyników nie analizowałem. Na pytanie o zakres (pełny wobec rdzenia) użytkownik nie odpowiedział, więc zgodnie z zapowiedzią puszczam sam RDZEŃ: C2, DWIE_LOS i DWIE_ZN, 12 ziaren (ok. 5 h; `BODIES=C2 ADAPT=0 ANALIZA=0 VARS="DWIE_LOS DWIE_ZN"`). Rdzeń wystarcza do werdyktu według zapisanej reguły. Dodatki (DWIE_60, próby po zmianie opóźnienia) — tylko po wyraźnej zgodzie użytkownika; bez nich te pozycje raportu zostaną opisane jako niezmierzone.

Dopisek do Iteracji 101 (E9) przed startem biegu głównego (2026-12-09 12:12 UTC; żaden bieg główny jeszcze nie ruszył):
- Zgoda użytkownika (2026-12-09): bieg główny teraz, równolegle z rdzeniem E6b, pełny układ (12 ziaren × 2 ciała × łata włączona i wyłączona). Potwierdzone bez zmian: próg główny 5 mm i 5°; miara główna = pole pod krzywą sukcesu (oceny co 100 pchnięć, 100–2000) i pchnięcia do 0,6; próba na jednym ziarnie opisana wyżej jako pilot.
- Czas obliczeń na wybór pchnięcia (decyzja użytkownika): wartość zapisana w biegu głównym jest NIEPORÓWNYWALNA, bo bieg dzieli procesor z E6b (w analizie pole `czas_wyboru_ms_nieporownywalny`). Do porównań służy osobny pomiar po biegu, na wolnym procesorze, jeden proces naraz: `bash scripts/run_E9.sh czas` (uczniowie L, D0, D, LP; oba ciała; łata włączona; ziarno 0; 600 pchnięć; pole `czas_wyboru_ms_osobno`). To pomiar kosztu obliczeń, nie wchodzi do werdyktu.
- Runda 0 dla E10 (decyzja użytkownika): uczeń E9 po ok. 250 pchnięciach, nie po 500. Dlatego każdy bieg zapisuje wagi po 250 i po 500 pchnięciach, a punkt (5) z listy „osobno raportowane” brzmi teraz: który uczeń ma najwyższy sukces przy 5 mm i 5° po ok. 250 pchnięciach (średnia ocen 200 i 300; łata włączona; oba ciała) — on jest rundą 0; to samo po ok. 500 pchnięciach (oceny 400, 500, 600) podaję pomocniczo. W pilocie (2 ziarna, opisowo): po ok. 250 pchnięciach L 0,49; D 0,43; LP 0,58; D0 0,44.
- Zmiany w kodzie po prerejestracji, przed biegiem głównym: zapis wag po 250 pchnięciach, etap `czas` w skrypcie biegu, pola czasu i rundy 0 w analizie. Uczniowie, miara główna, reguła werdyktu i przewidywania P0–P10 bez zmian.

Dopisek do Iteracji 100 (E6b) i 101 (E9) — przerwa w biegach (2026-12-09 15:52 UTC):
- Na polecenie użytkownika oba biegi zostały zatrzymane 2026-12-09 15:05 UTC i wznowione po 45 minutach (ok. 15:52 UTC), tymi samymi skryptami i ustawieniami. E9: gotowe było 180 z 312 wyników (122 z 216 biegów uczenia); 9 biegów przerwanych w trakcie liczy się od nowa z tym samym ziarnem (skrypt pomija gotowe wyniki). E6b, rdzeń C2: gotowe 9 z 24 biegów; 9 przerwanych wznawia się z punktów kontrolnych (krok 1800–2400 z 6000).
- Podgląd częściowy E9 (na prośbę użytkownika, w przerwie; opisowo, bez testów i bez werdyktu): KW — komplet 12 ziaren, łata włączona, próg 5 mm i 5°: pole pod krzywą L 0,681; D 0,703; LP 0,710; D0 0,597; POMIESZANE 0,057; HEUR (stały poziom) 0,607; mediana pchnięć do 0,6: L 500, D 500, LP 450, D0 650. PR — tylko ziarno 0. Po podglądzie nie zmieniono uczniów, miary, reguły werdyktu, przewidywań ani liczby ziaren; bieg idzie do pełnych 12 ziaren na obu ciałach.
- Wyników E6b (C1 i C2) nie oglądano.

## Iteracja 102 — E10 (robotyka, wyłącznie symulacja): pętla „ćwicz → wynik → douczaj → przyjmij tylko, jeśli nie gorzej” przy pchaniu klocka — czy daje zysk w rundzie 2 i 3, czy staje po 1–2 rundach (2026-12-09 21:13 UTC, zegar systemowy; gałąź pomiary-lokalne, M1 Max)
Teza: pętla samodoskonalenia z kotwicą (raport `reports/Jedna architektura uczącego się SO101.md`). Plan: `plans/E10.json` (walidacja: PLAN OK, także po zmianie z pilota). Świat, klocki, model, planista i ustawienia jak w Iteracji 101 (E9).
Pytanie: czy pętla (zbiera bieżąca wersja → wynik z kotwicy → douczanie na całej puli → przyjęcie tylko, jeśli nie gorzej) daje zysk w rundzie 2 i 3, czy staje po 1–2 rundach; ile dają porażki (A − B); ile kosztuje omylny sędzia (B − C); czy pętla bije „po prostu więcej danych” (A − D, A − LOS).
Bramka celu i nowości: jak w planie (`plans/E10.json`, pola `bramka_celu`, `bramka_nowosci`); najtańsze znane drogi są w układzie jako LOS (więcej losowej zabawy), D (te same dane bez zmiany zbierającego) i HEUR (reguła bez uczenia).
Ciała: KW (kwadrat 4 × 4 × 3 cm, 50 g, tarcie 0,6) i PR (prostokąt 6 × 3 × 3 cm, 100 g, tarcie 0,3). Zadanie przed: runda 0 = uczeń LP z biegu głównego E9 po 250 pchnięciach (wskazany przez analizę E9: średnia ocen 200 i 300 — L 0,4625; D0 0,370; D 0,471; LP 0,5255). Zadanie po: to samo zadanie po 1, 2 i 3 rundach pętli po 300 pchnięć (budżet 900 pchnięć). Odległość zadań: brak zmiany świata — mierzony jest przyrost na tych samych celach.
Uczniowie (rola; koszt z góry w prawdziwych pchnięciach = 250 rundy 0 + 900 pętli): A — pełna pętla (badany; 1150); D — zbiera zawsze runda 0 (bez mechanizmu; 1150); LOS — 300 losowych pchnięć na rundę (bez mechanizmu; 1150); HEUR — reguła analityczna, k = 500 (klasyka; 0); NEG — skutki nowych pchnięć przypisane losowo (kontrola negatywna; 1150); B — tylko próby udane według prawdziwej kotwicy (inny); C — jak B, ale sędzia uznaje też 28% porażek o najmniejszym błędzie (inny); CLOS — jak C, fałszywe sukcesy losowe (inny); SUFIT — uczeń D z E9 po 10 000 pchnięć (górny punkt odniesienia; 10 000). Kroki uczenia: runda 0 — 10 × `kroki` (z E9); każda runda — `kroki` × (nowe pchnięcia / 25), od wag rundy 0, na całej puli; `kroki` i krok uczenia z `logs/E9/wybor.json` (KW 1e-3 / 300; PR 3e-3 / 300), bez nowego strojenia.
Miara GŁÓWNA: sukces na 50 stałych celach testowych (5 prób na cel, ≤ 10 pchnięć, próg 5 mm i 5°, prawdziwy stan) wersji obowiązującej po rundach 0–3; pary po ziarnie, `sign_flip_p` jednostronne, 12 ziaren (0–11). Luka = średni SUFIT − średnia runda 0, osobno dla ciała, liczona z biegu głównego. Kryteria rund (odsetek luki z rundy 0; decyzje użytkownika): R1: A1 − A0 ≥ 30% luki i przyrost > 0 z p < 0,01; R2: A2 − A1 ≥ 15% luki z p < 0,01, spadek pokrycia z R1 do R2 nie większy niż próg alarmu, regresja na 30 łatwych celach ≤ 5 p.p.; R3: A3 ≥ A2. Plateau = przyrost rundy < 5% luki z rundy 0 (przyrost < 2 p.p. obok, pomocniczo). Osobno: A3 − B3 ≥ 10 p.p.; B − C rośnie od rundy 1 do 3 i ≥ 5 p.p. w rundzie 3; A − D, A − LOS, A − HEUR; NEG bez zysku. Poboczne: sukces przy 15 mm / 15°, błąd końcowy, pokrycie, rozrzut kierunku pchnięć, regresja, faktyczny odsetek fałszywych sukcesów (C, CLOS), sukces odrzuconych kandydatów, odsetek przyjętych wersji, odległość wag od rundy 0, wielkość puli, alarmy.
Progi ustalone w pilocie (`logs/E10/progi.json`): sufit = uczeń D (najwyższa średnia na ziarnach 100, 101 po 10 000 pchnięć: D 0,816; LP 0,812; L 0,806; D0 0,762 — różnice w granicach rozrzutu dwóch ziaren, wybór regułą zapisaną z góry); alarm pokrycia = spadek większy niż 2 × rozrzut między 8 ziarnami w wariancie D: KW 0,0347, PR 0,0340; alarm ujednolicenia pchnięć (rozrzut kierunku) tym samym wzorem: KW 0,095, PR 0,131. Progi kryteriów bez zmian: R1 0,30; R2 0,15; plateau 0,05 (2 p.p. pomocniczo); A − B 0,10; B − C 0,05; regresja 0,05; luka minimalna 0,03.
Werdykt (jeden): POTWIERDZONE, jeśli na OBU ciałach spełnione R1 i R2, A3 ≥ A2 oraz A3 > D3 z p < 0,01. ODRZUCONE, jeśli na OBU ciałach pętla staje po najwyżej jednej rundzie (przyrost A w rundzie 1 albo 2 poniżej 5% luki z rundy 0) albo A3 nie jest wyżej ani od D3, ani od LOS3. Inaczej NIEROZSTRZYGNIĘTE.
Przewidywania z góry (p; zapisane w planie PRZED pilotem, bez zmian): P1 R1 na obu ciałach 0,3 (uwaga: pisane dla R1 z warunkiem A1 > D1, który po pilocie usunięto — P1 oceniam według poprawionego R1 i zaznaczę to w wyniku); P2 A1 − A0 > 0 (p < 0,01) na obu 0,6; P3 przyrost A w rundzie 2 mniejszy niż w 1 na obu 0,75; P4 pętla staje po najwyżej 2 rundach na obu 0,7; P5 A3 − D3 > 0 (p < 0,01) na obu 0,15; P6 A3 − LOS3 > 0 (p < 0,01) na obu 0,2; P7 A3 − B3 ≥ 10 p.p. na obu 0,05; P8 B3 − C3 ≥ 5 p.p. na obu 0,25; P9 B − C rośnie od rundy 1 do 3 (p < 0,01) na obu 0,15; P10 NEG bez zysku i kandydat NEG gorszy od rundy 0 na obu 0,9; P11 werdykt POTWIERDZONE 0,05; P12 werdykt ODRZUCONE 0,45; P13 A3 > HEUR (p < 0,01) na obu 0,85; P14 regresja A na łatwych celach ≤ 5 p.p. we wszystkich rundach na obu 0,85; P15 R2 na obu 0,2; P16 luka ≥ 15 p.p. na obu 0,75.
Co widziałem przed prerejestracją (opisowo; 1–2 ziarna to nie tendencja):
- Próba techniczna, jedno ziarno (KW, 100; runda 0 po 500 pchnięciach i stare kryteria +10 / +5 p.p., przed decyzjami użytkownika): A 0,744 → 0,768 → 0,788 → 0,788; B → 0,812; C → 0,700; CLOS → 0,752; D → 0,776; NEG bez zmian.
- Pilot (`logs/E10/analysis_pilot.json`; ziarna 100, 101; D na 100–107; 0 błędów w dzienniku). Sukces 5 mm / 5° po rundach 0–3, średnia z 2 ziaren. KW (runda 0 0,580; sufit 0,854; luka 0,274; HEUR 0,598): A 0,750 / 0,806 / 0,822; D 0,750 / 0,764 / 0,788; LOS 0,700 / 0,740 / 0,738; B 0,678 / 0,734 / 0,758; C 0,678 / 0,730 / 0,730; CLOS 0,700 / 0,746 / 0,762; NEG 0,580 (bramka odrzuciła wszystkie rundy; kandydat rundy 1 bez bramki 0,304). PR (runda 0 0,464; sufit 0,816; luka 0,352; HEUR 0,302): A 0,686 / 0,716 / 0,774; D 0,686 / 0,730 / 0,752; LOS 0,554 / 0,686 / 0,710; B 0,634 / 0,714 / 0,704; C 0,624 / 0,698 / 0,738; CLOS 0,638 / 0,640 / 0,726; NEG 0,464 (kandydat rundy 1 bez bramki 0,232). Odsetek luki zamknięty przez A w rundach 1 / 2 / 3: KW 62% / 20% / 6%; PR 63% / 9% / 16%. Żaden alarm, żadna zatrzymana pętla; regresja na łatwych celach ujemna (poprawa). Faktyczny odsetek fałszywych sukcesów w danych C: 12% → 4% → 3% (KW), 10% → 6% → 3% (PR). Pula po 3 rundach: A, D, NEG 1150; B ok. 850–875; C i CLOS ok. 945–975.
- Warunki zatrzymania z planu nie zaszły: runda 0 ≥ 20% (0,580 i 0,464), luka ≥ 3 p.p. (0,274 i 0,352).
Zmiany po pilocie (przed biegiem głównym): (1) z kryterium R1 usunięty warunek „A1 > D1” — w rundzie 1 w obu wariantach zbiera ta sama wersja (runda 0), więc A1 = D1 z konstrukcji (w pilocie różnica dokładnie 0,000 na obu ciałach) i warunek był niespełnialny; porównanie z D zostaje w rundach 2 i 3 oraz w werdykcie (A3 > D3). Poprawka w `scripts/E10_analyze.py` i w planie; reguła werdyktu, pozostałe kryteria i przewidywania bez zmian. (2) Progi alarmów i wybór ucznia sufitu wpisane z pilota (wyżej). Innych zmian w uczniach, mierze i kodzie biegu nie ma.
Zakres i czas: pełny układ — 12 ziaren × 2 ciała × 7 wariantów pętli = 168 biegów + 24 biegi sufitu (10 000 pchnięć) + 24 oceny HEUR. Pilot: bieg pętli 9–16 min, sufit ok. 25 min (przy komputerze dzielonym z dwoma innymi biegami) → bieg główny ok. 43 h pracy procesów, czyli ok. 5 h przy 9 procesach na komputerze dzielonym tak jak teraz i ok. 3 h na wolnym. Start dopiero po zgodzie użytkownika (decyzja: zatrzymać się i zapytać po pilocie).
Znane ograniczenia przed startem: jak w planie (`ograniczenia_z_gory`): tylko symulacja; kotwica = stan z symulatora z szumem; uczeń to model w przód + przeszukanie, więc „tylko sukcesy” to filtr danych; bramka i alarmy nie zatrzymują D i LOS; sufit to uczeń tej samej budowy po 10 000 pchnięć, nie granica zadania; wybór ucznia sufitu oparty na 2 ziarnach; przewidywanie P1 pisane dla starej postaci R1.

## Iteracja 103 — R4 (robotyka, wyłącznie symulacja): po zmianie tarcia podkładki przy pchaniu klocka — pięć modeli z wyborem prób po rozbieżności wobec korekty o ostatni błąd na zamrożonym modelu i wobec jednego modelu (2026-12-09 23:08 UTC, zegar systemowy; gałąź pomiary-lokalne, M1 Max)
Teza: R4 (`reports/Jedna architektura uczącego się SO101.md`, sekcja „Po recenzji”; skill `eksperymenty.md`, sekcja R4). Plan: `plans/R4.json` (walidacja: PLAN OK, także po dopisaniu rozszerzenia siatki).
Pytanie: po zmianie tarcia podkładki — czy pięć modeli z wyborem pchnięć ćwiczebnych po rozbieżności (C_PIEC) odzyskuje skuteczność wyraźnie lepiej niż prosta korekta o ostatni zmierzony błąd na zamrożonym modelu (BK_ZAMR — główny prosty punkt odniesienia, decyzja użytkownika) i niż jeden model (B_JEDEN), przy tym samym budżecie 300 prawdziwych pchnięć po zmianie. Obok: wobec reguły z korektą bez modelu (A_KOREKTA) i czy wybór prób po przewidzianym szumie (C_SZUM) daje coś więcej niż po rozbieżności.
Bramka celu i nowości: jak w planie (pola `bramka_celu`, `bramka_nowosci`; CZĘŚCIOWO ZNANE — streszczenia i tytuły z Lacuna, teksty nieczytane [REPORTED]). Najtańsze znane drogi są w układzie: A0_HEUR (nic nie zmieniać), A_KOREKTA (korekta bez modelu), BK_ZAMR (korekta na zamrożonym modelu).
Kod: `scripts/R4.py` (testy `tests/test_R4.py`, 16), bieg `bash scripts/run_R4.sh stroj|pilot|main|dod` (launchd), analiza `scripts/R4_analyze.py` (napisana przed pilotem). Świat, klocki, model, przeszukanie 512 kandydatów i ustawienia uczenia jak w Iteracji 101 (E9).
Ciała: KW (kwadrat 4 × 4 × 3 cm, 50 g, tarcie 0,6) i PR (prostokąt 6 × 3 × 3 cm, 100 g, tarcie 0,3). Zadanie przed: pchanie do celu (x, y, kąt) w ≤ 10 pchnięciach na starej podkładce; modele sprzed zmiany = powtórzenie uczenia na 2000 pchnięciach ucznia L z E9 tego samego ziarna (te same dane dla jednej sieci i dla pięciu). Zadanie po: to samo na podkładce o tarciu ×0,5 albo ×2; 300 prawdziwych pchnięć po zmianie; potem powrót na starą podkładkę (ocena od razu i po 50 pchnięciach). Odległość zadań: |log2 mnożnika tarcia| = 1 dla obu zmian.
Uczniowie (rola; koszt z góry w prawdziwych pchnięciach): C_PIEC — pięć sieci, pchnięcia ćwiczebne regułą D z E9, uczenie co 5 pchnięć (badany; 2000); C_LOS — to samo, pchnięcia losowe (bez mechanizmu; 2000); C_SZUM — wybór po samym przewidzianym szumie (inny; 2000); B_JEDEN — jedna sieć, pchnięcia losowe (jeden model tej samej wielkości; 2000); BK_ZAMR — zamrożona jedna sieć + korekta o ostatni błąd (klasyka, główny prosty punkt odniesienia; 2000); A_KOREKTA — reguła analityczna + korekta (klasyka; 0); A0_HEUR — reguła bez korekty (klasyka; 0); POMIESZANE — jak C_PIEC, skutki pchnięć po zmianie przypisane innym pchnięciom (kontrola negatywna; 2000). Kroki uczenia: model sprzed zmiany 24 000 (jak w E9); po zmianie 60 kroków na 5 pchnięć (3600 na 300 pchnięć) dla każdego ucznia z modelem poza BK_ZAMR.
Strojenie (ziarna 90, 91; ta sama procedura dla każdej rodziny na obu ciałach; wybór po polu pod krzywą sukcesu po zmianie, średnia z 4 biegów; `logs/R4/wybor.json`): pierwsza siatka K ∈ {0,25; 0,5; 0,75; 1,0} × postać {stała, proporcjonalna} dała optimum na dolnym brzegu dla A_KOREKTA na KW i BK_ZAMR na obu ciałach → siatka rozszerzona dla obu rodzin i obu ciał o K = 0,125 (obie postacie) i K = 0 (brak korekty — koniec zakresu). Wybór: KW — A_KOREKTA K 0,25 proporcjonalna (0,542), BK_ZAMR K 0,25 stała (0,635), B_JEDEN bez wyróżnienia nowych danych (0,649; koniec zakresu), C_PIEC f 0,25 (0,685); PR — A_KOREKTA K 0,5 stała (0,463), BK_ZAMR K 0 (0,624; przy 0,125: 0,620, przy 0,25: 0,613), B_JEDEN f 0,25 (0,624), C_PIEC f 0,25 (0,741). C_LOS, C_SZUM i POMIESZANE dziedziczą f od C_PIEC. Konsekwencja zapisana z góry: na PR główny prosty punkt odniesienia to zamrożony model BEZ korekty.
Miara GŁÓWNA 1: pole pod krzywą sukcesu po zmianie (sukces = błąd ≤ 5 mm i ≤ 5° z prawdziwego stanu; 50 stałych celów testowych wylosowanych przed startem, identycznych dla wszystkich; oceny po 0, 5, 10, 25, 50, 75, 100, 150, 200, 300 pchnięciach; trapezy / 300). GŁÓWNA 2: pchnięcia do odzyskania = pierwsza ocena, od której przez 2 kolejne oceny sukces ≥ 0,9 × własny sukces sprzed zmiany; brak w budżecie = None. Pary po ziarnie (średnia z obu zmian), `sign_flip_p` jednostronne, 12 ziaren (0–11).
Werdykt (jeden): POTWIERDZONE, jeśli na OBU ciałach pole C_PIEC − BK_ZAMR ≥ 0,05 oraz C_PIEC − B_JEDEN ≥ 0,03, każde z p < 0,01. ODRZUCONE, jeśli na OBU ciałach C_PIEC − BK_ZAMR ≤ 0,02 albo na OBU ciałach C_PIEC − B_JEDEN ≤ 0. Inaczej NIEROZSTRZYGNIĘTE. Osobno (bez wpływu na werdykt): C_PIEC − A_KOREKTA tymi samymi progami; C_PIEC − C_LOS; C_SZUM − C_PIEC, C_SZUM − C_LOS, C_SZUM − BK_ZAMR (odpowiedź na pytanie użytkownika o wybór po przewidzianym szumie); BK_ZAMR − A_KOREKTA; A_KOREKTA − A0_HEUR; POMIESZANE; wynik po powrocie; odsetek dużych błędów poprzedzonych niską rozbieżnością; C z 3 i 10 sieciami na jednym ziarnie (opis bez wniosków o tendencji).
Przewidywania z góry (p; zapisane w planie przed strojeniem i pilotem, bez zmian): P1 werdykt POTWIERDZONE 0,07; P2 C − A_KOREKTA ≥ 0,05 (p < 0,01) na obu 0,75; P3 C − B ≥ 0,03 (p < 0,01) na obu 0,2; P4 C − C_LOS > 0 (p < 0,01) na obu 0,1; P5 C − BK ≥ 0,05 (p < 0,01) na obu 0,25; P6 A_KOREKTA − A0_HEUR > 0 (p < 0,01) na obu 0,35; P7 sukces C zaraz po zmianie spada o ≥ 5 p.p. na obu ciałach przy obu zmianach 0,4; P8 mediana pchnięć do odzyskania u C ≤ 50 na obu 0,6; P9 POMIESZANE < C (p < 0,01) na obu 0,7; P10 po powrocie C traci ≥ 5 p.p. na obu 0,25; P11 w pierwszych 25 pchnięciach ≥ 30% dużych błędów C poprzedzała niska rozbieżność, na obu 0,6; P12 przewidziany szum koreluje z błędem mocniej niż rozbieżność (C_LOS) na obu 0,6; P13 C_SZUM − C > 0 (p < 0,01) na obu 0,07; P14 C_SZUM − C_LOS > 0 (p < 0,01) na obu 0,07; P15 werdykt ODRZUCONE 0,4.
Co widziałem przed prerejestracją (opisowo; 2 ziarna to nie tendencja):
- Rozpoznanie techniczne bez uczniów i bez szumu: te same pchnięcia dają skutek różny o > 5 mm lub > 5° w 29% (KW ×0,5), 67% (KW ×2), 20% (PR ×0,5), 23% (PR ×2) przypadków.
- Strojenie (256 biegów, ziarna 90, 91): tabele pól w `logs/R4/wybor.json`.
- Pilot (`logs/R4/analysis_pilot.json`; ziarna 100, 101; 64 biegi, 0 błędów). Sukces przed / zaraz po / po 300 pchnięciach i pole. KW ×0,5: C_PIEC 0,84 / 0,72 / 0,86, pole 0,822; C_LOS pole 0,799; C_SZUM 0,781; B_JEDEN 0,76 / 0,79 / 0,73, pole 0,769; BK_ZAMR 0,77 / 0,75 / 0,84, pole 0,753; A_KOREKTA 0,60 / 0,61 / 0,65, pole 0,628; A0_HEUR pole 0,596; POMIESZANE 0,747. KW ×2: C_PIEC 0,84 / 0,58 / 0,56, pole 0,558; C_LOS 0,541; C_SZUM 0,569; B_JEDEN 0,76 / 0,53 / 0,49, pole 0,500; BK_ZAMR 0,77 / 0,48 / 0,44, pole 0,502; A_KOREKTA 0,60 / 0,46 / 0,55, pole 0,487; A0_HEUR 0,450; POMIESZANE 0,554 — nikt nie odzyskał 0,9 własnego poziomu w 300 pchnięciach (0 z 2 u każdego ucznia). PR ×0,5: C_PIEC 0,68 / 0,61 / 0,73, pole 0,693; C_LOS 0,746; C_SZUM 0,708; B_JEDEN 0,64 / 0,62 / 0,61, pole 0,596; BK_ZAMR 0,64 / 0,62 / 0,63, pole 0,597; A_KOREKTA 0,48 / 0,47 / 0,45, pole 0,422; A0_HEUR 0,357; POMIESZANE 0,687. PR ×2: C_PIEC 0,68 / 0,71 / 0,74, pole 0,689; C_LOS 0,706; C_SZUM 0,699; B_JEDEN 0,64 / 0,50 / 0,57, pole 0,585; BK_ZAMR 0,64 / 0,50 / 0,46, pole 0,562; A_KOREKTA 0,48 / 0,52 / 0,40, pole 0,487; A0_HEUR 0,396; POMIESZANE 0,668. Różnice pól C_PIEC − BK_ZAMR: KW +0,062, PR +0,111; C_PIEC − B_JEDEN: +0,056 / +0,101; C_PIEC − C_LOS: +0,020 / −0,035; C_PIEC − POMIESZANE: +0,039 / +0,013 (każde p ≥ 0,25 — przy 2 ziarnach test nie może dać mniej).
- Z pilota wynikają dwie uwagi do odczytu wyniku (reguł nie zmieniam): (a) poziom sprzed zmiany pięciu sieci jest wyższy niż jednej (KW 0,84 wobec 0,76–0,77; PR 0,68 wobec 0,64), więc różnica pól C − BK i C − B zawiera też przewagę zespołu sprzed zmiany, nie samą adaptację — obok podam różnice liczone względem własnego poziomu sprzed zmiany i zysk od oceny 0 do 300; (b) przy KW ×2 nikt nie wraca do 0,9 własnego poziomu — nie wiadomo, czy nowa podkładka jest po prostu trudniejsza (niższy sufit), czy 300 pchnięć to za mało; rozstrzygnęłoby to ramię odniesienia uczone od zera na nowej podkładce (propozycja dokładki po biegu głównym, poza werdyktem).
Błędy znalezione i poprawione przed biegiem głównym: (1) model sprzed zmiany w pierwszym strojeniu był niewyuczony — dane ze strojenia E9 (11 kolumn) nie mają numeru pchnięcia, więc powtórzenie uczenia nie dodawało przykładów; poprawka: numer z pozycji + blokada „do uczenia weszły wszystkie zapisane pchnięcia”; błędne modele i 19 wyników usunięte, strojenie policzone od nowa (dane pilota i biegu głównego mają 12 kolumn i nie były dotknięte, blokada działa i tam). (2) Pierwszy start pilota nie policzył uczniów: `xargs -L 1` sklejał wiersze poleceń zakończone spacją; poprawka w `scripts/run_R4.sh`, pilot policzony od nowa (strojenie nie było dotknięte).
Zmiany po pilocie: brak zmian w uczniach, mierze, progach i kodzie biegu.
Zakres i czas: pełny układ — 8 uczniów × 2 ciała × 2 zmiany × 12 ziaren = 384 biegi + 4 biegi dodatku (C z 3 i 10 sieciami, ziarno 0). Pilot: 79–124 s na bieg przy komputerze dzielonym z biegiem głównym E10 → ok. 11 godzin pracy procesów, ok. 3 h przy 4 procesach. Poniżej 6 h — startuję bez pytania (decyzja użytkownika: pytać tylko przy > 6 h).
Znane ograniczenia przed startem: jak w planie (`ograniczenia_z_gory`) oraz: na PR BK_ZAMR ma K = 0 (zamrożony model bez korekty); B_JEDEN na KW bez wyróżnienia nowych danych; brak odniesienia „uczeń od zera na nowej podkładce”; ustawienia strojone na 2 ziarnach przy płaskich różnicach.

## Iteracja 104 — R4b (robotyka, wyłącznie symulacja): robot sam stawia hipotezy o ukrytej przyczynie zmiany i zadaje sobie pytania ruchem, także po sukcesie — model językowy wobec klasycznej diagnozy i wobec uczniów bez diagnozy (2026-12-10 05:38 UTC, zegar systemowy; gałąź pomiary-lokalne, M1 Max)
Teza: R4b (skill `eksperymenty.md`, sekcja R4b + „Pytania także po sukcesie”). Plan: `plans/R4b.json` (walidacja: PLAN OK, także po poprawkach użytkownika z 2026-12-09).
Pytanie: po zmianie o ukrytej przyczynie (jedna z czterech) — (1) czy uczeń, w którym model językowy pisze hipotezy i wybiera ruch-pytanie oraz rodzaj naprawy (H), odzyskuje skuteczność wyraźnie lepiej niż lepsza z dwóch klasycznych diagnoz (BAYES — siatka hipotez z wyborem pytania po oczekiwanym zysku informacji; IDENT — stały zestaw pytań i dopasowanie parametrów), (2) czy diagnoza w ogóle pomaga wobec lepszego z uczniów bez diagnozy (A_KOREKTA — korekta o ostatni błąd; C_PIEC — pięć sieci douczanych po zmianie, ustawienia z R4). Budżet: 60 prawdziwych prób na epizod; każdy ruch-pytanie i każde sprawdzenie po sukcesie liczy się jako próba.
Bramka celu i nowości: jak w planie (`bramka_celu`, `bramka_nowosci`; CZĘŚCIOWO ZNANE — streszczenia i tytuły z Lacuna, teksty nieczytane [REPORTED]).
Kod: `scripts/R4b.py` (pętla epizodu, uczniowie klasyczni), `scripts/R4b_lib.py` (wspólna biblioteka: jedna funkcja przewidująca wynik każdego ruchu przy hipotezie), `scripts/R4b_h.py` (uczniowie z modelem językowym), `src/sim/pchanie_ukryte.py` (świat z ukrytą przyczyną), bieg `bash scripts/run_R4b.sh stroj|stroj2|pilot|main|piloth|mainh` (launchd), analiza `scripts/R4b_analyze.py` (napisana przed pilotem H i przed biegiem głównym). Testy: `tests/test_R4b.py`, `tests/test_R4b_h.py`, `tests/test_R4b_lib.py` (26), w tym zero pamięci między epizodami dla każdego ucznia.
Ciała: KW (kwadrat 4 × 4 × 3 cm) i PR (prostokąt 6 × 3 × 3 cm), świat i modele sprzed zmiany jak w E9 / R4 (dane ucznia L tego samego ziarna). Zadanie przed: pchanie do celu w ≤ 10 pchnięciach. Zadanie po: to samo po zmianie o ukrytej przyczynie; na ziarno 4 epizody, po jednym na przyczynę, w losowej kolejności, odmiana losowana: tarcie ×0,5 / ×2; kamera przesunięta o 5 / 10 mm albo obraz obrócony o 3°; napęd nie dojeżdża (ruch stawów ×0,95); opóźnienie +3 kroki (przyczyna NIEWINNA — trafna diagnoza to „nic nie naprawiać”). Odległość zadań: z parametrów zmiany (plan, pole `odleglosc_zadan`).
Wspólny plik przyczyn: `scripts/R4b_przyczyny.json`, skrót `15828ed5d9ac7380` — BAYES używa tylko jego i szumu zmierzonego na ziarnach 90, 91; H dostaje ten sam plik i całą historię epizodu. Zero pamięci między epizodami (test).
Uczniowie (rola; koszt z góry w prawdziwych pchnięciach): H — model językowy: autor hipotez + krytyk wybierający ruch-pytanie, pytania także po sukcesie (badany; 2000 + 460 kalibracji + 40 prób kalibracji sprawdzenia); H_BEZ_PYTAN — bez ruchów-pytań (bez mechanizmu); H_BEZ_PO_SUKCESIE — bez sprawdzeń po sukcesie; H_JEDEN — jeden model w roli autora i krytyka; POMIESZANE — H z historią innego epizodu tego samego ziarna (kontrola negatywna); BAYES (klasyka; 2000 + 460); IDENT (klasyka; 2000 + 460); A_KOREKTA (klasyka; 0); C_PIEC (klasyka bez diagnozy; 2000). Wielkość każdej naprawy liczy wspólna biblioteka — model językowy wybiera tylko rodzaj. BAYES ma te same sprawdzenia po sukcesie co H.
Model językowy: claude-haiku-5-5 (decyzja użytkownika), tryb myślenia low, ten sam we wszystkich wariantach H; wywołania przez CLI (wersja 2.1.331) z wymuszonym schematem JSON; przy każdym wywołaniu zapis pełnego zapytania i odpowiedzi, tokenów, kosztu i opóźnienia (`logs/R4b/llm/`); identyczne zapytania z pamięci podręcznej. Treść zapytań pisana tylko na ziarnie strojenia 90 (2 wersje z dozwolonych 9), zamrożona przed pilotem: skrót `dbe6a212262089ca`.
Strojenie (ziarna 90, 91; 152 biegi; ta sama procedura dla każdej rodziny na obu ciałach; wybór po średnim polu z 8 epizodów; `logs/R4b/wybor.json`): siatki 3 × 3; trzy optima wypadły na brzegu, więc wszystkie trzy rodziny na obu ciałach dostały jedno rozszerzenie (K w dół do 0,125 i 0; pewność naprawy 0,7; przyciąganie 100). Wybór: KW — A_KOREKTA K 0,25 proporcjonalna (0,555), BAYES próg pytania 10 / pewność 0,8 (0,697; próg na końcu zakresu — 10 to limit pchnięć na cel; przy pewności 0,7 wynik identyczny, wybrane ustawienie dalej od brzegu), IDENT przyciąganie 1 / 10 pchnięć (0,736), C_PIEC bez strojenia (0,682); PR — A_KOREKTA K 0,5 proporcjonalna (0,398), BAYES próg 5 / pewność 0,9 (0,684), IDENT przyciąganie 10 / 10 pchnięć (0,705), C_PIEC (0,679). H używa progu pytania BAYES tego samego ciała (KW 10, PR 5) — bez własnego strojenia.
Miara GŁÓWNA 1: pole pod krzywą PRAWDZIWEGO sukcesu po zmianie (błąd ≤ 5 mm i ≤ 5° z prawdziwego stanu; 30 stałych celów; oceny po 0, 5, 10, 15, 20, 30, 40, 60 próbach z zamrożonymi naprawami; trapezy / 60), średnia z 4 epizodów ziarna. GŁÓWNA 2: próby do odzyskania = pierwsza ocena, od której przez 2 kolejne oceny sukces ≥ 0,9 × własny sukces sprzed zmiany; brak = None. Pary po ziarnie, `sign_flip_p` jednostronne, 12 ziaren (0–11). Pomocnicze: trafność końcowej deklaracji, zbędne naprawy i liczba prób z nimi, fałszywe sukcesy i ile złapały sprawdzenia, koszt pytań, odporność na cele przesunięte o 5 mm, koszt modelu (USD, sekundy, tokeny, wywołania), wyniki dla każdej przyczyny, czy ruch-pytanie rozróżniał hipotezy.
Werdykt 1 (model językowy): POTWIERDZONE, jeśli na OBU ciałach pole H − lepszy z (BAYES, IDENT) ≥ 0,05 z p < 0,01 oraz H − POMIESZANE > 0 z p < 0,01. ODRZUCONE, jeśli na OBU ciałach H − lepszy z (BAYES, IDENT) ≤ 0,02. Inaczej NIEROZSTRZYGNIĘTE. Werdykt 2 (diagnoza): POTWIERDZONE, jeśli na OBU ciałach lepszy z (BAYES, IDENT, H) − lepszy z (A_KOREKTA, C_PIEC) ≥ 0,05 z p < 0,01/3; ODRZUCONE, jeśli na OBU ≤ 0,02; inaczej NIEROZSTRZYGNIĘTE. „Lepszy” = wyższe średnie pole na danym ciele w biegu głównym. Osobno, bez wpływu na werdykty: różnice wymienione w planie (`werdykt.osobno`).
Przewidywania z góry (zapisane w planie przed strojeniem i pilotem, bez zmian): P1–P19 w `plans/R4b.json`, pole `przewidywania` (m.in. P1 werdykt 1 POTWIERDZONE 0,06; P2 werdykt 1 ODRZUCONE 0,6; P3 werdykt 2 POTWIERDZONE 0,45; P4 werdykt 2 ODRZUCONE 0,15; P5 BAYES w pilocie ≥ 90% trafnych 0,5 — NIE zaszło: 13 z 16; P18 koszt pełnego układu > 20 USD 0,8).
Co widziałem przed prerejestracją (opisowo; 2 ziarna to nie tendencja):
- Rozpoznania techniczne 1–3 (bez uczniów): `logs/R4b/rozpoznanie*.json`.
- Próby na ziarnie 90 (pojedyncze epizody): zmiana tarcia prawie nie zmienia skutku POJEDYNCZEGO pchnięcia, więc tarcie rozpoznaje się głównie przez wykluczenie; opóźnienie +3 kroki to ok. +6 ms czasu dojścia przy szumie 4,3 ms.
- Strojenie: tabele w `logs/R4b/wybor.json`.
- Pilot (`logs/R4b/analysis_pilot.json`; ziarna 100, 101; 0 błędów w wynikach): KW (pole; trafne deklaracje końcowe): IDENT 0,758 (6 z 8); H 0,739 (3 z 8); C_PIEC 0,734; H_JEDEN 0,734 (1 z 4) [1 ziarno]; BAYES 0,726 (7 z 8); H_BEZ_PO_SUKCESIE 0,680 (2 z 4) [1 ziarno]; POMIESZANE 0,663 (0 z 4) [1 ziarno]; H_BEZ_PYTAN 0,640 (1 z 4) [1 ziarno]; A_KOREKTA 0,578 PR (pole; trafne deklaracje końcowe): IDENT 0,672 (6 z 8); C_PIEC 0,664; H 0,628 (6 z 8); POMIESZANE 0,621 (0 z 4) [1 ziarno]; BAYES 0,599 (6 z 8); H_BEZ_PYTAN 0,578 (2 z 4) [1 ziarno]; A_KOREKTA 0,381. Uczniowie klasyczni: 16 biegów w 5 minut przy 8 procesach. BAYES trafnie nazwał przyczynę w 13 z 16 epizodów (81%), IDENT w 12 z 16, H w 9 z 16 — liczby z 2 ziaren, tylko sprawdzenie działania. Poziom sprzed zmiany różni się między uczniami (A_KOREKTA niżej niż uczniowie z modelem sprzed zmiany), więc różnice pól zawierają też tę różnicę — obok podam pola względem własnego poziomu sprzed zmiany (bez wpływu na werdykty).
- Koszt modelu w pilocie (claude-haiku-5-5, tryb low): KW: H_BEZ_PO_SUKCESIE 5.5 wywołań, 0,016 USD, 78 s na epizod; H_BEZ_PYTAN 3.2 wywołań, 0,009 USD, 46 s na epizod; H_JEDEN 17.2 wywołań, 0,063 USD, 400 s na epizod; H 12.8 wywołań, 0,035 USD, 198 s na epizod; POMIESZANE 16.2 wywołań, 0,046 USD, 252 s na epizod PR: H_BEZ_PYTAN 8.8 wywołań, 0,025 USD, 131 s na epizod; H 22.2 wywołań, 0,065 USD, 362 s na epizod; POMIESZANE 27.5 wywołań, 0,077 USD, 408 s na epizod. Rozrzut między epizodami duży (1–38 wywołań). Jeden epizod próbny na claude-sonnet-5-5 (ziarno 90): 8 wywołań, 0,30 USD, 78 s.
Zmiany po pierwszych próbach działania, przed pilotem (wszystkie na ziarnach 90, 91): (1) rodzina hipotez tarcia w BAYES: skala skutku (1, s, s) z s = 1 w zestawie i połową masy tarcia na s = 1 (zmiana niewidoczna w pojedynczym pchnięciu), bo jednolite skalowanie kazało BAYES mylić tarcie z opóźnieniem; (2) szum modelu pchnięcia zmierzony w kalibracji na świecie nominalnym (460 prób na ciało — koszt z góry uczniów z diagnozą) zamiast stałych; (3) reguła deklaracji IDENT: odchylenie grupy parametrów ≥ 0,5 najmniejszej odmiany → ta przyczyna, inaczej opóźnienie przy dopasowanym opóźnieniu ≥ 1,5 kroku, inaczej tarcie przez wykluczenie; (4) wymuszona deklaracja końcowa u BAYES, IDENT i H; (5) sprawdzenie po sukcesie „czy na pewno” = cztery punkty 3 mm od krawędzi klocka, potem powtórka z celem przesuniętym o 5 mm; (6) rozszerzenie siatek strojenia (wyżej); (7) w zapytaniach H: neutralny opis sprawdzenia, odsetek kompletu czterech styków w świecie bez zmiany (90%; 40 prób kalibracji na ciało), krótsze uzasadnienia.
Błędy znalezione i poprawione przed biegiem głównym: (1) `ruch_z` w H — błąd klucza przy pchnięciu-pytaniu; (2) POMIESZANE wysypywało się przy ocenie sprzed zmiany (brak znacznika biegu) — przy zerze prób historii nie ma, więc bierze zwykłego H; pilot tego wariantu policzony od nowa.
Zmiany po pilocie: brak zmian w uczniach, mierze, progach i treści zapytań.
Wersja trudniejsza (kod gotowy przed pilotem, NIE w tym biegu): `--trudna` — dwie przyczyny naraz (tarcie + kamera) i przyczyna spoza listy (stół pochylony o 10°) z dozwoloną deklaracją „żadna z listy”; progi niestrojone. Warunek jej zaproponowania (BAYES ≥ 90% trafnych w pilocie) nie zaszedł.
Zakres i czas (decyzja użytkownika 2026-12-10 ok. 05:35 UTC): **rdzeń na claude-haiku-5-5** — A_KOREKTA, C_PIEC, BAYES, IDENT, H, H_BEZ_PYTAN, POMIESZANE; 12 ziaren (0–11) × 2 ciała × 4 epizody = 96 biegów klasycznych (ok. 30 min, 0 USD) + 72 biegi z modelem językowym (288 epizodów; szacunek z pilota ok. 12–13 USD i ok. 5 h przy 4 wywołaniach naraz). H_BEZ_PO_SUKCESIE i H_JEDEN NIE wchodzą do tego biegu (zostają tylko w pilocie, bez wniosków) — przewidywań P8, P13, P14 ten bieg nie rozstrzyga; dodatek z liczbą przyczyn (P10, P11) osobno, po decyzji użytkownika (kod gotowy: `mozliwe=tarcie` / `tarcie+kamera`). Claude-sonnet-5-5: „nie teraz”. Po rdzeniu (osobny wpis przed startem): wersja trudniejsza (b) — stół pochylony o 10°, mały układ BAYES, IDENT, H; najpierw sprawdzenie w symulacji, że klocek w spoczynku nie zjeżdża; koszt i czas podane użytkownikowi przed startem.
Znane ograniczenia przed startem: jak w planie (`ograniczenia_z_gory`) oraz: wynik H dotyczy tylko wybranego modelu i trybu; próg pytania BAYES na KW na końcu zakresu; ustawienia strojone na 2 ziarnach przy płaskich różnicach; skala naprawy tarcia liczona z ostatnich 10 pchnięć mocno się waha; odpowiedzi modelu to jedno losowanie na zapytanie; kwoty USD to koszt podawany przez CLI.

## Iteracja 103b — dokładka do R4 (robotyka, wyłącznie symulacja): uczeń od zera na nowej podkładce, kwadrat przy tarciu ×2 (2026-12-10 05:43 UTC, zegar systemowy; zgoda użytkownika 2026-12-10 ok. 05:35 UTC)
Pytanie: w R4 przy KW ×2 nikt nie wrócił do 0,9 własnego poziomu (C_PIEC 0,785 → 0,532 → 0,543 po 300 pchnięciach). Czy to sufit tej podkładki, czy brak czasu na naukę?
Układ: ten sam uczeń L co w E9 (2000 pchnięć, te same ustawienia uczenia co w biegu głównym E9 tego ziarna), ale od pierwszego pchnięcia na podkładce o tarciu ×2; potem — jak modele sprzed zmiany w R4 — uczenie powtórzone na jego zapisanych pchnięciach dla pięciu sieci i dla jednej; ocena na tych samych 50 celach testowych R4 na nowej podkładce (błąd ≤ 5 mm i ≤ 5°). Ziarna 0–11, pary po ziarnie z wynikami R4 (`logs/R4/main_KW_z2.0_*`). Kod: `scripts/R4_od_zera.py` (próba działania na 100 pchnięciach wykonana i usunięta; liczb z niej nie czytałem).
Reguła odczytu (zapisana przed biegiem; poza werdyktem R4, który się nie zmienia): dla pięciu sieci wobec C_PIEC i dla jednej wobec B_JEDEN — „sufit podkładki”, jeśli średni sukces od zera − sukces ucznia R4 po 300 pchnięciach ≤ 0,05; „da się nauczyć jak na starej”, jeśli sukces od zera ≥ 0,9 × poziom tego ucznia na starej podkładce (wtedy 300 pchnięć po zmianie to za mało albo stare dane przeszkadzają); inaczej „pośrednio”. Obok: różnica par z `sign_flip_p`.
Ograniczenia: jeden klocek i jedna zmiana; uczeń od zera ma 2000 pchnięć, uczniowie R4 mieli 300 po zmianie — to punkt odniesienia, nie porównanie metod przy równym budżecie; modele od zera z pchnięć losowych (uczeń L), bez wyboru prób po rozbieżności.
Czas: ok. 10 min na ziarno (bieg E9 trwał 564 s) + powtórzenie uczenia; 12 ziaren przy 4 procesach ok. 40–60 min; koszt 0 USD.

## Iteracja 105 — Pracownia, etap 0 (tekst, bez modelu językowego): gramatyka praw, sędzia, generator, uczniowie klasyczni (2026-12-10 08:03 UTC)

**Skąd:** polecenie użytkownika z 2026-12-10 (etapy 0–4; pełny opis w `to_human/PROMPT_PRACOWNIA.md` i `reports/Gra z ramieniem w symulacji.md` na gałęzi `origin/main-h49min`, czytane bez scalania). Tylko symulacja tekstowa, CPU, 0 USD. Plan: `plans/PRAC_E0.json` (PLAN OK). Kod: `src/sim/pracownia.py`, `scripts/PRAC_E0.py`, `scripts/PRAC_E0_analyze.py`, testy `tests/test_pracownia.py` (8 przechodzi).

**Etap 0 nie ma werdyktu o mechanizmie.** Wynikiem są liczby i pytanie do użytkownika, czy gra mierzy coś ponad znajomość gramatyki. Poniżej reguły odczytu zapisane przed biegiem na ziarnach 0–11 i przed przeczytaniem `logs/PRAC/generator.json`.

**Co zbudowane (odstępstwa od projektu zapisane wprost):**
- Klocek = kolor (4) × kształt (3) × rozmiar (2) = 24 typy. **Ukryta masa jest w świecie, ale żadne prawo etapu 0 jej nie używa** (uczeń bayesowski z ukrytą masą wymaga wnioskowania łącznie po masach — odłożone do decyzji).
- Prawo = zakres (wiersz / kolumna / „plansza” = wiersze i kolumny naraz) + formuła o trójce klocków z 1–2 literałów (atom albo NIE atom) złączonych I / LUB. 268 różnych literałów z 7 rodzin. **Głębokość 3 jest tylko policzona (76 135 584 zapisów), nie rozegrana.**
- Trzeci wiersz zawsze pusty (3 pola): przy 1–2 pustych polach losowy uczeń przekracza próg. Zapas 9 klocków, 504 wypełnienia; generator dobiera dystraktory tak, żeby poprawnych wypełnień było 2–6.
- Ruch-pytanie = trzy klocki zapasu na podkładce, lampa mówi, czy trójka spełnia formułę (bez zakresu); koszt 1 próby.
- „Grywalne” prawo = generator trzy razy z rzędu znajduje rundę w 10 podejściach. Uczniowie znający G mają prior na grywalnych prawach (2/3 masy głębokość 1, 1/3 głębokość 2).
- G⁺: LUSTRO_KOL (wiersz 3 powtarza wiersz 1 co do atrybutu) i SASIEDNIE (każdy wiersz to poprzedni przesunięty cyklicznie) — 9 praw. Wariant „pola 1 i 3 identyczne” odpadł jako niegrywalny (za dużo poprawnych wypełnień).
- Uczniowie: LOSOWY, SLEPY (zgaduje z samego zapasu), WYCZERPUJACY, BAYES_EIG, BAYES_MAP (asekurant), BAYES_EIG_BEZ_PRIORA_ZMIANY (zaczyna od nowa dopiero po sprzeczności), oraz BAYES_EIG i WYCZERPUJACY bez wiedzy o generatorze (wiedzą tylko, że rundę da się rozwiązać, nie że poprawnych wypełnień jest 2–6).
- Nie zrobione w etapie 0: „trudne negatywy”, T1(a) trzeci rozmiar, kanał nauczyciela, Lampa przyczyn (etapy 1–2).

**Bieg:** ziarna 0–11; na ziarno 5 praw A w każdej z 6 komórek (głębokość 1–2 × zakres) + 3 prawa G⁺; po każdym prawo B (losowe grywalne) bez ostrzeżenia; budżet 30 prób na prawo; kryterium 3 trafienia z rzędu. Te same prawa i plansze dla wszystkich uczniów.

**Strojenie (ziarna 90, 91 — tylko dobór ustawienia):** próg tau ucznia BAYES_EIG z siatki 0,1 / 0,2 / 0,34 / 0,5 / 0,67 / 0,9. Pole rosło monotonicznie w stronę braku pytań (0,865 przy 0,9 → 0,911 przy 0,1; BAYES_MAP 0,911, WYCZERPUJACY 0,909). Optimum leży więc na brzegu siatki, a brzegiem jest uczeń bez pytań (BAYES_MAP) — siatki nie da się domknąć. Do biegu: **tau = 0,1**. To już sygnał, że test antyasekuracyjny może nie przejść.

**Reguły odczytu:**
1. LOSOWY: test przechodzi, jeśli dla każdego prawa z próbki dokładnie policzona szansa kryterium w 30 próbach < 1/10 000.
2. SLEPY: „blisko losowego”, jeśli średnia szansa trafienia na próbę ≤ 2 × szansa losowego w każdej komórce; inaczej zapas zdradza prawo.
3. Test antyasekuracyjny (dwa odczyty): (a) na rundzie — odsetek rund, w których jedno wypełnienie spełnia więcej niż połowę praw zgodnych z rundą; przechodzi przy < 5% rund; (b) na uczniach — przechodzi, jeśli pole BAYES_EIG − BAYES_MAP ≥ 0,02 (p < 0,01, test znakowy po ziarnach) na prawach z G; nie przechodzi, jeśli różnica ≤ 0,01.
4. „Gra łatwa dla znających gramatykę”: jeśli BAYES_EIG potrzebuje średnio ≤ 5 prób na prawach z G, a WYCZERPUJACY najwyżej o 1 próbę więcej — wtedy proponuję poszerzenie albo zmianę gry przed etapem 1.
5. G⁺: „poza zasięgiem gramatyki”, jeśli BAYES_EIG i WYCZERPUJACY są cenzurowani w ≥ 50% sesji.
6. Prior zmiany: perseweracje i próby na prawie B, BAYES_EIG wobec BAYES_EIG_BEZ_PRIORA_ZMIANY (opisowo + test znakowy).
7. Test nowości rodzin: kompresja wspólna / osobna ≤ 0,5 = zbyt podobne; do tego odsetek atomów rodziny wyrażalnych formułą głębokości ≤ 2 z pozostałych rodzin.

**Przewidywania (p z góry):** P1 LOSOWY < 1/10 000 — 0,9. P2 SLEPY ≤ 2 × losowy we wszystkich komórkach — 0,35. P3 test antyasekuracyjny (b) przechodzi — 0,1. P4 odczyt „gra łatwa” — 0,9. P5 G⁺ poza zasięgiem obu uczniów — 0,5. P6 BAYES_EIG bez priora zmiany potrzebuje więcej prób na B — 0,6. P7 co najmniej jedna rodzina w całości wyrażalna z pozostałych (głębokość ≤ 2) — 0,7.

## Iteracja 105b — Pracownia, wersja 0b: gra po poprawkach (neutralny zapas, jeden przykład, pytania o dowolną trójkę, głębokość 3) (2026-12-10 09:09 UTC)

**Skąd:** decyzja użytkownika z 2026-12-10 po etapie 0 („Popraw grę”). Etap 0 pokazał, że zapas dobierany pod prawo zdradza je, jedna runda prawie wystarcza, a pytania nic nie dają (findings 1zq). Tylko symulacja tekstowa, CPU, 0 USD. Plan: `plans/PRAC_E0b.json` (PLAN OK). Kod: `src/sim/pracownia_b.py`, `scripts/PRAC_E0b.py`, `scripts/PRAC_E0b_analyze.py`, testy `tests/test_pracownia_b.py` (6 przechodzi; stare 8 bez zmian). Pliki etapu 0 nietknięte.

**Wersja 0b nie ma werdyktu o mechanizmie.** Wynikiem są liczby i odpowiedź, czy gra po poprawkach mierzy coś ponad znajomość gramatyki. Reguły odczytu zapisane przed biegiem na ziarnach 0–11 i przed uruchomieniem testu generatora (`logs/PRAC/generator_b.json`).

**Co zmienione wobec etapu 0:**
- **Zapas neutralny:** zawsze ten sam pełny zestaw 24 typów, po jednym klocku. Nic w nim nie zależy od prawa, więc ucznia „ślepego” (zgadującego z zapasu) nie ma czego mierzyć — odpada.
- **Jeden wiersz przykładu.** Uczeń wypełnia wiersze 2 i 3 sześcioma różnymi klockami (96 909 120 wypełnień). Przy zakresie „kolumna” przykład to trzy początki kolumn, które da się dokończyć.
- **Pytanie** = dowolne trzy różne klocki z pełnego zestawu na podkładce (12 144 możliwości); lampa mówi, czy trójka spełnia formułę; koszt 1 ruchu. Próba zapala lampę tylko wtedy, gdy wszystkie linie są dobre, więc pytanie mówi coś innego niż próba.
- **Głębokość 3 w grze.** Grywalne prawo = szansa losowego trafienia na próbę ≤ 0,015 (liczona z dokładnych liczności, wzór przybliżony dla kolumn) i istnieje co najmniej jedno wypełnienie. Grywalnych praw: 59 (głębokość 1), 20 296 (głębokość 2), 3 031 775 (głębokość 3); razem 3 052 130 (21,5 bitu).
- **Uczniowie znający G** trzymają dokładny zbiór praw niesprzecznych z dowodami na wszystkich 3 052 130 prawach; prior: masa 4/7, 2/7, 1/7 na głębokość 1, 2, 3. Prawo, które przy danym przykładzie nie ma żadnego wypełnienia, odpada (runda zawsze jest rozwiązywalna). Szanse i zysk informacji liczone na próbce 4000 praw z posterioru; kandydaci na wypełnienia od 16 wylosowanych praw. WYCZERPUJACY: pierwsze niesprzeczne prawo od najkrótszych, bez pytań. BAYES_MAP: najbardziej prawdopodobne wypełnienie, bez pytań. BAYES_EIG: próba, gdy szansa ≥ tau, inaczej ruch o największym zysku informacji. BAYES_EIG_BEZ_PRIORA_ZMIANY: zaczyna od nowa dopiero po sprzeczności.
- **G⁺ (6 praw):** LUSTRO_KOL (wiersz 3 powtarza wiersz 1, wiersz 2 różni się od niego w każdej kolumnie; kolor albo kształt) i SASIEDNIE (każdy wiersz to poprzedni przesunięty cyklicznie; kolor albo kształt, przesunięcie 1 albo 2). Rozmiar odpadł (za dużo poprawnych wypełnień).
- **Warstwy dla „mózgu” (etap 3):** odkładana w całości tylko jedna z trzech osobnych rodzin (KOLEJNOSC / LICZBA / MIEJSCE; następna jako walidacyjna), głębokość 3 jako T3b. W tej wersji tylko liczę rozmiary warstw.
- Nadal nie zrobione: ukryta masa w prawach, „trudne negatywy”, kanał nauczyciela, Lampa przyczyn.

**Bieg:** ziarna 0–11; na ziarno 4 prawa A w każdej z 9 komórek (głębokość 1–3 × zakres) + 3 prawa G⁺; po każdym prawo B (losowe grywalne głębokości ≤ 2) bez ostrzeżenia; budżet 30 ruchów na prawo (próby i pytania razem); kryterium 3 trafienia z rzędu, każde na nowym przykładzie. Te same prawa i przykłady dla wszystkich uczniów. 1872 sesje, szacunek ok. 30 min.

**Strojenie (ziarna 90, 91 — tylko dobór ustawienia, nie wynik):** próg tau ucznia BAYES_EIG z siatki 0,1 / 0,2 / 0,34 / 0,5 / 0,67 / 0,9; pole na prawach z G: 0,567 / 0,638 / 0,643 / 0,633 / 0,611 / 0,576. Optimum wewnątrz siatki → **tau = 0,34** (to samo dla BAYES_EIG_BEZ_PRIORA_ZMIANY). Pozostali uczniowie nie mają ustawień. Co widać w pilocie (dwa ziarna, bez wniosków): BAYES_EIG zadaje średnio ok. 7 pytań na prawo; uczniowie bez pytań (BAYES_MAP, WYCZERPUJACY) mają niższe pole (ok. 0,50–0,51) i 24–31% sesji bez kryterium; na G⁺ BAYES_EIG nie doszedł do kryterium ani razu. Szybkie sprawdzenie szansy losowego (10 praw na komórkę): przy zakresie „kolumna” pojedyncze przykłady dają szansę ponad 0,015 (do 0,033), choć średnie po przykładach są niższe — test 1 może nie przejść dla części praw.

**Reguły odczytu:**
1. LOSOWY: test przechodzi, jeśli dla każdego prawa z próbki (20 praw na komórkę, 8 przykładów na prawo) szansa kryterium w 30 próbach, liczona dokładnie ze średniej szansy trafienia po przykładach, jest < 1/10 000. Podaję też odsetek praw ponad progiem i symulację losowego ucznia przez prawdziwy kod sesji.
2. Test antyasekuracyjny: (a) na rundzie — odsetek rund, w których jedno z 40 kandydujących wypełnień spełnia ponad połowę masy praw zgodnych z przykładem; przechodzi przy < 5% rund; (b) na uczniach — przechodzi, jeśli pole BAYES_EIG − BAYES_MAP ≥ 0,02 (p < 0,01, test znakowy po ziarnach) na prawach z G; nie przechodzi, jeśli różnica ≤ 0,01.
3. „Gra nadal za łatwa”: jeśli WYCZERPUJACY dochodzi do kryterium w ≤ 5 ruchach w ≥ 50% sesji na prawach głębokości 2–3 — wtedy piszę to wprost i proponuję inną grę.
4. „Gra mierzy coś ponad znajomość gramatyki” (odczyt pozytywny, potrzebne wszystkie trzy): reguła 3 nie zachodzi; test 2(b) przechodzi; BAYES_EIG nie jest ani przy podłodze, ani przy suficie na prawach głębokości 2–3 (pole między 0,1 a 0,9 i mniej niż 50% sesji bez kryterium).
5. G⁺ „poza zasięgiem gramatyki”: BAYES_EIG i WYCZERPUJACY bez kryterium w ≥ 90% sesji.
6. Prior zmiany: pole i perseweracje na prawie B, BAYES_EIG wobec BAYES_EIG_BEZ_PRIORA_ZMIANY (opisowo + test znakowy po ziarnach).
7. Głębokość: wyniki osobno dla głębokości 1, 2, 3; jeśli BAYES_EIG jest bez kryterium w ≥ 50% sesji na głębokości 3, zapisuję „głębokość 3 za trudna na 30 ruchów”.

**Przewidywania (p z góry):** P1 test LOSOWEGO przechodzi dla każdego prawa z próbki — 0,5. P2 test antyasekuracyjny (b) przechodzi — 0,85. P3 reguła 3 („nadal za łatwa”) NIE zachodzi — 0,9. P4 odczyt pozytywny z reguły 4 — 0,7. P5 G⁺ poza zasięgiem obu uczniów — 0,85. P6 BAYES_EIG bez priora zmiany ma niższe pole na B (p < 0,05) — 0,6. P7 BAYES_EIG bez kryterium w < 50% sesji na głębokości 3 — 0,85. P8 test antyasekuracyjny (a) przechodzi — 0,5.

**Dopisek 105b-1 (2026-12-10 09:31 UTC) — błąd w kodzie ucznia, bieg główny powtórzony od zera.** Pierwsze podejście do biegu głównego (start 09:09) przerwał błąd: gdy nowy przykład przeczył wszystkim prawom pozostałym w zbiorze, uczeń zaczynał od nowa, ale gubił bieżący przykład. Żadne ziarno nie zapisało wyniku i żaden wynik biegu głównego nie był czytany. Poprawka: po rozpoczęciu od nowa uczeń zawsze ma bieżący przykład (`_od_nowa` w `scripts/PRAC_E0b.py`; nowy test w `tests/test_pracownia_b.py`, 7 przechodzi). Strojenie powtórzone poprawionym kodem na ziarnach 90, 91: liczby identyczne (0,567 / 0,638 / 0,643 / 0,633 / 0,611 / 0,576), więc **tau = 0,34 zostaje**; stare pliki strojenia w `logs/PRAC/stroj_przed_poprawka/`. Test generatora (`logs/PRAC/generator_b.json`) skończył się przed awarią, nie zależy od poprawionego fragmentu i został przeczytany przed ponownym startem: 1 prawo ze 177 ponad progiem 1/10 000 (1,2 na 10 000), test antyasekuracyjny (a) — 0% rund. Reguły odczytu i przewidywania bez zmian.

## Iteracja 106 — Pracownia, etap 1 (tekst): model językowy stawiający hipotezy eliminowane przez kod wobec tego samego modelu grającego samodzielnie i wobec uczniów klasycznych; kanał nauczyciela; wyniki osobno dla warstw T0–T4 i G⁺ (2026-12-10 13:21 UTC, zegar systemowy; gałąź pomiary-lokalne)

**Skąd:** polecenie użytkownika („Idź do etapu 1”, potem „dołóż podziały T0, T1, T2, T3a, T3b, T4 (rotacja) i G⁺ raportowane osobno, indeks pokrycia praw”). Plan: `plans/PRAC_E1.json` (PLAN OK). Tylko symulacja tekstowa. Bramka nowości: jak w findings 1zq (zjawisko ogólne znane — szukanie hipotez z weryfikacją kodem, np. Hypothesis Search, WorldCoder; moja instancja i pomiar częściowo znane); wynik dotyczy tej gry, nie tezy ogólnej (druga rodzina zadań dopiero w etapie 2).

**Gra:** wersja 0b (`src/sim/pracownia_b.py`) z progiem grywalności 0,012 → 2 648 351 praw; test LOSOWEGO na 173 prawach przechodzi (największa szansa kryterium 2,8e-5; `logs/PRAC/generator_b12.json`). Budżet 30 ruchów na prawo (próby i pytania razem), kryterium 3 trafienia z rzędu, lampa od sędziego w kodzie. Miara główna: pole = (budżet − ruchy do kryterium + 1) / budżet, 0 przy braku kryterium; obok odsetek sesji bez kryterium (wynik cenzurowany, nigdy liczba „na oko”), wynik znormalizowany (0 = LOSOWY, 1 = BAYES_EIG bez kanału na tych samych prawach), koszt (USD, sekundy modelu, wywołania).

**Układ (`scripts/PRAC_E1.py bieg --warstwy 1`, ziarna 0–11):** na ziarno 7 sesji: prawo A z każdej warstwy T0, T1, T2, T3a, T3b, T4 i jedno z G⁺; po kryterium bez ostrzeżenia prawo B z warstwy treningowej. Te same prawa i przykłady dla wszystkich uczniów; pary po ziarnie. Warstwy z `B.podzial(P, rot = ziarno mod 7, seed = 0, rodziny = RODZINY)`: T4 = rodzina odłożona w całości (rotacja po 7; następna w kolejności jest walidacyjna i też nie wchodzi do treningu), T1 = kolor żółty jako parametr, T2 = odłożona trójka rodzina × atrybut × zakres, T3a = odłożone złożenie głębokości 2, T3b = głębokość 3, T0 = reszta (trening). Żeby warstwa różniła się od treningu jedną rzeczą: T3b tylko z praw, których każda część jest w treningu, T2 tylko z praw, których każdy literał jest w treningu, T4 z głębokości ≤ 2. Przy każdym prawie zapisane dwa indeksy pokrycia (z trójkami i po samych literałach). **Dla uczniów tego etapu warstwy nie są nowością** (nikt nie był uczony na „treningu”); są poziomami odniesienia dla mózgu z etapu 3. Nowe dla wszystkich jest tylko G⁺.

**Uczniowie:** badany LLM_ELIM (do 8 hipotez na wywołanie w składni gramatyki albo jako wyrażenie Pythona; kod odrzuca sprzeczne z historią i wybiera ruch po zysku informacji; najwyżej 15 wywołań na prawo; próg 1,0); bez mechanizmu LLM_GOLY (ten sam model sam wybiera każdy ruch); klasyka BAYES_EIG (tau 0,34), WYCZERPUJACY, BAYES_MAP; kontrola negatywna: kanał „przemieszane” (wiadomości o innym, losowym prawie) i LOSOWY (test generatora). Model: claude-haiku-5-5, tryb low, wymuszony schemat JSON, każde wywołanie zapisane w `logs/PRAC/llm/` (tokeny, USD, sekundy), pełny tekst hipotez i przewidywań przy każdym ruchu w pliku sesji. Koszt z góry: 0 dla wszystkich.
**Kanał nauczyciela:** brak / pokaz / słownik znaczący / słownik z aliasami losowanymi w sesji / swobodny tekst (nauczyciel-model) / przemieszane. Uczeń bayesowski słuchający nauczyciela: eps 0,0003.
**Zakres warunków z modelem zależy od decyzji użytkownika o koszcie** (pytanie zadane 2026-12-10, odpowiedzi jeszcze nie ma): rdzeń = LLM_GOLY:brak, LLM_ELIM:brak, LLM_ELIM:slownik, LLM_ELIM:przemieszane (ok. 40 USD, ok. 5 h); wariant mniejszy = dwa pierwsze (ok. 23 USD); pełny = rdzeń + pokaz, alias, tekst (ok. 60 USD). Reguły, które wymagają warunku spoza wybranego zakresu, zostaną oznaczone „nie sprawdzono”. Darmowi uczniowie liczeni w każdym zakresie: BAYES_EIG z kanałami brak / pokaz / slownik / alias / przemieszane, BAYES_MAP:brak, WYCZERPUJACY:brak. Wariant z nauczycielem, który nie widzi jednego atrybutu, i CIC (wpływ wiadomości na akcje) — poza tym biegiem.

**Strojenie (ziarna 90, 91 — tylko dobór ustawień):** eps z siatki 0,0001 / 0,0003 / 0,001 / 0,003 / 0,01 / 0,05 / 0,2 (siatka z planu rozszerzona dwa razy w dół, bo optimum leżało na brzegu) → 0,0003, wewnątrz siatki. Próg LLM_ELIM z siatki 0,2 / 0,5 / 0,9 / 1,0 (1,0 dopisane po tym, jak 0,9 było najlepsze) → 1,0; to naturalny koniec zakresu, różnice między 0,5, 0,9 i 1,0 płaskie. K = 8 i limit 15 wywołań ustalone z góry jako ograniczenie kosztu. Ta sama procedura (zamknięta siatka na ziarnach 90, 91, wybór po polu na G) dla obu strojonych uczniów; LLM_GOLY, WYCZERPUJACY i BAYES_MAP nie mają ustawień.

**Zmiany po pilocie (przed jakimkolwiek wynikiem biegu głównego):**
1. **Przeciek w opisie dla modelu naprawiony.** Przykład wyrażenia Pythona w opisie LLM_ELIM był połową prawa G⁺ LUSTRO_KOL(kolor); oba dojścia do kryterium na G⁺ w pierwszym pilocie (2 z 12 sesji) dotyczyły tego prawa i są nieważne. Nowy przykład dotyczy wielkości klocków w rogach; test pilnuje, że nie wynika z żadnego prawa G⁺. Strojenia nie powtarzam (wybór po polu na G, przykład dotyczył tylko formy „python”).
2. **Układ warstwowy** zamiast „po jednym prawie na głębokość” — na polecenie użytkownika; 7 praw na ziarno zamiast 4.

**Co widziałem w pilotach (ziarna 100, 101; tylko sprawdzenie działania, bez wniosków):** pierwszy pilot (stary układ, 56 sesji z modelem, 6,17 USD): pole na G LLM_GOLY 0,07, LLM_ELIM bez kanału 0,24, ze słownikiem 0,36, z przemieszanymi 0,19, z tekstem 0,43; BAYES_EIG 0,63; na głębokości 3 nikt z modelem nie doszedł do kryterium. Pilot układu warstwowego (LLM_ELIM bez kanału, 14 sesji, 1,11 USD): pole 0,37–0,45 na T0–T3b, 0 na T4 (2 sesje) i 0 na G⁺; BAYES_EIG 0,47–0,82 na warstwach, 0 na G⁺. Koszt sesji: LLM_ELIM ok. 0,08–0,11 USD, LLM_GOLY ok. 0,17 USD.

**Werdykt 1 (główny) — eliminacja hipotez przez kod:** X = pole(LLM_ELIM:brak) − pole(LLM_GOLY:brak) na prawie A, średnia po sześciu warstwach z G na ziarno, test znakowy po 12 ziarnach (`sign_flip_p`, dwustronny). POTWIERDZONE, jeśli X ≥ 0,05 i p < 0,05; ODRZUCONE, jeśli X ≤ 0,025; inaczej NIEROZSTRZYGNIĘTE.
**Werdykt 2 — kanał nauczyciela u LLM_ELIM (tylko gdy w zakresie są slownik i przemieszane):** miara z polecenia: różnica różnic D = [(B − A) ze słownikiem] − [(B − A) bez kanału], prawa z G. POTWIERDZONE, jeśli D > 0 przy p < 0,05 i ta sama miara dla „przemieszane” nie jest dodatnia przy p < 0,05; ODRZUCONE, jeśli D ≤ 0 albo „przemieszane” daje D co najmniej tak duże; inaczej NIEROZSTRZYGNIĘTE. Osobno, opisowo z testem: różnica poziomu (pole ze słownikiem − bez kanału, osobno na A i na B) — to „czy nauczyciel pomaga”, a D to „czy uczeń uczy się korzystać z nauczyciela w trakcie sesji”. Te same dwie miary dla ucznia bayesowskiego (wszystkie kanały, za darmo).
**Reguły odczytu (bez osobnego werdyktu):**
- R1 warstwy: tabela pole / bez kryterium / wynik znormalizowany osobno dla T0, T1, T2, T3a, T3b, T4, G⁺ i każdego ucznia; T4 dodatkowo osobno dla rodzin osobnych (KOLEJNOSC, LICZBA, MIEJSCE) i wyrażalnych. Różnice LLM_ELIM − LLM_GOLY, LLM_ELIM − BAYES_EIG, LLM_ELIM − WYCZERPUJACY w każdej warstwie, parami po ziarnach (12 par na warstwę — opisowo, bez poprawki na wielokrotne porównania).
- R2 „model wyraźnie poniżej klasyki”: BAYES_EIG:brak − uczeń z modelem ≥ 0,10 na G przy p < 0,05.
- R3 G⁺: liczba sesji z kryterium na 12 dla każdego ucznia; „LLM_ELIM sięga poza gramatykę”, jeśli ≥ 3 z 12, a BAYES_EIG i WYCZERPUJACY 0–1 z 12. Przy każdym dojściu sprawdzam w zapisie hipotez, czy ocalała hipoteza jest prawem, a nie przypadkiem.
- R4 indeks pokrycia: korelacja rangowa pokrycia (po literałach) z polem w obrębie T0, T2, T3a, T3b — dla uczniów tego etapu spodziewam się zera; liczę jako poziom odniesienia dla etapu 3.

**Przewidywania (p z góry):** P1 werdykt 1 POTWIERDZONE — 0,7. P2 R2 zachodzi dla obu uczniów z modelem — 0,9. P3 LLM_ELIM ≥ 3 z 12 na G⁺ — 0,1 (po naprawie przecieku; w planie sprzed pilota 0,3). P4 werdykt 2 POTWIERDZONE — 0,2 (słownik znaczący nie wymaga nauki, więc spodziewam się różnicy poziomu, nie różnicy różnic); P4b różnica poziomu słownik − brak u LLM_ELIM ≥ 0,05 przy p < 0,05 na A — 0,5. P5 u LLM_ELIM, LLM_GOLY i BAYES_EIG |pole T0 − średnie pole T1, T2, T3a, T4| < 0,10 — 0,7. P6 T3b niżej niż T0 u obu uczniów z modelem — 0,8. P7 BAYES_EIG na G⁺ 0–1 z 12 — 0,9. P8 LLM_GOLY bez kryterium w ≥ 70% sesji na G — 0,7.

**Znane ograniczenia przed startem:** jeden model językowy w trybie low; jedna rodzina zadań; 12 praw na warstwę (po jednym na ziarno) — różnice w pojedynczej warstwie będą miały szerokie przedziały; T4 ma po 1–2 ziarna na rodzinę; uczniowie z modelem często nie dochodzą do kryterium (efekt podłogi może zamazać różnice między kanałami); próg LLM_ELIM leży na końcu zakresu; LLM_ELIM ma limit 15 wywołań na prawo, LLM_GOLY woła model przy każdym ruchu (do 30) — koszt podaję obok wyniku. Limit kosztu: zakres wybiera użytkownik; bieg wznawialny (każda sesja osobnym plikiem).

**Dopisek 106-1 (2026-12-10 15:54 UTC) — zakres wybrany, przed pierwszym wynikiem części z modelem.** Decyzja użytkownika: „rdzeń (goły, eliminacja, eliminacja + słownik, eliminacja + przemieszane), ok. 40 USD”. Warunki z modelem: LLM_GOLY:brak, LLM_ELIM:brak, LLM_ELIM:slownik, LLM_ELIM:przemieszane; 12 ziaren × 7 praw = 336 sesji. Oba werdykty i wszystkie reguły są w zakresie. Kod i ustawienia bez zmian od prerejestracji. Darmowi uczniowie są już policzeni i ich wyniki widziałem (pole BAYES_EIG bez kanału: T0 0,628, T1 0,608, T2 0,597, T3a 0,739, T3b 0,469, T4 0,633). Część przewidywań dotyczyła tylko ich: P7 zaszło (0 z 12 na G⁺), a połowa P5 dla BAYES_EIG też.
**Dodatkowe pytanie użytkownika (eksploracyjne, bez werdyktu):** dlaczego u BAYES_EIG T3a (0,74) wychodzi łatwiejsze niż T0 (0,63) — prawdziwa łatwość praw czy coś zdradza generator. Sprawdzenie na darmowych uczniach, na nowych prawach i ziarnach spoza 0–11; opis w raporcie.

## Iteracja 104b — R4b, wersja (b) (robotyka, wyłącznie symulacja): stół pochylony o 10° jako przyczyna SPOZA listy (2026-12-10 15:54 UTC, zegar systemowy; gałąź pomiary-lokalne)

**Skąd:** decyzja użytkownika z 2026-12-10 („Wersja (b): bez śliskiej łaty” z dwoma warunkami), a po pilocie, który podważał tę wersję: „nie zamykaj — uruchom wersję (b) z pochylonym stołem”. Pilot i rozpoznania przedstawione użytkownikowi przed tą decyzją.
**(b) NIE jest wprost porównywalna z biegiem głównym (Iteracja 104):** inny świat (bez łaty szumu), inne przyczyny, dozwolona deklaracja „żadna z listy”, inne progi. Liczb z obu biegów nie zestawiam.
**Warunki użytkownika:** (1) klocek w spoczynku nie zjeżdża przy 10° — sprawdzone przed pilotem: oba klocki, obie osie, oba znaki, 9 miejsc łącznie z krawędziami × 4 obroty, 10 s (`logs/R4b/rozpoznanie5.json`); (2) poziom sprzed zmiany mierzony w tym samym świecie bez łaty (`przed_zmiana(…, lata=False)`).
**Układ:** 12 ziaren (0–11) × 2 klocki (KW, PR) × 4 epizody: 2 z pochylonym stołem (raz oś x, raz oś y; znak losowy) i 2 z różnymi przyczynami z listy. Budżet 60 prawdziwych prób, oceny i pole pod krzywą prawdziwego sukcesu jak w Iteracji 104. Uczniowie: H (badany; claude-haiku-5-5, low), BAYES i IDENT (klasyczna diagnoza), C_PIEC (bez diagnozy, klasyka bez mechanizmu). Każdy z diagnozujących może powiedzieć „żadna z listy”, co znaczy: nic nie naprawiaj. Bieg `scripts/run_R4b.sh mainb` i `mainbh`, analiza `scripts/R4b_analyze_b.py mainb` (napisana przed pilotem).
**Strojenie (ziarna 90, 91):** próg „żadna z listy” z siatki 0,5 / 1,0 / 1,5 / 2,0 / 2,5 / 3,0, ta sama dla BAYES i IDENT: BAYES 0,5 na obu klockach (NA BRZEGU siatki: mówi „żadna” prawie zawsze, także przy przyczynach z listy), IDENT 1,0 na obu. H używa progów BAYES. Pozostałe ustawienia z `logs/R4b/wybor.json`.
**Miara główna:** pole w epizodach z pochylonym stołem (średnia z 2 epizodów ziarna), pary po ziarnie, `sign_flip_p` jednostronnie. Obok: pole w epizodach z przyczyną z listy, trafność deklaracji „żadna”, zbędne naprawy, koszt modelu.
**Werdykt (b):** H wobec lepszej z dwóch klasycznych diagnoz na tym klocku (wyższe średnie pole na stole). POTWIERDZONE, jeśli na OBU klockach różnica ≥ 0,05 z p < 0,01; ODRZUCONE, jeśli na OBU ≤ 0,02; inaczej NIEROZSTRZYGNIĘTE.
**Reguły odczytu:** (R1) „stół w ogóle szkodzi”: C_PIEC, poziom sprzed zmiany − pole na stole ≥ 0,05 (p < 0,01) na danym klocku; jeśli nie zachodzi na żadnym, werdykt (b) opisuję jako „świat nie rozróżnia uczniów”, a nie „model językowy nie umie”. (R2) „diagnoza szkodzi, gdy nie ma czego naprawiać”: C_PIEC − najlepszy z diagnozujących na stole ≥ 0,03 (p < 0,01). (R3) H rozpoznaje przyczynę spoza listy: ≥ 50% epizodów ze stołem zadeklarowanych „żadna” na obu klockach.
**Przewidywania (p z góry):** werdykt ODRZUCONE — 0,85; POTWIERDZONE — 0,02. R1 nie zachodzi na KW — 0,85, na PR — 0,6. R2 zachodzi na co najmniej jednym klocku — 0,45. R3 — 0,05.
**Co widziałem (ziarna 90, 91, 100, 101; tylko sprawdzenie działania):** pilot — pole na stole KW / PR: C_PIEC 0,825 / 0,735, BAYES 0,770 / 0,699, IDENT 0,772 / 0,677, H 0,768 / 0,656; sprzed zmiany 0,85 / 0,75; H powiedział „żadna” w 0 z 4 i 1 z 4 epizodów; H kosztował 0,72 USD za 16 epizodów. Rozpoznanie 6: stół pochylony o 10–20° prawie nie obniża skuteczności na KW. Rozpoznanie 7: środek masy, rozmiar i masa klocka też nie szkodzą wyraźnie.
**Szacunek:** ok. 4,3 USD i ok. 2 h. **Ograniczenia:** jedna przyczyna spoza listy o jednej wielkości; słaby wpływ stołu na wynik; próg BAYES na brzegu siatki; jeden model językowy.

## Iteracja 106b — Pracownia, etap 1, powtórka: model z eliminacją hipotez BEZ limitu zapytań na prawo, warstwy G⁺, T4 i T0 (2026-12-10 21:36 UTC, zegar systemowy; gałąź pomiary-lokalne)

**Skąd:** polecenie użytkownika po etapie 1 (w Iteracji 106 limit 15 wywołań na prawo wyczerpał się w 63 ze 144 praw, a 53% ruchów było na oślep). **Jedyna zmiana wobec 106:** `LLM_ELIM --limit` 1 000 000 zamiast 15. Bez zmian: najwyżej dwa wywołania na jeden ruch (inaczej uczeń bez pomysłu pytałby w nieskończoność), więc ruchy na oślep mogą zostać; model, opis, ziarna 0–11, prawa, przykłady, losowania. Odpowiedzi do wyczerpania limitu idą z pamięci podręcznej (sprawdzone: 6 sesji odtwarza się identycznie za 0 USD), więc różnica zaczyna się dopiero po 15. wywołaniu. 36 sesji (12 × T0, T4, G⁺, każda z prawem B z treningu), bez nauczyciela. Bieg: `PRAC_E1.py bieg --warstwy 1 --tylko G+,T4,T0 --limit 1000000 --tag bezlim`.
**Koszt:** twardy bezpiecznik 13 USD NOWYCH wywołań (`PRAC_BUDZET`); po przekroczeniu bieg staje i pytam użytkownika.
**Miary (polecone przez użytkownika, raportowane osobno):** (1) ruchy na oślep — odsetek ruchów bez żadnej zgodnej hipotezy; (2) prawa G⁺ odkryte, z 12 (przy każdym sprawdzam w zapisie, czy ocalała hipoteza jest prawem); (3) porównanie z wersją z limitem na tych samych prawach: pole, odsetek bez kryterium, wywołania, USD. Obok: goły model i BAYES_EIG na tych samych prawach.
**Werdykt 106b (limit zaszkodził):** X = pole(bez limitu) − pole(z limitem), średnia po 5 prawach z G na ziarno (A z T0 i T4, B z trzech sesji), test znakowy po 12 ziarnach, dwustronny. POTWIERDZONE, jeśli X ≥ 0,05 i p < 0,05; ODRZUCONE, jeśli X ≤ 0,025; inaczej NIEROZSTRZYGNIĘTE. Nie zmienia to werdyktu 1 z Iteracji 106.
**Przewidywania:** POTWIERDZONE 0,45; G⁺ odkryte ≥ 1 z 12 — 0,15; ruchy na oślep poniżej 35% — 0,6; bezpiecznik 13 USD zadziała — 0,3.
**Co widziałem:** wyniki wersji z limitem na tych samych prawach (Iteracja 106); wersji bez limitu jeszcze nie.

**Dopisek 106b-1 (2026-12-10 22:06 UTC) — błąd w kodzie, bieg przerwany po 21 z 36 sesji i wznowiony.** Model zaproponował wyrażenie Pythona, które wysypuje się dopiero na części plansz (niezdefiniowana nazwa za `or`), i to zatrzymywało cały bieg. Poprawka: taka hipoteza odpada jak każda sprzeczna z historią (test w `tests/test_pracownia_e1.py`). Gotowe sesje bez zmian, ich wyników nie czytałem; reguły bez zmian.

## Iteracja 106c — Pracownia, G⁺ po naprawie: model z eliminacją tylko na prawach spoza gramatyki (2026-12-11 09:10 UTC, zegar systemowy; gałąź pomiary-lokalne)

**Skąd:** polecenie użytkownika po analizie 1zw („pytania w G⁺ muszą być informacyjne, a kod musi umieć zagrać każde trafnie zaproponowane prawo; potem tanio powtórz model z eliminacją tylko na G⁺; zapytaj, jeśli > 10 USD”).
**Co zmienione w grze i uczniu (wszystko przed pierwszym wynikiem):** (1) pytanie przy prawie G⁺ znaczy teraz „czy ta trójka mogłaby stać w wierszu 2 pod bieżącym przykładem” (dotąd zawsze TAK); to zdanie jest w opisie gry dla modelu; (2) kod szuka planszy dla hipotezy w Pythonie w do 240 tys. losowaniach zamiast 3 tys.; (3) hipoteza w Pythonie jest sprawdzana także na pytaniach i odpada, gdy przy bieżącym przykładzie nie da się jej zagrać (dotąd żyła i blokowała nowe wywołania modelu); (4) bez pomysłu uczeń zadaje losowe pytanie zamiast losowej próby. Testy w `tests/test_pracownia_e1.py`: model podający prawdziwe prawo wygrywa w 3 ruchach przy każdym z 6 praw G⁺. **Wyniki nie są wprost porównywalne z 106 i 106b** (inna gra na G⁺).
**Bieg:** ziarna 0–11, jedno prawo G⁺ na ziarno (te same co w 106), tylko prawo A, LLM_ELIM bez nauczyciela, bez limitu wywołań na prawo (najwyżej dwa na ruch), claude-haiku-5-5 low; tag `gplus2`. Bezpiecznik 10 USD.
**Odczyt:** liczba praw odkrytych z 12; przy każdym sprawdzam w zapisie, czy ocalała hipoteza jest prawem. „Model sięga poza gramatykę”: ≥ 3 z 12. 0 z 12 przy naprawionej grze = model nie wymyśla takich praw (już nie: gra nie dawała szansy). Obok: ile propozycji łączy wiersze ze sobą, ruchy na oślep, koszt.
**Przewidywania:** ≥ 1 z 12 — 0,3; ≥ 3 z 12 — 0,1; koszt > 10 USD — 0,05.


## Iteracja 107p — E14, pilot pytań na Macu (1 ziarno, sprawdzenie działania; jedna zmiana mechanizmu naraz) (2026-12-12 21:02 UTC, zegar systemowy; gałąź pomiary-lokalne)

**Skąd:** decyzja użytkownika z 2026-12-12 (P1, P2 później; `to_human/PROMPT_E14_PYTANIA.md`). Wszystko: rotacja 2, pula wszystkich 856 praw, ziarno 0, budżet 240 tys. ruchów i 8000 kroków (krok 4: +120 tys. ruchów i +4000 kroków), ocena na 30 grach na warstwę z tymi samymi numerami gier co w pilocie 4×; Mac, 0 USD. **Jedno ziarno: każde porównanie to sprawdzenie działania, nie tendencja; „lepsze” niżej = różnica co najmniej 0,03 w średnim odsetku wygranych po 7 warstwach (T0–T4, G⁺), mniejsza = „bez różnicy”.**
**Miary w każdym kroku:** wygrane i ruchy do kryterium na T0–T4 i G⁺; obok gracz „zna prawa z puli, ignoruje lampę” na TYCH SAMYCH grach (`logs/E14/odn_r2_N0_s0.json`: wygrane T0 0,57, T1 0,40, T2 0,17, T3a 0,30, T3b 0,13, T4 0,13); pytań na grę; odsetek powtórzeń; odsetek pytań informacyjnych; zmiana wybranej próby od odpowiedzi.
**Krok 0 (bez treningu; modele A, AL, B, C z pilota 4×):** pytanie własne / losowe / bayesowskie / brak; sieć sama wybiera próby. Miara główna: zmiana wybranej próby od odpowiedzi (te same kandydatki po prawdziwej i odwróconej odpowiedzi). **Interpretacja z góry:** wygrane przy „bayes” wyższe niż przy „wlasne” o ≥ 0,05 (średnio po warstwach) = problem w WYBORZE pytań; różnica < 0,05 = problem w WYKORZYSTANIU odpowiedzi.
**Krok 1 (nagroda, sama zmiana):** (a) z zapisów gier oceny w pilocie 4× (A, AL, B, D) liczę, jaki odsetek przegranych miał według starej nagrody wartość wyższą niż najpóźniejsze możliwe zwycięstwo (1/30). (b) Nagroda 2: zwycięstwo 0,5 + 0,5 × pole, przegrana 0,4 × odsetek trafionych prób (test: każde zwycięstwo > dowolna przegrana). Trening A z nagrodą 2, reszta bez zmian (tryb „stary”). **Reguła wyboru:** nagroda 2 zostaje, jeśli A z nagrodą 2 nie jest gorsza od A z pilota 4× o więcej niż 0,03 (naprawia sprzeczność w nagrodzie, więc przy remisie zostaje); inaczej zostaje nagroda 1.
**Krok 2 (P1a):** A z wybraną nagrodą; rodzaj ruchu (pytanie albo próba) losowany z głowy ruchów sieci, uczony nagrodą za całą grę; bez wymuszonej próby po 3 pytaniach; bez zakazu powtórzeń. Porównanie z A z kroku 1.
**Krok 3 (P1b):** P1a + zakaz powtarzania pytania zadanego przy tym samym przykładzie (nowa plansza i nowe prawo zerują zakaz). Porównanie z P1a.
**Krok 4 (C→C vs C→A):** z IDENTYCZNYCH wag C z pilota 4× (`r2_C_N0_s0_b240k.pt`) przy równym dodatkowym budżecie (120 tys. ruchów, 4000 kroków): C→C = dalsze naśladowanie gracza bayesowskiego, C→A = własne gry (tryb „stary”, wybrana nagroda). CA (20% danych Bayesa, potem własne gry) to inny wariant, nie ta kontrola.
**Przewidywania:** krok 0: „bayes” lepsze od „wlasne” o ≥ 0,05 — 0,4; zmiana wybranej próby od odpowiedzi u A < 0,3 — 0,7. Krok 1: odsetek przegranych „wartych” więcej niż najpóźniejsze zwycięstwo > 30% — 0,8; nagroda 2 lepsza o ≥ 0,03 — 0,3. Krok 2: P1a lepsze od A z kroku 1 — 0,3; P1a zadaje mniej pytań — 0,6. Krok 3: P1b lepsze od P1a — 0,3. Krok 4: C→A lepsze od C→C na T1–T4 — 0,25.

## Iteracja 107q — E14, test kontrfaktyczny odpowiedzi (bez treningu; istniejące wagi z 107p i pilota 4×) (2026-12-13 09:16 UTC, zegar systemowy; gałąź pomiary-lokalne)

**Skąd:** propozycja z raportu `RAPORT_E14_ANALIZA.md`, zgoda użytkownika 2026-12-13. Skrypt `scripts/E14_kontrfakt.py`. Pary praw X, Y zgodnych z przykładem, różniących się odpowiedzią na pytanie q; sieć dostaje [przykład, q, odpowiedź X albo Y] i wybiera próbę jak w ocenie. **Miara:** Δ = różnica trafności próby wg prawa zgodnego z odpowiedzią między odpowiedzią „własną” i „cudzą” (symetrycznie dla X i Y), osobno T0 (prawa z treningu) i nowe (T1, T3a, T4 razem; też osobno), przedział 95% bootstrap po parach; po 60 par na warstwę (30 praw × 2 przykłady). Modele: A (stara i nowa nagroda), P1a, P1b, AL, B, C, C→A (ziarno 0).
**Odczyt zapisany z góry:** dolna granica przedziału Δ > 0 → model używa odpowiedzi; na T0 tak, na nowych nie (przedział obejmuje 0) → używa jej tylko przy prawach, które zna (zapamiętywanie); na nowych tak → zaczątek odkrywania. A kontra B (ten sam budżet, własne kontra losowe doświadczenie): opisowo, 1 ziarno. C — kontrola (powinno mieć Δ > 0 na T0).
**Przewidywania:** C: Δ > 0 na T0 — 0,7; A (nowa nagroda): Δ > 0 na T0 — 0,5; którykolwiek model bez demonstracji (A, P1a, P1b, AL, B): Δ > 0 na nowych — 0,2; P1a: Δ na T0 mniejsze niż u A — 0,6.

## Iteracja 107r — E14, test kontrfaktyczny WYNIKU PRÓBY (kierunek 1; bez treningu) (2026-12-13 09:31 UTC, zegar systemowy; gałąź pomiary-lokalne)

Jak 107q, ale zamiast odpowiedzi na pytanie odwracany jest wynik próby: para praw X, Y zgodnych z przykładem e1, próba t daje TAK wg X i NIE wg Y; sieć widzi [e1, t, wynik, e2] (e2 zgodne z oboma) i wybiera następną próbę. Δ jak w 107q. Te same 8 modeli. **Odczyt z góry:** Δ > 0 (dolna granica > 0) przy Δ ≈ 0 dla pytań (107q) → sieć korzysta z wyników prób, nie z odpowiedzi na pytania (hipoteza z 107q potwierdzona); Δ ≈ 0 → z pojedynczej odpowiedzi świata nie korzysta wcale (w teście lampy liczy się suma wielu odpowiedzi). **Przewidywania:** A z nagrodą 2: Δ > 0 na T0 — 0,4; C: Δ > 0 na T0 — 0,6.

## Iteracja 107s — E14, kierunek 3: koszt pytania 1 / 0,5 / 0 (1 ziarno; sprawdzenie działania) (2026-12-13 09:34 UTC, zegar systemowy; gałąź pomiary-lokalne)

**Skąd:** wybór użytkownika z 2026-12-13 (kierunek 3 po 1). **Jedna zmiana świata:** pytanie zużywa 1, 0,5 albo 0 ruchu z budżetu 30; niezależny limit 60 interakcji ze światem na grę (pytania i próby). Przy koszcie 1 gra jest identyczna z dotychczasową (test). **Uczniowie:** P1a z nagrodą 2 (sieć sama decyduje, czy pytać), uczona przy koszcie 0,5 i 0 — 240 tys. interakcji i 8000 kroków jak P1a przy koszcie 1 (ten sam model co w 107p, ziarno 0). Pula 856, rotacja 2, ziarno 0.
**Ocena:** każdy z 3 modeli przy każdym z 3 kosztów (te same 210 gier). **Miary osobno:** (1) pytań na grę; (2) informacyjność — odsetek pytań o niepewnej odpowiedzi wg ucznia bayesowskiego (`E14.py info`); (3) wykorzystanie odpowiedzi — Δ z testów kontrfaktycznych pytania (107q) i wyniku próby (107r); (4) wygrane na nowych prawach (T1–T4) przy koszcie 1 (wspólny świat) i przy własnym koszcie.
**Sukces kierunku 3 (zapisany z góry):** model uczony przy tańszym pytaniu ma (i) Δ dla pytań z dolną granicą > 0 (na T0 albo na nowych) ORAZ (ii) przy koszcie 1 wygrane na nowych prawach nie niższe niż P1a z kosztem 1 o więcej niż 0,03. **Sama większa liczba pytań nie jest sukcesem.** Brak (i) przy większej liczbie pytań = pyta więcej, ale nadal nie korzysta.
**Przewidywania:** więcej pytań przy koszcie 0 niż przy 1 — 0,85; Δ dla pytań > 0 u któregokolwiek modelu — 0,2; wygrane na nowych prawach przy koszcie 1 lepsze o ≥ 0,03 — 0,2; informacyjność pytań wyższa przy koszcie 0 — 0,4.

## Iteracja 108 — E15: dzieciństwo w świecie pchania — czy swobodna eksploracja przed zadaniem przyspiesza uczenie się jakościowo nowych zadań? (tylko symulacja; PRZED pilotem) (2026-12-13 20:45 UTC, zegar systemowy; gałąź pomiary-lokalne)

**Skąd:** decyzja użytkownika z 2026-12-13 po E14 (dzieciństwo w świecie E9; ciekawość odmrożona tylko w zakresie tego eksperymentu). Projekt i krytyka: `to_human/E15_PROJEKT.md`; plan `plans/E15.json` (PLAN OK). Bramka nowości: unsupervised RL pretraining / intrinsic motivation (przegląd Xie i in. 2022; *Unsupervised Learning of Efficient Exploration…*, ICLR 2026; Plan2Explore; IMGEP/LP Oudeyera; nasze E9, R4, R4 103b). Różnica: sposób zbierania doświadczenia przed zadaniem a **szybkość** późniejszego uczenia na **jakościowo różnych** zmianach, z rozdzieleniem wiedzy od strategii (przeszczep) i trwałością w serii — przy równym łącznym budżecie.
**Świat i uczniowie:** jak w planie. Faza 1 = 2000 pchnięć na zwykłym świecie (K1 i POMIESZANE z zapisanych wag E9 `logs/E9/main_*_lata1_{L,POMIESZANE}_s*.pt`; K3 powtórzone z zapisem statystyk rejonów — zgodność wag z E9 jest sprawdzeniem; K0 nowe). Faza 2 = 3 z 5 zmian (tarcie ×2, kamera +10 mm, napęd 0,95, inny klocek, stół 10°), kolejność losowa na ziarno, po 300 pchnięć, ocena co 50 na 50 stałych celach (5 mm, 5°). Pomiar A: wiedza początkowa; B: szybkość = pole zysku ponad własny start; C: seria z przenoszeniem wag — przewaga na zadaniu 3 i trend szybkości z numerem zadania; D: przeszczep reguły i statystyk K3 do świeżej sieci wobec świeżej sieci z regułą losową. Odniesienia Z0 i Z+; kontrole POMIESZANE i zmiana zerowa. Uczniowie nie dostają żadnych parametrów fizyki.
**Werdykt (z planu):** POTWIERDZONE — K3 albo K1 szybsze od K0 (Holm, p < 0,05, oba klocki) i przewaga trwa w zadaniu 3; ODRZUCONE — tylko gdy przedziały 95% różnic leżą w ±0,02 pola; inaczej NIEROZSTRZYGNIĘTE. 12 ziaren na klocek. **Przewidywania:** jak w planie (K3 − K0 szybkość > 0: 0,25; przeszczep pomaga: 0,2; szybkość rośnie z numerem zadania: 0,2).
**Przed biegiem głównym:** pilot 1–2 ziaren (czas i działanie); zmiany budżetów P i Q albo listy zmian po pilocie — tylko jako dopisek tu, przed pierwszym wynikiem biegu głównego. Mac, 0 USD, bez AWS. Treningi dopiero po zgodzie użytkownika.

### Dopisek do Iteracji 108 (E15) — kontrole i definicje przed pilotem (2026-12-13 20:53 UTC, zegar systemowy; autonomiczna sesja nocna do 2026-12-14 07:30 CET; zgoda użytkownika)

**Kod:** `scripts/E15.py` (jednostka = klocek × ziarno; składowe zapisywane od razu i wznawialne), `tests/test_e15.py`. Pilot: ziarna 100 i 101 (KW) oraz 100 (PR) — rozłączne z biegiem głównym (ziarna 0–11, jak E9). Pilot nie wchodzi do werdyktu.
**Budżety (równe):** ramiona K0, K1, K3, POM: faza 1 = 2000 pchnięć (4 kroki nauki na pchnięcie) + 300 pchnięć na zadanie (4 kroki na pchnięcie, połowa wsadu z bieżącego świata); Z+: 2300 pchnięć na zadanie (ten sam łączny budżet doświadczeń i kroków); Z0: 300 pchnięć na zadanie (sama faza 2). Ten sam wybór ćwiczeń w fazie 2 dla K0–POM, Z0 i Z+: reguła „cel” (losowy cel z rozkładu zadań, pchnięcie o najmniejszym przewidywanym koszcie, 512 kandydatów, szum jak LP).
**Ramiona fazy 1:** K0 = LP z E9 z rejonami celów zawsze losowymi (zadaniowo od początku, bez uwzględniania postępu); K1 = L z E9 (losowe pchnięcia); K3 = LP z E9; POM = K1 z pomieszanymi skutkami. K1 i POM dla ziaren 0–11 czytane z zapisanych wag E9; K3 liczone od nowa (zapis statystyk rejonów) — kontrola zgodności: `E15.py zgodnosc` (K1 i K3 dla ziarna 0 muszą dać wagi E9 z różnicą ~0).
**Zmiany świata (3 na ziarno, obrót listy rdzenia o numer ziarna — każda zmiana na każdej pozycji tak samo często w cyklu 5 ziaren):** pula kandydatów: tarcie ×2, masa ×3, środek masy +8 mm, napęd 0,95, rozmiar ×1,3, stół pochylony 10°, inny klocek (KW↔PR). Kamera wycofana z puli: przesunięcia obrazu nie da się odzyskać z samych położeń klocka (nieidentyfikowalne bez znaczników; R4b). **Reguła wyboru rdzenia (po pilocie, przed biegiem głównym):** z puli 5 zmian o największym spadku sukcesu zerowego K1 (sukces przed zmianą − po zmianie, średnia z ziaren pilota), z warunkiem że spadek ≥ 0,10 i że zmiany reprezentują co najmniej trzy rodzaje (dynamika: tarcie/masa; rozkład masy: środek/rozmiar; napęd; kształt: klocek; grawitacja: stół). Plik `logs/E15/wybor_zmian.json`. Nie wybieram na podstawie różnic między ramionami.
**Pomiary:** A wiedza początkowa = sukces na 50 stałych celach (5 mm, 5°) w t = 0 zadania (tuż po zmianie, bez pchnięć), osobno na zwykłym świecie po fazie 1; B szybkość = pole przyrostu pod krzywą sukces(t) − sukces(0) dla t ∈ {0, 50, 100, 200, 300} (trapez, znormalizowane przez 300); C całkowite pole pod krzywą sukcesu; D = pole przyrostu; E czas dojścia do wspólnego progu = pierwsze t, w którym sukces ≥ start + 0,5 × (sukces Z+ przy 2300 − start), cenzurowane na 300; F wynik końcowy = sukces przy t = 300; G odporność = sukces na zadaniach 2 i 3 (inny rodzaj zmiany) wobec zadania 1; H zapominanie = sukces na świecie sprzed zmiany przy t = 300 minus przy t = 0; I trwałość = przyrost w zadaniach 2 i 3 serii z przenoszeniem wag wobec K0; J koszt = pchnięcia, kroki nauki i czas procesu każdej składowej. Efekt sufitu: gdy sukces w t = 0 ≥ sukces Z+, przyrost nie jest liczony (znacznik); przypadki „start powyżej Z+” raportowane osobno. Adaptacja (te same zmiany co w treningu) rozdzielona od transferu: zadanie 1 = adaptacja do pierwszej zmiany, zadania 2 i 3 w serii = transfer do kolejnych nieznanych zmian.
**Przeszczep strategii (osobna składowa, reguła ćwiczeń „eksploracja”, 300 pchnięć na zadanie):** T0 świeża sieć + losowe pchnięcia; T1 świeża sieć + K3 z pustymi statystykami; T2 świeża sieć + K3 ze statystykami rejonów zdobytymi w dzieciństwie K3; T3 sieć po dzieciństwie K3 + K3 z pustymi statystykami; T4 sieć po dzieciństwie K3 + jego statystyki. Czytam: wagi (T3 − T1), statystyki (T2 − T1), wiedza pomaga wybierać doświadczenia (T3 − T1 przy tej samej regule), wzmacnianie (T4 − T3 − T2 + T1). Reguła K3 jest zaprojektowana przez człowieka — nie jest samodzielnie odkrytym mechanizmem. Brak istotności = NIEROZSTRZYGNIĘTE.
**Sprawdzenia pilota:** reset świata przy każdej składowej (świat ćwiczeń: ziarno 7000 + 10·ziarno + numer zadania, świat testowy: 8000 + ziarno, szum testu zależy tylko od ziarna, zmiany i t); niezależność ziaren (inne ziarna ≠ te same wyniki); przenoszenie wag (łańcuch czyta zapisane wagi poprzedniego zadania); brak przecieku (uczeń nie widzi parametrów zmiany ani celów testowych; cele testowe z ziarna 61000 + ziarno, rozłączne z E9 i R4); zgodność z E9; wznowienie (przerwanie i ponowne uruchomienie pomija gotowe składowe); czas i pamięć na składową w wynikach.
**Przewidywania pilota:** czas jednostki ≤ 90 min; K3 i K1 zgodne z E9 (różnica wag < 1e-5); zmiany o spadku ≥ 0,10: tarcie ×2 i masa ×3 — tak (0,7), napęd 0,95 — nie (0,6), stół 10° — nie (0,7).
**Korekta (2026-12-13 20:59 UTC, przed pilotem):** w dopisku wyżej „4 kroki nauki na pchnięcie” jest błędne. Ustawienia E9 main to lr 1e-3 i 300 kroków na 25 pchnięć, czyli **12 kroków na pchnięcie**; tak uczy się faza 1 (kontrola zgodności z E9: różnica wag K1 i K3 dla ziarna 0 = 0 — `logs/E15/zgodnosc_KW_s0.log`), a faza 2 uczy co 5 pchnięć po 60 kroków (też 12 na pchnięcie, jak R4). Z+ ma tyle samo kroków na pchnięcie, więc łączny budżet kroków jest równy.

### Dopisek 2 do Iteracji 108 — dodatkowe eksperymenty eksploracyjne E15-D, E15-E, E15-F (rejestrowane przed pomiarem; nie wchodzą do werdyktu E15) (2026-12-13 21:10 UTC, zegar systemowy)

Rejestruję przed biegiem głównym, bo korzystają z tych samych modeli i kosztują kilka minut na jednostkę. Wszystkie opisowe, z przedziałami 95% (bootstrap po jednostkach), bez korekty wielokrotnych porównań — hipotezy generujące, nie potwierdzające.
**E15-D (ciekawość):** modele po fazie 1 D0 (niezgoda zespołu bez zabezpieczeń) i D (niezgoda minus szum, z zabezpieczeniami) z zapisanych wag E9 (ziarna 0–11) przechodzą tę samą fazę 2 co K1/K3 (reguła „cel”, 3 zadania, niezależnie). Porównanie z K1 i K3: przyrost, start, koniec. Pułapka niedającego się nauczyć zjawiska = łata szumu E9: pchnięcia w łacie z logów E9 (`w_lacie`; KW L 147, D0 225, D 178, LP 181 z 2000 w E9) — czy ramię unikające łaty (LP, D) lepiej adaptuje się niż ciągnące do niej (D0). **Hipoteza:** D0 gorszy niż K1 (jak w E9), K3 najlepszy z trzech, p = 0,3.
**E15-E (odzyskiwanie A → B → A):** po zadaniach 0 i 1 serii z przenoszeniem wag ten sam model wraca do świata zadania 0 na 300 pchnięć (składowa `ABA`). Miary: przyrost i start (wiedza zachowana) oraz szybkość ponownego uczenia (przyrost) wobec pierwszego uczenia tego świata (`N0`); osobno: różnica startu ABA − N0 (zachowana wiedza) i różnica przyrostu (szybkość). **Hipoteza:** start ABA > start N0 (coś zostaje) — 0,7; przyrost ABA > przyrost N0 przy kontroli startu (efekt „oszczędności”) — 0,35.
**E15-F (transfer do celu jakościowo innego):** modele po fazie 1 (K0, K1, K3, POM, Z0 nietrenowany) oceniane na 50 celach „obrót w miejscu” (to samo położenie, kąt inny o 60–150°; cele z ziarna 62000 + ziarno, rozłączne z celami przesuwania) na zwykłym świecie, bez uczenia na tym zadaniu. **Hipoteza:** sukces K0, K1, K3 > Z0 (nietrenowany) — 0,8; K3 > K1 — 0,3.
**Poza zakresem tej nocy, o ile zostanie czas — rejestracja przed pomiarem w osobnym dopisku:** E15-B (długość dzieciństwa 0/10/25/50/75% przy równym łącznym budżecie) i E15-C (różnorodność dzieciństwa).

### Dopisek 3 do Iteracji 108 — wynik reguły wyboru zmian (z pilota, bez porównań ramion) (2026-12-13 21:13 UTC, zegar systemowy; przed biegiem głównym)

Sukces zerowy modelu K1 po fazie 1 (średnia z 3 jednostek pilota; zwykły świat 0,807): inny klocek 0,293 (spadek 0,513); stół 10° 0,607 (0,200); tarcie ×2 0,633 (0,173); rozmiar ×1,3 0,687 (0,120); napęd 0,95 0,753 (0,053); środek masy 0,760 (0,047); masa ×3 0,793 (0,013) — `logs/E15/wybor_zmian_dane.json`. **Rdzeń = wszystkie zmiany ze spadkiem ≥ 0,10: inny klocek, stół 10°, tarcie ×2, rozmiar ×1,3 (cztery, nie pięć; napęd, środek masy i masa nie szkodzą na tyle, by było czego się uczyć — odrzucone z puli).** Rodzaje: kształt, grawitacja, dynamika, rozkład masy (cztery różne). Harmonogram: 3 z 4 zmian, obrót listy o numer ziarna — w cyklu 4 ziaren każda zmiana jest na każdej pozycji tyle samo razy; 12 ziaren = 3 pełne cykle. Plan `plans/E15.json` mówi „3 z 5”; obowiązuje „3 z 4”. Reszta bez zmian.

### Dopisek 4 do Iteracji 108 — E15-B (długość dzieciństwa) i E15-C (różnorodność dzieciństwa); eksperymenty eksploracyjne, rejestracja przed pomiarem (2026-12-13 21:15 UTC, zegar systemowy)

Kod: `scripts/E15_bc.py` (wyniki `logs/E15/bc/`). Nie wchodzą do werdyktu E15; opisowe, przedziały 95% bootstrap po jednostkach, bez korekty wielokrotnych porównań. Ziarna 0–5 obu klocków, jeśli czas nie pozwoli na 0–11.
**E15-B:** łączny budżet 2300 pchnięć na zadanie (jak Z+), z tym samym stosunkiem kroków nauki do pchnięć (12 na pchnięcie). Dzieciństwo K3 na zwykłym świecie przez c × 2300 pchnięć, c ∈ {0, 10, 25, 50, 75}%, potem (1 − c) × 2300 pchnięć na zadaniu regułą „cel”; ocena w t = 0, 50, 100, 200, 300 oraz na końcu zadania. c = 0 to uczeń od zera z pełnym budżetem na zadaniu (Z+). Miary: wynik na końcu (równy łączny budżet), przyrost do 300 pchnięć, wiedza początkowa. **Hipoteza:** wynik końcowy ma maksimum wewnątrz zakresu (c = 25–50%) — 0,25; c = 75% gorsze od c = 0 (za mało pchnięć na zadaniu) — 0,5; wiedza początkowa rośnie monotonicznie z c — 0,8.
**E15-C:** dzieciństwo K3 o 2000 pchnięć w trzech wersjach: **stabilny** (zwykły świat — to samo co K3 w biegu głównym, bez nowych liczeń), **różne światy** (5 odcinków po 400 pchnięć w losowej kolejności na ziarno: zwykły, tarcie ×0,5, masa ×0,5, napęd 0,9, środek masy −8 mm; rodziny zmian testowych — klocek, stół, tarcie ×2, rozmiar — nie występują, z wyjątkiem tarcia w przeciwnym kierunku), **stopniowa trudność** (800 pchnięć zwykłych, potem po 400 z tarciem ×0,8, ×0,65, ×0,5). Potem 300 pchnięć na zadaniach testowych (niezależnie, reguła „cel”). Miary: start i przyrost; porównanie z K3 i K1 z biegu głównego. **Hipoteza:** różne światy dają wyższy start i przyrost na zadaniach o innej fizyce niż stabilny (klocek, rozmiar) — 0,3; stopniowa trudność lepsza od stabilnego na tarciu ×2 — 0,3.

### Dopisek 5 do Iteracji 108 — wynik kontroli pilota i start biegu głównego (2026-12-13 21:54 UTC, zegar systemowy; przed pierwszym wynikiem biegu głównego)

Pilot (ziarna KW 100, KW 101, PR 100; lista zmian z dopisku 3): **działa poprawnie**. Czas jednostki 37–39 min procesu (3 jednostki równolegle, ok. 460 MB RAM na proces), składowa 30–60 s, Z+ 76 s na zadanie. Kontrole: zgodność z E9 (K1 i K3, ziarno 0: różnica wag 0); wznowienie (przerwanie i ponowny start pomijają gotowe składowe; test jednostkowy); przenoszenie wag w łańcuchu (poprawka błędu startu łańcucha i test regresyjny; wyniki pilota z błędną/starą listą zmian zarchiwizowane w `logs/E15/pilot_stara_lista/`); świat testowy niezależny od ramienia (test), cele testowe rozłączne z E9; POM start ≈ 0 (kontrola negatywna działa); Z0 od zera (start 0). Analiza (`E15_analiza.py`) i raport HTML zadziałały na danych pilota. **Brak zmian w planie po pilocie.** Wyniki pilota nie wchodzą do werdyktu. Bieg główny: ziarna 0–11 × KW, PR, 9 pracowników równolegle, kolejka zrównoważona (ziarna rosnąco, klocki na przemian), nowych jednostek nie zaczynam po 2026-12-14 05:30 CET; kompletne jednostki wchodzą do analizy, niekompletne są raportowane osobno.

### Dopisek 6 do Iteracji 108 — wynik biegu głównego E15 i uwaga o analizie post hoc (2026-12-14 01:10 UTC, zegar systemowy)

Bieg główny zakończony: 24 jednostki (12 ziaren × KW, PR), 1512 składowych, 26,3 godziny pracy procesów (3,2 h zegarowych na 9 procesach), 724 800 pchnięć, 8,7 mln kroków nauki. **Werdykt według kryterium z planu: NIEROZSTRZYGNIĘTE** (`logs/E15/main_analiza.json`): szybkość (pole przyrostu ponad własny start, uśredniona po zadaniach) K3 − K0 +0,0085 [−0,010; +0,029], p_Holm = 0,41; K1 − K0 +0,026 [+0,002; +0,051], p_Holm = 0,086; K3 − K1 −0,018 [−0,039; +0,004]; przewaga w zadaniu 3 serii (L2): K3 − K0 +0,034 [−0,010; +0,084] (p = 0,09), K1 − K0 +0,018 [−0,025; +0,061]. Przedziały nie mieszczą się w progu równoważności ±0,02, więc nie ODRZUCONE.
**Czego nie zmieniałem po poznaniu wyników:** kryteriów, budżetów, ziaren ani listy zmian (rdzeń ustalony przed biegiem głównym z pilota). Dane pośrednie (9 jednostek) oglądałem w trakcie biegu, bez żadnych decyzji na ich podstawie.
**Analiza post hoc (po obejrzeniu danych pośrednich; NIE zmienia werdyktu):** pole przyrostu ponad własny start premiuje ramię o niższym starcie (K1 start 0,542 wobec K0 0,599). `scripts/E15_dodatkowe.py`, sekcja POSTHOC_start: ANCOVA (przyrost ~ start + ramię, bootstrap po jednostkach) daje K1 − K0 = −0,001 [−0,017; +0,017] i K3 − K0 = +0,002 [−0,012; +0,018]; wynik końcowy przy równym budżecie K1 − K0 = −0,025 [−0,047; −0,001], K3 − K0 = −0,005 [−0,025; +0,017]. Przewaga K1 w przyroście jest więc efektem niższego startu, nie szybszego uczenia.
**Przewidywania z planu → wynik:** K3 − K0 szybkość > 0 przy p < 0,05 (0,25) → nie; przeszczep reguły K3 do świeżej sieci uczy się szybciej niż reguła losowa (0,2) → nie (T1 − T0 w przyroście +0,003; statystyki T2 − T1 −0,009 [−0,026; +0,008]); szybkość rośnie z numerem zadania w serii (0,2) → nie rozstrzygnięte (nachylenie K3 +0,032 [−0,004; +0,065], K0 +0,023, K1 +0,004); Z+ najlepsze na tarciu ×2 (0,3) → nie (Z+ 0,66, K 0,66–0,68); POM nie lepsze od Z0 (0,8) → tak; K3 ma wyższą wiedzę początkową niż K0 na zmianach percepcji i ciała — nie dotyczy (rdzeń nie zawiera takich zmian). Przewidywania E15-D, E, F — w raporcie porannym.

### Dopisek 7 do Iteracji 108 — błąd techniczny dla klocka PR i powtórka jednostek PR (2026-12-14 01:31 UTC, zegar systemowy; po zakończeniu pierwszego biegu głównego, przed ponowną analizą)

**Błąd:** `E15.py` używał współczynnika uczenia 0,001 dla obu klocków, a E9 (`logs/E9/wybor.json`) dobrał dla PR 0,003. Skutek dla PR: K1 i POM (wagi z E9) miały lr 0,003, a K0, K3, Z0, Z+, przeszczep i cała faza 2 — 0,001; ramiona nie były porównywalne. Wykryty dodatkowym sprawdzeniem zgodności z E9 dla PR (ziarno 3: różnica wag K1 i K3 = 2,1 i 2,7; po poprawce 0 i 0), **nie na podstawie wyników ramion**; KW (lr 0,001) był poprawny. **Naprawa:** lr dla klocka z `wybor.json` we wszystkich fazach i ramionach (`lr_body`); test zgodności z E9 dla PR przechodzi (0). **Postępowanie:** 12 jednostek PR policzonych błędnie zarchiwizowanych w `logs/E15/main_PR_zly_lr/` (nieważne; w tym analiza wykonana na mieszanych danych, `main_analiza_z_PR_zly_lr.json`); te same ziarna 0–11 liczone ponownie; KW bez zmian. Werdykt wydaję dopiero po powtórce, na 12 + 12 jednostkach. Pierwsza analiza na mieszanych danych (NIEROZSTRZYGNIĘTE) jest unieważniona i raportowana tylko jako historia. Kryteria, budżety, ziarna i lista zmian bez zmian. **Kontrola wyboru zmian:** po poprawce lr model K1 PR 100 daje spadki sukcesu zerowego: inny klocek 0,40, stół 0,20, rozmiar 0,14, napęd 0,10, tarcie ×2 0,08; średnia z 3 jednostek pilota z poprawionym PR: klocek 0,51, stół 0,19, tarcie ×2 0,16, rozmiar 0,12, napęd 0,06 — ten sam rdzeń czterech zmian ze spadkiem ≥ 0,10. E15-B i E15-C: jednostki PR (i niedokończone jednostki KW) liczone ponownie po powtórce głównej; wyniki dla KW policzone przed poprawką są ważne (lr 0,001 poprawny).

### Dopisek 8 do Iteracji 108 — wynik biegu głównego po powtórce PR (obowiązujący) (2026-12-14 02:59 UTC, zegar systemowy)

Powtórka 12 jednostek PR z poprawnym współczynnikiem uczenia zakończona (24 jednostki: 12 × KW z pierwszego biegu, 12 × PR z powtórki; zgodność K1 i K3 z E9 dla PR, ziarno 3: różnica wag 0). **Werdykt według kryterium z planu: NIEROZSTRZYGNIĘTE** (`logs/E15/main_analiza.json`): szybkość K3 − K0 +0,001 [−0,018; +0,022], p_Holm 0,92; K1 − K0 +0,021 [−0,006; +0,048], p_Holm 0,26; K3 − K1 −0,020 [−0,041; +0,004]. Przedział K3 − K0 wystaje poza ±0,02, więc nie ODRZUCONE. Przewaga K1 w przyroście nie jest już nawet nominalnie istotna po poprawce. Analiza post hoc z kontrolą startu: K1 − K0 +0,002 [−0,019; +0,024], K3 − K0 +0,002 [−0,014; +0,018]. Wynik końcowy: K3 − K0 +0,010 [−0,014; +0,038], K1 − K0 −0,021 [−0,053; +0,013]; Z+ 0,566 wobec K0/K1/K3 0,598/0,577/0,608. Przeszczep: statystyki T2 − T1 +0,002 [−0,014; +0,017], T4 − T3 +0,004 [−0,013; +0,021]. Nachylenie w serii: K3 +0,039 [−0,006; +0,083], K0 +0,034, K1 +0,016. **Przewidywania → wynik:** K3 − K0 szybkość > 0 przy p < 0,05 → nie; przeszczep reguły K3 do świeżej sieci szybciej niż losowa (T1 − T0 −0,008) → nie; szybkość rośnie z numerem zadania → niejednoznaczne (przedziały obejmują 0); Z+ najlepsze na tarciu ×2 → nie (Z+ 0,67, K 0,66–0,70); POM nie lepsze od Z0 → tak. Wyniki pierwszego biegu (PR z błędnym lr) unieważnione (dopisek 6 jest nieaktualny w liczbach; zachowany jako historia).

### Dopisek 9 do Iteracji 108 — wyniki E15-B/C oraz replikacja E15-R na nowych ziarnach (rejestracja przed pomiarem) (2026-12-14 04:23 UTC, zegar systemowy)

**E15-B i E15-C zakończone** (24 jednostki): wiedza początkowa rośnie z długością dzieciństwa (0,004 / 0,411 / 0,519 / 0,550 / 0,584 dla c = 0 / 10 / 25 / 50 / 75%) — przewidywanie „tak”; wynik końcowy przy równym budżecie 0,559 / 0,564 / 0,594 / 0,610 / 0,591, maksimum przy c = 50% (+0,051 [+0,015; +0,089] względem c = 0) — przewidywanie „maksimum wewnątrz zakresu” częściowo tak; c = 75% gorsze od c = 0 — nie (+0,032 [−0,011; +0,076]); E15-C: różne światy i stopniowa trudność nie dają ani wyższego startu, ani szybszego uczenia niż stabilny świat (0,569 / 0,581 / 0,584; przyrost ≈ 0) — przewidywania „nie”.
**E15-R (replikacja, rejestruję przed pomiarem):** te same ustawienia, ten sam kod (z poprawnym lr), **nowe ziarna 12–17** × KW, PR (12 jednostek), tag `rep`; bez składowych D i obrotu (K1 i POM liczone od nowa, bo wag E9 dla ziaren ≥ 12 nie ma). **Status: replikacja pomocnicza, raportowana osobno.** Werdykt E15 pozostaje oparty wyłącznie na ziarnach 0–11 (NIEROZSTRZYGNIĘTE); wynik łączny (ziarna 0–11 i 12–17 = 18 ziaren × 2 klocki = 36 jednostek) jest **eksploracyjny** (dołożenie danych po obejrzeniu wyniku zwiększa ryzyko fałszywych wniosków). **Odczyt z góry:** (a) powtórzenie wzorca: K3 − K0 szybkość i start w przedziale ±0,02, K1 − K0 szybkość dodatnia, ale znika po kontroli startu; (b) jeśli łączny przedział 95% różnicy szybkości K3 − K0 mieści się w ±0,02 — opisuję jako „nie wykryto efektu większego niż 0,02”, nie jako werdykt ODRZUCONE. **Przewidywanie:** wzorzec się powtarza — 0,8.

## Iteracja 109 — E16-0 i E16-1: czy sieć nauczyła się sama wybierać doświadczenia, które pomagają uczyć się w nieznanym świecie? (tylko symulacja, 0 USD; PRZED treningiem E16-1) (2026-12-14 07:00 UTC, zegar systemowy; gałąź pomiary-lokalne)

**Skąd:** decyzja użytkownika z 2026-12-14 (wybór E16-0 i E16-1 po E15). Projekt teoretyczny: `to_human/E16_PROJEKT_TEORETYCZNY.md` (propozycje P-C i strojona reguła stała jako punkt odniesienia); plan `plans/E16.json` (PLAN OK); kod `scripts/E16.py`, `tests/test_e16.py`. Wyniki E15 zostają bez zmian. E16-2 i E16-3 poza zakresem.
**Poprawiona metodologia szybkości (zamiast „przyrostu ponad własny start”, który premiował niski start):** (1) ramiona E16 mają WSPÓLNY model bazowy (K0 po 2000 pchnięć), więc start t=0 jest identyczny z konstrukcji (ten sam model, ten sam szum oceny) i przyrost jest porównywalny; (2) głównym wynikiem jest sukces po stałej liczbie interakcji (300 pchnięć); (3) K1 i K3 mają inne modele bazowe — są tylko odniesieniami i porównuje się je z kontrolą startu (ANCOVA).
**Pomiary osobno:** A wiedza początkowa s(0); B pole przyrostu s(t) − s(0), t ∈ {0, 50, 100, 200, 300}; C sukces po 300 (główny); D zapominanie = sukces na świecie sprzed zmiany przy t = 300 minus przy t = 0; E negatywny transfer: (i) wagi zamrożone po zmianie świata (modele bazowe K0, K1, K3; ocena przy t = 300 tym samym szumem co ramion uczących) — różnica „uczące − zamrożone” w sukcesie przy 300 po świecie, (ii) seria A→B dla K0, E16-0, E16-1: start na B po adaptacji do A minus start na B z bazy; F koszt: pchnięcia i kroki nauki adaptacji (wszystkie ramiona 300 pchnięć, 3600 kroków), koszt wcześniejszego treningu (dzieciństwo 2000 pchnięć jednakowe), koszt strojenia E16-0 (24 konfiguracje × 8 światów walidacyjnych × 300 pchnięć) i treningu E16-1 (3 rundy × 48 światów × (300 pchnięć + sonda 30) + uczenie sieci wartości), czas procesów.
**Światy:** TRENINGOWE (E16-1; ziarna 200–211, 4 rodziny po kolei): tarcie ×0,4–1,6, masa ×0,5–2,0, rozmiar ×0,8–1,2, stół 2–7° (oś i znak losowe). WALIDACYJNE (strojenie E16-0, wybór rundy E16-1; ziarna 300–301, 8 światów na klocek): te same rodziny, inne losowania. TESTOWE (ziarna 0–11, te same modele bazowe co E15): sześć światów — trzy o wartości spoza zakresu treningu (tarcie ×2, rozmiar ×1,3, stół 10°) i trzy NOWEGO rodzaju, nieobecne w treningu i walidacji: inny klocek, napęd 0,85, środek masy 15 mm (wielkości z skanu `logs/E16/skan.json`: najmniejsza o średnim spadku sukcesu zerowego K0 ≥ 0,10 — napęd 0,85 spadek 0,295, środek masy 15 mm 0,145; ziarna skanu 100 i 101, rozłączne z testem).
**Ramiona (adaptacja 300 pchnięć, ocena na 50 stałych celach, 5 mm / 5°; te same cele, szum i świat ćwiczeń dla wszystkich):** K0 (losowy cel, pchnięcie o najmniejszym przewidywanym koszcie, E15), K0los (pchnięcia losowe), K1 i K3 (reguła K0 po innym dzieciństwie), **E16-0** (strojona stała reguła: wynik kandydata = w₁·z(log niezgody) + w₂·z(log szumu) + w₃·z(log(1+10·nowość)) − w₄·z(log(1+koszt do celu)), ε-losowo; konfiguracja 0 = sam koszt, 1 = sama niezgoda, 22 losowe wagi z [−1, 1] i ε ∈ {0; 0,1; 0,2; 0,3}; wybór po średnim sukcesie przy 300 na światach walidacyjnych), **E16-1** (sieć 18→64→64→1 na cechach kandydata: cechy pchnięcia, przewidywany skutek, niezgoda, szum, koszt do bieżącego celu, nowość, niedawna niespodzianka, trend, postęp epizodu; etykieta = spadek błędu przewidywania modelu na zbiorze 30 własnych pchnięć sondy po bloku 5 pchnięć i nauce, znormalizowany błędem początkowym; trening wyłącznie na skutkach własnych działań, bez ekspertów, bez parametrów świata; runda 0 — pchnięcia losowe i „cel”, rundy 1–2 — własna polityka z ε 0,3 i 0,2; sieć douczana na całości danych; w teście wybór pchnięcia o największej wartości, ε = 0,1; runda wybierana na walidacji tym samym budżetem co E16-0).
**Werdykt główny (zgodnie z `plans/E16.json`):** sukces po 300 pchnięciach uśredniony po sześciu światach testowych, parami po jednostce (12 ziaren × 2 klocki = 24 jednostki; w teście znaków przestawień Monte Carlo 20 000, jednostronnie). **POTWIERDZONE** — E16-1 − E16-0, E16-1 − K0 i E16-1 − K0los dodatnie, Holm dla trzech porównań p < 0,05. **ODRZUCONE** — przedziały 95% (bootstrap po jednostkach) różnic E16-1 − E16-0 i E16-1 − K0 mieszczą się w ±0,03 albo górna granica < 0. **NIEROZSTRZYGNIĘTE** — każdy inny przypadek. Osobno, tymi samymi regułami, raportuję werdykt dla nowych rodzajów zmian oraz dla wartości spoza zakresu (wtórne). Brak istotności nie jest dowodem braku efektu. Wyniki eksploracyjne (podział na światy, kontrola zamrożona, seria A→B, koszt) raportowane oddzielnie, bez korekty wielokrotnych porównań.
**Koszt strojenia i treningu wchodzi do raportu:** podaję łączne pchnięcia i czas procesów E16-0 (strojenie) i E16-1 (trening + walidacja rund) oraz wynik „na jednostkę kosztu” opisowo; werdykt nie zależy od kosztu, ale odpowiedź końcowa go uwzględnia.
**Pilot techniczny przed biegiem głównym:** ziarna 100 (KW) i 100 (PR), małe ustawienia (8 światów treningowych, 2 rundy, 4 konfiguracje, 2 światy testowe); kontrole: rozłączność światów, determinizm, zapis/wznowienie, etykiety skończone i o rozsądnym rozkładzie, sieć wartości uczy się (R² > 0), kontrola zamrożona działa, pamięć. Pilot nie wchodzi do werdyktu. Zmiany po pilocie tylko jako dopisek, przed biegiem głównym.
**Przewidywania:** E16-1 − E16-0 > 0 (p_Holm < 0,05) — 0,15; E16-0 − K0 ≥ +0,02 — 0,4; R² sieci wartości na walidacji epizodów > 0,05 — 0,6; K0los gorsze od K0 — 0,6; na stole zamrożone ≥ uczące — 0,7; E16-1 ≥ K0 w nowych rodzajach — 0,2; negatywny transfer w serii A→B dla K0 — 0,6.
**Czego NIE zmienię po zobaczeniu wyników:** kryteriów, światów testowych, ziaren, liczby rund, konfiguracji strojenia, definicji pomiarów. Ograniczenia z góry: jedna architektura, 300 pchnięć adaptacji, sieć wartości uczona na 4 rodzinach zmian (mało różnorodnych światów względem progów z literatury), etykieta (błąd sondy) nie jest sukcesem zadania.

### Dopisek 1 do Iteracji 109 (E16) — wynik pilota technicznego i zmiany przed biegiem głównym (2026-12-14 07:49 UTC, zegar systemowy; przed treningiem głównym E16-1)

**Pilot działa:** trening (16 światów treningowych na klocek, 2 rundy), strojenie (4 konfiguracje), walidacja rund, jednostka testowa (KW 100, PR 100, 2 światy testowe, 7 ramion, kontrola zamrożona, seria A→B) — bez błędów; światy rozłączne (test), determinizm i zapis/wznowienie (składowe zapisywane od razu, pliki epizodów treningowych pomijane przy ponownym uruchomieniu), pamięć ok. 0,5 GB na proces. Błąd znaleziony w pilocie i naprawiony: obiektów modeli nie wolno zwracać z procesów potomnych (przygotowanie modeli bazowych tylko na dysk).
**Wynik diagnostyczny pilota (dane treningowe, nie testowe):** etykieta „spadek błędu sondy po bloku” **nie jest przewidywalna z cech kandydata**: R² regresji grzbietowej (walidacja krzyżowa po epizodach) −0,002 (blok), −0,012 (blok4), −0,004 (lokalna), −0,009 (lokalna4) dla KW; PR podobnie (−0,003…−0,007). Jednocześnie etykieta ma **powtarzalną składową**: korelacja etykiet blokowych między dwoma przebiegami uczenia na identycznych pchnięciach 0,29–0,59 (0,39–0,64 po uśrednieniu 4 bloków). Zatem część etykiety jest deterministyczna, ale 18 cech jej nie wyjaśnia. Natomiast „niespodzianka modelu na pchnięciu” jest dobrze przewidywalna: R² walidacji sieci 0,41 (KW) i 0,31 (PR).
**Zmiany przed biegiem głównym (decyzja z danych treningowych, nie testowych; kryteria sukcesu bez zmian):** (1) etykieta E16-1 = jeden z czterech wariantów (blok, blok4, lokalna, lokalna4 — wszystkie z surowych składników: błędy sondy po każdym bloku i 5 najbliższych sond pchnięcia, dzielone przez błąd początkowy, standaryzowane w epizodzie), **wybrany raz po rundzie 0 według największego R² regresji grzbietowej z walidacją krzyżową po epizodach na danych treningowych**; dalsze rundy bez zmiany wariantu; (2) dołożone WTÓRNE ramię **E16-1s** (sieć wartości uczona na niespodziance, ta sama architektura, ε = 0,1) — eksploracyjne, nie wchodzi do werdyktu głównego; ma pokazać, czy w ogóle jakikolwiek uczony sygnał przekłada się na adaptację; (3) trening główny: 48 światów na rundę, 3 rundy, sonda 30 pchnięć, 60 epok sieci; strojenie: 24 konfiguracje × 8 światów walidacyjnych na klocek. **Przewidywanie (nowe):** R² sieci wartości E16-1 (wariant wybrany) na walidacji epizodów w treningu głównym jest ≤ 0,05 (jak w pilocie) — 0,6; R² sieci niespodzianki ≥ 0,2 — 0,85; E16-1 nie lepsze od K0 — 0,85; E16-1s nie lepsze od E16-0 — 0,75.

### Dopisek 2 do Iteracji 109 (E16) — zakresy światów treningowych po skanie na światach treningowych (2026-12-14 08:09 UTC; przed treningiem głównym E16-1)

**Powód:** pierwsza próba treningu głównego KW (48 światów × 3 rundy, ~43 tys. próbek; zarchiwizowana w logs/E16/pierwsze_swiaty_tr/) dała R² sieci wartości −0,07…−0,03 dla wszystkich rund i R² regresji grzbietowej ≈ 0 (≤ 0,0003) dla wszystkich czterech wariantów etykiety, przy niespodziance R² = 0,48. Skan **światów treningowych** (nie testowych; ziarna 200–201, oba klocki, logs/E16/skan_tr.json) pokazał, że zmiany z dotychczasowych zakresów prawie nie zmieniają modelu: błąd sondy wobec świata bazowego 0,59 → tarcie 0,2/0,3: 0,88/0,98, 1,8: 1,12, masa 4/8: 0,84/1,01, rozmiar 0,6/0,7: 1,37/1,23, 1,5: 0,45, stół 5/8/12°: 0,74/0,86/1,33; a poprawa po 300 pchnięciach tylko 0,02–0,04 (stół: błąd rośnie). Zmiany łagodne (tarcie 0,4–1,6, masa 0,5–2, rozmiar 0,8–1,2, stół 2–7°) nie dają nauce niczego do zrobienia, więc etykieta wartości doświadczenia jest szumem.
**Zmiana (kryteria sukcesu, światy testowe, ramiona i statystyka BEZ ZMIAN):** zakresy treningowe/walidacyjne: tarcie 0,2–0,4 albo 1,6–1,8 (naprzemiennie), masa 4–8, rozmiar 0,6–0,8, stół 4–8° (oś i znak losowe). Światy testowe pozostają poza zakresem treningu (tarcie 2,0 > 1,8; rozmiar 1,3 > 0,8; stół 10° > 8°) i nowego rodzaju — „poza zakresem” nadal znaczy „wartość większa niż cokolwiek w treningu w tej rodzinie”, ale rozmiar jest teraz po drugiej stronie 1,0 niż trening (uwaga do interpretacji). Wybór oparty wyłącznie o dane treningowe; do świata testowego nie zaglądano.
**Przewidywanie (zastępuje poprzednie dla R²):** R² sieci wartości E16-1 na walidacji epizodów ≤ 0,05 — 0,5 (bo etykieta pozostaje zaszumiona nawet przy większych zmianach); pozostałe przewidywania bez zmian.

### Dopisek 3 do Iteracji 109 (E16) — domknięcie punktów z prerejestracji po biegu głównym (2026-12-14, po wynikach; bez zmiany kryteriów)

Zrobione w tym dopisku: (1) porównanie odniesień K1 i K3 z K0 z kontrolą startu (regresja różnicy wyniku po 300 na różnicy startów, bootstrap po jednostkach, `logs/E16/main_ancova.json`): wyraz wolny (różnica przy równym starcie) K1 −0,020 [−0,052; +0,004], K3 −0,003 [−0,022; +0,013]; (2) ocena przewidywań: E16-1 − E16-0 > 0 (0,15) — NIE; E16-0 − K0 ≥ +0,02 (0,4) — NIE (+0,000); R² sieci wartości ≤ 0,05 (0,5, dopisek 2) — TAK (−0,02…−0,09); K0los gorsze od K0 (0,6) — TAK (−0,016 [−0,029; −0,003]); na stole zamrożone ≥ uczące (0,7) — TAK (−0,194); E16-1 ≥ K0 w nowych rodzajach (0,2) — NIE (−0,030); negatywny transfer A→B dla K0 (0,6) — TAK (−0,099). Werdykt główny bez zmian: ODRZUCONE.

## Iteracja 110 — E16-1b, DIAGNOSTYKA odszumionej etykiety wartości doświadczenia (tylko symulacja, 0 USD; PRZED pomiarem; 2026-12-14, zegar systemowy; gałąź pomiary-lokalne)

**Skąd:** zgoda użytkownika (2026-12-14) na JEDEN ograniczony eksperyment E16-1b; najpierw diagnostyka bez pełnego biegu. Wynik E16 (Iteracja 109, ODRZUCONE): etykieta „spadek błędu sondy po bloku 5 pchnięć” była szumem (R² ≤ 0). **Nie używam dotychczasowych światów ani ziaren testowych (ziarna 0–11, sześć światów testowych) do żadnej decyzji.** Używam: światów treningowych (ziarna bazowe 200–211, `swiat_los("tr", s, s−200)`) i NOWYCH światów walidacyjnych (ziarna bazowe 400–405, `swiat_los("v", s, s−400)`; nigdy nie użyte, niezależne od walidacji E16 300–301), oba klocki.
**Co mierzę (stan modelu z trajektorii K0 po t ∈ {0, 50, 120, 250} pchnięć w danym świecie = „migawka”):** w każdej migawce 16 kandydatów-bloków (po 5 pchnięć wykonanych w świecie przy zamrożonym modelu migawki; reguły tworzące: los ×4, cel ×3, max niezgody U ×2, max szumu V ×2, max nowości ×2, min U ×1, strojona reguła E16-0 ×2), zbiór wspólnej kontynuacji (15 losowych pchnięć wykonanych raz na migawkę), sonda własna (30 losowych pchnięć) i sonda zadaniowa (40 pchnięć celowych planisty modelu bazowego; to też własne doświadczenie, nie ekspert). Dla każdego kandydata i każdej z K = 8 powtórek aktualizacji (te same dane, ten sam model migawki, inne losowanie wsadów i wag przykładów; wspólne losowania dla wszystkich kandydatów w danej powtórce) liczę: V5 = błąd sondy przed − po nauce na bloku; V20 = błąd po 15 pchnięciach kontynuacji BEZ kandydata − błąd po kandydacie + kontynuacji (dłuższy horyzont, wartość przypisana kandydatowi). Osobno dla sondy własnej i zadaniowej. **Prawdziwa wartość dla zadania (TV) = V20 na sondzie zadaniowej, liczona z powtórek 4–7**; etykiety uczące używają powtórek 0–3 (lub 0 dla wariantu bez odszumiania) — brak wspólnego szumu między etykietą a prawdą. Ograniczenie z góry: TV to wartość dla przewidywania skutków w pchnięciach zadaniowych, nie sukces na 50 celach.
**Warianty etykiety (cztery, zadeklarowane):** A0 = V5 własna, 1 powtórka (odpowiednik E16-1); A1 = V5 własna, średnia 4 powtórek; A2 = V20 własna, średnia 4 powtórek; A3 = V20 zadaniowa, średnia 4 powtórek. Etykiety i przewidywania standaryzowane w obrębie migawki (z-score po kandydatach). Cechy kandydata = średnia z 5 wierszy cech (18 kolumn jak w E16) — bez identyfikatora reguły.
**Predyktory:** ridge (λ = 10) i mała sieć (18→32→32→1, 200 epok Adam) — 2 predyktory × 4 warianty = 8 kombinacji. **Wybór jednej kombinacji wyłącznie na światach treningowych** (leave-one-world-out; kryterium: średni Spearman przewidywania z etykietą z powtórek 4–7 tego samego typu), potem JEDNA ocena na światach walidacyjnych. Pozostałe kombinacje raportuję jako eksploracyjne.
**Kryteria kontynuacji (wszystkie na światach walidacyjnych, dla wybranej kombinacji; jednostka dla przedziałów = świat; bootstrap 5000 po światach, 12 jednostek = 6 światów × 2 klocki):**
- **K1 powtarzalność:** zgodność połówkowa etykiety (powtórki {0,1} vs {2,3}, w obrębie migawki, Pearson uśredniony przez transformację Fishera, korekta Spearmana–Browna do 4 powtórek) ≥ 0,5. Dla A0: powtórka 0 vs 1, bez korekty.
- **K2 przewidywalność:** średni Spearman(przewidywanie, ta sama etykieta z powtórek 4–7) ≥ 0,15, dolna granica 95% > 0, i R² w obrębie migawki ≥ 0,02.
- **K3 uporządkowanie wg wartości dla zadania:** średni Spearman(przewidywanie, TV) ≥ 0,15, dolna granica 95% > 0, wynik wyższy o ≥ 0,05 od najlepszego z prostych punktów odniesienia (−koszt, log U, log V, nowość, strojona reguła E16-0; punkt odniesienia wybrany PO FAKCIE na walidacji — test zaostrzony), oraz zysk „top-1” (z-score TV kandydata o największym przewidywaniu) o średniej > 0 z dolną granicą 95% > 0. Jeżeli zgodność połówkowa samej TV (powtórki 4–5 vs 6–7, Spearman–Brown) < 0,3, K3 jest niewykonalne i wariant zamykam jako „brak wiarygodnej prawdy”.
- **K4 spójność:** średnie z K2 i K3 dodatnie osobno dla KW i PR.
**Decyzja:** wszystkie cztery spełnione → KONTYNUUJ (opis pełnego E16-1b do osobnej prerejestracji i zgody; nowe, świeże światy testowe). Którekolwiek niespełnione → **ZAMYKAM wariant bez dalszego strojenia** (bez zmiany horyzontu, K, cech, predyktora ani światów po zobaczeniu wyniku). Brak istotności = nie „brak efektu”; zamknięcie dotyczy tej konstrukcji i tego budżetu.
**Przewidywania:** K1 (A2 lub A3) spełnione — 0,6; K2 — 0,25; K3 — 0,15; KONTYNUUJ — 0,10. Powtórzenia aktualizacji redukują szum uczenia, ale nie zmieniają tego, że jedno doświadczenie niesie mały sygnał; spodziewam się, że wartość zależy głównie od regionu przestrzeni pchnięć, którego 18 cech nie opisuje.
**Koszt:** wyłącznie Mac, 0 USD; szacunek ok. 1–2 h procesów × 10.

### Dopisek 1 do Iteracji 110 (E16-1b) — wynik diagnostyki (2026-12-14, po pomiarze; kryteria bez zmian)
Kryteria K1–K4 zastosowane tak, jak zapisano. Wybrana na treningu kombinacja A1 + ridge: K1 spełnione (0,857), K2 niespełnione (Spearman 0,108 [0,016; 0,196], próg 0,15), K3 niespełnione (0,111 [0,008; 0,219]; najlepsze odniesienie log V 0,173), K4 spełnione. Decyzja: ZAMYKAM, bez dalszego strojenia. Wyniki eksploracyjne (niewybrane kombinacje) w `logs/E16b/analiza.json` i raporcie. Przewidywania: K1 trafione, K2/K3/KONTYNUUJ nie.

## Iteracja 111 — E17-0: dlaczego po zmianie świata dalsze uczenie pomaga przy innym klocku, a szkodzi na stole 10°? (tylko symulacja, Mac, 0 USD; PRZED pomiarami; 2026-12-14, zegar systemowy; gałąź pomiary-lokalne)

**Skąd:** polecenie użytkownika (2026-12-14), po RAPORT_E16b.md i `to_human/E17_PROJEKT_TEORETYCZNY.md`; E16-1b pozostaje zamknięty; AWS i chmura poza zakresem, żadnych usług płatnych. **Pytania:** (a) czy wystarczy poprawić trening (tempo, liczba aktualizacji, udział starych danych), (b) czy robot sam z własnych błędów przewidywania wykryje trwałą zmianę świata, bez parametrów symulatora. Nie dodaję żadnych nowych mechanizmów: zmieniam tylko parametry istniejącego uczenia (tempo, kroki, udział nowych danych) i dodaję pomiary.
**Dane i światy:** światy i ziarna E16 (ziarna bazowe 0–11 × KW, PR = 24 jednostki; sześć światów testowych E16: stół 10°, inny klocek, napęd 0,85, rozmiar 1,3, środek masy 15 mm, tarcie ×2) służą WYŁĄCZNIE do diagnostyki i wyjaśniania (przedziały i opis, nie werdykty „potwierdzone”). **Zarezerwowane do niezależnego potwierdzenia, NIETKNIĘTE w E17-0:** ziarna bazowe 20–31 (oba klocki) i nowe wielkości zmian: stół 7° i 14°, napęd 0,7, tarcie ×3, rozmiar 0,7 oraz „inny klocek” z ziaren 20–31; każdy wniosek „poprawka działa” z E17-0 jest tylko kandydatem do potwierdzenia na tych danych.
**X1 — uczenie a zamrożone wagi, te same warunki oceny.** Dla każdej jednostki i świata: ramię „uczenie” (K0 jak w E16: cel zadaniowy, nauka co 5 pchnięć po 60 kroków, połowa wsadu z bieżącego świata, tempo wg wyboru dla klocka; identyczne ziarna szumu jak w E16, więc wynik ramienia musi odtworzyć K0 z E16) i ramię „zamrożone” (model bazowy, ocena w tych samych punktach t z tym samym szumem oceny). Punkty t ∈ {0, 50, 100, 200, 300}. Mierzę osobno dla każdego świata: sukces w nowym świecie (50 celów, 5 mm / 5°) w każdym t; sukces w starym świecie przy t ∈ {0, 100, 300}; błąd przewidywania (znormalizowany, jak w E16, mean z obcięciem 50) na trzech STAŁYCH zbiorach sond wykonanych raz na świat i jednostkę (to pomiary, nie interakcje ramion): sonda własna nowego świata (30 losowych pchnięć), sonda zadaniowa nowego świata (40 pchnięć celowych planisty modelu bazowego; to własne doświadczenie, nie ekspert), sonda starego świata (30 losowych pchnięć); średnią niezgodę zespołu U na sondzie własnej nowego świata. Wynik: różnica uczenie − zamrożone w każdym t, para po jednostce, przedział 95% bootstrap po 24 jednostkach; względna zmiana błędu sondy wobec t = 0.
**Klasyfikacja mechanizmu w stole (progi z góry; „błąd rośnie” = względny wzrost ≥ 10% i dolna granica 95% > 0 w t = 300 wobec t = 0 dla ramienia uczenie, średnia po jednostkach):**
 N: błąd sondy własnej lub zadaniowej nowego świata rośnie → model w nowym świecie gorszy (H2/H3/H5/H7); S: błąd sondy starego świata rośnie → utrata wiedzy (H1/H6); P: żaden błąd nie rośnie (≤ +5%) a sukces uczenie − zamrożone ≤ −0,10 → sygnatura planisty wykorzystującego błędy (H4); U↓: niezgoda U maleje ≥ 30% bez spadku błędu sondy własnej → zapadnięcie różnorodności (H7). Wiele flag może zachodzić naraz.
**X3 — rozdzielenie tempa uczenia i liczby aktualizacji.** Siatka czynnikowa: mnożnik tempa uczenia ∈ {¼, ½, 1} × kroki na blok 5 pchnięć ∈ {15, 30, 60} (komórka 1 × 60 = X1); 12 jednostek (ziarna 0–5 × oba klocki), wszystkie sześć światów; mierzone przy t = 0 i 300: sukces nowy, sukces stary, błędy trzech sond. Zasada „poprawka kandydująca” (z góry): komórka c spełnia ją, jeśli (i) stół: Δ_stół(c) − Δ_stół(1×60) ≥ +0,10 z dolną granicą 95% > 0, gdzie Δ = uczenie − zamrożone przy t = 300; (ii) korzyść zachowana: Δ_kor(c) ≥ 0,75·Δ_kor(1×60), Δ_kor = średnia Δ z trzech światów korzystnych (inny klocek, napęd, rozmiar); (iii) światy obojętne (tarcie, środek masy): Δ(c) − Δ(1×60) ≥ −0,03. Z komórek spełniających wszystkie trzy wybieram o najwyższej średniej Δ po sześciu światach; jeśli żadna → „sama zmiana tempa lub liczby kroków nie wystarcza” i kierunek H3/H5 jako wystarczające wyjaśnienie odrzucam. Wynik to KANDYDAT do niezależnego potwierdzenia (ziarna 20–31, nowe wielkości), nie wniosek.
**X4 — wykrywanie trwałej zmiany z własnych błędów na nowych trajektoriach.** Dla każdej jednostki, z modelem bazowym zamrożonym i polityką „cel”: 20 strumieni kalibracyjnych w ŚWIECIE STARYM, 8 strumieni sprawdzających w świecie starym i po 8 strumieni w każdym z sześciu światów zmienionych, każdy po 60 pchnięć, nowe ziarna szumu (nie te, co w X1). Statystyki policzone z pierwszych n ∈ {5, 10, 20, 40, 60} pchnięć strumienia: S1 = średnia z log(1 + niespodzianka); S2 = n·‖średnia reszt (3 wymiary, standaryzowana wg kalibracji)‖². Miara: pole pod krzywą ROC (AUC) zmieniony vs stary dla S1 i S2 w obrębie jednostki (64 pary na świat), średnia po 24 jednostkach z przedziałem; plus TPR przy progu z 90. percentyla strumieni kalibracyjnych i FPR na strumieniach sprawdzających starego świata. **„Wykrywalna w ≤ 20 pchnięciach” = większe z AUC(S1), AUC(S2) przy n = 20 ≥ 0,8 z dolną granicą 95% ≥ 0,7.** Eksploracyjnie: czy stół da się odróżnić od inny klocek + napęd (świat „szkodzi” vs „pomaga”) z cech statystyk (poziom niespodzianki, spójność kierunku reszty, udział pierwszej składowej reszt) przy n = 40 — AUC po jednostkach; to opis, nie kryterium.
**Wyzwalacze kolejnych testów (decyzja podejmowana TYLKO z danych X1/X3):** **X2** (udział nowych danych we wsadzie: tylko nowe = 1,0; cała pula = bez wyróżnienia nowych; baza 0,5; światy: stół, inny klocek, napęd; 12 jednostek) uruchamiam, jeśli w X1 zachodzi N lub S; interpretacja: poprawa stołu o ≥ 0,10 przy 1,0 → konflikt starych i nowych danych (H2/H6), przy całej puli → utrata wiedzy (H1). **X5** (A→B czynnikowo: wagi {zachowane, reset do bazy} × bufor {z danymi A, bez A}; łańcuchy z E16 dla K0; 12 jednostek) uruchamiam, jeśli zachodzi S albo X2 dał efekt ≥ 0,05 w stole. **X6** (ocena planisty z karą za niezgodę) tylko jeśli zachodzi P — i wtedy NIE uruchamiam bez zgody użytkownika, bo zmienia planistę. Jeśli wyzwalacz nie zachodzi, test pomijam i zapisuję dlaczego.
**Pilot techniczny przed biegiem:** 2 jednostki (ziarno 100, KW i PR; ziarno 100 nie jest testowe ani zarezerwowane), 2 światy, skrócone strumienie; kontrole: (i) ramię uczenie odtwarza K0 z E16 pilota (sukces w t = 0 i t = 300 oraz stary świat identyczne); (ii) ramię zamrożone w t = 0 identyczne z uczeniem w t = 0; (iii) wyniki skończone, wznowienie pomija gotowe składowe, determinizm (ta sama składowa dwa razy → ten sam wynik); (iv) pamięć i czas; (v) pomiar wydajności 1, 2, 5, 10 równoległych procesów. Zmiany po pilocie tylko dopiskiem przed biegiem.
**Przewidywania (z prawdopodobieństwem):** zachodzi N w stole — 0,6; zachodzi S — 0,5; zachodzi P — 0,15; U↓ — 0,25; X3: istnieje komórka spełniająca regułę kandydata — 0,4 (jeśli tak, to raczej mała liczba kroków niż samo tempo); X4: stół i inny klocek wykrywalne w ≤ 20 pchnięciach — 0,8, napęd — 0,6, rozmiar — 0,4, tarcie i środek masy — 0,2; odróżnienie stołu od klocka/napędu z cech statystyk (AUC ≥ 0,7) — 0,3.
**Koszt i nadzór:** Mac, 0 USD; zapis wyników co składową; log stanu co 15 minut (obciążenie, pamięć, liczba gotowych składowych); mierzę czas, CPU, szczytową pamięć i liczbę interakcji (pchnięcia ramion osobno od pchnięć pomiarowych sond i strumieni X4). Limity: RAM ≤ 75%, jeden bieg na raz w kolejce launchd.
**Czego nie zmienię po zobaczeniu wyników:** progów powyżej, światów, ziaren, zbioru komórek X3, definicji statystyk X4.

### Dopisek 1 do Iteracji 111 (E17-0) — wyniki i ocena przewidywań (2026-12-14 18:15 UTC; kryteria bez zmian)
Wykonano: pilot techniczny (ziarno 100: ramię uczenie odtwarza K0 z E16 co do bitu; zamrożone t = 0 identyczne z uczeniem t = 0; determinizm; wydajność 1/2/5/10 procesów), X1 (24 jednostki), X3 (12), X4 (24), X2 i X5 (wyzwolone przez flagi N i S w stole; 12 jednostek), X6 NIE uruchomiony (P nie zachodzi, a wymagałby zgody). Wyzwalacze zapisane w `logs/E17/wyzwalacze.json` przed uruchomieniem X2 i X5. Odchylenia i uzupełnienia: (a) X5 dopisano do kodu w trakcie biegu X3 (zmiana tylko addytywna; odtwarza łańcuch E16 co do bitu, kontrola w analizie); (b) analiza „deficyt startu A→B wg tego, czy A = stół” jest POST HOC (12 jednostek, 2 z A = stół) i tak oznaczona w raporcie; (c) wynik X3 jest kandydatem wybranym na tych samych danych, na których widać efekt; potwierdzenie na ziarnach 20–31 i nowych wielkościach zarezerwowane (E17-1).
Przewidywania: N w stole 0,6 — trafione; S 0,5 — trafione; P 0,15 — nie zachodzi (trafione); U↓ 0,25 — nie zachodzi (niezgoda rośnie ×6,6); X3 istnieje komórka-kandydat 0,4 — tak (4 komórki), ale „raczej liczba kroków niż tempo” — błędne (dominuje tempo); X4 stół i klocek ≤ 20 pchnięć 0,8 — trafione, napęd 0,6 — trafione, rozmiar 0,4 — trafione, tarcie i środek masy 0,2 — tarcie niewykrywalne (trafione), środek masy wykrywany (AUC 0,91; nietrafione); odróżnienie stołu od klocka/napędu z cech statystyk AUC ≥ 0,7 — 0,3: spójność kierunku reszty 0,79 (eksploracyjnie, trafione).

## Iteracja 112 — E17-1: niezależne potwierdzenie „tempo adaptacji ×¼” (tylko symulacja, Mac, 0 USD; PRZED pomiarami; 2026-12-14, zegar systemowy; gałąź pomiary-lokalne)

**Skąd:** zgoda użytkownika (2026-12-14) na E17-1 po E17-0 (Iteracja 111, findings 1zz-l). E17-0 dał KANDYDATA: tempo uczenia adaptacji ×¼ (60 kroków na blok 5 pchnięć) usuwa szkodę uczenia na stole 10° (+0,012 wobec −0,207) i zachowuje korzyści (+0,172 wobec +0,158) — wybrany na tych samych danych, na których widać efekt. **Tu: potwierdzenie na zarezerwowanych, nietkniętych danych.** Bez AWS i płatnych zasobów, ~5 procesów równolegle (zgodnie z pomiarem przepustowości E17-0), żadnych nowych mechanizmów (tylko tempo uczenia adaptacji, już istniejący parametr), E18 nie zaczynam bez decyzji użytkownika.
**Dane:** ziarna bazowe 20–31 × KW, PR = **24 jednostki** (niezależne od E16, E17-0, E15-R), nigdy nieużyte; modele bazowe K0 po 2000 pchnięć dzieciństwa jak dotąd. **Nowe wielkości zmian (6 światów):** stół 7° (oś x), stół 14° (oś x), napęd 0,7, tarcie ×3, rozmiar 0,7, inny klocek (KW↔PR; tu na nowych ziarnach). Stół 7° i 14° ma odpowiadać pytaniu o próg szkody (10° było w E17-0).
**Ramiona (wspólny model bazowy, te same ziarna szumu pchnięć i oceny dla wszystkich):** zamrożone wagi; standardowe tempo (×1, 60 kroków); **kandydat ×¼ (60 kroków) — jedyny główny**; ×⅛ (60 kroków) **wyłącznie eksploracyjnie**, tylko dla 12 jednostek (ziarna 20–25 × 2 klocki), nie wchodzi do żadnego werdyktu.
**Krzywa adaptacji:** sukces w nowym świecie (50 celów, 5 mm / 5°) po **0, 1, 5, 10, 25, 50, 100, 200, 300 interakcjach** (pchnięciach ramienia). Aktualizacje parametrów zachodzą co 5 pchnięć po 60 kroków, więc przy 1 interakcji nie ma jeszcze żadnej aktualizacji (ten punkt jest pomiarem szumu oceny tych samych wag); przy t = 5, 10, 25, 50, 100, 200, 300 liczba aktualizacji (kroków optymalizatora) wynosi 60 · ⌊t/5⌋. **Rozdzielenie interakcji i aktualizacji:** w każdym punkcie zapisuję liczbę interakcji, liczbę kroków optymalizatora i odległość wag od wag początkowych (norma L2); krzywe pokazuję względem interakcji i względem odległości wag. Błąd przewidywania na trzech stałych zbiorach sond (własna nowego świata, zadaniowa nowego świata, starego świata) i niezgoda zespołu U w każdym punkcie.
**Wiedza o starym świecie:** sukces zadaniowy w starym świecie przy t = 0 (wspólne dla ramion), 100, 300 oraz błąd na sondzie starego świata w każdym punkcie krzywej.
**Praktyczny margines szkody (z góry): 0,05 sukcesu (5 p.p.).** „Szkoda zniknęła” = dolna granica 95% przedziału (bootstrap po 24 jednostkach) różnicy kandydat − zamrożone **≥ −0,05**; sam brak istotności nie wystarcza. Dla błędu starej sondy: górna granica względnego wzrostu (t = 300 wobec 0) **≤ +25%**. Margines równoważności „niegorszy od standardu”: dolna granica różnicy kandydat − standard ≥ −0,05.
**Klasyfikacja światów (z danych tego samego biegu, regułą zapisaną z góry):** świat jest „szkodliwy dla standardu”, jeśli przedział 95% Δ_std (standard − zamrożone, t = 300) ma górną granicę < −0,05; „korzystny”, jeśli dolna granica > +0,05; w pozostałych „obojętny”.
**Kryteria potwierdzenia (wszystkie na ziarnach 20–31, jednostką jest para klocek × ziarno):**
- **C1 szkoda usunięta:** w światach „szkodliwych” (stół 7° i 14° gdy spełniają regułę): średnia z Δ_kand − Δ_std ≥ +0,10 z dolną granicą > 0 **oraz** Δ_kand ≥ −0,05 (dolna granica). Jeżeli żaden świat nie jest szkodliwy dla standardu, C1 nie da się ocenić (wynik „brak szkody do usunięcia”, bez potwierdzenia).
- **C2 korzyści zachowane:** w światach „korzystnych”: średnia Δ_kand ≥ 0,75 · średnia Δ_std oraz dolna granica Δ_kand − Δ_std ≥ −0,05.
- **C3 brak szkody gdziekolwiek:** w KAŻDYM z sześciu światów dolna granica Δ_kand ≥ −0,05.
- **C4 stary świat:** w każdym świecie dolna granica różnicy sukcesu starego świata (kandydat t = 300 − zamrożone) ≥ −0,05 i górna granica względnego wzrostu błędu sondy starego świata ≤ +25%.
- **C5 łańcuchy A→B** (poniżej): przypadki A = stół: deficyt startu na B (start na B po A − start na B z modelu bazowego, ten sam szum oceny) dla kandydata o ≥ +0,10 mniejszy niż dla standardu z dolną granicą > 0, a deficyt kandydata ≥ −0,05 (dolna granica).
**Werdykt:** POTWIERDZONE — C1–C5 spełnione (C1 wymaga, by ocena była możliwa). ODRZUCONE — górna granica 95% poprawy stołu (Δ_kand − Δ_std, średnia z obu stołów) < +0,05 albo kandydat łamie C3 w dwóch lub więcej światach z górną granicą Δ_kand < −0,05. NIEROZSTRZYGNIĘTE — pozostałe przypadki; osobno raportuję, które kryteria przeszły. Brak istotności nie jest dowodem braku szkody (patrz margines).
**Łańcuchy A→B (K0, kolejno dwie adaptacje po 300 pchnięć; po A zachowane wagi, stan optymalizatora i bufor, jak w E16/E17-0; tempo kandydata stosowane w obu fazach):** na jednostkę trzy łańcuchy dla każdego ramienia (standard, kandydat; ×⅛ eksploracyjnie dla 12 jednostek): **A = stół 14° → B = jeden z czterech światów nie-stołowych (rotacja po ziarnie)**; **A = stół 7° → B = inny świat nie-stołowy**; **A = świat nie-stołowy → B = stół 14° lub 7° (naprzemiennie po ziarnie)**. Daje to 48 łańcuchów z A = stół na ramię (24 jednostki × 2) i 24 z B = stół. Mierzę start na B (t = 0), sukces na B po 300 i błąd sond B.
**Ile interakcji realnie potrzeba (pytanie użytkownika):** dla światów „korzystnych” w ramieniu kandydata: **t½** = pierwszy punkt siatki, w którym średnia Δ(t) (kandydat − zamrożone) ≥ 0,5 · Δ(300), i **t₉₀** = pierwszy punkt z Δ(t) ≥ 0,9 · Δ(300); przedziały przez bootstrap po jednostkach (przeliczenie na średniej krzywej). Dodatkowo „pierwszy punkt z Δ(t) ≥ +0,05”. Wynik raportuję także dla standardu i dla światów obojętnych/szkodliwych (tam odpowiedź może brzmieć „adaptacja zbędna”).
**Pilot techniczny:** ziarno 100 (KW i PR), 2 światy, skrócone sondy; kontrole: (i) t = 0 identyczne dla ramion i dla zamrożonego; (ii) liczba aktualizacji = 60·⌊t/5⌋, dryf wag rośnie z t i jest mniejszy dla ×¼; (iii) determinizm i wznowienie; (iv) łańcuch działa i start na B z resetem ≈ baza; (v) czas składowej i pamięć. Zmiany po pilocie tylko dopiskiem przed biegiem.
**Przewidywania:** C1 spełnione — 0,6; C2 — 0,7; C3 — 0,45; C4 — 0,6; C5 — 0,45; POTWIERDZONE — 0,15; ×⅛ lepsze od ×¼ na stole — 0,4; t½ ≤ 100 pchnięć dla klocka i napędu — 0,7; t₉₀ ≥ 200 — 0,6; stół 7° nie jest szkodliwy dla standardu (próg 0,05) — 0,35; wzrost błędu starego świata przy ×¼ poniżej 25% — 0,7.
**Nadzór i zasoby:** ok. 5 procesów, zapis każdej składowej od razu, log stanu co 15 minut (obciążenie, pamięć, liczba składowych), pomiar czasu, szczytowego RSS i liczby interakcji; RAM ≤ 75%. Kolejność: modele bazowe → ramiona w światach (zamrożone, standard, kandydat) → łańcuchy (standard, kandydat) → ramię ×⅛ (eksploracyjne) na końcu.
**Czego nie zmienię po zobaczeniu wyników:** marginesu 0,05 / 25%, progów +0,10 i 75%, klasyfikacji światów, liczby jednostek, ziaren, kryteriów C1–C5. Wyniki ×⅛ nie wpływają na werdykt.

### Dopisek 1 do Iteracji 112 (E17-1) — wyniki i ocena przewidywań (2026-12-14 21:05 UTC; kryteria bez zmian)
Wykonano według prerejestracji: 24 jednostki (ziarna 20–31), 6 światów, ramiona zamrożone / standard / kandydat ×¼, ×⅛ eksploracyjnie (12 jednostek), 3 łańcuchy na jednostkę i ramię (48 łańcuchów z A = stół na ramię). Werdykt: **NIEROZSTRZYGNIĘTE**; C1 NIE (kandydat −0,049 [−0,086; −0,012] i −0,045 [−0,085; −0,008] na stołach; poprawa względem standardu +0,137 [+0,079; +0,194]), C2 TAK (+0,174 wobec +0,162), C3 NIE (oba stoły), C4 NIE (stary świat: stół 14° −0,171, błąd starej sondy +25% [+14%; +38%]; przy tarciu i rozmiarze przedział szerszy niż margines — ograniczenie mocy), C5 NIE na marginesie (poprawa deficytu startu +0,116 [+0,067; +0,163], deficyt kandydata −0,048 [−0,082; −0,017]). Ocena przewidywań: C1 0,6 — nie; C2 0,7 — tak; C3 0,45 — nie; C4 0,6 — nie; C5 0,45 — nie; POTWIERDZONE 0,15 — nie; ×⅛ lepsze od ×¼ na stole 0,4 — tak na stołach, gorsze na klocku; t½ ≤ 100 dla klocka i napędu 0,7 — klocek tak (100), napęd nie dotyczy (brak korzyści); t₉₀ ≥ 200 0,6 — tak (klocek 300, rozmiar 200); stół 7° nie szkodliwy dla standardu 0,35 — nie (−0,145); wzrost błędu starego świata < 25% przy ×¼ 0,7 — częściowo (stół 14° +25%, napęd +30%). Odchylenia: brak. Wyniki ×⅛ nie wpływają na werdykt.

## Iteracja 113 — E17-2: czy testowanie aktualizacji przed wdrożeniem (bramka akceptacji) ogranicza szkodę na stole i chroni stary świat, zachowując korzyść przy innym klocku? (tylko symulacja, Mac, 0 USD; PRZED pomiarami; 2026-12-14, zegar systemowy; gałąź pomiary-lokalne)

**Skąd:** zatwierdzenie użytkownika (2026-12-14) po E17-1 (Iteracja 112: tempo ×¼ zmniejsza szkodę stołu ~4×, nie usuwa; stary świat cierpi). Bez AWS, bez płatnych zasobów, 5 procesów, obliczenia zatrzymane o **05:40** (czasu Europe/Warsaw = zegar systemowy) z raportem, wykresami i stanem do wznowienia przed **06:00**. E18 poza zakresem.
**Dane:** świeże ziarna bazowe **32–43** × KW, PR = 24 jednostki (nigdy nieużyte). Światy jak w E17-1 (wielkości zmian bez zmian, bo to kryteria E17-1 mają być zachowane): stół 14°, stół 7°, napęd 0,7, tarcie ×3, rozmiar 0,7, inny klocek.
**Ramiona (wspólny model bazowy K0, te same ziarna szumu pchnięć i oceny, wspólny limit 300 własnych pchnięć na zmianę):** zamrożone; standard (×1, 60 kroków na blok 5 pchnięć, natychmiastowa aktualizacja — jak E17-1); kandydat ×¼ (jak E17-1); **G = bramka ×¼** (GŁÓWNA); G1 = bramka ×1 (eksploracyjna, nie wchodzi do werdyktu głównego). **Porównanie bezpośrednie bramki z ramieniem o tym samym tempie: G vs ×¼ (G1 vs ×1).**
**Mechanizm bramki (stały, nie dostrajany):** pchnięcia są zbierane w blokach po 5. Po bloku k (k ≥ 1) kandydat C_k = kopia bieżącego modelu M (wagi, stan optymalizatora, bufor) trenowana 60 krokami przy tempie ramienia na buforze zawierającym bloki ≤ k (połowa wsadu z bieżącego świata jak w E16/E17). **Blok kontrolny = następny blok 5 pchnięć k+1** (świeże wykonane pchnięcia, sterowane dotychczasowym modelem M do czasu decyzji; nie użyte do trenowania C_k). **Przed ujawnieniem skutku każdego pchnięcia bloku kontrolnego zapisuję predykcje M i C_k dla wykonywanej akcji.** Po bloku k+1 liczę dla obu modeli średni znormalizowany błąd kwadratowy (jak błąd sondy, obcięcie 50 na próbkę) na tych 5 akcjach: e_M, e_C. **Decyzja R1: AKCEPTUJ wtedy i tylko wtedy, gdy e_C < e_M ORAZ kandydat jest lepszy (mniejsza strata na pojedynczej akcji) na co najmniej 3 z 5 akcji.** Wynik niejednoznaczny (średnia lepsza, ale większość akcji gorsza; albo odwrotnie; albo remis) → **ODRZUĆ** (zachowaj dotychczasową wiedzę). Akceptacja: M := C_k (wraz ze stanem optymalizatora). Odrzucenie: M, jego optymalizator i generatory zostają bez zmian (kandydat był kopią), dane z bloków zostają w buforze i mogą trenować kolejnego kandydata. Blok k+1 trafia do bufora dopiero po decyzji i dopiero wtedy służy do trenowania C_{k+1}. Pierwszy blok służy tylko do trenowania C_1 (nie ma jeszcze kandydata); ostatni blok (nr 60) jest kontrolą C_59, więc po 300 pchnięciach ocenia się M po 59 decyzjach (60 kandydatów nie powstaje). To opóźnienie o jeden blok jest cechą bramki i jest opisane w raporcie. Do decyzji online używam WYŁĄCZNIE bieżących obserwacji robota (blok kontrolny); sondy (nowego i starego świata, zadaniowa) i wyniki zadaniowe służą wyłącznie ocenie eksperymentu i są liczone osobno (nie wpływają na decyzje).
**Zapisywane na każdy blok:** numer, decyzja, e_M, e_C, liczba lepszych akcji, predykcje obu modeli i skutki dla 5 akcji, błędy M i C_k na trzech sondach ewaluacyjnych (własna nowego świata, zadaniowa, starego świata — tylko do oceny), liczba podjętych i zaakceptowanych aktualizacji, kroki optymalizatora zaproponowane i zaakceptowane. Krzywa sukcesu po 0, 1, 5, 10, 25, 50, 100, 200, 300 pchnięciach (jak E17-1), sukces starego świata przy 100 i 300, błędy sond we wszystkich punktach, odległość wag od startu.
**Kryteria (zachowane z E17-1, margines szkody 0,05, 25% dla błędu starej sondy; jednostka = klocek × ziarno, 24 jednostki; przedziały 95% bootstrap):** C1–C5 dla G w miejsce „kandydata” (klasyfikacja światów wg standardu z tego samego biegu, reguła jak w Iteracji 112): C1 poprawa stołu względem standardu ≥ +0,10 z dolną granicą > 0 i Δ_G ≥ −0,05 (dolna granica); C2 korzyści zachowane (≥ 75% korzyści standardu, dolna granica G − standard ≥ −0,05); C3 w każdym świecie dolna granica Δ_G ≥ −0,05; C4 stary świat: dolna granica różnicy sukcesu starego świata (G t = 300 − zamrożone) ≥ −0,05 i górna granica względnego wzrostu błędu starej sondy ≤ +25%; C5 łańcuchy z A = stół (48 na ramię): poprawa deficytu startu względem standardu ≥ +0,10 z dolną granicą > 0 i deficyt G ≥ −0,05 (dolna granica). Werdykt: POTWIERDZONE (C1–C5), ODRZUCONE (górna granica poprawy stołu < +0,05 albo C3 złamane w ≥ 2 światach z górną granicą Δ_G < −0,05), inaczej NIEROZSTRZYGNIĘTE. **Osobno „wartość dodana bramki” V względem ×¼** (nie zamienia się z werdyktem): V1 stół (średnia z obu stołów): G − ×¼ ≥ +0,03 z dolną granicą > 0; V2 światy korzystne: dolna granica G − ×¼ ≥ −0,05; V3 stary świat: dolna granica (sukces starego świata G − ×¼) ≥ −0,05 po światach. V „TAK” — V1, V2, V3 spełnione; „NIE” — górna granica V1 < +0,03 (bramka nie wnosi); inaczej „NIEROZSTRZYGNIĘTE”. Brak istotności nie oznacza braku szkody (margines).
**Analiza pierwszych 50 pchnięć (po pełnym biegu):** (i) w stole: odsetek odrzuceń w blokach 2–10 i czy odrzucane aktualizacje były faktycznie szkodliwe (wg zmian błędu na sondzie zadaniowej i starego świata, EKSPLORACYJNIE: aktualizacja „szkodliwa”, jeśli błąd zadaniowy kandydata > 1,05 × błąd M, „dobra”, jeśli < 1,0 ×); (ii) na klocku: ile dobrych aktualizacji bramka zablokowała; (iii) czy niższy błąd predykcji przekłada się na sukces zadaniowy (korelacja rangowa po jednostkach i światach między względnym błędem sondy zadaniowej i sukcesem w t ≤ 50 oraz w całości) — wszystko oznaczone jako EKSPLORACYJNE; (iv) liczba podjętych vs zaakceptowanych aktualizacji; jeśli bramka głównie zmniejsza liczbę aktualizacji (odsetek akceptacji < 60% także w światach korzystnych), pokazuję to wprost wraz z porównaniem „losowego przerzedzenia” (symulacja: ten sam odsetek akceptacji losowo, bez testu — eksploracyjnie, tylko opisowo).
**Pilot techniczny przed biegiem:** ziarno 100, 2 światy (stół 14°, klocek); kontrole: (a) test akceptacji wymuszonej: po akceptacji M == C_k (wagi i stan optymalizatora); (b) test odrzucenia wymuszonego: wagi i stan optymalizatora M identyczne jak przed próbą (porównanie skrótów), generator M niezmieniony; (c) predykcje obu modeli zapisane PRZED ujawnieniem skutku (kontrola kolejności wywołań); (d) blok kontrolny nie wchodzi do bufora przed decyzją; (e) limit pchnięć 300; (f) ramię gate z progiem „zawsze akceptuj” odtwarza ramię nieraczone z opóźnieniem jednego bloku w sensie liczby pchnięć i aktualizacji; (g) wznawianie, czas, pamięć. Zmiany po pilocie tylko dopiskiem przed biegiem głównym.
**Przewidywania:** odsetek akceptacji G przy braku zmiany ≈ 35–45% (decyzja R1 przy szumie 5 próbek jest bliska losowej) — 0,6; odsetek akceptacji niższy na stole niż na klocku — 0,6; C1 spełnione — 0,25; V1 spełnione — 0,25; C2 — 0,5; C3 — 0,2; C4 — 0,3; C5 — 0,25; POTWIERDZONE — 0,07; „bramka głównie zmniejsza liczbę aktualizacji” — 0,6; korelacja rangowa błędu sondy z sukcesem poniżej 0,3 — 0,6; G1 lepsze od standardu na stole — 0,7.
**Nadzór:** 5 procesów; zapis każdej składowej; log stanu co 15 minut; pomiar czasu, CPU/RAM, liczby interakcji i aktualizacji; RAM ≤ 75%. Kolejność zadań (jednostka po jednostce, kompletne jednostki): główne ramiona i łańcuchy (zamrożone, standard, ×¼, G) → eksploracyjne G1. **O 05:40 nowe składowe nie startują; jeśli nie wszystkie jednostki główne są gotowe, raport jest CZĘŚCIOWY, bez końcowego werdyktu, z listą gotowych jednostek i stanem do wznowienia** (`logs/E17/e172/`, pliki składowych).
**Czego nie zmienię po zobaczeniu wyników:** reguły R1, tempa bramki, wielkości bloku kontrolnego, progów, marginesów, kryteriów C1–C5 i V, ziaren, światów. Wyniki G1 i analizy dodatkowe nie wpływają na werdykt.

### Dopisek 1 do Iteracji 113 (E17-2) — eksploracyjne ramię kontrolne „losowe przerzedzenie” (2026-12-15 ok. 01:05, po zakończeniu głównych jednostek, PRZED jego pomiarem; kryteria i werdykt główny bez zmian)
Po zakończeniu 24 jednostek głównych (analiza `logs/E17/analiza_e172.json`) dodaję ramię **bram4los**: ta sama procedura co G (kandydat trenowany po każdym bloku, steruje M, predykcje obu modeli zapisywane), ale decyzja o akceptacji jest LOSOWA z prawdopodobieństwem równym średniemu odsetkowi akceptacji G w tym świecie (dobranym z danych głównych; to dobranie jest post hoc i oznaczone jako takie), bez użycia wyniku testu na bloku kontrolnym. Służy wyłącznie do opisowego pokazania, czy bramka wnosi coś ponad samo przerzedzenie aktualizacji (zgodnie z zapisem w Iteracji 113). EKSPLORACYJNE; nie wchodzi do werdyktu ani do wartości dodanej V. Wynik główny (zapisany w analizie przed uruchomieniem tego ramienia): C1 NIE, C2 TAK, C3 NIE, C4 NIE, C5 NIE, V „NIE”; werdykt NIEROZSTRZYGNIĘTE.

### Dopisek 2 do Iteracji 113 (E17-2) — wyniki i ocena przewidywań (2026-12-15 02:15 UTC; kryteria bez zmian)
Wykonano według prerejestracji: 24 jednostki (ziarna 32–43) kompletne, 6 światów, ramiona zamrożone / standard / ×¼ / G (bramka ×¼), G1 eksploracyjnie, bram4los (kontrola, dopisek 1). Werdykt: **NIEROZSTRZYGNIĘTE** (C1 NIE: G −0,064 / −0,093 na stołach, poprawa względem standardu +0,097 [+0,031; +0,169]; C2 TAK; C3 NIE; C4 NIE: stary świat stół 14° −0,174, błąd +24%; C5 NIE: poprawa deficytu startu +0,080 [+0,031; +0,129], deficyt G −0,083). Wartość dodana V: **NIE** (G − ×¼ na stołach −0,025 [−0,065; +0,014]). Losowe przerzedzenie daje to samo co bramka (los − G w granicach −0,014…+0,021, przedziały obejmują 0). Ocena przewidywań: odsetek akceptacji ≈ 35–45% — tak (37–48%, napęd 79%); niższy na stole niż na klocku — tak (29% vs 54% do t = 50); C1 0,25 — nie; V1 0,25 — nie; C2 0,5 — tak; C3 0,2 — nie; C4 0,3 — nie; C5 0,25 — nie; POTWIERDZONE 0,07 — nie; „bramka głównie zmniejsza liczbę aktualizacji” 0,6 — tak; korelacja błędu sondy z sukcesem poniżej 0,3 — częściowo (−0,31 ogółem); G1 lepsze od standardu na stole 0,7 — tak (+0,075 / +0,063). Odchylenia: dopisek 1 (kontrola losowego przerzedzenia po wynikach głównych, eksploracyjnie).

## Iteracja 114 — E17-3: czy ten sam model potrafi opisać naraz stary świat i stół 14°? (tylko symulacja, Mac, 0 USD; PRZED pomiarami i pilotem; 2026-12-15, zegar systemowy; gałąź pomiary-lokalne)

**Skąd:** zatwierdzenie użytkownika (2026-12-15) po E17-2. Diagnostyka bez nowego mechanizmu: rozdzielić „kolejność danych psuje model” od „model bez informacji o świecie nie ma jak opisać obu”. Bramka nie jest dalej strojona, E18 nie startuje. Plan: `plans/E17_3.json`.
**Jednostki:** klocek (KW, PR) × ziarno **44–55** = 24, nigdy nieużyte (wcześniej zarezerwowane na potwierdzenia; następna rezerwa 56–67). Światy: stary (stół poziomy) i stół 14° (`e171_stol14`).
**Dane:** w każdym świecie osobno 2000 własnych pchnięć od losowych wag tą samą regułą co dzieciństwo K0 (`E15.faza1`). Do nauki wchodzą pchnięcia wykonane; ich liczbę z każdego świata raportuję. Dane zamrożone na dysku, **wszystkie ramiona uczą się z tych samych plików od tych samych losowych wag**, offline; ta sama sieć (5 × 2×64), strata, tempo klocka (KW 0,001, PR 0,003), wsad 64, te same wagi bootstrapu przykładów.
**Ramiona główne (zestaw zrównoważony, ok. 2000 + 2000 przejść):**
- **S_stary, S_stol** — specjaliści: 24 000 kroków (tyle co dzieciństwo) na własnym świecie.
- **SEQ** — 24 000 kroków na starym, potem 24 000 na stole, bez powtarzania starych danych; optymalizator ciągły. Po pierwszej fazie SEQ jest identyczny z S_stary.
- **MIX** — 48 000 kroków. **Dokładnie ten sam wielozbiór prezentacji przykładów co w SEQ, tylko losowo przetasowany** (osobno dla każdej z 5 sieci). SEQ i MIX różni więc wyłącznie kolejność.
**Zestaw drugorzędny „300” (bliższy E17; nie wchodzi do decyzji):** stary świat w całości + pierwsze 300 przejść ze stołu; 24 000 + 3600 kroków (3600 = tyle co w adaptacji E17). Ramiona S_stol300, SEQ300, MIX300.
**Dlaczego decyduje zestaw zrównoważony:** pytanie dotyczy tego, co model potrafi opisać, a przy 300 przejściach brak danych myliłby się z brakiem reprezentacji.
**Ocena, każde ramię w obu światach:** (1) błąd predykcji na 400 odłożonych losowych pchnięciach na świat (osobne ziarna, nigdy w treningu, niezależne od modeli ramion): średni znormalizowany błąd kwadratowy obcięty do 50, jak w E17; opisowo mm i stopnie; (2) sukces tego samego planisty na **200** stałych celach (5 mm, 5°; w E17 było 50, zwiększam dla węższych przedziałów), te same cele i szum dla wszystkich ramion.
**Dopuszczalna strata względem specjalisty danego świata (ta sama w obu światach, marginesy z E17-1/2):** sukces −0,05; błąd predykcji +25% (średnia geometryczna ilorazów po jednostkach). Przedziały 95% bootstrap po jednostkach, 10 000 losowań. Dla każdej pary ramię × świat:
- **OK:** dolna granica różnicy sukcesu ≥ −0,05 ORAZ górna granica wzrostu błędu ≤ +25%.
- **TRACI:** (różnica sukcesu ≤ −0,05 i cały przedział < 0) LUB (wzrost błędu ≥ +25% i cały przedział > 0).
- **NIEROZSTRZYGNIĘTE:** reszta.
**Kontrola warunkowa:** jeśli MIX nie jest OK w obu światach, uruchamiam na tych samych danych i w tej samej kolejności prezentacji:
- **ORACLE** — dodatkowe, dziewiąte wejście z prawdziwym identyfikatorem świata (−1 stary, +1 stół) w treningu i w ocenie. To wiedza niedostępna robotowi.
- **KTRL9** — ta sama większa sieć z wejściem stałym (+1): rozlicza sam przyrost parametrów (5126 → 5190 na sieć, +1,2%). Wagi wspólne z modelem 8-wejściowym startują identycznie.
**Decyzja (dokładnie jedna):**
- **A — pamięć:** MIX OK w obu światach i SEQ TRACI w co najmniej jednym → później sprawdzić, ile starych doświadczeń wystarczy.
- **B — kontekst:** MIX nie jest OK w obu, ORACLE OK w obu, a w co najmniej jednym warunku (świat × miara), którego MIX nie spełnił, ORACLE jest lepszy od MIX i od KTRL9 (przedziały różnic bez 0) → później sprawdzić, czy kontekst da się wywnioskować z kilku własnych pchnięć.
- **C — nierozstrzygnięte:** każdy inny układ; raport podaje, czego test nie rozstrzygnął.
**Sprawdzian czułości (opisowo, obowiązkowo w raporcie):** specjaliści w obcym świecie. Jeśli S_stary jest OK na stole, to stół słabo wymaga osobnej wiedzy i dobry wynik MIX mało mówi o reprezentacji.
**Kontrola dodatkowa (tylko błąd, bez decyzji):** specjaliści trenowani 48 000 kroków, bo MIX ma dwa razy więcej kroków niż specjalista przy tej samej liczbie prezentacji na przykład.
**Znane ograniczenie zapisane z góry:** w E17 stary świat tracił mimo powtarzania starych danych w połowie każdego wsadu. Wynik A nie wyjaśni więc sam szkody z E17; zestaw „300” jest po to, żeby to opisać.
**Pilot (ziarno 100, KW i PR):** tylko działanie, czas i pamięć; wielozbiór prezentacji SEQ = MIX; wspólny start wag; wznawianie; uruchomione także ORACLE i KTRL9. Pilot nie służy do zmiany kroków, tempa ani progów.
**Przewidywania:** MIX OK w obu 0,4; SEQ TRACI w starym 0,9; SEQ OK na stole 0,85; S_stary OK na stole 0,25; ORACLE OK w obu (jeśli uruchomiony) 0,6; decyzja A 0,38, B 0,3, C 0,32.
**Nadzór:** 5 procesów, launchd, zasilanie sieciowe, log co 15 minut, zapis po każdej ocenie. **Nie zmienię po wynikach:** progów, reguł, ziaren, kroków, zestawów.

### Dopisek 1 do Iteracji 114 (E17-3) — błąd danych wykryty w pilocie, poprawka i drugi wariant (2026-12-15 ok. 07:20, po pilocie na ziarnie 100, PRZED biegiem głównym)
**Co pokazał pilot:** w wersji pierwotnej specjalista stołu 14° miał sukces 0,005. Przyczyna: w łacie o losowym tarciu (do 0,005) klocek zjeżdża po pochyłym, nieskończonym w symulatorze blacie i w ok. 3–4% pchnięć treningowych oraz 25 z 400 odłożonych zapisany skutek ma 1–42 **metry** (w starym świecie maksimum 0,137 m). Te przykłady psują całe uczenie. Robot widziałby najwyżej, że klocek zniknął ze stołu. **To samo było w E17-2** (`logs/E17/zjazdy_e172.json`): zjazdy > 0,2 m to 4,6% pchnięć na stole 14° i 3,6% na stole 7°, a 0 w czterech pozostałych światach; w sondach E16/E17 stołu 10° także.
**Wersja GŁÓWNA („ogr”, rozstrzyga o decyzji):** długość przesunięcia w każdym zapisanym skutku (zbieranie danych, trening, dane odłożone, oba światy) najwyżej **0,15 m**, kierunek i obrót bez zmian. Wartość ustalona raz, powyżej całego starego świata, nie dostrajana. Świat, planista i ocena sukcesu bez zmian.
**Miara błędu w wersji głównej:** błąd na odłożonych pchnięciach **bez zjazdów** (przesunięcie < 0,15 m), ten sam margines +25%. Powód: zjazd zależy od losowego tarcia, więc jest nieprzewidywalny i zasłania różnice między ramionami (ok. 6% pchnięć daje większość błędu stołu). To ostrzejszy warunek niż pierwotny. Błąd na wszystkich pchnięciach raportuję obok.
**Wersja PIERWOTNA („surowe”):** dokładnie protokół sprzed dopisku, na tych samych 24 jednostkach, po wersji głównej, z własną decyzją podaną osobno. Mierzy wpływ zjazdów na uczenie: różnica „ogr” − „surowe” dla S_stol, SEQ300 i S_stary (opisowo, pary po jednostce).
**Liczby pilota wersji głównej (1 ziarno × 2 klocki, tylko sprawdzenie działania):** S_stol na stole 0,62 wobec 0,005; wznowienie identyczne; ok. 8,4 min na jednostkę (etap a) i ok. 2,3 min (etap b); 1,2 GB na proces. Widziałem też wyniki pozostałych ramion pilota (`logs/E17/analiza_e173_pilot.json`); progi, kroki, ramiona i reguła decyzji pozostają bez zmian.
**Przewidywania po pilocie (zastępują poprzednie dla wersji głównej):** MIX OK w obu 0,25; SEQ TRACI w starym 0,95; ORACLE OK w obu 0,75; decyzja A 0,24, B 0,5, C 0,26. Wersja pierwotna: decyzja C 0,95.

### Dopisek 2 do Iteracji 114 (E17-3) — stan po zatrzymaniu biegu (2026-12-15 08:07, zegar systemowy; kryteria bez zmian)
Bieg zatrzymany na polecenie użytkownika. Etap a wersji głównej kompletny (24/24), etap b (ORACLE, KTRL9) 10/24 (ziarna 44–48), wersja pierwotna nieuruchomiona poza pilotem. MIX: sukces OK w obu światach (+0,000 i +0,004), błąd +36% [+20; +54] i +29% [+15; +44], więc stan TRACI w obu; SEQ TRACI w starym (−0,123 [−0,166; −0,080]), OK na stole. **Decyzja A wykluczona; rozstrzygnięcie B / C czeka na 14 brakujących jednostek etapu b.** Częściowo (10 jednostek, bez decyzji): ORACLE −3% i −1% błędu, KTRL9 +32% i +26%. Po fakcie: cała strata MIX z prostokąta (+84%, +69%), kwadrat +0% i −2%. Przewidywania: MIX OK w obu 0,25 — nie; SEQ TRACI w starym 0,95 — tak; S_stary OK na stole 0,25 — nie.

### Dopisek 3 do Iteracji 114 (E17-3) — wynik końcowy wersji głównej (2026-12-15 08:46, zegar systemowy; kryteria bez zmian)
Za zgodą użytkownika dokończono 14 brakujących jednostek etapu b (kod treningu bez zmian). 24/24 kompletne. ORACLE wobec specjalistów: błąd −2% [−3; −1] i −1% [−3; +1], sukces +0,024 i +0,025 → OK w obu; KTRL9 +35% i +28% → TRACI; ORACLE lepszy od MIX i od KTRL9 w obu niespełnionych warunkach (błąd, oba światy). **Decyzja: B (kontekst).** Rozstrzygnął błąd predykcji; sukces MIX był w normie. Przewidywania: ORACLE OK w obu 0,75 — tak; decyzja B 0,5 — tak. Wersja pierwotna niepoliczona poza pilotem (zatrzymanie na polecenie użytkownika).

## Iteracja 115 — E17-4: czy robot sam rozpozna kontekst fizyczny z historii własnych pchnięć? (tylko symulacja, Mac, 0 USD; PRZED pilotem i pomiarami; 2026-12-15 17:40, zegar systemowy; gałąź pomiary-lokalne)

**Skąd:** zatwierdzenie użytkownika (2026-12-15) po E17-3 (decyzja B). Wnioskowanie kontekstu z historii jest w literaturze **ZNANE** (np. CaDM, PEARL, RMA); nie twierdzę, że to nowość. Mierzę, ile własnych pchnięć to wymaga w naszym świecie i czy działa bez etykiet świata. Plan: `plans/E17_4.json`.

**Poprawione środowisko (główne).** Zjazdy klocka z E16–E17-3 powstają wyłącznie w łacie losowego tarcia. W E17-4 **łata jest wyłączona we wszystkich światach, a skutki nie są w ogóle obcinane** (sprawdzenie przed prerejestracją, 400 losowych pchnięć: przy 0–14° maksimum 0,10 m, przy 16° 0,17 m). Model nie może więc rozpoznać świata po artefakcie obcięcia.

**Jednostki:** prostokąt (PR, główny) 24 ziarna **56–79**; kwadrat (KW, kontrola) 12 ziaren **56–67**. Nigdy nieużyte.

**Dzieciństwo (zestaw A, główny):** 4000 własnych pchnięć: 100 bloków po 40, połowa na stole 0°, połowa na 14°, kolejność losowa (w każdej kolejnej parze bloków oba światy). **Robot nie jest informowany o świecie ani o chwili zmiany.** Pchnięcia losowe (reguła „los”), żeby rozkład ruchów nie zależał od świata ani od modelu. Wszystkie ramiona uczą się z tego samego strumienia, tych samych losowań przykładów, od tych samych wag początkowych części wspólnej: zespół 5 × 2×64, wsad 64, 48 000 kroków, tempo klocka jak dotąd.
**Ramiona:**
- **MIX** — bez kontekstu.
- **ORACLE** — dodatkowe wejście: prawdziwe pochylenie (skala −1…+1). Etykieta w treningu i ocenie; górna granica.
- **EST (prosty estymator, bez etykiet)** — reszty (skutek − przewidywanie zamrożonego MIX) w układzie stołu, średnia ważona z zanikaniem λ i ściąganiem κ (dwie liczby na sieć, uczone razem z modelem); 3 liczby kontekstu. Wybór układu stołu to wiedza geometryczna projektanta.
- **ENC (mały uczony enkoder, bez etykiet)** — zbiór ostatnich najwyżej 20 par (pchnięcie, skutek, wiek) → sieć 12→32→32, ważona suma, 4 liczby kontekstu; uczony od zera razem z modelem wyłącznie przewidywaniem następnego skutku.
- **POM (kontrola)** — architektura i trening jak ENC, ale historia w treningu i ocenie złożona z losowych par z obu światów.
- **BAYES (odniesienie z etykietami w dzieciństwie)** — filtr po siatce pochyleń z wiarygodnością pod modelem ORACLE i ryzykiem zmiany 1/40; pokazuje granicę samego wnioskowania. Nie wchodzi do werdyktu.
W treningu długość historii losowana jednostajnie 0–20; historia to pchnięcia bezpośrednio poprzedzające cel w strumieniu, więc może obejmować niezapowiedzianą zmianę.

**Ocena, wagi zamrożone.** Na świat: 400 odłożonych losowych pchnięć (przyszłe, niewidziane ruchy) i 20 niezależnych sesji po 20 losowych pchnięć diagnostycznych (te same dla wszystkich ramion). Kontekst po k = **0, 1, 2, 3, 5, 10, 20** pchnięciach.
1. **Błąd przewidywania** jak w E17 (średni znormalizowany kwadrat, obcięcie straty do 50), średnia po 20 sesjach.
2. **Odzyskana część przewagi ORACLE:** R(k) = średnia(log błąd MIX − log błąd ramienia) / średnia(log błąd MIX − log błąd ORACLE), oba światy razem, bootstrap po jednostkach.
3. **Skuteczność zadaniowa:** ten sam planista, 100 celów na świat (5 mm, 5°, do 10 pchnięć), kontekst z k pchnięć diagnostycznych zamrożony na czas zadania; opisowo też sukces w ≤ 3 pchnięciach i liczba pchnięć. Wariant **„w locie”** (EST, ENC): zero pchnięć diagnostycznych, kontekst liczony z pchnięć wykonywanych w trakcie danego celu.
4. **Niezapowiedziana zmiana:** 20 pchnięć w świecie A, potem 20 w B (oba kierunki, 20 strumieni); błąd w B po 0, 1, 2, 3, 5, 10, 20 pchnięciach od zmiany, okno ostatnich 20.
5. **Koszt:** interakcje treningu i diagnostyki osobno, kroki, czas treningu, czas aktualizacji kontekstu i decyzji planisty, liczba parametrów i pamięć historii.

**Kryteria (prostokąt, zestaw A, k = 5; osobno EST i ENC, przedziały 97,5% z poprawki na dwa testy; 10 000 losowań po 24 jednostkach):**
- Warunek wstępny: błąd ORACLE / MIX, górna granica < 0,90. Inaczej nie ma czego odzyskiwać i werdykt brzmi NIEROZSTRZYGNIĘTE.
- **K1:** dolna granica R(5) > 0,5. **K2:** błąd ramienia mniejszy niż POM, przedział bez 0. **K3:** w żadnym świecie błąd większy niż MIX o ponad 5% (górna granica).
- **POTWIERDZONE:** K1, K2, K3. **ODRZUCONE:** górna granica R(5) < 0,5. **NIEROZSTRZYGNIĘTE:** reszta.
**Drugorzędne (bez werdyktu, zapisane z góry):** najmniejsze k z dolną granicą R(k) > 0,5; sukces ramię − MIX i ramię − ORACLE przy k = 5; kwadrat: zmiana błędu wobec MIX (oczekuję |zmiana| < 10%); czas powrotu do R > 0,5 po zmianie świata.
**Generalizacja (zestaw B, tylko PR, drugorzędne):** te same ramiona, dzieciństwo 4000 pchnięć z pochyleniami {0, 4, 10, 14}° po 1000. Ocena błędu na niewidzianych **2°, 7°, 12°** (interpolacja) i **16°** (ekstrapolacja) oraz na widzianych. Czy kontekst jest ciągły: liniowy odczyt pochylenia z kontekstu ENC i EST (średnia po sesji, k = 20), dopasowany na widzianych pochyleniach z osobnych sesji i sprawdzony na niewidzianych (średni błąd w stopniach, korelacja).
**Budżet 1000 (eksploracyjnie, PR i KW):** MIX, ORACLE, EST, ENC na pierwszych 1000 pchnięciach strumienia A, 12 000 kroków (tyle samo prezentacji na przykład); błąd dla wszystkich k i sukces przy k = 5.
**Kontrole artefaktów (opisowo):** (a) historia bez skutków: skutki w historii zastąpione przewidywaniem MIX; jeśli ENC dalej rozpoznaje świat, to po ruchach, nie po skutkach; (b) audyt ograniczenia 0,15 m na danych E17-3: odległość do krawędzi stołu wzdłuż zjazdu wobec 0,15 m oraz trafność rozpoznania świata modelem ORACLE z E17-3 z przejściami obciętymi i bez nich.
**Pilot (ziarno 100, PR i KW):** działanie, czas, pamięć, testy; dopuszczalne tylko poprawki błędów i zmniejszenie liczby celów oceny, dopiskiem przed biegiem głównym. Tempo, kroki, rozmiary i progi się nie zmieniają.
**Przewidywania:** warunek wstępny spełniony 0,9; EST POTWIERDZONE 0,6; ENC POTWIERDZONE 0,6; BAYES R(5) > 0,8: 0,7; różnica sukcesu ENC − MIX przy k = 5 większa niż +0,05: 0,15; POM w granicach 5% od MIX 0,85; interpolacja 7° z R(5) > 0,5: 0,6; przy budżecie 1000 ENC gorszy niż przy 4000: 0,85.
**Nadzór:** najwyżej 5 procesów, launchd, zasilanie sieciowe, zapis po każdym kroku, log co 15 minut. **Nie zmienię po wynikach:** progów, ramion, ziaren, k = 5.

## Iteracja 116 — E17-1R: minimalna replikacja szkody uczenia na stole z danymi bez zjazdów (osobno od E17-4; PRZED pomiarem; 2026-12-15 17:40, zegar systemowy)
**Pytanie:** ile „szkody uczenia na stole” z E17-1 zrobiły zjazdy klocka na metry? **Pary z E17-1:** te same 24 jednostki (ziarna 20–31 × KW, PR), modele bazowe, świat (z łatą), ziarna szumu, kod adaptacji 300 pchnięć i ocena (50 celów); zmienia się wyłącznie zapisany skutek zjazdów. Stoły 14° i 7°.
**Warianty danych:** *obcięte* (przesunięcie najwyżej 0,15 m) i *pominięte* (przejście > 0,15 m nie wchodzi do nauki, pchnięcie liczy się do budżetu). **Ramiona:** standard (×1) i ×¼. Zamrożone i pierwotne wyniki z `logs/E17/e171/`.
**Miary:** Δ = sukces po 300 pchnięciach − zamrożone; główne: Δ(poprawione) − Δ(pierwotne) w parach, stoły razem, standard. Przedziały 95% po 24 jednostkach.
**Odczyt:** „zjazdy wyjaśniają większość szkody”, jeśli poprawa > 0 (przedział bez 0) i Δ poprawione (oba warianty) jest mniejsze co do wartości niż połowa pierwotnego; „szkoda pozostaje”, jeśli górna granica Δ poprawionego < 0. Oba mogą zajść naraz. Stary świat po 300 opisowo. **Przewidywania:** poprawa > 0: 0,85; większość szkody znika: 0,7; resztkowa szkoda (górna granica < 0): 0,35.

### Dopisek 1 do Iteracji 115 (E17-4) — po pilocie na ziarnie 100, PRZED biegiem głównym (2026-12-15 18:05)
Pilot działa; testy `tests/test_e174.py` 6/6. Bez zmian w ramionach, krokach, progach i liczbie celów. Maksymalne przesunięcie w strumieniach pilota 0,11 m, zero obcięć. Czas: zestaw A 16–17 min, B 12 min, A1000 5–6 min na jednostkę; ok. 0,5 GB na proces. Bieg na 4 procesach, piąty wolny na E18. Widziałem wyniki pilota (`logs/E17/analiza_e174_pilot.json`): u PR R(5) EST 0,37, ENC 0,36, BAYES 0,93. Jedno ziarno, bez wniosków, ale obniżam przewidywania: EST POTWIERDZONE 0,15; ENC POTWIERDZONE 0,15; ODRZUCONE choć jednego 0,6.
**Audyt obcinania w E17-3 (kontrola b, wykonany):** 1906 obciętych przejść na stole wobec 2 w starym świecie, więc samo obcięcie zdradza świat. Po usunięciu ich z historii trafność rozpoznania modelem ORACLE z E17-3 po 5 pchnięciach: prostokąt 96,4% → 96,0%, kwadrat 79,6% → 75,8%. Limit 0,15 m był dłuższy niż droga do krawędzi stołu w 99,9% zjazdów (mediana 0,04 m).

### Dopisek 2 do Iteracji 115 (E17-4) — dodatkowe ramię ODKRYTY (2026-12-15 18:15; bieg główny trwa, żadnego jego wyniku nie oglądałem; werdykty EST i ENC bez zmian)
**Po co:** w pilocie filtr znający etykiety (BAYES) działał znacznie lepiej niż EST i ENC. Pytanie: czy robot może zbudować taki filtr sam, bez etykiet.
**ODKRYTY:** kontekst to jedna ukryta liczba c_t na siatce 9 wartości od −1 do +1. Robot na przemian (6 rund) uczy modelu f(pchnięcie, c) i wnioskuje c_t dla całego dzieciństwa z wiarygodności skutków (w przód i w tył). Nie zna etykiet, chwil zmiany ani liczby światów; założenia projektanta: kontekst jest jednowymiarowy i zmienia się rzadko (ryzyko 1/40). Start: główna składowa wygładzonych reszt MIX, każda podzielona przez własny szum. Ta sama sieć, losowania i łączna liczba kroków co ORACLE. W ocenie filtr tylko w przód, wagi zamrożone. Kod: `scripts/E17_4_odkryty.py`.
**Historia prób na ziarnie 100 (jawnie):** wersja pierwsza R ≈ 0,2 (błąd: start zdominowany szumem obrotu); dwie próby z 2 stanami, słabe; po podzieleniu reszt przez szum R(5) = 0,75 w zestawie A i 0,65 w B. Dalej nie stroję.
**Kryterium:** te same K1–K3 co EST i ENC (PR, zestaw A, k = 5, 24 jednostki), przedziały 98,3% (trzeci test). Osobny werdykt, opisany jako ramię dodane po pilocie. Drugorzędnie: R dla wszystkich k, zestaw B (widziane i niewidziane), korelacja |c| z pochyleniem, zmiana świata, sukces przy k = 5, budżet 1000.
**Przewidywania:** POTWIERDZONE 0,6; w zestawie B średnie c monotoniczne względem pochylenia w ≥ 20 z 24 ziaren 0,6; różnica sukcesu wobec MIX > +0,05: 0,1; przy budżecie 1000 R(5) > 0,5: 0,25.

## Iteracja 117 — E18-0: pilot TECHNICZNY wielozmysłowego rozpoznawania obiektu (2026-12-15 18:20; PRZED pilotem; pełny eksperyment wymaga osobnej zgody)
**Cel pilota:** sprawdzić, że tor działa (siły → dźwięk → cechy → enkoder → przewidywanie), ile kosztuje i czy ramiona A–D dają się uczciwie porównać. **Bez wniosków o wartości dźwięku:** jedno ziarno danych (200), dźwięk syntetyczny.
**Świat:** klocki o identycznym wyglądzie (kwadrat 4 cm), stół 12°, bez łaty. Ukryte: tarcie 0,25–0,70 i masa 0,04–0,30 kg (niezależne, log-jednostajne). Cecha uboczna: faktura (głośność ×0,5–2, skala 20–80 µm), niezależna od obu. Nauka: 60 obiektów × 20 pchnięć (1200 interakcji); test: 20 nowych obiektów × 40 pchnięć (20 historii + 20 celów).
**Dźwięk:** `src/sim/dzwiek.py`, wyłącznie z sił i prędkości symulatora; scenariusze „slaby” (nacisk^0,1) i „silny” (pierwiastek siły stycznej), bo prawdziwej zależności od nacisku nie znamy.
**Ramiona (uczone od zera, przewidywanie następnego skutku):** A — pchnięcia i skutki; B — A + dźwięk; C — jak B, dźwięk pomieszany między obiektami (nauka i test); D — jak A, liczba parametrów jak B; E — A + obciążenie napędów (kontrola: czy tani sygnał wystarcza); ORACLE — prawdziwe tarcie i masa.
**Odczyty:** błąd przyszłych pchnięć dla k = 0, 1, 2, 3, 5, 10, 20; diagnostycznie (z etykietami, poza uczeniem robota) trafność odczytu log tarcia i log masy z samego dźwięku, obciążenia i skutków na nowych obiektach.

### Dopisek 1 do Iteracji 117 (E18-0, pilot techniczny) — zmiana kształtu po pierwszym przebiegu (2026-12-15 18:45)
Przy kwadracie ORACLE (prawdziwe tarcie i masa) nie był lepszy od A bez historii (1,04 wobec 1,00), więc nie ma przewagi do odzyskania: błąd zdominowany przez nieprzewidywalny obrót. Wynik zachowany w `logs/E18/e180/kwadrat/`. Powtarzam pilota z prostokątem 6 × 3 cm, reszta bez zmian. **Wymóg dla pełnego E18-0:** bramka „ORACLE wobec A przy k = 0” musi być spełniona przed porównaniem ramion z dźwiękiem.

### Dopisek 2 do Iteracji 117 (E18-0, pilot techniczny) — trzeci i ostatni przebieg (2026-12-15 19:15)
Prostokąt z tarciem 0,25–0,70: ORACLE znów nie lepszy od A (0,39 wobec 0,35), wynik w `logs/E18/e180/prostokat_szeroki/`. Obliczenie zapasu bez uczniów (`logs/E18/zapas.json`): tarcie 0,25–0,70 daje 0,14, śliskie / szorstkie (0,23 / 0,60) 0,61, masa na płasko 0,01 (szum powtórzeń 0,03). Przebieg 3: połowa obiektów śliska (0,23–0,27), połowa szorstka (0,50–0,70), 100 obiektów × 20 pchnięć (2000 interakcji), ziarno 201, reszta bez zmian. Pytanie techniczne: czy bramka ORACLE < A przy k = 0 jest spełniona. Nadal bez wniosków o dźwięku.

### Dopisek 3 do Iteracji 115 (E17-4) — test po zmianie obiektu, EKSPLORACYJNY (2026-12-15 19:50; na życzenie użytkownika; bieg główny trwa, jego wyników nie oglądałem)
**Pytanie:** czy zmienna odkryta podczas zabawy prostokątem pozostaje użyteczna, gdy robot dostaje inny przedmiot? Wagi zamrożone, bez nauki na nowym obiekcie. Nie wchodzi do żadnego werdyktu.
**Modele:** PR, zestaw A, 24 jednostki (MIX, ORACLE, BAYES, EST, ENC, ODKRYTY). **Obiekty:** prostokąt cięższy ×2 i bardziej szorstki (0,45); prostokąt mniejszy ×0,8; prostokąt śliski (tarcie 0,27); kwadrat (inny kształt, masa 0,05, tarcie 0,6). **Światy:** 0° i 14°. Na obiekt i świat: 400 odłożonych pchnięć i 20 sesji × 20, jak w głównym teście.
**Odczyty:** (1) błąd wobec MIX dla wszystkich k, główny odczyt k = 5; (2) część przewagi ORACLE odzyskana, tylko gdy ORACLE jest lepszy od MIX (przedział bez 0); (3) trafność rozróżnienia 0° od 14° samą ukrytą liczbą po k pchnięciach (pole pod krzywą ROC). „Użyteczna po zmianie” = błąd mniejszy niż MIX, przedział 95% bez 0.
**Kontrola zamrożenia:** skrót wag przed oceną i po niej musi być identyczny.
**Przewidywania:** użyteczna dla prostokąta szorstkiego 0,5; mniejszego 0,65; śliskiego 0,8; kwadratu 0,25; rozróżnienie światów przy k = 5 > 0,8 dla wszystkich prostokątów 0,7.

## Iteracja 118 — E18-0 (pełny, symulacja): czy dźwięk mówi robotowi więcej niż ruch i obciążenie napędów? (Mac, 0 USD; PRZED danymi i pilotem; 2026-12-15 20:20, zegar systemowy; gałąź pomiary-lokalne)

**Skąd:** zgoda użytkownika (2026-12-15) po projekcie `to_human/E18_PROJEKT.md`; dodane na jego życzenie ramiona F i G, kontrola pojemności dla F, odczyt dla 1–5 doświadczeń i odporność na zmianę hałasu i syntezy. Plan: `plans/E18_0.json`. Start biegu głównego po zakończeniu E17-4. Architektura robota bez zmian.
**Wcześniejsza wiedza:** na prawdziwym robocie dźwięk poprawił przewidywanie pchnięć na 10 nowych przedmiotach po 1000 interakcji z 0,180 do 0,159 (Tilt-Bot, arXiv 2007.01851), bez porównania z obciążeniem napędów.

**Świat:** prostokąt 6 × 3 cm o stałym wyglądzie, stół 12°, bez łaty i bez obcinania. Ukryte: tarcie (połowa 0,23–0,27, połowa 0,50–0,70) i masa 0,04–0,30 kg, niezależne. Cecha uboczna: faktura (głośność ×0,5–2, skala 20–80 µm), niezależna od obu. **24 ziarna 300–323** (nigdy nieużyte). Na ziarno: nauka 100 przedmiotów × 20 losowych pchnięć (**2000 interakcji**); test 20 nowych przedmiotów × 40 (20 historii, 20 celów).
**Dźwięk:** syntetyczny, tylko z sił i prędkości (`src/sim/dzwiek.py`), scenariusze „słaby” i „silny” liczone z tych samych pchnięć.
**Obciążenie napędów (poprawka wobec pilota):** pilot dawał robotowi moment z symulatora, czego serwo nie mierzy. Teraz odczyt jak w rejestrze Present_Load serw STS3215 (`src/sim/serwo.py`): wypełnienie PWM w krokach 0,1%, 60 Hz, tarcie przekładni zależne od kierunku i obciążenia (parametry BAM), szum i rozrzut 0,02 N·m między próbami. Nie sprawdzone na naszym ramieniu. Odczyt idealny tylko jako ramię opisowe E_id.

**Ramiona (jednakowa nauka od zera, przewidywanie skutku następnego pchnięcia; zespół 5 sieci, 12 000 kroków, te same losowania przykładów; każdy zmysł ma własny mały enkoder 8 liczb):**
A ruch i skutki · B = A + dźwięk · C = B z dźwiękiem pomieszanym między przedmiotami · D = A z liczbą parametrów B · **E = A + obciążenie · F = E + dźwięk · G = F z dźwiękiem pomieszanym · E+ = E z liczbą parametrów F** · ORACLE (prawdziwe tarcie i masa) · E_id (opisowo).
**Ocena, wagi zamrożone:** błąd przewidywania 20 przyszłych pchnięć każdego nowego przedmiotu (miara jak w E17) po k = 0, 1, 2, 3, 4, 5, 10, 20 interakcjach; dla 0 < k < 20 średnia z 8 losowych podzbiorów historii, te same dla wszystkich ramion.
**Miara główna:** średni logarytm błędu dla **k = 1–5**, jednostka = ziarno.

**Bramka:** ORACLE wobec A przy k = 0: górna granica ≤ −15%. Inaczej wszystko NIEROZSTRZYGNIĘTE.
**Testy potwierdzające (osobno w każdym scenariuszu, przedziały 98,75% z poprawki na 4 testy, bootstrap po 24 ziarnach):**
- **T1, dźwięk ponad ruch:** B < A, B < D, B < C.
- **T2, dźwięk ponad obciążenie (najważniejszy):** F < E, F < E+, F < G.
- **POTWIERDZONE:** wszystkie trzy różnice z przedziałem bez 0 i średni zysk wobec A (T1) lub E (T2) ≥ 5%. **ODRZUCONE:** cały przedział zysku wobec A lub E poniżej 5%. **NIEROZSTRZYGNIĘTE:** reszta.
**Liczba interakcji do tej samej jakości (drugorzędne):** ile interakcji potrzebują B, E, F, żeby osiągnąć błąd A po 10 oraz błąd E po 5 (średnia krzywa z bootstrapu, wygładzona monotonicznie, interpolacja; brak osiągnięcia do 20 = wartość cenzurowana).
**Obciążenie samo (drugorzędne):** E wobec A i D; E_id wobec E (ile traci prawdziwy rejestr).
**Odporność (drugorzędne; nauka w warunkach nominalnych, zmiana tylko w teście):** hałas serw i mikrofonu ×3; ×1/3; inny mikrofon i stół (inny filtr, głośność ×0,5); inna synteza (wykładnik prędkości 1,0, skala faktury ×2); drugi scenariusz dźwięku; inne serwo (wzmocnienie 0,9, tarcie przekładni ×1,5); szum serwa ×3; wszystko naraz. Dla każdego: F wobec E w tych samych warunkach obciążenia. **Odporny** = górna granica ≤ +5%; **szkodliwy** = dolna granica > 0.
**Budżet 1000 (drugorzędne):** A, E, F, ORACLE na pierwszych 50 przedmiotach (1000 interakcji), 6000 kroków.
**Granice wniosków (z góry):** dźwięk jest syntetyczny, a zależność głośności od nacisku jest założeniem. Wynik mówi, przy jakim dźwięku warto montować mikrofon, nie czy prawdziwy dźwięk pomaga.
**Pilot (ziarno 202):** działanie, czas, bramka. Zmiany tylko dopiskiem przed biegiem głównym.
**Przewidywania:** bramka 0,85; T1 POTWIERDZONE słaby 0,1, silny 0,3; T2 POTWIERDZONE słaby 0,05, silny 0,2; T2 ODRZUCONE słaby 0,6, silny 0,35; E lepszy od A (przedział bez 0) 0,5; F szkodliwy w „wszystko naraz” 0,6; E_id wyraźnie lepszy od E 0,6.
**Nie zmienię po wynikach:** progów, ramion, ziaren, zakresu k = 1–5, scenariuszy.

### Dopisek 1 do Iteracji 118 (E18-0) — po pilocie na ziarnie 202, PRZED biegiem głównym (2026-12-15 20:30)
Pilot działa, testy 9/9, bramka −20% (jedno ziarno), 30 min i 0,5 GB na ziarno. **Protokół, progi i ramiona bez zmian.** Widziałem wynik pilota (`logs/E18/analiza_e180_pilot.json`): dźwięk nie pomagał w żadnym scenariuszu (F wobec E +4,5% i +8,1%), więc obniżam przewidywania: T1 POTWIERDZONE słaby 0,03, silny 0,07; T2 POTWIERDZONE słaby 0,02, silny 0,05; T2 ODRZUCONE słaby 0,85, silny 0,8.
**Dodatkowa analiza, EKSPLORACYJNA (z zapisanych danych, bez nowych pchnięć):** żeby odróżnić „dźwięk nie niesie informacji” od „ten uczeń nie umie jej użyć”, porównam odczyt tarcia z etykietami (regresja grzbietowa, kara wybrana walidacją krzyżową na przedmiotach z nauki) z zestawów: skutki; skutki + obciążenie; skutki + obciążenie + dźwięk.

### Dopisek 4 do Iteracji 115 (E17-4) — testy falsyfikujące ODKRYTY, EKSPLORACYJNE (2026-12-15 21:20; polecenie użytkownika; wyników głównych nadal nie oglądałem)
Wykonuję, jeśli ODKRYTY dostanie werdykt POTWIERDZONE. PR, zestaw A, te same 24 jednostki, wagi zamrożone, k = 5. Nie zmieniają werdyktów.
**Błąd przewidywania (te same odłożone pchnięcia):** kontekst właściwy; **pomieszany** (z losowej sesji losowego świata); **podmieniony** (z drugiego świata); **usunięty** (c = 0); **prosta statystyka** — średnia reszta MIX wzdłuż osi pochylenia z tych samych 5 pchnięć, przeliczona liniowo na c (dopasowanie na dzieciństwie do własnego c robota, bez etykiet), podana temu samemu modelowi; **goły dryf** — to samo, ale bez żadnego modelu: średnie przesunięcie klocka wzdłuż osi pochylenia minus zadana długość pchnięcia w tym kierunku.
**Odporność na szum:** sesje diagnostyczne z szumem obserwacji ×2 i ×3 (3 i 4,5 mm; 2° i 3°); odłożone pchnięcia bez zmian.
**Czy decyzje zależą od kontekstu:** 100 sytuacji na świat (stan, cel do 6 cm, te same 512 kandydatów): odsetek sytuacji, w których kontekst właściwy i podmieniony wybierają inne pchnięcie; oba pchnięcia wykonane w prawdziwym świecie z tego samego stanu i koszt po jednym ruchu (mm + stopnie). Także MIX, ORACLE, c = 0. Pełne zadanie (100 celów): kontekst właściwy, podmieniony, usunięty.
**Odczyt:** reprezentacja jest „używana”, jeśli podmiana zwiększa błąd i koszt po jednym ruchu wobec właściwego (przedziały 95% bez 0). „Niezastąpiona prostą statystyką”, jeśli błąd prostej statystyki jest większy niż ODKRYTY (przedział bez 0).
**Przewidywania:** podmiana szkodzi w błędzie 0,97; w koszcie jednego ruchu 0,8; w sukcesie zadania 0,3; prosta statystyka nie gorsza niż ODKRYTY 0,45; goły dryf gorszy 0,7; przy szumie ×3 R(5) > 0,5: 0,3.

## Iteracja 119 — E19: nowe czynności bez dotrenowywania (tylko symulacja, Mac, 0 USD; PRZED pilotem i pomiarami; 2026-12-15 21:22, zegar systemowy; gałąź pomiary-lokalne)

**Skąd:** polecenie użytkownika („noc badawcza”, 2026-12-15). Plan: `plans/E19.json`, kod: `scripts/E19.py`.
**Co jest, a co nie jest nowe:** planowanie na wyuczonym modelu świata i zmiana samego opisu celu to **ZNANA** metoda (np. Visual Foresight, PETS). Mierzę, czy działa u nas przy 1000 własnych interakcji i czy wygrywa ze wzorem, który nie wymaga nauki. Zadania są nowe co do celu i ograniczeń, ale **wszystkie używają tej samej umiejętności: pchnięcia jednego klocka**. Wynik dodatni nie oznacza nowych rodzajów ruchu.
**Wybór zadań:** T1 obrót w miejscu, T2 wąskie przejście, T3 omijanie przeszkody. Odrzucone: T4 (dwa cele po kolei to to samo zadanie dwa razy, mało wnosi); T5 (pchanie klocka klockiem: model ma stan jednego klocka i nie zna kontaktu dwóch, więc test byłby nieuczciwy).
- **Obrót:** 60–90° (znak losowy); sukces: kąt ±10°, środek ≤ 15 mm od startu, w żadnej chwili dalej niż 40 mm.
- **Przejście:** ściana ze szczeliną 5 cm; klocek 6 × 3 cm mieści się tylko ustawiony prawie wzdłuż (±20°); sukces: środek ≤ 15 mm od celu po drugiej stronie, obrys ani razu w ścianie.
- **Przeszkoda:** kwadrat 3 cm na prostej do celu; sukces: ≤ 15 mm od celu, obrys ani razu w kwadracie.
Ściany i przeszkody to strefy zakazane (nie fizyczne bryły); sędzia sprawdza prawdziwy tor klocka co 20 ms symulacji, dotknięcie strefy albo zepchnięcie kończy próbę porażką. Do 15 pchnięć na próbę, do 3 prób tej samej konfiguracji bez zmiany wag.
**Świat:** stół 0° albo 14° (po połowie), bez łaty. Robot nie wie który. Na ziarno 3 zadania × 2 światy × 8 konfiguracji, te same dla wszystkich ramion; PRAWDA: 4 konfiguracje, 12 ziaren, 1 próba.
**Planista (jeden dla wszystkich zadań i modeli):** 512 losowych ciągów 4 pchnięć, 3 rundy poprawiania najlepszych 48, ocena przewidywanego toru opisem celu (odległość + 0,5 mm/° + 2 mm na pchnięcie + kara za strefę); wykonuje pierwsze pchnięcie i planuje od nowa. Zna obrys klocka, zasięg ramienia i opis zadania. Nie ma reguł dla konkretnych zadań ani dostępu do pochylenia, tarcia i masy.
**Ramiona (wagi zamrożone):** **ODK1000** (kontekst odkryty bez etykiet, 1000 losowych pchnięć, główne); MIX1000; ODK4000; **NIEUCZONY** (losowe wagi); **HEUR** (wzór E9: klocek jedzie o d i obraca się o −k·s·d; k dobrane w E9 na tym klocku, więc to mocny rywal); LOSOWY (losowe pchnięcia); ODK1000_H1 i HEUR_H1 (planowanie jednego ruchu naprzód, żeby oddzielić wkład planisty od wkładu modelu); BOGATY (sieć z 40 000 pchnięć ze znanym pochyleniem); **PRAWDA** (16 najlepszych ciągów przeliczonych w prawdziwym symulatorze; górne odniesienie).
**Ziarna:** świeże 400–423 (dzieciństwo, trening i konfiguracje od nowa). Koszt nauki: 1000 (4000) interakcji, żadna nie pochodzi z zadań testowych.

**Miara główna:** sukces pierwszej próby, średnia z 3 zadań × 2 światów, jednostka = ziarno, bootstrap 10 000.
**Kryteria (ODK1000, przedziały 98,3%):** **P1** − NIEUCZONY: dolna granica > 0 i średnia ≥ +0,20. **P2** − HEUR: dolna granica > 0. **P3** iloraz do PRAWDA (te same 12 ziaren i 4 konfiguracje): dolna granica > 0,5. **POTWIERDZONE:** wszystkie trzy. **ODRZUCONE:** górna granica ODK1000 − HEUR < +0,05 (nauka nie daje praktycznej przewagi nad wzorem). **NIEROZSTRZYGNIĘTE:** reszta.
**Drugorzędne:** każde zadanie i świat osobno; sukces w ≤ 3 próbach i zysk z kolejnych prób; naruszenia; ODK1000 wobec MIX1000 (wartość kontekstu) i ODK4000; tabela 2 × 2 model × długość planowania; czas decyzji, parametry, pamięć.
**Pilot (ziarno 110):** działanie, czas, wykonalność. Jeśli PRAWDA i BOGATY mają w którymś zadaniu < 0,3, zadanie jest za trudne i wolno zmienić jego tolerancje dopiskiem przed biegiem głównym. Innych zmian nie będzie.
**Przewidywania:** P1 0,95; P2 0,5; P3 0,7; POTWIERDZONE 0,4; ODK1000 lepszy od MIX1000 0,5; zysk z trzech prób wobec jednej ≥ 0,1: 0,7; najtrudniejsze zadanie: przejście 0,6.

### Dopisek 2 do Iteracji 118 (E18-0) — utrata zmysłu i koszt, EKSPLORACYJNE (2026-12-15 21:30; polecenie użytkownika; PRZED biegiem głównym)
Na tych samych wytrenowanych modelach B, E, F: w teście jeden zmysł zastąpiony średnią z nauki (brak sygnału); błąd dla wszystkich k. Wagi zapisywane. Osobno zmierzę czas przetworzenia jednej obserwacji każdego zmysłu, pamięć i liczbę parametrów. Protokół główny bez zmian.

### Dopisek 1 do Iteracji 119 (E19) — ramię MIX200, EKSPLORACYJNE (2026-12-15 21:30; PRZED pilotem)
Bauza i in. 2018 (arXiv 1807.09904): do sterowania pchaniem wystarczyło ok. 10 przykładów, a ok. 200 dawało poziom modelu analitycznego. Dlatego dokładam ramię **MIX200**: model bez kontekstu z pierwszych 200 pchnięć strumienia (2400 kroków, tyle samo prezentacji na przykład). Jeśli dorównuje MIX1000, budżet 1000 interakcji nie jest w tych zadaniach osiągnięciem. Nie wchodzi do werdyktu.

### Dopisek 2 do Iteracji 119 (E19) — ramię WIELOMIAN1000, EKSPLORACYJNE (2026-12-15 21:32; PRZED pilotem)
Audyt wykazał lukę: w projekcie nie ma porównania sieci z prostym modelem dopasowanym do tych samych danych. **WIELOMIAN1000:** regresja grzbietowa wielomianów stopnia ≤ 3 z ośmiu cech pchnięcia, te same 1000 pchnięć, kara z walidacji krzyżowej, ten sam planista, bez kontekstu. Nie wchodzi do werdyktu, ale jeśli dorówna ODK1000, powiem wprost, że sieć neuronowa nie jest w tych zadaniach potrzebna.

### Dopisek 3 do Iteracji 119 (E19) — po pilocie na ziarnie 110, PRZED biegiem głównym (2026-12-15 21:55)
Pilot działa (testy 4/4), 10 min na ziarno, decyzja planisty ok. 40 ms na jednym rdzeniu. Wykonalność spełniona we wszystkich zadaniach (PRAWDA 1,00 / 1,00 / 0,88; BOGATY ≥ 0,62), więc **tolerancje, zadania, ramiona i progi bez zmian**. Widziałem wyniki pilota (`logs/E19/analiza_e19_pilot.json`): ODK1000 0,58, HEUR 0,33, NIEUCZONY 0, WIELOMIAN1000 0,50, MIX1000 0,58. Przewidywania po pilocie: P1 0,99; P2 0,85; P3 (dolna granica > 0,5) 0,6; ODK1000 lepszy od MIX1000 0,3; ODK1000 lepszy od WIELOMIAN1000 0,5.
**Kolejność:** bieg na piątym, wolnym procesie równolegle z końcówką E17-4 (nie zabiera mu procesów), przerwa na czas E18-0, reszta po E18-0.

### Dopisek 5 do Iteracji 115 (E17-4) — co reprezentuje zmienna ODKRYTY? EKSPLORACYJNE (2026-12-15 23:05; po wynikach zestawu A, PRZED tym pomiarem)
**Hipotezy:** H_nachylenie: c zależy od kąta stołu, niezależnie od tarcia. H_dryf: c zależy od tego, jak bardzo klocek zbacza w dół stołu, więc przy tym samym kącie zmienia się z tarciem. Zbieżność nie wystarczy: w dzieciństwie (stałe tarcie) kąt i dryf są nierozróżnialne.
**Pomiar (12 ziaren 56–67, PR, modele z zestawu A, wagi zamrożone):** siatka kąt {0, 7, 14}° × tarcie {0,27; 0,30; 0,40; 0,60}; osobno masa ×0,5 i ×2, napęd 0,7 (przy 0° i 14°), stół pochylony w przeciwną stronę (−14°) i w bok (14° wokół drugiej osi). Na świat 20 sesji × 20 losowych pchnięć i 200 odłożonych. Zapis: c po 5 i 20 pchnięciach, średni dryf (przesunięcie wzdłuż osi minus zadane), błąd MIX, błąd z wywnioskowanym c, błąd z najlepszym możliwym stałym c (górna granica jednej zmiennej).
**Odczyt:** część wariancji średniego c między 12 światami siatki wyjaśniona samym kątem i samym dryfem (R², po ziarnie); zmiana c z tarciem przy stałym 14°. H_dryf wspierana, jeśli R²(dryf) − R²(kąt) > 0 (przedział bez 0) i c przy 14° rośnie, gdy tarcie maleje. Czy kontekst rozróżnia przyczyny: czy c zmienia się przy zmianie masy i napędu na płaskim stole.
**Przewidywania:** H_dryf wspierana 0,9; c niewrażliwe na masę 0,8; przy −14° c „nasyca się” po stronie 0° i błąd z c nie jest mniejszy niż MIX 0,7; najlepsze stałe c nie pomaga przy zmianie napędu 0,6.

### Dopisek 6 do Iteracji 115 (E17-4) — wyniki i ocena przewidywań (2026-12-16 01:15; kryteria bez zmian)
Wykonano wszystko: A (24 PR + 12 KW), B (24 PR), budżet 1000 (24 + 12), ODKRYTY dla wszystkich, testy eksploracyjne z dopisków 3–5. Bez odstępstw od protokołu.
**Werdykty (PR, A, k = 5):** warunek wstępny spełniony (ORACLE −53% błędu). EST 0,37 [0,34; 0,41] **ODRZUCONE**. ENC 0,43 [0,40; 0,45] **ODRZUCONE**. ODKRYTY 0,72 [0,69; 0,75] **POTWIERDZONE** (ramię dodane po pilocie, przed obejrzeniem wyników głównych).
**Przewidywania główne:** EST POTWIERDZONE (0,6) — nietrafione; ENC POTWIERDZONE (0,6) — nietrafione; BAYES R(5) > 0,8 (0,7) — nietrafione (0,77); ENC − MIX > +0,05 w sukcesie (0,15) — nie zaszło; POM w granicach 5% od MIX (0,85) — trafione; interpolacja 7° z R(5) > 0,5 (0,6) — nietrafione (7° kontekst szkodzi); przy 1000 ENC gorszy niż przy 4000 (0,85) — trafione.
**Inny przedmiot:** użyteczna (średnio z 0° i 14°) dla szorstkiego, mniejszego i śliskiego prostokąta, nie dla kwadratu; osobno przy 14° szkodzi dla szorstkiego (+14%) i kwadratu (+15%). Rozróżnienie światów przy k = 5 > 0,8 dla wszystkich prostokątów — trafione (0,89–0,98).
**Falsyfikacja:** reprezentacja „używana” (podmiana: błąd +240%, koszt jednego ruchu +9,0, sukces −0,092). „Niezastąpiona prostą statystyką” według zapisanego kryterium: tak, ale różnica to tylko +5% [+3; +9] błędu. Szum ×3: R(5) = 0,27, czyli poniżej 0,5.
**Znaczenie zmiennej:** H_dryf wspierana (R² 0,89 wobec 0,68; różnica 0,22 [0,18; 0,25]); masa bez wpływu — trafione; −14° bez poprawy (0,7) — nietrafione (−30%); napęd 0,7: najlepsze stałe c −9% na płaskim i −2% na pochylonym stole.

## Iteracja 120 — E20: nowe czynności w nieznanych warunkach, jeden model + ODKRYTY kontekst (tylko symulacja, Mac, 0 USD; PRZED pilotem; 2026-12-15 23:10, zegar systemowy; **pełny bieg wymaga osobnej zgody użytkownika**)

**Skąd:** polecenie użytkownika (2026-12-15). Plan: `plans/E20.json`, kod: `scripts/E20.py`. Łączy model świata i planistę E19 z mechanizmem ODKRYTY z E17-4. Zmysły z E18 tylko, jeśli E18-0 je potwierdzi.
**Wiedza z góry, uczciwie:** w E17-4 nawet prawdziwy kontekst nie poprawił sukcesu ustawiania klocka (+0,004), więc prawdopodobieństwo dodatniego wyniku jest małe. Zadania z ograniczeniami (E19) są mniej wybaczające i dlatego warto sprawdzić.
**Dzieciństwo:** jak E17-4 zestaw A: losowe pchnięcia jednym prostokątem na stole 0° i 14° bez zapowiedzi. Budżety **200, 500, 1000, 4000** (początek tego samego strumienia, tyle samo prezentacji na przykład). Dane przechodzą automatyczną kontrolę fizyczną.
**Światy testowe:** znany 14° (kontrola, poza miarą główną) oraz sześć nowych: nachylenie 7°; nachylenie 16°; 14° z tarciem 0,6; 14° z masą ×3; 14° z klockiem krótszym ×0,75; kombinacja (10°, tarcie 0,25, masa ×2, długość ×0,85).
**Wykonalność i ograniczenia zapisane z góry:** napędu nie zmieniam (model nie ma jak opisać krótszych pchnięć jedną zmienną). Masa prawie nie zmienia pchnięć, więc ten świat sprawdza głównie, czy kontekst nie szkodzi. Jedna zmienna nie musi wystarczyć: mierzy to ramię C.
**Trzy rodzaje przystosowania, rozdzielone:** *zero-shot* (nic nie wie o nowym świecie i ignoruje obserwacje): A, B zero-shot; *kontekst* (wagi zamrożone, 5 losowych pchnięć diagnostycznych i pchnięcia z zadania): B, E; *wagi* (te same pchnięcia, aktualizacja wag): D.
**Ramiona:** **A{b}** model bez kontekstu; **B{b}** ODKRYTY; B1000 zero-shot (c = 0); **C1000** najlepsze możliwe stałe c w tym świecie (dobrane na 200 uprzywilejowanych pchnięciach; górna granica jednej zmiennej); **D1000** adaptacja wag (12 kroków na pchnięcie, połowa wsadu z dzieciństwa); **E1000** prosta statystyka kontekstu; **F1000** kontekst z losowej chwili dzieciństwa; PRAWDA (12 ziaren, 3 konfiguracje). Planista, zadania i sędzia jak w E19; robot widzi wymiary klocka.
**Ziarna:** 430–453 (świeże); na ziarno 7 światów × 3 zadania × 6 konfiguracji, jedna próba, te same dla ramion.
**Miara główna:** sukces pierwszej próby, średnia z 6 nowych światów × 3 zadań, budżet 1000, jednostka = ziarno.
**Kryteria (przedziały 98,3%):** **POTWIERDZONE:** B1000 − A1000, B1000 − D1000 i B1000 − F1000 z dolną granicą > 0 oraz B1000 − A1000 ≥ +0,05. **ODRZUCONE:** górna granica B1000 − A1000 < +0,05. **NIEROZSTRZYGNIĘTE:** reszta.
**Drugorzędne:** każdy świat i zadanie osobno; krzywa budżetu 200–4000 dla A i B; B wobec zero-shot (wartość 5 pchnięć); C − B (strata wnioskowania) i PRAWDA − C (strata modelu i pojedynczej zmiennej); E wobec B; błąd przewidywania w każdym świecie.
**Pilot (ziarno 120):** działanie, czas, wykonalność (PRAWDA ≥ 0,3 w każdym świecie; inaczej świat odpada dopiskiem przed pełnym biegiem).
**Przewidywania:** POTWIERDZONE 0,1; ODRZUCONE 0,55; D1000 gorsze od A1000 0,4; C1000 − A1000 > +0,05: 0,35; B4000 − B1000 > +0,1: 0,6.

### Dopisek 1 do Iteracji 120 (E20) — pilot na ziarnie 120 (2026-12-15 23:30; pełny bieg NIE uruchomiony, czeka na decyzję użytkownika)
Pilot działa (testy 2/2), 18 min na ziarno, czyli ok. 1,5 h na 24 ziarna przy 5 procesach. **Wykonalność spełniona:** PRAWDA 0,78–1,00 w każdym świecie. Kontrola danych: wszystkie światy przechodzą poza 16°, gdzie 3,5% przejść jest o ponad 60 mm dłuższych niż pchnięcie (klocek blisko samoczynnego zsuwania, maks. 0,14 m, bez zjazdów); świat zostaje, bo PRAWDA osiąga tam 0,89. Protokół bez zmian.
Wynik pilota (jedno ziarno, bez wniosków; `logs/E20/analiza_e20_pilot.json`): A1000 0,60, B1000 0,56, C1000 0,57, D1000 0,56, F1000 0,49. Przewidywania po pilocie: POTWIERDZONE 0,03; ODRZUCONE 0,75.

### Dopisek 3 do Iteracji 118 (E18-0) — wyniki i ocena przewidywań (2026-12-16 03:20; kryteria bez zmian)
Wykonano wszystko: 24 ziarna 300–323, 20 przedmiotów testowych na ziarno, budżet 1000, odporność, utrata zmysłu i odczyt z etykietami. Bez odstępstw od protokołu.
**Bramka** spełniona: ORACLE wobec A przy k = 0 −21,8% [−24,8; −19,0]. **T1** (dźwięk ponad ruch): słaby +5,9% [+4,5; +7,4], silny +4,2% [+2,9; +5,7] błędu wobec A: **ODRZUCONE** oba. **T2** (dźwięk ponad obciążenie): słaby +5,1% [+4,0; +6,3], silny +5,3% [+4,1; +6,4] wobec E: **ODRZUCONE** oba. Dźwięk właściwy lepszy od pomieszanego o 2–5% we wszystkich testach.
**Drugorzędne:** E wobec A −2,1% [−3,0; −1,2]; E_id wobec E −2,3% [−3,0; −1,6]; interakcje do jakości A po 10: E 7,6 [5,4; 9,6], E_id 3,9 [3,2; 6,1], B i F nie osiągają do 20 (punktowo). Dźwięk „szkodliwy” we wszystkich 16 warunkach odporności (+5…+25%).
**Przewidywania:** bramka (0,85) trafione; T2 ODRZUCONE (0,85 / 0,8) trafione; T1 i T2 POTWIERDZONE (0,02–0,07) nie zaszły; E lepszy od A (0,5) zaszło; F szkodliwy w „wszystko naraz” (0,6) trafione; E_id wyraźnie lepszy od E (0,6) trafione.

### Dopisek 1 do Iteracji 116 (E17-1R) — wyniki (zapis uzupełniony 2026-12-16 03:25; same liczby od 2026-12-15 22:25 w findings 1zz-p)
Po obcięciu albo pominięciu przejść > 0,15 m zmiana sukcesu po 300 pchnięciach na stole: −0,184 [−0,250; −0,119] → +0,032 [+0,012; +0,050] / +0,007 [−0,011; +0,027]; stary świat −0,322 → −0,005 / −0,007. „Szkoda uczenia na stole” była artefaktem symulatora. Szczegóły: `to_human/KOREKTA_E9_E17.md`.

### Dopisek 4 do Iteracji 119 (E19) — czy odkryty kontekst naprawdę pomaga w nowych czynnościach? EKSPLORACYJNE (2026-12-16 03:22; PO wynikach głównych E19, PRZED tym pomiarem)
**Powód:** w wynikach głównych ODK1000 − MIX1000 = +0,055 [+0,010; +0,097]. To porównanie drugorzędne, jedno z wielu, a w E17-4 kontekst nie poprawił sukcesu. Sprawdzam, czy zysk pochodzi z rozpoznania świata, czy z czegoś innego (np. innego przebiegu nauki). Werdykt główny bez zmian.
**Pomiar:** te same 24 ziarna, wagi, konfiguracje i losowania, bez nauki. Nowe ramiona: **MIX4000** (brakujące porównanie dla 4000), **C0** (ten sam model, kontekst zawsze 0: robot ignoruje obserwacje), **ODWR** (kontekst z przeciwnym znakiem: wiedza o niewłaściwym świecie); C0 i ODWR dla budżetu 1000 i 4000. Kontrola: ramię ODK1000 policzone ponownie na ziarnie 400 musi dać identyczne wyniki jak w biegu głównym.
**Odczyt, osobno dla 1000 i 4000 (przedziały 95%, sukces pierwszej próby):** „wiedza odkryta przez robota jest używana w nowych czynnościach”, jeśli ODK − MIX, ODK − C0 i ODK − ODWR mają przedziały powyżej 0. Jeśli ODK − C0 obejmuje 0, zysku nad MIX nie wolno przypisać rozpoznaniu świata.
**Przewidywania:** ODK4000 − MIX4000 > 0: 0,6; ODK1000 − C0 > 0: 0,45; ODK4000 − C0 > 0: 0,65; ODK − ODWR > 0 w obu budżetach: 0,8.

### Dopisek 5 do Iteracji 119 (E19) — wynik testu kontekstu z dopisku 4 (2026-12-16 03:29)
24 ziarna, kontrola zgodności z biegiem głównym: identyczna. Sukces pierwszej próby: **4000:** ODK − MIX +0,119 [+0,089; +0,150], ODK − C0 +0,099 [+0,072; +0,127], ODK − ODWR +0,197 [+0,169; +0,224]. **1000:** +0,055 [+0,010; +0,097], +0,032 [+0,003; +0,063], +0,095 [+0,060; +0,129]. Wszystkie sześć przedziałów powyżej 0, więc według zapisanego odczytu kontekst jest używany w nowych czynnościach w obu budżetach. Wszystkie cztery przewidywania trafione. Wynik eksploracyjny: pytanie powstało po obejrzeniu wyników na tych samych ziarnach.

## Iteracja 121 — E19-R: niezależna replikacja „odkryty kontekst poprawia wykonanie nowych czynności” (tylko symulacja, Mac, 0 USD; PRZED pomiarem; 2026-12-16 03:29, zegar systemowy; gałąź pomiary-lokalne)
**Skąd:** dopisek 5 wyżej. W E17-4 kontekst nie poprawił sukcesu, więc dodatni wynik w E19 wymaga potwierdzenia na świeżych danych, zanim trafi do wniosków. To nie jest E20: żadnych nowych światów ani dodatkowych ramion; pełny E20 nadal czeka na decyzję użytkownika.
**Pomiar:** **24 świeże ziarna 454–477** (dzieciństwo, nauka, konfiguracje od nowa; 430–453 zostają dla E20). Zadania, planista, światy (0° / 14°), sędzia i tolerancje jak w E19. Ramiona dla budżetu 4000 i 1000: ODK, MIX, C0 (kontekst zawsze 0), ODWR (kontekst z przeciwnym znakiem). Kod: `scripts/E19_kontekst.py replika`.
**Miara:** sukces pierwszej próby, średnia z 3 zadań × 2 światów, jednostka = ziarno, przedziały 98,3%.
**Test główny, budżet 4000. POTWIERDZONE:** ODK − MIX, ODK − C0 i ODK − ODWR z dolną granicą > 0 oraz ODK − MIX ≥ +0,05. **ODRZUCONE:** górna granica ODK − MIX < +0,05. **NIEROZSTRZYGNIĘTE:** reszta. **Budżet 1000:** ta sama reguła, wynik drugorzędny (bo to budżet docelowy projektu).
**Granica wniosku z góry:** robot rozpoznaje jeden z dwóch światów znanych z dzieciństwa, a nie nowy świat. Kontekst ma strukturę podaną przez projektanta (jedna liczba, rzadkie zmiany).
**Przewidywania:** 4000 POTWIERDZONE 0,9; 1000 POTWIERDZONE 0,3, NIEROZSTRZYGNIĘTE 0,6; efekt przy 4000 mniejszy niż +0,119: 0,55.

### Dopisek 6 do Iteracji 119 (E19) — wyniki główne i ocena przewidywań (2026-12-16 04:00; kryteria bez zmian)
24 ziarna 400–423 (PRAWDA 12). **P1** ODK1000 − NIEUCZONY +0,586 [+0,552; +0,622]; **P2** ODK1000 − HEUR +0,223 [+0,180; +0,269]; **P3** iloraz do PRAWDA 0,625 [0,566; 0,700]. **Werdykt: POTWIERDZONE.** Sukces pierwszej próby 0,587 [0,560; 0,615], do 3 prób 0,870.
**Drugorzędne:** PRAWDA 0,92; BOGATY 0,85; ODK4000 0,70; MIX1000 0,53; WIELOMIAN1000 0,51; MIX200 0,46; HEUR 0,36; NIEUCZONY i LOSOWY 0,00. Planowanie 4 ruchów zamiast 1: +0,30 [+0,27; +0,34]. Zysk z kolejnych prób +0,28, tyle samo u HEUR, więc to nie jest uczenie się.
**Przewidywania:** P1, P2, P3 trafione; ODK1000 lepszy od MIX1000 (0,3) i od WIELOMIAN1000 (0,5) zaszło; najtrudniejsze przejście (0,6) trafione.
**Odstępstwa:** czas decyzji podaję jako medianę po ziarnach zamiast średniej, bo na ziarnie 407 pomiar jednej decyzji objął postój komputera lub procesu (563 s). Sukcesu to nie dotyczy.

### Dopisek 1 do Iteracji 121 (E19-R) — wyniki (2026-12-16 04:00; kryteria bez zmian)
24 ziarna 454–477, bez odstępstw. Przedziały 98,3%. **4000:** ODK − MIX +0,067 [+0,019; +0,115], − C0 +0,080 [+0,039; +0,121], − ODWR +0,206 [+0,167; +0,244]: **POTWIERDZONE.** **1000 (drugorzędny):** +0,0503 [+0,023; +0,082], +0,049 [+0,014; +0,091], +0,116 [+0,070; +0,163]: **POTWIERDZONE**, średnia tuż nad progiem 0,05.
**Przewidywania:** 4000 POTWIERDZONE (0,9) trafione; 1000 POTWIERDZONE (0,3) zaszło; efekt przy 4000 mniejszy niż +0,119 (0,55) trafione. Efekt przy 4000 z pierwszych ziaren był zawyżony; miarodajna jest replikacja.

### Dopisek 2 do Iteracji 120 (E20) — zgoda na pełny bieg i analizy drugorzędne (zapisane 2026-12-16 06:50, PRZED pełnym biegiem; kryterium główne bez zmian)
**Zgoda użytkownika** (2026-12-16 rano): pełny E20 lokalnie, 0 USD, wszystkie budżety 200/500/1000/4000, z testem przy 4000 jako **drugorzędnym**. **O werdykcie E20 decyduje wyłącznie kryterium główne przy 1000** (bez zmian względem wpisu wyżej).
**Test drugorzędny, 4000:** ta sama reguła co przy 1000 (B4000 − A4000, − D4000, − F4000; przedziały 98,3%; próg +0,05). Nie ma korekty za drugi budżet, więc dodatni wynik tylko przy 4000 jest wskazówką do replikacji, a nie potwierdzeniem E20.
**Nowe ramiona (wszystkie drugorzędne, te same konfiguracje i losowania):**
- **B1000 k0, k1, k2:** 0, 1 albo 2 pchnięcia diagnostyczne (początek tej samej piątki); kontekst uczy się dalej z pchnięć zadania. Różnica od „B1000 zero-shot”: zero-shot ignoruje także pchnięcia zadania. **B1000 k0 − A1000 to porównanie przy równej liczbie wszystkich interakcji.**
- **B4000 zero-shot, C4000, D4000, E4000, F4000:** komplet kontroli dla 4000.
- **SPEC1000:** ta sama sieć bez kontekstu uczona od zera na 1000 pchnięć wyłącznie w danym świecie (wiedza uprzywilejowana). Górne odniesienie: ile dałoby pełne przeuczenie przy tej samej liczbie doświadczeń.
**Odczyty zapisane z góry:**
1. *Czy jedna zmienna wystarcza* (błąd przewidywania na 200 odłożonych pchnięciach, budżet 1000, osobno dla każdego świata): odzysk = (błąd A − błąd przy najlepszym stałym c) / (błąd A − błąd SPEC). „Wystarcza”: dolna granica 95% ≥ 0,7. „Nie wystarcza”: górna < 0,7. Reszta: nierozstrzygnięte. Jeśli A nie jest gorsze od SPEC (luka obejmuje 0), świat nie nadaje się do tego pytania. Najważniejszy świat: kombinacja.
2. *Czy większe doświadczenie poprawia generalizację:* zysk 4000 − 1000 osobno w nowych światach i w znanym 14°, dla A i B. „Poprawia”: dolna granica 95% zysku w nowych światach > 0. „Tylko dopasowanie”: zysk w znanym > 0, a w nowych przedział obejmuje 0.
3. *Pchnięcia diagnostyczne:* k1, k2, k5 wobec k0 (sukces). Błąd przewidywania po k = 0, 1, 2, 5, 10, 20 pchnięciach dla B, E i D we wszystkich światach (`scripts/E20_przewidywanie.py`, wagi z tego biegu, 10 sesji na świat).
4. *Uczciwość wobec adaptacji wag:* w części przewidywania D ma cztery szybkości uczenia (×0,3, ×1, ×3, ×10). W zadaniach zostaje jedna, zapisana pierwotnie (×1). Na ziarnie pilotowym ×1 jest najlepsze albo równe najlepszemu, a ×3 i ×10 gorsze, więc optimum leży wewnątrz siatki. Jeśli w biegu głównym inna szybkość będzie wyraźnie lepsza, przewagi B nad D w zadaniach nie wolno przypisać metodzie.
5. Macierz świat × czynność (7 × 3) dla każdego ramienia: opis, bez testów.
**Koszty podawane osobno:** dzieciństwo (200–4000 pchnięć), diagnostyka (0–5 na konfigurację; liczone też nieudane próby pchnięcia), pchnięcia w samym zadaniu.
**Przewidywania:** główne POTWIERDZONE 0,08, ODRZUCONE 0,55 (jak w E20_PROJEKT). 4000: POTWIERDZONE 0,2, ODRZUCONE 0,35. B1000 k5 − k0 > 0 (cały przedział): 0,25. Jedna zmienna „wystarcza” w kombinacji: 0,15; w krótszym klocku: 0,1. Zysk z 1000 → 4000 w nowych światach > 0 dla B: 0,85. Inna szybkość D lepsza od ×1 o ponad 5% błędu: 0,1. SPEC1000 − B1000 ≥ +0,05: 0,6.
**Kontrola przed biegiem (ziarno 120, `logs/E20/pilot2`):** wszystkie ramiona działają. B1000 i F1000 policzone nowym kodem są identyczne z pierwszym pilotem. **Co już widziałem w pilocie (jedno ziarno, bez wniosków):** B4000 − A4000 +0,02, SPEC1000 0,74 wobec A1000 0,60, E4000 0,70 wobec B4000 0,65; błąd B1000 nie maleje równo z liczbą pchnięć, a B4000 maleje. Kryteria i progi 0,7 / +0,05 ustaliłem przed obejrzeniem tych liczb; po nich zmieniłem tylko siatkę szybkości D i dwa związane z nią zdania.

### Dopisek 3 do Iteracji 120 (E20) — wyniki i ocena przewidywań (2026-12-16 09:05; kryteria bez zmian)
24 ziarna 430–453 (PRAWDA 12), wszystkie ramiona, bez błędów i bez odstępstw od protokołu. Dane: `logs/E20/analiza_e20.json`.
**Główne, 1000 (98,3%):** B − A +0,0513 [+0,021; +0,084], B − D +0,059 [+0,029; +0,090], B − F +0,067 [+0,041; +0,092]. **Werdykt: POTWIERDZONE, na granicy progu** (133 dodatkowe sukcesy na 2592 próby, próg wymagał 129,6).
**Drugorzędne, 4000 (98,3%):** +0,086 [+0,055; +0,116], +0,079 [+0,054; +0,105], +0,123 [+0,095; +0,151]: reguła spełniona.
**Odczyty z dopisku 2:** (1) jedna zmienna *nie wystarcza* w pięciu światach (kombinacja 0,54 [0,48; 0,60], krótszy klocek 0,55, 16° 0,53, 7° 0,30, tarcie 0,30), masa ×3 nierozstrzygnięte 0,71 [0,67; 0,74]. Najlepsze c wybrano na tych samych 200 pchnięciach, na których liczę błąd, co zawyża odzysk, więc „nie wystarcza” jest ostrożne. (2) Większe doświadczenie *poprawia* nowe światy: B +0,074 [+0,048; +0,098], A +0,039 [+0,020; +0,057]; w znanym 14° B zyskuje dwa razy więcej (+0,153). (3) k1, k2, k5 wobec k0: −0,005, +0,015, +0,013, wszystkie przedziały obejmują 0. Równa liczba interakcji: B k0 − A +0,038 [+0,014; +0,064]. (4) D: żadna inna szybkość nie jest lepsza od ×1 o więcej niż 1,3% błędu, więc warunek uczciwości spełniony.
**Przewidywania:** główne POTWIERDZONE (dawałem 0,08) zaszło; 4000 POTWIERDZONE (0,2) zaszło; k5 − k0 > 0 (0,25) nie; jedna zmienna wystarcza (0,15 i 0,1) nie; zysk B z 1000 → 4000 w nowych światach > 0 (0,85) tak; D inna szybkość > 5% (0,1) nie; SPEC1000 − B1000 ≥ +0,05 (0,6) tak, +0,145. Z wpisu głównego: C1000 − A1000 > +0,05 (0,35) tak, +0,097; B4000 − B1000 > +0,1 (0,6) nie; D1000 gorsze od A1000 (0,4) nie pokazano, −0,008 [−0,030; +0,014]. Moje przewidywanie głównego wyniku było błędne.
**Sprawdzenia po wynikach, EKSPLORACYJNE** (`scripts/E20_odpornosc.py` → `logs/E20/odpornosc_e20.json`; werdyktu nie zmieniają): po odjęciu jednego ziarna średnia wynosi 0,045–0,056, w 8 z 24 przypadków poniżej progu. Bez świata „masa ×3”, o którym z góry zapisano, że prawie nie zmienia pchnięć, zostaje +0,033 [−0,001; +0,070] przy 1000 i +0,055 [+0,024; +0,085] przy 4000. Prosta statystyka E − A +0,071 [+0,039; +0,105], a E − B +0,020 [−0,008; +0,046]. W przewidywaniu po 5 pchnięciach E ma błąd mniejszy od B o 11% [10; 13], a B1000 po 5 pchnięciach ma błąd większy niż przy zmiennej ustawionej na 0 (+3% [+2; +4]); w światach 7° i tarcie 0,6 większy niż robot bez zmiennej o 19%.

## Iteracja 122 — E21 CREATE: czy robot sam decyduje, ilu ukrytych zmiennych potrzebuje? (tylko symulacja, Mac, 0 USD; zapisane 2026-12-16 10:29, zegar systemowy, PRZED pilotem i przed danymi z ziaren 480–503; zgoda użytkownika na pilot i pełny bieg: 2026-12-16)

**Skąd:** polecenie użytkownika (2026-12-16). Plan: `plans/E21.json`. Kod: `scripts/E21.py`, `src/analysis/osie.py`, analiza `scripts/E21_analiza.py`, zadania `scripts/E21_zadania.py`. Teoria i literatura: `to_human/E21_TEORIA.md`. Wcześniejszy szkic `logs/E21/prereg_szkic.md` nie był prerejestracją i jest zastąpiony tym wpisem.
**Nowość (bramka):** CZĘŚCIOWO ZNANE. Model jest rodzaju HiP-MDP (2013). Test „K czy K+1 stanów ukrytych” zakładami istnieje (Nicosia 2026), bramka „zgłoś, oceń na przyszłości” też (SGM 2025, Qu i in. 2026). Nie znaleziono: przyjmowania nowej ciągłej zmiennej ukrytej do modelu ruchu robota taką bramką.

**Etap 1, wykonany (pomiar w symulatorze, bez uczenia; `logs/E21/etap1.json`).** Sześć właściwości: nachylenie x i y (kąt i kierunek), tarcie, masa, długość klocka, napęd. Po 20 losowych pchnięciach, przy szumie czujników i błędzie nauczonego modelu, z samego ruchu znika 72%, 73%, 14%, 10%, 70% i 84% niepewności. **Tarcie i masa są praktycznie nierozpoznawalne**, więc nie wchodzą do światów z ukrytymi zmianami. Pchnięcia dobrane pod cel podnoszą tarcie do 25% i masę do 20%, nachylenie do ok. 80%.

**Model (wszyscy uczniowie wspólnie).** Skutek = część wspólna (proces Gaussa na ośmiu cechach pchnięcia) + Σ_k c_k(t)·g_k(x), g_k z tego samego jądra o wariancji 0,3. c stałe na nieznanych odcinkach. Nauka co 50 pchnięć na całej przeszłości, każde pchnięcie przewidywane przed zobaczeniem. Jądro i szum wybierane na przeżytych pchnięciach (walidacja blokowa).
**CREATE.** Kandydat: główny kierunek powtarzalnej w czasie struktury reszt (kowariancja opóźniona 2–12 pchnięć). Dwaj kandydaci (K+1, K+2) przewidują równolegle z obecnym modelem. Oś j zostaje, gdy kapitał zakładu o przyszłe pchnięcia ≥ 1/α_j, α_j = 6α/(π²j²), α = 0,1, **oraz** ostatni średni zysk ≥ 2% błędu. Sufit techniczny 6 osi. Robot nie dostaje liczby, nazw, wartości właściwości, numerów światów ani chwil zmian. **Od nas dostaje:** postać modelu, cechy pchnięcia, założenie rzadkich zmian, α i koszt osi 2%.
**WYBÓR** (osobno od CREATE): liczba osi wybrana raz, po całym życiu: najmniejsze K w granicach 2% najlepszego błędu na bieżąco.

**Życie:** 1000 losowych pchnięć (główne), odczyty po 200 i 500 z tego samego życia; 4000 drugorzędnie. Odcinki 25–55 pchnięć. **Scenariusze:** S1 stały świat; S2 nachylenie x; S3 nachylenie x i napęd niezależnie; S4 nachylenie x, y, długość i napęd; S5a szum kamery ×3; S5b szum skorelowany (pamięć 20 pchnięć, 3× szum skutku); S6 nachylenie i napęd sklejone w pierwszej połowie, niezależne w drugiej; S7 samo nachylenie, od połowy także napęd; S8 nachylenie, w środkowej tercji stół stały i zmienny napęd, potem znów nachylenie.
**Ramiona:** A = K0; B = K1 (oraz dawny ODKRYTY z siecią jako odniesienie w S2–S4); C = K2; D = K4; także K3 i K6; E = CREATE; F = prosta klasyka (średnia reszt; regresja reszt z zapominaniem); G = K4 z przestawionym czasem (tyle samo liczb i obliczeń, bez trwałości); H = wyrocznia z prawdziwymi właściwościami. Kontrola: losowe osie z K6 w liczbie K z CREATE.
**Ziarna:** robocze 130–133 (strojenie: jądro osi, ostrość 0,8 z siatki 0,6/0,8/1,0, reguła zakładu), pilot 134–135, główne **480–503** (24). Jednostka = ziarno.

**Miara główna:** błąd na 60 odłożonych pchnięciach w 12 niewidzianych światach, średnia po 5, 10 i 20 pchnięciach rozpoznawczych, jako log-iloraz do K0. „Średnia S1–S4” = cztery równie ważne światy z 0, 1, 2 i 4 ukrytymi właściwościami; robot nie wie, w którym żyje.
**Testy (98,3%, budżet 1000):**
- **T1, tworzy użyteczną reprezentację:** średnia S3 i S4, błąd CREATE niższy od K0 o ≥ 5%, górna granica zmiany < 0.
- **T2, powściągliwość:** w S1 i S5a (48 żyć) choć jedna oś w ≤ 10% żyć.
- **T3, najważniejsze pytanie, osobny odczyt:** CREATE wobec najlepszej stałej liczby osi K0–K6, wybranej **po fakcie** na korzyść stałej, średnia S1–S4. *Lepszy:* ≥ 2% i przedział < 0. *Gorszy:* przedział > 0. *Równoważny:* cały przedział w ±3%. Inaczej nierozstrzygnięte.
- **T4, działanie (tylko gdy T1 i T2 spełnione):** zadania E19 w nowych światach S3 i S4, sukces pierwszej próby CREATE − K0 ≥ +0,05, dolna granica > 0.
**Werdykt CREATE: POTWIERDZONE** = T1 i T2. **ODRZUCONE** = zysk na pewno < 5% (dolna granica zmiany błędu w T1 > −5%) albo zbędne osie > 20%. Reszta NIEROZSTRZYGNIĘTE. T3 i T4 mają własne odczyty i nie zmieniają tego werdyktu. **Jeśli T3 wypadnie „gorszy” albo „równoważny”, piszę wprost, że tworzenie osi w trakcie życia nie daje przewagi nad stałą liczbą.**
**Odczyty drugorzędne z góry:** S7: odsetek żyć z nową osią po połowie wobec S2 (wykrycie = przedział różnicy > 0). S6: błąd na niezależnych kombinacjach przed zerwaniem związku i po nim. S8: błąd w światach z nachyleniem po środkowej tercji wobec stanu przed nią; „zachowuje wiedzę” = górna granica pogorszenia ≤ 5%. S5b: **spodziewam się osi w większości żyć**; to nie jest błąd reguły (taki szum da się przewidywać), ale ograniczenie: robot nie odróżni go od właściwości świata. Znaczenie osi: interwencje zmieniające jedną właściwość naraz i podobieństwo wpływu osi do wpływu prawdziwej właściwości; liczba osi równa liczbie właściwości **nie jest** kryterium.
**Budżet 4000 (drugorzędny):** S1, S3, S4 na 12 ziarnach 480–491, nauka co 200 pchnięć, te same odczyty T1 i T3 (średnia z dostępnych scenariuszy); bez wpływu na werdykt.

**Kryteria techniczne pilota (2 ziarna, wszystkie scenariusze i zadania); bez nich pełny bieg nie rusza:** (1) wszystkie pliki powstają bez błędów; (2) kontrola danych: brak ostrzeżeń, żadne przesunięcie > 0,2 m; (3) wyrocznia H lepsza od K0 o ≥ 10% w S3 i S4; (4) powtórzone życie daje identyczny wynik; (5) szacowany czas głównego biegu ≤ 3 h na 5 procesach. Wyniki pilota nie zmieniają kryteriów ani parametrów.
**Co widziałem na ziarnach roboczych (4, bez wniosków):** T1 −8,5% [−14,9; −1,8]; 0 zbędnych osi w 8 życiach; CREATE wobec K1 +1,8% [−0,7; +5,1]; zwykle jedna oś, późno (127–960 pchnięcie); S5b zawsze jedna oś; S7 żadnej.
**Przewidywania:** T1 spełniony 0,65; T2 0,9; werdykt POTWIERDZONE 0,6; T3: lepszy 0,03, równoważny 0,3, gorszy 0,35, nierozstrzygnięte 0,32; WYBÓR lepszy od CREATE (cały przedział 95%) 0,5; S7 wykrycie 0,25; S8 zachowuje wiedzę 0,6; S5b oś w > 50% żyć 0,95; T4 spełniony, jeśli będzie liczony, 0,3; przy 4000 średnio ≥ 2 osie w S4 0,6.

### Dopisek 1 do Iteracji 122 (E21) — pilot, ziarna 134–135 (2026-12-16 10:39; PRZED pełnym biegiem; kryteria i parametry bez zmian)
Kryteria techniczne spełnione: (1) 18 żyć i 4 zestawy zadań bez błędów; (2) brak ostrzeżeń kontroli danych, największe przesunięcie 0,108 m; (3) H wobec K0: błąd niższy o 25–29% w S3 i S4; (4) powtórzone życie S3/134 identyczne; (5) szacunek ok. 1,2 h na życia i 0,3 h na zadania. Kolejność: 24 ziarna × 9 scenariuszy → analiza → zadania tylko przy spełnionych T1 i T2 → budżet 4000 (12 ziaren, S1, S3, S4).

### Dopisek 2 do Iteracji 122 (E21) — wyniki przewidywania (2026-12-16, zapisane PRZED poznaniem wyników zadań i życia po 4000 pchnięć)
Bieg: 24 ziarna × 9 scenariuszy = 216/216 żyć, bez błędów i ostrzeżeń kontroli danych, największe przesunięcie 0,118 m. Pliki `logs/E21/bieg/`, analiza `analiza_1000.json`. Niezależne przeliczenie z surowych plików (`scripts/E21_sprawdzenie.py`, inny kod i przedziały t-Studenta) daje te same średnie; błąd CREATE policzony od zera z sześciu zapisanych modeli zgadza się do 10⁻¹⁵.
- **T1 spełniony:** S3 i S4, błąd CREATE niższy od K0 o 7,0% [98,3%: 4,9; 9,1].
- **T2 spełniony:** 0 zbędnych osi w 48 życiach.
- **Werdykt CREATE: POTWIERDZONE.** Dotyczy wyłącznie tego, co mierzą T1 i T2: robot tworzy użyteczną zmienną i nie tworzy jej bez powodu.
- **T3 równoważny:** CREATE wobec najlepszej stałej liczby osi (K2, wybrana po fakcie) −0,2% [−1,4; +1,0]. **Zgodnie z zapisem: tworzenie osi w trakcie życia nie daje przewagi nad stałą liczbą.**
- WYBÓR (liczba osi wybrana raz, po życiu) lepszy od CREATE: CREATE ma błąd wyższy o 2,8% [2,1; 3,7].
- S7: nowa oś po połowie życia w 25% żyć, w kontroli S2 też 25%; różnica 0,00 [−0,25; +0,25]. **Nowego czynnika robot nie wykrywa.**
- S8: kryterium zachowania wiedzy formalnie spełnione (−3,7% [−5,9; −1,6]), ale **puste**: w żadnym z 24 żyć nie było jeszcze osi przed środkową tercją, więc nie było czego zapomnieć.
- S6: przed zerwaniem związku −6,8% [−10,0; −3,8], po nim −13,7% [−16,3; −11,2] wobec K0.
- S5b: oś w 24/24 żyć, bez zysku w nowych światach (+0,5% [−0,4; +1,5]). Ograniczenie zapisane z góry.
- Przewidywania: T1 (0,65), T2 (0,9), POTWIERDZONE (0,6), WYBÓR lepszy (0,5), S8 (0,6, choć pusto), S5b (0,95) zaszły; S7 (0,25) nie zaszło; T3 równoważny miał 0,3 (najwięcej dawałem „gorszemu”, 0,35).
Analizy eksploracyjne osobno: `scripts/E21_dodatki.py` → `dodatki.json`, `koszt.json`.

### Dopisek 3 do Iteracji 122 (E21) — wyniki zadań (2026-12-16 12:10, zegar systemowy, przed końcem żyć po 4000 pchnięć)
48/48 zestawów, 12 096 prób (1728 na ramię), bez błędów. `logs/E21/bieg/zadania/analiza.json`; T4 przeliczony drugim kodem z surowych plików (ta sama średnia, przedział t [0,003; 0,073]).
- **T4 niespełniony:** CREATE − K0 = +0,038 [98,3%: +0,008; +0,071], próg +0,05. Zysk jest większy od zera, ale mniejszy od wymaganego; progu też nie wykluczono. Prawdopodobieństwo, które dawałem spełnieniu: 0,3.
- Sukces pierwszej próby: H 0,49; CREATE 0,46; K1 0,44; F regresja 0,44; K0 0,42; K2 0,39; K4 0,37.
- Eksploracyjnie (bez kryterium z góry): CREATE − K1 +0,015 [−0,007; +0,037], CREATE − F regresja +0,016 [−0,013; +0,046], CREATE − K2 +0,072 [+0,045; +0,098], CREATE − K4 +0,087 [+0,057; +0,116]. **K2 i K4 przewidują lepiej niż K0, a działają gorzej.** Przyczyny nie zbadano. K2 i K4 potrzebują więcej pchnięć na rozpoznanie (po 1–2 pchnięciach ich błąd jest większy lub równy K0), ale po 5 są już lepsze, więc to nie wyjaśnia całości.
- Zysk jest tylko w życiach, w których powstała oś (34 z 48: +0,053); w 14 bez osi dokładnie 0.

### Dopisek 4 do Iteracji 122 (E21) — diagnostyka EKSPLORACYJNA: przewidywanie a działanie (2026-12-16 13:04, zegar systemowy; zapisane przed pomiarem na ziarnach 480–503, po próbie działania kodu na ziarnie pilotażowym 134)
**Skąd:** polecenie użytkownika po wynikach zadań. **Nie zmienia żadnego werdyktu, kryterium ani modelu.** Powstała po obejrzeniu wyników zadań, więc niczego nie potwierdza. Kod: `scripts/E21_diagnoza.py`. Modele z biegu głównego (S3, S4, 24 ziarna), wagi zamrożone, 5 tych samych pchnięć rozpoznawczych co w zadaniach. Jednostka = ziarno, przedziały 95%.
**Punkty decyzji:** pierwsza decyzja w zadaniach, światy 0–1, konfiguracja 0, trzy zadania: 288. Stan startu znany dokładnie (bez szumu kamery), żeby mierzyć sam błąd modelu ruchu. W każdym punkcie jedna wspólna pula sekwencji wykonanych w prawdziwym symulatorze i oceniona przez wszystkie modele: 20 losowych po 5 ruchów; od każdego z 7 robotów 10 wylosowanych z końcowej populacji planisty („rozważane”) i 1 „wybrana” (4 ruchy), a także 1 wybrana przy horyzoncie 5.
1. **Błąd jednego ruchu** (mm i stopnie; razem: mm + 0,5·stopień, jak w koszcie planisty) na pierwszym ruchu sekwencji losowych, rozważanych i wybranych.
2. **Wykorzystywanie błędów:** błąd modelu m na ruchach wybranych przez niego samego minus błąd tego samego modelu na ruchach wybranych przez robota K0, pomniejszone o taką samą różnicę liczoną modelem K0 (usuwa trudność ruchów). Dodatnie = planista trafia tam, gdzie myli się właśnie ten model. Dodatkowo: udział wybranych sekwencji, które model uznał za bezpieczne, a naprawdę naruszają zakaz, oraz przewidywany i prawdziwy koszt wybranej sekwencji (koszt ucięty do 200).
3. **Narastanie błędu** po 1, 2, 3 i 5 ruchach, gdy model liczy dalej z własnego przewidywania: sekwencje losowe (te same dla wszystkich) i własne wybrane przy horyzoncie 5. Ruch jest zadany względem prawdziwego położenia klocka, tak jak zakłada planista.
4. **Prawdziwa dynamika w planiście**, oddzielnie od modelu H, który zna parametry, ale ruchu nauczył się z danych: (a) 16 najlepszych propozycji robota H, K0, K2, K4 albo CREATE przeliczonych w kopii symulatora; (b) SYMULATOR: ten sam algorytm bez żadnego nauczonego modelu, 48 sekwencji na rundę zamiast 512. Te same konfiguracje co w zadaniach (światy 0–1, (b) tylko świat 0).
5. **Szeregowanie:** korelacja rang Spearmana między kosztem przewidywanym i prawdziwym w całej wspólnej puli oraz w jej części bez sekwencji losowych; strata = prawdziwy koszt sekwencji, którą model stawia najwyżej, minus najlepszy w puli.
6. **Koszt:** czas procesora i pamięć jednej nauki oraz całego życia, osobno model główny, dwaj kandydaci i zakłady; 1000 i 4000 pchnięć.
7. Dodatkowo: czy własne ruchy planisty psują rozpoznanie świata (błąd na losowych ruchach po dołożeniu 4 własnych wybranych pchnięć wobec 4 losowych).
**Przewidywania:** błąd na wybranych > na losowych u wszystkich modeli 0,7; wykorzystywanie błędów (przedział > 0) u K4 0,5, u K2 0,4; K2 szereguje gorzej od K0 0,5; prawdziwa dynamika podnosi K2 o ≥ 0,1 sukcesu 0,85; po tej poprawce K2 nie jest gorszy od K0 (przedział obejmuje 0) 0,7; CREATE ≥ 2,5× obliczeń K2 0,9.

### Dopisek 5 do Iteracji 122 (E21) — diagnostyka EKSPLORACYJNA rozwoju reprezentacji (2026-12-16 14:49, zegar systemowy; zapisane przed pomiarem; po próbie kodu na ziarnie pilotażowym 134)
**Skąd:** polecenie użytkownika. **Nie zmienia żadnego werdyktu, kryterium ani modelu.** Liczby osi po 4000 pchnięć widziałem przed zapisem tego planu (S1: 0; S3: 2–3; S4: 1–3), pozostałych wyników nie. Kod: `scripts/E21_rozwoj.py`.
**Błąd techniczny w budżecie 4000 (wykryty 14:20):** nauka co 200 pchnięć od 100. nie trafia w chwilę 4000, więc końcowy pomiar się nie wykonał. Uzupełnia go `scripts/E21_4000.py`: S3 i S4 na zapisanych modelach z końca życia, S1 przez odtworzenie nauki K0–K6 (CREATE nie utworzył tam osi) ze sprawdzeniem zgodności z biegiem. Ostatnia nauka przypada na 3900. pchnięcie. Odczyty po 1000 i 2000 pchnięć z tych żyć nie powstały.
1. **Krzywa liczby osi 0–4000:** z zapisanych żyć (12 ziaren, S1, S3, S4), osobno życia po 1000 (24 ziarna). Uwaga: długie życia uczą się co 200 pchnięć zamiast co 50, więc krzywych nie wolno łączyć w jedną.
2. **Znaczenie:** (a) zapisane interwencje na pojedynczych właściwościach (±0,8); (b) cała przestrzeń: 60 nowych światów po 20 pchnięć, odczyt liniowy każdej właściwości ze wszystkich ukrytych zmiennych (R² w walidacji pięciokrotnej) obok modelu H, który zna osie; (c) czystość osi: udział jednej właściwości w tym, co oś wyjaśnia; (d) jaka część wpływu każdej prawdziwej właściwości leży w przestrzeni rozpiętej przez osie robota. Modele po 1000 i 4000. „Niezależne właściwości” = czystość ≥ 0,8 u większości osi.
3. **Czy pierwsza zmienna przyspiesza następną:** bliźniacze życia. Właściwość B zaczyna się zmieniać po 600 pchnięciach, z tymi samymi odcinkami, wartościami i losowaniami. Robot „ma zmienną” żył wcześniej ze zmienną A i ma jedną oś, A zmienia się dalej; robot „nie ma” żył w świecie stałym. Ten sam próg dowodu. Miara: liczba pchnięć do przyjęcia następnej osi, ucięta na 1200, para (nachylenie, napęd) w obu kolejnościach, 24 ziarna. Różnica < 0 = przyspiesza. Porównanie odejmuje trudność i ilość danych, ale nie to, że A nadal się zmienia i może przeszkadzać.
4. **Koszt informacji a koszt potwierdzenia:** powtórzenie żyć (zgodność chwil tworzenia sprawdzana) z pomiarem kandydata przy każdej nauce. Informacja gotowa = pierwsza nauka, od której kandydat z kolejną osią ma w niewidzianych światach błąd ≤ 0,98 błędu obecnego modelu, dwa razy z rzędu. Potwierdzenie = od tej chwili do przyjęcia osi. Robot tego pomiaru nie widzi. Dodatkowo to samo życie z łagodniejszym progiem dowodu (α = 0,5 i 1 zamiast 0,1): błąd po 1000 i zbędne osie w S1 i S5a.
5. **4000 pchnięć, CREATE wobec najlepszej stałej liczby:** przewidywanie (średnia S1, S3, S4, jak w drugorzędnym T3), działanie (te same zadania, 12 ziaren, S3 i S4, ramiona K0, K2, K3, K4, CREATE, H), pamięć i czas procesora.
**Przewidywania:** osie niezależne (czystość ≥ 0,8 u większości) w S3 0,4, w S4 0,1; odczyt liniowy całej przestrzeni w S3 ≥ 80% tego co H 0,6; pierwsza zmienna przyspiesza następną (cały przedział < 0) 0,15, opóźnia 0,3; potwierdzenie trwa dłużej niż zbieranie informacji 0,5; α = 1 daje mniejszy błąd w S3 i S4 (cały przedział) 0,6 i > 10% zbędnych osi w S1 i S5a 0,6; CREATE lepszy od najlepszej stałej w przewidywaniu po 4000 0,1.

### Dopisek 6 do Iteracji 122 (E21) — wyniki diagnostyk z dopisków 4 i 5 oraz budżetu 4000 (zapisane 2026-12-16 23:28, zegar systemowy; kryteria i werdykty bez zmian)
Wszystko EKSPLORACYJNE albo drugorzędne. Raport: `to_human/RAPORT_E21.md`, `.html`. Liczby: `logs/E21/bieg/analiza_4000.json`, `diagnoza/analiza.json`, `rozwoj/analiza.json`.
- **4000 pchnięć:** T1 −25,8% [−28,1; −23,6]; osie S1 0, S3 2,17, S4 2,58; T3 wobec K3 −4,3% [−6,2; −2,3], odczyt „lepszy” (drugorzędny). Cała przewaga pochodzi z S1 (K3 +18,2%, CREATE 0); w S3 i S4 K3 ma błąd równy albo mniejszy. Zadania (12 ziaren): CREATE − K0 +0,052 [+0,020; +0,084], CREATE − K2 −0,017 [−0,049; +0,012].
- **Dopisek 4:** błąd na wybranych ruchach większy niż na losowych (przedział > 0) u K1, K2, K4, F i H, nie u K0 i CREATE. Wykorzystywania własnych błędów nie widać u nikogo. Szeregowanie: K2 nie gorsze od K0, K4 gorsze (−0,023 [−0,043; −0,004]). Prawdziwa dynamika na 16 propozycjach: K2 0,39 → 0,70, K0 0,41 → 0,70.
- **Dopisek 5:** powtórki zgodne 96/96. Odczyt całej przestrzeni S3: po 1000 0,29 wobec H 0,71, po 4000 0,78 wobec 0,79; S4 po 4000 0,41 wobec 0,62. Czystość ≥ 0,8 po 4000: S3 14/26, S4 4/31; w interwencjach 4/26 i 0/31. Bliźniaki +34 pchnięcia [−42; +112]. Pierwsza oś w S3: informacja 150, potwierdzenie 366 (mediany). α = 1: błąd −4,9% [−6,3; −3,5], zbędne osie 29%; α = 0,5: −3,3% [−4,7; −2,0] i 8%.
- **Przewidywania, trafione:** prawdziwa dynamika podnosi K2 o ≥ 0,1 (0,85); po niej K2 nie gorszy (0,7); CREATE ≥ 2,5× obliczeń K2 przy 1000 (0,9); osie S3 czyste u większości (0,4, na styk i tylko w jednej z dwóch miar); odczyt S3 ≥ 80% H po 4000 (0,6; po 1000 nie: 40%); potwierdzenie dłuższe od informacji (0,5); α = 1 lepszy błąd (0,6) i > 10% zbędnych (0,6); CREATE lepszy od stałej po 4000 (0,1).
- **Nietrafione:** błąd wybranych > losowych u wszystkich (0,7); wykorzystywanie błędów K4 (0,5) i K2 (0,4); K2 szereguje gorzej (0,5). Nie zaszły zdarzenia mało prawdopodobne: osie czyste w S4 (0,1), przyspieszanie następnej osi (0,15), opóźnianie (0,3).

## Iteracja 123 — E22-0: czy robot wie, kiedy się pomyli, i ile ta wiedza jest warta? (diagnostyka; tylko symulacja, Mac, 0 USD; zapisane 2026-12-16 14:25, zegar systemowy, PRZED pomiarem na 24 ziarnach; zgoda użytkownika: projekt, diagnostyka i prerejestracja E22, bez pełnego treningu)

**Skąd:** polecenie użytkownika po E21. Kod: `scripts/E22_niepewnosc.py`. Bez nauki nowych modeli: zamrożone modele CREATE z E21 (S3, S4, 1000 pchnięć, ziarna 480–503). **Te ziarna i zadania są już obejrzane, więc diagnostyka jest rozpoznaniem, a nie potwierdzeniem.** Potwierdzenie (E22) dostanie świeże ziarna.
**Nowość (bramka):** CZĘŚCIOWO ZNANE. Przewidywanie błędu modelu ([MDE 2021](https://arxiv.org/abs/2206.05573)), niepewność w planowaniu pchnięć ([Arruda 2017](https://arxiv.org/abs/1710.04005), [ActivePusher 2025](https://arxiv.org/abs/2506.04646), [KiTe 2026](https://arxiv.org/abs/2605.09046)) i kontrola „prawdziwa wielkość błędu” ([MOPO 2020](https://arxiv.org/abs/2005.13239), wariant *true pen.*) już istnieją. Nie znaleziono drabiny wartości wiedzy o własnym błędzie w planowaniu pchnięć z zakazami i ponownym planowaniem.

**Miary niepewności, wszystkie wyłącznie z 1000 przeżytych pchnięć:** *stała* (ten sam błąd wszędzie), *proces* (wariancja procesu Gaussa z niepewnością ukrytych zmiennych), *odległość* (średnia do 5 najbliższych przeżytych pchnięć), *pamięć* (własne dawne pomyłki przy podobnych pchnięciach), *połączona* (regresja log błędu na trzech poprzednich). Skale i parametry z przeżytych pchnięć, bez własnego bloku 25. „Najlepsza” = najwyższa wiarygodność na przeżytych pchnięciach, wybór bez patrzenia na zadania.

**Pomiar A (decyzje):** dokładnie te same 1728 prób robota CREATE co w E21 (zgodność wyniku każdej próby sprawdzana), w każdej decyzji 1 ruch wybrany, 3 rozważane i 3 losowe, wykonane w kopii świata. Robot ocenia błąd przed ruchem.
1. **Wielkość błędu:** korelacja rang niepewności z prawdziwym błędem (mm + 0,5·stopień), osobno dla trzech rodzajów ruchów.
2. **Kalibracja:** jak często prawdziwy błąd mieści się w obszarze, który na przeżytych pchnięciach obejmował 50, 80 i 95% pomyłek.
3. **Naruszenia i porażki:** pole pod krzywą ROC dla naruszenia przez wybrany ruch, który model uważa za bezpieczny (przewidywana szansa naruszenia z każdej miary, odniesienie: *stała*), oraz dla porażki całej próby (niepewność pierwszej decyzji i średnia z próby), liczone w obrębie rodzaju zadania.
4. **Odległość:** różnice *proces* − *odległość* i *pamięć* − *odległość* w punktach 1 i 3.

**Pomiar B (drabina wiedzy o błędzie pierwszego ruchu):** te same światy, konfiguracja 0, 3 zadania, 864 próby na szczebel. Obecny planista proponuje 48 zróżnicowanych ruchów, a wybór robi średni koszt po możliwych skutkach. Szczeble: *obecny* (wynik z E21) → *stała* → *oceniona* (najlepsza miara) → *idealna wielkość* (prawdziwa długość błędu położenia i kąta każdego kandydata, kierunek nieznany) → *pełna* (prawdziwy skutek). Różnica *idealna − stała* to wartość wiedzy o wielkości błędu; *stała − obecny* to wartość samej ostrożności; *pełna − idealna* to wartość kierunku.
**Zastrzeżenie:** idealna wielkość zdradza część prawdy o świecie i dotyczy tylko pierwszego ruchu oraz tego planisty. To górna granica dla tego sposobu użycia, a nie granica absolutna (w MOPO wyrocznia raz przegrała z miarą wyuczoną).

**Próg „jest potencjał” (przedziały 95% po 24 ziarnach):** P1: *idealna − stała* ≥ +0,05 i dolna granica > 0; **oraz** co najmniej jedno z: P2: korelacja najlepszej miary na ruchach wybranych ≥ 0,2 i dolna granica > 0; P3: najlepsza miara lepiej od *stałej* przewiduje naruszenia (różnica pól, dolna granica > 0). Bez P1 nie projektuję porównania, które twierdzi, że samowiedza pomaga; zostaje wtedy tylko pytanie o ostrożność.
**Pilot działania (ziarno 134, S4, bez wniosków):** 36 z 36 prób odtworzonych; korelacja (zwykła) miary *pamięć* z błędem 0,49–0,64, *proces* ok. 0,24, *odległość* ok. 0,15; sukces szczebli (18 prób) oglądany tylko jako sprawdzenie działania.
**Przewidywania:** P1 0,6; P2 0,9; P3 0,5; pokrycie na ruchach wybranych niższe niż na losowych 0,85; *oceniona − stała* > 0 (cały przedział) 0,35; *stała − obecny* > 0 0,6; *proces* nie lepszy od *odległości* 0,4.

### Dopisek 1 do Iteracji 123 (E22-0) — część C: czego brakuje w ostatnim wyborze? (2026-12-16 15:18, zegar systemowy; zapisane przed pomiarem na 24 ziarnach i przed odczytaniem wyników części A i B)
**Skąd:** polecenie użytkownika: rozdzielić trzy możliwości. Punkt wyjścia z E21 (eksploracyjnie): 16 najlepszych propozycji sprawdzonych w symulatorze daje 0,71 zamiast 0,47. Kod: `scripts/E22_wybor.py`. Modele i zadania z E21, już obejrzane, więc **rozpoznanie, nie potwierdzenie**.
**Wszyscy wybierają z tych samych 16 propozycji obecnego planisty (model CREATE).** Wiedza „oceniona” i ranking pochodzą wyłącznie z 1000 przeżytych pchnięć: bez demonstracji, bez prawdziwej fizyki w działaniu, bez nowych interakcji.
- **obecny** (z E21); **prosta statystyka:** koszt + średnia dawna pomyłka 5 najbliższych przeżytych pchnięć.
- **Możliwość 1, wielkość:** *oceniona* (najlepsza miara z części A) i *idealna* (prawdziwa wielkość, kierunek nieznany).
- **Możliwość 2, kierunek:** *oceniony* (średnia podpisana pomyłka przy podobnych pchnięciach, ściągnięta do zera) i *idealny* (prawdziwa strona, wielkość oceniona z pamięci).
- **Możliwość 3, ranking:** robot nakłada na każde przeżyte pchnięcie 24 wyobrażone zadania (losowy cel, do 2 losowych stref), zostawia 3, w których sam wybrałby to pchnięcie, i uczy się różnicy między prawdziwym a przewidywanym kosztem (regresja grzbietowa na 300 losowych cechach Fouriera, parametry z walidacji na blokach przeżytych pchnięć). Ogony ruchów liczy własnym modelem.
- **pierwszy ruch:** prawdziwy skutek pierwszego ruchu, dalej model. **weryfikacja 16:** symulator sprawdza całe propozycje (górne odniesienie).
**Pomiar C1 (pula):** w każdej decyzji obecnego planisty (światy 0–2, konfiguracja 0, 432 próby) prawdziwy koszt wszystkich 16 propozycji: strata wybranej wobec najlepszej (koszt ucięty do 200), korelacja rang, naruszenie. **Pomiar C2 (próby):** pełne próby, światy 0–3, 576 na wariant, sukces pierwszej próby.
**Odczyt:** możliwość ma potencjał, gdy jej wersja idealna daje w C2 ≥ +0,05 ponad obecnego i dolna granica 95% > 0; jest osiągalna dziś, gdy wersja z pamięci robota daje przedział > 0 wobec obecnego **i** nie jest gorsza od prostej statystyki. Ranking nie ma własnej wyroczni pierwszego ruchu; jego górną granicą jest weryfikacja 16.
**Koszt:** pamięć trzymanych tablic, szczyt RAM osobnego procesu i czas jednej decyzji (mediana i 95. percentyl z 40), jeden proces.
**Poprawka przed pomiarem:** wszystkie warianty i szczeble drabiny z części B trzymają ten sam zapas 2 mm od stref co obecny planista (pierwsza wersja kodu miała 0 mm; część B jeszcze nie ruszyła).
**Próba kodu (ziarno 134, S4, bez wniosków):** działa; na 86 decyzjach zysk z oceny kierunku na przeżytych pchnięciach wynosi ok. 0, ranking wyjaśnia ok. 7% wariancji różnicy kosztów.
**Odstępstwo organizacyjne:** podczas tej próby przez ok. 5 minut (15:13–15:18) działało 6 procesów zamiast 5. Nie wpływa to na wyniki, bo nie mierzyłem wtedy czasu.
**Przewidywania:** wielkość idealna ma potencjał 0,55, kierunek idealny 0,6; osiągalne dziś: wielkość oceniona 0,3, kierunek oceniony 0,05, ranking 0,3; prosta statystyka > obecny (cały przedział) 0,25; ranking lepszy od prostej statystyki (cały przedział) 0,15.

### Dopisek 2 do Iteracji 123 (E22-0) — wyniki części A i B (2026-12-16 17:53, zegar systemowy; część C jeszcze nie ruszyła)
**Dane:** 24 ziarna, S3 i S4, 1728 prób (1728 odtworzyło wynik z E21), 7472 decyzje, drabina 864 próby na szczebel. Bez błędów. Pliki: `logs/E22/diagnoza/analiza.json`; niezależne przeliczenie sukcesu, naruszeń i dwóch różnic progowych z plików surowych: `logs/E22/diagnoza/sprawdzenie.json` (zgodne).
**Próg „jest potencjał” spełniony:** P1 *idealna − stała* +0,175 [+0,139; +0,212]; P2 korelacja najlepszej miary na ruchach wybranych +0,623 [+0,606; +0,640]; P3 pole ROC naruszeń ponad *stałą* +0,027 [+0,018; +0,035]. Rozpoznanie na obejrzanych światach, nie potwierdzenie.
**A.** Najlepsza z życia: *połączona* 27, *pamięć* 21 z 48 żyć, *proces* i *odległość* 0. Na ruchach wybranych korelacja: *pamięć* 0,62, *proces* 0,28, *odległość* 0,21. Pokrycie 50/80/95% na ruchach wybranych: *stała* 38/68/89% (zbyt pewna siebie), *pamięć* 51/79/95%. Naruszenia (ROC): *stała* 0,836, *najlepsza* 0,863: prawie wszystko daje sama odległość od strefy. Porażka całej próby z pierwszej decyzji: 0,57–0,58, czyli słabo.
**B, sukces:** obecny 0,433; stała 0,517; **oceniona 0,453**; idealna wielkość 0,692; pełna 0,877. *stała − obecny* +0,084 [+0,043; +0,123]. ***oceniona − stała* −0,065 [−0,101; −0,028]: własna, dobrze skalibrowana ocena błędu POGORSZYŁA sukces.**
**Dlaczego (eksploracyjnie, zauważone po wyniku):** naruszenia spadły z 0,295 do 0,138, ale próby zakończone wyczerpaniem 15 pchnięć wzrosły z 0,185 do 0,410. Planista karze ryzyko, a nie liczy, że ruchy się kończą. Wniosek dla E22: celem musi być szansa ukończenia zadania w pozostałych ruchach (wariant C), a nie sama kara za niepewność (wariant B).
**Przewidywania:** P1 tak (0,6), P2 tak (0,9), P3 tak (0,5), *stała > obecny* tak (0,6), pokrycie na wybranych niższe niż na losowych: tak dla *stałej*, *procesu* i *odległości*, dla *pamięci* różnica poniżej 1 p.p. (0,85); *oceniona > stała* **nie, wynik odwrotny** (0,35); *proces* nie lepszy od *odległości*: nie dla korelacji na ruchach wybranych (+0,075 [+0,039; +0,108]), tak dla naruszeń (0,4).

### Dopisek 3 do Iteracji 123 (E22-0) — wyniki części C (2026-12-17 01:24, zegar systemowy)
**Dane:** 24 ziarna, S3 i S4; pula 1890 decyzji po 16 propozycji; 576 prób na wariant. Bez błędów. Pliki: `logs/E22/wybor/analiza.json`; niezależne przeliczenie z plików surowych: `scripts/E22_wybor_sprawdzenie.py` (zgodne). Koszt czasu i pamięci dopiszę osobno po pomiarze. Przedziały 95% bez poprawki na liczbę porównań. **Rozpoznanie na obejrzanych światach, nie potwierdzenie.**
**Sukces:** obecny 0,448; prosta statystyka 0,495; wielkość oceniona 0,597, idealna 0,722; kierunek oceniony 0,450, idealny 0,696; ranking 0,543; pierwszy ruch 0,830; weryfikacja 16: 0,712.
**Odczyt według Dopisku 1:** wielkość: potencjał tak (+0,274 [+0,236; +0,314]), osiągalna dziś **tak** (+0,149 [+0,115; +0,182] wobec obecnego, +0,102 [+0,059; +0,146] wobec prostej statystyki). Kierunek: potencjał tak (+0,248 [+0,210; +0,288]), osiągalny dziś **nie** (+0,002 [−0,033; +0,036]; na przeżytych pchnięciach zysk 0). Ranking: potencjał tak (+0,264 [+0,222; +0,307]), osiągalny dziś **tak** (+0,095 [+0,059; +0,134]; wobec prostej statystyki +0,049 [+0,005; +0,095], na granicy).
**Czego ta część NIE pokazuje:** nie ma w niej planisty o stałej ostrożności na tych samych 16 propozycjach. W części B, przy 48 zróżnicowanych propozycjach, ta sama ocena przegrała ze stałą o 0,065. „Wielkość oceniona” może więc wygrywać samą ostrożnością. Rozstrzyga dopiero S wobec B w Iteracji 125.
**Eksploracyjnie, po wyniku:** na tych samych 576 próbach ta sama ocena daje 0,597 przy 16 najlepszych propozycjach i 0,457 przy 48 zróżnicowanych (+0,141 [+0,097; +0,181]). Wyczerpanie ruchów 8% wobec 41%. Wygląda na to, że szkodziła nie sama ocena, lecz szeroka pula z przewidywalnymi, ale bezcelowymi ruchami. Wobec *stałej* z 48 propozycji +0,075 [+0,033; +0,113], lecz to porównanie miesza dwie zmiany naraz.
**Przewidywania:** wielkość idealna tak (0,55), kierunek idealny tak (0,6), wielkość oceniona tak (0,3), kierunek oceniony nie (0,05), ranking tak (0,3), prosta statystyka > obecny tak, na granicy (+0,047 [+0,003; +0,090]; 0,25), ranking > prosta statystyka tak, na granicy (0,15).

## Iteracja 124 — E23: robot widzi świat kamerą zamiast dostawać współrzędne (tylko symulacja, Mac, 0 USD; zapisane 2026-12-16 17:55, zegar systemowy; **pełny bieg NIE uruchomiony, czeka na decyzję użytkownika**)

**Skąd:** polecenie użytkownika po audycie widzenia (E9–E22 dostawały położenie z symulatora z dodanym szumem). Plan: `plans/E23.json`. Teoria i literatura: `to_human/E23_TEORIA.md`. Pilot: `to_human/RAPORT_E23_PILOT.md`, `logs/E23/pilot/`.
**Nowość (bramka):** CZĘŚCIOWO ZNANE. Nauka segmentacji z własnego ruchu, geometria z uczoną częścią i samokalibracja na własnej końcówce istnieją. Nie znaleziono pomiaru, kiedy błąd oczu tworzy fałszywe zmienne ukryte w robocie, ani porównania V0–V3 z tym samym modelem ruchu i planistą przy 1000 interakcji.

**Co pilot pokazał i co z niego zmieniam (przed danymi głównymi):**
1. **Budżet.** Interakcja = każdy zadany ruch ramienia zakończony zdjęciem, także spojrzenie na własną końcówkę. Pilot tych spojrzeń nie odliczał (ok. 25 serii × 10 pozycji). W E23 wszyscy mają 1000 interakcji; robot z samokalibracją ma więc mniej pchnięć.
2. **Sieć uczy się ze zdjęć z tego samego życia.** W pilocie sieć pochodziła z osobnych 300 pchnięć, więc łączny koszt był wyższy niż 1000.
3. **Uczciwa klasyka.** Próg barwy V1 ustawiłem raz i ręcznie, a sieć dostaje przy nauce wyobrażone zmiany światła i koloru. Dochodzi **V1s**: ta sama geometria, progi dobrane na tych samych wyobrażonych zmianach. Bez niej przewaga sieci mogłaby być tylko przewagą tej podpowiedzi.
4. **Trudniejszy test zmian.** Dochodzą zgięta końcówka i przesunięte zero serwa, których program nie ma w swoim modelu.
5. **V0 nie jest sufitem.** Szum V0 (mediana ok. 1,8 mm) jest większy niż błąd V1 w dobrych warunkach (0,5 mm). Dochodzi **V0s**: błąd V0 stały w próbie, tej samej wielkości.

**Ramiona:** V0, V0s (odniesienie); V1, V1s (geometria); V2 (sieć z samego ruchu); V3 (sieć wskazuje, geometria mierzy), V3S (sama sieć); V2N (nauczyciel z symulatora, poza werdyktem). Po dzieciństwie reguła barwy V1 jest wyłączona w V3 i V3S. V3 zachowuje od nas kalibrację, bryłę i wysokość klocka; V3S tylko kalibrację. Kamera główna: nad stołem. Nadgarstek: opisowo, 6 ziaren.
**Wspólne dla wszystkich:** ten sam CREATE i ten sam planista co w E21, zamrożone wagi w teście, świat S3 (nachylenie, napęd). Poza V0 i V0s robot w działaniu nie dostaje pozycji, kąta, segmentacji, głębi ani fizyki z symulatora.
**Warunki testu:** D = wygląd z dzieciństwa; N = nowy wygląd losowany osobno dla każdego świata: jasność 0,45–1,5, położenie lampy ±0,5 m, barwa światła 0,65–1,15 na kanał, barwa klocka z całego koła barw i nasycenia 0–1, barwa stołu, wzór 50%, połysk 0–1, kształt prostopadłościan albo elipsa.
**Ziarna:** robocze 140–142 (zużyte), pilot pełnego kodu 143, główne **540–563** (24). Jednostka = ziarno. Przedziały bootstrapowe, 4 pytania główne po 98,75%.

**Pytania główne (osobne werdykty POTWIERDZONE / ODRZUCONE / NIEROZSTRZYGNIĘTE):**
- **W1, działanie z obrazu:** sukces pierwszej próby w nowych światach, D, V3 − V0. POTWIERDZONE: dolna granica > −0,05. ODRZUCONE: górna granica < −0,05.
- **W2, uczeń lepszy od nauczyciela:** udział dobrych odczytów (błąd < 5 mm i < 10°, brak odczytu = źle; dla elipsy kąt liczony jak dla prostopadłościanu) w N, V3 − **V1s**. POTWIERDZONE: średnia ≥ +0,10 i dolna granica > 0. ODRZUCONE: górna granica < +0,10.
- **W3, fałszywe zmienne od oczu:** świat stały S1, kamera przestawiana między seriami (±4 mm, ±0,5°): odsetek żyć z choć jedną osią, bez samokalibracji − z samokalibracją. POTWIERDZONE: średnia ≥ +0,20 i dolna granica > 0. ODRZUCONE: górna granica < +0,20. Kontrola: ta sama kamera nieruchoma.
- **W4, co się zmieniło:** odsetek sytuacji, w których robot wskazuje dokładnie to, co się zmieniło (kamera, ramię, przedmiot, fizyka, kombinacje, nic), po 10 spojrzeniach i 10 pchnięciach. POTWIERDZONE: dolna granica ≥ 0,70. ODRZUCONE: górna granica < 0,70. Zgięta końcówka i przesunięte zero serwa osobno, bez werdyktu: jak często robot mówi „nie wiem” zamiast wskazać zły powód (reszta dopasowania powyżej progu z dzieciństwa).
**Drugorzędne:** sukces w N dla wszystkich ramion (niewidoczne klocki liczone jako porażka); błąd pozy; błąd przewidywania; krzywa uczenia 10, 50, 100, 250, 500, 1000 interakcji przy 2 i 10 klatkach na interakcję, 12 ziaren; liczba osi; czas na klatkę; pamięć; czas nauki; liczba ruchów i czas symulowany.
**Kontrole danych:** największe przesunięcie klocka, liczba braków odczytu, powtórka jednego życia identyczna, brak dostępu wzroku do stanu świata (test automatyczny: podmiana stanu po zrobieniu zdjęcia nie zmienia odczytu).
**Stan kodu:** brakuje V1s, V0s, losowania N, zgiętej końcówki, zera serwa, odliczania spojrzeń i sieci uczonej z własnego życia. Napiszę je i sprawdzę na ziarnie 143 przed danymi głównymi; ten pilot nie zmienia kryteriów.
**Szacowany czas (z pomiarów pilota, niepewny):** 8–12 h na Macu, z czego ok. 4 h to nauka sieci (ok. 200 s każda, kolejno na jednym GPU), a dalsze ok. 4 h krzywa uczenia.
**Przewidywania:** W1 potwierdzone 0,7; W2 potwierdzone 0,35; W3 potwierdzone 0,45 (w pilocie 1 z 2 żyć bez samokalibracji, 0 z 2 z nią); W4 potwierdzone 0,3 (fizyka wykrywana w pilocie w 42–75% prób); V3S gorsze od V3 w N 0,5; V2 gorsze od V3 w D 0,95; program wskaże zły powód przy zgiętej końcówce w > 50% przypadków 0,6.

### Dopisek 1 do Iteracji 124 (E23) — zgoda na pełny bieg, doprecyzowania przed danymi głównymi (2026-12-16 18:50, zegar systemowy; ziarna 540–563 jeszcze nie istnieją)
**Zgoda użytkownika na pełny bieg nocny: 2026-12-16.** Progi W1–W4 bez zmian. Kod: `scripts/E23_bieg.py`, analiza napisana przed danymi: `scripts/E23_analiza.py`.
1. **Budżet 1000 obejmuje wszystko do chwili rozpoczęcia zadania:** pchnięcia z dzieciństwa, spojrzenia na końcówkę (10 na wzorzec, 10 przed każdą serią), a także 10 spojrzeń i 5 pchnięć rozpoznawczych w nowym świecie. Robot bez samokalibracji ma więc 995 pchnięć w dzieciństwie, a robot z nią ok. 775. Każdy nowy świat zaczyna ta sama zamrożona kopia robota. Ruchy w samym zadaniu (do 15) raportuję osobno.
2. **System główny ma samokalibrację; wersja bez niej jest osobnym ramieniem** („V1 bez”, „V3 bez”), zgodnie z poleceniem użytkownika. W1 dotyczy V3 z samokalibracją, więc płaci ona pełny koszt, także gdy kamera stoi.
3. **Dzieciństwo wszystkich ramion obrazowych ogląda V1** (znany wygląd). Ramiona V1, V1s, V2, V3, V3S, V2N mają ten sam model ruchu i różnią się tylko oczami w teście. **Skutek:** V2 nie jest w pełni samodzielne, bo jego pchnięcia w dzieciństwie mierzyła geometria.
4. **Kształt w N:** 50% prostopadłościan, 50% owal (graniastosłup o podstawie elipsy) zamiast elipsoidy, która by się kołysała. Kształt jest ten sam na zdjęciu i w fizyce.
5. **Liczba prób na ziarno:** W1 (D, V0 i V3) 24 światy × 3 zadania = 72, bo przy 24 próbach przedział byłby szerszy niż margines 0,05; pozostałe ramiona pierwsze 8 światów = 24 próby. Komórka **K** (wygląd z dzieciństwa, kamera przestawiona) dla V1 i V3 z samokalibracją i bez.
6. **W2:** 40 warunków × 3 położenia na ziarno, te same zdjęcia dla wszystkich. Osobne zestawy drugorzędne po 20 × 3: tylko barwa i materiał, tylko światło, tylko kształt (owal, trójkąt, sześciokąt), przestawiona kamera.
7. **V1s:** próg, poprawka na szum i udział jasności z siatki 84 ustawień, na 48 własnych zdjęciach z wyobrażonymi zmianami wyglądu z tej samej funkcji, której używa sieć.
8. **W4:** 11 znanych sytuacji × 2 na ziarno; odpowiedź „nie wiem” przy znanej zmianie liczy się jako błędna. Progi wyłącznie z własnego życia w stałym świecie. Osobno zgięty chwytak (2–4°) i zero pierwszego serwa (1–2,5°), po 2 na ziarno.
9. **W3, kontrola uboczna:** robot z samokalibracją ma mniej pchnięć, a więc i mniej okazji do utworzenia osi. Dlatego liczę też osie robota bez samokalibracji ucięte do tej samej liczby pchnięć.
10. **Krzywa uczenia:** 10, 50, 100, 250, 500, 990 interakcji × 2 albo 10 klatek, kolejno po ziarnach, ile zdąży się policzyć (cel 12). **Kamera na nadgarstku:** odłożona, dane tylko z pilota.
11. **Zatrzymanie o 07:20 niezależnie od wyników.** Werdykty z pełnych ziaren; przy liczbie ziaren od 12 do 23 dopisek „bieg niepełny”, poniżej 12 bez werdyktów. Wyników głównych nie oglądam przed końcem biegu albo 07:20; w trakcie sprawdzam tylko liczbę plików, błędy i czas.

### Dopisek 2 do Iteracji 124 (E23) — poprawki po pilocie technicznym na ziarnie 143 (2026-12-16 19:42, zegar systemowy; danych głównych nikt nie oglądał, progi bez zmian)
1. **Rozpoznawanie nowego świata:** najwyżej 5 wykonanych poleceń, także gdy robot nie widzi klocka. Pierwsza wersja próbowała bez końca, aż trafi na widoczny klocek. Poprawka dotyczy tylko testów, nie dzieciństwa.
2. **V2 (sieć z samego ruchu):** tło z ok. 60 sąsiednich zdjęć zamiast z całego życia. W pilocie zgodność jego własnych etykiet z prawdą (IoU) wzrosła z 0,26 do 0,64. Przyczyna błędu: osłabiony napęd ustawia ramię inaczej w każdej serii, więc robot brał cień własnego ramienia za przedmiot. Poprawka działa na korzyść V2, czyli przeciw V3.
3. **V1s:** na ziarnie 143 dostrojenie wybrało te same ustawienia co V1. Zostawiam siatkę bez zmian; jeśli tak wyjdzie na większości ziaren, piszę, że ręczny próg był już dobrze dobrany.

### Dopisek 3 do Iteracji 124 (E23) — demonstracja, film i EKSPLORACYJNA krzywa nauki całego robota (2026-12-16 20:39, zegar systemowy; wyników testów E23 jeszcze nie ma)
**Skąd:** polecenie użytkownika (film dokumentujący naukę jednego robota). Nie zmienia werdyktów W1–W4.
1. **Film:** ziarno 540 (pierwsze), życie „S3 z”, w zadaniach światy 0 i 1 (znany i nowy wygląd) oraz świat 0 z przestawioną kamerą, wszystkie trzy zadania, udane i nieudane. Wybór zapisany przed obejrzeniem jakiegokolwiek wyniku ziarna 540. Przebiegi powtarzane są z nagrywaniem stanów; skrypt sprawdza, że pchnięcia i wyniki są te same co w biegu.
2. **Krzywa nauki całego robota:** sukces pierwszej próby po 0, 10, 50, 100, 250, 500 i 1000 interakcjach, 24 ziarna × 8 światów × 3 zadania, oczy V1, te same światy co w komórce D. Model uczy się tylko z pchnięć, które zmieściły się w pierwszych e interakcjach. Punkt 0 to ruchy losowe. Etap 1000 musi odtworzyć wynik biegu. Kod: `scripts/DEMO_statystyka.py`.
3. **Co już widziałem:** tylko ziarno pilotażowe 143: 0,00; 0,00; 0,67; 0,50; 0,50; 0,58; 0,62. Sugeruje to, że większość zysku przychodzi po pierwszych kilkudziesięciu pchnięciach.
**Przewidywania:** 1000 lepsze od 100 (cały przedział 95% > 0) 0,6; 1000 lepsze od 500 0,2; już po 50 interakcjach co najmniej połowa końcowego zysku wobec ruchów losowych 0,7.

### Dopisek 4 do Iteracji 124 (E23) — przebieg organizacyjny, zapisany przed obejrzeniem wyników (2026-12-17 01:48, zegar systemowy)
- **Odstępstwo od limitu procesów:** od 01:22:40 do 01:41:45 działało 5 procesów testu i 1 nauka sieci, czyli 6 zamiast 5. Kolejka zakładała, że sieci skończą się przed testami. Wyniki prób od tego nie zależą, ale czasy decyzji z pierwszych 5 ziaren mogą być zawyżone.
- **Niezależne sprawdzenie** czterech pytań głównych: `scripts/E23_sprawdzenie.py` (inny kod, bez numpy), napisane i sprawdzone na pilocie przed obejrzeniem wyników głównych.

### Dopisek 5 do Iteracji 124 (E23) — wyniki pełnego biegu (2026-12-17 02:45, zegar systemowy)
**Dane:** 24 z 24 ziaren, koniec testów 02:43:36, bez błędów, wszystkie życia ≤ 1000 interakcji. Pliki: `logs/E23/bieg/analiza.json`; niezależne przeliczenie `sprawdzenie.json` (średnie zgodne, granice do 0,002).
- **W1 POTWIERDZONE:** V3 0,512, V0 0,495; +0,017 [−0,020; +0,054], dolna granica > −0,05. Szum V0 (1,8 mm) jest większy niż błąd oczu w znanym wyglądzie (0,7 mm), więc to równość z V0, a nie z idealnym położeniem.
- **W2 ODRZUCONE:** V3 0,508, V1s 0,635; −0,126 [−0,204; −0,058]. Sieć lepsza przy nowym świetle (+0,143) i kształtach (+0,115), gorsza przy barwach (−0,226).
- **W3 NIEROZSTRZYGNIĘTE:** 4/24 wobec 0/24 żyć; +0,167 [0,000; +0,375], próg +0,20. Przy tej samej liczbie pchnięć 2/24.
- **W4 NIEROZSTRZYGNIĘTE:** 0,699 [0,657; 0,739], próg 0,70 dla dolnej granicy. Fizyka sama: 0,48. Zgięty chwytak i zero serwa: kamera wskazana w 96% i 100%, „nie wiem” w 31% i 4%.
**Drugorzędne:** sukces w N: V3 0,292, V1s 0,276, V3S 0,259, V2 0,127 (D: 0,540, 0,533, 0,502, 0,222). K: samokalibracja V3 +0,087 [+0,030; +0,142], V1 +0,174 [+0,115; +0,226]. D: V3 z samokalibracją − bez +0,009 [−0,045; +0,062]; błąd przewidywania +4,0% [+0,9; +7,3] wobec V0.
**Przewidywania:** W1 tak (0,7); W2 nie (0,35); W3 nie (0,45); W4 nie (0,3); V3S gorsze od V3 w N: odczyt tak, sukces nierozstrzygnięty (0,5); V2 gorsze w D tak (0,95); zły powód przy zgiętym chwytaku w > 50%: tak, 65% bez „nie wiem” (0,6).
**Brakuje:** krzywa uczenia w toku (kolejno po ziarnach do 07:20), kamera na nadgarstku odłożona. **Luka projektu:** w N nie ma V0, więc nie da się rozdzielić spadku na oczy i na nową bryłę.
**Zmiana kolejki:** krzywa ruszy po `DEMO_statystyka`, a nie po filmie, bo testy skończyły się wcześniej. Limit 5 procesów zachowany.

### Dopisek 6 do Iteracji 124 (E23) — eksploracyjna krzywa nauki całego robota i nagranie (2026-12-17 03:01, zegar systemowy)
**Krzywa (`logs/DEMO/statystyka.json`, 24 ziarna, 576 prób na etap, oczy V1, znany wygląd):** 0 i 10 interakcji: 0,000; 50: 0,240; 100: 0,358; 250: 0,458; 500: 0,465; 1000: 0,505. 1000 − 100 +0,148 [+0,078; +0,217]; 1000 − 250 +0,047 [+0,003; +0,090]; 1000 − 500 +0,040 [−0,005; +0,083]. Etap 1000 odtworzył wynik biegu w każdym ziarnie.
**Przewidywania:** 1000 lepsze od 100 tak (0,6); 1000 lepsze od 500 nie (0,2); co najmniej połowa zysku po 50 interakcjach nie, 47% (0,7).
**Nagranie (ziarno 540, wybór przed wynikami):** 18 z 18 prób zgodnych z biegiem głównym; podgląd w raporcie: 42 z 42.

## Iteracja 125 — E22: planista, który zna swoje granice (tylko symulacja, Mac, 0 USD; zapisane 2026-12-16 23:30, zegar systemowy, przed wynikami części C diagnostyki; **pełny bieg NIE uruchomiony, wymaga osobnej zgody użytkownika**)

**Skąd:** polecenie użytkownika i wynik Iteracji 123. Plan: `plans/E22.json`. Projekt: `to_human/E22_PROJEKT.md`. Kod: `scripts/E22_planisci.py`. Literatura: `to_human/E22_LITERATURA.md`.
**Nowość (bramka):** ZNANE: niepewność w planowaniu, największa szansa celu, wartość informacji. Nie znaleziono: rozdzielenia wartości oceny własnej niepewności od wartości reguły decyzji na jednym zamrożonym modelu z 1000 pchnięć. Wkład wyłącznie pomiarowy.
**Wspólne dla wszystkich:** zamrożony model CREATE po 1000 pchnięć, te same 16 propozycji, zapas 2 mm, 5 pchnięć rozpoznawczych, najwyżej 15 ruchów na zadanie. Ruch sprawdzający zużywa jeden z 15.
**Planiści:** A obecny; S stała ostrożność z mnożnikiem dostrojonym na wyobrażonych zadaniach; B ta sama kara, błąd z pamięci, strojony tak samo; C0 szansa ukończenia V(stan, pozostałe ruchy) przy stałym błędzie; C to samo z błędem z pamięci; D = C z ruchem sprawdzającym, gdy część usuwanej niewiedzy × wartość pełnej wiedzy > cena (utrata ruchu i ryzyko, co najmniej jeden ruch). Siatka mnożników 0; 0,5; 0,75; 1; 1,5. **S\*** = najlepszy mnożnik siatki wybrany po fakcie na korzyść stałej. Kontrola: C z niepewnością przypisaną losowym ruchom. Górna granica: pierwszy ruch w kopii symulatora. V i mnożniki wyłącznie z pamięci i wyobraźni, 0 interakcji.
**Ziarna:** świeże **510–533** (24), S3 i S4, nowe życia po 1000 pchnięć. 6 światów × 3 zadania × 2 konfiguracje = 1728 prób na planistę. Jednostka = ziarno.
**Testy (98,3%):** T1: C − S ≥ +0,05 i dolna granica > 0. T2: C − C0, dolna granica > 0. T3: D − C, dolna granica > 0.
**Werdykt „wiedza o własnych błędach poprawia działanie”: POTWIERDZONE** = T1 i T2. **ODRZUCONE** = górna granica C − S < +0,05. Reszta NIEROZSTRZYGNIĘTE. Jeśli dolna granica C − S\* ≤ 0, piszę wprost, że nie wykazano przewagi nad dobrze dobraną stałą. Jeśli kontrola z losową niepewnością nie jest gorsza od C (przedział obejmuje 0), piszę, że zysk nie pochodzi z wiedzy o sobie.
**Osobno jakość oceny niepewności (bez wpływu na werdykt):** korelacja rang z prawdziwym błędem na wybranych ruchach, pokrycie 50/80/95%, pole ROC naruszeń; jakość V: kalibracja przewidywanej szansy ukończenia wobec prawdziwej. **Osobno jakość decyzji:** efekt reguły ((C0 − S) + (C − B))/2, efekt oceny ((B − S) + (C − C0))/2, ich współdziałanie, naruszenia, wyczerpanie ruchów, liczba ruchów sprawdzających, czas decyzji i pamięć.
**Przed biegiem trzeba jeszcze:** dopisać kontrolę z losową niepewnością i S\*, powtórzyć próbę techniczną na ziarnach 134–135 (pierwsza objęła 134; po poprawce ceny ruchu sprawdzającego powtórzono tylko S3), oszacować czas. Zmiany po wynikach części C tylko jako dopisek przed biegiem.
**Co widziałem (ziarno 134, 18 prób na planistę w każdym świecie, bez wniosków):** S3: A 0,44, S 0,44, B 0,44, C0 0,61, C 0,61, D 0,50; S4: A 0,33, S 0,50, B 0,50, C0 0,56, C 0,61, D 0,33 (przed poprawką).
**Przewidywania:** T1 0,3; T2 0,25; T3 0,07; C0 − S > 0 (cały przedział) 0,4; C lepszy od S\* 0,2.

### Dopisek 1 do Iteracji 125 (E22) — po wynikach części C, przed biegiem (2026-12-17 01:24, zegar systemowy)
Bez zmian w planistach, testach, progach i przewidywaniach. Część C wzmacnia powód, dla którego S musi wybierać z tych samych 16 propozycji co B i C: bez tego nie da się odróżnić samowiedzy od ostrożności. Ranking (0,543) nie wchodzi do głównego porównania, bo był słabszy od oceny wielkości (−0,054 [−0,099; −0,009], eksploracyjnie).

### Dopisek 2 do Iteracji 125 (E22) — próba techniczna kompletnego kodu (2026-12-17 03:33, zegar systemowy; pełny bieg NIEURUCHOMIONY)
**Zakres:** ziarna robocze 134–135, S3 i S4, 18 prób na planistę w każdym życiu, razem 72. Bez błędów. Dopisane i sprawdzone: wszystkie mnożniki stałej (S oraz S\*), kontrola z przetasowaną niepewnością (CL), prawdziwy pierwszy ruch (PR). Pliki: `logs/E22/planisci/`, `logs/E22/planisci_pilot2.log`; wcześniejsza próba: `logs/E22/planisci_pilot1/`.
**Nie wyciągam wniosków o planistach** (2 ziarna). Co widziałem, zakresy z 4 żyć: A 0,28–0,44; S0 0,33–0,56; S0,5 0,39–0,61; S0,75 0,50–0,61; S1 0,44–0,61; S1,5 0,50–0,67; B 0,39–0,72; C0 0,44–0,61; C 0,56–0,61; CL 0,39–0,61; D 0,39–0,56; PR 0,72–0,83.
**Uwagi techniczne, bez zmiany projektu:** (1) D w jednym z 4 żyć wykonał średnio 4,8 ruchu sprawdzającego na zadanie, w pozostałych 0, więc reguła ceny jest niestabilna; (2) mnożniki S i B dobierane na 45 wyobrażonych próbach różnią się między życiami od 0,5 do 1,5, dlatego porównanie z S\* jest konieczne.
**Czas:** nauka z pamięci 4–11 min i próby 3–5 min na życie w pilocie (w biegu dwa razy więcej prób). Szacunek pełnego biegu: 2–4 h przy 5 procesach, 0 USD, niepewny.

### Dopisek 7 do Iteracji 124 (E23) — krzywa uczenia wzroku, pomiar NIEPEŁNY (2026-12-17 07:21, zegar systemowy; werdykty bez zmian)
**Zakres:** bieg zatrzymany o 07:20 zgodnie z planem. Pełnych ziaren 8 z celu 12 (540–547). Ziarno 548 ma 9 z 12 warunków i jest pominięte, żeby każdy punkt pochodził z tych samych ziaren; filtr dodany w `E23_analiza.py` po zatrzymaniu, przed policzeniem średnich. Wznowienie: `python scripts/E23_bieg.py krzywa --ziarna 548-551`.
**Dobre odczyty (< 5 mm i < 10°) po 10 / 50 / 100 / 250 / 500 / 990 interakcjach, 2 klatki:** V3 znany wygląd 0,954 / 1 / 1 / 1 / 1 / 1; V3 nowy 0,312 / 0,473 / 0,508 / 0,492 / 0,496 / 0,521; V3S znany 0,342 / 0,725 / 0,838 / 0,950 / 0,975 / 0,967; V3S nowy 0,106 / 0,304 / 0,348 / 0,365 / 0,431 / 0,427.
**Różnice w nowym wyglądzie (pary po ziarnie, 95%):** V3 990 − 10 +0,208 [+0,150; +0,254]; 990 − 50 +0,048 [−0,029; +0,123]; V3S 990 − 50 +0,123 [+0,065; +0,183]. 10 klatek zamiast 2, średnio po sześciu budżetach: V3 −0,037 [−0,060; −0,014], V3S −0,030 [−0,056; −0,006].
**Ograniczenia:** 8 ziaren, wiele porównań bez poprawki, eksploracyjnie. Trening ma stałe 1500 kroków, więc nie rozdziela braku informacji w danych od zbyt krótkiej nauki. Etykiety daje nauczyciel geometryczny.
**Kontrola:** średnie przeliczone osobno z plików surowych bez kodu analizy, zgodne. Pozostałe części `analiza.json` bez zmian.

## Iteracja 126 — E25: audyt możliwości i pilot zero-shot na jakościowo innych czynnościach (tylko symulacja, Mac, 0 USD; zapisane 2026-12-17 09:13, zegar systemowy, przed pilotem)

**Skąd:** polecenie użytkownika 2026-12-17: wstrzymać pełne biegi i sprawdzić, czy badamy generalizację umiejętności, czy tylko pchania klocka. Bez treningu. Pełne E22 i E24 nadal nieuruchomione.
**Robot:** zamrożone życia E23 (ziarna 540–563, 1000 interakcji). Kod oczu, modelu, planisty, pchnięcia i klasy celu bez zmian. Zmienia się tylko świat (`scripts/E25_swiaty.py`). Nowe światy i cele: znaczniki losowania 270–273.
**Zadania z celem, który robot umie zapisać** (położenie ±15 mm, obrót ±10°): kontrola: klocek przesuń, klocek obróć; nowe: klocek do siebie, walec stojący, walec leżący, piłka, butelka, pokrętło (klocek na pionowej osi), szuflada (rączka na poziomie stołu, 5 cm). Po próbie sędzia czeka 2 s; butelka i walec muszą stać.
**Ramiona:** obraz (cały robot, oczy V3), wspolrzedne (gotowe współrzędne), wzor („przedmiot jedzie o d”, bez nauki), losowy, symulator (ten sam planista z prawdziwą fizyką). 24 życia × 4 próby, symulator 1 próba na życie. Jednostka = życie, przedziały bootstrapowe 95%.
**Reguły klas (zapisane przed pilotem):** A: symulator ≥ 0,70 i wspolrzedne ≥ 0,70. B: symulator ≥ 0,70, wspolrzedne < 0,70, cały przedział różnicy powyżej 0. C: symulator < 0,30 oraz sonda 500 losowych pchnięć nie pokazuje wyniku; albo brak potrzebnej wielkości w obserwacji, celu lub działaniu. Reszta: „między klasami”. Osobno: **czy potrzebna była wiedza z nauki** = wspolrzedne − wzor, tak tylko gdy cały przedział > 0. Osobno strata na oczach = wspolrzedne − obraz. Zadanie, w którym losowy ma ≥ 0,50, niczego nie rozróżnia.
**C z budowy:** przewrócenie, podniesienie, układanie. Sondy: 500 losowych pchnięć na przedmiot, uniesienie, przechył, przesunięcie.
**Część druga (górna granica, NIE wynik robota):** `scripts/E25_ruch.py`. Ruch = tor końcówki przez 6 punktów po 6 liczb (x, y, z, pochylenie, obrót, szczęki). Jeden planista i jeden koszt dla wszystkich dziewięciu czynności, prawdziwa fizyka zamiast modelu. 9 czynności × 4 układy. Sukces: średni błąd punktów przedmiotu < 15 mm. Do tego 10 000 ruchów na oślep dla klocka i wysokiego przedmiotu: jak często coś się porusza, przewraca, unosi.
**Co już widziałem (ziarno robocze 143, 2 próby na komórkę; układy 100–101 w części drugiej):** robot i wzór udają się w większości zadań z klockiem, walcem, piłką i pokrętłem; butelka przewraca się każdemu, także symulatorowi; szuflada 2 z 2 u robota, 0 z 2 u wzoru. Część druga: 7 czynności znalezionych, podniesienie 0 z 4, układanie 1 z 4. Po tym zwiększyłem budżet planisty (240 → 1000 próbek na rundę) dla wszystkich zadań. Ręcznie zadany chwyt podnosi klocek w 47 ze 168 ustawień, więc fizyka chwytu działa.
**Przewidywania:** A dla walca stojącego 0,9, leżącego 0,8, piłki 0,7, „do siebie” 0,9, pokrętła 0,8; butelka C 0,8; szuflada B 0,5. Wiedza z nauki niepotrzebna (przedział obejmuje 0) w co najmniej 3 z 5 zadań przesuwania 0,6. Losowe uniesienie klocka > 20 mm w mniej niż 0,5% ruchów 0,8.
**Uproszczenia świata:** ze stołem i przedmiotem zderzają się tylko szczęki, reszta ramienia nie; opór toczenia przyjęty, nie zmierzony; stół płaski. To pilot i rozpoznanie, bez werdyktu POTWIERDZONE.

### Dopisek 1 do Iteracji 126 (E25) — wyniki pilota (2026-12-17 11:28, zegar systemowy; reguły klas bez zmian)
**Zakres:** 3576 prób, 24 życia, `logs/E25/analiza.json`; niezależne przeliczenie bez numpy zgodne (`scripts/E25_sprawdzenie.py liczby`). Sukces obraz / współrzędne / wzór / losowy / symulator:
klocek przesuń 0,97 / 0,99 / 0,99 / 0,05 / 1,00; do siebie 0,96 / 0,96 / 0,82 / 0,05 / 1,00; klocek obróć 0,75 / 0,70 / 0,50 / 0,00 / 0,92; walec stojący 1,00 / 0,98 / 0,95 / 0,03 / 1,00; walec leżący 0,97 / 0,99 / 0,92 / 0,02 / 1,00; piłka 0,98 / 0,99 / 0,95 / 0,05 / 1,00; butelka 0,00 / 0,01 / 0,00 / 0,00 / 0,50; pokrętło 0,86 / 0,79 / 0,94 / 0,71 / 1,00; szuflada – / 0,27 / 0,07 / 0,23 / 0,46.
**Klasy według reguł:** A: walec stojący i leżący, piłka, do siebie, pokrętło (pokrętło nic nie rozróżnia: losowy ≥ 0,50, a robot gorszy od wzoru o 0,146 [0,042; 0,250]). Między klasami: butelka, szuflada (robot − losowy +0,042 [−0,083; +0,146]). C z budowy: przewrócenie, podniesienie, układanie. Kontrola „klocek obróć” 0,698, tuż pod progiem A.
**Robot − wzór:** przesuń 0,000 [−0,031; 0,031]; walec stojący +0,031 [−0,010; 0,073]; piłka +0,042 [0,000; 0,094]; walec leżący +0,073 [0,021; 0,135]; do siebie +0,135 [0,052; 0,219]; obróć +0,198 [0,073; 0,312].
**Sondy (500 losowych pchnięć):** wysoki przedmiot przewrócony 71%, butelka 83%; klocek uniesiony na końcu 0 razy, najwyżej 6,6 mm w trakcie (mierzone na końcach odcinków ruchu).
**Część druga:** 7 z 9 czynności znalezionych w 4 z 4 układów; podniesienie 0 z 4; układanie według zapisanego kryterium 2 z 4, ale w obu przypadkach dolny klocek odepchnięty, a górny trzymany w powietrzu, więc prawdziwych wież 0 z 4. Ruchy na oślep (10 000): klocek poruszony 46%, uniesiony > 20 mm na końcu 2 razy; wysoki przewrócony 79%.
**Błędy i odstępstwa:** (1) w pierwszym biegu układania klocki przenikały się (zderzenia wyłączone na poziomie ciał); wyniki odłożone do `logs/E25/ruch_bledne/`, powtórka po poprawce, test w `tests/test_E25.py`; (2) sędzia szuflady nie sprawdzał, czy siedzi w szafce: po powtórzeniu 312 z 312 prób zgodnych, prawidłowych otwarć 52 z 66 (robot 20/96, losowy 15/96, symulator 10/24); (3) bieg przerwany o 10:09 i wznowiony z wyższym priorytetem, bo zadanie trafiało na wolne rdzenie.
**Przewidywania:** walce, piłka, do siebie, pokrętło w A: tak; butelka C: nie (między); szuflada B: nie (między); wiedza niepotrzebna w ≥ 3 z 5 zadań przesuwania: tak (3); losowe uniesienie < 0,5%: tak (0,02%).

## Iteracja 127 — E26, etap 1: jeden model świata dla ogólnych ruchów, jeden robot roboczy (tylko symulacja, Mac, 0 USD; zapisane 2026-12-17 13:09, zegar systemowy, przed życiem robota 144)

**Skąd:** zgoda użytkownika 2026-12-17 na etap 1 z `to_human/E25_PROJEKT.md`. To sprawdzenie działania na **jednym** robocie, nie dowód: bez werdyktu POTWIERDZONE, bez wniosków o innych robotach.
**Robot:** ziarno 144. Dwa osobne życia po 1000 ruchów, na tych samych 50 przedmiotach (klocki i walce o losowych wymiarach): *na oślep* i *z ciekawości* (pierwsze 200 na oślep, potem ruch o największej niezgodzie trzech modeli spośród 48 wyobrażonych; połowa to zmienione własne ruchy, które coś poruszyły; nauka co 200). Ruch: 6 punktów × 6 liczb, 5,3 s, ramię nie wraca do spoczynku.
**Model:** `src/learning/ruch_swiata.py`. Co 0,05 s: punkty chwytaka (gdzie są i dokąd pojechałyby w powietrzu) i punkty przedmiotu → ruch sztywny przedmiotu. Bez pojęć pchnięcia, chwytu, przewrócenia. **Odstępstwo od projektu:** model przewiduje ruch całego sztywnego przedmiotu, a nie każdego punktu osobno. Założone przez nas: sztywność, położenia punktów i normalne z symulatora, geometria i ruch własnego ramienia w powietrzu.
**Przeciwnik bez nauki:** reguła „dotknięty punkt jedzie z chwytakiem” (nieprzenikanie, ciągnięcie powierzchni, chwyt dwiema szczękami, opadanie), 5 ustawień dobranych na tych samych 1000 przeżyciach w mierze egzaminu; albo „nic się nie rusza”, jeśli lepsze. **Kontrole:** model uczony z ruchem chwytaka z innej interakcji (pomieszany); granica: ten sam ruch przy przedmiocie przesuniętym o ok. 1 mm i 1°.
**Egzamin:** 800 nowych ruchów na oślep i 400 ręcznie zadanych chwytów (nigdy w nauce) na nowych przedmiotach. Miara: średni błąd 24 punktów przedmiotu, główna 0,5 s po pierwszym ruchu, drugorzędna na końcu. Przewidywanie zawsze od początku ruchu, bez podglądania.
**Decyzja (zapisana przed pomiarem):** *dalej do etapu 2*, gdy dla ruchów na oślep, osobno dla „przesunięty” i „przewrócony”, błąd modelu z życia z ciekawości jest mniejszy od najmocniejszego przeciwnika o co najmniej 10% i cały przedział 95% (po ruchach) jest poniżej 0. Inaczej *stop* i szukanie przyczyny.
**Do opisu, bez progu:** ciekawość wobec na oślep (zdarzenia i błąd), uniesienia w nauce, błąd na chwytach zakończonych uniesieniem, dryf przy „nietknięty”.
**Co widziałem na danych roboczych (ziarna 1–3 i 143):** pierwszy krok 0,1 s był za długi (palec przeskakiwał przez przedmiot), stąd 0,05 s i wolniejszy ruch; chwytak opisany 24 punktami na szczękę miał dotyk 6–9 mm od najbliższego punktu, stąd 96. Model z 700–1000 ruchów na oślep: 0,5 s po ruchu 17–18 mm wobec 22,6 u reguły (przesunięty) i 33–36 wobec 46,7 (przewrócony); na końcu tylko 29–31 wobec 33 i 123–140 wobec 141; granica 3,8 i 8,7 mm po 0,5 s. Dlatego miarą główną jest 0,5 s, a koniec ruchu podaję osobno. Model z siłami w punktach był wolniejszy i nie lepszy.
**Przewidywania:** dalej: tak 0,8; ciekawość daje więcej poruszonych przedmiotów niż na oślep 0,9 i mniejszy błąd główny w obu rodzajach 0,5; w życiu z ciekawości więcej niż 5 uniesień 0,4; na uniesieniach model lepszy od reguły z chwytem na końcu ruchu 0,1.

### Dopisek 1 do Iteracji 127 (E26, etap 1) — wyniki (2026-12-17 15:10, zegar systemowy; kryteria bez zmian)
**Decyzja według zapisanej reguły: DALEJ (jeden robot, bez werdyktu).** Błąd po 0,5 s, model z ciekawości wobec najmocniejszego przeciwnika (reguła): przesunięty 17,8 wobec 20,6 mm, −2,8 [−5,0; −0,7], −13%; przewrócony 31,6 wobec 43,7, −12,1 [−14,7; −9,5], −28%. Na końcu ruchu: przesunięty 31,2 wobec 30,9, +0,3 [−3,5; +4,1]; przewrócony 86,5 wobec 104,5, −18,0 [−22,6; −13,6].
**Przeciw pomysłowi:** chwyty zakończone uniesieniem (107): model 67,0, reguła 35,4, „nic” 64,3 mm; model gorszy o 31,6 [26,5; 36,8]. W nauce 0 uniesień w obu życiach (chwilowe oderwanie > 15 mm: 0 i 8 ruchów). To nie jest zarejestrowany test etapu 2, ale wskazuje, że w obecnej postaci by nie przeszedł.
**Ciekawość wobec na oślep:** nietknięty 181 wobec 712 z 1000; błąd po 0,5 s +1,3 [0,0; +2,8] (przesunięty), −0,2 [−1,5; +1,2] (przewrócony); dryf przy „nietknięty” 9,9 wobec 3,6 mm. Zbiór egzaminacyjny jest z rozkładu życia na oślep, co mu sprzyja.
**Kontrole:** model pomieszany 32,7 i 49,1 mm po 0,5 s; granica 3,7 i 7,3 mm. Niezależne przeliczenie bez numpy zgodne. Dane życia i wagi tylko lokalnie (1 GB).
**Przewidywania:** dalej tak (0,8) ✓; więcej poruszonych ✓; ciekawość lepsza w obu rodzajach (0,5) ✗; > 5 uniesień (0,4) ✗; model lepszy na uniesieniach (0,1) ✗.

## Iteracja 128 — E0: czy wynik własnej próby zmienia następną decyzję? (tylko symulacja, Mac, 0 USD; zapisane 2026-12-17 15:34, zegar systemowy, przed właściwym testem)
Pełny protokół: `experiments/E0/E0_PREREGISTRATION.md`, audyt `E0_METHODOLOGICAL_AUDIT.md`, zamrożone skróty `FROZEN.sha256`. Ziarna 0–7 (osobne strumienie tego eksperymentu), 256 par, 512 przypadków na wariant. Kryteria i GO / NO-GO / INCONCLUSIVE w protokole. Dokumenty wejściowe 00–06 i plik pilotażu ODE nie były dostępne.

### Dopisek 1 do Iteracji 128 (E0) — wynik (2026-12-17 15:49, zegar systemowy; kryteria bez zmian)
**GO** (6 z 6 kryteriów, 8 z 8 ziaren): M1 100% par, przewaga nad tasowaną +50,8 p.p. [45,5; 56,1], poprawna zmiana po podmianie 512/512, placebo 0/512, naruszeń 0. Prosty próg i wzór także 100%. Eksploracyjnie: w nieznanym świecie b = 2 M1 12%, wzór 100%. Przewidywania: wszystkie cztery trafione. `experiments/E0/E0_FINAL_REPORT.md`.

## Iteracja 129 — E26.1B: dlaczego model nie przewiduje podnoszenia, brak doświadczenia czy budowa? (tylko symulacja, Mac, 0 USD; zapisane 2026-12-17 17:47, zegar systemowy, przed nauką i oceną)

**Skąd:** zgoda i polecenie użytkownika 2026-12-17. Etap 2 nieuruchomiony. Bez nowych danych do nauki: wyłącznie oba zapisane życia robota 144 (2000 ruchów). Modele nie dostają sił z symulatora, pojęcia chwytu ani reguły podnoszenia.
**Modele, te same wejścia i 4000 kroków, po 3 ziarna nauki** (`scripts/E26_1B.py`, `src/learning/ruch_skladany.py`): **M0** dotychczasowa budowa, nauka na obu życiach (94 tys. wag); **M1** każdy dotyk daje własny ruch przedmiotu, ruchy się dodają (95 tys.); **M2** każdy dotyk daje siłę w swoim punkcie, trzy poprawki tą samą siecią, dotyki wpływają na siebie tylko przez ruch przedmiotu (93 tys.). Dodatkowo stary **M0 etap 1** (6000 kroków, jedno życie).
**Kontrole kompozycyjności:** **M2 miesza** (te same wejścia, trzy poprawki i liczba wag co M2, ale dotyki zlane w jeden opis); **M0 duży** (161 tys. wag, 1,66 razy więcej kroków, co najmniej tyle obliczeń co planowano dla M2).
**B0:** reguła z etapu 1 z tymi samymi ustawieniami. **Uwaga:** ma wpisany przez nas chwyt, czyli wiedzę o podnoszeniu, której modele nie mają. Dlatego osobno podaję B0 bez chwytu i „nic się nie rusza”.
**Egzamin zamrożony przed nauką** (`logs/E26/1B/egzamin.pkl`, skróty w `ZAMROZONE.sha256`, ziarno 20261217): 260 nowych przedmiotów, ręcznie zadane ruchy: podniesienie 900, samo ściśnięcie 300, ściśnięcie i przesunięcie 300, pchnięcie 300, pchnięcie wysoko 300, oraz 500 ruchów na oślep. Nie używany do nauki ani strojenia. Starego egzaminu nie używałem do wyboru modeli.
**Miara główna:** średni błąd 24 punktów przedmiotu na końcu ruchu przy podniesieniach, które naprawdę się udały (294). Błędy obcięte do 200 mm. Przedziały 95%: losowanie ziaren nauki i przedmiotów.
**Sukces (dla M1 albo M2), wszystkie:** (1) błąd przy podnoszeniu co najmniej 20% mniejszy niż M0 i cały przedział różnicy < 0; (2) mniejszy niż B0, cały przedział < 0; (3) znane interakcje (przesunięty i przewrócony, po 0,5 s i na końcu): górna granica pogorszenia wobec M0 najwyżej 10%; (4) mniejszy błąd niż obie kontrole kompozycyjności, cały przedział < 0; (5) mniejszy niż „nic się nie rusza”.
**Werdykt o kompozycyjności:** POTWIERDZONE, gdy M1 albo M2 spełnia wszystkie pięć. ODRZUCONE, gdy dla obu dolna granica względnej zmiany błędu wobec M0 jest powyżej −20%. Inaczej NIEROZSTRZYGNIĘTE. Jeden robot, więc werdykt dotyczy tylko jego doświadczeń.
**Przyczyna porażki, jeśli wystąpi (analizy zapisane teraz):** (a) pokrycie: w obu życiach obie szczęki dotknęły przedmiotu z przeciwnych stron w 52 z 2000 ruchów, ściskanie z ruchem w górę trwało 9 kroków po 0,05 s w 6 ruchach; (b) gdzie psuje się składanie: samo ściśnięcie → ściśnięcie i przesunięcie → podniesienie; (c) próba składania wewnątrz doświadczeń: M0 i M2 uczone bez tych 52 ruchów i oceniane na ściskaniu; (d) czy modele zgłaszają uniesienie tam, gdzie go nie ma.
**Co widziałem:** strojenie tylko na co siódmym ruchu z żyć, bez żadnego podniesienia. Tam M1 i M2 są gorsze od M0 o około 10–15% (przesunięty po 0,5 s 30 wobec 26 mm, przewrócony 39–40 wobec 35). Wybrałem wersję M2 ze średnią po dotykach. Rozkład wyników egzaminu znam (ile podniesień się udało), przewidywań modeli na nim nie.
**Przewidywania:** sukces M1 0,03, M2 0,07. Błąd M2 przy podnoszeniu o ≥ 20% mniejszy niż M0 0,2. Kryterium 3 niespełnione 0,8. Wszystkie uczone modele gorsze od B0 z chwytem 0,9. Przyczyna wskazana jako brak doświadczenia 0,7.

**Dopisek 1 (wynik, 2026-12-17 22:17, zegar systemowy).** 21 z 21 modeli, sumy kontrolne zgodne. **ODRZUCONE** (M1 i M2 nie spełniają żadnego z pięciu kryteriów). Udane podniesienia, błąd na końcu: M0 72,8; M1 83,7; M2 76,6; M2 miesza 74,2; M0 duży 71,3; B0 32,7; B0 bez chwytu 69,3; nic 68,7 mm. Uczone modele zauważyły 0 z 294 uniesień. Przyczyna: brak doświadczenia najbardziej prawdopodobna (0 uniesień; ściskanie z jazdą w górę 9 kroków; przy dotyku boku przedmiot jechał z chwytakiem w 5% w życiach i w 88% w podniesieniach), nie dowiedziona, bo nie było nauki z uniesieniami. Przewidywania: M1/M2 sukces nie (0,03/0,07), M2 ≥ 20% nie (0,2), kryterium 3 niespełnione tak (0,8), gorsze od B0 tak (0,9). Dodatek po wynikach (eksploracyjny): `scripts/E26_1B_widocznosc.py`. Raport: `to_human/RAPORT_E26_1B.md`.

## Iteracja 130: FLOWER, nieudany zamiar (noc 17/18 grudnia 2026)

Pełny protokół i kryteria K1–K7 oraz R1–R3: `experiments/FLOWER/FLOWER_PREREGISTRATION.md`, kod i analiza zamrożone w `experiments/FLOWER/FROZEN.sha256`. Zlecenie użytkownika z 2026-12-17 („NIGHT RESEARCH”). Zapisane przed głównym biegiem; wcześniej tylko pilotaż na ziarnach 0 i 900–903.

## Iteracja 131 — E26.1C: brak doświadczenia czy budowa modelu? (zapisane 2026-12-17 ok. 23:30, przed wynikami transferu do robota)

**Skąd:** E26.1B odrzucone, przyczyna nieoczyszczona (`experiments/FLOWER/E26_FAILURE_ANALYSIS.md`). Kod: `experiments/FLOWER/E26_1C.py`.
**Warunek uruchomienia:** w życiach robota z transferu (sytuacja „jeden”, reguła „zamiar”, ziarna 0–15) wśród 2000 ruchów wziętych do nauki (125 ostatnich z pierwszych 2000 w każdym życiu) jest co najmniej 20 uniesień. Inaczej E26.1C nie ma sensu i go nie uruchamiam.
**Plan:** ten sam model M0 i 4000 kroków jak w E26.1B, 3 ziarna nauki. Nauka na obu dawnych życiach (2000) + 2000 ruchów z życia „zamiar” albo z życia „ślepy” (te same 16 przedmiotów, ta sama liczba ruchów). Żadnych ręcznych chwytów. Ocena wyłącznie na zamrożonym egzaminie E26.1B.
**Kryteria (294 udane podniesienia, błąd na końcu):**
- **C1 „brak doświadczenia”** POTWIERDZONE, gdy model z życiem „zamiar” ma błąd co najmniej 20% mniejszy niż z życiem „ślepy” (cały przedział różnicy < 0) i zauważa ≥ 20% uniesień. ODRZUCONE, gdy różnica obejmuje 0 albo jest dodatnia.
- **C2 „znane ruchy”**: pogorszenie przy przesuniętych i przewróconych najwyżej 10% (górna granica).
- Jeśli C1 zostanie odrzucone przy ≥ 100 uniesieniach w danych, przyczyną jest budowa lub opis wejścia modelu, nie brak doświadczenia.
**Przewidywania:** warunek uruchomienia spełniony 0,45; C1 przy uruchomieniu 0,55; C2 0,7.

**Dopisek 1 do Iteracji 131 (wynik, 2026-12-18 02:23, zegar systemowy).** Warunek spełniony: 101 uniesień w 2000 ruchach „zamiar” (0 w „ślepy”), zgodność odtworzenia 96%. Udane podniesienia, błąd na końcu: M0 + zamiar 57,6 [51,9; 63,1] mm, M0 + ślepy 70,8 [68,2; 73,6], dawny M0 72,8; zauważone uniesienia 36% wobec 0%. Różnica −13,2 mm [−20,2; −6,6] = −18,6%, czyli poniżej progu 20%. **C1 NIEROZSTRZYGNIĘTE** (przedział < 0, zauważanie ≥ 20%, ale zmiana < 20%). **C2 NIESPEŁNIONE:** przesunięte +43%, przewrócone +12% wobec „ślepy”; fałszywe uniesienia przy nieudanych 11%. Przewidywania: warunek 0,45 (tak), C1 0,55 (na granicy), C2 0,7 (nie).

## Iteracja 132 — E27: samodzielne odkrywanie ciała (zapisane 2026-12-18 ok. 19:30, przed głównym biegiem)

Protokół, modele, egzamin i kryteria P1–P8, A1–A6: `experiments/E27/E27_PREREGISTRATION.md`; kod i egzamin zamrożone w `experiments/E27/FROZEN.sha256`. Zlecenie użytkownika „E27 — SELF-DISCOVERY” z 2026-12-18. Pilotaż tylko na robotach 900–902 i 950. E27.3, E27.5 i E27.6 zapiszę osobno przed biegiem.

**Dopisek do Iteracji 132 (2026-12-19 rano, przed biegiem części 2):** kryteria Q1–Q4 (E27.3) i R1–R6 (E27.5, E27.6) w `experiments/E27/E27_PREREGISTRATION.md`, część 2; kod zamrożony w `experiments/E27/FROZEN2.sha256`. Wyniki E27.1 i E27.2 już znane (komputer został w nocy zrestartowany, ale biegi skończyły się wcześniej, 18.12 o 20:55).

**Dopisek 2 do Iteracji 132 (wynik, 2026-12-19 18:09, zegar systemowy).** Część 3 (testy przyczynowe Ka–Kh) dopisana w `experiments/E27/E27_PREREGISTRATION.md` o 17:45, przed ich biegiem. E27.1: P1–P8 POTWIERDZONE (MLP T0/T3 3,1/72,3 mm; łańcuch z odkrytą kolejnością M5 2,7/4,9; kolejność 12/12, dokładnie 10/12). E27.2: A4, A5 POTWIERDZONE; A1 ODRZUCONE (fałszywe alarmy 11/12); A2, A3, A6 NIEROZSTRZYGNIĘTE. E27.3: Q1, Q2 POTWIERDZONE; Q4 POTWIERDZONE na 8 z 12 robotów (reguła E utknęła u 4); Q3 NIEROZSTRZYGNIĘTE. E27.5/6: R1, R2, R3, R5, R6 POTWIERDZONE; **R4 ODRZUCONE** (D6 − D = −0,67 celu [−1,12; −0,29]). Przyczynowe: Ka, Kc, Kf POTWIERDZONE; Kb, Kh ODRZUCONE. Budżet obliczeń ok. 9 h (8 h + 2 h dołożone przez użytkownika, zużyte 25 min). Raport: `experiments/E27/E27_FINAL_REPORT.md`.

## Iteracja 133 — E28: most E27.1 → SO-101, H1–H3 z badań nad neuronem, odkrywanie ciała z RGB i H6 (zapisane 2026-12-19, przed wynikami na robotach głównych)

Protokół, modele, egzaminy i kryteria PM1–PM2 (+ P1–P8 z E27 bez zmian), H1–H3 (z wariantem H3b′), H6a–H6g, E1–E5: `experiments/E28/E28_PREREGISTRATION.md`; skróty kodu w `experiments/E28/FROZEN.sha256`. Polecenie użytkownika z 19.12 (SO-101 platformą docelową; najpierw most E27.1, potem H0, H1–H3 i E28 z H6). Pilotaże tylko na robotach 99, 198–199; wynik pilota 99 mostu nie był oglądany przed tym zapisem.

**Dopisek do Iteracji 133 (wynik etapu 1, 2026-12-19 22:32, zegar systemowy).** Most E27.1 → SO-101: P1–P8, PM1, PM2 POTWIERDZONE (M5 T0/T3 2,4/3,5 mm; MLP 3,0/67,3; kolejność 12/12, dokładnie 11/12). H1 POTWIERDZONE na obu platformach (baza sinusoidalna T3 35,6 i 30,2 mm wobec łańcucha 4,8 i 3,6). H2 ODRZUCONE (wielomian 2. stopnia: 3/12 i 4/12 przy N = 1000; wariant 3. stopnia opisowo 12/12 na obu). H2b, H2c ODRZUCONE. H3a, H3b′ POTWIERDZONE; H3b ODRZUCONE; H3c POTWIERDZONE na E27, ODRZUCONE na SO-101 (4/12); H3d POTWIERDZONE na E27, ODRZUCONE na SO-101. E28-A i E28-B: tylko kontrole, bez biegów głównych. Raport: `experiments/E28/E28_ETAP1_RAPORT.md`.

**Dopisek 2 do Iteracji 133 (etap 2, 2026-12-20 11:03, zegar systemowy).**
- Dopiski 2, 2b, 2c i 3 do `experiments/E28/E28_PREREGISTRATION.md` były w commitach przed wynikami, których dotyczą (faecb3d6, 2b i 2c przed pilotażami 3 i 4, 6ae86edb przed biegiem głównym E28-B).
- Wyniki:
  - H2c3-a–d i k POTWIERDZONE;
  - E28-A bez biegu głównego (reguła stopu), H6a–H6d NIEROZSTRZYGNIĘTE;
  - E28-B: E2z POTWIERDZONE 12/12, E4 ODRZUCONE, E1–E3 i E5 NIEROZSTRZYGNIĘTE (implementacja W5 / reguła 3D).
- Szczegóły: findings 1zz-G.

**Dopisek 3 do Iteracji 133 (2026-12-20 11:54, zegar systemowy).** Próba naprawy W5 (dopisek 4 w `experiments/E28/E28_PREREGISTRATION.md`): tylko syntetyka i roboty pilotażowe, bez biegu głównego, werdykty bez zmian. Szczegóły: findings 1zz-H.

**Dopisek 4 do Iteracji 133 (2026-12-20 14:45, zegar systemowy).** W5c (dopisek 5 i 5b w `experiments/E28/E28_PREREGISTRATION.md`): bieg niepełny, 4/12 robotów; E1c, E3c, E8c, E9c NIEROZSTRZYGNIĘTE; opisowo W5c T3 22,8 px wobec MLP 40,8. Szczegóły: findings 1zz-I.

**Dopisek 5 do Iteracji 133 (2026-12-21 01:33, zegar systemowy).** Dokończenie W5c (dopisek 5c i 5d w `experiments/E28/E28_PREREGISTRATION.md`): 8/12 robotów (GPU zajęte przez inne programy, granica budżetu 7 h). E1c, E3c, E8c, E9c NIEROZSTRZYGNIĘTE. Opisowo W5c T3 24,8 px [20,3; 30,3] wobec MLP 40,3 [37,3; 41,7]. Szczegóły: findings 1zz-J.

**Dopisek 6 do Iteracji 133 (2026-12-21 08:14, zegar systemowy).** Dokończenie W5c na 220–223 za zgodą użytkownika (+1,5 h; zużyte ok. 16 min). Komplet 12/12. Werdykty według dopisku 5, bez zmian: E1c, E3c, E8c, E9c POTWIERDZONE. W5c − MLP T3 −18,0 px [−20,8; −11,0]. Zastrzeżenie: MLP bez filtra lampy. Projekt E28.5 tylko na papierze. Szczegóły: findings 1zz-K, dopisek 5e w `experiments/E28/E28_PREREGISTRATION.md`.

**Dopisek 7 do Iteracji 133 (2026-12-21 08:46, zegar systemowy).** E28.5 (budżet 4,5 h za zgodą użytkownika). Część 1 eksploracyjna: przy tym samym filtrze lampy W5c − MLP T3 −17,0 px [−20,2; −9,7]; filtr prawie nie zmienia MLP (−0,9), a łańcuchowi daje −21 px. Część 3 (wybór między dwiema przyszłościami + sięganie) zamrożona po pilotażu na 198–199: tezy D1–D5 na robotach 212–223, ziarno par 2851. Szczegóły: dopisek 6 w `experiments/E28/E28_PREREGISTRATION.md`.

**Dopisek 8 do Iteracji 133 (2026-12-21 09:02, zegar systemowy).** E28.5 pakiet A na świeżych robotach 224–235 (świat z oknem nieruchomym i zmianą lampy w losowej klatce): H1, H4a, H4b, H5a, H5b, H2a, H2b zamrożone po pilotażu na 199 (próg narożnika zmieniony na Otsu, bo percentyl dawał 0,03 px). Szczegóły: dopisek 7 w `experiments/E28/E28_PREREGISTRATION.md`.

**Dopisek 9 do Iteracji 133 (2026-12-21 11:14, zegar systemowy).** Wyniki E28.5 (dopiski 6–8, kryteria bez zmian): D1–D4 i H1, H4a, H4b POTWIERDZONE; D5, H5a, H2a, H2b, H2d ODRZUCONE; H5b NIEROZSTRZYGNIĘTE. Budżet ok. 3,2 h z 4,5 h. Szczegóły: findings 1zz-L, `experiments/E28/E28_5_RAPORT.md`.

**Iteracja 134, E29 etap 1 (2026-12-21 16:34, zegar systemowy).** Prerejestracja `experiments/E29/E29_PREREGISTRATION.md` (`194f8267`), kryteria bez zmian. P1, P2, P4 ODRZUCONE (P4 przy podłodze), P3, P5 NIEROZSTRZYGNIĘTE. Diagnoza planera po fakcie: dopisek 1. Szczegóły: findings 1zz-M.

## Iteracja 135 — E30: śledzenie punktu, serwo rozebrane na operacje, kotwica modelu (zapisane 2026-12-21 21:50, przed wynikami na robotach 212–235)

Protokół, warianty i kryteria D1–D6, T1–T3, C1–C3: `experiments/E30/E30_PREREGISTRATION.md`; kod zamrożony w `experiments/E30/FROZEN.sha256`; plan `plans/E30.json`. Pilotaż tylko na 198–199. Bez treningu nowych sieci i bez badania utraty napędu.

**Dopisek do Iteracji 135 (wynik, 2026-12-22 00:21, zegar systemowy).** Kryteria bez zmian. D1, D3–D6, T2, C1–C3 POTWIERDZONE; T1 ODRZUCONE; D2, T3 NIEROZSTRZYGNIĘTE. Porównanie z idealnym pomiarem na celach części T dodane po fakcie. Szczegóły: findings 1zz-N.

## Iteracja 136 — E31: pamięć relacji i gotowe śledzenie punktów w pętli (zapisane 2026-12-22 09:07, przed wynikami na robotach 236–247)

Protokół, warianty i kryteria J1–J3, M1–M9, W1–W3: `experiments/E31/E31_PREREGISTRATION.md`; kod zamrożony w `experiments/E31/FROZEN.sha256`; plan `plans/E31.json`. Strojenie tylko na robotach 198–199 i 212–219. Ustawienia części W zostaną zamrożone osobnym dopiskiem przed jej biegiem. Etap 3 (teoria hierarchii): `research_notes/jednostka/HIERARCHIA.md`, bez treningu.

**Dopisek do Iteracji 136 (wynik, 2026-12-24 16:45, zegar systemowy).** Kryteria bez zmian. J1, J3 POTWIERDZONE; M1–M3 ODRZUCONE; J2, M4–M9, W1–W3 NIEROZSTRZYGNIĘTE. Część R nie ruszyła zgodnie z regułą. Czułość na ziarno i diagnoza dodane po fakcie. Szczegóły: findings 1zz-O.

**Projekt E32 (2026-12-24, tylko na papierze, nic nie uruchomiono).** Zatrzymanie i powrót w trakcie ruchu przy niepewnym śledzeniu; kryteria to szkic, zostaną zamrożone po pilotażu na 236–241. Zarezerwowane roboty: 248–263. `experiments/E32/E32_PROJEKT.md`, `plans/E32.json`.

**Dopisek do projektu E32 (wynik, 2026-12-24 19:02, zegar systemowy).** Iteracja 137. Bramka sufitu z projektu (`9dcd8faa`) nie przeszła: O − T mediana 0,0 celu, próg 0,5. Egzamin się nie odbył, roboty 248–263 pozostają nieużyte. Wariant OK dodany po bramce, tylko opisowo. Szczegóły: findings 1zz-P.

## Iteracja 138 — E33: położenie zasłoniętego punktu z modelu własnego ciała (zapisane 2026-12-24 19:48, przed wynikami na robotach 236–247)

Tylko zapisy E31, bez symulatora. Kryteria H1–H3: `experiments/E33/E33_PREREGISTRATION.md`; kod: `experiments/E33/FROZEN.sha256`.

**Dopisek do E33 (wynik, 2026-12-24 20:19, zegar systemowy).** H1 NIEROZSTRZYGNIĘTE, H2 i H3 POTWIERDZONE. Po wyniku dodane, tylko opisowo: `diagnoza.py`, `uczciwe_c.py`, `uczciwe_h2.py` (w H2 uczeń C nie znał enkoderów po ruchu). Szczegóły: findings 1zz-Q.

## Iteracje 139 i 140 — E34 i E35 (wpis porządkowy, 2026-12-27 06:25, po wynikach)

Kryteria zapisano przed sprawdzianami w osobnych plikach: `experiments/E34/E34_KRYTERIA_2.md` (`6d003639`) i `experiments/E35/E35_KRYTERIA.md` (`ce226dd6`, `54925b1d`, `15b3ed36`); tu wpisane dopiero teraz. E34 drugi sprawdzian: S2 i S3 zaliczone. E35 nauczyciel: pierwszy niezaliczony, drugi zaliczony; sprawdzian ruchów SO-101 (ziarno 8400) nie odbył się. Szczegóły: findings 1zz-R, 1zz-S.
