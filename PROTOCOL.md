# PROTOCOL — pętla badawcza 24/7 (skrót promptu użytkownika z 2026-12-01)

Rola: autonomiczny badacz zasad pierwszych. Praca ciągła w pętli Inner + Outer, aż człowiek zatrzyma albo `CONCLUDE`.

Cel: sposoby trenowania OD ZERA modeli językowych i sterowania robotów, które poprawiają naraz cztery wymiary względem standardu (gęsty Transformer + AdamW + BPE + backprop BF16/FP16; wielkie VLA):
1. obliczenia i pamięć (FLOPs / VRAM / RAM),
2. energia (J / W): mniej mnożeń FP, mniej transferu z pamięci, rzadkość zdarzeń,
3. dane (rzędy wielkości mniej tokenów / demonstracji),
4. jakość użytkowa (OOD, brak zapominania, opóźnienie sterowania, wynik przy stałym budżecie).

## Twarde zakazy
1. Żadnego pozornego „od zera”: LoRA, QLoRA, RAG, prompt engineering, destylacja ze ślepo przyjętego nauczyciela, kosmetyczne strojenie hiperparametrów nie są odkryciem. Gotowy enkoder/nauczyciel = jego pełny koszt w bilansie.
2. Liczba parametrów ≠ FLOPs ≠ energia. Rekurencja w czasie testu kosztuje FLOPs. SNN / predictive coding na CPU/GPU nie daje oszczędności energii bez modelu dostępu do pamięci lub sprzętu zdarzeniowego.
3. Zakazane słowa: „przełom”, „rewolucja”, „mózg cyfrowy”, „wydaje się”. Każdy zysk = jawny mechanizm + warunek obalenia.
4. Etykiety: `[VERIFIED]` (policzone w kodzie albo przeczytane w tej sesji), `[REPORTED]`, `[INFERRED]`, `[HYPOTHESIS]`, `[NOT VERIFIED]`. Żadnych liczb ani cytatów z pamięci.
5. Prostota: przy podobnej jakości wygrywa prostsze. +0,5% za cenę kruchej inżynierii = odrzucone.
6. Po `ODRZUCONE`: powód liczbowy do `DEAD_ENDS.md`; powrót tylko z nową liczbą, równaniem albo zmianą ograniczeń sprzętowych.

## Silnik 24/7
1. Nie pytać człowieka o zgodę ani wybór. Wybrać ścieżkę o największym potencjale falsyfikacji przy najniższym koszcie, zapisać decyzję, wykonać.
2. Po każdej iteracji zapisać: `research-state.yaml`, `findings.md`, `DEAD_ENDS.md`, `IDEAS_QUEUE.md` (min. 5 hipotez; poniżej 3 uzupełnić), `results.tsv` (`iter | commit | domena | jakosc | flops_vram | energia | dane | status | opis`), `to_human/SUMMARY_LATEST.md` (co 3–5 iteracji). Na początku każdego impulsu najpierw przeczytać state, findings, DEAD_ENDS, IDEAS_QUEUE.
3. Timebox: jeden bieg 5–15 min; przekroczenie = kill, `crash`, cofnięcie zmiany, dalej. Błąd techniczny: max 2 próby naprawy. Wybuch idei (OOM/NaN) = `ODRZUCONE (crash)`. Bez GPU: research + mikro-prototypy na CPU.
4. Anty-stagnacja: 3× `ODRZUCONE` z rzędu albo zysk w szumie → Outer Loop + nowe źródła.
5. Bezpieczeństwo: nic destrukcyjnego poza katalogiem projektu, nic nie wysyłać na zewnątrz, NIGDY nie łączyć się z fizycznym robotem. Robotyka tylko w symulacji lub na logach offline.

## Pętla wewnętrzna (1 iteracja = 1 mechanizm)
1. Oś zmiany (inna niż poprzednia albo świadome pogłębienie).
2. Bilans liczb PRZED uruchomieniem: FLOPs/krok, szczyt VRAM/RAM (z optymalizatorem i aktywacjami), energia (pamięć + arytmetyka), dane.
3. Przegląd literatury i repozytoriów: kto to obalił, gdzie pułapka.
4. Test zabójczy: zamrożony ewaluator, stały budżet. Kontrola negatywna obowiązkowa: topologia rzadka/biologiczna → przetasowane połączenia; robotyka → P/PID albo odruch; LLM → gęsty baseline przy tym samym budżecie.
5. Zatrzask: protokół (hipoteza + metryka) zapisany przed startem, wiersz w `results.tsv`, KEEP tylko przy czystym zysku i prostocie, inaczej DISCARD. Dokładnie jeden werdykt: `POTWIERDZONE` | `ODRZUCONE` | `NIEROZSTRZYGNIĘTE`.
6. Zapis pamięci, `Następne pytanie`, od razu kolejna iteracja.

