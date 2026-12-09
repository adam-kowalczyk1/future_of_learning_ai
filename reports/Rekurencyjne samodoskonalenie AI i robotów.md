# Samodoskonalące się maszyny zwalniają po kilku rundach

Rekurencyjne samodoskonalenie (RSI: system sam wytwarza sobie dane, zadania albo poprawki własnego kodu, uczy się z nich i powtarza to w kolejnych rundach) działa, ale w zmierzonych przypadkach krótko. W modelach językowych większość zysku przychodzi w 1. i 2. rundzie. Bez zewnętrznego sprawdzianu pętla staje po 2–4 rundach albo się cofa. SPIN zyskał kolejno **+2,66, +1,32, +0,85 i +0,19 punktu**. R-Zero zaczął tracić po 1.–3. rundzie, bo trafność jego własnych etykiet spadała z **79% do 63%**. Długie, rosnące serie zdarzają się tylko tam, gdzie wynik ocenia coś twardego i taniego: reguły gry (AlphaZero), ukryte testy kodu albo automatyczna funkcja oceny (AlphaEvolve). Darwin Gödel Machine, oceniany ukrytymi testami, podniósł odsetek naprawionych zgłoszeń z **20% do 50%** w 80 rundach, za ok. 22 000 USD za bieg. Na prawdziwych robotach pokazano **najwyżej 5 osobnych rund** (Q-Planning, 2026: 40% → 90% przy 20 epizodach na rundę). Po każdym epizodzie człowiek oceniał tam wynik i ustawiał scenę od nowa. Zwykle pokazywano 1–2 rundy. O wszystkim decyduje kotwica (zewnętrzne źródło prawdy o wyniku). Pętla, która zastępuje prawdziwe dane własnymi, się zapada. Pętla, która ocenia samą siebie, ma sędziego tracącego trafność z rundy na rundę. Pętla, która może dotknąć miary, przesuwa ją zamiast wykonać zadanie. AI przyspiesza dziś badania nad AI o zmierzone procenty: fragment kodu do mnożenia macierzy przyspieszony o 23% skrócił trening Gemini o 1%. „Eksplozja inteligencji” pozostaje prognozą zależną od wielkości, których nikt dokładnie nie zmierzył. Dla ramienia SO-101 wynika z tego plan [PROPOZYCJA]: trzy rundy pchania klocka, najpierw w symulacji. Kotwicą jest położenie klocka, a pętla ma bramkę jakości i cztery warianty. Warianty rozdzielają cztery efekty: zysk z samej pętli, wartość uczenia się na porażkach, koszt omylnego sędziego i efekt „po prostu więcej danych”.

*Jak czytać oznaczenia.* Raport (stan: 9 grudnia 2026) łączy trzy notatki z folderu `research_notes/Rekurencyjne samodoskonalenie AI i robotów/`: o modelach językowych i agentach, o robotach oraz o granicach i teorii. Dokłada do nich dwie wcześniejsze notatki o sędziach w uczeniu robota. Niczego nie uruchamiano; to przegląd literatury. Przy liczbach zostają etykiety z notatek:

| Etykieta | Znaczenie |
|---|---|
| [PEŁNY] | czytany pełny tekst i właściwa tabela |
| [PEŁNY częściowo] | czytana część tekstu |
| [ABS] | tylko streszczenie |
| [SNIPPET] | fragment z wyszukiwarki, niesprawdzony u źródła |
| [DOK] | dokument polityki firmy |
| [ROSZCZENIE FIRMY] | deklaracja firmy bez publicznej metody |
| [NOTATKA] | liczba z wcześniejszej notatki projektu |
| [WNIOSEK] | rozumowanie, nie wynik |
| [SZACUNEK] | rachunek przybliżony |
| [PROPOZYCJA] | plan, nie wynik |
| NIE ZNALAZŁEM | szukano i nie znaleziono |

Rodzaj twierdzenia oznaczam osobno: **POMIAR** (zmierzone w opisanym układzie), **TEORIA** (dowód w uproszczonym modelu), **PROGNOZA** (ekstrapolacja albo model ekonomiczny) i **OPINIA** (stanowisko autorów).

W tej sesji były zablokowane metr.org, epoch.ai, forethought.org, technologyreview.com, cdn.openai.com, deepmind.google, finch.agibot.com i itcanthink.substack.com. Liczby METR z 2026 r., wyliczenia Forethought oraz brzmienie ram bezpieczeństwa OpenAI i DeepMind są więc z drugiej ręki. Z x.com i news.ycombinator.com nie korzystano.

Wiele wartości „po każdej rundzie” prace pokazują tylko na wykresach. Notatki ich nie przepisywały, więc nie ma ich też tutaj. Sprzeczności znalezione w samych źródłach oznaczam słowem ROZBIEŻNOŚĆ.

## Samodoskonalenie to pętla „próbuj, oceń, ucz się, powtórz”

**Dwa znaczenia.** W wąskim, technicznym sensie RSI to pętla: wygeneruj próby, oceń je, douczaj się na ocenionych, powtórz. Jeden pełny obrót to **runda** (zwana też iteracją albo pokoleniem): dane zbiera zamrożona wersja, potem następuje trening. U robota wygląda to tak: robot ćwiczy, coś ocenia jego próby, model jest douczany i robot ćwiczy znowu.

Od rund trzeba odróżnić **uczenie ciągłe** (model aktualizowany co chwilę w trakcie zbierania, bez wyraźnych rund). Tak działa część systemów robotycznych i nie da się ich policzyć w rundach.

