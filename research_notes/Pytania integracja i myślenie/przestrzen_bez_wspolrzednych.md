# Przestrzeń bez współrzędnych: jak mózg i maszyny zapisują „gdzie”, i co to daje dla uczenia i przenoszenia (wątek B6, stan na 2026-12-05)

Status: W TOKU (plik zapisywany przyrostowo). Tylko literatura; nic nie uruchamiano, żadnych eksperymentów ani kodu projektu.
Notatka do kandydata **T30** (sposób zapisu przestrzeni decyduje o przenoszeniu), z odniesieniami do T27 (czy uczący się system sam wytworzy taki zapis), T28/T29 (mało prób, przenoszenie na podobne zadania). Projekt dotyczy **ogólnych zasad uczenia maszynowego**, nie uczenia robota pisania (pisanie odręczne to osobny projekt właściciela). Zgodnie z korektą właściciela (2026-12-05) proponowane testy opieram na tanich, ogólnych środowiskach: małe symulowane światy, nawigacja w siatce lub w przestrzeni ciągłej, proste sięganie/przesuwanie obiektów w symulacji, gry, abstrakcyjne zadania relacyjne; tanie ramię 6-DoF (SO-ARM100/SO-101) najwyżej jako jedno opcjonalne środowisko. Literatura o pisaniu i motor equivalence została tylko jako dowód o tym, jak zapis przestrzeni daje przenoszenie (jedna krótka podsekcja).

Oznaczenia głębokości czytania: **[PEŁNY]** = pełny tekst przefiltrowany po słowach kluczowych (abstrakt + akapity z wynikami/ograniczeniami); **[ABSTRAKT]** = tylko abstrakt/strona abs/metadane; **[SNIPPET]** = tylko tekst wyniku wyszukiwarki; **[PAMIĘĆ — NIEZWERYFIKOWANE]** = wiedza modelu, nie sprawdzona w tej rundzie (liczby z tej kategorii nie mogą wejść do tez bez sprawdzenia).

Nie powtarzam źródeł już opisanych w `kilka_prob_i_przenoszenie.md` (S15 Instant Policy — graf względny punkty obiektu ↔ chwytak, 1–2 demonstracje; S17 Neural Descriptor Fields — SE(3)-ekwiwariancja, 5–10 demonstracji, >85% sukcesu) — tylko się do nich odwołuję.

## Rejestr źródeł (dopisywany na bieżąco; numeracja P1…)

### Uczenie maszynowe i robotyka

#### P1. Schaeffer, Khona, Koyejo, Fiete 2023 — "Disentangling Fact from Grid Cell Fiction in Trained Deep Path Integrators"
- arXiv:2312.03954 (odpowiedź na krytykę ich pracy NeurIPS 2022 "No Free Lunch from Deep Learning in Neuroscience: A Case Study through Models of the Entorhinal-Hippocampal Circuit", dalej NFL). URL: https://arxiv.org/abs/2312.03954 — **[PEŁNY]** (filtrowany).
- Liczby: w NFL wytrenowano **>11 000** głębokich sieci rekurencyjnych do całkowania ścieżki (path integration) w szerokim przeszukaniu hiperparametrów; **większość nauczyła się całkować ścieżkę, ale mało która miała strojenie podobne do komórek siatki**. Strojenie siatkowe pojawiało się tylko przy specjalnie dobranym nadzorowanym celu „Difference-of-Softmaxes” (DoS) — cel ten **nie poprawia** jakości całkowania ścieżki, a okres siatki jest ustawiany wprost przez hiperparametry DoS wybrane przez badaczy.
- Teza: „unified theory” powstawania komórek siatki w sieciach (Sorscher i in.) to „teoria struktury Fouriera w nadzorowanych celach”, nie teoria całkowania ścieżki; płytkie autoenkodery bez żadnego sygnału prędkości też dają siatki przy celach DoS/DoG. Sieci z celem DoG rozwijają siatki tylko w wąskim, niespójnym przedziale hiperparametrów.
- Ograniczenia: tekst polemiczny autorów krytyki; strona przeciwna (Sorscher, Mel, Ocko, Giocomo, Ganguli) ma własną odpowiedź — tu znana tylko pośrednio.
- Znaczenie dla T27/T30: „sieć ucząca się całkować ruch sama wymyśli kod siatkowy” jest twierdzeniem spornym; zadanie ruchowe samo w sobie **nie wymusza** konkretnego kodu, który neuronaukowiec rozpoznałby jako „przestrzenny”.