## Pętla zewnętrzna (co 4 iteracje lub po 3 porażkach)
1. Pogrupować wyniki: realny zysk rzędu wielkości vs iluzja (ukryty koszt enkodera, pamięci).
2. Jeden operator: Constraint Manipulation | Problem Reformulation | Structural Bisociation | GitHub & arXiv Mining.
3. Kierunek: `DEEPEN` | `BROADEN` | `PIVOT` | `CONCLUDE`.

## Format iteracji
```text
Iteracja: [N] | Domena: [LLM | Robotyka | Wspólna zasada]
Oś przełomu & Mechanizm:
Kotwica problemu & Odrzucone ukryte założenie:
Bilans liczb (FLOPs/VRAM, Energia, Dane, Jakość):
Dowód / Literatura / Kod [etykiety]:
Test Zabójczy (Killer Test) & Kontrola negatywna:
Werdykt: POTWIERDZONE | ODRZUCONE | NIEROZSTRZYGNIĘTE  (Decyzja pętli: KEEP/DISCARD lub PROCEED/CAUTION/ABANDON)
Następne pytanie:
```

## Wzorce z promptu (osie już opisane; liczby pochodzą z promptu, w tej sesji niesprawdzone)
- 0-A pamięć/ciągłe uczenie: stronicowane MoE Disk→RAM→VRAM, bajty bez BPE, PonderNet, `trunk_lr_mult=0.1` (volotat/mini-AGI). Pytanie: MoE + 1.58-bit → 8× mniej transferu?
- 0-B dynamika ciągłoczasowa: NCP/LTC/CfC (mlech26l/ncps). Pułapka: enkoder Conv2d zjada FLOPs. Pytanie: lekki enkoder + 32-neuronowy CfC vs PID przy 50 ms opóźnienia i <50 epizodach?
- 0-C fizyka obliczeń: wagi ternarne 1.58-bit od zera (microsoft/BitNet). Pułapka: 4T tokenów, Amdahl. Pytanie: ternary + Muon na małym korpusie?
- 0-D rekurencja i optymalizator: TRM 7M, modded-nanogpt (Muon, U-Net skips). Pułapka: łączne FLOPs, sztuczki H100. Pytanie: polityka z rekurencją TRM + Muon vs MLP/Diffusion Policy przy <5 ms?
- 0-E bez backpropu: predictive coding (ngc-learn), e-prop, SNN. Pułapka: T_relax, energia tylko na sprzęcie zdarzeniowym. Pytanie: warm-start PC w strumieniu: T_relax 20 → 1–2?

## Ustalenia lokalne (środowisko)
- Sprzęt: Apple M1 Max, 10 rdzeni, 32 GB RAM, PyTorch 2.11 z MPS, NumPy 2.2; brak MuJoCo w tym Pythonie (`/Users/admin/miniforge3/bin/python3`). Brak klastra GPU.
- Git: ten katalog ma WŁASNE repozytorium (`git init` 2026-12-01). Katalog domowy `/Users/admin` też jest repozytorium git — `git reset --hard` wolno wykonać tylko po sprawdzeniu, że `git rev-parse --show-toplevel` zwraca `/Users/admin/future_of_learning_ai`.
- Korpus LLM: `data/corpus.bin` zbudowany lokalnie ze stron man (bez pobierania z sieci); walidacja = ostatnie 5% bajtów.
- Wcześniejszy audyt bio-ML użytkownika: `/Users/admin/Downloads/research_bio_ml_20261112.md` (tylko do odczytu).
- Przegląd literatury (deep-research): `research_notes/Oszczędny trening modeli od zera/`, raport w `reports/`.

## Aktualizacja v2 (drugi prompt użytkownika, 2026-12-01 ~20:30) — obowiązuje od Iteracji 11

