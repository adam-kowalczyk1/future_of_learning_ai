# Podsumowanie dla człowieka — stan na 2026-12-02 01:15

**W 30 sekund:** po ok. 6 h zakończonych jest 25 iteracji i cztery Pętle Zewnętrzne. Najmocniejszy wynik: mały model językowy trenowany od zera z optymalizatorem Muon i tablicami n-gramów osiąga po 5× krótszym treningu jakość lepszą niż starannie dostrojony zwykły model po pełnym treningu (każdy z 3 seedów). W robotyce (tylko symulacja) uczenie z 50 epizodów dorównuje dobrze nastrojonej klasyce, ale jej nie przewyższa. Wszystkie liczby poniżej są po dwóch audytach, w których poprawiłem własne, zbyt słabe punkty odniesienia.

## Modele językowe (enwik8, model 0,5 M wag, 3 seedy, tempo uczenia strojone osobno dla każdej strony)

| Wariant | Tokeny treningu | Bity na bajt | Uwagi |
|---|---|---|---|
| Punkt odniesienia (AdamW) | 16,4 M | 2,123 | optimum tempa uczenia 0,016 |
| Muon zamiast AdamW | 16,4 M | 2,022 | zysk 0,100 |
| + tablice n-gramów | 16,4 M | 1,906 | zysk 0,217 |
| Muon + tablice | 16,4 M | 1,819 | zysk 0,304 — zyski sumują się w 96% (Iteracja 24) |
| **Muon + tablice, 5× krótszy trening** | **3,3 M** | **2,029** | **lepiej niż punkt odniesienia po pełnym treningu (Iteracja 27)** |

- **Co to znaczy:** 5× mniej danych i 5× mniej obliczeń treningu przy jakości o 0,09 bita na bajt lepszej. „5×” to dolne ograniczenie — punkt równej jakości leży jeszcze niżej, ale go nie mierzyłem.
- **Koszt:** model zajmuje 51 MB zamiast 1 MB (tablice; ok. 14 MB po kwantyzacji do 4 bitów — to ostatnie zmierzone przy starych ustawieniach, sprawdzam ponownie), krok treningu ok. 1,3× dłuższy.
- **Czego to nie mówi:** nic o modelach większych niż kilka milionów wag ani o długim treningu. Wcześniejsze testy sugerowały, że zysk tablic maleje z rozmiarem modelu i długością treningu, ale były robione przy niedostrojonym tempie uczenia — powtarzam je (Iteracja 26 w toku).

## Robotyka (wyłącznie symulacja)

| Ramię 2-członowe, sterowanie momentem | Błąd J [rad] |
|---|---|
| Polityka z modelu świata, 50 epizodów | ok. 0,102 |
| Prosty PD + kompensacja grawitacji z tego samego nauczonego modelu | 0,108 |
| Najlepszy PID bez modelu | 0,131 |
| Najlepszy PD + kompensacja grawitacji z prawdziwego modelu | 0,104 |

- Z 50 epizodów, bez znajomości modelu obiektu, powstaje regulator tak dobry jak klasyczny z pełną wiedzą o grawitacji i o 22% lepszy od najlepszego PID. To zysk w danych i wiedzy wstępnej, nie w jakości ponad klasykę.
- Ramię SO-ARM100 (6 stawów): przy sterowaniu momentem polityka tylko dorównuje dobrze nastrojonemu PD (0,113 wobec 0,116); przy zwykłym interfejsie pozycyjnym serw uczenie jest gorsze niż wysłanie celu wprost (ODRZUCONE).

## Odrzucone albo nierozstrzygnięte
- Uczenie przez samo zliczanie n-gramów (3, 4) i uczenie ciągłe przez tablice (10, 15): ODRZUCONE.
- Wagi ternarne przy tej samej liczbie bitów (1): przesunięcie kosztu, nie zysk; mierzone przy niedostrojonym tempie uczenia, do powtórzenia.

## Dwie korekty własnych wyników (szczegóły: `findings.md`, sekcja 1d)
Punkty odniesienia były niedostrojone: tempo uczenia w testach językowych (2e-3 zamiast 0,016) i wzmocnienia PID w robotyce. Po poprawce zysk tablic spadł z 0,45 do 0,217, a „przewaga nad klasyką z modelem” w robotyce okazała się remisem. Od tego momentu nie potwierdzam niczego, dopóki optimum punktu odniesienia nie leży wewnątrz siatki strojenia.

## W toku
- Iteracja 28: czy zapas jakości da się wymienić na ≥ 3× mniejszy model (mniej obliczeń na token także przy używaniu modelu).
- Iteracja 26: zysk tablic przy modelu 6× większym, po strojeniu.
- Iteracja 25: prosty regulator z nauczoną kompensacją grawitacji przy 6 stawach.

## Ograniczenia całości
- Robotyka: wyłącznie symulacja; nic nie było uruchamiane na fizycznym robocie.
- LLM: modele do ~3 M parametrów, wczesna faza uczenia; liczby na enwik8 nieporównywalne z literaturą.
- Energia: wyłącznie model analityczny; żadnego pomiaru dżuli (pomiar wymaga `sudo`, opcje w `to_human/SCALING_ESCALATION.md`).

## Gdzie co jest
`findings.md` (wpisy iteracji; synteza w sekcji 1e), `results.tsv`, `DEAD_ENDS.md`, `IDEAS_QUEUE.md`, `PREREG.md`, `src/`, `tests/` (44 testy szybkie + 2 wolne), `scripts/`, `reports/`, `to_human/SCALING_ESCALATION.md`.