#### P2. Yang, Chen, Wang i in. 2024 — "EquiBot: SIM(3)-Equivariant Diffusion Policy for Generalizable and Data Efficient Learning"
- CoRL 2024 (PMLR v270); arXiv:2407.01479. URL: https://arxiv.org/abs/2407.01479 — **[PEŁNY]** (filtrowany; liczby z tabel skalowania nie wyciągnięte — **luka**).
- Architektura gwarantuje, że gdy wejście (chmura punktów sceny + propriocepcja) jest przesunięte, obrócone i **przeskalowane**, wyjście (akcje chwytaka: prędkości 6D) przesuwa się, obraca i skaluje tak samo — „nawet bez pełnego wytrenowania”.
- Liczby: 6 zadań w symulacji; w realu **10 wariantów 6 zadań** mobilnej manipulacji, uogólnienie na nowe obiekty i sceny po **ok. 5 minutach demonstracji ludzkich na zadanie**. Bazowy Diffusion Policy z augmentacją trenowany na skalowaniu obserwacji w zakresie **0,5×–1,5×** (wg wyniku wyszukiwarki) i mimo to słabszy.
- Koszt/założenia: wejście to *object-centric* chmura punktów (trzeba segmentować obiekt); skalowanie całej sceny jest przybliżeniem — fizyka (siła, masa, tarcie) się nie skaluje.
- Znaczenie dla T30: najbliższy znaleziony odpowiednik „wykonaj ten sam ruch większy/obrócony/gdzie indziej bez dodatkowych prób”: gwarancja przez konstrukcję, nie przez dane — ale tylko dla przekształceń wpisanych w architekturę.

#### P3. Wang, Hart, Surovik, Kelestemur, Huang, Zhao, Yeatman, Wang, Walters, Platt 2024 — "Equivariant Diffusion Policy"
- CoRL 2024; arXiv:2407.01812. URL: https://arxiv.org/abs/2407.01812 — **[PEŁNY]** (filtrowany).
- Symetria: obroty wokół osi grawitacji (SO(2) i podgrupa dyskretna C_u). Liczby: 12 zadań MimicGen, **średnio +21,9 pp sukcesu** względem Diffusion Policy przy **100 demonstracjach**; na sprzęcie **20–60 demonstracji** wystarcza na 6 zadań (w tym długie „pieczenie bajgla”), gdzie zwykły Diffusion Policy „działa słabo”.
- Ważny szczegół dla T30: autorzy rozróżniają sterowanie **absolutne** (pozycja chwytaka w układzie świata) i **względne** (przyrost, „velocity control”) i wyprowadzają dla obu reprezentacje grupy — ekwiwariancja nie wymaga rezygnacji z liczb XY, wymaga określenia, *jak liczby transformują się pod obrotem*.
- Ograniczenia: symetria tylko płaska (obrót wokół pionu), dyskretna; brak skali.

#### P4. Zhu, Wang, Biza, Su, Walters, Platt 2022 — "Sample Efficient Grasp Learning Using Equivariant Models"
- RSS 2022; arXiv:2202.09468. URL: https://arxiv.org/abs/2202.09468 — **[PEŁNY]** (filtrowany).
- Liczby: chwytanie z góry (SE(2)) z sieci ekwiwariantnej — dobra aproksymacja funkcji chwytu po **ok. 600 próbach**, czyli **ok. 1,5 h** nauki na prawdziwym robocie, od zera, online. Porównanie skali: inne detektory chwytu trenowane na **>7 mln**, **>2 mln**, **>6,7 mln** chmur, **>700 tys.** symulowanych chwytów.
- Ograniczenia: tylko chwyty z góry (2D), nie 6-DoF; zysk w dużej części z ekwiwariancji (sekcja ablacji), ale też z szeregu sztuczek algorytmicznych.
- Znaczenie: na tanim sprzęcie ekwiwariancja przekłada się na godziny, nie dni — rząd wielkości porównywalny z NJF (2–3 h losowych komend).

