# Sen, „marzenia” i wzrost sieci — notatka do E11 (2026-12-09 18:17 UTC)

Pomysły użytkownika: model świata budowany od początku („AI dreaming”); pętla imagine → try → fail/succeed → try again → new perspective wpleciona w grę Alicja/Bob (E11); rozwijanie nowych połączeń neuronowych.

## Źródła sprawdzone w tej sesji
- **World Models** (Ha i Schmidhuber 2018, arXiv 1803.10122) [ABS, sprawdzone]: model świata uczony bez nadzoru; agenta można wytrenować całkowicie „we własnym śnie” wygenerowanym przez model świata i przenieść politykę do prawdziwego środowiska.
- **SLEEP framework** (Google Research, Behrouz i Mirrokni; blog — strona zablokowana w tej sesji, treść z omówień [SNIPPET]): naprzemiennie faza aktywna (model przyjmuje dane i trzyma je krótkoterminowo) i faza snu (bez nowych danych: konsolidacja z pamięci krótkotrwałej do nowych „ekspertów” przez destylację wiedzy, z ZWIĘKSZANIEM pojemności modelu w czasie snu). Wg omówień: w ciągłym uczeniu tłumaczenia (m.in. mandżurski, kalamang) prawie zero spadku na wcześniejszych etapach, podczas gdy uczenie w kontekście, Cartridges i zwykłe dostrajanie silnie zapominały; to propozycja badawcza, nie produkt.
- **Asymetryczna gra sama ze sobą** (arXiv 1703.05407; 2101.04882) [ABS] i **AlphaZero** (arXiv 1712.01815) [ABS] — zob. E11.

## Z pamięci, NIESPRAWDZONE w tej sesji (limit zapytań arXiv)
- DayDreamer (Wu i in. 2022, arXiv 2206.14176): model świata Dreamer na prawdziwych robotach, czworonóg uczony od zera w ok. godzinę.
- Utrata plastyczności (Dohare i in., Nature 2024, arXiv 2306.13812): sieci uczone długo i ciągle tracą zdolność uczenia; pomaga odnawianie nieużywanych neuronów („continual backprop”).
- Rosnące i przycinane sieci: NEAT (2002), Progressive Neural Networks (2016), RigL (arXiv 1911.11134: przycinaj i odrastaj połączenia).
- Biologia: sen i odtwarzanie (replay) w hipokampie wiąże się z utrwalaniem pamięci; nowe synapsy powstają przy uczeniu i są przycinane.

## Trzy znaczenia „AI i sny” (z tekstu wklejonego przez użytkownika)
1. Obrazy „jak ze snu” z modeli generatywnych — dla robota bez znaczenia.
2. Odtwarzanie ludzkich snów z fMRI i opisów — powiązane z raportem o Universal Brain Model.
3. Sen jako faza nauki maszyny (model świata, odtwarzanie, konsolidacja, wzrost) — to jest znaczenie użyteczne dla projektu.

## SLEEP — pełny tekst bloga wklejony przez użytkownika (2026-12-09 18:21 UTC) [PEŁNY: blog Google Research, 27.10.2026; praca arXiv 2606.03979; autorzy: Behrouz, Hashemi, Javanmard, Mirrokni]
- Faza aktywna: dane w szybkiej pamięci krótkotrwałej (KV cache, warstwy „wysokiej częstotliwości”).
- Sen — **konsolidacja** (odpowiednik NREM): odblokowanie **wcześniej przygotowanych** bloków ekspertów MoE (niskiego rzędu) w architekturze Hope; „zasiewanie wiedzy” = destylacja (GKD on-policy) + nagroda za podobieństwo semantyczne i odległość Levenshteina; potem „przycinanie synaps” = wyzerowanie tymczasowych parametrów szybkich. Autorzy zastrzegają: działa w STAŁEJ architekturze i według reguł ustalonych przez ludzi — to nie jest wzrost nowych neuronów, tylko odblokowanie zapasu.
- Sen — **marzenia** (odpowiednik REM): router losowo włącza „nietypowych” ekspertów, żeby mieszać dziedziny; model generuje przykłady-sny; filtr oparty na gradientach wybiera te, które najbardziej poprawią model; dostrajanie na najlepszych snach i sprawdzenie, czy poprawiają zadania docelowe (zewnętrzna kotwica).
- Liczby (z wykresów w blogu): uczenie przyrostowe klas — CLINC: Sleep 97, Hope bez snu 93, InCA 89, EWC 80, bez adaptacji 78; Banking: 92 / 84 / 80 / 75 / 72; DBpedia: 89 / 82 / 77 / 71 / 70 (% trafności). Tłumaczenie kolejnych nowych języków (ChrF po nauczeniu obu): mandżurski → angielski Sleep-3 23,9, Sleep-2 22,5, Sleep-1 21,1, bez adaptacji 10,1 (uczenie w kontekście spada z 20,9 do 10,1 po dodaniu drugiego języka); kalamang → angielski 38,1 / 37,2 / 35,6 / 15,4; kreski „trening na jednym języku” leżą blisko wyników Sleep. Wiedza faktograficzna (SQuAD): 48,9% (jedno zadanie), 46,2% (CPT). Matematyka: AIME24 79,2%, AIME25 69,0%, HMMT25 46,1% — lepiej niż SFT, GRPO, OPSD (wg autorów).
- Uwagi [WNIOSEK]: wyniki autorów, bez niezależnej replikacji; najuczciwsze porównanie to „Hope bez snu” (ta sama architektura) — zysk snu 4–8 p.p. w uczeniu przyrostowym klas.

## Przełożenie na robota (do E11b/E11c) [WNIOSEK]
- Dzień = prawdziwe pchnięcia + szybka adaptacja kilku liczb (jak wektor kamery w E7 albo FTM ok. 4 tys. parametrów); pamięć krótkotrwała = bufor ostatnich epizodów.
- Noc/konsolidacja = destylacja bufora do wolnych wag + odblokowanie małego „eksperta” na nowy warunek (np. nowy klocek, nowe tarcie) zamiast nadpisywania starych; potem wyzerowanie szybkich parametrów.
- Noc/marzenia = przebiegi w modelu świata, z losowym mieszaniem ekspertów („ciężki klocek” + „róg stołu”); zostawiamy tylko sny, które poprawiają wynik na stałym zbiorze walidacyjnym (bramka z E10) — kotwica w rzeczywistości.
- Test, który to rozstrzyga: **ciąg warunków** (klocek A → B → C, albo opóźnienie / tarcie / kamera) — mierzymy próby do kryterium na każdym nowym warunku (nasza miara) ORAZ zapominanie poprzednich.
