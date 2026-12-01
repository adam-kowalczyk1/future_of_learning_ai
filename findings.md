# Findings — żywa synteza (aktualizowana po każdej iteracji)

Etykiety: `[VERIFIED]` policzone tutaj w kodzie albo przeczytane przeze mnie w tej sesji; `[REPORTED]` z notatek przeglądu literatury (`research_notes/Oszczędny trening modeli od zera/*.md`, czytane przez wątki pomocnicze ze źródeł pierwotnych; liczb nie sprawdzałem sam w źródle); `[INFERRED]` mój wniosek z liczb; `[HYPOTHESIS]`; `[NOT VERIFIED]`.

## 1. Iteracje

(Wpisy w formacie protokołu poniżej; najnowsze na dole.)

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
