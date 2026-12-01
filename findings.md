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
Dowód / Literatura / Kod [etykiety]: experiments/ngram_bench.py, logs/iter03_ngram.json, commit 41f2171 [VERIFIED].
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
Dowód / Literatura / Kod [etykiety]: experiments/arm_wm.py, logs/iter02_arm.json, prerejestracja w commicie a778d5c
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
Dowód / Literatura / Kod [etykiety]: experiments/arm_wm.py --seed0 10 --seeds 5; prerejestracja w commicie 315c847.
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
Dowód / Literatura / Kod [etykiety]: experiments/arm_ood.py, prerejestracja w commicie 315c847 [VERIFIED].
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

## 3. Otwarte pytania
(uzupełniane po iteracjach)
