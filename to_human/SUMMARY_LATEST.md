# Podsumowanie dla człowieka — stan na 2026-12-02 14:15

**W 30 sekund:** po ok. 16 h zakończonych jest 49 iteracji i dziewięć Pętli Zewnętrznych. Od 07:00 celem są też szybkość i dokładność, mierzone zegarem. W modelach językowych model z jedną warstwą, tablicami n-gramów i optymalizatorem Muon jest jednocześnie dokładniejszy i szybszy od zwykłego — w treningu i we wnioskowaniu — i ta przewaga utrzymuje się po pełnej epoce danych, choć maleje. W robotyce (tylko symulacja) jedno rozwiązanie układu równań z 5 epizodów daje regulator równy strojonemu na obiekcie, także przy 6 stawach. Oba wyniki płacą tym samym: założeniem o strukturze i (w modelach językowych) pamięcią.

## Szybkość i dokładność naraz — modele językowe, zegar na nieobciążonej maszynie

| Model (enwik8) | Bity na bajt po 2000 krokach | Krok treningu | Wnioskowanie wsadowe | Generacja token po tokenie (CPU) |
|---|---|---|---|---|
| Punkt odniesienia: 4 warstwy | 2,123 | 50,7 ms | 707 tys. tok./s | 2,44 ms |
| 1 warstwa + tablice + Muon | 1,858 | 31,3 ms | 2,14 mln tok./s | 0,54 ms |
| 5× większy punkt odniesienia | 1,902 | 113,2 ms | 336 tys. tok./s | 4,98 ms |

- **Dokładniejszy i szybszy naraz:** o 0,26 bitu/bajt lepszy, trening 1,6× szybszy na krok, wnioskowanie 3× (wsadowo) i 4,5× (token po tokenie) szybsze. Wygrywa też z 5× większym zwykłym modelem w obu wymiarach.
- **Ten sam czas treningu (dokładnie 104 s, trening zatrzymywany po czasie):** 1,774 wobec 2,110 najlepszego punktu odniesienia — 0,34 bitu/bajt przewagi. Szybszy krok i większy wsad (256) zamieniają się w 2,6× więcej przerobionych tokenów, czyli w dokładność. Strojenie wsadu punktu odniesienia niczego nie zmienia (2,113 i 2,110 dla wsadu 64 i 128).
- **Czas do jakości punktu odniesienia:** 12,4 s zamiast 103,9 s (8,4× krócej), przy wyniku lepszym o 0,07 bitu/bajt.
- **Cena:** pamięć. Model ma 13,5 MB zamiast 1 MB, trening potrzebuje ok. 7 GiB zamiast 2 GiB.
- **Zegar a obliczenia:** przyspieszenie zegarowe jest kilka razy mniejsze niż rachunkowe (98× mniej obliczeń to 12,7× krótszy trening), bo krok ma stały narzut ok. 15–17 ms niezależny od rozmiaru modelu.

## Czy przewaga dokładności jest trwała? (każda strona strojona osobno, 3 seedy)

| Tokeny treningu | Punkt odniesienia | 4 warstwy + tablice + Muon | 1 warstwa + tablice + Muon |
|---|---|---|---|
| 3,3 M | 2,839 | 2,026 | 2,051 |
| 16,4 M | 2,123 | 1,819 | 1,858 |
| 41,0 M | 1,950 | 1,739 | 1,778 |
| 95,0 M (pełna epoka) | 1,846 | 1,682 | 1,733 |

- Zysk wersji czterowarstwowej maleje z długością treningu (0,81 → 0,30 → 0,21 → 0,16 bitu/bajt), ale coraz wolniej.
- Model z jedną warstwą po pełnej epoce nadal bije punkt odniesienia o 0,11, przy 3,5× mniejszych obliczeniach na token. Jego strata do wersji czterowarstwowej zaczyna rosnąć (0,04 → 0,05).
- Najmniejsze modele tracą przewagę szybciej: jedna wąska warstwa bije punkt odniesienia przy 41 M tokenów już tylko o 0,05, a model bez warstw uwagi przegrywa.
- Przy 5× większym modelu tablice dają 0,075 zamiast 0,217 — zysk maleje także z rozmiarem modelu.