#### P5. Zeng, Florence, Tompson i in. 2020 — "Transporter Networks: Rearranging the Visual World for Robotic Manipulation"
- CoRL 2020; arXiv:2010.14406. URL: https://arxiv.org/abs/2010.14406 — **[PEŁNY]** (filtrowany; dokładne wartości tabel nie wyciągnięte).
- Akcja jako *przemieszczenie w przestrzeni obrazu* (gdzie wziąć → gdzie odłożyć), konwolucje dają ekwiwariancję przesunięć, obroty przez obracanie cech. „Orders of magnitude” bardziej oszczędne w danych niż alternatywy; na części zadań **uczenie z 1 demonstracji**; obiekty i strefy docelowe losowo ustawiane i obracane zarówno w treningu, jak i teście, więc 1 demonstracja wymaga niezmienniczości względem nieznanych konfiguracji. Przewyższa nawet bazę z prawdziwymi pozami obiektów (GT-State MLP) — ta ostatnia „nie ekstrapoluje daleko poza rozkład treningowy”.
- Ograniczenia (autorzy): **wrażliwość na kalibrację kamera–robot**; niejasne, jak włączyć siłę/moment do przestrzennej przestrzeni akcji; symulator nie oddaje szumu realnych czujników głębi.
- Znaczenie: bezpośredni kontrprzykład dla „bezwzględne pozy są lepszą reprezentacją” — baza z dokładnymi pozami przegrywa z kodem obrazowo-względnym.

#### P6. Whittington, Warren, Behrens 2022 — "Relating transformers to models and neural representations of the hippocampal formation"
- ICLR 2022; arXiv:2112.04035. URL: https://arxiv.org/abs/2112.04035 — **[PEŁNY]** (filtrowany, bez liczb).
- Transformer z **rekurencyjnym kodowaniem pozycji** odtwarza komórki miejsca i siatki; formalny związek z modelem TEM (TEM-t), z „dramatycznym” zyskiem wydajności względem wersji neuronaukowej. Autorzy zastrzegają: związek jest matematyczny (struktura modelu), nie dowód, że mózg uczy się tych samych reprezentacji.

#### P7. Hill, Lampinen, Schneider, Clark, Botvinick, McClelland, Santoro 2020 — "Environmental drivers of systematicity and generalization in a situated agent"
- ICLR 2020; arXiv:1910.00571. URL: https://arxiv.org/abs/1910.00571 — **[PEŁNY]** (filtrowany).
- Wynik: w świecie siatkowym 2D zmiana widoku z **stałego, allocentrycznego 9×9** na **egocentryczny 5×5 wycentrowany na agencie** utrudniła naukę zadania treningowego, ale **istotnie poprawiła wynik testu uogólniania** (t(8)=2,35, p<0,05), co wyjaśniło większość różnicy w uogólnianiu między światem 3D a pierwotnym 2D. Kontrola: egocentryczne okno w pełni obserwowalne M=0,64 (SD 0,04) vs egocentryczne częściowo obserwowalne M=0,60 (SD 0,14), różnica nieistotna — autorzy wnioskują, że działa **niezmienny układ odniesienia**, nie częściowa obserwowalność. Wartość dla stałego widoku allocentrycznego nie została wyciągnięta z tabeli (**luka**).
- Ograniczenia: 5 replik na warunek; zadanie językowo-przestrzenne w symulacji, nie sterowanie ramieniem.
- Znaczenie dla T30: jeden z nielicznych kontrolowanych testów „egocentryczne vs allocentryczne wejście → uogólnianie”; efekt dodatni, ale umiarkowany, i z kosztem wolniejszej nauki zadania treningowego.

#### P8. Chapin, Machado, Dellandréa, Chen 2026 — "Slot-based Object-Centric Representations…" (SOCR/SBOCR; wersje wcześniejsze arXiv:2505.11563, 2506.19408)
- arXiv:2601.21416 (projekt: spotlight-iros.github.io). URL: https://arxiv.org/abs/2601.21416 — **[PEŁNY]** (filtrowany).
- Wynik: polityki na reprezentacjach slotowych (rozkład sceny na obiekty bez nadzoru) „drastycznie” lepsze od globalnych/gęstych cech (DINOv2, CLIP, R3M itp.) przy przesunięciach **oświetlenia, tekstury i bałaganu** (MetaWorld, LIBERO, real), bez douczania. Słabość: **„slot merging”** przy dużym bałaganie — cechy rozpraszaczy wpadają do slotów zadania; zwiększanie liczby slotów K>10 poprawia odporność OOD (do 0,60 przy K=20), ale obniża wynik w rozkładzie.
- Ograniczenia: tylko autorzy, brak niezależnej replikacji; testowane przesunięcia są **wizualne**, nie geometryczne (pozycja/rozmiar/obrót).
- Znaczenie dla T30: obiektowość pomaga na „wygląd”, ale nie wiadomo z tej pracy, czy na „gdzie/jak duże” — ważne rozróżnienie.
