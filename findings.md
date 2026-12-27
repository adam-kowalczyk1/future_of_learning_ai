# Findings — żywa synteza (aktualizowana po każdej iteracji)

Etykiety: `[VERIFIED]` policzone tutaj w kodzie albo przeczytane przeze mnie w tej sesji; `[REPORTED]` z notatek przeglądu literatury (`research_notes/Oszczędny trening modeli od zera/*.md`, czytane przez wątki pomocnicze ze źródeł pierwotnych; liczb nie sprawdzałem sam w źródle); `[INFERRED]` mój wniosek z liczb; `[HYPOTHESIS]`; `[NOT VERIFIED]`.

## 1. Iteracje

(Wpisy w formacie protokołu poniżej, w kolejności zakończenia.)

### Punkt odniesienia dla ewaluatora LLM (kontrola „odruchowa”) `[VERIFIED]`
Klasyczne kompresory na tym samym korpusie, bpb(val | train) = (|C(train+val)| − |C(train)|)·8/|val|: zlib-9 2,117; bz2-9 1,624; LZMA-9e 1,316 (28 s na jednym rdzeniu CPU, bez mnożeń zmiennoprzecinkowych). Gęsty Transformer fp96 po 16,4 M tokenów: 2,041 / 2,032 (dwa seedy). Zastrzeżenie: kompresory widzą cały strumień walidacyjny i cały zbiór treningowy jako słownik, a Transformer okna po 128 bajtów, więc to nie jest ten sam protokół; liczba pokazuje jednak, że korpus stron man jest silnie powtarzalny i że mechanizmy kopiujące są tu bardzo tanie.

```text
Iteracja: 3 | Domena: LLM
Oś przełomu & Mechanizm: pamięć zamiast arytmetyki — „uczenie = zliczanie”. Haszowane n-gramy bitowe
  (rzędy 1,2,3,4,5,6,8,12; na rząd tablica 2^b × 2 liczników uint16), jedno przejście po danych, same
  inkrementacje, wygładzanie Dirichleta p_k = (n1 + α·p_{k−1})/(n0 + n1 + α). Bez gradientu.
Kotwica problemu & Odrzucone ukryte założenie: że model predykcyjny tekstu trzeba uczyć gradientem.
  Motywacja liczbowa: LZMA 1,316 bpb w 28 s CPU [VERIFIED]; haszowana tablica n-gramów w rekordzie #92
  modded-nanogpt [REPORTED].
Bilans liczb (FLOPs/VRAM, Energia, Dane, Jakość):
  - Obliczenia: 1,46×10^9 inkrementacji w treningu (64 na bajt) [VERIFIED] wobec 2,78×10^13 MAC dla fp96
    na 16,4 M tokenów [INFERRED, wzór analityczny] → ok. 19 000× mniej operacji. Uczenie 24–31 s na jednym
    rdzeniu CPU przy równoległym obciążeniu maszyny [VERIFIED].
  - Pamięć: 1,05 / 8,4 / 67 / 537 MB (b = 15/18/21/24).
  - Energia (model analityczny 7 nm, nie pomiar): trening 0,041 J (tablice 1 MB w SRAM) do 3,8 J (537 MB w DDR)
    wobec 47 J samej arytmetyki FP32 dla fp96 [INFERRED ze stałych REPORTED].
  - Dane: 22,9 M bajtów, jedno przejście.
  - Jakość: val bpb 7,307 / 6,966 / 6,226 / 4,267 [VERIFIED] wobec 2,041 / 2,032 dla fp96.
Dowód / Literatura / Kod [etykiety]: legacy/ngram_bench.py, logs/iter03_ngram.json, commit 41f2171 [VERIFIED].
  Test poprawności: suma p po 256 bajtach = 1,0; model bez tablic = 8,000 bpb [VERIFIED].
  Złapany błąd: pierwsza wersja (estymator bajtowy z haszowaniem par) dawała 0,87 bpb przy 4096 komórkach,
  bo kolizje zawyżały p celu, a rozkład nie sumował się do 1 — wynik odrzucony przed prerejestracją.
Test Zabójczy (Killer Test) & Kontrola negatywna: ten sam zamrożony ewaluator co Transformer (6400 okien × 128 B).
  Kontrola: gęsty Transformer fp96 (1,009 MB, 16,4 M tokenów). H3a (równa pamięć): 7,307 vs 2,037 → nie.
  H3b (dowolna pamięć): 4,267 vs 2,037 → nie.
  Mechanizm porażki [INFERRED]: w rzędzie 12 jest ok. 1,8×10^8 wpisów (kontekst, prefiks bitowy) na 1,7×10^7
  komórek (b = 24), czyli ~11 obcych kontekstów na komórkę; rekurencja ufa licznikom tym bardziej, im są większe,
  więc ostatnie rzędy nadpisują dobre estymaty niskich rzędów szumem. α wybrane = 4, górna krawędź siatki,
  dla wszystkich rozmiarów [VERIFIED] — objaw nadmiernego zaufania do liczników.
Werdykt: ODRZUCONE  (Decyzja pętli: DISCARD dla haszowania bez weryfikacji kontekstu; kod zostaje jako zapis wyniku negatywnego)
Następne pytanie: czy ten sam mechanizm z weryfikacją kontekstu (dokładne liczniki, odejmowanie bezwzględne,
  niewidziany kontekst oddaje masę niższemu rzędowi) schodzi poniżej Transformera na tym ewaluatorze? → Iteracja 4.
```

```text
Iteracja: 2 | Domena: Robotyka (tylko symulacja)
Oś przełomu & Mechanizm: efektywność danych przez model świata. MLP 18→128→128→4 uczony od zera na 50 epizodach
  (150 s interakcji, 5 rund po 10 epizodów) przewiduje Δstan z (stan, 5 ostatnich akcji, akcja); polityka MLP
  22→64→64→2 trenowana gradientem przez model w wyobraźni (horyzont 0,6 s). Historia akcji na wejściu polityki
  pozwala kompensować opóźnienie aktuacji 50 ms.
Kotwica problemu & Odrzucone ukryte założenie: że sterowanie uczone wymaga tysięcy epizodów albo wielkiego
  modelu; oraz założenie odwrotne, że przy małym budżecie prosty PID jest nie do pobicia.
Bilans liczb (FLOPs/VRAM, Energia, Dane, Jakość):
  - Dane: 50 epizodów × 3 s = 150 s; już po 10 epizodach (30 s) J = 0,107–0,109 [VERIFIED].
  - Obliczenia treningu: 269–323 s na CPU M1 Max (4 wątki, maszyna obciążona innymi biegami) [VERIFIED].
  - Wnioskowanie: 5 632 MAC na krok polityki wobec ~12 mnożeń i dodawań w PID, czyli ~470× więcej arytmetyki;
    w liczbach bezwzględnych 5 632 × 1,69 pJ ≈ 9,5 nJ na krok, ~1 µW przy 100 Hz [INFERRED ze stałych 7 nm
    REPORTED] — pomijalne wobec mocy serw. Brak enkodera wizyjnego, bo stan jest proprioceptywny.
  - Jakość, J = średni |q − q*| [rad] na 30 zadaniach testowych [VERIFIED]:
      polityka z modelu świata, 50 ep.: 0,1016 / 0,1049 / 0,1014 (średnia 0,1026; błąd końcowy 0,0012–0,0049)
      PID-50 (ten sam budżet):          0,2015 / 0,2287 / 0,1785 (średnia 0,2029; błąd końcowy 0,054–0,064)
      PID-oracle (55 000 epizodów strojenia):              0,1391 (błąd końcowy 0,0242)
      PD + kompensacja grawitacji z prawdziwego modelu:    0,1115 (błąd końcowy 0,0088)
Dowód / Literatura / Kod [etykiety]: legacy/arm_wm.py, logs/iter02_arm.json, prerejestracja w commicie a778d5c
  [VERIFIED]. Symulator: energia przy zerowym tarciu 0,45893 → 0,45911 J po 2 s [VERIFIED]. Literatura:
  DayDreamer (A1 chodzi po ~1 h), SPI-Active (~40 s aktywnie dobranych danych zmniejsza błąd o 42–63%) [REPORTED].
Test Zabójczy (Killer Test) & Kontrola negatywna: trzy kontrole PID jak wyżej.
  H2b (lepiej niż PID-oracle): TAK, 0,1026 < 0,1391 w każdym z 3 seedów (−26%).
  H2a (lepiej niż PID-50 o więcej niż 2σ, σ = rozstęp PID-50 = 0,0502): wg litery NIE — próg 0,1025, wynik 0,1026.
  Kryterium H2a było wadliwe: margines szumu brałem z chwiejności słabszej kontroli, więc wymagało poprawy
  o ≥49,5% (uzyskano 49,4%), choć metoda bije górną granicę całej klasy PID.
Werdykt: NIEROZSTRZYGNIĘTE  (Decyzja pętli: PROCEED — replikacja 2b na świeżych seedach 10–14 z kryterium
  pełnej separacji zapisanym przed startem)
  Uwaga o odstępstwie: litera prerejestracji dawała ODRZUCONE (H2a niespełnione o 0,0001 rad). Zapisuję
  NIEROZSTRZYGNIĘTE, bo H2b jest spełnione we wszystkich seedach, a nie POTWIERDZONE, bo własnego kryterium
  nie wolno mi poprawiać po obejrzeniu wyniku. Rozstrzyga replikacja 2b.
Następne pytanie: czy przewaga utrzymuje się na świeżych seedach (2b) i poza rozkładem — inna masa, tarcie,
  opóźnienie (Iteracja 5)?
```

```text
Iteracja: 2b | Domena: Robotyka (tylko symulacja) — replikacja potwierdzająca Iteracji 2
Oś przełomu & Mechanizm: ten sam co w Iteracji 2 (model świata + trening polityki w wyobraźni, 50 epizodów),
  świeże seedy 10–14 dla metody i 110–114 dla PID-50; kryteria pełnej separacji zapisane przed startem.
Kotwica problemu & Odrzucone ukryte założenie: że wynik Iteracji 2 był szczęściem trzech seedów albo
  artefaktem wadliwego kryterium szumu.
Bilans liczb (FLOPs/VRAM, Energia, Dane, Jakość):
  - Dane: 50 epizodów (150 s); po 10 epizodach J = 0,1069–0,1094 [VERIFIED].
  - Obliczenia: 258–351 s treningu na CPU na seed (maszyna obciążona) [VERIFIED].
  - Jakość J [rad] [VERIFIED, logs/iter02b_arm.json]:
      polityka z modelu świata, 50 ep.: 0,1020 / 0,1017 / 0,1020 / 0,1017 / 0,1020
      PID-50:                           0,2046 / 0,2223 / 0,3118 / 0,2290 / 0,2780
      PID-oracle 0,1391; PD + kompensacja grawitacji-oracle 0,1115
Dowód / Literatura / Kod [etykiety]: legacy/arm_wm.py --seed0 10 --seeds 5; prerejestracja w commicie 315c847.
Test Zabójczy (Killer Test) & Kontrola negatywna:
  C1 (każdy seed metody lepszy od każdego seeda PID-50): TAK, 0,1020 < 0,2046 (szansa losowa 1/252).
  C2 (każdy seed metody lepszy od PID-oracle): TAK, 0,1020 < 0,1391.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP — w granicach: symulacja własna, stan z propriocepcji, jedno zadanie)
  Łącznie z Iteracją 2: 8 z 8 seedów metody w zakresie 0,1014–0,1049; rozrzut metody 0,0035, rozrzut PID-50 0,13.
Następne pytanie: jak w Iteracji 5 — dłuższe okno historii akcji; oraz czy przewaga przetrwa luzy i strefę
  martwą serw (cechy SO-101), których symulator jeszcze nie ma.
```

```text
Iteracja: 5 | Domena: Robotyka (tylko symulacja)
Oś przełomu & Mechanizm: jakość poza rozkładem. Polityka z Iteracji 2 (model świata + wyobraźnia, 50 epizodów
  na obiekcie nominalnym) testowana BEZ ponownego uczenia na 7 zaburzonych obiektach; kontrole też bez strojenia.
Kotwica problemu & Odrzucone ukryte założenie: że polityka uczona w wąskim modelu świata jest krucha, a PID
  odporny z natury — czyli że zysk z Iteracji 2 znika po zmianie masy, tarcia albo opóźnienia.
Bilans liczb (FLOPs/VRAM, Energia, Dane, Jakość):
  - Dane i obliczenia: jak w Iteracji 2 (50 epizodów, ~5 min CPU na seed); test zero-shot nie zużywa danych.
  - Jakość J [rad], średnia z 3 seedów [VERIFIED, logs/iter05_ood.json]:
      obiekt               polityka WM   PID-oracle   PD+komp.(nominalna)   PID-50    WM / nominalny
      nominalny              0,1026       0,1391        0,1115              0,2029      1,00×
      masa członu 2 ×1,5     0,1159       0,1542        0,1356              0,2149      1,13×
      masa członu 2 ×2       0,1336       0,1740        0,1628              0,2308      1,30×
      tarcie ×2              0,1511       0,1919        0,1604              0,2514      1,47×
      tarcie ×0,5            0,0980       0,2503        0,1637              0,2417      0,95×
      opóźnienie 30 ms       0,1153       0,1265        0,1017              0,1767      1,12×
      opóźnienie 80 ms       0,1817       0,3010        0,2133              0,2826      1,77×
      szum czujników ×5      0,1045       0,1398        0,1117              0,2028      1,02×
  - Adaptacja +10 epizodów na zaburzonym obiekcie (opisowo): masa ×2: 0,1336 → 0,1284; tarcie ×2:
    0,1511 → 0,1521 (bez zysku); opóźnienie 80 ms: 0,1817 → 0,2142 (POGORSZENIE; seedy 0,243 / 0,210 / 0,190).
Dowód / Literatura / Kod [etykiety]: legacy/arm_ood.py, prerejestracja w commicie 315c847 [VERIFIED].
  Kontrola powtarzalności: ponowny trening z tymi samymi seedami odtworzył liczby Iteracji 2 co do 4. miejsca
  (0,1016 / 0,1049 / 0,1014) [VERIFIED].
Test Zabójczy (Killer Test) & Kontrola negatywna: PID-oracle, PD + kompensacja grawitacji wg modelu nominalnego,
  PID-50 — wszystkie na tych samych zaburzonych obiektach.
  H5a: polityka lepsza od PID-oracle na 7 z 7 zaburzeń (wymagane ≥6) → TAK.
  H5b: najgorsza degradacja 1,77× (opóźnienie 80 ms), próg 2× → TAK.
  Poza kryteriami: PD + kompensacja-oracle wygrywa z polityką przy opóźnieniu 30 ms (0,1017 vs 0,1153).
  Mechanizm porażki adaptacji [INFERRED]: polityka i model widzą 5 ostatnich akcji; przy opóźnieniu 8 kroków
  bieżący skutek zależy od akcji spoza okna, więc model nie może dopasować dynamiki, a dotrenowanie na 10
  epizodach psuje to, czego nauczył się wcześniej.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP / PROCEED WITH CAUTION — tylko symulacja, zaburzenia jednoczynnikowe,
  te same 3 seedy co w Iteracji 2; bez luzów, strefy martwej i limitów prędkości prawdziwych serw)
Następne pytanie: czy okno historii akcji dłuższe niż największe spodziewane opóźnienie (np. 10 kroków) usuwa
  pogorszenie przy 80 ms i pozwala adaptacji działać, bez straty na obiekcie nominalnym?
```

```text
Iteracja: 1 | Domena: LLM
Oś przełomu & Mechanizm: fizyka obliczeń — wagi ternarne {-1,0,+1} + aktywacje 8-bit trenowane od zera (QAT, STE),
  model poszerzony tak, by zajmował tyle samo bitów wag co gęsty FP16 (d = 240 vs d = 96; 1,016 vs 1,009 MB).
Kotwica problemu & Odrzucone ukryte założenie: że wagi muszą być FP16; ale też założenie z prac o BitNet, że
  zysk „na bit” jest darmowy — tu sprawdzane przy równych bitach ORAZ równych FLOPs treningu.
Bilans liczb (FLOPs/VRAM, Energia, Dane, Jakość):
  - Jakość, val bpb [VERIFIED, logs/*.json]:
      fp96        (1,009 MB, 16,4 M tokenów, 5,56×10^13 FLOPs):  2,0409 / 2,0324  (średnia 2,0366)
      tern240     (1,016 MB, 16,4 M tokenów, 3,02×10^14 FLOPs):  1,7561 / 1,7897  (średnia 1,7729)
      fp240       (5,841 MB, 16,4 M tokenów, 3,02×10^14 FLOPs):  1,6619
      fp96_flops  (1,009 MB, 89,0 M tokenów, 3,02×10^14 FLOPs):  1,6580
  - Podatek ternarny przy tej samej szerokości: +0,111 bpb (1,7729 vs 1,6619) [VERIFIED, 1 seed fp240].
  - Obliczenia treningu: krok QAT 1,9× wolniejszy niż FP tej samej szerokości (5,1 vs 9,8 it/s, czysty pomiar
    na MPS) [VERIFIED]. Wąski FP16 dochodzi do 1,7729 po ~40,4 M tokenów = 1,37×10^14 FLOPs, czyli 2,2× mniej
    FLOPs niż model ternarny, za cenę 2,5× więcej tokenów (kolejne przejścia po tym samym korpusie)
    [INFERRED, interpolacja krzywej].
  - Energia wnioskowania (model analityczny 7 nm, nie pomiar; legacy/energy_model.py): przy równych bitach
    i batchu 1: fp96 2,05 µJ/token, tern240 1,92 µJ/token → 1,07×, bo 1,77 µJ to pobranie wag z pamięci.
    Przy batchu 64: 0,310 vs 0,166 µJ → 1,9× (akumulator 32-bit) do 3,2× (założenia prac BitNet).
    Uwaga Amdahla: w tern240 iloczyny aktywacja × aktywacja w uwadze to ~40% arytmetyki przy kontekście 128.
  - Energia treningu (ta sama tabela): tern240 i fp96_flops po 255 J samej arytmetyki FP32, fp96 47 J [INFERRED].
  - Dane: ten sam korpus 23 MB; model szeroki jest 5,4× oszczędniejszy w tokenach, wąski w FLOPs.
Dowód / Literatura / Kod [etykiety]: legacy/lm_bench.py, run_iter01.sh, prerejestracja w commicie 3b5556d
  [VERIFIED]. Literatura: TriLM 3,9 B ≈ FloatLM 1,1 B w stracie; małe modele ternarne potrzebują ~2× szerszych
  warstw; energia BitNet wszędzie szacowana, koszt treningu nieraportowany [REPORTED]. Schemat BitLinear
  odtworzony z pamięci, niesprawdzony względem kodu Microsoftu [NOT VERIFIED].
Test Zabójczy (Killer Test) & Kontrola negatywna: σ = 0,0336 (rozstęp seedów tern240).
  H1a (równe bity, równe tokeny): 1,7729 < 2,0366 − 2σ = 1,9694 → TAK.
  H1b (równe bity, równe FLOPs treningu; gęsty baseline trenowany 5,43× dłużej): 1,7729 < 1,6580 − 2σ → NIE;
  wąski FP16 jest lepszy o 0,115 bpb.
  Dodatkowo: przy równych FLOPs treningu wąski FP16 (1 MB) dorównuje szerokiemu FP16 (5,8 MB): 1,658 vs 1,662.
Werdykt: NIEROZSTRZYGNIĘTE  (Decyzja pętli: CAUTION — nie rozwijać poszerzania ternarnego w tej skali)
  Model ternarny wygrywa tylko wtedy, gdy ograniczeniem jest liczba tokenów, a nie obliczenia treningu; przy
  stałym budżecie FLOPs i tej samej pamięci wnioskowania lepszy jest zwykły FP16 trenowany dłużej.
Następne pytanie: czy istnieje sposób trenowania ternarnego bez 5,4× narzutu FLOPs — np. bez wag ukrytych FP
  (pozycja 3 kolejki) — skoro literatura mówi, że mała aktualizacja wymaga licznika o wysokiej rozdzielczości?
```

```text
Iteracja: 4 | Domena: LLM
Oś przełomu & Mechanizm: pamięć zamiast arytmetyki, wersja poprawiona — dokładne liczniki n-gramów bajtowych
  (rzędy 1–12) z weryfikacją kontekstu kluczem 64-bit i interpolowanym odejmowaniem bezwzględnym. Uczenie =
  sortowanie i zliczanie w jednym przejściu, bez gradientu.
Kotwica problemu & Odrzucone ukryte założenie: jak w Iteracji 3; nowe równanie względem odrzuconej wersji:
  niewidziany kontekst oddaje całą masę niższemu rzędowi zamiast czytać liczniki obcych kontekstów.
Bilans liczb (FLOPs/VRAM, Energia, Dane, Jakość):
  - Jakość i pamięć [VERIFIED, logs/iter04_ngram_exact.json] (próg liczności → MB → val bpb):
      1 → 231,8 MB → 1,7362 | 2 → 86,4 → 1,9077 | 4 → 35,9 → 2,1884 | 16 → 8,57 → 2,9395 |
      64 → 2,34 → 3,9777 | 256 → 0,64 → 5,3105
  - Obliczenia: 128–151 s na jednym rdzeniu CPU (maszyna obciążona) [VERIFIED]; 16 sortowań po ~23 M kluczy,
    czyli rząd 10^10 porównań [INFERRED]. Gęsty fp96 dochodzi do 1,7362 po ~48,1 M tokenów = 1,63×10^14 FLOPs
    [INFERRED, interpolacja], więc ok. 4 rzędy wielkości więcej operacji elementarnych.
  - Pamięć: 230× więcej niż fp96 dla porównywalnej jakości; przycinanie do ~1 MB niszczy jakość.
  - Dane: 22,9 M bajtów, jedno przejście.
Dowód / Literatura / Kod [etykiety]: legacy/ngram_exact.py, prerejestracja w commicie 41f2171 [VERIFIED];
  test w kodzie: suma p po 256 bajtach = 1 [VERIFIED].
Test Zabójczy (Killer Test) & Kontrola negatywna: gęste Transformery z Iteracji 1 na tym samym ewaluatorze.
  H4a (pamięć ≤ 1,1 MB): 5,3105 vs 2,0366 → NIE.
  H4b (dowolna pamięć): 1,7362 vs 1,6580 (fp96_flops) i 1,6619 (fp240) → NIE.
Werdykt: ODRZUCONE  (Decyzja pętli: DISCARD jako zamiennik Transformera; KEEP jako tani składnik/prior)
  Co przetrwało: bez gradientu, w ~2,5 min na jednym rdzeniu, model zliczający bije fp96 po 16,4 M tokenów
  (2,037) i model ternarny (1,773); przegrywa dopiero z Transformerami o 5,4× większym budżecie FLOPs.
  To wymiana operacji na pamięć (4 rzędy mniej operacji, 2 rzędy więcej pamięci), nie zysk we wszystkich
  czterech wymiarach.
Następne pytanie: czy ten sam rodzaj pamięci, ale uczony gradientem i wpięty w mały Transformer (haszowane
  osadzenia n-gramów), daje zysk jakości przy niezmienionych FLOPs? → Iteracja 6.
```

```text
Iteracja: 10 | Domena: LLM | Sprzęt: M1 Max MPS (kod sprzed migracji: legacy/lm_bench.py)
Oś przełomu & Mechanizm: uczenie ciągłe bez zapominania przez lokalizację plastyczności — tablice n-gramów
  (pamięć adresowana kontekstem) uczone pełnym lr, pień (reszta sieci) z lr × 0,1. Połączenie wzorca 0-A
  (wolny pień) z potwierdzoną Iteracją 6.
Kotwica problemu & Odrzucone ukryte założenie: że zapominanie siedzi we wspólnych gęstych wagach, więc
  przeniesienie nauki nowej domeny do „własnych” wierszy tablicy je ograniczy.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): faza A = 2000 kroków na stronach man, faza B =
  1000 kroków (8,2 M tokenów) na kodzie Pythona (12,7 MB); FLOPs jak fp96. Dwa seedy [VERIFIED, logs/clB_*.json]:
      wariant fazy B              zapominanie A (bpb)     bpb na B     bpb na A po B     suma
      fp96, lr pełne              +0,378 / +0,378         1,951        2,419 / 2,411     4,366
      fp96, lr × 0,1 (kontrola)   +0,308 / +0,297         2,162        2,348 / 2,330     4,501
      tablice, lr pełne           +0,384 / +0,383         1,727        2,047 / 2,052     3,777
      tablice, pień × 0,1         +0,354 / +0,345         1,817        2,018 / 2,014     3,833
Artefakty Inżynieryjne & Testy (Full Dev): funkcje fazy B (drugi korpus, zapis/odczyt wag, mnożnik lr pnia)
  przeniesione do src/learning/train_lm.py i scripts/lm.py; kontrola kodu: faza A odtworzyła 2,0409 i 1,6636.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie e780105 [VERIFIED]; mini-AGI: zapomina pień,
  pomaga 10× niższy lr pnia (97,3% retencji) [REPORTED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H10a (zapominanie co najmniej o połowę mniejsze niż w gęstym baseline): 0,350 vs próg 0,189 → NIE.
  H10b: nauka B lepsza niż w kontroli niskiego lr (1,817 vs 2,162) — TAK, ale zapominanie większe
  (0,350 > 0,302 + 2σ) — NIE.
  Mechanizm porażki [INFERRED]: tablice też zapominają. N-gramy rzędu 2–4 są w dużej części wspólne dla obu
  domen (ASCII, białe znaki, słowa angielskie), a haszowanie miesza resztę, więc nowa domena nadpisuje te
  same wiersze. Sam 10× niższy lr całości zmniejsza zapominanie tylko o 20%.
Werdykt: ODRZUCONE  (Decyzja pętli: DISCARD hipotezy „tablice + wolny pień chronią przed zapominaniem”; kod fazy B
  zostaje jako narzędzie pomiaru)
  Co przetrwało: model z tablicami jest po fazie B lepszy na OBU domenach w liczbach bezwzględnych (suma 3,78
  wobec 4,37), ale to zysk jakości, nie mniejsze zapominanie.
Następne pytanie: czy tablice rozdzielone między domeny (osobny zestaw wierszy na domenę, czyli stronicowani
  eksperci w wersji tablicowej) albo przeplatanie danych dają zapominanie < 0,19?
```

```text
Iteracja: 12 | Domena: Robotyka (tylko symulacja) | Sprzęt: M1 Max CPU, MuJoCo 4.1 + PyTorch
Oś przełomu & Mechanizm: ten sam mechanizm (model świata + polityka w wyobraźni, okno historii 10), ale cała
  interakcja i ocena w MuJoCo — niezależnym silniku fizyki z natywnym tarciem suchym (więz) zamiast tanh.
Kotwica problemu & Odrzucone ukryte założenie: że potwierdzone wyniki robotyki (2b, 5, 7, 9) są artefaktem
  symulatora, który sam napisałem.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość):
  - Dane: 50 epizodów w MuJoCo (150 s); po 10 epizodach J = 0,108–0,113.
  - Obliczenia: trening 192–318 s CPU na seed; cały bieg 1402 s; szczyt pamięci procesu 0,98 GiB [VERIFIED].
  - Jakość J [rad] (błąd końcowy) [VERIFIED, logs/iter12_mujoco.json]:
      polityka z modelu świata, seedy 30–34:  0,1029 / 0,1023 / 0,1024 / 0,1025 / 0,1029  (0,0016–0,0021)
      PID-50:                                 0,1965 / 0,2701 / 0,1945 / 0,1962 / 0,1948
      PID-oracle strojony w MuJoCo:           0,1380  (0,036)
      PD + kompensacja grawitacji-oracle:     0,1117  (0,009)
    Własny symulator (2b): polityka 0,1017–0,1020, PID-oracle 0,1391 — różnica między silnikami ≤ 1%.
Artefakty Inżynieryjne & Testy (Full Dev): src/sim/arm_mujoco.py (MJCF generowany z ArmParams, wsad ramion
  w jednym modelu); tests/test_arm_mujoco.py: grawitacja zgodna z modelem analitycznym do 1e-5 N·m, macierz
  bezwładności do 1e-6, trajektorie bez tarcia suchego ≤ 0,03 rad na 1 s, wynik niezależny od podziału wsadu,
  złota liczba transferu PID-oracle (0,1410). scripts/arm.py --sim mujoco.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie 543cdd4 [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team: kontrole strojone od nowa w MuJoCo (55 000 epizodów każda).
  C1 (pełna separacja od PID-50): 0,1029 < 0,1945 → TAK.   C2 (każdy seed < PID-oracle 0,1380): TAK.
  Audyt: zadania testowe i ziarno szumu wspólne (zamrożony test_J); polityka widzi to samo co PID plus własną
  historię akcji; liczby zgodne z plikiem JSON; 5 seedów.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP — wynik nie jest artefaktem własnego symulatora)
  Zostaje ograniczenie: ta sama parametryzacja obiektu i jedno zadanie; MuJoCo zmienia integrator i tarcie.
Następne pytanie: ile z tego zysku daje sam model świata (PID strojony w wyobraźni), a ile klasa regulatora?
  → Iteracja 14.
```

```text
Iteracja: 14 | Domena: Robotyka (tylko symulacja) | Sprzęt: M1 Max CPU (własny symulator, src/)
Oś przełomu & Mechanizm: rozdzielenie dwóch składników potwierdzonego zysku. Nauczony model świata (50 epizodów,
  okno 10) staje się obiektem (ModelArm), a zamrożony tuner PID robi w nim 55 000 epizodów — zero dodatkowych
  prawdziwych danych. Wzmocnienia oceniane na prawdziwym obiekcie.
Kotwica problemu & Odrzucone ukryte założenie: że zysk wymaga neuronowej polityki; może sam model wystarcza,
  żeby klasyczny regulator dostroić jak przy nieograniczonych danych (kryterium prostoty).
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość):
  - Dane: 50 prawdziwych epizodów (te same, na których uczy się model); strojenie PID: 0 prawdziwych epizodów.
  - Obliczenia: cały bieg 1225 s CPU, szczyt pamięci 1,23 GiB [VERIFIED]. PID w pracy: ~12 działań na krok.
  - Jakość J [rad], seedy 40–44 [VERIFIED, logs/iter14_pid_imagined.json]:
      PID-50 (50 prawdziwych epizodów strojenia):   0,2295 / 0,1995 / 0,2061 / 0,1651 / 0,2666  (średnia 0,2134)
      PID strojony w modelu świata:                 0,1430 / 0,1430 / 0,1426 / 0,1430 / 0,1364  (średnia 0,1416)
      ten sam PID policzony w samym modelu:         0,1417 / 0,1437 / 0,1398 / 0,1427 / 0,1360
      PID-oracle (55 000 prawdziwych epizodów):     0,1391
      polityka neuronowa z tych samych seedów:      0,1015 / 0,1027 / 0,1018 / 0,1021 / 0,1015  (średnia 0,1019)
Artefakty Inżynieryjne & Testy (Full Dev): ModelArm w src/learning/world_model.py (ten sam interfejs rollout co
  Arm, więc zamrożone tunery działają bez zmian); tests/test_world_model.py (model zerowy → J = |q0 − q*|);
  scripts/arm.py --mode pidimg. 32 testy przechodzą.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie 5fa05cc [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  C1 (każdy seed lepszy od każdego PID-50): 0,1430 < 0,1651 → TAK.
  C2 (średnia ≤ 1,10 × PID-oracle = 0,153): 0,1416 → TAK.
  Audyt: tuner nie dotknął prawdziwego obiektu (działa na ModelArm); ocena tym samym test_J; model przewiduje J
  własnego PID z błędem ≤ 0,003 na 3-sekundowych epizodach, mimo że uczono go przewidywać jeden krok.
  Korekta wcześniejszego nazewnictwa: seed 44 znalazł w modelu PID o J = 0,1364, LEPSZY niż „PID-oracle”
  (0,1391). „PID-oracle” to więc wynik losowego przeszukiwania z 55 000 epizodów, a nie dowiedzione optimum
  klasy PID. Najlepszy znany PID na tym obiekcie: 0,1364; polityka neuronowa jest od niego lepsza o 25%.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP — obie drogi: PID strojony w modelu jako wariant prosty, polityka
  neuronowa jako wariant najlepszy)
  Rozkład zysku [INFERRED]: model świata daje 0,213 → 0,142 (dane: 50 epizodów zamiast 55 000 dla tej samej
  jakości PID); zmiana klasy regulatora daje dalsze 0,142 → 0,102.
Następne pytanie: czy regulator pośredni (PD + kompensacja grawitacji z NAUCZONEGO modelu + predyktor opóźnienia)
  zamyka resztę luki do polityki neuronowej przy kilkunastu działaniach na krok?
```

## 1a. Pętla Zewnętrzna nr 1 (po Iteracjach 1, 2, 2b, 3, 4, 5) — 2026-12-01 20:10

**Co dało realny zysk, a co było iluzją**

| Mechanizm | Wymiar, w którym wygrywa | Wymiar, w którym płaci | Status |
|---|---|---|---|
| Model świata + polityka w wyobraźni (robotyka, symulacja) | jakość: J 0,102 vs 0,139 dla PID-oracle; dane: 10 epizodów wystarcza; odporność: 7 z 7 zaburzeń | arytmetyka sterowania ~470× większa niż w PID (nadal ~9,5 nJ na krok); adaptacja zawodzi, gdy opóźnienie wychodzi poza okno historii | POTWIERDZONE (8 z 8 seedów) |
| Wagi ternarne przy równych bitach | tokeny: 5,4× mniej do tej samej straty | FLOPs treningu: 2,2× więcej do tej samej straty; energia wnioskowania tylko 1,07× lepsza przy batchu 1 | NIEROZSTRZYGNIĘTE — przesunięcie kosztu |
| Zliczanie dokładne zamiast gradientu | operacje treningu: ~4 rzędy mniej | pamięć: 230× więcej; jakość niższa od dłużej trenowanego Transformera | ODRZUCONE jako zamiennik |
| Zliczanie haszowane bez weryfikacji | — | jakość 4,3–7,3 bpb | ODRZUCONE |

**Wzorzec `[INFERRED]`:** jedyny czysty zysk przyszedł z wstrzyknięcia struktury zadania (model dynamiki obiektu, historia akcji jako stan przy opóźnieniu), a nie ze zmiany arytmetyki. W LLM każda próba tylko przesuwała koszt między osiami: bity ↔ FLOPs treningu (ternary), operacje ↔ pamięć (zliczanie), tokeny ↔ FLOPs (szerokość). Na tym korpusie i w tej skali wąski FP16 trenowany dłużej jest punktem Pareto: 1 MB, 1,658 bpb, tyle samo FLOPs co modele 5,8× większe. Zgadza się to z wnioskiem raportu z literatury: zysk przeżywa pomiar, gdy zmniejsza wielkość fizycznie dominującą koszt.

**Operator: Problem Reformulation.** Zamiast przyspieszać uczenie tego, co da się zapamiętać, uczynić je zbędnym: pamięć kontekstów (tani odczyt z tablicy) przejmuje to, co powtarzalne, a sieć uczy się reszty. Iteracja 4 pokazała, że sama pamięć daje 1,736 bpb bez gradientu; Iteracja 6 sprawdza wersję uczoną gradientem, wpiętą w Transformer, przy niezmienionych FLOPs. Literatura: tablice n-gramów w rekordzie #92 modded-nanogpt i praca o tablicach niskobitowych (arXiv 2610.31646) `[REPORTED]`.

**Kierunek: DEEPEN na dwóch osiach.** Robotyka: okno historii (Iteracja 7), realizm serw (luz, strefa martwa), PID strojony w wyobraźni jako test prostoty. LLM: pamięć zamiast szerokości (Iteracja 6), potem tablice niskobitowe. Nie CONCLUDE: po stronie LLM nie ma jeszcze żadnego potwierdzonego zysku, a robotyka jest potwierdzona tylko na jednym symulowanym obiekcie.

```text
Iteracja: 6 | Domena: LLM
Oś przełomu & Mechanizm: pamięć zamiast szerokości i dodatkowych kroków. Do wejścia małego Transformera (fp96)
  dodana suma 4 osadzeń indeksowanych haszem ostatnich 2, 3, 4 i 6 bajtów (tablice 2^b wierszy × 96, start od
  zer, uczone gradientem). Koszt arytmetyczny: 4 odczyty wiersza i 4·96 dodawań na token (<0,04% FLOPs modelu).
Kotwica problemu & Odrzucone ukryte założenie: że pojemność trzeba kupować mnożeniami macierzy (szerokość,
  głębokość) albo kolejnymi przejściami po danych; tu pojemność to wiersze tablicy, czytane rzadko.
Bilans liczb (FLOPs/VRAM, Energia, Dane, Jakość):
  - Jakość, val bpb, wszystkie biegi po 16,4 M tokenów i 5,56×10^13 FLOPs treningu [VERIFIED, logs/*.json]:
      fp96 (1,009 MB):                         2,0409 / 2,0324  (kontrola kodu fp96_chk: 2,0409, identycznie)
      fp96 + tablice 4×2^16 (51,3 MB):         1,6636 / 1,6689  (średnia 1,6663)
      fp96 + tablice 4×2^12 (4,16 MB):         1,8025
      kontrola: tablice 4×2^16, indeksy przesunięte o 1 000 003 pozycje (51,3 MB):  2,0539
    Punkty odniesienia z Iteracji 1 przy 5,43× większych FLOPs treningu: fp240 1,6619; fp96_flops 1,6580.
  - Obliczenia: ten sam wynik (~1,66) co gęste modele o 5,43× większym budżecie FLOPs i tokenów. Czas ścienny
    kroku 1,4–1,5× dłuższy niż fp96 (183–198 s vs 128 s), bo AdamW aktualizuje gęsto całe tablice; z rzadkimi
    aktualizacjami narzut powinien zniknąć [INFERRED, niesprawdzone].
  - Pamięć: 51× więcej bitów niż fp96 (FP16); wersja 4,16 MB zamyka 62% luki do fp240.
  - Energia wnioskowania (model analityczny 7 nm, nie pomiar): 4 wiersze × 192 B z DRAM ≈ 0,125 µJ na token,
    czyli +6% do 2,05 µJ fp96 przy batchu 1 [INFERRED]. Energia treningu: ~5,4× mniej arytmetyki niż droga
    przez dłuższy trening albo szerszy model (47 J vs 255 J w tej samej tabeli) [INFERRED].
  - Dane: 5,43× mniej tokenów do tego samego bpb niż fp96 trenowany dłużej.
Dowód / Literatura / Kod [etykiety]: legacy/lm_bench.py --ngram_orders 2,3,4,6, run_iter06.sh, prerejestracja
  w commicie 0a9abbd [VERIFIED]. Literatura: tablica n-gramów w rekordzie #92 modded-nanogpt [REPORTED];
  „Low-Bit N-Gram Embeddings for Language Models”, arXiv 2610.31646 — tablice 4-bit zachowują >99% zysku,
  tablice 2-bit z 4× większą liczbą wierszy dają 122–126% zysku przy ~47% mniejszej pamięci [REPORTED,
  streszczenie Lacuna; pracy nie czytałem]. Mechanizm nie jest więc nowy; nowy jest pomiar przy równych FLOPs
  na modelu bajtowym z kontrolą przesuniętych indeksów.
Test Zabójczy (Killer Test) & Kontrola negatywna: σ = 0,0085.
  H6a (równe tokeny i FLOPs vs fp96): 1,6663 < 2,0366 − 2σ = 2,0196 → TAK.
  H6b (kontrola przesuniętych indeksów): 1,6663 < 2,0539 − 2σ → TAK; same dodatkowe parametry nic nie dają
  (2,0539 vs 2,0409), cały zysk pochodzi z tożsamości kontekstu.
  H6c (≥50% luki do fp240): zamknięte 98,8% luki ((2,0366 − 1,6663) / (2,0366 − 1,6619)) → TAK.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP / PROCEED)
  Zysk w trzech wymiarach naraz (FLOPs treningu, tokeny, jakość przy stałym budżecie) za cenę czwartego
  (pamięć ×51 albo ×4 przy mniejszym zysku). Zastrzeżenia: korpus silnie powtarzalny sprzyja pamięci
  kontekstów; 2 seedy; nie sprawdzono, czy przewaga utrzymuje się przy dłuższym treningu.
Następne pytanie: czy koszt pamięci da się zbić tablicami niskobitowymi (4, 2, 1 bit) bez utraty zysku i czy
  przy stałej pamięci lepiej mieć więcej wierszy o mniejszej liczbie bitów? → Iteracja 8.
```

```text
Iteracja: 7 | Domena: Robotyka (tylko symulacja)
Oś przełomu & Mechanizm: stan polityki przy opóźnieniu — okno historii akcji widziane przez model świata i
  politykę wydłużone z 5 do 10 kroków (100 ms). Jedna zmieniona liczba; obiekt nominalny bez zmian.
Kotwica problemu & Odrzucone ukryte założenie: że porażka adaptacji z Iteracji 5 to kruchość uczenia na 10
  epizodach; hipoteza alternatywna: model nie mógł reprezentować opóźnienia dłuższego niż jego okno.
Bilans liczb (FLOPs/VRAM, Energia, Dane, Jakość):
  - Obliczenia: polityka 6 272 zamiast 5 632 MAC na krok (+11%); model 20 480 zamiast 19 200 MAC.
  - Dane: 50 epizodów nominalnych + 10 epizodów adaptacji (30 s) na zmienionym obiekcie.
  - Jakość J [rad], średnia z 3 seedów [VERIFIED, logs/iter07_ood_hist10.json vs logs/iter05_ood.json]:
      obiekt nominalny:        okno 5: 0,1026    okno 10: 0,1020
      opóźnienie 80 ms, bez adaptacji:   0,1817 → 0,1835 (bez zmiany)
      opóźnienie 80 ms, po 10 epizodach: okno 5: 0,2142 (pogorszenie)   okno 10: 0,1382 (seedy 0,136 / 0,140 / 0,139)
      masa ×2 po 10 epizodach:           okno 5: 0,1284                 okno 10: 0,1269
      tarcie ×2 po 10 epizodach:         okno 5: 0,1521                 okno 10: 0,1513 (bez zysku w obu)
      pozostałe zaburzenia bez adaptacji: różnice ≤ 0,003 między oknami.
Dowód / Literatura / Kod [etykiety]: legacy/arm_ood.py --hist 10; prerejestracja w commicie e705f3d
  [VERIFIED]; test regresji: przy domyślnym oknie kod odtwarza J PID-oracle = 0,1391 [VERIFIED].
Test Zabójczy (Killer Test) & Kontrola negatywna: okno 5 z Iteracji 5 jako kontrola (ta sama procedura i seedy).
  H7a (brak kosztu nominalnego, próg 0,1076): 0,1020 → TAK.
  H7b (adaptacja przy 80 ms poprawia każdy seed i średnia < 0,1817): 3 z 3 seedów, średnia 0,1382 → TAK.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP — okno 10 staje się ustawieniem domyślnym w dalszych testach)
  Wniosek [INFERRED]: polityka nie przenosi się sama na dłuższe opóźnienie (zero-shot bez zmian), ale gdy okno
  obejmuje prawdziwe opóźnienie, 30 s nowych danych obniża błąd o 25%. Adaptacja do tarcia ×2 nadal nie działa.
Następne pytanie: czy przewaga nad PID przetrwa nieidealności taniego serwa — strefę martwą momentu, tarcie
  Stribecka, enkoder 12-bit i prędkość liczoną z różnicy pozycji? → Iteracja 9.
```

```text
Iteracja: 8 | Domena: LLM | Sprzęt: M1 Max MPS (kod sprzed migracji: legacy/lm_bench.py)
Oś przełomu & Mechanizm: niskobitowa pamięć — tablice n-gramów z Iteracji 6 kwantyzowane PO treningu, na wiersz:
  16-bitowa skala dopasowana do błędu × jednolita siatka 2^b poziomów (b = 1: znak × średnia |w|). Bez dotrenowania.
Kotwica problemu & Odrzucone ukryte założenie: że pamięć adresowana kontekstem potrzebuje 16 bitów na liczbę;
  jedyny koszt Iteracji 6 to pamięć (51×), więc tu atakowany jest wprost.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): FLOPs i tokeny jak fp96 (5,56×10^13; 16,4 M).
  val bpb / pamięć całego modelu [VERIFIED, logs/ng1{4,6,8}q_s0.json; seed 0]:
      wiersze   FP16             8 bit           4 bit           3 bit           2 bit           1 bit
      4×2^14    1,7129 / 13,6    1,7129 / 7,43   1,7139 / 4,29   1,7163 / 3,50   1,7283 / 2,71   1,8160 / 1,93 MB
      4×2^16    1,6636 / 51,3    1,6636 / 26,7   1,6637 / 14,1   1,6666 / 11,0   1,6773 / 7,83   1,7581 / 4,68 MB
      4×2^18    1,6387 / 202     1,6387 / 104    1,6395 / 53,4   1,6420 / 40,9   1,6528 / 28,3   1,7303 / 15,7 MB
  Odniesienia: fp96 2,0366 (1,0 MB); fp240 1,6619 (5,84 MB, 5,43× FLOPs); tablice 4×2^12 FP16: 1,8025 (4,16 MB).
  Granica pamięć–jakość: 1 bit nigdy nie leży na granicy; 2–4 bity tak. Przy ~4,2 MB: 2^14 @ 4 bit = 1,7139
  wobec 2^12 @ FP16 = 1,8025 (−0,089 bpb przy tej samej pamięci).
Artefakty Inżynieryjne & Testy (Full Dev): kwantyzacja przeniesiona do src/learning/quant.py; tests/test_lm.py
  (błąd maleje z liczbą bitów) i złoty test 60 kroków (4,7119 / 4,7147 po 2 / 1 bicie) przechodzą.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie 1cd3932 [VERIFIED]; arXiv 2610.31646: 4 bity
  zachowują >99% zysku, 2 bity z 4× wierszami dają 122–126% zysku przy ~47% mniejszej pamięci [REPORTED].
Test Zabójczy (Killer Test) & Audyt Red-Team: kontrola powtarzalności: bieg przed kwantyzacją = 1,6636 (jak ng16_s0).
  H8a (4 bity zachowują ≥95% zysku): zachowane 99,97% (1,6637 vs 1,6636) → TAK.
  H8b (2^18 @ 2 bit lepsze od 2^16 @ FP16 o więcej niż 2σ = 0,017): 1,6528 vs 1,6636, różnica 0,0108 → NIE.
  Audyt: jeden seed; „reinwestycja” przy dużej pamięci daje 102,9% zysku, nie 122–126% z literatury.
Werdykt: NIEROZSTRZYGNIĘTE  (Decyzja pętli: KEEP dla kwantyzacji 4-bit jako domyślnej; CAUTION dla „więcej wierszy
  przy mniejszej liczbie bitów”)
  Wniosek praktyczny: koszt pamięci Iteracji 6 spada z 51× do 14× bez straty jakości (4 bity), a konfiguracja
  4×2^14 @ 4 bit daje 1,7139 przy 4,29 MB i FLOPs modelu bazowego.
Następne pytanie: czy tablice 2-bitowe odzyskują stratę po krótkim dotrenowaniu (literatura: <5% treningu)?
```

```text
Iteracja: 11 | Domena: LLM | Sprzęt: M1 Max MPS/CPU — audyt Red-Team potwierdzonej Iteracji 6 (protokół v2)
Oś przełomu & Mechanizm: bez nowego mechanizmu; wroga kontrola twierdzenia „tablice n-gramów dają 1,666 bpb
  przy FLOPs modelu bazowego”.
Kotwica problemu & Odrzucone ukryte założenie: że podział korpusu 95/5 po bajtach daje czystą walidację.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość):
  - Powtórzenia train/val [VERIFIED, logs/iter11_audit_duplicates.json]: 30,9% okien walidacyjnych zawiera
    dosłowny 32-bajtowy fragment zbioru treningowego (14,6% fragmentów); dla 64 B: 9,5% okien; dla 16 B: 95,5%.
  - Zysk osobno [VERIFIED, wagi seed 0 z fazy A Iteracji 10; odtwarzają 2,0409 i 1,6636]:
      wszystkie okna (6400):     fp96 2,0409   z tablicami 1,6636   zysk 0,3773
      okna nowe (4424):          fp96 2,0768   z tablicami 1,7566   zysk 0,3203  (84,9% zysku ogólnego)
      okna z powtórzeniem (1976): fp96 1,9604  z tablicami 1,4555   zysk 0,5049
Artefakty Inżynieryjne & Testy (Full Dev): scripts/audit_lm_duplicates.py; migracja całego kodu do src/
  (commit 6d90727): 24 testy szybkie + 2 wolne przechodzą, w tym testy wycieku (indeks n-gramu nie zależy od
  bajtów przyszłych; maska okna) i złote regresje (LM 4,7328 / 4,7102; PID-oracle 0,1391; model świata 0,1069).
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie a6c3add [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  A1 (zysk na oknach nowych ≥ 50% zysku ogólnego, ≥ 200 okien): 84,9% na 4424 oknach → twierdzenie UTRZYMANE.
  A2 (trzeci seed, pełna separacja): fp96 = 2,0409 / 2,0324 / 2,0601 (średnia 2,0445); z tablicami =
    1,6636 / 1,6689 / 1,6594 (średnia 1,6640); każdy seed z tablicami lepszy od każdego seeda fp96 → TAK.
    Trzeci seed liczony nowym kodem (scripts/lm.py); po kwantyzacji 4-bit 1,6604 (strata 0,001).
  Zarzut wycieku celu przez indeks n-gramu: oddalony testami jednostkowymi.
  Liczby zgodne z surowymi logami: średnia po oknach = 2,0409 / 1,6636, jak w logach treningu.
  Profil (seed 2, z tablicami): szczyt procesu 1,26 GiB + 2,39 GiB MPS [VERIFIED].
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP — Iteracja 6 utrzymana; ewaluator rozszerzony o metrykę okien nowych)
  Zysk 0,3805 bpb przy równych FLOPs i tokenach (3 seedy), z czego 85% utrzymuje się na oknach bez powtórzeń.
  Zastrzeżenie, które zostaje: jeden korpus (strony man), model 0,5 M parametrów.
Następne pytanie: czy mechanizm przenosi się na standardowy korpus enwik8 (14% okien z powtórzeniami)? → Iteracja 13.
```

```text
Iteracja: 9 | Domena: Robotyka (tylko symulacja) | Sprzęt: M1 Max CPU (kod sprzed migracji: legacy/arm_wm.py)
Oś przełomu & Mechanizm: ten sam mechanizm (model świata + polityka w wyobraźni, okno historii 10) na obiekcie
  z nieidealnościami taniego serwa: strefa martwa momentu 0,08 N·m, tarcie Stribecka (0,09 N·m przy starcie,
  0,03 w ruchu), enkoder 12-bit, prędkość z różnicy odczytów (kwant 0,153 rad/s).
Kotwica problemu & Odrzucone ukryte założenie: że wynik 2b zależy od gładkiego obiektu i idealnego pomiaru
  prędkości. Parametry nieidealności są rzędu wielkości, niezmierzone na żadnym serwie [HYPOTHESIS].
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość):
  - Dane: 50 epizodów (150 s); po 10 epizodach J = 0,120–0,125. Trening 282–391 s CPU na seed (maszyna obciążona).
  - Jakość J [rad] (błąd końcowy w nawiasie) [VERIFIED, logs/iter09_servo.json]:
      polityka z modelu świata, 5 świeżych seedów: 0,1128 / 0,1137 / 0,1112 / 0,1114 / 0,1123  (0,004–0,005)
      PID-50:                                      0,2891 / 0,2263 / 0,3365 / 0,2809 / 0,1712
      PID-oracle strojony na tym obiekcie:         0,1471  (0,043)
      PD + kompensacja grawitacji-oracle:          0,1292  (0,016)
    Względem obiektu gładkiego (2b): polityka 0,102 → 0,112 (+10%), PID-oracle 0,139 → 0,147 (+6%).
Artefakty Inżynieryjne & Testy (Full Dev): nieidealności przeniesione do src/sim/arm.py (ArmParams.servo);
  złoty test tests/test_arm.py: stare wzmocnienia PID-oracle na obiekcie z serwem dają 0,1488 / 0,0313.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie a690cca [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team: kontrole strojone od nowa na tym obiekcie (55 000 epizodów).
  C1 (pełna separacja od PID-50): 0,1137 < 0,1712 → TAK.   C2 (każdy seed < PID-oracle 0,1471): TAK.
  Audyt: te same zadania testowe i ziarno szumu dla wszystkich; polityka i PID widzą te same skwantowane pomiary.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP / PROCEED WITH CAUTION — brak prawdziwego luzu przekładni i limitów
  prędkości; parametry serwa niezmierzone)
Następne pytanie: czy wynik utrzymuje się w niezależnym silniku fizyki (MuJoCo)? → Iteracja 12.
```

```text
Iteracja: 13 | Domena: LLM | Sprzęt: M1 Max MPS (src/, scripts/lm.py)
Oś przełomu & Mechanizm: ten sam mechanizm co w Iteracji 6 (haszowane tablice n-gramów 4×2^16 dodawane do wejścia
  małego Transformera), na standardowym korpusie enwik8 (100 MB Wikipedii) zamiast stron man.
Kotwica problemu & Odrzucone ukryte założenie: że zysk z Iteracji 6 to własność powtarzalnego korpusu stron man.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): wszystkie biegi 2000 kroków = 16,4 M tokenów
  (ok. 17% jednego przejścia), FLOPs treningu 5,56×10^13 (fp240: 3,02×10^14) [VERIFIED, logs/e8_*.json]:
      model                              pamięć     val bpb (3 seedy)            na oknach nowych (5507 z 6400)
      fp96                               1,0 MB     2,4651 / 2,4587 / 2,4385     2,5491 / 2,5429 / 2,5231
      fp96 + tablice                     51,3 MB    2,0021 / 2,0042 / 2,0013     2,0813 / 2,0840 / 2,0813
      fp96 + tablice, 4 bity             14,1 MB    2,0028 / 2,0052 / 2,0021
      kontrola: indeksy przesunięte      51,3 MB    2,4783                       2,5625
      fp240 (5,43× FLOPs)                5,84 MB    1,9924                       2,0736
  Zysk tablic: 0,4516 bpb na wszystkich oknach, 0,4562 na nowych (101%); zamknięte 97,8% luki fp96 → fp240.
  Pamięć pracy: 4,0 GiB procesu + 3,4 GiB MPS (limit 24 GiB) [VERIFIED].
Artefakty Inżynieryjne & Testy (Full Dev): src/eval/lm_novel.py (metryka okien nowych, tests/test_lm_novel.py),
  scripts/run_iter13.sh; 32 testy szybkie przechodzą. enwik8: data/dl_enwik8/, sha256 2b49720ec4d78c3c….
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie 3df233f [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H13a (pełna separacja 3 vs 3 seedy): 2,0042 < 2,4385 → TAK.
  H13b (kontrola przesuniętych indeksów < 20% zysku): −5,4% zysku (lekko gorzej niż baseline) → TAK.
  H13c (zysk na oknach nowych ≥ 50% zysku ogólnego): 101% → TAK.
  Audyt: liczby policzone z plików JSON; testy wycieku jak w Iteracji 11; 3 seedy.
  Protokół NIE jest standardowym enwik8 (95/5 zamiast 90/5/5, kontekst 128 B, 17% przejścia), więc 2,00 bpb
  nie wolno porównywać z wynikami z literatury.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP / PROCEED)
  Na dwóch korpusach tablice n-gramów zamykają ~98% luki do modelu o 5,4× większych obliczeniach treningu,
  przy 14× większej pamięci (4 bity). Otwarte: wynik dotyczy wczesnej fazy uczenia i modelu 0,5 M parametrów.
Następne pytanie: czy zysk utrzymuje się przy dłuższym treningu (2,5× i więcej) i przy większym modelu?
```

```text
Iteracja: 15 | Domena: LLM | Sprzęt: M1 Max MPS (src/, scripts/lm.py)
Oś przełomu & Mechanizm: uczenie ciągłe przez stronicowanie pamięci — pień zamrożony po domenie A, nowa domena B
  dostaje świeżą (wyzerowaną) stronę tablic n-gramów; stare tablice zostają nietknięte dla A.
Kotwica problemu & Odrzucone ukryte założenie: że nową domenę trzeba uczyć we wspólnych wagach; przy osobnej
  stronie tablic i zamrożonym pniu zapominanie A jest zerowe z konstrukcji.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): faza B = 1000 kroków (8,2 M tokenów) na kodzie
  Pythona, 3 seedy [VERIFIED, logs/p15_*.json]:
      wariant                                   bpb na B (3 seedy)           zapominanie A
      paged: zamrożony pień + świeża tablica    1,9531 / 1,9524 / 1,9563     0 z konstrukcji
      frozen_shared: zamrożony pień, wspólna    1,9360 / 1,9366 / 1,9372     +0,308 / +0,285 / +0,314
      scratchB: cały model od zera tylko na B   1,8967 / 1,8909 / 1,8806     nie dotyczy
      (z Iteracji 10) pełne dostrajanie fp96    1,951                        +0,378
      (z Iteracji 10) pełne dostrajanie z tabl. 1,727                        +0,383
  Koszt strony: 14 MB po kwantyzacji 4-bit; trening wymaga wstecznego przejścia przez zamrożony pień (FLOPs bez zysku).
Artefakty Inżynieryjne & Testy (Full Dev): scripts/lm.py --reset_tables, kontrola trunk_unchanged (wagi pnia
  bitowo równe punktowi kontrolnemu: True we wszystkich 6 biegach z zamrożonym pniem); scripts/run_iter15.sh.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie 738540e [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H15a (bpb_B ≤ 1,951): średnia 1,9539 → NIE (brakło 0,003).
  H15b (lepiej niż model uczony od zera na B): 1,9539 vs 1,8894 → NIE; od zera jest lepiej o 0,065.
  Audyt: bpb_A z wyzerowaną tablicą nie jest raportowane jako zapominanie; 3 seedy; liczby z plików JSON.
  Rozkład zapominania z Iteracji 10 [INFERRED]: przy zamrożonym pniu samo nadpisywanie wspólnych tablic daje
  +0,30 bpb, czyli większość z +0,35–0,38.
Werdykt: ODRZUCONE  (Decyzja pętli: DISCARD — flaga --reset_tables zostaje jako narzędzie pomiaru)
  Zamrożony pień nie daje transferu: osobny mały model na domenę (pień 1 MB + tablice) ma zero zapominania
  z konstrukcji ORAZ lepszą jakość na nowej domenie (1,889) niż stronicowanie (1,954). Kryterium prostoty
  rozstrzyga na korzyść osobnych modeli; wiedza o domenie siedzi w tablicach, nie w pniu.
Następne pytanie: (oś uczenia ciągłego zamknięta po dwóch odrzuceniach) czy zysk tablic utrzymuje się przy
  dłuższym treningu? → Iteracja 16.
```

```text
Iteracja: 17 | Domena: Robotyka (tylko symulacja) | Sprzęt: M1 Max CPU, MuJoCo 4.1 (model SO-ARM100 z mujoco_menagerie)
Oś przełomu & Mechanizm: ten sam mechanizm (model świata + polityka w wyobraźni, 50 epizodów, okno 10) na modelu
  prawdziwego taniego ramienia: 6 stawów, POZYCYJNY interfejs serw (wysyła się pozycję; regulator w serwie
  kp = 50 z limitem 3,5 N·m), cała komenda opóźniona o 50 ms. Akcja = przesunięcie komendy względem celu.
Kotwica problemu & Odrzucone ukryte założenie: że potwierdzony wynik (2 stawy, sterowanie momentem) przenosi się
  na ramię z gotową, dobrze nastrojoną pętlą wewnętrzną i 6 stopniami swobody.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość):
  - Dane: 50 epizodów (150 s). Obliczenia: trening 478–631 s CPU na seed; bieg 2840 s; szczyt 3,8 GiB.
    Polityka 29 440 MAC na krok, model 90 112 MAC [VERIFIED].
  - Jakość J [rad] [VERIFIED, logs/iter17_so100.json]:
      komenda wprost (u = 0):                     0,1038  (błąd końcowy 0,0031)
      PID-50 na wierzchu serwa:                   0,1792 / 0,1472 / 0,1531 / 0,1338 / 0,1461
      PID strojony przeszukiwaniem (13 000 ep.):  0,1362
      PID strojony w modelu świata:               0,1440 / 0,1361 / 0,1505 / 0,1356 / 0,1246
      polityka z modelu świata, 50 epizodów:      0,1381 / 0,1390 / 0,1405 / 0,1345 / 0,1429  (średnia 0,1390)
      krzywa polityki: 0,21 (10 ep.) → 0,17 → 0,155 → 0,144 → 0,139 (50 ep.) — nadal maleje.
Artefakty Inżynieryjne & Testy (Full Dev): src/sim/so100.py, src/eval/controls_nd.py (zamrożony), scripts/so100.py,
  tests/test_so100.py (opóźnienie całej komendy, niezależność od liczby wątków, złota liczba 0,1038);
  src/learning/world_model.py uogólniony na dowolną liczbę stawów (złoty test ramienia 2-członowego przechodzi).
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie 47e2ac6 [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  C1 (każdy seed lepszy od komendy wprost): NIE.  C2 (lepszy od każdego PID-50): NIE.  C3 (lepszy od PID
  strojonego w modelu): NIE (0,1390 vs 0,1382).  Warunek odrzucenia (średnia ≥ 0,1038): spełniony.
  Audyt własnej adaptacji: model świata dostawał przesunięcia komendy, ale nie cel, od którego komenda zależy;
  przy treningu w wyobraźni z nowo losowanymi celami historia komend „w drodze” zmieniała znaczenie. To wada
  mojej adaptacji, nie dowód przeciw mechanizmowi — ale wynik biegu jest, jaki jest.
Werdykt: ODRZUCONE  (Decyzja pętli: DISCARD tej adaptacji; poprawiona wersja z nowymi kryteriami = Iteracja 17b)
  Twardy fakt niezależny od adaptacji: na tym obiekcie żaden regulator nałożony na serwo — ani PID strojony
  13 000 epizodów, ani polityka — nie pobił wysłania celu wprost. Serwo z limitem momentu jest już blisko
  sterowania optymalnego czasowo.
Następne pytanie: czy po poprawce (komendy bezwzględne w modelu, polityka startuje z odruchu) uczenie przynajmniej
  nie szkodzi, a najlepiej pomaga? → Iteracja 17b.
```

```text
Iteracja: 16 | Domena: LLM | Sprzęt: M1 Max MPS (src/, scripts/lm.py)
Oś przełomu & Mechanizm: bez nowego mechanizmu — test trwałości zysku tablic n-gramów przy 2,5× dłuższym treningu
  na enwik8 (5000 kroków = 41 M tokenów, 43% jednego przejścia), 3 seedy na wariant.
Kotwica problemu & Odrzucone ukryte założenie: że zysk z Iteracji 6 i 13 to trwała przewaga, a nie tylko szybszy
  start, który gęsty model z czasem odrabia.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): FLOPs treningu 1,39×10^14 w obu wariantach;
  pamięć pracy 4,0 GiB + 3,4 GiB MPS; czas biegu 340–430 s [VERIFIED, logs/e8L_*.json]:
      po 5000 kroków          val bpb (3 seedy)            na oknach nowych
      fp96                    2,1322 / 2,1301 / 2,1021     2,2141 / 2,2134 / 2,1846
      fp96 + tablice          1,8779 / 1,8774 / 1,8794     1,9599 / 1,9595 / 1,9611
      fp96 + tablice, 4 bity  1,8786 / 1,8786 / 1,8809
  Zysk w funkcji kroków (średnia seedów, ten sam bieg): 0,87 (500) → 0,56 (1000) → 0,36 (2000) → 0,29 (3000) →
  0,26 (4000) → 0,243 (5000). Na oknach nowych 0,244.
  Dane: fp96 w 5000 kroków (41 M tokenów) nie dochodzi do poziomu, który model z tablicami ma po 2000 kroków
  (2,0025 po 16,4 M tokenów), więc oszczędność tokenów do tego poziomu jest większa niż 2,5× [INFERRED].
Artefakty Inżynieryjne & Testy (Full Dev): scripts/run_iter16.sh; bez zmian w src/; 38 testów szybkich przechodzi.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie 6c2f689 [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H16a (pełna separacja 3 vs 3 seedy po 5000 kroków): 1,8794 < 2,1021 → TAK.
  H16b (zysk ≥ 50% zysku z 2000 kroków, próg 0,2258): 0,2432 = 53,9% → TAK, ale blisko progu.
  Audyt: liczby z plików JSON; 3 seedy; wynik na oknach nowych zgodny z ogólnym. Zysk maleje monotonicznie
  z długością treningu i jeszcze się nie ustabilizował — z tych danych nie wynika, jaki będzie przy zbieżności.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP / PROCEED WITH CAUTION)
  Przewaga jest realna w zakresie budżetów dostępnych na M1 Max, ale kurczy się z treningiem (0,45 → 0,24 przy
  2,5× dłuższym biegu). To argument PRZECIW eskalacji na większe GPU, dopóki nie wiadomo, czy zysk zostaje
  przy większym modelu.
Następne pytanie: czy tablice dają zysk także modelowi 6× większemu (d = 240), który część tej pojemności ma już
  w wagach? → Iteracja 18.
```

```text
Iteracja: 18 | Domena: LLM | Sprzęt: M1 Max MPS (src/, scripts/lm.py)
Oś przełomu & Mechanizm: bez nowego mechanizmu — test, czy tablice n-gramów pomagają modelowi 6× większemu
  (d = 240, 2,76 M wag w blokach) na enwik8; 3 seedy na wariant, 2000 kroków.
Kotwica problemu & Odrzucone ukryte założenie: że zysk z Iteracji 6/13 skaluje się z modelem; alternatywa:
  tablice tylko zastępują pojemność, której mały model nie ma, a większy już ma w wagach.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): FLOPs treningu 3,02×10^14 w obu wariantach;
  pamięć pracy z tablicami 4,0 GiB + 5,5 GiB MPS; bieg 434–494 s [VERIFIED, logs/e8_fp240*.json]:
      model                          pamięć wag          val bpb (3 seedy)            okna nowe
      fp240                          5,84 MB             1,9924 / 2,0028 / 1,9644     2,0736 / 2,0844 / 2,0456
      fp240 + tablice 4×2^16         131,7 MB (FP16)     1,9020 / 1,9028 / 1,9064     1,9827 / 1,9833 / 1,9878
      fp240 + tablice, 4 bity        37,8 MB             1,9026 / 1,9034 / 1,9069
  Zysk: 0,0828 bpb (na oknach nowych 0,0833), czyli 18% zysku małego modelu (0,4516 przy d = 96).
  Zestawienie punktów przy 16,4 M tokenów: fp96 + tablice (14 MB, 1× FLOPs) 2,003; fp240 (5,8 MB, 5,4× FLOPs)
  1,987; fp240 + tablice (38 MB, 5,4× FLOPs) 1,904.
Artefakty Inżynieryjne & Testy (Full Dev): scripts/run_iter18.sh; bez zmian w src/; 39 testów szybkich przechodzi.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie 5729d7b [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H18a (pełna separacja 3 vs 3 seedy): 1,9064 < 1,9644 → TAK.
  H18b (zysk ≥ 0,10 bpb): 0,0828 → NIE.
  Audyt: liczby z plików JSON; 3 seedy; okna nowe zgodne z ogólnymi.
Werdykt: NIEROZSTRZYGNIĘTE  (Decyzja pętli: CAUTION — nie eskalować)
  Tablice nadal pomagają większemu modelowi, ale 5,5× mniej niż małemu. Razem z Iteracją 16 (zysk maleje
  z długością treningu: 0,45 → 0,24) obraz jest spójny: w tym układzie tablice n-gramów są tanim zamiennikiem
  pojemności dla bardzo małych, krótko trenowanych modeli, a nie przewagą, która rośnie ze skalą.
Następne pytanie: (oś tablic zamknięta dla eskalacji) gdzie zostaje praktyczna nisza — model ≤ 1 MB wag + tablice
  14 MB na urządzeniu z tanią pamięcią flash i drogimi obliczeniami?
```

## 1b. Pętla Zewnętrzna nr 2 (po Iteracjach 6–14) — 2026-12-01 21:35

**Co dało realny zysk, a co było iluzją**

| Mechanizm | Stan dowodów | Zysk | Koszt / granica |
|---|---|---|---|
| Robotyka: model świata + polityka w wyobraźni | POTWIERDZONE pięć razy: świeże seedy (2b), 7 zaburzeń (5), okno historii (7), nieidealności serwa (9), MuJoCo (12) | J 0,102 wobec 0,136–0,139 dla najlepszego znanego PID; 10–50 epizodów | tylko symulacja, jedno zadanie, 2 stopnie swobody, stan z propriocepcji |
| Robotyka: PID strojony w modelu świata (14) | POTWIERDZONE, 5 seedów | 50 epizodów daje PID jak z 55 000 epizodów (0,142 vs 0,139) | jakość ograniczona klasą PID |
| LLM: haszowane tablice n-gramów (6, 11, 13) | POTWIERDZONE na dwóch korpusach, 3 seedy, audyt powtórzeń | 0,38–0,45 bpb przy równych FLOPs i tokenach; ~98% luki do modelu o 5,4× większych FLOPs | pamięć ×14 (4 bity); tylko wczesna faza uczenia i mały model; mechanizm znany z literatury |
| LLM: kwantyzacja tablic (8) | 4 bity potwierdzone, „reinwestycja” nierozstrzygnięta | pamięć tablic −72% bez straty | 1 bit traci 25% zysku |
| LLM: tablice + wolny pień w uczeniu ciągłym (10) | ODRZUCONE | — | zapominanie +0,35 bpb, jak bez tablic |
| LLM: wagi ternarne przy równych bitach (1) | NIEROZSTRZYGNIĘTE | tokeny ×5,4 mniej | FLOPs treningu ×2,2 więcej |
| LLM: samo zliczanie (3, 4) | ODRZUCONE | operacje treningu −4 rzędy | pamięć +2 rzędy, jakość niższa |

**Wzorzec `[INFERRED]`:** oba potwierdzone mechanizmy robią to samo — zastępują drogie, ogólne uczenie tanią, ustrukturyzowaną pamięcią tego, co w zadaniu lokalne i powtarzalne: model dynamiki obiektu zamiast tysięcy epizodów prób, wiersz tablicy dla krótkiego kontekstu zamiast szerokości sieci. W obu przypadkach kontrola negatywna (PID bez modelu; przesunięte indeksy) pokazuje, że zysk pochodzi ze struktury, nie z liczby parametrów. I w obu granica jest ta sama: mechanizm pomaga tam, gdzie lokalna struktura wystarcza, a nie zastępuje reszty (polityka neuronowa nadal bije PID; tablice nie chronią przed zapominaniem).

**Korekty po audytach:** (1) walidacja stron man zawierała 31% okien z powtórzeniami — wynik LLM przetrwał, ewaluator rozszerzony; (2) „PID-oracle” nie jest optimum klasy PID (znaleziono lepszy: 0,1364); (3) kryterium H2a z Iteracji 2 było wadliwe — naprawione replikacją.

**Operator: Structural Bisociation (stronicowanie pamięci).** Porażka Iteracji 10 pochodzi z dzielenia tych samych wierszy przez dwie domeny. Przeniesienie zasady z systemów operacyjnych: każda domena dostaje własną stronę tablic, pień jest zamrożony → zapominanie zero z konstrukcji; pytanie testowe to zdolność uczenia się nowej domeny samą tablicą (Iteracja 15, w toku).

**Kierunek: DEEPEN na obu osiach, nie CONCLUDE.**
- LLM: (a) czy zysk tablic utrzymuje się przy dłuższym treningu i większym modelu na enwik8 — od tego zależy, czy jest co eskalować; (b) rzadkie aktualizacje tablic, bo zmierzone wąskie gardło to gęsty optymalizator (krok 1,4–1,5× wolniejszy).
- Robotyka: więcej stopni swobody na modelu prawdziwego ramienia (SO-101 w MuJoCo) — najsłabszy punkt dowodów to jedno zadanie o 2 stopniach swobody.
- Eskalacja: nadal nic nie wymaga większego GPU (największy bieg: 7,4 GiB).

```text
Iteracja: 17b | Domena: Robotyka (tylko symulacja) | Sprzęt: M1 Max CPU, MuJoCo 4.1 (SO-ARM100, interfejs pozycyjny)
Oś przełomu & Mechanizm: poprawiona adaptacja Iteracji 17 — model świata i polityka pracują na komendach
  bezwzględnych (cel + przesunięcie), polityka resztkowa startuje dokładnie z odruchu „komenda = cel”.
Kotwica problemu & Odrzucone ukryte założenie: że porażka Iteracji 17 wynikała z wady adaptacji (model nie
  widział celu), a nie z samego mechanizmu na tym obiekcie.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): jak w Iteracji 17; trening 517–634 s CPU na seed.
  J [rad], świeże seedy 10–14 [VERIFIED, logs/iter17b_so100.json]:
      komenda wprost:                          0,1038
      polityka po 10 / 20 / 30 / 40 epizodach: 0,196–0,227 / 0,168–0,188 / 0,153–0,167 / 0,143–0,149
      polityka po 50 epizodach:                0,1414 / 0,1360 / 0,1379 / 0,1408 / 0,1402  (średnia 0,1393)
      PID strojony w modelu świata:            0,1671 / 0,1694 / 0,1544 / 0,2904 / 0,1502
      PID-50: 0,145–0,160; PID strojony 13 000 epizodów: 0,1362
  Diagnostyka poza kryteriami (logs/iter17_diag_overdrive_grid.json): najlepsze proste przesterowanie
  u = Kp·e − Kd·dq, wybrane wprost na zadaniach testowych, daje 0,1036 wobec 0,1038 — brak zapasu.
Artefakty Inżynieryjne & Testy (Full Dev): tryb abs_cmd i zerowa inicjalizacja polityki w
  src/learning/world_model.py; zapis komend bezwzględnych w src/sim/so100.py; test zapisu w tests/test_so100.py.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie 5032c11 [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  N1 (średnia ≤ 0,1058): 0,1393 → NIE.   N2: NIE.
  Audyt własnej diagnozy: poprawka nie zmieniła wyniku (0,1393 wobec 0,1390 w Iteracji 17), więc „model nie
  widział celu” NIE było przyczyną porażki. Twardszy fakt: polityka startuje z 0,1038 (odruch), a już po
  pierwszej rundzie treningu w wyobraźni ma 0,20 — uczenie w modelu z 10 epizodów przy 6 stawach psuje dobry
  start, a 50 epizodów go nie odrabia.
Werdykt: ODRZUCONE  (Decyzja pętli: DISCARD dla interfejsu pozycyjnego; zmiany kodu zostają, bo nie ruszają
  ścieżki ramienia 2-członowego)
  Granica mechanizmu [INFERRED]: model świata + wyobraźnia pomaga tylko tam, gdzie (a) jest zapas ponad prosty
  odruch i (b) model z kilkudziesięciu epizodów jest dość dokładny. Na serwie z dobrze nastrojoną pętlą
  wewnętrzną nie zachodzi (a); przy 6 stawach wątpliwe jest (b).
Następne pytanie: czy przy tych samych 6 stawach, ale ze sterowaniem momentem (jest zapas: ręczny PID 0,22),
  mechanizm działa? → Iteracja 19.
```

```text
Iteracja: 20 | Domena: LLM | Sprzęt: M1 Max MPS (src/learning/muon.py, scripts/lm.py --opt muon)
Oś przełomu & Mechanizm: optymalizator — Muon (aktualizacja = przybliżona ortogonalizacja pędu gradientu iteracją
  Newtona–Schulza) dla 16 macierzy wag w blokach; osadzenia, głowica i normy przy AdamW.
Kotwica problemu & Odrzucone ukryte założenie: że AdamW jest optymalny na jednostkę danych także w małej skali
  i bez sprzętu H100; pytanie ze wzorca 0-D.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, fp96, 2000 kroków (16,4 M tokenów).
  Dobór lr na seedzie 0 [VERIFIED, logs/m20_*.json]:
      AdamW:  lr 1e-3 → 2,7978   lr 2e-3 → 2,4651   lr 4e-3 → 2,2425
      Muon:   lr 0,01 → 2,1175   lr 0,02 → 2,0866   lr 0,04 → 2,0679   (pomocniczy AdamW lr 2e-3)
  Trzy seedy przy najlepszym lr z siatki:
      AdamW lr 4e-3:  2,2425 / 2,2224 / 2,2034  (średnia 2,2228; okna nowe 2,286–2,325)
      Muon lr 0,04:   2,0679 / 2,0656 / 2,0718  (średnia 2,0684; okna nowe 2,146–2,153)
  Muon osiąga końcowy poziom AdamW (2,2228) w kroku ~1128 z 2000 → 1,77× mniej tokenów [INFERRED, interpolacja].
  Koszt: narzut ortogonalizacji ~3,6% FLOPs kroku (analitycznie); zmierzony czas biegu 195–199 s wobec 171–178 s,
  czyli krok ok. 1,19× dłuższy po odjęciu ~60 s wczytywania korpusu [VERIFIED czas; INFERRED podział].
Artefakty Inżynieryjne & Testy (Full Dev): src/learning/muon.py odwzorowany z pobranego źródła KellerJordan/Muon
  (commit f98f1ca); tests/test_muon.py (wartości osobliwe po 5 krokach, niezależność od skali gradientu, spadek
  straty); ścieżka AdamW niezmieniona (złota regresja przechodzi); 43 testy szybkie.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie d7ccb13 [VERIFIED]; literatura: ~1,4× przy 0,1 B
  parametrów w uczciwie strojonych porównaniach, słabszy przy małych batchach [REPORTED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H20a (pełna separacja 3 vs 3 seedy): 2,0718 < 2,2034 → TAK.   H20b (≥ 1,3× mniej tokenów): 1,77× → TAK.
  AUDYT BLOKUJE POTWIERDZENIE: najlepsze lr OBU optymalizatorów leży na krawędzi siatki (AdamW 4e-3, Muon 0,04),
  więc żaden nie jest dostrojony; pomocniczy AdamW w biegach Muona miał lr 2e-3, czyli niedostrojone.
  Przy okazji wyszło, że lr 2e-3 używane we wszystkich wcześniejszych iteracjach LLM jest o ~0,22 bpb gorsze
  od 4e-3 — to podważa wcześniejsze porównania z „gęstym baseline'em” (patrz Iteracja 21).
Werdykt: NIEROZSTRZYGNIĘTE  (Decyzja pętli: PROCEED — rozstrzyga kryterium T2 w Iteracji 21, z siatką lr domkniętą
  dla obu optymalizatorów)
  Uwaga: wg litery prerejestracji oba kryteria są spełnione; wstrzymuję POTWIERDZONE, bo warunek „uczciwie
  strojony baseline” nie jest spełniony.
Następne pytanie: ile z przewagi 0,154 bpb zostaje, gdy oba optymalizatory mają lr w optimum?
```

```text
Iteracja: 19 | Domena: Robotyka (tylko symulacja) | Sprzęt: M1 Max CPU, MuJoCo 4.1 (SO-ARM100 sterowany momentem)
Oś przełomu & Mechanizm: ten sam mechanizm (model świata + polityka w wyobraźni, 50 epizodów, okno 10) przy
  6 stawach i sterowaniu momentem (bez regulatora w serwie), opóźnienie 50 ms.
Kotwica problemu & Odrzucone ukryte założenie: że porażka Iteracji 17/17b wynikała z gotowej pętli wewnętrznej,
  a nie z liczby stopni swobody.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość):
  - Dane: 50 epizodów; krzywa 0,16–0,29 (10 ep.) → 0,13 (20) → 0,118 (30) → 0,113 (50).
  - Obliczenia: trening 524–667 s CPU na seed; bieg 3077 s; szczyt 5,3 GiB; polityka 29 440 MAC na krok.
  - Jakość J [rad] [VERIFIED, logs/iter19_so100_torque.json + logs/iter19_audit_pid_grid2.json]:
      polityka z modelu świata, seedy 20–24:        0,1142 / 0,1124 / 0,1122 / 0,1124 / 0,1156  (średnia 0,1134)
      kontrole z prerejestracji: PID-50 0,40–0,60; PID strojony przeszukiwaniem (13 000 ep.) 0,2683;
        PID + kompensacja, przeszukiwanie 0,3146; PID strojony w modelu świata 0,211–0,236
      AUDYT — prosty PD o wspólnych wzmocnieniach z siatki 30 punktów, wybrany wprost na zadaniach testowych:
        PD (Kp 2,8; Kd 0,6): 0,1155        PD + kompensacja grawitacji z prawdziwego modelu: 0,1066
Artefakty Inżynieryjne & Testy (Full Dev): So100Torque w src/sim/so100.py (ten sam model, siłowniki momentowe),
  test wariantu w tests/test_so100.py; scripts/so100.py --torque 1.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie 4276d8a [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  C1 (lepsza od każdego PID-50) i C2 (lepsza od PID z 13 000 epizodów): wg litery TAK.
  AUDYT BLOKUJE POTWIERDZENIE: kontrole z prerejestracji były za słabe. Zamrożony tuner losuje 18 wzmocnień
  niezależnie i przy tym budżecie nie trafia w dobry obszar; zwykła siatka wspólnych wzmocnień daje PD o J = 0,1155.
  Polityka (0,1134) jest od niego lepsza o 2% — w granicach własnego rozrzutu seedów (0,1122–0,1156) — i gorsza
  o 6% od PD z kompensacją grawitacji z prawdziwego modelu (0,1066).
Werdykt: NIEROZSTRZYGNIĘTE  (Decyzja pętli: CAUTION)
  Przy 6 stawach i sterowaniu momentem uczenie działa (0,113 z 50 epizodów, startując od zera), ale nie daje
  jakości ponad dobrze nastrojony prosty PD. Zysk względem PID znika, gdy PID jest porządnie nastrojony.
Następne pytanie: czy ta sama słabość kontroli dotyczy potwierdzonych wyników ramienia 2-członowego? → Iteracja 22.
```

```text
Iteracja: 22 | Domena: Robotyka (tylko symulacja) | Sprzęt: M1 Max CPU — audyt Red-Team kontroli PID
  (wykonany PO zobaczeniu wyniku Iteracji 19; bez prerejestracji; liczby korzystne dla PID, bo wzmocnienia
  wybierane wprost na zadaniach testowych)
Oś przełomu & Mechanizm: bez nowego mechanizmu — sprawdzenie, czy „PID-oracle” i „PD + kompensacja-oracle”
  z Iteracji 2b, 5, 7, 9, 12, 14 były rzeczywiście dobrze nastrojone.
Kotwica problemu & Odrzucone ukryte założenie: że losowe przeszukiwanie z 55 000 epizodów daje górną granicę klasy PID.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): ramię 2-członowe, obiekt nominalny, własny symulator;
  siatka 4-D (Kp1, Kp2, Kd1, Kd2: 7×7×6×6) × 4 warianty Ki + 5 rund doszlifowania po 1500 perturbacji
  [VERIFIED, logs/audit_2link_pid_grid.json, logs/audit_2link_ood_retuned.json]:
      najlepszy PID (wyszedł PD, Ki = 0):                  0,1308   (wcześniej „PID-oracle”: 0,1391; z modelu: 0,1364)
      najlepszy PD + kompensacja grawitacji (prawdziwy model): 0,1037   (wcześniej „oracle”: 0,1115)
      polityka z modelu świata (Iteracje 2, 2b, 14):       0,1014–0,1049 (średnio ok. 0,102)
  Tabela odporności z Iteracji 5 z nowymi kontrolami (polityka / najlepszy PD / PD + kompensacja wg modelu nominalnego):
      nominalny 0,103 / 0,131 / 0,104     masa ×1,5 0,116 / 0,148 / 0,126     masa ×2 0,134 / 0,169 / 0,151
      tarcie ×2 0,151 / 0,171 / 0,157     tarcie ×0,5 0,098 / 0,225 / 0,112   szum ×5 0,105 / 0,131 / 0,105
      opóźnienie 30 ms 0,115 / 0,118 / 0,096     opóźnienie 80 ms 0,182 / 0,278 / 0,166
Artefakty Inżynieryjne & Testy (Full Dev): skrypty audytu jednorazowe (wyniki w logs/); zamrożone tunery bez zmian.
Dowód / Literatura / Kod [etykiety]: wszystkie liczby z plików JSON [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team — KOREKTA wcześniejszych twierdzeń:
  1. „Polityka bije najlepszy PID” — UTRZYMANE, ale mniejszym marginesem: 22% (0,102 vs 0,131), nie 26%;
     na zaburzonych obiektach polityka lepsza od najlepszego PD na 8 z 8.
  2. „Polityka bije PD + kompensację grawitacji z prawdziwego modelu” (wpisy Iteracji 2, 2b, 12) — NIE UTRZYMANE:
     0,102 vs 0,104 to remis w granicach rozrzutu seedów; na zaburzeniach polityka lepsza na 6 z 8, gorsza przy
     zmienionym opóźnieniu (30 i 80 ms).
  3. „PID strojony w modelu dorównuje PID-oracle” (Iteracja 14) — utrzymane względem tamtego oracle (0,142 vs 0,139),
     ale do najlepszego PD brakuje 8% (0,142 vs 0,131).
Werdykt: POTWIERDZONE jako korekta  (Decyzja pętli: KEEP — od teraz kontrole klasyczne stroję siatką domkniętą,
  tak jak lr w LLM)
  Uczciwe sformułowanie wyniku robotyki: z 50 epizodów, bez znajomości modelu, powstaje regulator równie dobry
  jak dobrze nastrojony PD z kompensacją grawitacji policzoną z PRAWDZIWEGO modelu, i o 22% lepszy od najlepszego
  PID bez modelu (2 stawy). Przy 6 stawach sterowanych momentem dorównuje dobrze nastrojonemu PD.
Następne pytanie: ile prawdziwych epizodów potrzebuje dobry klasyczny tuner PD (nie losowe przeszukiwanie), żeby
  dojść do 0,131 — i czy model świata z 50 epizodów pozwala dostroić PD siatką w wyobraźni do tego poziomu?
```

```text
Iteracja: 21 | Domena: LLM | Sprzęt: M1 Max MPS — audyt Red-Team: strojenie tempa uczenia z domknięciem siatki
Oś przełomu & Mechanizm: bez nowego mechanizmu — każda rodzina (baseline AdamW, baseline + tablice n-gramów, Muon)
  dostaje własne lr, podwajane aż optimum znajdzie się wewnątrz siatki; potem 3 seedy przy najlepszym lr.
Kotwica problemu & Odrzucone ukryte założenie: że lr 2e-3, użyte we wszystkich wcześniejszych iteracjach LLM, jest
  rozsądnym punktem odniesienia dla wszystkich wariantów.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, fp96, 2000 kroków (16,4 M tokenów)
  [VERIFIED, logs/a21_*_bracket.json]:
      rodzina                 siatka lr (seed 0)                                              najlepsze   3 seedy                    średnia
      baseline AdamW          1e-3 2,798 | 2e-3 2,465 | 4e-3 2,243 | 8e-3 2,132 | 0,016 2,116 | 0,032 2,176   0,016   2,1164 / 2,1268 / 2,1242   2,1225
      baseline + tablice      2e-3 2,002 | 4e-3 1,939 | 8e-3 1,906 | 0,016 1,899 | 0,032 1,895 | 0,064 1,920   0,032   1,8954 / 1,8974 / 1,9249   1,9059
      Muon (aux AdamW 0,016)  0,02 2,025 | 0,04 2,023 | 0,08 2,043                                             0,04    2,0231 / 2,0190 / 2,0245   2,0222
  Wszystkie trzy optima leżą wewnątrz siatki. Baseline przy lr 2e-3 był niedostrojony o 0,33 bpb (2,454 → 2,1225).
  Tablice: zysk 0,2166 bpb (na oknach nowych 0,2185). Muon: 0,1003 bpb przy równych tokenach; końcowy poziom
  AdamW osiąga w kroku ~1269 z 2000, czyli 1,58× mniej tokenów. Czas biegu: Muon 177–189 s, AdamW 174–176 s.
Artefakty Inżynieryjne & Testy (Full Dev): scripts/lr_bracket.py (strojenie z domknięciem, obsługa rozbieżności),
  scripts/run_iter21.sh; błąd CLI narzędzia naprawiony w 1. próbie (nazwa parametru brana za flagę).
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie 25ca1fe [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  T1 (tablice: pełna separacja i zysk ≥ 0,10 przy najlepszych lr obu stron): 1,9249 < 2,1164, zysk 0,2166 → TAK.
  T2 (Muon: pełna separacja i ≥ 1,3× mniej tokenów): 2,0245 < 2,1164; 1,58× → TAK.
  Warunek ważności (optimum wewnątrz siatki): spełniony dla wszystkich trzech rodzin.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP — z nowymi liczbami)
  - Tablice n-gramów (Iteracje 6, 13): UTRZYMANE, zysk 0,217 bpb zamiast raportowanych 0,45.
  - Muon (Iteracja 20): POTWIERDZONE po strojeniu obu stron — 0,100 bpb przy równych tokenach, 1,58× mniej tokenów
    do poziomu AdamW (literatura: ~1,4× przy 0,1 B parametrów [REPORTED]).
Następne pytanie: czy oba zyski się sumują (Muon + tablice, każde przy własnym lr)? → Iteracja 24.
```

## 1d. Korekty wcześniejszych wpisów po audytach (Iteracje 21 i 22) — 2026-12-02 00:40

Pomiary w starszych wpisach są prawdziwe, ale część porównań używała niedostrojonych punktów odniesienia. Co obowiązuje teraz:

| Wpis | Co było napisane | Co obowiązuje po audycie |
|---|---|---|
| Iteracje 6, 13 (tablice n-gramów) | zysk 0,38–0,45 bpb; „98% luki do modelu o 5,4× większych FLOPs zamknięte” | zysk 0,217 bpb na enwik8 przy dostrojonych lr obu stron; zdanie o „98% luki” jest NIEWAŻNE (model fp240 też miał lr 2e-3) |
| Iteracja 16 (dłuższy trening) | zysk maleje 0,45 → 0,24 przy 2,5× treningu | mierzone przy lr 2e-3 — kierunek prawdopodobny, liczby do powtórzenia przy dostrojonym lr; nie traktować jako ustalone |
| Iteracja 18 (model 6× większy) | zysk 0,083 | mierzone przy lr 2e-3 dla obu — do powtórzenia; wniosek „mechanizm słabnie ze skalą” ma status hipotezy |
| Iteracja 1 (wagi ternarne) | ternarny lepszy przy równych tokenach, gorszy przy równych FLOPs | mierzone przy lr 2e-3 dla wszystkich wariantów — werdykt NIEROZSTRZYGNIĘTE zostaje, liczby porównawcze nieaktualne |
| Iteracje 8, 10, 15 (kwantyzacja tablic, uczenie ciągłe) | wnioski względne między wariantami z tablicami | mierzone przy lr 2e-3; wnioski jakościowe prawdopodobnie zostają, niepowtórzone |
| Iteracja 20 (Muon) | NIEROZSTRZYGNIĘTE do czasu strojenia | POTWIERDZONE w Iteracji 21: 1,58× mniej tokenów |
| Iteracje 2, 2b, 12 (robotyka) | polityka bije „PID-oracle” (0,139) o 26% i „PD + kompensacja-oracle” (0,112) | polityka ~0,102 bije najlepszy PID (0,131) o 22%; z najlepszym PD + kompensacją z prawdziwego modelu (0,104) REMIS |
| Iteracja 5 (odporność) | lepsza od PID-oracle na 7 z 7 zaburzeń | lepsza od najlepszego PD na 8 z 8; od PD + kompensacji na 6 z 8 (gorsza przy zmienionym opóźnieniu) |
| Iteracja 14 (PID strojony w modelu) | dorównuje PID-oracle (0,142 vs 0,139) | do najlepszego PD (0,131) brakuje 8%; strojenie siatką w modelu — Iteracja 23 |
| Iteracja 19 (SO-ARM100, moment) | — | NIEROZSTRZYGNIĘTE: polityka 0,113 ≈ dobrze nastrojony PD 0,116 |

**Zasada na przyszłość:** żadnego `POTWIERDZONE`, dopóki punkt odniesienia nie jest nastrojony do optimum leżącego wewnątrz siatki (lr; wzmocnienia regulatora).

```text
Iteracja: 23 | Domena: Robotyka (tylko symulacja) | Sprzęt: M1 Max CPU (własny symulator, src/)
Oś przełomu & Mechanizm: regulator pośredni zamiast sieci — PD o stałych wzmocnieniach + stały człon wyprzedzający
  równy momentowi grawitacji w celu, wyciągnięty z NAUCZONEGO modelu świata (krok Newtona na modelu, raz na epizod);
  wzmocnienia strojone siatką 7×7×6×6 w całości w modelu. Zero prawdziwych epizodów ponad 50 użytych do modelu.
Kotwica problemu & Odrzucone ukryte założenie: że do wykorzystania modelu świata potrzebna jest polityka neuronowa.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość):
  - Wnioskowanie: ok. 12 działań na krok + jednorazowo kilka ewaluacji modelu na epizod, wobec 6272 MAC na krok polityki.
  - Dane: te same 50 epizodów co polityka. Bieg 1233 s CPU, szczyt 1,06 GiB.
  - Jakość J [rad], seedy 50–54 [VERIFIED, logs/iter23_pdff.json]:
      polityka neuronowa:                         0,1016 / 0,1016 / 0,1022 / 0,1025 / 0,1019  (średnia 0,1020)
      PD + kompensacja z nauczonego modelu:       0,1083 / 0,1091 / 0,1078 / 0,1077 / 0,1079  (średnia 0,1082;
                                                  błąd końcowy 0,0008–0,0017)
      PD strojony w modelu, bez kompensacji:      0,1355 (wszystkie seedy wybrały te same wzmocnienia)
      odniesienia z prawdziwym modelem (audyt 22): najlepszy PD 0,1308; najlepszy PD + kompensacja 0,1037
      PID-50: 0,185–0,229
  - Nauczona kompensacja grawitacji myli się średnio o 0,003–0,006 N·m przy grawitacji do 0,52 N·m (ok. 1%).
Artefakty Inżynieryjne & Testy (Full Dev): learned_gravity_ff i grid_tune_pd w src/learning/world_model.py; test na
  modelu afinicznym (u* = −B⁻¹a) w tests/test_world_model.py; scripts/arm.py --mode pdff; 44 testy szybkie.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie 23645c4 [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  S1 (≤ 1,05 × najlepszy klasyczny z prawdziwym modelem = 0,1089): 0,1082 → TAK.
  S2 (≤ polityka + 0,003 = 0,1050): 0,1082 → NIE; polityka jest lepsza o 5,7%.
  Audyt: optimum siatki wewnątrz we wszystkich biegach; siatka jest zgrubna (wybrane Kp = 4; 4, Kd = 0,2; 0,2 przy
  optimum z audytu ok. 4,1; 3,1; 0,30; 0,17), więc część z 4% straty do 0,1037 to rozdzielczość siatki, niesprawdzone.
  Model źle przewiduje J samego PD bez kompensacji (0,090 w modelu wobec 0,1355 naprawdę) — poza rozkładem danych
  zbieranych przez politykę — ale wybrane wzmocnienia i tak są blisko najlepszych (0,1355 vs 0,1308).
Werdykt: NIEROZSTRZYGNIĘTE  (Decyzja pętli: KEEP obu form; rekomendacja wg kryterium prostoty: regulator pośredni
  tam, gdzie liczy się prostota i czytelność, polityka tam, gdzie liczy się ostatnie 6% jakości)
  Wniosek [INFERRED]: prawie cały zysk robotyki pochodzi z modelu świata nauczonego na 50 epizodach. Z tego samego
  modelu prosty regulator dochodzi do 0,108 (PID-50: 0,19–0,23; najlepszy PD bez modelu: 0,131), a sieć dokłada 6%.
Następne pytanie: (oś robotyki na ramieniu 2-członowym wyczerpana) czy identyfikacja + prosty regulator działa
  równie dobrze przy 6 stawach sterowanych momentem, gdzie polityka tylko dorównała PD?
```

```text
Iteracja: 24 | Domena: LLM | Sprzęt: M1 Max MPS (src/, scripts/lr_bracket.py)
Oś przełomu & Mechanizm: połączenie dwóch potwierdzonych mechanizmów — Muon dla macierzy wag w blokach + haszowane
  tablice n-gramów przy AdamW; lr tablic i pozostałych parametrów strojone z domknięciem siatki.
Kotwica problemu & Odrzucone ukryte założenie: że zyski z lepszego optymalizatora i z dodatkowej pamięci kontekstów
  nakładają się na ten sam „szybszy start” i nie sumują.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, fp96, 2000 kroków (16,4 M tokenów)
  [VERIFIED, logs/a24_muon_ng16_bracket.json; odniesienia z Iteracji 21]:
      siatka lr (seed 0): 0,008 → 1,8772 | 0,016 → 1,8466 | 0,032 → 1,8236 | 0,064 → 1,8158 | 0,128 → 1,8249 (domknięta)
      baseline AdamW              2,1225
      Muon                        2,0222   (zysk 0,1003)
      tablice n-gramów            1,9059   (zysk 0,2166)
      Muon + tablice              1,8158 / 1,8190 / 1,8211  → 1,8186   (zysk 0,3039 = 96% sumy 0,3169); okna nowe 1,898–1,903
  Oszczędność tokenów do końcowego poziomu baseline'u (interpolacja krzywych z biegów 2000-krokowych) [INFERRED]:
      tablice 3,9× (krok ~512), Muon 1,58× (krok ~1269), połączenie 5,9× (krok ~341).
  Koszt: pamięć tablic 14 MB po kwantyzacji 4-bit (Iteracja 8; przy tym lr niepowtórzone); czas biegu 225 s wobec
  175 s baseline'u (krok ok. 1,4× dłuższy po odjęciu wczytywania: gęsty AdamW na tablicach + ortogonalizacja);
  pamięć pracy 4,0 GiB + 3,4 GiB MPS [VERIFIED].
Artefakty Inżynieryjne & Testy (Full Dev): bez zmian w src/ (opcje --opt muon i --ngram_orders łączą się w train_lm);
  44 testy szybkie przechodzą.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie 5df60f7 [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H24a (każdy seed lepszy od każdego seeda samych tablic): 1,8211 < 1,8954 → TAK.
  H24b (zysk ≥ 80% sumy, czyli średnia ≤ 1,8690): 1,8186 → TAK (96%).
  Audyt: optimum lr wewnątrz siatki; 3 seedy; lr Muona wzięte z Iteracji 21, nie strojone łącznie (wynik może być
  zaniżony, nie zawyżony). Liczba „5,9× mniej tokenów” pochodzi z interpolacji krzywej o harmonogramie 2000 kroków,
  nie z biegu zaprojektowanego na krótki budżet — wymaga bezpośredniego testu (Iteracja 27).
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP / PROCEED)
  Przy dostrojonych punktach odniesienia: −0,304 bpb przy tych samych tokenach i praktycznie tych samych FLOPs
  treningu, za 14 MB pamięci i ok. 1,4× dłuższy krok w obecnej implementacji.
Następne pytanie: czy połączenie trenowane 5× krócej (400 kroków) rzeczywiście dorównuje baseline'owi z 2000 kroków?
```

```text
Iteracja: 27 | Domena: LLM | Sprzęt: M1 Max MPS (src/, scripts/lm.py)
Oś przełomu & Mechanizm: oszczędność danych i obliczeń treningu — Muon (bloki) + haszowane tablice n-gramów (AdamW),
  harmonogram zaprojektowany na 400 kroków zamiast 2000.
Kotwica problemu & Odrzucone ukryte założenie: że „5,9× mniej tokenów” z interpolacji krzywej 2000-krokowej
  (Iteracja 24) przenosi się na bieg o krótkim budżecie — wymagało pomiaru wprost.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, fp96 [VERIFIED, logs/d27_combo400_s*.json;
  baseline: logs/a21_fp96_lr0.016_s*.json]:
                                   tokeny     FLOPs treningu   val bpb (seedy 0/1/2)          średnia   okna nowe
      baseline AdamW, 2000 kroków  16,38 M    5,56e13          2,1164 / 2,1268 / 2,1242       2,1225    2,200–2,210
      Muon + tablice, 400 kroków    3,28 M    1,11e13          2,0214 / 2,0265 / 2,0379       2,0286    2,102–2,120
  5,0× mniej tokenów i 5,0× mniej FLOPs treningu; wynik lepszy o 0,094 bpb (na oknach nowych o 0,094).
  Czas treningu: biegi 400-krokowe szły równolegle z dwoma innymi zadaniami (79–86 s) — pomiar zanieczyszczony.
  Z czasu kroku biegów 2000-krokowych (baseline 137 s, połączenie 179 s na 2000 kroków): ~36 s wobec 137 s,
  czyli ~3,8× krócej [INFERRED]. Pamięć: 3,8–4,0 GiB RSS + 3,4 GiB MPS; model 51,3 MB w FP16 (tablice),
  14 MB przy tablicach 4-bitowych (zmierzone przy starym lr; przy lr 0,064 sprawdzane w Iteracji 28).
  Energia: brak pomiaru; proporcjonalna do FLOPs wg modelu analitycznego [INFERRED].
Artefakty Inżynieryjne & Testy (Full Dev): bez zmian w src/; 44 testy szybkie przechodzą.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie 7d66edc [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  D1 (każdy seed połączenia po 400 krokach < 2,1164): najgorszy 2,0379 → TAK (zapas 0,079).
  Audyt: (1) porównanie to „metoda przy 1/5 budżetu vs baseline przy pełnym, dostrojonym budżecie” — nie mówi,
  ile wynosi zysk, gdy obie strony mają 1/5 budżetu; (2) lr połączenia nie było strojone pod 400 kroków (działa na
  niekorzyść metody); (3) koszt wyliczenia indeksów n-gramów (4 hasze na bajt) nie jest w FLOPs — rząd 10 działań
  na token wobec 3,4e6; (4) punkt równej jakości leży poniżej 400 kroków, ale nie był mierzony — „5×” to dolne
  ograniczenie, nie oszacowanie; (5) model 0,5 M wag, wczesna faza uczenia (do 16 M tokenów).
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP / PROCEED)
  Mały bajtowy LM z Muonem i tablicami n-gramów osiąga jakość lepszą od dostrojonego baseline'u przy 5× mniejszej
  liczbie tokenów i FLOPs treningu; koszt: +14 do +50 MB pamięci modelu i krok ok. 1,3× dłuższy.
Następne pytanie: czy ten sam zapas da się wymienić na mniejszy model (≥ 3× mniej FLOPs na token) przy równych tokenach? → Iteracja 28.
```

```text
Iteracja: 25 | Domena: Robotyka (wyłącznie symulacja MuJoCo) | Sprzęt: M1 Max CPU (src/sim/so100.py, scripts/so100.py)
Oś przełomu & Mechanizm: kryterium prostoty przy 6 stawach — z nauczonego modelu świata (50 epizodów) wyciągam tylko
  kompensację grawitacji w celu (learned_gravity_ff) i stroję w tym modelu PD o wzmocnieniach wspólnych dla stawów
  (siatka domknięta 7×7), zamiast uczyć sieć-politykę.
Kotwica problemu & Odrzucone ukryte założenie: że do wykorzystania nauczonego modelu potrzebna jest polityka neuronowa
  (29 440 MAC na krok); być może cała wartość modelu to jeden wektor momentów na cel.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): SO-ARM100 (menagerie), sterowanie momentem, opóźnienie
  50 ms, 30 zadań testowych, seedy 30–34 [VERIFIED, logs/iter25_so100_pdff.json]:
                                                   J na seed                                   średnia
      PD strojony w modelu, bez kompensacji        0,1155 / 0,1155 / 0,1155 / 0,1206 / 0,1155   0,1165
      PD + kompensacja z NAUCZONEGO modelu         0,1123 / 0,1128 / 0,1147 / 0,1120 / 0,1141   0,1132
      polityka neuronowa z tego samego modelu      0,1111 / 0,1181 / 0,1155 / 0,1117 / 0,1122   0,1137
      odniesienia (audyt Iteracji 19, siatka na obiekcie): PD 0,1155; PD + kompensacja z PRAWDZIWEGO modelu 0,1066
  Błąd nauczonej kompensacji: 0,022–0,028 znormalizowanego momentu (0,08–0,10 N·m z 3,5 N·m). Optima siatek wewnątrz.
  Koszt na krok sterowania: PD + stały wektor ≈ 18 działań wobec 29 440 MAC polityki (model świata 90 112 MAC jest
  używany tylko przy strojeniu i raz na cel). Dane: 50 epizodów w obu wariantach. Bieg 3183 s CPU, 3,6 GiB RSS.
Artefakty Inżynieryjne & Testy (Full Dev): grid_tune_pd_shared i learned_gravity_ff w src/learning/world_model.py,
  tryb --pdff w scripts/so100.py; test nauczonej kompensacji na modelu afinicznym w tests/test_world_model.py.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie 3cad825 [VERIFIED]; PD + kompensacja grawitacji to
  podręcznikowy regulator (tu grawitacja pochodzi z modelu nauczonego, nie z równań) [INFERRED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  S1 (średnia ≤ 1,05 · 0,1066 = 0,1119): 0,1132 → NIE (6,2% ponad odniesienie z prawdziwym modelem).
  S2 (średnia < polityka neuronowa): 0,1132 < 0,1137 → TAK, ale to remis: lepiej w 2 z 5 seedów, różnica 0,5%.
  Audyt: nauczona kompensacja poprawia PD bez modelu o 2,8% (0,1165 → 0,1132) — efekt mały, bo przy tym ramieniu
  i zadaniu sama grawitacja jest małą częścią błędu (z prawdziwym modelem zysk to 7,7%); wynik dotyczy symulacji,
  sterowania momentem (nie jest to interfejs prawdziwych serw SO-101) i wyłączonych kolizji.
Werdykt: NIEROZSTRZYGNIĘTE  (Decyzja pętli: KEEP jako wynik o prostocie / zamknięcie osi)
  Przy 6 stawach sieć-polityka nie daje nic ponad PD z jednym nauczonym wektorem momentów (remis przy ~1600×
  mniejszym koszcie na krok), a oba są o 6–7% gorsze od PD z kompensacją z prawdziwego modelu.
Następne pytanie: oś „regulacja do punktu ramieniem” jest wyczerpana — kolejny test robotyczny musi zmienić klasę
  zadania (adaptacja po zmianie ładunku, kontakt), inaczej nie wnosi informacji.
```

```text
Iteracja: 28 | Domena: LLM | Sprzęt: M1 Max MPS (src/, scripts/lr_bracket.py, scripts/run_iter28.sh)
Oś przełomu & Mechanizm: obliczenia na token (trening i wnioskowanie) — zapas jakości z tablic n-gramów + Muona
  wymieniony na mniejszy pień: mniej warstw albo mniejsza szerokość, przy tych samych tokenach treningu.
Kotwica problemu & Odrzucone ukryte założenie: że przy stałym budżecie danych jakość małego LM wymaga głębokości
  baseline'u (4 warstwy); przy 16,4 M tokenów większość jakości pochodzi z krótkich kontekstów.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, 2000 kroków (16,4 M tokenów), tablice 4×2^16,
  Muon lr 0,04, lr AdamW strojone w każdym ramieniu (optimum 0,064 wewnątrz siatki 0,032–0,128 we wszystkich trzech)
  [VERIFIED, logs/f28_*_bracket.json]:
                                  FLOPs tren./token   val bpb (seedy 0/1/2)       średnia  okna nowe   model (tablice 4 bit)
      baseline fp96, 4 warstwy    3,391e6 (1×)        2,1164 / 2,1268 / 2,1242    2,1225   2,200–2,210  1,0 MB
      A: d = 96, 1 warstwa        9,596e5 (3,53×)     1,8558 / 1,8553 / 1,8629    1,8580   1,939–1,947  13,5 MB
      B: d = 48, 4 warstwy        1,033e6 (3,28×)     1,8717 / 1,8734 / 1,8771    1,8741   1,954–1,959   7,1 MB
      C: d = 96, 2 warstwy        1,771e6 (1,92×)     1,8361 / 1,8392 / 1,8441    1,8398   1,919–1,927  13,7 MB
      (odniesienie: d = 96, 4 warstwy + tablice + Muon, Iteracja 24: 1,8186)
  Kwantyzacja tablic do 4 bitów po treningu przy nowym lr: +0,002 do +0,003 bpb we wszystkich 9 biegach.
  FLOPs wnioskowania na token: A 3,20e5, B 3,44e5 wobec 1,130e6 baseline'u (3,5× i 3,3× mniej).
  Głębokość przy tablicach + Muonie: 1 → 2 → 4 warstwy daje 1,858 → 1,840 → 1,819 (po ~0,02 bpb na podwojenie).
  Pamięć pracy 4,0 GiB RSS + 3,4 GiB MPS. Czasy kroków zanieczyszczone (2 zadania GPU naraz) — nie raportuję.
  Energia: brak pomiaru; wg modelu analitycznego proporcjonalna do FLOPs, ale odczyt 4 wierszy tablic na token
  to ruch pamięci nieujęty w FLOPs [INFERRED].
Artefakty Inżynieryjne & Testy (Full Dev): scripts/run_iter28.sh; bez zmian w src/ dla tego pomiaru.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie 8c40a30 [VERIFIED]. Zgodne z „szeroko, nie głęboko”
  dla osadzeń n-gramów w arXiv 2601.21204 [REPORTED, streszczenie].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  F1 (ramię o ≥ 3× mniejszych FLOPs: wszystkie seedy ≤ 2,1268 i średnia ≤ 2,1225): A i B → TAK, zapas 0,25–0,26 bpb.
  Audyt: (1) próg 3× nie dotknął granicy — właściwy pomiar granicy to Iteracja 30; (2) wynik mówi tyle samo
  o słabości baseline'u przy 16,4 M tokenów (głęboki pień jest niedouczony), co o sile metody — nie wynika z niego,
  że płytki model wystarcza przy dłuższym treningu; (3) to wymiana obliczeń na pamięć: model rośnie z 1 MB do
  7–14 MB; (4) lr Muona niestrojone dla mniejszych pni (na niekorzyść metody).
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP / PROCEED)
  Przy równych tokenach model z jedną warstwą + tablice + Muon ma 3,5× mniej FLOPs na token (trening i wnioskowanie)
  i wynik lepszy od dostrojonego baseline'u o 0,26 bpb.
Następne pytanie: gdzie jest granica (Iteracja 30: 7–23× mniej FLOPs, w tym 0 warstw) i czy płytki model trzyma się
  przy dłuższym treningu (test głębokość × budżet po Iteracji 29)?
```

```text
Iteracja: 26 | Domena: LLM | Sprzęt: M1 Max MPS (src/, scripts/lr_bracket.py, scripts/run_iter26.sh)
Oś przełomu & Mechanizm: bez nowego mechanizmu — powtórka Iteracji 18 (tablice n-gramów przy modelu 5,4× większym
  w FLOPs, d = 240) z lr strojonym osobno dla obu stron.
Kotwica problemu & Odrzucone ukryte założenie: że zysk tablic zmierzony przy d = 96 (0,217 bpb) przenosi się na
  szerszy model, dla którego szerokość sama „kupuje” pojemność na krótkie konteksty.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, 2000 kroków (16,4 M tokenów), AdamW, jedno
  wspólne lr dla wszystkich parametrów [VERIFIED, logs/a26_*_bracket.json]:
      siatka lr (seed 0)      0,002     0,004     0,008
      fp240                   1,9924    1,8969    2,1640    (optimum wewnątrz)
      fp240 + tablice         1,9020    1,8832    1,8981    (optimum wewnątrz)
      przy lr 0,004:  fp240 1,8969 / 1,9008 / 1,9078 → 1,9018;  + tablice 1,8832 / 1,8860 / 1,8852 → 1,8848
      zysk 0,0170 bpb (okna nowe: 0,016) = 8% zysku przy d = 96; pełna separacja seedów.
  Koszt: 1,843e7 FLOPs treningu na token w obu; model 5,8 MB → 131,7 MB (FP16); 4,0 GiB RSS + 5,5 GiB MPS.
  Po strojeniu fp240 poprawił się z 1,9924 (lr 2e-3, Iteracja 18) do 1,9018, a wariant z tablicami z 1,902 do 1,8848.
Artefakty Inżynieryjne & Testy (Full Dev): scripts/run_iter26.sh; bez zmian w src/.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie 1bfcd14 [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H26a (każdy seed z tablicami lepszy od każdego seeda fp240): 1,8860 < 1,8969 → TAK.
  H26b (zysk ≥ 0,10): 0,0170 → NIE; poniżej progu odrzucenia 0,05.
  Audyt — wada testu wykryta po pomiarze: wspólne lr. Optimum pnia fp240 to 0,004 (przy 0,008 pień się degraduje:
  2,164), a tablice przy d = 96 miały optimum przy 0,032–0,064. Przy lr 0,004 tablice uczą się 8–16× wolniej,
  niż potrzebują; widać to w siatce: przy lr 0,008 wariant z tablicami traci tylko 0,015, a bez tablic 0,267.
  Kryteria spełniają warunek ważności z prerejestracji (optima wewnątrz siatek), więc werdykt jest formalnie
  ważny, ale wniosek „mechanizm działa tylko dla bardzo małych modeli” z niego NIE wynika.
  Poza tym: fp96 + tablice + Muon (1,8186, Iteracja 24) i nawet 1 warstwa d = 96 + tablice + Muon (1,858) są lepsze
  od fp240 + tablice (1,8848) przy 5,4× i 19× mniejszych FLOPs.
Werdykt: ODRZUCONE  (Decyzja pętli: w testowanej postaci — wspólne lr — tablice przy d = 240 dają 0,017 bpb)
  Powrót uzasadniony nową liczbą (rozjazd optimów lr 0,004 vs 0,032–0,064): Iteracja 32, lr pnia stałe 0,004,
  lr tablic strojone osobno, te same kryteria i ten sam punkt odniesienia.
Następne pytanie: ile wynosi zysk przy d = 240, gdy tablice mają własne lr? → Iteracja 32.
```

```text
Iteracja: 33 | Domena: Robotyka (wyłącznie symulacja, ramię 2-członowe) | Sprzęt: M1 Max CPU (src/learning/sysid.py, scripts/arm_sysid.py)
Oś przełomu & Mechanizm: dane i obliczenia — zamiast uczyć sieć-model świata (50 epizodów, ~300 s uczenia), rozwiązać
  jeden układ najmniejszych kwadratów na 8 parametrów równań ruchu + opóźnienie (z reszty), zbudować z nich symulator,
  nastroić w nim PD siatką i dodać kompensację grawitacji ze zidentyfikowanych parametrów.
Kotwica problemu & Odrzucone ukryte założenie: że model obiektu trzeba aproksymować siecią; równania ruchu ramienia
  są liniowe w parametrach, więc „uczenie” ma postać zamkniętą (bisocjacja z tablicami zliczeń, Pętla Zewnętrzna nr 5).
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): 30 zadań testowych, seedy 40–44
  [VERIFIED, logs/iter33_sysid_nominal.json, logs/iter33_sysid_servo.json; odniesienia do sieci: Iteracje 2b, 9, 23]:
                                                        OBIEKT NOMINALNY      OBIEKT Z NIEIDEALNOŚCIAMI SERWA
      identyfikacja LS, 2 epizody  → PD + kompensacja   0,1073 (0,1072–0,1073)   0,1229 (0,1187–0,1329)
      identyfikacja LS, 5 epizodów                      0,1072                   0,1196 (0,1189–0,1209)
      identyfikacja LS, 10 epizodów                     0,1072 (5 × 0,1072)      0,1196 (0,1192–0,1199)
      PD + prawdziwa grawitacja, siatka NA OBIEKCIE     0,1073                   0,1230
      PD bez kompensacji, siatka na obiekcie            0,1355                   0,1468
      polityka z sieci-modelu świata po 10 epizodach    0,107–0,109              0,120–0,125
      polityka z sieci-modelu świata po 50 epizodach    0,1017–0,1025            0,1112–0,1137
  Zidentyfikowane opóźnienie: 5 kroków (prawdziwe 5) na nominalnym; 6 na serwie (prędkość z różnic enkodera dodaje
  pół kroku). Błąd kompensacji: 0,0001–0,0005 N·m (nominalny), 0,02 N·m (serwo — parametry „grawitacji” i tarcia
  wchłaniają strefę martwą: G1 0,432 zamiast 0,383; dzięki temu wynik jest lepszy niż z prawdziwą grawitacją).
  Błąd końcowy: nominalny 0,0003 rad; serwo 0,012–0,013 rad wobec 0,004–0,005 polityki z 50 epizodów.
  Koszt: rozwiązanie LS 11–22 ms (1180 próbek, 11 kandydatów opóźnienia) wobec 258–391 s uczenia sieci na seed
  (~15 000× mniej); regulator ~18 działań na krok wobec 5632–6272 MAC polityki; cały bieg 153 s i 149 s CPU
  (dominuje strojenie siatką w symulatorze: 17 640 epizodów symulowanych, zero prawdziwych).
Artefakty Inżynieryjne & Testy (Full Dev): src/learning/sysid.py (explore, identify, true_theta), scripts/arm_sysid.py,
  tests/test_sysid.py (odzyskanie parametrów i opóźnień 3/5/8 bez szumu; zidentyfikowany model jako symulator);
  53 testy szybkie + 2 wolne przechodzą.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie 582747a [VERIFIED]. Liniowość dynamiki manipulatora
  w parametrach bezwładnościowych i identyfikacja LS to wiedza podręcznikowa [INFERRED, bez cytatu].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  R1 (nominalny, k = 10: J ≤ 0,1089): 0,1072 → TAK.
  R2 (serwo, k = 10: J ≤ 1,05 · 0,1230 = 0,1292): 0,1196 → TAK (lepiej niż odniesienie strojone na obiekcie).
  Audyt: (1) obiekt nominalny leży dokładnie w założonej klasie modeli („zbrodnia odwrotna”), a obiekt serwa różni się
  tylko tarciem, strefą martwą i czujnikami — ta sama struktura bryłowa; obiektu o innej strukturze (podatność, inna
  kinematyka) nie testowałem; (2) próg R1 liczyłem od 0,1037 (dokładniejsze strojenie z audytu Iteracji 22);
  ta sama zgrubna siatka na obiekcie daje 0,1073 — metoda dorównuje siatce, a do 0,1037 brakuje 3,4%;
  (3) polityka neuronowa z 50 epizodów pozostaje lepsza o 5% (nominalny) i 6% (serwo), a na serwie ma 3× mniejszy
  błąd końcowy — sieć radzi sobie z tym, czego struktura nie opisuje; przy RÓWNYCH danych (10 epizodów) identyfikacja
  jest równa lub lepsza; (4) metoda zakłada znajomość postaci równań, kroku sterowania, limitu momentu i szumu.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP / PROCEED)
  Z 2–5 epizodów i jednego rozwiązania LS powstaje regulator równy strojonemu bezpośrednio na obiekcie; to 5–25×
  mniej danych i ~10^4× mniej obliczeń niż sieć-model świata, kosztem 5–6% jakości względem polityki z 50 epizodów.
Następne pytanie: czy politykę neuronową da się uczyć w ZIDENTYFIKOWANYM symulatorze (10 epizodów zamiast 50) i czy
  mała sieć ucząca się tylko reszty (strefa martwa, Stribeck) zamyka lukę 6% na obiekcie serwa?
```

```text
Iteracja: 30 | Domena: LLM | Sprzęt: M1 Max MPS (src/, scripts/lr_bracket.py, scripts/run_iter30.sh)
Oś przełomu & Mechanizm: granica obliczeń na token przy jakości dostrojonego baseline'u — tablice n-gramów z pniem
  zredukowanym do jednej wąskiej warstwy albo do zera warstw (model log-liniowy: osadzenia → norma → głowica).
Kotwica problemu & Odrzucone ukryte założenie: że przy tym budżecie danych Transformer jest w ogóle potrzebny do
  osiągnięcia jakości baseline'u.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, 2000 kroków (16,4 M tokenów), tablice 4×2^16,
  lr AdamW strojone w każdym ramieniu (wszystkie optima wewnątrz siatek), 3 seedy
  [VERIFIED, logs/g30_*_bracket.json; wiersze L1 d = 96 i 4 warstwy z Iteracji 28 i 24]:
                                   FLOPs tren./token   val bpb (seedy 0/1/2)       średnia  okna nowe    model, tablice 4 bit
      baseline fp96, 4 warstwy     3,391e6 (1×)        2,1164 / 2,1268 / 2,1242    2,1225   2,200–2,210   1,0 MB
      Z:   0 warstw, d = 96        1,486e5 (22,8×)     2,0765 / 2,0799 / 2,0847    2,0804   2,148–2,157  13,2 MB
      S32: 1 warstwa, d = 32       1,724e5 (19,7×)     1,9486 / 1,9486 / 1,9522    1,9498   2,030–2,034   4,8 MB
      S48: 1 warstwa, d = 48       3,139e5 (10,8×)     1,9019 / 1,9073 / 1,9135    1,9076   1,985–1,997   6,9 MB
      S64: 1 warstwa, d = 64       4,923e5 (6,9×)      1,8818 / 1,8803 / 1,8881    1,8834   1,963–1,972   9,1 MB
      (1 warstwa, d = 96           9,596e5 (3,5×)                                  1,8580                13,5 MB)
      (4 warstwy, d = 96           3,393e6 (1,0×)                                  1,8186                13,7 MB)
  Ramiona z warstwą: Muon lr 0,04 dla bloku; ramię Z: sam AdamW (brak macierzy ukrytych).
  Kwantyzacja tablic do 4 bitów: +0,002 do +0,004 bpb we wszystkich 12 biegach.
  FLOPs wnioskowania na token: Z 4,95e4, S32 5,75e4, S48 1,05e5 wobec 1,130e6 baseline'u.
  Jedna wąska warstwa uwagi (S32 wobec Z) daje 0,13 bpb przy 16% większych FLOPs i 2,8× mniejszej pamięci.
  Pamięć pracy 4,0–4,2 GiB RSS + 3,1–3,4 GiB MPS. Czasy kroków zanieczyszczone (2–3 zadania GPU naraz).
Artefakty Inżynieryjne & Testy (Full Dev): scripts/run_iter30.sh; bez zmian w src/ dla tego pomiaru.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie eaf8a9f [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  G1 (ramię o ≥ 10× mniejszych FLOPs: wszystkie seedy ≤ 2,1268 i średnia ≤ 2,1225): Z, S32 i S48 → TAK.
  Audyt: (1) model BEZ ŻADNEJ warstwy uwagi (uczony model n-gramowy) bije 4-warstwowy Transformer po 16,4 M tokenów —
  to znaczy, że w tym budżecie baseline nie nauczył się jeszcze nawet statystyk krótkich kontekstów; wszystkie
  mnożniki z Iteracji 27, 28 i 30 są mnożnikami względem tak niedouczonego punktu odniesienia; (2) nie wynika z tego
  nic o budżetach, w których pień zaczyna korzystać z długich kontekstów (Iteracje 29 i 35 mierzą 41 M tokenów);
  (3) wymiana obliczeń na pamięć: 5–13 MB zamiast 1 MB; (4) odczyt 4 wierszy tablic na token nie jest w FLOPs.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP / PROCEED)
  Przy 16,4 M tokenów jakość dostrojonego baseline'u jest osiągalna przy ~20× mniejszych FLOPs na token
  (1 warstwa d = 32 + tablice: 1,950 wobec 2,123), a granica „zero warstw” (23×) nadal jest lepsza od baseline'u.
Następne pytanie: jak ta granica przesuwa się z budżetem (Iteracje 29, 35) i czy zliczanie zamiast uczenia tablic
  (Iteracja 31) usuwa także koszt uczenia tablic?
```

```text
Iteracja: 35 | Domena: LLM | Sprzęt: M1 Max MPS (src/, scripts/lr_bracket.py, scripts/run_iter35.sh)
Oś przełomu & Mechanizm: bez nowego mechanizmu — kontrola zastrzeżenia z Iteracji 28: czy model z JEDNĄ warstwą
  (tablice n-gramów + Muon) nadal wygrywa, gdy trening jest 2,5× dłuższy (5000 kroków = 41,0 M tokenów).
Kotwica problemu & Odrzucone ukryte założenie: że przewaga płytkiego modelu to artefakt krótkiego budżetu i zniknie,
  gdy głęboki pień dostanie czas na naukę.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, 5000 kroków, lr strojone osobno w każdym
  ramieniu, wszystkie optima wewnątrz siatek (dla baseline'u i ramienia 1-warstwowego po dołożeniu niższego punktu)
  [VERIFIED, logs/d35_L1combo5000_bracket.json, logs/t29_base5000_bracket.json, logs/t29_combo5000_bracket.json]:
                                         FLOPs tren./token   val bpb (seedy 0/1/2)       średnia  okna nowe
      B5000: baseline fp96, 4 warstwy    3,391e6 (1×)        1,9646 / 1,9486 / 1,9354    1,9495   2,016–2,045
      C5000: 4 warstwy + tablice + Muon  3,393e6 (1×)        1,7352 / 1,7369 / 1,7435    1,7385   1,818–1,826
      1 warstwa + tablice + Muon         9,596e5 (3,53×)     1,7781 / 1,7743 / 1,7821    1,7782   1,859–1,867
  siatki lr (seed 0): baseline 0,004 → 2,0196 | 0,008 → 1,9646 | 0,016 → 1,9704;
                      1 warstwa 0,016 → 1,7842 | 0,032 → 1,7781 | 0,064 → 1,7864.
  Strata głębokości (1 vs 4 warstwy, obie z tablicami i Muonem): 0,039 przy 2000 kroków → 0,040 przy 5000 kroków.
  Zysk ramienia 1-warstwowego nad baseline'em: 0,265 przy 2000 kroków → 0,171 przy 5000 kroków.
  Tablice 4-bitowe po treningu: 1,7813 / 1,7803 / 1,7854 (+0,003 do +0,006); model 13,5 MB.
  Z krzywej (interpolacja, harmonogram 5000 kroków) [INFERRED]: ramię 1-warstwowe osiąga końcowy poziom B5000
  w kroku ~1120, czyli przy ~4,5× mniejszej liczbie tokenów i ~16× mniejszych FLOPs treningu łącznie.
  Pamięć pracy 3,6 GiB RSS + 3,4 GiB MPS. Czasy zanieczyszczone (3–4 zadania GPU naraz).
Artefakty Inżynieryjne & Testy (Full Dev): scripts/run_iter35.sh; bez zmian w src/.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie 73c1b01 [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  D1 (każdy seed 1 warstwy lepszy od każdego seeda B5000): 1,7821 < 1,9354 → TAK (zapas 0,153).
  D2 (strata do C5000 ≤ 0,08): 0,040 → TAK.
  Audyt: (1) strata głębokości nie rośnie między 16 M a 41 M tokenów, ale to dwa punkty w obrębie pół dekady —
  41 M to wciąż mniej niż jedna epoka enwik8 (95 M), a baseline poprawia się w tym przedziale szybciej niż oba
  warianty z tablicami (zysk maleje 0,265 → 0,171), więc przecięcie przy dużo dłuższym treningu jest możliwe;
  (2) liczba „16×” pochodzi z interpolacji krzywej, nie z biegu zaprojektowanego na krótki budżet (por. Iteracja 27);
  (3) optima lr wewnątrz siatek dopiero po dołożeniu punktów niższych (zgodnie z prerejestracją).
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP / PROCEED)
  Przy 41 M tokenów model z jedną warstwą + tablice + Muon jest lepszy od dostrojonego 4-warstwowego baseline'u
  o 0,171 bpb przy 3,5× mniejszych FLOPs na token, a do wersji 4-warstwowej traci tyle samo co przy 16 M (0,04).
Następne pytanie: czy to się utrzyma na pełnej epoce (95 M tokenów)? → test po opróżnieniu kolejki, na nieobciążonej maszynie.
```

```text
Iteracja: 34 | Domena: Robotyka (wyłącznie symulacja, ramię 2-członowe) | Sprzęt: M1 Max CPU (src/learning/sysid.py, scripts/arm_sysid.py)
Oś przełomu & Mechanizm: dane — polityka neuronowa uczona w wyobraźni nie w sieci-modelu świata (50 epizodów),
  tylko w symulatorze zbudowanym z identyfikacji LS z 10 epizodów (IdentModel: te same równania ruchu z 8
  zidentyfikowanymi parametrami + opóźnienie); procedura uczenia polityki bez zmian (train_policy, 3000 kroków).
Kotwica problemu & Odrzucone ukryte założenie: że przewaga polityki nad PD + kompensacją (5–6% w Iteracji 33) wymaga
  dokładniejszego, uczonego z większej liczby epizodów modelu obiektu; może wynikać z samej postaci regulatora.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): 30 zadań testowych, seedy 40–44
  [VERIFIED, logs/iter34_identpolicy_nominal.json (odtworzony z logs/iter34_run_nominal.log), logs/iter34_identpolicy_servo.json]:
                                                       OBIEKT NOMINALNY                 OBIEKT Z NIEIDEALNOŚCIAMI SERWA
      polityka w zidentyfikowanym symulatorze, 10 ep.  0,1019 / 0,1021 / 0,1017 /       0,1088 / 0,1090 / 0,1086 /
                                                       0,1020 / 0,1020 → 0,1019         0,1088 / 0,1096 → 0,1090
      polityka z sieci-modelu świata, 50 epizodów      0,1017–0,1025 (~0,1020)          0,1112–0,1137 (0,1123)
      polityka z sieci-modelu świata, 10 epizodów      0,107–0,109                      0,120–0,125
      PD + kompensacja z tej samej identyfikacji       0,1072                           0,1196
      PD + prawdziwa grawitacja, siatka na obiekcie    0,1073                           0,1230
  Błąd końcowy: 0,0017 rad (nominalny), 0,005 rad (serwo; polityka z 50 epizodów 0,004–0,005; PD + komp. 0,012).
  Koszt: identyfikacja ~15 ms; uczenie polityki 600–750 s CPU na seed (przy obciążonej maszynie) wobec 258–391 s
  całego uczenia z siecią-modelem — obliczenia NIE są mniejsze; mniejsza jest liczba prawdziwych epizodów (10 vs 50,
  czyli 30 s wobec 150 s pracy obiektu). Polityka: 6272 MAC na krok, jak wcześniej. Pamięć 0,7 GiB RSS.
Artefakty Inżynieryjne & Testy (Full Dev): IdentModel (test zgodności krok po kroku z obiektem), tryb --policy
  w scripts/arm_sysid.py. Incydent: pierwszy bieg wywrócił się na końcowym wydruku przed zapisem JSON (pusta lista
  w trybie --policy) i nie uruchomił części dla serwa; wyniki nominalne były w całości w logu, plik odtworzony z logu
  z adnotacją, błąd poprawiony i sprawdzony próbą, część dla serwa policzona osobno. 54 testy szybkie przechodzą.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie bd2bcf3 [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  P1 (nominalny ≤ 0,1040): 0,1019 → TAK.   P2 (serwo ≤ 0,1145): 0,1090 → TAK.
  Audyt: (1) na serwie wynik jest o 3% LEPSZY niż polityki z sieci-modelu z 50 epizodów — prawdopodobnie dlatego, że
  sieć-model słabo dopasowuje zaszumione dane serwa (błąd modelu 0,17–0,19 w Iteracji 9), a symulator strukturalny
  jest gładki [INFERRED, niezmierzone wprost]; (2) odniesienia z siecią-modelem pochodzą z wcześniejszych biegów
  na innych seedach (rozrzut między seedami ~0,001, więc różnica 0,003 na serwie jest poza nim, ale nie jest to
  porównanie sparowane); (3) obiekt nominalny leży w założonej klasie modeli; serwo różni się tylko tarciem, strefą
  martwą i czujnikami — ta sama struktura bryłowa; (4) tylko 2 stawy; przy 6 stawach identyfikacja wymaga regresora
  z kinematyki i nie była testowana.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP / PROCEED)
  Jakość polityki uczonej z 50 epizodów jest osiągalna z 10 epizodów, jeśli model obiektu pochodzi z identyfikacji
  w postaci zamkniętej zamiast z sieci; przewaga polityki nad PD wynika z postaci regulatora, nie z bogatszego modelu.
Następne pytanie: czy to przenosi się na 6 stawów (regresor z kinematyki modelu MuJoCo) i ile epizodów naprawdę trzeba (2? 5?).
```

```text
Iteracja: 36 | Domena: LLM (audyt Red-Team własnych twierdzeń o energii) | Sprzęt: bez biegów — rachunek analityczny
  (src/profile/energy.py::lm_train_uj_per_token, scripts/energy_audit.py → logs/energy_audit.json)
Oś przełomu & Mechanizm: bez nowego mechanizmu. Wcześniejsze wpisy (24, 27, 28, 30, 35) podawały „energia proporcjonalna
  do FLOPs wg modelu analitycznego”. To pomijało ruch pamięci optymalizatora: gęsty AdamW w każdym kroku czyta i
  zapisuje CAŁE tablice n-gramów (waga + dwa momenty + gradient = 28 B na parametr), choć gradient jest niezerowy
  tylko w dotkniętych wierszach.
Kotwica problemu & Odrzucone ukryte założenie: FLOPs = energia (zakazane w protokole: parametry ≠ FLOPs ≠ energia).
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): bajty zliczone z liczby parametrów [VERIFIED jako rachunek];
  dżule z modelu analitycznego (Jouppi 2021, 7 nm: MAC FP32 1,69 pJ; DRAM 1300 pJ na 64 bity) [INFERRED, nie pomiar]:
    Ruch pamięci optymalizatora na krok: baseline 14 MB; tablice d = 96 (25,2 M parametrów) 705 MB — 50× więcej.
    Energia treningu na token [µJ]:                 arytmetyka   pamięć   razem    względem baseline'u
      baseline fp96, 4 warstwy                       2,87         0,28     3,15     1,00×
      4 warstwy + tablice + Muon, gęsty AdamW        2,97        14,26    17,23     5,48×
      1 warstwa d = 96 + tablice + Muon, gęsty       0,84        14,07    14,91     4,74×
      1 warstwa d = 32 + tablice + Muon, gęsty       0,15         4,68     4,82     1,53×
      0 warstw d = 96 + tablice, gęsty               0,13        14,01    14,14     4,49×
    To samo przy aktualizacji tylko dotkniętych wierszy (górne ograniczenie: 4 wiersze na token):
      4 warstwy 5,00 (1,59×) | 1 warstwa d = 96: 2,68 (0,85×) | 1 warstwa d = 32: 0,75 (0,24×) | 0 warstw: 1,91 (0,61×)
    Energia do jakości baseline'u (Iteracja 27: 400 kroków połączenia vs 2000 kroków baseline'u):
      baseline 51,6 J | połączenie, gęsty AdamW 56,5 J (0,91× — BRAK oszczędności) | połączenie, rzadko 16,4 J (3,1× mniej)
    Czułość na stałą pamięci (350 pJ/64 b, jak HBM2): gęsto 22,3 J (2,2× mniej), rzadko 11,5 J (4,2× mniej).
    Wnioskowanie na token (arytmetyka FP16 + odczyt 4 wierszy tablic 4-bitowych z DRAM): baseline 0,283 µJ;
      1 warstwa d = 96: 0,111 (2,5× mniej, nie 3,5×); 1 warstwa d = 32: 0,025 (11× mniej, nie 20×);
      0 warstw d = 96: 0,044 (6,5× mniej, nie 23×).
Artefakty Inżynieryjne & Testy (Full Dev): lm_train_uj_per_token + test jednostkowy rachunku; scripts/energy_audit.py.
Dowód / Literatura / Kod [etykiety]: stałe energii [REPORTED] (Jouppi i in. 2021, tabela 7 nm, z notatek projektu);
  koszt stanu optymalizatora tablic jako wąskie gardło — zgodne z pracą Chorus (arXiv 2611.23386) [REPORTED, streszczenie].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  Audyt bez prerejestracji (rachunek zrobiony przed zapisaniem kryteriów — dlatego wpis ma status korekty, nie werdyktu
  hipotezy). Słabe punkty samego audytu: (1) stała 1300 pJ/64 b dotyczy dostępu do DRAM przez I/O; strumieniowy
  ruch po pamięci zunifikowanej M1 może kosztować kilka razy mniej — kierunek wniosku się nie zmienia (50× więcej
  bajtów), wielkość tak; (2) ruch aktywacji pominięty we wszystkich wariantach; (3) zmierzony czas kroku z tablicami
  był tylko ~1,3–1,4× dłuższy, ale czas to nie energia; (4) żadnego pomiaru dżuli nie ma i bez `sudo` nie będzie.
Werdykt: KOREKTA (audyt po fakcie)  (Decyzja pętli: poprawić wcześniejsze wpisy; kernel rzadkich aktualizacji = warunek twierdzenia o energii)
  W modelu analitycznym projektu oszczędności FLOPs i tokenów z Iteracji 24–35 NIE są oszczędnościami energii treningu
  przy obecnej implementacji (gęsty AdamW na tablicach); stają się nimi dopiero przy aktualizacji dotkniętych wierszy.
Następne pytanie: czy optymalizator aktualizujący tylko dotknięte wiersze zachowuje jakość (±0,01 bpb)? → Iteracja 37.
```

```text
Iteracja: 29 | Domena: LLM | Sprzęt: M1 Max MPS (src/, scripts/lr_bracket.py, scripts/run_iter29.sh)
Oś przełomu & Mechanizm: bez nowego mechanizmu — jak zysk przepisu „Muon + tablice n-gramów” (4 warstwy) zależy od
  budżetu treningu, gdy OBIE strony mają lr strojone przy każdym budżecie (3,3 M / 16,4 M / 41,0 M tokenów).
Kotwica problemu & Odrzucone ukryte założenie: że zysk zmierzony przy 16,4 M tokenów (0,304 bpb) jest stałą cechą
  przepisu; Iteracja 16 sugerowała zanik, ale przy niedostrojonym lr.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, fp96, 4 warstwy, 3 seedy, wszystkie optima lr
  wewnątrz siatek (baseline przy 5000 kroków po dołożeniu punktu 0,004) [VERIFIED, logs/t29_*_bracket.json;
  wiersz 2000 kroków z Iteracji 21 i 24]:
      budżet                 baseline AdamW (lr)                    Muon + tablice (lr AdamW)                 zysk
      400 kroków, 3,3 M      2,8045 / 2,8693 / 2,8442 → 2,8393 (0,032)   2,0194 / 2,0219 / 2,0363 → 2,0259 (0,128)   0,813
      2000 kroków, 16,4 M    2,1164 / 2,1268 / 2,1242 → 2,1225 (0,016)   1,8158 / 1,8190 / 1,8211 → 1,8186 (0,064)   0,304
      5000 kroków, 41,0 M    1,9646 / 1,9486 / 1,9354 → 1,9495 (0,008)   1,7352 / 1,7369 / 1,7435 → 1,7385 (0,064)   0,211
  Okna nowe przy 5000 kroków: 2,016–2,045 vs 1,818–1,826 (zysk 0,209).
  Zysk w bpb maleje z budżetem: ×0,37 przy 5× większym budżecie, potem ×0,69 przy 2,5× większym (między dwoma
  ostatnimi punktami zysk ~ tokeny^-0,40) [INFERRED z trzech punktów].
  Oszczędność tokenów do końcowego poziomu baseline'u pozostaje ~5×: przy 5000 kroków połączenie osiąga 1,9495
  w kroku ~950 (interpolacja krzywej, 5,2×) [INFERRED]; przy 2000 kroków test bezpośredni dał 5× (Iteracja 27).
  FLOPs treningu na token jak baseline (3,39e6). Ruch pamięci optymalizatora 705 MB na krok wobec 14 MB.
  Energia (model analityczny z ruchem bajtów, Iteracja 36) [INFERRED]: przy równych tokenach 5,5× WIĘCEJ niż baseline;
  do jakości baseline'u przy 41 M tokenów: 950 kroków × 17,2 µJ/token vs 5000 × 3,15 µJ/token → 1,04× (brak oszczędności)
  przy gęstym AdamW na tablicach; ~3,3× mniej przy aktualizacji tylko użytych wierszy (Iteracja 37 w toku).
  Pamięć pracy 4,0 GiB RSS + 3,4 GiB MPS; model 51 MB FP16. Czasy zanieczyszczone (3–4 zadania GPU naraz).
Artefakty Inżynieryjne & Testy (Full Dev): scripts/run_iter29.sh; domknięcie siatki baseline'u osobnym wywołaniem
  lr_bracket (logs/iter29b_run.log), zgodnie z prerejestracją.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie 6b937ce [VERIFIED]. Zysk malejący do ~1,5–1,9×
  obliczeń w dużej skali podaje literatura (arXiv 2610.20456, streszczenie) [REPORTED] — trend lokalny jest z tym zgodny.
Test Zabójczy (Killer Test) & Audyt Red-Team:
  T1 (5000 kroków: każdy seed połączenia lepszy od każdego seeda baseline'u): 1,7435 < 1,9354 → TAK.
  T2 (zysk przy 5000 kroków ≥ 0,15): 0,211 → TAK.
  Audyt: (1) trzy punkty w obrębie 1,1 dekady; ekstrapolacja tokeny^-0,40 dałaby ~0,15 bpb przy pełnej epoce (95 M)
  i ~0,06 przy 1 mld tokenów — to hipoteza, nie pomiar; (2) baseline przy 400 krokach jest głęboko niedouczony
  (2,84), więc zysk 0,81 mówi głównie o tym, jak wolno startuje zwykły Transformer; (3) lr Muona stałe (0,04);
  (4) jeden rozmiar modelu; (5) energia: patrz wyżej — oszczędność tokenów nie jest oszczędnością energii.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP / PROCEED)
  Zysk utrzymuje się przy 2,5× dłuższym treningu (0,211 bpb, pełna separacja seedów), ale maleje z budżetem;
  stała pozostaje oszczędność tokenów ~5×.
Następne pytanie: pełna epoka (95 M tokenów) na nieobciążonej maszynie — czy trend tokeny^-0,40 się utrzymuje?
```

```text
Iteracja: 31 | Domena: LLM | Sprzęt: M1 Max MPS (src/data/counts.py, src/models/lm.py, scripts/run_iter31.sh)
Oś przełomu & Mechanizm: obliczenia treningu — statystyki krótkich kontekstów ZLICZONE jednym przebiegiem po danych
  (3–5 s) zamiast uczonych gradientem; późna fuzja: logity = sieć + Σ_k w_k · log p_k(następny bajt | kontekst_k),
  wagi w zależne od liczności kontekstów (20 parametrów), w treningu leave-one-out.
Kotwica problemu & Odrzucone ukryte założenie: że tablice n-gramów trzeba uczyć; odrzucone w Iteracjach 3–4 zliczanie
  wraca jako składnik (prior logitów), zgodnie z warunkiem powrotu zapisanym w DEAD_ENDS.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, 2000 kroków (16,4 M tokenów treningu; zliczenia
  czytają całą część treningową, 95 M bajtów), AdamW, 3 seedy [VERIFIED, logs/k31_*_bracket.json]:
                                               val bpb (seedy 0/1/2)       średnia  okna nowe    siatka lr
      baseline fp96, 4 warstwy (Iteracja 21)   2,1164 / 2,1268 / 2,1242    2,1225   2,200–2,210  domknięta
      tablice UCZONE, 4 warstwy (Iteracja 21)  1,8954 / 1,8974 / 1,9249    1,9059                domknięta
      K4: zliczenia, 4 warstwy                 2,0465 / 2,0489 / 2,0497    2,0484   2,136–2,140  domknięta (0,002–0,016)
      K0: zliczenia, 0 warstw                  2,1777 / 2,1796 / 2,1818    2,1797   2,259–2,263  domknięta (0,008–0,128)
      KB: zliczenia + tablice uczone           1,9104 / 1,9100 / 1,9136    1,9113   1,998–2,002  NIEDOMKNIĘTA (0,016 najlepsze, 0,032 → 2,143)
  Krzywe (seed 0), val bpb w kroku:      0        250      500      1000     2000
      baseline                           8,23     3,17     2,65     2,33     2,12
      tablice uczone                     8,23     2,26     2,11     1,99     1,90
      K4 zliczenia                       2,56     2,15     2,11     2,08     2,05
      KB zliczenia + uczone              2,56     2,11     2,05     1,97     1,91
  Zero kroków gradientu: 2,55–2,57 bpb (sam model zliczeń z wagami startowymi). Po 250 krokach zliczenia prowadzą
  (2,15 vs 2,26), po 500 remis, potem tablice uczone odjeżdżają; dodanie zliczeń do tablic uczonych nic nie daje
  na końcu (1,911 vs 1,906), a podnosi niestabilność przy większym lr.
  Koszt: FLOPs treningu na token 3,401e6 (+0,3%); gęste tablice zliczeń 268 MB (float32, dane — bez stanu
  optymalizatora i bez ruchu bajtów optymalizatora); obcięcie do 8 największych zliczeń w wierszu (7,3 MB):
  2,405 dla K4 — strata 0,36 bpb, czyli prosty format oszczędny nie działa. Biegi 500–590 s (obciążona maszyna).
Artefakty Inżynieryjne & Testy (Full Dev): src/data/counts.py (build_counts, topk_counts), fuzja i leave-one-out
  w ByteLM.forward, 7 testów w tests/test_counts.py (brak wycieku walidacji, zgodność z przeliczeniem wprost,
  LOO, obojętność przy braku kontekstu); zamrożony ewaluator bez zmian.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie f7546b5 [VERIFIED]. Literatura podaje zysk ze zliczeń
  przy WCZESNEJ fuzji (wektor zliczeń rzutowany macierzą wyjściową na wejście; arXiv 2610.20456) [REPORTED, streszczenie].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  Z1 (każdy seed K4 ≤ 1,9249 i średnia ≤ 1,9059): 2,0484 → NIE; powyżej progu odrzucenia 2,0142.
  Audyt: (1) testowana była tylko późna fuzja z globalnym mieszaniem — sieć dostaje gotową prognozę na wyjściu,
  więc traci sygnał uczenia na łatwych wzorcach i nie może użyć zliczeń jako cech (hipoteza wyjaśniająca płaską
  krzywą po 500 krokach, niezmierzona wprost); (2) zliczenia czytają 5,8× więcej danych niż widzi trening, a mimo to
  przegrywają — to wzmacnia odrzucenie; (3) kolizje 2^16 wierszy przy rzędzie 6 obciążają obie metody jednakowo;
  (4) ramię KB ma optimum na krawędzi siatki (raportowane, bez werdyktu).
Werdykt: ODRZUCONE  (Decyzja pętli: DISCARD późnej fuzji zliczeń; zachować obserwację o szybkim starcie)
  Zliczenia jako prior logitów dają 0,074 bpb nad baseline'em wobec 0,217 dla tablic uczonych; wygrywają tylko
  w pierwszych ~250 krokach (2 M tokenów).
Następne pytanie: (otwarte, niski priorytet) wczesna fuzja zliczeń — warunek powrotu w DEAD_ENDS.
```

```text
Iteracja: 37 | Domena: LLM (kernel) | Sprzęt: M1 Max MPS (src/kernels/sparse_rows.py, src/learning/train_lm.py, scripts/run_iter37.sh)
Oś przełomu & Mechanizm: ruch pamięci treningu — LazyRowAdam: gradient liczony względem odczytanych wierszy tablic
  (gęsty gradient tablicy nie powstaje), sumowany po powtórzeniach, stosowany do wierszy unikalnych; własny zegar
  Adama na wiersz. Reszta przepisu bez zmian (4 warstwy, Muon lr 0,04, AdamW lr 0,064 dla osadzeń/głowicy/norm).
Kotwica problemu & Odrzucone ukryte założenie: że tablice trzeba aktualizować w całości (Iteracja 36: 705 MB na krok).
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, 2000 kroków, 3 seedy
  [VERIFIED, logs/e37_rows_bracket.json; odniesienie gęste: Iteracja 24]:
      mnożnik lr tablic (seed 0):  1 → 1,8304 | 2 → 1,8214 | 4 → 1,8280   (optimum wewnątrz siatki; lr tablic 0,128)
      aktualizacja wierszowa   1,8214 / 1,8271 / 1,8285 → 1,8257    okna nowe 1,903–1,911    tablice 4 bit: +0,002–0,004
      aktualizacja gęsta       1,8158 / 1,8190 / 1,8211 → 1,8186    (różnica +0,0071 bpb)
  Ruch pamięci optymalizatora tablic: 42,3 MB na krok (15 695 unikalnych wierszy z 262 148) wobec 705 MB — 16,7× mniej
  [VERIFIED jako zliczenie wierszy × 28 B na parametr].
  CZAS (maszyna obciążona 2–3 zadaniami, więc tylko orientacyjnie): trening 415–475 s wobec 175–180 s przy aktualizacji
  gęstej — ok. 2,5× WOLNIEJ. Mikrobenchmark samego kroku optymalizatora: 53–110 ms wobec 12 ms.
  PAMIĘĆ GPU: 8,0 GiB sterownika MPS wobec 3,4 GiB — więcej, nie mniej (bufory operacji indeksowanych).
  Energia z modelu analitycznego [INFERRED]: 4,09 µJ/token (arytmetyka 2,97 + pamięć 1,12) wobec 17,23 gęsto i 3,15
  baseline'u, czyli 1,30× baseline'u zamiast 5,48×. Przy założeniu, że wariant wierszowy też osiąga jakość baseline'u
  w 400 krokach (zmierzone tylko dla gęstego, Iteracja 27): 13,4 J wobec 51,5 J baseline'u (3,8× mniej).
Artefakty Inżynieryjne & Testy (Full Dev): LazyRowAdam + 4 testy (zgodność z gęstym Adamem dla wierszy używanych
  w każdym kroku; nietknięte wiersze nietknięte; gradient wierszowy = gęsty gradient tablicy; trening kończy blisko
  gęstego), opcje --table_opt rows i --table_lr_mult; 59 testów szybkich + 2 wolne przechodzą.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie 88ec068 [VERIFIED]. „Leniwy Adam” dla osadzeń rzadkich
  to znana technika (odpowiednik SparseAdam) [INFERRED, bez cytatu]; własny zegar na wiersz to wariant lokalny.
Test Zabójczy (Killer Test) & Audyt Red-Team:
  K1 (średnia ≤ 1,8286 i każdy seed ≤ 1,8311): 1,8257, najgorszy 1,8285 → TAK.
  K2 (ruch bajtów ≤ 141 MB na krok): 42,3 MB → TAK.
  Audyt — najważniejszy: kryteria dotyczyły jakości i zliczonych bajtów, a oba ZMIERZONE koszty poszły w złą stronę
  (czas ~2,5× dłuższy, pamięć GPU 2,4× większa). Model energii mówi „3,8× mniej”, zegar mówi „2,5× dłużej”; jeśli
  energia rzeczywista ≈ moc × czas, to na tym sprzęcie i w tej implementacji oszczędności energii NIE MA. Bez pomiaru
  dżuli (wymaga `sudo`) nie da się tego rozstrzygnąć — twierdzenie o energii pozostaje [INFERRED] i sporne.
  Poza tym: strata 0,007 bpb jest w progu, ale systematyczna (każdy seed gorszy od swojego odpowiednika gęstego);
  równoważność „400 kroków = jakość baseline'u” dla wariantu wierszowego nie była mierzona.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP jako dowód, że jakość nie wymaga gęstej aktualizacji; implementacja na MPS do wymiany)
  Aktualizacja tylko użytych wierszy zachowuje jakość (+0,007 bpb) przy 17× mniejszym ruchu bajtów; na M1/MPS jest
  jednak wolniejsza i bardziej pamięciożerna, więc zysk energetyczny istnieje tylko w modelu.
Następne pytanie: czy ta sama aktualizacja po stronie CPU w pamięci hosta jest szybsza od gęstej (czysty pomiar)?
```

```text
Iteracja: 32 | Domena: LLM | Sprzęt: M1 Max MPS (scripts/lr_bracket.py --fixed_trunk_lr, scripts/run_iter32.sh)
Oś przełomu & Mechanizm: bez nowego mechanizmu — uczciwa powtórka Iteracji 26: tablice n-gramów przy modelu szerszym
  (d = 240, 5,4× więcej FLOPs niż fp96), tym razem z lr pnia stałym na jego optimum (0,004) i lr tablic strojonym osobno.
Kotwica problemu & Odrzucone ukryte założenie: że jedno lr dla pnia i tablic jest „dostrojeniem” wariantu z tablicami.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, 2000 kroków (16,4 M tokenów), AdamW, 3 seedy
  [VERIFIED, logs/h32_fp240_ng16_bracket.json; baseline: logs/a26_fp240_bracket.json]:
      lr tablic (seed 0; pień 0,004):  0,004 → 1,8832 | 0,008 → 1,8634 | 0,016 → 1,8443 | 0,032 → 1,8291 |
                                       0,064 → 1,8242 | 0,128 → 1,8346      (optimum wewnątrz siatki)
      fp240 (lr 0,004)                 1,8969 / 1,9008 / 1,9078 → 1,9018
      fp240 + tablice (lr tablic 0,064) 1,8242 / 1,8266 / 1,8309 → 1,8272     okna nowe 1,907–1,914
      zysk 0,0746 bpb = 34% zysku przy d = 96 (0,2166); przy wspólnym lr (Iteracja 26) było 0,0170.
  Koszt: 1,843e7 FLOPs treningu na token w obu; model 5,8 MB → 131,7 MB (FP16); 4,1 GiB RSS + 5,5 GiB MPS.
  Ruch pamięci optymalizatora (zasada z Iteracji 36): tablice d = 240 to 62,9 M parametrów × 28 B = 1,76 GB na krok
  wobec 82 MB dla samego pnia; energia treningu na token z modelu: 52,1 µJ wobec 17,2 µJ bez tablic (3,0× więcej) [INFERRED].
  Dla porównania przy tym samym budżecie tokenów: fp96, 4 warstwy + tablice + Muon daje 1,8186 przy 5,4× mniejszych FLOPs.
Artefakty Inżynieryjne & Testy (Full Dev): opcja --fixed_trunk_lr w scripts/lr_bracket.py.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie 2dce501 [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H32a (każdy seed z tablicami lepszy od każdego seeda fp240): 1,8309 < 1,8969 → TAK.
  H32b (zysk ≥ 0,10): 0,0746 → NIE (ale powyżej progu odrzucenia 0,05).
  Audyt: (1) powtórka zaprojektowana po obejrzeniu wyniku Iteracji 26 — kryteria i punkt odniesienia zostały bez zmian,
  zmieniono tylko rozdzielenie lr; (2) rozdzielenie lr zwiększyło zysk 4,4× (0,017 → 0,075), co potwierdza diagnozę
  wady testu 26; (3) zysk maleje z szerokością modelu (0,217 przy d = 96 → 0,075 przy d = 240) przy stałym budżecie
  tokenów — zgodnie z obrazem „tablice zastępują pojemność na krótkie konteksty”; (4) pień z AdamW, nie z Muonem.
Werdykt: NIEROZSTRZYGNIĘTE  (Decyzja pętli: KEEP z mniejszym zyskiem; zasada rozdzielonego lr obowiązuje)
  Przy d = 240 tablice dają 0,075 bpb z pełną separacją seedów — efekt istnieje, ale jest 3× mniejszy niż przy d = 96.
Następne pytanie: czy przy d = 240 Muon + tablice daje więcej (Muon sam rozdziela lr bloków)? Niski priorytet —
  literatura podaje już zysk tablic w dużej skali.
```

```text
Iteracja: 41 | Domena: LLM | Sprzęt: M1 Max MPS (scripts/lr_bracket.py, scripts/run_iter41.sh)
Oś przełomu & Mechanizm: łączne obliczenia treningu do jakości baseline'u — oba cięcia naraz: krótki trening
  (400 kroków, harmonogram na 400) × płytki model (1 warstwa) z tablicami n-gramów i Muonem; pomiar bezpośredni
  zamiast iloczynu z interpolacji (Iteracje 27, 28, 30, 35).
Kotwica problemu & Odrzucone ukryte założenie: że oszczędności w tokenach i w FLOPs na token nie mnożą się
  (że płytki model potrzebuje więcej kroków).
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, 3 seedy, lr AdamW 0,128 w każdym ramieniu
  (optimum wewnątrz siatki 0,064–0,256) [VERIFIED, logs/p41_*_bracket.json; baseline: Iteracja 21]:
                                      kroki  łączne FLOPs treningu   val bpb (seedy 0/1/2)       średnia  okna nowe
      baseline fp96, 4 warstwy        2000   5,557e13 (1×)           2,1164 / 2,1268 / 2,1242    2,1225   2,200–2,210
      P96: 1 warstwa d = 96           400    3,144e12 (17,7× mniej)  2,0429 / 2,0438 / 2,0651    2,0506   2,124–2,147
      P64: 1 warstwa d = 64           400    1,613e12 (34,4× mniej)  2,0607 / 2,0606 / 2,0784    2,0666   2,141–2,160
      P32: 1 warstwa d = 32           400    5,650e11 (98,4× mniej)  2,1029 / 2,1050 / 2,1222    2,1100   2,180–2,200
  Tablice 4-bitowe: +0,001 do +0,002 bpb; model 13,5 / 9,1 / 4,8 MB wobec 1,0 MB baseline'u.
  Ruch pamięci optymalizatora na krok (gęsty AdamW): 709 / 472 / 236 MB wobec 14 MB baseline'u.
  Energia treningu do tej jakości z modelu z ruchem bajtów [INFERRED]: baseline 51,5 J;
      gęsta aktualizacja tablic:  P96 48,9 J (1,05× mniej) | P64 32,1 J (1,6×) | P32 15,8 J (3,3×);
      aktualizacja wierszowa (górne ograniczenie ruchu; jakość w tych ramionach NIEZMIERZONA): 8,8 / 5,4 / 2,4 J.
  Pamięć pracy ~4,0 GiB RSS + 3,4 GiB MPS. Czasy zanieczyszczone — czysty pomiar w Iteracji 42.
Artefakty Inżynieryjne & Testy (Full Dev): scripts/run_iter41.sh; bez zmian w src/.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie 5ba5964 [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  C41 (ramię o ≥ 15× mniejszych łącznych FLOPs: wszystkie seedy ≤ 2,1268 i średnia ≤ 2,1225): P96, P64 i P32 → TAK.
  Audyt: (1) P32 przechodzi na styk (najgorszy seed 2,1222 wobec progu 2,1268) — „98×” jest wartością graniczną,
  nie zapasem; (2) mnożnik dotyczy FLOPs, nie energii: z ruchem bajtów jest to 1,05–3,3× (gęsto), a wariant wierszowy
  w tych ramionach nie był trenowany; (3) baseline po 2000 krokach jest niedouczony (Iteracja 30), a poziom ~2,1 bpb
  to jakość modelu n-gramowego z jedną warstwą uwagi — mnożniki maleją z budżetem (Iteracje 29, 39); (4) pamięć
  modelu 5–13× większa; (5) lr Muona niestrojone dla tych ramion.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP / PROCEED)
  Jakość dostrojonego 4-warstwowego baseline'u po 16,4 M tokenów jest osiągalna przy 18–98× mniejszych łącznych FLOPs
  treningu (zmierzone wprost); w modelu energii z ruchem bajtów odpowiada to 1,05–3,3× przy obecnej aktualizacji tablic.
Następne pytanie: czy optymalizator wierszowy zachowuje jakość w ramieniu P32 (wtedy model energii daje ~21×)?
  I czysty czas ścienny tych ramion (Iteracja 42).
```

```text
Iteracja: 39 | Domena: LLM | Sprzęt: M1 Max MPS (scripts/lr_bracket.py, scripts/run_iter39.sh)
Oś przełomu & Mechanizm: bez nowego mechanizmu — ramiona z granicy FLOPs (Iteracja 30) przy 2,5× dłuższym treningu:
  czy model o ~20× mniejszych FLOPs na token nadal dorównuje dostrojonemu baseline'owi przy 41 M tokenów?
Kotwica problemu & Odrzucone ukryte założenie: że granica zmierzona przy 16,4 M tokenów jest stała w budżecie.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, 5000 kroków, tablice 4×2^16, 3 seedy, optima lr
  wewnątrz siatek [VERIFIED, logs/s39_*_bracket.json; B5000 z Iteracji 29]:
                                   FLOPs tren./token   val bpb (seedy 0/1/2)       średnia  okna nowe    przewaga nad baseline'em
      B5000: baseline, 4 warstwy   3,391e6 (1×)        1,9646 / 1,9486 / 1,9354    1,9495   2,016–2,045  —
      S32: 1 warstwa d = 32        1,724e5 (19,7×)     1,9008 / 1,8996 / 1,9034    1,9013   1,984–1,987  +0,048 (przy 2000 kroków: +0,173)
      Z: 0 warstw d = 96           1,486e5 (22,8×)     2,0445 / 2,0452 / 2,0516    2,0471   2,117–2,124  −0,098 (przy 2000 kroków: +0,042)
  Tablice 4-bitowe: +0,004 do +0,006 bpb.
  Energia treningu na token z modelu z ruchem bajtów [INFERRED]: S32 gęsto 4,82 µJ (1,53× baseline'u), wierszowo
  0,75 µJ (0,24×); Z gęsto 14,14 µJ (4,5×), wierszowo 1,91 µJ (0,61×). Ruch pamięci optymalizatora 236 / 705 MB na krok.
  Czasy zanieczyszczone; pamięć pracy ~4 GiB RSS + 3,4 GiB MPS.
Artefakty Inżynieryjne & Testy (Full Dev): scripts/run_iter39.sh; bez zmian w src/.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie e8184a2 [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  G39 (S32: wszystkie seedy ≤ 1,9646 i średnia ≤ 1,9495): 1,9013, najgorszy 1,9034 → TAK.
  Audyt: (1) przewaga S32 topnieje szybko: z 0,173 do 0,048 bpb przy 2,5× większym budżecie; jeśli tempo się utrzyma,
  baseline wyprzedzi S32 jeszcze przed końcem jednej epoki [INFERRED z dwóch punktów] — rozstrzygnie to Iteracja 40
  tylko pośrednio (tam ramię ma d = 96); (2) model bez warstw uwagi JUŻ przegrywa z baseline'em przy 41 M tokenów
  (2,047 vs 1,950), choć wygrywał przy 16 M — granica „ile pnia można usunąć” przesuwa się z budżetem zgodnie
  z zastrzeżeniem z Iteracji 30; (3) energia: przy gęstej aktualizacji tablic S32 nie oszczędza energii treningu.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP z zastrzeżeniem o trendzie)
  Przy 41 M tokenów model z jedną wąską warstwą (19,7× mniej FLOPs na token) wciąż jest lepszy od dostrojonego
  baseline'u, ale już tylko o 0,048 bpb; model bez warstw uwagi przegrywa.
Następne pytanie: przy jakim budżecie baseline wyprzedza S32 — i czy szersza pojedyncza warstwa (d = 96) trzyma się
  po pełnej epoce (Iteracja 40)?
```

```text
Iteracja: 38 | Domena: Robotyka (wyłącznie symulacja, ramię 2-członowe) | Sprzęt: M1 Max CPU (scripts/arm_sysid.py --policy 1 --ks 5,2)
Oś przełomu & Mechanizm: dane — dolna granica liczby prawdziwych epizodów dla polityki uczonej w symulatorze
  zidentyfikowanym najmniejszymi kwadratami (mechanizm z Iteracji 34 bez zmian), świeże seedy 50–54.
Kotwica problemu & Odrzucone ukryte założenie: że 10 epizodów z Iteracji 34 to minimum; identyfikacja 8 parametrów
  potrzebuje danych rzędu sekund, nie minut.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): 30 zadań testowych, 5 seedów na komórkę
  [VERIFIED, logs/iter38_identpolicy_nominal.json, logs/iter38_identpolicy_servo.json; wiersz 10 epizodów z Iteracji 34]:
      prawdziwe epizody (czas pracy obiektu)   OBIEKT NOMINALNY               OBIEKT Z NIEIDEALNOŚCIAMI SERWA
      2  (6 s)                                 0,1030 (0,1024–0,1039)         0,1112 (0,1095–0,1124)
      5  (15 s)                                0,1022 (0,1020–0,1027)         0,1098 (0,1093–0,1102)
      10 (30 s), seedy 40–44                   0,1019 (0,1017–0,1021)         0,1090 (0,1086–0,1096)
      polityka z sieci-modelu świata, 50 (150 s)  ~0,1020 (0,1017–0,1025)     0,1123 (0,1112–0,1137)
  Błąd końcowy: nominalny 0,002–0,003 rad; serwo 0,005–0,007 (k = 5) i 0,006–0,009 (k = 2).
  Zidentyfikowane opóźnienie: 5 (nominalny) i 6 (serwo) we wszystkich 20 biegach.
  Koszt: uczenie polityki 460–970 s CPU na seed (dwa procesy równolegle); identyfikacja ~15 ms. Obliczenia jak
  w Iteracji 34 — nie mniejsze niż w ścieżce z siecią-modelem; oszczędność dotyczy prawdziwych epizodów.
Artefakty Inżynieryjne & Testy (Full Dev): scripts/arm_sysid.py — tryb --policy dla każdego k z --ks; próba końcówki
  skryptu przed długim biegiem (lekcja z Iteracji 34).
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie 6884eec [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  Q1 (nominalny, k = 5: ≤ 0,1040): 0,1022 → TAK.   Q2 (serwo, k = 5: ≤ 0,1145): 0,1098 → TAK.
  Raportowane k = 2: oba progi też spełnione (0,1030; 0,1112), rozrzut większy (serwo do 0,1124).
  Audyt: (1) jakość pogarsza się monotonicznie, ale mało: 10 → 5 → 2 epizody to +0,3% i +1,1% (nominalny) oraz
  +0,7% i +2,0% (serwo); (2) obiekt nominalny leży w założonej klasie modeli, serwo różni się tarciem, strefą martwą
  i czujnikami — struktura bryłowa ta sama; wynik NIE mówi nic o obiekcie o nieznanej strukturze; (3) eksploracja
  to PD z szumem akcji na losowych zadaniach — 2 epizody pokrywają przestrzeń stanów słabo, a mimo to wystarczają,
  bo model ma 8 parametrów; (4) tylko 2 stawy, tylko symulacja.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP; oś robotyki 2-stawowej domknięta)
  Polityka o jakości tej z 50 epizodów powstaje z 5 prawdziwych epizodów (10× mniej), a w tej symulacji nawet z 2,
  jeśli model obiektu pochodzi z identyfikacji strukturalnej; na obiekcie źle wyspecyfikowanym jest przy tym lepsza.
Następne pytanie: 6 stawów (regresor z kinematyki) albo obiekt o strukturze innej niż założona — bez tego wynik
  pozostaje „działa, gdy znamy postać równań”.
```

```text
Iteracja: 42 | Domena: LLM (pomiar czasu) | Sprzęt: M1 Max MPS, maszyna NIEOBCIĄŻONA (scripts/run_timing.sh → logs/timing_clean.json)
Oś przełomu & Mechanizm: bez mechanizmu — pierwszy czysty pomiar czasu kroku treningu (1000 kroków na wariant, czas
  kroku = (t(1000) − t(250)) / 750 z synchronizacją MPS, bez ewaluacji i wczytywania).
Kotwica problemu & Odrzucone ukryte założenie: że czasy z biegów równoległych nadają się do twierdzeń o szybkości.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość) [VERIFIED, jeden przebieg na wariant]:
      wariant (enwik8, wsad 64 × 128)             ms/krok   tokeny/s   względem baseline'u   FLOPs/token względem baseline'u   RSS + MPS [GiB]
      baseline fp96, 4 warstwy, AdamW              50,7     161,7 tys.   1,00×               1,00×                             0,5 + 1,4
      tablice (gęsty AdamW)                        65,5     125,1 tys.   1,29× wolniej       1,00×                             4,0 + 3,4
      Muon                                         66,5     123,1 tys.   1,31× wolniej       1,00×                             0,5 + 1,4
      Muon + tablice (gęsto)                       77,7     105,4 tys.   1,53× wolniej       1,00×                             4,0 + 3,4
      Muon + tablice (optymalizator wierszowy)    104,5      78,4 tys.   2,06× wolniej       1,00×                             4,6 + 7,3
      1 warstwa d = 96, Muon + tablice             31,3     261,4 tys.   1,62× szybciej      3,53× mniej                       4,0 + 3,4
      1 warstwa d = 32, Muon + tablice             20,0     409,6 tys.   2,53× szybciej      19,7× mniej                       4,0 + 3,4
      0 warstw d = 96, tablice                     17,1     480,0 tys.   2,97× szybciej      22,8× mniej                       4,0 + 3,1
      baseline fp240, 4 warstwy                   113,2      72,4 tys.   2,23× wolniej       5,43× więcej                      0,5 + 2,4
  Zegar i FLOPs rozjeżdżają się mocno: 19,7× mniej FLOPs to 2,5× krótszy krok; stały narzut kroku z tablicami
  to ~15–17 ms (odczyt i aktualizacja tablic, głowica, strata), niezależnie od pnia.
Artefakty Inżynieryjne & Testy (Full Dev): scripts/run_timing.sh (sam czeka, aż nie działa żaden inny bieg).
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie 3e2c947 [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  W1 (wierszowo ≥ 1,2 × gęsto): 104,5 / 77,7 = 1,345 → TAK (hipoteza „kernel na MPS spowalnia” potwierdzona).
  Korekty wcześniejszych zdań o czasie: „krok z tablicami ~1,4–1,5× dłuższy” → czysto 1,29× (same tablice) i 1,53×
  (z Muonem); „optymalizator wierszowy ~2,5× wolniejszy” (Iteracja 37, maszyna obciążona) → czysto 1,35×;
  pamięć MPS wariantu wierszowego 7,3 GiB (nie 8,0).
  Audyt: jeden przebieg na wariant, rozdzielczość t_train 0,1 s (≤ 1% przy 750 krokach); RSS 4 GiB w wariantach
  z tablicami to głównie indeksy n-gramów całego korpusu trzymane na urządzeniu, nie model.
Werdykt: POTWIERDZONE  (Decyzja pętli: optymalizator wierszowy na MPS nie nadaje się jako przyspieszenie; gęsta aktualizacja zostaje domyślna)
Następne pytanie: szybkość wnioskowania i czas do progu jakości (Iteracje 43, 44).
```

```text
Iteracja: 43 | Domena: LLM (szybkość × dokładność) | Sprzęt: M1 Max MPS i CPU, maszyna NIEOBCIĄŻONA
  (scripts/bench_infer.py → logs/infer_speed.json; czasy kroku z Iteracji 42)
Oś przełomu & Mechanizm: cel v3 (polecenie użytkownika: szybkość i dokładność jako atuty) — czy model z jedną warstwą,
  tablicami n-gramów i Muonem jest JEDNOCZEŚNIE dokładniejszy i szybszy (zegar) od dostrojonego baseline'u.
Kotwica problemu & Odrzucone ukryte założenie: że mniej FLOPs oznacza szybciej; mierzę zegarem trening i wnioskowanie.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość) [VERIFIED: szybkość z tej iteracji i z 42; bpb po 2000
  krokach z Iteracji 21, 24, 26, 28, 30; wagi w pomiarze wnioskowania losowe, mediana z 5 bloków]:
                                        val bpb   trening    wnioskowanie wsadowe [tok/s]   generacja wsad 1 [ms/token]   model
      wariant                           2000 kr.  ms/krok    MPS          CPU               MPS       CPU                 (tablice 4 bit)
      baseline 4 warstwy d = 96         2,1225    50,7       707 tys.     263 tys.          2,38      2,44                1,0 MB
      4 warstwy d = 96 + tablice + Muon 1,8186    77,7       685 tys.     274 tys.          2,71      2,60                13,7 MB
      1 warstwa d = 96 + tablice + Muon 1,8580    31,3       2,14 mln     789 tys.          1,06      0,54                13,5 MB
      1 warstwa d = 64 + tablice + Muon 1,8834    —          2,96 mln     875 tys.          1,05      0,52                9,1 MB
      1 warstwa d = 32 + tablice + Muon 1,9498    20,0       3,06 mln     1,32 mln          1,02      0,41                4,8 MB
      0 warstw d = 96 + tablice         2,0804    17,1       7,58 mln     2,04 mln          0,52      0,20                13,2 MB
      baseline 4 warstwy d = 240        1,9018    113,2      336 tys.     110 tys.          3,33      4,98                5,8 MB
  Kandydat (1 warstwa d = 96) wobec baseline'u: dokładniejszy o 0,26 bpb; trening 1,62× szybszy na krok; wnioskowanie
  wsadowe 3,0× szybsze (MPS i CPU); generacja token po tokenie 2,2× (MPS) i 4,5× (CPU) szybsza.
  Wobec 5× większego baseline'u (d = 240): dokładniejszy o 0,04 bpb, trening 3,6× szybszy, generacja na CPU 9,2× szybsza.
  Zdominowane w (czas kroku, ms/token na CPU, bpb): oba baseline'y. Niezdominowane: wszystkie cztery warianty z tablicami
  mierzone w treningu (4 warstwy — najdokładniejszy; 0 warstw — najszybszy).
  Koszt: model 5–14× większy (4,8–13,7 MB wobec 1,0 MB); trening wymaga 4,0 GiB RSS + 3,4 GiB MPS wobec 0,5 + 1,4.
Artefakty Inżynieryjne & Testy (Full Dev): scripts/bench_infer.py.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie b5fb32e, przed obejrzeniem czasów z Iteracji 42 [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  V1 (czas kroku treningu ≤ baseline): 31,3 ≤ 50,7 ms → TAK.
  V2 (tokeny/s wsadowo na MPS ≥ baseline): 2,14 mln ≥ 707 tys. → TAK.
  V3 (ms/token generacji na CPU ≤ baseline): 0,54 ≤ 2,44 → TAK.
  Audyt: (1) dokładność mierzona po 16,4 M tokenów (i 41 M: 1,778 vs 1,950, Iteracja 35) — przewaga maleje z budżetem,
  pełna epoka w Iteracji 40; (2) pomiar wnioskowania na losowych indeksach tablic (najgorszy przypadek dla pamięci
  podręcznej) i losowych wagach; (3) generacja przelicza całe okno 128 dla każdego tokenu — cecha obecnego kodu,
  ta sama dla wszystkich; przy pamięci podręcznej kluczy przewaga płytkiego modelu w generacji byłaby inna;
  (4) mała skala: baseline ma 0,5 M parametrów; (5) pamięć jest kosztem, nie atutem.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP — przepis „1 warstwa + tablice + Muon” jako główny kandydat)
  W tej skali model z jedną warstwą i tablicami jest jednocześnie dokładniejszy i szybszy od baseline'u w treningu
  i wnioskowaniu — zmierzone zegarem; płaci za to pamięcią.
Następne pytanie: czas całego treningu do progu jakości (Iteracja 44) i trwałość przewagi dokładności (Iteracja 40).
```

```text
Iteracja: 44 | Domena: LLM (bieg na czas) | Sprzęt: M1 Max MPS, maszyna NIEOBCIĄŻONA (scripts/run_iter44.sh → logs/sr44_*.json)
Oś przełomu & Mechanizm: zmierzony zegarem czas treningu do jakości dostrojonego baseline'u — ramiona z Iteracji 41
  (1 warstwa + tablice + Muon, 400 kroków) i baseline (2000 kroków), biegi sekwencyjne.
Kotwica problemu & Odrzucone ukryte założenie: że mnożniki FLOPs (18–98×) albo czasy z obciążonej maszyny mówią,
  ile naprawdę trwa trening.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość) [VERIFIED]:
                                       val bpb (seedy 0/1/2)        czas treningu   × szybciej   czas całkowity*   × szybciej   × mniej FLOPs
      baseline, 2000 kroków (seed 0)   2,1138 (Iter. 21: 2,1225)    103,9 s         1,0          114,6 s           1,0          1,0
      4 warstwy + tablice + Muon, 400  2,0194 / 2,0219 / 2,0363     30,2 s          3,4          43,8 s            2,6          5,0
      1 warstwa d = 96, 400            2,0429 / 2,0438 / 2,0651     12,4 s          8,4          22,3 s            5,1          17,7
      1 warstwa d = 64, 400            2,0607 / 2,0606 / 2,0784      9,9 s          10,5         19,0 s            6,0          34,4
      1 warstwa d = 32, 400            2,1029 / 2,1050 / 2,1222      8,2 s          12,7         17,1 s            6,7          98,4
      * czas całkowity procesu: wczytanie korpusu, budowa indeksów n-gramów dla 100 MB, trening, 5 ewaluacji.
  Wyniki bpb odtwarzają Iteracje 41 i 27 co do czwartej cyfry. Rozrzut czasu między seedami ≤ 0,1 s.
  Mnożnik zegarowy jest 2–8× mniejszy niż mnożnik FLOPs (98× mniej FLOPs = 12,7× krótszy trening).
  Energia: pomiaru mocy nie ma. Model analityczny z ruchem bajtów daje 1,05–3,3× (Iteracja 41); czas daje 8–13×.
  Obie liczby są [INFERRED] co do energii; zmierzony jest tylko czas.
  Pamięć pracy 4,0 GiB RSS + 3,4 GiB MPS wobec 0,5 + 1,4 baseline'u.
Artefakty Inżynieryjne & Testy (Full Dev): scripts/run_iter44.sh.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie 399a0e1 [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  S1 (d = 96: czas treningu ≤ 1/5 baseline'u, wszystkie seedy ≤ 2,1268, średnia ≤ 2,1225): 12,4 s ≤ 20,8 s;
  2,0506, najgorszy seed 2,0651 → TAK.
  Audyt: (1) jeden seed baseline'u dla czasu (jakość 2,1138 mieści się w rozrzucie Iteracji 21); (2) próg jakości
  to niedouczony baseline — przy wyższym progu (1,95 po 41 M tokenów) przewaga będzie mniejsza (Iteracje 29, 39);
  (3) czas całkowity zawiera stały koszt ~9 s wczytania i indeksowania, który przy tak krótkich treningach waży
  połowę; (4) d = 32 przechodzi próg jakości na styk (2,1222).
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP)
  Trening do jakości baseline'u trwa 12,4 s zamiast 103,9 s (8,4× krócej, zmierzone), a wynik jest przy tym
  dokładniejszy o 0,07 bpb; licząc cały proces: 22 s zamiast 115 s (5,1×).
Następne pytanie: ten sam bieg na czas do wyższego progu (1,9495, baseline po 41 M tokenów) — po Iteracji 40.
```

```text
Iteracja: 45 | Domena: LLM (szybkość × dokładność) | Sprzęt: M1 Max MPS (scripts/lr_bracket.py, scripts/run_iter45.sh)
Oś przełomu & Mechanizm: budżetem jest CZAS treningu, nie kroki — każdy wariant dostaje tyle kroków, ile mieści się
  w 103,9 s czystego czasu (czas 2000 kroków baseline'u); szybszy krok zamienia się w więcej kroków, czyli w dokładność.
Kotwica problemu & Odrzucone ukryte założenie: że przy równym czasie głębszy model z tablicami (najdokładniejszy przy
  równych krokach) pozostaje najdokładniejszy.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, tablice 4×2^16, Muon lr 0,04, lr AdamW strojone
  (wszystkie cztery siatki domknięte, dwie po dołożeniu niższego punktu), 3 seedy [VERIFIED, logs/q45_*_bracket.json]:
                                    kroki   tokeny    łączne FLOPs   val bpb (seedy 0/1/2)       średnia  okna nowe
      baseline, 4 warstwy (Iter. 21) 2000   16,4 M    5,56e13        2,1164 / 2,1268 / 2,1242    2,1225   2,200–2,210
      4 warstwy d = 96               1330   10,9 M    3,70e13        1,8583 / 1,8634 / 1,8646    1,8621   1,941–1,947
      1 warstwa d = 96               3300   27,0 M    2,59e13        1,8118 / 1,8080 / 1,8180    1,8126   1,891–1,902
      1 warstwa d = 64               4150   34,0 M    1,67e13        1,8289 / 1,8261 / 1,8359    1,8303   1,911–1,921
      1 warstwa d = 32               5050   41,4 M    7,13e12        1,9005 / 1,9016 / 1,9020    1,9014   1,984–1,986
  Przy równym czasie: 1 warstwa d = 96 jest lepsza od baseline'u o 0,310 bpb i od 4 warstw z tablicami o 0,050 bpb.
  Tablice 4-bitowe: +0,001 do +0,005 bpb. Szybkość wnioskowania tych wariantów: Iteracja 43 (1 warstwa d = 96:
  3,0× szybciej wsadowo i 4,5× w generacji na CPU niż baseline).
  Dane nie są równe: w tym samym czasie płytki model zużywa 1,65× więcej tokenów niż baseline (27,0 M vs 16,4 M).
  Ruch pamięci optymalizatora 709 MB na krok; energia z modelu z ruchem bajtów [INFERRED]: 3300 kroków × 14,9 µJ/token
  = 403 J wobec 51,5 J baseline'u (7,8× więcej) — model analityczny i zegar wskazują tu w przeciwne strony.
Artefakty Inżynieryjne & Testy (Full Dev): scripts/run_iter45.sh; domknięcia siatek osobnymi wywołaniami lr_bracket.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie 32fa382 [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  A1 (najlepsze ramię 1-warstwowe: każdy seed lepszy od każdego seeda 4 warstw): 1,8180 < 1,8583 → TAK.
  A2 (przewaga nad baseline'em ≥ 0,25 bpb): 0,310 → TAK.
  Audyt: (1) równość czasu wynika z iloczynu czystego czasu kroku i liczby kroków; biegi szły równolegle z Iteracją 40,
  więc czas całego treningu najlepszego ramienia wymagał weryfikacji na nieobciążonej maszynie — ZROBIONE w Iteracji 50:
  100,5 s i bpb 1,8118 (odtworzone); (2) więcej
  tokenów w tym samym czasie to cecha szybkiego modelu, ale przy ograniczonych danych przewaga będzie mniejsza;
  (3) budżet 104 s to krótki trening — przy dłuższym głębszy model może odzyskać przewagę (Iteracja 40 w toku);
  (4) energia według modelu analitycznego rośnie — sprzeczność z zegarem nierozstrzygalna bez pomiaru mocy.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP — główny przepis pod cel v3)
  W tym samym czasie treningu (104 s) model z jedną warstwą, tablicami i Muonem jest o 0,31 bpb dokładniejszy od
  baseline'u i o 0,05 od wersji 4-warstwowej; szybkość została zamieniona na dokładność.
Następne pytanie: weryfikacja czasu na nieobciążonej maszynie; to samo przy 5× dłuższym budżecie czasu.
```

```text
Iteracja: 46 | Domena: Robotyka (wyłącznie symulacja, ramię 2-członowe) | Sprzęt: M1 Max CPU (scripts/run_iter46.sh)
Oś przełomu & Mechanizm: szybkość — czas do gotowego regulatora = czas pracy obiektu (5 epizodów = 15 s) + czas liczenia;
  jakość w funkcji liczby kroków uczenia polityki w zidentyfikowanym symulatorze (300 / 1000 / 3000) oraz ścieżka
  bez sieci (identyfikacja LS + PD strojony siatką w zidentyfikowanym modelu + kompensacja).
Kotwica problemu & Odrzucone ukryte założenie: że 3000 kroków uczenia polityki (8–16 min) jest potrzebne.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): seedy 60–62, 30 zadań testowych
  [VERIFIED, logs/iter46_*.json; ostatni wiersz z Iteracji 2b i 9]:
      droga do regulatora                       czas liczenia      OBIEKT NOMINALNY (J; błąd końcowy)   SERWO (J; błąd końcowy)
      identyfikacja + PD + kompensacja          0,015 s + 3,5 s    0,1072; 0,0003                       0,1200; 0,013
      polityka, 300 kroków                      54–68 s            0,1102; 0,007–0,010                  0,1176; 0,011–0,016
      polityka, 1000 kroków                     187–246 s          0,1038; 0,003–0,004                  0,1109; 0,007–0,008
      polityka, 3000 kroków                     553–632 s          0,1021; 0,002                        0,1088; 0,005
      sieć-model świata + polityka, 50 epizodów 258–391 s (+150 s pracy obiektu)  ~0,1020                0,1123
  1000 wobec 3000 kroków: +1,7% (nominalny) i +1,9% (serwo). 300 kroków: na obiekcie nominalnym gorzej niż PD
  z tej samej identyfikacji (0,1102 vs 0,1072), na serwie lepiej (0,1176 vs 0,1200).
  Czas całkowity do regulatora (obiekt + liczenie): PD ~19 s; polityka 1000 kroków ~3,5–4,5 min; polityka 3000 kroków
  ~9,5–11 min; ścieżka z siecią-modelem ~7–9 min.
Artefakty Inżynieryjne & Testy (Full Dev): pomiar czasu strojenia siatką w scripts/arm_sysid.py; scripts/run_iter46.sh.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie 32fa382 [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  R46 (1000 kroków nie gorzej niż o 1% od 3000 na obu obiektach): +1,7% i +1,9% → NIE; poniżej progu odrzucenia 3%.
  Audyt: (1) czasy na CPU przy działających w tle zadaniach GPU — orientacyjne; (2) uczenie polityki ma stałe lr
  i brak harmonogramu — krótszy bieg nie jest „dostrojonym krótkim biegiem”, więc 1000 kroków może być niedoszacowane;
  (3) 3 seedy; (4) tylko 2 stawy, tylko symulacja.
Werdykt: NIEROZSTRZYGNIĘTE  (Decyzja pętli: KEEP jako tabela kompromisu szybkość–dokładność)
  Nie ma darmowego skrótu: 3× krótsze liczenie kosztuje ~2% jakości. Najszybsza droga (19 s) daje regulator o 5%
  (nominalny) i 10% (serwo) gorszy od najlepszej polityki; na serwie polityka po 1000 kroków (~4 min łącznie) jest już
  lepsza niż polityka z sieci-modelu świata po 50 epizodach.
Następne pytanie: harmonogram lr (rozgrzewka + kosinus) dla uczenia polityki — czy 1000 kroków z harmonogramem
  dorównuje 3000 bez niego? (niski koszt, CPU)
```

```text
Iteracja: 47 | Domena: Robotyka (wyłącznie symulacja MuJoCo, SO-ARM100, 6 stawów, sterowanie momentem) | Sprzęt: M1 Max CPU
  (src/learning/sysid6.py, scripts/arm6_sysid.py)
Oś przełomu & Mechanizm: dane i szybkość przy 6 stawach — zamiast sieci-modelu świata (50 epizodów) identyfikacja
  strukturalna: znana kinematyka i kształt brył (CAD), 24 nieznane parametry (skale mas 6 członów; bezwładność wirnika,
  tłumienie i tarcie suche 6 stawów) z jednego układu najmniejszych kwadratów + opóźnienie z reszty; kolumny mas
  z dynamiki odwrotnej MuJoCo; okna przy ogranicznikach stawów pominięte; PD strojony siatką w zidentyfikowanym modelu
  + kompensacja grawitacji z tego modelu.
Kotwica problemu & Odrzucone ukryte założenie: że wynik Iteracji 33–38 jest własnością zabawkowego ramienia 2-stawowego.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): 30 zadań testowych, seedy 70–74
  [VERIFIED, logs/iter47_sysid6_A.json, logs/iter47_sysid6_B.json; wiersze „sieć” z Iteracji 25]:
                                                       OBIEKT A (nominalny)        OBIEKT B (końcówka × 2,5 masy, środek masy +3 cm)
      identyfikacja, 5 epizodów → PD + kompensacja     0,1067 (5 × 0,1067)         0,1135 (0,1117–0,1149)
      identyfikacja, 10 epizodów                       0,1067 (5 × 0,1067)         0,1137 (0,1129–0,1150)
      PD + prawdziwa grawitacja, siatka NA OBIEKCIE    0,1067                      0,1092
      PD bez kompensacji, siatka na obiekcie           0,1155                      0,1246
      polityka z sieci-modelu świata, 50 epizodów      0,1137                      (nie liczone)
      PD + kompensacja z nauczonej sieci, 50 epizodów  0,1132                      (nie liczone)
  Obiekt A: zidentyfikowane opóźnienie 5 (prawdziwe 5), wirniki 0,100–0,101 (prawdziwe 0,1), tarcie 0,095–0,107 (0,1);
  błąd kompensacji 0,0001–0,0006 znormalizowanego momentu (sieć: 0,022–0,028). Skale mas pojedynczych członów są słabo
  określone (0,4–1,5 przy prawdziwej 1,0), ale ich kombinacja dająca moment grawitacji — bardzo dokładnie.
  Obiekt B: błąd kompensacji 0,021–0,028; skale mas wychodzą niefizyczne (ujemne, obcinane przy budowie modelu).
  Koszt: identyfikacja 0,06–0,14 s; strojenie siatką w zidentyfikowanym modelu 2,4–3,8 s; cały bieg 39 s na obiekt.
  Czas do regulatora: 15 s pracy obiektu (5 epizodów) + ~3 s liczenia, wobec 150 s + ~600 s w ścieżce z siecią.
  Koszt na krok sterowania: PD + stały wektor (~18 działań) wobec 29 440 MAC polityki.
Artefakty Inżynieryjne & Testy (Full Dev): src/learning/sysid6.py (cad_models, identify6, WithFF), tests/test_sysid6.py
  (opóźnienie, wirniki, kompensacja, zidentyfikowany model jako symulator); zapis wyniku po każdym biegu.
  Przebieg prac: pierwsza wersja zaniżała wirniki o 30–45% — diagnoza pomiarem: w 25% kroków eksploracji któryś staw
  uderza w ogranicznik (reszta prawdziwego modelu 12–31 N·m wobec 0,02 N·m poza ogranicznikami) → filtr okien; nieobser-
  wowalna skala masy członu obrotowego → słaba kara grzbietowa. Obie poprawki przed prerejestracją, na innym seedzie.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie ddd8154 [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  I1 (obiekt A, k = 10: J ≤ 1,05 · 0,1067 = 0,1120): 0,1067 → TAK (równo z odniesieniem).
  I2 (obiekt B, k = 10: J ≤ 1,05 · 0,1092 = 0,1147): 0,1137 → TAK, na styk (4,1% ponad odniesienie; jeden seed 0,1150).
  Audyt: (1) obiekt A leży w założonej klasie modeli — wynik „równo z odniesieniem” jest tu spodziewany; (2) na obiekcie B
  metoda nadal poprawia PD bez kompensacji o 8,7%, ale błąd kompensacji rośnie do poziomu sieci, a parametry tracą sens
  fizyczny — przy silniejszym naruszeniu struktury próg by nie przeszedł; (3) na obiekcie B nie ma porównania z siecią;
  (4) filtr ograniczników i kara grzbietowa to decyzje podjęte po obejrzeniu danych diagnostycznych (inny seed
  i ustawienia niż w teście); (5) polityka neuronowa w zidentyfikowanym symulatorze nie była tu uczona; (6) tylko
  symulacja, sterowanie momentem, kolizje wyłączone.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP — oś identyfikacji strukturalnej potwierdzona na 2 i 6 stawach)
  Przy 6 stawach 5 epizodów i ~3 s liczenia dają regulator równy strojonemu na obiekcie (0,1067) i o 6% lepszy
  od obu wariantów z siecią uczoną z 50 epizodów; przy błędnej strukturze modelu wynik pogarsza się o 4%.
Następne pytanie: kompensacja wprost z regresji (bez obcinania do parametrów fizycznych) albo mała sieć ucząca się
  reszty — czy odzyskuje stratę na obiekcie B?
```

```text
Iteracja: 48 | Domena: Robotyka (wyłącznie symulacja MuJoCo, SO-ARM100, 6 stawów, moment) | Sprzęt: M1 Max CPU
  (src/learning/sysid6.py: identify6(com=True); scripts/arm6_sysid.py --com 1)
Oś przełomu & Mechanizm: dokładność przy złej specyfikacji — klasa modeli rozszerzona o pierwsze momenty (położenia
  środków mas 6 członów, 18 parametrów więcej; razem 42 + opóźnienie), bo moment grawitacji jest liniowy także w nich.
Kotwica problemu & Odrzucone ukryte założenie: że nieznany ładunek jest „inną strukturą” (Iteracja 47, obiekt B: +4,1%).
  Nie jest — to parametry, których klasa modeli nie miała.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): seedy 70–74, 30 zadań testowych
  [VERIFIED, logs/iter48_sysid6com_{A,B,C}.json; kolumna „Iteracja 47” z logs/iter47_sysid6_{A,B}.json]:
                                    identyfikacja, 5 ep.    identyfikacja, 10 ep.    Iteracja 47 (bez środków mas)   PD + prawdziwy moment statyczny   PD bez kompensacji
      A: nominalny                  0,1067                  0,1067                   0,1067                          0,1067                            0,1155
      B: ładunek ×2,5, +3 cm        0,1092                  0,1092                   0,1137                          0,1092                            0,1246
      C: sprężystość w 2 stawach    0,1124 (0,1091–0,1215)  0,1113 (0,1099–0,1137)   —                               0,1049                            0,1131
  Obiekt B: błąd kompensacji spada z 0,021–0,028 do ≤ 0,001 przy 10 epizodach (≤ 0,003 przy 5); zidentyfikowane
  dla końcówki: skala masy 2,77 (prawdziwa 2,5) i przesunięcie środka masy +2,45 cm w osi x (prawdziwe +3 cm) —
  pojedyncze wartości są przybliżone, ich kombinacja w momencie grawitacji dokładna.
  Obiekt C (efekt spoza klasy modeli): 6,1% gorzej od odniesienia i tylko 1,6% lepiej niż PD bez kompensacji;
  rozrzut między seedami rośnie (do 0,1215 przy 5 epizodach).
  Koszt: identyfikacja 0,19–0,47 s (25 modeli wariantowych zamiast 7); strojenie w modelu 2,2–3,9 s; bieg 45–53 s na obiekt.
  Obiekt C: błąd kompensacji 0,017–0,062 (5 epizodów) i 0,020–0,034 (10 epizodów); błąd końcowy 0,009–0,014 wobec 0,003 odniesienia.
Artefakty Inżynieryjne & Testy (Full Dev): identify6(com=True), test z nieznanym ładunkiem (błąd kompensacji < 0,005
  i ≥ 3× mniejszy niż bez środków mas); obiekt ze sprężystością (--spring) i prawdziwy moment statyczny jako odniesienie
  w scripts/arm6_sysid.py; 61 testów szybkich przechodzi. Incydent: pierwsze uruchomienie trzech biegów jedną pętlą
  powłoki nie rozdzieliło argumentów (znana pułapka zsh) — biegi nie wystartowały, powtórzone jawnymi poleceniami.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie 85edb27 [VERIFIED]. Liniowość dynamiki w masach
  i pierwszych momentach (parametry bazowe) to wiedza podręcznikowa [INFERRED, bez cytatu].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  X1 (obiekt B, k = 10: J ≤ 1,02 · 0,1092 = 0,1114): 0,1092 → TAK.
  X2 (obiekt A, k = 10: J ≤ 1,01 · 0,1067 = 0,1078): 0,1067 → TAK.
  Audyt: (1) obiekt B przestał być testem złej specyfikacji w chwili rozszerzenia klasy — dlatego doszedł obiekt C,
  i tam metoda prawie traci przewagę: to jest prawdziwa granica podejścia („działa, gdy efekt jest w równaniach”);
  (2) rozszerzenie zaprojektowane po obejrzeniu porażki na B (kryteria zapisane przed biegiem, ale kierunek poprawki
  wynikał z danych); (3) 42 parametry z 5 epizodów stoją na karze grzbietowej — pojedyncze wartości nie są fizycznie
  wiarygodne, wiarygodna jest ich kombinacja w momencie grawitacji; (4) tylko symulacja.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP; granica metody zmierzona na obiekcie C)
  Z położeniami środków mas nieznany ładunek jest identyfikowany z 5 epizodów bez straty (0,1092 = odniesienie);
  efekt, którego w równaniach nie ma (sprężystość stawów), kosztuje 6% i zjada prawie cały zysk z kompensacji.
Następne pytanie: mała sieć albo dodatkowe człony regresji (sprężystość liniowa w q) uczące się RESZTY na obiekcie C —
  czy „struktura + reszta” odzyskuje stratę bez utraty oszczędności danych?
```

```text
Iteracja: 49 | Domena: Robotyka (wyłącznie symulacja MuJoCo, SO-ARM100, 6 stawów, moment) | Sprzęt: M1 Max CPU
  (src/learning/sysid6.py: identify6(com=True, resid=True); src/sim/so100.py: zaczep siły biernej; scripts/arm6_sysid.py)
Oś przełomu & Mechanizm: „struktura + reszta o postaci ogólnej” — do identyfikacji bryłowej (42 parametry) dochodzi
  ogólna reszta momentu zależna od położenia: na staw stała, q, sin q, cos q (24 parametry; razem 66 + opóźnienie),
  nadal jedno rozwiązanie najmniejszych kwadratów; reszta wchodzi do zidentyfikowanego symulatora i do kompensacji.
Kotwica problemu & Odrzucone ukryte założenie: że każdy efekt spoza równań trzeba dopisywać do modelu z osobna.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): seedy 70–74, 30 zadań testowych
  [VERIFIED, logs/iter49_{A,B,C,D}.json; kolumna „Iteracja 48” z logs/iter48_sysid6com_*.json]:
                                        identyfikacja 5 ep.      identyfikacja 10 ep.     Iteracja 48    odniesienie*   PD bez kompensacji
      A: nominalny                      0,1068                   0,1067                   0,1067         0,1067         0,1155
      B: ładunek ×2,5, +3 cm            0,1094                   0,1092                   0,1092         0,1092         0,1246
      C: sprężystość na staw            0,1051                   0,1049 (5 × 0,1049)      0,1113         0,1049         0,1131
      D: sprężystość sprzęgająca stawy  0,1133 (0,1070–0,1206)   0,1117 (0,1076–0,1189)   —              0,1047         0,1137
      * PD + prawdziwy moment statyczny, wzmocnienia z siatki na obiekcie.
  Błąd momentu statycznego (10 epizodów): A, B, C ≤ 0,0013; D 0,018–0,056. Błąd końcowy: C 0,0032 (= odniesienie),
  D 0,008–0,021 wobec 0,0033 odniesienia. Opóźnienie 5 we wszystkich 40 biegach.
  Koszt: identyfikacja 0,2–0,5 s; strojenie w modelu 8–13 s (zaczep siły biernej w Pythonie spowalnia symulator
  ~3×); bieg 115–126 s na obiekt. Czas do regulatora: 15–30 s pracy obiektu + ~12 s liczenia.
Artefakty Inżynieryjne & Testy (Full Dev): baza resztowa i static_ff w identify6; zaczep `passive` w So100.rollout
  (domyślnie wyłączony, testy So100 bez zmian); test jednostkowy ze sprężystością (błąd < 0,005 i ≥ 3× mniejszy
  niż bez reszty); obiekt D (--couple) w skrypcie; 62 testy szybkie przechodzą.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie 8a05555 [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  Y1 (obiekt C, k = 10: J ≤ 1,02 · 0,1049 = 0,1070): 0,1049 → TAK (w Iteracji 48: 0,1113).
  Y2 (obiekty A i B, k = 10: J ≤ 1,01 · odniesienie): 0,1067 i 0,1092 → TAK.
  Audyt: (1) obiekt C trafił w klasę modeli z chwilą dodania bazy — test granicy to obiekt D, i tam wzorzec się
  powtarza: +6,7% względem odniesienia, zysk nad PD bez kompensacji tylko 1,8%, duży rozrzut między seedami;
  (2) to już trzecie rozszerzenie klasy modeli po obejrzeniu porażki (środki mas, reszta na staw) — każde przywraca
  wynik, ale pokazuje też, że granica przesuwa się tylko tak daleko, jak sięga postać założona z góry;
  (3) 66 parametrów z 5 epizodów stoi na karze grzbietowej; przy 5 epizodach wyniki są minimalnie gorsze (0,1068 /
  0,1094 / 0,1051) niż przy 10; (4) tylko symulacja, sterowanie momentem.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP; granica metody = efekty sprzęgające stawy lub o innej postaci)
  Ogólna reszta „na staw” usuwa stratę od sprężystości (0,1113 → 0,1049) bez szkody dla przypadków już rozwiązanych;
  efekt sprzęgający dwa stawy pozostaje poza zasięgiem i kosztuje ~7%.
Następne pytanie: mała sieć ucząca się reszty (dowolna postać) na obiekcie D — ile epizodów potrzebuje, żeby zejść
  do odniesienia, i czy „struktura + sieć resztowa” bije samą sieć-model przy tej samej liczbie epizodów?
```

```text
Iteracja: 40 | Domena: LLM | Sprzęt: M1 Max MPS (scripts/lr_bracket.py, scripts/run_iter40.sh; jawny długi test: biegi po 10–33 min)
Oś przełomu & Mechanizm: bez nowego mechanizmu — pełna epoka: 11 600 kroków = 95,0 M tokenów (2,3× więcej niż dotąd);
  czy zysk tablic n-gramów + Muona i przewaga płytkiego modelu utrzymują się?
Kotwica problemu & Odrzucone ukryte założenie: że trend z budżetów ≤ 41 M tokenów (zysk ~ tokeny^-0,40) da się
  przedłużyć; prognoza z trendu: 0,15 bpb.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, 3 seedy, wszystkie trzy siatki lr domknięte
  (dwie po dołożeniu niższego punktu) [VERIFIED, logs/ep40_*_bracket.json]:
                                        FLOPs tren./token   val bpb (seedy 0/1/2)       średnia  okna nowe    siatka lr (seed 0)
      B: baseline fp96, 4 warstwy       3,391e6 (1×)        1,8540 / 1,8462 / 1,8390    1,8464   1,918–1,934  0,004 → 1,9168 | 0,008 | 0,016 → 1,8657
      C: 4 warstwy + tablice + Muon     3,393e6 (1×)        1,6817 / 1,6811 / 1,6831    1,6820   1,764–1,766  0,016 → 1,6936 | 0,032 | 0,064 → 1,6838
      L: 1 warstwa + tablice + Muon     9,596e5 (3,53×)     1,7319 / 1,7337 / 1,7320    1,7325   1,817–1,819  0,008 → 1,7529 | 0,016 | 0,032 → 1,7362
  Zysk C nad B: 0,164 bpb (prognoza 0,15). Krzywa zysku z budżetem: 0,813 → 0,304 → 0,211 → 0,164 przy 3,3 / 16,4 /
  41,0 / 95,0 M tokenów; wykładnik między dwoma ostatnimi punktami −0,30 (wcześniej −0,40) — zanik zwalnia.
  L nad B: 0,114 bpb przy 3,53× mniejszych FLOPs na token. Strata głębokości (L vs C): 0,039 → 0,040 → 0,051
  przy 16 / 41 / 95 M tokenów — zaczyna rosnąć.
  Tablice 4-bitowe: +0,003 do +0,008 bpb.
  Z krzywych (interpolacja) [INFERRED]: C osiąga końcowy poziom B w kroku ~2410 (4,8× mniej tokenów),
  L w kroku ~3200 (3,6× mniej tokenów, 12,8× mniej FLOPs).
  Czas z czystych czasów kroku (Iteracja 42) [INFERRED jako iloczyn]: B 588 s; L do poziomu B ~100 s (5,9× krócej),
  C do poziomu B ~188 s (3,1× krócej). Energia z modelu z ruchem bajtów do poziomu B: C 1,14×, L 1,31× energii
  baseline'u (brak oszczędności przy gęstej aktualizacji tablic) [INFERRED].
  Pamięć pracy: B 3,5 GiB RSS + 1,4 GiB MPS; C, L 4,3–4,4 + 3,4.
Artefakty Inżynieryjne & Testy (Full Dev): scripts/run_iter40.sh (start po pliku-fladze, żeby nie zakłócić pomiarów
  czasu); domknięcia siatek osobnymi wywołaniami lr_bracket (logs/iter40b_run.log, logs/iter40c_run.log).
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie 3e2c947 [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  E1 (każdy seed C lepszy od każdego seeda B): 1,6831 < 1,8390 → TAK.
  E2 (zysk ≥ 0,10 bpb): 0,164 → TAK.
  Audyt: (1) „epoka” to 95 M losowanych tokenów, nie jedno przejście po danych; (2) cztery punkty budżetu w obrębie
  1,5 dekady — zanik zysku zwalnia, ale przy 10^9+ tokenów pozostaje ekstrapolacją; literatura podaje dla dużej skali
  1,5–1,9× obliczeń; (3) strata płytkiego modelu do głębokiego zaczyna rosnąć (0,040 → 0,051) — przy dłuższym treningu
  głębokość będzie ważniejsza; (4) jeden rozmiar modelu, jeden korpus; (5) biegi szły częściowo równolegle z innymi —
  czasy własne zanieczyszczone, podane czasy to iloczyny czystych czasów kroku.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP / PROCEED)
  Po pełnej epoce przepis z tablicami i Muonem jest lepszy od dostrojonego baseline'u o 0,164 bpb, a jego wersja
  z jedną warstwą — o 0,114 bpb przy 3,5× mniejszych FLOPs na token i 1,6× krótszym kroku.
Następne pytanie: przy równym CZASIE po pełnej epoce (588 s) — ile kroków i jaka jakość dla płytkiego modelu?
  (Iteracja 45 mierzyła 104 s.) Oraz narzut kroku: większy wsad, mniej wierszy tablic.
```

```text
Iteracja: 50 | Domena: LLM (szybkość × dokładność) | Sprzęt: M1 Max MPS, maszyna NIEOBCIĄŻONA, biegi sekwencyjne
  (scripts/equal_time.py → logs/iter50_plan.json, logs/n50_*; przebiegi korygujące logs/n50_W128fix_s*, logs/n50_W256fix_s*)
Oś przełomu & Mechanizm: narzut kroku — przy stałym czasie treningu większy wsad rozkłada stały koszt kroku (gęsta
  aktualizacja tablic, ~15–17 ms) na więcej tokenów; alternatywa: mniej wierszy tablic zmniejsza ten koszt wprost.
Kotwica problemu & Odrzucone ukryte założenie: że wsad 64 × 128 odziedziczony po baseline'ie jest właściwy dla modelu,
  w którym połowę czasu kroku zajmuje narzut niezależny od liczby tokenów.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, 1 warstwa d = 96, tablice, Muon lr 0,04;
  budżet 103,9 s (czas 2000 kroków baseline'u); t_train zmierzony w każdym biegu [VERIFIED]:
                               ms/krok   kroki   tokeny    val bpb (seedy 0/1/2)       średnia  zmierzony czas   siatka lr
      punkt wyjścia: wsad 64    31,3     3300    27,0 M    1,8118 / 1,8080 / 1,8180    1,8126   100,5 s          domknięta
      wsad 128                  43,1     2370    38,8 M    1,7786 / 1,7815 / 1,7859    1,7820   103,5–104,0 s    przy 2410 kr.
      wsad 256                  71,6*    1330    43,6 M    1,7719 / 1,7728 / 1,7773    1,7740   93,2–94,4 s      przy 1450 kr.
      wsad 128, 2^15 wierszy    41,6     2500    41,0 M    1,7916 / 1,7983 / 1,8019    1,7973   101,9–104,0 s    domknięta
      2^15 wierszy              27,1     3830    31,4 M    1,8184 / 1,8145 / 1,8215    1,8181   104,0–105,1 s    na krawędzi
      2^14 wierszy              27,1     3830    31,4 M    1,8428 / 1,8382 / 1,8493    1,8434   103,5–103,7 s    na krawędzi
      (baseline, wsad 64: 2000 kroków, 16,4 M tokenów, 2,1225, 103,9 s)
      * sonda zaniżyła czas kroku przy dużym wsadzie (rzeczywiście ~77–79 ms).
  Pierwsze przebiegi dużych wsadów (2410 i 1450 kroków) przekroczyły budżet: 105,1–105,6 s (1,7810) i 112–114 s (1,7662);
  nie są liczone do werdyktu. Przebiegi korygujące mają mniej kroków i lr z siatki domkniętej przy pierwszej liczbie kroków.
  Weryfikacja Iteracji 45: punkt wyjścia zmierzony na nieobciążonej maszynie — 100,5 s, bpb 1,8118 (odtworzone).
  Tablice 4-bitowe: +0,002 do +0,005 bpb; model 13,5 MB (6,9 MB przy 2^15 wierszy). Pamięć pracy 4,2 GiB + 3,4–3,5 GiB MPS.
  Mniej wierszy: krok krótszy tylko o 13% (31,3 → 27,1 ms), a jakość gorsza — narzut nie leży głównie w rozmiarze tablic.
Artefakty Inżynieryjne & Testy (Full Dev): scripts/equal_time.py (sonda → liczba kroków → strojenie → pomiar czasu).
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie 76fa32f [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  N1 (wariant ze średnią ≤ 1,8026, każdy seed < 1,8080, zmierzony t_train ≤ 105 s): wsad 128 (1,7820; 104,0 s),
  wsad 256 (1,7740; 94,4 s) oraz wsad 128 + 2^15 wierszy (1,7973; 104,0 s) → TAK.
  Audyt: (1) sonda czasu z 450 kroków była niedokładna dla dużych wsadów — dlatego obowiązuje czas zmierzony w biegu,
  a dwa pierwsze zestawy zostały odrzucone i powtórzone; (2) lr przebiegów korygujących nie było strojone ponownie
  (działa na niekorzyść wariantu); (3) wsad 256 zużył tylko 94 s z 104 s — wynik jest zaniżony względem pełnego
  budżetu; (4) większy wsad = 1,4–1,6× więcej tokenów w tym samym czasie — przy ograniczonych danych zysk byłby
  mniejszy; (5) trend nie jest wysycony (128 → 256 nadal poprawia), wsadu 512 nie testowałem.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP — wsad 256 jako nowy domyślny dla przepisu pod cel v3)
  W tym samym czasie treningu wsad 256 daje 1,774 zamiast 1,813 (−0,039 bpb), czyli 0,349 bpb lepiej niż baseline
  w 104 s; zmniejszanie tablic nie pomaga.
Następne pytanie: wsad 512 i 1024 przy równym czasie; czy to samo działa dla baseline'u (uczciwość: baseline też
  może zyskać na większym wsadzie)?
```

```text
Iteracja: 51 | Domena: LLM (uczciwość odniesienia przy równym czasie) | Sprzęt: M1 Max MPS, maszyna NIEOBCIĄŻONA, biegi sekwencyjne
  (scripts/equal_time2.py → logs/iter51_plan.json, logs/m51_*; przebiegi korygujące logs/m51_base_bs128fix_s*)
Oś przełomu & Mechanizm: bez mechanizmu — kontrola Red-Team: czy baseline, dotąd strojony tylko po lr przy wsadzie 64,
  zyskuje przy równym czasie na innym wsadzie (wtedy odniesienie 2,1225 byłoby zaniżone); oraz wsad 512 / 1024 dla przepisu.
Kotwica problemu & Odrzucone ukryte założenie: że wsad baseline'u nie wymaga strojenia, skoro jego krok nie ma stałego narzutu.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, budżet 103,9 s, czas ZMIERZONY w każdym biegu,
  lr strojone z domknięciem w każdym wariancie, 3 seedy [VERIFIED]:
      BASELINE (fp96, 4 warstwy, AdamW)   kroki   tokeny    val bpb (seedy 0/1/2)       średnia  zmierzony czas     w budżecie?
        wsad 32                           3060    12,5 M    2,1355 / 2,1344 / 2,1235    2,1311   100,7–102,2 s      tak
        wsad 64 (Iteracje 21, 44)         2000    16,4 M    2,1164 / 2,1268 / 2,1242    2,1225   103,9 s            tak
        wsad 128                          1190    19,5 M    2,0900 / 2,0994 / 2,1028    2,0974   116,6–118,0 s      NIE (+12%)
        wsad 128, mniej kroków            1050    17,2 M    2,1243 / 2,1313 / 2,1380    2,1312   90,9–96,7 s        tak (−10%)
        wsad 256                           650    21,3 M    2,1598 / 2,1774 / 2,1700    2,1691   121,9–124,7 s      NIE (+19%)
      PRZEPIS (1 warstwa + tablice + Muon)
        wsad 256 (Iteracja 50)            1330    43,6 M    1,7719 / 1,7728 / 1,7773    1,7740   93,2–94,4 s        tak
        wsad 512                           700    45,9 M    1,7816 / 1,7849 / 1,7871    1,7845   102,8–104,0 s      tak
        wsad 1024                          340    44,6 M    1,8118 / 1,8155 / 1,8189    1,8154   99,1–99,5 s        tak
  Odniesienie R* (najlepszy baseline w budżecie): 2,1225 przy wsadzie 64 — bez zmiany. Wsad 128 dał 2,0974 dopiero
  w biegu o 12% dłuższym od budżetu i 2,1312 w biegu o 10% krótszym; interpolacja liniowa w czasie na 103,9 s daje
  2.1163 [INFERRED] — czyli co najwyżej ~0,006 lepiej niż wsad 64, w granicy rozrzutu seedów.
  Przewaga najlepszego wariantu przepisu (wsad 256: 1,7740): 0,349 bpb nad R*; 0,342 nad wartością interpolowaną;
  0,323 nawet względem biegu baseline'u, który przekroczył budżet.
  Przepis: wsad 512 (1,7845) i 1024 (1,8154) są gorsze od 256 — przepustowość nasyca się na ~450 tys. tokenów/s
  od wsadu 256, a liczba kroków dalej maleje.
  Czas kroku baseline'u przy wsadzie 128 wahał się między biegami od 87 do 99 ms (sonda: 84 ms) — niepewność pomiaru
  czasu rzędu ±5–7%; stąd dwa zestawy poza i poniżej budżetu.
Artefakty Inżynieryjne & Testy (Full Dev): scripts/equal_time2.py (sonda 750 kroków, zapas 3% — nadal za mały dla baseline'u).
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie b6f705a [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H51 (najlepszy przepis ≤ R* − 0,25, każdy seed lepszy od każdego seeda najlepszego baseline'u): 1,7740 ≤ 1,8725;
  najgorszy seed przepisu 1,7773 < najlepszy seed baseline'u w budżecie 2,1164 (i < 2,0900 poza budżetem) → TAK.
  Audyt: (1) w poprzednim raporcie dla człowieka podałem „odniesienie zaniżone o 0,025” na podstawie biegu, którego
  czasu jeszcze nie sprawdziłem — to było przedwczesne; po sprawdzeniu czasu korekta wynosi ≤ 0,006; (2) równość czasu
  przy stałej liczbie kroków jest dokładna tylko do ±5–7% (wahania czasu kroku między biegami); wniosek H51 ma zapas
  0,07–0,10 bpb ponad próg, więc ta niepewność go nie zmienia; (3) baseline bez Muona — z Muonem krok baseline'u jest
  1,31× dłuższy, a zysk przy równych krokach 0,10 (Iteracja 21); przy równym czasie niezmierzone.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP; odniesienie 2,1225 pozostaje, z adnotacją o wsadzie 128)
  Strojenie wsadu baseline'u nie zmienia obrazu: przy równym czasie przepis jest lepszy o 0,32–0,35 bpb.
  Optymalny wsad przepisu to 256; większy już szkodzi.
Następne pytanie: bieg z zatrzymaniem po czasie (zamiast po liczbie kroków), żeby równość czasu była dokładna.
```

```text
Iteracja: 52 | Domena: LLM (szybkość × dokładność, narzędzie pomiarowe) | Sprzęt: M1 Max MPS, maszyna NIEOBCIĄŻONA, biegi sekwencyjne
  (src/learning/train_lm.py: time_budget_s; scripts/lm.py --time_budget_s; scripts/run_iter52.sh → logs/z52_*_bracket.json)
Oś przełomu & Mechanizm: czas jako zmienna pierwszego rzędu — trening kończy się, gdy ZMIERZONY czas treningu osiągnie
  budżet, a kosinusowy harmonogram lr zależy od ułamka zużytego czasu; równość czasu dokładna z konstrukcji, bez sond.
Kotwica problemu & Odrzucone ukryte założenie: że liczba kroków dobrana sondą wystarcza do porównań przy równym czasie
  (sondy myliły się o 8–15%, czas kroku wahał się ±5–7%).
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, budżet 103,9 s, wszystkie biegi 103,9–104,0 s,
  lr strojone z domknięciem w każdym wariancie, 3 seedy [VERIFIED]:
                                              kroki w budżecie   tokeny          val bpb (seedy 0/1/2)       średnia  okna nowe
      baseline fp96, 4 warstwy, wsad 64       2044–2047          16,7–16,8 M     2,1066 / 2,1160 / 2,1161    2,1129   2,190–2,200
      baseline, wsad 128                      1094–1224          17,9–20,1 M     2,0892 / 2,1175 / 2,1231    2,1099   2,171–2,206
      przepis (1 warstwa + tablice + Muon), wsad 256   1308–1352   42,9–44,3 M   1,7694 / 1,7713 / 1,7803    1,7737   1,855–1,866
      przepis, wsad 128                       2264–2306          37,1–37,8 M     1,7827 / 1,7843 / 1,7896    1,7855   1,868–1,875
  Przewaga przepisu (wsad 256) przy dokładnie równym czasie: 0,336 bpb nad najlepszym baseline'em (wsad 128) i 0,339
  nad wsadem 64. Baseline: wsad 64 i 128 nierozróżnialne (różnica średnich 0,003 przy rozrzucie seedów do 0,034).
  Zgodność z biegami o stałej liczbie kroków: przepis wsad 256 — 1,7740 (Iteracja 50) wobec 1,7737; baseline wsad 64 —
  2,1225 (2000 kroków) wobec 2,1129 (2044–2047 kroków i harmonogram po czasie).
  Liczba kroków wykonanych w tym samym czasie różni się między biegami do 12% (baseline wsad 128: 1224 vs 1094) —
  zegar jest dokładny, ale ilość pracy w budżecie zależy od stanu maszyny; to wchodzi w rozrzut wyników.
  Tablice 4-bitowe: +0,002 do +0,004 bpb. Pamięć pracy: baseline 3,3 GiB RSS + 1,4–2,4 GiB MPS; przepis 4,2 + 3,4–3,5.
Artefakty Inżynieryjne & Testy (Full Dev): time_budget_s w train_lm + test jednostkowy (zatrzymanie w granicy jednego
  kroku); liczba kroków i tokenów w pliku wyniku brana z krzywej; 63 testy szybkie + 2 wolne przechodzą (ścieżka
  domyślna bez zmian).
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie 8352eaf [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H52 (najlepszy przepis ≤ najlepszy baseline − 0,25; każdy seed lepszy od każdego seeda najlepszego baseline'u):
  1,7737 ≤ 1,8599; 1,7803 < 2,0892 → TAK.
  Audyt: (1) harmonogram po czasie to inna procedura niż dotąd — ta sama dla obu stron; (2) przy dokładnie równym
  czasie baseline jest o 0,01 lepszy niż w dotychczasowym odniesieniu (2,113 zamiast 2,123), więc przewaga to 0,34,
  nie 0,35; (3) przepis przerabia w tym czasie 2,6× więcej tokenów niż baseline; (4) budżet krótki (104 s).
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP — od teraz porównania przy równym czasie tylko z zatrzymaniem po czasie)
  Przy dokładnie równym czasie treningu przepis (1 warstwa + tablice + Muon, wsad 256) daje 1,774 wobec 2,110 najlepszego
  baseline'u: 0,34 bpb przewagi.
Następne pytanie: to samo przy budżecie 588 s (czas pełnej epoki baseline'u) — Iteracja 53.
```

```text
Iteracja: 53 | Domena: LLM (szybkość × dokładność, długi budżet; pomiar kontrolny znanego przepisu) | Sprzęt: M1 Max MPS, maszyna NIEOBCIĄŻONA, biegi sekwencyjne
  (scripts/run_iter53.sh, scripts/run_iter53b.sh → logs/y53_*; logs/iter53_run.log, logs/iter53b_run.log)
Oś przełomu & Mechanizm: ten sam test co Iteracja 52 (zatrzymanie po zmierzonym czasie), budżet 5,7× dłuższy: 588 s
  czasu treningu = czysty czas pełnej epoki baseline'u.
Kotwica problemu & Odrzucone ukryte założenie: że przewaga przy 104 s (0,34 bpb) i przewaga płytkiego modelu nad
  głębokim przenoszą się na długi budżet.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, każdy bieg 588,0–588,2 s czasu treningu, 3 seedy [VERIFIED]:
                                              kroki          tokeny        ms/krok   val bpb (seedy 0/1/2)       średnia  okna nowe      FLOPs treningu
      B: baseline fp96, 4 warstwy, wsad 64    10 874–11 577  89–95 M       51–54     1,8516 / 1,8458 / 1,8462    1,8479   1,925–1,931    3,1e14
      L1: 1 warstwa + tablice + Muon, wsad 256  7268–7458    238–244 M     79–81     1,6955 / 1,6958 / 1,6993    1,6969   1,784–1,789    2,3e14
      L4: 4 warstwy + tablice + Muon, wsad 256  2658–2758    87–90 M       213–221   1,6731 / 1,6731 / 1,6734    1,6732   1,756–1,757    3,0e14
  Przewaga nad baseline'em: L4 0,175 bpb, L1 0,151 bpb. Przy 104 s (Iteracja 52) było 0,34 — przewaga maleje z budżetem.
  Głębokość: przy 588 s wygrywa model czterowarstwowy (o 0,024), choć przerabia 2,7× mniej tokenów niż jednowarstwowy;
  przy 104 s wygrywał jednowarstwowy (1,813 vs 1,862, Iteracja 45). Punkt przecięcia leży między 104 a 588 s.
  Strojenie lr (seed 0): B 0,004 → 1,9197; 0,008 → 1,8516; 0,016 → 1,8632 (optimum wewnątrz siatki);
  L1 0,032 → 1,6955; 0,064 → 1,7027; L4 0,032 → 1,6731; 0,064 → 1,6752 (najlepszy jest najniższy sprawdzony punkt —
  strona metody NIE jest domknięta od dołu, więc jej wynik jest oszacowaniem zachowawczym).
  Tablice 4-bitowe: L1 1,7011–1,7040 (+0,004 do +0,007); L4 1,6741–1,6767 (+0,001 do +0,003).
  Pamięć pracy: B 3,5 GiB RSS + 1,4 GiB MPS; L1 4,2 + 3,5; L4 4,2 + 4,5. Model: 1,0 MB (B) wobec 50,7 MB przy 16 bitach
  (ok. 13,5 MB przy tablicach 4-bitowych). Energia: brak pomiaru; ruch pamięci optymalizatora jak w Iteracji 36.
Artefakty Inżynieryjne & Testy (Full Dev): bez zmian w modelu; kontrola lr baseline'u dodana po głównym biegu
  (scripts/run_iter53b.sh); 66 testów szybkich przechodzi.
Dowód / Literatura / Kod [etykiety]: prerejestracja w commicie 46578b1 [VERIFIED]. Mechanizm znany z literatury 2026
  (sekcja 2.6) — to pomiar kontrolny, nie wynik nowy.
Test Zabójczy (Killer Test) & Audyt Red-Team:
  P53 (najlepszy z L1/L4 ≤ średnia B − 0,10; każdy seed lepszy od każdego seeda B): 1,6732 ≤ 1,7479; 1,6734 < 1,8458 → TAK.
  Audyt: (1) lr baseline'u domknięte dodatkowymi biegami (0,004 i 0,016 gorsze od 0,008); (2) L1 przerabia 2,5 epoki
  (losowanie ze zwracaniem), B i L4 poniżej jednej; (3) brak klasycznego punktu odniesienia: kompresor PPMd na wycinku
  3 MB daje 1,85 bpb w ok. 1 s CPU — pełny pomiar w Iteracji 54; do tego czasu „dokładniej i szybciej” znaczy tylko
  „niż mały Transformer”; (4) jeden korpus, modele do 3 M parametrów, okna 128 bajtów.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP jako odniesienie; linia strojenia przepisu ZAMKNIĘTA — cel v4)
  Przy dokładnie równym czasie 588 s przepis z tablicami jest lepszy od baseline'u o 0,15–0,17 bpb; przewaga jest o połowę
  mniejsza niż przy 104 s, a przy tym budżecie opłaca się już głębszy model.
Następne pytanie: czy cokolwiek z tego bije klasyczny kompresor PPMd przy porównywalnym czasie (Iteracja 54).
```

```text
Iteracja: 54 | Domena: LLM (cel v4 — pierwsza hipoteza po bramce nowości: CZĘŚCIOWO ZNANE) | Sprzęt: M1 Max MPS + 1 rdzeń CPU (sortowanie, kompresory), maszyna nieobciążona
  (src/data/sorted_ctx.py, scripts/classic_baseline.py, scripts/run_iter54.sh, scripts/run_iter54b.sh → logs/s54_*, logs/classic_baseline.json)
Oś przełomu & Mechanizm: „uczenie przez sortowanie” — jedno sortowanie wszystkich kontekstów treningowych (tablica sufiksów
  odwróconego korpusu); mały czytnik dostaje następne bajty 8 + 8 sąsiadów w tym porządku i długości dopasowań (≤ 21) i dodaje
  do wejścia Σ w[l_k] ⊙ U[b_k] (U = macierz wyjściowa). Zero uczonych tablic; nowe parametry: 4 224.
Kotwica problemu & Odrzucone ukryte założenie: że treść pamięci kontekstowej trzeba uczyć gradientem (tablice haszowane)
  oraz że mały Transformer jest właściwym punktem odniesienia dla tej skali.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, budżet 103,9 s czasu treningu, 1 warstwa d = 96, Muon, wsad 256 [VERIFIED]:
  KLASYKA (bity na bajt ostatnich 5% przy znanych 95%; kodowanie adaptacyjne, kontekst nieograniczony; czas CPU na oba kodowania):
      enwik8:  PPMd rząd 16 → 1,5618 (51,6 s) | PPMd rząd 6 → 1,7159 (24,3 s) | xz -9e → 1,8451 (129,5 s)
      kod (data/code.bin, 12,7 MB): PPMd rząd 16 → 1,2537 (3,0 s) | PPMd rząd 6 → 1,4243 (1,7 s) | xz -9e → 1,4106 (7,5 s)
  CZYTNIK R (lr: 0,016 → 1,7342; 0,032 → 1,7203; 0,064 → 1,7168; 0,128 → 1,7270 — optimum wewnątrz siatki):
                                   val bpb (seedy)              średnia  kroki      tokeny       ms/krok  poz. 0–15 / 16–63 / 64–127   próbka tren.
      R: czytnik (lr 0,064)        1,7168 / 1,7120 / 1,7224     1,7171   283–309    9,3–10,1 M   337–368  1,800 / 1,706 / 1,705        1,701–1,711
      T: przepis z tablicami       1,7601 (dziś, 1 seed); Iteracja 52: 1,7737   1481   48,5 M     70       2,155 / 1,716 / 1,695        1,678
      kontrola: sąsiedzi przesunięci o 1000 B   2,7063           —        301        9,9 M        346      2,906 / 2,681 / 2,675        2,731
      eksploracyjnie R + T (1 seed, bez prerejestracji; w tle działały krótkie testy CPU)   1,6721   —   282   9,2 M   368   1,773 / 1,660 / 1,656   1,637
  Koszty: sortowanie 8,8 s (1 rdzeń); magazyn 16 B na bajt korpusu (1,6 GB); pamięć pracy R 5,4 GiB RSS + 8,0 GiB MPS
  (T: 4,6 + 3,5); uczone parametry R 0,353 MB wobec 50,7 MB (T, 16 bitów). Krok R jest 5× wolniejszy niż T (losowe odczyty
  z dużych tablic na MPS), więc R widzi 5× mniej tokenów. Energia: brak pomiaru; R nie ma tablic przepisywanych przez optymalizator.
  PRZENIESIENIE na kod (model z enwik8, magazyn z części treningowej kodu, zero kroków gradientu na kodzie):
      R: 2,0453 / 2,0667 / 2,0589 (średnia 2,0570) | T bez adaptacji: 3,3956 | S: przepis od zera na kodzie, 103,9 s:
      1,7398 / 1,7510 / 1,7441 (średnia 1,7450; lr 0,016 najlepsze na dolnym brzegu siatki; próbka treningowa 1,10 — silne przeuczenie)
Artefakty Inżynieryjne & Testy (Full Dev): SortedCtx (tablica sufiksów przez pydivsufsort, dopasowania liczone blokami po 7 bajtów),
  okno wykluczenia 100 kB w treningu, diagnostyka by_pos i train_bpb_sample w scripts/lm.py, --sorted_shift; 4 nowe testy;
  67 testów szybkich przechodzi; src/data/ trafiło pod kontrolę wersji (reguła ignorowania łapała kod).
Dowód / Literatura / Kod [etykiety]: prerejestracja 88f5916 [VERIFIED]. Sąsiednie prace [REPORTED]: COUNT (arXiv 2610.20456),
  infini-gram, kNN-LM (większy magazyn zamiast dłuższego treningu — 2019), PPM/BWT. Tego połączenia nie znalazłem; brak trafień
  nie dowodzi, że go nie ma.
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H54a (średnia R ≤ 1,7437 i pełna separacja od przepisu): 1,7171; najgorszy seed R 1,7224 < najlepszy seed przepisu 1,7601 → próg SPEŁNIONY.
  Audyt 1 (rozbicie po pozycji w oknie): cała przewaga pochodzi z pozycji 0–15 (1,800 wobec 2,155), gdzie wybór sąsiadów korzysta
  z tekstu sprzed okna — czego zamrożona metryka nie dopuszcza. W 16–63 R lepszy o 0,010, w 64–127 GORSZY o 0,010. Bilans:
  (16·0,355 + 48·0,010 − 64·0,010)/128 = 0,043 = cała różnica średnich. Liczba 1,7171 nie jest więc ważnym wynikiem w metryce okien.
  Audyt 2 (kontrola negatywna): z przesuniętymi sąsiadami 2,706 — informacja czytnika jest prawdziwa.
  Audyt 3 (wyciek przez własny dokument): strata treningowa 1,701–1,711 wobec walidacyjnej 1,712–1,722 — okno wykluczenia działa.
  H54b (R na kodzie ≤ S + 0,05 = 1,795 → potwierdzone; > S + 0,30 = 2,045 → odrzucone): 2,0570, wszystkie trzy seedy powyżej progu
  (najniższy o 0,0003) → ODRZUCONE, o włos. Samo sortowanie kodu odrabia 81% różnicy między modelem bez adaptacji a treningiem od zera.
  Status atutu: PPMd rzędu 16 daje 1,5618 na enwik8 i 1,2537 na kodzie w sekundach jednego rdzenia — lepiej od R, od R + T (1,672)
  i od wszystkich modeli z Iteracji 43–53 (najlepszy: 1,673 po 588 s). Klasyka jest tu lepsza i szybsza. Zastrzeżenie: PPMd koduje
  adaptacyjnie i widzi cały lewy kontekst, czyli gra na łatwiejszych zasadach niż metryka okien.
Werdykt: NIEROZSTRZYGNIĘTE  (Decyzja pętli: CAUTION — kod zostaje jako narzędzie; H54b ODRZUCONE osobno)
  W porównywalnej części okna czytnik remisuje z uczonymi tablicami (±0,01), widząc 5× mniej tokenów i mając 143× mniej uczonych
  parametrów; połączenie obu jest lepsze od każdego z osobna (1,656 w pozycjach 64–127 wobec 1,695 i 1,705). Nic z tego nie bije PPMd.
Następne pytanie: porównanie z PPMd na równych zasadach — arena strumieniowa, w której magazyn rośnie w trakcie czytania (Iteracja 55).
```

```text
Iteracja: 55 | Domena: LLM (cel v4; bramka nowości: CZĘŚCIOWO ZNANE) | Sprzęt: M1 Max MPS + 1 rdzeń CPU (sortowanie, kompresory), maszyna nieobciążona
  (SortedAll w src/data/sorted_ctx.py; scripts/run_iter55.sh, run_iter55b.sh, classic_sweep.py, classic_zpaq.sh → logs/s55_*, s55b_*, classic_*)
Oś przełomu & Mechanizm: uczenie w trakcie czytania bez gradientu — w posortowanym magazynie są wszystkie konteksty korpusu,
  a sąsiad pozycji t jest ważny tylko, gdy leży w przeszłości (p < t). Ta sama reguła w treningu i w ocenie: model przewiduje
  bajt, znając część treningową i wcześniejszą część walidacji. Czytnik sfaktoryzowany (4 kanały wag × głosy sąsiadów × macierz
  wyjściowa) + tablice n-gramów + 1 warstwa d = 96.
Kotwica problemu & Odrzucone ukryte założenie: że model po treningu jest zamrożony, a porównanie z kompresorem adaptacyjnym
  trzeba robić na nierównych zasadach.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, ARENA STRUMIENIOWA (kontekst sprzed okna dozwolony —
  inna metryka niż okna 128 z Iteracji 1–53), 103,9 s czasu treningu, Muon, wsad 256, okna treningowe z drugiej połowy części
  treningowej; miara główna: bpb w pozycjach 64–127 okna (409 600 pozycji) [VERIFIED]:
                                                 seedy 0/1/2                 średnia   wszystkie pozycje   kroki      ms/krok
      DT, ocena ścisła (512 kandydatów)          1,4760 / 1,4758 / 1,4757    1,4758    1,4894              792–837    124–131
      DT, ocena domyślna (16 kandydatów), bieg główny   1,4760 / 1,4760 / 1,4777   1,4766   1,4901          817–883    118–127
      DT, ten sam model, magazyn zamrożony       1,6275 / 1,6255 / 1,6217    1,6249    1,6423              —          —
      D: sam czytnik, bez tablic (1 seed)        1,5112                      —         1,5211              975        107
      kontrola: sąsiedzi innej pozycji (1 seed)  1,7929                      —         1,8530              834        125
  lr (seed 0, ocena domyślna 64–127): 0,016 → 1,4773; 0,032 → 1,4760–1,4793; 0,064 → 1,4839 (0,016 i 0,032 nierozróżnialne;
  siatka niedomknięta od dołu — zachowawczo dla metody).
  KLASYKA po strojeniu (ostatnie 5% przy znanych 95%, adaptacyjnie, 1 rdzeń CPU, czas jednego kodowania):
      PPMd wariant I: rząd 8 → 1,6216; 12 → 1,5691; 16 → 1,5618 (rzędy 24 i 32 dają to samo: wariant ma maksimum 16); ok. 26 s
      PPMd wariant H: rząd 16 → 1,5666; 32 → 1,6721
      zpaq 7.15, metoda 5, jeden blok (-m58): 1,4372; 274 s
      zpaq 7.15, metoda 4, jeden blok (-m48): 1,5394; 93 s (zmierzone po werdykcie, 17:46)
      xz -9e: 1,8451; ok. 65 s
  Koszt modelu: sortowanie + tablica LCP 8,4 s (1 rdzeń) + 103,9 s treningu (GPU) ≈ 112 s; magazyn 9 B na bajt korpusu (0,9 GB);
  pamięć pracy 5,5 GiB RSS + 5,6 GiB MPS (ocena ścisła chwilowo 15,7 GiB MPS); uczone parametry: D 0,35 MB, DT 50,7 MB (16 bitów).
  Energia: brak pomiaru.
Artefakty Inżynieryjne & Testy (Full Dev): SortedAll (porządek wszystkich kontekstów, reguła p < t, długości dopasowań z tablicy
  LCP przez minimum na odcinku), parametr cand (szerokie okno kandydatów), ocena by_pos_exact i by_pos_static w scripts/lm.py,
  --train_from, kontrola negatywna strumieniowa; poprawka wydajności czytnika (one-hot × macierz zamiast nn.Embedding:
  krok 119 ms zamiast 312); 69 testów szybkich, w tym test, że cechy nie zmieniają się po ucięciu korpusu tuż za zapytaniem.
Dowód / Literatura / Kod [etykiety]: prerejestracja 81390c4 [VERIFIED]. Sąsiedzi [REPORTED]: pamięć podręczna neuronowa (2017),
  ewaluacja dynamiczna (2018), kNN-LM, COUNT (zliczenia dynamiczne jako praca przyszła), kompresory z mieszaniem kontekstów
  (paq, cmix, zpaq) — te ostatnie robią uczenie w trakcie czytania od lat.
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H55a (DT w pozycjach 64–127 ≤ PPMd rzędu 16 = 1,5618; odrzucenie przy ≥ 1,6746): 1,4758 w ocenie ścisłej → TAK, przewaga 0,086.
  H55b (strumieniowo ≤ zamrożony − 0,02 w każdym seedzie): różnice 0,150–0,152 → TAK.
  Audyt 1 (informacja o przyszłości): przy domyślnych 16 kandydatach cechy różnią się od ścisłych w 3,2% pozycji walidacji
  (648/20 000), przy 128 kandydatach w 0,2%; na 765 pozycjach przed trzema punktami cięcia cechy przy 128 kandydatach są
  identyczne jak z magazynu uciętego tuż za zapytaniem. Ocena ścisła jest o 0,003 LEPSZA od domyślnej — kanał przyszłości
  nie pomagał, tylko zabierał sąsiadów.
  Audyt 2 (kontrola negatywna): z sąsiadami innej pozycji 1,793 — gorzej niż przepis bez czytnika (1,695).
  Audyt 3 (strojenie klasyki): PPMd nie daje się poprawić ponad 1,5618; zpaq metoda 5 daje 1,4372 — LEPIEJ od modelu o 0,039,
  przy 2,4× dłuższym czasie i bez karty graficznej.
  Położenie względem klasyki (dopisane 17:46): przy zbliżonym czasie (93 s zpaq metoda 4 wobec ok. 112 s modelu) model jest
  lepszy o 0,064; wśród zmierzonych punktów (PPMd 26 s → 1,562; zpaq-4 93 s → 1,539; model 112 s → 1,476; zpaq-5 274 s → 1,437)
  leży na granicy jakość–czas, z zastrzeżeniem różnego sprzętu i tego, że nie mierzyłem innych kompresorów (paq8, cmix, lpaq).
  Audyt 4 (zasady): PPMd i zpaq liczone po wszystkich bajtach walidacji z pełnym kontekstem; model po próbce pozycji z kontekstem
  pnia 64–127 bajtów i dopasowaniami do 21 bajtów. Sprzęt różny (GPU wobec jednego rdzenia) — czasy nie są wprost porównywalne.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP; H55b POTWIERDZONE osobno)
  Model z pamięcią rosnącą w trakcie czytania bije strojony PPMd o 0,086 bpb, a samo dopisywanie przeczytanego tekstu do pamięci
  (bez kroku gradientu) daje 0,15 bpb. Nie bije najmocniejszego zmierzonego kompresora klasycznego (zpaq: 1,437). Przy równym
  czasie z PPMd (ok. 26 s) model przegrywa: pilot po 15 s treningu dał 1,66.
Następne pytanie: czy czytnik wytrenowany na jednym korpusie działa na innym po samym sortowaniu, w tej samej arenie (Iteracja 56).
```

```text
Iteracja: 56 | Domena: LLM (cel v4; bramka nowości: CZĘŚCIOWO ZNANE) | Sprzęt: M1 Max MPS + 1 rdzeń CPU, maszyna nieobciążona
  (scripts/run_iter56.sh → logs/s56_*; arena strumieniowa jak w Iteracji 55)
Oś przełomu & Mechanizm: „nowy korpus = sortowanie” w arenie strumieniowej — model trenowany na enwik8 oceniany na kodzie
  (data/code.bin, 12,7 MB) z magazynem kodu rosnącym w trakcie czytania, bez żadnego kroku gradientu na kodzie.
Kotwica problemu & Odrzucone ukryte założenie: że czytnik pamięci uczy się umiejętności niezależnej od korpusu.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): 103,9 s treningu, 1 warstwa d = 96, Muon, wsad 256; liczby dla kodu =
  wszystkie pozycje okien walidacyjnych kodu, ocena domyślna [VERIFIED]:
      X-D: sam czytnik z enwik8 → kod, zero gradientu na kodzie     1,5326 / 1,5486 / 1,5456   średnia 1,5423
      X-DT: czytnik + tablice z enwik8 → kod (1 seed)               1,6134 (tablice niosą treść enwik8 i szkodzą)
      C-D: sam czytnik trenowany od zera na kodzie (lr: 0,032 → 1,2728; 0,064 → 1,2712; 0,128 → 1,2745; optimum wewnątrz siatki)
                                                                    1,2712 / 1,2712 / 1,2727   średnia 1,2717
           C-D w ocenie ścisłej: wszystkie pozycje 1,2686; pozycje 64–127: 1,2599; ten sam model z magazynem zamrożonym: 1,73–1,74
      odniesienia na kodzie: PPMd rząd 16 → 1,2537 (1,5 s CPU) | xz → 1,4106 | PPMd rząd 6 → 1,4243
      wcześniej, metryka okien: model z tablicami z enwik8 bez adaptacji 3,396; czytnik statyczny 2,057; przepis od zera 1,745
  Na enwik8 te same biegi odtwarzają Iterację 55: sam czytnik 1,5076–1,5120, czytnik + tablice 1,4733 (pozycje 64–127, ściśle).
  Koszt: sortowanie kodu 0,63 s; krok C-D 173 ms (601 kroków), krok X-D 109–113 ms (920–954 kroków).
Artefakty Inżynieryjne & Testy (Full Dev): bez zmian w kodzie; 69 testów szybkich.
Dowód / Literatura / Kod [etykiety]: prerejestracja 99c54a9 [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H56a (X-D na kodzie ≤ PPMd rzędu 16 = 1,2537; odrzucenie przy ≥ 1,4243): 1,5423 → ODRZUCONE.
  H56b (C-D ≤ 1,2537; odrzucenie przy ≥ 1,4243): 1,2717 (ściśle 1,2686) → NIEROZSTRZYGNIĘTE — 0,015–0,018 za PPMd.
  Cena braku treningu na nowym korpusie: 1,5423 − 1,2717 = 0,271 bpb.
  Audyt: (1) liczba dla kodu obejmuje początek okna, gdzie pień ma mało kontekstu (w 64–127 C-D ma 1,260 — nadal za PPMd);
  (2) walidacja kodu to tylko 0,64 MB; (3) na kodzie pamięć rosnąca daje aż 0,46 bpb (1,73 → 1,27) — kod powtarza się lokalnie.
Werdykt: ODRZUCONE  (Decyzja pętli: DISCARD tezy „nowy korpus = samo sortowanie” dla obecnego czytnika; H56b NIEROZSTRZYGNIĘTE)
  Bez treningu na nowym korpusie model traci 0,27 bpb i przegrywa z PPMd o 0,29; trenowany na kodzie przez 104 s dochodzi do PPMd
  na 0,02. Czytnik w obecnej postaci jest specyficzny dla korpusu (osadzenia bajtów, macierz wyjściowa, pień).
Następne pytanie: czy pamięć posortowana po klasach bajtów zamiast po bajtach daje uogólnienie, którego dosłowne dopasowania
  nie mają (Iteracja 57).
```

```text
Iteracja: 57 | Domena: LLM (cel v4; bramka nowości słabsza: CZĘŚCIOWO ZNANE, sąsiedzi z pamięci) | Sprzęt: M1 Max MPS + CPU; maszyna UMIARKOWANIE OBCIĄŻONA innymi procesami
  (src/data/classes.py, drugi SortedAll i drugi czytnik; scripts/run_iter57.sh → logs/s57_*; pierwszy przebieg w logs/invalid/)
Oś przełomu & Mechanizm: uogólnienie przez sortowanie — drugi magazyn strumieniowy zbudowany na ciągu KLAS bajtów zamiast bajtów;
  sąsiedzi dzielą długą historię klas mimo różnych bajtów i głosują prawdziwymi następnymi bajtami. Klasy wyliczone samym
  zliczaniem (24 skupienia k-średnich na rozkładach następnika i poprzednika; wyszły m.in. samogłoski, grupy spółgłosek, cyfry,
  wielkie litery, interpunkcja), zero gradientu.
Kotwica problemu & Odrzucone ukryte założenie: że pamięć kontekstowa musi opierać się na dosłownych dopasowaniach.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, arena strumieniowa, 103,9 s treningu, lr 0,032, pozycje 64–127
  w ocenie ścisłej; odniesienie DT mierzone na przemian z ramionami [VERIFIED]:
                                         seedy 0/1/2                 średnia   kroki            ms/krok
      DT (odniesienie, ten przebieg)     1,4776 / 1,4718 / 1,4744    1,4746    800 / 875 / 857  130 / 119 / 121
      DT+K: + magazyn po klasach wyliczonych   1,4766 / 1,4679 / 1,4679   1,4708   509 / 592 / 599  204 / 176 / 174
      DT+H: + klasy ręczne (seed 0)      1,4676                      —         569              183
      DT+R: + klasy losowe (seed 0)      1,4830                      —         588              177
  Zysk DT+K: 0,0038 na średnich (pary seedów: 0,0010 / 0,0039 / 0,0065); klasy ręczne: 0,0100 względem DT seed 0; klasy losowe:
  −0,0054 (gorzej niż bez drugiego magazynu). Drugi magazyn wydłuża krok o ok. 45% (30% mniej kroków w budżecie), podwaja czas
  sortowania (18–19 s wobec 8,4–9,0 s) i pamięć magazynu (1,8 GB); szczyt MPS 5,7–6,7 GiB.
Artefakty Inżynieryjne & Testy (Full Dev): byte_classes (kmeans / hand / random), drugi czytnik w ByteLM, --sorted2; zwalnianie pamięci
  podręcznej MPS po każdej porcji oceny; 70 testów szybkich.
Dowód / Literatura / Kod [etykiety]: prerejestracja a13363e, uzupełnienie 2295d74 [VERIFIED]. Sąsiedzi [REPORTED, z pamięci —
  NOT VERIFIED przeszukaniem]: modele klasowe n-gramów (1992), konteksty z lukami i normalizacje tekstu w kompresorach paq, N-Grammer.
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H57 (zysk średnich ≥ 0,010 i pełna separacja → potwierdzone; < 0,003 → odrzucone): zysk 0,0038, separacji brak
  (DT+K seed 0: 1,4766 > DT seed 1: 1,4718) → NIEROZSTRZYGNIĘTE.
  Warunek pomiaru: czas kroku DT+K różni się między seedami o 18% (204 wobec 174 ms; próg 15%) — seed 0 liczył się na wolniejszej
  maszynie, co samo wystarcza do NIEROZSTRZYGNIĘTE.
  Reguła interpretacji: klasy losowe szkodzą (−0,0054), więc mały zysk klas wyliczonych nie jest efektem „dowolnego zgrubnego
  hasza”; klasy ręczne (znany chwyt z kompresorów) dają więcej niż wyliczone (0,010 wobec 0,004; jeden seed).
  Pierwszy przebieg UNIEWAŻNIONY (logs/invalid/): pamięć podręczna MPS po ścisłej ocenie rosła do 27 GiB (ponad limit protokołu)
  i spowalniała kolejne biegi w kolejce (krok 177 → 270 ms) — błąd mojej diagnostyki, naprawiony przed powtórką.
Werdykt: NIEROZSTRZYGNIĘTE  (Decyzja pętli: CAUTION — linia „pamięć posortowana” ZAPARKOWANA)
  Sortowanie po klasach daje prawdziwy, ale mały zysk (0,3–0,7% bitów), mniejszy niż koszt, który wnosi. Warunek wyjścia z Pętli
  Zewnętrznej nr 12 nie jest spełniony co do litery (zysk 0,0038 ≥ 0,003; klasy losowe ≠ wyliczone), ale efekt jest za mały,
  żeby dalej inwestować: to już inżynieria kompresji, nie szukanie rzeczy nowych.
Następne pytanie: robotyka pod bramką nowości — adaptacja w trakcie pracy, gdy fizyka robota się zmienia (hipoteza z bazy Alien).
```

```text
Iteracja: 58 | Domena: LLM / energia (cel v4; bramka nowości: CZĘŚCIOWO ZNANE; hipoteza z bazy Alien def3488f45a89eab) | Sprzęt: M1 Max MPS; maszyna chwilami obciążona innymi procesami
  (src/learning/bop.py, tryby wq = bin / binste w src/models/lm.py; scripts/run_iter58.sh → logs/b58_*)
Oś przełomu & Mechanizm: wagi jednobitowe BEZ ukrytej kopii pełnej precyzji — stan to bit i średnia krocząca gradientu;
  bit przerzucany, gdy gradient konsekwentnie pcha przeciw jego znakowi (Bop). Nowy element: jedno dodatkowe przejście gradientu
  w sieci z przerzuconymi kandydatami daje poprawkę krzywizną a_i = d_i·m_i + ½·d_i·(g'_i − g_i); zostają przerzucenia z a_i < 0.
Kotwica problemu & Odrzucone ukryte założenie: że sieć jednobitową trzeba trenować przez ukryte wagi pełnej precyzji
  (96 bitów stanu optymalizatora na wagę), co niweczy oszczędność pamięci i ruchu bajtów w treningu.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, metryka okien 128, 4 warstwy d = 96, wsad 64, 103,9 s treningu [VERIFIED]:
                                                    val bpb (seedy 0/1/2)       średnia   kroki          ms/krok    strojenie (seed 0)
      FP: pełna precyzja (1 seed)                   2,1291                      —         2008           52         —
      STE: bity przez wagi ukryte + AdamW           2,7695 / 2,8557 / 2,8369    2,8207    1152/957/896   90–116     lr 0,004 → 2,865; 0,008 → 2,770; 0,016 → 2,969
      BOP: przerzucanie bez wag ukrytych            3,5297 / 3,5583 / 3,6164    3,5681    802/824/711    126–146    frac 0,003 → 3,617; 0,006 → 3,530; 0,012 → 3,565
      BOPC: z poprawką krzywizną                    3,5449 / 3,4976 / 3,4454    3,4960    386/413/520    200–269    frac 0,006 → 3,545; 0,012 → 3,556 (dół siatki niedomknięty)
  Przerzucenia na krok: BOP 0,20% bitów; BOPC 0,08% (filtr cofa ok. 60% kandydatów).
  Diagnostyka mechanizmu (BOPC, 3 seedy): rzeczywista zmiana straty po przerzuceniu WSZYSTKICH kandydatów jest dodatnia
  (+0,026 do +0,051), a oba modele przewidują spadek (liniowy −0,23 do −0,31; kwadratowy −0,07 do −0,09). Korelacja z rzeczywistością:
  liniowa −0,37 / −0,67 / −0,68; kwadratowa −0,12 / −0,40 / −0,40. W pilocie 20 s było odwrotnie (kwadratowa +0,41 do +0,47).
  Stan optymalizatora na wagę jednobitową: STE 96 bitów (waga ukryta + dwa momenty) wobec 32 bitów średniej gradientu w BOP/BOPC;
  ruch pamięci optymalizatora ok. 3× mniejszy [INFERRED z modelu analitycznego — przy jakości gorszej o 0,68 bpb nic z tego nie wynika].
Artefakty Inżynieryjne & Testy (Full Dev): BitFlip (ułamek przerzuceń zamiast progu bezwzględnego — bezskalowo; tryb z domknięciem
  liczącym gradient w sieci z przerzuconymi kandydatami), QLinear bin / binste, --opt bop | bopc, --flip_frac; 3 nowe testy
  (m.in. zadanie, w którym przerzucenie wszystkich bitów naraz szkodzi, a filtr to wykrywa); 73 testy szybkie.
Dowód / Literatura / Kod [etykiety]: prerejestracja b02742c [VERIFIED]. Sąsiedzi [REPORTED]: Bop (2019), Bop2ndOrder,
  Error Diffusion Replaces Latent Weights (arXiv 2610.34566 — binarne modele językowe na kilku bitach stanu; nie czytałem pełnego tekstu).
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H58a (BOPC ≤ BOP − 0,02 z pełną separacją; odrzucenie przy przewadze < 0,005): przewaga średnich 0,072, ale separacji brak
  (BOPC seed 0: 3,5449 > BOP seed 0: 3,5297) → NIEROZSTRZYGNIĘTE.
  H58b (najlepszy wariant bez wag ukrytych ≤ STE + 0,05; odrzucenie przy > STE + 0,15): 3,4960 wobec 2,8207 → ODRZUCONE (0,68 gorzej).
  D1 (korelacja kwadratowa − liniowa ≥ 0,10): różnica 0,26–0,29, czyli warunek liczbowo spełniony — ale obie korelacje są UJEMNE,
  więc żaden z modeli nie przewiduje nawet znaku zmiany straty. Mechanizmu nie uznaję za potwierdzony.
  Audyt: (1) czas kroku tego samego ramienia waha się do 35% (BOPC: 200–269 ms) — maszyna była obciążona; najlepszy seed BOPC to ten
  z największą liczbą kroków; (2) wersja uproszczona względem hipotezy (bez adaptacyjnej kary na liczbę przerzuceń, γ nie strojone);
  (3) siatka BOPC niedomknięta od dołu; (4) nawet wagi jednobitowe z ukrytą kopią są tu o 0,69 bpb gorsze od pełnej precyzji —
  przy 104 s i 0,44 M wag sieć jednobitowa jest po prostu za słaba, niezależnie od optymalizatora.
Werdykt: NIEROZSTRZYGNIĘTE  (Decyzja pętli: ABANDON w tej skali; H58b ODRZUCONE)
  Poprawka krzywizną poprawia zwykłe przerzucanie bitów o 0,07 bpb mimo połowy kroków, ale trening bez wag ukrytych zostaje
  0,68 bpb za wagami ukrytymi, a te 0,69 za pełną precyzją. Diagnostyka pokazuje, że kandydaci do przerzucenia są źle wybierani:
  ich łączne przerzucenie średnio PODNOSI stratę na tym samym wsadzie.
Następne pytanie: robotyka pod bramką nowości (trzy nieprzeczytane propozycje z bazy) albo hipoteza o rusztowaniu z łatwych tokenów.
```

```text
Iteracja: 59 | Domena: LLM (cel v4; bramka nowości: CZĘŚCIOWO ZNANE; hipoteza z bazy Alien 65b72f510632b2c8 przeniesiona na Iterację 31) | Sprzęt: M1 Max MPS; maszyna obciążona (biegi o równej liczbie kroków, więc bez wpływu na wynik)
  (model.prior_scale i harmonogramy w src/learning/train_lm.py, scripts/lm.py --prior_ramp / --prior_drop / --prior_onoff;
   scripts/run_iter59.sh, run_iter59b.sh → logs/c59_*)
Oś przełomu & Mechanizm: kolejność uczenia — gotowe statystyki zliczeń n-gramów dodawane do wyjścia sieci dopiero po tym,
  jak sieć pouczy się sama, zamiast od pierwszego kroku. Waga priorytetu rośnie liniowo od 0 do 1 w zadanym oknie kroków.
Kotwica problemu & Odrzucone ukryte założenie: że poprawna, darmowa podpowiedź nie może zaszkodzić, jeśli sieć uczy się reszty
  (Iteracja 31: połączenie wyraźnie podaddytywne — 2,048 przy 2,178 dla samych zliczeń i 2,123 dla samej sieci).
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, metryka okien 128, 4 warstwy d = 96, AdamW, wsad 64,
  2000 kroków (16,4 M tokenów) we wszystkich ramionach [VERIFIED]:
                                                             val bpb (seedy)              średnia   sam pień (bez priorytetu)
      P0: priorytet od kroku 0 (lr 0,004)                    2,0465 / 2,0488 / 2,0494     2,0482    8,04–8,20
      P0 przy lr 0,008 (seed 0)                              2,0480                       —         7,87
      PA: priorytet włączany w krokach 600–1000 (lr 0,008)   1,9707 / 1,9675 / 1,9639     1,9674    5,74–5,92
          PA strojenie (seed 0): lr 0,004 → 2,0065; 0,008 → 1,9707; 0,016 → 1,9802 (optimum wewnątrz siatki)
      PL: priorytet włączany w krokach 1700–2000 (lr 0,008, 1 seed)   1,9843              —         3,09
      PD: priorytet wyłączany losowo w połowie kroków (lr 0,008)      2,0695 / 2,1037     2,0866    2,39–2,44
      PR: odwrotna kolejność — włączony 0–700, wyłączony 700–1600, włączany 1600–2000 (lr 0,008)   2,0599 / 2,0609   2,0604   5,63–5,87
  Odniesienia z wcześniejszych iteracji przy tych samych 2000 krokach: tablice uczone gradientem 1,9059; sama sieć 2,1225;
  same zliczenia 2,1777. Opóźnienie priorytetu odrabia 57% różnicy między P0 a tablicami uczonymi, bez żadnych uczonych tablic.
  Koszt kroku identyczny we wszystkich ramionach; pamięć i obliczenia jak w Iteracji 31.
Artefakty Inżynieryjne & Testy (Full Dev): waga priorytetu jako atrybut modelu z harmonogramem (liniowy, losowy, włącz–wyłącz–włącz);
  diagnostyka „sam pień” (ten sam model oceniony bez priorytetu); 73 testy szybkie.
Dowód / Literatura / Kod [etykiety]: prerejestracja 3f8c90a, uzupełnienie ec12c8d (reguła interpretacji kontroli zapisana przed
  ich uruchomieniem) [VERIFIED]. Sąsiedzi [REPORTED, z pamięci]: uczenie reszty względem modelu n-gramowego (2022), trening
  w zespole ze słabym ekspertem jako celowe odbiasowanie (2019); klasyczna praktyka: sieć trenowana osobno i interpolowana
  z n-gramem po fakcie — zgodna z tym wynikiem.
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H59 (PA ≤ P0 − 0,05 z pełną separacją; odrzucenie przy różnicy < 0,01): różnica średnich 0,081; najgorszy seed PA 1,9707 <
  najlepszy seed P0 2,0465 → TAK.
  Audyt 1 (lr): P0 przy tym samym lr co PA daje 2,0480 — różnica lr nie tłumaczy zysku; optimum PA wewnątrz siatki.
  Audyt 2 (mechanizm; reguła z góry): kontrola bez kolejności (PD) jest gorsza od PA o 0,119, kontrola odwrotnej kolejności (PR)
  o 0,093 — obie gorsze nawet od P0. Samo to, że sieć część treningu radzi sobie bez priorytetu, nie pomaga; liczy się KOLEJNOŚĆ:
  najpierw nauka bez podpowiedzi, potem podpowiedź. W PD pień sam nauczył się dobrego modelu (2,39–2,44), a połączenie i tak
  wypadło gorzej — o wyniku nie decyduje więc „siła samego pnia”.
  Audyt 3 (zakres): okno 600–1000 nie było strojone; równa liczba kroków, nie równy czas; jeden korpus, mały model; wynik nadal
  gorszy od tablic uczonych (1,906) — to wyjaśnienie zjawiska i składnik przepisu, nie nowy rekord.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP)
  Te same statystyki zliczeń dają lepszy model, gdy sieć dostaje je po kilkuset krokach samodzielnej nauki, a nie od początku:
  1,967 wobec 2,048. Kontrole wskazują, że chodzi o kolejność, co jest zgodne z hipotezą, że łatwe tokeny są rusztowaniem,
  na którym sieć buduje cechy. Słowo „rusztowanie” to interpretacja; zmierzone jest tylko znaczenie kolejności.
Następne pytanie: czy ta sama zasada („najpierw sam, potem z narzędziem”) działa dla pamięci podawanej na WEJŚCIU — czytnika
  posortowanej pamięci z Iteracji 55 (Iteracja 60).
```

```text
Iteracja: 60 | Domena: LLM (cel v4; bramka nowości: CZĘŚCIOWO ZNANE) | Sprzęt: M1 Max MPS; maszyna obciążona — werdykt z powtórki o równej liczbie kroków
  (model.reader_scale, --reader_ramp; scripts/run_iter60.sh → logs/d60_*; scripts/run_iter60b.sh → logs/e60_*)
Oś przełomu & Mechanizm: czy zasada z Iteracji 59 („najpierw sam, potem z narzędziem”) dotyczy pamięci podawanej na WEJŚCIU:
  wkład czytnika posortowanej pamięci (przepis z Iteracji 55) włączany liniowo między 25% a 45% treningu zamiast od początku.
Kotwica problemu & Odrzucone ukryte założenie: że efekt kolejności z Iteracji 59 jest ogólną własnością uczenia z pamięcią.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, arena strumieniowa, pozycje 64–127 w ocenie ścisłej [VERIFIED]:
  POWTÓRKA — równa liczba kroków (700; koszt kroku w obu ramionach identyczny):
                                              seedy 0/1/2                 średnia   z magazynem zamrożonym
      DT: czytnik od początku                 1,4834 / 1,4821 / 1,4819    1,4825    1,630–1,636
      DL: czytnik włączany w 25–45% kroków    1,4892 / 1,4891 / 1,4897    1,4893    1,616–1,623
  DL jest GORSZY o 0,0069 (pary seedów: +0,0058 / +0,0070 / +0,0078), z pełną separacją.
  PIERWSZY PRZEBIEG — budżet czasu 103,9 s na obciążonej maszynie (niespełniony warunek pomiaru: czas kroku 172–301 ms,
  346–605 kroków): DT 1,5265 / 1,5005 / 1,4919 (średnia 1,5063); DL 1,5153 / 1,4959 / 1,5089 (średnia 1,5067);
  DL2 (okno 10–20%) 1,5101; w każdej parze wygrywał bieg z większą liczbą kroków.
Artefakty Inżynieryjne & Testy (Full Dev): harmonogram wagi czytnika po ułamku budżetu (czasu albo kroków); 73 testy szybkie.
Dowód / Literatura / Kod [etykiety]: prerejestracja f434653, uzupełnienie 74bf56f [VERIFIED]. Sąsiedzi [REPORTED]: Training
  Language Models with Memory Augmentation (2022), To Memorize or to Retrieve (2026).
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H60 (DL ≤ DT − 0,010 z separacją → potwierdzone; DL ≥ DT − 0,003 → odrzucone): DL − DT = +0,0069 → ODRZUCONE.
  Zgodne z przewidywaniem zapisanym przed pomiarem: wagi czytnika startują od zera, więc sieć i tak włącza go stopniowo.
  Audyt: (1) pierwszy przebieg nie nadawał się do werdyktu — porównanie przy budżecie czasu na obciążonej maszynie mierzy
  obciążenie, nie metodę; (2) opóźnienie czyni model mniej zależnym od rosnącej pamięci (z magazynem zamrożonym DL jest lepszy
  o 0,013), ale w arenie strumieniowej to strata; (3) jedno okno opóźnienia, lr nie strojone osobno.
Werdykt: ODRZUCONE  (Decyzja pętli: DISCARD harmonogramu; czytnik od początku zostaje)
  Dla pamięci podawanej na wejściu opóźnienie nie pomaga, tylko lekko szkodzi (+0,007). Zasada kolejności z Iteracji 59 dotyczy
  podpowiedzi dodawanej do WYJŚCIA, nie pamięci wejściowej o wagach startujących od zera.
Następne pytanie: ta sama zasada w sterowaniu (Iteracja 61, w toku).
```

```text
Iteracja: 61 | Domena: Robotyka (WYŁĄCZNIE symulacja) / wspólna zasada (cel v4; bramka nowości słabsza: CZĘŚCIOWO ZNANE) | Sprzęt: M1 Max CPU (4 wątki), maszyna obciążona; równa liczba kroków
  (train_policy z podpowiedzią na wyjściu w src/learning/world_model.py; scripts/arm_order.py → logs/o61_600.json, logs/o61_2000.json)
Oś przełomu & Mechanizm: czy zasada kolejności z Iteracji 59 przenosi się na sterowanie. Polityka neuronowa uczona w symulatorze
  zidentyfikowanym z 5 epizodów (ramię 2-członowe, sterowanie momentem); podpowiedź = kompensacja grawitacji z tego modelu dodawana
  do wyjścia polityki: wcale / od pierwszego kroku / włączana liniowo między 30% a 50% kroków.
Kotwica problemu & Odrzucone ukryte założenie: że „najpierw sam, potem z podpowiedzią” jest ogólną zasadą uczenia.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): 600 kroków uczenia polityki, 5 seedów (40–44), ocena na obiekcie
  zamrożonym ewaluatorem; J = średni błąd położenia w trakcie ruchu, niżej = lepiej [VERIFIED]:
                              J (seedy)                                      średnia   błąd końcowy (średnia)
      bez podpowiedzi         0,1078 / 0,1065 / 0,1068 / 0,1068 / 0,1059     0,1068    0,0060
      podpowiedź od początku  0,1179 / 0,1159 / 0,1160 / 0,1163 / 0,1158     0,1164    0,0052
      podpowiedź później      0,1178 / 0,1159 / 0,1160 / 0,1160 / 0,1156     0,1163    0,0049
  Czas uczenia jednej polityki 114–152 s (maszyna obciążona; w Iteracji 34 kilkukrotnie krócej).
  Budżet 2000 kroków (dopisane 23:00, 5 seedów): bez podpowiedzi 0,1029; od początku 0,1135; później 0,1132 (stosunek 0,9974);
  błąd końcowy 0,0025 / 0,0028 / 0,0024. Obraz ten sam: kolejność bez znaczenia, podpowiedź pogarsza koszt w ruchu o 10%.
Artefakty Inżynieryjne & Testy (Full Dev): parametry ff i ff_ramp w train_policy i policy_ctrl (domyślna ścieżka bez zmian);
  73 testy szybkie.
Dowód / Literatura / Kod [etykiety]: prerejestracja 0f62364 [VERIFIED]. Sąsiedzi [REPORTED, z pamięci]: uczenie polityki resztowej
  na wierzchu regulatora (2018–2019).
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H61 (J(później) ≤ 0,98 · J(od początku) w ≥ 4/5 seedów → potwierdzone; ≥ 0,995 · J → odrzucone): stosunek 0,9991 → ODRZUCONE,
  zgodnie z przewidywaniem zapisanym przed pomiarem.
  Dodatkowo: podpowiedź w ogóle POGARSZA koszt w trakcie ruchu o 9% (0,1164 wobec 0,1068), choć zmniejsza błąd końcowy o 13–18%.
  Kompensacja liczona dla pozycji docelowej jest w trakcie ruchu błędna (ramię jest gdzie indziej), a polityka w 600 krokach
  nie nauczyła się jej korygować; w stanie ustalonym pomaga.
  Audyt: (1) jedno ramię, jedno okno, lr polityki nie strojone; (2) werdykt z krótszego budżetu, zgodnie z prerejestracją —
  dłuższy budżet (2000 kroków) daje ten sam obraz; (3) wyłącznie symulacja.
Werdykt: ODRZUCONE  (Decyzja pętli: DISCARD — zasada kolejności nie jest „wspólną zasadą”)
  W sterowaniu kolejność podania podpowiedzi nie ma znaczenia (różnica 0,1%), a sama podpowiedź w tej postaci szkodzi w trakcie
  ruchu. Zasada z Iteracji 59 pozostaje własnością podpowiedzi statystycznej na wyjściu modelu językowego.
Następne pytanie: trwałość efektu kolejności w modelu językowym przy dłuższym treningu (Iteracja 62, w toku).
```

```text
Iteracja: 62 | Domena: LLM / dynamika uczenia (cel v4, tor A z Pętli Zewnętrznej nr 13) | Sprzęt: M1 Max MPS; równa liczba kroków (obciążenie maszyny bez wpływu na wynik)
  (scripts/run_iter62.sh → logs/f62_*)
Oś przełomu & Mechanizm: trwałość efektu kolejności z Iteracji 59 — te same dwa warianty (priorytet zliczeń na wyjściu od kroku 0
  wobec włączanego w krokach 600–1000) przy treningu 3× dłuższym: 6000 kroków, 49 M tokenów.
Kotwica problemu & Odrzucone ukryte założenie: że wariant „od początku” jest tylko wolniejszy i przy dłuższym treningu dogoni
  (moje przewidywanie zapisane przed pomiarem: różnica zmaleje do 0,03–0,05).
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, metryka okien 128, 4 warstwy d = 96, AdamW, wsad 64 [VERIFIED]:
                                              po 2000 krokach   po 4000   po 6000 (seedy 0/1/2)          średnia   sam pień
      P0: priorytet od kroku 0 (lr 0,004)     2,0508            2,0095    1,9879 / 1,9974 / 1,9947        1,9933    7,31–7,46
      PA: włączany w krokach 600–1000 (lr 0,008)   1,9825       1,8871    1,8536 / 1,8632 / 1,8419        1,8529    5,62–5,94
      różnica P0 − PA                         0,068             0,122     —                               0,140
      PAp: okno 1800–3000 (lr 0,008, seed 0)  —                 1,8742    1,8334                          —         4,19
      strojenie (seed 0, po 6000): P0 lr 0,008 → 1,9978; PA lr 0,004 → 1,8864
  Pełna separacja seedów na każdym punkcie krzywej. Różnica ROŚNIE z długością treningu: 0,068 → 0,122 → 0,140.
  Odniesienia z wcześniejszych iteracji: sama sieć (bez tablic) 1,950 po 41 M tokenów i 1,846 po 95 M; tablice uczone + Muon
  1,739 po 41 M. PA po 49 M tokenów (1,853) dorównuje samej sieci po 95 M — bez żadnych uczonych tablic; P0 (1,993) jest od samej
  sieci GORSZY.
Artefakty Inżynieryjne & Testy (Full Dev): bez zmian w kodzie (harmonogram z Iteracji 59); 73 testy szybkie.
Dowód / Literatura / Kod [etykiety]: prerejestracja 71b20d4 [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H62 (P0 − PA ≥ 0,04 z pełną separacją → efekt trwały; < 0,015 → przejściowy): 0,140; najgorszy seed PA 1,8632 < najlepszy
  seed P0 1,9879 → TAK. Moje przewidywanie (0,03–0,05) było błędne co do kierunku zmiany.
  Audyt: (1) lr nie tłumaczy: P0 przy lr 0,008 daje 1,9978, PA przy lr 0,004 daje 1,8864 — każda kombinacja zachowuje przewagę
  ≥ 0,10; (2) lr sprawdzone tylko na dwóch wartościach na ramię; (3) okno 600–1000 nie jest optymalne — późniejsze, proporcjonalne
  okno 1800–3000 dało 1,8334 (jeden seed); (4) wynik „od początku” po 49 M tokenów jest gorszy niż sama sieć bez priorytetu po
  41 M (1,993 wobec 1,950): poprawna podpowiedź podana od pierwszego kroku trwale SZKODZI; (5) jeden korpus, jeden rozmiar modelu.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP; tor A kontynuowany)
  Model uczony od pierwszego kroku z gotową podpowiedzią statystyczną nie jest wolniejszy, tylko utyka: po 6000 kroków przegrywa
  o 0,14 bpb z modelem, który dostał tę samą podpowiedź po 600–1000 kroków samodzielnej nauki, i różnica rośnie z czasem treningu.
Następne pytanie: co dokładnie tworzy pułapkę — obecność gotowej treści od kroku 0, czy to, że jest od razu w pełni włączona?
  (wagi mieszania startujące od zera; Iteracja 63).
```

```text
Iteracja: 63 | Domena: LLM / dynamika uczenia (cel v4, tor A) | Sprzęt: M1 Max MPS; równa liczba kroków
  (--mix_zero, zapis mix_bias w krzywej; scripts/run_iter63.sh → logs/g63_*)
Oś przełomu & Mechanizm: co tworzy pułapkę z Iteracji 59/62 — priorytet zliczeń jest obecny od kroku 0, ale wagi mieszania
  startują od zera, więc model sam decyduje, kiedy i jak mocno go włączyć.
Kotwica problemu & Odrzucone ukryte założenie: że wystarczy „miękki start” (jak przy pamięci wejściowej w Iteracji 60), żeby
  uniknąć pułapki, bez jawnego opóźnienia.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, metryka okien 128, 4 warstwy d = 96, 2000 kroków [VERIFIED]:
                                                        val bpb (seedy 0/1/2)       średnia   sam pień
      P0z: priorytet od kroku 0, wagi mieszania od zera (lr 0,004)   2,0476 / 2,0528 / 2,0527    2,0510    7,89–7,91
          strojenie (seed 0): lr 0,008 → 2,0560
      odniesienia z Iteracji 59: P0 (wagi mieszania włączone od kroku 0) 2,0482; PA (jawne opóźnienie 600–1000) 1,9674
  Przebieg średniej wagi mieszania: 0 → 0,15 (krok 250) → 0,30 (krok 500) → 0,35 (koniec); val bpb po 250 krokach już 2,17–2,18.
  Model włącza podpowiedź w ciągu pierwszych 250–500 kroków, bo natychmiast obniża to stratę.
Artefakty Inżynieryjne & Testy (Full Dev): opcja --mix_zero; średnia waga mieszania zapisywana w krzywej; 73 testy szybkie.
Dowód / Literatura / Kod [etykiety]: prerejestracja 718dc64 [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H63 (P0z ≤ 1,9982 z separacją → wystarczy start od zera; ≥ 2,0382 → odrzucone): 2,0510 — nawet minimalnie gorzej niż P0 →
  ODRZUCONE, zgodnie z przewidywaniem zapisanym przed pomiarem.
  Audyt: (1) odniesienia P0 i PA z biegów sprzed kilku godzin przy tych samych ustawieniach i równej liczbie kroków;
  (2) jedna parametryzacja mieszania (liniowa po logarytmie liczności); (3) 2000 kroków.
Werdykt: ODRZUCONE  (Decyzja pętli: KEEP wniosku — potrzebne jest JAWNE opóźnienie)
  Start wag mieszania od zera nie chroni: zostawiony sam sobie model zachłannie włącza gotową podpowiedź w pierwszych setkach
  kroków i ląduje w tej samej pułapce. To odróżnia ten przypadek od pamięci wejściowej z Iteracji 60 i pokazuje, że pułapka
  jest skutkiem zachłannego spadku straty, a nie inicjalizacji.
Następne pytanie: czy efekt utrzymuje się przy 5× większym modelu (d = 240) — Iteracja 64.
```

```text
Iteracja: 64 | Domena: LLM / dynamika uczenia (cel v4, tor A) | Sprzęt: M1 Max MPS; równa liczba kroków
  (scripts/run_iter64.sh + dwa biegi domykające siatkę → logs/h64_*)
Oś przełomu & Mechanizm: skalowanie pułapki gotowej podpowiedzi — te same dwa warianty co w Iteracji 59 (priorytet zliczeń
  na wyjściu od kroku 0 wobec włączanego w krokach 600–1000) na modelu 5× większym: 4 warstwy, d = 240.
Kotwica problemu & Odrzucone ukryte założenie: że efekt jest artefaktem bardzo małego modelu (d = 96, 0,44 M wag w blokach).
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, metryka okien 128, AdamW, wsad 64, 2000 kroków [VERIFIED]:
                                              val bpb (seedy 0/1/2)       średnia   sam pień    strojenie lr (seed 0)
      P0: priorytet od kroku 0 (lr 0,002)     2,0331 / 2,0359 / 2,0371    2,0354    7,83–8,00   0,001 → 2,0422; 0,002 → 2,0331; 0,004 → 2,0722
      PA: włączany w krokach 600–1000 (lr 0,004)   1,8513 / 1,8663 / 1,8582   1,8586  4,55–4,57   0,002 → 1,9171; 0,004 → 1,8513; 0,008 → 2,0207
  Różnica P0 − PA = 0,177 (przy d = 96 i tej samej liczbie kroków: 0,081). Optimum lr wewnątrz siatki w obu ramionach.
  Odniesienia przy d = 240 i 2000 krokach: sama sieć bez tablic 1,9018 (Iteracja 26); tablice uczone z osobnym lr ok. 1,827
  (Iteracja 32). P0 jest o 0,13 GORSZY od samej sieci; PA o 0,04 lepszy i 0,03 od tablic uczonych.
  Czas biegu 276–295 s; pamięć modelu 5,8 MB (16 bitów) + tablice zliczeń (dane, nie parametry).
Artefakty Inżynieryjne & Testy (Full Dev): bez zmian w kodzie; 73 testy szybkie.
Dowód / Literatura / Kod [etykiety]: prerejestracja 04caca3 [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H64 (P0 − PA ≥ 0,05 z pełną separacją; odrzucenie przy < 0,015): 0,177; najgorszy seed PA 1,8663 < najlepszy seed P0 2,0331 → TAK.
  Zgodne z kierunkiem przewidywania (utrzyma się), ale wielkość przekroczyła mój zakres 0,05–0,10.
  Audyt: (1) siatki lr domknięte z obu stron dodatkowymi biegami; (2) okno 600–1000 nie strojone dla tego modelu; (3) 2000 kroków —
  trwałość przy d = 240 nie była mierzona (przy d = 96 różnica rosła z długością treningu); (4) nadal mały model w skali bezwzględnej
  i jeden korpus; (5) to nie rekord: tablice uczone gradientem są o 0,03 lepsze od PA.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP; pakiet eskalacji przygotowany w deploy/prior_order/)
  Pułapka gotowej podpowiedzi nie jest artefaktem małego modelu: przy 5× większym modelu strata z podania jej od pierwszego kroku
  jest ponad dwukrotnie większa (0,177 bpb), a model z podpowiedzią od początku wypada gorzej niż model bez żadnej podpowiedzi.
Następne pytanie: czy to samo dzieje się przy modelach i korpusach, na których naprawdę używa się priorytetów n-gramowych
  (dziesiątki milionów parametrów, tokeny zamiast bajtów) — poza zasięgiem laptopa; lokalnie: okno włączenia i uczone tablice na wyjściu.
```

```text
Iteracja: 66 | Domena: LLM / dynamika uczenia (cel v4, tor A; operator GitHub & arXiv Mining z Pętli Zewnętrznej nr 14) | Sprzęt: M1 Max MPS; równa liczba kroków
  (--prior_floor, --count_interp; scripts/run_iter66.sh → logs/j66_*)
Oś przełomu & Mechanizm: kontrola po przeglądzie literatury — czy pułapka gotowej podpowiedzi (Iteracje 59, 62, 64) jest skutkiem
  postaci mojego priorytetu (iloczyn czterech haszowanych tablic z ostrym wygładzaniem, zdolny do silnego „weta”), a nie kolejności.
Kotwica problemu & Odrzucone ukryte założenie: że mój wynik przeczy literaturze w ogóle. Prace [REPORTED]: NGRAMRES (2022) — 5-gram
  Knesera–Neya dodany do logitów od początku treningu, zysk 0,7–0,9 perpleksji na Wikitext-103; Cold Fusion (2018); „A Natural Bias
  for Language Generation Models” (2023, priorytet unigramowy w obciążeniu wyjścia) — wszystkie raportują korzyść z priorytetu od początku.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, metryka okien 128, 4 warstwy d = 96, 2000 kroków, 3 seedy [VERIFIED]:
                                                    P0: od kroku 0 (lr 0,004)     PA: kroki 600–1000 (lr 0,008)    różnica   waga mieszania na końcu
      V1: priorytet tylko z rzędu 2                 2,3579 / 2,3730 / 2,3504      2,1138 / 2,0895 / 2,0808         0,266     0,95–0,96 / 0,91–0,92
      V2: cztery rzędy, log-prawdop. ≥ −6           2,0239 / 2,0318 / 2,0259      1,9505 / 1,9478 / 1,9431         0,080     0,58 / 0,52–0,53
      odniesienie: cztery rzędy bez ograniczenia (Iteracja 59)   2,0482            1,9674                           0,081     0,35 / —
  Sama sieć bez priorytetu: 2,1225. Przy priorytecie z samego rzędu 2 wariant „od początku” jest od niej gorszy o 0,24.
  Pomiar pomocniczy (same statystyki, bez sieci): średnia geometryczna czterech rzędów 2,387 bpb; sam rząd 6 — 3,750 (kolizje haszy
  przy 2^16 wierszy); wygładzanie interpolowane 3,54–3,72 — z tych tablic nie da się zbudować pojedynczego dobrze wygładzonego n-gramu.
Artefakty Inżynieryjne & Testy (Full Dev): --prior_floor; --count_interp (nieudana kontrola, zostaje udokumentowana z testem);
  74 testy szybkie.
Dowód / Literatura / Kod [etykiety]: prerejestracja 7662470 [VERIFIED]; streszczenia prac przez Lacuna [REPORTED] — pełnych tekstów
  nie czytałem.
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H66 (w obu wariantach P0 − PA ≥ 0,04 z separacją → nie zależy od postaci priorytetu; w obu < 0,015 → artefakt): V1 0,266, V2 0,080,
  separacja w obu → TAK. Moje przewidywanie co do V1 (0,02–0,04) było błędne: przy słabszym, czystszym priorytecie różnica jest
  największa.
  Audyt: (1) lr nie strojone osobno dla wariantów (P0 w V1 mógłby zyskać przy innym lr, ale 0,27 to dużo więcej niż typowy zysk
  ze strojenia); (2) wszystkie warianty to nadal haszowane zliczenia z uczonymi wagami mieszania — nie odtworzyłem modelu
  Knesera–Neya ze stałą wagą jak w NGRAMRES; (3) rozbieżność z literaturą pozostaje niewyjaśniona: kandydaci to skala (tam tokeny,
  modele 100 M+, pełne epoki), stała zamiast uczonej wagi priorytetu i jakość wygładzania.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP; rekomendacja eskalacji przywrócona z zastrzeżeniem)
  Pułapka nie jest skutkiem kolizji haszy ani silnego „weta”: występuje przy priorytecie z samego rzędu 2 (różnica 0,27) i przy
  priorytecie z ograniczonym wetem (0,08). Dlaczego opublikowane prace widzą korzyść z priorytetu od początku, a ja stratę —
  tego lokalnie nie rozstrzygnę.
Następne pytanie: trwałość przy d = 240 (Iteracja 65, w toku); potem stała waga priorytetu zamiast uczonej (najbliższe NGRAMRES,
  co da się tu odtworzyć).
```

```text
Iteracja: 67 | Domena: LLM / dynamika uczenia (cel v4, tor A) | Sprzęt: M1 Max MPS; równa liczba kroków
  (--mix_fixed; scripts/run_iter67.sh → logs/k67_*)
Oś przełomu & Mechanizm: kontrola najbliższa pracy NGRAMRES, jaką da się tu odtworzyć — waga priorytetu zliczeń jest STAŁYM
  hiperparametrem (wagi mieszania zamrożone, łączna waga α rozłożona równo na cztery rzędy), a nie parametrem uczonym.
Kotwica problemu & Odrzucone ukryte założenie: że pułapka powstaje dlatego, że model sam podkręca wagę gotowej podpowiedzi
  (Iteracja 63), i że stała waga jej zapobiega — co tłumaczyłoby rozbieżność z literaturą.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, metryka okien 128, 4 warstwy d = 96, 2000 kroków [VERIFIED]:
                              P0: od kroku 0 (lr 0,004)       PA: kroki 600–1000 (lr 0,008)     różnica   sam pień P0 / PA
      α = 1,0 (3 seedy)       2,1191 / 2,1175 / 2,1209        1,9736 / 1,9654 / 1,9604          0,153     5,73–5,80 / 4,19–4,38
      α = 0,5 (1 seed)        2,1511                          2,0162                            0,135     2,93 / 2,52
      odniesienia: wagi uczone (Iteracja 59) 2,0482 / 1,9674 (różnica 0,081); sama sieć 2,1225; same statystyki przy α = 1: 2,387
  Przy stałej wadze wariant „od początku” (2,119) nie zyskuje nad samą siecią NIC, a wariant opóźniony daje to samo co przy
  wagach uczonych (1,967).
Artefakty Inżynieryjne & Testy (Full Dev): --mix_fixed (zamrożone wagi mieszania); 74 testy szybkie.
Dowód / Literatura / Kod [etykiety]: prerejestracja 08e1724 [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H67 (P0 − PA ≥ 0,04 z separacją → pułapka nie zależy od uczenia wagi; < 0,015 → przy stałej wadze pułapki nie ma): 0,153,
  separacja pełna → TAK, zgodnie z przewidywaniem; wielkość większa niż przy wagach uczonych.
  Audyt: (1) lr nie strojone dla stałej wagi; (2) α na dwóch wartościach; (3) to nadal haszowane zliczenia na bajtach — różnic
  skali, tokenizacji i jakości wygładzania względem NGRAMRES nie usunąłem.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP)
  Stała waga priorytetu nie usuwa pułapki, tylko ją pogłębia (0,153 zamiast 0,081). Żadna z trzech lokalnych prób wyjaśnienia
  rozbieżności z literaturą (ostrość priorytetu, kolizje haszy, uczona waga) jej nie tłumaczy; zostaje skala i rodzaj danych.
Następne pytanie: trwałość przy d = 240 (Iteracja 65, kończy się liczyć), potem synteza.
```

```text
Iteracja: 65 | Domena: LLM / dynamika uczenia (cel v4, tor A) | Sprzęt: M1 Max MPS; równa liczba kroków (dwa zadania naraz na GPU — bez wpływu na wynik)
  (scripts/run_iter65.sh → logs/i65_*)
Oś przełomu & Mechanizm: czwarty róg tabeli skalowania pułapki — większy model (4 warstwy, d = 240) i dłuższy trening (6000 kroków) naraz.
Kotwica problemu & Odrzucone ukryte założenie: że przy większym modelu dłuższy trening zniweluje różnicę.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, metryka okien 128, AdamW, wsad 64, lr z domkniętych siatek Iteracji 64 [VERIFIED]:
                                              po 2000 krokach   po 4000   po 6000 (seedy 0/1/2)          średnia   sam pień
      P0: priorytet od kroku 0 (lr 0,002)     2,0416            1,9837    1,9536 / 1,9510 / 1,9581        1,9542    7,02–7,17
      PA: włączany w krokach 600–1000 (lr 0,004)   1,8864       1,7782    1,7342 / 1,7368 / 1,7353        1,7354    4,27–4,38
      różnica P0 − PA                         0,155             0,206     —                               0,219
  Tabela skalowania (różnica P0 − PA na końcu treningu, po 3 seedy, pełna separacja wszędzie):
                    2000 kroków              6000 kroków
      d = 96        0,081 (2,048 / 1,967)    0,140 (1,993 / 1,853)
      d = 240       0,177 (2,035 / 1,859)    0,219 (1,954 / 1,735)
  Czas biegu 20–25 min (dwa zadania naraz na GPU).
  Bieg informacyjny (1 seed, dopisany po werdykcie): okno 1800–3000 zamiast 600–1000 → 1,7098 po 6000 krokach
  (okno 600–1000, ten sam seed: 1,7342).
Artefakty Inżynieryjne & Testy (Full Dev): bez zmian w kodzie; 74 testy szybkie.
Dowód / Literatura / Kod [etykiety]: prerejestracja 8f12018 [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H65 (P0 − PA ≥ 0,147 z pełną separacją; odrzucenie przy < 0,09): 0,219; najgorszy seed PA 1,7368 < najlepszy seed P0 1,9510 → TAK,
  zgodnie z przewidywaniem (≥ 0,18).
  Audyt: (1) lr strojone przy 2000 krokach, nie przy 6000; (2) przyrost różnicy zwalnia (0,155 → 0,206 → 0,219 w tych biegach) —
  nie wiem, czy dalej rośnie, czy się wysyca; (3) jeden korpus, okna 128; (4) bieg z oknem 1800–3000 (informacyjny) dopisany osobno.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP)
  We wszystkich czterech rogach tabeli (model × długość treningu) priorytet podany od kroku 0 przegrywa z podanym później,
  a różnica rośnie w obu kierunkach: z rozmiarem modelu i z długością treningu.
Następne pytanie: mechanizm (Iteracja 68).
```

```text
Iteracja: 68 | Domena: LLM / dynamika uczenia (cel v4, tor A) | Sprzęt: M1 Max MPS; równa liczba kroków
  (--probe_steps w scripts/lm.py; scripts/run_iter68.sh → logs/l68_*; modele w data/ckpt68/)
Oś przełomu & Mechanizm: bezpośredni pomiar tego, co dotąd było interpretacją — ile informacji o następnym bajcie jest liniowo
  dostępne w stanach pnia. Cały wytrenowany model zamrożony; nowa głowica liniowa uczona od zera przez 500 kroków BEZ priorytetu.
Kotwica problemu & Odrzucone ukryte założenie: że wynik „samego pnia” (ok. 8 bpb z własną głowicą) dowodzi braku cech —
  dowodzi tylko, że głowica nauczyła się reszty; informacja mogła być w stanach.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, metryka okien 128, 4 warstwy d = 96, 2000 kroków, 3 seedy [VERIFIED]:
                                              wynik modelu (seedy)        średnia   sonda na pniu (seedy)       średnia
      N: sama sieć, bez priorytetu            2,1318 / 2,1104 / 2,1059    2,1160    2,1389 / 2,1218 / 2,1177    2,1261
      PA: priorytet włączany w krokach 600–1000   1,9719 / 1,9670 / 1,9633   1,9674  2,9023 / 2,8881 / 2,8442    2,8782
      P0: priorytet od kroku 0                2,0466 / 2,0496 / 2,0492    2,0485    3,7643 / 3,7783 / 3,7860    3,7762
  Sonda dla samej sieci odtwarza jej własny wynik (2,126 wobec 2,116) — pomiar jest wiarygodny.
  Różnica sonda(P0) − sonda(PA) = 0,898; sonda(PA) − sonda(N) = 0,752.
Artefakty Inżynieryjne & Testy (Full Dev): tryb sondy (--load + --probe_steps): zamrożenie, nowa głowica, ocena bez priorytetu;
  74 testy szybkie.
Dowód / Literatura / Kod [etykiety]: prerejestracja 70bcb86 [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H68 (sonda(P0) − sonda(PA) ≥ 0,30 z pełną separacją; odrzucenie przy |różnicy| < 0,10): 0,898; separacja pełna → TAK.
  Przewidywanie co do kierunku trafne; co do wielkości sondy PA nie (spodziewałem się ok. 2,3, wyszło 2,88).
  Audyt: (1) sonda liniowa z ostatniej warstwy — informacja nieliniowa lub w niższych warstwach nie jest mierzona;
  (2) 500 kroków sondy dla wszystkich; (3) pień PA też traci dużo informacji względem samej sieci (2,88 wobec 2,13): po włączeniu
  priorytetu przestawia się na resztę — różnica między PA i P0 jest ilościowa, nie „ma cechy / nie ma cech”.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP)
  Pień uczony z podpowiedzią od pierwszego kroku niesie o 0,9 bpb mniej liniowo dostępnej informacji o następnym bajcie niż pień,
  który dostał ją później (3,78 wobec 2,88; sama sieć 2,13). Interpretacja „cechy nie powstają” ma teraz bezpośredni pomiar,
  z poprawką: także pień wariantu opóźnionego oddaje część informacji, tylko dużo mniej.
Następne pytanie: synteza (Pętla Zewnętrzna nr 15).
```

```text
Iteracja: 69 | Domena: LLM (cel v4, domknięcie toru A; bramka nowości: ZNANE co do składników — inżynieria przepisu) | Sprzęt: M1 Max MPS, maszyna nieobciążona (kontrola dryfu na końcu)
  (okno priorytetu jako ułamek budżetu czasu w train_lm; scripts/run_iter69.sh → logs/m69_*)
Oś przełomu & Mechanizm: praktyczna wartość wyniku z Iteracji 59–68 — priorytet zliczeń włączany późno jako darmowy zamiennik
  albo dodatek do uczonych tablic n-gramów w najlepszym przepisie pod zegarem (1 warstwa d = 96, Muon, wsad 256), przy równym czasie.
Kotwica problemu & Odrzucone ukryte założenie: że zasada z toru A przekłada się na lepszy przepis treningu.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, metryka okien 128, 103,9 s czasu treningu, lr strojone
  w każdym ramieniu, 3 seedy [VERIFIED]:
                                                  val bpb (seedy)              średnia   kroki        ms/krok    lr (seed 0)
      R0: bez tablic                              2,2771 / 2,2752 / 2,2782     2,2768    1602–1603    65         0,032 → 2,277; 0,064 → 2,279
      R1: tablice uczone na wejściu (przepis)     1,7667 / 1,7732 / 1,7833     1,7744    1276–1377    76–81      0,032 → 1,776; 0,064 → 1,767; 0,128 → 1,776
      R2: priorytet zliczeń włączany w 30–50%     2,0292 / 2,0295 / 2,0296     2,0294    958–978      106–109    0,032 → 2,030; 0,064 → 2,029; 0,128 → 2,039
      R3: tablice uczone + priorytet późno        1,8016 / 1,8034 / 1,8087     1,8046    839–848      123–124    0,032 → 1,812; 0,064 → 1,802; 0,128 → 1,802; 0,256 → 1,814
  Kontrola dryfu: R1 powtórzony na końcu kolejki 1,7745 (1258 kroków) — zgodny z R1 i z Iteracją 52 (1,7737).
  Priorytet kosztuje: krok dłuższy o 35–55% (odczyt czterech wierszy po 256 liczb na pozycję), więc mniej kroków w budżecie.
  Pamięć modelu: R2 0,35 MB uczonych parametrów (tablice zliczeń to dane) wobec 50,7 MB w R1 (16 bitów).
Artefakty Inżynieryjne & Testy (Full Dev): --prior_ramp przyjmuje ułamki budżetu; 74 testy szybkie + 2 wolne (regresja domyślnej
  ścieżki sprawdzona 02:58).
Dowód / Literatura / Kod [etykiety]: prerejestracja c81896f [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H69a (R2 ≤ R1 + 0,02 → darmowy zamiennik; ≥ R1 + 0,08 → odrzucone): R2 − R1 = +0,255 → ODRZUCONE.
  H69b (R3 ≤ R1 − 0,02 z separacją → dodatek pomaga; ≥ R1 − 0,005 → odrzucone): R3 − R1 = +0,030 → ODRZUCONE.
  Oba zgodne z kierunkiem moich przewidywań (dla H69b spodziewałem się braku zysku, wyszła strata).
  Audyt: (1) czas kroku w ramionach stabilny (rozrzut ≤ 8%), kontrola dryfu czysta; (2) R0: lr na dolnym brzegu siatki — bez znaczenia
  dla werdyktów; (3) okno 30–50% niestrojone; (4) w R3 priorytet dubluje to, co tablice uczone już niosą, a kosztuje czas.
Werdykt: ODRZUCONE  (Decyzja pętli: DISCARD jako przepis; wynik toru A pozostaje wynikiem o dynamice uczenia)
  Przy równym czasie priorytet zliczeń włączany późno poprawia model bez tablic o 0,25 bpb, ale przegrywa z tablicami uczonymi
  o 0,26 i dodany do nich pogarsza wynik o 0,03, bo spowalnia krok. W najlepszym przepisie nie ma z niego pożytku.
Następne pytanie: czy pułapka dotyczy też innej gotowej podpowiedzi na wyjściu — głosów posortowanej pamięci (Iteracja 70).
```

```text
Iteracja: 70 | Domena: LLM / dynamika uczenia (cel v4, domknięcie toru A) | Sprzęt: M1 Max MPS; równa liczba kroków
  (sorted_out w src/models/lm.py; scripts/run_iter70.sh → logs/n70_*)
Oś przełomu & Mechanizm: ogólność pułapki — głosy posortowanej pamięci (skalarna waga na długość dopasowania, start od zera)
  dodawane wprost do logitów od kroku 0 wobec włączanych między 25% a 45% kroków; pień ma uczone tablice na wejściu.
Kotwica problemu & Odrzucone ukryte założenie: że każda gotowa podpowiedź na wyjściu tworzy pułapkę.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, arena strumieniowa, 1 warstwa d = 96 + tablice uczone, Muon,
  wsad 256, 700 kroków, pozycje 64–127 w ocenie ścisłej, 3 seedy [VERIFIED]:
                                              seedy 0/1/2                 średnia   z magazynem zamrożonym
      O0: głosy w logitach od kroku 0         1,5829 / 1,5826 / 1,5846    1,5834    1,682–1,684
      OL: głosy włączane w 25–45% kroków      1,5790 / 1,5797 / 1,5825    1,5804    1,674–1,678
      odniesienie (Iteracja 60): głosy na WEJŚCIU od początku              1,4825    1,630–1,636
  Różnica O0 − OL = 0,0030 (pary: 0,0039 / 0,0029 / 0,0021 — znak stały, wielkość znikoma).
  Głosy na wyjściu są o 0,10 bpb gorsze niż te same głosy na wejściu; krok szybszy (85 ms wobec ok. 120).
Artefakty Inżynieryjne & Testy (Full Dev): tryb sorted_out z testem (różnica logitów = dokładnie głosy); 75 testów szybkich.
Dowód / Literatura / Kod [etykiety]: prerejestracja 96ce589 [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H70 (O0 − OL ≥ 0,02 z separacją → pułapka także dla pamięci na wyjściu; < 0,005 → odrzucone): 0,0030 → ODRZUCONE, zgodnie
  z przewidywaniem.
  Audyt: (1) to inna sytuacja niż w Iteracji 59 — pień ma tu uczone tablice wejściowe, które niosą łatwe statystyki, a wagi głosów
  startują od zera; wynik ogranicza zasięg pułapki, nie obala jej; (2) jedno okno, lr nie strojone, 700 kroków.
Werdykt: ODRZUCONE  (Decyzja pętli: DISCARD; tor A zamknięty)
  Głosy pamięci dodane do wyjścia nie tworzą pułapki w tej konfiguracji (różnica 0,003) i są po prostu słabsze niż na wejściu.
  Pułapka z Iteracji 59–68 pozostaje własnością gotowych statystyk zliczeń podanych w pełni od pierwszego kroku gołemu pniowi.
Następne pytanie: nowe hipotezy (BROADEN) — z bramką nowości szukającą także pod nazwami zjawisk ogólnych.
```

```text
Iteracja: 71 | Domena: LLM (cel v4, BROADEN) | Sprzęt: M1 Max MPS; równa liczba kroków
  (ByteLM.bag, train_lm(bag=...), flaga --bag; scripts/run_iter71.sh, run_iter71b.sh → logs/s71_*)
Oś przełomu & Mechanizm: obliczenia. Tymczasowa faza „worków bajtów” (superpozycja, za „Token Superposition”, NeurIPS 2026,
  i „Patch-Level Training”, ICLR 2025 [REPORTED: 2–2,5× mniej obliczeń przy 3–10 mld parametrów]): przez pierwsze 30% kroków
  wejściem pozycji jest średnia s kolejnych bajtów (okno 129·s bajtów, ciąg w pniu nadal 128), celem każdy bajt następnego worka;
  potem zwykły trening. Wariant własny: w worku także wiersze tablic n-gramów (zachowują kolejność wewnątrz worka).
Kotwica problemu & Odrzucone ukryte założenie: że zysk z fazy zgrubnej, zgłoszony dla tokenów i dużych modeli, przenosi się
  na model bajtowy 1 MB z budżetem minut.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość): enwik8, okna 128, 4 warstwy d = 96, AdamW, wsad 64, 2000 kroków,
  seed 0 [VERIFIED]; val bpb:
      rodzina bez tablic (odniesienie: powtórka 2,1126; Iteracja 21: 2,1164 / 2,1268 / 2,1242)
        worki 4 bajty, wejście i cel (lr 0,016)                     2,3151   (gorzej o 0,20)
        tylko cel = 4 kolejne bajty; lr 0,004 / 0,008 / 0,016 / 0,032:  2,3761 / 2,2566 / 2,3032 / 2,7955   (najlepsze gorsze o 0,144)
      rodzina z tablicami n-gramów (odniesienie: powtórka 1,8962; Iteracja 21: 1,8954 / 1,8974 / 1,9249)
        worki 4 bajty; lr 0,008 / 0,016 / 0,032 / 0,064:            1,9109 / 1,9072 / 1,9099 / 3,80 (rozbieżny)   (najlepsze gorsze o 0,011)
        worki 8 bajtów (lr 0,032)                                    1,9958   (gorzej o 0,10)
  Krzywa (z tablicami, worki 4): krok 500 (w fazie worków, ocena zwykła) 4,64; krok 750 (150 zwykłych kroków po przełączeniu)
  2,2007 — odniesienie ma tyle po ok. 300 krokach; na końcu 1,9099 = poziom odniesienia z kroku 1750. Faza 600 kroków worków
  była więc warta ok. 350 zwykłych kroków. Bez tablic: wynik końcowy 2,3151 jest gorszy niż odniesienie po ok. 1050 krokach —
  faza worków nie tylko nie pomogła, ale zostawiła trwałą stratę.
  Czas kroku: zwykły 51 ms (bez tablic) / 62 ms (z tablicami); w fazie worków 60–64 / 76–77 ms (s = 4) i 97–99 ms (s = 8).
  Dane: w fazie worków model czyta s razy więcej bajtów na krok (zysk byłby „na obliczenia”, nie „na dane”).
Artefakty Inżynieryjne & Testy (Full Dev): tests/test_bag.py (worek niezależny od kolejności w środku; bag = 1 to dokładnie zwykły
  model; trening z fazą worków kończy jako zwykły model bajtowy); 77 testów szybkich.
Dowód / Literatura / Kod [etykiety]: prerejestracja 47b4897 [VERIFIED]; bramka nowości: CZĘŚCIOWO ZNANE (mechanizm opublikowany
  dla tokenów; wersji bajtowej z n-gramami w worku nie znalazłem) [REPORTED + INFERRED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H71 (jakiekolwiek ramię lepsze od odniesienia o ≥ 0,02 na 3 seedach → potwierdzone; żadne lepsze o ≥ 0,005 także po lr × 0,5 i × 2
  → odrzucone): żadne ramię nie jest lepsze; najbliższe (tablice, worki 4) gorsze o 0,011 → ODRZUCONE.
  Audyt: (1) kontrola dryfu w porządku (powtórki odniesień 2,1126 i 1,8962 wobec 2,1164 i 1,8954 z Iteracji 21);
  (2) optimum lr najlepszych ramion leży wewnątrz siatki (dodałem po jednym biegu poniżej × 0,5, bo oba optima wypadły na krawędzi);
  (3) moje przewidywanie dla ramion bez tablic było za łagodne (0,03–0,12; wyszło 0,14–0,20), dla ramienia z tablicami trafne
  („lekko gorzej”); (4) wariant „tylko cel” w publikacji POMAGA, tu szkodzi o 0,14 — cel wielobajtowy uczy głowicę średniej z czterech
  rozkładów, której potem trzeba się oduczyć; (5) n-gramy w worku zmniejszają stratę z 0,20 do 0,011 — to potwierdza, że brak
  kolejności w worku bajtów jest główną przyczyną straty, ale zysku nadal nie ma; (6) harmonogram lr (kosinus po wszystkich krokach)
  daje fazie powrotu mniejsze lr niż początkowi zwykłego treningu — nie rozdzielałem tego wpływu; (7) jeden seed, jedno r = 0,3,
  s = 4 i 8; worek 4 bajtów to około jednego tokenu, odpowiednik publikacji (4–8 tokenów) to 16–32 bajty — przy wyniku dla s = 8
  (−0,10) nie widzę powodu, by to liczyć.
Werdykt: ODRZUCONE  (Decyzja pętli: DISCARD; trzecie odrzucenie z rzędu → Pętla Zewnętrzna nr 16)
  W tej skali (model bajtowy 1 MB, 2000 kroków) tymczasowa faza worków pogarsza wynik przy równej liczbie kroków i równym koszcie
  pnia. Nie przeczy to publikacji (tokeny, modele 270 mln–10 mld) — ogranicza jej zasięg od dołu.
Następne pytanie: Pętla Zewnętrzna nr 16 — trzeci raz z rzędu wczesna „pomoc” (podpowiedź, cel zgrubny) szkodzi w tej skali.
```

```text
Iteracja: 72 | Domena: LLM (cel v4; kalibracja nowej areny po Pętli Zewnętrznej nr 16) | Sprzęt: M1 Max MPS
  (src/eval/blimp_eval.py — nowy zamrożony ewaluator; scripts/build_babylm.py, blimp_ngram.py, run_iter72.sh → logs/b72_*, blimp_ngram.json)
Oś przełomu & Mechanizm: dane i jakość. Nowa miara: trafność na parach minimalnych BLiMP (67 zestawów, 59 875 par, 50% = losowo)
  po nauce na 10 mln słów (BabyLM 2026 Strict-Small, 54,4 MB; trening = pierwsze 95%).
Kotwica problemu & Odrzucone ukryte założenie: że bity na bajt wystarczą jako miara jakości modelu językowego uczonego od zera.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość) [VERIFIED]:
                                                        val bpb (seedy 0/1/2)        BLiMP makro % (seedy 0/1/2)    średnia
  klasyka: słowny n-gram, rzędy ≤ 1 / 2 / 3 / 4 / 5     —                            51,0 / 54,6 / 55,8 / 56,0 / 56,0   (zliczanie 30 s)
  B: 4 warstwy d = 96, 2000 kroków, lr 0,008            2,0224 / 2,0255 / 2,0293     50,93 / 51,96 / 51,46          51,45
  T: B + tablice n-gramów, lr 0,032                     1,8604 / 1,8633 / 1,8670     54,23 / 54,32 / 53,64          54,06
  R: przepis pod zegarem (1 warstwa + tablice + Muon,
     wsad 256), 104 s; kroki 1418 / 1277 / 1290         1,7277 / 1,7330 / 1,7358     58,13 / 57,39 / 57,25          57,59
  B, 6000 kroków (seed 0)                               1,8660                       53,46
  T, 6000 kroków (seed 0)                               1,7751                       55,60
  lr (seed 0; wybór wg val bpb, optimum wewnątrz siatki): B 0,004 / 0,008 / 0,016 / 0,032 → 2,0986 / 2,0224 / 2,0371 / 2,1108
     (BLiMP 52,0 / 50,9 / 51,9 / 51,9); T 0,016 / 0,032 / 0,064 → 1,8661 / 1,8604 / 1,9036 (BLiMP 53,3 / 54,2 / 53,7)
  PPMd rzędu 16 (pełny kontekst) na tym korpusie: 1,6083 bpb; rzędu 6: 1,7741.
  Dolne odniesienie „wybierz krótsze zdanie”: 31,1% (remisy długości 35,7%; z remisem jako pół punktu 48,9%); model przed treningiem
  ok. 47% (próbka). Ocena BLiMP trwa 13–36 s; 25 ze 119 750 zdań uciętych do 128 bajtów.
  Prosta przez 5 konfiguracji (B, T, B6000, T6000, R): BLiMP ≈ 91,1 − 19,8 · bpb, korelacja −0,965, reszty od −0,7 do +0,8 pkt proc.
  Po dziedzinach (seed 0, B → T → R): morfologia 53 → 56 → 65; składnia 50 → 54 → 56; semantyka 41 → 47 → 49. Zyski R pochodzą
  głównie ze zgody lokalnej (zgoda określnik–rzeczownik 53–54 → 83–88%); zgoda przez wtrącenie i „wyspy” są poniżej 50% i nie rosną.
Artefakty Inżynieryjne & Testy (Full Dev): ewaluator z sumą kontrolną w FROZEN.sha256; tests/test_blimp.py (zgodność z ręczną sumą
  log-prawdopodobieństw, także z tablicami; model wybiera zdanie widziane w treningu); 79 testów szybkich.
Dowód / Literatura / Kod [etykiety]: prerejestracja 973a335 + poprawka typu liczbowego c48a23c przed pierwszym pomiarem [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H72a (arena użyteczna: każdy seed B ≥ 55%, rozstęp seedów ≤ 2 pkt, miara reaguje na trening): warunek pierwszy NIE spełniony
  (B ma 50,9–52,0% — prawie losowo); rozstęp 1,0 pkt — spełniony; reakcja na trening — spełniona (B6000 − B = +2,5 pkt; T − B = +2,6 pkt
  z pełną separacją). Warunki odrzucenia (B, T i R wszystkie < 53%) nie zaszły → NIEROZSTRZYGNIĘTE.
  H72b (tablice kupują kompresję, nie gramatykę): kurs wymiany z dłuższego treningu 16,2 pkt proc. na bit/bajt; przewidywany zysk
  tablic 2,62 pkt, rzeczywisty 2,61 pkt (stosunek 1,00 ≥ 0,8) → ODRZUCONE: tablice kupują gramatykę w tym samym kursie co dłuższy trening.
  Audyt: (1) moje przewidywania były w większości za wysokie (klasyka 62–68% → 56,0; B 56–62% → 51,5; R 58–64% → 57,6; trafne tylko
  B6000 − B); (2) biegi R pod zegarem zrobiły 1418 / 1277 / 1290 kroków w tym samym czasie — obciążenie maszyny zmieniało się
  o ok. 10%, więc R ma niepewność od zegara, nie tylko od seedu; (3) kurs wymiany r pochodzi z jednego seeda; (4) optimum lr rodziny B
  wypadło na krawędzi siatki, dołożyłem bieg przy 0,004 — optimum jest wewnątrz; (5) przepis R wygrywa z klasyką tylko o 1,6 pkt,
  a klasyka kosztuje 30 s zliczania bez gradientu; (6) metryka sumuje log-prawdopodobieństwa po bajtach — zdania poprawne są częściej
  dłuższe niż krótsze, więc długość nie pomaga modelowi.
Werdykt: NIEROZSTRZYGNIĘTE  (Decyzja pętli: ITERATE w nowej arenie; H72b osobno: ODRZUCONE)
  Miara gramatyczna reaguje na trening i ma rozdzielczość ok. 1 pkt proc., ale w tej skali modele leżą nisko (51–58%) i na jednej
  prostej z kompresją: około 20 pkt proc. trafności na każdy bit na bajt. Żadna z pięciu konfiguracji nie odstaje od prostej
  o więcej niż 0,8 pkt. Gramatyka jest tu produktem ubocznym kompresji, a zdobywana jest zgoda lokalna, nie zależności dalekie.
Następne pytanie: co wyprowadza model PONAD prostą (więcej gramatyki przy tej samej kompresji i tym samym czasie)? Pierwszy kandydat:
  abstrakcja przez zliczanie — klasy dystrybucyjne słów jako klucze tablic kontekstu (Iteracja 73).
```

```text
Iteracja: 73 | Domena: LLM (cel v4; arena gramatyczna) | Sprzęt: M1 Max MPS; równy czas ŁĄCZNY 103,9 s
  (src/data/words.py, ByteLM.wordkeys, --word_tables; scripts/run_iter73.sh → logs/w73_*)
Oś przełomu & Mechanizm: dane i jakość. Abstrakcja przez zliczanie: 128 klas dystrybucyjnych słów (skupienia wektorów sąsiedztwa,
  5,3 s, bez gradientu) jako haszowane klucze dodatkowych tablic wejściowych modelu bajtowego: klasy 1, 2 i 3 ostatnich zakończonych
  słów (c1, c2, c3) oraz tożsamość ostatniego słowa (w1). Klucze liczone z bajtów okna po stronie modelu (2,3 ms na wsad).
Kotwica problemu & Odrzucone ukryte założenie: że model musi sam, gradientem, odkrywać kategorie słów, których potrzebuje gramatyka.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość) [VERIFIED]: BabyLM 10 mln słów, BLiMP makro %, val bpb, kroki w budżecie:
                                              seed 0                 seed 1                 seed 2               średnia BLiMP
  R_ref (przepis z Iteracji 72)               57,77 / 1,7304 / 1372  57,98 / 1,7250 / 1441  57,35 / 1,7317 / 1362   57,70
  RWC (+ w1, c1, c2, c3)                      58,68 / 1,7420 /  829  58,09 / 1,7381 /  847  57,87 / 1,7437 /  816   58,21
  kontrola: te same tablice, klasy LOSOWE     55,77 / 1,7673 /  935* 56,36 / 1,7585 /  861  56,44 / 1,7567 /  878   56,19
  RC (+ c1, c2, c3)                           58,02 / 1,7431 /  905
  RW (+ w1)                                   57,69 / 1,7230 / 1200
  RWC przy lr 0,032 / 0,064 / 0,128 (seed 0)  57,29 / 58,68 / 57,91
  (* kontrola na seedzie 0 liczona dla wariantu RC; na seedach 1 i 2 dla RWC)
  Reszta od prostej z Iteracji 72 (91,07 − 19,78 · bpb): R_ref +0,93 / +1,03 / +0,53; RWC +2,07 / +1,40 / +1,29; klasy losowe −0,34 / +0,07 / +0,12.
  Koszt: cztery dodatkowe tablice wydłużają krok z ok. 74 do ok. 119 ms (−40% kroków w tym samym czasie); pamięć 101 MB wobec 51 MB.
  Po zestawach (średnia 3 seedów): 19 z 67 zestawów zmienia się o ≥ 5 pkt w obie strony (np. +22 imiesłowy nieregularne, +20 i +19 dwa
  zestawy licencjonowania i wiązania; −18 zakres „only”, −8 zgoda określnik–rzeczownik przez przymiotnik); mediana zmiany −0,2 pkt.
Artefakty Inżynieryjne & Testy (Full Dev): tests/test_words.py (tokeny; klucze przyczynowe i lokalne dla wiersza; pominięcie
  możliwie uciętego pierwszego słowa; klasy rozdzielają liczbę pojedynczą i mnogą; model sam liczy klucze, więc zamrożone ewaluatory
  działają bez zmian); 83 testy szybkie; sumy kontrolne src/eval/ zgodne.
Dowód / Literatura / Kod [etykiety]: prerejestracja 5fc80e2 [VERIFIED]; bramka: CZĘŚCIOWO ZNANE (modele klasowe 1992; klasy Browna
  a morfoskładnia 2019) [REPORTED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H73 na świeżych seedach 1 i 2: (i) zysk RWC nad R_ref +0,11 i +0,52 pkt (wymagane ≥ 2,0 w obu) — NIE; średni zysk 0,32 < 0,5 →
  warunek odrzucenia spełniony; (ii) reszta od prostej +1,40 i +1,29 (wymagane średnio ≥ 2,0) — NIE; (iii) przewaga nad klasami
  losowymi +1,73 i +1,43 (wymagane ≥ 1,0 w obu) — TAK. → ODRZUCONE.
  Audyt: (1) informacja w klasach jest prawdziwa — przy tym samym koszcie kroku klasy wyliczone biją losowe o 1,4–2,3 pkt we wszystkich
  trzech seedach i dają tę samą trafność co odniesienie przy 40% mniejszej liczbie kroków; przegrywa koszt czterech gęsto
  aktualizowanych tablic, nie sam pomysł; (2) seed 0 posłużył do wyboru ramienia (58,68) i jest zawyżony względem seedów 1–2 —
  dlatego kryteria liczone tylko na świeżych; (3) lr sprawdzone z obu stron, optimum wewnątrz; (4) biegi R_ref zrobiły 1362–1441
  kroków — rozrzut zegara ok. 6%; (5) moje przewidywania (RWC +2 do +4 pkt; reszta ≥ 2 z prawdopodobieństwem 35%) były za wysokie;
  trafne tylko dla kontroli losowej (poniżej odniesienia); (6) klasy zmieniają CO model umie (19 zestawów ±5 pkt), a nie ILE — sygnał,
  że średnia po 67 zestawach maskuje przeciwne ruchy.
Werdykt: ODRZUCONE  (Decyzja pętli: DISCARD w tej postaci)
  Tablice kluczowane klasami słów nie dają przy równym czasie ani 2 pkt zysku, ani wyjścia ponad prostą o 2 pkt. Klasy policzone
  zliczaniem niosą jednak informację gramatyczną, której klasy losowe nie mają.
Następne pytanie: ile gramatyki daje SAMO zliczanie z klasami (bez sieci): klasowy model n-gramowy i ocena dwustronna (Iteracja 74).
```

```text
Iteracja: 74 | Domena: LLM (cel v4; arena gramatyczna) | Sprzęt: M1 Max, tylko CPU, zero gradientu
  (scripts/blimp_count.py → logs/blimp_count.json, logs/iter74.log)
Oś przełomu & Mechanizm: obliczenia i dane. Gramatyka z samego zliczania: modele n-gramowe na 95% korpusu BabyLM (10 mln słów),
  z interpolacją Wittena–Bella; słowne i KLASOWE (p(słowo | kontekst) = p(klasa | klasy kontekstu) · p(słowo | klasa), klasy
  dystrybucyjne z Iteracji 73), przyczynowe (4 słowa wstecz) i dwustronne (2 słowa z każdej strony).
Kotwica problemu & Odrzucone ukryte założenie: że do gramatyki mierzonej parami minimalnymi potrzebna jest sieć.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość) [VERIFIED]: BLiMP makro %, część do wyboru / testowa / całość:
  słowny przyczynowy                         55,27 / 56,47 / 55,87
  słowny dwustronny                          53,61 / 54,70 / 54,16
  klasowy przyczynowy, 128 klas              59,12 / 59,95 / 59,53
  klasowy dwustronny, 128 klas               59,36 / 59,67 / 59,51
  klasowy przyczynowy, 512 klas (WYBRANY)    59,55 / 59,59 / 59,57
  klasowy dwustronny, 512 klas               59,55 / 59,59 / 59,57   (inny model: 35 592 wobec 35 582 trafionych par; decyzje zgodne w 87%)
  mieszanki słowny + klasowy (λ = 0,25–0,75) 56,95–59,45 / 57,56–59,80 / 57,25–59,62 — im więcej modelu słownego, tym gorzej
  Odniesienia na całości: przepis sieciowy pod zegarem 57,70% (104 s, Iteracja 73); zwykły model bajtowy 51,45%.
  Czas: cała siatka 18 konfiguracji 206 s; jedna konfiguracja klasowa ok. 40–50 s (tokeny + klasy + zliczenia + ocena) [INFERRED z logu].
  Trafione konteksty w zdaniach testu (512 klas, przyczynowy): poziomy 1–4 słów wstecz: 99,7% / 99,0% / 64,4% / 23,4%.
Artefakty Inżynieryjne & Testy (Full Dev): skrypt z podziałem par na część do wyboru i testową; kontrola identycznych wyników dwóch
  łańcuchów przy 512 klasach — przeliczone niezależnie, to zbieg zaokrągleń (liczby trafień różne).
Dowód / Literatura / Kod [etykiety]: prerejestracja 9620a10 [VERIFIED]; bramka: CZĘŚCIOWO ZNANE [REPORTED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H74 (wybrana na części do wyboru konfiguracja ma na części testowej ≥ 59,7% → potwierdzone; < 57,0% → odrzucone): 59,59% →
  NIEROZSTRZYGNIĘTE (0,11 pkt poniżej progu potwierdzenia).
  Audyt: (1) różnica między połowami par dla tej samej metody sięga 1,2 pkt (słowny: 55,27 wobec 56,47), więc 0,11 pkt od progu to
  szum — wynik uczciwie „na granicy”; (2) moje przewidywania: klasowy 58–60 trafne, dwustronny z klasami 59–63 — dolna granica,
  słowny dwustronny 57–61 — nietrafne (54,2); (3) ocena dwustronna nic nie daje; (4) 128 i 512 klas dają to samo; (5) czas jednej
  konfiguracji nie był mierzony osobno; (6) model czysto klasowy nie rozróżnia słów tej samej klasy inaczej niż częstością.
Werdykt: NIEROZSTRZYGNIĘTE  (Decyzja pętli: ITERATE)
  Sam model n-gramowy na klasach słów — bez sieci, bez gradientu, w kilkadziesiąt sekund na CPU — ma 59,6% trafności gramatycznej:
  o 3,7 pkt więcej niż model słowny i o 1,9 pkt więcej niż najlepszy przepis sieciowy w 104 s. Abstrakcja (klasy) jest warta więcej
  niż tożsamość słów; dokładanie modelu słownego wynik pogarsza.
Następne pytanie: skoro klasy są właściwym alfabetem dla gramatyki, czy mała sieć ucząca się na CIĄGU KLAS (zamiast bajtów) wykorzysta
  kontekst całego zdania i przebije zliczanie przy tym samym czasie? (Iteracja 75)
```

```text
Iteracja: 75 | Domena: LLM (cel v4; arena gramatyczna) | Sprzęt: M1 Max MPS; równy czas ŁĄCZNY 103,9 s (94,8 s treningu + 9,1 s przygotowania)
  (scripts/build_class_corpus.py, --cls_blimp w scripts/lm.py; scripts/run_iter75.sh → logs/k75_*)
Oś przełomu & Mechanizm: obliczenia i dane. Ten sam mały Transformer uczony nie na bajtach, tylko na ciągu KLAS słów (jeden bajt = klasa
  tokenu; 254 klasy z zliczania, 181 niepustych). Ocena zdania = log p(ciąg klas) z sieci + suma log p(słowo | klasa) ze zliczeń.
Kotwica problemu & Odrzucone ukryte założenie: że sieć widząca całe zdanie na właściwym alfabecie przebije n-gram klasowy (4 słowa wstecz).
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość) [VERIFIED]: BLiMP makro %, całość (część do wyboru / testowa), kroki:
  seed 0:  1 warstwa + tablice klas   lr 0,064: 58,56 (58,36 / 58,77), 1392 kroki;   lr 0,032: 58,86 (58,65 / 59,07), 1429
           4 warstwy + tablice klas   lr 0,032: 59,39 (59,06 / 59,72),  541;         lr 0,064: 58,95 (58,76 / 59,14),  545
           4 warstwy bez tablic       lr 0,016: 59,58 (59,47 / 59,70),  590;         lr 0,032: 59,40 (59,24 / 59,56),  583
  wybrany na części do wyboru: 4 warstwy bez tablic, lr 0,016;  świeże seedy 1 i 2: 58,32 i 59,45 (średnia 58,89)
  odniesienia: zliczanie na klasach 59,57 (Iteracja 74); przepis bajtowy 57,70 (Iteracja 73).
  Sam człon klasowy (bez p(słowo | klasa)): 56,5–57,9; człon leksykalny dodaje ok. 1,7–2,0 pkt.
  Po zestawach (średnie): korelacja między metodami 0,88–0,94 — ten sam profil: po 17–18 zestawów poniżej 40% (m.in. licencjonowanie
  „ever/any”, luka po „what/that”, kwantyfikatory, zgoda przez wtrącenie) i po 11–14 zestawów ≥ 80%. Najlepsza z trzech metod
  dobierana osobno dla każdego zestawu dałaby 64,0%.
Artefakty Inżynieryjne & Testy (Full Dev): korpus klas z numerem 10 dla klasy znaku nowej linii (zgodność z prefiksem zamrożonego
  ewaluatora); ocena używa zamrożonej funkcji sentence_logprob bez zmian; 83 testy szybkie; sumy kontrolne src/eval/ zgodne.
Dowód / Literatura / Kod [etykiety]: prerejestracja 15b1ef8 [VERIFIED]; bramka: CZĘŚCIOWO ZNANE [REPORTED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H75 (oba świeże seedy ≥ 61,6% → potwierdzone; średnia < 59,6% → odrzucone): 58,32 i 59,45, średnia 58,89 → ODRZUCONE.
  Audyt: (1) rozrzut seedów ok. 1,1 pkt — większy niż w modelach bajtowych; (2) 4 warstwy robią w budżecie tylko 530–590 kroków
  (ok. 1,4 epoki korpusu klas) — model jest niedouczony, więc wynik mówi o budżecie 95 s, nie o granicy metody; (3) lr w dwóch punktach
  na wariant; (4) moje przewidywanie 60–65% za wysokie; (5) wszystkie tanie metody (bajty, klasy w sieci, klasy zliczane) dają ten sam
  profil błędów — różnią się o 2 pkt, a mylą w tych samych zestawach.
Werdykt: ODRZUCONE  (Decyzja pętli: DISCARD przy tym budżecie)
  W 104 s sieć na ciągu klas (58,9%) nie przebija zliczania na klasach (59,6%). Trzy różne tanie metody kończą w przedziale 57,7–59,6%
  z tym samym profilem błędów.
Następne pytanie: czy cokolwiek z tego skaluje się z czasem — przy 600 s sieć na klasach i przepis bajtowy wobec zliczania, które
  czasu nie wykorzysta (Iteracja 76).
```

```text
Iteracja: 76 | Domena: LLM (cel v4; arena gramatyczna; pomiar kontrolny skalowania) | Sprzęt: M1 Max MPS; równy czas ŁĄCZNY 600 s
  (scripts/run_iter76.sh + run_iter76b.sh → logs/t76_*; kolejka przerwana restartem sesji po pierwszym biegu i dokończona)
Oś przełomu & Mechanizm: obliczenia. Czy sześciokrotnie dłuższy trening odrywa którąkolwiek sieć od poziomu zliczania na klasach.
Kotwica problemu & Odrzucone ukryte założenie: że tanie sieci „po prostu potrzebują więcej czasu”, żeby wyjść ponad 60%.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość) [VERIFIED]: BLiMP makro %, seedy 0 / 1:
  KL: sieć 4-warstwowa na ciągu klas słów          60,49 / 61,06  (średnia 60,78; kroki 3059 / 2791; 193–212 ms na krok)
  BJ: przepis bajtowy (1 warstwa + tablice + Muon)  59,74 / 60,79  (średnia 60,27; val bpb 1,6939 / 1,6869; kroki 7468 / 6958)
  przy 104 s (Iteracje 73, 75): KL 58,89; BJ 57,70.   Zliczanie na klasach (bez sieci, < 1 min): 59,57.
  Przyrost za sześciokrotność czasu: KL +1,9 pkt; BJ +2,6 pkt.  KL − BJ: +0,75 i +0,27 pkt.
  BJ względem prostej z Iteracji 72 (91,07 − 19,78 · bpb): reszta +2,2 i +3,1 pkt — przy dłuższym treningu gramatyka rośnie szybciej,
  niż przewidywała prosta z krótkich budżetów.
  Zestawy trudne (poniżej 40% przy 104 s): KL 18 zestawów, średnia 25,0 → 28,0; BJ 17 zestawów, 28,1 → 31,6; nadal poniżej 40% przy
  600 s: 15 i 13. Liczba zestawów ≥ 80% bez zmian (14 i 11). Najlepsza z trzech metod na zestaw: 65,5%.
Artefakty Inżynieryjne & Testy (Full Dev): skrypt dokończenia czeka przed każdym biegiem na obciążenie maszyny < 3,5 i zapisuje je
  (3,18 / 1,10 / 0,59); sumy kontrolne src/eval/ zgodne.
Dowód / Literatura / Kod [etykiety]: prerejestracja 36de04b [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H76 (KL ≥ 62,6% w obu seedach i KL − BJ ≥ 2,0 → potwierdzone; średnia KL < 60,6% → odrzucone): 60,49 i 61,06, średnia 60,78 →
  NIEROZSTRZYGNIĘTE (0,18 pkt nad progiem odrzucenia, daleko od progu potwierdzenia).
  Audyt: (1) pierwszy bieg (KL, seed 0) liczył się tuż przed restartem sesji i ma krok 193 ms wobec 161–179 ms w biegach 95-sekundowych
  — możliwe spowolnienie; pozostałe trzy startowały przy obciążeniu 0,6–3,2; (2) liczba kroków w tym samym czasie różni się między
  seedami o 7–9% (obciążenie maszyny); (3) dwa seedy, lr z budżetu 104 s; (4) moje przewidywania (KL 60–63, BJ 59–61) trafne.
Werdykt: NIEROZSTRZYGNIĘTE  (Decyzja pętli: Pętla Zewnętrzna nr 17)
  Sześć razy więcej czasu daje obu sieciom ok. 2–2,6 pkt i wynosi je ok. 1 pkt nad zliczanie, które kosztuje niecałą minutę.
  Zestawy trudne prawie się nie ruszają. Więcej tego samego nie jest drogą do wyraźnie lepszej gramatyki w tej skali.
Następne pytanie: Pętla Zewnętrzna nr 17 — zmiana sygnału uczącego zamiast alfabetu albo czasu.
```

```text
Iteracja: 77 | Domena: LLM (cel v4; arena gramatyczna; po Pętli Zewnętrznej nr 17) | Sprzęt: M1 Max MPS; czas ŁĄCZNY 104 s i 600 s
  (scripts/rtd.py, ContextSampler w src/data/words.py; scripts/run_iter77.sh → logs/r77_*)
Oś przełomu & Mechanizm: dane i obliczenia. Inny sygnał uczący: dyskryminator podmienionych słów. Podróbki generuje model zliczeniowy
  (słowo, które w treningu stało między takimi samymi klasami sąsiadów); sieć dwustronna na poziomie słów (4 warstwy d = 96) ocenia
  każdą pozycję: oryginalne czy podmienione. Wynik zdania w BLiMP = suma log p(„oryginalne”).
Kotwica problemu & Odrzucone ukryte założenie: że podróbki lokalnie wiarygodne wymuszą naukę zależności nielokalnych i dadzą lepszą
  ocenę gramatyczności niż przewidywanie następnego elementu.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość) [VERIFIED]: BLiMP makro %, całość:
  104 s, seed 0: p = 0,15 lr 0,016: 55,48;  p = 0,30: 55,66;  lr 0,032: 55,47;  generator bez kontekstu: 55,00
  wybrana (p = 0,15, lr 0,016), świeże seedy 1 i 2: 52,81 i 54,67 (średnia 53,74);  generator bez kontekstu, seed 1: 53,23
  600 s, seedy 0 i 1: 54,67 i 51,42 (średnia 53,05) — dłuższy trening nie pomaga
  odniesienia: zliczanie na klasach 59,57; sieć na klasach 58,89 (104 s) / 60,78 (600 s); przepis bajtowy 57,70 / 60,27.
  Kroki: ok. 1000 w 87,6 s treningu (przygotowanie 16,4 s); 6100–6300 w 584 s. Strata binarna 0,296 → 0,26 (poziom „zawsze
  oryginalne” ok. 0,40), czyli zadania treningowego sieć się uczy.
  Profil po zestawach jest INNY niż u modeli językowych (korelacja ze zliczaniem 0,54 wobec 0,88–0,94 między modelami językowymi):
    17 zestawów trudnych (zliczanie < 40%): zliczanie 28,3; sieć na klasach 26,8; dyskryminator 45,2 (104 s) i 51,6 (600 s)
    pozostałe 50 zestawów:                  zliczanie 70,2; sieć na klasach 72,3; dyskryminator 57,4 (104 s) i 53,5 (600 s)
    przykłady: licencjonowanie „ever” 31–34 → 66–70; „wyspa wh” 49 → 81; ale imiesłowy nieregularne 95 → 35.
  Lepsza z dwóch (zliczanie, dyskryminator) dobierana osobno dla każdego zestawu: 65,3%.
Artefakty Inżynieryjne & Testy (Full Dev): test generatora (podróbki pochodzą wyłącznie z tego samego kontekstu klas; kontekst
  niewidziany → brak podróbki); 84 testy szybkie; skrypt czeka na spokojną maszynę (obciążenie 0,5–1,9 przed biegami).
Dowód / Literatura / Kod [etykiety]: prerejestracja d97a957 [VERIFIED]; bramka: CZĘŚCIOWO ZNANE (ELECTRA 2020 i warianty) [REPORTED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H77 (oba świeże seedy ≥ 61,6% → potwierdzone; średnia < 59,6% → odrzucone): 52,81 i 54,67, średnia 53,74 → ODRZUCONE.
  Audyt: (1) generator klasowy nie jest lepszy od generatora bez kontekstu (55,5 wobec 55,0; 52,8 wobec 53,2) — „lokalna wiarygodność”
  podróbek nie daje mierzalnej korzyści; (2) rozrzut seedów ok. 2 pkt; (3) w zestawach trudnych dyskryminator nie jest systematycznie
  zły (45–52% zamiast 27–28%), ale to w większości powrót do poziomu losowego, z kilkoma zestawami wyraźnie powyżej (66–81%);
  (4) w zestawach łatwych traci 13–19 pkt i pogarsza się z czasem; (5) reguła oceny (suma po tokenach) to mój wybór — wariant ze
  średnią daje to samo (52,3–55,2); (6) moje przewidywanie (55–61%) za wysokie; przewidywanie o zestawach trudnych częściowo trafne.
Werdykt: ODRZUCONE  (Decyzja pętli: DISCARD jako samodzielna metoda)
  Dyskryminator podmienionych słów z generatorem zliczeniowym jest w tej skali słabszy od zwykłego zliczania o 5–6 pkt i nie skaluje
  się z czasem. Jedyna wartość: nie dziedziczy błędu częstości lokalnej, więc myli się w innych miejscach niż modele językowe.
Następne pytanie: czy ta odmienność daje zysk po połączeniu — wynik zliczeniowy + wynik dyskryminatora na tych samych parach
  (Iteracja 78).
```

```text
Iteracja: 78 | Domena: LLM (cel v4; arena gramatyczna; pomiar kontrolny) | Sprzęt: M1 Max (zliczanie na CPU; dyskryminator na MPS, 104 s)
  (scripts/blimp_combine.py, blimp_count.py dump, rtd.py --dump → logs/blimp_combine.json, logs/iter78.log)
Oś przełomu & Mechanizm: jakość. Wynik zdania = log-prawdopodobieństwo z modelu zliczeniowego na klasach + α · wynik dyskryminatora
  podmienionych słów; α wybierana na parach parzystych, wynik na nieparzystych; nowe seedy dyskryminatora (3 i 4).
Kotwica problemu & Odrzucone ukryte założenie: że odmienny profil błędów po zestawach (Iteracja 77) oznacza zysk na poziomie par.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość) [VERIFIED]: BLiMP makro %, część testowa:
  samo zliczanie                         59,59
  sam dyskryminator, seed 3 / seed 4     50,04 / 53,34   (na całości 50,28 / 53,29)
  połączenie, seed 3 (α = 4)             59,74           siatka α 0,25–16: 59,77 / 59,74 / 59,71 / 59,68 / 59,74 / 59,41 / 58,75
  połączenie, seed 4 (α = 8)             60,14           siatka α 0,25–16: 59,79 / 59,79 / 59,78 / 59,81 / 59,94 / 60,14 / 59,78
  Czas łączny: zliczanie 45 s + dyskryminator 104 s.
Artefakty Inżynieryjne & Testy (Full Dev): zapis wyników zdań obu modeli; skrypt łączenia z wyborem α na połowie par.
Dowód / Literatura / Kod [etykiety]: prerejestracja c2303f0 [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H78 (część testowa ≥ 61,6% w obu seedach → potwierdzone; średnia < 60,1% → odrzucone): 59,74 i 60,14, średnia 59,94 → ODRZUCONE.
  Audyt: (1) dyskryminator na nowych seedach jest bliski losowego (50,3% i 53,3%; w Iteracji 77: 52,8–55,7%) — rozrzut seedów
  ok. 5 pkt, czyli jego „profil” z Iteracji 77 był w dużej części szumem; (2) zysk połączenia 0,15–0,55 pkt mieści się w różnicy
  między połowami par; (3) moje przewidywanie (60–62%) za wysokie.
Werdykt: ODRZUCONE  (Decyzja pętli: DISCARD; linia dyskryminatora zamknięta)
  Połączenie nie daje zysku. Odmienność profilu dyskryminatora nie przenosi się na poziom par, a sam dyskryminator jest niestabilny.
Następne pytanie: ile jeszcze da się wycisnąć z samego zliczania (alfabet mieszany: częste słowa leksykalnie, reszta klasami) i jak
  ma się to do oficjalnych punktów odniesienia konkursu na tym samym teście.
```

```text
Iteracja: 79 | Domena: LLM (cel v4; arena gramatyczna; diagnoza, zero treningu) | Sprzęt: M1 Max, tylko CPU (45 s)
  (scripts/blimp_count.py dump → scripts/blimp_diag.py → logs/blimp_diag.json)
Oś przełomu & Mechanizm: jakość — przyczyna systematycznego błędu w 17 zestawach trudnych (zwykła suma log-prawdopodobieństw < 40%).
Kotwica problemu & Odrzucone ukryte założenie: że modele wybierają zdanie niepoprawne, bo zawiera częstsze SŁOWA.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość) [VERIFIED]: ten sam model zliczeniowy (przyczynowy, 512 klas),
  różne sposoby punktowania zdania; trafność makro % / zestawy trudne (17) / pozostałe (50) / liczba zestawów < 40%:
      pełna suma log-prawdopodobieństw              59,57 / 28,31 / 70,20 / 17
      sam człon klasowy                             54,20 / 30,27 / 62,33 / 19
      suma minus częstość słów                      58,55 / 32,35 / 67,45 / 14
      średnia na token                              58,59 / 28,44 / 68,84 / 17
      SLOR (bez częstości słów, na token)           58,56 / 32,34 / 67,48 / 14
  Zdanie niepoprawne ma częstsze słowa w 44,8% par zestawów trudnych (32,2% w pozostałych); jest krótsze w 0,4% par (2,4%).
Artefakty Inżynieryjne & Testy (Full Dev): zapis składników wyniku zdania (człon klasowy, leksykalny, częstość słów, liczba tokenów).
Dowód / Literatura / Kod [etykiety]: prerejestracja 579249a [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H79 (po odjęciu częstości słów zestawy trudne ≥ 45% → potwierdzone; < 35% → odrzucone): 32,35% → ODRZUCONE.
  Audyt: (1) definicja zestawu trudnego pochodzi z tego samego modelu; (2) jeden model (zliczeniowy) — sieci mają ten sam profil
  (korelacja 0,88–0,94), ale ich składników nie rozdzielałem; (3) moje przewidywanie (35–45%; częstsze słowa w ponad 60% par)
  nietrafne w obu częściach; (4) żaden wariant punktowania nie jest lepszy od zwykłej sumy na całości — nie ma tu ukrytej „metody”.
Werdykt: ODRZUCONE  (Decyzja pętli: trzecie odrzucenie z rzędu → Pętla Zewnętrzna nr 18)
  Systematyczny błąd w zestawach trudnych nie pochodzi z częstości słów ani z długości zdań. Siedzi w statystyce lokalnych układów
  klas: zdanie niepoprawne ma lokalnie częstszą konstrukcję, a rozstrzyga zależność, której n-gram i małe sieci w tej skali nie widzą.
Następne pytanie: Pętla Zewnętrzna nr 18.
```

```text
Iteracja: 80 | Domena: LLM (cel v4; arena gramatyczna; ostatni krok w głąb) | Sprzęt: M1 Max, tylko CPU (126 s cała siatka), zero gradientu
  (scripts/blimp_count2.py, src/data/ngram_count.py → logs/blimp_count2.json, logs/iter80.log)
Oś przełomu & Mechanizm: jakość. Zliczanie rozszerzone o to, czego n-gram klasowy nie widzi: mieszanka modeli o 32 / 128 / 512 klasach
  oraz cechy nielokalne w zdaniu (klasa pierwszego tokenu; zbiór klas występujących co najmniej 5 pozycji wcześniej) jako log-ilorazy
  naiwnego Bayesa z wagami.
Kotwica problemu & Odrzucone ukryte założenie: że zestawy trudne da się ruszyć tanimi statystykami spoza okna n-gramu.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość) [VERIFIED]: BLiMP makro %: część do wyboru / testowa / całość / zestawy trudne:
  pojedyncze modele: 32 klasy 52,80 / 53,11 / 52,96 / 30,12;  128 klas 59,12 / 59,95 / 59,53 / 32,46;  512 klas 59,55 / 59,59 / 59,57 / 28,31
  mieszanka wybrana (128 + 512 klas)              60,05 / 59,69 / 59,87 / 29,16
  + klasa pierwszego tokenu (wybrane, waga 1,0)   60,15 / 59,60 / 59,87 / 28,47
  + zbiór klas wcześniej w zdaniu, waga 0,03–0,3: część testowa 59,6 → 58,0; zestawy trudne 29,4 → 31,6
  + zbiór klas, waga 1,0:                         54,19 / 54,22 / 54,20 / 35,98 (zestawy pozostałe spadają z 70,3 do 60,4)
Artefakty Inżynieryjne & Testy (Full Dev): moduł zliczeń z testami (rozkład sumuje się do 1; cechy linii widzą tylko wcześniejsze
  tokeny tej samej linii); 86 testów szybkich.
Dowód / Literatura / Kod [etykiety]: prerejestracja af8c815 [VERIFIED]; bramka: CZĘŚCIOWO ZNANE [REPORTED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H80 (część testowa ≥ 61,6% i zestawy trudne ≥ 38% → potwierdzone; część testowa < 60,1% → odrzucone): 59,60% i 28,47% → ODRZUCONE.
  Audyt: (1) zysk mieszanki na części do wyboru (+0,5 pkt) nie przenosi się na testową (+0,1) — szum wyboru; (2) cechy zbioru klas
  podnoszą zestawy trudne tylko kosztem pozostałych (wymiana, nie zysk); (3) moje przewidywanie (60–61,5%) za wysokie;
  (4) naiwny Bayes to najprostsza postać cech nielokalnych — model maksymalnej entropii z uczonymi wagami nie był sprawdzany.
Werdykt: ODRZUCONE  (Decyzja pętli: CONCLUDE areny gramatycznej dla metod minutowych — zgodnie z Pętlą Zewnętrzną nr 18)
Następne pytanie: BROADEN — wybór nowego kierunku z bramką nowości.
```

```text
Iteracja: 81 | Domena: Robotyka (WYŁĄCZNIE symulacja; cel v4, BROADEN) | Sprzęt: M1 Max, CPU, 32 biegi po 105–135 s (6 naraz)
  (scripts/arm_screen.py, arm_screen_analyze.py, src/sim/arm_dr.py; scripts/run_iter81.sh → logs/s81_*, logs/arm_screen.json)
Oś przełomu & Mechanizm: obliczenia. Tanie przesiewanie STRUKTUR regulatora pod losowaniem fizyki: czy po 10% treningu najgorszy
  przypadek poza zakresem fizyki (90. percentyl kosztu) przewiduje ranking po pełnym treningu lepiej niż średni koszt w zakresie.
  Ramię 2-członowe, sterowanie momentem; 16 struktur = skład akcji (sieć | PD + sieć | kompensacja grawitacji + sieć | oba) ×
  pamięć własnych akcji × szerokość 16 / 64; trening gradientem przez symulator, co krok inne ramię z zakresu treningowego.
Kotwica problemu & Odrzucone ukryte założenie: że krótki trening oceniany poza zakresem oddziela „szybko się uczy” od „dobrze się przenosi”.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość) [VERIFIED]: zgodność rang (tau Kendalla) sygnału z jednego seeda z prawdą
  z drugiego (średnia z obu kierunków); w nawiasie trafienie czołowej czwórki:
                                              po 60 krokach (10%)     po 120 krokach (20%)
  prawda: średni koszt poza zakresem po 600 krokach (zgodność prawdy między seedami 0,683)
    średni koszt w zakresie (M)               −0,275 (0,00)            −0,217 (0,00)
    90. percentyl poza zakresem (S)           −0,258 (0,00)            +0,067 (0,375)
    średnia poza zakresem                     −0,229 (0,00)            +0,050 (0,375)
    najgorsze ramię poza zakresem             −0,242 (0,00)            +0,133 (0,50)
  prawda: koszt na ramieniu „serwo” po 600 krokach (zgodność między seedami 0,817)
    M: 0,475 (0,50) / 0,517 (0,375);  S: 0,408 (0,25) / 0,417 (0,50)
  Sygnały M i S z tego samego biegu są ze sobą skorelowane 0,633 po 60 krokach i 0,283 po 120.
  Po pełnym treningu (średnia z 2 seedów; koszt J w zakresie / poza zakresem): sama sieć 0,117 / 0,193; kompensacja + sieć 0,125 / 0,206;
  PD + kompensacja + sieć 0,110 / 0,209; PD + sieć 0,112 / 0,211. Pamięć akcji: poza zakresem 0,199 wobec 0,211 bez pamięci.
  Zgodność rankingów końcowych: w zakresie wobec poza zakresem −0,167; w zakresie wobec „serwo” 0,683; poza zakresem wobec „serwo” 0,083.
  Po 60 krokach struktury z PD mają już 0,12 w zakresie (sam człon PD), a sama sieć 0,72 — stąd odwrócony ranking wczesny.
Artefakty Inżynieryjne & Testy (Full Dev): losowanie fizyki z testem (zakres i pasmo poza nim rozłączne, deterministyczne); asercja
  zgodności z zamrożonym ewaluatorem robotyki; 87 testów szybkich.
Dowód / Literatura / Kod [etykiety]: prerejestracja ed14911 [VERIFIED]; hipoteza z bazy df03531b999b55a0; bramka: CZĘŚCIOWO ZNANE.
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H81 (po 60 krokach: tau(S) − tau(M) ≥ 0,20 i tau(S) ≥ 0,50 → potwierdzone; różnica ≤ 0,05 → odrzucone): różnica +0,017,
  tau(S) = −0,258 → ODRZUCONE, zgodnie z przewidywaniem (oba sygnały mierzą po 10% treningu to samo: szybkość uczenia).
  Audyt: (1) po 20% treningu sygnały poza zakresem są już lepsze od średniej w zakresie o 0,27–0,35 i trafiają 1,5–2 z 4 najlepszych
  struktur wobec 0 — kierunek zgodny z hipotezą, ale przy tau 0,07–0,13 to za mało na regułę przesiewania i poza prerejestrowanym
  punktem; (2) 16 struktur — błąd tau rzędu 0,15–0,2; (3) różnice końcowe między strukturami poza zakresem są małe (0,193–0,218);
  (4) polityki uczone gradientem przez symulator, nie uczeniem ze wzmocnieniem jak w hipotezie; wzmocnienia PD stałe, niestrojone;
  (5) dla prawdy „serwo” lepszy jest zwykły średni koszt w zakresie — „przeniesienie” zależy od tego, czym jest luka.
Werdykt: ODRZUCONE  (Decyzja pętli: DISCARD)
  Po 10% treningu najgorszy przypadek poza zakresem nie przewiduje rankingu struktur lepiej niż średnia w zakresie; oba są ujemnie
  skorelowane z rankingiem końcowym. Obserwacja poboczna: struktury z wbudowanym PD i kompensacją są najlepsze w zakresie treningowym
  i na ramieniu „serwo”, ale poza zakresem fizyki najlepsza jest sama sieć z pamięcią własnych akcji (0,180 wobec 0,20–0,22).
Następne pytanie: wybór kolejnej pozycji z kolejki (dwa odrzucenia z rzędu: 80, 81).
```

```text
Iteracja: 82 | Domena: Robotyka (WYŁĄCZNIE symulacja; cel v4; anomalia z Iteracji 81) | Sprzęt: M1 Max, CPU, 16 biegów po ok. 2 min
  (scripts/arm_screen.py z opcjami --kp/--kd/--factors, arm_pd_tune.py, arm_resid_analyze.py; run_iter82.sh → logs/r82*, logs/arm_resid.json)
Oś przełomu & Mechanizm: jakość / odporność. Czy rusztowanie PD wokół uczonej polityki pogarsza odporność poza zakresem fizyki.
Kotwica problemu & Odrzucone ukryte założenie: że uczenie reszty na regulatorze klasycznym jest co najmniej tak odporne jak sama sieć.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość) [VERIFIED]: koszt J po 600 krokach, 4 świeże seedy (10–13), średnie:
                           w zakresie   poza zakresem (seedy)                          90. percentyl   serwo    tylko opóźnienie / masy / tarcia
  A: sama sieć             0,1131       0,1900 (0,1924 / 0,1938 / 0,2018 / 0,1722)     0,3504          0,1172   0,1340 / 0,1132 / 0,1198
  B: PD (4,0; 0,2) + sieć  0,1115       0,2000 (0,2128 / 0,1778 / 0,2129 / 0,1963)     0,3892          0,1174   0,1346 / 0,1123 / 0,1186
  C: PD (1,0; 0,1) + sieć  0,1132       0,2049 (0,2111 / 0,1759 / 0,2303 / 0,2026)     0,4011          0,1201   0,1325 / 0,1146 / 0,1207
  D: PD (7,0; 0,4) + sieć  0,1103       0,1997 (0,2087 / 0,1876 / 0,2041 / 0,1985)     0,3830          0,1142   0,1412 / 0,1110 / 0,1169
  B wobec A: poza zakresem +5,3%, 90. percentyl +11,1%, w zakresie −1,4%; przy jednym czynniku: opóźnienie +0,4%, masy −0,8%, tarcia −1,0%.
  Sam PD dostrojony w zakresie (siatka 5 × 6, optimum wewnątrz): (4,0; 0,2), J = 0,149 — wzmocnienia z Iteracji 81 (4,0; 0,3) były już przy optimum.
Artefakty Inżynieryjne & Testy (Full Dev): opcje wzmocnień i rozbicia na czynniki w skrypcie przesiewania (zachowanie domyślne bez zmian).
Dowód / Literatura / Kod [etykiety]: prerejestracja 266f936 [VERIFIED]; bramka: CZĘŚCIOWO ZNANE [REPORTED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H82 (B wyższe od A o ≥ 5% z pełną separacją 4 seedów i opóźnienie jako czynnik ≥ pozostałych → potwierdzone; ± 2% → odrzucone):
  +5,3% bez separacji (jeden seed B ma 0,1778 — mniej niż trzy z czterech seedów A) → NIEROZSTRZYGNIĘTE.
  Audyt: (1) rozrzut seedów (odchylenie ok. 0,012–0,017) jest tej wielkości co różnica średnich (0,010) — 4 seedy to za mało;
  (2) mechanizm „opóźnienie” NIE znajduje potwierdzenia: przy jednym czynniku poza zakresem różnic nie ma, pojawiają się dopiero
  w paśmie łączonym i w ogonie (90. percentyl +9–15%); (3) kierunek zgodny we wszystkich trzech zestawach wzmocnień (+5,1 do +7,8%)
  i z Iteracją 81 (+9–16% na 2 seedach), ale nie rośnie ze sztywnością PD (moje przewidywanie nietrafne); (4) w zakresie i na
  „serwie” różnice są w granicach ±2,6%.
Werdykt: NIEROZSTRZYGNIĘTE  (Decyzja pętli: ITERATE — powtórka z mocą statystyczną)
  Rusztowanie PD wygląda na nieco gorsze poza zakresem łączonym (ok. +5%), ale przy 4 seedach nie da się tego odróżnić od szumu,
  a przypuszczana przyczyna (opóźnienie) nie potwierdza się.
Następne pytanie: ta sama para (sama sieć wobec PD dostrojone + sieć) na 12 świeżych seedach, z testem istotności i zapisem kosztu
  na każdym ramieniu poza zakresem (Iteracja 83).
```

```text
Iteracja: 83 | Domena: Robotyka (WYŁĄCZNIE symulacja; cel v4; powtórka z mocą) | Sprzęt: M1 Max, CPU, 24 biegi po ok. 2 min
  (scripts/run_iter83.sh, arm_resid_power.py → logs/r83*, logs/arm_resid_power.json)
Oś przełomu & Mechanizm: jakość / odporność. Sama sieć wobec „PD dostrojone (4,0; 0,2) + sieć”: ta sama sieć (pamięć akcji, 64 neurony),
  ten sam trening (600 kroków gradientem przez symulator, fizyka losowana z zakresu treningowego), 12 świeżych seedów na ramię.
Kotwica problemu & Odrzucone ukryte założenie: że rusztowanie z regulatora klasycznego nie szkodzi odporności uczonej polityki.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość) [VERIFIED]: koszt J (niżej = lepiej), średnia ± odchylenie po 12 seedach:
                                      sama sieć          PD + sieć          różnica     p (test permutacyjny)   P(sieć lepsza)
  poza zakresem fizyki (12 ramion)    0,1843 ± 0,0147    0,1960 ± 0,0085    +6,35%      0,026                   0,785
  90. percentyl poza zakresem         0,3399 ± 0,0352    0,3776 ± 0,0224    +11,1%      0,0055                  0,833
  w zakresie treningowym              0,1136 ± 0,0018    0,1109 ± 0,0011    −2,44%      0,0001                  0,049
  ramię „serwo”                       0,1178 ± 0,0027    0,1170 ± 0,0015    −0,68%      0,38                    0,417
  Koszt na ramionach poza zakresem (średnia z 12 seedów; mnożniki mas, tarcia lepkiego i Coulomba, opóźnienie w krokach):
    różnica powstaje na czterech ramionach: (0,61; 1,45 | 0,66; 0,44 | 8): 0,229 → 0,261;  (1,22; 0,62 | 0,45; 1,40 | 7): 0,242 → 0,285;
    (1,41; 1,27 | 0,44; 0,55 | 8): 0,384 → 0,432;  (1,37; 0,68 | 0,41; 1,43 | 7): 0,263 → 0,308 — wszystkie łączą DŁUGIE opóźnienie
    (7–8 kroków) z MAŁYM tarciem lepkim (× 0,41–0,66). Na ramionach z długim opóźnieniem i dużym tarciem (× 1,6–1,9) różnicy nie ma
    (0,149 / 0,146; 0,163 / 0,162; 0,185 / 0,180), tak samo na ramionach z krótkim opóźnieniem.
Artefakty Inżynieryjne & Testy (Full Dev): zapis kosztu na każdym ramieniu; test permutacyjny ze stałym ziarnem; 87 testów szybkich.
Dowód / Literatura / Kod [etykiety]: prerejestracja 537163f [VERIFIED]; bramka: CZĘŚCIOWO ZNANE [REPORTED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H83 (różnica poza zakresem ≥ 4% i p < 0,05 → potwierdzone): +6,35%, p = 0,026 → POTWIERDZONE.
  Audyt: (1) efekt jest mały i spoczywa na czterech z 12 ramion — przy innym zestawie ramion wielkość byłaby inna; (2) p = 0,026 przy
  jednym prerejestrowanym teście; trzy niezależne pomiary (Iteracje 81, 82, 83; seedy rozłączne) dają ten sam kierunek: +9–16%, +5,3%,
  +6,35%; (3) mechanizm „długie opóźnienie × małe tłumienie” odczytałem PO FAKCIE z rozkładu po ramionach [INFERRED] — wymaga własnego
  testu; (4) to klasyczna wiedza z teorii sterowania, że stałe wzmocnienie przy opóźnieniu i małym tłumieniu traci zapas stabilności;
  nowe jest tylko to, że uczona reszta tego nie naprawia, a sama sieć uczona tym samym budżetem jest odporniejsza; (5) w zakresie
  treningowym rusztowanie PD POMAGA (−2,4%, p = 0,0001) — to wymiana, nie strata bezwarunkowa; (6) jedno ramię, jeden symulator, trening
  gradientem przez symulator; nic na sprzęcie.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP; następnie test mechanizmu)
  W tym symulatorze uczona polityka z rusztowaniem PD jest poza zakresem fizyki o ok. 6% gorsza (w ogonie o 11%) od samej sieci,
  choć w zakresie treningowym jest o 2,4% lepsza. Różnica powstaje tam, gdzie długie opóźnienie spotyka małe tarcie lepkie.
Następne pytanie: test mechanizmu na zaplanowanej siatce opóźnienie × tarcie lepkie (i czy pomaga rusztowanie o wzmocnieniu
  ustawianym przez sieć albo szerszy zakres opóźnień w treningu).
```

```text
Iteracja: 84 | Domena: Robotyka (WYŁĄCZNIE symulacja; cel v4; mechanizm wyniku 83) | Sprzęt: M1 Max, CPU, 36 biegów po ok. 2 min
  (scripts/arm_screen.py z --pd_ramp i --grid, arm_order_analyze.py; run_iter84.sh → logs/r84*, logs/arm_order.json)
Oś przełomu & Mechanizm: jakość / odporność. A = sama sieć; B = PD (4,0; 0,2) + sieć od początku; C = człon PD włączany liniowo
  między 40% a 60% kroków treningu. 12 świeżych seedów (40–51) na ramię. Zaplanowana siatka: opóźnienie {5, 8} × tarcie lepkie
  {× 0,45; × 1,0; × 1,8}, reszta nominalna.
Kotwica problemu & Odrzucone ukryte założenie: że strata odporności bierze się z samej obecności stałego wzmocnienia (M1) albo z tego,
  czego sieć uczy się przy rusztowaniu od pierwszego kroku (M2) — test rozdziela oba.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość) [VERIFIED]: koszt J po 600 krokach, średnie z 12 seedów:
                               A: sieć     B: PD + sieć   C: PD późno    B−A (p)            C−A (p)            C−B (p)
  poza zakresem fizyki         0,1854      0,1990         0,1941         +7,34% (0,020)     +4,69% (0,124)     −2,46% (0,084)
  90. percentyl poza zakresem  0,3443      0,3840         0,3689         +11,53% (0,008)    +7,14% (0,073)     −3,93% (0,044)
  w zakresie treningowym       0,1140      0,1110         0,1113         −2,63% (< 0,001)   −2,37% (< 0,001)   +0,27% (0,20)
  ramię „serwo”                0,1177      0,1167         0,1161         −0,85% (0,26)      −1,36% (0,06)      −0,51% (0,35)
  Odchylenie między seedami poza zakresem: A 0,0177; B 0,0070; C 0,0062 — rusztowanie daje wyniki bardziej powtarzalne.
  Siatka (koszt A / B / C; różnica B−A):
    opóźnienie 5: tarcie × 0,45: 0,1056 / 0,1034 / 0,1021 (−2,1%);  × 1,0: 0,1088 / 0,1058 / 0,1057 (−2,8%);  × 1,8: 0,1469 / 0,1443 / 0,1438 (−1,8%)
    opóźnienie 8: tarcie × 0,45: 0,3741 / 0,4270 / 0,4089 (+14,1%); × 1,0: 0,1454 / 0,1375 / 0,1383 (−5,4%);  × 1,8: 0,1576 / 0,1544 / 0,1541 (−2,0%)
Artefakty Inżynieryjne & Testy (Full Dev): harmonogram wagi członu PD (ocena zawsze z pełnym PD) i siatka w skrypcie; 87 testów szybkich.
Dowód / Literatura / Kod [etykiety]: prerejestracja c0c0cbb [VERIFIED]; bramka: CZĘŚCIOWO ZNANE [REPORTED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  Powtórka wyniku 83 na rozłącznych seedach: B−A = +7,34% (p = 0,020); łącznie Iteracje 83 + 84: dwa niezależne potwierdzenia.
  H84a (różnica B−A w komórce „opóźnienie 8 × tarcie × 0,45” ≥ 10% i skupiona tam): +14,1% wobec −1,8 do −5,4% w pozostałych pięciu
  komórkach → POTWIERDZONE. Poza tą jedną kombinacją rusztowanie PD jest LEPSZE od samej sieci.
  H84b (kolejność: C poza zakresem ≤ A + 2%, lepsze od B z p < 0,05, w zakresie ≤ A − 1% → potwierdzone; C w granicach 2% od B →
  odrzucone): C−A = +4,69%, C−B = −2,46% (p = 0,084; dla 90. percentyla −3,93%, p = 0,044) → NIEROZSTRZYGNIĘTE.
  Audyt: (1) późne włączenie odzyskuje ok. jednej trzeciej straty (w komórce krytycznej 0,427 → 0,409 przy 0,374 dla samej sieci) i nie
  kosztuje nic w zakresie — efekt na granicy istotności; (2) większość straty siedzi więc w samym stałym wzmocnieniu przy długim
  opóźnieniu i małym tłumieniu (klasyczna utrata zapasu stabilności), a nie w tym, czego uczy się sieć; (3) jedno okno włączenia;
  (4) sama sieć ma 2,5 razy większy rozrzut między seedami — średnio jest odporniejsza, ale mniej przewidywalna; (5) jedno ramię,
  jeden symulator, nic na sprzęcie.
Werdykt: NIEROZSTRZYGNIĘTE  (Decyzja pętli: KEEP wyniku 83 z mechanizmem z H84a; wątek kolejności w sterowaniu — niski priorytet)
  Strata odporności rusztowania PD jest zlokalizowana: powstaje tylko tam, gdzie długie opóźnienie spotyka małe tarcie lepkie (+14%);
  w pozostałych warunkach rusztowanie pomaga (2–5%). Kolejność (rusztowanie włączane późno) tłumaczy najwyżej jedną trzecią straty.
Następne pytanie: wybór następnej pozycji z kolejki (robotyka dała, co mogła tanio).
```

```text
Iteracja: 85 | Domena: Robotyka (WYŁĄCZNIE symulacja; cel v4; test przyczynowy z findings 1v) | Sprzęt: M1 Max, CPU, 18 biegów
  (scripts/arm_screen.py z --rate_pen, arm_tradeoff_analyze.py; run_iter85.sh → logs/r85*, logs/arm_tradeoff.json)
Oś przełomu & Mechanizm: jakość / odporność. Czy zależność między seedami (lepszy w zakresie = gorszy poza zakresem, r = −0,85)
  to przyczynowa krzywa wymiany, po której polityka przesuwa się z długością treningu albo z karą za zmianę momentu.
Kotwica problemu & Odrzucone ukryte założenie: że korelacja między biegami oznacza wymianę w obrębie biegu.
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość) [VERIFIED]: sama sieć (pamięć akcji, 64), 6 świeżych seedów (60–65), średnie:
  kroki treningu                  150      300      600      1200     2400
  koszt w zakresie                0,1254   0,1173   0,1129   0,1102   0,1090
  koszt poza zakresem             0,1956   0,1884   0,1916   0,1895   0,1818
  komórka opóźnienie 8 × tarcie × 0,45   0,3613   0,3748   0,3949   0,3926   0,3736
  600 → 2400 w poszczególnych biegach: w zakresie −3,94 / −4,56 / −1,91 / −3,03 / −2,89 / −4,32% (średnio −3,44%; 6 z 6 spadków);
  poza zakresem −1,12 / +2,51 / −7,45 / −6,96 / −7,15 / −9,63% (średnio −4,97%; wzrost w 1 z 6).
  Krok o najniższym koszcie poza zakresem w każdym biegu: 300, 600, 1200, 1200, 300, 2400.
  Kara za zmianę momentu przy 600 krokach (w zakresie / poza zakresem): 0,001: 0,1132 / 0,1922;  0,01: 0,1129 / 0,1916;  0,1: 0,1121 / 0,1889.
Artefakty Inżynieryjne & Testy (Full Dev): opcja wagi kary w skrypcie (domyślnie bez zmian); punkty kontrolne w jednym biegu.
Dowód / Literatura / Kod [etykiety]: prerejestracja 3445fba [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H85 (600 → 2400 kroków: w zakresie −1% i poza zakresem +3%, każde w ≥ 5 z 6 biegów → potwierdzone; koszt poza zakresem przy 2400
  nie wyższy niż przy 600 → odrzucone): w zakresie −3,44%, poza zakresem −4,97% → ODRZUCONE.
  Audyt: (1) moje przewidywanie (potwierdzenie 55%) i „wniosek praktyczny” z sekcji 1v były błędne: dłuższy trening poprawia OBA
  koszty, a większa kara za zmianę momentu też nie pogarsza wyniku w zakresie; (2) korelacja między seedami przy 600 krokach
  (r = −0,85 na 24 biegach) pozostaje faktem pomiarowym, ale nie jest krzywą wymiany w obrębie biegu; (3) przebieg kosztu poza zakresem
  nie jest monotoniczny (garb przy 600–1200 krokach w komórce krytycznej), więc budżet 600 kroków z Iteracji 81–84 wypadał w pobliżu
  najgorszego miejsca; (4) to podważa ogólność wyniku 83: porównanie „sama sieć wobec PD + sieć” było robione przy jednym, krótkim
  budżecie — trzeba je powtórzyć przy dłuższym treningu; (5) 6 seedów.
Werdykt: ODRZUCONE  (Decyzja pętli: DISCARD hipotezy o krzywej wymiany; sprawdzić trwałość wyniku 83 przy dłuższym treningu)
  Polityka nie przesuwa się z długością treningu po krzywej „lepiej w zakresie, gorzej poza nim”: przy 2400 krokach jest lepsza
  i tu, i tu. Zalecenie o wybieraniu polityk „gorszych w symulatorze” nie ma podstaw.
Następne pytanie: czy strata odporności rusztowania PD (Iteracje 83–84, 600 kroków) utrzymuje się przy 2400 krokach (Iteracja 86).
```

```text
Iteracja: 86 | Domena: Robotyka (WYŁĄCZNIE symulacja; cel v4; trwałość wyniku 83) | Sprzęt: M1 Max, CPU, 18 nowych biegów po 2400 kroków
  (scripts/run_iter86.sh, arm_long_analyze.py → logs/r86*, logs/r85long_* (te same biegi samej sieci dla seedów 60–65), logs/arm_long.json)
Oś przełomu & Mechanizm: jakość / odporność w funkcji długości treningu. A = sama sieć, B = PD (4,0; 0,2) + sieć; po 12 seedów (60–71).
Kotwica problemu & Odrzucone ukryte założenie: że strata odporności rusztowania PD to własność krótkiego budżetu (600 kroków).
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość) [VERIFIED]: koszt J, średnie z 12 seedów (sieć / PD + sieć; różnica; p):
  kroki   w zakresie treningowym               poza zakresem fizyki                   komórka opóźnienie 8 × tarcie × 0,45    ramię „serwo”
  150     0,1258 / 0,1143                      0,1984 / 0,1988
  300     0,1170 / 0,1124                      0,1846 / 0,1970
  600     0,1126 / 0,1105  (−1,90%; < 0,001)   0,1877 / 0,2047  (+9,05%; 0,0001)      0,3832 / 0,4452  (+16,2%; < 0,001)      0,1165 / 0,1170 (+0,5%; 0,41)
  1200    0,1104 / 0,1094  (−0,95%; < 0,001)   0,1907 / 0,2043  (+7,13%; 0,002)       0,3957 / 0,4417  (+11,6%; < 0,001)      0,1151 / 0,1166 (+1,3%; 0,07)
  2400    0,1089 / 0,1092  (+0,25%; 0,41)      0,1846 / 0,1951  (+5,72%; 0,034)       0,3816 / 0,4142  (+8,5%; 0,016)         0,1113 / 0,1148 (+3,2%; < 0,001)
  90. percentyl poza zakresem przy 2400 krokach: +6,13% (p = 0,089).
Artefakty Inżynieryjne & Testy (Full Dev): analiza w trzech punktach treningu z testem permutacyjnym; 87 testów szybkich.
Dowód / Literatura / Kod [etykiety]: prerejestracja 8238b9e [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H86 (przy 2400 krokach PD + sieć gorsze poza zakresem o ≥ 4% i p < 0,05 → strata trwała): +5,72%, p = 0,034 → POTWIERDZONE.
  Przy 600 krokach na tych seedach: +9,05% (p = 0,0001) — trzecia niezależna powtórka wyniku 83.
  Audyt: (1) strata maleje z treningiem (9,1% → 7,1% → 5,7%), a p przy 2400 krokach jest blisko progu — nie wiem, czy przy jeszcze
  dłuższym treningu nie zniknie; (2) przewaga rusztowania w zakresie znika całkowicie (−1,9% → +0,25%), a na ramieniu „serwo” sama
  sieć jest po 2400 krokach lepsza o 3,2% — przy długim treningu rusztowanie nie daje już nic poza mniejszym rozrzutem na początku;
  (3) moje przewidywanie (odrzucenie 45%, potwierdzenie 20%) nietrafne; (4) seedy 60–65 samej sieci były oglądane przed prerejestracją
  (Iteracja 85), biegi B i seedy 66–71 nie; (5) jedno ramię, jeden symulator, trening gradientem przez symulator.
Werdykt: POTWIERDZONE  (Decyzja pętli: KEEP)
  Stałe rusztowanie PD wokół uczonej polityki kupuje szybkość nauki na początku (po 150 krokach koszt w zakresie 0,114 wobec 0,126),
  ale nie jakość końcową: po 2400 krokach w zakresie jest remis, a poza zakresem fizyki rusztowanie pozostaje gorsze o ok. 6%
  (w kombinacji długie opóźnienie × małe tarcie o 8,5%).
Następne pytanie: czy rusztowanie włączane dopiero po samodzielnej nauce sieci unika tej straty przy długim treningu (kolejność; Iteracja 87).
```

```text
Iteracja: 87 | Domena: Robotyka (WYŁĄCZNIE symulacja; cel v4; kolejność przy długim treningu) | Sprzęt: M1 Max, CPU, 12 biegów po 2400 kroków
  (scripts/run_iter87.sh, arm_late_analyze.py → logs/r87pdr_*, logs/arm_late.json; odniesienia A i B z Iteracji 85–86, te same seedy 60–71)
Oś przełomu & Mechanizm: jakość / odporność. C = PD (4,0; 0,2) + sieć, człon PD włączany liniowo między 40% a 60% z 2400 kroków.
Kotwica problemu & Odrzucone ukryte założenie: że trwała strata odporności bierze się z obecności rusztowania od pierwszego kroku
  i że późne włączenie jej unika (analog pułapki gotowej podpowiedzi z Iteracji 59–68).
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość) [VERIFIED]: koszt J po 2400 krokach, 12 seedów na ramię:
                               A: sieć     B: PD od początku   C: PD późno    C−A (p)           C−B (p)
  poza zakresem fizyki         0,1846      0,1951              0,1894         +2,60% (0,33)     −2,95% (0,18)
  90. percentyl                0,3461      0,3673              0,3561         +2,88% (0,39)     −3,06% (0,30)
  komórka opóźnienie 8 × tarcie × 0,45   0,3816   0,4142       0,3958         +3,71% (0,27)     −4,45% (0,10)
  w zakresie treningowym       0,1089      0,1092              0,1089         −0,06% (0,85)     −0,30% (0,34)
  ramię „serwo”                0,1113      0,1148              0,1115         +0,15% (0,79)     −2,92% (0,0001)
Artefakty Inżynieryjne & Testy (Full Dev): analiza trzech ramion z testami permutacyjnymi.
Dowód / Literatura / Kod [etykiety]: prerejestracja a0b6ac4 [VERIFIED].
Test Zabójczy (Killer Test) & Audyt Red-Team:
  H87 (C ≤ A + 2% i C niższe od B o ≥ 3% z p < 0,05 → potwierdzone; C w granicach 1,5% od B → odrzucone): C−A = +2,60%,
  C−B = −2,95% (p = 0,18) → NIEROZSTRZYGNIĘTE.
  Audyt: (1) kierunek ten sam co w Iteracji 84 (600 kroków: C−B −2,46%, p = 0,084): późne rusztowanie odzyskuje od jednej trzeciej
  do połowy straty poza zakresem, ale żaden z dwóch pomiarów nie jest istotny; (2) jedyna istotna różnica: na ramieniu „serwo” późne
  rusztowanie jest lepsze od rusztowania od początku o 2,9% (p = 0,0001) i równe samej sieci — ale „serwo” nie było miarą główną;
  (3) efekt bazowy (5,7%) jest mały, więc 12 seedów daje małą moc; (4) jedno okno włączenia, jedno ramię, jeden symulator.
Werdykt: NIEROZSTRZYGNIĘTE  (Decyzja pętli: wątek robotyczny zamknąć na tym etapie — Pętla Zewnętrzna nr 20)
  Kolejność może mieć znaczenie także w sterowaniu (dwa pomiary w tę samą stronę), ale efekt jest zbyt mały, żeby go tu rozstrzygnąć.
Następne pytanie: Pętla Zewnętrzna nr 20.
```

## 1c. Pętla Zewnętrzna nr 3 (po Iteracjach 15–18 i 17b) — 2026-12-01 23:20

**Co się zmieniło od poprzedniej syntezy:** oba potwierdzone mechanizmy doszły do swoich granic.

| Mechanizm | Gdzie działa (zmierzone) | Gdzie przestaje (zmierzone) |
|---|---|---|
| Haszowane tablice n-gramów w LM | mały model (0,44 M wag), krótki trening: 0,38–0,45 bpb przy równych FLOPs, dwa korpusy | zysk maleje z treningiem (0,45 → 0,24 przy 2,5×) i z modelem (0,45 → 0,083 przy 6× większym); nie chroni przed zapominaniem (Iteracje 10, 15) |
| Model świata + polityka w wyobraźni | ramię 2-członowe sterowane momentem: 0,102 vs 0,136–0,139 dla PID; pięć niezależnych sprawdzeń | SO-ARM100 z regulatorem w serwie: 0,139 vs 0,104 dla wysłania celu wprost (Iteracje 17, 17b); tam nie ma zapasu ponad odruch |

**Wzorzec `[INFERRED]`:** tania, ustrukturyzowana pamięć lokalnej struktury pomaga wtedy, gdy punkt odniesienia tej struktury nie ma. Mały model nie ma pojemności na statystyki krótkich kontekstów — tablice ją dają; większy model już ją ma. PID nie zna dynamiki obiektu — model świata ją daje; serwo z dobrą pętlą wewnętrzną już ją „zna”. W obu dziedzinach zysk nie rośnie ze skalą, tylko wypełnia lukę słabego punktu odniesienia.

**Błędy własne wychwycone w tym cyklu:** diagnoza „model nie widział celu” (Iteracja 17) okazała się nietrafna — poprawka 17b nie zmieniła wyniku. Zostaje w zapisie jako ostrzeżenie przed tłumaczeniem porażki błędem adaptacji bez testu.

**Operator: GitHub & arXiv Mining.** Pobrane źródło KellerJordan/Muon → Iteracja 20 (Muon vs AdamW przy równych tokenach, z doborem lr). To pytanie ze wzorca 0-D; literatura obiecuje ~1,4× w małej skali `[REPORTED]`.

**Kierunek: BROADEN.** Dwie osie pogłębiane od Pętli nr 1 dały to, co mogły w tej skali. Dalej: (1) optymalizator (Iteracja 20), (2) rozstrzygnięcie pytania o 6 stopni swobody przy sterowaniu momentem (Iteracja 19), (3) nietknięte dotąd osie z kolejki: pamięć treningu przez backprop blokowy, dotrenowanie tablic niskobitowych, regulator pośredni z nauczonego modelu. Nie CONCLUDE: główne osie z protokołu (reguły lokalne, energia treningu) nie mają jeszcze własnego testu, tylko odrzucenia z literatury.

## 1e. Pętla Zewnętrzna nr 4 (po Iteracjach 19–24) — 2026-12-02 01:10

**Stan dowodów po dwóch audytach (wszystko z punktami odniesienia nastrojonymi do optimum wewnątrz siatki)**

| Mechanizm | Zysk zmierzony | Koszt | Status |
|---|---|---|---|
| LLM: haszowane tablice n-gramów (mały model, enwik8) | −0,217 bpb przy równych tokenach i FLOPs | pamięć +14 MB (4 bity) | POTWIERDZONE (21) |
| LLM: Muon zamiast AdamW | −0,100 bpb; 1,58× mniej tokenów | krok ~7% dłuższy | POTWIERDZONE (21) |
| LLM: Muon + tablice | −0,304 bpb (96% sumy); z interpolacji ~5,9× mniej tokenów | krok ~1,4× dłuższy, +14 MB | POTWIERDZONE (24); test bezpośredni w toku (27) |
| Robotyka: model świata z 50 epizodów + polityka (2 stawy, moment) | 22% lepiej niż najlepszy PID; remis z PD + kompensacją z prawdziwego modelu | 6272 MAC na krok | POTWIERDZONE po korekcie (22) |
| Robotyka: ten sam model + prosty PD z nauczoną kompensacją | w granicy 5% klasycznego optimum; 6% gorzej od polityki | ~12 działań na krok | NIEROZSTRZYGNIĘTE (23) |
| Robotyka: 6 stawów, moment | polityka ≈ dobrze nastrojony PD | — | NIEROZSTRZYGNIĘTE (19) |
| Robotyka: 6 stawów, regulator w serwie | uczenie gorsze niż wysłanie celu | — | ODRZUCONE (17, 17b) |

**Co było iluzją:** połowa zysku tablic (0,45 → 0,217) i cała „przewaga nad klasyką z modelem” w robotyce pochodziły z niedostrojonych punktów odniesienia. Oba błędy wyszły dopiero, gdy kolejny test zmusił mnie do strojenia kontroli (lr dla Muona; siatka PD przy 6 stawach).

**Operator: Constraint Manipulation — na własnym protokole.** Usunięte niepisane założenie: „punkt odniesienia w pierwszej konfiguracji jest punktem odniesienia”. Od Iteracji 21 każda strona porównania dostaje strojenie z domknięciem siatki, a `POTWIERDZONE` jest zablokowane bez tego warunku.

**Wzorzec `[INFERRED]`:** po uczciwym strojeniu zostają zyski rzędu kilkudziesięciu procent do kilku razy, nie rzędów wielkości — i te, które zostały, się składają (Muon i tablice działają na różne rzeczy: geometrię aktualizacji i pojemność dla krótkich kontekstów). W robotyce trwałą wartością jest nauczony model obiektu; forma regulatora zmienia wynik o kilka procent.

**Kierunek: DEEPEN przepisu łączonego dla LLM, z uczciwymi punktami odniesienia.** Kolejność: (27) bezpośredni test „5× mniej tokenów”; (26) czy zysk tablic zostaje przy modelu 6× większym po strojeniu; potem dłuższy trening po strojeniu i tablice 4-bitowe przy nowych lr. Dopiero po tych trzech wynikach wraca pytanie o eskalację. Robotyka: (25) regulator pośredni przy 6 stawach; potem oś jest wyczerpana w tej klasie zadań. Nie CONCLUDE.

## 1f. Pętla Zewnętrzna nr 5 (po Iteracjach 25–28 i przeglądzie literatury 2026) — 2026-12-02 02:35

**Co doszło od Pętli nr 4**

| Iteracja | Wynik | Werdykt |
|---|---|---|
| 27 | Muon + tablice po 5× krótszym treningu: 2,029 wobec 2,123 baseline'u po pełnym | POTWIERDZONE |
| 28 | 1 warstwa + tablice + Muon: 1,858 przy 3,5× mniejszych FLOPs na token (równe tokeny) | POTWIERDZONE |
| 26 | d = 240, wspólne lr: tablice dają 0,017 bpb (test obciążony rozjazdem optimów lr) | ODRZUCONE w tej postaci |
| 25 | 6 stawów: PD + nauczony wektor momentów 0,1132 ≈ sieć-polityka 0,1137 | NIEROZSTRZYGNIĘTE |
| literatura | tablice n-gramów znane i wdrożone w dużej skali; zysk ~1,5–1,9× obliczeń; zliczanie offline jako dodatek do sieci | `[REPORTED]` (sekcja 2.6) |

**Wzorzec `[INFERRED]`.** Wszystkie potwierdzone zyski mają tę samą budowę: część wiedzy, którą baseline wydobywa tysiącami kroków gradientu, da się dostarczyć taniej. Tablice n-gramów skracają drogę do statystyk krótkich kontekstów; w robotyce cała wartość nauczonego modelu świata zmieściła się w jednym wektorze momentów na cel (Iteracje 23, 25). W obu domenach kosztowna, ogólna maszyneria (głęboki pień, sieć-polityka) uczyła się rzeczy o znanej, prostej strukturze. Zyski są duże tam, gdzie baseline jest daleko od zbieżności (mały model, krótki trening), i według literatury maleją do ~1,5–1,9× w dużej skali.

**Operator: Structural Bisociation (LLM ↔ robotyka).** Wspólna zasada: *czego da się nauczyć jednym przebiegiem w postaci zamkniętej, tego nie uczyć gradientem; sieć uczy się tylko reszty.*
- LLM: tablice ZLICZEŃ n-gramów (jeden przebieg po danych) jako prior logitów, sieć uczy się reszty → Iteracja 31 (w kolejce). To powrót do osi z Iteracji 3–4 w roli wskazanej tam jako warunek powrotu („jako składnik, nie zamiennik”).
- Robotyka: równania ruchu ramienia są LINIOWE w parametrach (bezwładności, grawitacja, tarcie) — identyfikacja najmniejszymi kwadratami z kilku epizodów zamiast sieci-modelu świata z 50 epizodów; regulator strojony w zidentyfikowanym modelu → Iteracja 33.

**Kierunek: DEEPEN (LLM) + BROADEN (robotyka przez bisocjację).** LLM: dokończyć 29 (zysk w funkcji budżetu), 30 (granica FLOPs), 31 (zliczanie), 32 (d = 240 z rozdzielonym lr); potem połączenie zliczeń z Muonem i małym pniem oraz test głębokość × budżet. Eskalacja: nie teraz — pytanie o skalę tablic ma odpowiedź w literaturze, a lokalnie wciąż są nierozstrzygnięte pytania tanie do zmierzenia. Nie CONCLUDE.

**Ryzyko, które trzeba trzymać w polu widzenia.** Im więcej struktury zakładam z góry (rzędy n-gramów, postać równań ruchu), tym większe ryzyko „zbrodni odwrotnej”: test na danych z dokładnie tej klasy modeli, którą założyłem. Dlatego Iteracja 33 ma warunek na obiekcie źle wyspecyfikowanym (nieidealności serwa), a Iteracja 31 raportuje okna nowe.

## 1g. Korekta twierdzeń o energii (Iteracja 36) i Pętla Zewnętrzna nr 6 — 2026-12-02 04:45

**Korekta.** We wpisach Iteracji 24, 27, 28, 30 i 35 zdanie „energia proporcjonalna do FLOPs wg modelu analitycznego” jest NIEWAŻNE dla treningu. Po doliczeniu ruchu pamięci optymalizatora (gęsty AdamW przepisuje całe tablice w każdym kroku) model analityczny daje:

| Twierdzenie we wpisie | Po korekcie (model analityczny, `[INFERRED]`) |
|---|---|
| 27: 5× mniej tokenów i FLOPs treningu → proporcjonalnie mniej energii | energia do jakości baseline'u: 56,5 J wobec 51,6 J — brak oszczędności; 3,1× mniej dopiero przy rzadkich aktualizacjach |
| 28: 3,5× mniej FLOPs na token (1 warstwa) | energia treningu na token 4,7× WIĘKSZA niż baseline'u (gęsto); 0,85× przy rzadkich aktualizacjach; wnioskowanie 2,5× mniej |
| 30: ~20× mniej FLOPs na token (1 warstwa d = 32) | energia treningu na token 1,5× większa (gęsto); 4,2× mniejsza przy rzadkich aktualizacjach; wnioskowanie 11× mniej |
| 24, 35: „FLOPs jak fp96” | energia treningu na token 5,5× większa (gęsto); 1,6× większa nawet przy rzadkich aktualizacjach |

Twierdzenia o tokenach, FLOPs i jakości pozostają ważne (są zmierzone). Nieważne jest tylko utożsamienie FLOPs z energią.

**Pętla Zewnętrzna nr 6 (po Iteracjach 30, 33, 34, 35 i audycie 36).**

Co doszło: (30) jakość baseline'u przy ~20× mniejszych FLOPs na token, model bez warstwy uwagi też bije baseline; (35) płytki model trzyma przewagę przy 41 M tokenów; (33, 34) w robotyce identyfikacja w postaci zamkniętej z 2–10 epizodów zastępuje sieć-model świata, a polityka uczona w zidentyfikowanym symulatorze dorównuje polityce z 50 epizodów; (31, wstępnie) zliczenia jako prior logitów przegrywają z tablicami uczonymi (2,05 vs 1,91).

Wzorzec `[INFERRED]`: zasada „co ma postać zamkniętą, tego nie ucz gradientem” sprawdziła się tam, gdzie założona klasa modeli jest trafna (dynamika bryłowa ramienia), i nie sprawdziła tam, gdzie zamknięta postać jest gorszą reprezentacją niż uczona (rozkład następnego bajtu zamiast wektora kontekstu). W LLM wszystkie potwierdzone zyski to wymiana obliczeń na pamięć — a rachunek kosztu tej pamięci był dotąd niepełny.

**Operator: Constraint Manipulation — zmiana miary kosztu.** Zamiast FLOPs: modelowana energia z ruchem bajtów. Pod tą miarą wąskim gardłem przepisu nie jest pień, tylko optymalizator tablic (50× więcej bajtów na krok niż cały baseline). To pierwszy przypadek w tej pętli, w którym kernel (`src/kernels/`) jest warunkiem twierdzenia, a nie optymalizacją czasu.

**Kierunek: DEEPEN z nową miarą.** (37) optymalizator aktualizujący tylko dotknięte wiersze: ta sama jakość przy ≥ 5× mniejszym ruchu bajtów; potem na nieobciążonej maszynie czyste czasy kroków i pełna epoka enwik8 (95 M tokenów). Robotyka: oś identyfikacji potwierdzona na 2 stawach; następny krok (6 stawów, regresor z kinematyki) po opróżnieniu kolejki LLM. Nie CONCLUDE; eskalacja nadal niepotrzebna.

## 1h. Pętla Zewnętrzna nr 7 (po Iteracjach 29, 31, 32, 37, 39, 41) — 2026-12-02 06:30

**Co doszło od Pętli nr 6**

| Iteracja | Wynik | Werdykt |
|---|---|---|
| 29 | zysk Muon + tablice: 0,813 → 0,304 → 0,211 bpb przy 3,3 / 16,4 / 41 M tokenów; oszczędność tokenów ~5× stała | POTWIERDZONE |
| 39 | ramię o ~20× mniejszych FLOPs bije baseline przy 41 M tokenów już tylko o 0,048 (było 0,173); 0 warstw przegrywa | POTWIERDZONE |
| 41 | 400 kroków × 1 warstwa: jakość baseline'u przy 18–98× mniejszych łącznych FLOPs treningu | POTWIERDZONE |
| 32 | d = 240 z rozdzielonym lr: zysk tablic 0,075 (34% zysku przy d = 96) | NIEROZSTRZYGNIĘTE |
| 37 | aktualizacja tylko użytych wierszy: +0,007 bpb przy 17× mniejszym ruchu bajtów, ale ~2,5× dłuższy czas i 2,4× więcej pamięci GPU | POTWIERDZONE (K1, K2) |
| 31 | zliczenia jako prior logitów: 2,048 vs 1,906 dla tablic uczonych | ODRZUCONE |

**Wzorzec `[INFERRED]`.** Trzy niezależne osie pokazują to samo: zysk tablic jest największy tam, gdzie baseline jest najmniej nauczony, i maleje, gdy baseline dostaje więcej — tokenów (29, 39), szerokości (32) albo głębokości (30, 35: pień wnosi mało, bo niewiele umie). To obraz skrótu, nie nowej zdolności: tablice podają od razu statystyki krótkich kontekstów, których Transformer i tak się nauczy. Dlatego mnożniki rosną do 98× przy niskiej poprzeczce jakości (2,1 bpb) i według literatury spadają do ~1,5–1,9× w dużej skali.

Drugi wzorzec: każda miara kosztu dała inną liczbę dla tego samego przepisu. Dla ramienia P32 z Iteracji 41: FLOPs 98×, tokeny 5×, modelowana energia 3,3× (gęsto), pamięć modelu 0,2× (pięciokrotnie WIĘKSZA), czas — niezmierzony. Jedyną miarą kosztu, którą mogę tu naprawdę ZMIERZYĆ, jest czas ścienny na nieobciążonej maszynie.

**Operator: Problem Reformulation.** Cel „mniej FLOPs/tokenów do jakości baseline'u” → cel „najkrótszy ZMIERZONY czas ścienny do ustalonej jakości na tym sprzęcie” (bieg na czas do progu, jak w rekordach modded-nanogpt). Pod tą miarą: gęsta aktualizacja tablic może być lepsza od wierszowej (pasmo pamięci M1 jest duże), a optimum szerokości i liczby kroków trzeba znaleźć pomiarem, nie rachunkiem FLOPs.

**Kierunek: DEEPEN pod zmierzoną miarą + domknięcie robotyki.**
1. Iteracja 42 (czyste czasy kroku) i 40 (pełna epoka) — w kolejce, bez zmian.
2. Nowe: bieg na czas — najkrótszy zmierzony czas treningu do progów 2,1225 (baseline po 16 M tokenów) i 1,9495 (po 41 M), maszyna nieobciążona, 3 seedy; kandydaci z Iteracji 41 i 39.
3. Robotyka: Iteracja 38 (5 i 2 epizody) w toku; potem identyfikacja przy 6 stawach albo zamknięcie osi wnioskiem „działa przy znanej strukturze”.
Eskalacja: nadal nie — literatura odpowiada na pytanie o skalę, a lokalnie brakuje pomiaru czasu, nie mocy obliczeniowej. Nie CONCLUDE.

## 1i. Pętla Zewnętrzna nr 8 (po Iteracjach 38, 42, 43, 44; cel v3: szybkość i dokładność) — 2026-12-02 07:50

**Co doszło.** Polecenie użytkownika: szybkość i dokładność mają być atutami (PROTOCOL.md, Aktualizacja v3). Pierwsze pomiary zegarem na nieobciążonej maszynie: (42) czyste czasy kroku; (43) 1 warstwa + tablice + Muon jest jednocześnie dokładniejsza (1,858 vs 2,123) i szybsza od baseline'u — trening 1,6×, wnioskowanie 3–4,5×; (44) trening do jakości baseline'u 12,4 s zamiast 103,9 s (8,4×). Robotyka (38): polityka o jakości tej z 50 epizodów z 5, a nawet 2 epizodów.

**Wzorzec `[INFERRED]`: wąskie gardło szybkości przeniosło się poza pień.** Mnożniki zegarowe (1,6–12,7×) są kilka razy mniejsze od mnożników FLOPs (3,5–98×), bo krok ma stały narzut ~15–17 ms niezależny od pnia (odczyt i gęsta aktualizacja tablic, głowica, strata, narzut wywołań) — model bez żadnej warstwy nadal potrzebuje 17,1 ms na krok. Dalsze odchudzanie pnia nic nie da w czasie; zysk szybkości jest teraz w narzucie na krok, a zysk dokładności — w tym, co zrobić z zaoszczędzonym czasem.

**Operator: Constraint Manipulation — budżetem jest CZAS, nie kroki ani tokeny.** Dotąd porównywałem przy równych tokenach albo do równej jakości. Przy równym czasie treningu szybszy model robi więcej kroków, więc szybkość zamienia się w dokładność. To daje jedną liczbę łączącą oba atuty: jakość przy ustalonym czasie zegarowym.

**Kierunek: DEEPEN pod celem v3.**
1. Iteracja 45 (LLM): dokładność przy RÓWNYM czasie treningu (103,9 s = 2000 kroków baseline'u): 1 warstwa d = 96 / 64 / 32 i 4 warstwy z tablicami, każda z tyloma krokami, ile mieści się w tym czasie.
2. Iteracja 46 (robotyka, symulacja): czas do gotowego regulatora — jakość w funkcji liczby kroków uczenia polityki oraz ścieżka „identyfikacja + PD” ze zmierzonym czasem.
3. Iteracja 40 (pełna epoka) — w toku; po niej bieg na czas do wyższego progu jakości.
4. Potem: narzut kroku (większy wsad amortyzuje gęstą aktualizację tablic; mniej tablic) — tylko jeśli Iteracja 45 pokaże, że czas jest nadal ograniczeniem.
Nie CONCLUDE; eskalacja niepotrzebna (pomiary mieszczą się w minutach).

## 1j. Pętla Zewnętrzna nr 9 (po Iteracjach 45–48; cel v3) — 2026-12-02 10:05

**Co doszło**

| Iteracja | Wynik | Werdykt |
|---|---|---|
| 45 | równy czas treningu (104 s): 1 warstwa + tablice + Muon 1,813 vs 4 warstwy z tablicami 1,862 vs baseline 2,123 | POTWIERDZONE |
| 46 | robotyka, czas do regulatora: 3× krótsze uczenie polityki kosztuje ~2% jakości | NIEROZSTRZYGNIĘTE |
| 47 | 6 stawów: identyfikacja z 5 epizodów = regulator strojony na obiekcie (0,1067), 6% lepiej niż sieć z 50 epizodów | POTWIERDZONE |
| 48 | 6 stawów + położenia środków mas: nieznany ładunek bez straty; sprężystość spoza modelu: +6% | POTWIERDZONE |

**Wzorzec `[INFERRED]`: ta sama budowa w obu domenach.** Struktura podana z góry (tablice krótkich kontekstów; równania ruchu) daje naraz szybkość i dokładność, bo zastępuje uczenie gradientem czymś tańszym — i w obu domenach płaci się tym samym: założeniem. Tam, gdzie założenie przestaje wystarczać, przewaga topnieje w mierzalny sposób: w LLM, gdy trening się wydłuża (zysk 0,81 → 0,30 → 0,21, pełna epoka w toku) i gdy pień jest szerszy (0,217 → 0,075); w robotyce, gdy obiekt ma efekt spoza równań (sprężystość: z remisu z odniesieniem do +6%). Rozszerzenie klasy modeli o brakujący człon przywraca wynik w całości (środki mas: +4,1% → 0%).

**Operator: Problem Reformulation — „struktura + reszta o postaci ogólnej”.** Zamiast dopisywać do modelu każdy kolejny efekt z osobna (ładunek, potem sprężystość, potem…), dodać do regresji ogólną bazę momentu zależnego od położenia i prędkości (na staw: stała, q, sin q, cos q) — nadal postać zamknięta, nadal sekundy liczenia. Test: obiekt C (sprężystość) ma wrócić do odniesienia, a NOWY obiekt D z efektem spoza także tej bazy ma pokazać, gdzie leży kolejna granica.

**Kierunek: DEEPEN pod celem v3.**
1. Iteracja 49 (robotyka, CPU): baza resztowa w identyfikacji 6-stawowej; obiekty C i D.
2. Po Iteracji 40: weryfikacja czasu najlepszego ramienia z Iteracji 45 na nieobciążonej maszynie; potem narzut kroku — przy równym czasie: większy wsad i mniej wierszy tablic (stały narzut ~15–17 ms na krok to głównie gęsta aktualizacja tablic).
3. Iteracja 40 (pełna epoka): werdykt po domknięciu siatki ramienia 4-warstwowego.
Nie CONCLUDE; eskalacja niepotrzebna.

## 1k. Pętla Zewnętrzna nr 10 (po Iteracjach 40, 49, 50, 51; cel v3) — 2026-12-02 13:30

**Co doszło**

| Iteracja | Wynik | Werdykt |
|---|---|---|
| 40 | pełna epoka (95 M tokenów): zysk tablic + Muona 0,164 bpb; płytki model lepszy od baseline'u o 0,114 | POTWIERDZONE |
| 49 | robotyka, 6 stawów: ogólna reszta „na staw” usuwa stratę od sprężystości; sprzężenie stawów pozostaje granicą | POTWIERDZONE |
| 50 | równy czas: wsad 256 daje 1,774 zamiast 1,813; mniejsze tablice nie pomagają | POTWIERDZONE |
| 51 | strojenie wsadu baseline'u nie zmienia odniesienia przy równym czasie (R* = 2,1225); przewaga 0,32–0,35 | POTWIERDZONE |

**Wzorzec `[INFERRED]`.** Pod celem v3 główny przepis jest już ustalony (1 warstwa + tablice + Muon, wsad 256) i dalsze zyski nie pochodzą z modelu, tylko z dopasowania procedury do zegara: wsad pod stały narzut kroku (50), liczba kroków pod budżet czasu (45). Jednocześnie sam pomiar okazał się słabym ogniwem: sondy czasu kroku myliły się o 8–15%, czas kroku wahał się ±5–7% między biegami, a ja raz zaraportowałem wynik, zanim sprawdziłem jego czas (51). Przy różnicach rzędu 0,3 bpb to nie zmienia wniosków, ale przy różnicach rzędu 0,01–0,03 (np. który wsad jest lepszy) już tak.

**Operator: Problem Reformulation — czas jako zmienna pierwszego rzędu w pętli treningu.** Zamiast „N kroków, które według sondy zmieszczą się w T sekund”: trening kończy się, gdy zmierzony czas treningu osiągnie T, a harmonogram lr zależy od ułamka zużytego czasu. Równość czasu staje się dokładna z konstrukcji, sondy znikają.

**Kierunek: DEEPEN.**
1. Iteracja 52: zatrzymanie po czasie w `train_lm` + ostateczna tabela przy 103,9 s (baseline wsad 64 i 128; przepis wsad 256).
2. Iteracja 53: równy czas po pełnej epoce (588 s) tym samym narzędziem — czy płytki model nadal wygrywa z głębokim, gdy budżet jest 5,7× dłuższy.
3. Potem: realna szybkość generacji (pamięć podręczna kluczy); robotyka — sieć resztowa na obiekcie D.
Nie CONCLUDE; eskalacja niepotrzebna.

## 1l. Pętla Zewnętrzna nr 11 — PIVOT po korekcie kursu użytkownika (cel v4) — 2026-12-02 16:00

**Wyzwalacz.** Polecenie użytkownika z 15:10: „Masz szukać rewolucji czegoś do czego jeszcze nikt nie doszedł” — po moim streszczeniu ok. 50 iteracji jako dokładnych pomiarów mechanizmów już znanych.

**Synteza `[INFERRED]`, trzy obserwacje.**
1. *Okolica mojego przepisu jest zajęta.* Każdy kolejny pomysł w pobliżu tablic n-gramów sprawdzony w literaturze okazywał się opublikowany w ostatnich miesiącach: tablice uczone (Over-Encoding, LongCat — sekcja 2.6), zliczenia × macierz wyjściowa jako osadzenie wejściowe (COUNT, arXiv 2610.20456, X 2026 `[REPORTED]`: zysk równy 46–89% obliczeń, adaptacja bez treningu przez podmianę tablic zliczeń), uwaga adresowana bitami znaków (Direct access attention, arXiv 2611.38402, XI 2026 `[REPORTED]`). Dalsze strojenie przepisu nie da niczego, czego ktoś już nie ma.
2. *Brakowało mi klasycznego punktu odniesienia.* `[VERIFIED]` na wycinku 3 MB enwik8: kompresor PPMd (rząd 16) koduje ostatnie 5% przy znanych 95% z 1,85 bpb w ok. 1 s jednego rdzenia CPU; xz 2,21. Pełny pomiar na 100 MB jest częścią Iteracji 54. Jeśli PPMd na pełnych danych zejdzie w okolice 1,7 (liczby z literatury kompresji `[REPORTED]`, do potwierdzenia), to moje „dokładniej i szybciej” z Iteracji 43–53 dotyczy wyłącznie porównania z małym Transformerem, a nie z najlepszą tanią metodą. To zastrzeżenie obejmuje wstecz wszystkie wpisy LLM pod celem v3.
3. *Wspólny wzorzec moich potwierdzonych wyników:* to, co ma znaną strukturę, opłaca się policzyć wprost (zliczenie, rozwiązanie układu równań), a sieć zostawić dla reszty. Tablice haszowane robią to połowicznie: adres jest stały (ostatnie 2–6 bajtów), a treść i tak uczy gradient.

**Operator: Structural Bisociation — algorytmy tekstowe z kompresji × mały model neuronowy.** Sortowanie wszystkich kontekstów korpusu (tablica sufiksów odwróconego tekstu) daje za jednym razem dopasowania dowolnej długości bez haszowania i bez uczonych parametrów; sąsiedzi zapytania w tym porządku to okno transformaty Burrowsa–Wheelera. Hipoteza robocza: uczenie korpusu = sortowanie (CPU, sekundy), a gradient uczy tylko małego czytnika, który może się przenosić między korpusami.

**Decyzja: PIVOT.** Od Iteracji 54 każda hipoteza przechodzi bramkę nowości (PROTOCOL.md, Aktualizacja v4), a punkt odniesienia obejmuje klasyczne kompresory. Linia „strojenie przepisu z tablicami” zamknięta (Iteracja 53 kończy ją jako pomiar kontrolny). Kolejka w `IDEAS_QUEUE.md` przepisana pod bramkę nowości.

**Czego nie twierdzę.** Hipoteza z Iteracji 54 składa się ze znanych części (bramka: `CZĘŚCIOWO ZNANE`); nie znalazłem tylko tego konkretnego połączenia i testu przenoszenia. Brak trafień w przeszukanych źródłach nie dowodzi, że nikt tego nie zrobił.

## 1m. Pętla Zewnętrzna nr 12 (po Iteracjach 53–56; cel v4) — 2026-12-02 18:15

**Co doszło**

| Iteracja | Wynik | Werdykt |
|---|---|---|
| 53 | równy czas 588 s: przepis z tablicami lepszy od małego Transformera o 0,15–0,17 (pomiar kontrolny, linia zamknięta) | POTWIERDZONE |
| 54 | czytnik posortowanych kontekstów: remis z tablicami w porównywalnej części okna; PPMd lepszy od wszystkich modeli w metryce okien | NIEROZSTRZYGNIĘTE (przeniesienie: ODRZUCONE) |
| 55 | pamięć rosnąca w trakcie czytania: 1,476 wobec strojonego PPMd 1,562; samo dopisywanie do pamięci daje 0,15 bpb; zpaq w najmocniejszej metodzie lepszy (1,437) | POTWIERDZONE |
| 56 | model z enwik8 na kodzie bez gradientu: 1,542 wobec PPMd 1,254; trenowany na kodzie 1,272 | ODRZUCONE |

**Wzorzec `[INFERRED]`.**
1. W tej skali o wyniku decyduje pamięć, nie sieć: zamrożenie pamięci kosztuje 0,15 bpb na enwik8 i 0,46 na kodzie, a cała sieć (pień + tablice ponad sam czytnik) daje 0,035.
2. Część uczona gradientem potrzebuje mało danych i czasu (15 s → 1,66; 104 s → 1,48), ale jest specyficzna dla korpusu: bez treningu na nowym korpusie traci 0,27.
3. Wszystko, co dotąd zbudowałem, opiera się na dosłownych dopasowaniach — tak samo jak PPM. Przewaga zpaq (1,437) bierze się z wielu rodzajów kontekstów naraz (słowa, konteksty z lukami), czyli z ręcznie zaprojektowanego uogólnienia. Uogólnienia uczonego albo wyliczonego z danych w mojej pamięci nie ma.
4. Bramka nowości działa: trzy pomysły odpadły przed testem jako opublikowane, a potwierdzony wynik (Iteracja 55) opisuję jako połączenie znanych części, nie odkrycie.

**Operator: Constraint Manipulation — zdjąć ograniczenie „sortujemy bajty”.** Porządek sufiksowy można zbudować na dowolnym ciągu symboli wyprowadzonym z tekstu. Jeśli symbole są klasami (kilka bajtów → jedna klasa), sąsiedzi dzielą długą historię klas mimo różnych bajtów — pamięć zaczyna uogólniać. Klasy można wyliczyć samym zliczaniem (skupienia bajtów o podobnych następnikach i poprzednikach), bez gradientu. To najtańsza postać pytania „czy abstrakcję da się zrobić sortowaniem”.

**Decyzja: DEEPEN (jeden krok), z warunkiem wyjścia.** Iteracja 57 sprawdza drugi magazyn na klasach bajtów, z kontrolą na klasach losowych i odniesieniem na klasach ręcznych. Jeśli zysk < 0,003 bpb albo klasy losowe dają to samo co wyliczone — linia „pamięć posortowana” jest zakończona jako inżynieria kompresji i pętla wraca do robotyki oraz do hipotez z bazy Alien (kolejka, pozycje 4–8).

**Czego nie twierdzę.** Wynik z Iteracji 55 nie jest przełomem: kompresory z mieszaniem kontekstów uczą się w trakcie czytania od lat, a najmocniejszy zmierzony (zpaq) jest lepszy. Nie mierzyłem paq8 ani cmix.

## 1n. Pętla Zewnętrzna nr 13 (po Iteracjach 57–60; cel v4) — 2026-12-02 21:35

**Co doszło**

| Iteracja | Wynik | Werdykt |
|---|---|---|
| 57 | druga pamięć posortowana po klasach bajtów: zysk 0,004 (klasy wyliczone), 0,010 (ręczne), −0,005 (losowe) | NIEROZSTRZYGNIĘTE |
| 58 | wagi jednobitowe bez ukrytej kopii: poprawka krzywizną +0,07 nad zwykłym przerzucaniem, ale 0,68 za wagami ukrytymi | NIEROZSTRZYGNIĘTE (użyteczność: ODRZUCONE) |
| 59 | statystyki zliczeń na wyjściu włączone po samodzielnej nauce: 1,967 wobec 2,048; kontrole — liczy się kolejność | POTWIERDZONE |
| 60 | ta sama zasada dla pamięci na wejściu: opóźnienie szkodzi o 0,007 | ODRZUCONE |

**Bilans celu v4 po siedmiu iteracjach (54–60) `[VERIFIED z results.tsv]`.** Potwierdzone 2 (55: pamięć rosnąca w trakcie czytania; 59: kolejność podpowiedzi na wyjściu), nierozstrzygnięte 3 (54, 57, 58), odrzucone 2 (56, 60) oraz dwie tezy cząstkowe (przeniesienie statyczne, użyteczność treningu bez wag ukrytych). Sześć pomysłów odpadło przed testem: trzy opublikowane (zliczenia jako osadzenie wejściowe; uwaga adresowana bezpośrednio; „kiedy zapominać” w robotyce), jeden nie na temat, dwa rozumowaniem.

**Wzorzec `[INFERRED]`.**
1. Oba potwierdzone wyniki są przyrostowe i mają znanych sąsiadów. Nic z tego nie jest rzeczą, do której nikt nie doszedł.
2. Arena „modele do 3 M parametrów na enwik8, minuty na laptopie” rozstrzyga dobrze dwa rodzaje pytań: (a) hybrydy sieci z pamięcią — bo tu klasyka (PPMd, zpaq) jest mocnym, uczciwym odniesieniem; (b) pytania o DYNAMIKĘ UCZENIA przy równej liczbie kroków (jak Iteracja 59) — bo porównują dwie procedury treningu tego samego modelu, więc ani klasyczne odniesienie, ani obciążenie maszyny ich nie psują. Źle rozstrzyga mechanizmy czysto neuronowe, których zaleta ma się ujawnić w skali (Iteracja 58): sieć jest za mała, żeby cokolwiek pokazać.
3. Jakość pomiaru: trzy z siedmiu iteracji wymagały powtórki z powodu moich błędów (wolna operacja na MPS, pamięć podręczna MPS, porównanie przy budżecie czasu na obciążonej maszynie). Wszystkie wykryte przed werdyktem; koszt ok. 1,5 h.
4. Baza hipotez Alien: z dziewięciu przeczytanych propozycji dwie dały się przetestować tutaj w wersji pomniejszonej (58, 59); pozostałe wymagają dużych modeli albo innych środowisk. Wyszukiwanie leksykalne w bazie słabo trafia w temat.

**Operator: Problem Reformulation — z „jaki nowy mechanizm” na „jakie pytanie ta arena umie rozstrzygnąć tak, żeby odpowiedź miała znaczenie poza nią”.** Odpowiedź z punktu 2: pytania o dynamikę uczenia w kontrolowanych porównaniach o równej liczbie kroków. Iteracja 59 jest pierwszym takim wynikiem: jasny efekt (0,08 bpb), kontrole rozdzielające mechanizm, granica (Iteracja 60).

**Decyzja: BROADEN, dwa tory.**
- Tor A (dynamika uczenia): (1) czy efekt kolejności rośnie czy maleje z rozmiarem modelu i długością treningu; (2) czy dotyczy każdej gotowej treści na wyjściu, czy tylko zliczeń (uczone tablice na wyjściu jako kontrola); (3) gdzie leży optymalne okno włączenia. Jeśli efekt rośnie ze skalą — pakiet do eskalacji w `deploy/`.
- Tor B (robotyka, symulacja): Iteracja 61 w toku; dalsze hipotezy własne po bramce nowości.
- Zaparkowane: pamięć posortowana (54–57), wagi jednobitowe bez ukrytej kopii (58).

**Czego nie twierdzę.** Po siedmiu iteracjach pod celem v4 nie ma wyniku, który zasługiwałby na słowo „przełom”. Jest jeden nowy punkt na zmierzonej granicy jakość–czas (55) i jedna zasada treningu z kontrolami i znaną granicą (59, 60).

## 1o. Pętla Zewnętrzna nr 14 (po Iteracjach 61–64; cel v4) — 2026-12-03 00:05

**Co doszło**

| Iteracja | Wynik | Werdykt |
|---|---|---|
| 61 | robotyka (symulacja): kolejność podpowiedzi w sterowaniu bez znaczenia; sama podpowiedź pogarsza błąd w ruchu o 9–10% | ODRZUCONE |
| 62 | pułapka gotowej podpowiedzi jest trwała i rośnie: 0,068 → 0,122 → 0,140 po 2000 / 4000 / 6000 kroków | POTWIERDZONE |
| 63 | start wag mieszania od zera nie chroni: model sam włącza podpowiedź w 250–500 kroków | ODRZUCONE |
| 64 | przy 5× większym modelu efekt ponad dwukrotnie większy: 0,177 | POTWIERDZONE |

**Wzorzec `[INFERRED]`.**
1. Jeden wynik z toru „dynamika uczenia” przeszedł pięć kolejnych prób obalenia: kontrole kolejności (59), dłuższy trening (62), miękki start (63), większy model (64), a jego granice są wyznaczone (60: nie dotyczy pamięci wejściowej; 61: nie dotyczy sterowania). Efekt rośnie w obu kierunkach skalowania, które umiem tu zmierzyć — z długością treningu i z rozmiarem modelu.
2. Mechanizm, który zgadza się ze wszystkimi pomiarami: gotowa odpowiedź od pierwszego kroku natychmiast obniża stratę, więc gradient uczy pień tylko reszty po podpowiedzi; pień nigdy nie buduje cech, które powstają przy uczeniu się łatwych przewidywań, i nie nadrabia tego później (wynik „samego pnia” ok. 8 bpb, czyli nic). Model zostawiony sam sobie wybiera tę drogę zachłannie (63).
3. To pierwszy wynik pod celem v4, który ma kierunek przeciwny do opublikowanej tezy o uczeniu reszty względem modelu n-gramowego (2022, `[REPORTED]`, znam tylko z opisu) i który rośnie ze skalą zamiast maleć. Nadal jest zgodny ze starą praktyką „najpierw sieć, potem interpolacja”, więc nie nazywam go odkryciem — ale jest rozstrzygalny w większej skali i ma tam praktyczne znaczenie (hybrydy sieci ze statystykami, priorytety na wyjściu, pamięci dołączane do logitów).
4. Robotyka pod celem v4: jeden test, odrzucony; baza Alien nie dała tu testowalnej hipotezy.

**Operator: GitHub & arXiv Mining — ustawić wynik względem prac, których dotyka, zanim pójdzie dalej.** Do zrobienia w następnej iteracji: przeczytać pełny tekst pracy o uczeniu reszty względem n-gramu (2022) i pracy COUNT (2026) pod kątem tego, KIEDY priorytet jest włączany i czy raportują wspólny trening od zera; sprawdzić, czy ktoś opisał „pułapkę” wprost.

**Decyzja: DEEPEN (tor A) + eskalacja.**
- Pakiet eskalacji: `deploy/prior_order/` (skrypt, wymagania, komenda, koszt), notatka w `to_human/SCALING_ESCALATION.md`. Nie uruchamiam niczego poza laptopem.
- Lokalnie dalej: (1) przegląd literatury jak wyżej; (2) czy pułapka dotyczy też uczonych tablic na wyjściu; (3) okno włączenia; (4) trwałość przy d = 240.

**Czego nie twierdzę.** Efekt zmierzony na jednym korpusie bajtowym, modelach do 3 M parametrów i oknach 128 bajtów. Nie wiem, czy utrzymuje się przy modelach, na których priorytety n-gramowe są faktycznie używane.

## 1p. Pętla Zewnętrzna nr 15 (po Iteracjach 65–68; cel v4) — 2026-12-03 02:50

**Co doszło**

| Iteracja | Wynik | Werdykt |
|---|---|---|
| 65 | większy model i dłuższy trening naraz: różnica 0,219 (rośnie: 0,155 → 0,206 → 0,219) | POTWIERDZONE |
| 66 | pułapka nie zależy od postaci statystyk (sam rząd 2: 0,266; ograniczone weto: 0,080) | POTWIERDZONE |
| 67 | stała waga priorytetu jej nie usuwa, tylko pogłębia (0,153) | POTWIERDZONE |
| 68 | sonda: pień „od początku” niesie 3,78 bpb informacji, „później” 2,88, sama sieć 2,13 | POTWIERDZONE |

**Stan wyniku „pułapka gotowej podpowiedzi” `[VERIFIED lokalnie]`.**
- Zjawisko: poprawny priorytet zliczeń n-gramów dodany do wyjścia modelu językowego od pierwszego kroku daje trwale gorszy model niż ten sam priorytet włączony po kilkuset krokach samodzielnej nauki.
- Skalowanie (różnica w bpb): d = 96 → 0,081 (2000 kroków), 0,140 (6000); d = 240 → 0,177 (2000), 0,219 (6000).
- Odporność: kolejność, nie przerwa (59); tempo uczenia strojone z obu stron (59, 64); miękki start nie pomaga (63); postać statystyk (66); stała albo uczona waga (67).
- Granice: nie dotyczy pamięci podawanej na wejściu (60) ani podpowiedzi w sterowaniu (61).
- Mechanizm: bezpośredni pomiar sondą (68).
- Otwarte: rozbieżność z opublikowanymi pracami, które raportują korzyść z priorytetu od początku (NGRAMRES, Cold Fusion) — niewyjaśniona lokalnie; zostają skala, tokeny i jakość wygładzania.

**Wzorzec `[INFERRED]`.** Lokalna charakterystyka się wysyca: dziewięć iteracji (59–68) dało spójny obraz i każda następna lokalna odmiana (okno włączenia, kolejny wariant statystyk) zmieni go niewiele. To, co zostało, wymaga albo większej skali (decyzja użytkownika; pakiet gotowy), albo odtworzenia warunków literatury (tokeny, model Knesera–Neya), czego ten kod nie ma.

**Operator: Problem Reformulation — od „czy zjawisko istnieje” do „co z niego wynika dla celu pętli”.** Cel pętli to tańszy trening od zera. Z wyniku wynikają dwie rzeczy do sprawdzenia tanio: (1) przepis — priorytet zliczeń włączany późno jako darmowy (bez uczonych tablic i bez ruchu pamięci optymalizatora) zamiennik uczonych tablic n-gramów: ile brakuje do tablic uczonych przy równym CZASIE, nie tylko przy równych krokach; (2) uogólnienie — czy to samo dotyczy innych gotowych podpowiedzi na wyjściu (czytnik posortowanej pamięci dodany do logitów).

**Decyzja: tor A domknąć dwiema iteracjami (przepis przy równym czasie; czytnik na wyjściu), potem BROADEN — nowe poszukiwanie hipotez.** Eskalacja czeka na decyzję użytkownika.

**Czego nie twierdzę.** To nadal jeden korpus bajtowy, modele do 3 M parametrów, okna 128 bajtów. Wynik jest solidnie zmierzony lokalnie i sprzeczny z kierunkiem raportowanym w literaturze dla dużych modeli — nie wiem, która strona ma rację w skali.

## 1q. Pętla Zewnętrzna nr 16 (po Iteracjach 69–71; trzy odrzucenia z rzędu; cel v4) — 2026-12-03 04:30

**Co doszło**

| Iteracja | Wynik | Werdykt |
|---|---|---|
| 69 | priorytet zliczeń włączany późno nie zastępuje tablic uczonych przy równym czasie (2,029 wobec 1,774) | ODRZUCONE |
| 70 | głosy posortowanej pamięci na wyjściu nie tworzą pułapki (różnica 0,003) | ODRZUCONE |
| 71 | tymczasowa faza worków bajtów szkodzi (bez tablic −0,14 do −0,20; z tablicami −0,011) | ODRZUCONE |

**Wzorzec `[INFERRED]`.**
- Trzy różne postaci wczesnej „pomocy” zostawiają w tej skali trwałą stratę: gotowa podpowiedź na wyjściu (59–68), cel wielobajtowy i zgrubne wejście (71). Dla dwóch z nich literatura dużych modeli raportuje znak przeciwny (uczenie reszty po n-gramach; superpozycja tokenów). W mojej arenie (model bajtowy 1–3 M parametrów, do 6000 kroków, okna 128 bajtów) najlepiej wypada za każdym razem zwykły trening zadania końcowego od pierwszego kroku, z pamięcią podaną na wejściu.
- Słabym ogniwem jest sama arena, nie pojedyncze hipotezy: (a) bity na bajt na enwik8 nagradzają pamięć dosłowną — klasyczne kompresory (PPMd, zpaq) biją każdą sieć, którą tu wytrenowałem; (b) wyniki odwracają się względem literatury skali, więc ani potwierdzenia, ani odrzucenia nie przenoszą się w górę; (c) po 18 iteracjach pod kursem v4 dwa potwierdzone wyniki są: przyrostowy (55) i instancja znanego zjawiska (59–68).
- Dla celu użytkownika („LLM od zera taniej”) jakość modelu językowego to uogólnianie, nie kompresja bajtów Wikipedii. Dotąd nie mierzyłem uogólniania wcale.

**Operator: Problem Reformulation — zmiana areny.** Z „bity na bajt na enwik8” na „uogólnianie gramatyczne z 10 mln słów”: korpus BabyLM 2026 Strict-Small (10 000 000 słów, 54,4 MB) i test BLiMP w wersji filtrowanej BabyLM (67 zestawów, 59 875 par zdań poprawne/niepoprawne; model zalicza parę, gdy przypisuje zdaniu poprawnemu większe prawdopodobieństwo; 50% = losowo). Powody:
1. To zadeklarowana granica efektywności danych; podsumowanie trzeciej edycji konkursu (2025) `[REPORTED]`: brak silnej korelacji między FLOPs treningu a wynikiem — decyduje metoda. To arena, w której tani eksperyment może znaleźć coś nowego.
2. Pamięć dosłowna i zliczenia nie rozwiązują par wymagających zgody między odległymi słowami, więc klasyka nie dominuje z góry (do zmierzenia: słowny model 5-gramowy na tym samym korpusie).
3. Ocena jest tania (tylko przejście w przód po 120 tys. krótkich zdań).
4. Moje dotychczasowe dźwignie (tablice n-gramów, Muon, przepis pod zegarem) dostają drugą, niezależną miarę: czy kupują gramatykę, czy tylko kompresję. Listopadowe prace (Chorus, COUNT, „Bigger Model or Bigger Table?”) promują tablice n-gramów jako zamiennik części pnia — pytanie o gramatykę jest przy nich otwarte do sprawdzenia w bramce.

**Decyzja: PIVOT areny dla linii LLM.** Iteracja 72 = kalibracja nowej areny (pomiar kontrolny, nie hipoteza nowości): odniesienie klasyczne, zwykły model bajtowy, tablice, przepis pod zegarem — trafność BLiMP i val bpb obok siebie. Potem pierwsza hipoteza: rozdzielenie „kompresja a gramatyka” dla pamięci n-gramowej. Val bpb na enwik8 zostaje jako miara pomocnicza. Robotyka bez zmian (symulacja; hipoteza o rankingu regulatorów odłożona po bramce).

**Czego nie twierdzę.** Mały model bajtowy uczony minuty będzie daleko od czołówki konkursu (modele ~100 M parametrów, godziny GPU). Celem jest granica „trafność gramatyczna za czas na laptopie”, nie tabela wyników. Zmiana areny nie unieważnia wcześniejszych pomiarów — zmienia pytanie, na które odpowiadają następne.

## 1r. Pętla Zewnętrzna nr 17 (po Iteracjach 72–76; arena gramatyczna; cel v4) — 2026-12-03 07:55

**Co doszło**

| Iteracja | Wynik (trafność BLiMP po nauce z 10 mln słów; 50% = losowo) | Werdykt |
|---|---|---|
| 72 | kalibracja: model bajtowy 51,5%; z tablicami 54,1%; przepis pod zegarem 57,6–57,7%; słowny n-gram 55,9–56,0% | NIEROZSTRZYGNIĘTE |
| 73 | klasy słów jako tablice sieci: +0,3 pkt przy równym czasie; klasy wyliczone biją losowe o 1,4–1,7 pkt | ODRZUCONE |
| 74 | sam n-gram na klasach słów, bez sieci: 59,6% | NIEROZSTRZYGNIĘTE |
| 75 | sieć na ciągu klas, 104 s: 58,9% | ODRZUCONE |
| 76 | 600 s: sieć na klasach 60,8%; przepis bajtowy 60,3% | NIEROZSTRZYGNIĘTE |

**Wzorzec `[INFERRED]`.**
- Wszystko, co tanie, kończy w paśmie 57,7–61% i myli się w tych samych zestawach (korelacje po zestawach 0,88–0,94; najlepsza metoda dobierana osobno dla każdego zestawu daje 64–65,5%).
- Zmiana ALFABETU (bajty → klasy słów) przesuwa wynik o 1–2 pkt; zmiana CZASU (×6) o 2–2,6 pkt; ani jedno, ani drugie nie rusza zestawów trudnych (średnio 25–28% → 28–32%).
- Zestawy trudne wymagają zależności nielokalnych (licencjonowanie „ever/any”, luki, zgoda przez wtrącenie, kwantyfikatory). W nich zdanie niepoprawne jest lokalnie CZĘSTSZE, więc każdy model, który przybliża częstość lokalną — zliczeniowy czy mała sieć przewidująca następny element — systematycznie wybiera źle (wyniki poniżej 50%, miejscami 3–8%).
- Słabym ogniwem jest więc sygnał uczący: przewidywanie następnego elementu nagradza przede wszystkim częstość lokalną, a w budżecie minut model nie dochodzi dalej.

**Operator: Problem Reformulation — zmiana sygnału uczącego.** Zamiast „przewiduj następny element” — „odróżnij zdanie prawdziwe od lokalnie wiarygodnej podróbki”. Podróbki generuje za darmo model zliczeniowy na klasach: w wybranych pozycjach podstawia słowo, które często stoi między takimi samymi klasami sąsiadów. Ponieważ podróbka jest lokalnie wiarygodna z konstrukcji, dyskryminator nie może wygrać częstością lokalną i musi użyć reszty zdania. Koszt kroku jest mały: wyjściem jest jedna liczba na pozycję (bez warstwy wyjściowej po słowniku), ciąg jest na poziomie słów, uwaga dwustronna. To znany schemat wykrywania podmienionych tokenów (ELECTRA, 2020) z nietypowym, darmowym generatorem; bramka nowości do sprawdzenia przed prerejestracją.

**Decyzja: DEEPEN w arenie gramatycznej, ale innym sygnałem (Iteracja 77).** Kryterium zostaje to samo co w Iteracji 75: przebić zliczanie o 2 pkt przy równym czasie łącznym. Robotyka bez zmian (symulacja; nic nowego w kolejce po bramce).

**Czego nie twierdzę.** Pasmo 58–61% to poziom modeli n-gramowych; opublikowane modele uczone na tych samych 10 mln słów, ale o rzędy wielkości większym nakładem obliczeń, mają wyniki znacznie wyższe (liczb nie weryfikowałem). Żaden wynik z Iteracji 72–76 nie jest rzeczą, do której nikt nie doszedł; najbliżej jest pomiar, że klasowy n-gram bez sieci (59,6%) dorównuje małym sieciom po 10 minutach treningu.

## 1s. Pętla Zewnętrzna nr 18 (po Iteracjach 77–79; trzy odrzucenia z rzędu; arena gramatyczna) — 2026-12-03 09:10

**Co doszło**

| Iteracja | Wynik | Werdykt |
|---|---|---|
| 77 | dyskryminator podmienionych słów z generatorem zliczeniowym: 53,7% (zliczanie 59,6%); nie skaluje się z czasem | ODRZUCONE |
| 78 | połączenie ocen zliczania i dyskryminatora: 59,9% na części testowej (samo zliczanie 59,6%) | ODRZUCONE |
| 79 | diagnoza: po odjęciu częstości słów zestawy trudne 28,3% → 32,4% | ODRZUCONE |

**Wzorzec `[INFERRED]`.** Po ośmiu iteracjach w arenie gramatycznej obraz się zamknął: (a) tanie metody kończą w paśmie 58–61%; (b) granicę efektywności do 10 minut wyznacza zliczanie na klasach słów (59,6% w 45 s); (c) systematyczny błąd w 17 zestawach nie pochodzi z częstości słów ani długości zdań, tylko z częstości lokalnych konstrukcji; (d) ani inny alfabet, ani sześciokrotnie dłuższy czas, ani inny sygnał uczący tego nie ruszają.

**Operator: GitHub & arXiv Mining** (Lacuna, 3 zapytania + karty modeli konkursu) `[REPORTED]`:
- Oficjalne punkty odniesienia na filtrowanym BLiMP: GPT-2 (124 M parametrów, 10 epok) 66,36%; GPT-BERT (31 M, 10 epok) 71,66% (findings 2.9).
- „A Pre-Training Analogue of Grokking in Language Models” (arXiv 2606.00230): uogólnienie gramatyczne z fraz widzianych dosłownie na niewidziane następuje z opóźnieniem 100–900 kroków w modelach 35–130 M parametrów i wiąże się z przebudową kilku głowic uwagi; „Sudden Drops in the Loss” (ICLR 2024): nabywanie składni to przejście fazowe w treningu.
- „Specialization, Diversity, and Scaling in Child-Scale Language Models” (arXiv 2610.36679): w skali dziecka model 5-gramowy odtwarza większość zachowania sieci; sieć zaczyna go wyprzedzać dopiero po 0,4–1,6 mln słów. Mój wynik z Iteracji 74 (klasowy n-gram dorównuje małym sieciom po 10 mln słów w teście gramatycznym) leży w tej samej okolicy — nie jest odosobniony.
- Wniosek z literatury: to, czego brakuje w zestawach trudnych, pojawia się w sieciach jako opóźnione, skokowe uogólnienie przy większych modelach i dłuższym treningu. Nie znalazłem metody, która przyspiesza to o rzędy wielkości.

**Decyzja: ostatni krok DEEPEN wymierzony w zdiagnozowaną przyczynę, potem CONCLUDE areny dla metod „minutowych”.** Iteracja 80: zliczanie rozszerzone o to, czego n-gram nie widzi — mieszanka klas o kilku ziarnistościach (rzadsze klasy = gęstsze długie konteksty) oraz cechy nielokalne (klasa pierwszego słowa zdania, zbiór klas występujących wcześniej w zdaniu). Jeśli zestawy trudne się nie ruszą, zamykam arenę wnioskiem: w budżecie minut na laptopie granicą jest poziom modeli n-gramowych, a brakujące 6–12 punktów do oficjalnych punktów odniesienia kosztuje rzędy wielkości więcej obliczeń.

**Czego nie twierdzę.** Nie pokazałem, że tania droga do zależności nielokalnych nie istnieje — pokazałem, że cztery konkretne próby (alfabet, czas, sygnał, punktowanie) jej nie dają.

## 1t. Zamknięcie areny gramatycznej dla metod „minutowych” (Iteracje 72–80) — 2026-12-03 09:35

**Wniosek `[VERIFIED lokalnie]`.** Po nauce z 10 mln słów (BabyLM 2026 Strict-Small) i ocenie na 59 875 parach BLiMP:

| Metoda | Trafność | Koszt na laptopie |
|---|---|---|
| słowny n-gram | 55,9% | ok. 30 s CPU |
| **n-gram na klasach dystrybucyjnych słów (bez sieci)** | **59,6%** | **ok. 45 s CPU** |
| małe sieci (bajty z tablicami; ciąg klas) | 57,7–58,9% | 104 s |
| te same sieci | 60,3–60,8% | 600 s |
| dyskryminator podmienionych słów | 53,7% | 104 s |
| oficjalne punkty odniesienia `[REPORTED]` | 66,4% (GPT-2, 124 M) / 71,7% (GPT-BERT, 31 M) | 10 epok, rzędy wielkości więcej obliczeń |

- Do 10 minut granicę efektywności wyznacza zliczanie na klasach słów; sieć potrzebuje ok. 10 minut, żeby wyprzedzić je o 1 punkt.
- 17 z 67 zestawów jest systematycznie poniżej 40% we wszystkich modelach opartych na częstości. Przyczyną nie jest częstość słów ani długość zdań (79), tylko częstość lokalnych konstrukcji. Nie ruszają ich: inny alfabet (74–75), czas ×6 (76), inny sygnał uczący (77–78), cechy nielokalne ze zliczeń (80).
- W tej skali trafność gramatyczna sieci rośnie liniowo z kompresją przy krótkich budżetach (72) i nieco szybciej przy dłuższych (76).

**Czego ten wniosek nie obejmuje.** Większych modeli i godzin treningu (tam literatura opisuje opóźnione, skokowe uogólnienie składniowe); modeli maskowanych; uczonych wag cech nielokalnych. Liczby oficjalnych punktów odniesienia pochodzą z kart modeli edycji 2025 i nie były przeze mnie odtwarzane.

**Co zostaje jako pomysł na później (nie testowane):** priorytet uwagi wyliczony ze zliczeń (współwystępowanie klas na odległość) dla modelu oceniającego token w kontekście dwustronnym — celuje wprost w to, co według literatury zmienia się przy opóźnionym uogólnieniu (kilka głowic uwagi zaczyna patrzeć na właściwy kontekst).

## 1u. Pętla Zewnętrzna nr 19 (po Iteracjach 80–83) — 2026-12-03 11:05

**Co doszło**

| Iteracja | Wynik | Werdykt |
|---|---|---|
| 80 | zliczanie z cechami nielokalnymi nie rusza zestawów trudnych; arena gramatyczna zamknięta dla metod minutowych | ODRZUCONE |
| 81 | przesiewanie struktur regulatora po 10% treningu: oba sygnały ujemnie skorelowane z rankingiem końcowym | ODRZUCONE |
| 82 | „PD + sieć” poza zakresem fizyki +5,3% wobec samej sieci, 4 seedy, bez separacji | NIEROZSTRZYGNIĘTE |
| 83 | to samo na 12 seedach: +6,35% (p = 0,026), ogon +11,1% (p = 0,0055); w zakresie −2,4% | POTWIERDZONE |

**Wzorzec `[INFERRED]`.** W całej pętli potwierdzenia przychodzą nie z zaplanowanych „dużych pomysłów” (te prawie zawsze padają), tylko z anomalii zauważonych w kontrolowanym pomiarze i powtórzonych z mocą: tak było z pułapką gotowej podpowiedzi (59 → 62–68) i tak jest teraz (81 → 82 → 83). Oba potwierdzone wyniki mają tę samą postać: gotowa pomoc dostępna od pierwszego kroku (statystyki n-gramów na wyjściu modelu językowego; człon PD w regulatorze) daje model lepszy tam, gdzie pomoc pasuje, i gorszy tam, gdzie nie pasuje albo gdzie trzeba było nauczyć się czegoś samemu. W Iteracji 61 sprawdzałem kolejność podpowiedzi w sterowaniu i wyszło zero — ale mierzyłem wtedy tylko koszt w zakresie treningowym, nie poza nim.

**Słabe ogniwo:** mechanizm wyniku 83 jest odczytany po fakcie. Są dwa wyjaśnienia o różnych przewidywaniach: (M1) teoria sterowania — stałe wzmocnienie przy długim opóźnieniu i małym tłumieniu traci zapas stabilności, a reszta tego nie naprawia (wtedy różnica powinna rosnąć ze sztywnością PD; w Iteracji 82 nie rosła); (M2) dynamika uczenia — obecność rusztowania od początku zmienia to, czego uczy się sieć (wtedy włączenie rusztowania dopiero po samodzielnej nauce powinno przywrócić odporność).

**Operator: Constraint Manipulation** — zdjąć założenie, że rusztowanie jest obecne przez cały trening: te same struktury, ale człon PD włączany w 40–60% kroków.

**Decyzja: DEEPEN w robotyce (Iteracja 84)** — zaplanowana siatka opóźnienie × tarcie lepkie (gdzie powstaje różnica) i ramię z późnym rusztowaniem (czy to znów kwestia kolejności). Jeśli M2 się potwierdzi, zasada „najpierw samodzielnie, potem z pomocą” miałaby drugi, niezależny przypadek poza modelami językowymi — i wtedy warto wrócić do pytania o skalę. Jeśli nie, wynik 83 zostaje praktyczną przestrogą o stałych wzmocnieniach.

**Czego nie twierdzę.** Jedno ramię o dwóch stawach w jednym symulatorze; nic na sprzęcie; efekt 6% jest mały.

## 1v. Korekta interpretacji wyników 83–84 po analizie między seedami (2026-12-03 11:45) `[VERIFIED liczby; INFERRED interpretacja — analiza po fakcie, bez prerejestracji]`

Na 24 biegach samej sieci (seedy 20–31 i 40–51, ten sam kod i trening) koszt poza zakresem fizyki i koszt w zakresie treningowym są ze sobą silnie UJEMNIE skorelowane:

- koszt poza zakresem ≈ 0,943 − 6,66 · koszt w zakresie; r = −0,85; odchylenie reszt 0,0086;
- 6 biegów najlepszych w zakresie: w zakresie 0,1116, poza zakresem 0,2007; 6 biegów najgorszych w zakresie: 0,1167 i 0,1666 — czyli 4% różnicy w zakresie odpowiada 20% różnicy poza nim, w przeciwną stronę;
- koszt poza zakresem jest wyznaczony niemal w całości przez odporność na opóźnienie (korelacja z komórką „opóźnienie 8 × tarcie × 0,45”: +1,00; z samym opóźnieniem: +0,94), a przy zmianie samych mas zależność jest odwrotna (−0,97): biegi „agresywne” lepiej znoszą inne masy i gorzej opóźnienie.

**Co to zmienia.** Biegi „PD + sieć” mają koszt w zakresie 0,1110; prosta samej sieci przewiduje dla takiego kosztu 0,2040 poza zakresem, a rzeczywiście jest 0,1975 (o 3,2% MNIEJ). Rusztowanie PD nie jest więc samo w sobie mniej odporne: przy tym samym wyniku w zakresie jest nawet nieco odporniejsze. Wynik z Iteracji 83–84 („PD + sieć gorsze poza zakresem o 6–7%”) pozostaje prawdziwy jako pomiar, ale jego właściwy opis brzmi: trening z rusztowaniem pewniej ląduje na „agresywnym” końcu wspólnej krzywej wymiany między dopasowaniem do fizyki z treningu a odpornością na opóźnienie. Zjawiskiem jest sama krzywa wymiany, nie rusztowanie.

**Wniosek praktyczny (do sprawdzenia przyczynowo w Iteracji 85):** wybieranie polityki albo punktu zatrzymania treningu według wyniku w symulatorze z fizyką treningową systematycznie wybiera polityki najmniej odporne na opóźnienie.

**Czego nie twierdzę.** To klasyczna wymiana między szybkością regulacji a zapasem stabilności; zależy od tego, jakie odchylenia fizyki uznajemy za „poza zakresem” (dla samych mas znak jest odwrotny). Analiza jest po fakcie; jedno ramię, jeden symulator.

**Dopisek po Iteracji 85 (12:25):** test przyczynowy tego „wniosku praktycznego” wypadł negatywnie — dłuższy trening (600 → 2400 kroków) poprawia koszt w zakresie o 3,4% i poza zakresem o 5,0%. Korelacja między seedami przy 600 krokach jest faktem pomiarowym, ale nie jest krzywą wymiany, po której polityka przesuwa się w trakcie treningu; zalecenia o wyborze polityk nie wolno z niej wyprowadzać.

## 1w. Pętla Zewnętrzna nr 20 (po Iteracjach 84–87; robotyka w symulacji) — 2026-12-03 13:40

**Co doszło**

| Iteracja | Wynik | Werdykt |
|---|---|---|
| 84 | strata rusztowania PD zlokalizowana (długie opóźnienie × małe tarcie: +14%); późne włączenie odzyskuje ok. 1/3 (p = 0,084); powtórka wyniku 83 (+7,3%) | NIEROZSTRZYGNIĘTE (kolejność) |
| 85 | dłuższy trening poprawia koszt w zakresie i poza nim — korelacja między seedami nie jest krzywą wymiany | ODRZUCONE |
| 86 | strata rusztowania trwa przy 2400 krokach (+5,7%, p = 0,034); przewaga w zakresie znika | POTWIERDZONE |
| 87 | późne rusztowanie przy 2400 krokach: połowa straty odzyskana, nieistotnie (p = 0,18); na „serwie” istotnie (p = 0,0001) | NIEROZSTRZYGNIĘTE |

**Stan wątku robotycznego `[VERIFIED lokalnie]`.** Stałe rusztowanie PD wokół uczonej polityki: (a) przyspiesza naukę na początku; (b) nie poprawia jakości końcowej w zakresie fizyki z treningu; (c) zostawia politykę gorszą poza zakresem o 6–9% (trzy rozłączne zestawy seedów przy 600 krokach i jeden przy 2400), wyłącznie w kombinacji długiego opóźnienia z małym tarciem lepkim; (d) włączane późno traci mniej, ale tego nie rozstrzygnąłem. Efekty rzędu kilku procent, jedno ramię, jeden symulator.

**Wzorzec `[INFERRED]`.** Trzy potwierdzone linie pętli pod kursem v4 mają wspólną postać i różną siłę: (1) pułapka gotowej podpowiedzi w modelach językowych — efekt duży (0,08–0,22 bita na bajt) i ROSNĄCY ze skalą w zakresie, który zmierzyłem; (2) rusztowanie PD w sterowaniu — efekt mały (6–9%) i MALEJĄCY z długością treningu; (3) pamięć rosnąca w trakcie czytania — przyrostowy. Jedynym wynikiem, którego znaczenie mogłoby być duże, pozostaje (1), a jego słabym ogniwem jest od Iteracji 68 to samo: nie wiem, co dzieje się powyżej 3 M parametrów i 6000 kroków, a literatura dużych modeli raportuje kierunek przeciwny.

**Operator: Constraint Manipulation — zdjąć własne ograniczenie „biegi po kilka–kilkanaście minut”.** Laptop pozwala na bieg o rząd wielkości większy (kilkanaście milionów parametrów, dziesiątki tysięcy kroków, godziny). To nie jest eskalacja poza laptop (ta nadal czeka na decyzję użytkownika), tylko wykorzystanie sprzętu, który pętla ma do dyspozycji.

**Decyzja: wątek robotyczny CONCLUDE na tym etapie; wrócić do pułapki gotowej podpowiedzi jednym dużym lokalnym testem skali (Iteracja 88).** Jeśli różnica między „podpowiedzią od początku” a „podpowiedzią później” przy modelu kilka razy większym i treningu kilka razy dłuższym dalej rośnie — argument za eskalacją się wzmacnia; jeśli maleje albo znika — sprzeczność z literaturą rozwiązuje się na korzyść literatury i wynik (1) zostaje zjawiskiem małej skali.

**Czego nie twierdzę.** Jeden dodatkowy punkt skali nie rozstrzyga, co dzieje się przy miliardach parametrów.

## 1x. Iteracja 88 przerwana bez werdyktu; przeprowadzka na serwer — 2026-12-03 17:45 (zegar systemowy)

**Iteracja 88 — stan `[VERIFIED]`.** Bieg `scripts/run_iter88.sh` (start 10:45:52) policzył 15 000 z 30 000 kroków ramienia P0 (priorytet zliczeń od kroku 0, lr 0,001, 8 warstw, d = 512). Val bpb co 2500 kroków: 2,5472 (krok 0) → 2,0729 → 2,0297 → 1,9707 → 1,8918 → 1,8345 → 1,7924 (`logs/esc_full_P0_s0.log`; ostatni zapis 13:20). O 17:34 procesu nie było. Dziennik zasilania (`pmset -g log`) pokazuje wybudzenie w tle o 13:30:22, a `kern.boottime` — uruchomienie systemu o 14:16:58: laptop zasnął po ostatnim zapisie i został uruchomiony ponownie; proces odłączony od sesji tego nie przeżył. Ramiona PA i B nie zostały uruchomione, pliku wyniku P0 nie ma.

**Werdykt: brak.** Kryterium H88 dotyczy różnicy P0 − PA po 30 000 kroków; z połowy jednego ramienia nic nie wynika (w `results.tsv` status `crash`). Jedyna obserwacja z krzywej P0 `[VERIFIED]`: w tej skali model z priorytetem od kroku 0 po 15 000 kroków ma 1,7924 bita/bajt — lepiej niż wszystkie lokalne punkty „od początku” przy d = 96 i d = 240 (1,95–2,05 po 2000–6000 kroków), co bez ramion PA i B niczego nie mówi o pułapce. Moje przewidywanie z prerejestracji (P0 − PA ≥ 0,05 z prawdopodobieństwem 65%) pozostaje niesprawdzone.

**Błąd własny.** W prerejestracji zapisałem „nie ma wznawiania — przerwane ramię trzeba liczyć od nowa” i mimo to uruchomiłem 10,5-godzinny bieg na laptopie bez blokady usypiania i bez punktów kontrolnych. Zasada dopisana do `research-state.yaml` (`zasady_lokalne`, „DŁUGIE BIEGI”).

**Przeprowadzka (polecenie użytkownika, ok. 17:30, dosłownie):** „prznosimy sie na serwer z mojego kompa zrób repo na githubioe z tego co n\masz i policzyłeś i odkryłeś i napiws prompta do następnego fable taki sam master prompt full develop”.
- Repozytorium: `https://github.com/adam-kowalczyk1/future_of_learning_ai` (prywatne); cała historia commitów, `logs/` z surowymi wynikami, bez `data/`.
- Nowe pliki: `README.md`, `requirements.txt`, `scripts/fetch_data.sh` (odtwarza publiczne dane i sprawdza sumy kontrolne), `MASTER_PROMPT.md` (prompt dla następnego agenta).
- Próba generalna `[VERIFIED, 17:40]`: świeży klon w katalogu tymczasowym + `scripts/fetch_data.sh` (69 s, 264 MB) — sumy enwik8, plików BabyLM, `train.bin` i 67 zestawów BLiMP zgodne z laptopem; `cls254.bin` identyczny; `pytest`: 87 testów przeszło. Sprawdzone na tym samym laptopie (macOS, MPS) — **nie na Linuksie i nie na CUDA** `[NOT VERIFIED]`.
- Poza repozytorium zostają pliki nieodtwarzalne z sieci: `data/corpus.bin`, `data/code.bin`, `data/ckpt68/` (potrzebne tylko do powtórek Iteracji 1–15, 54–56 i 68).
- Iteracja 88 ma być policzona na serwerze pełnym pakietem `deploy/prior_order/run.sh` (3 ramiona × 3 seedy) — to wersja mocniejsza niż lokalna (1 seed).

### 1x. Iteracja 89 — powtórka wyniku 59 na innej maszynie (2026-12-03 19:00 UTC) — POTWIERDZONE (pomiar kontrolny)

Pytanie: czy „pułapka gotowej podpowiedzi” (d = 96, 2000 kroków, enwik8) jest własnością modelu i danych, czy urządzenia (wszystkie wcześniejsze liczby: M1 Max, MPS, torch 2.11). Maszyna: kontener x86-64, 4 rdzenie, bez GPU, torch 2.15.0 na CPU. Ustawienia i seedy identyczne z logami laptopa. Kryteria: PREREG.md, commit 27ef037 (przed pierwszym biegiem).

Wynik `[VERIFIED: logs/r89_*.json]`, val bpb po 2000 kroków, seedy 0 / 1 / 2:
  B  (sama sieć, lr 0,016):                    2,1135 / 2,1197 / 2,1167   średnia 2,1166   (laptop 2,1225; różnica −0,0058)
  P0 (priorytet od kroku 0, lr 0,004):         2,0524 / 2,0533 / 2,0513   średnia 2,0523   (laptop 2,0482; +0,0041)
  PA (priorytet od kroków 600–1000, lr 0,008): 1,9689 / 1,9685 / 1,9689   średnia 1,9688   (laptop 1,9674; +0,0014)
  P0 − PA = 0,0836 (laptop 0,0808); najgorszy PA 1,9689 wobec najlepszego P0 2,0513 — pełna separacja.
Wszystkie trzy warunki prerejestracji spełnione (różnica w [0,060; 0,100]; separacja; każde ramię ≤ 0,015 od laptopa) → POTWIERDZONE.

Koszt: t_train 300–314 s (B) i 389–413 s (P0, PA) na bieg, czyli 0,15–0,21 s/krok na 4 rdzeniach (laptop MPS ok. 0,06–0,075 s/krok); czas ścienny z ocenami 365–562 s. Szybkości wnioskowania nie mierzyłem.

Czego to NIE mówi: nic o skali 25 M parametrów (Iteracja 88 nadal bez werdyktu — na tej maszynie ok. 4,8 s/krok, niewykonalna); ta sama skala, korpus i metryka co w Iteracji 59; lr nie strojone ponownie. Wyniki bieg po biegu różnią się od laptopa o 0,001–0,0075 (inny generator liczb losowych i arytmetyka urządzenia) — różnic poniżej ok. 0,01 bpb nie wolno porównywać między maszynami.

Następne pytanie: co da się rozstrzygnąć na 4 rdzeniach CPU w biegach ≤ 15 min — IDEAS_QUEUE.md.

### 1y. Iteracja 90 — pułapka podpowiedzi przy 18 000 kroków (d = 96) (2026-12-05 09:53 UTC) — NIEROZSTRZYGNIĘTE

Kryteria: PREREG.md, commit da4c035. Wynik `[VERIFIED: logs/r90_*.json, logs/r90_*.log]`:
  seed 0: P0 1,8789, PA 1,7773 → P0 − PA = 0,1016 (progi: ≥ 0,12 potwierdzone; < 0,07 odrzucone) — między progami.
  krzywa różnicy co 3000 kroków (seed 0, punkty pośrednie jednego harmonogramu lr): 0,100 / 0,121 / 0,120 / 0,105 / 0,101 / 0,102.
  seed 1: P0 1,9012 (pełny bieg); PA przerwane po 3000 krokach (1,9734; P0 w tym punkcie 2,0370); B nie policzone.
Werdykt: NIEROZSTRZYGNIĘTE — jeden pełny seed z różnicą między progami; prerejestracja nie pozwala na werdykt z jednego seeda bliżej niż 0,03 od progu (tu 0,018 od górnego).

Co widać mimo braku werdyktu `[INFERRED, jeden seed]`: różnica przestaje rosnąć po ok. 6000 kroków i nie zamyka się do 18 000; wcześniejsze sformułowanie „różnica rośnie z długością treningu” (Iteracje 62, 65) obowiązuje więc tylko do ok. 6000 kroków przy d = 96.

Dlaczego niepełne: kontener chmurowy był czterokrotnie zamrażany w trakcie biegów (B dwa razy, P0 seed 1 raz, PA seed 1 raz); bieg trwa ok. 63 min i nie ma punktów kontrolnych. Kolejność pozostałych biegów zmieniłem po prerejestracji (B na koniec) — bez wpływu na kryteria. Odstępstwo od reguły „bieg ponad godzinę musi być wznawialny w trakcie” było zapisane w prerejestracji i okazało się błędem: przed kolejnym długim biegiem dopisać punkt kontrolny do `scripts/lm.py`.

Koszt: t_train ok. 3650 s na bieg (0,20 s/krok, 4 rdzenie); szybkości wnioskowania nie mierzyłem. Nie zastępuje Iteracji 88 (25 M parametrów), która czeka na maszynę z GPU.

### 1z. Iteracja 91 — E2: szybka pętla przed opóźnieniem czy za nim; para wobec jednego modelu (2026-12-06 01:41 UTC) — POTWIERDZONE

Kryteria: PREREG.md (Iteracja 91), commit 787dd0d; analiza `scripts/E2_analyze.py main` (dokładny test ze zmianą znaku `sign_flip_p`, zmiana z commitu 6b0efb9 na prośbę użytkownika: p Monte Carlo 0,00015 było poniżej osiągalnego minimum 1/4096). Wyniki `[VERIFIED: logs/E2/E2_*_s{0–11}.json, logs/E2/adapt_*_s{0–11}.json, logs/E2/so100_main.json, logs/E2/analysis_main.json]`; M1 Max, 12 ziaren 0–11.

**Miara 2 — nachylenie kosztu J względem opóźnienia d ∈ {4…9}** (mediana po ziarnach; średnia zadań nieruchomego i ruchomego; p jednostronne, dokładne, 12 par):
| uczeń | nachylenie | nieruchomy | ruchomy |
|---|---|---|---|
| PARA_przed | 0,00711 | 0,00502 | 0,00922 |
| PD_przed | 0,00755 | 0,00724 | 0,00778 |
| JEDEN (10 877 par.) | 0,03378 | 0,03341 | 0,03420 |
| NN | 0,03594 | 0,03563 | 0,03625 |
| PD_za | 0,03610 | 0,03625 | 0,03594 |
| PARA_za | 0,04288 | 0,04149 | 0,04405 |
| KLASYKA_przed (PD + kompensacja przed opóźnieniem; wzmocnienia wspólne dla ziaren) | 0,00782 | 0,00488 | 0,01077 |
| KLASYKA_za_predyktor (PD + kompensacja + predyktor Smitha z modelu nominalnego, d = 5) | 0,03446 | 0,03678 | 0,03214 |
PARA_przed / PARA_za = 0,166 (p = 1/4096 ≈ 0,00024); PARA_przed / JEDEN = 0,211 (p = 0,00024); PD_przed / PD_za = 0,209 (p = 0,00024); PARA_za / JEDEN = 1,269 (para nieświeża GORSZA od jednego modelu; p, że mniejsza: 0,99976). Przy 12 ziarnach 0,00024 to najmniejsze osiągalne p: wszystkie ziarna w tym samym kierunku.
Koszt J (mediana, średnia tarć i zadań) przy d = 0 / 5 / 8 / 9: PARA_przed 0,086 / 0,094 / 0,116 / 0,124; PD_przed 0,079 / 0,098 / 0,121 / 0,130; JEDEN 0,085 / 0,105 / 0,209 / 0,268; NN 0,085 / 0,105 / 0,216 / 0,278; PD_za 0,082 / 0,102 / 0,218 / 0,281; PARA_za 0,082 / 0,100 / 0,243 / 0,298 (PARA_za przy d = 2: 0,167 — para nieświeża psuje się także przy KRÓTSZYM opóźnieniu niż w treningu).
Interakcja (iii): różnica PARA_za − PARA_przed przy d = 0: −0,0044, przy d = 8: +0,1267.
Komórka „d = 8 × tarcie × 0,45” (zadanie nieruchome / ruchome): PD_przed 0,122 / 0,100; PARA_przed 0,105 / 0,095; KLASYKA_przed 0,102 / 0,134; NN 0,376 / 0,359; PD_za 0,352 / 0,341; JEDEN 0,351 / 0,340; KLASYKA_za_predyktor 0,387 / 0,364. Rusztowanie PD przy napędzie nie przegrywa z samą siecią; PD za opóźnieniem tu też nie przegrywa z NN (0,352 wobec 0,376) — przy tym opóźnieniu obie są już daleko za granicą, więc P10 tylko w połowie.
Kontrole pary (zarejestrowane, tylko w teście; mediana kosztu): w zakresie d 4–6: normalnie 0,0946, kanał przecięty 0,1714 (+81%), atrapy 0,0957 (+1%); poza zakresem d 7–9: 0,1164 / 0,1934 / 0,1170. Nachylenie przy przeciętym kanale 0,0073 ≈ normalne 0,0071: planista ustala POZIOM kosztu (dokładność), a odporność na opóźnienie daje wyłącznie pętla przy napędzie.
Analiza dodatkowa NIEZAREJESTROWANA (`scripts/E2_extra_shuffle.py`, `logs/E2/extra_atrapy_czas.json`): własne wiadomości planisty przetasowane w czasie w obrębie epizodu: w zakresie 0,0946 → 0,1298 (+37%), poza 0,1164 → 0,1528 (+31%). Wniosek [INFERRED]: wiadomość planisty to plan rozpisany w czasie dla danego celu (zależny od fazy ruchu), prawie niezależny od stanu startowego — atrapy z tym samym celem są wymienne, przetasowanie w czasie nie.
**Miara 1 — próby po zmianie do kryterium** (U4a: d 5 → 8; U4b: d 5 → 8 i tarcie × 0,45; budżet 10, sustain 3; 0 = zerowy strzał; próg U4a 0,14468, U4b 0,12684):
| uczeń | U4a (12 ziaren) | U4b (12 ziaren) | mediana razem [CI 95%] |
|---|---|---|---|
| PARA_przed | 0 × 12 | 0 × 12 | 0 [0; 0] |
| PD_przed | 0 × 12 | 0 × 11, 1 × 1 | 0 [0; 0] |
| KLASYKA_przed | 0 × 12 | 0 × 12 | 0 [0; 0] |
| KLASYKA_za_predyktor | 0 × 12 | 1 × 12 | 0,5 |
| JEDEN | 0 × 7, 1 × 5 | 1 × 12 | 1 [0,5; 1] |
| NN | 0 × 6, 1 × 6 | 1 × 12 | 1 [1; 1] |
| PARA_za | 1 × 12 | 1 × 12 | 1 [1; 1] |
| PD_za (lr dostrajania 1e-3) | 1 × 11, brak × 1 | brak × 12 | 11 (cenzurowane) |
Testy (24 pary, Monte Carlo 20 000 z poprawką +1 — przy n > 16 par najmniejsze p tej metody to 5 · 10⁻⁵): PARA_przed < JEDEN: średnio 0,71 próby, p = 5 · 10⁻⁵; PARA_przed < PARA_za: 1,0 próby, p = 5 · 10⁻⁵; PD_przed < PD_za: 6,4 próby, p = 5 · 10⁻⁵; PD_przed < NN: 0,71 próby, p = 1 · 10⁻⁴. **Różnice wynoszą najwyżej jedną próbę**, poza PD_za przy U4b: stały PD za opóźnieniem 8 kroków przy małym tarciu nie osiąga kryterium w żadnym ziarnie także po identyfikacji fizyki i dostrajaniu sieci w modelu (koszt końcowy 0,14–0,15 przy progu 0,127). Miara 1 jest zgrubna (identyfikacja z jednej próby przy dokładnej budowie modelu i znanym opóźnieniu wystarcza uczniom za opóźnieniem) — liczy się, że uczniowie z pętlą przy napędzie nie potrzebują ani jednej próby.
**C2 — SO-ARM100** (12 nowych zestawów: zadania z ziarna 20000 + s, szum z ziarna 30000 + s; wzmocnienia z pilota: PD_przed K_P 8, K_D 0,8; PD_za K_P 2, K_D 0,4): nachylenie (mediana) PD przed opóźnieniem 0,0037, serwo pozycyjne „wyślij cel” 0,0036, PD za opóźnieniem 0,0228; PD_przed < PD_za w 12/12 zestawach, p = 1/4096 (dokładny). Koszt przy d = 0 / 5 / 8 / 9: PD_przed 0,088 / 0,106 / 0,117 / 0,121; serwo 0,090 / 0,108 / 0,119 / 0,123; PD_za 0,100 / 0,112 / 0,166 / 0,236. Pętla sprzętowa serwa zachowuje się jak PD liczone przy napędzie.
Werdykt według progów (`logs/E2/analysis_main.json`): (i) TAK — PARA_przed ≤ 0,8 × PARA_za (0,166) i ≤ 0,8 × JEDEN (0,211), p = 0,00024 oba; (ii) TAK — PD_przed / PD_za = 0,209, p = 0,00024, a w C2 PD przed < PD za; (iii) TAK — 0,0044 < 0,1267 / 3; (iv) TAK — p = 5 · 10⁻⁵ oba, przy różnicy ≤ 1 próby; (a), (b), (c) — NIE. **POTWIERDZONE.**
Co to znaczy `[INFERRED]`: (1) przewaga układu „szybka pętla + wolny uczeń” nad jednym modelem tej samej wielkości to w tym układzie wyłącznie świeżość informacji przy napędzie: ta sama para przeniesiona za opóźnienie jest gorsza od jednego modelu (podział pracy sam nie pomaga, A3 = B6 zgodnie z syntezami); (2) wynik biegów 83–86 („rusztowanie PD szkodzi poza zakresem”) opisuje regulator za opóźnieniem — przy napędzie to samo PD daje 5× mniejsze nachylenie i w komórce krytycznej koszt 0,12 zamiast 0,35; (3) dostrojona klasyka przed opóźnieniem (PD + kompensacja grawitacji) dorównuje parze na celu nieruchomym, a para wygrywa na celu ruchomym — nachylenie KLASYKA_przed 0,0049 (nieruchomy) / 0,0108 (ruchomy) wobec PARA_przed 0,0050 / 0,0092; poziom kosztu klasyki wyższy (przy d = 5: 0,110 wobec 0,094).
Przewidywania (p z góry → wynik): P1 0,85 → tak; P2 0,65 → tak; P3 0,55 → nie (para nieświeża o 27% gorsza od jednego modelu); P4 0,7 → tak; P5 0,6 → nie (przewaga nad JEDEN względnie większa na celu nieruchomym: 0,15 wobec 0,27); P6 0,55 → tak (różnica ≤ 1 próby); P7 0,5 → tak dla nachylenia na celu nieruchomym, poziom klasyki wyższy; P8 0,8 → tak; P9 0,6 → tak (+81%); P10 0,6 → w połowie; P11 (MALY_przed) — nie uruchomiony (poza rdzeniem).
Ograniczenia: tylko symulacja; uczeni tylko na ramieniu 2-członowym (C2 tylko klasyka); „para” = planista + prawo impedancji bez parametrów; szybka część liczy z częstotliwością sterowania; miara 1 jest zgrubna (identyfikacja z jednej próby przy dokładnej budowie modelu i znanym opóźnieniu); przeprowadzka biegu na launchd w trakcie (41 z 72 treningów policzonych przed przerwą, reszta po wznowieniu — biegi wznawialne, żaden wynik nie był liczony dwa razy).

### 1za. Iteracja 92 — E1: wiedza o ciele bez zadania a powrót po nieprzewidzianej usterce na nowym zadaniu (2026-12-06 03:35 UTC) — POTWIERDZONE

Kryteria: PREREG.md (Iteracja 92), commit 7aa0405; analiza `scripts/E1_analyze.py main`. Wyniki `[VERIFIED: logs/E1/{L0,L2,L3,L4,L2pom,L2init}_{U1,U2,U6}_s{0–11}.json, logs/E1/analysis_main.json]`; M1 Max, 12 ziaren, ramię 2-członowe (C1), zadanie po usterce: śledzenie celu ruchomego (nieobecne w gaworzeniu).
Progi (wyrocznia + 0,25 × wyrocznia na zdrowym ciele 0,07669): U1 0,12627; U2 0,63391; U6 0,1036.

**Miara główna — próby po usterce do kryterium** (budżet 20, sustain 3; 0 = zerowy strzał; „—” = nie osiągnął):
| uczeń | U1 osłabiony napęd stawu 1 | U2 zablokowany staw 2 | U6 martwa strefa 0,15 N·m | osiągnęło |
|---|---|---|---|---|
| L2 model z gaworzenia (50 epizodów bez zadania) | 12/12, mediana 4 [CI 2; 6] | 5/12 | 12/12, mediana 0 | 29/36 |
| L3 jak L2 + cele prób po niezgodzie zespołu | 6/12 | 4/12 | 12/12, mediana 0 | 22/36 |
| L2init model tylko do wstępnego treningu polityki | 3/12 | 1/12 | 1/12 | 5/36 |
| L4 klasyka: identyfikacja LS + PD, kompensacja, predyktor | 0/12 | 2/12 | 0/12 | 2/36 |
| L0 od zera (ten sam łączny koszt obliczeń co L2) | 0/12 | 1/12 | 0/12 | 1/36 |
| L2pom model z gaworzenia o pomieszanych wejściach | 0/12 | 0/12 | 0/12 | 0/36 |
Testy (Monte Carlo 20 000 z poprawką +1, powyżej 16 par; dokładny do 16): L2 < L0: średnio 13,8 próby, p = 5 · 10⁻⁵ (36 par); L2 < L4 na U2 + U6: 12,0 próby, p = 1,5 · 10⁻⁴ (24 pary); L2 < L4 na U1: 16,0 próby, p = 1/4096 (dokładny); L2 < L2init: 12,1 próby, p = 5 · 10⁻⁵; L2 < L2pom: 13,9 próby, p = 5 · 10⁻⁵; L3 < L2: −2,8 próby (L3 GORSZY), p = 0,94; L2pom ≈ L0: −0,14 próby.
**Miary bez progu** (mediana kosztu J po 0 / 1 / 4 / 16 próbach): L2 — U1 0,141 / 0,129 / 0,124 / 0,124; U2 0,629 / 0,640 / 0,688 / 0,647; U6 0,097 / 0,095 / 0,096 / 0,096. L4 — U1 0,148 / 0,134 / 0,132 / 0,131; U2 0,633 / 0,706 / 0,654 / 0,643; U6 0,117 / 0,113 / 0,113 / 0,113. L0 — U1 1,69 / 2,08 / 0,84 / 0,23; U2 1,68 / 1,40 / 0,71 / 0,71; U6 1,65 / 5,15 / 1,71 / 0,71. L2init — U1 0,141 / 0,161 / 0,239 / 0,211. L2pom — zerowy strzał 3,9–7,1. Pole pod krzywą kosztu: L2 < L0 o 1,20 (p = 5 · 10⁻⁵); L2 < L4 o 0,049 (wszystkie usterki, p = 5,5 · 10⁻⁴) i o 0,070 (U2 + U6, p = 0,0028); L2 < L2init o 0,118 (p = 5 · 10⁻⁵).
Werdykt według progów: (i) TAK (13,8 ≥ 1 próba, p = 5 · 10⁻⁵); (ii) TAK (p = 1,5 · 10⁻⁴); (a) NIE; (b) NIE. **POTWIERDZONE.**
Przewidywania (p z góry → wynik): P1 0,55 → NIE (klasyka przegrywa także na U1 — wzór identyfikacji ma wspólne parametry stawów i nie ma osobnego wzmocnienia napędu, więc U1 też jest dla niej „złą budową”); P2 0,35 → NIE (wybór prób po niezgodzie zespołu szkodzi: 22/36 wobec 29/36); P4 0,5 → TAK (L4 cenzurowany na U2 10/12, na U6 12/12); P0 0,5 → TAK (mediana 4 wobec 21 na U1); Pk 0,7 → TAK; P-B7 0,6 → TAK (L2 < L2init, p = 5 · 10⁻⁵); ryzyko „L2 przegrywa z L4 wszędzie” 0,25 → NIE.
Co to znaczy `[INFERRED]`: (1) przewaga modelu ciała z gaworzenia bierze się głównie stąd, że pozwala zaplanować NOWE zadanie bez żadnej próby (zerowy strzał 0,14 wobec 1,69 od zera i 4–7 przy modelu z pomieszanych danych); po usterce douczanie poprawia już niewiele (U1: 0,141 → 0,124); (2) wiedza o ciele pomaga, gdy siedzi w modelu używanym przy decyzji — ten sam model użyty tylko do wstępnego treningu polityki (L2init) traci ją przy pierwszym douczeniu w modelu z kilku prób po usterce (U1: 0,141 → 0,239 po 4 próbach) — zgodnie z tezą B7 syntezy B; (3) wybór prób według niezgody zespołu modeli (L3) nie pomógł — cele „najbardziej sporne” bywają trudne i mało pouczające dla zadania; (4) klasyka z identyfikacją najmniejszymi kwadratami jest blisko pod względem kosztu (pole pod krzywą o 0,05 wyżej), ale nie przekracza progu na żadnej usterce, bo jej wzór nie ma budowy żadnej z trzech usterek — ramienia L4+ (klasyka z poprawną budową) nie liczyłem, więc nie wiadomo, ile z przewagi L2 to „uczenie”, a ile „zła budowa klasyki” (teza T-3).
Ograniczenia: tylko C1 (SO-ARM100 nie w tym biegu); chwila usterki znana; progi blisko asymptoty L2 i L4 (U1: L2 kończy przy 0,124, L4 przy 0,131, próg 0,126) — liczba prób wyolbrzymia różnice w koszcie, dlatego podane pole pod krzywą; U2 (zablokowany staw) trudna dla wszystkich; małe budżety obliczeń na aktualizację (800 kroków modelu, 150 kroków polityki).

### 1zb. Iteracja 94 — E5: para z rzadkim planistą przy równym budżecie obliczeń na sekundę (2026-12-06 10:00 UTC) — według progów POTWIERDZONE; WERDYKT ZAWIESZONY (2026-12-06 11:31 UTC, decyzja użytkownika) do dokładki 96c z równym dostępem do celu — zob. 1zc; ODWIESZONY (2026-12-06 16:49 UTC): dokładka 96c POTWIERDZONE przy równym dostępie do celu (1zh)

Kryteria: PREREG.md (Iteracja 94), commit 93db154; analiza `scripts/E5_analyze.py main` (p dokładne, `sign_flip_p`, 12 par). Wyniki `[VERIFIED: logs/E5/E5_*_s{0–11}.json, logs/E5/adapt_*_U4a_s{0–11}.json, logs/E5/analysis_main.json]`; punkty M = 1 z E2 (te same ziarna, `logs/E2/`). Ramię 2-członowe, planista co M = 10 kroków (100 ms), wiadomość trzymana.

| uczeń | koszt w zakresie (d 4–6) | nachylenie (d 4–9) | próby U4a (0 / 1) |
|---|---|---|---|
| PARA_przed_M10 (planista co 10 kroków, prawo przy napędzie) | 0,0957 | 0,0073 | 12 / 0 |
| FLAGA_przed_M10 (+ błąd nadążania wraca do planisty) | 0,0956 | 0,0074 | 12 / 0 |
| PARA_za_M10 (prawo za opóźnieniem) | 0,1116 | 0,0353 | 11 / 1 |
| JEDEN_M10 (jeden model co 10 kroków, ten sam budżet obliczeń/s) | 0,1445 | 0,0439 | 4 / 8 |
| PARA_przed (E2, M = 1) | 0,0946 | 0,0071 | 12 / 0 |
| PARA_za (E2, M = 1) | 0,1020 | 0,0429 | 0 / 12 |
| JEDEN (E2, M = 1) | 0,1061 | 0,0338 | 7 / 5 |
| NN (E2, M = 1) | 0,1071 | 0,0359 | — |
Spowolnienie planisty 10×: przy napędzie +1,1% kosztu (PARA_przed / PARA_przed_M10 = 0,989, p = 0,0007 — mierzalne, ale małe); za opóźnieniem +9,5%; jeden model +36% (JEDEN / JEDEN_M10 = 0,734, p = 0,00024). Przy tym samym budżecie obliczeń na sekundę: PARA_przed_M10 / JEDEN_M10 — koszt 0,662, nachylenie 0,166, oba p = 1/4096 (12/12 ziaren); próby po U4a: 0,67 próby mniej, p = 0,0039 (dokładny). Flaga (sygnał zwrotny 2 liczb): koszt 1,000 × PARA_przed_M10, p = 0,49 — bez efektu. Kontrole pary (w zakresie): kanał przecięty 0,0957 → 0,1714 (+79%), atrapy 0,0966 (+1%).
Werdykt według progów: (i) TAK (0,0957 ≤ 1,15 × 0,0946); (ii) TAK (0,662 i 0,166, p = 0,00024 oba); (iii) TAK (1,095 > 1,011); (a), (b) NIE. **POTWIERDZONE.**
Przewidywania (p z góry → wynik): P1 0,55 → TAK (+1,1%); P2 0,8 → TAK (+36%); P3 0,35 → NIE (flaga bez efektu); P4 0,7 → TAK (+9,5% wobec +1,1%).
Co to znaczy `[INFERRED]`: (1) gdy szybka pętla liczy przy napędzie, planista może wysyłać plan 10× rzadziej prawie bez straty — wiadomość niesie plan rozpisany w czasie (zob. atrapy w E2 i E5), a dokładność „w chwili” daje pętla przy napędzie; (2) przy tym samym budżecie obliczeń na sekundę para wygrywa z jednym modelem o 34% kosztu i 6× mniejszym wzrostem kosztu z opóźnieniem — to warunek, w którym „dwa systemy” mają przewagę (T-7): wolne myślenie + świeży odruch; (3) sygnał zwrotny od odruchu do planisty nic nie dodał w tym zadaniu (jedno ciało, znana struktura zadania).
Ograniczenia: jedno ciało; M = 10 kroków (100 ms) to nadal szybki planista jak na VLA; „para” = planista + prawo impedancji bez parametrów; flaga to tylko 2 liczby; zmiana tylko opóźnienia i tarcia.

### 1zc. Korekty wniosków E1, E2, E5 po przeglądzie (2026-12-06 10:34 UTC) — zawężenie twierdzeń, werdykty bez zmian

Przegląd zewnętrzny (wklejony przez użytkownika) podważył trzy wnioski i dwie interpretacje; sprawdziłem liczby na plikach `logs/E1/`, `logs/E2/`, `logs/E5/`, `logs/E4/analysis_pilot.json`. Werdykty według progów z prerejestracji zostają, ale zdania „co to znaczy” zawężam:
- **E1 (1za).** (a) Trzy usterki dzieliły te same 12 ziaren (to samo gaworzenie i inicjalizacja), więc 36 par nie jest niezależnych. Test zgrupowany po ziarnie (średnia z usterek na ziarno, `sign_flip_p`, dokładny): L2 < L0 o 13,8 próby, L2 < L4 na U2 + U6 o 12,0, na wszystkich o 13,3, L2 < L2init o 12,1 — w każdym przypadku 12/12 ziaren, p = 1/4096 `[VERIFIED]`. Wniosek o liczbie prób się utrzymuje (to samo dla E2 (iv): dwie zmiany opóźnienia dzielą ziarna; po ziarnach PARA_przed < JEDEN o 0,71 próby i < PARA_za o 1,0 — 12/12, p = 1/4096 `[VERIFIED: logs/E2/adapt_*_s{0–11}.json]`). (b) **E1 NIE pokazuje szybszego uczenia się po usterce.** Liczba prób do progu miesza lepszy start z tempem późniejszej nauki: przez 20 prób L2 poprawia koszt o 0,016 (U1), o −0,018 (U2) i 0,001 (U6) — tyle samo co klasyka (0,016 / −0,010 / 0,003); L0 poprawia się dużo (0,93–1,46), bo startuje z 1,65–1,69. Obronne zdanie: model ciała z gaworzenia daje lepszy START na nowym zadaniu po usterce (planowanie w modelu bez prób). (c) Klasyka L4 nie miała osobnego wzmocnienia napędu dla stawu ani martwej strefy w swoim wzorze — „29 wobec 2” dotyczy tej konkretnej klasyki; porównania z klasyką o poprawnej budowie (L4+) brak (dokładka, Iteracja 96). (d) **Klasyka E1 celowała w cel sprzed 50 ms** (znalezione 2026-12-06 ok. 11:00 UTC przy projektowaniu dokładki): polecenie działa po d = 5 krokach, a `E2.Classic` liczy PD względem bieżącego celu. Diagnostyka bez prób, przy dokładnie znanej usterce, najlepsze na siatce 3 × 3 wokół wzmocnień nominalnych: bez przesunięcia celu — zdrowe 0,1088, U1 0,137, U6 0,1137; z celem przesuniętym na chwilę przyłożenia (q* + dq*·d·dt) — 0,0763, 0,106, 0,0814 (wyrocznia zdrowa 0,0767; progi U1 0,126, U6 0,104; L2 na końcu ok. 0,124 i 0,096) `[VERIFIED: skrypt diagnostyczny, wynik w opisie planu E1 → dokladka_96]`. Sama poprawna budowa usterek bez przesunięcia celu nie pomaga na U1/U6 (pilot, archiwum `logs/E1/pilot_L4p_bez_przesuniecia/`: 0,136 / 0,113), pomaga na U2 (kryterium od razu). Porównanie L2 z klasyką zawieszone do wyniku Iteracji 96a (12 ziaren) — do tego czasu ani „model ciała bije klasykę”, ani odwrotnie (decyzja użytkownika 2026-12-06 11:30 UTC). **Rozstrzygnięte (2026-12-06 13:27 UTC, Iteracja 96a, findings 1ze): ODRZUCONE — poprawiona klasyka (L4p) osiąga kryterium od razu w 36/36, L2 w 29/36; przewagi modelu ciała nad dobrą klasyką nie ma.** Ta sama klasa (`E2.Classic`) była klasyką w E2 i E4 — sprawdzane.
- **E2 (1z).** Najmocniejszy wynik serii, ale „para” to planista + RĘCZNIE ZAPISANE prawo impedancji bez parametrów, a dostrojona klasyka przy napędzie ma nachylenie 0,0078 — prawie jak para (0,0071). Obronne zdanie: świeży odczyt przy napędzie pozwala szybko skorygować ruch mimo spóźnionego polecenia (to samo prawo za opóźnieniem: 0,0429). Twierdzenie o szczególnej przewadze DWÓCH UCZĄCYCH SIĘ modeli wykracza poza ten eksperyment. C2 (SO-ARM100) to tylko klasyka w MuJoCo. **Analiza dodatkowa, niezarejestrowana (2026-12-06 ok. 11:05 UTC, `scripts/E2_extra_cel.py` → `logs/E2/extra_klasyka_cel.json`):** klasyka w E2 też celowała w cel sprzed opóźnienia. Z celem przesuniętym o opóźnienie nominalne, przy tych samych wzmocnieniach (nachylenie d 4–9 / J w zakresie d 4–6): klasyka przy napędzie, cel ruchomy 0,01077 / 0,1133 → 0,00943 / 0,0836, cel nieruchomy bez zmian 0,00488 / 0,1075; para przy napędzie (mediana 12 ziaren) — ruchomy 0,00922 / 0,0807, nieruchomy 0,00502 / 0,1086 `[VERIFIED]`. Klasyka przy napędzie a uczona para: praktycznie remis (różnica poziomu na celu ruchomym ok. 3,5%; jedna klasyka wobec mediany 12 ziaren pary; wynik niezarejestrowany); zdanie z raportu E2 „para wygrywa poziomem kosztu i na celu ruchomym” wynikało z wady klasyki. Klasyka za opóźnieniem z predyktorem: ruchomy 0,0321 / 0,1292 → 0,0347 / 0,1020 — dalej źle znosi opóźnienie.
- **E5 (1zb).** Zmierzono jeden wolniejszy rytm (plan co 100 ms zamiast co 10 ms: +1,1% kosztu) — pytanie „jak rzadko może działać planista” pozostaje otwarte (dokładka M = 25, 100 w Iteracji 96). „Ten sam budżet obliczeń” znaczy tu: ta sama liczba wywołań sieci o tej samej wielkości na sekundę; prawo impedancji przy napędzie liczy co 10 ms kilka mnożeń (nie wliczone), a pojedynczy model przez 100 ms trzyma stały moment, podczas gdy para trzyma plan i koryguje moment co 10 ms — porównanie mierzy wartość tych lokalnych korekt przy rzadkim uruchamianiu sieci, nie „ten sam czas procesora” ani energię. **Dodatkowe zastrzeżenie (znalezione przy projektowaniu dokładki, 2026-12-06 przed 10:56 UTC):** w `scripts/E5.py` (`run5`) prawo impedancji przy napędzie dostaje w każdym kroku aktualny cel z zadania (q*, dq*, opóźniony jak polecenie) — trzymana jest tylko wiadomość sieci. Jeden model takiego strumienia nie ma. Rzadki planista nie musiał więc sam wyznaczać trajektorii; dla modelu VLA, który sam jest źródłem celu, wynik +1,1% jest zbyt optymistyczny. Dokładka w Iteracji 96 rozdziela to wariantem `_ct` (cel tylko z chwili planowania).
- **E3 (w toku).** Kontrola R_pop_pom niszczy nie tylko „sens przestrzenny”, ale i ciągłość (w obrębie pola kod stały, na granicy skok). Wygrana R_pop nad nią pokazałaby tylko, że płynny kod pomaga; aby przypisać korzyść komórkom miejsca, potrzebny inny równie płynny kod o tej samej liczbie wejść (dokładka R_rff w Iteracji 96).
- **E4 (w toku).** R² sondy to odczytywalność, nie użycie: siła silnika zostawia ślad w przebiegu ruchu, więc sonda może go wykryć, choć sterownik go nie wykorzystuje. W pilocie koszt przed usterką był silniej związany z kosztem po usterce niż R² (|ρ| 0,548 wobec 0,238). Mocne „tylko” z tezy T-4 w pilocie się nie broni (R² 0,123 przy stałym ciele wobec 0,136 przy dawce).
Podsumowanie po korekcie: w symulowanym ramieniu wcześniejsza eksploracja dała lepszy start na nowym zadaniu po usterce, a szybki lokalny regulator ograniczył wpływ opóźnienia i pozwolił wysyłać plan co 100 ms z małą stratą. Szybsze uczenie się po awarii, szczególna rola zapisu „komórek miejsca”, używanie przez sieć wiedzy o sile silnika i graniczna częstotliwość planisty są osobnymi, otwartymi pytaniami.

### 1zd. Iteracja 93 — E3: zapis położenia × zmiana geometrii i napędu (2026-12-06 13:25 UTC) — NIEROZSTRZYGNIĘTE

Kryteria: PREREG.md (Iteracja 93), commit 61aa776; analiza `scripts/E3_analyze.py main` (testy jak zarejestrowane; obok testy po ziarnach z `scripts/E3b_analyze.py main` jako analiza dodatkowa — warunki dzielą ziarna). Wyniki `[VERIFIED: logs/E3/adapt_{R_abs,R_rel,R_skrot,R_pop,R_pop_pom,R_dwu,KLASYKA}_{A0,G1,G2,D1,C}_s{0–11}.json, logs/E3/analysis_main.json, logs/E3/analysis_dok96_main.json]`; M1 Max, 12 ziaren, ramię 2-członowe, sięganie do celu w XY, budżet 10, sustain 3.

**Mediana prób do kryterium (osiągnęło / 12) i pole pod krzywą kosztu (próby 0–10):**
| zapis | A0 bez zmiany | G1 nowy rejon | G2 baza +6 cm | D1 napęd stawu 1 × 0,5 | C = G1 + D1 |
|---|---|---|---|---|---|
| R_abs (XY świata) | 2 (11) / 0,0155 | — (1) / 0,0357 | 3 (12) / 0,0179 | — (4) / 0,0231 | — (0) / 0,0509 |
| R_rel (wektor do celu) | 0 (11) / 0,0146 | — (4) / 0,0396 | 0 (11) / 0,0147 | 6 (9) / 0,0215 | — (0) / 0,0566 |
| R_skrot (R_rel + XY) | 0 (12) / 0,0140 | — (4) / 0,0338 | 0,5 (12) / 0,0147 | 4 (12) / 0,0205 | — (1) / 0,0525 |
| R_pop (36 komórek miejsca) | 0 (12) / 0,0143 | 7 (8) / **0,0257** | 3 (11) / 0,0186 | 6,5 (9) / 0,0218 | — (2) / **0,0342** |
| R_pop_pom (kod bez ciągłości) | — (0) / 0,0694 | — (0) / 0,159 | — (0) / 0,108 | — (0) / 0,0731 | — (0) / 0,166 |
| R_dwu (zadanie → 2 liczby → mapa ciała) | 0 (12) / 0,0141 | 7,5 (7) / 0,0336 | 0 (12) / 0,0142 | 4 (11) / 0,0207 | — (0) / 0,0522 |
| KLASYKA (IK + PD + predyktor, zna bazę) | 0 (12) / 0,0145 | **0 (12)** / 0,0194 | **0 (12)** / 0,0145 | — (0) / 0,0235 | — (0) / 0,0333 |
Zerowy strzał na G1 (mediana J): R_pop 0,0262, R_abs 0,0421, R_skrot 0,0624, R_rel 0,0690, R_dwu 0,0706, KLASYKA 0,0194 (wyrocznia 0,0192).
Testy zarejestrowane (pary po ziarnie i warunku): R_rel < R_abs na G1 + G2: 1,75 próby, p = 0,0077 (24 pary; po ziarnach p = 0,019), ale pole pod krzywą odwrotnie (−0,012, p = 0,90 — R_rel lepszy na G2, gorszy na G1); R_dwu < R_abs na G1 + G2: 2,96 próby, p = 5 · 10⁻⁵ (po ziarnach 12/12, p = 1/4096); R_dwu < R_rel na D1: 1,58 próby, p = 0,062 (pole: p = 0,012); R_pop < R_abs na G1: 3,5 próby, p = 0,0039 (pole p = 0,0005); R_skrot < R_abs na G2: 2,75, p = 0,001; R_dwu wobec klasyki (G1 + G2 + D1 + C): klasyka lepsza o 0,52 próby.
Werdykt według progów: (i) NIE (R_dwu < R_rel na D1: p = 0,062 > 0,05); (ii) NIE (na C wszyscy uczeni bez kryterium; R_dwu 11 > 4 + 1); (a) NIE (żaden zapis jednopiętrowy nie ma mediany ≤ R_dwu na wszystkich czterech zmianach); (b) NIE (R_pop_pom ma pole 6× większe niż R_pop). **NIEROZSTRZYGNIĘTE.**
Przewidywania (p z góry → wynik): P1 0,7 → CZĘŚCIOWO (na G2 R_rel = R_dwu = 0 < R_abs 3; na G1 R_rel nie lepszy od R_abs); P2 0,4 → kierunek TAK, istotność NIE (p = 0,062); P3 0,5 → NIE (R_skrot na G2 jak R_rel, nie jak R_abs); P4 0,6 → NIE (R_pop wyraźnie lepszy od R_abs na G1); P5 0,6 → TAK (klasyka od razu na G1 i G2); P6 0,7 → NIE (R_abs na A0 potrzebuje 2 prób, reszta 0; R_pop_pom wszędzie bez kryterium).
Co to znaczy `[INFERRED]`: (1) zmiana GEOMETRII to domena klasyki, która zna kinematykę i położenie bazy (przewaga zapisana z góry): od razu 12/12 na G1 i G2. (2) Z uczonych zapisów zapis względny (R_rel, R_skrot, R_dwu) jest niezmienniczy względem przesunięcia bazy (G2: 0 prób), a populacja komórek miejsca najlepiej przenosi się na NOWY REJON (G1: zerowy strzał 0,026 wobec 0,042–0,071 innych; pole 0,0257 wobec ≥ 0,0336). Czy decyduje lokalność komórek, czy sama płynność kodu — rozstrzyga dokładka 96b (kod Fouriera R_rff; pilot: remis z R_pop). (3) Zmiana NAPĘDU (D1, C) jest trudna dla wszystkich; klasyka bez osobnego wzmocnienia stawu w modelu zawodzi (0/12) — ta sama wada budowy co L4 w E1; zapis dwupiętrowy jest najlepszy na D1 pod względem pola (0,0207), ale nie istotnie pod względem prób. (4) Kontrola R_pop_pom (kod bez ciągłości) psuje uczenie nawet bez zmiany (A0: pole 0,069 wobec 0,014) — pokazuje tylko, że ciągłość kodu jest potrzebna.
Ograniczenia: jedno ciało; cele nieruchome (klasyka nie ma tu problemu opóźnienia celu z E1/E2); próby po zmianie przez model z identyfikacji o dokładnej budowie poza D1/C; klasyka zna położenie bazy z pomiaru; R_dwu w obecnej postaci (bez nasycenia) zmieniona po pilocie.

### 1ze. Iteracja 96a — dokładka E1: model ciała z gaworzenia wobec klasyki z celem z chwili przyłożenia (L4v) i z poprawną budową usterek (L4p) (2026-12-06 13:27 UTC) — ODRZUCONE

Kryteria: PREREG.md (Iteracja 96a), commit 946016c; analiza `scripts/E1b_analyze.py main`. Wyniki `[VERIFIED: logs/E1/{L4v,L4p}_{U1,U2,U6}_s{0–11}.json, logs/E1/analysis_dok96_main.json]`; porównanie z L2, L4, L0 z Iteracji 92 (te same ziarna, zadania i progi).
| uczeń | U1 słabszy napęd | U2 zablokowany staw | U6 martwa strefa | razem |
|---|---|---|---|---|
| L4p: klasyka, cel z chwili przyłożenia + budowa usterek | 12/12, 0 prób; koniec 0,106 | 12/12, 0 prób; 0,616 | 12/12, 0 prób; 0,081 | **36/36** |
| L4v: klasyka, tylko cel z chwili przyłożenia | 12/12, 0; 0,111 | 6/12, mediana 18,5; 0,643 | 12/12, 0; 0,083 | 30/36 |
| L2: model ciała z gaworzenia (Iteracja 92) | 12/12, 4; 0,124 | 5/12; 0,647 | 12/12, 0; 0,096 | 29/36 |
| L4: klasyka z Iteracji 92 | 0/12; 0,131 | 2/12; 0,643 | 0/12; 0,113 | 2/36 |
Test po ziarnie (średnia z trzech usterek, 12 par, dokładny): L2 < L4p — różnica prób −7,08 (L4p lepsza we wszystkich 12 ziarnach), pole pod krzywą −0,029 (L4p niższe); L4v < L4: 15,7 próby, p = 1/4096; L4p < L4v: 4,7 próby, p = 1/4096, pole p = 1/4096; L2 a L4v: L4v lepsza w próbach (−2,4), L2 niższe pole (0,041, p = 0,084 — z U2, gdzie pełna identyfikacja ze złą budową rozstraja L4v).
Werdykt według progów: różnica prób L4p − L2 ≤ 0 i mediana różnicy pola nie na korzyść L2 → **ODRZUCONE**: przewaga modelu ciała nad klasyką z Iteracji 92 wynikała z wad klasyki (cel sprzed 50 ms — rozstrzyga U1 i U6; brak budowy usterki — rozstrzyga U2).
Przewidywania (po pilocie, słabe jako test): D1 0,9 → TAK; D2 0,9 → TAK; D3 0,9 → TAK; D4 0,5 → TAK (L4v bez kryterium na U2 w 6/12).
Co to znaczy `[INFERRED]`: w tym symulowanym ramieniu, przy znanej rodzinie usterek, poprawnie zbudowana klasyka (identyfikacja z jednej próby + odwrócenie modelu napędu + cel z chwili przyłożenia) wraca do formy od razu i kończy z niższym kosztem niż model ciała z 50 epizodów gaworzenia. Z E1 zostaje: model ciała daje dużo lepszy START niż nauka od zera (L0) i działa bez wiedzy o rodzinie usterek; przewagi nad klasyką o poprawnej budowie nie ma. Pytanie otwarte: usterka spoza rodziny znanej klasyce (np. odwrócony napęd, nieliniowe tarcie) — tam klasyka nie ma gotowej budowy.
Ograniczenia: jedno ciało; usterki z rodziny, którą zna budowa L4p (to był cel dokładki); klasyka zna chwilę usterki i opóźnienie; cel ruchomy o znanej prędkości.

### 1zf. Iteracja 95 — E4: kanał ciała (historia komend i odczytów), dawka zmienności w treningu i termometr wewnętrzny (2026-12-06 13:54 UTC) — ODRZUCONE

Kryteria: PREREG.md (Iteracja 95), commit c934e5e; analiza `scripts/E4_analyze.py main`. Wyniki `[VERIFIED: logs/E4/E4_{H_stale,H_wzm,H_opozn,H_szeroko,BEZ_wzm,POM_wzm,OBCA_wzm}_s{0–11}.json, logs/E4/analysis_main.json]`; M1 Max, 12 ziaren, ramię 2-członowe, cel nieruchomy i ruchomy, zerowy strzał po usterce (polityka zamrożona).
**Koszt zerowego strzału po usterce (mediana J; wyrocznia w nawiasie) i R² sondy (wzmocnienie / opóźnienie):**
| polityka | U1 napęd × 0,5 (0,127) | U4 opóźnienie 8 (0,105) | U2 zablokowany staw (0,688) | U3 ładunek (0,104) | R² wzm. | R² opóźn. |
|---|---|---|---|---|---|---|
| H_stale (stałe ciało) | 0,1424 | 0,1782 | 0,708 | 0,1171 | 0,158 | 0,420 |
| H_wzm (dawka wzmocnień) | **0,1378** | 0,1626 | **0,695** | **0,1148** | 0,088 | 0,382 |
| H_opozn (dawka opóźnień) | 0,1543 | **0,1202** | 0,707 | 0,1292 | 0,153 | 0,230 |
| H_szeroko (wszystko) | 0,1453 | 0,1517 | 0,704 | 0,1206 | 0,121 | 0,381 |
| BEZ_wzm (bez historii odczytów) | 0,1412 | 0,1706 | 0,700 | 0,1186 | 0,050 | 0,415 |
| POM_wzm (historia przetasowana w czasie) | 0,1392 | 0,1625 | 0,696 | 0,1162 | 0,078 | 0,296 |
| OBCA_wzm („kolor celu” zamiast zmiany ciała) | 0,1426 | 0,1801 | 0,707 | 0,1176 | 0,131 | 0,431 |
U5 (odwrócony napęd) katastrofalny dla wszystkich (J ≈ 5,6–5,7 wobec 0,090). Próg z POM_wzm (95. percentyl R² wzmocnienia): 0,106.
Testy (pary po ziarnie, dokładne): H_wzm < H_stale na U1 o 0,0043 (−3,0%, p = 1/4096), < BEZ_wzm o 0,0029 (−2,1%, p = 0,013), < OBCA_wzm p = 1/4096, ale H_wzm ≈ POM_wzm (0,0009, p = 0,10); H_opozn < H_stale na U4 o 0,058 (−33%, p = 1/4096), < BEZ_wzm o 0,044 (p = 1/4096); poza rodziną H_wzm < H_stale na U2 (−1,7%, p = 0,0007) i U3 (−2,6%, p = 0,0005). Spearman (n = 48): R² wzmocnienia ↔ koszt po usterce ρ = −0,058; czułość ↔ koszt po ρ = 0,31; koszt przed ↔ koszt po ρ = −0,305.
Werdykt według progów: (i) NIE (R² H_stale 0,158 POWYŻEJ progu 0,106, H_wzm 0,088 PONIŻEJ — odwrotnie niż teza o skrócie); (ii) TAK (U1: H_wzm lepszy od H_stale i BEZ_wzm; U4: H_opozn lepszy od obu); (iii) NIE (|ρ| = 0,058 < 0,3); (b) TAK (|ρ| < 0,3) i (c) TAK (H_wzm − BEZ_wzm na U1 = 2,1% < 5%) → **ODRZUCONE**.
Przewidywania (p z góry → wynik): P1 0,55 → NIE (H_stale czyta wzmocnienie: R² 0,158, czułość 1,65); P2 0,75 → NIE (R² H_wzm 0,088, poniżej progu z POM); P3 0,35 → TAK (poza rodziną przewaga mniejsza, ale > 0: U2 −1,7%, U3 −2,6% wobec U1 −3,0%; U5 bez przewagi); P4 0,45 → NIE; P5 0,65 → TAK (OBCA_wzm jak H_stale); P6 0,4 → CZĘŚCIOWO (H_stale czyta opóźnienie, R² 0,42, ale skrótu dla wzmocnienia też nie ma).
Co to znaczy `[INFERRED]`: (1) dawka zmienności w treningu pomaga po usterce z tej samej rodziny — dużo przy opóźnieniu (−33%), mało przy napędzie (−3%); (2) zysk nie bierze się z czytania ciała z porządku czasowego historii: polityka z historią przetasowaną w czasie (POM_wzm) jest równie dobra jak H_wzm — działa odporność wyuczona na zmienności, nie „termometr”; (3) liniowa sonda nie jest termometrem: jej R² nie przewiduje kosztu po usterce (ρ = −0,06), a koszt przed usterką przewiduje go ujemnie (ρ = −0,31: lepsze przed ↔ gorsze po — echo zagadki r = −0,85 z Iteracji 85, tu słabsze); (4) R² mierzy, czy informację da się odczytać, nie czy sieć jej używa (zastrzeżenie z przeglądu) — tu nawet odczytywalność idzie w odwrotną stronę niż teza. Próba z dostrajaniem w modelu z identyfikacji po 1 próbie POGARSZA U2 (0,70 → 1,18–1,25): model identyfikacji nie ma budowy zablokowanego stawu.
Ograniczenia: jedno ciało; sonda liniowa na ostatniej warstwie; POM tasuje kolejność, nie wartości; klasyka E4 (E2.Classic) celowała w cel sprzed opóźnienia (wada z 1zc) — nie wchodzi do werdyktu.

### 1zg. Iteracja 96b — dokładka E3: lokalność komórek miejsca czy sama płynność kodu (2026-12-06 14:21 UTC) — NIEROZSTRZYGNIĘTE

Kryteria: PREREG.md (Iteracja 96b), commit 9ce81b7; analiza `scripts/E3b_analyze.py main`. Wyniki `[VERIFIED: logs/E3/E3_R_rff_s{0–11}.json, logs/E3/adapt_R_rff_{A0,G1,G2,D1,C}_s{0–11}.json, logs/E3/analysis_dok96_main.json]`; ziarna 0–11, warunki i progi jak w Iteracji 93.
| | A0 | G1 nowy rejon | G2 baza | D1 napęd | C |
|---|---|---|---|---|---|
| pole: R_pop / R_rff / R_abs | 0,0143 / 0,0149 / 0,0155 | **0,0258 / 0,0289** / 0,0357 | 0,0186 / 0,0176 / 0,0179 | 0,0218 / 0,0210 / 0,0231 | 0,0342 / 0,0390 / 0,0509 |
| zerowy strzał J0: R_pop / R_rff / R_abs | 0,0140 / 0,0145 / 0,0149 | **0,0262 / 0,0420** / 0,0421 | 0,0280 / 0,0226 / 0,0282 | 0,0264 / 0,0252 / 0,0275 | 0,0436 / 0,0689 / 0,0661 |
Testy (12 par, dokładne): R_pop < R_rff na G1 — pole stosunek 0,892, p = 0,099; J0 p = 0,011; na C — pole 0,877, p = 0,079; J0 p = 0,010; na G2 i D1 R_rff nieznacznie lepszy (1,06 / 1,04). R_rff < R_pop_pom wszędzie (stosunek pola 0,16–0,29, p = 1/4096). R_rff a R_abs na G1: pole 0,81, p = 0,29; J0 bez różnicy (0,0420 / 0,0421).
Werdykt według progów: stosunek 0,892 ≤ 0,95, ale p = 0,099 ≥ 0,05; R_rff nie ≤ R_pop → **NIEROZSTRZYGNIĘTE**.
Przewidywania (p z góry → wynik): D1 0,55 → kierunek TAK, istotność NIE; D2 0,6 → TAK (A0: 3,7%); D3 0,65 → TAK.
Co to znaczy `[INFERRED]`: (1) płynność kodu jest konieczna (kod bez ciągłości psuje wszystko), ale nie wystarcza do PRZENIESIENIA na nowy rejon bez prób: płynny kod globalny w nowym rejonie startuje jak XY (0,042), komórki miejsca — 0,026 (p = 0,011, miara drugorzędna). Zgodne z mechanizmem „komórki nowego rejonu są w treningu nieaktywne, więc nie wnoszą wyuczonych błędów”. (2) Po douczeniu na próbach różnica maleje (pole −11%, p = 0,10) — lokalność daje głównie lepszy START, jak model ciała w E1. (3) Pilot na 2 ziarnach sugerował remis — przykład, że pilot nie mówi o kierunku.
Ograniczenia: jedno ciało; jedna szerokość jądra; cechy R_rff losowane per ziarno; miara główna (pole) nieistotna — wniosek o starcie oparty na mierze drugorzędnej.

### 1zh. Iteracja 96c — dokładka E5: rzadszy planista i cel tylko z chwili planowania (2026-12-06 16:49 UTC) — POTWIERDZONE; werdykt Iteracji 94 odwieszony

Kryteria: PREREG.md (Iteracja 96c), commit 2828d2d; analiza `scripts/E5_dok96_analyze.py main`. Wyniki `[VERIFIED: logs/E5/E5_{PARA_przed_M25,PARA_przed_M100,JEDEN_M25,JEDEN_M100,PARA_przed_M10_ct,PARA_przed_M25_ct,PARA_przed_M100_ct}_s{0–11}.json, logs/E5/adapt_*_U4a_s{0–11}.json, logs/E5/analysis_dok96_main.json]`; M = 1 z Iteracji 91, M = 10 z Iteracji 94 (te same ziarna 0–11).
**J w zakresie (d 4–6) względem M = 1** (mediany): (a) cel z zadania w każdym kroku — M10 1,011, M25 1,100, M100 1,265; (b) cel tylko z chwili planowania — M10 **1,014**, M25 1,185, M100 3,102; (c) jeden model — M10 1,362, M25 2,216, M100 9,39. Granica M* (≤ 1,15): (a) 25, (b) 10, (c) brak.
**Para (b) / jeden model przy tym samym M:** koszt 0,664 / 0,477 / 0,295, nachylenie 0,167 / 0,153 / — (M = 10 / 25 / 100), wszystkie p = 1/4096. (a) a (b): przy M = 10 bez różnicy (0,997, p = 0,064), przy M = 25 strumień celu pomaga (0,929, p = 1/4096), przy M = 100 bardzo (0,408).
Próby po U4a (cel nieruchomy, jak E2): wszystkie pary od razu; JEDEN_M25 1/12, JEDEN_M100 0/12 w budżecie.
Werdykt według progów: (i) TAK (1,014 ≤ 1,15); (ii) TAK (0,664 i 0,167, oba p = 1/4096); (a), (b) NIE → **POTWIERDZONE**. Zawieszony werdykt Iteracji 94 (POTWIERDZONE według progów) przetrwał równy dostęp do celu przy M = 10 → odwieszony.
Przewidywania (p z góry → wynik): D1 0,6 → NIE (strumień celu przy M = 100: +26,5%); D2 0,6 → TAK; D3 0,55 → TAK (×3,1); D4 0,7 → TAK.
Co to znaczy `[INFERRED]`: (1) planista co 100 ms przy szybkiej korekcie przy napędzie kosztuje ok. 1%, także gdy wykonawca zna cel tylko z chwili planowania (nastawa + prędkość); (2) granica leży między 100 a 250 ms: przy 250 ms strata 18%, przy 1 s koszt ×3 — liniowa ekstrapolacja celu przestaje wystarczać na cel ruchomy 0,2–1 Hz; bogatszy plan (kilka punktów) to następny krok; (3) przewaga pary nad jednym modelem rośnie, im rzadszy planista (0,66 → 0,48 → 0,30); (4) „ten sam budżet” = ta sama liczba wywołań sieci; prawo przy napędzie liczy kilkadziesiąt mnożeń na krok (nie wliczone).
Ograniczenia: jedno ciało; szybka część pary to ręcznie zapisane prawo impedancji (pytanie o uczonego wykonawcę — E5b); próby po zmianie na celu nieruchomym (nie różnicują (a) i (b)).

### 1zi. Iteracja 97 — E5b: trzy sposoby łączenia wolnego planisty z szybkim wykonawcą przy napędzie (2026-12-07 04:42 UTC) — ODRZUCONE (wybór użytkownika „razem, pełny gradient”)

Kryteria: PREREG.md (Iteracja 97), commit d205711; analiza `scripts/E5b_analyze.py main`. Wyniki `[VERIFIED: logs/E5b/E5b_{C1,C2}_{OSOBNO,RAZEM_pelne,RAZEM_odciete,WYKONAWCA_SAM,JEDEN,KLASYKA}_M{10,100}_s{0–11}.json, logs/E5b/adapt_*, logs/E5b/swap_*, logs/E5b/analysis_main.json]`; rdzeń: C1 (ramię 2-członowe) i C2 (So100Torque w MuJoCo, uczony przez model świata), planista co 10 i 100 kroków, cel ruchomy, opóźnienie 5 → 8, 12 ziaren; bieg 19:00–04:40 UTC.
**J w zakresie (d 4–6), cel ruchomy, zerowy strzał (mediany):**
| komórka | OSOBNO | RAZEM_pelne | RAZEM_odciete | WYKONAWCA_SAM | JEDEN | KLASYKA |
|---|---|---|---|---|---|---|
| C1, M = 10 | **0,0929** | 0,0965 | 0,0996 | 0,0961 | 0,1443 | 0,0931 |
| C1, M = 100 | 0,4275 | 0,4153 | **0,4011** | 0,4188 | 0,4399 | 0,4846 |
| C2, M = 10 | **0,1097** | 0,1125 | 0,1112 | 0,1164 | 0,1295 | 0,1144 |
| C2, M = 100 | 0,3044 | 0,2944 | **0,2688** | 0,2953 | 0,2969 | 0,3985 |
(a) Rodziny par (stosunek median, p dokładne, 12 par): M = 10 — OSOBNO lepsze od RAZEM_pelne (C1 0,963, C2 0,975) i od RAZEM_odciete (0,933 / 0,987), p ≤ 0,0027; M = 100 — RAZEM_odciete najlepsze: wobec RAZEM_pelne 0,966 (C1) / 0,913 (C2), wobec OSOBNO 0,938 / 0,883, p = 1/4096; RAZEM_pelne wobec OSOBNO 0,971 / 0,967 (p = 1/4096). Jedyne przekroczenie progu 0,90 między rodzinami: RAZEM_odciete < OSOBNO na C2, M = 100 (0,883).
(b) Pary wobec klasyki przy napędzie (równa informacja): M = 10 — C1: OSOBNO 0,997 (p = 0,027), RAZEM_pelne 1,036, RAZEM_odciete 1,069 (klasyka lepsza); C2: OSOBNO 0,959, RAZEM_odciete 0,972, RAZEM_pelne 0,984 (p ≤ 0,0024); M = 100 — wszystkie pary lepsze od klasyki: C1 0,83–0,88, C2 0,67–0,76 (p = 1/4096).
(c) Kara za zamianę partnera (J z planistą ziarna z i wykonawcą ziarna z+1 / J własnej pary, mediana [min–max]): RAZEM_pelne C1 M10 12,3 [8,7–20,1], C1 M100 2,76 [1,37–3,98], C2 M10 10,9 [8,0–12,7], C2 M100 3,52 [2,42–4,22]; OSOBNO 1,00–1,05; RAZEM_odciete 0,99–1,00.
Inne: kanał przecięty ×8–13 (M = 10) i ×2,4–4 (M = 100) dla wszystkich par; atrapy ≈ 1,0 (wyjątek RAZEM_pelne C2 M10: 1,85); WYKONAWCA_SAM: przy M = 10 OSOBNO lepsze o 3–6% (p = 1/4096), przy M = 100 prawie bez różnicy; JEDEN: przy M = 10 pary lepsze o 13–36% i ok. 5× mniejsze nachylenie, przy M = 100 różnica 0–10% (OSOBNO C2 nawet gorsze od JEDEN o 2,5%). Próby po zmianie: pary i klasyka spełniają kryterium od razu we wszystkich komórkach (wyjątek RAZEM_odciete C1 M10: mediana 1), JEDEN przy M = 10 bez kryterium (0/12), przy M = 100 od razu (próg 1,1 × słabej klasyki). Kontrola negatywna (cel nieruchomy): rozrzut par 8,5% (C1 M10), 11% (C2 M10), 24% (M = 100) — powyżej 5%.
Werdykt według progów: RAZEM_pelne nie bije o próg (≤ 0,90 i p < 0,01) ani OSOBNO, ani RAZEM_odciete w żadnej z 4 komórek → **ODRZUCONE**.
Przewidywania (p z góry → wynik): D1 0,35 → NIE; D2 0,65 → TAK (12,3 wobec 1,016); D3 0,5 → TAK (różnica 3–9%, kara 1,0 wobec 3–12); D4 0,6 → NIE (przewaga par nad JEDEN mniejsza przy M = 100); D5 0,55 → NIE (rozrzut na celu nieruchomym 8–24%); D6 0,45 → TAK (3–6%); D7 0,55 → TAK.
Co to znaczy `[INFERRED]`: (1) wspólny trening z pełnym gradientem nie daje przewagi nad osobnym treningiem z czytelnym łączem ani nad treningiem z odciętym gradientem — za to tworzy PRYWATNE łącze: planista z innego ziarna psuje parę 3–12 razy (zgodne z Hanabi/LatBridge, tu zmierzone w kontrolowanym porównaniu); odcięcie gradientu (planista uczy się przewidywać cel) daje łącze wymienne jak czytelne; (2) przy częstym planiście (100 ms) wygrywa łącze czytelne (OSOBNO), przy rzadkim (1 s) — odcięty gradient, a WSZYSTKIE pary biją wtedy klasykę z liniową ekstrapolacją celu o 12–33%: przy rzadkim planie uczona część dokłada przewidywanie celu; (3) przy planiście co 100 ms klasyka przy napędzie jest praktycznie tak dobra jak najlepsza para (C1) albo gorsza o 2–4% (C2); (4) kontrola negatywna nie wyszła: rodziny różnią się też na celu nieruchomym, więc różnice nie wynikają tylko z planu rozpisanego w czasie.
Ograniczenia: C2 uczony przez model świata (wspólny dla uczniów ziarna); długość uczenia wybrana na M = 10 i zastosowana do M = 100; JEDEN trzyma moment; zadanie w przestrzeni stawów bez obrazu; próby po zmianie przy M = 100 nie różnicują (próg od słabej klasyki).

### 1zj. Iteracja 98 — E5c: bogatszy plan rzadkiego planisty — K punktów na 1 s śledzonych pętlą przy napędzie (2026-12-08 01:17 UTC) — POTWIERDZONE

Kryteria: PREREG.md (Iteracja 98), commit d766dc7; analiza `scripts/E5c_analyze.py main`. Wyniki `[VERIFIED: logs/E5c/E5c_{C1,C2}_{UCZ,JEDEN,KLAS,KLAS_KW}_K{1,2,4,8}_M100_s{0–11}.json, logs/E5c/E5c_{C1,C2}_BEZ_PLANU_K1_M100_s*.json, logs/E5c/adapt_*, logs/E5c/analysis_main.json]`; rdzeń: M = 100 (plan co 1 s), K ∈ {1, 2, 4, 8}, C1 (ramię 2-członowe) i C2 (So100Torque w MuJoCo, uczony przez model świata z E5b), 12 ziaren; bieg 2026-12-07 13:06 – 2026-12-08 01:17 UTC (12 h 10 min, 9 procesów).
**J w zakresie (d 4–6), cel ruchomy 0,5 Hz, zerowy strzał (mediany):**
| ciało, rodzina | K = 1 | K = 2 | K = 4 | K = 8 |
|---|---|---|---|---|
| C1 UCZ (badany) | 0,2561 | 0,1722 | 0,1391 | 0,1373 |
| C1 JEDEN (kawałek momentów bez pętli) | 0,8197 | 0,7815 | 0,7836 | 0,7668 |
| C1 KLAS (sinusoida + ten sam wykonawca) | 0,4398 | 0,2305 | **0,0950** | **0,0795** |
| C1 KLAS_KW (predyktor kwadratowy, opisowo) | 0,4526 | 1,0442 | 0,9910 | 0,9878 |
| C2 UCZ | 0,2763 | 0,2523 | 0,2547 | 0,1520 |
| C2 JEDEN | 0,6785 | 0,5411 | 0,3902 | 0,3197 |
| C2 KLAS | 0,2932 | 0,1919 | **0,1042** | **0,0965** |
| C2 KLAS_KW | 0,2993 | 0,7652 | 0,7284 | 0,7277 |
BEZ_PLANU (wykonawca na klip[0]): C1 0,4616, C2 0,3039.
Główne porównania (stosunek median, p dokładne, 12 par): UCZ_8 / UCZ_1 — C1 0,536, C2 0,550 (p = 1/4096); UCZ_8 / JEDEN_8 — C1 0,179, C2 0,475 (p = 1/4096); UCZ_8 / BEZ_PLANU — C1 0,297, C2 0,500.
UCZ wobec KLAS przy każdym K (stosunek; < 1 = UCZ lepszy): C1 K1 0,582, K2 0,747 (p = 1/4096), K4 1,463, K8 1,726 (KLAS lepsza we wszystkich ziarnach, p jednostronne = 1); C2 K1 0,942 (p = 1/4096), K2 1,315, K4 2,444, K8 1,574 (KLAS lepsza).
UCZ wobec JEDEN: 0,18–0,31 (C1), 0,41–0,65 (C2), p = 1/4096 przy każdym K. JEDEN zyskuje na K słabo na C1 (K8 / K1 0,936) i mocno na C2 (0,471).
K* (najmniejsze K w granicach 5% od K = 8): UCZ C1 4, C2 8; JEDEN C1 2, C2 8; KLAS 8 / 8.
Kontrole: cel nieruchomy — rozrzut UCZ po K 2,1% (C1) i 2,5% (C2) (≤ 5%, kontrola negatywna przeszła); UCZ na celu nieruchomym ≈ KLAS (0,086–0,088 wobec 0,081 na C1; 0,113–0,116 wobec 0,110 na C2), JEDEN 0,67–0,72 (C1) i 0,30–0,68 (C2) — kawałek momentów bez pętli nie trzyma też stałego położenia; atrapy (plan z epizodu o tym samym celu, start z sąsiedniego zadania) 1,00–1,04 — plan zależy prawie wyłącznie od klipu celu.
Próby po zmianie (cel 1,5 Hz, d = 5; próg 1,10 × J(KLAS_8 po zmianie); budżet 10; opisowo): kryterium osiągają tylko UCZ_8 (12/12, mediana 1 próba, na obu ciałach) i KLAS_8 (0 prób — próg od niej); pozostali cenzurowani (0/12). J po 1 próbie: UCZ_8 0,112 (C1) / 0,150 (C2) wobec KLAS_8 0,109 / 0,145; JEDEN_8 0,249 / 0,344.
Werdykt według progów: na obu ciałach J(UCZ_8) ≤ 0,80 × J(UCZ_1) i ≤ 0,80 × J(JEDEN_8), każde p < 0,01 → **POTWIERDZONE**.
Przewidywania (p z góry → wynik): D1 0,75 → TAK (0,54 / 0,55); D2 0,7 → TAK (0,18 / 0,48); D3 0,6 → CZĘŚCIOWO (K* = 4 na C1, 8 na C2); D4 0,6 → NIE (UCZ_8 gorszy od KLAS_8 o 57–73%; D4 pisane przy klasyce kwadratowej — wobec niej TAK: KLAS_KW_8 0,99 / 0,73); D5 0,55 → TAK (opisowo: UCZ_8 1 próba, JEDEN_8 cenzurowany); D6 0,55 → TAK.
Co to znaczy `[INFERRED]`: (1) przy planie co 1 s więcej punktów planu prawie połowi błąd uczonego planisty (K = 1 → 8: −46% C1, −45% C2); na C1 nasyca się przy K = 4, na C2 skok dopiero przy K = 8; (2) plan śledzony pętlą przy napędzie bije kawałek momentów bez pętli tej samej wielkości 1,5–5,6×, także na celu nieruchomym — główna przewaga to pętla przy napędzie, nie sam plan; (3) przewaga uczonego planisty nad klasyką z E5b (12–33%) NIE przetrwała klasyki, która zna rodzaj ruchu (sinusoida): przy K ≥ 4 klasyka jest lepsza o 46–144%; uczony planista wygrywa tylko przy K = 1 (C1, C2) i K = 2 (C1) — wybiera lepszy pojedynczy punkt niż dopasowanie; (4) predyktor kwadratowy przy K ≥ 2 rozjeżdża się (×2–4 gorszy od K = 1) — wydłużanie ekstrapolacji na 1 s szkodzi bez modelu ruchu.
Ograniczenia: KLAS zna rodzaj ruchu celu (sinusoida, uczciwie wobec zadania, ale cel bez sinusoidy byłby inny test); C1 UCZ_K2/K4/K8 z lr 3e-2 na górnej granicy siatki; C2 uczony przez model świata; zadanie w przestrzeni stawów bez obrazu; małe sieci (MLP 2 × 64); jeden rytm planisty (M = 100); próby po zmianie opisowe (próg od klasyki).

### 1zk. Iteracja 99 — E6: wizja dwiema drogami — planista z obrazem kamery na nadgarstku co 1 s + szybka droga z położeniem celu w obrazie co klatkę (2026-12-09 02:20 UTC) — POTWIERDZONE

Kryteria: PREREG.md (Iteracja 99), commit 424f208; analiza `scripts/E6_analyze.py main`. Wyniki `[VERIFIED: logs/E6/E6_{C1,C2}_{DWIE,PLAN,JEDEN,PLAN_PKT,SZYBKA,KLAS,KLAS_PLAN}_s{0–11}.json, logs/E6/adapt_E6_*_s{0–11}.json, logs/E6/analysis_main.json, logs/E6/analysis_main_bez_obrot.json]`; M = 100 (plan co 1 s, K = 8), C1 (ramię 2-członowe) i C2 (So100Torque w MuJoCo, uczony przez model świata z E5b), 12 ziaren; bieg 2026-12-08 06:22 – 2026-12-09 02:20 UTC (19 h 57 min, 9 procesów; szacunek z pilota 15–16 h).
**Odstępstwo w analizie (wykryte po biegu, 2026-12-09):** zarejestrowany skrypt liczy „J ruchomy” jako średnią ze wszystkich kluczy `d*_moving`, a więc niechcący także z `d5_obrot15_moving` (kamera obrócona o 15°) — 1 z 10 składników na C1 i 1 z 4 na C2 (C2 ma jedno tarcie). Werdykt liczę tak, jak zarejestrowano; obok podaję J bez tego składnika (`E6_analyze.py main obrot` → `analysis_main_bez_obrot.json`). Werdykt w obu wersjach ten sam. Wnioski poboczne na C2 (DWIE wobec KLAS i wobec SZYBKA) zależą od wersji — niżej osobno. To samo dotyczy liczb pilota w prerejestracji.
**J w zakresie (d 4–6), obiekt ruchomy 0,5 Hz, zerowy strzał (mediany z 12 ziaren):**
| rodzina | C1 zarejestrowane | C1 bez obrotu | C2 zarejestrowane | C2 bez obrotu |
|---|---|---|---|---|
| DWIE (badany: PLAN + szybka droga) | 0,0573 | 0,0557 | 0,0492 | 0,0339 |
| PLAN (sam planista co 1 s) | 0,3042 | 0,3014 | 0,2244 | 0,2216 |
| JEDEN (jedna sieć, równe parametry i mnożenia/s) | 0,2304 | 0,2284 | 0,1658 | 0,1592 |
| PLAN_PKT (planista na położeniach z detektora) | 0,3000 | 0,2993 | 0,2374 | 0,2339 |
| SZYBKA (sama szybka droga) | 0,0606 | 0,0603 | 0,0973 | 0,0334 |
| KLAS (serwowanie wizyjne co klatkę, bez uczenia) | **0,0374** | **0,0363** | **0,0397** | 0,0390 |
| KLAS_PLAN (sinusoida co 1 s, opisowo) | 0,3778 | 0,3758 | 0,3660 | 0,3758 |
| PRZECIETY (DWIE, położenie w obrazie zamrożone w chwili planu) | 0,7036 | — | 0,6908 | — |
| ATRAPY (DWIE, położenia z innego epizodu) | 0,4905 | — | 0,3618 | — |
Główne porównania (stosunek median, p dokładne jednostronne, 12 par; zarejestrowane / bez obrotu): DWIE / PLAN — C1 0,188 / 0,185, C2 0,219 / 0,153; DWIE / JEDEN — C1 0,249 / 0,244, C2 0,297 / 0,213; wszędzie p = 1/4096, DWIE lepszy w 12/12 ziaren (stosunki po ziarnach bez obrotu: DWIE/PLAN 0,17–0,21 na C1, 0,12–0,38 na C2; DWIE/JEDEN 0,23–0,29 i 0,17–0,56).
(a) Rodziny uczone między sobą: JEDEN / PLAN 0,757 (C1), 0,739 (C2), p = 1/4096 — jedna sieć wywoływana 1,6–1,8× częściej (co 64 / 56 kroków) jest o 24–28% lepsza od rzadkiego planisty, ale 3,4–4,7× gorsza od DWIE. PLAN_PKT / PLAN: C1 0,986 (p = 0,048), C2 1,058 (PLAN lepszy, p = 0,003) — podanie planiście gotowych położeń zamiast pikseli nic istotnego nie zmienia. DWIE / SZYBKA: zarejestrowane C1 0,946 (p = 0,036), C2 0,505 (p = 0,0007); bez obrotu C1 0,923 (p = 0,019; DWIE lepszy w 9/12), C2 1,015 (p = 0,16; DWIE lepszy w 5/12) — w zakresie treningu planista prawie nic nie dokłada do szybkiej drogi; różnica na C2 w mierze zarejestrowanej pochodzi ze składnika z obróconą kamerą. Rozrzut po ziarnach na C2 (bez obrotu): SZYBKA 0,020–0,154, DWIE 0,027–0,084.
(b) Wobec klasyki: zarejestrowane KLAS / DWIE — C1 0,653 (p = 1/4096), C2 0,808 (p = 0,0017). Bez obrotu: C1 0,651 (KLAS lepsza w 12/12), C2 — bez różnicy (DWIE / KLAS 0,871, DWIE lepszy w 8/12, p = 0,60). KLAS / KLAS_PLAN 0,099 (C1), 0,109 (C2): klasyka co klatkę jest 10× lepsza od klasyki z planem co 1 s.
(c) Kara za zamianę partnera: w E6 nie mierzona (DWIE ma planistę zamrożonego z PLAN tego samego ziarna).
Kontrole: PRZECIETY 2,3× (C1) i 3,1× (C2) gorszy od samego PLAN; ATRAPY 1,6× gorsze od PLAN na obu (p = 1/4096) — zysk pochodzi ze świeżego, własnego położenia celu w obrazie, a stare albo cudze położenie szkodzi bardziej niż brak szybkiej drogi. Obiekt nieruchomy (kontrola negatywna): DWIE / PLAN 0,683 (C1), 0,513 (C2), DWIE lepszy w 12/12 — przewaga względna NIE znika; bezwzględnie jest 20–65× mniejsza niż na obiekcie ruchomym (różnica J 0,004 / 0,009 wobec 0,25 / 0,19).
Nachylenie względem opóźnienia magistrali (J przy d = 6 minus d = 4): DWIE +0,0086 / +0,0076, SZYBKA +0,0110 / +0,0089, KLAS +0,0108 / +0,0080, PLAN −0,0006 / +0,0009, JEDEN −0,0037 / +0,0016 — szybkie pętle tracą z opóźnieniem po ok. 0,004 na krok, wolne są już na płaskim, wysokim poziomie.
Kamera obrócona o 15° (d = 5, zerowy strzał; mediana i stosunek do tego samego d bez obrotu): C1 — DWIE 0,0643 (×1,16), SZYBKA 0,0626 (×1,02), KLAS 0,0475 (×1,33), PLAN 0,3162 (×1,06), JEDEN 0,2470 (×1,09); C2 — DWIE 0,0862 (×2,40), SZYBKA 0,3266 (×6,45), KLAS 0,0419 (×1,08), PLAN 0,2399 (×1,10), JEDEN 0,1812 (×1,14). Na C2 przy obrocie DWIE lepszy od SZYBKA w 12/12 (p = 1/4096); KLAS lepsza od DWIE w 12/12 na obu ciałach; DWIE lepszy od PLAN i JEDEN w 12/12 na obu.
Próby po zmianie (obiekt zmienia kierunek średnio co 1 s, d = 5; próg 1,10 × J(KLAS po zmianie): C1 0,0535, C2 0,0622; budżet 10; opisowo): C1 — KLAS 0 prób (12/12), DWIE mediana 1,5 (11/12; surowe 4, 4, 1, 6, 3, 1, 2, 1, 1, 1, 1, brak), SZYBKA 5/12 (mediana cenzurowana), PLAN, JEDEN, PLAN_PKT 0/12; C2 — KLAS 0, DWIE mediana 1 (12/12), SZYBKA mediana 1 (12/12), PLAN, JEDEN, PLAN_PKT 0/12. J po 1 próbie: DWIE 0,0533 / 0,0428 wobec PLAN 0,2518 / 0,2212 (stosunek po ziarnach 0,21 / 0,20). Po 10 próbach wobec KLAS (która się nie dostraja): C1 DWIE gorszy o 8% (0/12 lepszych), C2 DWIE lepszy o 23% i SZYBKA o 34% (12/12).
Koszt z góry (kroki treningu × 256 × 110 kroków symulacji): C1 w prawdziwym symulatorze — PLAN, JEDEN, SZYBKA 2400 (67,6 mln), PLAN_PKT 4800 (135,2 mln), DWIE 4800 + PLAN 2400 (202,8 mln); C2 w modelu świata (60 prawdziwych epizodów eksploracji na ziarno) — PLAN, JEDEN 4800 (135,2 mln), SZYBKA, PLAN_PKT 2400 (67,6 mln), DWIE 4800 + PLAN 4800 (270,3 mln); KLAS 0. DWIE dostał więc 2–3× więcej kroków uczenia niż PLAN i JEDEN (długości z reguły 3% osobno dla rodziny; JEDEN na C1 przy 4800 był gorszy o 5,7%).
Werdykt według progów: na obu ciałach J(DWIE) ≤ 0,80 × J(PLAN) i ≤ 0,80 × J(JEDEN), każde p < 0,01 → **POTWIERDZONE** (tak samo bez składnika z obrotem).
Przewidywania (p z góry → wynik): D1 0,7 → TAK (0,19 / 0,22); D2 0,6 → TAK (0,25 / 0,30); D3 0,55 → TAK według miary zarejestrowanej (KLAS lepsza na obu), po poprawce CZĘŚCIOWO (C1 tak, C2 bez różnicy); D4 0,5 → TAK (0,99 / 1,06); D5 0,7 → CZĘŚCIOWO (ATRAPY gorsze od PLAN — tak; PRZECIETY nie mieści się w 10% od PLAN, jest 2,3–3,1× gorszy); D6 0,55 → NIE (0,68 / 0,51); D7 0,6 → TAK (0,21 / 0,20); D8 0,5 → TAK.
Co to znaczy `[INFERRED]`: (1) o wyniku decyduje świeża informacja z obrazu w szybkiej pętli: mała szybka droga (1,6–2,2 tys. parametrów, 1,2–1,6% planisty) na położeniu celu w obrazie co klatkę zmniejsza błąd 4,6–6,5× wobec samego planisty i 3,4–4,7× wobec jednej sieci tej samej wielkości i tych samych mnożeń na sekundę; (2) sam planista w tym zadaniu prawie nic nie wnosi — szybka droga bez planisty jest równie dobra w zakresie treningu (C1 6–8% gorsza, C2 bez różnicy); planista pomaga dopiero poza zakresem (kamera obrócona na C2: ×2,4 zamiast ×6,4) i zmniejsza rozrzut między ziarnami; (3) klasyczne serwowanie wizyjne bez uczenia i bez prób jest lepsze od DWIE na C1 o 35% i nieodróżnialne na C2, a przy obróconej kamerze najlepsze na obu ciałach; po zmianie kierunków ruchu na C2 dostrojone drogi szybkie są o 23–34% lepsze od klasyki, której nikt nie dostrajał (opisowo); (4) stare albo cudze położenie celu szkodzi bardziej niż brak szybkiej drogi; (5) częstość sprzężenia waży więcej niż to, kto liczy: klasyka co klatkę wobec klasyki co 1 s — 10×, JEDEN wobec PLAN — 24–28%.
Ograniczenia: obraz syntetyczny 16 × 16 (jedna jasna plama, szum), bez głębi i przesłaniania, obiekt = punkt; KLAS zna geometrię kamery i stołu; C2 uczony przez model świata; DWIE miał 2–3× więcej kroków uczenia niż PLAN i JEDEN; SZYBKA na C2 niestabilna między ziarnami; kontrola negatywna (obiekt nieruchomy) nie przeszła w ujęciu względnym; liczba prób opisowa, klasyka nie strojona pod zmiany kierunku; miara zarejestrowana zawierała składnik z obróconą kamerą (wyżej); kamera 50 klatek/s z opóźnieniem 20 ms — to nie są jeszcze parametry kamery docelowej (OV9281), dokładka w kolejce.

### 1zl. Iteracja 99b — dokładka E6: te same sieci przy parametrach bliższych prawdziwej kamerze (opóźnienie klatki 20–80 ms, ok. 33 klatki/s), zerowy strzał (2026-12-09 02:47 UTC) — ODRZUCONE

Kryteria: PREREG.md (Iteracja 99b), commit e15280e; analiza `scripts/E6_kamera_analyze.py`. Wyniki `[VERIFIED: logs/E6/kamera_{C1,C2}_{DWIE,PLAN,JEDEN,PLAN_PKT,SZYBKA,KLAS,KLAS_PLAN}_s{0–11}_FR{2,3}_LAT*.json (1344 pliki), logs/E6/analysis_kamera.json]`; wagi z biegu głównego Iteracji 99, bez uczenia; ocena 2026-12-09 02:29–02:47 UTC (17,5 min, 9 procesów). W punkcie biegu (klatka co 2 kroki, opóźnienie 2) liczby identyczne z biegiem głównym (kontrola w skrypcie, wszystkie 168 plików).
**J na obiekcie ruchomym (d 4–6, bez obróconej kamery; mediany z 12 ziaren). Opóźnienie klatki w krokach po 10 ms:**
| klatka co 2 kroki (OV9281) | C1: 2 | 4 | 6 | 8 | C2: 2 | 4 | 6 | 8 |
|---|---|---|---|---|---|---|---|---|
| DWIE | 0,056 | 0,105 | 0,217 | 0,304 | 0,034 | 0,143 | 0,301 | 0,415 |
| SZYBKA | 0,060 | 0,095 | 0,257 | 0,397 | 0,033 | 0,396 | 0,510 | 0,540 |
| KLAS (zna opóźnienie) | **0,036** | **0,049** | **0,060** | **0,073** | 0,039 | **0,048** | **0,057** | **0,070** |
| PLAN | 0,301 | 0,308 | 0,306 | 0,302 | 0,222 | 0,226 | 0,230 | 0,235 |
| JEDEN | 0,228 | 0,224 | 0,228 | 0,242 | 0,159 | 0,168 | 0,181 | 0,193 |
| DWIE / PLAN | 0,185 | 0,340 | 0,711 | 1,006 | 0,153 | 0,633 | 1,308 | 1,767 |
| DWIE / JEDEN | 0,244 | 0,469 | 0,953 | 1,255 | 0,213 | 0,850 | 1,658 | 2,154 |

| klatka co 3 kroki (D415) | C1: 2 | 6 | 10 | 13 | C2: 2 | 6 | 10 | 13 |
|---|---|---|---|---|---|---|---|---|
| DWIE | 0,061 | 0,213 | 0,329 | 0,389 | 0,058 | 0,297 | 0,426 | 0,469 |
| SZYBKA | 0,065 | 0,237 | 0,441 | 0,529 | 0,121 | 0,492 | 0,542 | 0,592 |
| KLAS | **0,045** | **0,069** | **0,109** | **0,155** | **0,047** | **0,067** | **0,087** | **0,103** |
| PLAN | 0,311 | 0,314 | 0,331 | 0,327 | 0,237 | 0,229 | 0,247 | 0,255 |
| JEDEN | 0,238 | 0,249 | 0,278 | 0,279 | 0,175 | 0,198 | 0,212 | 0,225 |
| DWIE / PLAN | 0,196 | 0,680 | 0,994 | 1,188 | 0,243 | 1,297 | 1,722 | 1,843 |
| DWIE / JEDEN | 0,257 | 0,857 | 1,184 | 1,394 | 0,329 | 1,500 | 2,012 | 2,090 |
Reguła punktu (na obu ciałach DWIE ≤ 0,80 × PLAN i ≤ 0,80 × JEDEN, p < 0,01): przechodzą tylko punkty z opóźnieniem 2 kroki (20 ms) — OV9281 / 2 (punkt treningu) i D415 / 2. OV9281 / 4 (40 ms) nie przechodzi: na C2 DWIE / JEDEN 0,850 (p = 0,037; DWIE lepszy w 9/12). Od 60 ms na C2 DWIE jest gorszy od PLAN i JEDEN we wszystkich 12 ziarnach; przy 80 ms na C1 DWIE / PLAN 1,006 (DWIE lepszy w 5/12), DWIE gorszy od JEDEN w 12/12.
Werdykt według progów: przy klatce co 2 kroki i opóźnieniu 8 na obu ciałach J(DWIE) ≥ 0,95 × J(PLAN) (1,006 i 1,767) → **ODRZUCONE**: przewaga szybkiej drogi z Iteracji 99 nie przetrwała dłuższego opóźnienia klatki bez ponownego uczenia.
Pogorszenie względem punktu biegu (40 / 60 / 80 ms przy klatce co 2 kroki): DWIE ×1,9 / ×3,9 / ×5,5 (C1) i ×4,2 / ×8,9 / ×12,2 (C2); SZYBKA ×1,6 / ×4,3 / ×6,6 i ×11,8 / ×15,3 / ×16,2; KLAS ×1,35 / ×1,64 / ×2,01 i ×1,24 / ×1,47 / ×1,79; PLAN ×1,00–1,06; JEDEN ×0,98–1,21. Sama rzadsza klatka (33 zamiast 50 klatek/s, opóźnienie 20 ms): DWIE ×1,09 (C1), ×1,69 (C2); KLAS ×1,23, ×1,20.
DWIE wobec KLAS: KLAS lepsza w 12/12 ziaren w każdym punkcie poza punktem treningu na C2 (tam bez różnicy); przy 80 ms KLAS 4,2× (C1) i 5,9× (C2) lepsza od DWIE. DWIE wobec SZYBKA: przy dłuższym opóźnieniu planista tłumi pogorszenie — C2 DWIE lepszy w 12/12 od 40 ms (stosunek 0,36–0,77), C1 przy 80 ms 0,77 (11/12, p = 0,0017).
Obiekt nieruchomy (opisowo, mechanizm): J(DWIE) przy opóźnieniu 2 / 4 / 6 / 8 — C1 0,007 / 0,011 / 0,057 / 0,116, C2 0,012 / 0,055 / 0,200 / 0,308 (wzrost 17× i 26×); KLAS 0,006–0,012 (C1) i 0,018–0,020 (C2); PLAN 0,010–0,011 i 0,022–0,023. Samo spóźnienie nie daje błędu na obiekcie, który stoi — pętla wizyjna szybkiej drogi traci stabilność.
Przewidywania (p z góry → wynik): K1 0,55 → NIE (1,01 / 1,77); K2 0,85 → TAK; K3 0,6 → TAK (×5,5 / ×12,2); K4 0,7 → TAK; K5 0,5 → TAK; K6 0,6 → TAK (C2 ×1,69; C1 ×1,09); K7 0,5 → NIE (ODRZUCONE).
Co to znaczy `[INFERRED]`: (1) wynik Iteracji 99 obowiązuje tylko przy opóźnieniu klatki z treningu: 20 ms więcej zmniejsza przewagę z 5–6,5× do 1,6–2,9×, 40 ms więcej czyni szybką drogę szkodliwą na C2, a 60 ms więcej także na C1 nie zostawia nic; (2) to utrata stabilności pętli, nie samo spóźnienie — błąd rośnie też na obiekcie nieruchomym; szybka droga łączy starą klatkę z bieżącymi kątami stawów, więc przy kamerze na nadgarstku czyta obraz w złej pozie `[HYPOTHESIS — trajektorii nie oglądałem]`; (3) klasyka, która zna wiek klatki i pozę ramienia z chwili klatki, traci łagodnie (×1,8–2,0 przy 80 ms); (4) planista nie ratuje wyniku, ale tłumi pogorszenie; (5) sama częstość klatek (33 zamiast 50 na sekundę) kosztuje mało.
Wniosek praktyczny dla SO-101 z OV9281 `[INFERRED]`: przed uczeniem trzeba zmierzyć opóźnienie całego toru kamery i uczyć szybką drogę przy tym opóźnieniu (albo przy losowanym), a najlepiej dać jej kąty stawów z chwili klatki i wiek klatki — do sprawdzenia (kolejka).
Ograniczenia: zerowy strzał — mierzy łącznie dłuższe opóźnienie i niezgodność z treningiem (sieci uczone przy jednym opóźnieniu); mechanizm (niestabilność) wnioskowany z błędu na obiekcie nieruchomym; symulacja z obrazem syntetycznym; opóźnienia prawdziwych kamer niezmierzone (siatka to założenie); punkty D415 opisowe.

### 1zm. Iteracja 101 — E9: rozwój bez sędziego i ciekawość przy pchaniu klocka (SO-ARM100 w MuJoCo; dwa klocki, 12 ziaren) — NIEROZSTRZYGNIĘTE (2026-12-09 19:06 UTC)

Kryteria: PREREG.md (Iteracja 101, commit 72fdd73; dopiski 9cbb95d i 4f29dab — zgoda na bieg, przerwa 15:05–15:52 UTC i częściowy podgląd KW na prośbę użytkownika); analiza `scripts/E9_analyze.py main`. Wyniki `[VERIFIED: logs/E9/main_*.json (312 biegów, 0 błędów), logs/E9/analysis_main.json]`. Uczniowie bez oceny „udało się”: L (losowe pchnięcia), D (rozbieżność 5 modeli minus przewidziany szum, z zabezpieczeniami), LP (własne cele według postępu uczenia), D0 (surowa rozbieżność), POMIESZANE (kontrola), HEUR (reguła analityczna, klasyka), LOS0. Budżet 2000 pchnięć; ocena co 100 pchnięć na 50 celach; próg główny 5 mm i 5°.
Miara główna, łata szumu włączona (pole pod krzywą sukcesu 100–2000 / mediana pchnięć do 0,6 / sukces po 2000): **KW** — L 0,681 / 500 / 0,775; D 0,703 / 500 / 0,818; LP 0,710 / 450 / 0,805; D0 0,597 / 650 / 0,670; POMIESZANE 0,057 / brak (0 z 12) / 0,048; HEUR 0,607; LOS0 0,002. **PR** — L 0,617 / 700 / 0,683; D 0,642 / 600 / 0,745; LP 0,683 / 400 / 0,742; D0 0,577 / 700 / 0,668; POMIESZANE 0,022 / brak / 0,028; HEUR 0,322; LOS0 0,003. Kryterium osiągnęło 12 z 12 ziaren u L, D, LP, D0.
Testy par po ziarnie (dokładny test znaków przestawień, jednostronnie): pole D − L: KW +0,021 (p = 0,029), PR +0,025 (p = 0,014); LP − L: KW +0,029 (p = 0,0076), PR +0,065 (p = 0,0002); D0 − L: KW −0,085, PR −0,041 (dwustronnie p = 0,001 i 0,014); D − D0: +0,106 / +0,066 (p = 0,0002).
Reguła werdyktu (D): KW stosunek median 1,00, pole p = 0,029 → strona „odrzuca”; PR stosunek 0,857, p = 0,014 → ani potwierdza, ani odrzuca → **NIEROZSTRZYGNIĘTE**. LP według tej samej reguły: PR potwierdza (0,571; p = 0,0002), KW nie (stosunek 0,90 przy progu 0,80; pole p = 0,0076).
Bez łaty szumu: KW — L 0,704 / 400, D 0,718 / 450, LP 0,740 / 400, D0 0,630 / 600; PR — L 0,641 / 600, D 0,667 / 500, LP 0,701 / 400, D0 0,596 / 600. Interakcja „przewaga D nad L z łatą minus bez łaty”: KW +0,007 (p = 0,26), PR −0,001 (p = 0,56) — łata szumu nie zmienia obrazu; D0 jest gorszy od L także bez łaty.
Wobec klasyki (sukces po 2000 minus HEUR, 5/5): KW L +0,168, D +0,212, LP +0,198; PR L +0,362, D +0,423, LP +0,420 (każde p = 0,0002); margines 15 p.p. nad HEUR: PR wszyscy (p ≤ 0,0005), KW tylko D (p = 0,004; L p = 0,27, LP p = 0,054). Przy 15 mm / 15°: HEUR 0,888 (KW) i 0,818 (PR), uczniowie 0,93–0,97 — przewaga 0,08–0,14, bez 15 p.p.
Poboczne (łata włączona): błąd modelu na zbiorze testowym — nikt nie ma lepszego niż L (KW L 5,30 mm / 10,5°, D 5,82 / 11,0, D0 5,82 / 11,5, LP 5,59 / 10,8; PR L 6,27 / 6,76, D 6,62 / 7,96, D0 6,41 / 6,68, LP 6,53 / 6,83); pokrycie stanów: D 0,65 / 0,69 wobec L 0,84 / 0,84, D0 0,87 / 0,85, LP 0,85 / 0,85; pchnięcia w łacie (z 2000): KW L 147, D0 225, D 178, LP 181; PR L 146, D0 169, D 201, LP 194; pchnięcia zmarnowane poza stołem: KW L 84, D0 143, D 31, LP 72; PR L 120, D0 199, D 53, LP 83; ruch poniżej 2 mm: KW L 39, D 144, LP 109; PR L 56, D 103, LP 104. Czas wyboru pchnięcia z biegu głównego jest NIEPORÓWNYWALNY (dzielony procesor: L 1,1–1,7 ms, D0 / D / LP 4,2–7,7 ms); osobny pomiar na wolnym procesorze — do dopisania.
Koszt z góry: 0 (uczeń startuje od zera); na bieg 2000 prawdziwych pchnięć (ok. 84 min czasu symulowanego ramienia), 24 000 kroków uczenia zespołu 5 sieci; HEUR: 0 pchnięć, strojenie k = 500.
Przewidywania (p z góry → wynik): P0 0,85 → TAK (L 0,775 / 0,683); P0b 0,8 → TAK (PR +0,36, p = 0,0005); P0c 0,35 → w średniej TAK (+0,168), testem nie (p = 0,27); P1 0,85 → TAK; P2 0,1 → NIE; P3 0,55 → NIE (KW 1,00, PR 0,857); P4 0,3 → TAK (p = 0,0076 i 0,0002); P5 0,3 → NIE; P6 0,7 → TAK; P7 0,8 → TAK (4,7× i 3,7×); P8 0,2 → NIE (KW 1,54×, PR 1,16×); P9 0,9 → TAK; P10 0,25 → NIE.
Co to znaczy `[INFERRED]`: (1) sama rozbieżność modeli jako „ciekawość” (D0) jest gorsza od losowych pchnięć na obu klockach, z łatą szumu i bez niej — to nie jest efekt „szumiącego telewizora”, tylko marnowania pchnięć na skrajne ruchy (1,7× więcej pchnięć poza stół niż L); (2) z zabezpieczeniami (D) przewaga nad losowymi jest mała (+0,02 pola) i nie przechodzi progu p < 0,01; (3) najpewniejszy zysk daje dobór własnych celów według postępu uczenia (LP): pole większe na obu klockach (p < 0,01), ale kryterium ≥ 20% mniej pchnięć spełnione tylko na prostokącie; (4) zysk nie bierze się z lepszego modelu świata (błąd modelu u D, D0, LP nie jest mniejszy niż u L) — bierze się z tego, gdzie leżą dane.
Analiza dodatkowa, NIEZAREJESTROWANA (polecenie użytkownika po recenzji; nie zmienia werdyktu) `[VERIFIED: logs/E9/zgodnosc_modeli.json, scripts/E9_zgodnosc.py]`: czy 5 modeli zgodnie się myli. Przewidywań 5 modeli nie było w dziennikach; odtworzono je przez powtórzenie uczenia na zapisanych pchnięciach (48 biegów D0 i D, łata włączona), zgodność wag z zapisanymi po 250, 500 i 2000 pchnięciach: największa różnica 0. Odsetek dużych błędów poprzedzonych niską rozbieżnością (dolne 50%; brak związku = 0,50) przy „dużym błędzie” = górne 10% / > 10 mm / > 20 mm: D0 KW 0,41 / 0,44 / 0,38; D0 PR 0,33 / 0,45 / 0,42; D KW 0,18 / 0,21 / 0,16; D PR 0,33 / 0,39 / 0,34. Krzywa kalibracji (średni błąd położenia w 5 równolicznych przedziałach rozbieżności, cały bieg, poza łatą): D0 KW 8,4 / 8,5 / 8,5 / 8,8 / 12,0 mm; D KW 3,8 / 4,2 / 4,6 / 5,4 / 8,7; D0 PR 9,3 / 9,3 / 9,3 / 9,7 / 11,7; D PR 6,2 / 6,3 / 6,5 / 7,2 / 9,6 — płaska w czterech przedziałach, rośnie w najwyższym (w 10–12 z 12 biegów błąd w 5. przedziale > w 1.). Spearman rozbieżność–błąd poza łatą: początek (do 250 pchnięć) D0 0,17 / 0,23, D 0,49 / 0,40; koniec (1750–2000) D0 0,27 / 0,13, D 0,35 / 0,19; w łacie na początku D0 −0,02 / −0,12 (5–8 biegów z dość pchnięć). Przewidziany szum (wariancja z głowy modelu) koreluje z błędem na końcu mocniej niż rozbieżność: 0,43–0,63. Ograniczenie: pchnięcia wybrane przez samego ucznia; progi liczone wewnątrz biegu.
Dopisek 2026-12-09 20:20 UTC (polecenie użytkownika): blokada „do uczenia weszły wszystkie zapisane pchnięcia” dodana do `scripts/E9_zgodnosc.py::odtworz` i sprawdzona `[VERIFIED: logs/E9/zgodnosc_blokada.json]` — 48 z 48 biegów, 95 884 pchnięcia, odtworzenie kompletne w 48 z 48; dwa biegi powtórzone w całości z blokadą: różnica wag 0 po 250, 500 i 2000 pchnięciach, różnica wobec zapisanego odtworzenia 0. Wyniki analizy bez zmian.
Ograniczenia: symulacja MuJoCo, jeden stół, dwa klocki (kwadrat i prostokąt), pchanie zamkniętym chwytakiem; stan z szumem 1,5 mm / 1°, bez kamery; budżet 2000 pchnięć; ocena co 100 pchnięć (rozdzielczość „pchnięć do kryterium” = 100); bieg przerwany na 47 min i wznowiony (gotowe wyniki bez zmian); częściowy podgląd KW przed końcem biegu (bez wpływu na analizę); uczniowie o jednym zespole 5 sieci (3 i 10 sieci — niemierzone).

Dopisek (2026-12-10 01:36 UTC) — czas obliczeń na wybór pchnięcia zmierzony osobno, po biegu, na wolnym procesorze, jeden proces naraz, 600 pchnięć, ziarno 0 `[VERIFIED: logs/E9/czas_{KW,PR}_lata1_{L,D0,D,LP}_s0.json, logs/E9/czas.log]`: L 0,39 ms (KW) / 0,39 ms (PR); D0 1,50 / 1,55 ms; D 1,47 / 1,50 ms; LP 1,77 / 1,77 ms. Wybór z pięcioma sieciami kosztuje ok. 4 razy więcej obliczeń niż losowy z jedną siecią, ale to nadal poniżej 2 ms na pchnięcie — bez znaczenia wobec czasu samego pchnięcia. Jeden pomiar na jednym ziarnie: rząd wielkości, nie porównanie wariantów D0 / D / LP między sobą.

### 1zn. Iteracja 100 — E6b: uodpornienie szybkiej drogi wzrokowej na opóźnienie klatki — losowanie opóźnienia wobec losowania + kątów stawów z chwili klatki i wieku klatki (2026-12-09 21:44 UTC) — POTWIERDZONE

Kryteria: PREREG.md (Iteracja 100, commit 98f1f66; dopiski 3625b57 i 7e13ab7 — zakres = rdzeń, oraz dopisek o przerwie 15:05–15:52 UTC); analiza `scripts/E6b_analyze.py main` (napisana przed pomiarem). Wyniki `[VERIFIED: logs/E6b/E6_{C1,C2}_{DWIE_LOS,DWIE_ZN}_s{0–11}.json (48 biegów, 0 błędów w dziennikach), logs/E6b/analysis_main.json]`; odniesienia DWIE_20, PLAN, JEDEN, KLAS, SZYBKA z plików dokładki 99b, KLAS_STR z `logs/E6b/klas_str_*.json`. Bieg: C1 08:19–11:12 UTC, C2 11:12–21:44 UTC (z przerwą 47 min na polecenie użytkownika; wznowienie od punktów kontrolnych), razem 88 godzin pracy procesów na komputerze dzielonym z E9, E10 i R4. Zakres: RDZEŃ (DWIE_LOS, DWIE_ZN); dodatki DWIE_60 i próby po zmianie opóźnienia NIE były liczone (tylko po zgodzie użytkownika).
**J na obiekcie ruchomym (d 4–6, bez obróconej kamery; mediany z 12 ziaren). Opóźnienie klatki w krokach po 10 ms:**
| | C1: 2 | 4 | 6 | 8 | średnia | C2: 2 | 4 | 6 | 8 | średnia |
|---|---|---|---|---|---|---|---|---|---|---|
| DWIE_ZN (badany) | 0,061 | 0,070 | 0,079 | 0,093 | 0,077 | 0,038 | 0,043 | 0,054 | 0,062 | 0,050 |
| DWIE_LOS (bez mechanizmu) | 0,084 | 0,089 | 0,105 | 0,139 | 0,104 | 0,052 | 0,050 | 0,055 | 0,072 | 0,057 |
| DWIE_20 (z Iteracji 99) | 0,056 | 0,105 | 0,217 | 0,304 | 0,172 | 0,034 | 0,143 | 0,301 | 0,415 | 0,224 |
| ZN_PRZECIETY | 0,067 | 0,139 | 0,246 | 0,311 | 0,191 | 0,099 | 0,226 | 0,321 | 0,381 | 0,257 |
| PLAN | 0,301 | 0,308 | 0,306 | 0,302 | 0,304 | 0,222 | 0,226 | 0,230 | 0,235 | 0,228 |
| JEDEN | 0,228 | 0,224 | 0,228 | 0,242 | 0,232 | 0,159 | 0,168 | 0,181 | 0,192 | 0,175 |
| KLAS | 0,036 | 0,049 | 0,060 | 0,073 | 0,054 | 0,039 | 0,048 | 0,057 | 0,070 | 0,054 |
| KLAS_STR (dostrojona do opóźnienia) | 0,036 | 0,046 | 0,058 | 0,069 | 0,052 | 0,037 | 0,045 | 0,055 | 0,064 | 0,050 |
Reguła przewagi (J ≤ 0,80 × PLAN i ≤ 0,80 × JEDEN, p < 0,01) — DWIE_ZN spełnia przy wszystkich czterech opóźnieniach na obu ciałach: ZN / PLAN 0,20 / 0,23 / 0,26 / 0,31 (C1), 0,17 / 0,19 / 0,23 / 0,26 (C2); ZN / JEDEN 0,27 / 0,31 / 0,35 / 0,38 (C1), 0,24 / 0,26 / 0,30 / 0,32 (C2); każde p = 1/4096, 12 z 12 ziaren. DWIE_LOS też spełnia ją 4 z 4 na obu ciałach (LOS / PLAN 0,28–0,46 i 0,22–0,31; LOS / JEDEN 0,37–0,58 i 0,30–0,38). DWIE_20: 2 z 4 (C1), 1 z 4 (C2).
Średnia z czterech opóźnień, DWIE_ZN / DWIE_LOS: C1 0,737 (p = 1/4096, 12 z 12), C2 0,865 (p = 0,0020, 10 z 12) — próg 0,90 spełniony na obu. Po opóźnieniach: C1 0,73 / 0,79 / 0,76 / 0,67 (każde p = 1/4096); C2 0,74 (p = 0,0005) / 0,86 (p = 0,086) / 0,98 (p = 0,37) / 0,86 (p = 0,014) — na C2 różnica wyraźna tylko przy 20 ms.
Reguła werdyktu: (1) i (2) spełnione na obu ciałach → **POTWIERDZONE**.
Opisowo: (a) koszt odporności w punkcie 20 ms: ZN / DWIE_20 1,10 (C1; gorszy w 10 z 12) i 1,13 (C2; gorszy w 7 z 12); LOS / DWIE_20 1,51 i 1,53. (b) Kanał przecięty: ZN / ZN_PRZECIETY 0,40 (C1), 0,19 (C2); LOS / ZN_PRZECIETY 0,54 i 0,22 (każde p = 1/4096) — sieć rzeczywiście korzysta z kątów z chwili klatki i wieku klatki. (c) Wobec klasyki: C1 — KLAS / ZN 0,71 (p = 1/4096, 12 z 12; przy każdym opóźnieniu 0,59–0,78), KLAS_STR / ZN 0,68; C2 — KLAS / ZN 1,08 (p = 0,50, 5 z 12), KLAS_STR / ZN 1,01 (p = 0,16) — bez różnicy; KLAS / LOS 0,52 (C1), 0,93 (C2, p = 0,001). (d) Stabilność (J na obiekcie nieruchomym, 2 → 8 kroków): C1 ZN 0,0078 → 0,0090, LOS 0,0076 → 0,0124, DWIE_20 0,0067 → 0,116; C2 ZN 0,0140 → 0,0170, LOS 0,0140 → 0,0171, DWIE_20 0,0118 → 0,308.
Koszt z góry: 4800 kroków uczenia szybkiej drogi (wsad 256, horyzont 110; 1,35 × 10^8 kroków symulacji albo modelu świata) + koszt PLAN tego samego ziarna z Iteracji 99; C2: 60 prawdziwych epizodów eksploracji na ziarno (z Iteracji 99); DWIE_ZN ma 96 (C1) / 224 (C2) wag więcej niż DWIE_LOS (1698 wobec 1602; 2470 wobec 2246). Czas uczenia na bieg (mediana, komputer dzielony): C1 ok. 55 min, C2 ok. 2 h 40 min.
Przewidywania (p z góry → wynik): F1 0,55 → TAK; F2 0,6 → TAK (0,737; 0,865); F3 0,35 → TAK (samo losowanie wystarcza do reguły przewagi); F4 0,7 → TAK (1,10; 1,13); F5 0,7 → TAK; F6 0,5 → NIE MIERZONO (DWIE_60 poza rdzeniem); F7 0,6 → TAK (C1: KLAS lepsza przy każdym opóźnieniu, p = 1/4096); F8 0,6 → NIE MIERZONO (próby po zmianie poza rdzeniem); F9 0,4 → TAK.
Co to znaczy `[INFERRED]`: (1) wynik ODRZUCONE z 99b dotyczył sieci uczonych przy jednym opóźnieniu; losowanie opóźnienia w treningu (znana, tania metoda) przywraca przewagę nad planistą i jedną siecią w całym zakresie 20–80 ms i stabilność pętli. (2) Kąty stawów z chwili klatki i wiek klatki dają ponad samo losowanie dodatkowe 26% (C1) i 13% (C2) średniego błędu; na C2 to niewiele ponad próg i wyraźne tylko przy 20 ms. (3) Odporność kosztuje 10–13% błędu w punkcie, na który była strojona sieć z Iteracji 99 (samo losowanie: ok. 50%). (4) Klasyka ze znacznikami czasu pozostaje lepsza na C1 o 29%; na C2 jest równa DWIE_ZN.
Ograniczenia: obraz syntetyczny; wiek klatki w symulacji znany dokładnie (na sprzęcie trzeba go zmierzyć — OV9281 niezmierzona); zakres 20–80 ms i stała częstość 50 klatek/s; PLAN i JEDEN uczone tylko przy 20 ms, bez losowania (w 99b prawie nieczułe na opóźnienie klatki); DWIE_60 i próby po zmianie opóźnienia niezmierzone; C2 uczony przez model świata; bieg przerwany na 47 min i wznowiony; czasy z komputera dzielonego z innymi biegami — nieporównywalne.

### 1zo. Iteracja 102 — E10: pętla „ćwicz → wynik z kotwicy → douczaj → przyjmij tylko, jeśli nie gorzej” przy pchaniu klocka (SO-ARM100 w MuJoCo; dwa klocki, 12 ziaren) — NIEROZSTRZYGNIĘTE (2026-12-10 00:42 UTC)

Kryteria: PREREG.md (Iteracja 102, commit 65f9c89); analiza `scripts/E10_analyze.py main` (napisana przed pomiarem; R1 w postaci poprawionej po pilocie — bez warunku „A1 > D1”). Wyniki `[VERIFIED: logs/E10/main_{KW,PR}_{A,B,C,CLOS,D,LOS,NEG}_s{0–11}.json (168 biegów pętli), main_*_SUFIT-D_s*.json (24), main_*_HEUR_s*.json (24); 0 błędów w logs/E10/main.log; logs/E10/analysis_main.json]`. Bieg 2026-12-09 21:56 – 2026-12-10 00:40 UTC, 8 procesów, komputer dzielony z biegiem R4; pętle 16,8 godziny pracy procesów (czas biegów sufitu nie jest zapisany w wynikach). Runda 0 = uczeń LP z E9 po 250 pchnięciach; runda = 300 pchnięć; sufit = uczeń D po 10 000 pchnięć.
**Sukces na 50 stałych celach (5 mm / 5°), wersja obowiązująca po rundach 0 / 1 / 2 / 3 (średnia z 12 ziaren):**
| | KW: 0 | 1 | 2 | 3 | PR: 0 | 1 | 2 | 3 |
|---|---|---|---|---|---|---|---|---|
| A (pełna pętla, badany) | 0,499 | 0,741 | 0,782 | 0,790 | 0,567 | 0,697 | 0,742 | 0,754 |
| D (zbiera zawsze runda 0) | 0,499 | 0,741 | 0,756 | 0,780 | 0,567 | 0,697 | 0,741 | 0,750 |
| LOS (300 losowych pchnięć na rundę) | 0,499 | 0,688 | 0,728 | 0,730 | 0,567 | 0,650 | 0,670 | 0,704 |
| B (tylko próby udane) | 0,499 | 0,692 | 0,741 | 0,770 | 0,567 | 0,631 | 0,682 | 0,716 |
| C (jak B, sędzia omylny) | 0,499 | 0,701 | 0,749 | 0,785 | 0,567 | 0,665 | 0,706 | 0,753 |
| CLOS (jak C, pomyłki losowe) | 0,499 | 0,696 | 0,754 | 0,778 | 0,567 | 0,664 | 0,713 | 0,738 |
| NEG (skutki pomieszane) | 0,499 | 0,497 | 0,497 | 0,497 | 0,567 | 0,567 | 0,567 | 0,567 |
HEUR (reguła bez uczenia): KW 0,604, PR 0,346. SUFIT (D po 10 000 pchnięć): KW 0,847, PR 0,838. Luka (SUFIT − runda 0): KW 0,348, PR 0,271.
Kryteria rund (odsetek luki zamknięty przez A w rundach 1 / 2 / 3: KW 69,6% / 11,8% / 2,4%; PR 48,0% / 16,6% / 4,6%): R1 (≥ 30% luki, p < 0,01) — KW TAK (+0,242, p = 0,0002), PR TAK (+0,130, p = 0,0002). R2 (≥ 15% luki, p < 0,01) — KW NIE (+0,041 przy progu 0,052; sam przyrost > 0 z p = 0,0020), PR TAK (+0,045 przy progu 0,041, p = 0,0059). R3 (A3 ≥ A2) — TAK na obu (+0,008, +0,012). Plateau (przyrost < 5% luki): pętla staje po rundzie 2 na obu ciałach (także według progu pomocniczego 2 p.p.). A3 − D3: KW +0,011 (p = 0,22), PR +0,004 (p = 0,38) — nie. A3 − LOS3: KW +0,061 (p = 0,0037), PR +0,050 (p = 0,0081) — tak. A3 − HEUR: +0,187 i +0,408 (p = 0,0002).
Reguła werdyktu: POTWIERDZONE wymaga R1, R2, A3 ≥ A2 i A3 > D3 (p < 0,01) na obu — R2 nie na KW, A3 > D3 na żadnym. ODRZUCONE wymaga, by pętla stawała po najwyżej jednej rundzie albo by A3 nie było wyżej ani od D3, ani od LOS3 — runda 2 daje 11,8% / 16,6% luki, a A3 > LOS3 na obu. → **NIEROZSTRZYGNIĘTE**.
Osobne pytania: (a) porażki jako dane: A3 − B3 KW +0,021, PR +0,038 — próg 10 p.p. niespełniony; w rundzie 1 A − B +0,049 (p = 0,0042) i +0,066 (p = 0,0054). (b) Omylny sędzia: B3 − C3 KW −0,016, PR −0,037 (C wyżej niż B); próg 5 p.p. niespełniony, różnica nie rośnie od rundy 1 do 3 ((B3 − C3) − (B1 − C1) −0,006 i −0,003). CLOS − C: −0,007 / −0,015 w rundzie 3. (c) NEG: bramka przyjęła kandydata rundy 1 w 1 z 12 ziaren (KW) i 0 z 12 (PR); wynik NEG po 3 rundach = runda 0 (−0,001; 0,000); kandydaci bez bramki: KW 0,357 / 0,229 / 0,148, PR 0,242 / 0,144 / 0,109.
Alarmy i zatrzymania: KW — żaden. PR — alarm pokrycia zatrzymał pętlę A w 1 ziarnie (ziarno 8, runda 3), B w 1 (ziarno 0, runda 3), NEG w 2 (ziarna 0 i 4); w D alarm pokrycia odnotowany w rundach 2 i 3 (D nie jest zatrzymywany). Regresja A na 30 łatwych celach: brak (sukces na łatwych rośnie: KW 0,536 → 0,742 / 0,783 / 0,817; PR 0,603 → 0,742 / 0,742 / 0,736). Pokrycie stołu przez pchnięcia A nie spada (KW 0,198 / 0,237 / 0,247; PR 0,221 / 0,234 / 0,235; LOS 0,33 / 0,32).
Opisowo, NIEZAREJESTROWANE `[VERIFIED: logs/E10/dodatkowe_main.json, scripts/E10_dodatkowe.py]`: (1) odsetek luki zamknięty po 3 rundach: KW A 84%, D 81%, C 82%, CLOS 80%, B 78%, LOS 66%; PR A 69%, D 68%, C 69%, CLOS 63%, B 55%, LOS 51%. (2) SUFIT − A3: KW +0,056 (p = 0,0005), PR +0,084 (p = 0,0002). (3) D3 − LOS3: KW +0,050 (p = 0,0020, 10 z 12), PR +0,046 (p = 0,0005, 11 z 12). (4) A3 − B3 > 0: KW p = 0,026 (8 z 12), PR p = 0,0039 (9 z 12). C3 − B3 > 0: KW +0,016 (p = 0,061), PR +0,037 (p = 0,013). A3 − C3: +0,005 (p = 0,26), +0,001 (p = 0,49). (5) Bramka w A: przyjęła 75% / 83% kandydatów w rundach 2 / 3 (KW) i 75% / 75% (PR); wynik końcowy z bramką minus bez bramki: KW −0,003, PR −0,013, w żadnym z 12 ziaren bramka nie poprawiła wyniku testowego. (6) Sukces ćwiczeń według sędziego w rundach 1 / 2 / 3: A 0,63 / 0,90 / 0,93 (KW), 0,70 / 0,88 / 0,91 (PR); D 0,63 / 0,58 / 0,63 i 0,70 / 0,74 / 0,72. (7) Wielkość puli po 3 rundach: A, D, LOS ok. 1150; C 947 / 959; B 844 / 829. (8) Odchylenie między ziarnami wyniku A po rundzie 3: 0,027 (KW), 0,029 (PR).
Koszt z góry: 250 pchnięć rundy 0 (z E9) + 900 pchnięć pętli na ucznia (A, B, C, CLOS, D, LOS, NEG); SUFIT 10 000 pchnięć; HEUR 0. Kroki uczenia: runda 0 — 10 × 300; każda runda — 300 × (nowe pchnięcia / 25), od wag rundy 0, na całej puli.
Przewidywania (p z góry → wynik): P1 0,3 → TAK (według poprawionego R1; przewidywanie pisane dla postaci z „A1 > D1”); P2 0,6 → TAK; P3 0,75 → TAK; P4 0,7 → TAK (staje po rundzie 2 na obu); P5 0,15 → NIE; P6 0,2 → TAK; P7 0,05 → NIE; P8 0,25 → NIE (znak odwrotny); P9 0,15 → NIE; P10 0,9 → TAK; P11 0,05 → NIE; P12 0,45 → NIE; P13 0,85 → TAK; P14 0,85 → TAK; P15 0,2 → NIE (KW 11,8% luki); P16 0,75 → TAK (0,348; 0,271).
Co to znaczy `[INFERRED]`: (1) pętla daje duży zysk w rundzie 1 i mniejszy w rundzie 2, a w rundzie 3 praktycznie staje; po 900 pchnięciach pętli zostaje 5,6 / 8,4 p.p. do ucznia po 10 000 pchnięć. (2) To, co wyróżnia pętlę — kolejne dane zbiera ulepszona wersja — nie daje mierzalnie więcej niż te same 900 pchnięć ćwiczeń do celów zebrane przez wersję z rundy 0 (A3 − D3 +0,011 / +0,004). Liczy się ćwiczenie do celów zamiast losowej zabawy (D − LOS ok. +0,05; A − LOS +0,05–0,06). (3) Uczenie tylko z prób udanych jest gorsze o 2–4 p.p. po 3 rundach (wyraźnie na PR), daleko od progu 10 p.p.; omylny sędzia nie kosztuje — C nie jest niżej od B (dodatkowe „prawie udane” próby to więcej danych). (4) Bramka chroni przed złymi danymi (NEG zostaje na poziomie rundy 0 zamiast spaść do 0,15 / 0,11), ale przy zwykłych danych ani razu nie poprawiła wyniku końcowego i kosztuje 0,3 / 1,3 p.p.
Ograniczenia: tylko symulacja; kotwica = stan z symulatora z szumem pomiaru; uczeń to model w przód + przeszukanie, więc „tylko sukcesy” to filtr danych, nie inna reguła uczenia; trzy rundy po 300 pchnięć, jedna wielkość rundy; każda runda douczana od wag rundy 0 tą samą liczbą kroków na pchnięcie; sufit to uczeń tej samej budowy po 10 000 pchnięć, nie granica zadania, a jego wybór (D) oparty na 2 ziarnach pilota; progi alarmów z 8 ziaren pilota; bramka i alarmy nie działają w D i LOS; zabezpieczenie „do uczenia weszły wszystkie zapisane pchnięcia” nie jest jeszcze dodane w E10; czasy z komputera dzielonego — nieporównywalne.

### 1zp. Iteracja 103 — R4: po zmianie tarcia podkładki przy pchaniu klocka — pięć modeli wobec korekty na zamrożonym modelu i wobec jednego modelu (SO-ARM100 w MuJoCo; dwa klocki, 12 ziaren) — POTWIERDZONE według zapisanej reguły; przewaga to głównie wyższy poziom pięciu modeli, nie szybszy powrót (2026-12-10 01:30 UTC)

Kryteria: PREREG.md (Iteracja 103, commit eac6365; bez zmian po pilocie); analiza `scripts/R4_analyze.py main` (napisana przed pilotem). Wyniki `[VERIFIED: logs/R4/main_{KW,PR}_z{0.5,2.0}_{8 uczniów}_s{0–11}.json (384 biegi), logs/R4/dod-E{3,10}_*_C_PIEC_s0.json (8), 0 błędów w logs/R4/main.log, logs/R4/analysis_main.json]`. Bieg 2026-12-09 23:08 – 2026-12-10 01:27 UTC, 4 procesy, komputer dzielony z biegiem E10 do 00:40; 8,5 godziny pracy procesów. Budżet po zmianie: 300 prawdziwych pchnięć; potem 50 pchnięć po powrocie na starą podkładkę.
**Sukces na 50 stałych celach (5 mm / 5°): przed zmianą / zaraz po / po 300 pchnięciach, i pole pod krzywą po zmianie (średnia z 12 ziaren):**
| | KW ×0,5 | pole | KW ×2 | pole | PR ×0,5 | pole | PR ×2 | pole |
|---|---|---|---|---|---|---|---|---|
| C_PIEC (badany) | 0,785 / 0,762 / 0,822 | 0,797 | 0,785 / 0,532 / 0,543 | 0,542 | 0,743 / 0,707 / 0,737 | 0,732 | 0,743 / 0,732 / 0,742 | 0,732 |
| C_LOS (ćwiczenia losowe) | 0,785 / 0,762 / 0,805 | 0,795 | 0,785 / 0,532 / 0,513 | 0,545 | 0,743 / 0,707 / 0,713 | 0,717 | 0,743 / 0,732 / 0,725 | 0,717 |
| C_SZUM (wybór po przewidzianym szumie) | 0,785 / 0,762 / 0,767 | 0,767 | 0,785 / 0,532 / 0,525 | 0,523 | 0,743 / 0,707 / 0,727 | 0,720 | 0,743 / 0,732 / 0,708 | 0,729 |
| B_JEDEN (jedna sieć) | 0,752 / 0,757 / 0,772 | 0,738 | 0,752 / 0,480 / 0,515 | 0,501 | 0,597 / 0,603 / 0,613 | 0,593 | 0,597 / 0,553 / 0,643 | 0,606 |
| BK_ZAMR (zamrożona sieć + korekta; na PR K = 0) | 0,775 / 0,767 / 0,742 | 0,743 | 0,775 / 0,503 / 0,463 | 0,482 | 0,597 / 0,603 / 0,587 | 0,593 | 0,597 / 0,553 / 0,585 | 0,579 |
| A_KOREKTA (reguła + korekta) | 0,663 / 0,622 / 0,623 | 0,611 | 0,663 / 0,453 / 0,463 | 0,442 | 0,440 / 0,392 / 0,382 | 0,405 | 0,440 / 0,472 / 0,448 | 0,486 |
| A0_HEUR (reguła) | 0,588 / 0,588 / 0,587 | 0,595 | 0,588 / 0,452 / 0,447 | 0,443 | 0,335 / 0,310 / 0,395 | 0,336 | 0,335 / 0,373 / 0,352 | 0,370 |
| POMIESZANE (kontrola) | 0,785 / 0,762 / 0,727 | 0,740 | 0,785 / 0,532 / 0,445 | 0,499 | 0,743 / 0,707 / 0,650 | 0,675 | 0,743 / 0,732 / 0,692 | 0,691 |
Reguła werdyktu (pole, średnia z obu zmian, pary po ziarnie): C_PIEC − BK_ZAMR: KW +0,057 (p = 0,0005, 11 z 12), PR +0,146 (p = 0,0002, 12 z 12) — próg 0,05 spełniony na obu. C_PIEC − B_JEDEN: KW +0,050 (p = 0,0005, 11 z 12), PR +0,133 (p = 0,0002, 12 z 12) — próg 0,03 spełniony na obu. → **POTWIERDZONE**. Obok: C_PIEC − A_KOREKTA +0,143 / +0,286 (p = 0,0002) — też spełnia.
**Odczyt (uwaga (a) zapisana w prerejestracji), opis NIEZAREJESTROWANY `[VERIFIED: logs/R4/dodatkowe_main.json, scripts/R4_dodatkowe.py]`:** pięć sieci jest lepszych już PRZED zmianą — KW 0,785 wobec 0,775 (BK) i 0,752 (B); PR 0,743 wobec 0,597 i 0,597. Pole liczone względem własnego poziomu sprzed zmiany: C_PIEC − BK_ZAMR KW +0,047 (p = 0,026, 10 z 12), PR −0,001 (p = 0,51); C_PIEC − B_JEDEN KW +0,016 (p = 0,22), PR −0,014 (p = 0,79). Zysk od oceny 0 do 300: C_PIEC KW +0,036 (p = 0,034), PR +0,020 (p = 0,16); B_JEDEN +0,025 (p = 0,11), +0,050 (p = 0,0020); BK_ZAMR −0,033, +0,007; C_PIEC − BK_ZAMR +0,068 (p = 0,0042), +0,013 (p = 0,32); C_PIEC − B_JEDEN +0,011 (p = 0,30), −0,030 (p = 0,89). Czyli: wyższa krzywa pięciu sieci po zmianie to na PR w całości przewaga sprzed zmiany, a na KW w większości; szybszego powrotu do własnego poziomu nie widać.
Wielkość zakłócenia: spadek sukcesu C zaraz po zmianie (średnia z obu zmian) KW 0,138 (p = 0,0002), PR 0,024 (p = 0,15) — na PR zmiana tarcia prawie nie szkodzi (×0,5: 0,743 → 0,707; ×2: 0,743 → 0,732), więc PR słabo sprawdza powrót po zmianie. KW ×2: spadek 0,785 → 0,532 i brak powrotu u kogokolwiek — po 300 pchnięciach C_PIEC 0,543, B_JEDEN 0,515, BK_ZAMR 0,463; odzyskało 0,9 własnego poziomu: 0 z 12 u C_PIEC, B_JEDEN, BK_ZAMR, C_SZUM, A_KOREKTA, 1 z 12 u C_LOS i POMIESZANE, 3 z 12 u A0_HEUR (mediana None). KW ×0,5 i PR: mediana pchnięć do odzyskania 0–10 (większość ziaren nie spadła poniżej 0,9 własnego poziomu); C_PIEC odzyskał w 11 / 12 / 12 z 12 (KW ×0,5 / PR ×0,5 / PR ×2), mediana 0 / 0 / 7,5.
Wybór pchnięć ćwiczebnych: C_PIEC − C_LOS KW −0,000 (p = 0,52), PR +0,015 (p = 0,047) — wybór po rozbieżności nie bije losowych ćwiczeń. **Wybór po przewidzianym szumie (pytanie użytkownika):** C_SZUM − C_PIEC KW −0,025 (C_SZUM wyżej w 2 z 12), PR −0,007 (4 z 12); C_SZUM − C_LOS KW −0,025 (3 z 12), PR +0,008 (p = 0,10); C_SZUM − BK_ZAMR +0,033 (p = 0,0017), +0,139 (p = 0,0002). Wybór po przewidzianym szumie nie daje nic ponad rozbieżność ani ponad losowe ćwiczenia; na KW jest od obu gorszy o 2,5 p.p. Średni błąd modelu na wybranych pchnięciach: C_SZUM 9–15 mm, C_LOS 6–10 mm, C_PIEC 5–7 mm — reguła szumu wybiera pchnięcia najtrudniejsze do przewidzenia.
Pozostałe: BK_ZAMR − A_KOREKTA +0,086 / +0,140 (p = 0,0002); A_KOREKTA − A0_HEUR KW +0,008 (p = 0,10), PR +0,093 (p = 0,0002); B_JEDEN − BK_ZAMR +0,008 (p = 0,19), +0,013 (p = 0,024); C_LOS − B_JEDEN +0,050 (p = 0,0005), +0,117 (p = 0,0002). Kontrola: C_PIEC − POMIESZANE +0,050 (p = 0,0002), +0,049 (p = 0,0012); POMIESZANE traci od oceny 0 do 300: −0,061 (0 z 12 na plus), −0,048. Powrót na starą podkładkę: C_PIEC bez straty (przed − zaraz po powrocie: −0,008, −0,024); POMIESZANE +0,040 (p = 0,085), +0,065 (p = 0,0071). Zgodne pomyłki pięciu sieci w pierwszych 25 pchnięciach po zmianie (odsetek największych 10% błędów poprzedzonych niską rozbieżnością, C_PIEC): KW 0,64 / 0,53, PR 0,47 / 0,53; korelacja rang błędu z przewidzianym szumem wobec rozbieżności (C_LOS, całe 300): KW 0,61 wobec 0,32 i 0,59 wobec 0,26; PR 0,46 wobec 0,24 i 0,42 wobec 0,22.
Dodatek, JEDNO ziarno (0) — tylko sprawdzenie działania, bez wniosków o tendencji: pole C z 3 / 5 / 10 sieciami: KW ×0,5 0,809 / 0,793 / 0,800; KW ×2 0,541 / 0,548 / 0,534; PR ×0,5 0,677 / 0,786 / 0,787; PR ×2 0,725 / 0,733 / 0,794.
Koszt z góry: uczniowie z modelem — 2000 prawdziwych pchnięć (dane ucznia L z E9) i 24 000 kroków uczenia; A_KOREKTA i A0_HEUR — 0. Po zmianie: 300 + 50 pchnięć ćwiczebnych i 60 kroków uczenia na 5 pchnięć u B_JEDEN, C_PIEC, C_LOS, C_SZUM, POMIESZANE; BK_ZAMR i reguły nie ćwiczą (ich „pchnięcia po zmianie” to tylko oceny).
Przewidywania (p z góry → wynik): P1 0,07 → TAK; P2 0,75 → TAK; P3 0,2 → TAK; P4 0,1 → NIE; P5 0,25 → TAK; P6 0,35 → NIE (KW p = 0,10); P7 0,4 → NIE (≥ 5 p.p. tylko przy KW ×2); P8 0,6 → NIE (KW ×2: nikt); P9 0,7 → TAK; P10 0,25 → NIE (brak straty); P11 0,6 → TAK (0,47–0,64); P12 0,6 → TAK; P13 0,07 → NIE; P14 0,07 → NIE; P15 0,4 → NIE. Najbardziej chybione: P1, P3, P5 (werdykt i oba progi oceniałem na 7–25%) oraz P15.
Co to znaczy `[INFERRED]`: (1) po zmianie tarcia uczeń z pięcioma sieciami ma wyższą krzywą sukcesu niż zamrożony model z korektą, jeden model i reguła z korektą — reguła zapisana z góry jest spełniona. (2) Ta przewaga to głównie lepszy model wyjściowy (pięć sieci jest lepszych także bez żadnej zmiany), a nie szybsze uczenie się po zmianie: względem własnego poziomu sprzed zmiany różnic nie ma na PR, a na KW jest +0,047 bez progu pewności. Miara „pole pod krzywą” nie rozdziela tych dwóch rzeczy — to wada projektu, zapisana przed biegiem. (3) W 300 pchnięć nikt nie nauczył się nowej podkładki przy tarciu ×2 na KW; nie wiadomo, czy to za mało pchnięć, czy nowa podkładka jest po prostu trudniejsza. (4) Sposób wyboru pchnięć ćwiczebnych (rozbieżność, przewidziany szum, losowo) nie ma mierzalnego znaczenia; wybór po szumie jest najgorszy z trzech na KW. (5) Prosta korekta o ostatni błąd prawie nic nie daje: na zamrożonym modelu strojenie wybrało na PR brak korekty, a reguła z korektą jest lepsza od reguły bez korekty tylko na PR.
Ograniczenia: tylko symulacja; jedna zmiana (tarcie ×0,5 / ×2), a na PR zakłócenie prawie zerowe; miara nie rozdziela poziomu sprzed zmiany od adaptacji; B_JEDEN i BK_ZAMR to jedna sieć z tych samych danych, C to pięć — „jeden model tej samej wielkości” ma tu pięć razy mniej wag; BK_ZAMR na PR ma K = 0; brak odniesienia „uczeń od zera na nowej podkładce”; ustawienia strojone na 2 ziarnach przy płaskich różnicach; 300 pchnięć po zmianie; dodatek z 3 i 10 sieciami na jednym ziarnie; czasy z komputera dzielonego.

**Dopisek do 1zp — Iteracja 103b: dokładka „uczeń od zera na nowej podkładce” (KW, tarcie ×2; 2026-12-10 06:09 UTC; prerejestracja 8a04ea5; `scripts/R4_od_zera.py`, `logs/R4/odzera_KW_z2.0_s*.json`, `logs/R4/analysis_odzera_KW_z2.0.json`; 12 ziaren, 0 błędów) [VERIFIED]:** ten sam uczeń L co w E9 (2000 losowych pchnięć, te same ustawienia uczenia), ale od pierwszego pchnięcia na nowej podkładce, oceniony na tych samych 50 celach R4: **pięć sieci 0,448, jedna sieć 0,407** (ziarna 0,38–0,54 i 0,24–0,54). Uczniowie R4 na tej samej podkładce: C_PIEC 0,785 przed zmianą → 0,532 zaraz po → 0,543 po 300 pchnięciach; B_JEDEN 0,752 → 0,480 → 0,515. Różnica par „od zera − po 300”: −0,095 (pięć sieci wobec C_PIEC; 1 z 12 ziaren na plus; p dwustronne 0,0015) i −0,108 (jedna sieć wobec B_JEDEN; 3 z 12; p dwustronne 0,046). **Odczyt według reguły zapisanej przed biegiem: „sufit podkładki”** (od zera − po 300 ≤ 0,05) w obu parach. Obok (opisowo, poza regułą): od zera wypada też niżej niż model ze starej podkładki użyty na nowej BEZ żadnej nauki (−0,083, p dwustronne 0,0098 dla pięciu sieci; −0,073, p = 0,083 dla jednej); ocena własna E9 tego samego ucznia po 2000 pchnięciach: 0,453 na nowej podkładce wobec 0,775 na starej (próg 5 mm / 5°), przy progu 15 mm / 15°: 0,727 wobec 0,965; błąd modelu na odłożonych pchnięciach 8,4 mm wobec 5,3 mm. `[INFERRED]`: (1) przy tarciu ×2 kwadrat jest dla tej metody po prostu trudniejszy — 0,54 po zmianie to nie nieudany powrót do formy, tylko okolice tego, co ta metoda tam osiąga; próg „0,9 własnego poziomu sprzed zmiany” był na tej podkładce nieosiągalny dla nikogo; (2) dane ze starej podkładki pomagają na nowej bardziej niż 2000 pchnięć od zera na nowej. Ograniczenia: jeden klocek, jedna zmiana; uczeń od zera z losowych pchnięć — to punkt odniesienia, nie górna granica (więcej pchnięć albo inny wybór prób mogłyby dać więcej); werdykt R4 bez zmian.

### 1zq. Iteracja 105 — Pracownia, etap 0 (gra tekstowa „ukryte prawo na planszy 3×3”, bez modelu językowego): gra w tej postaci jest za łatwa dla ucznia znającego gramatykę; test „ślepego” i test antyasekuracyjny NIE przechodzą (2026-12-10 08:24 UTC)

Prerejestracja reguł odczytu: 821e057. Kod `src/sim/pracownia.py`, `scripts/PRAC_E0.py`, `scripts/PRAC_E0_analyze.py`; wyniki `logs/PRAC/main_tau0.1_s0..11.json`, `logs/PRAC/generator.json`, `logs/PRAC/losowy_symulacja.json`, `logs/PRAC/analysis_e0.json`. 12 ziaren, 2376 sesji (396 par praw A→B × 6 uczniów), 0 błędów; ok. 51 s na ziarno na jednym rdzeniu; 0 USD. Etap 0 nie ma werdyktu o tezie.

**Przestrzeń praw [VERIFIED]:** 268 różnych literałów (atomy: STAŁE 3, RÓŻNE 2, KOLEJNOŚĆ 10, LICZBA 41, MIEJSCE 27, ODWZOROWANIE 4, WARUNEK 52, plus negacje). Zapisów formuła × zakres: 804 (głębokość 1), 214 668 (2), 76 135 584 (3). Różnych tablic prawdy: 268 i 49 984, czyli 804 i 149 952 praw z zakresem. Grywalnych (generator trzy razy z rzędu znajduje rundę z 2–6 poprawnymi wypełnieniami): głębokość 1 — wiersz 10, kolumna 70, plansza 16; głębokość 2 — 4230, 14 776, 3895; razem 22 997 (14,49 bita). Głębokość 3 nie rozegrana.

**Uczniowie, prawa z G, próby do kryterium (3 trafienia z rzędu; minimum 3) [VERIFIED]:** BAYES_EIG średnio 3,72 (głębokość 1: 3,14; głębokość 2: 4,29; maks. 7), w 57,5% sesji trafia od pierwszej próby; WYCZERPUJACY 3,78 (3,15 / 4,41; maks. 8); żadna sesja cenzurowana. BAYES_MAP identyczny z BAYES_EIG co do próby (pole − pole = 0,000; uczeń z progiem tau = 0,1 nie zadał ani jednego pytania). Bez wiedzy o regule „2–6 poprawnych wypełnień”: BAYES_EIG 5,39 (3,79 / 7,00; maks. 15), WYCZERPUJACY 6,42 (4,01 / 8,84; maks. 22); różnice pola wobec wersji z wiedzą +0,056 i +0,088 (12 z 12 ziaren, p dwustronne 0,0005). BAYES_EIG − WYCZERPUJACY: +0,002 (8 z 12, p = 0,086).

**Testy generatora (próbka 186 praw z G i 9 z G⁺, po 20 rund) [VERIFIED]:** (1) LOSOWY: dokładna szansa kryterium w 30 próbach najwyżej 4,7·10⁻⁵ (< 10⁻⁴) — PRZECHODZI; symulacja przez kod sesji: 1 na 20 000. (2) Każda runda ma ≥ 2 różne poprawne wypełnienia — PRZECHODZI. (3) SLEPY (sam zapas, bez przykładów, bez pamięci lamp): trafia w 0,159–0,475 prób zależnie od komórki (średnio 0,29 na G) wobec 0,011–0,012 losowego — NIE PRZECHODZI (próg: ≤ 2 × losowy). (4) Antyasekuracyjny na rundzie: jedno wypełnienie spełnia > 1/2 praw zgodnych z rundą w 0,167–0,590 rund (średnio 27,5%; próg < 5%) — NIE PRZECHODZI; na uczniach: BAYES_EIG − BAYES_MAP = 0,000 (próg ≥ 0,02) — NIE PRZECHODZI. Po pierwszej rundzie zostaje średnio 517–931 praw z 22 997.

**G⁺ (LUSTRO_KOL, SASIEDNIE; 36 sesji) [VERIFIED]:** cenzurowane 44% (BAYES_EIG) i 47% (WYCZERPUJACY) — poniżej progu 50%, więc według reguły G⁺ NIE jest „poza zasięgiem gramatyki”. `[INFERRED]`: to skutek przecieku z zapasu (uczeń po każdej sprzeczności zaczyna od nowa i zgaduje z rundy), nie odkrycia prawa.

**Zmiana prawa [VERIFIED]:** na prawie B po prawie z G: BAYES_EIG 3,91 próby, bez priora zmiany 4,36; perseweracje 0,028 i 0,067 na prawo (w 2,2% i 5,6% sesji); różnica pola +0,015 (12 z 12, p = 0,0005).

**Test nowości rodzin [VERIFIED]:** kompresja wspólna / osobna 0,988–1,008 dla każdej rodziny (test nic nie rozróżnia). Atomy wyrażalne formułą głębokości ≤ 2 z literałów pozostałych rodzin: STAŁE, RÓŻNE, ODWZOROWANIE, WARUNEK — 100%; MIEJSCE 33%, LICZBA 27%, KOLEJNOŚĆ 20%.

**Warstwy (rotacja 0):** grywalnych praw: trening 2769, T1 4375, T2 7004, T3a 759, T4 1875, walidacyjne 6215; dla uczniów znających G warstwy są płaskie (BAYES_EIG 3,45–4,33 próby).

Przewidywania (p z góry → wynik): P1 0,9 → TAK; P2 0,35 → NIE; P3 0,1 → NIE; P4 0,9 → TAK; P5 0,5 → NIE; P6 0,6 → TAK; P7 0,7 → TAK.

Co to znaczy `[INFERRED]`: (1) w tej postaci gra mierzy głównie znajomość gramatyki i reguły generatora — sufit 3–4 prób osiąga przegląd po kolei, więc porównania z modelem językowym i mózgiem nie miałyby rozdzielczości; (2) zapas dobierany pod prawo (2–6 poprawnych wypełnień) jest głównym przeciekiem; (3) ruch-pytanie w obecnej definicji (trójka z zapasu) nie daje nic ponad próbę. Ograniczenia: głębokość 3 nie rozegrana; ukryta masa nieużywana przez prawa; brak trudnych negatywów, kanału nauczyciela i Lampy przyczyn; „grywalność” i prior uczniów zależą od reguły 2–6; błąd w teście SLEPEGO (tryb eig zamiast map) poprawiony po pierwszym odczycie — liczby przed (`logs/PRAC/generator_v1_slepy_eig.json`) i po różnią się w trzecim miejscu; jedno uodpornienie generatora (ponowne podejście, gdy runda się nie uda) dodane po biegu — 60 z 60 sprawdzonych sesji daje identyczne wyniki. Propozycja: wersja 0b (zapas neutralny, jeden wiersz przykładu, pytanie z pełnego zestawu typów, głębokość 3, rotacja tylko po rodzinach naprawdę osobnych) przed jakimkolwiek wydatkiem na tokeny — czeka na decyzję użytkownika.

## 2. Literatura: co zmierzone, co szacowane, co obalone (stan XII 2026)

### 2.1 LLM od zera: algorytmika i dane — `llm_algorytmika_dane.md`
- modded-nanogpt: rekord #92 to 0,665 min na 8×H100 przy <330 M tokenów wobec 45 min i 10 B tokenów; rozkład: ≥30× mniej tokenów × ≤2,2× przepustowości. Rekord #92 opiera się m.in. na haszowanej tablicy n-gramów (84,6 M wierszy) i nie ma niezależnej weryfikacji. Brak oficjalnych wyników na jednym małym GPU; jedyna replikacja (2×RTX 4090) dała 3,2×. `[REPORTED]`
- Optymalizatory: w uczciwie strojonych porównaniach Muon/SOAP dają ~1,4× przy 0,1 B parametrów i ~1,1× przy 1,2 B; zwykły Muon jest słaby przy małych batchach. Zysk rzędu wielkości z samego optymalizatora nie ma pokrycia. `[REPORTED]`
- BabyLM: wygrywają zmiany celu i architektury; curricula zawodzą trzy edycje z rzędu; po wprowadzeniu limitu ekspozycji (2025) zwycięzcy praktycznie nie pobili baseline'u. `[REPORTED]`
- Modele bajtowe: hierarchiczne (SpaceByte, BLT, H-Net) dorównują BPE przy równych FLOPs; płaskie są wyraźnie gorsze (MambaByte 0,845 vs BPE 0,756 BPB). `[REPORTED]`
- Rekurencja wag na języku: przy równych FLOPs przegrywa ze stosem (jedna rekurencja warta ~r^0,46 bloku; pętlowy 410 M ma jakość modelu 580 M przy koszcie treningu modelu 1 B). HRM/TRM nie mają eksperymentów językowych; niezależne analizy przypisują ich wyniki ARC głównie augmentacji i pętli doskonalenia. `[REPORTED]`
- Curriculum i selekcja danych: nic nie daje >2× mniej tokenów w uczciwym porównaniu od zera. `[REPORTED]`
- mini-AGI: zapomina wspólny pień, nie eksperci; pomaga 10× niższy LR pnia (97,3% retencji) albo przeplatanie danych; liczby samoraportowane. `[REPORTED]`

### 2.2 Fizyka obliczeń i energia — `fizyka_energia_niskobitowe.md`
- Tabela energii 7 nm (Jouppi 2021, TPUv4i): add INT8 0,007 pJ, mul INT8 0,07, add/mul FP16 0,16/0,34, FP32 0,38/1,31; dostęp 64-bitowy: SRAM 1 MB 14 pJ, HBM2 250–450 pJ, DDR 1300 pJ. Logika staniała 2,4–4,3× względem 45 nm, SRAM tylko 1,3–2,4×. `[REPORTED]`
- „71,4× mniej energii” z BitNet b1.58 = (0,16 + 0,34) / 0,007, czyli sama arytmetyka bez pamięci. `[REPORTED]` Jedna 16-bitowa waga z HBM kosztuje tyle co 200–350 MAC-ów BF16. `[REPORTED, przeliczenie wątku]`
- BitNet: jakość dorównuje FP dopiero przy ≥3–7 B parametrów i ≥100 mld tokenów; TriLM 3,9 B ≈ FloatLM 1,1 B w stracie (3,5× więcej parametrów, ~1,7× mniej bitów); małe modele potrzebują ~2× szerszych warstw. Energia jest wszędzie szacowana; trening zawsze z wagami ukrytymi FP i nikt nie raportuje jego kosztu. `[REPORTED]`
- Rzadki trening (RigL, SET): oszczędności to FLOPs analityczne; nieustrukturyzowana rzadkość nie przyspiesza na GPU; brak pomiarów energii. `[REPORTED]`
- FP8 w treningu: jedyna technika z solidnymi pomiarami od zera (+21% do +75% szybkości, −28% do −39% pamięci); zysk ≤2×. `[REPORTED]`
- SNN / analog / optyka: brak pomiarów energii treningu w istotnej skali; liczby 10^4–10^5× to projekcje. `[REPORTED]`

### 2.3 Robotyka od zera — `robotyka_modele_swiata.md`
- VLA: OpenVLA 7 B, 970 tys. epizodów, 21 500 A100-godzin, ~6 Hz; pi0 3,3 B, >10 tys. h danych; LIBERO-PRO i LIBERO-Plus pokazują spadki z >90% do 0–30% przy perturbacjach. `[REPORTED]`
- Modele świata od zera: DayDreamer — A1 chodzi po ~1 h, pick-and-place po 8–10 h; EfficientZero V2 4,7×10^7 FLOPs na decyzję wobec 3,6×10^10 dla TD-MPC2; LeWorldModel 15 M parametrów, tylko symulacja. `[REPORTED]`
- JEPA: V-JEPA 2-AC używa <62 h danych robota, ale enkoder trenowano na >1 mln h wideo, a planowanie trwa ~16 s na akcję. `[REPORTED]`
- Imitacja od zera: ACT 50 demonstracji; ekwiwariancja (EquiDiff) 20–60 demonstracji przy 80–95% sukcesu. `[REPORTED]`
- NCP: 19 neuronów, ale głowa CNN to ~97% z 233 139 parametrów systemu; brak niezależnej replikacji w sterowaniu. `[REPORTED]`
- Pętla zamknięta na sprzęcie: HIL-SERL 100% w 1–2,5 h; SPI-Active ~40 s aktywnie dobranych danych zmniejsza błąd o 42–63%. `[REPORTED]`
- Neuromorfika: Loihi 7–27 µJ na inferencję przy 200 Hz, ale ręcznie strojony PI śledził lepiej; moc jałowa ~0,9 W. `[REPORTED]`

### 2.4 Reguły bez backpropu — `reguly_lokalne_bez_backpropu.md`
- Predictive coding: dorównuje BP tylko do ~5–7 warstw; T ≈ 4–24 iteracji; epoka 3,3–7,2× dłuższa niż BP. Warm-start w strumieniu: jeden pomiar (50 zamiast 100 iteracji na klatkę), daleko od 1–2. `[REPORTED]`
- Equilibrium propagation: ImageNet osiągnięty, ale ~12× wolniej niż BP na A100. Forward-Forward: Transformer 124 M perplexity 258 vs 28. DFA na LM: 52,0 vs 29,8. Forward gradient GPT 16 M: gorszy niż bigram. `[REPORTED]`
- Uczenie blokowe (backprop wewnątrz 2–4 bloków) to jedyna rodzina bliska BP w dużej skali: perplexity 21,57 vs 20,93 przy pamięci 0,38–0,89× BP. `[REPORTED]`
- Żadna reguła bez backpropu nie wytrenowała od zera LM porównywalnego z małym GPT. `[REPORTED]`

### 2.5 Wniosek przekrojowy z literatury `[INFERRED]`
Zmierzone zyski rzędu wielkości w treningu od zera dotyczą dziś głównie liczby tokenów w speedrunach (architektura + optymalizator + inżynieria) oraz danych w robotyce (modele świata, RL w pętli zamkniętej, ekwiwariancja). Energia treningu nie ma ani jednego zmierzonego zysku rzędu wielkości: wagi ternarne przenoszą koszt z wnioskowania na trening, rzadkość daje FLOPs zamiast dżuli, neuromorfika i analog nie mają pomiarów w skali. Wspólna bariera to pamięć i ruch danych.

### 2.6 Uzupełnienie 2026-12-02: tablice n-gramów w literaturze z 2026 r. (Lacuna; czytane streszczenia, nie pełne teksty)

Mechanizm z Iteracji 6–28 (haszowane osadzenia n-gramów dodawane do wejścia) nie jest nowy — jest aktywną linią badań i według streszczeń działa w dużej skali. Wszystko poniżej `[REPORTED]` ze streszczeń Lacuny; nazw modeli i liczb nie weryfikowałem w pełnych tekstach.

| Praca | Co podaje | Znaczenie dla tej pętli |
|---|---|---|
| „Scaling Embeddings Outperforms Scaling Experts in Language Models” (arXiv 2601.21204) https://lacuna.tiptreesystems.com/work/scaling-embeddings-outperforms-scaling-experts-in-language | model 68,5 mld parametrów (~3 mld aktywnych), ponad 30 mld w osadzeniach n-gramów, 11 bln tokenów; zysk nad równoważnym MoE; osadzenia n-gramów działają lepiej w modelach szerokich niż głębokich; powyżej 50% budżetu parametrów w tablicach jakość spada; potrzebne wzmocnienie sygnału osadzeń (×√D albo norma) | mechanizm przenosi się na skalę produkcyjną; „szeroko, nie głęboko” zgadza się z wynikiem 1 warstwy w Iteracji 28 |
| „Low-Bit N-Gram Embeddings for Language Models” (arXiv 2610.31646) https://lacuna.tiptreesystems.com/work/low-bit-n-gram-embeddings-for-language-models | tablice 4-bitowe: −75% pamięci przy > 99% zysku; 2 bity + 4× więcej wierszy: 122–126% zysku przy ~47% mniejszej pamięci; dotrenowanie < 5% kroków odzyskuje straty | zgodne z Iteracją 8 (4 bity: 99,97% zysku) `[VERIFIED lokalnie]`; pomysł „2 bity + więcej wierszy” do sprawdzenia |
| „The COUNT: Counting N-grams Unlocks Scaling on Host Memory and Training-Free Adaptation” (arXiv 2610.20456) https://lacuna.tiptreesystems.com/work/the-count-counting-n-grams-unlocks-scaling | statystyki n-gramów ZLICZONE offline (do rzędu 6), podawane modelowi przez macierz wyjściową, bez nowych uczonych parametrów; zysk równoważny 46–89% dodatkowych obliczeń treningu dla modeli 60 M–1 mld parametrów na 6 bln tokenów; przepustowość 93–98% | (a) w dużej skali zysk to ~1,5–1,9× obliczeń, nie 5× — moje 5× dotyczy bardzo małego modelu i krótkiego treningu; (b) zliczanie jako dodatek do sieci, nie zamiast niej — to nowa liczba dla osi odrzuconej w Iteracjach 3 i 4 (tam zliczanie zastępowało sieć) |
| „Chorus: Shared N-gram Embeddings with Layer-wise Adaptation” (arXiv 2611.23386) https://lacuna.tiptreesystems.com/work/chorus-shared-n-gram-embeddings-with-layer-wise | jedna wspólna tablica czytana przez każdą warstwę po swojemu; 1,2 mld parametrów tablic lepsze niż 9,6 mld w tablicach na warstwę; stan optymalizatora tablic z 4,47 GiB do 35,7 MiB (faktoryzowany drugi moment) | koszt stanu optymalizatora tablic jest znanym wąskim gardłem; u mnie mały (200 MB) |
| „Residual Learning of Neural Text Generation with n-gram Language Model” (EMNLP Findings 2022, doi 10.18653/v1/2022.findings-emnlp.109) | sieć uczy się reszty względem modelu n-gramowego (fuzja na wyjściu) | wariant „późnej fuzji” dla testu zliczania |

Wnioski `[INFERRED]`: (1) pytanie eskalacyjne „czy tablice n-gramów działają w większej skali” ma odpowiedź w literaturze: tak, z zyskiem rzędu 1,5–1,9× obliczeń — eskalacja tylko po to, żeby to powtórzyć, nie wnosi informacji; (2) wkład lokalny tej pętli to pomiary, których w streszczeniach nie ma: sumowanie się z Muonem (Iteracja 24), wymiana zapasu jakości na 5× krótszy trening (27) i na płytszy pień (28, 30); (3) najciekawszy nieprzetestowany lokalnie kierunek to zliczanie jako źródło statystyk krótkich kontekstów: jeden przebieg po danych (rząd 10 działań na bajt) zamiast uczenia gradientem (3,4e6 FLOPs na token).

### 2.7 Gdzie w literaturze leży „pułapka gotowej podpowiedzi” (dopisane 2026-12-03 03:50, po przeszukaniu Lacuna)

Zjawisko zmierzone w Iteracjach 59–68 jest instancją znanej rodziny wyników, a nie nowym mechanizmem `[REPORTED — znam ze streszczeń i tytułów, pełnych tekstów nie czytałem]`:
- **Okresy krytyczne w sieciach głębokich** (Critical Learning Periods in Deep Neural Networks, 2017/2019): deficyt we wczesnej fazie treningu trwale pogarsza model końcowy, mimo późniejszego usunięcia deficytu. Nowsze: Critical Learning Periods Emerge Even in Deep Linear Networks (ICLR 2024) — okresy krytyczne powstają m.in. przy konkurencji dwóch ścieżek/źródeł: ścieżka dostępna wcześnie wypiera drugą na stałe; On the Occurence of Critical Learning Periods in Neural Networks (2025).
- **Zachłanna konkurencja ścieżek / modalności** (prace 2022 o wspólnym treningu sieci wielomodalnych — przywołane z pamięci, `[NOT VERIFIED]`): sieć uczy się najpierw z łatwiejszego źródła i niedoucza drugiego.
- **Uczenie w zespole ze słabym ekspertem** (2019): ten sam efekt używany celowo, żeby model NIE uczył się łatwych cech.

Co z mojego wyniku nie jest wprost w tych pracach (według tego, co znalazłem): (a) instancja dla priorytetu n-gramowego na logitach modelu językowego trenowanego od zera, ze skalowaniem po rozmiarze modelu i długości treningu; (b) sprzeczność kierunku z pracami, które taki priorytet dodają od początku i raportują zysk (NGRAMRES 2022, Cold Fusion 2018); (c) kontrola „miękkiego startu” (model sam włącza podpowiedź i wpada w pułapkę) oraz pomiar sondą.

Wniosek dla bramki nowości: zjawisko ogólne — `ZNANE`; moja instancja i pomiary — `CZĘŚCIOWO ZNANE`. Nie jest to „rzecz, do której nikt nie doszedł”.

### 2.8 Świeże prace IX–XI 2026 przejrzane przy BROADEN (2026-12-03) `[REPORTED]`

- **Efficient Pre-Training with Token Superposition** (NeurIPS 2026): faza worków tokenów przez 20–40% kroków, 2–2,5× mniej obliczeń przy 3–10 mld parametrów; ta sama zasada: **Patch-Level Training** (ICLR 2025). U mnie w skali 1 MB — strata (Iteracja 71).
- **Bi-Phase Training** (arXiv 2610.37934): trening od zera ze skalowaniem diagonalnym i okresowo scalanymi adapterami niskiego rzędu; 66% mniej parametrów trenowanych przy 1,5 mld, luka 0,027 w log-perplexity. Nie testowane.
- **Chorus** (arXiv 2611.23386) i **Bigger Model or Bigger Table?** (arXiv 2611.34725), obok **COUNT** (arXiv 2610.20456): tablice n-gramów jako moduł zastępujący część pnia — ta sama okolica co moje Iteracje 6–53; nie czytałem treści, tylko tytuły i streszczenia wyszukiwarki.
- **Retrieval-Centric Deep Learning in Growing Nonparametric Neural Networks** (arXiv 2610.03858): sieci rosnące przez dopisywanie par klucz–wartość; CIFAR, bez modeli językowych.
- **Findings of the Third BabyLM Challenge** (2025): w reżimie 10–100 mln słów wynik nie koreluje silnie z FLOPs treningu; duży wpływ tokenizacji.
- Hipotezy z bazy odłożone po bramce: ranking regulatorów z symulatora z luką dynamiki ważoną polityką (bliskie prace 2020–2026); zegar Adama liczony wystąpieniami wiersza (u mnie już zmierzone w Iteracji 37).

### 2.9 Oficjalne punkty odniesienia konkursu BabyLM na teście BLiMP (odczytane 2026-12-03 z kart modeli na Hugging Face) `[REPORTED]`

- `BabyLM-community/babylm-baseline-10m-gpt2`: GPT-2 Small, 124 M parametrów, 10 epok po 10 mln słów (ok. 100 mln słów ekspozycji, 21 300 kroków × 16 × 512 tokenów): **BLiMP 66,36%**.
- `BabyLM-community/babylm-baseline-10m-gpt-bert-causal-focus`: GPT-BERT, 31 M parametrów, 10 epok: **BLiMP 71,66%** (ocena przyczynowa), 69,07% (ocena z maskowaniem).
- Zastrzeżenia: to punkty odniesienia edycji 2025 (karta mówi o „filtrowanej wersji” BLiMP); mój test to `BabyLM-BLIMP-Filtered` z kolekcji 2026, a korpus 2026 jest dodatkowo oczyszczony — liczby są porównywalne co do rzędu, nie co do dziesiątych części punktu. Nie uruchamiałem tych modeli sam.
- Moje wyniki na tej skali: zliczanie na klasach słów 59,6% (niecała minuta CPU, zero gradientu); małe sieci 57,7–58,9% (104 s) i 60,3–60,8% (600 s). Do naiwnego punktu odniesienia brakuje 5,6–6,8 pkt, do GPT-BERT 11–12 pkt.

### 2.10 Przegląd literatury robotycznej i biologicznej (2026-12-04 23:44 UTC) `[REPORTED]`

Pełny tekst: `reports/Tani trening robotów mapa i tezy.md`; notatki: `research_notes/Tani trening robotów mapa i tezy/` (14 plików). Najważniejsze dla wcześniejszych wyników tej pętli:
- Wynik 83–87 (rusztowanie PD) — CZĘŚCIOWO ZNANE: przyspieszenie startu bez zysku końcowego znane (Residual Policy Learning, CORE-RL); gorsza odporność poza zakresem częściowo znana (α-RPO, „Tune to Learn”, 2026); lokalizacja straty ma znany mechanizm (opóźniona pętla PD traci tłumienie: K_D^eff = K_D − δt·K_P), bez pomiaru dla polityk uczonych; efekt późnego włączenia pomocy — nie znaleziono.
- `[VERIFIED: src/sim/arm.py, rollout]` W symulatorze całe sterowanie, łącznie z członem PD, jest przykładane po `delay` krokach — PD jest opóźniony. W serwie hobbystycznym pętla pozycyjna działa przed opóźnieniem magistrali, więc wynik 83–87 opisuje układ „regulator za opóźnieniem”, a nie SO-ARM100 `[INFERRED]`.
- Ślepy zaułek 17/17b (model świata nie pobił „wyślij cel”) ma w literaturze wyjaśnienie: pętla pozycyjna serwa ukrywa błędy modelu `[REPORTED]`.
- Korekta decyzji z 2026-12-02 („identyfikacja w kontekście — kierunek gęsto zajęty”): dwie przywołane wtedy prace nie dotyczą polityk dla ramion `[REPORTED]`.
- Korelacji między seedami „lepszy w zakresie = gorszy poza nim” (r = −0,85, Iteracja 85) nie znaleziono w literaturze o sterowaniu.

## 3. Otwarte pytania
(uzupełniane po iteracjach)

### 1zr. Iteracja 105b — Pracownia, wersja 0b (neutralny zapas, jeden przykład, pytania o dowolną trójkę, głębokość 3): gra po poprawkach rozróżnia uczniów znających gramatykę; pytania dają +0,12 pola; test losowego nie przechodzi dla 1 prawa ze 177 (2026-12-10 10:17 UTC)

Prerejestracja reguł odczytu: abd08fc, dopisek 58cf539 (błąd w kodzie ucznia poprawiony przed pierwszym zapisanym wynikiem; strojenie powtórzone, liczby identyczne). Kod `src/sim/pracownia_b.py`, `scripts/PRAC_E0b.py`, `scripts/PRAC_E0b_analyze.py`; wyniki `logs/PRAC/mainb_tau0.34_s0..11.json`, `logs/PRAC/generator_b.json`, `logs/PRAC/analysis_e0b.json`. 12 ziaren, 1872 sesje (468 par praw A→B × 4 uczniów), 0 błędów; ok. 3,9 h pracy procesów (43 min zegarowo, 6 procesów); 0 USD. Bez werdyktu o tezie.

**Co zmienione wobec etapu 0 (1zq):** zapas = zawsze pełny zestaw 24 typów; jeden wiersz przykładu, uczeń wypełnia wiersze 2 i 3 (96 909 120 wypełnień); pytanie = dowolna trójka różnych klocków (12 144); głębokość 3 w grze; grywalność z doboru praw (szansa losowego trafienia na próbę ≤ 0,015); budżet 30 ruchów liczy próby i pytania razem.

**Przestrzeń praw [VERIFIED]:** grywalnych praw 59 (głębokość 1: wiersz 17, kolumna 21, plansza 21), 20 296 (głębokość 2: 6301 / 6103 / 7892), 3 031 775 (głębokość 3: 904 754 / 937 217 / 1 189 804); razem 3 052 130 (21,5 bitu). Po jednym przykładzie zostaje średnio ok. 1,13 mln niesprzecznych praw.

**Uczniowie, prawa z G, 144 sesje na głębokość [VERIFIED]** (pole; ruchy do kryterium wśród sesji z kryterium; odsetek bez kryterium):
- BAYES_EIG (tau = 0,34): głębokość 1 — 0,872; 4,83; 0%. Głębokość 2 — 0,588; 12,33; 5,6%. Głębokość 3 — 0,472; 16,01; 5,6%. Pytań średnio 1,57 / 8,42 / 10,89. Razem na G: pole 0,644, bez kryterium 3,7%.
- BAYES_MAP: 0,889; 4,33; 0% / 0,350; 11,62; 45,8% / 0,346; 11,09; 47,9%. Razem 0,528, bez kryterium 31,2%.
- WYCZERPUJACY: 0,850; 5,49; 0% / 0,393; 11,70; 38,9% / 0,332; 13,50; 43,1%. Razem 0,525, bez kryterium 27,3%. Na głębokości 2–3 kryterium w ≤ 5 ruchach w 13,5% sesji (BAYES_MAP 11,8%, BAYES_EIG 7,6%).
- Najtrudniejszy dla uczniów bez pytań jest zakres „plansza”: bez kryterium 75–79% (głębokość 2) i 56–71% (głębokość 3); BAYES_EIG 2–4%.

**Różnice pola w parach po ziarnie (test znakowy, 12 ziaren) [VERIFIED]:** BAYES_EIG − BAYES_MAP na G: +0,116 (p dwustronne 0,0005; 12 z 12 dodatnich); na głębokości 1: −0,016 (p = 0,008; 2 z 12); głębokości 2: +0,238 (p = 0,0005; 12 z 12); głębokości 3: +0,126 (p = 0,0015; 11 z 12). BAYES_EIG − WYCZERPUJACY: +0,119 (p = 0,0005). BAYES_MAP − WYCZERPUJACY: +0,003 (p = 0,77).

**Zmiana prawa (prawo B po prawie z G) [VERIFIED]:** BAYES_EIG pole 0,594, bez kryterium 5,3%, perseweracji 0,044 na prawo; BAYES_EIG_BEZ_PRIORA_ZMIANY 0,468, 10,2%, 0,734; różnica +0,125 (p = 0,0005; 12 z 12). BAYES_MAP 0,361 (43,1% bez kryterium), WYCZERPUJACY 0,342 (43,8%).

**G⁺ [VERIFIED]:** 36 sesji na ucznia, wszyscy czterej bez kryterium w 100%. Po prawie spoza gramatyki prawo B: BAYES_EIG bez kryterium 13,9%, BAYES_MAP 75%, WYCZERPUJACY 77,8% (36 sesji, opisowo).

**Testy generatora [VERIFIED]:** (1) LOSOWY — 177 praw, 8 przykładów na prawo, szansa kryterium w 30 próbach liczona dokładnie: średnio 4,9·10⁻⁶, maksimum 1,21·10⁻⁴; 1 prawo (głębokość 3, kolumna) ponad progiem 10⁻⁴ → test w brzmieniu „dla każdego prawa” NIE przechodzi. Symulacja przez kod sesji (2 × 20 000 sesji) w chwili wpisu jeszcze liczy. (2a) Antyasekuracyjny na rundzie — najlepszy z 40 kandydatów spełnia średnio 15% masy praw zgodnych z przykładem; ponad połowę w 0% rund → przechodzi. (2b) na uczniach — +0,116 ≥ 0,02 przy p < 0,01 → przechodzi.

**Odczyt według reguł z prerejestracji:** reguła 3 („nadal za łatwa”) nie zachodzi (13,5% < 50%); reguła 4 (odczyt pozytywny) spełniona: 2(b) przechodzi, BAYES_EIG na głębokości 2–3 ma pole 0,530 i 5,6% sesji bez kryterium; reguła 5: G⁺ poza zasięgiem; reguła 7: głębokość 3 nie jest za trudna na 30 ruchów. Przewidywania: P1 nie, P2–P8 tak.

**Czego to nie mówi [INFERRED]:** wszyscy uczniowie znają gramatykę — gra rozróżnia sposób używania ruchów, nie zdolność nauczenia się gramatyki. BAYES_EIG jest przybliżony (próbka 4000 praw, 16 kandydatów), więc nie wyznacza sufitu gry. Strojenie tau (ziarna 90, 91) służyło tylko do wyboru ustawienia.

**Warstwy dla „mózgu” (etap 3; tylko rozmiary) [VERIFIED]:** przy odłożonej KOLEJNOSC / LICZBA / MIEJSCE trening ma 1321 / 1297 / 2205 praw, T1 1254 / 675 / 1993, T2 869 / 938 / 1401, T3a 389 / 366 / 634, T3b 470 558 / 276 629 / 814 369, T4 958 853 / 2 164 868 / 1 648 628. Trening jest mały, bo dwie z trzech osobnych rodzin (testowa i walidacyjna) są odłożone.

**Nie zrobione:** ukryta masa w prawach, „trudne negatywy”, kanał nauczyciela, Lampa przyczyn; próg grywalności do zaostrzenia przed etapem 1 (jedno prawo ponad progiem losowego).


**Dopisek do 1zr (2026-12-10 19:17 UTC), symulacja losowego ucznia w grze 0b [VERIFIED]:** 0 z 5000 sesji z kryterium na prawach z G i 0 z 5000 na G⁺ (`logs/PRAC/losowy_symulacja_b.json`; zamiast planowanych 20 000, bo restart komputera przerwał pierwszy bieg). Sama symulacja daje tylko górną granicę ok. 6·10⁻⁴ (95%); warunek < 10⁻⁴ opiera się na dokładnym rachunku.

**Dopisek do R4 (2026-12-10 22:52 UTC), odtworzone wagi po zmianie tarcia [VERIFIED]:** 240 biegów uczniów douczanych (B_JEDEN, C_PIEC, C_LOS, C_SZUM, POMIESZANE × 2 klocki × tarcie ×0,5 / ×2 × 12 ziaren) policzonych od nowa; wszystkie pola wyników poza czasem zegarowym identyczne z zapisanymi (240 z 240, `logs/R4/odtworzenie.json`). Wagi po 300 pchnięciach na nowym tarciu: `logs/R4/main_<klocek>_z<tarcie>_<uczeń>_s<ziarno>_po.pt`. Skrypt R4 zapisuje je od teraz sam.

### 1zs. Iteracja 104 — R4b: ukryta przyczyna zmiany losowana z czterech — model językowy stawiający hipotezy nie bije klasycznej diagnozy (werdykt 1: ODRZUCONE); diagnoza wobec braku diagnozy: NIEROZSTRZYGNIĘTE (2026-12-10 11:07 UTC)

Prerejestracja: 6c3529a (rdzeń na claude-haiku-5-5, decyzja użytkownika). Kod `scripts/R4b.py`, `scripts/R4b_h.py`, `scripts/R4b_lib.py`, `scripts/R4b_analyze.py`; wyniki `logs/R4b/main_*.json` (168 plików: 96 biegów klasycznych + 72 z modelem językowym), `logs/R4b/analysis_main.json`, wywołania modelu w `logs/R4b/llm/`. 12 ziaren (0–11) × 2 klocki (kwadrat KW, prostokąt PR) × 4 epizody (po jednym na przyczynę: tarcie, kamera, napęd, niewinne opóźnienie) = 48 epizodów na ucznia i klocek; budżet 60 prawdziwych prób; ocena na 30 stałych celach po 0, 5, 10, 15, 20, 30, 40, 60 próbach; miara główna = pole pod krzywą prawdziwego sukcesu. 0 błędów. Model językowy: 11,25 USD, 17,2 h czasu modelu, 5 h 25 min zegarowo (05:39–11:05 UTC). Tylko symulacja.

**Pole, KW / PR [VERIFIED]** (poziom sprzed zmiany 0,761 / 0,722; A_KOREKTA 0,592 / 0,428):
- BAYES 0,692 / 0,660; IDENT 0,689 / 0,659; H 0,678 / 0,655; C_PIEC 0,632 / 0,618; H_BEZ_PYTAN 0,624 / 0,583; POMIESZANE 0,615 / 0,577; A_KOREKTA 0,507 / 0,368.
- Sukces po 60 próbach: BAYES 0,739 / 0,662; IDENT 0,699 / 0,676; H 0,709 / 0,682; C_PIEC 0,654 / 0,637. Średnio nikt nie wrócił do poziomu sprzed zmiany. 90% własnego poziomu odzyskało: BAYES 37 i 42 z 48 epizodów, IDENT 38 i 35, H 35 i 35, C_PIEC 30 i 32.

**Różnice pola w parach po ziarnie (test znakowy, 12 ziaren; p jednostronne) [VERIFIED]:**
- H − BAYES (lepszy z klasyków na obu klockach): −0,014 (p 0,93; 5 z 12 dodatnich) / −0,005 (p 0,62; 4 z 12). H − IDENT: −0,011 / −0,004.
- H − H_BEZ_PYTAN: +0,054 (p 0,0005; 11 z 12) / +0,073 (p 0,0017; 11 z 12). H − POMIESZANE: +0,062 (p 0,0056; 9 z 12) / +0,078 (p 0,0002; 12 z 12).
- BAYES − C_PIEC: +0,060 (p 0,0059; 9 z 12) / +0,043 (p 0,0078; 10 z 12). IDENT − C_PIEC: +0,057 (p 0,0029) / +0,042 (p 0,0017). BAYES − IDENT: +0,003 (p 0,39) / +0,001 (p 0,47).
- A_KOREKTA − C_PIEC: −0,124 / −0,250 (0 z 12); liczone względem własnego poziomu sprzed zmiany: +0,045 (p 0,096) / +0,045 (p 0,030). BAYES − A_KOREKTA względem własnego poziomu: +0,015 (p 0,34) / −0,002 (p 0,53).

**Werdykty według zapisanych reguł:** werdykt 1 (model językowy) — **ODRZUCONE** (na obu klockach H − lepszy klasyk ≤ 0,02). Werdykt 2 (diagnoza wobec lepszego z A_KOREKTA, C_PIEC) — **NIEROZSTRZYGNIĘTE** (KW +0,060 przy p 0,0059 > 0,0033; PR +0,043 < 0,05).

**Pole według przyczyny, KW / PR [VERIFIED]:**
- kamera: BAYES 0,59 / 0,55; IDENT 0,64 / 0,52; H 0,61 / 0,59; H_BEZ_PYTAN 0,53 / 0,52; C_PIEC 0,32 / 0,31; POMIESZANE 0,35 / 0,33; A_KOREKTA 0,21 / 0,14.
- napęd: BAYES 0,77 / 0,71; IDENT 0,76 / 0,70; H 0,67 / 0,64; C_PIEC 0,77 / 0,70; H_BEZ_PYTAN 0,60 / 0,57.
- opóźnienie: BAYES 0,77 / 0,71; IDENT 0,73 / 0,71; H 0,79 / 0,69; C_PIEC 0,77 / 0,72.
- tarcie: BAYES 0,64 / 0,67; IDENT 0,62 / 0,70; H 0,64 / 0,70; C_PIEC 0,66 / 0,73.
- [INFERRED] Cała przewaga diagnozy nad douczaniem bez diagnozy pochodzi z błędu kamery (+0,24 do +0,32 pola); przy pozostałych trzech przyczynach C_PIEC jest równy albo lepszy.

**Rozpoznanie przyczyny i naprawy [VERIFIED]:** trafne deklaracje końcowe — BAYES 39 i 45 z 48, IDENT 37 i 35, H 32 i 32 (KW: kamera 10, napęd 7, opóźnienie 6, tarcie 9 z 12), H_BEZ_PYTAN 22 i 14, POMIESZANE 1 i 3. Epizody ze zbędną naprawą — BAYES 12% / 8%, H 35% / 44% (przy napędzie 10 i 9 z 12; przy niewinnym opóźnieniu 6 i 8 z 12), H_BEZ_PYTAN 62% / 92%, IDENT 94% / 83% (dopasowuje wszystkie parametry naraz). Fałszywe sukcesy złapane sprawdzeniem po sukcesie — BAYES 33 ze 138 i 23 ze 122; H 28 ze 133 i 13 z 91; w epizodach z błędem kamery H 10 z 36 i 4 z 22.

**Koszt modelu [VERIFIED]:** H — 11,6 wywołania, 0,033 USD i 184 s na epizod (KW); 22,0 wywołania, 0,064 USD i 362 s (PR). Ruch-pytanie wybrany przez model rozróżniał żywe hipotezy w 80% / 84% przypadków. Koszt z góry uczniów z diagnozą: 2000 pchnięć treningu + 460 pchnięć kalibracji; A_KOREKTA 0.

**Przewidywania:** P1 (werdykt 1 POTWIERDZONE, 0,06) nie; P2 (ODRZUCONE, 0,6) tak; P3 (werdykt 2 POTWIERDZONE, 0,45) nie; P4 (ODRZUCONE, 0,15) nie; P5 nie (pilot); P6 (IDENT ≥ BAYES, 0,4) nie — o 0,003 i 0,001; P7 (H − H_BEZ_PYTAN, 0,35) tak; P9 (POMIESZANE < H, 0,5) tak; P12 (≥ 50% fałszywych sukcesów złapanych przy kamerze, 0,45) nie — 28% / 18%; P15 (H trafne ≥ 70%, 0,5) nie — 67% / 67%; P16 (H więcej zbędnych napraw niż BAYES, 0,55) tak; P17 (naprawa przy przyczynie niewinnej w ≥ 25% epizodów, 0,5) tak — 50% / 67%; P19 (A_KOREKTA > C_PIEC, 0,5) nie. P8, P13, P14 (warianty poza rdzeniem) i P10, P11 (dodatek z liczbą przyczyn) nierozstrzygnięte; P18 dotyczy pełnego układu — rdzeń kosztował 11,25 USD.

**Odczyt [INFERRED]:** (1) hipotezy pisane przez model językowy nie dają nic ponad klasyczną diagnozę, która kosztuje 0 USD i liczy się 5–10 razy szybciej; (2) tym, co czyni model językowy użytecznym, jest ruch-pytanie — bez niego model częściej szkodzi, niż pomaga (zbędne naprawy; na prostokącie gorszy od ucznia bez diagnozy o 0,035 pola); (3) diagnoza opłaca się tam, gdzie douczanie modelu świata nie może pomóc (przesunięty obraz kamery), a nie przy tarciu, napędzie i opóźnieniu.

**Czego to nie mówi:** wynik H dotyczy jednego modelu (claude-haiku-5-5, tryb low) i jednego sposobu rozmowy; lista czterech przyczyn była znana wszystkim uczniom z diagnozą — nie sprawdziliśmy przyczyny spoza listy (to wersja (b)); warianty H_BEZ_PO_SUKCESIE i H_JEDEN oraz dodatek z liczbą przyczyn nie weszły do rdzenia; ustawienia strojone na 2 ziarnach; tylko symulacja, jedno zadanie (pchanie) na dwóch klockach.

### 1zt. Iteracja 104b — R4b, wersja (b): stół pochylony o 10° (przyczyna SPOZA listy) — model językowy nie bije klasycznej diagnozy (werdykt: ODRZUCONE), ale stół prawie nie szkodzi, więc ten świat nie rozróżnia uczniów (2026-12-10 18:48 UTC)

Prerejestracja: c486b6dd. Uruchomiona na polecenie użytkownika mimo pilota, który ją podważał. Bieg `scripts/run_R4b.sh mainb`, `mainbh`; analiza `scripts/R4b_analyze_b.py mainb` → `logs/R4b/analysis_mainb.json`; 96 plików `logs/R4b/mainb_*.json`, 0 błędów; 2 h 52 min; model 3,74 USD. **Liczb nie porównywać wprost z biegiem głównym (1zs): inny świat, bez łaty szumu.**

**Pole w epizodach z pochylonym stołem, KW / PR [VERIFIED]** (12 ziaren × 2 epizody; sprzed zmiany 0,831 / 0,714): C_PIEC 0,781 / 0,697; BAYES 0,778 / 0,686; H 0,772 / 0,667; IDENT 0,745 / 0,688.
**Różnice w parach po ziarnie (p jednostronne):** H − BAYES −0,006 (0,77) / −0,019 (0,96); H − IDENT +0,026 (0,011) / −0,021 (0,95); H − C_PIEC −0,010 (0,82) / −0,030 (0,995); IDENT − C_PIEC −0,036 (2 z 12 dodatnich; dwustronnie p = 0,0054, porównanie poza werdyktem) / −0,009.
**Werdykt (b): ODRZUCONE** — H wobec lepszego klasyka −0,006 (KW, BAYES) i −0,021 (PR, IDENT), próg odrzucenia ≤ 0,02 na obu.
**R1 (stół w ogóle szkodzi) NIE zachodzi na żadnym klocku:** C_PIEC, poziom sprzed zmiany − pole na stole: KW 0,049 (p = 0,025; próg 0,05 i p < 0,01), PR 0,017 (p = 0,26). Według zapisanej reguły odczyt brzmi więc „świat nie rozróżnia uczniów”, a nie „model językowy nie umie”. **R2 (diagnoza szkodzi, gdy nie ma czego naprawiać) nie zachodzi:** 0,003 i 0,009. **R3 (H rozpoznaje przyczynę spoza listy) nie zachodzi:** „żadna” w 1 z 24 (KW) i 7 z 24 (PR).
**Deklaracje przy stole [VERIFIED]:** H — opóźnienie 13, tarcie 10, żadna 1 (KW); tarcie 12, żadna 7, opóźnienie 4, napęd 1 (PR). IDENT — tarcie 19 z 24 na obu klockach, żadna 3 i 3. BAYES — żadna 22 i 24 z 24, ale to nie rozpoznanie: mówi tak samo przy przyczynach Z listy (18 i 17 z 24), bo strojony próg wypadł na brzegu siatki. W tej wersji BAYES jest w praktyce uczniem, który nie naprawia.
**Epizody z przyczyną z listy (opisowo):** H 0,669 / 0,681, IDENT 0,713 / 0,667, C_PIEC 0,637 / 0,597, BAYES 0,634 / 0,610; H − C_PIEC +0,032 (p 0,23) / +0,083 (p 0,0085). Zgodne z 1zs: diagnoza opłaca się przy błędzie kamery.
**Przewidywania:** werdykt ODRZUCONE 0,85 — tak; POTWIERDZONE 0,02 — nie; R1 nie zachodzi KW 0,85 / PR 0,6 — tak, tak; R2 0,45 — nie; R3 0,05 — nie.
**Odczyt [INFERRED]:** pętla z kamerą i kolejnymi pchnięciami wyrównuje przyczyny spoza listy: pochylenie stołu (12 ziaren) oraz — tylko w rozpoznaniu 7 na 2 ziarnach — środek masy, masę i większy rozmiar klocka. Wyjątek w rozpoznaniu: klocek ×0,7, spadek KW 0,63 → 0,47, PR 0,75 → 0,53 (wszystkie 4 pary ziarno × klocek w dół); wcześniejszy zapis „żadna nie szkodzi wyraźnie” był za mocny. Deklaracja „żadna z listy” źle skalibrowana u obu uczniów, w przeciwne strony [VERIFIED]: H mówi ją przy stole 8 z 48, przy przyczynach z listy 6 z 48; BAYES 46 z 48 i 35 z 48 (próg na brzegu siatki). **R4b ZAMKNIĘTE decyzją użytkownika (2026-12-10), bez dodatku z kilkoma przyczynami.** Żaden uczeń nie rozpoznaje przyczyny spoza listy; błędna nazwa prawie nic nie kosztuje, dopóki nazwana przyczyna nie wymaga naprawy.
**Czego to nie mówi:** jedna przyczyna spoza listy o jednej, słabej wielkości; jeden model językowy (claude-haiku-5-5, low); BAYES z progiem na brzegu siatki.

### 1zu. Iteracja 106 — Pracownia, etap 1: model językowy z hipotezami eliminowanymi przez kod nie odróżnił się od tego samego modelu grającego samodzielnie (werdykt 1: NIEROZSTRZYGNIĘTE); słownik nauczyciela nie przyspiesza nauki w trakcie sesji (werdykt 2: NIEROZSTRZYGNIĘTE); oba są daleko za uczniem bayesowskim (2026-12-10 21:16 UTC)

Prerejestracja: 44b1a89d (dopisek 106-1: c486b6dd). Kod `scripts/PRAC_E1.py`, analiza `scripts/PRAC_E1_analyze.py main` → `logs/PRAC/analysis_e1_main.json`, rozbiór `scripts/PRAC_E1_rozbior.py` → `logs/PRAC/e1_rozbior.json`. 12 ziaren × 7 praw; 336 sesji z modelem (claude-haiku-5-5, low) + 588 darmowych, 0 błędów. 35,80 USD, 5 h 19 min przy 14 naraz.

**Pole na G (72 prawa A / 72 prawa B; w nawiasie bez kryterium na A) [VERIFIED]:** BAYES_EIG 0,613 / 0,613 (7%); BAYES_MAP 0,413 / 0,381 (36%); WYCZERPUJACY 0,413 / 0,369 (38%); LLM_ELIM:slownik 0,375 / 0,412 (49%); LLM_ELIM:brak 0,331 / 0,358 (54%); LLM_ELIM:przemieszane 0,301 / 0,294 (58%); LLM_GOLY:brak 0,283 / 0,137 (42%).
**Warstwy (prawo A, po 12 praw), T0 / T1 / T2 / T3a / T3b / T4 / G⁺:** BAYES_EIG 0,628 / 0,608 / 0,597 / 0,739 / 0,469 / 0,633 / 0; LLM_ELIM:brak 0,300 / 0,450 / 0,278 / 0,469 / 0,236 / 0,250 / 0; LLM_ELIM:slownik 0,169 / 0,478 / 0,322 / 0,617 / 0,250 / 0,414 / 0; LLM_ELIM:przemieszane 0,203 / 0,358 / 0,311 / 0,392 / 0,200 / 0,344 / 0; LLM_GOLY 0,286 / 0,292 / 0,231 / 0,425 / 0,189 / 0,275 / 0; WYCZERPUJACY 0,317 / 0,511 / 0,311 / 0,636 / 0,386 / 0,319 / 0. T4 (rodziny osobne / wyrażalne): LLM_ELIM 0,23 / 0,27, LLM_GOLY 0,24 / 0,31, BAYES_EIG 0,61 / 0,66.
**Werdykt 1: NIEROZSTRZYGNIĘTE** — LLM_ELIM − LLM_GOLY na A +0,048 (p = 0,22; 8 z 12 dodatnich); próg +0,05 przy p < 0,05, odrzucenie przy ≤ 0,025. LLM_GOLY dochodzi do kryterium częściej (58% wobec 46% praw A), ale wolniej.
**Werdykt 2: NIEROZSTRZYGNIĘTE** — różnica różnic słownika +0,009 (p = 0,88); przemieszanych −0,035 (p = 0,64). Poziom: słownik − brak +0,044 na A (p = 0,35), +0,054 na B (p = 0,28).
**Reguły:** R2 zachodzi dla obu (BAYES_EIG − LLM_ELIM +0,282, p = 0,001; − LLM_GOLY +0,330, p = 0,0005). R3 nie zachodzi: G⁺ 0 z 12 u każdego ucznia (LLM_ELIM 0 z 36 we wszystkich kanałach), choć w 22 z 36 sesji miał ocalałe hipotezy w Pythonie — przeciek z pilota faktycznie odpowiadał za tamte sukcesy. R4: korelacja pokrycia z polem ok. 0 u wszystkich (−0,06 u LLM_ELIM, −0,01 u LLM_GOLY, −0,17 u BAYES_EIG; p ≥ 0,26).

**Poza prerejestracją (eksploracyjnie) [VERIFIED liczby, INFERRED odczyt]:**
- **Wąskim gardłem jest wymyślenie prawa, nie jego sprawdzanie.** LLM_ELIM:brak zaproponował prawdziwe prawo w 24 ze 144 przypadków i w każdym z tych 24 doszedł do kryterium; pozostałe 44 dojścia to prawa przybliżone, które wystarczyły na 3 trafienia.
- **Mój limit 15 wywołań na prawo zaważył:** wyczerpał się w 63 ze 144 praw, a 53% wszystkich ruchów LLM_ELIM było na oślep (945 z 2901 po limicie, 584 bo dwa wywołania z rzędu nie dały żadnej hipotezy zgodnej z historią). LLM_GOLY miał 24 wywołania na prawo, LLM_ELIM 10. Werdykt 1 dotyczy więc tej wersji z limitem.
- **Pytań prawie nie ma:** LLM_ELIM 0,35 na prawo (BAYES_EIG 7,8, LLM_GOLY 11,7): przy kilku hipotezach próba niesie tyle samo informacji co pytanie.
- **Po zmianie prawa goły model się rozsypuje, a z eliminacją nie:** LLM_GOLY B − A −0,146 (p = 0,005); LLM_ELIM − LLM_GOLY na B +0,221 (p = 0,004; 11 z 12). Różnica konstrukcji: kod LLM_ELIM sam zaczyna nową historię po kryterium albo 30 ruchach, a goły model zna tę regułę z opisu, ale dostaje całą starą historię.
- Słownik − przemieszane: A +0,074 (p = 0,06), B +0,118 (p = 0,001; 11 z 12) — treść wiadomości coś znaczy, ale słownik nie jest wykazanie lepszy od ciszy.
- Zakres: LLM_ELIM 0,53 na prawach wierszowych, 0,20 na kolumnowych, 0,23 na planszowych; LLM_GOLY 0,47 / 0,20 / 0,14.
**T3a > T0 (pytanie użytkownika):** warstwa T3a nie jest łatwiejsza i generator niczego nie zdradza — 150 nowych par praw: BAYES_EIG 0,633 i 0,630 (różnica −0,003 ± 0,046). Trafiła się łatwiejsza dwunastka: 8 z 12 praw T3a jest wierszowych wobec 4 z 12 w T0. Wszyscy uczniowie grają te same prawa, więc ten sam przypadek powtarza się w każdym wierszu tabeli. Te same 24 prawa × 10 nowych rozgrywek: BAYES_EIG 0,634 / 0,704 (p = 0,15), WYCZERPUJACY 0,353 / 0,633 (p = 0,015 — on zaczyna od praw wierszowych). Różnic między warstwami rzędu 0,1–0,2 przy 12 prawach nie czytać.
**Przewidywania:** P1 nie; P2 tak; P3 nie (0,1); P4 nie; P4b nie; P5 tak (LLM_ELIM 0,06, LLM_GOLY 0,02, BAYES_EIG 0,02); P6 tak; P7 tak; P8 nie (42% na A, 55% na A i B razem).
**Czego to nie mówi:** jeden mały model w trybie oszczędnym; jedna gra tekstowa; LLM_ELIM z limitem 15 wywołań; 12 praw na warstwę. CIC i nauczyciel niewidzący jednego atrybutu nie były w tym biegu.

### 1zv. Iteracja 106b — Pracownia, etap 1, powtórka bez limitu zapytań: limit 15 wywołań rzeczywiście zaniżał wynik modelu z eliminacją (werdykt 106b: POTWIERDZONE, +0,083), ale praw spoza gramatyki nadal 0 z 12, a ruchów na oślep nadal 48% (2026-12-10 22:37 UTC)

Na polecenie użytkownika; prerejestracja w PREREG (106b, dopisek 106b-1: błąd w kodzie, bieg wznowiony po 21 z 36 sesji). `scripts/PRAC_E1_bezlim.py` → `logs/PRAC/e1_bezlim.json`; 36 sesji (T0, T4, G⁺ × 12 ziaren), 4,08 USD nowych wywołań (bezpiecznik 13 USD nie zadziałał), ok. 1 h. Jedyna zmiana: brak limitu wywołań na prawo; nadal najwyżej dwa wywołania na ruch.

**Werdykt 106b [VERIFIED]:** pole na 5 prawach z G na ziarno 0,348 wobec 0,266 z limitem: +0,083 (p = 0,028 dwustronnie; 8 z 12 dodatnich, 1 remis) — **POTWIERDZONE**. Kryterium zyskane na 9 prawach, stracone na 1 (z 60). Odniesienia na tych samych prawach: goły model 0,189, BAYES_EIG 0,627.
**Ruchy na oślep:** 756 z 1564 (48%) wobec 986 z 1705 (58%); na prawach z G 45% wobec 56%, na G⁺ 59% wobec 66%. Pozostałe biorą się z tego, że dwa wywołania w jednym ruchu nie dały żadnej hipotezy zgodnej z historią.
**G⁺:** 0 z 12 (z limitem też 0 z 12); w 9 z 12 sesji model miał ocalałe hipotezy w Pythonie, żadna nie jest prawem.
**Gdzie zysk (pole bez limitu / z limitem):** T0 A 0,300 / 0,300; T4 A 0,308 / 0,250; prawa B: 0,378 / 0,217 (po T0), 0,244 / 0,136 (po T4), 0,511 / 0,425 (po G⁺). Prawdziwe prawo zaproponowane w 15 z 60 wobec 10 z 60. Wywołań na prawo 21 wobec 12.
**Poza regułą:** bez limitu − goły model +0,159 (p = 0,012), ale prawie cały zysk na prawach B; na prawach A (T0, T4) 0,304 wobec 0,281. Werdykt 1 z Iteracji 106 bez zmian.
**Przewidywania:** POTWIERDZONE 0,45 — tak; G⁺ ≥ 1 (0,15) — nie; na oślep < 35% (0,6) — nie; bezpiecznik (0,3) — nie.

### 1zw. Analizy dodatkowe „gdzie znika przewaga” (E1, R4, Pracownia G⁺) — po fakcie, bez prerejestracji, 0 USD (2026-12-11 08:21 UTC)

Na polecenie użytkownika (skill `eksperymenty.md` na gałęzi main-h49min). Raport: `to_human/RAPORT_GDZIE_ZNIKA_PRZEWAGA.md`.

**Pracownia G⁺** (`scripts/PRAC_Gplus.py`, `PRAC_Gplus_podsumuj.py` → `logs/PRAC/gplus_*.json`; 48 sesji LLM_ELIM odtworzonych z pamięci odpowiedzi, 47 w całości) **[VERIFIED]:** z limitem (36 sesji): 2416 propozycji, 157 oznaczonych jako spoza listy w 34 sesjach; prawdziwych 0; losy: 119 sprzeczne z historią, 31 sprawdzone próbą i obalone, 5 niesprawdzone, 2 nieczytelne; błędnie odrzuconych 0. Co najmniej 88 ze 157 jest równe prawu z gramatyki (sprawdzone do 2 warunków). Bez limitu (12 sesji): 144, prawdziwych 0. Porównujących wiersz z wierszem: 3 różne. Goły model (12 sesji): żadnego konkretnego prawa G⁺; 203 z 360 ruchów to pytania, wszystkie z odpowiedzią TAK (z konstrukcji pytanie w G⁺ nic nie mówi). M4, BAYES*, WYCZERPUJACY, TREN: nie mogą proponować spoza G — zero z konstrukcji. Dodatkowa usterka: `HipPython.wypelnij` (3000 losowych wypełnień) znajduje planszę dla SASIEDNIE(kolor) tylko w 28–43% rund.
**R4** (`scripts/R4_gdzie.py` → `logs/R4/gdzie_*.json`; powtórka pierwszych 50 pchnięć zgodna z zapisem we wszystkich 144 biegach; te same 50 stanów na ziarno) **[VERIFIED]:** C_PIEC − B_JEDEN w chwili zmiany (t = 0): błąd przewidywania KW −0,29 mm (p 0,008) / −0,19 (p 0,06), PR −0,75 (p 0,001) / −0,98 (p 0,001); te same komendy 58% (KW), 45% (PR); błąd do celu po 5 pchnięciach KW −0,5 / −1,1 (n.i.), PR −2,3 (p 0,001) / −2,2 (p 0,010). C_LOS ≈ C_PIEC. Błąd przewidywania po 300 pchnięciach niższy tylko o 3–6%. **[INFERRED]** przewaga pięciu sieci istnieje od startu (z danych sprzed zmiany), nie z uczenia po zmianie ani z wyboru ćwiczeń; na kwadracie ginie w wyborze ruchu.
**E1** (`scripts/E1_gdzie.py`, `E1_gdzie_analiza.py` → `logs/E1/gdzie_analiza.json`; wagi L2 odtworzone, 36 z 36 krzywych identycznych, `logs/E1/wagi_L2_*.pt`) **[VERIFIED]:** przykładów z gaworzenia <1 / 1–3 / >3 cm: 2091 / 5345 / 7564; błąd końcówki po 0,3 s na zdrowym ramieniu 4,9 / 5,3 / 7,3 mm (stany zadania U1) — przy celu nie większy; przy korekcie < 0,1 N·m błąd 4,9 mm przy ruchu 3,7 mm. Po usterce przy celu: U1 28 → 20 mm, U6 24 → 22 mm po 16 próbach. **[INFERRED]** brak przykładów przy celu nie tłumaczy porażki z klasyką; tłumaczy ją raczej błąd po usterce, którego 16 prób nie naprawia.

### 1zx. Iteracja 106c — Pracownia, G⁺ po naprawie gry: model językowy z eliminacją nadal 0 z 12 praw spoza gramatyki, teraz przy grze, którą da się wygrać (2026-12-11 09:53 UTC)

Prerejestracja w PREREG (106c). 12 sesji (po jednym prawie G⁺), 2,67 USD, 0 błędów; `logs/PRAC/e1/gplus2_*.json`, wszystkie propozycje w `logs/PRAC/gplus2_analiza.json` (12 z 12 sesji odtworzone dokładnie).
**Wynik [VERIFIED]:** 0 z 12 praw odkrytych. 2628 propozycji, 309 oznaczonych jako spoza listy (we wszystkich 12 sesjach), prawdziwych 0. Ruchy bez żadnej zgodnej hipotezy: 216 z 360 (60%); pytań 221, z odpowiedzią TAK 23. **Gra jest teraz do wygrania [VERIFIED]:** uczeń, który zna listę 6 praw G⁺ i pyta, dochodzi do kryterium w 5–6 ruchach na każdym z tych 12 praw; testy pilnują, że kod gra każde trafnie podane prawo w 3 ruchach. Więc zero nie jest już skutkiem gry: claude-haiku-5-5 (low) nie wymyśla takich praw. Najbliżej: seed 0, propozycja „kształt w kolumnie idzie w cyklu kostka → walec → płytka” przy prawie o przesunięciu kształtów między wierszami.
**Przewidywania:** ≥ 1 z 12 (0,3) — nie; ≥ 3 (0,1) — nie; > 10 USD (0,05) — nie. **Nieporównywalne wprost z 106 / 106b** (zmieniona gra na G⁺). **Czego to nie mówi:** jeden mały model w trybie oszczędnym; w opisie gry jest teraz zdanie o wierszu 2 pod przykładem, czyli lekka podpowiedź — i tak nie pomogła.

### 1zy. Etap 3 Pracowni na poprawionych danych: mózgi M0–M4 (rotacja 2, jeden trening na wariant) (2026-12-12 02:37 UTC)

Dane v2 (świeże przykłady, 240 tys. gier gracza bayesowskiego znającego pulę), T0 tylko z praw, które każdy mózg widział; 50 praw na warstwę, wagi zamrożone. M0_kr i M1–M23, POM: 4000 kroków; M0_dl: 12 000 kroków. Pole (0–1, wyżej lepiej), `logs/PRAC/e3/gra_r2_*.json`, log `logs/PRAC/e3_noc.log`.

| uczeń | T0 | T1 | T2 | T3a | T3b | T4 | G⁺ |
|---|---|---|---|---|---|---|---|
| BAYES_EIG | 0.65 | 0.67 | 0.68 | 0.63 | 0.51 | 0.59 | 0.00 |
| BAYES_PRIOR | 0.76 | 0.58 | 0.71 | 0.75 | 0.58 | 0.41 | 0.00 |
| TREN | 0.77 | 0.42 | 0.27 | 0.48 | 0.26 | 0.10 | 0.00 |
| TREN_BEZ_LAMP | 0.37 | 0.22 | 0.10 | 0.24 | 0.17 | 0.03 | 0.00 |
| WYCZERPUJACY | 0.42 | 0.45 | 0.22 | 0.29 | 0.20 | 0.44 | 0.00 |
| M0_kr | 0.44 | 0.19 | 0.12 | 0.30 | 0.07 | 0.02 | 0.00 |
| M0_dl | 0.67 | 0.28 | 0.22 | 0.52 | 0.25 | 0.01 | 0.00 |
| M1 | 0.51 | 0.23 | 0.17 | 0.45 | 0.20 | 0.01 | 0.00 |
| M2 | 0.35 | 0.37 | 0.08 | 0.32 | 0.15 | 0.03 | 0.00 |
| M3 | 0.57 | 0.23 | 0.14 | 0.39 | 0.15 | 0.02 | 0.00 |
| M23 | 0.40 | 0.33 | 0.19 | 0.40 | 0.16 | 0.03 | 0.00 |
| M4 | 0.80 | 0.74 | 0.68 | 0.75 | 0.59 | 0.23 | 0.00 |
| POM | 0.34 | 0.30 | 0.09 | 0.21 | 0.07 | 0.02 | 0.00 |

**[VERIFIED, jeden trening — bez wniosków o tendencji]** (a) Niedouczenie było prawdziwe: M0 przy 12 000 krokach ma na T0 0,67 (BAYES_EIG 0,65), przy 4000 — 0,44; na T4 nadal 0,01. (b) M4 (mózg proponuje, kod sprawdza) jedyny wychodzi poza T0: T1 0,74, T4 0,23; na T4 jest poniżej rachunku bez sieci BAYES_PRIOR (0,41), na T1 powyżej (0,58). (c) Kontrola POM: T0 0,34 przy TREN_BEZ_LAMP 0,37. Warianty M1–M23 trenowane tylko 4000 kroków, więc są najpewniej niedouczone jak M0_kr; tabela pilota z 2026-12-11 (dane zdradzające prawo) nieważna, przeniesiona do `logs/PRAC/e3/pilot_stary/`.

### 1zz. E14 „uczenie się uczenia” — pilot (rotacja 2, 1 ziarno; sprawdzenie działania, bez tendencji) (2026-12-12 07:00 UTC)

Szczegóły i tabela: `to_human/RAPORT_E14_PILOT.md`; logi `logs/E14/` (pilot 3) oraz `pilot1/`, `pilot2/`. **[VERIFIED]** Pilot 1: A i B tylko pytały (29–30 z 30 ruchów), sygnału nie było. Pilot 2 (najwyżej 3 pytania z rzędu): próby A i B nie trafiały nawet na prawach z treningu (1 z 169). Pilot 3 (sieć uczy się przewidywać przykłady świata i składa próby z wyobrażonych przykładów; to samo dla wszystkich ramion): pole A we własnych grach rośnie z rundą (10 praw: 0,05 → 0,19; 856 praw: 0,03 → 0,07), D nie rośnie (856: 0,08 → 0,02). W ocenie T0: C 0,58 / 0,33, A i B ≤ 0,11. **T4 i G⁺: 0 we wszystkich ośmiu komórkach.** Czas na komplet 4 ramion: ok. 66 min (60 tys. ruchów, 2000 kroków), pełna siatka ok. 92 h, rdzeń ok. 53 h. Przy tym budżecie bieg główny mierzyłby najpewniej same zera na T4.

### 1zz-b. E14 — pilot 4× budżet (1 ziarno, 856 praw, ramiona AL, A, B, C, D; sprawdzenie działania) (2026-12-12 13:19 UTC)

Raport `to_human/RAPORT_E14_PILOT4.md`; logi `logs/E14/r2_*_N0_s0_b240k.*`, analiza `scripts/E14_analiza.py` → `logs/E14/analiza.json`. **[VERIFIED, 1 ziarno]** Ruchy do kryterium na T1 / T3a / T4: AL 26,1 / 25,2 / 31,0; A 30,1 / 22,9 / 31,0; B 30,2 / 26,4 / 30,5; C 27,3 / 18,2 / 30,2; D 31,0 / 27,0 / 31,0. G⁺ 31,0 u wszystkich. Odniesienia na tych samych prawach: BAYES_EIG 10,9 / 11,3 / 12,0; TREN_BEZ_LAMP 23,7 / 22,0 / 29,3. Sieci na nowych prawach zwykle nie lepsze od gracza ignorującego lampę (wyjątek: C na T3a). Kontrola D najsłabsza. Czas: 5,6 h na (ziarno, N) dla 5 ramion.

### 1zz-c. E14 — poprawki przed biegiem głównym (1 ziarno; sprawdzenie działania) (2026-12-12 20:21 UTC)

Raport `to_human/RAPORT_E14_POPRAWKI.md`. **[VERIFIED, 1 ziarno]** (1) Kontrola pozytywna: C uczona na 856 prawach rodziny T4 ma na nowych prawach T4 pole 0,21; A uczona tak samo ok. 0, także na prawach z treningu (pole własnych gier ok. 0,01 we wszystkich rundach). T4 do wyuczenia, ale nie przez samodzielne eksperymenty. (2) Test lampy, wygrane T0 prawdziwa / przemieszana / ukryta: A 0,23 / 0,07 / 0,07; AL 0,20 / 0,07 / 0,03; B 0,20 / 0,13 / 0,20; C 0,83 / 0,60 / 0,67. (3) D po poprawce (mieszanie przed nagrodą i wagami): T0 0, T3a 0,10; wcześniejsza D nie była czystą kontrolą. (4) Pętla pytań: A i AL ok. 20 pytań na grę, 22–27% powtórzeń, odpowiedź zmienia ocenę następnej próby o 0,02–0,04 (C 0,09). (5) Na tych samych grach gracz znający prawa z puli i ignorujący lampę wygrywa T1 0,40 / T3a 0,30 / T4 0,13 — więcej niż każde ramię sieci, poza C na T3a (0,53).

### 1zz-d. E14 — pilot pytań (Iteracja 107p; 1 ziarno, P1a i B po 2) i analiza „co sieć umie sama” (2026-12-13 06:24 UTC)

Raport `to_human/RAPORT_E14_ANALIZA.md`. **[VERIFIED, sprawdzenie działania]** Wygrane średnio po 7 warstwach na tych samych grach: A 0,11; A z nagrodą 2 0,12 (nagroda 2 wybrana regułą); P1a 0,17 i 0,18 (ziarna 0, 1); P1b 0,15; AL 0,13; B 0,09 i 0,05; C 0,27; C→C 0,26; C→A 0,21; gracz znający prawa z puli i ignorujący lampę 0,24. Krok 0 (wagi A): pytania własne / losowe / bayesowskie / brak → T0 0,23 / 0,17 / 0,20 / 0,30 → wg reguły z góry problem w wykorzystaniu odpowiedzi. P1a: 12 pytań na grę (A: 20), powtórzeń 2% (A: 24%) bez zakazu; test lampy P1a T0 0,30 / 0,27 / 0,30 (A: 0,27 / 0,10 / 0,13) — poprawa P1a bierze się z rzadszego pytania, nie z lepszego korzystania z odpowiedzi. Krok 1a: 5–19% przegranych miało wg starej nagrody wartość wyższą niż najpóźniejsze zwycięstwo. Przewidywania: „bayes” ≥ +0,05 — nie; P1a lepsze od A — tak (1 ziarno); P1a mniej pytań — tak; P1b lepsze od P1a — nie; C→A lepsze od C→C na T1–T4 — nie.

### 1zz-e. E14 — test kontrfaktyczny odpowiedzi (Iteracja 107q; bez treningu, 60 par na warstwę) (2026-12-13 09:18 UTC)

Raport `to_human/RAPORT_E14_KONTRFAKT.md`, dane `logs/E14/kontrfakt.json`. **[VERIFIED]** Δ (zmiana trafności próby w stronę prawa zgodnego z odpowiedzią) — przedział 95% obejmuje 0 u wszystkich ośmiu modeli na T0 i na nowych razem (np. A z nagrodą 2: T0 −0,03 [−0,08; 0,03]; P1a 0,03 [−0,02; 0,08]; C 0,05 [−0,03; 0,13]); jedyny przedział > 0: C na T1 0,075 [0,017; 0,142] (wiele porównań). Test ma małą moc (próby trafiają w 0–20%). Przewidywania 107q: wszystkie cztery nie. [HYPOTHESIS] A korzysta z wyników własnych prób, nie z odpowiedzi na pytania.

### 1zz-f. E14 — test kontrfaktyczny wyniku próby (Iteracja 107r) (2026-12-13 09:35 UTC)

`logs/E14/kontrfakt_proby.json`. **[VERIFIED]** Kontrola C korzysta z wyniku próby: Δ T0 0,10 [0,008; 0,183], nowe 0,069 [0,036; 0,106] — test ma moc. Żaden model bez demonstracji (A obie nagrody, P1a, P1b, AL, B) ani C→A: przedziały obejmują 0 (np. A z nagrodą 2: T0 0,00 [−0,06; 0,06]). Hipoteza z 107q („A korzysta z wyników prób”) odrzucona dla A. Spadek A w teście lampy pochodzi więc z czegoś innego niż pojedyncze odpowiedzi [HYPOTHESIS: historie z przemieszaną lampą są dla sieci nietypowe]. Przewidywania 107r: A — nie; C — tak.

### 1zz-g. E14, kierunek 3 — koszt pytania 1 / 0,5 / 0 (Iteracja 107s; P1a, 1 ziarno) — sukces NIE (2026-12-13 17:55 UTC)

Raport `to_human/RAPORT_E14_KOSZT_PYTANIA.md`. **[VERIFIED]** Uczony / oceniany przy koszcie → pytań na grę, odsetek pytań informacyjnych, wygrane na nowych prawach: 1/1 → 12,4, 35%, 0,173; 0,5/0,5 → 16,9, 30%, 0,140; 0/0 → 21,4, 25%, 0,180; przy wspólnym koszcie 1: uczony 0,5 → 0,133, uczony 0 → 0,160. Δ z testów kontrfaktycznych (pytanie i wynik próby) — wszystkie przedziały obejmują 0. Kryterium sukcesu z góry (Δ dla pytań > 0 i brak straty na nowych prawach) — niespełnione. Przewidywania: więcej pytań przy koszcie 0 — tak; pozostałe trzy — nie. Wyjaśnione po sprawdzeniu przez drugiego agenta (2026-12-13, potwierdzone na surowych zapisach) [VERIFIED]: przy koszcie 0 pytania nie zużywają budżetu, więc sieć robi więcej prób — P1a (uczona przy koszcie 1) na T0: 14,3 próby i 9/30 wygranych przy koszcie 1 wobec 22,6 próby i 12/30 przy koszcie 0, 3 dodatkowe wygrane po przekroczeniu 30 interakcji; poprzednie zdanie raportu „prób jest tyle samo” było błędne. Porównania ramion — tylko przy wspólnym koszcie 1. Ograniczenia: 1 ziarno; indeks zdarzeń w sieci ograniczony do 63, zapisy treningowe do 320 znaków.

### 1zz-h. E15 — dzieciństwo w świecie pchania (Iteracja 108; 12 ziaren × KW, PR; SO-ARM100 w MuJoCo) — NIEROZSTRZYGNIĘTE (2026-12-14 04:23 UTC)
> **KOREKTA 2026-12-15 (1zz-p):** wyniki dla stołu w tej sekcji są skażone zjazdami klocka na metry; „szkoda uczenia na stole” i „zapominanie starego świata” to artefakt. Status każdego wniosku: `to_human/KOREKTA_E9_E17.md`. Pierwotny tekst poniżej zostaje bez zmian.

Kryteria: PREREG.md (Iteracja 108, dopiski 1–8); plan `plans/E15.json`; analiza `scripts/E15_analiza.py main`, `E15_dodatkowe.py`; raport `to_human/RAPORT_PORANNY_E15_2026-12-14.md` (+ HTML). Wyniki `[VERIFIED: logs/E15/main/*.json (24 jednostki × 63 składowe), logs/E15/main_analiza.json, main_dodatkowe.json, main_transfer_lancuch.json]`. Pierwszy bieg PR (lr 0,001 zamiast 0,003 z E9) **nieważny**, powtórzony (`logs/E15/main_PR_zly_lr/`). Ramiona: K0 zadaniowo od początku (LP z rejonami zawsze losowymi), K1 dzieciństwo losowe (L z E9), K3 dzieciństwo wg postępu uczenia (LP z E9), POM, Z0, Z+; faza 1 = 2000 pchnięć, faza 2 = 3 z 4 zmian świata (inny klocek, stół 10°, tarcie ×2, rozmiar ×1,3) po 300 pchnięć.
**Wynik pre-rejestrowany:** szybkość (pole przyrostu ponad własny start) K3 − K0 +0,001 [−0,018; +0,022], p_Holm 0,92; K1 − K0 +0,021 [−0,006; +0,048], p_Holm 0,26; K3 − K1 −0,020 [−0,041; +0,004]; przewaga w zadaniu 3 serii: K3 − K0 +0,016 [−0,047; +0,075]. Wiedza początkowa (start): K0 0,582, K1 0,542, K3 0,584, Z0 0,001; sukces po 300: 0,598 / 0,577 / 0,608 / 0,419; Z+ (2300 pchnięć) 0,566. **Post hoc:** przyrost po kontroli startu K1 − K0 +0,002 [−0,019; +0,024], K3 − K0 +0,002 [−0,014; +0,018] — nominalna przewaga K1 w pierwszym (błędnym dla PR) biegu była artefaktem niższego startu. Przeszczep statystyk eksploracji: T2 − T1 +0,002 [−0,014; +0,017], T4 − T3 +0,004 [−0,013; +0,021]. Seria zadań: nachylenie przyrostu K3 +0,039 [−0,006; +0,083]; start na zadaniu 3 po adaptacji do poprzednich: K0 −0,136 [−0,231; −0,053], K3 −0,115 [−0,197; −0,041] (interferencja). Według zmiany (po 300): stół K 0,44 wobec Z+ 0,03; klocek K 0,55 wobec Z+ 0,81.
**Eksploracyjne (zarejestrowane przed pomiarem):** E15-D K3 − D0 w starcie +0,064 [+0,041; +0,089]; E15-E start ABA − pierwsze uczenie K3 −0,057 [−0,113; −0,005] (brak „oszczędności”); E15-F (obrót w miejscu) K0 0,811, K1 0,754, K3 0,755, Z0 0,043; E15-B wynik końcowy przy równym budżecie c = 0/10/25/50/75%: 0,559 / 0,564 / 0,594 / 0,610 / 0,591 (c = 50% − c = 0 +0,051 [+0,015; +0,089]; zależne od świata: stół rośnie, klocek maleje z c); E15-C różne światy / stopniowa trudność / stabilny: start 0,569 / 0,581 / 0,584, przyrost ≈ 0.
**Co to znaczy `[INFERRED]`:** dzieciństwo celowe daje wiedzę (wysoki start), nie szybsze uczenie; przewaga LP z E9 nad losowymi pchnięciami pochodzi z celowości (K0 ≈ K3); nie ma dowodu na uczenie się uczenia ani na przenoszenie strategii eksploracji; jedna architektura, jeden budżet, 3 jednostki pilota wyznaczyły listę zmian — wniosek negatywny dotyczy tej metody. Koszt: 29,9 h procesów (ważny bieg) + ok. 13 h (nieważny PR) + B/C; 0 USD.

### 1zz-i. E15-R — replikacja na nowych ziarnach 12–17 (pomocnicza; werdykt E15 bez zmian) (2026-12-14 05:42 UTC)
> **KOREKTA 2026-12-15 (1zz-p):** wyniki dla stołu w tej sekcji są skażone zjazdami klocka na metry; „szkoda uczenia na stole” i „zapominanie starego świata” to artefakt. Status każdego wniosku: `to_human/KOREKTA_E9_E17.md`. Pierwotny tekst poniżej zostaje bez zmian.

`logs/E15/rep/*.json` (12 jednostek), analiza `scripts/E15_analiza.py rep` i `main+rep` → `logs/E15/rep_analiza.json`, `main+rep_analiza.json`. **[VERIFIED]** Replikacja: K3 − K0 szybkość −0,013 [−0,030; +0,005]; K1 − K0 +0,040 [+0,015; +0,064] przy starcie −0,052 (po kontroli startu +0,018 [−0,007; +0,044]). Wynik łączny, eksploracyjny (36 jednostek): K3 − K0 szybkość −0,003 [−0,018; +0,012], start +0,002, wynik końcowy +0,003 [−0,017; +0,024]; K1 − K0 +0,027 [+0,006; +0,048], start −0,044, po kontroli startu +0,007 [−0,009; +0,025]; nachylenie przyrostu w serii po kontroli startu ≈ 0 (K3 +0,002 [−0,030; +0,034]); T2 − T1 −0,001 [−0,013; +0,011], T4 − T3 +0,015 [+0,001; +0,029] (ziarna 0–11 +0,004, 12–17 +0,037 — niespójne). Przewidywanie „wzorzec się powtarza” — tak. `[INFERRED]`: żadna z hipotez o szybszym uczeniu po dzieciństwie nie znajduje potwierdzenia; efekt, jeśli istnieje, jest mniejszy niż ok. 0,02 pola przyrostu.



### 1zz-j. E16-0 i E16-1 — czy sieć sama uczy się wybierać doświadczenia (Iteracja 109) (2026-12-14 11:30 UTC)
> **KOREKTA 2026-12-15 (1zz-p):** wyniki dla stołu w tej sekcji są skażone zjazdami klocka na metry; „szkoda uczenia na stole” i „zapominanie starego świata” to artefakt. Status każdego wniosku: `to_human/KOREKTA_E9_E17.md`. Pierwotny tekst poniżej zostaje bez zmian.

`logs/E16/main/*.json` (24 jednostki), analiza `scripts/E16_analiza.py main` → `logs/E16/main_analiza.json`; prerejestracja PREREG Iteracja 109 + dopiski 1 i 2; raport `to_human/RAPORT_E16.md` / `.html`. **[VERIFIED]** Sukces po 300 pchnięciach (6 światów testowych, start wspólny 0,568): K0 0,599, K0los 0,583, K1 0,583, K3 0,597, E16-0 0,599, E16-1 0,590, E16-1s 0,505. E16-1 − E16-0 −0,009 [−0,021; +0,003]; E16-1 − K0 −0,009 [−0,024; +0,008]; E16-1 − K0los +0,007 [−0,008; +0,023] → **ODRZUCONE** (przedziały w ±0,03). Poza zakresem: NIEROZSTRZYGNIĘTE (E16-1 − K0los +0,034, p_Holm 0,043; E16-1 − E16-0 +0,021, p_Holm 0,092; − K0 +0,012, p_Holm 0,136); nowe rodzaje: E16-1 − E16-0 −0,040 [−0,057; −0,022]. Sieć wartości: R² walidacji epizodów −0,02…−0,09, regresja grzbietowa ≈ 0 dla czterech wariantów etykiety (etykieta = szum); sieć niespodzianki R² 0,52 / 0,33, lecz E16-1s − E16-0 −0,094. Kontrola zamrożona (K0): klocek +0,218, napęd +0,130, rozmiar +0,074, stół 10° −0,194 [−0,277; −0,112]. Seria A→B: start po A niższy od startu z bazy o 0,07–0,10 u K0, E16-0, E16-1. `[INFERRED]`: w tym układzie (jedna etykieta, 18 cech, 300 pchnięć) wartości doświadczenia nie da się nauczyć; dostrojona stała reguła też nie bije losowych/zadaniowych celów (przewaga na walidacji była zawyżona wyborem z 24 konfiguracji). Zmiany przed biegiem głównym: dopisek 1 (wariant etykiety, E16-1s), dopisek 2 (zakresy światów treningowych). Koszt: 0 USD; strojenie 57 600 pchnięć, trening 47 520 pchnięć na klocek.


### 1zz-k. E16-1b — diagnostyka odszumionej etykiety wartości doświadczenia (Iteracja 110) (2026-12-14 12:10 UTC)
> **KOREKTA 2026-12-15 (1zz-p):** wyniki dla stołu w tej sekcji są skażone zjazdami klocka na metry; „szkoda uczenia na stole” i „zapominanie starego świata” to artefakt. Status każdego wniosku: `to_human/KOREKTA_E9_E17.md`. Pierwotny tekst poniżej zostaje bez zmian.

`logs/E16b/diag/*.npz`, analiza `scripts/E16b_analiza.py` → `logs/E16b/analiza.json`; PREREG Iteracja 110 (kryteria przed pomiarem); raport `to_human/RAPORT_E16b.md` / `.html`. **[VERIFIED]** Powtarzanie aktualizacji (8 powtórek, wspólne losowania) czyni etykietę powtarzalną: zgodność połówkowa A0 0,68, A1 0,86, A2 0,76, A3 0,84 (próg 0,5). Wybrana na treningu kombinacja A1 + ridge na 6 nowych światach walidacyjnych × 2 klocki: Spearman z etykietą z niezależnych powtórek 0,108 [0,016; 0,196] (próg 0,15), R² 0,029; Spearman z wartością dla zadania (V20 na sondzie zadaniowej, niezależne powtórki; sama TV powtarzalna 0,85) 0,111 [0,008; 0,219], KW 0,22 / PR 0,00; odniesienia: log V 0,173, log U 0,117, koszt 0,04, nowość 0,02, E16-0 −0,03. MLP gorszy od ridge (R² < −1). Decyzja: **ZAMYKAM** (K2, K3 niespełnione). Eksploracyjnie (nie wybrane na treningu): A2 0,165, A3 0,164 [0,051; 0,282], PR ≈ 0,05; żadne nie przekracza odniesienia V + 0,05. `[INFERRED]`: wartość doświadczenia jest powtarzalna, ale zależy od szczegółów pchnięcia nieobjętych 18 cechami. Projekt kolejnego kierunku: `to_human/E17_PROJEKT_TEORETYCZNY.md` (bez implementacji).


### 1zz-l. E17-0 — dlaczego dalsze uczenie pomaga przy innym klocku, a szkodzi na stole (Iteracja 111) (2026-12-14 18:15 UTC)
> **KOREKTA 2026-12-15 (1zz-p):** wyniki dla stołu w tej sekcji są skażone zjazdami klocka na metry; „szkoda uczenia na stole” i „zapominanie starego świata” to artefakt. Status każdego wniosku: `to_human/KOREKTA_E9_E17.md`. Pierwotny tekst poniżej zostaje bez zmian.

`logs/E17/x1..x5`, `scripts/E17.py`, `scripts/E17_analiza.py`; PREREG Iteracja 111 + dopisek 1; raport `to_human/RAPORT_E17_0.md` / `.html`. Diagnostyka na światach E16, bez werdyktu. **[VERIFIED]** X1 (24 jednostki): stół uczenie − zamrożone −0,194 [−0,276; −0,114] (już −0,180 po 50 pchnięciach); błąd sondy nowego świata +11%, zadaniowej +19%, starego świata +195% [+69%; +388%], niezgoda zespołu ×6,6; przy innym klocku +0,218 i błędy −18…−24%. X3 (12 jednostek): tempo ×¼ × 60 kroków: stół +0,012 [−0,035; +0,060], korzyści +0,172 (baza +0,158), średnia po 6 światach +0,082 wobec +0,038; 4 komórki spełniają regułę kandydata; dominuje tempo (przy ×1 liczba kroków nie ratuje). X2: tylko nowe dane stół −0,362 / klocek +0,332; cała pula stół −0,058 / klocek +0,063 (dawka dopasowania skaluje i korzyść, i szkodę). X5: start na B po A −0,135 [−0,263; −0,033]; reset wag usuwa, bufor bez wpływu na start; post hoc deficyt dominuje przy A = stół (−0,49, 2 jednostki) vs −0,064. X4: 5 z 6 zmian wykrywalnych w ≤ 20 pchnięciach (tarcie ×2 nie: AUC 0,75 [0,65; 0,83]); stół vs klocek+napęd po spójności kierunku reszty AUC 0,79 (eksploracyjnie). `[INFERRED]`: szkoda na stole to głównie zbyt duży krok aktualizacji względem trudności zmiany, nie zapominanie ani sprzeczność danych; kandydat tempo ×¼ wymaga niezależnego potwierdzenia (zarezerwowane ziarna 20–31 i nowe wielkości). Koszt: 0 USD, ok. 13,7 h procesów.


### 1zz-m. E17-1 — potwierdzenie „tempo adaptacji ×¼” na niezależnych ziarnach (Iteracja 112) (2026-12-14 21:05 UTC)
> **KOREKTA 2026-12-15 (1zz-p):** wyniki dla stołu w tej sekcji są skażone zjazdami klocka na metry; „szkoda uczenia na stole” i „zapominanie starego świata” to artefakt. Status każdego wniosku: `to_human/KOREKTA_E9_E17.md`. Pierwotny tekst poniżej zostaje bez zmian.

`logs/E17/e171`, `scripts/E17.py`, `scripts/E17_1_analiza.py`; PREREG Iteracja 112 + dopisek 1; raport `to_human/RAPORT_E17_1.md` / `.html`. **[VERIFIED]** 24 jednostki, 6 światów, margines szkody 0,05. Stół 14° / 7°: standard −0,223 / −0,145, kandydat ×¼ −0,049 / −0,045 (dolne granice −0,086 / −0,083); poprawa +0,137 [+0,079; +0,194]. Korzystne światy (rozmiar 0,7, klocek): kandydat +0,174 wobec +0,162 standardu. Stary świat przy stole 14°: kandydat −0,171 (standard −0,420), błąd sondy starej +25% [+14%; +38%]. Łańcuchy A = stół (48 na ramię): deficyt startu na B standard −0,164, kandydat −0,048 (poprawa +0,116 [+0,067; +0,163]); B = stół: koniec B względem zamrożonego standard −0,371, kandydat −0,056. ×⅛ (12 jednostek, eksploracyjnie): stół 14° +0,002, ale inny klocek +0,165 wobec +0,220 przy ×¼. Krzywa: szkoda stołu już po 5–10 interakcjach, korzyść klocka t½ = 100, t₉₀ = 300, pierwszy zysk ≥ 0,05 po 25. Werdykt NIEROZSTRZYGNIĘTE (C2 tak; C1, C3, C4, C5 nie). `[INFERRED]`: tempo to regulator dawki (szkoda i korzyść maleją razem), nie usuwa szkody stołu; wynik E17-0 był zawyżony wyborem komórki. Koszt: 0 USD, 12,3 h procesów.


### 1zz-n. E17-2 — bramka akceptacji aktualizacji (Iteracja 113) (2026-12-15 02:15 UTC)
> **KOREKTA 2026-12-15 (1zz-p):** wyniki dla stołu w tej sekcji są skażone zjazdami klocka na metry; „szkoda uczenia na stole” i „zapominanie starego świata” to artefakt. Status każdego wniosku: `to_human/KOREKTA_E9_E17.md`. Pierwotny tekst poniżej zostaje bez zmian.

`logs/E17/e172` (1176 składowych), `scripts/E17.py` (`bramka`), `scripts/E17_2_analiza.py`; PREREG Iteracja 113 + dopiski 1–2; raport `to_human/RAPORT_E17_2.md` / `.html`. **[VERIFIED]** 24 jednostki (ziarna 32–43). Stół 14° / 7°: standard −0,181 / −0,171, ×¼ −0,038 / −0,068, bramka ×¼ −0,064 / −0,093; G − ×¼ −0,025 [−0,081; +0,030] / −0,025 [−0,064; +0,016]; poprawa stołu względem standardu +0,097 [+0,031; +0,169]. Korzyść klocka +0,189 (standard +0,188). Stary świat przy stole 14°: bramka −0,174, błąd starej sondy +24%. Łańcuchy A = stół: deficyt startu standard −0,163, ×¼ −0,044, bramka −0,083. Akceptacja 37–48% (napęd 79%), na stołach 28–29% w pierwszych 50 pchnięciach; kontrola losowego przerzedzenia (ten sam odsetek akceptacji bez testu) = bramka (los − G −0,014…+0,021). Szkodliwych pojedynczych aktualizacji w t ≤ 50: 10 z 216 (stół 14°), 2 z 216 (stół 7°); zablokowano 66% dobrych na stołach, 45% na klocku; ρ(statystyka bramki, poprawa sondy zadaniowej) 0,05–0,27. Korelacja rangowa błąd sondy zadaniowej ↔ sukces −0,31. Werdykt NIEROZSTRZYGNIĘTE; V: NIE. `[INFERRED]`: szkoda stołu jest skumulowana, niewidoczna w pojedynczych blokach 5 pchnięć; bramka to przerzedzenie, nie selekcja. Koszt: 0 USD, 17,1 h procesów.

### 1zz-o. E17-3 — wspólny model wobec specjalistów, stary świat i stół 14° (Iteracja 114) (2026-12-15 08:10, zegar systemowy)
- **[VERIFIED] 24 jednostki:** trening przemieszany ma sukces jak specjaliści w obu światach (+0,000 [−0,011; +0,011] i +0,004 [−0,010; +0,018]), ale większy błąd predykcji (+36% [+20; +54] i +29% [+15; +44], margines 25%). Sekwencyjny traci stary świat: −0,123 [−0,166; −0,080].
- **[VERIFIED, po fakcie]** Strata wspólnego modelu tylko u prostokąta (+84% i +69%), kwadrat +0% i −2%. [HYPOTHESIS] Powód: tarcie prostokąta 0,3 jest blisko tg 14° = 0,25.
- **[VERIFIED] 24 jednostki, decyzja B:** prawdziwy identyfikator świata usuwa stratę błędu (−2% [−3; −1] i −1% [−3; +1]), większa sieć bez informacji nie (+35% i +28%). Sukces ORACLE − MIX tylko +0,023 i +0,021. ORACLE to górna granica, nie umiejętność robota.
- **KOREKTA do 1zz-j … 1zz-n:** w danych stołu klocek zjeżdżał z łaty o małym tarciu na metry (E17-2: 4,6% pchnięć na stole 14°, 3,6% na 7°, 0 w innych światach; `logs/E17/zjazdy_e172.json`). Wniosek „uczenie szkodzi na stole” jest niepewny do powtórki na poprawionych danych. W pilocie specjalista stołu: 0,005 ze zjazdami, 0,62 po ograniczeniu do 0,15 m (1 ziarno × 2 klocki).
- Zestaw 300 przejść: przemieszany poprawia stół wobec modelu bez nauki na stole o +0,025 [+0,008; +0,042], sekwencyjny pogarsza o −0,027 [−0,044; −0,008].

### 1zz-p. E17-1R — „szkoda uczenia na stole” to artefakt zjazdów klocka (Iteracja 116) (2026-12-15 22:25, zegar systemowy)
- **[VERIFIED, logs/E17/analiza_e171r.json, 24 pary z E17-1]** Po obcięciu albo pominięciu przejść > 0,15 m (ok. 4–5% pchnięć na stołach) zmiana sukcesu po 300 pchnięciach standardowego uczenia: −0,184 [−0,250; −0,119] → +0,032 [+0,012; +0,050] / +0,007 [−0,011; +0,027]. Stary świat: −0,322 [−0,420; −0,230] → −0,005 / −0,007 (przedziały obejmują 0). Kod bez filtra odtwarza E17-1 co do liczby.
- **Wniosek:** uczenie na stole nie szkodzi i przy połowie starych danych we wsadzie nie niszczy starej wiedzy. Tempo ×¼ (E17-1) i bramka (E17-2) leczyły błąd danych. Łańcuchów A→B nie powtórzyłem.
- **Przeliczenia po fakcie bez stołu [VERIFIED z zapisanych wyników]:** E15: dzieciństwo + 300 pchnięć wobec nauki od zera na 2300: +0,031 → **−0,098 [−0,123; −0,074]**; na innym klocku przy równych 300 pchnięciach −0,067 [−0,111; −0,023]. Teza główna E15 (K3 − K0) bez zmian: +0,017 [−0,010; +0,045]. E16-1 − E16-0: −0,019 [−0,034; −0,003].
- **Zabezpieczenie:** `src/sim/kontrola_danych.py`, `tests/test_kontrola_danych.py` (odtwarza i wykrywa błąd), `scripts/audyt_danych.py` (1,5 mln przejść). Pełna tabela statusów: `to_human/KOREKTA_E9_E17.md`.

### 1zz-q. E17-4 — kontekst odkryty bez etykiet (Iteracja 115) (2026-12-16 01:15, zegar systemowy)
- **[VERIFIED, logs/E17/analiza_e174.json, PR 24 ziarna, k = 5]** Odzyskana część przewagi ORACLE (−53% błędu): EST 0,37 [0,34; 0,41] ODRZUCONE, ENC 0,43 [0,40; 0,45] ODRZUCONE, **ODKRYTY 0,72 [0,69; 0,75] POTWIERDZONE**, POM 0,01. Sukces zadania bez zmian: ODKRYTY −0,007 [−0,024; +0,009], ORACLE +0,004 [−0,013; +0,022]; w ≤ 3 pchnięciach ODKRYTY +0,023 [+0,010; +0,035], ORACLE +0,040 [+0,023; +0,057].
- **[VERIFIED]** Po niezapowiedzianej zmianie: +99% błędu przy 0, +11% przy 1, −26% przy 2, −41% przy 5 pchnięciach. Niewidziane kąty: 2° −26%, 7° +18%, 12° −17%, 16° −26%. Budżet 1000: R(5) 0,27 [0,21; 0,32], sukces −0,024 [−0,050; +0,002]; ENC w locie +0,041 [+0,024; +0,058] (wiele porównań, do replikacji).
- **[VERIFIED, eksploracyjne]** Podmiana kontekstu: błąd +240%, sukces −0,092 [−0,110; −0,075]. Prosta średnia reszt traci tylko 5%. Zmienna koduje dryf, nie kąt (R² 0,89 wobec 0,68); przy 14° i tarciu 0,4–0,6 szkodzi (+9…+19%); prawdziwy kąt szkodzi tam bardziej (+41% u szorstkiego prostokąta). Szum ×2 / ×3: 0,46 / 0,27.
- **[INFERRED]** W ustawianiu klocka z informacją zwrotną po każdym pchnięciu przewidywanie nie jest wąskim gardłem. Kontekst dostał od nas strukturę (jedna zmienna, rzadkie zmiany, układ stołu); robot odkrył przypisanie chwil do światów i znaczenie zmiennej.

### 1zz-r. E18-0 — dźwięk i obciążenie napędów jako dodatkowe zmysły (Iteracja 118) (2026-12-16 03:20, zegar systemowy)
- **[VERIFIED, logs/E18/analiza_e180.json, 24 ziarna, średnio k = 1–5]** Syntetyczny dźwięk zwiększa błąd przewidywania na nowych przedmiotach: ponad ruch +5,9% [+4,5; +7,4] (słaby) i +4,2% [+2,9; +5,7] (silny), ponad obciążenie +5,1% i +5,3%. Cztery testy ODRZUCONE. Bramka −21,8% [−24,8; −19,0].
- **[VERIFIED]** Realistyczne obciążenie napędów: −2,1% [−3,0; −1,2]; idealne −4,3% [−5,4; −3,4]. Jakość samego ruchu z 10 interakcji po 7,6 [5,4; 9,6] (idealne 3,9). Przy 1000 zamiast 2000 interakcji błąd wszystkich uczniów +19…+21%; obciążenie nadal −2,3%, dźwięk nadal ok. +4%.
- **[VERIFIED, eksploracyjne]** Odczyt tarcia z etykietami (regresja grzbietowa) też nie zyskuje na dźwięku ponad skutki i obciążenie przy k = 3, 5, 20. Utrata zmysłu w teście daje błąd większy niż u robota, który nigdy go nie miał (+7…+16% wobec A). Zmiana hałasu ×3 lub ×⅓: +22…+25% wobec robota bez dźwięku.
- **[INFERRED]** Dźwięk niesie trochę informacji (lepszy od pomieszanego o 2–5%), ale powtarza to, co widać w ruchu, a 144 dodatkowe cechy przy 100 przedmiotach nauki kosztują więcej, niż dają. Nie dotyczy prawdziwego dźwięku ani dużej liczby przedmiotów.

### 1zz-s. E19 i E19-R — nowe czynności bez dotrenowania i wartość odkrytego kontekstu (Iteracje 119 i 121) (2026-12-16 04:00, zegar systemowy)
- **[VERIFIED, logs/E19/analiza_e19.json, 24 ziarna] POTWIERDZONE.** 1000 własnych losowych pchnięć, wagi zamrożone, trzy nowe zadania pchania: sukces pierwszej próby 0,59 [0,56; 0,62], do 3 prób 0,87. Wzór bez nauki 0,36, niewytrenowany 0,00, prawdziwa dynamika 0,92. Nowe są cele i zakazy, nie rodzaj ruchu.
- **[VERIFIED, logs/E19/analiza_replika.json, 24 świeże ziarna, kryteria przed pomiarem] POTWIERDZONE.** Kontekst odkryty bez etykiet poprawia nowe czynności: wobec modelu bez kontekstu +0,067 [+0,019; +0,115] przy 4000 i +0,050 [+0,023; +0,082] przy 1000 (98,3%). Ignorowanie obserwacji traci 0,080 / 0,049, odwrócony kontekst 0,206 / 0,116. Zysk przy przeszkodzie i przejściu, żaden w obrocie. Pierwsze ziarna dały przy 4000 zawyżone +0,119.
- **[VERIFIED]** Sukces rośnie z dokładnością modelu (200: 0,46; 1000: 0,59; 4000: 0,70; 40 000 ze znanym kątem: 0,85). Planowanie 4 ruchów zamiast 1: +0,30. Prosty wielomian na tych samych 1000: 0,51, sieć bez kontekstu 0,53.
- **[INFERRED]** Lepsze przewidywanie poprawia działanie tam, gdzie błędu nie da się poprawić (strefy zakazane), a nie w ustawianiu klocka z informacją zwrotną po każdym ruchu (1zz-q).
- **Granica:** dwa światy znane z dzieciństwa, jedna zmienna zarezerwowana przez projektanta, planista i opis celu podane z góry, strefy zakazane bez fizycznych brył.

### 1zz-t. E20 — pilot nowych czynności w nieznanych warunkach (Iteracja 120) (2026-12-15 23:30, zegar systemowy)
- **[VERIFIED, logs/E20/analiza_e20_pilot.json, 1 ziarno, bez wniosków]** Wykonalność spełniona (PRAWDA 0,78–1,00 w każdym świecie). Pełny bieg nie uruchomiony, czeka na decyzję użytkownika.

### 1zz-u. E20 — nowe czynności w nieznanych światach (Iteracja 120, pełny bieg) (2026-12-16 09:05, zegar systemowy)
- **[VERIFIED, logs/E20/analiza_e20.json, 24 ziarna, kryteria przed biegiem] POTWIERDZONE, na granicy progu.** Sukces pierwszej próby bez zmiany wag, 1000 pchnięć dzieciństwa, 6 nowych światów: odkryta zmienna (B) 0,603, bez zmiennej (A) 0,552, adaptacja wag (D) 0,544, losowa zmienna (F) 0,537, prosta statystyka (E) 0,623, najlepsza możliwa zmienna (C) 0,649, uczony od zera w danym świecie na 1000 pchnięciach 0,748, prawdziwa dynamika 0,863. B − A +0,051 [+0,021; +0,084] (98,3%), próg +0,05. Drugorzędnie przy 4000: +0,086 [+0,055; +0,116].
- **[VERIFIED]** Zysk jest tylko w światach podobnych do znanego stołu 14°: masa ×3 +0,144, 16° +0,076, krótszy klocek +0,074. Światy 7°, tarcie 0,6 i kombinacja: −0,007, +0,035, −0,014 (przedziały obejmują 0). Przy 4000 także kombinacja +0,074 [+0,016; +0,130].
- **[VERIFIED]** Jedna zmienna nie wystarcza w 5 z 6 nowych światów (odzysk 0,30–0,55, próg 0,7). Pięć pchnięć diagnostycznych wobec zera: +0,013 [−0,008; +0,035].
- **[VERIFIED]** 4000 zamiast 1000 pchnięć: nowe światy +0,074 [+0,048; +0,098] (B), +0,039 [+0,020; +0,057] (A); znany świat B +0,153.
- **[VERIFIED, eksploracyjne, logs/E20/odpornosc_e20.json]** Bez masy ×3: +0,033 [−0,001; +0,070] przy 1000, +0,055 [+0,024; +0,085] przy 4000. Filtr ODKRYTEGO nie zyskuje na kolejnych pchnięciach (błąd po 20 wobec 5: −0,4% [−2,5; +1,6]), a prosta statystyka zyskuje (B gorszy od E o 11% po 5 i 15% po 20 pchnięciach).
- **[INFERRED]** Robot rozpoznaje głównie „to przypomina pochylony stół z dzieciństwa”. To użyteczne, ale nie jest odkrywaniem nowej fizyki. Wartość ma sam pomysł zmiennej, a nie nasz sposób jej odczytywania: prosta średnia reszt jest co najmniej tak dobra.


### 1zz-v. E21 CREATE — robot sam dodaje ukryte zmienne (Iteracja 122) (2026-12-16 23:29, zegar systemowy)
- **[VERIFIED, logs/E21/bieg/analiza_1000.json, 24 ziarna, kryteria przed biegiem] POTWIERDZONE w wąskim znaczeniu.** T1 −7,0% [−9,1; −4,9] błędu wobec braku osi (S3, S4), T2 0/48 zbędnych osi. **T3 równoważny** wobec najlepszej stałej liczby osi (K2, po fakcie): −0,2% [−1,4; +1,0]. **T4 niespełniony:** zadania +0,038 [+0,008; +0,071], próg +0,05.
- **[VERIFIED]** Korzyść pochodzi z powściągliwości w świecie stałym (K2 +13,4% błędu, CREATE 0). W S3 i S4 K2 ma błąd o 4,7% mniejszy niż CREATE. Nowego czynnika w połowie życia robot nie wykrywa (25% wobec 25% w kontroli). Szum skorelowany zawsze daje oś (24/24).
- **[VERIFIED, drugorzędne, 12 ziaren]** 4000 pchnięć: T3 wobec K3 −4,3% [−6,2; −2,3], cała przewaga ze świata stałego; zadania CREATE − K2 −0,017 [−0,049; +0,012].
- **[VERIFIED, eksploracyjne, logs/E21/bieg/diagnoza, rozwoj]** Informacja dla pierwszej osi gotowa po 150 pchnięciach (mediana), potwierdzenie trwa kolejne 310–370. Pierwsza oś nie przyspiesza następnej: +34 [−42; +112]. Po 4000 przestrzeń osi niesie prawie całą informację w S3 (0,78 wobec 0,79), ale czyste jest 54% osi; w S4 długość klocka nieodkryta. Planista z prawdziwą dynamiką na 16 propozycjach: 0,39–0,50 → 0,67–0,71 u każdego modelu.
- **[INFERRED]** Ograniczeniem działania jest dokładność modelu na ruchach wybieranych przez planistę, nie liczba osi.

### 1zz-w. E22-0 — czy robot wie, kiedy się pomyli, i ile ta wiedza jest warta (Iteracja 123) (2026-12-17 01:24, zegar systemowy)
- **[VERIFIED, logs/E22/diagnoza/analiza.json, 24 ziarna, rozpoznanie na światach z E21]** Robot umie ocenić wielkość własnego błędu: korelacja 0,62 [0,61; 0,64] na wybranych ruchach, z pamięci 1000 pchnięć. Prawie nie poprawia to przewidywania naruszeń (ROC +0,027) ani porażki całej próby (0,57–0,58).
- **[VERIFIED]** Jakość oceny i jakość decyzji to dwie różne rzeczy: przy 48 zróżnicowanych propozycjach ta dobra ocena dała 0,453 wobec 0,517 przy stałej ostrożności (−0,065 [−0,101; −0,028]), bo próby kończyły się brakiem ruchów (41% wobec 18%).
- **[VERIFIED, logs/E22/wybor/analiza.json]** Przy 16 najlepszych propozycjach: obecny 0,448, prosta statystyka 0,495, **oceniona wielkość 0,597**, ranking z własnych pomyłek 0,543, oceniony kierunek 0,450. Z prawdziwą wielkością 0,722, z prawdziwą stroną 0,696, z prawdziwym skutkiem pierwszego ruchu 0,830. Brakuje tu stałej ostrożności na tych samych 16 propozycjach, więc nie wiadomo, ile daje samowiedza, a ile sama ostrożność.
- **[VERIFIED]** Robot nie umie przewidzieć, w którą stronę się pomyli: zysk na własnych przeżyciach 0,000.
- **[INFERRED]** Najwięcej do odzyskania leży w dokładności skutku pierwszego ruchu, nie w szukaniu dłuższych planów.

### 1zz-x. E23 — robot widzi kamerą (Iteracja 124) (2026-12-17 02:45, zegar systemowy)
- **[VERIFIED, logs/E23/bieg/analiza.json, 24 ziarna, kryteria przed biegiem] W1 POTWIERDZONE:** z obrazu nie gorzej niż z zaszumionych współrzędnych w znanym wyglądzie, 0,512 wobec 0,495 (+0,017 [−0,020; +0,054]).
- **[VERIFIED] W2 ODRZUCONE:** sieć nie przerosła nauczyciela, 0,508 wobec 0,635 dobrych odczytów w nowym wyglądzie (−0,126 [−0,204; −0,058]). Lepsza przy świetle i kształcie, gorsza przy barwach.
- **[VERIFIED] W3 i W4 NIEROZSTRZYGNIĘTE:** fałszywe zmienne 4/24 wobec 0/24 żyć (próg +0,20, wynik +0,167 [0; +0,375]); trafne wskazanie zmiany 0,699 [0,657; 0,739].
- **[VERIFIED]** Nowy wygląd obniża sukces całego robota z 0,540 do 0,292 (V3), podobnie u każdej wersji oczu. Samokalibracja po przestawieniu kamery: +0,087 (V3), +0,174 (V1). Nauka widzenia z samego ruchu: 0,217 dobrych odczytów już w znanym wyglądzie.
- **[VERIFIED]** Robot nie rozpoznaje uszkodzeń spoza swojego modelu: zgięty chwytak i zero serwa przypisuje kamerze w 96–100%.
- **[HYPOTHESIS, eksploracyjne, dodatki.json]** Główna przyczyna spadku w nowym wyglądzie to gubienie klocka: 40% prób, sukces w nich 2%; w pozostałych 49%. Wybór prób po wyniku oczu nie jest losowy.
- **[VERIFIED, eksploracyjne, logs/DEMO/statystyka.json, 24 ziarna]** Sukces całego robota rośnie głównie przez pierwsze 250 interakcji: 0,24 po 50, 0,36 po 100, 0,46 po 250, 0,47 po 500, 0,51 po 1000 (1000 − 500: +0,040 [−0,005; +0,083]). Między 250 a 1000 przyrost jest mały: +0,047 [+0,003; +0,090].
- **[VERIFIED, eksploracyjne, NIEPEŁNE: 8 z 12 ziaren, analiza.json „krzywa”]** Sama sieć wzroku (V3) uczy się znanego wyglądu w ok. 50 interakcji (0,954 po 10, 1,000 po 50). W nowym wyglądzie 0,312 po 10, 0,473 po 50, 0,521 po 990 (990 − 50: +0,048 [−0,029; +0,123]). 10 klatek tej samej sceny zamiast 2 nie pomaga (−0,037 [−0,060; −0,014]). **[HYPOTHESIS]** Ogranicza różnorodność wyglądu, a nie liczba interakcji; stałe 1500 kroków treningu nie pozwala tego rozstrzygnąć.

### 1zz-y. E25 — audyt: generalizacja pchania, nie umiejętności (Iteracja 126, pilot) (2026-12-17 11:28, zegar systemowy)
- **[VERIFIED, pilot, logs/E25/analiza.json, 24 zamrożone życia E23]** Bez zmiany kodu i wag robot przesuwa walec (1,00 i 0,97 z kamery), piłkę (0,98) i klocek do siebie (0,96). Butelkę przewraca zawsze (0,00 z kamery, prawdziwa fizyka 0,50). Szuflada 0,27, nie lepiej niż losowo (0,23). Pokrętło 0,86, ale losowo 0,71, a wzór bez nauki 0,94.
- **[VERIFIED, pilot]** Wiedza z nauki nie daje wykazanej przewagi nad wzorem „przedmiot jedzie o d” przy przesuwaniu klocka, walca stojącego i piłki; daje ją przy walcu leżącym (+0,07), do siebie (+0,14) i obrocie (+0,20).
- **[VERIFIED z kodu]** Działanie to 3 liczby przy 6 stawach; szczęki zawsze zamknięte, wysokość stała. Obserwacja: x, y, kąt, obrys jednego przedmiotu. Model: 8 wejść, 3 wyjścia na płaszczyźnie. Przewrócenie, podniesienie i układanie są poza celem i obserwacją.
- **[VERIFIED, górna granica z prawdziwą fizyką]** Ogólny tor chwytaka (6 punktów × 6 liczb), jeden planista i jeden koszt: 7 z 9 czynności w 4 z 4 układów, podniesienie 0 z 4, wieża 0 z 4. Na 10 000 ruchów na oślep klocek uniesiony 2 razy.
- **[HYPOTHESIS]** Wspólny model na punktach 3D i ogólnym ruchu pozwoli przewidywać wstrzymany rodzaj czynności. Niesprawdzone; projekt `to_human/E25_PROJEKT.md`.

### 1zz-z. E26, etap 1 — jeden model ogólnych ruchów, jeden robot roboczy (Iteracja 127) (2026-12-17 15:10, zegar systemowy)
- **[VERIFIED, jedno ziarno 144, tylko sprawdzenie działania, logs/E26/etap1/analiza.json]** Model uczony na 1000 własnych ogólnych ruchów przewiduje 0,5 s po dotyku lepiej od reguły bez nauki: przesunięty 17,8 wobec 20,6 mm, przewrócony 31,6 wobec 43,7. Na końcu ruchu przy przesunięciu bez różnicy.
- **[VERIFIED, jedno ziarno]** Uniesienia nie widział ani razu i go nie przewiduje: 67,0 mm wobec 35,4 u reguły i 64,3 u „nic się nie rusza”.
- **[VERIFIED, jedno ziarno]** Ciekawość z niezgody trzech modeli: przedmiot poruszony w 82% zamiast 29% ruchów, ale bez lepszych przewidywań i bez odkrycia chwytu.
- **[HYPOTHESIS]** Składanie sił z osobnych dotyków może pozwolić przenieść wiedzę z pojedynczych dotyków na chwyt. Niesprawdzone na uniesieniach.

### 1zz-A. E0 — wynik własnej próby zmienia następną decyzję (Iteracja 128) (2026-12-17 15:49, zegar systemowy)
- **[VERIFIED, 8 ziaren, 256 par, kryteria przed testem, experiments/E0/raw/results.json] GO:** mały model uczony na 64 własnych interakcjach używa podanego zapisu sondy: 100% par wobec 23% przy pamięci tasowanej; podmiana zapisu zmienia 512/512 decyzji, placebo 0/512.
- **[VERIFIED]** Prosty próg daje identyczne decyzje. To sprawdzenie procedury, nie nowa zdolność. Zapis przechowuje i podaje program.
- **[VERIFIED, eksploracyjne]** Nieznane tłumienie 2: M1 12%, wzór 100%. Ta sama sieć po 256 epizodach: dwa światy 18%, wiele światów 100% (interpolacja).

### 1zz-B. E26.1B — modele składające dotyki nie przewidują podnoszenia (Iteracja 129) (2026-12-17 22:17, zegar systemowy) — ODRZUCONE

- `[VERIFIED, jeden robot]` Na 294 udanych podniesieniach nowych przedmiotów M1 gorszy od M0 o 15% (+10,9 mm [8,8; 12,8]), M2 o 5% (+3,8 [2,6; 5,0]). Wszystkie uczone modele: 0 zauważonych uniesień i nie lepiej niż „nic się nie rusza”. Reguła wygrywa tylko dzięki wpisanemu chwytowi (32,7 mm; bez niego 69,3).
- `[VERIFIED]` Doświadczenia: 0 utrzymanych uniesień w 2000 ruchach, ściskanie z jazdą w górę 9 kroków w 6 ruchach. Przy dotyku boku przedmiot jechał w górę z chwytakiem w 5% (życia) i w 88% (podniesienia): doświadczenie uczy odwrotnej zależności.
- `[INFERRED]` Główna przyczyna to brak doświadczenia. Budowa modelu nie jest oczyszczona: nie sprawdzono nauki na życiu z uniesieniami. `[eksploracyjne]` Dotyk z dwóch stron widać na wejściu tylko w ok. 20% kroków podnoszenia.

### 1zz-C. FLOWER — nieudany zamiar: model + zamiar zdobywa kompetencję od zera sukcesów, ciekawość nie (Iteracja 130) (2026-12-18 02:25, zegar systemowy)

- `[VERIFIED, 24 światy 2D, kryteria przed biegiem]` Tryb S (kredkę trzeba chwycić): planowanie próby modelem uczonym na własnych porażkach osiąga zamiar w 13 z 24 światów (F) i 9 z 24 (F0); 12 innych reguł, w tym ciekawość (błąd przewidywania, niezgoda, postęp modelu), postęp kompetencji, hindsight, CMA-ES i poprawianie najlepszej próby: 0 z 24. K1–K4, K6 POTWIERDZONE; K5, K7 NIEROZSTRZYGNIĘTE.
- `[VERIFIED]` Przetasowanie wyników między próbami sprowadza do poziomu losu (0,593 wobec 0,145); zasłonięcie kredki zabiera 0,35 punktu.
- `[VERIFIED, FLOWER-2, nowe ziarna]` Własny błąd: ramię D w głównym biegu losowało. Poprawione D = F0 (−0,009 [−0,06; 0,04]). Niepewność i rekord do pobicia niepotrzebne (M2 ODRZUCONE). Ciekawość daje najlepszą wiedzę (0,31 wobec 0,87) i pomaga przy nowym celu tak jak doświadczenie z F, ale nie osiąga zamiaru.
- `[VERIFIED, FLOWER-3]` Model z 5 ostatnich prób lepszy od modelu wszystkiego w S (L1), bez różnicy w trudnym H (L2 ODRZUCONE). W H nikt nie osiąga zamiaru w 400 próbach.
- `[VERIFIED, robot, 16 żyć × 2000 ruchów, bez nauki modelu]` Zamiar „wysoko” w powtarzalnej sytuacji: 5 z 16 żyć po 92–388 uniesień; jak w E26: 1 z 16; ślepy i pomieszany: przypadkowe 1–2. R1, R2 NIEROZSTRZYGNIĘTE; R3 ODRZUCONE (nowe przedmioty 2%). Miara zamiaru nagradzała podrzucanie (błąd mój).
- `[INFERRED]` Metoda, która działa, to znane planowanie z modelem zastępczym (Astudillo i Frazier 2019). Nowe jest tylko ustalenie, czego brakowało robotowi E26.

### 1zz-D. E26.1C — ten sam model z własnymi uniesieniami robota (Iteracja 131) (2026-12-18 02:25, zegar systemowy) — NIEROZSTRZYGNIĘTE

- `[VERIFIED]` 101 własnych uniesień w danych: M0 zauważa 36% uniesień (bez nich 0%), błąd przy udanych podniesieniach −13,2 mm [−20,2; −6,6] (−18,6%, próg 20%). Znane ruchy gorsze o 12–43%, fałszywe uniesienia 11%.
- `[INFERRED]` Brak doświadczenia był główną przyczyną porażki E26.1B; budowa modelu nie przeszkadza w nauczeniu się uniesienia, ale dane z jednego przedmiotu na życie psują resztę.

### 1zz-E. E27 — robot sam znajduje kolejność przegubów; eksperymenty pod zamiar nie lepsze od działania z douczaniem (Iteracja 132) (2026-12-19 18:09, zegar systemowy)

- `[VERIFIED, 12 robotów, S0 = idealny pomiar czubka]` Z klasą „łańcuch obrotowy” podaną przez człowieka robot sam znajduje kolejność przegubów (12/12, dokładnie 10/12) i przewiduje ruchy poza dzieciństwem z błędem 4,9 mm; MLP 72,3 mm, prawdziwa kinematyka 1,65 mm.
- `[VERIFIED]` Zmianę geometrii i przesunięcie pomiaru odrabia w 5–25 interakcjach; zmian wzmocnienia, masy, opóźnienia nie (słaby model napędów). Detektor zmian: fałszywe alarmy 11/12 (mój błąd kalibracji).
- `[VERIFIED]` Sięganie: plan w modelu z douczaniem 7,75/8 celów, CMA-ES na próbach 0,25/8. Eksperymenty pod bieżący zamiar lepsze od eksperymentów pod wiedzę ogólną (+2,7 celu), ale gorsze od samego działania z douczaniem (−0,67); przewidziane wcześniej z optymalności c (Elfving). Specjalizacja: +30 mm błędu T3.
- `[HYPOTHESIS]` Reguła ciekawości E utknęła u 4/12 robotów, bo wybiera ruchy odrzucane przez warstwę bezpieczeństwa.
- `[INFERRED]` Wszystko to górna granica: bez obrazu z kamery. Następny krok: E28, to samo z obrazu.

## 1zz-F. E28 etap 1: most na SO-101 i H0–H3 (2026-12-19, zegar systemowy ok. 22:32)

- Wynik E27.1 przenosi się na SO-101 (Menagerie robotstudio_so101): łańcuch z kolejnością odkrytą przez robota T3 3,5 mm wobec MLP 67,3 mm; P1–P8, PM1, PM2 POTWIERDZONE [VERIFIED, logs/E28/so101/analiza.json].
- Neuron fazowy z iteracji 1 jako reprezentacja = baza trygonometryczna (H0, matematycznie); ta klasa ekstrapoluje 7–8× gorzej od łańcucha (H1 POTWIERDZONE na obu platformach) [VERIFIED, logs/NEURON/analiza_h_*.json].
- Reguła kolejności z mieszanych drugich pochodnych: zarejestrowana wersja (wielomian 2. stopnia) ODRZUCONA; wersja 3. stopnia opisowo 12/12 na obu platformach, przy błędzie jak M5 i 14–22× krótszym liczeniu [VERIFIED opisowo; wymaga nowej prerejestracji].
- Drganie + demodulacja: wzmocnienie 12/12, opóźnienie 12/12 tylko z dwiema częstotliwościami na kanał [VERIFIED]. Próg fałszywych alarmów źle uwzględniał niepewność szumu (H3c ODRZUCONE na SO-101).
- E28-A (H6): pierwsze ustawienie pomiaru nie działa (kamera, wygładzanie przepływu, szum enkoderów); E28-B: uczeń może śledzić punkty ciała własnym przepływem z medianą 0,65 px [VERIFIED, robot pilotażowy 198].

## 1zz-G. E28 etap 2: obraz RGB, reguła kolejności 3. stopnia, kontrole pomiaru (2026-12-20 11:03, zegar systemowy)

Raport: `experiments/E28/E28_ETAP2_RAPORT.md`; prerejestracja: dopiski 2, 2b, 2c i 3 w `experiments/E28/E28_PREREGISTRATION.md`.

- **H2c3** `[VERIFIED]` (`logs/NEURON/h2c3/analiza.json`, przeliczone niezależnie): reguła kolejności z nawiasu Liego na wielomianie 3. stopnia, XYZ czubka.
  - 24 świeże roboty: 12/12 na SO-ARM100 i 12/12 na SO-101;
  - tak samo przy szumie 1–5 mm, przy nieznanych skalach i znakach kanałów, przy N = 200 i więcej;
  - N = 100: 9 i 8 z 12; N = 50: 1 i 2 z 12;
  - pomieszane XYZ: 0/24;
  - wszystkie 5 werdyktów POTWIERDZONE.
- **E28-A** `[VERIFIED]` (`logs/E28/analiza_e28a_stop.json`): po 4 pilotażach pomiar nie przeszedł bramki. Robot 199 miał zmianę tła 1,02% przy progu 1%. Według reguły stopu bez biegu głównego; H6a–H6d NIEROZSTRZYGNIĘTE (pomiar nie działa). Opisowo, na 2 robotach:
  - mapa K z fazy Gabora nie obejmuje ramienia (IoU ≤ 0,03), za to łapie odbicie (17–48%) i wiatraczek (45–71%);
  - K z przepływu: IoU 0,12–0,17, cień w mapie 71–76%.
- **E28-B** `[VERIFIED]` (`logs/E28/analiza_e28b.json`, przeliczone niezależnie z `s*_przewidywania.npz`):
  - W5 (łańcuch z obrazu) w mojej implementacji nie odzyskuje łańcucha nawet z danych syntetycznych, więc E1–E3 i E5 NIEROZSTRZYGNIĘTE;
  - W1 (MLP; punkty wybrane przez ucznia, śledzone jego przepływem), N = 1000: T0/T1/T2/T3 = 33,9/33,7/33,0/43,7 px wobec W0 (punkt stoi) 62,3/56,8/57,5/63,3;
  - kontrole: sam obraz 59,1 px na T0; przetasowane enkodery 67,0 px;
  - E4 ODRZUCONE (T3/T0 = 1,26), bo W1 jest słaby już na T0;
  - **E2z POTWIERDZONE:** reguła zagnieżdżenia (kanał bliżej podstawy porusza więcej punktów ucznia) daje dokładną kolejność 6 kanałów z obrazu u 12/12 robotów (N = 300: 11/12);
  - punkty wybrane przez ucznia: 28,7% ramię, 20,5% przedmioty, 13,9% cień, 37,0% tło.
- **Wniosek dla pytania o neuron fazowy:** jako reprezentacja nic nie dodaje (H0, H1), a w obrazie widzi tylko ruchy rzędu ułamka długości fali (E28-A, opisowo). Nowe i potwierdzone są dwie tanie reguły kolejności:
  - z nawiasu Liego przy pomiarze 3D (H2c3);
  - z zagnieżdżenia przy samym obrazie (E2z).

## 1zz-H. E28 etap 3: próba naprawy łańcucha z obrazu (2026-12-20 11:54, zegar systemowy)

`[VERIFIED]` (`logs/E28/w5z/`; raport `experiments/E28/E28_ETAP3_W5.md`). Bez werdyktów: tylko syntetyka i roboty pilotażowe.

- **Syntetyka:** W5z przechodzi (mediana 3,4–5,2 px na T0 i 4,5–6,3 na T3 wobec 27–39 i 27–55 dla „punkt stoi”).
- **Prawdziwy obraz:** W5z ≈ MLP (T0 36,6–40,9 wobec 35,3–36,4 px).
- **Diagnostyka (robot 199, wiedza uprzywilejowana tylko do diagnozy):**
  - prawdziwe tory i człony: 7,5 / 9,4 px;
  - tory ucznia z prawdziwymi członami: 12,5 / 19,5 px;
  - tory i człony ucznia: 23,9 / 34,6 px;
  - punkt stoi: 26,0 / 32,2 px;
  - tylko 38–46% ruchomych punktów ucznia leży na ramieniu (reszta głównie cienie);
  - błąd śledzenia rośnie z p90 13 px po 1 interakcji do 101 px po 5. Przepływ wygładzony z kontrolą w przód i z powrotem: 4,8 i 11,6 px.
- **Wniosek:** wąskim gardłem jest percepcja (przypisanie do członów, cienie, śledzenie), nie klasa modelu. Następny krok: oddzielić cienie (zdarzenia lampy albo sztywność) i wyznaczać człony grupowaniem ruchu.

**Korekta do 1zz-H (2026-12-20 12:49).** W diagnostyce prawdziwe człony były przesunięte o 1–2, bo do ciał ramienia należą też podstawa i mocowanie kamery. Po poprawce (`logs/E28/w5c/diagnoza/poprawka.json`), mediana T0 / T3:
- prawdziwe tory i człony: 1,9 / 2,4 px (a nie 7,5 / 9,4);
- tory ucznia z prawdziwymi członami: 9,2 / 15,0 px przy dawnym śledzeniu i 6,6 / 7,5 px przy gładkim z kontrolą w przód i z powrotem;
- reguła członów: trafna u 51–76% jednoznacznych torów ramienia (a nie 9%).

Wynik samego ucznia bez zmian.

## 1zz-I. E28 etap 4: łańcuch z obrazu po oddzieleniu cieni i członów (2026-12-20 14:45, zegar systemowy)

`[VERIFIED]` (`logs/E28/analiza_w5c.json`, przeliczone niezależnie z `s*_n1000_przewidywania.npz`; raport `experiments/E28/E28_ETAP4_W5C.md`).

- **W5c:**
  - zmiany lampy w dzieciństwie (test „przesuwa się bez mojego ruchu” odrzuca 85% narożników cienia i 7% ramienia);
  - gładkie śledzenie z kontrolą w przód i z powrotem;
  - człon toru z gęstości jego punktu w układzie członu przez wiele odcinków.
- **Świeże roboty 212–215** (4 z 12 zaplanowanych; bieg przerwany moim błędem), N = 1000, średnie px T0/T3:
  - W5c: 16,1 / 22,8 (mediany 8,3 / 12,7);
  - MLP na tych samych torach: 31,6 / 40,8;
  - punkt stoi: 59,2 / 59,5;
  - przetasowane enkodery: ≈ punkt stoi;
  - W5c lepszy od MLP na T3 u 4/4 robotów.
- **Werdykty E1c, E3c, E8c, E9c:** NIEROZSTRZYGNIĘTE (bieg niepełny). Na 4 robotach wszystkie liczby leżą po stronie POTWIERDZONE.
- **Diagnostyka:** z prawdziwymi torami i członami łańcuch daje 1,9 / 2,4 px. Pozostała strata W5c to przypisanie członów.
- **Do zrobienia:** roboty 216–223 (ok. 75 min bez obciążenia maszyny).

## 1zz-J. E28 etap 5: W5c na 8 z 12 robotów i audyt W5c (2026-12-21 01:33, zegar systemowy)

`[VERIFIED]` (`logs/E28/analiza_w5c.json` i `logs/E28/w5c/sprawdzenie.json`: błędy przeliczone z `s*_n1000_przewidywania.npz`, różnica z JSON 0,0 px; `logs/E28/w5c/audyt.json`; raport `experiments/E28/E28_ETAP5_RAPORT.md`).

- **Bieg:** 8 z 12 robotów (212–219).
  - 216–219 wznowione z punktów kontrolnych, odtworzenie bit w bit.
  - 220–223 zatrzymane na 133–136/200 odcinkach: GPU zajęte przez inne programy, granica 7 h.
- **N = 1000, 8 robotów, średnie px; mediana po robotach i przedział 95%:**

  | test | W5c | MLP | punkt stoi |
  |---|---|---|---|
  | T0 | 19,4 [15,5; 26,4] | 30,0 [28,0; 33,3] | 56,0 [51,6; 62,3] |
  | T3 | 24,8 [20,3; 30,3] | 40,3 [37,3; 41,7] | 59,5 [58,3; 63,1] |

  - Przetasowane enkodery: ≈ punkt stoi.
  - W5c − MLP na T3: −15,8 px [−20,3; −8,6]; W5c lepszy u 8/8 robotów.
- **N = 300:** W5c T3 38,2 wobec MLP 45,6; przedział różnicy obejmuje 0.
- **Werdykty E1c, E3c, E8c, E9c:** NIEROZSTRZYGNIĘTE (8/12). Na 8 robotach wszystkie liczby leżą po stronie POTWIERDZONE: E3c 1,19, E8c 0,33, E9c 1,01.
- **Audyt:**
  - 3D wyłącznie z obliczeń ucznia: piksel × wyuczona głębokość × wyuczona ogniskowa, cofnięty przez wyuczony łańcuch.
  - Zaprogramowane: łańcuch 6 przegubów obrotowych (jeden na kanał), kamera otworkowa ze środkiem w środku kadru, chwila zmiany lampy, reguła cienia 1 px.
  - Wyuczone: kolejność (5/8 trafionych), osie, skale, ogniskowa (359–1321 px wobec prawdziwej 416), głębokości, człony.
  - Egzamin: te same 300 punktów dla wszystkich uczniów, nic nie odrzucone. Na punktach bez tekstury W5c 20,9 px wobec MLP 41,9.
  - Do modelu ciała trafia ok. 10% narożników ucznia. Na egzaminie W5c przewiduje 100% punktów, 52% / 41% z błędem < 10 px (T0 / T3).
- **Korekta 1zz-I:** „MLP na tych samych torach” było nieścisłe. MLP uczy się na wszystkich torach dzieciństwa bez filtra lampy, W5c na torach po teście lampy. Część przewagi W5c może pochodzić z filtra; kontrola (W1 na torach po teście lampy) nie jest zrobiona.
- **Słabość W5c:** rusza punkty, które stoją. Na podstawie 10,9 px wobec 0 dla „punkt stoi”; na połowie punktów z najmniejszym ruchem 12,4 wobec 9,9.

## 1zz-K. E28 etap 5, komplet: W5c na 12 robotach, oficjalne werdykty (2026-12-21 08:14, zegar systemowy)

`[VERIFIED]` Źródła:
- `logs/E28/analiza_w5c.json`;
- `logs/E28/w5c/sprawdzenie.json`: drugi kod liczy błędy z `s*_n1000_przewidywania.npz`, różnica z JSON 0,0 px; drugi bootstrap rng(1) daje ten sam przedział;
- `logs/E28/w5c/audyt.json`;
- raport `experiments/E28/E28_ETAP5_PELNY.md`.

Wersja na 8 robotach została w `logs/E28/w5c/etap5_8robotow/`.

- **Bieg:** roboty 220–223 dokończone z punktów kontrolnych (133–136/200), za zgodą użytkownika na dodatkowe 1,5 h.
  - Czas: 07:57:50–08:13:22, ok. 16 min.
  - Odtworzenie bit w bit, bez błędów. Kod i progi bez zmian.
- **N = 1000, 12 robotów, średnie px; mediana po robotach i przedział 95%:**

  | test | W5c | MLP | punkt stoi |
  |---|---|---|---|
  | T0 | 16,8 [14,9; 22,0] | 30,2 [28,4; 32,8] | 55,3 [53,5; 60,0] |
  | T1 | 22,5 [15,2; 27,0] | 33,8 [28,4; 48,3] | 65,8 [56,2; 68,3] |
  | T2 | 17,8 [14,9; 20,7] | 30,2 [29,1; 32,3] | 57,8 [54,5; 62,0] |
  | T3 | 23,0 [20,0; 28,1] | 40,3 [38,0; 42,8] | 59,6 [58,5; 64,1] |

- **Werdykty według dopisku 5:**
  - E1c POTWIERDZONE: W5c − MLP T3 = −18,0 px [−20,8; −11,0], 12/12 robotów;
  - E3c POTWIERDZONE: T3/T0 1,31 [1,19; 1,42];
  - E8c POTWIERDZONE: W5c T0 / W0 T0 = 0,31 [0,26; 0,38];
  - E9c POTWIERDZONE: przetasowane / W0 = 1,01 [1,00; 1,03].
- **Opisowo:**
  - N = 300: W5c − MLP T3 −11,4 [−24,0; −3,1], 10/12;
  - kolejność członów trafiona 7/12;
  - ogniskowa ucznia 349–1321 px wobec prawdziwej 416;
  - test lampy odrzuca 31% narożników;
  - do modelu ciała trafia 9,8% narożników (2,6–11,5%).
- **Audyt, 12 robotów:**
  - te same punkty egzaminu dla wszystkich uczniów;
  - W5c < 10 px na 52% / 44% punktów (T0 / T3), MLP na 36% / 28%;
  - W5c lepszy od MLP na 73% punktów;
  - punkty gładkie: W5c 19,3 wobec MLP 42,4 px.
- **Zastrzeżenie (bez zmian):** MLP uczył się bez filtra lampy. E1c mówi „łańcuch z filtrem lepszy od MLP bez filtra”, nie „struktura sama w sobie”. Rozdzielenie: E28.5 część 1 (`experiments/E28/E28_5_PROJEKT.md`, nieuruchomiony).
- **Słabość W5c, przyczyna znaleziona w kodzie:** model ciała nie ma klasy „nieruchome”.
  - `e28b.tory` bierze tylko tory poruszone o ≥ 1,5 px;
  - `w5z.gestosc` zwraca tylko k > 0 (`k_hist[0] = 0` u wszystkich robotów).
  - Skutek: na punktach podstawy W5c przewiduje ruch 2–9 px (mediana), gdzie „punkt stoi” ma 0.

## 1zz-L. E28.5: wybór między dwiema przyszłościami, sięganie, samodzielne wykrywanie światła, prawdziwość geometrii (2026-12-21 11:14, zegar systemowy)

`[VERIFIED]` Źródła:
- `logs/E28/e285/` (cz1.json, cz3/analiza.json, pakietA/analiza.json, perspektywa/analiza.json, geometria/);
- niezależne przeliczenie: `logs/E28/e285/sprawdzenie.json`;
- raport: `experiments/E28/E28_5_RAPORT.md`; kryteria zamrożone: dopiski 6–8.

- **Wybór A/B** (212–223, 960 świeżych par, modele z etapu 5 co do bitu):
  - W5c trafia 0,88; MLP z tym samym filtrem 0,78 (+0,10 [0,03; 0,16]); serwo wizualne 0,54; bez obrazu 0,64; losowo 0,47; prawdziwa geometria 1,00. **D1–D4 POTWIERDZONE.**
  - Pary trudne (lokalny kierunek myli): W5c 0,80–0,85, serwo 0,10.
  - Komendy zamienione: 0,12. Model na przetasowanych enkoderach: 0,52.
  - Pewność W5c: AUROC 0,82, ECE 0,085. Błąd modelu ciała a trafność: Spearman −0,69.
  - W 17,5% par lepszy ruch w 2D jest gorszy w 3D; celu 2D nie da się rozróżnić w głębokości.
- **Sięganie** (≤ 4 kroki, 144 cele): serwo wizualne kończy 9,4 px od celu, W5c 20,2, MLP 34,2. **D5 ODRZUCONE.** W5c wybiera lepiej, serwo dochodzi lepiej, bo poprawia się co krok.
- **Filtr lampy a struktura:**
  - przy równym filtrze W5c − MLP T3 −17,0 px (eksploracyjnie, 212–223) i −9,3 px [−23,6; −6,9] na świeżych 224–235. **H1 POTWIERDZONE;**
  - filtr dla MLP nie zmienia prawie nic, dla łańcucha 18–21 px; bez filtra łańcuch nie jest lepszy od MLP.
- **Samodzielne wykrywanie zmiany światła:** czułość 0,995, precyzja 1,00, wyuczony próg 1,30 px; bez straty jakości (−2,5 px [−4,4; −0,3]). **H4a, H4b POTWIERDZONE.** Zmiana lamp zawsze w oknie nieruchomym; renderer bez szumu.
- **Geometria nieprawdziwa, H2a i H2b ODRZUCONE:**
  - ogniskowa myli się ×1,5, a głębokość tego nie kompensuje;
  - stosunek ramię / przedramię myli się ×2,2;
  - dobre są tylko kąty podstawa–bark–łokieć (3–5°);
  - różne geometrie dają prawie ten sam obraz (0,6 px).
- **Nowa perspektywa:** uczeń odtwarza obrót kamery (mediana błędu 3,2°), ale T0 po 20 interakcjach jest 1,8–3,4 raza gorsze niż przed zmianą, 0/12 robotów osiąga kryterium. **H2d ODRZUCONE.** Lepiej niż douczony MLP (−24,9 px T3).
- **Podstawa:** przyczyna w kodzie (brak klasy „nieruchome”, błędnie przypisane punkty na podstawie). Dodanie punktów nieruchomych nie wystarcza: 5,7 px. **H5a ODRZUCONE,** H5b NIEROZSTRZYGNIĘTE.

## 1zz-M. E29 etap 1: uczony korektor nie nauczył się poprawiać błędów ruchowych; klasyczne serwo najlepsze (2026-12-21 16:34, zegar systemowy)

`[VERIFIED]` 24 roboty (212–235), 9 okresów po 40 interakcji, idealny pomiar położenia punktu. Źródła: `logs/E29/etap1/analiza.json`, `sprawdzenie.json` (drugi kod), `diagnoza.json`; raport `experiments/E29/E29_ETAP1_RAPORT.md`; prerejestracja `194f8267`, dopisek 1 po fakcie.

- **P1 ODRZUCONE:** korektor z historii − zamrożony W5c po zmianach 0,0 celu [−0,25; 0,25] (99%). Wersja ze sztucznymi zmianami też 0,0.
- **P2 ODRZUCONE:** W5c + serwo − samo serwo −2,6 [−3,1; −1,8]. Serwo lepsze od zamrożonego W5c u 24/24 robotów, bez dzieciństwa i modelu ciała.
- **P3 NIEROZSTRZYGNIĘTE:** podmiana historii zmienia decyzje korektora, ale nie ich skuteczność (−0,5 px [−14,9; 8,0]). U serwa właściwa pamięć daje +11,5 px [0,5; 15,3] (95%).
- **P4 ODRZUCONE formalnie:** E = bliźniak bez zmian w całkiem nowym świecie, ale oba przy 0 celach, więc test słaby.
- **P5 NIEROZSTRZYGNIĘTE.** W5c uczony po każdym ruchu psuje się w domu: −2,5 celu [−3; −1].
- **Luka (błąd własny):** planer CEM bez kary za duży ruch, wbrew projektowi. Po fakcie z karą: w domu W5c dorównuje serwu, po zmianach serwo nadal +2,0 celu [1,5; 2,25]; korektor nadal nic nie wnosi.
- **Własne śledzenie punktu:** serwo spada z 3,3 do 0,8 celu na okres. Widzenie ogranicza bardziej niż sposób korekty.
- **[HYPOTHESIS]** Po zmianie model ciała to mocne, fałszywe przekonanie; brakuje oceny, na ile mu dziś ufać.

## 1zz-N. E30: model przegrywał z serwem przez sposób podłączenia; teraz ogranicza widzenie (2026-12-22 00:21, zegar systemowy)

`[VERIFIED]` 24 roboty (212–235), kryteria zapisane wcześniej (`ede249ec`), przedziały 99,6%. Źródła: `logs/E30/analiza.json`, `sprawdzenie.txt` (drugi kod); raport `experiments/E30/E30_RAPORT.md`; teoria `research_notes/jednostka/JEDNOSTKA.md`.

- **D5 POTWIERDZONE:** używanie tylko różnicy przewidywań („kotwica”) daje zamrożonemu W5c po zmianie napędów +4,0 celu [2,75; 5,5]. Przyczyna: stały błąd 23,5 px (C1), po kotwicy zostaje 20% błędu małego kroku (C2).
- **D6 POTWIERDZONE:** W5c z kotwicą i uczeniem serwa − samo serwo +0,9 celu [0,25; 1,5] po zmianach. Po samej zmianie kamery przewagi nie wykazano (+0,25 [−0,5; 1,0]).
- **C3 POTWIERDZONE:** po zmianie kamery w 83% póz krok z W5c może oddalać od celu; kotwica tego nie naprawia, potrzebne jest uczenie.
- **D1, D3, D4 POTWIERDZONE:** serwo potrzebuje zapominania, wspólnej sumy przewidywań i patrzenia. **D2 NIEROZSTRZYGNIĘTE:** jednostki lokalne − pełne serwo −0,25 [−0,75; 0,25].
- **Śledzenie:** dokładności nie udało się poprawić (pilotaż: ok. 67–70% ruchów ≤ 5 px, stare 68%). **T1 ODRZUCONE:** samoocena nie daje serwu więcej trafień. **T2 POTWIERDZONE:** W5c z kotwicą, uczeniem i samooceną − stare serwo +1,0 [0,33; 1,5], zysk pochodzi z modelu. **T3 NIEROZSTRZYGNIĘTE.**
- **Po fakcie:** własne widzenie zabiera najlepszemu układowi ok. 2,7 celu [2,0; 3,3] na 40 ruchów.
- **Korekta do 1zz-M:** wariant C z E29 z konstrukcji nie mógł usunąć stałego błędu; werdykty E29 bez zmian, ale nie dowodzą, że łączenie modelu z serwem nie działa.
- **[HYPOTHESIS]** Pamięć wielu list relacji skróci powrót do znanej sytuacji (J5), niezbadane.

## 1zz-O. E31: pamięć relacji bez zysku, jednostki dwupoziomowe biją serwo, gotowe śledzenie nierozstrzygnięte (2026-12-24 16:45, zegar systemowy)

`[VERIFIED]` Kryteria zapisane wcześniej (`0aaf79d6`, dopisek W `7fedf247`), przedziały 99,6%. Pamięć: 12 nowych robotów 236–247, 2 zestawy celów, idealny pomiar punktu; widzenie: 6 robotów 236–241. Źródła: `logs/E31/analiza.json`, `sprawdzenie.txt` (drugi kod), `czulosc.log`; raport `experiments/E31/E31_RAPORT.md`; teoria `research_notes/jednostka/HIERARCHIA.md`.

- **J1, J3 POTWIERDZONE:** jednostki w dwóch poziomach − serwo +2,4 celu na 40 ruchów [0,6; 4,0]; po utracie napędu +3,0 [0,5; 6,25]. **J2 NIEROZSTRZYGNIĘTE:** wobec W5c z serwem z E30 +1,4 [−0,7; 2,6].
- **M1, M2, M3 ODRZUCONE:** pamięć nie pomaga po powrocie do znanego świata (cała lista −0,25 [−1,4; 0,25], osobny wybór −0,25 [−1,0; 0,4], błąd pierwszych 5 ruchów ×1,07 [0,92; 2,8]). To rozstrzyga hipotezę J5 z 1zz-N dla tego zadania na „nie”.
- **M4–M9 NIEROZSTRZYGNIĘTE**, w tym sufit z podpowiedzianym przywołaniem (+0,06 [−0,6; 0,8]) i przetasowana pamięć (+0,3 [0,0; 0,8]). Najbliżej zysku: błąd w niewidzianej kombinacji ×0,89 [0,55; 1,06].
- **W1–W3 NIEROZSTRZYGNIĘTE:** cele idealny 6,5, BootsTAPIR 512 4,75, z samooceną 3,5, dawne śledzenie 3,0. Pamięci z obrazem nie badano (54% < 70%).
- **Po fakcie, opisowo:** C też pamięta stan z dzieciństwa; E przywołuje wspomnienie w pierwszych 5 ruchach w 71% okresów całkiem nowego świata (fałszywie); błąd ruchów 11–40 to nadal ok. połowa długości ruchu we wszystkich wariantach; po utracie napędu 34% nieudanych celów C kończy się bez ruchu punktu.
- **Granica werdyktów:** J1, J3, M2, M3 zmieniają się na NIEROZSTRZYGNIĘTE przy 5, 7, 9 i 5 z 200 ziaren bootstrapu.
- **[HYPOTHESIS]** Skracanie ruchu przy niepewnym śledzeniu da więcej niż cofanie się; pamięć opłaci się dopiero przy zadaniach, których nauka trwa setki ruchów. Niezbadane.

## 1zz-P. E32: zatrzymywanie przy utracie widoczności nie pomaga nawet z bezbłędnym okiem (2026-12-24 19:02, zegar systemowy)

`[VERIFIED]` Bramka zapisana przed biegami (`9dcd8faa`), 6 robotów pilotażowych 236–241, bez egzaminu i bez werdyktów V1–V4. Źródła: `logs/E32/bramka.log`, `sprawdzenie.txt` (drugi kod), `utkniecia.log`; raport `experiments/E32/E32_RAPORT.md`.

- **Bramka NIE PRZESZŁA:** bezbłędne oko ze stopem − BootsTAPIR 512 = 0,0 celu na 40 ruchów (próg +0,5); bez omijania napędów +0,25, średnio −0,25.
- **Mechanizm:** punkt niewidoczny po 4% ruchów zamiast 22%, ale robot utyka na krawędzi zasłonięcia (po stopie 72% następnych ruchów też ze stopem; cele z ≥ 4 stopami trafione w 2%).
- **Po bramce, opisowo:** przejazd na ślepo na własnym przewidywaniu −0,25 celu; błąd własnego położenia po pierwszym ślepym ruchu 42 px przy ruchu 82 px.
- **Poprawka do 1zz-O:** hipoteza „skracanie ruchu da więcej niż cofanie” jest mało prawdopodobna: punkt gubi się głównie za ramieniem (79% utrat), a ryzyko na 100 px drogi jest podobne dla ruchów średnich i długich (`logs/E32/diagnoza.log`). Cele wariantów E31 różniły się w 1–6% przypadków; werdykty bez zmian.
- **[HYPOTHESIS]** Ogranicza wiedza o położeniu własnego punktu za ramieniem, a nie model śledzenia. Niezbadane.

## 1zz-Q. E33: położenie zasłoniętego punktu z modelu własnego ciała — lepsze niż u ucznia C, ale próg 10 px nierozstrzygnięty (2026-12-24 20:19, zegar systemowy)

`[VERIFIED]` Tylko zapisy E31 (12 robotów, 24 życia), kryteria przed wynikiem (`8c6fbaa9`), przedziały 99%. Źródła: `logs/E33/wyniki.json`, `sprawdzenie.txt` (drugi kod), `uczciwe_h2.log`; raport `experiments/E33/E33_RAPORT.md`.

- **H1 NIEROZSTRZYGNIĘTE:** punkt zasłonięty po ≥ 3 widzianych pozach: 21,3 px [6,8; 36,4], próg 10 px; 4 z 12 robotów poniżej progu.
- **H2 POTWIERDZONE:** pierwsze zasłonięcie 16,0 px wobec 53,8 px u C, iloraz 0,39 [0,28; 0,68]. **Zastrzeżenie:** C przewidywał bez enkoderów po ruchu; na równych warunkach (po fakcie) 38,5 px, iloraz 0,53 [0,35; 0,80].
- **H3 POTWIERDZONE:** doszlifowanie modelu ciała na własnych widzianych pozach: iloraz 0,64 [0,48; 0,83].
- **Po fakcie, opisowo:** największe błędy w światach z nową kombinacją zmian (ok. 52–55 px) i poza kadrem (82 px); z BootsTAPIR ok. 30 px (31 póz) i bez zysku z doszlifowania.
- Wpływu na liczbę trafień nie badano.

## 1zz-R. E34: SO-101 z jedną kamerą D415 łapie w symulacji podany rysik; drugi sprawdzian zaliczony (2026-12-27 06:25, zegar systemowy)

`[VERIFIED]` Kryteria przed wynikiem (`6d003639`), ziarno 6100, po 1000 prób, odsetki przeliczone drugi raz z plików npz. Źródła: `logs/E34/d415_r2/`, `experiments/E34/E34_KRYTERIA_2.md`, `E34_RAPORT.md`. Jedno ziarno nauki, tylko symulacja.

- **S2 ZALICZONY:** 85,5% [83,3; 87,7], próg 80%. **S3 ZALICZONY** (trudniejsze warunki): 80,4% [77,9; 82,9], próg 60%. Bez obrazu 0,0%; przy limicie 20°/s 83,0%.
- **Pierwszy sprawdzian zostaje NIEZALICZONY:** 64,3% i 58,2% (ziarno 6000). Wcześniejsza wersja z dwiema kamerami też nie doszła do progu (75,8% przy 80%).
- **Diagnoza przed poprawką (ziarno robocze 7101):** nauczyciel znający stan 94,8%, uczeń z obrazu 58,0%, więc zawodziło widzenie. Zmieniono naraz trzy rzeczy, nie wiadomo, która pomogła.
- **Błędy S2:** 6,5% upuszczeń, 5,8% uderzeń w dłoń (S3: 8,8%), 2,2% innych.
- **Granica:** nie sprawdzono na prawdziwym ramieniu; brakuje m.in. przejściówki enkoderów i obrazu oraz potwierdzenia masy kamery.

## 1zz-S. E35: dwa palce kręcą rysikiem w symulacji; ruchy możliwe dla SO-101 na razie tylko odwlekają zsunięcie (2026-12-27 06:25, zegar systemowy)

`[VERIFIED]` Kryteria przed sprawdzianami (`ce226dd6`, `54925b1d`, `15b3ed36`). Źródła: `logs/E35/`, `experiments/E35/E35_KRYTERIA.md`, `E35_PROJEKT.md`. Jedno ziarno nauki, stan rysika znany z symulatora, palce to walce, bez ramienia i bez kamery.

- **Nauczyciel z dwoma ruchomymi palcami:** pierwszy sprawdzian NIEZALICZONY (77,7%, próg 80%, ziarno 8100), po dalszej nauce z dłuższym horyzontem drugi ZALICZONY (85,9% [82,9; 88,9], ziarno 8200); ok. 1,75 obr/s, bez położenia rysika 0,0%.
- **Warunek:** twarde, gładkie palce. Z miękkimi 0,0%. Tarcie prawdziwych szczęk niezmierzone.
- **Ruchy jak w SO-101 z opóźnieniem ok. 70 ms (RG):** najlepsza sieć 45,3% [39,2; 51,4] na próbach roboczych, poniżej 75% wymaganych do sprawdzianu; sprawdzianu nie zrobiono.
- **Mechanizm:** rysik zsuwa się w dół przez szczęki. Nauczyciel podciąga go z powrotem przy zsunięciu 25–35 mm, sieci RG nie podciągają prawie nigdy (stałe ok. 3–5,5 mm/s).
- **Prędkości:** powtórzenie ruchu bez opóźnienia (RD) wymaga w stawach w szczytach ok. 200°/s (sama geometria); obecny limit bezpieczeństwa to 10°/s.
- **Podciąganie jedną ruchomą szczęką (ściśnij i unieś, poluzuj i opuść): nie udało się w 4 biegach** z nagrodą lub karą wprost za to (07:10). Zsuwanie nadal ok. 2–5 mm/s, podciągań 0–5%; warunek sprawdzianu 14–30% (duże sieci) i 23–34% (małe). To wynik negatywny dla tych biegów, nie dowód, że się nie da.