**Trzy zastrzeżenia:**
- **To skrót, nie nowa zdolność**, i nie jest nowy: prace z 2026 r. opisują tablice n-gramów w dużych modelach z zyskiem rzędu 1,5–1,9× obliczeń.
- **Energia to nie obliczenia.** Zwykły optymalizator przepisuje w każdym kroku całe tablice; w modelu analitycznym oszczędność energii treningu przez to w dużej mierze znika. Zegar mówi co innego (trening 8× krótszy). Mocy nie da się tu zmierzyć bez `sudo`, więc energia pozostaje nierozstrzygnięta.
- **Mała skala:** modele do ok. 3 M parametrów, jeden korpus, okna 128 bajtów.

**Odrzucone:** statystyki n-gramów zliczone jednym przebiegiem i dodane do wyjścia sieci; zliczanie zamiast sieci; uczenie ciągłe przez tablice; optymalizator aktualizujący tylko użyte wiersze jako przyspieszenie (zachowuje jakość, ale jest o 35% wolniejszy na tej karcie).

## Robotyka (wyłącznie symulacja)

**Ramię o 6 stawach (SO-ARM100, sterowanie momentem), 5–10 epizodów zamiast 50:**

| Obiekt | Identyfikacja + PD z kompensacją | Strojenie na obiekcie | Sieć-model świata, 50 epizodów |
|---|---|---|---|
| Nominalny | 0,1067 | 0,1067 | 0,1132–0,1137 |
| Nieznany ładunek na końcówce | 0,1092 | 0,1092 | nie liczone |
| Sprężystość w dwóch stawach | 0,1049 | 0,1049 | nie liczone |
| Sprężystość sprzęgająca dwa stawy | 0,1117 | 0,1047 | nie liczone |

- Czas do gotowego regulatora: 15–30 s pracy obiektu i kilka do kilkunastu sekund liczenia, wobec 150 s i ok. 10 minut w ścieżce z siecią; wynik na obiekcie nominalnym jest o 6% lepszy.
- **Granica:** metoda działa, gdy efekt mieści się w założonej postaci równań. Każdy efekt spoza niej kosztował 4–7%, dopóki nie rozszerzyłem modelu; ostatni wiersz tabeli to granica aktualnej wersji.

**Ramię 2-członowe:** polityka neuronowa uczona w zidentyfikowanym symulatorze z 5 epizodów dorównuje polityce z 50 epizodów (0,102 wobec 0,102 na obiekcie nominalnym; 0,110 wobec 0,112 z nieidealnościami serwa). Skrócenie uczenia polityki trzykrotnie kosztuje ok. 2% jakości.

## Korekty własnych wyników (trzy)
1. Punkty odniesienia w modelach językowych miały źle dobrane tempo uczenia; po poprawce zysk tablic spadł z 0,45 do 0,217.
2. Regulatory PID w robotyce były słabo nastrojone; „przewaga nad klasyką z modelem” okazała się remisem.
3. Utożsamiałem obliczenia z energią; po doliczeniu ruchu pamięci oszczędność energii treningu w modelu analitycznym w dużej mierze znika.

## W toku
- Iteracja 53: ten sam test równego czasu przy budżecie 5,7× dłuższym (588 s): punkt odniesienia wobec modelu z jedną warstwą i z czterema warstwami z tablicami (ok. 2,5 h na wolnej maszynie).

## Ograniczenia całości
- Robotyka: wyłącznie symulacja; nic nie było uruchamiane na fizycznym robocie.
- Energia: wyłącznie model analityczny.
- Pomiar wnioskowania: losowe wagi; generacja przelicza całe okno dla każdego tokenu.

## Gdzie co jest
`findings.md` (wpisy iteracji; syntezy 1e–1j; korekta energii 1g; literatura 2026 w 2.6), `results.tsv`, `DEAD_ENDS.md`, `IDEAS_QUEUE.md`, `PREREG.md`, `PROTOCOL.md` (cel v3), `src/`, `tests/` (62 szybkie + 2 wolne), `scripts/`, `reports/`, `to_human/SCALING_ESCALATION.md`.
