# Podsumowanie dla człowieka — stan na 2026-12-01 19:31

**W 30 sekund:** pętla działa od ok. 19:00. Zakończona 1 iteracja (odrzucona), 3 kolejne liczą się w tle, przegląd literatury (4 wątki) jest gotowy, raport z niego się pisze. Nic jeszcze nie jest `POTWIERDZONE`.

## Co już wiadomo
- **Punkt odniesienia, który zmienia poprzeczkę (zmierzone tutaj):** na korpusie testowym (strony man, 24,3 MB) zwykły LZMA daje 1,316 bitu/bajt w 28 s na jednym rdzeniu CPU. Mały Transformer (1 MB wag) po 16,4 M tokenów na GPU M1 Max: 2,04. Protokoły nie są identyczne (LZMA widzi dłuższy kontekst), ale każdy „oszczędny LLM od zera” musi się z tą liczbą zmierzyć.
- **Iteracja 3 — ODRZUCONE:** uczenie przez samo zliczanie n-gramów w tablicach haszowanych bez weryfikacji kontekstu daje 4,27–7,31 bitu/bajt nawet przy 537 MB pamięci. Powód: kolizje w wysokich rzędach.
- **Iteracja 2 — wstępnie obiecujące (2 z 3 seedów):** w symulacji ramienia 2-członowego z opóźnieniem 50 ms polityka uczona w małym modelu świata na 50 epizodach (150 s ruchu) ma błąd J ≈ 0,102–0,105 rad. PID strojony tym samym budżetem: 0,18–0,23. PID strojony bez limitu danych: 0,139. Werdykt po trzecim seedzie.
- **Bilans energii (model analityczny, stałe 7 nm z literatury — nie pomiar):** przy równej liczbie bitów wag i batchu 1 model ternarny zużywa na token tylko ~1,07× mniej energii niż FP16, bo dominuje pobieranie wag z pamięci, nie arytmetyka. Liczba „71× mniej energii” z prac BitNet dotyczy samej arytmetyki.
- **Z literatury (raportowane, niesprawdzane przeze mnie w źródłach):** nie ma ani jednego zmierzonego zysku rzędu wielkości w energii treningu od zera. Reguły bez backpropu, sam optymalizator, curriculum i rekurencja przy równych FLOPs nie dają takiego zysku — wpisane do `DEAD_ENDS.md`.

## Co się liczy teraz
- Iteracja 1: czy model ternarny poszerzony do tej samej liczby bitów bije FP16 (także przy równych FLOPs treningu).
- Iteracja 4: zliczanie n-gramów z dokładnymi licznikami (poprawiona wersja odrzuconej Iteracji 3).
- Następna (5): czy polityka z modelu świata wytrzymuje zmianę masy, tarcia i opóźnienia bez ponownego uczenia.

## Do Twojej decyzji (nie blokuje pętli)
- Korpus zbudowałem lokalnie ze stron man, żeby niczego nie pobierać. Standardowy enwik8 (100 MB) dałby porównywalność z literaturą — nie pobrałem go bez Twojej zgody.
- Robotyka idzie na własnym symulatorze w PyTorch; MuJoCo nie ma w tym Pythonie i nie instalowałem go.

## Gdzie co jest
`findings.md` (synteza i wpisy iteracji), `DEAD_ENDS.md`, `IDEAS_QUEUE.md`, `results.tsv`, `experiments/PREREG.md` (kryteria zapisane przed każdym testem), `research_notes/` (notatki z literatury), `logs/`.