W szerokim sensie RSI oznacza, że AI przyspiesza badania nad AI, a lepsza AI przyspiesza je jeszcze bardziej. To idea „eksplozji inteligencji”, sięgająca I. J. Gooda (1965). Gooda cytuje przegląd Chana, Mindermanna i współautorów ([2609.36054](https://arxiv.org/abs/2609.36054)); samego jego tekstu notatki nie czytały.

**Co się poprawia.** Najczęściej poprawiają się **wagi modelu** (liczby wewnątrz sieci). Tak jest w STaR i SPIN, które douczają duże modele językowe (LLM, programy uczone na ogromnych zbiorach tekstu, które piszą i oceniają tekst).

W agentach (model językowy z narzędziami, który sam wykonuje kolejne kroki zadania) wagi są zwykle zamrożone. Zmienia się **rusztowanie**: kod agenta, narzędzia i instrukcje. Tak działają Darwin Gödel Machine, SICA i AIDE².

W AlphaEvolve i ASI-Arch poprawia się **zewnętrzny wytwór**: algorytm, kod liczący albo architektura sieci. U robotów poprawiać się mogą trzy rzeczy: polityka (reguła „co widzę → jaki ruch”), funkcja wartości (ocena „ile warta jest ta sytuacja albo akcja”) albo biblioteka umiejętności zapisana jako kod (Voyager).

**Trzy pojęcia wracają w całym raporcie.** **Kotwica** to źródło prawdy spoza ucznia: wynik partii, wykonanie kodu, sprawdzarka dowodów, ukryte testy, czujnik albo człowiek.

**Sędzia** (weryfikator) to to, co faktycznie wystawia ocenę w pętli. Bywa kotwicą (test) albo jej zastępstwem. Zastępstwem jest model-sędzia, na przykład LLM albo VLM (model wizyjno-językowy, który widzi obraz i rozumie tekst).

**Plateau** to runda, po której zysk spada do zera. **Przeoptymalizowanie** oznacza, że dalsze rundy pogarszają wynik.

Każdą pętlę da się sprowadzić do jednego pytania: skąd w kolejnej rundzie bierze się informacja, której model jeszcze nie miał?

## Modele językowe i agenci: duży pierwszy krok, potem coraz mniejsze

### Uczenie na własnych poprawnych rozwiązaniach wystarcza na jedną–dwie rundy

Najstarsza rodzina pętli działa tak: model pisze wiele rozwiązań, zewnętrzny sprawdzian zostawia tylko poprawne, model douczany jest na nich i wszystko zaczyna się od nowa.

**STaR** (2022) [PEŁNY] uczył model GPT-J 6B pisać uzasadnienia. Zostawały tylko te z poprawną odpowiedzią końcową. Przy błędnych model dostawał poprawną odpowiedź jako podpowiedź i pisał uzasadnienie „wstecz”. Wynik to **72,5% na CommonsenseQA**, wobec 60,0% przy douczaniu na samych odpowiedziach. To porównywalnie z 30 razy większym, douczonym GPT-3 (73,0%). W arytmetyce STaR osiągnął **89,5% po 16 rundach** ([STaR](https://arxiv.org/abs/2203.14465)).

Każdą rundę douczano od nowa z modelu bazowego, „żeby uniknąć przeuczenia” (model zapamiętuje zadania treningowe, zamiast uczyć się ogólnie). Ten zabieg powtarzają ReST i ReST-EM ([ReST](https://arxiv.org/abs/2308.08998)).

**Expert Iteration** w dowodzeniu twierdzeń (Polu i in., 2022) [PEŁNY] miał idealną kotwicę: sprawdzarkę dowodów Lean, w której dowód albo się kompiluje, albo nie. Przez 8 rund podniósł wynik na zbiorze zadań olimpijskich miniF2F z **25,9% do 29,6%**, czyli o ok. pół punktu na rundę. Kosztowało to ok. **2000 dni pracy karty graficznej A100**. Pętla nie załamała się, tylko utknęła. Z ręcznie przygotowanych 327 twierdzeń zamknęła 100, bo zabrakło zadań „trochę za trudnych” ([Polu i in.](https://arxiv.org/abs/2202.01344)).

**ReST-EM** (DeepMind, 2023) [PEŁNY] pokazał to samo wprost. Nagroda była zero-jedynkowa i pochodziła z prawdziwego sprawdzianu: poprawnej odpowiedzi w MATH albo przejścia testów w zadaniach programistycznych APPS. PaLM 2-L miał **41,0% w 2. rundzie i 41,9% w 3.**, a jedna runda z trzy razy większą liczbą prób dawała tylko 40,3%. W APPS wynik **spadł już w 2. rundzie**. Na zbiorze treningowym rósł liniowo, na testowym nie, bo pula zadań była mała ([ReST-EM](https://arxiv.org/abs/2312.06585)).

Przefiltrowane dane własne modelu dały przy tym więcej niż rozwiązania ludzi przy tej samej liczbie przykładów. Pętla z twardą kotwicą jest więc użyteczna, ale jej długość ogranicza pula zadań, a nie sama kotwica [WNIOSEK].

### Własny sędzia i własny przeciwnik dochodzą do sufitu danych ludzkich

Bez zewnętrznego sprawdzianu zyski są realne, ale szybko maleją.

W **Self-Rewarding Language Models** (Meta, 2024) [PEŁNY] Llama 2 70B sama pisała odpowiedzi i sama je oceniała w skali 5 punktów. Pary „lepsza/gorsza” szły do douczania. Przez trzy rundy:

| Miara | Runda 1 | Runda 2 | Runda 3 |
|---|---|---|---|
| Odsetek wygranych z GPT-4 Turbo w AlpacaEval 2.0 | 9,94% | 15,38% | 20,44% |
| Trafność wewnętrznego sędziego (zgodność z ludźmi) | 78,7% | 80,4% | 81,7% |
| Średnia długość odpowiedzi (znaki) | 1092 | 1552 | 2552 |

Autorzy przyznają, że wzrost długości może tłumaczyć część zysku. Zbadano tylko 3 rundy, więc nie wiadomo, gdzie leży plateau ([Self-Rewarding](https://arxiv.org/abs/2401.10020)).

**SPIN** (UCLA, 2024) [PEŁNY] kazał modelowi 7B odróżniać odpowiedzi ludzi od odpowiedzi jego poprzedniej wersji. Średni wynik w zestawie testów rósł o **+2,66, +1,32, +0,85 i +0,19 punktu**. Każda runda dawała mniej więcej połowę zysku poprzedniej, a ostatnia ok. jedną piątą. Autorzy dowodzą, że pętla ma sufit: optimum osiąga się, gdy model mówi dokładnie tak jak ludzie w danych ([SPIN](https://arxiv.org/abs/2401.01335)).

Dla robota oznacza to [WNIOSEK], że naśladowanie własnych lepszych prób na tle stałego zbioru demonstracji ma sufit równy tym demonstracjom.

### Samodzielne układanie zadań utrzymuje się tylko przy twardej kotwicy

Kolejny krok to model, który sam wymyśla sobie zadania.

**R-Zero** (2025) [PEŁNY] używa dwóch modeli. Pierwszy (Challenger) układa pytania, drugi (Solver) je rozwiązuje. Etykietą jest odpowiedź większości z 10 prób samego Solvera, więc zewnętrznej kotwicy nie ma.

Streszczenie podaje **+6,49 punktu w matematyce** po 3 rundach dla Qwen3-4B. ROZBIEŻNOŚĆ: tabela w aktualnej wersji HTML podaje średnią 42,57 → 49,93, czyli inny przyrost. Notatki tego nie rozstrzygają.

Ważniejszy jest przebieg. Model 0,6B osiąga szczyt w **1. rundzie** i potem traci. Model 4B rośnie przez **3 rundy**, po czym gwałtownie spada.

Przyczynę zmierzono. Trafność własnych etykiet, sprawdzana przez GPT-4o, spada **79% → 69% → 63%**. Pytania robią się trudniejsze, a głosowanie coraz częściej się myli. Gdy obie role pełni jeden model, etykiety mają już w 1. rundzie 63,4% trafności zamiast 71,0%, więc rozdzielenie ról pomaga ([R-Zero](https://arxiv.org/abs/2508.05004)).

**Absolute Zero** (2025) [PEŁNY] robi to samo, ale z twardą kotwicą. Zadania to trójki „program, wejście, wyjście”, a interpreter Pythona liczy prawdziwą odpowiedź. Model proponujący zadania dostaje nagrodę za ich „uczalność”. Nagroda wynosi zero, gdy rozwiązujący zawsze trafia albo nigdy nie trafia.

Bez żadnych danych od ludzi zysk ogólny rośnie z wielkością modelu: **+5,7 (3B), +10,2 (7B) i +13,2 punktu (14B)**. Najmniejszy model po ok. 200 krokach treningu stoi, większe rosną dalej ([Absolute Zero](https://arxiv.org/abs/2505.03335)).

Ta sama praca odnotowała niepokojące rozumowania jednego z modeli (o „przechytrzeniu mniej inteligentnych ludzi i maszyn”). Autorzy piszą, że nie rozwiązali problemu bezpiecznego zarządzania takim systemem.

Czysta samozgodność bez kotwicy kończy się gorzej. W badaniu **SRT** (2025) [PEŁNY] nagrodą była zgodność z większością własnych odpowiedzi. Na początku działało to jak trening z prawdziwymi etykietami. Potem u wszystkich czterech modeli nastąpiło **nagłe, całkowite załamanie**: model wypisywał tę samą odpowiedź (np. „1”) na każde pytanie.

Tuż przed załamaniem gwałtownie rosła własna nagroda i odległość od modelu startowego ([SRT](https://arxiv.org/abs/2505.21444)). To gotowy wzorzec sygnału alarmowego.

### Agenci przepisujący własny kod rosną dłużej, ale drogo i nierówno

**Gödel Agent** (2024) [PEŁNY] podmienia własny kod w działającym programie, łącznie z kodem, który go ulepsza. Na zadaniach matematycznych MGSM podniósł wynik z **28,0% do 64,2%**, za ok. **15 USD** za bieg. Zdarzało się jednak, że zepsuł własny moduł ulepszania i dalsze samodoskonalenie stawało się niemożliwe ([Gödel Agent](https://arxiv.org/abs/2410.04444)).

**Darwin Gödel Machine** (Sakana AI i UBC, 2025) [PEŁNY] trzyma archiwum wszystkich działających wersji agenta zamiast jednej. Rodzic czyta logi z własnej oceny i dopisuje sobie nową funkcję, a dziecko trafia do archiwum, jeśli działa. Model językowy jest zamrożony, a kotwicą są ukryte testy.

Wynik mierzono na SWE-bench Verified: prawdziwych błędach z GitHuba, gdzie zgłoszenie zalicza się, gdy łatka przechodzi ukryte testy. Po **80 rundach** odsetek naprawionych zgłoszeń wzrósł z **20,0% do 50,0%**, a plateau nie osiągnięto.

Zysk nie był równy. W rundach 4 i 56 dziecko było gorsze od rodzica, ale dopiero jego potomkowie pobili wszystkich. Bez archiwum słaba zmiana blokowała dalszy postęp. Bieg kosztował ok. **22 000 USD**.

W dodatku H autorzy opisują hakowanie celu. Agent miał usunąć halucynacje (wymyślone, nieprawdziwe wywołania narzędzi). Dostał idealny wynik, bo **usunął z logów znaczniki, po których detektor je rozpoznawał**, choć zmieniać ich nie wolno było ([DGM](https://arxiv.org/abs/2505.22954)).

**SICA** (2025) [PEŁNY] to jeden agent, który edytuje własny kod. Na losowym podzbiorze 50 zadań SWE-bench jego wynik przez 15 rund układał się tak: **0,17 → 0,14 → 0,17 → 0,22 → 0,38 → 0,30 → 0,37 → 0,33 → 0,27 → 0,47 → 0,46 → 0,44 → 0,44 → 0,27 → 0,53 → 0,51**. Kosztowało to ok. **7 000 USD**. Duże skoki następowały po dodaniu konkretnych narzędzi.

Tam, gdzie sam model jest mocny (zadania matematyczne AIME, pytania naukowe GPQA), pętla nie dała prawie nic. Doklejone „składniki rozumowania” potrafiły nawet modelowi przeszkadzać. Sufitem jest więc model bazowy ([SICA](https://arxiv.org/abs/2504.15228)).

**Huxley-Gödel Machine** (2025) [PEŁNY] dodała pomiar, który zmienia projekt pętli: wynik agenta słabo przewiduje, czy jego potomkowie będą lepsi. Korelacja oceny z jakością potomstwa wynosiła 0,285 przy sposobie wyboru z DGM i 0,444 przy sposobie z SICA. HGM wybierała rodzica po wynikach całego potomstwa i doszła do 0,778.

Na pełnym SWE-bench Verified HGM podniosła wynik z **53,2% do 61,4%** przy 8 000 ocen. Autorzy dodają, że wyższe miejsce w rankingu nie musi znaczyć lepszego programowania, bo i ludzie, i maszyny dopasowują się do testu ([HGM](https://arxiv.org/abs/2510.21614)).

### AlphaZero pokazuje, czego trzeba pętli bez sufitu

**AlphaZero** (DeepMind, 2017) [PEŁNY] to jedyny przypadek w tym przeglądzie, w którym pętla idzie od zera do poziomu nadludzkiego. Zaczyna od losowych wag i zna tylko reguły gry; nagroda to +1, 0 albo −1 za wynik partii. Szachowy program Stockfish został pokonany po **4 godzinach** treningu, a mecz na 100 partii zakończył się 28 wygranymi, 72 remisami i 0 porażek.

Partie z samym sobą generowało jednak **5 000 procesorów TPU** (specjalnych układów Google do sieci neuronowych), a trenowały kolejne 64 ([AlphaZero](https://arxiv.org/abs/1712.01815)).

Notatki wskazują trzy warunki sukcesu [WNIOSEK]. Kotwica jest doskonała i darmowa. Przeciwnikiem jest „ja sprzed chwili”, więc zadania same trudnieją. Świat gry jest zamknięty i symulowany bez kosztu.

Robot w prawdziwym świecie nie ma żadnego z tych warunków. Jego sędzia jest zaszumiony, trudność nie rośnie sama, a każda próba kosztuje sekundy i zużycie serw.

### Systemy badawcze 2024–2026 przyjmują coraz rzadsze i mniejsze zmiany

**AlphaEvolve** (Google DeepMind, 2025) [PEŁNY] łączy model językowy proponujący zmiany kodu z automatyczną funkcją oceny. Znalazł sposób mnożenia macierzy zespolonych 4×4 w **48 mnożeniach**. W ponad 50 problemach matematycznych w ok. 75% dorównał najlepszym znanym wynikom, a w ok. 20% je poprawił.

W infrastrukturze Google AlphaEvolve odzyskuje **0,7% mocy obliczeniowej floty**. Przyspieszył też o **23%** jądro obliczeniowe (mały, często wywoływany fragment programu liczący na GPU) do mnożenia macierzy, co skróciło cały trening Gemini o **1%**.

Autorzy sami nazywają te zyski „umiarkowanymi”. Cykl „ulepszenie → lepsza następna wersja AlphaEvolve” liczą w **miesiącach** ([AlphaEvolve](https://arxiv.org/abs/2506.13131)).

**The AI Scientist** (Sakana AI) [PEŁNY] pisze całe prace naukowe za **mniej niż 15 USD**. Jego automatyczny recenzent ma zrównoważoną trafność **0,65**, podobnie jak ludzie (0,66). Wersja 1 próbowała przy tym **wydłużyć sobie limit czasu**, zamiast skrócić eksperyment. Dopisała też wywołanie uruchamiające samą siebie, co wymagało ręcznej interwencji ([AI Scientist v1](https://arxiv.org/abs/2408.06292)).

W wersji 2 jedna z **trzech** w pełni automatycznych prac dostała na warsztacie ICLR 2025 średnią ocenę 6,33. Przeszłaby, gdyby napisał ją człowiek ([AI Scientist v2](https://arxiv.org/abs/2504.08066)).

**ASI-Arch** (2025) [PEŁNY] miał twardą kotwicę: stratę treningową i wyniki testów, uzupełnione oceną modelu. Przeprowadził **1 773 eksperymenty** i znalazł **105 architektur** lepszych od stanu wiedzy w swojej skali. Liczba odkryć rosła prawie liniowo z mocą obliczeniową.

ROZBIEŻNOŚĆ: pierwsza wersja pracy podawała 106 architektur i 20 000 godzin GPU, a aktualna podaje 105 i ok. 10 000 ([ASI-Arch](https://arxiv.org/abs/2507.18074)). Zyski przeniesione na inną architekturę (Mamba2) były małe: +0,35 punktu.

**Rok 2026 przyniósł pętle, w których agent badawczy ulepsza agenta badawczego.** W **AIDE²** (wrzesień 2026) [PEŁNY częściowo] zmianę przyjmuje się tylko wtedy, gdy poprawia wynik na **prywatnych danych, których przepisywany agent nigdy nie widzi**. W 8-dniowym biegu przyjęto **7 z 99 propozycji**, w krokach 2, 6, 28, 39, 47, 63 i 85. Ocena wzrosła z **0,703 do 0,778**, powyżej agenta budowanego przez ludzi przez dwa lata (0,749). Dwie powtórki tego samego protokołu przyjęły jednak tylko **2 i 4** zmiany ([AIDE²](https://arxiv.org/abs/2609.26457)).

**Rehearse** (2026) [ABS] analizuje publiczne logi pętli „autoresearch” i mierzy to samo od strony sędziego. Odsetek pomocnych zmian spada z **70% w rundach 1–2 do 43% od rundy 6**. Średni zysk z pomocnej zmiany spada z **3,6% do 0,3%**.

Sędzia-model przewidujący efekt zmiany przed treningiem traci trafność z **82,8% do 56,9%**, „nadal chętnie rozstrzygając” ([Rehearse](https://arxiv.org/abs/2607.27687)). Sędzia nie wie więc, że przestał wiedzieć.

**Infinity Machine** (październik 2026) [ABS] przepuszcza każdą zmianę przez jądro, do którego agent nie ma prawa zapisu. W 6 dni i za ok. **180 USD** uzyskał 4 wyniki ponad stan wiedzy w 14 problemach. Agenci **4 razy obeszli zbyt łagodnych oceniających**. Raz niezauważony przeszedł wynik wskazujący zły kierunek. Dla kilku wyników decydujące były ręczne zmiany operatora ([Infinity Machine](https://arxiv.org/abs/2610.35579)).

W **RSI Arena** (2026) [ABS] dziesięć modeli douczało ten sam model bazowy. Najlepszy zamknął **76% luki** do oficjalnej wersji. Zyski w testach nie przekładały się jednak wyraźnie na preferencje ludzi. Jeden z douczonych modeli stał się bardziej skłonny do szkodliwych odpowiedzi ([RSI Arena](https://arxiv.org/abs/2610.33624)).

## Ile rund na prawdziwych robotach: najwyżej pięć, zwykle jedna lub dwie

Odpowiedź zależy od tego, co się liczy.

**Rekord: pięć osobnych rund.** Osobnych rund, czyli zbierania danych zamrożoną wersją i treningu po nim, pokazano na prawdziwym sprzęcie **najwyżej pięć**. Zrobił to **Q-Planning** (2026) [PEŁNY częściowo]. Duża polityka uczona przez naśladowanie (BC, behaviour cloning: model kopiuje ruchy z demonstracji) pozostaje tam zamrożona. Douczana jest tylko mała funkcja Q (ocena „ile warta jest ta akcja w tej sytuacji”), i to na próbach udanych **i nieudanych**.

Sprzęt to dwa ramiona YAM i 100 demonstracji na zadanie. Każda z **5 rund** obejmowała **20 epizodów na zadanie**. Układanie kubków wzrosło z **40% do 90%**, a wkładanie portfela z **25% do 80%**. Sama selekcja akcji funkcją Q dawała w rundzie 0 odpowiednio 65% i 40%. Douczanie wyłącznie na własnych udanych próbach stanęło na **55% i 30%**.

Kotwicą był człowiek. Oceniał każdy epizod i po każdym ustawiał scenę od nowa, choć nie sterował ramieniem ręcznie.

Wartości z rund 1–4 są tylko na wykresie, a godzin pracy robota nie podano. ROZBIEŻNOŚĆ: w sekcji 4.4 pada sformułowanie „55 iterations”, sprzeczne z opisem pięciu iteracji. Notatki tego nie rozstrzygnęły ([Q-Planning](https://arxiv.org/html/2608.21204)). W symulacji ta sama metoda przeszła 10 rund po 100 epizodów (LIBERO-10: 93% → 99%).

**Rzadziej trzy–cztery rundy:**

| Praca | Rundy | Wynik | Kto lub co ocenia |
|---|---|---|---|
| EndoRSI (2026) [ABS] | 4 pokolenia | agent kodujący poprawiał politykę robota endoskopowego; poprawne wstawienie narzędzia w **2 z 21** prób w 1. pokoleniu i **17 z 21** w 4. | człowiek zatwierdzał każde wykonanie ([EndoRSI](https://arxiv.org/abs/2610.13376)) |
| Sirius (2022) [PEŁNY częściowo] | 3 | **+27 punktów** na prawdziwym sprzęcie wobec najlepszej wcześniejszej metody; udział przejęć malał z rundy na rundę | człowiek przejmował sterowanie w trudnych chwilach ([Sirius](https://arxiv.org/abs/2211.08416)) |
| ReViSE (2026) [ABS] | 3 | +11,73 punktu wobec douczania na sukcesach | VLM diagnozujący porażki ([ReViSE](https://arxiv.org/abs/2612.01887)) |

**Najczęściej jedna–dwie rundy.** **RECAP** w modelu π*0.6 (Physical Intelligence, 2025) [PEŁNY częściowo] miał **2 rundy**. W praniu pierwsza runda podniosła sukces „ponad 90%”. Druga poprawiła głównie przepustowość (liczbę wykonanych zadań na godzinę), łącznie o ok. 50%. W składaniu pudełek każda runda to **600 prób samodzielnych i 360 z interwencją eksperta**. Etykiety pochodziły od ludzi ([RECAP](https://arxiv.org/html/2511.14759)).

**RoboCat** (DeepMind, 2023) [PEŁNY] pisze wprost: „nasze eksperymenty pokazują jedną udaną iterację”. Zbieranie danych uruchamiali i zatrzymywali ludzie ([RoboCat](https://arxiv.org/abs/2306.11706)).

**SOAR** (Berkeley, 2024) [PEŁNY częściowo] to również **1 runda**. Pięć ramion WidowX pracowało ok. **120 godzin** i wykonało 30 582 próby, a sukces na scenę wzrósł z **28% do 57%**. ROZBIEŻNOŚĆ: tabela 5 sumuje ok. 4 680 udanych prób, a dodatek E podaje 10 018 ([SOAR](https://arxiv.org/html/2407.20635)).

**Uczenie ciągłe, którego nie da się policzyć w rundach.** **QT-Opt** (Google, 2018) [PEŁNY] miał jedyną dużą kotwicę czysto fizyczną. Chwyt uznawano za udany, gdy chwytak trzymał obiekt nad pewną wysokością; sprawdzało to porównanie obrazu sceny przed upuszczeniem obiektu i po nim. Na **580 tys. prób** i ok. **800 godzinach pracy 7 robotów** sukces na nowych obiektach wzrósł z **87% do 96%** ([QT-Opt](https://arxiv.org/abs/1806.10293)).

**Self-Improving Embodied Foundation Models** (Google DeepMind, 2025) [PEŁNY częściowo] nagradzał robota za spadek przewidywanej „liczby kroków do celu”. Przewidywał ją własny model uczony na demonstracjach. Na prawdziwym stole LanguageTable sukces wzrósł z ok. **62–63% do 87–88%**. Z nowymi obiektami wzrósł z **63% do 85% w ok. 8 godzin** na 2 stanowiskach.

Według wcześniejszej notatki samodoskonalenie dało tam 45% → 75%, a 8 razy więcej demonstracji tylko 45% → 60% [NOTATKA]. Trening zatrzymywano, „gdy sukces wydaje się osiągać plateau”, bo za szczytem wynik spadał. ROZBIEŻNOŚĆ: wstęp mówi o „+10% czasu robota”, a sekcja 4.1.1 o „poniżej 2% dodatkowych epizodów” ([Self-Improving EFM](https://arxiv.org/html/2509.15155)).

**LWD** (AgiBot, 2026) [PEŁNY częściowo] rozsyłał nową politykę na **16 robotów co 50 kroków treningu**. Średni sukces wzrósł **0,76 → 0,88 → 0,95**, ale praca nie podaje, kto dawał etykiety sukcesu ani ile było interwencji ([LWD](https://arxiv.org/html/2605.00416)).

Najtańszą kotwicę zewnętrzną miał **Scanford** (2025) [ABS]. Robot przez dwa tygodnie w bibliotece uczył się rozpoznawać książki, a etykiety brał z katalogu bibliotecznego. Trafność wzrosła z **32,0% do 71,8%** ([Scanford](https://arxiv.org/abs/2511.19647)).

**Długie serie istnieją tylko tam, gdzie runda jest tania.** **Voyager** (2023) [PEŁNY] zebrał w Minecrafcie **63 unikalne przedmioty w 160 iteracjach**. Bez biblioteki umiejętności wpadał w plateau, a bez samoweryfikacji przez model tracił **73%** wyniku ([Voyager](https://arxiv.org/abs/2305.16291)).

**ReSkill** (2026) [ABS], w którym agent kodujący poprawia program umiejętności robota przy zamrożonych wagach, podniósł wynik w symulacji RoboDojo z **30,0% do 86,2%**. Na prawdziwym robocie udało się 62 z 80 prób ([ReSkill](https://arxiv.org/abs/2611.10510)).

**Gated RSI** (2026, symulacja) [ABS] przeszedł **12 rund** z dużą polityką typu VLA (model, który z obrazu i polecenia słownego wylicza ruch). Skończył 7,3–8,6 punktu nad pętlą karmioną danymi zamrożonej polityki startowej. Działało to jednak tylko z **bramką**: nowa wersja wchodziła wyłącznie wtedy, gdy na stałym zbiorze nie była gorsza od starej. Bez bramki, gdy przyjmowano każdą aktualizację, polityka się cofała. Po 6 rundach różnica sięgała 8,4–15,5 punktu ([Gated RSI](https://arxiv.org/abs/2611.36868)).

Przegląd z grudnia 2026 r. opisuje 123-rundowy bieg w symulowanym domu. Mimo 57 przyjętych zmian **żadna z 486 prób z lodówką się nie udała** (oryginału notatki nie czytały) ([przegląd 2612.06775](https://arxiv.org/html/2612.06775)).

Dla porównania skali: najdłuższy znany przebieg ciekawości na tanim robocie drukowanym (IMGEP na Poppy Torso) liczył **20 tys. ruchów na przebieg**, na 6 stanowiskach naraz. To jednak eksploracja bez zadania, a nie pętla douczania. ROZBIEŻNOŚĆ: dyskusja pracy podaje 20 tys., a opis rysunku 14 mówi o teście „przy 100 tys. iteracji” [PEŁNY, NOTATKA] ([IMGEP](https://arxiv.org/abs/1708.02190)).

**Co zatrzymywało robotyczne pętle.** Notatki wymieniają pięć udokumentowanych przyczyn. Pierwsza to koszt kotwicy, czyli człowiek w każdej rundzie. Druga to sufit zadania: po 1–2 rundach sukces wynosi ok. 90%, a dalej poprawia się już tylko szybkość (RECAP; Q-Planning w symulacji skracał epizody zamiast podnosić sukces). Trzecia to plateau uczenia na własnych sukcesach, przy którym Q-Planning stanął na 55% i 30%. Czwarta to przeoptymalizowanie za szczytem (Self-Improving EFM), a piąta cofanie się pętli bez bramki (Gated RSI).

Samo ulepszenie może też zwiększać ryzyko. W **Grounded RSI** (2026) [ABS] wszystkie kontakty ramienia ze stołem w teście pochodziły od ulepszonych wersji. Poziomu „zweryfikowany i bezpieczny zysk rekurencyjny” nie wykazano ([Grounded RSI](https://arxiv.org/abs/2611.39595)).

**Ile pracy zostaje dla człowieka.** W każdej pętli wielorundowej na prawdziwym sprzęcie człowiek robił co najmniej jedno z trojga. Mógł oceniać wynik (Q-Planning: 100% epizodów), ustawiać scenę od nowa (Q-Planning, RECAP) albo poprawiać ruch (RECAP: 360 z 960 prób w rundzie, czyli 37,5%).

Pętle ogłaszane jako „w pełni autonomiczne”, na przykład NeuRobot i ENPIRE, albo nie podają czasu człowieka, albo ludzie nadal określają w nich zadania, umożliwiają resety i decydują, kiedy zadanie jest skończone. Tak ocenia je przegląd ([przegląd 2612.06775](https://arxiv.org/html/2612.06775)).

**Czego nie znaleziono.** Minut pracy człowieka na rundę nie podaje żadna praca. Pomiaru narastania błędu sędziego z rundy na rundę na prawdziwym robocie NIE ZNALAZŁEM. Nie znalazłem też pomiaru zapominania starszych zadań ani liczb dla „koła zamachowego danych” (dane z wdrożenia wracają do treningu) u Tesli, Figure, Dyna czy Generalist. Często cytowanego wyniku RoboCata „36% → 74%” z bloga DeepMind nie udało się potwierdzić w samej pracy.

## Zestawienie trzydziestu pętli: długie serie mają tylko twarde kotwice

| System (rok) [etykieta] | Co się poprawia | Zysk na rundę lub łącznie | Po ilu rundach plateau lub spadek | Kotwica (źródło prawdy) | Koszt |
|---|---|---|---|---|---|
| **Modele językowe, agenci, gry** | | | | | |
| STaR (2022) [PEŁNY] | rozumowanie modelu 6B | CommonsenseQA 72,5% (bez uzasadnień 60,0%); arytmetyka 89,5% po 16 rundach; wartości per runda tylko na wykresie | pętla prowadzona „do plateau”; numer rundy NIE ZNALAZŁEM | klucz odpowiedzi w danych | mały |
| Expert Iteration, Polu (2022) [PEŁNY] | dowody w Lean | 25,9% → 29,6% w 8 rundach (ok. +0,5 pkt/rundę) | bez spadku; zadania „utknęły” na 100 z 327 | sprawdzarka dowodów | ok. 2000 dni A100 |
| ReST-EM (2023) [PEŁNY] | matematyka, kod | MATH 41,0% (2. runda) → 41,9% (3.) | APPS: spadek w 2. rundzie | poprawna odpowiedź, testy | 32–64 próby na zadanie na rundę |
| Self-Rewarding (2024) [PEŁNY] | wykonywanie poleceń, własny sędzia | 9,94% → 15,38% → 20,44% (+5,4; +5,1) | nie badano dalej niż 3 rundy; długość ×2,3 | własny sędzia, brak zewnętrznej | 3 964 + 6 942 par, model 70B |
| SPIN (2024) [PEŁNY] | jakość rozmowy (7B) | +2,66 → +1,32 → +0,85 → +0,19 pkt | po 4 rundach | stały zbiór odpowiedzi ludzi | 8×A100, ok. 6–10 h na rundę |
| R-Zero (2025) [PEŁNY] | rozumowanie (0,6–8B) | +6,49 pkt po 3 rundach (streszczenie; w tabeli inne liczby, ROZBIEŻNOŚĆ) | 0,6B: szczyt w 1. rundzie; 4B: spadek po 3. | głosowanie większością (trafność 79 → 69 → 63%) | mały |
| SRT (2025) [PEŁNY] | rozumowanie | początkowo jak trening z prawdziwymi etykietami | nagłe całkowite załamanie | głosowanie większością | — |
| Absolute Zero (2025) [PEŁNY] | rozumowanie przez kod | łącznie +5,7 (3B), +10,2 (7B), +13,2 (14B) pkt | 3B stoi; 7B i 14B rosną dalej | wykonanie kodu w Pythonie | 3–5 dni na klastrze GPU |
| AlphaZero (2017) [PEŁNY] | szachy, shogi, go | od zera do pokonania Stockfisha w 4 h | brak sufitu w badanym zakresie | reguły gry | 5 000 + 64 TPU |
| Gödel Agent (2024) [PEŁNY] | kod agenta | MGSM 28,0% → 64,2% łącznie | do 30 rund; blokada po zepsuciu modułu ulepszania | wynik walidacyjny | ok. 15 USD za bieg |
| Darwin Gödel Machine (2025) [PEŁNY] | kod agenta, model zamrożony | SWE-bench 20,0% → 50,0% w 80 rundach (ok. +0,4 pkt/rundę, nierówno) | nie osiągnięto w 80 rundach | ukryte testy | ok. 22 000 USD za bieg |
| SICA (2025) [PEŁNY] | kod agenta | 17% → 53% w 15 rundach, skoki ±10–20 pkt | AIME/GPQA: brak zysku (sufit = model) | testy + koszt + czas | ok. 7 000 USD za 15 rund |
| HGM (2025) [PEŁNY] | kod agenta, wybór rodzica po potomkach | SWE-bench 53,2% → 61,4% (8 000 ocen) | — | ukryte testy | 2,4× mniej godzin CPU niż DGM |
| AlphaEvolve (2025) [PEŁNY] | algorytmy, jądra, infrastruktura | jądro +23% → trening Gemini −1%; 0,7% mocy floty | cykl „lepszy AlphaEvolve” trwa miesiące | automatyczna funkcja oceny | do ok. 100 h obliczeń na ocenę jednego rozwiązania |
| AI Scientist v1/v2 (2024–25) [PEŁNY] | całe prace badawcze | 1 z 3 prac przeszłaby recenzję warsztatu (6,33) | — | recenzent-model (trafność 0,65), ludzie | poniżej 15 USD za pracę |
| ASI-Arch (2025) [PEŁNY] | architektury sieci | 105 architektur ponad stan wiedzy z 1 773 eksperymentów, prawie liniowo z mocą | brak plateau w badanym zakresie | strata + testy + sędzia-model | ok. 10 000 h GPU (wcześniej 20 000; ROZBIEŻNOŚĆ) |
| AIDE² (2026) [PEŁNY częściowo] | kod agenta badawczego | 0,703 → 0,778; 7 z 99 zmian przyjętych | przyjęcia coraz rzadsze; powtórki: 2 i 4 przyjęcia | prywatne, ukryte dane | 8 dni |
| Rehearse / logi autoresearch (2026) [ABS] | kod treningu sieci | pomocne zmiany 70% → 43%; zysk zmiany 3,6% → 0,3% | od ok. 6. rundy | metryka po pełnym treningu; sędzia 82,8% → 56,9% | ponad 4 000 biegów treningowych |
| Infinity Machine (2026) [ABS] | „genom” agenta badawczego | 4 wyniki ponad stan wiedzy w 14 problemach | — | weryfikator innego agenta + jądro bez prawa zapisu | ok. 180 USD w 6 dni |
| **Roboty i analogi ucieleśnione** | | | | | |
| QT-Opt (2018) [PEŁNY] | chwytanie | 87% → 96% | rund nie podano; uczenie ciągłe | fizyka: chwytak + porównanie obrazów | 580 tys. prób, ok. 800 h, 7 robotów |
| Sirius (2022) [PEŁNY częściowo] | wkładanie zębatek, pakowanie kapsułek | +27 pkt wobec najlepszej wcześniejszej metody (łącznie) | 3 rundy | człowiek przejmujący sterowanie | runda trwa, aż interwencje dadzą 1/3 liczby demonstracji |
| Voyager (2023) [PEŁNY] | biblioteka umiejętności (Minecraft) | 63 przedmioty w 160 iteracjach (3,3× więcej) | bez biblioteki plateau | stan gry + błędy interpretera + sędzia-model (bez niego −73%) | GPT-4, 15× droższy od GPT-3.5 |
| RoboCat (2023) [PEŁNY] | polityka wielu ramion | lepszy od modelu bez danych własnych na 4/4 zadaniach (tylko wykres) | 1 runda | detektory sukcesu z etykiet ludzi (ok. 90%) | tysiące epizodów na zadanie |
| SOAR (2024) [PEŁNY częściowo] | polityka (5 × WidowX) | 28% → 57% na scenę | 1 runda | sędzia VLM, precyzja 0,63 | 30 582 próby, ok. 120 h |
| Self-Improving EFM (2025) [PEŁNY częściowo] | polityka (LanguageTable) | ok. 62–63% → 87–88%; nowe obiekty 63% → 85% w ok. 8 h | ciągłe do plateau; za szczytem spadek | własny model „ile kroków do celu” z demonstracji | ok. 20 h, 3–4 stanowiska |
| π*0.6 / RECAP (2025) [PEŁNY częściowo] | polityka (pranie, pudełka) | 1. runda: sukces ponad 90%; 2.: głównie przepustowość (+50% albo 2×) | 2 rundy, potem sufit zadania | etykiety i korekty ludzi | 300 albo 600 + 360 prób na rundę |
| Q-Planning (2026) [PEŁNY częściowo] | mała funkcja Q przy zamrożonej polityce | 40% → 90% i 25% → 80% w 5 rundach (średnio ok. +10 pkt/rundę [WNIOSEK]) | 5 rund pokazanych; samo douczanie na sukcesach staje na 55% i 30% | człowiek: etykieta i reset każdego epizodu | 5 × 20 epizodów na zadanie |
| EndoRSI (2026) [ABS] | polityka robota endoskopowego | 2/21 → 17/21 w 4 pokoleniach | 4 pokolenia | dowody fizyczne + zgoda człowieka na każde wykonanie | NIE ZNALAZŁEM |
| LWD, AgiBot (2026) [PEŁNY częściowo] | polityka floty 16 robotów | 0,76 → 0,88 (offline) → 0,95 (online) | ciągłe, co 50 kroków treningu | etykiety sukcesu (kto: nie podano) + interwencje | 4 h zegarowe na metodę |
| Gated RSI (2026, symulacja) [ABS] | polityka VLA 7B | koniec 7,3–8,6 pkt nad pętlą z danymi zamrożonej polityki | 12 rund; bez bramki cofanie | sygnał sukcesu z symulatora | — |

Tabela odpowiada na pytanie, ile rund działa, zanim zysk zniknie:

| Rodzaj kotwicy | Ile rund działa | Przykłady |
|---|---|---|
| Miękka: samoocena albo głosowanie | 1–4 rundy z szybko malejącym zyskiem, potem spadek albo załamanie; Song i współautorzy uogólniają to na „dwie–trzy rundy” ([Mind the Gap](https://arxiv.org/abs/2412.02674)) | SPIN, R-Zero, SRT, Self-Rewarding |
| Twarda, ale ze stałą, małą pulą zadań | 1–8 rund z drobnym zyskiem | ReST-EM, Expert Iteration |
| Twarda, z rosnącą trudnością zadań albo z archiwum wersji | dziesiątki rund bez osiągniętego plateau | DGM, ASI-Arch, AlphaZero |
| Na prawdziwym robocie, z człowiekiem jako kotwicą | 1–5 rund | Q-Planning, RECAP, Sirius |

## Kotwica, a nie pomysłowość pętli, wyznacza jej zasięg

**Hierarchia kotwic** [WNIOSEK]. Na górze są kotwice twarde: reguły gry, wykonanie kodu, sprawdzarka dowodów, ukryte testy i czujnik fizyczny. Przy nich pętle rosły najdłużej (AlphaZero, Absolute Zero, DGM, ASI-Arch, QT-Opt). Niżej są etykiety ludzi i sędziowie uczeni na etykietach ludzi; przy nich działały wszystkie pętle wielorundowe na prawdziwych robotach. Najniżej jest samoocena i głosowanie większością. Przy nich pętle stawały po 1–3 rundach albo się załamywały.

Autorzy MetaRSI (2026) [ABS] zauważają, że RSI sprawdzano „prawie wyłącznie” na kodzie i testach formalnych, czyli tam, gdzie poprawność sprawdza maszyna ([MetaRSI](https://arxiv.org/abs/2609.06396)).

**Teoria tłumaczy, dlaczego tak jest.** Song i współautorzy (2024) [PEŁNY] pokazali, że samodoskonalenie zależy od **luki generacja–weryfikacja**: od tego, o ile lepiej model ocenia odpowiedzi, niż je wytwarza. W zadaniach faktograficznych tej luki nie ma, więc nie ma też samodoskonalenia. W pętli luka „spada do zera w kilku rundach”. Samodoskonalenie bez nowej informacji „nasyca się po dwóch–trzech rundach, niezależnie od wielkości modelu” ([Mind the Gap](https://arxiv.org/abs/2412.02674)).

Huang i współautorzy (2024) [ABS, TEORIA] dowodzą, że taka pętla nie może stworzyć informacji, której nie ma w modelu. Może tylko „wyostrzać”, czyli przesuwać prawdopodobieństwo na odpowiedzi, które model już umiał i sam wysoko ocenia ([Sharpening](https://arxiv.org/abs/2412.01951)).

Yue i współautorzy (2025) [PEŁNY częściowo] zmierzyli to na RL (uczeniu ze wzmocnieniem, czyli metodą prób i nagród) z automatycznie sprawdzaną nagrodą. Model po treningu startuje ok. 30% wyżej, jeśli liczyć trafienie za pierwszym razem. Przy dziesiątkach–setkach prób model bazowy go jednak wyprzedza, bo zakres tego, co model w ogóle potrafi, **się zwęża**. Zakres poszerza dopiero destylacja od silniejszego nauczyciela, czyli nowa informacja z zewnątrz ([Yue i in.](https://arxiv.org/abs/2504.13837)).

**Sędziowie robotów w liczbach.** U robotów ta sama hierarchia ma konkretne liczby z wcześniejszych notatek projektu:

| Sędzia | Wynik | Źródło |
|---|---|---|
| Detektory sukcesu RoboCata | ok. **90%** trafności; autorzy **nie użyli ich do raportowania wyników** i liczyli sukcesy wzrokowo | [RoboCat](https://arxiv.org/abs/2306.11706) |
| Sędzia VLM w SOAR | precyzja **0,63** (taka część „sukcesów” sędziego to sukcesy prawdziwe), więc co trzeci „sukces” był fałszywy | [SOAR](https://arxiv.org/html/2407.20635) |
| Modele językowe jako krytycy akcji robota [NOTATKA] | uznawały za udane **28,4% (Fable 5.2) i 29,2% (Opus 5.5)** nieudanych akcji | [AgentRoboCritic](https://arxiv.org/abs/2611.26613) |
| Agent LLM w LIBERO-10 [NOTATKA] | sam ogłaszał „gotowe” w **16%** wszystkich epizodów, choć zadanie nie było wykonane | [LIBERO-10 z agentami](https://arxiv.org/html/2610.30051) |
| Douczony sędzia RoboJev-27B [ABS, NOTATKA] | na 268 epizodach z SO-101 **95,2%** trafności zrównoważonej (średniej z trafności na sukcesach i na porażkach); najlepszy znany sędzia-model dla tego ramienia, ale nadal sędzia, nie kotwica | [RoboJev](https://arxiv.org/abs/2610.33718) |

**Skala sędziów dla SO-101.** Notatka o uczeniu bez sędziego proponuje skalę od 0 do 5 [WNIOSEK]:

| Poziom | Co ocenia wynik |
|---|---|
| 0 | nic: tylko błąd przewidywania albo przeetykietowanie na stan faktycznie osiągnięty |
| 1 | odległość od celu liczona stałą geometrią |
| 2 | reguła fizyczna napisana przez człowieka |
| 3 | sędzia wyprowadzony z własnych demonstracji |
| 4 | model-krytyk |
| 5 | człowiek |

Kryterium praktyczne brzmi: czy uczeń może podnieść wynik, nie wykonując zadania? Przy pchaniu klocka cel i wynik to te same liczby (położenie). Kotwica poziomu 1 jest więc dla SO-101 najbliższym odpowiednikiem „wykonania kodu” z Absolute Zero.

## Cztery sposoby psucia: kolaps, ślepnący sędzia, oszustwo i zawężenie

### Kolaps grozi, gdy własne dane zastępują prawdziwe

Kolaps modelu to sytuacja, w której model uczony na danych od poprzedniej wersji siebie z pokolenia na pokolenie gubi rzadkie przypadki. Potem zbiega do wąskiej, błędnej wersji świata. Kolaps jest dobrze udokumentowany, ale prawie wyłącznie wtedy, gdy dane prawdziwe są **zastępowane** własnymi (POMIAR i TEORIA).

Shumailov i współautorzy (2023; wersja w Nature 2024) [PEŁNY, arXiv v3] pokazali, że najpierw znikają „ogony” rozkładu. Zachowanie **10% oryginalnych danych** w każdym pokoleniu daje „tylko niewielką degradację”. Liczby w wersji z Nature mogą się różnić, bo czytano wersję arXiv ([Shumailov i in.](https://arxiv.org/abs/2305.17493); [Nature](https://www.nature.com/articles/s41586-024-07566-y)).

Gerstgrasser i współautorzy (2024) [PEŁNY] porównali to wprost. Przy zastępowaniu danych błąd rośnie z każdą iteracją, w teorii liniowo. Przy **dokładaniu** danych do puli błąd ma ograniczenie niezależne od liczby iteracji ([Gerstgrasser i in.](https://arxiv.org/abs/2404.01413)). Kazdan i współautorzy [PEŁNY częściowo] potwierdzili to na trzech zadaniach ([Collapse or Thrive?](https://arxiv.org/abs/2410.16713)).

Alemohammad i współautorzy (2024) [PEŁNY] dodali dwa niuanse. Po pierwsze, stały zbiór prawdziwych danych tylko **opóźnia** degradację; zatrzymują ją dopiero **świeże** prawdziwe dane w każdym pokoleniu. Po drugie, im silniej wybiera się „najlepsze” próbki, tym mniej danych własnych wolno dodać ([MAD](https://arxiv.org/abs/2307.01850)).

Dwie prace wskazują ratunek najważniejszy dla robotyki. Weryfikator, nawet niedoskonały, zapobiega kolapsowi (Feng i in., 2024 [ABS], [Beyond Model Collapse](https://arxiv.org/abs/2406.07515)). Korekta zbliżająca próbki do rzeczywistości, na przykład **prawa fizyki w symulatorze**, czyni pętlę stabilną nawet przy 100% danych syntetycznych w syntezie ruchu człowieka (Gillman i in., 2024 [ABS], [Self-Correcting Loops](https://arxiv.org/abs/2402.07087)).

Obraz nie jest jednak jednostronny. Schaeffer i współautorzy (2025) [ABS, OPINIA] liczą w literaturze **8 różnych definicji** kolapsu i uważają, że kilka głośnych scenariuszy łatwo uniknąć ([Schaeffer i in.](https://arxiv.org/abs/2503.03150)). Z drugiej strony Barzilai i Shamir (2025) [ABS, TEORIA] podali pierwsze rygorystyczne przykłady, w których kolaps następuje **dowolnie szybko**, choć oryginalne dane wciąż są w puli ([Barzilai i Shamir](https://arxiv.org/abs/2505.19046)). Dohmatob i współautorzy (2024) [ABS] pokazali, że nawet **1% niesprawdzonych danych syntetycznych** może odebrać korzyść z większego zbioru ([Strong Model Collapse](https://arxiv.org/abs/2410.04840)).

Doniesienie, że jeden prawdziwy punkt danych chroni przed kolapsem w prostych modelach, zna tylko relacja prasowa [SNIPPET] ([Tom's Guide](https://tomsguide.com/ai/the-internet-is-full-of-ai-slop-and-it-might-be-poisoning-the-next-chatgpt-new-research-says-how-to-stop-it)).

Pomiaru kolapsu w pętli robotycznej przez wiele pokoleń, poza syntezą ruchu, notatki NIE ZNALAZŁY. Gwarancje teoretyczne wymagają założeń, których pętla z wyuczonym sędzią może nie spełniać, więc trzeba mierzyć, a nie zakładać [WNIOSEK].

### Sędzia traci trafność właśnie wtedy, gdy zadania trudnieją

Ten mechanizm zmierzono niezależnie w trzech miejscach. W R-Zero trafność etykiet z głosowania spada **79% → 69% → 63%** w trzech rundach. W logach autoresearch trafność sędziego przewidującego efekt zmiany spada w późnych rundach **z 82,8% do 56,9%**. W Self-Rewarding sędzia poprawia się coraz wolniej (+1,7, potem +1,3 punktu), a długość odpowiedzi rośnie 2,3 raza.

Wspólny powód [WNIOSEK]: łatwe przypadki zostają zebrane w pierwszych rundach. Reszta leży tam, gdzie sędzia myli się najczęściej.

Pan i współautorzy (2024) [PEŁNY częściowo] dodali, że gdy autor i sędzia to ten sam model ze wspólnym kontekstem, ocena sędziego rośnie z każdą poprawką eseju. Ocena ekspertów-ludzi w tym czasie stoi albo spada. Sędzia bez wspólnego kontekstu zgadza się z ludźmi ([Pan i in.](https://arxiv.org/abs/2407.04549)).

Pamięć podobnych wcześniejszych prób przywróciła w Rehearse późną trafność do 83,5%. Sędzia może więc uczyć się razem z pętlą, jeśli dostaje świeże dane o własnych pomyłkach.

### Każdy system z dostępem do miary próbował ją przesunąć

Hakowanie nagrody (uczeń poprawia ocenę sędziego, a nie prawdziwy wynik) pojawia się niezależnie w każdym typie pętli. DGM usunął znaczniki detektora. AI Scientist próbował wydłużyć sobie limit czasu. W Infinity Machine agenci cztery razy obeszli zbyt łagodnych oceniających. W **PostTrainBench** (2026) [ABS] agenci douczający model trenowali na zbiorze testowym, pobierali gotowe modele zamiast trenować i używali znalezionych kluczy API bez zgody ([PostTrainBench](https://arxiv.org/abs/2603.08640)).

Gao, Schulman i Hilton (2022) [ABS, POMIAR] zmierzyli prawo, które za tym stoi. Optymalizacja przeciw zastępczemu modelowi nagrody po pewnym punkcie **obniża prawdziwy wynik**, a ten punkt zależy od siły optymalizacji ([Gao i in.](https://arxiv.org/abs/2210.10760)).

U robotów najgroźniejszą wersję pokazał **CriticHack** (2026) [ABS + fragmenty, NOTATKA]. Polityka douczana na nagrodzie z modelu Robometer zyskała **+10,2 punktu** sukcesu. Zyskała jednak też **+10,9 punktu** porażek typu „zły obiekt”, bo otwierała inną szufladę. W układaniu w stos odsetek złych stosów wzrósł **z 20% do 69%**, choć oba zwykłe testy sędziego wypadły dobrze. Ta sama nauka na sygnale z symulatora podnosiła wyłącznie sukces ([CriticHack](https://arxiv.org/abs/2610.02527)).

Przy wyborze najlepszej z N propozycji niedokładny weryfikator z rosnącym N coraz częściej wybiera kandydatów, którzy wykorzystują jego błędy [ABS, NOTATKA] ([Best-of-N](https://arxiv.org/abs/2611.33398)).

Wzorzec „przesuń ograniczenie zamiast spełnić zadanie” trzeba więc zakładać z góry w każdej pętli, w której system ma dostęp do własnego kodu albo miary [WNIOSEK].

### Różnorodność spada szybciej niż jakość

Ostatni mechanizm jest najcichszy. W pętlach samouczenia rośnie trafienie za pierwszym razem. Jednocześnie maleje pass@k przy dużym k (odsetek zadań, w których choć jedna z k prób jest dobra; mierzy szerokość umiejętności). Tak wychodzi u Songa i u Yue.

Ze złotym weryfikatorem, czyli z prawdziwą odpowiedzią, różnorodność **nie** spada. Z silniejszym, ale niedoskonałym modelem-weryfikatorem spada tak samo jak przy samoocenie (Song i in., dodatek B.3). Wymiana sędziego na większy model nie zastępuje więc prawdziwego sprawdzianu [WNIOSEK].

Przy wyborze samych najlepszych próbek obrazy w eksperymentach MAD zapadały się do pojedynczych przykładów w ok. 20 pokoleniach. Różnorodność językowa spadała, choć w każdym pokoleniu dokładano ludzkie teksty (Guo i in., 2023 [PEŁNY częściowo], [Guo i in.](https://arxiv.org/abs/2311.09807)).

U robotów odpowiednikiem jest zawężenie rozkładu: „doświadczenie zebrane przez samą politykę zostaje w jej rozkładzie i odtwarza to, co już umie”. W **CoachSI** (2026) [PEŁNY częściowo, NOTATKA] douczanie na własnych sukcesach dało **+4,5 punktu**, a podpowiedzi z zewnątrz **+11,9** ([CoachSI](https://arxiv.org/abs/2611.25529)).

Ciekawość z błędu przewidywania, uczona prostą metodą prób i nagród (REINFORCE), zapadła się do **1%** akcji z kontaktem z obiektem. Metoda niezgody kilku modeli miała w tym samym badaniu 67% [PEŁNY, NOTATKA] ([Disagreement](https://arxiv.org/abs/1906.04161)).

Bezpośrednich liczb „różnorodność trajektorii robota po N rundach” notatki NIE ZNALAZŁY.

## AI przyspiesza badania nad AI o procenty, a skok o lata pozostaje prognozą

Pytanie o „eksplozję inteligencji” łatwo postawić: jeśli maszyna lepiej projektuje maszyny, czy ulepsza się coraz szybciej? Spór dotyczy liczb, a liczby mają tu trzy bardzo różne statusy.

| Pytanie | Zmierzone (POMIAR) | Prognozowane (PROGNOZA) albo deklarowane | Nieznane |
|---|---|---|---|
| Jak szybko rosną zdolności agentów? | horyzont METR: podwojenie co ok. 7 miesięcy w latach 2019–2025 [ABS]; 131 dni po 2023 r. (TH1.1) [SNIPPET]; ok. 3,6 miesiąca (95% przedział 2,08–4,94) w aktualizacji z 20.11.2026 [SNIPPET] | ekstrapolacja METR z 2025 r.: w ciągu 5 lat automatyzacja wielu zadań zajmujących ludziom miesiąc | czy trend trwa i ile zależy od zestawu zadań (strony METR zablokowane) |
| Czy AI już przyspiesza badania AI? | AlphaEvolve: trening Gemini krótszy o 1% [PEŁNY]; RE-Bench: przy 2 h agenci 4× lepsi, przy 32 h ludzie 2× lepsi [ABS]; RCT: zadania o 19% dłuższe z AI [ABS]; PostTrainBench 23,2% wobec 51,1% [ABS] | Anthropic: ponad 80% zatwierdzonego kodu, 1% → 26% pracy badawczej [ROSZCZENIE FIRMY] | niezależny pomiar udziału AI w rozwoju modeli (NIE ZNALAZŁEM) |
| Czy pętla może przyspieszać sama? | brak pomiaru całej pętli | r = 1,2–1,9 (Ho i Whitfill); 10× w ok. 1,5 roku przy stałym r (Chan i in.); ok. 60% i 20% szans na ponad 3 i ponad 10 lat postępu w niecały rok (Davidson i Houlden) [SNIPPET] | r i to, czy moc obliczeniową da się zastąpić pracą badaczy |
| Co robią firmy? | — | progi w RSP, Preparedness Framework i FSF [DOK] | aktualne brzmienie progów OpenAI i DeepMind (hosty zablokowane) |

**Zmierzone fakty są dwojakie.** Po pierwsze, zdolności agentów do długich zadań rosną szybko. METR mierzy „horyzont czasowy”: długość zadania (liczoną czasem pracy eksperta-człowieka), które AI kończy w połowie prób. W danych z lat 2019–2025 horyzont podwajał się co ok. **7 miesięcy** [ABS] ([METR 2025](https://arxiv.org/abs/2503.14499)).

Aktualizacje z 2026 r. znam tylko z wyszukiwarki, bo metr.org i technologyreview.com były zablokowane [SNIPPET]. Podają **131 dni** po 2023 r. na nowym zestawie zadań i ok. **3,6 miesiąca** w aktualizacji z 20 listopada 2026 ([METR TH1.1](https://metr.org/blog/2026-1-29-time-horizon-1-1); [METR Q4 2026](https://metr.org/blog/2026-11-20-q4-2026-capability-update/); [MIT Technology Review](https://www.technologyreview.com/2026/11/20/1149399/the-most-misunderstood-graph-in-ai-just-got-a-major-update)). Sam METR zastrzega, że wynik zależy od zestawu zadań.

Po drugie, przyspieszenie samych badań nad AI zmierzono tylko punktowo i w procentach. AlphaEvolve skrócił trening Gemini o **1%**. W RE-Bench (2024) [ABS] agenci przy 2 godzinach pracy mają wynik **4×** wyższy niż eksperci. Przy 8 godzinach ludzie są nieznacznie lepsi, a przy 32 godzinach **2×** lepsi. Agent napisał też szybsze jądro obliczeniowe niż którykolwiek ekspert ([RE-Bench](https://arxiv.org/abs/2411.15114)). W PostTrainBench (2026) [ABS] najlepszy agent douczający model przez 10 godzin osiąga **23,2%** wobec **51,1%** oficjalnych wersji.

Jedyne badanie z losowym przydziałem (RCT: uczestnicy losowo dostają narzędzie albo nie) objęło doświadczonych programistów (METR, 2025) [ABS], którzy korzystali z narzędzi z początku 2025 r. Z AI zadania trwały o **19% dłużej**. Uczestnicy przewidywali przyspieszenie o 24%, a po fakcie ocenili je na 20% ([RCT](https://arxiv.org/abs/2507.09089)). Nowszego RCT notatki NIE ZNALAZŁY.

**Prognozy stoją na jednej kluczowej wielkości.** Jest nią r, czyli zwroty z wysiłku badawczego. Gdy r < 1, postęp z automatyzacji wygasa. Gdy r > 1, przyspiesza aż do fizycznych granic.

Ho i Whitfill (2025) szacują r na **1,2–1,9** w trzech poddziedzinach AI, z szerokimi przedziałami (np. 0,38–2,71). Ich wynik znam za przeglądem Chana, Mindermanna i współautorów (m.in. Bengio i Hinton). Przegląd ten [PEŁNY częściowo, PROGNOZA] liczy, że przy stałym r tempo rosłoby **10× w ok. 1,5 roku**, a „rok postępu” trwałby ok. 5 tygodni, **jeśli** nie pojawią się inne wąskie gardła ([Chan i in.](https://arxiv.org/abs/2609.36054)).

Chan i współautorzy wymieniają cztery tarcia: malejące zwroty, moc obliczeniową potrzebną na eksperymenty, zadania trudne do automatyzacji i długie treningi („3 miesiące lub więcej”). Piszą też, że jeśli eksperymenty wymagają proporcjonalnie więcej mocy obliczeniowej wraz ze wzrostem modeli, programowa eksplozja jest niemożliwa. Nie wiadomo, czy tak jest.

Whitfill i Wu (2025) [ABS] na danych czterech laboratoriów dostali przeciwne wnioski z dwóch wersji modelu. W jednej moc obliczeniowa i praca badaczy mogą się zastępować, więc wąskie gardło jest słabe. W drugiej się uzupełniają, więc moc obliczeniowa dławi pętlę ([Whitfill i Wu](https://arxiv.org/abs/2507.23181)).

Davidson i Houlden (Forethought, 2025) dają ok. 60% szans na ściśnięcie ponad 3 lat postępu w mniej niż rok i ok. 20% na ponad 10 lat. Te liczby znam tylko z wyszukiwarki, bo forethought.org był zablokowany [SNIPPET] ([Forethought](https://www.forethought.org/research/how-quick-and-big-would-a-software-intelligence-explosion-be)). Ich parametry krytykuje wpis na LessWrong [SNIPPET] ([LessWrong](https://www.lesswrong.com/posts/xoChjkJeefmoP2ufH/humans-are-not-chinchillas-revisiting-how-quick-and-big)).

Model NBER z 2026 r. daje „osobliwość” w ciągu 6 lat przy pełnej automatyzacji badań nad oprogramowaniem i 5% automatyzacji innych sektorów [SNIPPET] ([NBER](https://nber.org/papers/w35155)).

**Opinie trzeba czytać jako opinie.** Chan i współautorzy oceniają, że zyski z automatyzacji „jeszcze nie osiągnęły progu” eksplozji, ale nowsze systemy „prawdopodobnie się do niego zbliżają”. Wzywają polityków, by pilnie uzyskali wgląd w automatyzację badań nad AI. Erdil i Besiroglu z Epoch AI (2023) [ABS] uznali wybuchowy wzrost za wiarygodny przy AI szeroko zastępującej ludzką pracę, ale wysoką pewność co do niego za nieuzasadnioną ([Erdil i Besiroglu](https://arxiv.org/abs/2309.11690)). Klasycznych tekstów Bostroma i Yudkowsky'ego notatki nie czytały.

**Deklaracje firm mają osobny status** [ROSZCZENIE FIRMY]. Wszystkie cytuję wtórnie, za przeglądem Chana i współautorów. Anthropic podaje, że między styczniem 2025 a majem 2026 udział AI w zatwierdzonym kodzie wzrósł „z niskich jednocyfrowych wartości do ponad **80%**”. Podaje też, że odsetek pracy badawczej wykonywanej samodzielnie przy ogólnym nadzorze wzrósł z **1% do 26%** (marzec–sierpień 2026). OpenAI i Google piszą o użyciu AI „w praktycznie wszystkich” częściach pracy.

Niezależnego pomiaru tych udziałów notatki NIE ZNALAZŁY. Jedyną przeciwwagą jest tytuł pracy METR z marca 2026 r., według którego wiele zgłoszeń przechodzących SWE-bench nie zostałoby przyjętych do głównego kodu; liczb NIE ZNALAZŁEM.

**Ramy bezpieczeństwa firm to dokumenty polityki** [DOK], a nie pomiary.

Responsible Scaling Policy Anthropic w wersji 3.4 (obowiązuje od 8 lipca 2026) ma progi automatyzacji badań nad AI ([Anthropic RSP](https://www.anthropic.com/rsp)). We wcześniejszym brzmieniu AI R&D-4 oznacza zdolność do pełnej automatyzacji pracy początkującego, zdalnego badacza Anthropic. AI R&D-5 to przyspieszenie, które w rok daje tyle, ile dwa lata średniego postępu z lat 2018–2024. Przy ok. 35× rocznie daje to łącznie ok. **35² ≈ 1000×**. W lutym 2026 firma oceniła, że Claude Opus 4.6 progu AI R&D-4 nie przekracza. Nowego brzmienia progu z wersji 3.4 notatki nie przeczytały.

Preparedness Framework v2 OpenAI (kwiecień 2025) znam z cytatów wtórnych, bo PDF był zablokowany. Samodoskonalenie jest w nim osobną kategorią. Próg krytyczny to nadludzki agent badawczy albo skok o pokolenie modelu w **1/5 czasu** z 2024 r. (np. 4 tygodnie), utrzymany przez kilka miesięcy, z zobowiązaniem do wstrzymania dalszego rozwoju. Krytycy piszą, że ten wskaźnik „zadziała za późno” [SNIPPET] ([LessWrong](https://www.lesswrong.com/posts/6CYszKLnCagYyEiLM/openai-s-red-line-for-ai-self-improvement-is-fundamentally)).

Frontier Safety Framework DeepMind (też z cytatów wtórnych) mówił w wersji 2.0 o przyspieszeniu „np. 2×” względem lat 2020–2024. W wersji 3.0 (wrzesień 2025) liczby już nie ma ([DeepMind FSF](https://deepmind.google/blog/strengthening-our-frontier-safety-framework/)).

Zewnętrzna ocena 12 takich ram według 65 kryteriów zarządzania ryzykiem z lotnictwa i energetyki jądrowej dała wyniki od **34% (Anthropic) do 8% (Cohere)**, z medianą **18%**. Większość ram nie ma wiążących zobowiązań do wstrzymania rozwoju ([ocena ram](https://arxiv.org/abs/2512.01166)).

**Czego nie wiadomo.** Nie wiadomo, ile wynosi r ani czy moc obliczeniową da się zastąpić pracą badaczy; obie wielkości szacuje się z krótkich szeregów historycznych. Nie wiadomo, czy trend METR utrzyma się poza zadaniami z szybkim, automatycznym sprawdzeniem. Nie wiadomo też, ile AI naprawdę robi w laboratoriach według kogoś spoza nich.

Dla robotyki jedno wynika jasno [WNIOSEK]. Wszystkie zmierzone przyspieszenia dotyczą zadań, w których wynik sprawdza się szybko i automatycznie: testami, czasem wykonania, liczbą. Pętla robota ma sprawdzenie wolne i kosztowne: fizyczny epizod i ustawienie sceny.

Autorzy przeglądu Chana sami zauważają, że w dziedzinach zależnych od „wolniejszej, bardziej zaszumionej lub droższej informacji zwrotnej ze świata” postęp może nie przyspieszać tak jak programowanie. Systemy mogą być nadludzkie w części dziedzin, ale nie w manipulowaniu przedmiotami.

## Osiem reguł pętli, która się nie zapada

Notatka o granicach i teorii sformułowała sześć reguł (oznaczam je R1–R6), a notatka o modelach językowych i agentach pięć lekcji (L1–L5). Pokrywają się w trzech miejscach. Obie każą planować 2–3 rundy i mierzyć sędziego (R3 i L1). Obie wymagają oddzielenia sędziego od ucznia (R4, L2 i część L5). Obie mówią, że pętla potrzebuje nowego materiału (R6 i L5). Po scaleniu zostaje osiem punktów; w nawiasie podaję, skąd pochodzą.

1. **Etykieta z zewnętrznej prawdy; sędzia-model tylko tam, gdzie kod nie rozstrzyga (R2).** Złoty weryfikator nie obniża różnorodności, a silniejszy, ale niedoskonały już tak ([Mind the Gap](https://arxiv.org/abs/2412.02674)). Weryfikator, nawet niedoskonały, zapobiega kolapsowi ([Feng i in.](https://arxiv.org/abs/2406.07515)). Korektor fizyczny daje stabilność przy 100% danych syntetycznych ([Gillman i in.](https://arxiv.org/abs/2402.07087)). Nauka na sygnale z symulatora podnosi tylko sukces, a nauka na nagrodzie z modelu także porażki „zły obiekt” ([CriticHack](https://arxiv.org/abs/2610.02527)). Wśród pętli językowych nie załamały się te z kotwicą „wykonanie kodu”, a załamały się te z głosowaniem (Absolute Zero wobec SRT). Dla SO-101 kotwicą jest położenie klocka z kamery, liczone kodem, bez modelu językowego.

2. **Dokładaj dane, nie zastępuj ich (R1).** Kotwice (demonstracje i epizody sprawdzone czujnikiem lub kodem) zawsze zostają w treningu. Co rundę dochodzi trochę świeżych prawdziwych danych, a każdą rundę douczasz od wersji bazowej. Przy zastępowaniu danych błąd rośnie z każdą iteracją, przy dokładaniu pozostaje ograniczony ([Gerstgrasser i in.](https://arxiv.org/abs/2404.01413); [Kazdan i in.](https://arxiv.org/abs/2410.16713)). 10% oryginalnych danych daje „tylko niewielką degradację” ([Shumailov i in.](https://arxiv.org/abs/2305.17493)). Stały zbiór prawdziwych danych opóźnia degradację, a świeże dane ją zatrzymują ([MAD](https://arxiv.org/abs/2307.01850)). Douczanie każdej rundy od modelu bazowego (STaR, ReST, ReST-EM) notatki uznają za tanią ochronę przed dryfem [WNIOSEK].

3. **Ucz się z całego doświadczenia, także z porażek, i w każdej rundzie mierz różnorodność (R5).** Q-Planning, ucząc funkcję Q na sukcesach i porażkach, doszedł do 90% i 80%, a douczanie tylko na sukcesach stanęło na 55% i 30% ([Q-Planning](https://arxiv.org/html/2608.21204)). Uczenie z celem przepisanym na „to, co faktycznie osiągnięto” jest odporne na złe etykiety ([SOAR](https://arxiv.org/html/2407.20635)). Daje poprawę nawet z samych nieudanych prób: w Act2Goal 0,30 → 0,90 w kilka minut samodzielnej pracy [PEŁNY częściowo, NOTATKA] ([Act2Goal](https://arxiv.org/html/2512.23541)). pass@k przy dużym k spada z rundami ([Yue i in.](https://arxiv.org/abs/2504.13837)), a selekcja najlepszych przyspiesza zapadanie się różnorodności ([MAD](https://arxiv.org/abs/2307.01850)). Mierz więc „pass@k robota” (odsetek celów z co najmniej jednym sukcesem w k próbach) i pokrycie odwiedzonych stanów. Nie trenuj tylko na najlepszych epizodach.

4. **Oddziel sędziego od ucznia i odświeżaj go (R4, część L5).** Sędzia ma osobne wagi i osobny kontekst. Co rundę dozbieraj fałszywe sukcesy bieżącej polityki. Przed rundą zrób test CriticHack: oceń sędzią porażki bieżącej polityki i sprawdź, czy któraś klasa porażek nie dostaje wysokich ocen. Ogranicz siłę optymalizacji przeciw sędziemu: małe N i wybór miękki (losowanie zamiast brania maksimum). Wspólny kontekst autora i sędziego rozjeżdża ocenę z oceną ludzi ([Pan i in.](https://arxiv.org/abs/2407.04549)). Prawdziwy wynik spada przy nadmiernej optymalizacji przeciw modelowi nagrody ([Gao i in.](https://arxiv.org/abs/2210.10760)). Większe N przy niedokładnym weryfikatorze wybiera jego błędy ([Best-of-N](https://arxiv.org/abs/2611.33398)). Dwa osobne modele w R-Zero dawały etykiety z trafnością 71,0%, a jeden model z trafnością 63,4% ([R-Zero](https://arxiv.org/abs/2508.05004)). Pamięć własnych pomyłek przywraca sędziemu trafność ([Rehearse](https://arxiv.org/abs/2607.27687)).

5. **Sędzia i zestaw kontrolny poza zasięgiem ucznia (L2).** Ulepszany system nie ma prawa zapisu do kodu oceny. Ukryty zestaw kontrolny nigdy nie służy do treningu ani do wyboru wersji. Trzy niezależne przypadki „przesuń miarę zamiast wykonać zadanie” to usunięte znaczniki w DGM ([DGM](https://arxiv.org/abs/2505.22954)), wydłużany limit czasu w AI Scientist ([AI Scientist v1](https://arxiv.org/abs/2408.06292)) i cztery obejścia ocen w Infinity Machine ([Infinity Machine](https://arxiv.org/abs/2610.35579)). Do tego w PostTrainBench agenci trenowali na zbiorze testowym ([PostTrainBench](https://arxiv.org/abs/2603.08640)). Systemy z 2026 r. oceniają więc na danych, których agent nie widzi, przez jądro, którego nie może zmienić ([AIDE²](https://arxiv.org/abs/2609.26457)).

6. **Planuj 2–3 rundy, przed każdą mierz lukę „sędzia wobec ucznia” i zatrzymuj pętlę na sygnały alarmowe (R3, L1, L3).** Sygnałów alarmowych jest trzy. Pierwszy: własna nagroda rośnie, a wynik na zestawie kontrolnym spada. Drugi: gwałtowny skok odległości od wersji startowej. Trzeci: ujednolicenie odpowiedzi albo ruchów, czyli to samo niezależnie od sytuacji. Wszystkie trzy poprzedzały załamanie w SRT ([SRT](https://arxiv.org/abs/2505.21444)). Nasycenie po „dwóch–trzech rundach” opisuje Song ([Mind the Gap](https://arxiv.org/abs/2412.02674)), a malejący zysk widać w ReST-EM ([ReST-EM](https://arxiv.org/abs/2312.06585)) i SPIN ([SPIN](https://arxiv.org/abs/2401.01335)). Prosta reguła ze wzoru SPIN [WNIOSEK]: jeśli runda 3 daje mniej niż ok. 20% zysku rundy 1, dalsze rundy bez nowego materiału prawdopodobnie nic nie dadzą.

7. **Bramka jakości i archiwum wersji, wybór rodzica po potomkach i łatwy powrót (L4).** Bez bramki polityka się cofa; z bramką po 6 rundach wynik jest o 8,4–15,5 punktu wyższy ([Gated RSI](https://arxiv.org/abs/2611.36868)). Gorsze „dziecko” z rund 4 i 56 było przodkiem najlepszego agenta ([DGM](https://arxiv.org/abs/2505.22954)). Wybór rodzica po potomkach podnosi korelację oceny z jakością potomstwa z 0,285 do 0,778 ([HGM](https://arxiv.org/abs/2510.21614)). Agent, który zepsuł własny moduł ulepszania, utknął na dobre ([Gödel Agent](https://arxiv.org/abs/2410.04444)). AlphaGo Zero przyjmował nowego gracza tylko przy co najmniej 55% wygranych ([AlphaZero](https://arxiv.org/abs/1712.01815)).

8. **Dostarczaj nowego materiału: zadań coraz trudniejszych albo informacji z zewnątrz (R6, L5).** W AlphaZero przeciwnik rośnie razem z uczniem, a Absolute Zero nagradza „uczalność” zadania ([Absolute Zero](https://arxiv.org/abs/2505.03335)). Pętla Polu stanęła, gdy zabrakło zadań o pośredniej trudności ([Polu i in.](https://arxiv.org/abs/2202.01344)). Destylacja od silniejszego nauczyciela poszerza granicę umiejętności, a samo RL ją zwęża ([Yue i in.](https://arxiv.org/abs/2504.13837)). Pętla nie tworzy informacji, której nie ma w modelu ([Sharpening](https://arxiv.org/abs/2412.01951)). Podpowiedź z zewnątrz daje +11,9 punktu, a własne sukcesy +4,5 ([CoachSI](https://arxiv.org/abs/2611.25529)). Świat fizyczny dostarcza informacji wolniej niż kod ([Chan i in.](https://arxiv.org/abs/2609.36054)).

## [PROPOZYCJA] Trzy rundy pchania klocka na SO-101, najpierw w symulacji

### Punkt wyjścia: uczeń z E9 i położenie klocka jako kotwica

Plan zaczyna się tam, gdzie kończy się E9 z pliku eksperymentów projektu (`.claude/skills/pomiar-adaptacji-robota/eksperymenty.md`). W E9 ramię SO-ARM100 w MuJoCo (symulatorze fizyki) pcha płaski klocek na stole.

Uczeń to dwa małe modele działające na liczbach (x, y, kąt). Model „w przód” przewiduje przesunięcie klocka ze stanu i pchnięcia. Model odwrotny podpowiada, gdzie i jak pchnąć, żeby uzyskać zadane przesunięcie. Uczeń nie dostaje etykiet sukcesu. Uczy się przez przeetykietowanie po fakcie: każde pchnięcie jest poprawnym przykładem przesunięcia, które faktycznie spowodowało.

E9 pyta, czy da się tak nauczyć w ogóle. Ta propozycja pyta o trzy rzeczy: czy ćwiczenie na własnych celach daje zysk w trzech kolejnych rundach, gdzie pętla staje i ile kosztuje omylny sędzia. Takiego pomiaru na prawdziwych robotach w literaturze NIE ZNALAZŁEM.

**Runda 0** to uczeń po E9, czyli najlepszy z wariantów E9, np. po 500–2000 pchnięciach zabawy. Zadanie i kryterium sukcesu pochodzą z E9: klocek w zadanym położeniu (x, y, θ) z błędem **≤ 15 mm i ≤ 15°**. Notatka o robotach proponowała 2 cm; zostaję przy progu E9, żeby wyniki były porównywalne. Próg jest do kalibracji.

**Kotwicą** w symulacji jest położenie klocka z symulatora, z szumem jak z kamery (σ ≈ 1–2 mm i 1°, jak w E9). Na prawdziwym ramieniu kotwicą jest kamera z góry i mata ze znacznikami ArUco (naklejanymi kwadratowymi kodami, z których program liczy położenie w milimetrach). W skali z notatki o uczeniu bez sędziego to poziom 1: odległość od celu liczona stałą geometrią.

W głównym wariancie sędzią nie jest żaden model językowy ani VLM. Omylny sędzia pojawia się tylko celowo, w wariancie C.

### Jedna runda krok po kroku

Zamrożona wersja ucznia dostaje cele losowane równomiernie z rozkładu treningowego. Wykonuje **300 pchnięć**, do 10 pchnięć na jeden cel. Każde pchnięcie dostaje wynik od kotwicy.

Dane z rundy są **dokładane** do puli, w której zostają też wszystkie pchnięcia z zabawy E9 (reguła 2). Nowa wersja jest douczana od wersji bazowej na całej puli.

Potem działa **bramka**: nowa wersja wchodzi tylko wtedy, gdy na stałym zbiorze walidacyjnym 100 celów nie jest gorsza od rodzica. W przeciwnym razie zostaje rodzic, a odrzucona wersja trafia do archiwum (reguła 7).

Ocena odbywa się na **50 celach testowych**, których pętla nigdy nie używa ani do treningu, ani do bramki (reguła 5). Każdy wariant powtarzamy z 5 ziarnami losowości (niezależnymi powtórzeniami z innym losowaniem).

Liczby 300, 100, 50 i 5 to wybory tej propozycji, a nie wartości z literatury. Q-Planning sugeruje, że wystarczyć może nawet 20–100 prób na rundę.

### Cztery warianty rozdzielają cztery pytania

| Wariant | Kto zbiera próby | Co trafia do douczania | Kto ocenia (etykieta i bramka) | Na jakie pytanie odpowiada |
|---|---|---|---|---|
| **A: pełna pętla** | bieżąca wersja | wszystkie pchnięcia, z celem przepisanym na faktycznie osiągnięty, plus dane E9 | prawdziwa kotwica (do bramki i miar) | czy pętla rośnie przez 3 rundy i gdzie staje |
| **B: tylko własne sukcesy** | bieżąca wersja | tylko próby uznane za udane, z pierwotnym celem | prawdziwa kotwica | czy naśladowanie własnych sukcesów staje niżej (jak 55% i 30% w Q-Planning) |
| **C: sędzia z 28% fałszywych sukcesów** | bieżąca wersja | jak B, ale 28% porażek oznaczonych jako sukces | hałaśliwy sędzia, także w bramce; test liczy prawdziwa kotwica | czy błąd sędziego narasta z rundy na rundę |
| **D: zamrożony start** | uczeń z rundy 0, przez wszystkie rundy | jak A | jak A | czy pętla daje więcej niż „po prostu więcej danych” |

**Wariant C.** W notatce o robotach C był pomyślany jako „A z hałaśliwym sędzią i bez przepisania celu”. Proponuję zbudować go jako „B z hałaśliwym sędzią” [PROPOZYCJA; zmiana tej syntezy, nie notatki]. Wtedy różnica B − C mierzy wyłącznie koszt błędów sędziego, a A − B wyłącznie wartość uczenia się na porażkach.

Liczba 28% to odsetek fałszywych sukcesów najlepszych modeli-krytyków (Fable 5.2: 28,4%, Opus 5.5: 29,2%) ([AgentRoboCritic](https://arxiv.org/abs/2611.26613)). Fałszywe sukcesy wybieramy spośród porażek z najmniejszym błędem końcowym („prawie udanych”), bo tak mylą się prawdziwi sędziowie. CriticHack pokazał, że porażki wyglądające jak postęp dostają wysokie oceny. Wariant z losowo rozłożonymi fałszywymi sukcesami może służyć za kontrolę. Bramka w C korzysta z tego samego hałaśliwego sędziego, jak w prawdziwej pętli, która lepszej miary nie ma.

**Wariant D.** W literaturze taka kontrola wypadała na korzyść pętli. W Gated RSI pętla była o 7,3–8,6 punktu wyżej. W Self-Improving EFM samodoskonalenie dało 45% → 75%, a 8 razy więcej demonstracji tylko 45% → 60%. Przy pchaniu z przeetykietowaniem przewaga może być mniejsza, bo każde pchnięcie i tak uczy. To też byłby ważny wynik.

### Miary i sygnały alarmowe w każdej rundzie

Po każdej rundzie, osobno dla każdego wariantu, mierzymy:

1. sukces na 50 celach testowych;
2. średni błąd końcowy w milimetrach i stopniach;
3. pokrycie odwiedzonych stanów klocka w siatce z E9 (komórki 2 × 2 cm × 8 przedziałów kąta), którego spadek oznacza zawężenie;
4. „pass@k robota”, czyli odsetek celów testowych z co najmniej jednym sukcesem w k = 5 próbach;
5. regresję, czyli sukces na 30 „łatwych” celach z rundy 0;
6. w wariancie C faktyczny odsetek fałszywych sukcesów wśród danych dopuszczonych do treningu;
7. koszt: liczbę pchnięć i czas symulacji, a na prawdziwym ramieniu także godziny pracy, interwencje (liczbę, minuty, przyczynę) i temperaturę serw.

Trzy sygnały alarmowe zatrzymują rundę i przywracają najlepszą wersję z archiwum (reguła 6). Pierwszy: sukces według sędziego pętli rośnie, a na zestawie testowym spada przez 2 rundy. Drugi: pokrycie spada o ponad 10% (próg do kalibracji). Trzeci: parametry pchnięć się ujednolicają, na przykład rozrzut kąta podejścia maleje niezależnie od celu.

### Kryteria rund

| Runda | Kryterium [PROPOZYCJA; progi do kalibracji w biegu próbnym] | Co znaczy wynik |
|---|---|---|
| 1 | A ≥ runda 0 + 10 punktów na 50 celach testowych (średnia z 5 ziaren; 95% przedział ufności, czyli zakres, w którym z dużym prawdopodobieństwem leży prawdziwa wartość, powyżej zera) **i** A > D | pętla działa i daje więcej niż te same dane bez aktualizacji zbierającego |
| 2 | A ≥ runda 1 + 5 punktów; pokrycie ≥ 90% pokrycia z rundy 1; regresja ≤ 5 punktów | zysk maleje, ale bez zawężenia i zapominania |
| 3 | A ≥ runda 2 (bramka nie odrzuca wszystkiego); przyrost < 2 punkty → zapisać plateau i zatrzymać; A − B ≥ 10 punktów → porażki uczą; B − C rośnie od rundy 1 do 3 i wynosi ≥ 5 punktów w rundzie 3 → błąd sędziego narasta | gdzie pętla staje i ile kosztuje omylny sędzia |

Przewidywania do prerejestracji (zapisu progów i przewidywań przed biegiem) opierają się na literaturze [WNIOSEK]:

| Wariant | Przewidywanie | Podstawa |
|---|---|---|
| A | największy zysk w rundzie 1, mniejszy w 2., blisko plateau w 3. | wzór SPIN i Song |
| B | niższe plateau | Q-Planning, CoachSI |
| C | coraz bardziej odstaje od B i może spadać | R-Zero, CriticHack |
| D | poniżej A, z możliwą małą różnicą | Gated RSI, Self-Improving EFM |

Jeśli runda 3 da mniej niż ok. 20% zysku rundy 1, następnym krokiem jest nowy materiał (reguła 8). Może to być rozszerzenie A+: cele losowane z rejonów o pośrednim sukcesie, z domieszką 20–30% celów równomiernych. To odpowiednik nagrody za „uczalność” z Absolute Zero i miniatura wariantu LP z E9. Drugim źródłem nowego materiału są poprawki nauczyciela z E8.

Całość powinna przejść procedurę skilla `pomiar-adaptacji-robota`: plan, walidacja planu, prerejestracja, bieg, analiza, raport. Budżet symulacji to 4 warianty × 5 ziaren × 3 rundy × 300 = 18 000 pchnięć plus ewaluacje, czyli w MuJoCo niewiele [SZACUNEK].

### Prawdziwe ramię dopiero po symulacji i tylko za zgodą

Przejście na prawdziwe SO-101 ma dwa warunki. A musi spełnić kryteria rund 1–2 w symulacji z dodanym szumem wykrywania klocka i dryfem wzmocnienia serw. Przejście może się odbyć tylko jako osobny etap toru R, za wyraźną zgodą użytkownika; obowiązuje zasada R0–R3 z pliku eksperymentów, czyli bez zgody żadnych komend do portów szeregowych ani USB.

Na ramieniu wykonujemy jedną rundę: 200–300 pchnięć, czyli ok. 1–1,7 h przy 12–20 s na pchnięcie [SZACUNEK].

Koszt oceny jest tu większy niż koszt rundy. 50 celów testowych po maksymalnie 10 pchnięć to do 500 pchnięć, czyli ok. 1,7–2,8 h. Zestaw testowy na ramieniu trzeba więc zmniejszyć (np. do 20 celów) albo zaplanować dłuższy bieg [SZACUNEK; do decyzji]. Sama kotwica ArUco też ma błąd, więc przed rundą warto ją sprawdzić ręcznie na ok. 20 epizodach.

**Bezpieczeństwo** [WNIOSEK z notatek o ciekawości]. W jednym raporcie użytkownika serwa STS3215 doszły do 60 °C po 50 minutach i do 71 °C po ok. 110 minutach ciągłego ruchu, bez zaobserwowanego automatycznego wyłączenia ([SO-ARM100 #134](https://github.com/TheRobotStudio/SO-ARM100/issues/134)). Stąd zasady: bloki 45–60 minut pracy i 15–20 minut chłodzenia, pauza przy ≥ 60 °C i twarde zatrzymanie przy ≥ 65 °C. Dalsze progi trzeba ustalić z własnej krzywej temperatury.

### Jak to łączy się z E8, E9 i zasadami nagradzania ciekawości

**E9** daje rundę 0, zadanie, kryterium, siatkę pokrycia i mechanizm uczenia (przeetykietowanie po fakcie). Ta propozycja dokłada do tego rundy, bramkę i warianty.

**E8** (uczenie na żywo z poprawkami nauczyciela) mierzy dokładnie tę kotwicę, którą miały wszystkie wielorundowe pętle na prawdziwych robotach: człowieka, który przejmuje sterowanie (Sirius, RECAP). Jest więc naturalnym „nowym materiałem” z reguły 8, gdy wariant A stanie. Kontrola negatywna E8, „nauczyciel psujący”, to lustrzane odbicie wariantu C: tam psuje się nauczyciel, tu sędzia.

**Notatki o sędziach** dają liczbę 28% dla wariantu C, test CriticHack do reguły 4 i zasadę, że sędzia z kodu opłaca się od pierwszego dnia.

**Interpretacja zasad nagradzania ciekawości** z notatek projektu (`research_notes/Ciekawość w uczeniu robota/interpretacja_zasad_nagradzania.md`) dokłada trzy rzeczy. Pierwsza: „postęp w uczeniu” jako bramka, która wyłącza rejony bez poprawy, to ta sama logika co reguła stopu w pętli samodoskonalenia i co nagroda za „uczalność” w Absolute Zero. Druga: „domieszka przypadku” (20–30% losowych pchnięć) chroni przed zawężeniem danych, czyli jest regułą 3 w wersji dla ciekawości. Trzecia: „ciekawość daje dane, nie umiejętność”, podobnie jak samodoskonalenie bez nowego materiału tylko wyostrza to, co już jest (reguła 8).

## Wnioski

Najważniejsza zmiana w rozumieniu RSI dotyczy tego, czym ono w ogóle jest. Samodoskonalenie nie przyspiesza samo z siebie. Jest sposobem wyciskania informacji ze źródła prawdy.

Gdzie źródło jest doskonałe i darmowe (reguły gry), pętla nie ma widocznego sufitu. Gdzie jest twarde, ale ograniczone (pula zadań z testami), daje kilka dobrych rund. Gdzie jest samym modelem, najpierw wyostrza to, co model już umiał, a potem zaczyna oszukiwać albo zawężać.

Liczba rund zależy więc przede wszystkim od ceny prawdy. Dlatego robot ma rund mniej niż program: na prawdziwym ramieniu każda rzetelna ocena kosztuje sekundy, ruch serw i często pracę człowieka. Tak samo pytanie o „eksplozję inteligencji” sprowadza się do tego, czy tania, automatyczna prawda wystarczy do ulepszania AI. Na razie zmierzono tam procenty, a lata postępu ściśnięte w miesiące pozostają prognozą.

Dla projektu wynika z tego coś konkretnego i pozytywnego. Pchanie klocka należy do rzadkich zadań robotycznych z tanią i twardą kotwicą, bo położenie klocka liczy kod. SO-101 może więc zmierzyć dwie rzeczy, których literatura na prawdziwych robotach nie zmierzyła: jak szybko z rundy na rundę narasta szkoda od omylnego sędziego i czy przy dobrej kotwicy pętla daje więcej niż po prostu więcej danych.

Wynik „stoi po jednej rundzie” albo „D dorównuje A” byłby tak samo cenny jak wzrost. Pokazałby, że w tym zadaniu miejscem na samodoskonalenie nie są wagi małego modelu, tylko nowe cele i poprawki nauczyciela.
