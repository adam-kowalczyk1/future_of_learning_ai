# Podsumowanie dla człowieka — stan na 2026-12-02 07:15

**W 30 sekund:** po ok. 12 h zakończonych jest 40 iteracji i siedem Pętli Zewnętrznych. W modelach językowych mały model z tablicami n-gramów i optymalizatorem Muon dochodzi do jakości zwykłego modelu przy 5× mniejszej liczbie tokenów i 18–98× mniejszych obliczeniach treningu — ale to skrót, który słabnie z długością treningu i rozmiarem modelu, a w energii daje dużo mniej niż w obliczeniach. W robotyce (tylko symulacja) rozwiązanie jednego układu równań z 2–5 epizodów zastępuje sieć uczoną z 50. Trwa pomiar czystych czasów i test na pełnej epoce danych.

## Szybkość i dokładność naraz — zmierzone zegarem na nieobciążonej maszynie (07:15)

Po poleceniu „szybkość i dokładność też mają być naszymi atutami” zmierzyłem czas zegarem zamiast liczyć go z obliczeń.

| Model (enwik8) | Bity na bajt po 2000 krokach | Krok treningu | Wnioskowanie wsadowe | Generacja token po tokenie (CPU) |
|---|---|---|---|---|
| Punkt odniesienia: 4 warstwy | 2,123 | 50,7 ms | 707 tys. tok./s | 2,44 ms |
| 1 warstwa + tablice + Muon | 1,858 | 31,3 ms | 2,14 mln tok./s | 0,54 ms |
| 5× większy punkt odniesienia | 1,902 | 113,2 ms | 336 tys. tok./s | 4,98 ms |

- **Model z jedną warstwą i tablicami jest jednocześnie dokładniejszy i szybszy:** o 0,26 bitu/bajt lepszy, trenuje 1,6× szybciej na krok, wnioskuje 3× szybciej wsadowo i 4,5× szybciej token po tokenie. Wygrywa też z 5× większym zwykłym modelem w obu wymiarach.
- **Czas treningu do jakości punktu odniesienia:** 12,4 s zamiast 103,9 s (8,4× krócej), przy wyniku lepszym o 0,07 bitu/bajt. Licząc cały proces z wczytaniem danych: 22 s zamiast 115 s (5,1×).
- **Cena:** pamięć. Model ma 13,5 MB zamiast 1 MB, a trening potrzebuje ok. 7 GiB zamiast 2 GiB.
- **Zegar a obliczenia:** przyspieszenie zegarowe jest 2–8× mniejsze niż wynikałoby z obliczeń (98× mniej obliczeń to 12,7× krótszy trening).
- **Granica:** to mała skala i krótki trening; przewaga dokładności maleje z długością treningu (niżej). Test na pełnej epoce danych trwa.

## Modele językowe (enwik8, mały model, 3 seedy, każda strona strojona osobno)

**Ile kosztuje dojście do jakości punktu odniesienia po 16 M tokenów (2,123 bitu/bajt):**

| Model | Tokeny | Łączne obliczenia treningu | Bity na bajt |
|---|---|---|---|
| Punkt odniesienia: 4 warstwy, AdamW | 16,4 M | 1× | 2,123 |
| 4 warstwy + tablice + Muon | 3,3 M | 5× mniej | 2,029 |
| 1 warstwa (szerokość 96) + tablice + Muon | 3,3 M | 18× mniej | 2,051 |
| 1 warstwa (szerokość 64) + tablice + Muon | 3,3 M | 34× mniej | 2,067 |
| 1 warstwa (szerokość 32) + tablice + Muon | 3,3 M | 98× mniej | 2,110 (na styk) |

**Jak zysk zmienia się z długością treningu (4 warstwy + tablice + Muon wobec punktu odniesienia):**

| Tokeny treningu | Punkt odniesienia | Z tablicami i Muonem | Zysk |
|---|---|---|---|
| 3,3 M | 2,839 | 2,026 | 0,813 |
| 16,4 M | 2,123 | 1,819 | 0,304 |
| 41,0 M | 1,950 | 1,739 | 0,211 |

Cztery zastrzeżenia, bez których te liczby wprowadzają w błąd:

