# Ślepe zaułki (ODRZUCONE z twardą liczbą)

Zasada: wrócić do wpisu tylko z nową liczbą, nowym równaniem albo zmianą ograniczeń sprzętowych.

| iter | hipoteza | liczba, która ją zabiła | warunek powrotu |
|---|---|---|---|
| 3 | Haszowane n-gramy bitowe (rzędy 1–12, liczniki uint16, rekurencja Dirichleta) BEZ weryfikacji kontekstu jako tańszy od Transformera model bajtowy | val bpb 7,307 / 6,966 / 6,226 / 4,267 przy 1,05 / 8,4 / 67 / 537 MB wobec 2,037 dla fp96 (1,009 MB); w rzędzie 12 ~11 obcych kontekstów na komórkę nawet przy 537 MB | Tylko z weryfikacją kontekstu (suma kontrolna albo klucz) lub z uczonym mikserem wag rzędów; sama większa tablica nie wystarczy |
| 4 | Dokładne liczniki n-gramów bajtowych (rzędy 1–12, odejmowanie bezwzględne) jako ZAMIENNIK małego Transformera | przy ≤1,1 MB: 5,31 bpb wobec 2,037; najlepszy wynik 1,7362 przy 232 MB wobec 1,658 dla fp96 trenowanego na 89 M tokenów (1 MB) | Jako składnik, nie zamiennik: pamięć uczona gradientem w Transformerze (Iteracja 6) albo prior logitów; albo korpus, na którym Transformer nie może trenować wielu przejść |
| 10 | Tablice n-gramów uczone pełnym lr + pień z lr × 0,1 jako ochrona przed zapominaniem przy uczeniu ciągłym (strony man → kod Pythona) | zapominanie +0,350 bpb wobec +0,378 w gęstym baseline (próg: < 0,189); kontrola „lr × 0,1 dla wszystkiego” zapomina mniej (+0,302), ale uczy się nowej domeny dużo gorzej (2,162 vs 1,817) | Rozdzielenie pamięci między domeny (osobne wiersze/tablice na domenę, routing) albo przeplatanie danych; samo spowolnienie pnia nie wystarcza |
| 15 | Uczenie ciągłe przez stronicowanie: zamrożony pień po domenie A + świeża strona tablic n-gramów dla domeny B | bpb na B 1,9539 (próg 1,951) i gorzej niż model uczony od zera tylko na B (1,8894); przy zamrożonym pniu wspólna tablica zapomina +0,30 bpb | Pień wyraźnie większy lub uczony na wielu domenach (transfer mierzalny jako przewaga nad modelem od zera); w tej skali prostszy i lepszy jest osobny mały model na domenę |
| 17 | Model świata + polityka w wyobraźni na SO-ARM100 (6 stawów, pozycyjny interfejs serw) z akcją = przesunięcie względem celu i modelem, który nie dostaje celu | J polityki 0,1390 wobec 0,1038 dla wysłania celu wprost; także PID strojony 13 000 epizodów (0,1362) nie bije odruchu | Model i polityka na komendach bezwzględnych + start polityki z odruchu (Iteracja 17b); albo obiekt bez dobrze nastrojonej pętli wewnętrznej |
| 17b | To samo co 17, z modelem na komendach bezwzględnych i polityką startującą z odruchu „komenda = cel” | J 0,1393 (bez zmiany względem 17: 0,1390) wobec 0,1038; po pierwszej rundzie wyobraźni 0,20; diagnostyka: najlepsze proste przesterowanie 0,1036, czyli brak zapasu | Obiekt z zapasem ponad odruch (np. sterowanie momentem, Iteracja 19) albo zatrzask: polityka zmieniana tylko po potwierdzeniu zysku na prawdziwych epizodach |

## Odrzucone na podstawie literatury (bez własnego testu; liczby `[REPORTED]` z `research_notes/`)

| hipoteza | liczba | warunek powrotu |
|---|---|---|
| Sam optymalizator (Muon/SOAP) jako źródło zysku rzędu wielkości w tokenach | uczciwie strojone porównania: ~1,4× przy 0,1 B parametrów, ~1,1× przy 1,2 B; słaby przy małych batchach | wynik ≥3× w niezależnym, strojonym porównaniu na jednym małym GPU |
| Curriculum / selekcja danych jako >2× mniej tokenów od zera | curricula: 18–45% mniej kroków tylko we wczesnej fazie; przycinanie po perplexity do 1,45× i wymaga modelu referencyjnego; BabyLM: curricula zawodzą 3 edycje z rzędu | metoda bez nauczyciela z rachunkiem FLOPs selekcji i zyskiem >2× |
| Rekurencja wag na języku jako wygrana przy równych FLOPs | jedna rekurencja warta ~r^0,46 bloku; strata +0,05–0,08 nata przy r = 4; pętlowy 410 M = jakość 580 M przy koszcie treningu 1 B | tylko jako oszczędność bitów/pamięci (pozycja 6 kolejki), nie FLOPs |
| Reguły bez backpropu (PC, FF, DFA, forward gradient) jako tańszy trening LM na GPU | luka do BP: DFA ×1,74, forward gradient ×2,6–5,1, FF ×9,2 w perplexity; PC 3,3–7,2× dłuższa epoka | sprzęt analogowy/neuromorficzny z pomiarem energii treningu albo uczenie blokowe (pozycja 4 kolejki) |
