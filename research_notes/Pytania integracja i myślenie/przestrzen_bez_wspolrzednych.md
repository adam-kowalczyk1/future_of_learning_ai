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

#### P9. Wang, Hu, Song, Walters, Platt 2025 — "A Practical Guide for Incorporating Symmetry in Diffusion Policy"
- NeurIPS 2025; arXiv:2505.13431 (v4 z 18.12.2025). URL: https://arxiv.org/abs/2505.13431 — **[PEŁNY]** (filtrowany).
- Twierdzenie (dowód): **kamera na chwytaku (eye-in-hand) + akcje względne (relative/delta trajectory w układzie chwytaka) dają niezmienniczość SE(3) „za darmo”** — jeśli świat się przesunie/obróci, ani obraz z ręki, ani trajektoria względna się nie zmieniają. Bez specjalnej architektury.
- Liczby (12 zadań MimicGen): relative trajectory > absolute w **10/12** zadań; średnio **+5,9 pp** (sama kamera na ręce z szerokim polem widzenia) i **+7,4 pp** (ręka + kamera zewnętrzna). Ablacja: zamiana względnej trajektorii na absolutną w pełnym modelu: **−11,1 pp** (4 zadania); zamiana wstępnie wytrenowanego enkodera na zwykły CNN: **−19,6 pp** (czyli reprezentacja wizualna ważyła więcej niż układ odniesienia akcji). Ich prosta metoda dorównuje/przewyższa pełne architektury ekwiwariantne.
- **Wynik negatywny wewnątrz pracy:** *delta trajectory* (przyrosty krok po kroku) ma **tę samą gwarancję teoretyczną**, a empirycznie wypada **gorzej od absolutnej o 2,9 pp** średnio (działa tylko w prostych zadaniach). Teoretyczna niezmienniczość ≠ praktyczny zysk.
- Propriocepcja **łamie symetrię**, ale jej usunięcie (ostrzejsze założenie niezmienniczości) **obniża** wynik — kontekst bezwzględny bywa potrzebny. Większość porażek: ograniczenia pojedynczego obrazu z ręki (zasłanianie, brak widoku celu).

#### P10. "Demystifying Action Space Design for Robotic Manipulation Policies" 2026
- ICML 2026; arXiv:2602.23408. URL: https://arxiv.org/abs/2602.23408 — **[PEŁNY]** (filtrowany; autorzy nie odczytani — **luka bibliograficzna**).
- Liczby: **>13 000** przebiegów na prawdziwym robocie dwuramiennym (AgileX), **>500** wytrenowanych modeli, 4 scenariusze. Wynik: **akcje delta konsekwentnie lepsze od absolutnych** we wszystkich paradygmatach uczenia „przy nowoczesnych praktykach”; delta „chunk-wise” (względem początku fragmentu) znacząco lepsze od delta „step-wise”. Przestrzeń przegubów vs przestrzeń zadania: komplementarne — przeguby sprzyjają **stabilności sterowania**, przestrzeń zadania **uogólnianiu**. Autorzy nazywają to kompromisem „learning stability vs control accuracy” (rząd pochodnej) i „learning alignment vs execution robustness” (układ przestrzenny).
- Znaczenie: największe znalezione badanie wprost porównujące zapis bezwzględny i względny; wspiera T30 co do kierunku, ale pokazuje, że korzyść zależy od szczegółów (chunk vs step).

#### P11. "Do You Need Proprioceptive States in Visuomotor Policies?" 2025
- arXiv:2509.18644. URL: https://arxiv.org/abs/2509.18644 — **[PEŁNY]** (filtrowany; autorzy nie odczytani).
- „State-free Policy”: usunięcie wejścia z propriocepcji (bezwzględnej pozy ramienia), akcje **względne w układzie końcówki**, dwie szerokokątne kamery na nadgarstku. Średni sukces przy przeniesieniu na nowe położenia: **wysokość 0% → 85%**, **poziomo 6% → 64%** (pick-and-place, składanie koszuli, manipulacja całym ciałem, kilka robotów).
- Mechanizm wg autorów: bezwzględny stan pozwala „zapamiętać trajektorię” zamiast patrzeć na scenę — klasyczny skrót (shortcut). Warunek: pełna obserwacja zadania z kamer na ręce.
- Znaczenie dla T30: najmocniejszy liczbowy wynik „zapis względny daje przeniesienie na nowe miejsca”; jednocześnie pokazuje, że **samo dodanie bezwzględnych współrzędnych na wejście może zniszczyć przenoszenie** (efekt skrótu), nawet jeśli informacja względna też jest dostępna.

### Neuronauka (kody przestrzeni w mózgu)

