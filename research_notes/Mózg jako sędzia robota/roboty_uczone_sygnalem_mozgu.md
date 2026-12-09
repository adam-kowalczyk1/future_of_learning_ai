# Roboty uczone sygnałem mózgu (EEG, potencjały błędu ErrP) — rejestr badań (stan: grudzień 2026)

Status: W TOKU (9.12.2026). Etykiety: [PEŁNY] = przeczytany pełny tekst; [ABS] = tylko abstrakt; [SNIPPET] = fragment z wyszukiwarki; [WNIOSEK] = moje rozumowanie. „NIE ZNALAZŁEM” = szukałem i nie znalazłem.

Słowniczek (raz): **EEG** = zapis elektrycznej aktywności mózgu elektrodami na skórze głowy. **ErrP** (error-related potential, potencjał związany z błędem) = charakterystyczna fala w EEG ok. 200–600 ms po tym, jak człowiek zobaczy błąd (cudzy lub maszyny). **Pojedyncza próba** (single-trial) = rozpoznanie ErrP z jednego zdarzenia, bez uśredniania wielu powtórzeń. **Weto** = sygnał zatrzymuje/odwraca akcję robota. **Nagroda** = sygnał wchodzi do uczenia ze wzmocnieniem (RL). **Etykieta** = sygnał oznacza przykład jako dobry/zły do uczenia nadzorowanego.

## (szkielet — wypełniam po kolei)

## ROBOCZE — wypisy (do przepisania w sekcje)

### Iturrate i in. 2015, Sci Rep „Teaching brain-machine interfaces…” [PEŁNY] — https://pmc.ncbi.nlm.nih.gov/articles/PMC4564803/
- Zadania: kursor 1D (9 pozycji); symulowane ramię Barrett WAM 7-DOF (13 stanów, 4 akcje); PRAWDZIWE ramię Barrett WAM ok. 2 m od osoby, 15 cm między stanami. Cel: dojść do celu, którego robot nie zna; człowiek tylko patrzy.
- EEG: 16 aktywnych elektrod, 256 Hz, filtr 1–10 Hz; klasyfikator LDA na 8 kanałach czołowo-centralnych, okno 200–800 ms, 312 cech (wybrane 36 ± 13). Marka wzmacniacza nie podana w tekście.
- 12 osób zdrowych (wszystkie online). Kalibracja: ok. 350 ruchów robota (20% błędnych), średnio 25 min (maks. 45). Sesja ok. 2,5 h.
- Trafność ErrP online (pojedyncza próba): 73,8% / 72,5% / 74,3% (eksp. 1–3); poziom losowy 56% / 54% / 54%; jedna osoba w eksp. 2 nie przekroczyła losowego.
- Użycie: NAGRODA w Q-learningu (+1 brak ErrP, −1 ErrP), γ=0,4, α=0,1, ε-greedy od 100% w dół do 20%; przebieg = 100 akcji.
- Wynik: osiągnięte cele na przebieg 12,38 ± 5,66 / 12,46 ± 5,40 / 12,75 ± 6,63 vs polityka losowa 2,27 ± 1,56 / 2,32 ± 1,54. Zbieżność po ok. 4 celach; akcje optymalne powyżej losowego po 10 (eksp. 1) i 15 akcjach (eksp. 2–3). Nowe, niewidziane cele: 14,42 ± 7,81 (sym.) i 12,54 ± 6,44 (prawdziwe ramię) — bez istotnej różnicy (dekoder błędu przenosi się na nowe cele).
- Porównania: TYLKO vs losowe; brak warunku „idealna nagroda” ani „przycisk”. Autorzy: dekodowanie nie musi być idealne — wystarczy powyżej losowego.

### Kim i in. 2017, Sci Rep „Intrinsic interactive RL…” [PEŁNY] — https://pmc.ncbi.nlm.nih.gov/articles/PMC5730605/
- Zadanie: robot uczy się, którą akcję (lewo/prawo/przód) wykonać na który gest człowieka (3 gesty). Robot: 6-DOF COMPI (prawdziwy) + symulacja MARS.
- EEG: Brain Products actiCap, 64 elektrody, 2× BrainAmp DC 32-kan., 5 kHz, impedancja < 5 kΩ. Klasyfikator: liniowy SVM; przenoszony z „obserwacji” (człowiek tylko patrzy) na „interakcję” (człowiek gestykuluje).
- Osoby: symulacja 7; prawdziwy robot 9 zrekrutowanych, 2 wykluczone, 7 analizowanych.
- Trafność ErrP online (zrównoważona): symulacja 91% (84–99%), prawdziwy robot 90% (73–98%) [w Dyskusji podano 92% — niespójność w artykule]; losowy ok. 58–60%.
- Użycie: JEDYNA NAGRODA w bandycie kontekstowym (zmodyfikowany LinUCB, α=2): r=1 brak ErrP, r=0 ErrP.
- Dane kalibracji: 4 zbiory obserwacji na osobę, każdy 10 błędnych + 80 poprawnych (1:8); błąd robota z prawd. 11%.
- Wynik: symulacja 9,57 ± 0,32 błędnych akcji na 90 (trafność 89,36 ± 3,40%); prawdziwy robot 4,86 ± 1,21 błędnych na 60 (91,90 ± 2,02%).
- Porażki: czułość (TPR) silnie wiąże się z wynikiem robota (r = −0,899); osoby 2 i 4 z TPR 0,50 i 0,57 miały najgorsze wyniki. Fałszywe negatywy (przegapiony błąd) szkodzą bardziej niż fałszywe pozytywy. Początek sprzężenia nieznany → każde ErrP traktowane jako negatyw. Brak porównania z przyciskiem.

