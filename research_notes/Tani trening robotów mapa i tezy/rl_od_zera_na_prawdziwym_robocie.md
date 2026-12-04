# RL od zera na prawdziwym robocie: efektywność próbkowa, koszty, patologie, luki (stan na 2026-12-04)

Notatki z przeglądu literatury (bez żadnych eksperymentów). Język: polski; tytuły prac, nazwy metod i słowa kluczowe — dosłownie po angielsku.

**Legenda poziomu lektury** (podana przy każdym źródle):
- **[PEŁNY]** — przeczytany pełny tekst (arXiv HTML / strona proceedings), liczby wzięte z treści;
- **[CZĘŚĆ]** — przeczytany abstrakt + wybrane sekcje pełnego tekstu (wyszukiwanie po słowach kluczowych w pełnym tekście);
- **[ABS]** — tylko abstrakt (arXiv API / strona abs);
- **[SNIPPET]** — tylko wynik wyszukiwarki / cytat w innej pracy; traktować jako niezweryfikowane.
- Identyfikatory arXiv, tytuły i daty sprawdzone na arxiv.org; **miejsca publikacji (konferencje, czasopisma) podaję przeważnie z pamięci** — przed cytowaniem w raporcie warto je potwierdzić. Fragmenty oznaczone „z pamięci” nie pochodzą z odczytanego tekstu.

**Zakres lektury**: 61 pozycji w katalogu. W całości przeczytane 2 prace ([S01], [S07]) i 1 strona dokumentacji ([S30]); 21 prac czytanych w pełnym tekście arXiv HTML metodą „abstrakt + sekcje wyników/ograniczeń wyszukane po słowach kluczowych” ([CZĘŚĆ]); 14 prac z abstraktem i kilkoma fragmentami pełnego tekstu ([ABS + fragmenty]); reszta to abstrakty lub snippety. Docelowych „12 prac w całości” nie osiągnąłem w ścisłym sensie — przy większości prac czytałem wybrane sekcje, nie każdy akapit; liczby cytuję tylko z fragmentów faktycznie odczytanych. Hosty: arxiv.org, export.arxiv.org, roboticsproceedings.org (przez curl), huggingface.co (WebFetch). Nie dotarłem do: OpenReview (recenzje), repozytoriów GitHub SERL/HIL-SERL/lerobot-sim2real, PDF-ów RSS.

**Uwaga o regule „bez pseudo od zera”**: w tych notatkach „od zera” = brak demonstracji, brak pretrenowanych enkoderów/VLA, brak danych offline i brak pretreningu w symulacji. Przy każdym systemie zaznaczam, czego używa.

## Pytanie 1. Najlepiej udokumentowane wyniki RL na prawdziwym robocie: ile prób, minut, kroków, jaki sprzęt

### Wniosek
Naprawdę od zera na robocie udokumentowano: chód czworonoga w 8–20 min (20 000 kroków) na laptopie oraz proste lub średnio trudne zadania manipulacyjne w 2–10 h. Wyniki „w minutach” dla precyzyjnej manipulacji (SERL, HIL-SERL, AutoSERL, CQN) zawsze korzystają z demonstracji i/lub pretrenowanego enkodera, a w jedynej bezpośredniej ablacji wariant bez demonstracji i interwencji ma 0% sukcesu.

### Ustalenia ze źródłami

