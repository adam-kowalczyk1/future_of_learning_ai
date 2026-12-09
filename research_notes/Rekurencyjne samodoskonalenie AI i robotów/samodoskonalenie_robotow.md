# Pętle samodoskonalenia robotów i modeli robotycznych — rejestr rund, godzin, ludzi i kotwic (stan: grudzień 2026)

Status: ZAKOŃCZONE (9.12.2026). Źródła: pełne teksty arXiv (HTML lub PDF → tekst), abstrakty z export.arxiv.org; x.com i news.ycombinator.com zablokowane — nie używane. Strony **finch.agibot.com** i **itcanthink.substack.com** są poza dozwoloną siecią tej sesji (trzeba je dopuścić w ustawieniach sieci, żeby doczytać).

Etykiety: [PEŁNY] = czytany pełny tekst (właściwe sekcje/tabele); [PEŁNY częściowo] = czytana część tekstu; [ABS] = tylko abstrakt; [SNIPPET] = fragment z wyszukiwarki; [WNIOSEK] = moje rozumowanie; [PROPOZYCJA] = plan, nie wynik. „NIE ZNALAZŁEM” = szukałem i nie znalazłem. Wyniki sprzed 2025 r. oznaczam rokiem.

Nie powtarzam pojedynczych liczb z `Sędzia w uczeniu robota/sedziowie_i_oplacalnosc.md` (SOAR 0,33→0,65 i trafność sędziego 78,87%; Self-Improving EFM 45→75% vs 8× danych 45→60%; RoboReward; Robometer; VLAC 30→90% w 200 epizodach; CriticHack) ani z `Ciekawość w uczeniu robota/ciekawosc_na_prawdziwych_robotach.md` (MEDAL++, RoboFuME, AutoRT, AutoEval, PlayWorld — skala zbierania, resety). Tu dodaję **dynamikę wielu rund**.

**Słowniczek (raz):** **pętla samodoskonalenia** = robot sam zbiera próby → coś je ocenia → model douczany na ocenionych danych → powtórka. **Runda / iteracja / pokolenie** = jeden pełny obrót pętli (zbieranie zamrożonym modelem, potem trening). **Uczenie ciągłe online** = model aktualizowany co chwilę w trakcie zbierania — bez wyraźnych rund. **Kotwica** = źródło prawdy spoza ucznia: człowiek, sędzia uczony na etykietach ludzi, sędzia VLM/LLM (model widzący obraz i rozumiejący tekst), sygnał fizyczny z czujników, symulator, zewnętrzna baza (np. katalog). **Plateau** = kolejne rundy nie dają zysku. **Przeoptymalizowanie** = dalsze rundy pogarszają wynik. **RFT / filtrowane SFT** = douczanie wyłącznie na własnych udanych próbach. **Przepustowość** = liczba wykonanych zadań na godzinę.

---

## 1. Rejestr: ile rund, jaki sukces po rundzie, ile godzin robota, ilu ludzi, co kotwiczy pętlę

### Takeaway
Na prawdziwych robotach pokazano **najwyżej 5 dyskretnych rund** samodoskonalenia (Q-Planning 2026: 5 iteracji × 20 epizodów, 40→90% i 25→80%), a zwykle **1–3** (RoboCat 1, SOAR 1, RECAP 2, Sirius 3, ReViSE 3, EndoRSI 4 pokolenia). Długie serie (10–160 rund) istnieją tylko w symulacji i grach. Druga grupa to uczenie ciągłe online bez rund (QT-Opt ok. 800 h, Self-Improving EFM ok. 20 h, LWD na 16 robotach). Prawie wszędzie kotwicą jest **człowiek** (etykiety sukcesu, resety, korekty) albo **sędzia uczony na etykietach ludzi**. Czysto fizyczna kotwica (czujnik/odejmowanie tła) działała na dużą skalę tylko przy chwytaniu (QT-Opt, 2018).

### Cited Findings

**A. Dyskretne rundy na prawdziwym sprzęcie**