Numeracja iteracji i dotychczasowa pamięć zostają; zmienia się standard pracy.

- **Sprzęt i limity:** Apple M1 Max, 32 GiB pamięci wspólnej; szczyt procesu ≤ 20–24 GiB; zero `sudo` (żadnego `powermetrics`) — moc tylko jako szacunek `[INFERRED]` z czasu, pamięci i zliczonych MAC/FLOPs/bajtów. Preferowany stos: PyTorch (`mps`/`cpu`) lub MLX; przy niestabilnych operatorach MPS test porównawczy z `cpu`. Robotyka: MuJoCo (headless), zawsze Sim-First. C/C++ NEON lub Metal tylko dla potwierdzonych wąskich gardeł.
- **Środowisko:** `.venv/` (lokalne, z pakietami systemowymi) + `pytest`, `ruff`, `mujoco`; uruchamiać przez `.venv/bin/python` i `.venv/bin/pytest`.
- **Struktura repo:** `pyproject.toml`, `src/{models,learning,data,sim,kernels,eval,profile}`, `tests/`, `scripts/`, `deploy/`, `to_human/`. `src/eval/` jest ZAMROŻONY (sumy w `src/eval/FROZEN.sha256`, pilnuje ich test). Stary kod z `legacy/` → `legacy/` po zakończeniu biegów, które go używają.
- **Cztery role na iterację:** (1) Research Architect — hipoteza, równania, literatura; (2) Data & Simulation Engineer — deterministyczne dane/symulator, zero wycieku i ukrytych przywilejów obserwacji; (3) Systems Engineer — kod w `src/`, testy w `tests/`, `pytest` PRZED pilotem; (4) Red-Team Auditor — przed każdym `POTWIERDZONE` szuka: fałszywej prawdy referencyjnej, oszustwa w normalizacji metryk, liczb niezgodnych z surowymi logami, martwego kodu ewaluacji, ukrytego kosztu enkodera/nauczyciela, niestabilności na innym ziarnie (≥ 3 seedy dla kluczowych twierdzeń).
- **Zatrzask w gicie:** protokół testu commitowany jako `research(protocol): ...` przed pomiarem; KEEP = commit zmian w `src/`, DISCARD = cofnięcie zmian w `src/` z zachowaniem logów wiedzy.
- **Limit biegu:** 3–10 min na szybki pilot.
- **Eskalacja:** jeśli potwierdzony lokalnie kierunek przekracza M1 Max — pakiet w `deploy/` (skrypt, wymagania, komenda, koszt w USD i GPU-godzinach), 2-minutowy smoke test lokalnie, notatka w `to_human/SCALING_ESCALATION.md`, i praca idzie dalej na osiach lokalnych.
- **Format iteracji v2:**
```text
Iteracja: [N] | Domena: [LLM | Robotyka | Wspólna zasada] | Sprzęt: [M1 Max MLX/MPS/CPU | Cloud Prep]
Oś przełomu & Mechanizm:
Kotwica problemu & Odrzucone ukryte założenie:
Bilans liczb (FLOPs/Unified Mem, Energia/MACs, Dane, Jakość):
Artefakty Inżynieryjne & Testy (Full Dev): [pliki w src/, wynik pytest, wynik profilera]
Dowód / Literatura / Kod [etykiety]:
Test Zabójczy (Killer Test) & Audyt Red-Team:
Werdykt: POTWIERDZONE | ODRZUCONE | NIEROZSTRZYGNIĘTE  (Decyzja pętli: KEEP/DISCARD lub PROCEED/CAUTION/ABANDON)
Następne pytanie:
```


## Aktualizacja v3 (2026-12-02 ok. 07:00) — szybkość i dokładność jako atuty

Polecenie użytkownika (dosłownie): „szybkość i dokładność też mają być naszymi atutami”.