#### N1. Hafting, Fyhn, Molden, Moser, Moser 2005 — "Microstructure of a spatial map in the entorhinal cortex"
- Nature 436:801; DOI 10.1038/nature03721. URL: https://europepmc.org/article/MED/15965463 (rekord) — **[ABSTRAKT]**.
- Komórki siatki (grid cells) w dMEC: aktywne, gdy pozycja zwierzęcia pokrywa się z dowolnym wierzchołkiem regularnej siatki trójkątów równobocznych. Sąsiednie komórki mają wspólną orientację i odstęp, różne fazy; odstęp i rozmiar pól rosną od grzbietowej do brzusznej części. Mapa **zakotwiczona w punktach orientacyjnych, ale trwa w ich braku** → część mapy opartej na całkowaniu ścieżki.
- Liczby odstępów (ok. 30 cm do kilku metrów) — **[PAMIĘĆ — NIEZWERYFIKOWANE]**.

#### N2. Høydal, Skytøen, Andersson, Moser, Moser 2019 — "Object-vector coding in the medial entorhinal cortex"
- Nature 568:400; DOI 10.1038/s41586-019-1077-7 — **[ABSTRAKT]** (obcięty; liczby z wyników niedostępne).
- Komórki wektora obiektu (object-vector cells): strzelają, gdy zwierzę jest w określonej **odległości i kierunku od dowolnego obiektu** — kod relacyjny „ja względem rzeczy”, ogólny dla obiektów. Odsetek komórek i stabilność przy przesuwaniu obiektów — **[PAMIĘĆ — NIEZWERYFIKOWANE]**: ok. 10% komórek MEC, pole „przesuwa się razem z obiektem”, kierunek w układzie allocentrycznym.

#### N3. Alexander, Carstensen, Hinman, Raudies, Chapman, Hasselmo 2020 — "Egocentric boundary vector tuning of the retrosplenial cortex"
- Science Advances 6:eaaz2322; PMC7035004. URL: https://europepmc.org/article/PMC/PMC7035004 — **[PEŁNY]** (filtrowany).
- Liczby: z 555 neuronów RSC **45,8%** ma istotne korelacje przestrzenne; **17,3% (96/555)** to egocentryczne komórki granic (EBC) — strzelają, gdy granica jest w określonym kierunku i odległości **względem zwierzęcia**; 19,1% przy progu prędkości >5 cm/s; 21,4% gdy kierunek liczony względem kierunku ruchu (ale strojenie silniejsze względem kierunku głowy: MRL 0,22 vs 0,14). Kod niezależny od samego ruchu i **niezmienny względem kontekstu**; autorzy interpretują go jako ogniwo transformacji egocentryczne ↔ allocentryczne.
- Ograniczenia: szczury, puste areny; korelacja, nie przyczynowość.

#### N4. Georgopoulos, Schwartz, Kettner 1986 — "Neuronal population coding of movement direction"
- Science 233:1416; DOI 10.1126/science.3749885 — **[ABSTRAKT]**.
- Pojedyncze neurony kory ruchowej są **szeroko** strojone do kierunku ruchu w 3D, a mimo to ruch jest precyzyjny: suma wektorów preferowanych kierunków ważona aktywnością (**population vector**) wskazuje kierunek ruchu. Kod bez osi XY: kierunek jest „głosowaniem” wielu szerokich jednostek.
- Ograniczenie znane z późniejszej literatury: kora ruchowa koduje też siłę, prędkość, pozę ramienia; wektor populacyjny to odczyt, a nie dowód, że mózg „liczy” kierunek tą metodą — **[PAMIĘĆ — NIEZWERYFIKOWANE]**.

#### N5. Sreenivasan & Fiete 2011 — "Grid cells generate an analog error-correcting code for singularly precise neural computation"
- Nature Neuroscience 14:1330; DOI 10.1038/nn.2901 — **[ABSTRAKT]**.
- Kod siatkowy (kilka modułów o różnych okresach) z zaszumionymi neuronami pozwala idealnemu obserwatorowi oceniać położenie z dokładnością „jakościowo innej klasy” niż znane sensoryczne i ruchowe kody populacyjne; prosta sieć potrafi korygować błędy kodu. Odpowiedź na pytanie „czy kod przestrzenny traci precyzję?” — **niekoniecznie**: wielomodułowy kod okresowy może być *bardziej* precyzyjny niż pojedyncza liczba z szumem, przy tej samej liczbie neuronów. Wzrost zasięgu wykładniczy z liczbą modułów — **[PAMIĘĆ — NIEZWERYFIKOWANE]**.

#### N6. Banino, Barry, Uria, Blundell, Lillicrap, Mirowski, …, Kumaran 2018 — "Vector-based navigation using grid-like representations in artificial agents"
- Nature 557:429; DOI 10.1038/s41586-018-0102-6 — **[ABSTRAKT]** (obcięty).
- Sieć rekurencyjna uczona całkowania ścieżki (z nadzorem na kodach komórek miejsca i kierunku głowy) wykształciła jednostki podobne do komórek siatki; agent RL z tą reprezentacją lokalizował cele w nieznanych i zmiennych środowiskach, wykazywał skróty (shortcuts) i „przewyższał profesjonalnego gracza” — **[PAMIĘĆ — NIEZWERYFIKOWANE]** co do dokładnych liczb (dropout 50% w warstwie liniowej był potrzebny do powstania siatek — **[PAMIĘĆ — NIEZWERYFIKOWANE]**; to jeden z „wtrąconych” wyborów krytykowanych w P1).