- **To skrót, nie nowa zdolność.** Zysk jest największy tam, gdzie zwykły model jest najmniej nauczony. Maleje z długością treningu (tabela wyżej), z rozmiarem modelu (0,217 → 0,075 przy 5× większym) i z ambicją progu: model z jedną wąską warstwą bije punkt odniesienia przy 41 M tokenów już tylko o 0,05, a model bez warstw uwagi przegrywa.
- **Energia to nie obliczenia (korekta własnego błędu).** Zwykły optymalizator przepisuje w każdym kroku całe tablice. W modelu analitycznym trening 5× krótszy nie oszczędza przez to energii wcale, a „98× mniej obliczeń” to ok. 3× mniej energii. Napisałem optymalizator aktualizujący tylko użyte wiersze: zachowuje jakość i rusza 17× mniej pamięci, ale na tej karcie graficznej działa ok. 2,5× wolniej. Energii nie da się tu zmierzyć bez `sudo`.
- **Koszt w pamięci.** Model rośnie z 1 MB do 5–14 MB.
- **Mechanizm nie jest nowy.** Prace z 2026 r. opisują tablice n-gramów w dużych modelach i podają tam zysk rzędu 1,5–1,9× obliczeń.

**Odrzucone:** statystyki n-gramów zliczone jednym przebiegiem i dodane do wyjścia sieci (2,048 wobec 1,906 dla tablic uczonych); wcześniej — zliczanie zamiast sieci i uczenie ciągłe przez tablice.

## Robotyka (wyłącznie symulacja, ramię 2-członowe)

| Skąd regulator | Prawdziwe epizody | Obiekt nominalny | Z nieidealnościami serwa |
|---|---|---|---|
| Polityka z sieci-modelu świata | 50 | 0,102 | 0,112 |
| Polityka uczona w zidentyfikowanym symulatorze | 10 | 0,102 | 0,109 |
| To samo | 5 | 0,102 | 0,110 |
| To samo | 2 | 0,103 | 0,111 |
| PD z kompensacją z tej samej identyfikacji | 2–10 | 0,107 | 0,120 |

- Identyfikacja to jedno rozwiązanie układu równań na 8 parametrów ruchu (ok. 15 ms) zamiast uczenia sieci-modelu.
- Oszczędność dotyczy prawdziwych epizodów (10–25×), nie obliczeń: uczenie polityki trwa tyle samo.
- **Granica wyniku:** działa, gdy znamy postać równań ruchu. Obiekt testowy różnił się od założeń tylko tarciem, strefą martwą i czujnikami; obiektu o innej budowie ani ramienia o 6 stawach tą metodą nie testowałem. Przy 6 stawach sieć-polityka tylko remisuje z prostym PD (Iteracja 25).

## Korekty własnych wyników (trzy)
1. Punkty odniesienia w modelach językowych miały źle dobrane tempo uczenia; po poprawce zysk tablic spadł z 0,45 do 0,217.
2. Regulatory PID w robotyce były słabo nastrojone; „przewaga nad klasyką z modelem” okazała się remisem.
3. Utożsamiałem obliczenia z energią; po doliczeniu ruchu pamięci oszczędność energii treningu w dużej mierze znika.

## W toku
- Iteracja 42: czyste czasy kroku na nieobciążonej maszynie (pierwszy prawdziwy pomiar czasu).
- Iteracja 40: pełna epoka danych (95 M tokenów), ok. 3 h.
- Potem: najkrótszy zmierzony czas treningu do ustalonej jakości — jedyna miara kosztu, którą da się tu naprawdę zmierzyć.

## Ograniczenia całości
- Robotyka: wyłącznie symulacja; nic nie było uruchamiane na fizycznym robocie.
- LLM: modele do ~3 M parametrów, do 41 M tokenów, jeden korpus; liczby nieporównywalne z literaturą (okna 128 bajtów).
- Energia: wyłącznie model analityczny; czasy dotąd z obciążonej maszyny.

## Gdzie co jest
`findings.md` (wpisy iteracji; syntezy 1e–1h; korekta energii 1g; literatura 2026 w 2.6), `results.tsv`, `DEAD_ENDS.md`, `IDEAS_QUEUE.md`, `PREREG.md`, `src/`, `tests/` (59 szybkich + 2 wolne), `scripts/`, `reports/`, `to_human/SCALING_ESCALATION.md`.