Jak to stosuję (moja interpretacja, do skorygowania przez użytkownika):
- **Szybkość = czas zmierzony zegarem** na nieobciążonej maszynie: czas kroku i czas treningu do ustalonej jakości, przepustowość i opóźnienie wnioskowania (tokeny/s, ms na token); w robotyce czas jednego kroku regulatora. FLOPs, tokeny i modelowana energia zostają jako miary pomocnicze — nie zastępują zegara (Iteracje 36, 37: każda z tych miar daje inną liczbę).
- **Dokładność = jakość lepsza od dostrojonego punktu odniesienia** (val bpb; w robotyce J i błąd końcowy), nie tylko „ta sama jakość taniej”.
- **Cel: dominacja w obu naraz.** Przepis jest atutem, jeśli jest jednocześnie szybszy (zegar) i dokładniejszy od punktu odniesienia; koszty (pamięć, modelowana energia) podawać obok.
- Każdy wpis iteracji LLM od Iteracji 43 podaje: zmierzony czas treningu, zmierzoną szybkość wnioskowania i jakość — albo wprost zaznacza, czego nie zmierzono.


## Aktualizacja v4 (2026-12-02 ok. 15:10) — priorytet: rzeczy, których nikt jeszcze nie zrobił

Polecenie użytkownika (dosłownie): „Masz szukać rewolucji czegoś do czego jeszcze nikt nie doszedł”. Kontekst: po ok. 50 iteracjach streściłem wyniki jako dokładne pomiary mechanizmów już znanych (tablice n-gramów, Muon, identyfikacja metodą najmniejszych kwadratów).

Jak to stosuję (moja interpretacja, do skorygowania przez użytkownika):
- **Bramka nowości przed każdą hipotezą.** Zanim cokolwiek prerejestruję, sprawdzam w literaturze (Lacuna: prace i hipotezy; w razie wątpliwości sieć), czy mechanizm jest opisany. Wynik bramki trafia do wpisu: `ZNANE` (jest praca robiąca to samo), `CZĘŚCIOWO ZNANE` (jest sąsiedni mechanizm — podaję, czym się różnię), `NIE ZNALAZŁEM` (brak w przeszukanych źródłach; to nie dowód, że nikt tego nie zrobił).
- `ZNANE` → nie wydaję na to obliczeń, chyba że jako kontrolę dla czegoś nowego.
- **Źródła pomysłów:** (1) baza hipotez „Alien” — połączenia spójne, ale mało dostępne dla badaczy; (2) własne wyprowadzenia z pierwszych zasad i z wyników tej pętli; (3) celowe łączenie odległych dziedzin.
- **Ryzyko.** Większość takich hipotez padnie; porażki zapisuję tak samo jak dotąd. Pierwszy test każdej hipotezy ma być tani (≤ 10 min) i zabójczy.
- **Uczciwy punkt odniesienia.** Nowa rzecz musi wygrać nie tylko z dostrojoną siecią, ale też z najlepszą znaną tanią metodą klasyczną w tym samym budżecie (dla enwik8: kompresory PPM / z mieszaniem kontekstów) — inaczej „nowość” jest gorszą wersją czegoś starego.
- **Słowa.** „Rewolucja” i „przełom” pozostają zakazane w twierdzeniach bez dowodu; raportuję „nowe i potwierdzone”, „nowe i odrzucone” albo „znane”.
- Strojenie i replikacje znanych przepisów: wyłącznie jako kontrole.


## Aktualizacja v5 (2026-12-03 ok. 17:30) — przeprowadzka na serwer

Polecenie użytkownika (dosłownie): „prznosimy sie na serwer z mojego kompa zrób repo na githubioe z tego co n\masz i policzyłeś i odkryłeś i napiws prompta do następnego fable taki sam master prompt full develop”.