| System | Robot i zadanie | Co „dostaje za darmo” | Dane / czas | Sprzęt obliczeniowy | Źródło |
|---|---|---|---|---|---|
| A Walk in the Park (DroQ, UTD 20) | Unitree A1, chód w przód, 20 Hz | nic (1000 losowych kroków na start) | < 20 000 próbek ≈ 17 min danych ≈ 20 min zegarowo; 4 przebiegi + 4 tereny po 1 | laptop, 1× RTX 2070 | [S01](https://arxiv.org/abs/2208.07860) |
| Gait in Eight (CrossQ, UTD 1) | HoneyBadger 4.0, chód, 40 Hz | nic | 20 000 kroków = 500 s ≈ 8 min „raw”; 50 000 kroków wielokierunkowo; realnie „significantly longer” | MacBook Pro M3 | [S03](https://arxiv.org/abs/2503.08375) |
| APRL | Unitree Go1, chód | nic | „minutes”; 1,4× szybciej po dalszym treningu | laptop, RTX 2070 | [S04](https://arxiv.org/abs/2310.17634) |
| DayDreamer (DreamerV2) | A1: wstanie + chód; UR5 i XArm: pick-place z obrazu; Sphero | nic | A1 1 h; UR5 8 h (2,5 obiektu/min); XArm 10 h (3,1 obiektu/min); Sphero < 2 h; pojedyncze przebiegi | „single GPU” | [S02](https://arxiv.org/abs/2206.14176) |
| MENTOR | Franka, 3 zadania z obrazu | nic (gęsta nagroda z pomiaru stanu) | 2–3 h; 83% vs 32% (DrM) | RTX 3090 | [S10](https://arxiv.org/abs/2410.14972) |
| AVG (bez bufora i batchy) | UR-Reacher-2, Create-Mover | nic | nieco ponad 2 h na przebieg, 5 przebiegów | uczenie przyrostowe (urządzenia o ograniczonych zasobach) | [S33](https://arxiv.org/abs/2411.15370) |
| Zhu i in. 2018 | tanie dłonie wielopalczaste | nic / kilka demonstracji | 4–7 h od zera; 2–3 h z demonstracjami | — (abstrakt) | [S43](https://arxiv.org/abs/1810.06045) |
| PILCO 2011 | tani manipulator bez sprzężenia pozy, kamera głębi, układanie klocków | nic (model GP) | „a handful of trials” | — (abstrakt) | [S40](https://www.roboticsproceedings.org/rss07/p08.html) |
| SERL (RLPD) | Franka: PCB, kabel, przenoszenie | 20 demonstracji, ResNet-10 z ImageNet | 20 / 31 / 105 min; 100/100 | 1× RTX 4090 | [S05](https://arxiv.org/abs/2401.16013) |
| HIL-SERL | Franka, 1–2 ramiona, montaż, Jenga, patelnia | 20 demonstracji, interwencje człowieka, ResNet-10 | 1–2,5 h; ~28 000–36 000 przejść | 1× RTX 4090 | [S06](https://arxiv.org/abs/2410.21845), tabela w [S08](https://arxiv.org/abs/2610.05882) |
| AutoSERL | Franka, UR5 + dłoń, 6 zadań | 1 demonstracja, skryptowe interwencje | 8–45 min; 50/50 | nie podano | [S07](https://arxiv.org/abs/2607.01651) |
| CQN | UR5, 4 zadania | 20–50 demonstracji, strata BC | „a few minutes of online training” | L4 (symulacja) | [S09](https://arxiv.org/abs/2407.07787) |
| MoDem-V2 | Franka (+ dłoń 10 DoF) | 10 demonstracji | ≤ ~2 h danych online | — | [S36](https://arxiv.org/abs/2309.14236) |
| FOWM (TD-MPC) | xArm | dane offline z robota | 22% → 67% w 20 próbach | — | [S37](https://arxiv.org/abs/2310.16029) |
| RL-100 | 8 zadań, diffusion policy | 31–200 demonstracji, kalibrowane chmury punktów | 8–31,5 h robota/zadanie; 1000/1000 | — | [S46](https://arxiv.org/abs/2510.14830), [S08](https://arxiv.org/abs/2610.05882) |
| Squint (sim-to-real) | SO-101, 8 zadań | symulator + randomizacja domeny (zero danych z robota) | 15 min treningu w symulacji; 73/80 na robocie | 1× RTX 3090 | [S12](https://arxiv.org/abs/2602.21203) |

- W ablacji HIL-SERL wariant „no demo no itv” ma 0% na RAM Insertion, Dashboard Assembly i Object Flipping; same demonstracje dają 48/0/100%; pełna metoda 100/100/100% — [S06](https://arxiv.org/abs/2410.21845).
- Maksymalna prędkość chodu uzyskana w „A Walk in the Park” była poniżej 0,1 m/s — [S04](https://arxiv.org/abs/2310.17634).
- Deklarowane „8 minut” w Gait in Eight to czas czystego zbierania danych; rzeczywisty trening jest „significantly longer” z powodu ręcznych resetów i zabezpieczeń — [S03](https://arxiv.org/abs/2503.08375).
- Dla czworonogów najlepsze wyniki uczenia od zera na robocie uzyskano metodami off-policy, ale „the tested conditions remain limited compared to mature zero-shot solutions” — [S39](https://arxiv.org/abs/2408.03539).
- BRO, SimBa, SimbaV2, TD-MPC2 i RLPD (w oryginalnych pracach) nie zawierają eksperymentów na fizycznym robocie; CrossQ wskazuje robota jako pracę przyszłą — [S19](https://arxiv.org/abs/2405.16158), [S20](https://arxiv.org/abs/2410.09754), [S21](https://arxiv.org/abs/2502.15280), [S22](https://arxiv.org/abs/2310.16828), [S18](https://arxiv.org/abs/1902.05605).

### Wnioskowania
- Rekordy „od zera w minutach” dotyczą zadań z gęstą, proprioceptywną nagrodą i krótką pętlą (lokomocja); manipulacja od zera pozostaje w skali godzin (MENTOR, DayDreamer, Zhu 2018). Dla taniego ramienia realistycznym punktem odniesienia są więc godziny, nie minuty — chyba że zadanie ma gęstą nagrodę ze stanu (reach, śledzenie trajektorii).
- Najnowsze algorytmy z benchmarków (SimbaV2, BRO, TD-MPC2) nie mają potwierdzenia na robocie; jedynym „nowym” algorytmem przeniesionym na sprzęt bez demonstracji jest CrossQ ([S03]).
- Model świata na prawdziwym robocie bez danych wcześniejszych ma tylko jedno mocne potwierdzenie (DayDreamer, 2022, pojedyncze przebiegi); późniejsze prace model-based (MoDem-V2, FOWM) dokładają demonstracje lub dane offline.

### Luki
- Nie znalazłem żadnej pracy z DreamerV3 ani TD-MPC2 uczonym od zera na fizycznym robocie (nie szukałem tego osobnym zapytaniem — wniosek z przejrzanych prac i ich cytowań).
- Liczby godzin dla SAC na Minitaurze i dłoni (2018) oraz szczegóły PILCO znam tylko z pamięci — w abstraktach ich nie ma ([S42], [S40]).
- Nie odczytałem czasów treningu EvoHIL na SO-101 ([S11]).

## Pytanie 2. Którym składnikom przypisuje się zyski i jakie są ablacje

### Wniosek
Powtarzalny wzorzec: (a) regularyzacja/normalizacja krytyka umożliwiająca dużo aktualizacji na próbkę — albo zastępująca wysokie UTD (CrossQ, SimbaV2); (b) ciasno ograniczona przestrzeń akcji i dobrze dobrany regulator niskiego poziomu; (c) w manipulacji — demonstracje i interwencje, bez których metoda nie startuje. Ablacje istnieją dla (a) i (b) głównie w symulacji; dla (c) na robocie.

### Ustalenia ze źródłami
- **UTD i regularyzacja**: SAC UTD=20 potrzebuje ~30 000 próbek; REDQ ~5000 mniej; sam dropout ≈ REDQ; sam layer norm jeszcze lepiej — „the important thing is not any single specific regularization technique” — [S01](https://arxiv.org/abs/2208.07860).
- **Normalizacja zamiast wysokiego UTD**: CrossQ (BatchNorm, bez sieci docelowych, UTD=1) dorównuje REDQ/DroQ przy ułamku kosztu; na robocie pozwolił podwoić częstotliwość sterowania do 40 Hz i w symulacji uczył się ~5× szybciej zegarowo niż DroQ — [S18](https://arxiv.org/abs/1902.05605), [S03](https://arxiv.org/abs/2503.08375).
- **Layer norm**: ogranicza wartości Q i zapobiega „catastrophic overestimation” (RLPD); redukuje przeszacowanie skuteczniej niż Clipped Double Q — [S16](https://arxiv.org/abs/2302.02948), [S25](https://arxiv.org/abs/2403.00514).
- **Resety**: potrzebne w BRO i SimBa przy wysokim UTD; SimbaV2 (normalizacja hipersferyczna) skaluje się bez resetów, a reset lekko szkodzi; APRL używa resetów na robocie — [S19](https://arxiv.org/abs/2405.16158), [S21](https://arxiv.org/abs/2502.15280), [S04](https://arxiv.org/abs/2310.17634).
- **Zespoły krytyków**: duże zespoły (REDQ) „remarkably effective” w RLPD, szczególnie przy rzadkiej nagrodzie; MoDem-V2 używa actor-critic ensembles dla bezpieczeństwa — [S16](https://arxiv.org/abs/2302.02948), [S36](https://arxiv.org/abs/2309.14236).
- **Skala sieci**: BRO — skalowanie krytyka pomaga (4,92 M parametrów wystarcza; 26,31 M nie daje więcej), skalowanie aktora nie; „algorithmic improvements matter less as the scale increases” — [S19](https://arxiv.org/abs/2405.16158).
- **Demonstracje i interwencje**: 0% → 49% → 100% (bez niczego → same demonstracje → demonstracje + interwencje) — [S06](https://arxiv.org/abs/2410.21845). Jedna demonstracja + automatyczne interwencje dorównują HIL-SERL — [S07](https://arxiv.org/abs/2607.01651).
- **Wycofywanie prowadzenia**: bez *intervention termination* wynik po szczycie przy ~19 500 krokach spada; l_term=10 lepsze od 50 — [S07](https://arxiv.org/abs/2607.01651). JSRL wycofuje guide-policy stopniowo jako curriculum stanów początkowych — [S57](https://arxiv.org/abs/2204.02372).
- **Przestrzeń akcji**: bez ograniczenia celów PD wokół pozy nominalnej agent nie robi postępu; tłumienie Kd regulatora PD decyduje o stabilności (Kd=1) i osiągalnej prędkości (Kd=20) — [S01](https://arxiv.org/abs/2208.07860). Sztywne ograniczenie przyspiesza start, ale powoduje nasycenie; APRL luzuje je w trakcie treningu wg błędu predykcji dynamiki — [S04](https://arxiv.org/abs/2310.17634). LeRobot: uczenie w przestrzeni stawów „often a harder problem”, zalecana przestrzeń końcówki z granicami — [S30](https://huggingface.co/docs/lerobot/hilserl). SERL: obserwacje i akcje w układzie względnym końcówki + *reference limiting* na warstwie 1 kHz zamiast przycinania akcji polityki — [S05](https://arxiv.org/abs/2401.16013). Joint Target Prediction daje szybsze, CPG stabilniejsze chody — [S03](https://arxiv.org/abs/2503.08375).
- **Wygładzanie akcji — sprzeczność**: filtr dolnoprzepustowy na celach PD „degrades learning efficiency” ([S01](https://arxiv.org/abs/2208.07860)), ale DayDreamer stosuje filtr Butterwortha ([S02](https://arxiv.org/abs/2206.14176)), a APRL filtr dolnoprzepustowy + interpolację 500 Hz ([S04](https://arxiv.org/abs/2310.17634)).
- **Częstotliwość sterowania**: 20 Hz (A1/Go1), 40 Hz (CrossQ), 10 Hz polityka nad 1 kHz impedancją (SERL/HIL-SERL), 2 Hz i ~0,5 Hz (UR5/XArm w DayDreamer); Squint trenuje w 10 Hz, a na SO-101 uruchamia 30 Hz z akcjami ×0,15 — [S01](https://arxiv.org/abs/2208.07860), [S03](https://arxiv.org/abs/2503.08375), [S05](https://arxiv.org/abs/2401.16013), [S02](https://arxiv.org/abs/2206.14176), [S12](https://arxiv.org/abs/2602.21203).
- **Moment aktualizacji**: aktualizacja po każdym kroku jest stabilniejsza i szybsza niż między epizodami ([S01](https://arxiv.org/abs/2208.07860)); CQN celowo aktualizuje między epizodami, żeby uniknąć szarpanych ruchów ([S09](https://arxiv.org/abs/2407.07787)).
- **Implementacja**: jit w JAX dał 2400 aktualizacji krytyka/s wobec efektywnych 7,5 Hz w PyTorch — [S01](https://arxiv.org/abs/2208.07860).
- **Klasyfikator nagrody / pretrenowany enkoder**: ResNet-10 z ImageNet w SERL, HIL-SERL, EvoHIL i LeRobot; w MENTOR pretrenowany enkoder daje tylko niewielki zysk (0,9/0,8 vs 0,8/0,7) — [S05](https://arxiv.org/abs/2401.16013), [S30](https://huggingface.co/docs/lerobot/hilserl), [S10](https://arxiv.org/abs/2410.14972).
- **Zależność od zadania**: skuteczność regularyzacji zależy od zadania; ranking algorytmów i hiperparametrów nie przenosi się między zadaniami na robotach — [S25](https://arxiv.org/abs/2403.00514), [S44](https://arxiv.org/abs/1809.07731), [S16](https://arxiv.org/abs/2302.02948).

### Wnioskowania
- Dla jednego komputera bez farmy GPU ścieżka „normalizacja zamiast UTD” (CrossQ, SimbaV2 przy UTD=1) jest lepiej uzasadniona kosztowo niż UTD=20; potwierdzenie na robocie ma tylko CrossQ.
- Trzy niezależne prace ([S04], [S07], [S57]) wskazują, że *stałe* rusztowanie (ograniczenie akcji, prowadzenie po demonstracji, guide-policy) przyspiesza start, ale ogranicza wynik końcowy, a harmonogram wycofywania jest parametrem krytycznym. Żadna nie mierzy wpływu na odporność poza zakresem fizyki treningu.
- Sprzeczność w sprawie filtrowania akcji sugeruje, że efekt zależy od tego, czy historia akcji jest w obserwacji (własność Markowa) — nikt tego nie rozdzielił eksperymentalnie w przejrzanych pracach.

### Luki
- Brak ablacji UTD / normalizacji / resetów wykonanej *na fizycznym robocie* (wszystkie w symulacji); na robocie są tylko porównania całych algorytmów.
- Brak ablacji przestrzeni akcji dla serw pozycyjnych bez czujnika momentu ([S31] dotyczy Franki; szczegółowych wyników tej pracy nie odczytałem).

## Pytanie 3. Patologie treningu z wysokim replay ratio: nazwy, pomiary, lekarstwa; związek z OOD i wczesnym rusztowaniem

### Wniosek
Zjawiska są dobrze nazwane i zmierzone w symulacji (Atari, DMC, ProcGen), a lekarstwa sprowadzają się do normalizacji, resetów i łagodnych perturbacji wag; jednocześnie trwa spór, czy „primacy bias” to nieodwracalne przeuczenie, czy dywergencja wartości dająca się usunąć normalizacją. Nie znalazłem żadnej pracy łączącej te patologie z odpornością na parametry fizyczne poza zakresem treningu ani z momentem włączenia rusztowania sterowania.

### Ustalenia ze źródłami
- **Primacy bias**: agent SAC intensywnie trenowany na pierwszych 100 przejściach nie uczy się nawet po setkach tysięcy nowych przejść; okresowy reset ostatnich warstw daje +40% (SPR, 4 aktualizacje/krok) i ponad +100% (SAC przy replay ratio 32) — [S23](https://arxiv.org/abs/2205.07802).
- **Dormant neurons**: odsetek τ-uśpionych neuronów rośnie w treningu; ReDo (recykling) lepszy niż resety i weight decay dla DQN — [S24](https://arxiv.org/abs/2302.12902).
- **Dywergencja wartości zamiast przeuczenia**: po primingu da się nauczyć („not impossible”), tylko bardzo wolno; przyczyną są zawyżone Q (także w rozkładzie) napędzane predykcją akcji OOD i momentum Adama; unit-ball normalization (OFN) usuwa potrzebę resetów — [S26](https://arxiv.org/abs/2403.05996).
- **Wczesna faza jest krytyczna (wizualny RL)**: bez interwencji na początku utrata plastyczności krytyka staje się „catastrophic and irrecoverable”, a późna utrata „is not a critical concern”; Adaptive RR zaczyna od niskiego replay ratio — [S27](https://arxiv.org/abs/2310.07418).
- **Taksonomia**: ponad 50 strategii; ogólna regularyzacja często lepsza niż interwencje dziedzinowe; replay ratio to najważniejszy hiperparametr dla utraty plastyczności — [S28](https://arxiv.org/abs/2411.04832).
- **Wzajemne oddziaływanie**: pełne resety zmieniają wskaźniki przeszacowania i przeuczenia bardziej niż metody celowane w te problemy — [S25](https://arxiv.org/abs/2403.00514).
- **Koszt resetu na sprzęcie**: reset powoduje „performance collapses”, szkodliwe dla bezpiecznego RL; MAD-TD uznaje resety za „infeasible in many real-world applications” — [S54](https://arxiv.org/abs/2310.20287), [S50](https://arxiv.org/abs/2410.08896).
- **Łagodne perturbacje**: shrink-and-perturb / regenerative regularization działają w on-policy RL przy przesunięciu rozkładu, final-layer reset zawodzi; MENTOR stosuje perturbację zależną od dormant ratio na prawdziwym robocie — [S29](https://arxiv.org/abs/2405.19153), [S10](https://arxiv.org/abs/2410.14972).
- **Związek z generalizacją**: przejściowa niestacjonarność wczesnego treningu RL „can permanently impact the latent representation and adversely affect generalisation performance” (ITER) — [S55](https://arxiv.org/abs/2006.05826); modele rozgrzane (warm-start) generalizują gorzej — [S56](https://arxiv.org/abs/1910.08475); badanie Juliani i Asha mierzy wynik na danych niewidzianych (ProcGen) — [S29](https://arxiv.org/abs/2405.19153).
- **Okresy krytyczne**: pojęcie użyte w RL tylko w kontekście wieloetapowego prowadzenia nagrodą — [S48](https://arxiv.org/abs/2208.04832); replikacja z 2025 r. twierdzi, że okresów krytycznych i straty warm-start można uniknąć cyklicznym learning rate — [S49](https://arxiv.org/abs/2510.09687).
- **Na robocie**: przegląd utraty plastyczności nie odwołuje się do robotów fizycznych (w przeszukanych fragmentach) — [S28](https://arxiv.org/abs/2411.04832); jedyne użycia resetów/perturbacji na sprzęcie to APRL i MENTOR — [S04](https://arxiv.org/abs/2310.17634), [S10](https://arxiv.org/abs/2410.14972).

### Wnioskowania
- Wynik projektu (d) („poprawna podpowiedź od kroku 0 szkodzi trwale, później pomaga”) i (a) („stały PD przyspiesza start, kosztuje 6–9% poza zakresem”) mają w literaturze RL trzy bliskie odpowiedniki: efekt pamięci niestacjonarności ([S55]), krytyczną wczesną fazę plastyczności krytyka ([S27]) oraz spadek po zbyt długim prowadzeniu ([S07]). Żaden nie dotyczy odporności na opóźnienie/tarcie.
- Skoro część autorów wiąże primacy bias z dywergencją wartości, a nie z nieodwracalnością, to hipoteza „rusztowanie włączone wcześnie szkodzi trwale” ma konkurencyjne wyjaśnienie optymalizacyjne (skala Q, learning rate) — tezy trzeba formułować tak, żeby te dwa mechanizmy rozróżnić (np. przez reset learning rate / normalizację cech jako kontrolę).

### Luki
- Brak pomiaru: UTD lub utrata plastyczności ↔ odporność na parametry fizyczne poza zakresem treningu (zapytania w sekcji „Luki i kandydaci na tezy”).
- Nie czytałem prac Lyle i in. (Understanding plasticity; Disentangling the causes; NaP), Dohare i in. (Nature 2024), Lee i in. (PLASTIC; Hare & Tortoise), BBF, SR-SAC — znam je z cytowań w [S28] i [S20]; brak ich w katalogu jest świadomym ograniczeniem budżetu.


## Pytanie 4. Co psuje się na tanim sprzęcie; czy są wyniki RL od zera na SO-100 / SO-101 / Koch

### Wniosek
Nie znalazłem żadnej publikacji z RL uczonym od zera bezpośrednio na ramieniu klasy SO-100/SO-101/Koch. Istnieją: jedna praca z HIL-RL na SO-101 (demonstracje + człowiek + pretrenowany enkoder), jedna sim-to-real (Squint) i dokumentacja LeRobot bez liczb. Źródła nazywają problemy tanich serw (tarcie, histereza, luz, dryf termiczny, zaszumione odczyty), ale ich wpływ na uczenie RL na robocie nie został zmierzony.

### Ustalenia ze źródłami
- Spośród 34 prac arXiv zawierających „SO-101” (ocena po tytułach, trzy przeczytane) tylko trzy dotyczą RL lub praktyki autonomicznej, i żadna nie uczy od zera na robocie — [S15](https://export.arxiv.org/api/query?search_query=all:%22SO-101%22), [S11](https://arxiv.org/abs/2608.03872), [S12](https://arxiv.org/abs/2602.21203), [S13](https://arxiv.org/abs/2611.19979).
- EvoHIL na SO-101: 30 demonstracji, interwencje człowieka, pretrenowany ResNet-10, akcje xyz końcówki, 10 Hz, dwa zadania (pchanie, chowanie pudełka) — [S11](https://arxiv.org/abs/2608.03872).
- Squint: polityki uczone 15 min w symulacji przenoszą się zero-shot na SO-101 z 91,3% sukcesu, ale wymagało to skalowania akcji ×0,15 i potrojenia częstotliwości do 30 Hz „without compromising safety”; brak color jitter obniża wynik do 58/80 — [S12](https://arxiv.org/abs/2602.21203).
- LeRobot wymaga karty Nvidia, zaleca zadania 5–10 s, granice przestrzeni roboczej i akcje w przestrzeni końcówki, bo w przestrzeni stawów niektóre zadania są „nearly impossible to learn”; RL z obrazu jest „sensitive to background distractions” (stąd przycinanie ROI); proces jest „very sensitive to the intervention strategy” — [S30](https://huggingface.co/docs/lerobot/hilserl).
- Na tanich serwach przybliżenie τ = K_t·I jest zawodne z powodu „gearbox friction, hysteresis, backlash, current saturation, and thermal drift”; stany tarcia i przekładni są niedostępne pomiarowo — [S14](https://arxiv.org/abs/2607.11734).
- Model tarcia Coulomb-Viscous z MuJoCo/Isaac Gym nie oddaje serw sterowanych niskimi wzmocnieniami typowymi dla RL; tarcie zależy od obciążenia — [S32](https://arxiv.org/abs/2410.08650).
- W tanich robotach obserwowane stany odbiegają od fizycznych „in the form of backlash or noisy joint readings” — motywacja do uczenia z pikseli w Robo-PlaNet — [S51](https://arxiv.org/abs/1911.03594).
- Tani manipulator bez sprzężenia pozy nauczył się układania klocków w garści prób metodą model-based z GP (2011) — [S40](https://www.roboticsproceedings.org/rss07/p08.html).
- Resety i czas człowieka: na SO-101 większość dodatkowego czasu człowieka wynikała z kostek wytrąconych poza zasięg; czas ścienny sesji na ramieniu przemysłowym to ok. 3× czas nagranej trajektorii — [S13](https://arxiv.org/abs/2611.19979), [S08](https://arxiv.org/abs/2610.05882).
- Bezpieczeństwo eksploracji: SERL/HIL-SERL polegają na regulatorze impedancyjnym 1 kHz z ograniczeniem błędu odniesienia (wymaga sterowania momentem); upadki i reset sieci oznaczają okresy złych akcji — [S05](https://arxiv.org/abs/2401.16013), [S54](https://arxiv.org/abs/2310.20287).
- Obliczenia przy robocie: SAC silnie traci na słabym komputerze lokalnym, a przeniesienie całości na zdalną stację tego nie naprawia — [S45](https://arxiv.org/abs/2210.02317).
- Opóźnienia: metody korygujące opóźnienia (DCAC) pokazano tylko na MuJoCo z dodanym opóźnieniem — [S59](https://arxiv.org/abs/2010.02966).
- Wąski rozkład startowy: RLPD 84% → 0% i HIL-SERL 94% → 2% przy przejściu z wąskiego na szeroki rozkład stanu początkowego (symulacja) — [S08](https://arxiv.org/abs/2610.05882).

### Wnioskowania
- Recepta SERL (impedancja 1 kHz + reference limiting) nie przenosi się wprost na serwa pozycyjne bez pomiaru momentu; LeRobot zastępuje ją granicami przestrzeni końcówki i małym krokiem (0,02 m) — czyli bezpieczeństwo kupuje się zawężeniem zadania.
- Brak wyników od zera na SO-101 przy istnieniu gotowego stosu (LeRobot HIL-SERL) sugeruje, że albo nikt tego nie opublikował, albo wariant bez demonstracji i interwencji nie działa (zgodnie z ablacją 0% w [S06]). Tego nie da się rozstrzygnąć z literatury.
- Wynik projektu (b) (model świata + wyobraźnia nie pobił „wyślij cel” na ramieniu z serwem pozycyjnym) nie ma odpowiednika w literaturze: prace model-based na tanich ramionach ([S40], [S51]) nie raportują porównania z trywialnym nastawieniem celu.

### Luki
- Nie dotarłem do repozytoriów i dyskusji społeczności LeRobot (GitHub/Discord zablokowane) — mogą tam być nieopublikowane wyniki RL na SO-100.
- Nie odczytałem, czy Squint mierzy wpływ luzu/opóźnienia serw (w przeszukanych fragmentach brak).
- Zapytania o Koch i „servo + from scratch” zwróciły 0 wyników, ale API arXiv w tym czasie dławiło ruch — traktować jako słaby dowód braku.

## Pytanie 5. Jak autorzy rozliczają koszt (czas ścienny, GPU, energia); wyniki na jednym CPU lub urządzeniu wbudowanym

### Wniosek
Standardem jest podanie czasu ściennego i modelu jednej karty GPU; definicje „czasu treningu” są nieporównywalne między pracami, a energii treningu na prawdziwym robocie nie raportuje żadna z przejrzanych prac. Uczenie bez dedykowanej karty graficznej pokazano dla lokomocji (CrossQ na MacBooku M3) i dla metod strumieniowych (do mikrokontrolera włącznie), kosztem prostszych zadań lub niższej efektywności próbkowej.

### Ustalenia ze źródłami
- „Training time” obejmuje różne rzeczy: HIL-SERL i ConRFT wliczają ruchy skryptowe, postoje i obliczenia; SERL obliczenia, resety i postoje; RL-100 sumuje trzy etapy; jednostki doświadczenia też się różnią (przejścia vs epizody) — [S08](https://arxiv.org/abs/2610.05882).
- Sprzęt deklarowany: RTX 2070 w laptopie ([S01](https://arxiv.org/abs/2208.07860), [S04](https://arxiv.org/abs/2310.17634)); RTX 4090 ([S05](https://arxiv.org/abs/2401.16013), [S06](https://arxiv.org/abs/2410.21845)); RTX 3090 ([S10](https://arxiv.org/abs/2410.14972), [S12](https://arxiv.org/abs/2602.21203)); MacBook Pro M3 ([S03](https://arxiv.org/abs/2503.08375)); „single GPU” ([S02](https://arxiv.org/abs/2206.14176)).
- Jedyna praca podająca moc karty: CQN — „a single 72W NVIDIA L4 GPU”, 6,5 h na przebieg w symulacji — [S09](https://arxiv.org/abs/2407.07787).
- Koszt badań, nie tylko pojedynczego przebiegu: 801,5 GPU-godzin na 386 przebiegów (Mulligan); TD-MPC2 4,2 GPU-dnia (5 M parametrów) do 33 GPU-dni (317 M) — [S08](https://arxiv.org/abs/2610.05882), [S22](https://arxiv.org/abs/2310.16828).
- Wyższe UTD = „higher wallclock time and energy consumption” (stwierdzenie jakościowe, bez pomiaru) — [S18](https://arxiv.org/abs/1902.05605).
- Pomiary energii DRL istnieją dla Atari: różnice do 24% energii i ~68% kosztu między algorytmami; temat „largely unexplored” — [S52](https://arxiv.org/abs/2509.05273).
- Koszt ucieleśniony na SO-101: czas ścienny, droga kątowa stawów jako proxy zużycia, interwencje człowieka (bez energii elektrycznej, bez uczenia) — [S13](https://arxiv.org/abs/2611.19979).
- Bez GPU / urządzenia wbudowane: CrossQ na MacBooku M3 ([S03](https://arxiv.org/abs/2503.08375)); AVG — uczenie przyrostowe na prawdziwych robotach, ~2 h ([S33](https://arxiv.org/abs/2411.15370)); Stream-Q na ESP32-S3 ([S34](https://arxiv.org/abs/2410.14606)); trening na mikrokontrolerze w RLtools ([S35](https://arxiv.org/abs/2306.03530)).
- Metody batchowe „fail catastrophically” przy małych buforach; SAC degraduje się na słabym komputerze lokalnym — [S33](https://arxiv.org/abs/2411.15370), [S45](https://arxiv.org/abs/2210.02317).
- Profil czasu wizualnego SAC w symulacji: 60% aktualizacje gradientowe, 38% symulacja i rendering — [S12](https://arxiv.org/abs/2602.21203).
- Zmienna częstotliwość sterowania jako sposób na oszczędność obliczeń i energii przy wdrożeniu — [S53](https://arxiv.org/abs/2401.09286).

### Wnioskowania
- Rzetelne porównanie kosztu wymaga własnej, jednolitej księgi: kroki środowiska, czas ścienny z resetami, czas człowieka, liczba aktualizacji gradientowych, energia z gniazdka (komputer + robot). Żadna praca nie podaje wszystkich pięciu.
- Pomiar energii całego treningu RL na robocie (kWh) byłby nowym wkładem sam w sobie.

### Luki
- Nie znalazłem żadnego raportu kWh dla treningu RL na fizycznym robocie (zapytania w sekcji „Luki i kandydaci na tezy”).
- Nie odczytałem, na jakim komputerze pokładowym liczono AVG ([S33]) ani szczegółów sprzętowych DayDreamer.

## Pytanie 6. Wyniki negatywne i nieudane replikacje

### Wniosek
Formalnych „failed replication” dla SERL/HIL-SERL/DayDreamer nie znalazłem; negatywne wyniki pojawiają się jako ablacje, linie bazowe u konkurentów i prace polemiczne. Pełna lista — w sekcji końcowej „Wyniki negatywne i spory”.

### Ustalenia ze źródłami
- Najważniejsze: 0% bez demonstracji i interwencji ([S06](https://arxiv.org/abs/2410.21845)); załamanie przy szerokim rozkładzie startowym ([S08](https://arxiv.org/abs/2610.05882)); SERL z 20 demonstracjami 0–20/50 w budżecie, w którym AutoSERL ma 50/50 ([S07](https://arxiv.org/abs/2607.01651)); pętla otwarta lepsza od DRL przy szumie czujników i w sim-to-real bez randomizacji ([S38](https://arxiv.org/abs/2310.05808)); ranking algorytmów nie przenosi się między zadaniami na robotach ([S44](https://arxiv.org/abs/1809.07731)).

### Wnioskowania
- Brak niezależnych replikacji „20 minut” i „1–2,5 h” poza grupami autorów oznacza, że nagłówkowe liczby należy traktować jako górną granicę osiągalną przy starannej inżynierii, nie jako oczekiwanie.

### Luki
- Recenzji OpenReview nie czytałem (budżet), więc krytyki recenzentów nie uwzględniłem.

## Katalog źródeł (tytuł, rok, miejsce, URL, co przeczytano, liczby, ograniczenia)

### A. Systemy uczone na prawdziwym robocie (lokomocja)

**[S01] A Walk in the Park: Learning to Walk in 20 Minutes With Model-Free Reinforcement Learning** — Smith, Kostrikov, Levine, 2022, arXiv:2208.07860. https://arxiv.org/abs/2208.07860 **[PEŁNY]**
- Sprzęt: Unitree A1 (12 DoF), wyłącznie czujniki pokładowe; trening na laptopie Origin EON15-X z jedną kartą NVIDIA RTX 2070.
- Algorytm: SAC z UTD = 20 + regularyzacja krytyka (DroQ: dropout + layer norm), JAX; 1000 losowych kroków na start (~1 min), potem trening synchroniczny: 20 aktualizacji krytyka + 1 aktora między każdą akcją co 0,05 s.
- Liczby: chód w < 20 000 próbek ≈ 17 min danych ≈ 20 min czasu ściennego (4 powtórzenia na płaskim podłożu; po jednym przebiegu na 4 innych terenach). Implementacja JAX z jit: 2400 aktualizacji krytyka/s (odpowiada 120 Hz); „najlepsza implementacja PyTorch” pozwalała tylko na efektywne 7,5 Hz; pierwsza wersja JAX 700 aktualizacji/s (35 kroków/s) — za mało na laptopie.
- Ablacje (symulacja MuJoCo, 10 ziaren): (i) akcje = cele pozycyjne PD w 20 Hz ograniczone do [p−o, p+o] wokół pozy nominalnej (o = [0.2, 0.4, 0.4] rad) — **bez ograniczenia przestrzeni akcji agent „cannot make any progress”**; (ii) tłumienie Kd regulatora PD silnie wpływa na uczenie (Kd=1 niestabilne, Kd=20 nie osiąga prędkości, wybrano 10); (iii) **filtr dolnoprzepustowy na celach PD pogarsza efektywność** („creates a dependency on action history that violates the Markovian assumption”); (iv) SAC UTD=1 vs UTD=20 vs REDQ vs DroQ vs sam layer norm vs sam dropout: „layer norm (even without dropout) leads to even better performance” — wniosek autorów: liczy się *jakakolwiek* odpowiednia regularyzacja umożliwiająca wysokie UTD, nie konkretna technika; (v) aktualizacja po każdym kroku lepsza niż między epizodami.
- Ograniczenia: tylko chód w przód; nagroda z estymatora prędkości (filtr Kalmana) systematycznie zaniża prędkość; w [S04] ci sami autorzy podają, że maks. prędkość osiągnięta tutaj była < 0,1 m/s; jeden przebieg na teren poza płaskim.

**[S02] DayDreamer: World Models for Physical Robot Learning** — Wu, Escontrela, Hafner, Goldberg, Abbeel, 2022 (CoRL 2022), arXiv:2206.14176. https://arxiv.org/abs/2206.14176 **[CZĘŚĆ]**
- Algorytm: DreamerV2 (RSSM + aktor-krytyk w wyobraźni, horyzont H=16, batch wyobraźni 16K na jednym GPU), wątek uczący oddzielony od wątku sterującego; te same hiperparametry na 4 robotach.
- Liczby: Unitree A1 — z leżenia na plecach do chodu w 1 h bez resetów, akcje = kąty silników w 20 Hz realizowane przez PD + filtr Butterwortha; po 1 h adaptacja do popchnięć w 10 min; bazowy SAC nauczył się tylko przewracać. UR5 (obraz, rzadka nagroda, dyskretne akcje, 2 Hz): 2,5 obiektu/min po 8 h. XArm („accessible low-cost 7 DOF”, sterowany ~0,5 Hz, RGB-D): 3,1 obiektu/min po 10 h. Sphero: nawigacja z pikseli < 2 h.
- Ograniczenia: wykres A1 to „a single training run”; brak ziaren; manipulacja wymaga 8–10 h; sprzęt obliczeniowy opisany tylko jako „single GPU”.

**[S03] Gait in Eight: Efficient On-Robot Learning for Omnidirectional Quadruped Locomotion** — Bohlinger i in., 2025, arXiv:2503.08375. https://arxiv.org/abs/2503.08375 **[CZĘŚĆ]**
- Sprzęt: czworonóg HoneyBadger 4.0 (MAB Robotics); trening na **MacBooku Pro M3** podłączonym Ethernetem/ROS 2 (bez dedykowanej karty NVIDIA — autorzy przeciwstawiają to [S01], [S04]).
- Algorytm: **CrossQ** (UTD = 1, BatchNorm w krytyku, bez sieci docelowych); dzięki taniej aktualizacji sterowanie 40 Hz zamiast 20 Hz.
- Liczby: 20 000 kroków = 500 s ≈ 8 min „raw training time” dla chodu w przód; 50 000 kroków dla chodu wielokierunkowego. W symulacji (10 ziaren) CrossQ osiąga dobrą politykę po 1 min, DroQ potrzebuje ~5× więcej czasu; CrossQ ma też najmniej upadków w treningu i najniższą normę zmiany akcji.
- Dwie architektury sterowania: Joint Target Prediction (szybkie, agresywne) vs Central Pattern Generators (stabilne, naturalne).
- Ograniczenia: „actual training duration is significantly longer” (ręczne resety po upadkach, odwracanie robota przy granicy pola, wyzwalacze bezpieczeństwa) — 8 min to czas czystego zbierania danych.

**[S04] Grow Your Limits: Continuous Improvement with Real-World RL for Robotic Locomotion (APRL)** — Smith, Cao, Levine, 2023, arXiv:2310.17634. https://arxiv.org/abs/2310.17634 **[CZĘŚĆ]**
- Sprzęt: Unitree Go1, laptop Origin EON15-X z RTX 2070; cele kątowe do PD (Kp=20, Kd=1), 20 Hz, + filtr dolnoprzepustowy i interpolacja akcji 500 Hz.
- Idea: *adaptive policy regularization* — miękkie ograniczenie przestrzeni akcji, które jest **luzowane w trakcie treningu** zależnie od błędu predykcji modelu dynamiki; do tego resety sieci (przeciw „early overfitting”).
- Liczby/tezy: chód od zera „in minutes”; 1,4× większa prędkość po dalszym treningu niż poprzednia praca; ~2× lepsza średnia prędkość w trudnych sytuacjach (pochylnia, materac, trawa). Autorzy: stałe, twarde ograniczenie akcji przyspiesza start, ale daje nasycenie; w [S01] maks. prędkość < 0,1 m/s. Podejście CMDP (Ha et al.) „still requires many failures”.
- Ograniczenia: jedna platforma, lokomocja; brak analizy OOD w sensie parametrów fizycznych.

### B. Systemy uczone na prawdziwym robocie (manipulacja)

**[S05] SERL: A Software Suite for Sample-Efficient Robotic Reinforcement Learning** — Luo i in., 2024 (ICRA 2024), arXiv:2401.16013. https://arxiv.org/abs/2401.16013 **[CZĘŚĆ]**
- Sprzęt: Franka Panda, 2 kamery nadgarstkowe, „single Nvidia RTX 4090”. Polityka 10 Hz → regulator impedancyjny 1 kHz z *reference limiting* (ograniczenie błędu |e| ≤ Δ na warstwie czasu rzeczywistego zamiast przycinania akcji polityki).
- Algorytm: RLPD (wysokie UTD, symmetric sampling 50/50 dane wcześniejsze/online, layer norm), **ImageNet-pretrained ResNet-10** jako enkoder, 20 demonstracji teleoperowanych, nagroda z klasyfikatora binarnego, opcjonalnie forward-backward (bez resetów).
- Liczby: PCB insertion 20 min, cable routing 31 min, object relocation 105 min (dwie polityki); 100/100 sukcesów; BC na 100 demonstracjach wyraźnie gorsze (RL lepsze 1,7× / 5× / 10×). „Training time includes all computation, resets, and intended stops”.
- Ograniczenia: wymaga demonstracji i pretrenowanego enkodera (małego); randomizacja dotyczy pozy startowej ramienia (obserwacje w układzie względnym), obiekt nieruchomy — patrz [S08].

**[S06] Precise and Dexterous Robotic Manipulation via Human-in-the-Loop Reinforcement Learning (HIL-SERL)** — Luo, Xu, Wu, Levine, 2024 (Science Robotics 2025), arXiv:2410.21845. https://arxiv.org/abs/2410.21845 **[CZĘŚĆ]**
- Sprzęt: Franka (jedno/dwa ramiona), RTX 4090; polityka 10 Hz, impedancja 1000 Hz; osobny krytyk DQN dla dyskretnego chwytaka; ResNet-10 pretrenowany na ImageNet.
- Liczby: prawie 100% sukcesu po 1–2,5 h treningu; średnio +101% sukcesu i 1,8× krótszy cykl niż imitacja (HG-DAgger) przy tej samej liczbie epizodów ludzkich. Wg tabel zebranych w [S08]: IKEA side panel 20 demonstracji, 31 000/36 000 przejść, 2 h/1,75 h; cable clipping 20 demonstracji, 28 000 przejść, 1,25 h.
- **Kluczowa ablacja (Tabela 1b)**: „HIL-SERL no demo no itv” (czyli naprawdę od zera) = **0% na RAM Insertion, Dashboard Assembly i Object Flipping**; „no itv” (same demonstracje) = 48 / 0 / 100 (średnio 49%); pełny HIL-SERL = 100 / 100 / 100. Inne: Diffusion Policy (200 demonstracji) 27/18/56; IBRL 75/0/95; Residual RL 0/0/97; DAPG 8/18/72.
- Ograniczenia (autorzy): brak szerokiej randomizacji i testów generalizacji w nieustrukturyzowanym otoczeniu; niepewne skalowanie do długich horyzontów; człowiek stale w pętli (odsetek interwencji raportowany tylko jako krzywa — uwaga z [S08]).

**[S07] One Demonstration Is Enough for Real-World Robotic Reinforcement Learning (AutoSERL)** — 2026, arXiv:2607.01651. https://arxiv.org/abs/2607.01651 **[PEŁNY]**
- Sprzęt: Franka + 2× RealSense D405 (wkładanie), UR5 + dłoń Inspire + 2× D435 (wieszanie, szuflada); akcja = 6D delta pozy końcówki; rzadka binarna nagroda; epizod ≤ 300 kroków.
- Idea: jedna demonstracja zastępuje człowieka: *sliding window intervention* (ściąganie do trajektorii demonstracji przy odchyleniu > th2 = 2 cm), *safety recovery* (powrót do punktu odzysku i odtworzenie fragmentu demonstracji), **intervention termination** (wyłączenie prowadzenia, gdy epizod kończy się sukcesem przy < l_term = 10 interwencjach).
- Liczby: 6 zadań, 50/50 sukcesów po 8 min (USB, wtyczka), 25–45 min (wieszanie, szuflada); SERL z 20 demonstracjami przy tym samym czasie: 20/50, 0/50, 0/50, 6/50, 0/50, 0/50; czas do 50/50 porównywalny lub krótszy niż HIL-SERL na 5 z 6 zadań (np. 25 vs 60 min, 35 vs 70 min).
- **Ablacja istotna dla „rusztowań”**: bez *intervention termination* wynik osiąga szczyt ok. 19 500 kroków, a potem **spada** („over-reliance on external corrections”); l_term=10 lepsze niż 50. Bez mechanizmu odzysku — gorzej niż zwykły SERL. Trajektoria polityki 54 kroki vs demonstracja 99 kroków (wychodzi poza imitację).
- Ograniczenia: zadania typu „obiekt w dłoni + jeden cel”, tylko 6D delta EE; randomizacja ±3 cm tylko w jednym teście; brak danych o sprzęcie obliczeniowym.

**[S08] Mulligan: Performance-Guided Data Collection for Efficient On-Robot Learning** — Ankile, Dong i in. (Stanford), 2026, arXiv:2610.05882. https://arxiv.org/abs/2610.05882 **[CZĘŚĆ — wstęp, related work, dodatki K.1–K.4, tabele kosztów]**
- Najważniejsze dla nas są **tabele porównawcze i krytyka**: (i) najlepsze wyniki real-world RL uzyskano przy **centymetrowej randomizacji stanu początkowego**: HIL-SERL 8 cm/1° (ramię) lub 4 cm/10° (obiekt); ConRFT 2–3 cm; SERL 10×10–20×20 cm, ale randomizowane jest ramię przy nieruchomym obiekcie, a obserwacje są w układzie końcówki („the observation absorbs the reset by design”). (ii) W symulacji **RLPD: 84% na Square-Narrow, 0% na Square-Broad; HIL-SERL z interwencjami: 94% i 2%**. (iii) „Training time” nie jest porównywalny między pracami: HIL-SERL/ConRFT wliczają ruchy skryptowe, zamierzone postoje i obliczenia; SERL — obliczenia, resety, postoje; RL-100 sumuje 3 etapy. (iv) RL-100: 8–31,5 h robota na zadanie (np. orange juicing: 109 demonstracji + 791 epizodów offline + 990 online = 31,5 h; unscrewing 8 h). (v) ConRFT: 20–30 demonstracji, 80–120 epizodów online, 45–60 min (ale startuje z pretrenowanego VLA). (vi) własny pomiar: czas ścienny sesji ≈ 3× czas nagranej trajektorii (5,2 h sesji na 104 min trajektorii).
- Koszt obliczeń własnych: 801,5 GPU-godzin na 386 przebiegów (H100, L40S, RTX 4500 Ada, A40, A6000).
- Cytuje też: ta sama polityka może spaść z 13/20 do 0/8 „after an unrelated change to the lab”.
- Ograniczenia: praca dotyczy batch-online imitacji+wartości (nie RL od zera); tabele to kompilacja deklaracji innych autorów.

**[S09] Continuous Control with Coarse-to-fine Reinforcement Learning (CQN)** — Seo, Uruç, James, 2024 (CoRL 2024), arXiv:2407.07787. https://arxiv.org/abs/2407.07787 **[CZĘŚĆ]**
- Wartościowy (value-based) RL z dyskretyzacją „coarse-to-fine”; UR5, 20–50 demonstracji, 4 zadania; „within a few minutes of online training”; 50 lub 100 kroków aktualizacji **między epizodami** (żeby uniknąć szarpanych ruchów); pomocnicza strata BC. Symulacja RLBench: jedna karta NVIDIA L4 (72 W), 6,5 h na przebieg.
- Ograniczenia: wymaga demonstracji; wąskie rozkłady stanu początkowego (wg [S08]).

**[S10] MENTOR: Mixture-of-Experts Network with Task-Oriented Perturbation for Visual Reinforcement Learning** — Huang i in., 2024/2025 (ICML 2025), arXiv:2410.14972. https://arxiv.org/abs/2410.14972 **[CZĘŚĆ]**
- Wizualny RL **od zera na prawdziwym robocie** (Franka Panda, RealSense D435, nagroda = odległość od stanu docelowego, losowana poza startowa): Peg Insertion i Cable Routing po 3 h, Tabletop Golf 2 h; średnio 83% sukcesu vs 32% dla DrM; RTX 3090. Wariant z pretrenowanym enkoderem tylko nieznacznie lepszy (0,9/0,8 vs 0,8/0,7 na dwóch zadaniach).
- Składniki: szkielet mixture-of-experts + perturbacja wag zależna od *dormant ratio* (interpolacja wag ku losowej inicjalizacji — odmiana shrink-and-perturb).
- Ograniczenia: gęsta nagroda z pomiaru stanu; niższa przepustowość (FPS) niż bazowe; jedna platforma.

**[S11] EvoHIL: Self-Evolving Reward and Flow-Matched Policy Optimization for Robust Human-in-the-Loop Reinforcement Learning** — 2026, arXiv:2608.03872. https://arxiv.org/abs/2608.03872 **[CZĘŚĆ]**
- Jedyny znaleziony artykuł arXiv z **RL uczonym na prawdziwym SO-101**: HIL-RL (replay RLPD, równe próbkowanie online/prior), 2 zadania na SO-101 (candy pushing, medicine-box stowing; 30 demonstracji, kamery top/side(+wrist), 10 Hz, akcja = xyz końcówki (+chwytak), chunk H=24/E=4) oraz 4 zadania na Franka FR3. Enkoder: **pretrenowany ResNet-10**. Porównania z HIL-SERL, HG-DAgger, BC, IBRL, ACT przy zmianie oświetlenia.
- Ograniczenia: człowiek w pętli + demonstracje + pretrenowany enkoder (nie „od zera”); czasy treningu na SO-101 nie zostały przeze mnie odczytane z tabel; akcje w przestrzeni końcówki, nie surowe cele serw; koszt relightingu 6,8 h GPU na 8000 przejść (Cosmos-Transfer1).

### C. Tani sprzęt klasy SO-100 / SO-101 / Koch

**[S12] Squint: Fast Visual Reinforcement Learning for Sim-to-Real Robotics** — 2026, arXiv:2602.21203. https://arxiv.org/abs/2602.21203 **[CZĘŚĆ]**
- Wizualny SAC w ManiSkill3 (równoległa symulacja, distributional critic, obraz 16×16 „squinting”, layer norm, strojone UTD), **bez demonstracji**, 8 zadań „SO-101 Task Set” z silną randomizacją domeny; trening 15 min na jednej RTX 3090 (większość zadań < 6 min); wdrożenie zero-shot na prawdziwym 5-DoF SO-101: **73/80 = 91,3%** (SAC 65/80, PPO 50/80, DrQ-v2 8/80, BC 38/80; 10 prób/zadanie; wdrażano najlepsze z 5 ziaren). Bez color jitter: 58/80.
- Interfejs: w symulacji 10 Hz, „PD Joint Position Target Delta controller”; na robocie akcje skalowane ×0,15 i częstotliwość potrojona do 30 Hz (świadoma niezgodność sim/real). Profil czasu: 60% aktualizacje gradientowe, 38% symulacja+rendering.
- Ograniczenia: to sim-to-real, nie uczenie na robocie; „najlepsze ziarno” do wdrożenia; brak pomiaru wpływu luzu/tarcia/opóźnienia serw; 5 ziaren w symulacji.

**[S13] Practice Is Not Free: Measuring the Embodied Cost of Reset-Free Robot Practice** — 2026, arXiv:2611.19979. https://arxiv.org/abs/2611.19979 **[CZĘŚĆ — wstęp, sformułowanie, system]**
- Samodzielnie zbudowany SO-101 (serwa Feetech), dwie polityki ACT (52 M parametrów, 43 i 76 demonstracji) resetujące się nawzajem; detektor sukcesu z kamery; **księga kosztów**: czas ścienny, sumaryczna droga kątowa stawów (proxy zużycia), interwencje człowieka. Inferencja na RTX 2060 6 GB, trening na wynajętej RTX 5090 (50 h → 12 h po poprawce kodowania danych).
- Liczby: 51 min czasu robota; 36% vs 27% czasu straconego na porażki dla dwóch reguł (nieistotne statystycznie); porażki nie grupują się; walidacyjna strata rosła, gdy realny sukces rósł; efekt pokrycia: skupienie demonstracji w mniejszym obszarze 8/20 → 10/10.
- Ograniczenia: polityki **zamrożone** (brak uczenia z praktyki) — pętla RL na SO-101 wskazana jako „future work”.

**[S14] NeuralActuator: Neural Actuation Modeling for Robot Dynamics and External Force Perception** — 2026, arXiv:2607.11734. https://arxiv.org/abs/2607.11734 **[CZĘŚĆ]**
- Model aktuatora (Transformer, 1,44 M parametrów, 0,25 ms inferencji) uczony przez różniczkowalną symulację z trajektorii poz, bez pomiaru momentu; platformy: OpenManipulator-X, **SO-101 z serwami STS3215**, Franka. Teza: przybliżenie τ = K_t·I zawodzi na tanich serwach przez „gearbox friction, hysteresis, backlash, current saturation, and thermal drift”.
- Ograniczenia: nie jest to RL; pokazuje jednak, że identyfikacja aktuatora tanich serw jest aktywnym tematem w 2026 r.

**[S15] Lista prac arXiv zawierających „SO-101” (zapytanie API 2026-12-04)** — https://export.arxiv.org/api/query?search_query=all:%22SO-101%22 **[ABS/tytuły]**
- 34 trafienia; przytłaczająca większość to imitacja/VLA (ACT, Diffusion Policy, SmolVLA, π0.5, GR00T), benchmarki (SO-101 Bench, ArmnetBench, LeBox, RoboColosseum), bezpieczeństwo i inferencja na brzegu (np. „Bimanual Manipulation Within an 8 GB Budget … Entry-Level Jetson”, „vla.simd: Efficient CPU Inference”). Prace z RL: tylko [S11] (HIL-RL), [S12] (sim-to-real), [S13] (praktyka bez uczenia). Zapytanie `all:"SO-100" AND all:reinforcement` → 0 trafień; `all:"SO-ARM100" OR all:"SO100" OR all:"SO101"` → 13 trafień, żadnego o RL od zera.

### D. Algorytmy o wysokiej efektywności próbkowej (głównie symulacja)

**[S16] Efficient Online Reinforcement Learning with Offline Data (RLPD)** — Ball, Smith, Kostrikov, Levine, 2023 (ICML 2023), arXiv:2302.02948. https://arxiv.org/abs/2302.02948 **[CZĘŚĆ]**
- Trzy składniki: wysokie UTD, symmetric sampling (50% danych offline w każdym batchu), LayerNorm w krytyku („bounds the values and prevents catastrophic overestimation”), + duży zespół krytyków (random ensemble distillation jak w REDQ). Bez pretreningu offline: „run online RL from scratch with offline data included in a replay buffer”. Do 2,5× lepiej niż wcześniejsze wyniki; autorzy podkreślają, że część wyborów projektowych jest **zależna od środowiska**.
- Ograniczenia: symulacja; na prawdziwym robocie użyty dopiero w [S05]/[S06]; porażka przy szerokim rozkładzie startowym wg [S08].

**[S17] Dropout Q-Functions for Doubly Efficient Reinforcement Learning (DroQ)** — Hiraoka i in., 2021 (ICLR 2022), arXiv:2110.02034. https://arxiv.org/abs/2110.02034 **[ABS + fragmenty]**
- Mały zespół Q z dropoutem i layer norm; efektywność próbkowa porównywalna z REDQ (UTD=20) przy koszcie obliczeń zbliżonym do SAC. REDQ (Chen i in., 2021, arXiv:2101.05982 — **[z pamięci/cytowań, nie czytano]**): zespół N=10, minimum po losowym podzbiorze, UTD=20.

**[S18] CrossQ: Batch Normalization in Deep Reinforcement Learning for Greater Sample Efficiency and Simplicity** — Bhatt i in., 2019/2024 (ICLR 2024), arXiv:1902.05605. https://arxiv.org/abs/1902.05605 **[ABS + fragmenty]**
- UTD = 1, BatchNorm liczony na połączonym batchu (s,a) i (s′,a′), bez sieci docelowych, szersze warstwy krytyka; dorównuje/przewyższa REDQ i DroQ (UTD=20) przy wielokrotnie mniejszym koszcie. Autorzy wprost: wyższe UTD = „higher wallclock time and energy consumption”. Prawdziwy robot wskazany jako praca przyszła (zrealizowane w [S03]).

**[S19] Bigger, Regularized, Optimistic: scaling for compute and sample-efficient continuous control (BRO)** — Nauman i in., 2024 (NeurIPS 2024), arXiv:2405.16158. https://arxiv.org/abs/2405.16158 **[ABS + fragmenty]**
- Duży regularyzowany krytyk (BroNet, ~4,92 M parametrów; 26,31 M nie pomaga), optymistyczna eksploracja, okresowe resety, wysoki replay ratio; 40 zadań (DMC, MetaWorld, MyoSuite), 1 M kroków, 10 ziaren; ~25% szybszy zegarowo niż TD-MPC2; „BRO (Fast)” ma koszt zegarowy zwykłego SAC. Tezy: „algorithmic improvements matter less as the scale increases”; skalowanie aktora nie pomaga. Ograniczenie (autorzy): większy model → większa pamięć i problem z inferencją w czasie rzeczywistym przy wysokiej częstotliwości sterowania.

**[S20] SimBa: Simplicity Bias for Scaling Up Parameters in Deep Reinforcement Learning** — Lee i in., 2024 (ICLR 2025), arXiv:2410.09754. https://arxiv.org/abs/2410.09754 **[ABS + fragmenty]** — normalizacja obserwacji statystykami bieżącymi (RSNorm) + blok rezydualny + layer norm; poprawia SAC, TD-MPC2, PPO, METRA; brak eksperymentów na robocie.

**[S21] Hyperspherical Normalization for Scalable Deep Reinforcement Learning (SimbaV2)** — Lee i in., 2025 (ICML 2025), arXiv:2502.15280. https://arxiv.org/abs/2502.15280 **[ABS + fragmenty]**
- Normalizacja hipersferyczna wag i cech + dystrybucyjny krytyk ze skalowaniem nagrody; 57 zadań (MuJoCo, DMC, MyoSuite, HumanoidBench), 1 M próbek; przy UTD=1 przewyższa TD-MPC2 (0,749 przy UTD=1), Simba (0,818 przy UTD=8) i BRO (0,807 przy UTD=8). **Skaluje się z UTD bez resetów; reset lekko pogarsza** (Simba bez resetu nasyca się). Brak robota.

**[S22] TD-MPC2: Scalable, Robust World Models for Continuous Control** — Hansen, Su, Wang, 2023 (ICLR 2024), arXiv:2310.16828. https://arxiv.org/abs/2310.16828 **[ABS + fragmenty]**
- 104 zadania online, jeden zestaw hiperparametrów; UTD = 1 (dla porównania autorzy podają, że DreamerV3 używa UTD = 512 i ~20 M parametrów); domyślnie 5 M parametrów; agent wielozadaniowy 317 M parametrów = 33 GPU-dni (5 M = 4,2 GPU-dnia na 80 zadaniach). Brak eksperymentów na robocie w tej pracy.

### E. Patologie treningu z wysokim replay ratio

**[S23] The Primacy Bias in Deep Reinforcement Learning** — Nikishin, Schwarzer, D'Oro, Bacon, Courville, 2022 (ICML 2022), arXiv:2205.07802. https://arxiv.org/abs/2205.07802 **[CZĘŚĆ]**
- Definicja: skłonność do nadmiernego polegania na wczesnych interakcjach i ignorowania późniejszych. Eksperyment *heavy priming*: SAC intensywnie trenowany na pierwszych 100 przejściach w quadruped-run „is unable to learn even after collecting hundreds of thousands of new transitions” (10 przebiegów). Lekarstwo: okresowy reset ostatnich warstw (lub całych sieci) przy zachowaniu bufora; SPR +40% przy 4 aktualizacjach/krok; SAC najlepszy przy replay ratio 32, gdzie resety dają > +100%.
- Ograniczenia: Atari 100k i DMC; reset powoduje chwilowe załamanie wyników (istotne dla robota — patrz pytanie 3).

**[S24] The Dormant Neuron Phenomenon in Deep Reinforcement Learning** — Sokar, Agarwal, Castro, Evci, 2023 (ICML 2023), arXiv:2302.12902. https://arxiv.org/abs/2302.12902 **[CZĘŚĆ]**
- Miara: neuron jest τ-dormant, gdy jego znormalizowana średnia aktywacja ≤ τ; odsetek rośnie w trakcie treningu i z replay ratio. Lekarstwo ReDo (recykling uśpionych neuronów) — lepsze niż resety i weight decay dla DQN (17 gier Atari, 5 przebiegów).

**[S25] Overestimation, Overfitting, and Plasticity in Actor-Critic: the Bitter Lesson of Reinforcement Learning** — Nauman i in., 2024 (ICML 2024), arXiv:2403.00514. https://arxiv.org/abs/2403.00514 **[CZĘŚĆ]**
- > 60 wariantów agentów off-policy, 14 zadań z 2 benchmarków. Wnioski: skuteczność konkretnej regularyzacji **zależy od zadania**; layer norm redukuje przeszacowanie skuteczniej niż techniki projektowane do tego celu (Clipped Double Q); pełne resety parametrów wpływają na wskaźniki przeszacowania i przeuczenia bardziej niż metody celowane; dobrze zregularyzowany zwykły SAC rozwiązuje zadania „dog”.

**[S26] Dissecting Deep RL with High Update Ratios: Combatting Value Divergence** — Hussing, Voelcker i in., 2024 (RLC 2024), arXiv:2403.05996. https://arxiv.org/abs/2403.05996 **[CZĘŚĆ]**
- **Spór z [S23]**: powtarzają eksperyment priming i twierdzą, że problemem nie jest nieodwracalne przeuczenie, lecz **dywergencja funkcji wartości** (zawyżone Q także na danych w rozkładzie; przewidywanie akcji OOD + momentum Adama); „contrary to prior work, we find that it is not impossible to learn” po primingu — trwa to tylko bardzo długo. Lekarstwo: unit-ball normalization cech (OFN) pozwala uczyć się przy wysokim UTD **bez resetów**.

**[S27] Revisiting Plasticity in Visual Reinforcement Learning: Data, Modules and Training Stages** — Ma i in., 2023 (ICLR 2024), arXiv:2310.07418. https://arxiv.org/abs/2310.07418 **[CZĘŚĆ]**
- Trzy tezy: (1) data augmentation jest niezbędna do utrzymania plastyczności; (2) wąskim gardłem jest plastyczność **krytyka**; (3) **„without timely intervention in the early stage, the critic's plasticity loss becomes catastrophic and irrecoverable”**, natomiast gdy plastyczność zostanie odzyskana wcześnie, późniejsze interwencje nie są potrzebne („plasticity loss in the later stages is not a critical concern”) — eksperyment z włączaniem/wyłączaniem DA w wybranych krokach. Metoda Adaptive RR: niski replay ratio na początku, wyższy po odzyskaniu plastyczności krytyka.
- To najbliższy w literaturze RL odpowiednik „okresów krytycznych”; dotyczy wizualnego RL w symulacji (DMC), nie odporności OOD.

**[S28] Plasticity Loss in Deep Reinforcement Learning: A Survey** — Klein i in., 2024 (wersja v3: kwiecień 2026), arXiv:2411.04832. https://arxiv.org/abs/2411.04832 **[CZĘŚĆ]**
- Ujednolicona definicja, > 50 strategii łagodzenia w taksonomii (resety nieukierunkowane i ukierunkowane, regularyzacja wag i rangi cech, normalizacje, aktywacje, architektury…); wnioski: luki w praktykach ewaluacji; „general regularization techniques often outperform domain-specific interventions”; replay ratio to „arguably the most important hyperparameter affecting plasticity loss”. Synonimy: *capacity loss*, *trainability loss*, *generalization gap* (Berariu i in. 2021), *warm-start problem*.
- W przeszukanych fragmentach nie znalazłem żadnego odniesienia do robotów fizycznych (słowo „robot” występuje tylko w bibliografii/URL).

**[S29] A Study of Plasticity Loss in On-Policy Deep Reinforcement Learning** — Juliani, Ash, 2024 (NeurIPS 2024), arXiv:2405.19153. https://arxiv.org/abs/2405.19153 **[CZĘŚĆ]**
- Plastyczność w PPO przy trzech rodzajach przesunięcia rozkładu (gridworld, Montezuma, ProcGen); mierzą wynik na danych widzianych **i niewidzianych** (generalizacja). Final-layer reset zawodzi; pomagają metody „regeneracyjne” (soft shrink+perturb, L2, regenerative regularization/L2-init); ReDo najsłabszy z nich. Łączą zjawisko z *warm-start problem* (Ash & Adams 2020: modele rozgrzane uczą się szybciej, ale gorzej generalizują).

### F. Tani sprzęt: dokumentacja, interfejs akcji, modele serw

**[S30] LeRobot — „HIL-SERL Real Robot Training Workflow Guide”** — dokumentacja Hugging Face (stan 2026-12). https://huggingface.co/docs/lerobot/hilserl **[PEŁNY — cała strona]**
- Wymagania: „A Nvidia GPU”, gamepad/klawiatura lub ramię leader, plik URDF do kinematyki; przykłady dla `so100_follower` / SO-101. Obietnica: „training a policy with RL on a real robot in just a few hours” — **bez żadnych opublikowanych liczb sukcesu ani czasu** dla SO-100/SO-101.
- Projekt systemu: SAC w architekturze actor–learner (gRPC), demonstracje (przykład: 15 epizodów), klasyfikator nagrody na **pretrenowanym ResNet-10** (`helper2424/resnet10`), interwencje człowieka, przycięcie obrazu do ROI i 128×128 (lub 64×64), fps = 10 w przykładach.
- **Akcje w przestrzeni końcówki (delty x, y, z) przez odwrotną kinematykę, nie cele stawów**: „Empirically, learning in joint space for reinforcement learning in manipulation is often a harder problem — some tasks are nearly impossible to learn in joint space but become learnable when the action space is transformed to end-effector coordinates.” Przykładowe granice końcówki: min [0.16, −0.08, 0.03], max [0.24, 0.2, 0.1] m (czyli pudełko ok. 8×28×7 cm), krok 0,02 m/oś.
- Zalecenia: zadania 5–10 s, zaczynać od „push cube”/„pick and lift”; „the learning process is very sensitive to the intervention strategy”; `temperature_init` = 1e-2 (za wysoka → interwencje nieskuteczne); wagi do aktora co 4 s (zalecane 1–2 s); opcjonalnie prędkości stawów (różnice skończone) i prądy silników w obserwacji.
- Ograniczenia: dokumentacja, nie publikacja; jedyny wykres to pojedyncze przebiegi z/bez interwencji; nic o luzie, opóźnieniu ani o treningu bez GPU.

**[S31] On the Role of the Action Space in Robot Manipulation Learning and Sim-to-Real Transfer** — Aljalbout i in., 2023/2024 (miejsce publikacji niezweryfikowane), arXiv:2312.03673. https://arxiv.org/abs/2312.03673 **[ABS + fragmenty; szczegółowych wyników per przestrzeń akcji nie odczytałem]**
- > 250 agentów RL, 13 przestrzeni sterowania, zadania reaching i pushing na Franka Panda, ocena w symulacji i transfer na robota. Teza ogólna: niskopoziomowy regulator w pętli „can fundamentally change the nature of the problem, in some cases even violating some basic assumptions made in RL”; delta-przestrzeń przybliża przestrzeń o rząd pochodnej wyższą (np. delta joint velocity ≈ joint acceleration); wybór przestrzeni akcji silnie wpływa na transfer.
- Ograniczenie: robot z czujnikami momentu i szybkim sterowaniem; nie obejmuje serw hobbystycznych.

**[S32] Extended Friction Models for the Physics Simulation of Servo Actuators (BAM)** — Duclusaud i in. (Rhoban), 2024 (v4: 2025), arXiv:2410.08650. https://arxiv.org/abs/2410.08650 **[ABS + fragmenty]**
- Model Coulomb-Viscous używany w MuJoCo/Isaac Gym nie oddaje serw, „particularly when controlled with low gains, which is common in RL applications”; tarcie zależne od obciążenia (drive/backdrive), efekt Stribecka; identyfikacja z nagrań na stanowisku wahadła; walidacja na 4 serwach i ramionach 2R (Dynamixel MX-106/MX-64); istotna poprawa względem Coulomb-Viscous.
- Ograniczenie: dotyczy wierności symulacji, nie uczenia na robocie; serwa Dynamixel, nie Feetech (dla Feetech STS3215 patrz [S14]).

### G. Koszt obliczeń: CPU, urządzenia wbudowane, uczenie strumieniowe

**[S33] Deep Policy Gradient Methods Without Batch Updates, Target Networks, or Replay Buffers (AVG)** — Vasan i in., 2024 (NeurIPS 2024), arXiv:2411.15370. https://arxiv.org/abs/2411.15370 **[CZĘŚĆ]**
- Metody batchowe „fail catastrophically” przy małych buforach lub uczeniu przyrostowym; AVG (Action Value Gradient + normalizacje i skalowanie) to „the only incremental method that learns effectively”. Pierwsza demonstracja głębokiego RL na prawdziwych robotach wyłącznie z aktualizacjami przyrostowymi: UR-Reacher-2 i Create-Mover, „slightly over two hours of robot experience” na przebieg, 5 przebiegów.
- Ograniczenia: zadania proste (reaching, jazda), efektywność próbkowa niższa niż metod z replay; nie odczytałem, na jakim dokładnie komputerze pokładowym liczono.

**[S34] Streaming Deep Reinforcement Learning Finally Works (Stream-X)** — Elsayed, Vasan, Mahmood, 2024 (v3: wrzesień 2026), arXiv:2410.14606. https://arxiv.org/abs/2410.14606 **[ABS + fragmenty]**
- *Stream barrier*: klasyczne i batchowe metody w trybie strumieniowym wypadają blisko losowych na 58 grach Atari i 50 zadaniach ciągłych; Stream-X (jeden zestaw hiperparametrów) często dorównuje batchowym. Stream-Q uczy się Ponga z pikseli **bezpośrednio na mikrokontrolerze ESP32-S3**; Stream-AC uczy robota śledzenia kursu z propriocepcji i kamery pokładowej.
- Ograniczenie: brak bufora = niższa efektywność próbkowa; autorzy wskazują model środowiska uczony przyrostowo jako pracę przyszłą.

**[S35] RLtools: A Fast, Portable Deep Reinforcement Learning Library for Continuous Control** — Eschmann, Albani, Loianno, 2023 (JMLR 2024), arXiv:2306.03530. https://arxiv.org/abs/2306.03530 **[ABS + fragmenty]**
- Biblioteka C++ header-only; do 76× szybsza niż popularne frameworki; pierwsza demonstracja **treningu głębokiego RL bezpośrednio na mikrokontrolerze** („TinyRL”); działa od klastrów HPC po smartwatche.
- Ograniczenie: przyspieszenia dotyczą małych sieci i ścisłej integracji z symulatorem; nie jest to wynik na fizycznym ramieniu.

### H. RL oparty na modelu na prawdziwym robocie (z danymi wcześniejszymi)

**[S36] MoDem-V2: Visuo-Motor World Models for Real-World Robot Manipulation** — Lancaster i in., 2023 (ICRA 2024), arXiv:2309.14236. https://arxiv.org/abs/2309.14236 **[ABS + fragmenty]**
- Franka Panda (+ dłoń D'Manus 10 DoF), 3× RealSense D435, rzadka nagroda z obrazu; 10 demonstracji → polityka BC → „about two hours worth of online training data or less” do znacznego przekroczenia BC. Składniki bezpieczeństwa: *exploration centering*, *agency handover*, *actor-critic ensembles*.
- Ograniczenie: wymaga demonstracji; godziny, nie minuty.

**[S37] Finetuning Offline World Models in the Real World (FOWM)** — Feng, Hansen i in., 2023 (CoRL 2023), arXiv:2310.16029. https://arxiv.org/abs/2310.16029 **[ABS + fragmenty]**
- TD-MPC pretrenowany offline na danych z prawdziwego xArm, dostrajany online z regularyzacją planowania; „improves the success rate of an offline world model from 22% to 67% in just 20 trials”; dostrojenie do nowych wariantów w ≤ 20 prób. Autorzy: modele świata „still require hours or days of interaction to learn skills” bez danych offline.
- Ograniczenie: nie od zera (dane offline); bez regularyzacji dostrajanie zawodzi przez błędy ekstrapolacji.

### I. Punkty odniesienia i przeglądy

**[S38] An Open-Loop Baseline for Reinforcement Learning Locomotion Tasks** — Raffin, Sigaud, Kober, Albu-Schäffer, Silvério, Stulp, 2023 (RLJ 2024), arXiv:2310.05808. https://arxiv.org/abs/2310.05808 **[ABS + fragmenty]**
- Oscylatory w pętli otwartej z dziesiątkami parametrów (wobec tysięcy w DRL) dają „respectable performance” w 5 środowiskach lokomocyjnych; DRL jest **bardziej podatny na szum i awarie czujników**; transfer sim-to-real na elastycznego czworonoga udaje się oscylatorom „where RL fails without randomization or reward engineering”.
- Znaczenie: wynik negatywny dla DRL jako domyślnego wyboru; pokrewny naszemu (b) — prosta struktura sterowania bywa nie do pobicia.

**[S39] Deep Reinforcement Learning for Robotics: A Survey of Real-World Successes** — Tang i in., 2024 (AAAI 2025 / Annual Review), arXiv:2408.03539. https://arxiv.org/abs/2408.03539 **[ABS + fragmenty]**
- Wnioski: potrzeba „stable and sample-efficient real-world RL paradigms”; dla czworonogów najlepsze wyniki dostrajania i uczenia od zera na robocie osiągnięto off-policy RL, ale „the tested conditions remain limited compared to mature zero-shot solutions”; większość prac zweryfikowana „in limited lab settings”.

### J. Starsze prace definiujące pojęcia i punkty odniesienia (tylko abstrakty)

**[S40] Learning to Control a Low-Cost Manipulator using Data-Efficient Reinforcement Learning** — Deisenroth, Rasmussen, Fox, RSS 2011. https://www.roboticsproceedings.org/rss07/p08.html **[ABS — strona proceedings]**
- PILCO (model GP + analityczne planowanie długoterminowe) na tanim, niedokładnym manipulatorze **bez sprzężenia pozy**, obserwowanym kamerą głębi typu Kinect: polityka w pętli zamkniętej do układania klocków „in only a handful of trials — from scratch”; uwzględnia ograniczenia w przestrzeni stanów. Dokładnej liczby prób i ceny robota nie ma w abstrakcie (**z pamięci, niezweryfikowane**: ramię Lynxmotion za ok. 370 USD).
- Znaczenie: jedyny znany mi klasyczny wynik „od zera, garść prób” właśnie na tanim ramieniu z serwami hobbystycznymi; metoda nie skaluje się do obrazów i dłuższych horyzontów (GP).

**[S41] Demonstrating A Walk in the Park: Learning to Walk in 20 Minutes With Model-Free Reinforcement Learning** — Kostrikov, Smith, Levine, RSS 2023, DOI 10.15607/RSS.2023.XIX.056. https://www.roboticsproceedings.org/rss19/p056.html **[ABS]**
- Wersja recenzowana [S01]; abstrakt akcentuje „careful MDP formulation” (zamiast „carefully tuned robot controller”) jako warunek 20 minut. Pełnego tekstu PDF nie czytałem.

**[S42] Soft Actor-Critic Algorithms and Applications** — Haarnoja i in., 2018, arXiv:1812.05905. https://arxiv.org/abs/1812.05905 **[ABS]**
- SAC z automatycznym strojeniem temperatury; zastosowania na prawdziwym czworonogu i zręcznej dłoni; „very stable … across different random seeds”. Liczby godzin (**z pamięci, niezweryfikowane**: Minitaur ok. 2 h; obracanie zaworu dłonią z obrazu ok. 20 h) nie występują w abstrakcie.

**[S43] Dexterous Manipulation with Deep Reinforcement Learning: Efficient, General, and Low-Cost** — Zhu i in., 2018 (ICRA 2019), arXiv:1810.06045. https://arxiv.org/abs/1810.06045 **[ABS]**
- Model-free RL bezpośrednio na dwóch tanich platformach (dłonie wielopalczaste), bez symulacji: „about 4–7 hours for most tasks”, z kilkoma demonstracjami 2–3 h.

**[S44] Benchmarking Reinforcement Learning Algorithms on Real-World Robots** — Mahmood i in., 2018 (CoRL 2018), arXiv:1809.07731. https://arxiv.org/abs/1809.07731 **[ABS]**
- 4 algorytmy z gotowych implementacji na kilku komercyjnych robotach: „state-of-the-art learning algorithms are highly sensitive to their hyper-parameters and their relative ordering does not transfer across tasks”; najlepsza konfiguracja z jednego zadania bywa rozsądnym domyślnym wyborem na innych. Warunek: „careful setup of the task interface and computations”.

**[S45] Real-Time Reinforcement Learning for Vision-Based Robotics Utilizing Local and Remote Computers (ReLoD)** — Wang, Vasan, Mahmood, 2022 (ICRA 2023), arXiv:2210.02317. https://arxiv.org/abs/2210.02317 **[ABS]**
- Układ: słaby komputer lokalny przy robocie + mocna stacja zdalna. „SAC's performance degrades heavily on a resource-limited local computer”; przeniesienie *wszystkich* obliczeń na zdalną stację **nie** kompensuje straty; pomaga dopiero staranny podział obliczeń; PPO jest na to niewrażliwy.

**[S46] RL-100: Performant Robotic Manipulation with Real-World Reinforcement Learning** — Lei i in., 2025, arXiv:2510.14830. https://arxiv.org/abs/2510.14830 **[ABS + liczby z [S08]]**
- Diffusion policy + jednolity cel PPO (offline → online) + destylacja do jednego kroku; 8 zadań, 1000/1000 sukcesów, ~90% zero-shot przy zmianach otoczenia i dynamiki. Koszt wg [S08]: 8–31,5 h robota na zadanie, setki epizodów, 31–200 demonstracji; chmury punktów po kalibracji. Nie od zera.

**[S47] A survey on policy search algorithms for learning robot controllers in a handful of trials** — Chatzilygeroudis i in., 2018 (IEEE T-RO 2019), arXiv:1807.02303. https://arxiv.org/abs/1807.02303 **[ABS]**
- Pojęcie **micro-data reinforcement learning** (kilkanaście prób, kilka minut). Dwie strategie: (1) wiedza wstępna o strukturze polityki / parametrach / dynamice; (2) modele zastępcze nagrody (Bayesian optimization) lub dynamiki (model-based policy search).

### K. Okresy krytyczne, spory o primacy bias, energia, tani robot z luzem (abstrakty i snippety)

**[S48] On the Importance of Critical Period in Multi-stage Reinforcement Learning** — Park i in., 2022, arXiv:2208.04832. https://arxiv.org/abs/2208.04832 **[ABS]**
- Jedyna znaleziona praca używająca wprost pojęcia *critical period* dla agentów RL: wieloetapowe prowadzenie (shaping reward) „near the critical period”; ocena wydajności, efektywności i stabilności agenta. Abstrakt bez liczb; brak robota fizycznego i brak testu „rusztowanie zdjęte później → trwała strata”.

**[S49] On the Occurence of Critical Learning Periods in Neural Networks** — 2025, arXiv:2510.09687. https://arxiv.org/abs/2510.09687 **[ABS]**
- Replikacja i rozszerzenie eksperymentu Achille i in. („Critical Learning Periods in Deep Networks”, arXiv:1711.08856 — **[SNIPPET]**: przejściowy deficyt danych we wczesnej, szybkiej fazie uczenia trwale obniża wynik; później sieć jest „largely unaffected”). Teza polemiczna: okresów krytycznych i straty przy *warm-starting* „can be avoided through simple adjustments to learning hyperparameters” — **cykliczny harmonogram learning rate**; warm-starting to forma „deficit pretraining”.
- Znaczenie: spór o nieodwracalność — analogiczny do sporu [S23] vs [S26] w RL. Uczenie nadzorowane, nie RL.

**[S50] MAD-TD: Model-Augmented Data stabilizes High Update Ratio RL** — Voelcker, Hussing i in., 2024 (ICLR 2025), arXiv:2410.08896. https://arxiv.org/abs/2410.08896 **[ABS + SNIPPET]**
- Resety „infeasible in many real-world applications” i wymagają strojenia interwału; zamiast nich niewielka domieszka danych z wyuczonego modelu świata stabilizuje wysokie UTD (problem: funkcja wartości nie generalizuje na nieobserwowane akcje on-policy). Wg snippetu wyszukiwarki autorzy piszą: „we do not find strong evidence for the primacy bias or loss of plasticity during our experiments on the DMC suite” (zdania nie zweryfikowałem w pełnym tekście).

**[S51] Robo-PlaNet: Learning to Poke in a Day** — 2019, arXiv:1911.03594. https://arxiv.org/abs/1911.03594 **[ABS]**
- Asynchroniczny PlaNet (model-based z pikseli) na **tanim robocie**; motywacja: stany obserwowane odbiegają od fizycznych „in low-cost robots in the form of backlash or noisy joint readings”; nauka „poke” w ok. dobę. Jedno z nielicznych trafień na zapytanie `backlash AND "reinforcement learning"` w cs.RO (5 wyników, pozostałe to sim-to-real 2025–2026).

**[S52] Greener Deep Reinforcement Learning: Analysis of Energy and Carbon Efficiency Across Atari Benchmarks** — 2025, arXiv:2509.05273. https://arxiv.org/abs/2509.05273 **[ABS]**
- Pomiar mocy w czasie rzeczywistym dla 7 algorytmów (Stable Baselines), 1 M kroków × 10 gier Atari; różnice do 24% energii (ARS vs DQN) i ~68% kosztu/CO2 (QR-DQN vs RecurrentPPO). Autorzy: zużycie energii i koszt pieniężny DRL „remain largely unexplored”. Symulacja, nie robot.

**[S53] Deployable Reinforcement Learning with Variable Control Rate** — 2024, arXiv:2401.09286. https://arxiv.org/abs/2401.09286 **[ABS]**
- Polityka wybiera akcję *i* długość kroku czasowego; motywacja: stała, najwyższa częstotliwość sterowania kosztuje obliczenia i energię i utrudnia wdrożenie na sprzęcie pokładowym. (Pokrewna: „Variable Time Step Reinforcement Learning for Robotic Applications”, arXiv:2407.00290 — tylko tytuł.)

### L. Rusztowania, opóźnienia, generalizacja a niestacjonarność (tylko abstrakty)

**[S54] Sample-Efficient and Safe Deep Reinforcement Learning via Reset Deep Ensemble Agents** — Kim i in., 2023 (NeurIPS 2023), arXiv:2310.20287. https://arxiv.org/abs/2310.20287 **[ABS]**
- Reset (lekarstwo na primacy bias) „can result in performance collapses after executing the reset, which can be detrimental from the perspective of safe RL and regret minimization”; propozycja: zespół agentów resetowanych naprzemiennie. Ważne dla robota: zwykły reset = okres złych akcji na sprzęcie.

**[S55] Transient Non-Stationarity and Generalisation in Deep Reinforcement Learning (ITER)** — Igl, Farquhar, Luketina, Boehmer, Whiteson, 2020 (ICLR 2021), arXiv:2006.05826. https://arxiv.org/abs/2006.05826 **[ABS]**
- „Neural networks exhibit a memory effect where these transient non-stationarities can permanently impact the latent representation and adversely affect generalisation performance”; lekarstwo: Iterated Relearning — wielokrotna destylacja bieżącej polityki do świeżo zainicjalizowanej sieci. **Najbliższy znaleziony dowód łączący wczesną fazę treningu RL z gorszą generalizacją** (benchmarki generalizacji w grach — z pamięci: ProcGen; nie fizyka robota).

**[S56] On Warm-Starting Neural Network Training** — Ash, Adams, 2019 (NeurIPS 2020), arXiv:1910.08475. https://arxiv.org/abs/1910.08475 **[ABS]**
- Źródło pojęć *warm-start problem* i *shrink and perturb*: inicjalizacja rozwiązaniem z wcześniejszych (mniejszych) danych skraca trening, ale „in practice this warm-starting seems to yield poorer generalization” (dalsza część abstraktu ucięta w moim odczycie; technika shrink-and-perturb — z pamięci i z cytowań w [S10], [S29]).

**[S57] Jump-Start Reinforcement Learning (JSRL)** — Uchendu i in., 2022 (ICML 2023), arXiv:2204.02372. https://arxiv.org/abs/2204.02372 **[ABS]**
- Dwie polityki: *guide-policy* (z danych offline, demonstracji lub gotowego regulatora) i *exploration-policy*; guide tworzy **curriculum stanów początkowych** i jest stopniowo wycofywany. Autorzy: naiwna inicjalizacja RL gotową polityką „often works poorly, especially for value-based methods”. Wzorzec „rusztowanie wycofywane w czasie”; brak pomiaru odporności OOD.

**[S58] Residual Reinforcement Learning for Robot Control** — Johannink i in., 2018 (ICRA 2019), arXiv:1812.03201. https://arxiv.org/abs/1812.03201 **[ABS]**
- Dekompozycja: klasyczny regulator ze sprzężeniem + uczona *reszta* (residual) dla kontaktów i tarcia; trening na prawdziwym robocie. Stałe rusztowanie (regulator nigdy nie jest wyłączany). W ablacji [S06] „Residual RL” daje 0/0/97% na trzech zadaniach.

**[S59] Reinforcement Learning with Random Delays** — Bouteiller, Ramstedt i in., 2020 (ICLR 2021), arXiv:2010.02966. https://arxiv.org/abs/2010.02966 **[ABS]**
- Opóźnienia akcji i obserwacji; Delay-Correcting Actor-Critic (DCAC) na bazie SAC z częściowym przepróbkowaniem fragmentów trajektorii; wyniki tylko na MuJoCo z dodanymi opóźnieniami (brak robota).

**[S60] Challenges of Real-World Reinforcement Learning** — Dulac-Arnold, Mankowitz, Hester, 2019, arXiv:1904.12901. https://arxiv.org/abs/1904.12901 **[ABS]**
- Dziewięć wyzwań produkcyjnego RL z metrykami (lista — z pamięci, nie z abstraktu: m.in. uczenie z ograniczonych próbek, opóźnienia systemowe, ograniczenia bezpieczeństwa, częściowa obserwowalność, inferencja w czasie rzeczywistym).

**[S61] FastTD3: Simple, Fast, and Capable Reinforcement Learning for Humanoid Control** — Seo i in., 2025, arXiv:2505.22642. https://arxiv.org/abs/2505.22642 **[ABS]**
- Off-policy TD3 + równoległa symulacja + duże batche + distributional critic: zadania HumanoidBench „in under 3 hours on a single A100 GPU”. Oś optymalizacji = czas ścienny w symulacji, nie próbki z robota (ten sam nurt co [S12]).

## Słowa kluczowe i nazwy zjawisk

**Efektywność próbkowa i jej dźwignie**
- *update-to-data ratio (UTD)* = *replay ratio (RR)* = *gradient steps per environment step*; w DreamerV3 nazywane też *train ratio* (z pamięci). Wysokie: REDQ, DroQ, RLPD, SR-SAC, BRO; niskie z normalizacją: CrossQ, SimbaV2, TD-MPC2.
- *micro-data reinforcement learning*, *learning in a handful of trials*, *data-efficient RL*, *model-based policy search* (PILCO, Black-DROPS) — nazwy ze społeczności robotyki probabilistycznej.
- *on-robot learning*, *real-world RL*, *learning directly in the real world*, *real-time RL*, *on-device learning*, *TinyRL*, *streaming RL* / *incremental RL* / *stream barrier*.
- *RL with prior data*, *symmetric sampling*, *offline-to-online RL*, *batch-online RL*, *demonstration-augmented RL*, *human-in-the-loop RL (HIL-RL)*, *interactive imitation learning* (HG-DAgger), *intervention rate*, *reward classifier* / *success detector*.
- *sim-to-real*, *zero-shot transfer*, *domain randomization*, *digital twin*, *wall-time-optimized off-policy RL* (FastTD3, FastSAC, Squint).

**Patologie i lekarstwa**
- *primacy bias*, *heavy priming*, *early overfitting*; konkurencyjne wyjaśnienie: *value divergence* / *value overestimation* / *Q-value explosion*, *OOD action prediction*.
- *plasticity loss* = *loss of plasticity* = *capacity loss* = *trainability loss*; pokrewne: *implicit under-parameterization*, *feature rank collapse*, *dormant neurons* / *dead units* / *dormant ratio*, *parameter norm growth*; w uczeniu nadzorowanym: *warm-start problem*, *generalization gap* (Berariu), *critical learning periods*, *deficit pretraining*; w RL: *transient non-stationarity*, *memory effect*.
- Lekarstwa: *periodic resets* (pełne / ostatnich warstw), *reset deep ensemble*, *shrink and perturb*, *soft shrink-and-perturb*, *regenerative regularization* / *L2-init*, *ReDo*, *plasticity injection*, *layer normalization*, *batch normalization (CrossQ)*, *weight normalization*, *hyperspherical normalization*, *unit-ball / output feature normalization (OFN)*, *spectral normalization*, *data augmentation*, *Adaptive RR*, *Iterated Relearning (ITER)* / *policy distillation into fresh network*, *cyclic learning rate*, *model-augmented data (MAD-TD)*.

**Rusztowania i struktura sterowania**
- *residual RL* / *residual policy learning*, *control prior*, *guide policy* (JSRL), *jump-start*, *curriculum of start states*, *exploration centering*, *agency handover* (MoDem-V2), *sliding window intervention*, *intervention termination* (AutoSERL), *adaptive policy regularization* / *action space regularization* (APRL), *action limits*, *nominal pose offsets*, *open-loop oscillators*, *central pattern generators (CPG)*, *joint target prediction*.
- Interfejs akcji: *PD position targets*, *joint position target delta*, *delta end-effector pose*, *relative observation/action frame*, *impedance control*, *reference limiting*, *action chunking*, *action smoothing* / *low-pass filter* / *action interpolation*, *control frequency*, *variable control rate*.

**Tani sprzęt**
- *low-cost manipulator*, *hobby servo*, *position-controlled servo*, *serial-bus servo (Feetech STS3215, Dynamixel)*, *backlash*, *hysteresis*, *Stribeck friction*, *load-dependent friction*, *actuator model* / *actuator network*, *sensorless force estimation*, *action/observation delay*, *delay-aware RL*, *reset-free RL* / *autonomous RL*, *forward-backward controller*, *embodied cost*, *joint travel*.

## Wyniki negatywne i spory

1. **RL naprawdę od zera nie rozwiązuje precyzyjnej manipulacji w budżecie HIL-SERL**: „no demo no itv” = 0% na trzech zadaniach; same demonstracje 49% średnio — [S06](https://arxiv.org/abs/2410.21845).
2. **Załamanie przy szerokim rozkładzie stanu początkowego**: RLPD 84% → 0%, HIL-SERL 94% → 2% (symulacja); najlepsze wyniki real-world RL pochodzą z randomizacji rzędu centymetrów, a w SERL randomizowana jest poza ramienia przy nieruchomym obiekcie — [S08](https://arxiv.org/abs/2610.05882).
3. **„Czas treningu” jest nieporównywalny między pracami**; sesja trwa ok. 3× dłużej niż nagrana trajektoria; „8 minut” i „20 minut” nie obejmują w pełni resetów — [S08](https://arxiv.org/abs/2610.05882), [S03](https://arxiv.org/abs/2503.08375).
4. **„20 minut” oznaczało chód < 0,1 m/s**; metoda nasycała się i nie pokazywała transferu między terenami — [S04](https://arxiv.org/abs/2310.17634).
5. **SERL z 20 demonstracjami zawodzi** w budżecie 8–45 min na 5 z 6 zadań (0–6/50), gdzie metoda z jedną demonstracją ma 50/50 — [S07](https://arxiv.org/abs/2607.01651).
6. **Zbyt długie prowadzenie szkodzi**: bez wyłączenia interwencji wynik spada po szczycie; sam mechanizm prowadzenia bez mechanizmu odzysku jest gorszy od braku prowadzenia — [S07](https://arxiv.org/abs/2607.01651).
7. **Pętla otwarta kontra DRL**: oscylatory z dziesiątkami parametrów są odporniejsze na szum i awarie czujników i przenoszą się sim-to-real tam, gdzie RL bez randomizacji zawodzi — [S38](https://arxiv.org/abs/2310.05808).
8. **Rankingi nie przenoszą się**: algorytmy są bardzo wrażliwe na hiperparametry, a ich kolejność nie przenosi się między zadaniami na robotach; skuteczność regularyzacji zależy od zadania — [S44](https://arxiv.org/abs/1809.07731), [S25](https://arxiv.org/abs/2403.00514).
9. **Spór o primacy bias**: nieodwracalne przeuczenie wczesnych danych ([S23](https://arxiv.org/abs/2205.07802)) kontra dywergencja wartości usuwalna normalizacją, bez resetów ([S26](https://arxiv.org/abs/2403.05996)); MAD-TD wg snippetu nie znajduje mocnych dowodów primacy bias na DMC ([S50](https://arxiv.org/abs/2410.08896)); SimbaV2: reset lekko szkodzi ([S21](https://arxiv.org/abs/2502.15280)).
10. **Spór o okresy krytyczne**: trwała strata po wczesnym deficycie (Achille i in.) kontra „można jej uniknąć cyklicznym learning rate” — [S49](https://arxiv.org/abs/2510.09687). W wizualnym RL wczesna utrata plastyczności krytyka opisana jako „irrecoverable” — [S27](https://arxiv.org/abs/2310.07418).
11. **Resety są niebezpieczne na sprzęcie** (załamanie wyników po resecie) — [S54](https://arxiv.org/abs/2310.20287).
12. **Filtrowanie akcji**: pogarsza uczenie wg [S01](https://arxiv.org/abs/2208.07860), a jest stosowane w [S02](https://arxiv.org/abs/2206.14176) i [S04](https://arxiv.org/abs/2310.17634) — sprzeczność nierozstrzygnięta.
13. **Bazowe algorytmy na robocie**: SAC uczy A1 tylko przewracania się (DayDreamer); Rainbow utyka w lokalnym optimum; DrM 32% vs 83%; DrQ-v2 8/80 po transferze na SO-101; BC 38/80 — [S02](https://arxiv.org/abs/2206.14176), [S10](https://arxiv.org/abs/2410.14972), [S12](https://arxiv.org/abs/2602.21203).
14. **Ograniczenia obliczeń**: SAC degraduje się na słabym komputerze lokalnym i nie ratuje go zdalna stacja; metody batchowe załamują się przy małych buforach; BRO — problem z inferencją w czasie rzeczywistym przy dużym modelu — [S45](https://arxiv.org/abs/2210.02317), [S33](https://arxiv.org/abs/2411.15370), [S19](https://arxiv.org/abs/2405.16158).
15. **Kruchość ewaluacji**: ta sama polityka 13/20 → 0/8 po niezwiązanej zmianie w laboratorium (cytowane w [S08](https://arxiv.org/abs/2610.05882)); walidacyjna strata rośnie, gdy realny sukces rośnie ([S13](https://arxiv.org/abs/2611.19979)).
16. **Nie znaleziono**: formalnych nieudanych replikacji SERL / HIL-SERL / DayDreamer / A Walk in the Park ani recenzji je podważających (OpenReview nieczytany).

## Luki i kandydaci na tezy

Zapytania wykonane 2026-12-04. Zapytania do API arXiv (export.arxiv.org) podaję dosłownie z liczbą trafień; „0” przy trzech ostatnich zapytaniach z listy L1 może wynikać z dławienia ruchu przez API i jest słabszym dowodem. Żadnego z poniższych testów nie uruchamiałem.

**L1. Brak RL od zera uczonego bezpośrednio na ramieniu klasy SO-100/SO-101/Koch.**
- Uzasadnienie: 34 prace z „SO-101” to (wg tytułów) niemal wyłącznie imitacja/VLA; RL występuje jako HIL-RL z demonstracjami i pretrenowanym enkoderem ([S11]), sim-to-real ([S12]) lub praktyka bez uczenia ([S13]); dokumentacja LeRobot nie podaje liczb ([S30]).
- Zapytania: `all:"SO-101"` → 34; `all:"SO-100" AND all:reinforcement` → 0; `all:"SO-ARM100" OR all:"SO100" OR all:"SO101"` → 13; `all:"low-cost" AND all:"real-world reinforcement learning"` → 0; `all:"Koch" AND all:"reinforcement learning" AND all:"low-cost" AND cat:cs.RO` → 0; `all:"LeRobot" AND all:"reinforcement learning" AND all:"from scratch"` → 0; `all:"servo" AND all:"reinforcement learning" AND all:"from scratch" AND all:"real" AND cat:cs.RO` → 0; WebSearch: „real-world reinforcement learning from scratch SO-100 OR SO-101 OR Koch arm HIL-SERL LeRobot training time” (brak wyników dla tych ramion).
- Teza-kandydat: „Na ramieniu z serwami pozycyjnymi zadanie *reach* ze stanu da się nauczyć od zera algorytmem z UTD=1 (CrossQ) na samym CPU w czasie poniżej N minut danych.” Tani test (symulacja ze zidentyfikowanym modelem serwa): 5+ ziaren, próg sukcesu ustalony z góry; teza upada, jeśli mediana czasu przekracza N lub < 80% ziaren osiąga próg.

**L2. Nikt nie zmierzył, jak UTD / utrata plastyczności wpływają na odporność poza zakresem fizyki treningu.**
- Uzasadnienie: patologie mierzy się zwrotem w rozkładzie treningowym (DMC, Atari); generalizację — w grach ([S55], [S29]); prace sim-to-real optymalizują czas ścienny ([S12], [S61]) bez analizy UTD ↔ odporność.
- Zapytania: `all:"update-to-data" AND all:"domain randomization"` → 0; `all:"loss of plasticity" AND all:"domain randomization"` → 0; `all:"plasticity loss" AND all:"real robot"` → 0; `all:"primacy bias" AND cat:cs.RO` → 0; WebSearch: „"plasticity loss" OR "primacy bias" high update-to-data ratio robustness out-of-distribution dynamics "domain randomization" reinforcement learning” (wyszukiwarka: nic o randomizacji domeny ani dynamice OOD).
- Teza-kandydat: „Przy wyrównanym wyniku w zakresie treningu agent z UTD=20 traci poza zakresem (długie opóźnienie × niskie tarcie lepkie) więcej niż agent z UTD=1 i normalizacją.” Tani test: ramię 2-członowe, 3 poziomy UTD × ≥5 ziaren, siatka opóźnienie × tarcie poza zakresem; teza upada, jeśli różnica luk OOD mieści się w przedziale ufności szumu między ziarnami.

**L3. Moment włączenia rusztowania sterowania jako „okres krytyczny” — bez pomiaru odporności i bez kontroli wyjaśnienia optymalizacyjnego.**
- Uzasadnienie: istnieją obserwacje pokrewne (spadek przy stałym prowadzeniu [S07]; luzowanie ograniczeń [S04]; krytyczna wczesna faza plastyczności [S27]; efekt pamięci [S55]; guide-policy [S57]), ale żadna nie porównuje „rusztowanie wcześnie vs późno” pod kątem OOD, a spór [S23]/[S26]/[S49] pokazuje, że „nieodwracalność” bywa artefaktem skali Q lub learning rate.
- Zapytania: `all:"critical learning period" AND all:"reinforcement learning"` → 0; WebSearch: „"critical learning periods" reinforcement learning early training deficit irreversible policy scaffold removed later” (znaleziono tylko [S48], [S49], Achille, Kleinman; nic o zdejmowaniu rusztowania).
- Teza-kandydat A: „PD włączony tylko w pierwszych 20% treningu daje tę samą stratę OOD co PD przez cały trening; PD tylko w ostatnich 20% — nie daje.” Test: 4 harmonogramy × ≥8 ziaren; upada, jeśli wariant „tylko wcześnie” nie różni się od braku PD.
- Teza-kandydat B (kontrola mechanizmu): „Strata po wczesnym PD znika po resecie learning rate lub normalizacji cech krytyka w chwili wyłączenia PD.” Jeśli znika — mechanizm optymalizacyjny ([S26], [S49]); jeśli nie — efekt reprezentacyjny ([S55]).
- Teza-kandydat C: „Wyłączanie PD wg kryterium kompetencji (wzór: *intervention termination*) odzyskuje ≥ 50% straty OOD bez utraty przyspieszenia startu.” Upada, jeśli odzysk < 50% przy z góry ustalonej liczbie ziaren.

**L4. Patologie wysokiego replay ratio nie są mierzone na robotach fizycznych.**
- Uzasadnienie: na sprzęcie są tylko użycia lekarstw (resety w [S04], perturbacja dormant-ratio w [S10]), bez pomiaru dormant ratio / rangi cech / skali Q w trakcie treningu na robocie; reset na robocie jest ryzykowny ([S54]).
- Zapytania: jak w L2 (`"primacy bias" AND cat:cs.RO` → 0; `"plasticity loss" AND "real robot"` → 0).
- Teza-kandydat: „Dormant ratio i skala Q krytyka po 10% treningu przewidują końcową stratę OOD lepiej niż sam zwrot po 10% treningu” (nawiązanie do wyniku projektu (c)). Test: korelacja rang na istniejącej siatce konfiguracji; upada przy |ρ| < 0,3. (Nie sprawdzałem osobnym zapytaniem literatury o przewidywaniu wyniku z wczesnych krzywych uczenia.)

**L5. Brak rozliczenia energii (kWh) dla treningu RL na prawdziwym robocie.**
- Uzasadnienie: energia mierzona tylko dla Atari ([S52]); w robotyce energia to składnik nagrody lub argument jakościowy ([S18], [S53]); jedyna „księga kosztów” na SO-101 nie obejmuje energii ani uczenia ([S13]).
- Zapytania: `all:"energy consumption" AND all:"reinforcement learning" AND all:"training" AND all:"real robot"` → 3 (zmienny krok czasowy ×2, regularyzacja energii chodu — żadna o koszcie treningu); WebSearch: „real-world robot reinforcement learning training energy consumption kWh CPU-only no GPU on-robot learning cost accounting” (wyszukiwarka: brak pomiaru kWh dla RL na robocie przy samym CPU).
- Teza-kandydat: „Dla tego samego wyniku końcowego UTD=1 z normalizacją na CPU zużywa ≥ 5× mniej energii niż UTD=20 na GPU.” Test: licznik energii procesora/GPU lub watomierz przy przebiegach w symulacji; upada, jeśli stosunek < 2.

**L6. Interfejs serwa pozycyjnego: luz, opóźnienie, filtr akcji, przestrzeń stawów vs końcówki — brak kontrolowanych porównań.**
- Uzasadnienie: twierdzenie LeRobot o przewadze przestrzeni końcówki jest anegdotyczne ([S30]); sprzeczność w sprawie filtra ([S01] vs [S02], [S04]); modele serw istnieją ([S14], [S32]), ale nie użyto ich do badania uczenia; opóźnienia badane tylko w MuJoCo ([S59]).
- Zapytania: `all:backlash AND all:"reinforcement learning" AND cat:cs.RO` → 5 (cztery sim-to-real 2025–2026 i [S51] z 2019).
- Teza-kandydat A: „Filtr dolnoprzepustowy na celach pozycyjnych pogarsza uczenie tylko wtedy, gdy ostatnie k akcji nie są w obserwacji.” Test 2×2 (filtr × historia akcji) w symulacji z modelem serwa; upada, jeśli filtr szkodzi tak samo przy historii w obserwacji.
- Teza-kandydat B: „Przy opóźnieniu ≥ d kroków przewaga przestrzeni końcówki nad przestrzenią stawów znika.” Test: przemiatanie opóźnienia; upada, jeśli stosunek szybkości uczenia nie zależy od d.

**L7. Uczenie od zera przy szerokim rozkładzie stanu początkowego.**
- Uzasadnienie: [S08] pokazuje załamanie RLPD i HIL-SERL przy szerokim rozkładzie w symulacji; prace „od zera” ([S01], [S03], [S10]) nie raportują szerokości rozkładu startowego jako zmiennej.
- Zapytania: brak osobnego zapytania — wniosek z tabel [S08].
- Teza-kandydat: „Spadek sukcesu przy poszerzeniu rozkładu startowego jest większy dla UTD=20 niż dla UTD=1.” Test: reach/push w symulacji, 2 szerokości × 2 UTD; upada, jeśli interakcja nieistotna.

**L8. Brak trywialnej linii bazowej „wyślij cel” w pracach model-based na ramionach z serwami pozycyjnymi.**
- Uzasadnienie: wynik projektu (b) nie ma odpowiednika; [S40] i [S51] nie porównują z nastawieniem celu; [S38] pokazuje, że proste struktury bywają nie do pobicia w lokomocji.
- Zapytania: brak osobnego zapytania — wniosek z listy [S15] i przejrzanych prac.
- Teza-kandydat: „Polityka uczona pokonuje »wyślij cel + zidentyfikowane sprzężenie wyprzedzające« dopiero powyżej progu opóźnienia lub luzu.” Test: przemiatanie opóźnienia i luzu w symulacji ze zidentyfikowanym serwem; upada, jeśli polityka wygrywa już przy parametrach nominalnych albo nie wygrywa w całym zakresie.