### Batzianoulis i in. 2021, Commun Biol (EPFL: Billard, Millán, Chavarriaga) [PEŁNY częściowo] — https://pmc.ncbi.nlm.nih.gov/articles/PMC8677775/
- Zadanie: ramię robota (fizyczne, model nienazwany w tekście) omija przeszkody (kieliszek; potem pick-and-place między kilkoma przeszkodami, 4 cele). Trajektorie z systemu dynamicznego (parametry ρ, η).
- EEG: 2× g.USBamp (g.tec), 16 EEG + 3 EOG, 512 Hz. 13 osób zdrowych (eksp. 1: 8, eksp. 2: 5).
- Trafność ErrP: offline z synchronizacją czasu 84 ± 8%, ciągłe (okno przesuwne) 71 ± 9%; ONLINE z synchronizacją 83 ± 11%, ciągłe 70 ± 13%; opóźnienie dekodera 0,76 ± 0,15 s.
- Użycie: WAGA demonstracji w odwrotnym RL (IRL — odtwarzanie nagrody z przykładów): w = 1 − P(ErrP); GP-IRL. Etykieta prawdy: puszczenie joysticka (człowiek zatrzymuje ruch).
- Ile: kalibracja ok. 400 prób w 40 min (295 ± 25 poprawnych, 110 ± 32 błędnych); wystarczą 3 demonstracje na partię (3 vs 5 bez różnicy, p = 0,87). Eksp. 1: korekty (zatrzymania) spadły z 60/224 przed adaptacją do 9/336 w trakcie (2,2 ± 1,0% przy 3 demo). Eksp. 2: z 41/192 do 24/320 (8,25 ± 3%). Obliczenie IRL 13 ± 2,4 s (3 demo).
- Porażki: niespójne wagi (podobne trajektorie 0,91 i 0,35); fałszywy negatyw (skorygowana trajektoria z wagą 0,84); fałszywe pozytywy (2 z 5 nieskorygowanych z wagą < 0,4); GP-IRL wrażliwy na losowy start; ok. 4 kolizje na osobę w kalibracji. Brak porównania z przyciskiem jako osobnym warunkiem.

### Akinola i in. 2020, ICRA „Accelerated robot learning via human brain signals” (Columbia) [PEŁNY] — arXiv 1910.00682
- Zadanie: robot mobilny w SYMULACJI (Gibson) jedzie do celu omijając przeszkody; optymalna ścieżka 17–19 kroków, limit 120. Nagroda rzadka: −100 za zderzenie, −1 za krok.
- EEG: BioSemi, 64 kanały, 2048 Hz → 128 Hz, okno 0–0,8 s; klasyfikator sieciowy. Trafność testowa 55–75% zależnie od osoby.
- Użycie: ETYKIETY do uczenia nadzorowanego „polityki z opinii człowieka” (πHF), która potem PROWADZI eksplorację PPO (z prawd. 0,8 malejącym do 0 w połowie treningu); człowiek nie musi patrzeć przez cały trening RL.
- Symulowana wyrocznia o trafności 55/60/70%: od ≥60% przyspiesza RL do poziomu bogatej, ręcznie zaprojektowanej nagrody; sama rzadka nagroda „nie umie się nauczyć”.
- Ludzie: 7 osób; 5 min oswajania + 20 min nagrania do kalibracji + 5 min testu + 25 min sesji online (ok. 1000 etykiet). 5 osób z trafnością 0,60–0,67 skutecznie pomogło; 2 osoby (0,56 i 0,57) — nie pomogły (możliwe: za mało zaangażowania).
- Brak porównania z przyciskiem.

### Xu i in. 2020/2021 „Accelerating RL using EEG-based implicit human feedback” (Georgia Tech; Neurocomputing 2021) [PEŁNY] — arXiv 2006.16498
- Zadania: 3 gry siatkowe (Wobble 1D, Catch, Maze) w OpenAI Gym — bez robota. Akcja co 1,5 s.
- EEG: OpenBCI Cyton + czepek BIOPAC CAP-100C (tani sprzęt!), OpenViBE; klasyfikacja xDAWN + geometria Riemanna; 5 osób, < 15 min na parę osoba–gra.
- Trafność (AUC, 10-krotna walidacja): Maze 0,89 ± 0,05, Catch 0,83 ± 0,08, Wobble 0,77 ± 0,09. Przeniesienie bez douczania (zero-shot): dekoder z Catch na Maze AUC 0,808 ± 0,022; z Wobble 0,693 ± 0,034.
- Użycie: kształtowanie NAGRODY (dodatkowa nagroda z ErrP) dla Bayesian DQN; ErrP zbierane tylko na 10–20 trajektoriach z góry (MCTS), nie na każdym kroku.
- Zysk: „ok. 2× krótszy trening (w epizodach)” vs bez ErrP; liczba zapytań: pełny dostęp ok. 1879–2294 vs proponowana 361–681 na osobę (−75,56%).
- Przycisk vs EEG (Mechanical Turk, 281 odpowiedzi, maze z agentem dobrym w 80%): przy akcji co 1,5 s ręczne etykiety — trafność 74,1% na poprawnych i 53,4% na błędnych (po odrzuceniu osób < 50% odpowiedzi; 25–43% osób odrzucono); przy 0,5 s spada do 56,4% / 21,6%. Autorzy: ErrP lepsze od ręcznego etykietowania w trafności, opóźnieniu i wygodzie przy szybkim tempie. [Uwaga: porównanie różnych grup ludzi i różnych warunków; ręczne etykiety z crowdsourcingu.]