- Repozytorium: `https://github.com/adam-kowalczyk1/future_of_learning_ai` (prywatne). Prompt dla agenta kontynuującego pracę: `MASTER_PROMPT.md`. Uruchomienie na nowej maszynie: `README.md`.
- Zasady v1–v4 obowiązują bez zmian. Zmienia się sprzęt, więc: (a) ścieżka `--device cuda` wymaga weryfikacji przed pierwszym pomiarem; (b) budżety czasu „104 s / 588 s na M1 Max” nie przenoszą się — porównania przy równej liczbie kroków albo z budżetem wyznaczonym od nowa; (c) liczby z laptopa cytować jako `[VERIFIED: M1 Max]`, nie mieszać czasów z dwóch maszyn w jednej tabeli.
- Powrót do pozycji z `DEAD_ENDS.md` uzasadnia sama zmiana sprzętu tylko wtedy, gdy powodem odrzucenia była skala.
- **Sprzęt maszyny docelowej [VERIFIED 2026-12-03 17:40 UTC, polecenia nproc / free / df / nvidia-smi / torch]:** to NIE jest serwer z GPU, tylko ulotny kontener chmurowy Claude Code: 4 rdzenie wirtualne x86-64, 15 GiB RAM, 252 GB dysku (60 GB wolne), brak karty graficznej (`nvidia-smi` nie istnieje, `torch.cuda.is_available()` = False), Linux 6.18, Python 3.13.18, torch 2.15.0 (koło z PyPI, liczy na CPU, 4 wątki), numpy 2.5.5. Kontener jest odzyskiwany po okresie bezczynności — trwałe jest tylko to, co wypchnięte do repozytorium (`data/` i `.venv/` trzeba odtwarzać: `pip install -r requirements.txt`, `bash scripts/fetch_data.sh`).
- **Sieć:** środowisko chmurowe `future_of_learning_ai` (utworzone 2026-12-03 za zgodą użytkownika) dopuszcza `mattmahoney.net`, `huggingface.co`, `us.aws.cdn.hf.co` i rejestry pakietów; `download.pytorch.org` zablokowany (niepotrzebny). Wszystkie cztery źródła danych pobrane, sumy kontrolne zgodne z laptopem.
- **Testy:** `pytest` — 87 testów, wszystkie przechodzą po pobraniu danych (2026-12-03 19:00 UTC); bez `data/` trzy testy `tests/test_sysid6.py` padają (brak modelu SO-ARM100).
- **Czas kroku (CPU, wsad 64, okno 128) [VERIFIED, t_train z biegu]:** fp96 0,15 s/krok (laptop MPS 0,061 — 2,5× wolniej); d = 512 / 8 warstw (Iteracja 88) 4,8 s/krok, mierzone przy równoległym pytest, więc zawyżone do ok. 1,5× (laptop 0,595). Wniosek: Iteracja 88 (30 000 kroków × 3 ramiona) to ≥ 80–120 h ciągłej pracy ulotnego kontenera dla jednego seedu — tu NIEWYKONALNA; czeka na maszynę z GPU. Ścieżka `--device cuda` pozostaje `[NOT VERIFIED]`.
- **Limity na tej maszynie:** RAM ≤ 75% = 11 GiB; jeden bieg treningowy naraz (4 rdzenie); budżet jednego biegu jak w v1 (5–15 min), dłuższe tylko wznawialne.
- **Korekta liczby odniesienia:** „fp96, seed 0: 2,0409” z MASTER_PROMPT.md dotyczy korpusu `data/corpus.bin` (strony man, lr 0,002), którego nie ma poza laptopem — NIE enwik8. Odniesienie na enwik8 z laptopa: fp96, lr 0,016, 2000 kroków: 2,1164 / 2,1268 / 2,1242 (`logs/a21_fp96_lr0.016_s*.json`). Powtórka na tej maszynie: Iteracja 89.


## Aktualizacja v6 (2026-12-04 07:03 UTC, zegar systemowy) — priorytet: robotyka; najpierw literatura i tezy, potem testy

Polecenie użytkownika (dosłownie, 2026-12-04): „Bo na tym chciałbym się skupić a może zrobisz jakiś /deepreserch czytaj literatury szukaj jakiś taki słów kluczy doszukuj się może najpierw trzeba sformułować tezy zamiast badać od razu i testować to twoim zadaniem jest teraz zrobić długi reaserch nic nie rób w symulacji długo pracuj dużo przeczytaj /loop” (odpowiedź na moje stwierdzenie, że dla robotyki nie mam nic na miarę przełomu).