- **Q-Planning** (2026) [PEŁNY częściowo]: duża polityka BC (uczenie przez naśladowanie) **zamrożona**, douczana jest tylko mała funkcja Q (ocena „ile warta akcja”) na udanych i nieudanych próbach. Sprzęt: dwa ramiona **YAM 6-DoF**, 3 kamery, RTX 5090, 100 demonstracji na zadanie. **20 epizodów na zadanie na iterację, 5 iteracji.** Stack-cups **40% → 90%** (sama selekcja Q w iteracji 0: 65%), insert-wallet **25% → 80%** (iteracja 0: 40%). Douczanie na samych udanych próbach **staje na 55% i 30%**. **Kotwica: człowiek** — etykieta sukcesu każdego epizodu i reset sceny przez człowieka, bez teleoperacji. Wartości iteracji 1–4 tylko na Rys. 4; godzin robota nie podano; w sek. 4.4 pada też „55 iterations” (niejasne) — [arXiv 2608.21204](https://arxiv.org/html/2608.21204)
- **EndoRSI** (2026) [ABS + przegląd]: agent kodujący sam poprawia politykę robota endoskopowego na podstawie fizycznych prób; wstawianie **2/21 w 1. pokoleniu → 17/21 w 4.**; człowiek **zatwierdza każde wykonanie**; najlepsza polityka autonomiczna na 6 preparatach ex vivo (świńskich) — [arXiv 2610.13376](https://arxiv.org/abs/2610.13376); przegląd 2612.06775 nazywa to największą jawną liczbą fizycznych pokoleń — [arXiv 2612.06775](https://arxiv.org/html/2612.06775)
- **ReViSE** (2026) [ABS]: VLM diagnozuje nieudane próby offline i robi z nich przykłady „co poprawić”; na prawdziwych zadaniach sklepowych **3 iteracje → +11,73 pkt** vs douczanie na udanych próbach (RFT) — [arXiv 2612.01887](https://arxiv.org/abs/2612.01887)
- **Sirius / Robot Learning on the Job** (2022) [PEŁNY częściowo]: **3 rundy** wdrożenie → aktualizacja; człowiek patrzy i przejmuje sterowanie w trudnych chwilach; runda trwa, aż próbek z interwencji będzie 1/3 liczby początkowych demonstracji. Prawdziwe zadania: wkładanie zębatek (NIST), pakowanie kapsułek kawy. **+27 pkt na prawdziwym sprzęcie, +8 pkt w symulacji** vs najlepsza wcześniejsza metoda; **odsetek próbek z interwencją maleje z rundy na rundę** (Rys. 8 — wartości tylko na wykresie); zespół człowiek+robot 100% sukcesu — [arXiv 2211.08416](https://arxiv.org/abs/2211.08416)
- **π*0.6 / RECAP** (Physical Intelligence, XI 2025) [PEŁNY częściowo; wartości per iteracja tylko na Rys. 7–12]: nagroda rzadka (0 przy sukcesie, −C_fail przy porażce, −1 za krok), funkcja wartości → polityka warunkowana „przewagą”; korekty eksperta zawsze traktowane jako dobre. **Pranie (koszulki/szorty): 2 iteracje po 300 trajektorii na 4 robotach, bez korekt** — 1. iteracja podnosi sukces „to over 90%”, 2. „mainly improves throughput”, łącznie przepustowość **+50%**. **Składanie pudełek: 2 iteracje po 600 prób autonomicznych + 360 z interwencjami eksperta** → **2× przepustowość**, sukces ok. 90% w 600 s; większość porażek to **koniec czasu**. Zadanie z ostrym kryterium kołnierzyka: 2 iteracje po 600 → **97%**. **Kotwica: ludzie** — etykiety epizodów „derived from human-provided annotations”, interwencje; autorzy w ograniczeniach: zależność od ludzkiego etykietowania, resetów i interwencji. Espresso **13 h bez przerwy**, nowe ubrania w nowym domu **ponad 2 h bez przerw** — [arXiv 2511.14759](https://arxiv.org/html/2511.14759)
- **RoboCat** (DeepMind, 2023) [PEŁNY — sek. 2.1.2, 5.3, 7, dod. B, F.2]: pętla: 100–1000 demonstracji → douczenie generalisty → specjalista zbiera dane → detektory sukcesu + przepisanie celu na „to, co osiągnięto” → nowy generalista (także nowy tokenizer VQ-GAN). **„Our experiments demonstrate one successful iteration”** — czyli **1 runda**. Detektory sukcesu ResNet-18 na 3 kamerach, uczone na etykietach z crowdsourcingu (annotator zaznacza moment przejścia; epizod 1200 kroków zwykle < 5 adnotacji), **trafność ok. 90%** — **za słaba, by raportować nimi wynik**; wynik liczono wzrokowo. Dane własne (Tab. 8, sukcesy/porażki): np. jabłko 8117/6058, brzoskwinia 2409/11125, **odwrócona piramida 1081/11155** (ok. 9% sukcesów). Model 364M z danymi własnymi lepszy niż model z samymi 500 demonstracjami na **wszystkich 4** zadaniach (liczby tylko na Rys. 10). Autorzy: samodoskonalenie „is **not autonomous** … data collection is started and stopped by humans” — [arXiv 2306.11706](https://arxiv.org/abs/2306.11706)
- **SOAR** (Berkeley, 2024) [PEŁNY częściowo]: **1 runda** (dane zbierała stała polityka startowa; brak krzywej „sukces vs ilość danych”). **5 × WidowX 250, ok. 120 h robotów, 10 scen, „kilka tygodni”**, 30 582 trajektorie: **10 018 udanych / 20 564 nieudanych (ok. 33%)**. Po porażce bez resetu — VLM proponuje nowe zadanie; awaria silnika → restart programowy, trajektoria odrzucona. Per scena **28% → 57%**; polityka ze wszystkich scen 65% vs 58% per scena. Sukces przy zbieraniu: 35,0% (SOAR) vs 13,9% (LCBC). Niespójność: Tab. 5 sumuje ok. 4 680 udanych, dod. E — 10 018 — [arXiv 2407.20635](https://arxiv.org/html/2407.20635)
- **StED** (2026) [ABS]: przeszukiwanie MCTS + destylacja, 3 rundy w symulacji (Qwen3.5-4B przegania 27B o 6,7 pkt na EB-Habitat); prawdziwe dwuramienne AgileX PiPER-X: **38,3% → 57,8%** na 6 zadaniach (liczby rund na robocie brak) — [arXiv 2612.12927](https://arxiv.org/abs/2612.12927)
- **EmbodiRSI** (2026) [ABS]: real → symulacja zbudowana ze sceny → real; w symulacji **50,4% → 83,5% po 2 rundach**; na robocie **83,1%** (400 traj. sym. + 10 prawdziwych na podzadanie) vs **75,0%** przy 200 prawdziwych demonstracjach — [arXiv 2609.38905](https://arxiv.org/abs/2609.38905)
- **SILVR** (2025) [ABS]: model wideo-planista douczany na własnych trajektoriach; „improvements continuously emerge over multiple iterations” w MetaWorld i na **2 zadaniach prawdziwego ramienia**; bez nagrody od człowieka; liczb w abstrakcie brak — [arXiv 2506.06658](https://arxiv.org/abs/2506.06658)

**B. Uczenie ciągłe online (bez wyraźnych rund) na prawdziwym sprzęcie**

- **QT-Opt** (Google, wynik z 2018) [PEŁNY — sek. 4–6]: **kotwica fizyczna** — nagroda 1, jeśli chwytak trzyma obiekt nad pewną wysokością, sprawdzane **odejmowaniem tła po upuszczeniu obiektu** (bez człowieka). 7 robotów KUKA, **580 tys. prób, ok. 800 h robotów przez 4 miesiące**, zbierane w „multiple separate experiments, each experiment reused the data from the previous one” (liczby rund nie podano). **Tylko offline 87% → + 28 tys. prób on-policy 96%** na nowych obiektach. Autorzy: takie łączenie danych „reduces our ability to provide rigidly controlled experimental results” — [arXiv 1806.10293](https://arxiv.org/abs/1806.10293)
- **Self-Improving Embodied Foundation Models** (Google DeepMind, 2025) [PEŁNY częściowo — 100 z 128 tys. znaków]: kotwica = **własny model „ile kroków do celu”** uczony na demonstracjach; nagroda = spadek tej liczby, sukces = poniżej progu s (wartości s w czytanej części nie podano); REINFORCE, 16 aktualizacji na pętlę. Prawdziwy LanguageTable: **ok. 62–63% → 87–88%** przy ok. **3% dodatkowych epizodów**; Real2Sim **ok. 22% → 59%**; **BananaTable (nowe obiekty) ok. 63% → 85% w ok. 8 h na 2 stanowiskach**. Przebieg na prawdziwych stanowiskach ok. **20 h**, 3–4 stanowiska. Trening przerywano, „gdy sukces wydaje się osiągać plateau” — **liczby rund brak**. Niespójność: wstęp „+10% czasu robota”, sek. 4.1.1 „< 2% dodatkowych epizodów” — [arXiv 2509.15155](https://arxiv.org/html/2509.15155)
- **Learning While Deploying (LWD, AgiBot)** (V 2026) [PEŁNY częściowo]: **16 dwuramiennych AgiBot G1**, 8 zadań (uzupełnianie półek, długie zadania 3–5 min); polityka rozsyłana na flotę **co 50 kroków treningu** (bez rund). Średni sukces (Tab. I): **SFT 0,76 → LWD offline 0,88 → LWD online 0,95**; długie zadania 0,68 → 0,91; RECAP 0,85, HG-DAgger 0,85. Czas cyklu −23,75 s vs polityka startowa. Budżet: 4 h zegarowe na metodę, „ok. 60 h” danych floty (niejasne). Nagroda z „terminal success or failure labels” — **kto etykietuje, nie podano**; operator interweniuje „when a rollout requires correction” — **liczby interwencji brak** — [arXiv 2605.00416](https://arxiv.org/html/2605.00416)
- **Evo-RL** (2026) [ABS]: iteracyjne RL z interwencjami ludzi i wyborem doświadczeń o dodatniej przewadze; zbiór **> 1000 h na 4 typach robotów**; na zadaniu precyzyjnym **+30,46 pkt** vs RECAP — [arXiv 2610.13345](https://arxiv.org/abs/2610.13345)
- **SARM2 / SPIRAL** (2026) [ABS]: gęsta nagroda etapowa, on-policy na tanich autonomicznych próbach: szorty **58% → 100%**, tablica **50% → 90%** — [arXiv 2606.10305](https://arxiv.org/abs/2606.10305)
- **NeuRobot** (2026) [ABS]: jeden VLM proponuje zadania i ocenia wykonanie, „without human assistance”; prawdziwy robot: **+34,5% względnie** średniego sukcesu π0.5 na 8 zadaniach — [arXiv 2612.10197](https://arxiv.org/abs/2612.10197)
- **PLD** (2025) [ABS]: rezydualne RL szuka obszarów porażek VLA, zbiera dane, destyluje je z powrotem; LIBERO **99%**, prawdziwe Franka i YAM **100%** — [arXiv 2511.00091](https://arxiv.org/abs/2511.00091)
- **RISE** (2026) [ABS]: RL „w wyobraźni” (model świata + model postępu): prawdziwe **+35 pkt** (sortowanie), **+45** (pakowanie plecaka), **+35** (zamykanie pudełka) — [arXiv 2602.11075](https://arxiv.org/abs/2602.11075)
- **PlayWorld** (2026) [ABS]: model świata uczony z autonomicznej zabawy (bez nadzoru), potem RL **w modelu świata** → **+65%** sukcesu po wdrożeniu na prawdziwym robocie; ocena polityk/predykcja porażek do 40% lepsza niż z danymi od ludzi; liczby rund NIE ZNALAZŁEM (skala zbierania: notatka o ciekawości) — [arXiv 2603.09030](https://arxiv.org/abs/2603.09030)
- **VLAC** (2025) [ABS]: krytyk-postęp + polityka w jednym modelu; liczby (ok. 30 → 90% w 200 epizodach) w notatce o sędziach; rund nie wyodrębniono — [arXiv 2509.15937](https://arxiv.org/abs/2509.15937)
- **AutoRT** (2024): to zbieranie danych (77 tys. epizodów), nie pętla douczania z rundami — szczegóły w notatce o ciekawości.
- **MT-Opt** (2021) [ABS]: 7 robotów, 12 zadań, nowe zadania „continuously instantiated from previously learned tasks”, detektory sukcesu z przykładów od użytkownika — [arXiv 2104.08212](https://arxiv.org/abs/2104.08212)

**C. Samodoskonalenie percepcji (nie ruchu)**
- **Scanford / Robot-Powered Data Flywheel** (2025) [ABS]: robot mobilny **2 tygodnie** w bibliotece; etykiety z **katalogu bibliotecznego** (kotwica zewnętrzna); identyfikacja książek VLM **32,0% → 71,8%** z 2103 półek; OCR ang. 24,8 → 46,6%, chiń. 30,8 → 38,0%; ok. **18,7 h** oszczędności ludzi — [arXiv 2511.19647](https://arxiv.org/abs/2511.19647)

**D. Wiele rund — tylko symulacja (dla porównania długości serii)**
- **Gated RSI** (2026) [ABS]: OpenVLA-OFT 7B, LIBERO, sygnał sukcesu z symulatora; **12 rund**, koniec **7,3–8,6 pkt** nad pętlą z danymi zamrożonej polityki startowej — [arXiv 2611.36868](https://arxiv.org/abs/2611.36868)
- **Q-Planning, symulacja**: 10 iteracji × 100 epizodów; LIBERO-10 **93 → 99%**, RoboTwin 83,8 → 91,4% — [arXiv 2608.21204](https://arxiv.org/html/2608.21204)
- **Badanie 123-rundowe w domu** (ref. [2] przeglądu): **0 z 486** udanych prób z lodówką mimo 57 przyjętych zmian biblioteki — [przegląd 2612.06775](https://arxiv.org/html/2612.06775) (oryginału nie czytałem)
- **DexFlyWheel** (2025): abstrakt — > 2000 demonstracji, **81,9%** na zestawach testowych, 78,3% na prawdziwym podnoszeniu dwuręcznym przez cyfrowego bliźniaka [ABS] — [arXiv 2509.23829](https://arxiv.org/abs/2509.23829); przebieg **16,5% → 43,9% → 81,9% przez 3 iteracje** — tylko z podsumowania w wyszukiwarce [SNIPPET] — [Emergent Mind](https://api.emergentmind.com/topics/robot-powered-data-flywheel-paradigm)

**Tabela zbiorcza (prawdziwy sprzęt)**

| Praca (rok) | Sprzęt | Kotwica | Rundy na robocie | Sukces | Czas robota / dane | Człowiek | Etyk. |
|---|---|---|---|---|---|---|---|
| QT-Opt (2018) | 7 × KUKA | fizyka: chwytak + odejmowanie tła | wiele eksperymentów, liczba nieznana; potem online | 87% → 96% | 580 tys. + 28 tys. prób, ~800 h | NIE ZNALAZŁEM (resetów nie opisano) | [PEŁNY] |
| Sirius (2022) | ramię, 2 zadania | człowiek (interwencje) | **3** | +27 pkt vs SOTA | runda = do 1/3 próbek interwencji | maleje z rundą (wykres) | [PEŁNY częśc.] |
| RoboCat (2023) | Sawyer, Panda, KUKA | detektory ResNet-18 z etykiet ludzi (~90%) | **1** | > baseline na 4/4 (wykres) | tysiące epizodów/zad. (Tab. 8) | demonstracje, adnotacje, start/stop, ocena wzrokowa | [PEŁNY] |
| SOAR (2024) | 5 × WidowX 250 | VLM (GPT-4V), precyzja 0,63 | **1** | 28 → 57% per scena | 30 582 traj., ~120 h | bez resetów; restart przy awarii | [PEŁNY częśc.] |
| Self-Impr. EFM (2025) | 3–4 stanowiska LanguageTable; 2 st. Banana | własny „ile kroków do celu” | ciągłe, do plateau | 62–63 → 87–88%; 63 → 85% | ~20 h; 8 h Banana | 1 operator na flotę | [PEŁNY częśc.] |
| π*0.6 RECAP (2025) | 4+ roboty PI | etykiety ludzi + korekty | **2** | > 90%; 2× przepustowość | 300 lub 600+360 prób / iterację | etykiety, resety, korekty (pudełka: 360/960 prób) | [PEŁNY częśc.] |
| LWD (2026) | 16 × AgiBot G1 | etykiety sukcesu (kto — brak) + interwencje | ciągłe (co 50 kroków) | 0,76 → 0,95 | ~60 h danych floty (niejasne) | interwencje (liczby brak) | [PEŁNY częśc.] |
| Q-Planning (2026) | 2 × YAM | człowiek: etykieta + reset | **5** | 40 → 90%, 25 → 80% | 5 × 20 epizodów/zadanie | 100% epizodów etykietowane i resetowane | [PEŁNY częśc.] |
| EndoRSI (2026) | robot endoskopowy | dowody fizyczne + zgoda człowieka | **4 pokolenia** | 2/21 → 17/21 | NIE ZNALAZŁEM | zatwierdza każde wykonanie | [ABS + przegląd] |
| ReViSE (2026) | zadania sklepowe | VLM diagnozuje porażki | **3** | +11,73 pkt vs RFT | — | — | [ABS] |
| StED (2026) | PiPER-X | MCTS + Q-ewaluator | ? | 38,3 → 57,8% | — | — | [ABS] |
| Scanford (2025) | robot mobilny | katalog biblioteki | ciągłe, 2 tyg. | 32,0 → 71,8% (percepcja) | 2103 półki | ~18,7 h zaoszczędzone | [ABS] |

### Inferences
- [WNIOSEK] „Ile rund pokazano” zależy od definicji: **dyskretne rundy z zamrożonym modelem przy zbieraniu — maksymalnie 5** (Q-Planning, małe: 20 epizodów na rundę), typowo 1–3; **uczenie ciągłe** ma setki małych aktualizacji, ale nikt nie raportuje go jako „rund”, a krzywe kończą się po godzinach–dniach (20 h, 8 h, 4 h zegarowe), wyjątkowo po miesiącach (QT-Opt).
- [WNIOSEK] Im mniejsza runda (20 epizodów), tym więcej rund się mieści — Q-Planning pokazuje, że **4–5 rund po ~20 prób wystarcza, by z 25–40% dojść do 80–90%**, o ile kotwica (człowiek) jest dokładna. To skala realna dla jednego SO-101.
- [WNIOSEK] Pętle z kotwicą „własny model” (Self-Improving EFM) albo „VLM” (SOAR, NeuRobot) działały **jedną rundą lub do plateau po kilku godzinach**; pętle wielorundowe (Q-Planning, Sirius, RECAP) miały **człowieka w każdej rundzie**.

### Gaps
- Wartości sukcesu po każdej rundzie z RoboCat (Rys. 10–11), RECAP (Rys. 7–12), Q-Planning (Rys. 4), Sirius (Rys. 5, 8) są tylko na wykresach — nie odczytałem ich z tekstu.
- Self-Improving EFM: liczba rund/aktualizacji do plateau i próg s — NIE ZNALAZŁEM w czytanej części (ostatnie 28 tys. znaków nieprzeczytane).
- RoboCat „36% → 74%” (często cytowane z bloga DeepMind) — **nie zweryfikowałem w tej sesji**; w pracy liczb tej postaci nie znalazłem.
- LWD: liczby epizodów, interwencji i kto daje etykiety sukcesu — NIE ZNALAZŁEM w czytanej części.

---

## 2. Gdzie poprawa się zatrzymuje i jak pętla się psuje

### Takeaway
Zatrzymanie ma pięć udokumentowanych przyczyn: (1) **douczanie tylko na własnych sukcesach staje** (Q-Planning: 55% i 30% wobec 90% i 80%), bo dane z własnych sukcesów nie wychodzą poza to, co model już umie; (2) **przeoptymalizowanie** po szczycie (Self-Improving EFM, sek. 6); (3) **sufit zadania** — po 1–2 rundach sukces jest ~90%, kolejne rundy poprawiają już tylko szybkość (RECAP, Q-Planning w symulacji); (4) **pętla bez bramki się cofa** (Gated RSI: −8,4 do −15,5 pkt po 6 rundach); (5) **błędy sędziego** — RoboCat nie ufał własnym detektorom (~90%) przy ocenie, SOAR miał 1/3 fałszywych sukcesów. Pomiaru „błąd sędziego narasta z rundy na rundę” na prawdziwym robocie **NIE ZNALAZŁEM**; zapominania w pętlach fizycznych nikt nie mierzył.

### Cited Findings
- **Własne sukcesy nie wystarczą:** SFT na udanych próbach staje na **55% (stack-cups) i 30% (insert-wallet)**, Q-Planning dochodzi do 90% i 80%; w symulacji filtrowane SFT staje na ok. **93,5%** („re-imitating only successes”), Best-of-N na ok. 95%, IBRL się **zapada**, DSRL **waha się 69–91%**, DAWR poniżej zamrożonego BC — [arXiv 2608.21204](https://arxiv.org/html/2608.21204)
- **Zawężenie rozkładu:** „experience collected by the policy alone stays within its own distribution and reproduces what it can already do”; zamrożony VLM, który podpowiada słownie następny krok, daje **47,4% → 59,3%**, o **7,3 pkt** więcej niż douczanie na własnych sukcesach przy tym samym budżecie — [CoachSI, arXiv 2611.25529](https://arxiv.org/abs/2611.25529). Podobnie: „successful rollouts tend to come from cases the policy can already handle” — [ReViSE, arXiv 2612.01887](https://arxiv.org/abs/2612.01887)
- **Przeoptymalizowanie:** „pushing Self-Improvement beyond its performance peak can degrade success rates” — potrzebne lepsze kryteria stopu lub regularyzacja; model nagrody nie zna stanów porażki spoza danych — [arXiv 2509.15155](https://arxiv.org/html/2509.15155)
- **Sufit zadania:** RECAP — 1. iteracja daje > 90% sukcesu, 2. „mainly improves throughput”; w pudełkach porażki to głównie **koniec czasu** — [arXiv 2511.14759](https://arxiv.org/html/2511.14759). Q-Planning w symulacji na zestawach blisko sufitu skraca epizody zamiast podnosić sukces (139 → 120 i 110 → 99 kroków) — [arXiv 2608.21204](https://arxiv.org/html/2608.21204)
- **Cofanie bez bramki:** program BC, który „degrades the policy when every update is accepted”; bramka (nowy model przyjęty tylko, jeśli ≥ rodzic na tych samych, co rundę losowanych ustawieniach) trzyma wynik **8,4–15,5 pkt** wyżej po 6 rundach; test na 1000 nowych ustawień nieużytych w treningu ani wyborze — [Gated RSI, arXiv 2611.36868](https://arxiv.org/abs/2611.36868)
- **HG-DAgger „can even degrade performance on some tasks”** (Gongfu Tea 0,60 vs 0,64 SFT) — [LWD, arXiv 2605.00416](https://arxiv.org/html/2605.00416)
- **Sędziowie:** detektory RoboCat ~90% — „We did not use success detectors for reporting RoboCat performance” — [arXiv 2306.11706](https://arxiv.org/abs/2306.11706); w danych własnych RoboCat porażki zwykle przeważają (piramida 1081 sukcesów / 11155 porażek), więc nawet kilka procent fałszywych pozytywów sędziego daje dużą część „sukcesów” z błędu [WNIOSEK z Tab. 8]. Voyager: samoweryfikacja „occasionally … may also fail” (nie uznała nici pajęczej za dowód pokonania pająka) — [arXiv 2305.16291](https://arxiv.org/abs/2305.16291)
- **Resety jako źródło stronniczości:** człowiek resetujący scenę może usuwać najtrudniejsze stany, ostrożne resety zawyżają sukces; kamera z góry jako sędzia może nagradzać „wprowadzenie celu w kadr” zamiast stabilnego chwytu; zapominania w pętlach fizycznych przegląd nie omawia — zaleca mierzyć transfer wstecz — [arXiv 2612.06775](https://arxiv.org/html/2612.06775)
- **Bezpieczeństwo rośnie z „ulepszeniem”:** w Grounded RSI **wszystkie kontakty ze stołem w teście pochodziły od ulepszonych uprzęży**; „verified and safe recursive gain” (L5) — nie pokazano; zysk to głównie oszczędność zapytań, nie wiedza o ciele — [arXiv 2611.39595](https://arxiv.org/abs/2611.39595)
- **Długie zadania się nie składają:** 123 rundy (symulacja) → 0/486 udanych prób z lodówką — [arXiv 2612.06775](https://arxiv.org/html/2612.06775)
- **Sprzęt:** SOAR — awarie silników, trajektorie odrzucane — [arXiv 2407.20635](https://arxiv.org/html/2407.20635)

### Inferences
- [WNIOSEK] Jedyna metoda, która na prawdziwym robocie **uczy się też z porażek** (Q-Planning: funkcja Q na udanych i nieudanych), wyszła poza plateau RFT o 35–50 pkt. Dla SO-101 oznacza to: **nie wyrzucać porażek**, tylko uczyć na nich model wartości / model w przód, albo przepisywać cel na „to, co osiągnięto” (RoboCat, SOAR).
- [WNIOSEK] Obowiązkowe elementy każdej pętli wielorundowej: **bramka** (nowy model tylko, jeśli ≥ stary na stałym zbiorze walidacyjnym), **reguła stopu** (plateau), **zbiór testowy nietknięty** i **pomiar różnorodności danych** (żeby zobaczyć zawężenie).

### Gaps
- Pomiar narastania błędów sędziego przez kolejne rundy na prawdziwym robocie — NIE ZNALAZŁEM (CriticHack w notatce o sędziach to jedna runda RL; Gated RSI to symulacja z sygnałem symulatora).
- Zapominanie starszych zadań w pętlach fizycznych — NIE ZNALAZŁEM pomiaru (LWD: „preserves generalist behavior” bez liczb; RoboCat: specjalista „may lose performance on the original training tasks” — bez liczb).

---

## 3. Ile pracy człowieka zostaje w pętli

### Takeaway
W każdej udokumentowanej pętli wielorundowej na prawdziwym robocie człowiek robi co najmniej jedno z trojga: **etykietuje sukces** (Q-Planning 100% epizodów, RECAP), **resetuje scenę** (Q-Planning każdy epizod; RECAP), **koryguje** (RECAP pudełka: 360 z 960 prób w iteracji = 37,5%; Sirius; LWD). Najmniej człowieka: SOAR (bez resetów, sędzia VLM, ale 1 runda) i Self-Improving EFM (**1 operator na flotę 3–4 stanowisk**). „W pełni autonomiczne” pętle z 2026 r. (NeuRobot, ENPIRE) albo nie podają czasu człowieka, albo — według przeglądu — człowiek nadal definiuje zadania, umożliwia resety i definiuje ukończenie.

### Cited Findings
- Q-Planning: etykieta sukcesu od człowieka i reset sceny przez człowieka w każdym epizodzie; bez teleoperacji — [arXiv 2608.21204](https://arxiv.org/html/2608.21204)
- RECAP: pudełka — każda iteracja 600 prób autonomicznych + **360 z interwencjami eksperta**; pranie — 300 trajektorii bez korekt; ograniczenia: ludzkie etykiety, resety, interwencje — [arXiv 2511.14759](https://arxiv.org/html/2511.14759)
- Self-Improving EFM: jeden operator pilnował całej floty LanguageTable; resetował stanowisko, gdy klocek spadł albo nie był przetasowany przez 5 min — [arXiv 2509.15155](https://arxiv.org/html/2509.15155)
- RoboCat: demonstracje 100–1000 na zadanie do douczenia (w Tab. 8 zebrano np. 1956 udanych teleoperacji dla jabłka), adnotacje do detektorów (< 5 na epizod 1200 kroków), start/stop zbierania, ocena wyniku wzrokowo — [arXiv 2306.11706](https://arxiv.org/abs/2306.11706)
- Sirius: odsetek próbek z interwencją maleje z rundy na rundę (Rys. 8, bez liczb w tekście) — [arXiv 2211.08416](https://arxiv.org/abs/2211.08416)
- SOAR: brak resetów po porażce; liczby interwencji nie podano — [arXiv 2407.20635](https://arxiv.org/html/2407.20635)
- EndoRSI: człowiek zatwierdza każde wykonanie — [arXiv 2610.13376](https://arxiv.org/abs/2610.13376)
- ENPIRE: wg przeglądu ludzie „specify tasks, enable resets, define completion”; wykorzystanie robota śledzone bez liczb — [arXiv 2612.06775](https://arxiv.org/html/2612.06775); abstrakt: agenci kodujący trenują politykę do **99%** — [arXiv 2606.19980](https://arxiv.org/abs/2606.19980)
- QT-Opt: etykieta sukcesu automatyczna (fizyka) — [arXiv 1806.10293](https://arxiv.org/abs/1806.10293)
- Scanford: etykiety z katalogu, ok. 18,7 h czasu ludzi zaoszczędzone — [arXiv 2511.19647](https://arxiv.org/abs/2511.19647)
- (Z wcześniejszej notatki, bez powtarzania szczegółów: AutoEval 3 interwencje/24 h, MEDAL++ ~1/h, RoboFuME co 15–35 epizodów.)

### Inferences
- [WNIOSEK] Najtańsza w ludziach jest **kotwica fizyczna lub z kodu** (QT-Opt, Scanford): człowiek znika z etykietowania, zostają resety. Dla SO-101 z kamerą z góry i znacznikiem ArUco na klocku pozycja klocka to taka kotwica — etykieta „cel osiągnięty” liczona w ms, bez LLM.
- [WNIOSEK] Wysiłek człowieka trzeba raportować na rundę (minuty, liczba interwencji, przyczyna), bo literatura podaje go rzadko — przegląd 2612.06775 proponuje budżet jako **wektor**: godziny robota, interwencje, wywołania modeli, GPU-h, osobno.

### Gaps
- Udział czasu człowieka w godzinach na rundę (minuty/runda) — NIE ZNALAZŁEM w żadnej z prac wielorundowych.

---

## 4. Analogi i „koła zamachowe danych”: Voyager, samodoskonalenie uprzęży agentów, przemysł

### Takeaway
Voyager (2023) to najczystszy ucieleśniony analog bez douczania wag: 160 iteracji, biblioteka umiejętności, kotwica = stan gry + błędy interpretera + sędzia LLM; bez biblioteki — plateau, bez samoweryfikacji — −73%. W 2026 r. powstała fala „RSI uprzęży” (agent poprawia instrukcje/narzędzia/kod przy zamrożonych wagach) z dużymi zyskami w symulacji (RoboDojo 30 → 86%) i pojedynczymi testami na robotach. Przemysłowe „koła zamachowe” z liczbami: **π*0.6 (PI)** i **LWD (AgiBot, 16 robotów, 0,76 → 0,95)**; Tesla, Figure, Dyna, Generalist — liczb pętli **NIE ZNALAZŁEM**.

### Cited Findings
- **Voyager** (2023) [PEŁNY — sek. 2–4]: **63 unikalne przedmioty w 160 iteracjach** (3,3× więcej); drzewo technologii (iteracje, średnio z 3 prób): drewno 6±2, kamień 11±2, żelazo 21±7, **diament 102 (1/3 prób)**; bez biblioteki 7±2 / 9±4 / 29±11 / diament 0/3 i „tendency to **plateau** in the later stages”; bez samoweryfikacji **−73%**; GPT-3.5 zamiast GPT-4 **5,7× mniej**; koszt GPT-4 15× GPT-3.5; halucynacje („copper sword”, bruk jako paliwo) — [arXiv 2305.16291](https://arxiv.org/abs/2305.16291)
- **ReSkill** (2026) [ABS]: agent kodujący poprawia graf zadań; RoboDojo **30,0% → 86,2%**; prawdziwe **62/80 (77,5%)**; mediana zmiany = 3 funkcje (~0,5% programu) — [arXiv 2611.10510](https://arxiv.org/abs/2611.10510)
- **R²SI** (2026) [ABS]: RoboDojo 56,69 → 70,85 pkt (63,13% sukcesu); na 8 zadaniach wyłączonych z rewizji 60,00% — [arXiv 2612.11024](https://arxiv.org/abs/2612.11024)
- **Kinex** (2026) [ABS]: RoboCasa Code-as-Skill **41% → 82%** — [arXiv 2612.12448](https://arxiv.org/abs/2612.12448)
- **ASPIRE** (2026) [ABS]: biblioteka umiejętności z kodem; zero-shot na nowych długich zadaniach **31% vs 4%** — [arXiv 2607.00272](https://arxiv.org/abs/2607.00272)
- **HardwareRSI** (2026) [ABS]: agent przeprojektowuje sprzęt (sym.): **33/36** zadań (3 na starym sprzęcie, 30 po zmianach); na prawdziwym robocie **jeden przypadek** (nakładki chwytaka) — [arXiv 2611.39816](https://arxiv.org/abs/2611.39816)
- **Grounded RSI** (2026) [ABS]: skala 6 poziomów fizycznego RSI — L3 (przeniesienie) TAK, L4 (poprawa procedury poprawy) nierozstrzygnięte (3/3 vs 1/3 przebiegów), L5 (zweryfikowany i bezpieczny zysk rekurencyjny) NIE — [arXiv 2611.39595](https://arxiv.org/abs/2611.39595); [przegląd 2612.06775](https://arxiv.org/html/2612.06775)
- **Przemysł:** π*0.6 (wyżej, sekcja 1); LWD AgiBot (wyżej). „Towards a Data Flywheel … in Logistics” (2026) — rama + WM-DAgger, bez liczb koła w abstrakcie [ABS] — [arXiv 2606.05960](https://arxiv.org/abs/2606.05960). Krytyka z bloga (Xiaomi: zadanie z **90,2% do ok. 98% w ok. 4 miesiące**, „flywheels are slow”; użyteczna praca wymaga 97–99,9%) — tylko [SNIPPET] z wyszukiwarki, źródło pierwotne niedostępne (itcanthink.substack.com zablokowany). Strony Sacra o „Figure's deployment data flywheel” — wygenerowane przez AI raporty, bez wiarygodnych liczb (nie używam) — [wyniki wyszukiwania](https://sacra.com/chat/h/56b1992a-b549-4414-abb9-4b0486ee9645/)

### Inferences
- [WNIOSEK] Voyager i „RSI uprzęży” pokazują, że **więcej rund mieści się tam, gdzie runda jest tania** (kod, tekst, symulacja): 160 iteracji w Minecrafcie vs ≤ 5 rund na prawdziwym ramieniu. Dla projektu z wolnym planistą LLM naturalnym miejscem na wiele rund jest **biblioteka umiejętności/kod planisty** sprawdzana w symulacji, a nie wagi polityki na robocie.
- [WNIOSEK] Wszystkie analogi kodowe mają tę samą słabość co sędziowie: kotwicą jest samoweryfikacja LLM (Voyager −73% bez niej; błędy pozostają).

### Gaps
- Udokumentowane liczbowo koła zamachowe Tesli, Figure, Dyna Robotics, Generalist — NIE ZNALAZŁEM (tylko komentarze i raporty generowane przez AI).
- Xiaomi 90,2% → ~98% — źródła pierwotnego NIE ZNALAZŁEM (Xiaomi-Robotics-0, arXiv 2602.12684, w abstrakcie tej liczby nie ma).

---

## 5. Podsumowanie: ile rund pokazano na prawdziwych robotach, co je ograniczało, i propozycja 3-rundowego eksperymentu dla SO-101

### Takeaway
**Na prawdziwych robotach pokazano najwyżej 5 dyskretnych rund** (Q-Planning 2026, 5 × 20 epizodów, z człowiekiem etykietującym i resetującym), 4 pokolenia (EndoRSI, z człowiekiem zatwierdzającym każde wykonanie), 3 rundy (Sirius 2022, ReViSE 2026), 2 (RECAP 2025), 1 (RoboCat 2023, SOAR 2024). Ograniczały je: **koszt kotwicy** (człowiek w każdej rundzie), **czas robota** na rundę, **sufit zadania** (po 1–2 rundach ~90%, dalej tylko szybkość), **plateau uczenia na własnych sukcesach**, **przeoptymalizowanie** i **słabi sędziowie** (precyzja 0,63; detektory ~90%). Dla SO-101 proponuję 3 rundy w symulacji z kotwicą fizyczną (pozycja klocka), bramką i czterema ramionami porównawczymi, z twardym kryterium na każdą rundę.

### Cited Findings (podstawy propozycji)
- Małe rundy wystarczą: 5 × 20 epizodów → 40 → 90% — [Q-Planning](https://arxiv.org/html/2608.21204); 200 epizodów → ok. 30 → 90% — [VLAC](https://arxiv.org/abs/2509.15937)
- Porażki też uczą (Q na udanych i nieudanych) vs plateau RFT 55%/30% — [Q-Planning](https://arxiv.org/html/2608.21204); cel przepisany na „to, co osiągnięto” jest odporny na złe etykiety — [SOAR](https://arxiv.org/html/2407.20635), [RoboCat](https://arxiv.org/abs/2306.11706)
- Bramka chroni przed cofaniem (8,4–15,5 pkt) — [Gated RSI](https://arxiv.org/abs/2611.36868); przeoptymalizowanie po szczycie — [Self-Improving EFM](https://arxiv.org/html/2509.15155)
- Kontrola „więcej tych samych danych” (8× demonstracji daje mniej niż samodoskonalenie) — [Self-Improving EFM](https://arxiv.org/html/2509.15155); kontrola „pętla z danymi zamrożonej polityki startowej” — [Gated RSI](https://arxiv.org/abs/2611.36868)
- Budżet jako wektor (godziny robota, interwencje, wywołania modeli), zbiór testowy nietknięty, transfer wstecz — [przegląd 2612.06775](https://arxiv.org/html/2612.06775)
- Fałszywe sukcesy sędziów LLM ~28–29% (z notatki o sędziach, AgentRoboCritic) — do wstrzyknięcia jako szum w jednym ramieniu.

### Inferences — [PROPOZYCJA] eksperyment „3 rundy samodoskonalenia” dla SO-101 (najpierw bliźniak MuJoCo, potem 1 runda na prawdziwym ramieniu)

**Zadanie:** pchanie płaskiego klocka do celu (x, y, θ) na tacy — zgodne z E9. Start (runda 0): model w przód + planista (albo mała polityka celu) uczony na danych z zabawy E9 (np. 500 pchnięć ciekawości/losowych).

**Kotwica:** pozycja klocka z symulatora (w realu: ArUco z kamery z góry) — sukces = błąd ≤ 2 cm i ≤ 15° (próg do prerejestracji). LLM/VLM nie jest sędzią w głównym ramieniu.

**Jedna runda:** zamrożony model próbuje **N = 300 celów** losowanych z rozkładu treningowego (w realu ok. 1–1,7 h przy 12–20 s na pchnięcie [SZACUNEK]) → każda próba dostaje etykietę z kotwicy → **wszystkie** próby (także porażki) wchodzą do danych z celem przepisanym na „to, co osiągnięto” → douczenie na całości → **bramka**: nowy model przyjęty tylko, jeśli na stałym zbiorze walidacyjnym (100 celów) ≥ rodzic.

**Ramiona (te same N na rundę, 5 ziaren):**
- A — pełna pętla (wszystkie próby + przepisanie celu + bramka);
- B — tylko własne sukcesy (RFT), bez porażek — oczekiwane plateau;
- C — jak A, ale etykiety z „hałaśliwego sędziego”: 28% porażek oznaczonych jako sukces (wstrzyknięte, wzór z notatki o sędziach) i bez przepisania celu — test narastania błędu sędziego;
- D — kontrola: te same 300 pchnięć/rundę, ale z zamrożonego modelu rundy 0 (albo losowe/ciekawość), bez aktualizacji zbierającego — test „czy pętla > więcej tych samych danych”.

**Miary na każdą rundę:** (1) sukces na **50 celach testowych nietkniętych** (nigdy w treningu ani bramce); (2) średni błąd końcowy w mm/°; (3) **pokrycie** odwiedzonych stanów klocka w siatce 1 cm × 1 cm × 15° (zawężenie rozkładu); (4) **regresja**: sukces na 30 celach z „łatwego” regionu z rundy 0; (5) koszt: pchnięcia, czas symulacji/robota, w realu interwencje (liczba, minuty, przyczyna) i temperatura serw.

**Kryteria (do prerejestracji; liczby wymyślone tutaj, do kalibracji w biegu próbnym):**
- **Runda 1:** A ≥ runda 0 **+10 pkt** na 50 celach testowych (średnia z 5 ziaren, przedział ufności 95% nad zerem) **i** A > D.
- **Runda 2:** A ≥ runda 1 **+5 pkt**, pokrycie stanów ≥ 90% pokrycia z rundy 1 (brak zawężenia), regresja ≤ 5 pkt.
- **Runda 3:** A ≥ runda 2 (bramka nie odrzuca wszystkiego); jeśli przyrost < 2 pkt → zapisać **plateau** i zatrzymać; dodatkowo: **różnica A − C rośnie z rundy 1 do 3** (≥ 5 pkt w rundzie 3) = dowód narastania błędu sędziego; **A − B ≥ 10 pkt w rundzie 3** = dowód, że porażki uczą.
- **Przejście do prawdziwego SO-101:** tylko gdy A spełni kryteria rund 1–2 w symulacji z wstrzykniętym szumem detekcji i dryfem wzmocnienia serwa; potem **jedna runda** realna (ok. 200–300 pchnięć), te same miary + księga interwencji i temperatur (procedura bezpieczeństwa z notatki o ciekawości).

**Co ten eksperyment rozstrzyga:** czy przy kotwicy fizycznej pętla daje zysk w 3 kolejnych rundach (literatura na realnym sprzęcie: do 5 rund, ale z człowiekiem jako kotwicą), gdzie staje, i ile kosztuje sędzia z błędami (ramię C) — czego w literaturze na prawdziwych robotach NIE ZNALAZŁEM.

### Gaps
- Brak pracy, która na prawdziwym robocie porównuje w kilku rundach kotwicę fizyczną z kotwicą VLM/LLM — NIE ZNALAZŁEM; ramię C jest pierwszym takim pomiarem (w symulacji).
- Rozmiar rundy (300) i progi (+10/+5 pkt, 2 cm, 15°) to wybory tej propozycji, nie wartości z literatury; Q-Planning sugeruje, że wystarczy nawet 20–100 prób na rundę.

---
*Głębokość lektury:* [PEŁNY] — RoboCat (sek. 2.1.2, 2.2, 5.3, 7, dod. B, F.2, Tab. 8–10), QT-Opt (sek. 4–6), Voyager (sek. 2–4). [PEŁNY częściowo] — Self-Improving EFM (100/128 tys. znaków), π*0.6 (100/134 tys.), SOAR, Q-Planning, LWD (100/140 tys.), Sirius, przegląd 2612.06775. [ABS] — EndoRSI, ReViSE, Gated RSI, CoachSI, StED, EmbodiRSI, SILVR, SARM2, NeuRobot, Scanford, Grounded RSI, ReSkill, R²SI, Kinex, HardwareRSI, ASPIRE, Evo-RL, ENPIRE, PlayWorld, PLD, RISE, MT-Opt, DexFlyWheel, logistyka 2606.05960. [SNIPPET] — DexFlyWheel 16,5→43,9→81,9; Xiaomi 90,2→~98%. Niedostępne: finch.agibot.com, itcanthink.substack.com.