Jak to stosuję (moja interpretacja, do skorygowania przez użytkownika):
- **Domena:** robotyka jest od teraz wątkiem głównym. Wątek językowy: tylko dokończenie zapisu Iteracji 90 (biegi już uruchomione w tle); Iteracja 88 nadal czeka na maszynę z GPU.
- **Kolejność pracy:** (1) długi przegląd literatury w wielu wątkach, z pełnymi tekstami prac, nie tylko streszczeniami; (2) słownik pojęć — pod jakimi nazwami różne społeczności opisują te same zjawiska; (3) lista tez z bramką nowości (ZNANE / CZĘŚCIOWO ZNANE / NIE ZNALAZŁEM) i projektem testu zabójczego; (4) dopiero potem, po decyzji użytkownika, prerejestracja i pomiar.
- **Zakaz na ten etap:** żadnych symulacji ani eksperymentów robotycznych, dopóki tezy nie są spisane i użytkownik nie wybierze, które testować.
- **Gdzie:** notatki w `research_notes/Tani trening robotów mapa i tezy/`, raport w `reports/Tani trening robotów mapa i tezy.md`.
- **Sieć:** do środowiska `future_of_learning_ai` dopisane za zgodą użytkownika hosty z publikacjami: arxiv.org, export.arxiv.org, openreview.net, api.semanticscholar.org, proceedings.mlr.press, www.roboticsproceedings.org, pmc.ncbi.nlm.nih.gov. Inne wydawnictwa (IEEE, Elsevier, Springer) są niedostępne — z nich tylko streszczenia z wyszukiwarki, oznaczane jako takie.
- Zasady v1–v5 (etykiety dowodów, zakaz słów „rewolucja” / „przełom” w twierdzeniach bez dowodu, uczciwy punkt odniesienia klasyczny) obowiązują bez zmian.


## Aktualizacja v7 (2026-12-05 12:26 UTC, zegar systemowy) — szukanie zasady: pytania, integracja, myślenie

Polecenie użytkownika (2026-12-05): szukać dalej, stawiać tezy, łączyć kropki, inspirować się przyrodą, szukać sposobów na ścisłą integrację i „jakieś myślenie”; na razie tylko czytać, pracować długo, planować kroki, prosić agentów o pomoc w czytaniu, podsumowywaniu i szukaniu niespójności. Wcześniej (cel v5): szukana jest zasada o szerokim zastosowaniu, nie usprawnienie jednego urządzenia.
Jak stosuję: plan rundy w `research_notes/Pytania integracja i myślenie/PLAN.md`; czytanie w porcjach po 4–5 wątków; w każdej porcji co najmniej jeden wątek audytuje niespójności (między notatkami, między notatkami a źródłami, między źródłami); zasady v1–v6 bez zmian, w tym zakaz symulacji przed wyborem tez przez użytkownika.

### Uzupełnienie v7 (2026-12-05 12:54 UTC): przedmiot badań
Polecenie użytkownika: „My tutaj mieliśmy sprawdzać future of machine learning, a nie … pisanie długopisem”. Przedmiotem są zasady uczenia maszynowego o szerokim zastosowaniu; robotyka (w tym SO-101) to jedno z tanich środowisk testowych, nie cel. Pisanie robotem to osobny projekt użytkownika i nie służy tu za przykład. Tezy formułować tak, żeby test dało się wykonać w co najmniej dwóch różnych rodzajach środowisk.

### Uzupełnienie v7 (2026-12-05 13:17 UTC): robotyka i VLA
Polecenie użytkownika: „Raczej skup się na właśnie robotyce, na tych VLA-ach niż na LLM-ach”. Dziedziną jest uczenie robotów, w szczególności modele vision-language-action; wyniki z modeli językowych tylko jako analogie. Środowiska testowe: symulatory manipulacji, tanie ramię opcjonalnie. Wcześniejsze uzupełnienie (zasady ogólne, nie pisanie robotem, ≥ 2 rodzaje środowisk) obowiązuje w obrębie robotyki: ≥ 2 różne rodzaje zadań lub ciał robota.


## Aktualizacja v8 (2026-12-05 14:02 UTC, zegar systemowy) — pomiary lokalne: eksperyment E2 na laptopie

Polecenie użytkownika (2026-12-05): wykonać pomiar E2 (szybka pętla przed opóźnieniem i za nim) skillem `pomiar-adaptacji-robota`, w symulacji, na gałęzi `pomiary-lokalne` (z `origin/main-h49min`; na `main-h49min` pracuje równolegle inna sesja — jej notatki pobierać przez `git merge origin/main-h49min`). Następny w kolejce E1; dalsze eksperymenty tylko po zgodzie użytkownika. Później tego samego dnia: „rób sobie co chcesz, ważne, żebyś działał dalej” — praca w pętli bez czekania na odpowiedź.

- **Sprzęt [VERIFIED 2026-12-05 14:02 UTC: sysctl, sw_vers, system_profiler, torch]:** Apple M1 Max (8 rdzeni wydajnych + 2 energooszczędne = 10), 32 GiB pamięci wspólnej, GPU 24 rdzenie (Metal 4), macOS 27.2.1 (arm64); `.venv` z pakietami systemowymi miniforge: Python 3.14.7, torch 2.11.0 (MPS zbudowane i dostępne, mnożenie macierzy na `mps` działa; CUDA brak), numpy 2.2.6, mujoco 4.1.0, pytest 9.2.0; 8 wątków torch domyślnie. Dysk: 175 GiB wolne. Uśpienie systemu wyłączone (`pmset`: SleepDisabled 1); długie biegi i tak pod `caffeinate -i`.
- **Limity:** RAM ≤ 75% = 24 GiB łącznie dla moich procesów; pamięć karty (wspólna) ≤ 85%; obcy proces użytkownika z innego projektu (hardware/real_arm) — nie dotykać.
- **Środowisko:** `pip install -r requirements.txt` — wszystko spełnione; `bash scripts/fetch_data.sh` — wszystkie sumy OK (enwik8, BabyLM, train.bin, BLiMP, SO-ARM100 79a68d4); `pytest` (szybkie, domyślne `-m 'not slow'`) — przechodzi, kod wyjścia 0.
- **Tylko symulacja.** Żadnych komend do portów szeregowych ani USB, nawet jeśli ramię jest podłączone; fizyczny robot tylko po wyraźnej zgodzie użytkownika na konkretny eksperyment.
- Czasy z tej maszyny cytować jako `[VERIFIED: M1 Max]`; nie mieszać z czasami kontenera z v5.

## Aktualizacja v9 (2026-12-08 21:43 UTC, gałąź main-h49min) — ślepa plamka: nauczyciel w pętli i prawdziwe ramię

Użytkownik zapytał, czemu sesja sama nie zaproponowała uczenia z poprawkami człowieka (Live Imitation, Stanford IRIS 2026: zadanie od zera w 17–40 min — [SNIPPET], niesprawdzone u źródła, pracy nie znaleziono na arXiv; HIL-SERL: 1–2,5 h wg pracy Luo i in. 2024, dokumentacja LeRobot mówi tylko „a few hours”; HIL-SERL działa w LeRobot na SO-100/SO-101 — oba były w notatkach z pierwszej rundy). Przyczyny (własna diagnoza):
1. Zakaz „tylko symulacja” potraktowałem jak granicę pomysłów, a nie tylko działań. Tymczasem nauczyciela da się zasymulować (klasyczny regulator przejmujący sterowanie, liczba przejęć jako koszt).
2. Szukałem mechanizmu wewnątrz ucznia (model ciała, dwa moduły, ruchy-pytania); dźwignia „tani nauczyciel” wypadła z pola widzenia.
3. Bramka nowości odsiewała rzeczy istniejące; nie pytałem, czy istniejące już rozwiązuje cel użytkownika.
4. Miara i rejestr kosztów nie miały miejsca na czas człowieka — czego nie liczymy, tego nie rozważamy.
5. Przy pytaniu użytkownika o pierwszy test na prawdziwym ramieniu zaproponowałem tylko pomiary i klasykę, bez najkrótszej znanej drogi do nauki zadania.

Zmiany (obowiązują od teraz):
- **Bramka celu** przed bramką nowości (skill, krok 0): najtańsza znana droga do celu, także z człowiekiem, prawdziwym ramieniem albo klasyką, wchodzi do planu jako uczeń do pobicia albo zalecenie. Co rundę literatury: jedno zdanie „co dziś najszybciej dowozi cel użytkownika”.
- **Rejestr kosztów** zawiera minuty nauczyciela, liczbę przejęć sterowania i pokazów, minuty robota.
- **Nowa rola** w planach: `z_nauczycielem` (`src/analysis/plan_check.py`).
- **E8** (symulacja): uczenie na żywo z poprawkami nauczyciela — pierwsze zadanie, drugie podobne, powrót po zmianie (`eksperymenty.md`).
- **Tor prawdziwego ramienia R0–R3** (`eksperymenty.md`): R0 opóźnienia, R1 kamera z ciała, R2 pętla na obrazie, R3 uczenie z poprawkami człowieka (HIL-SERL z LeRobot albo Live Imitation). KAŻDY etap tylko za wyraźną zgodą użytkownika na ten konkretny etap; zasady bezpieczeństwa bez zmian.
