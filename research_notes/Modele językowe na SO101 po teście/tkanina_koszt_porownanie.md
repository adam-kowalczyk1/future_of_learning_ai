# Tkanina jednym chwytakiem, tańsza i szybsza pętla z modelem, porównanie Opus 5.5 vs Fable 5.2 (stan: grudzień 2026)

Kontekst: test użytkownika (patrz `analiza_testu_uzytkownika.md` w tym folderze): SO-101, 1 chwytak, JSON jedna akcja na wywołanie, 3 kamery na krok, pełna historia obrazów w kontekście, Claude Code CLI bez interfejsu. 16–19 s/krok, mediana opóźnienia 4–8 s (maks. 115 s), `max` 375 s pierwsza tura (34 802 tokeny wyjścia) → przekroczenie limitu; 0,10–0,15 $/wywołanie rosnące z długością epizodu; płytki 32 min i 16,68 $; bokserki 0/5.

Etykiety: [PEŁNY] = przeczytany pełny tekst / tabela; [ABS] = tylko abstrakt; [SNIPPET] = fragment z wyszukiwarki; [DOK] = dokumentacja Anthropic / skill claude-api; [WNIOSEK] = moje rozumowanie. „NIE ZNALAZŁEM” = szukałem i nie znalazłem.

Status: ZAKOŃCZONE (9.12.2026).

## A. Składanie tkaniny jednym chwytakiem

### A1. Co wymaga dwóch ramion (sprawdzone w abstraktach)
- FlingBot (2105.03655, 2021) [ABS]: **dwa ramiona** („pick, stretch, and fling primitive for a dual-arm setup”). >80% pokrycia w 3 akcjach na nowych tkaninach (sym.); na prawdziwym dwuramiennym robocie pokrycie wzrosło >4× bardziej niż przy quasi-statycznym podejściu. Rozwija, nie składa.
- SpeedFolding (2208.10552, 2022) [ABS]: **dwa ramiona** (ABB YuMi, „bimanual action primitives”). 93% sukcesu, <120 s od zmiętej do złożonej, 30–40 złożeń/h (wcześniej 3–6/h). 4300 opisanych akcji do treningu.
- Cloth Funnels (2210.09347, 2023) [ABS]: **wiele ramion** („multi-arm, multi-primitive policy”: rzuty + pick-and-place) do ułożenia ubrania w kanoniczną pozę przed prasowaniem/składaniem.
- UniFolding (2311.01267, 2023) [ABS]: rozkładanie + składanie koszul (długi i krótki rękaw), 20 koszul; dane z VR i człowieka w pętli. W abstrakcie nie pada słowo „single/one arm”; strona projektu — system dwuramienny (NIE SPRAWDZIŁEM pełnego tekstu, więc traktować jako „prawdopodobnie dwa ramiona”).
- BiFold (2501.16458, 2025) [ABS]: dwa ramiona, składanie sterowane językiem (VLM przerobiony na przewidywanie akcji).
- FabricFlowNet (2111.05623, 2021) [ABS]: sama przełącza się między akcją jedno- i dwuramienną zależnie od celu; eksperymenty na prawdziwym robocie — **na układzie dwuramiennym**.
- 2026: ClothDojo (2611.01190), FabricBench (2611.31577), RoboFolDeX (2609.10243), LeHome Challenge 2026 (2606.27163) — wszystkie **dwuramienne** [ABS]. Nowe benchmarki składania ubrań w 2026 r. prawie wyłącznie zakładają dwa ramiona.

### A2. Co działa jednym chwytakiem (pick-and-place, „chwyć róg → przenieś → połóż”)
- VCD (2105.10389, 2021) [ABS]: jedno ramię (Franka), **tylko wygładzanie** (nie składanie), zero-shot sim→real.
- Foldsformer (2301.03003, 2023) [ABS]: jednoramienne, quasi-statyczne składanie wieloetapowe z jednej demonstracji; przenosi się na real bez dotrenowania; uogólnia na koszulki i **szorty** (trenowane na prostokątach). Liczb real w abstrakcie BRAK.
- Hoque i in. „Learning to Fold Real Garments with One Arm” (2204.10297, IROS 2022) [PEŁNY częściowo, PDF]: UR5e + miękki chwytak próżniowy 3-szczękowy (Piab piSOFTGRIP), **jaskraworóżowa silikonowa mata**, koszulka. Wszystkie akcje to pick-and-place w pikselach. Najlepszy algorytm (uczenie z naśladowania + metody analityczne) = **84% poziomu człowieka** (abstrakt). Człowiek-operator przez klik „skąd–dokąd” wygładza w średnio 11,9 akcji; najlepsza polityka wygładzania LP0AP1: 97,7 ± 1,4% pokrycia, ale 31,9 ± 17,2 akcji, 25,6 s/akcję. Startowe pokrycie po zmięciu 37,5 ± 14,9%. Cytat autorów: „single-arm pick-and-place primitive is not well-suited for the precise manipulation required for crisp garment folding”. Sztuczki z prymitywu składania: wolniejszy ruch poziomy niosąc tkaninę; **opuszczenie chwytaka do stołu w punkcie odłożenia zamiast puszczania w powietrzu**; głębszy, możliwie wielowarstwowy chwyt; dodatkowe prymitywy „wycentruj” i „losowa akcja ratunkowa”, gdy pokrycie stoi.
- GPT-Fabric (2406.09640, 2024) [PEŁNY częściowo]: **jedno ramię**, quasi-statycznie; GPT-4V/GPT-4 zero-shot wybiera punkt chwytu i odłożenia spośród **rogów wykrytych klasycznym detektorem** (Harris / Shi-Tomasi) na obrazie z góry; moduł weryfikacji odrzuca akcje niezgodne ze strategią i odsyła model do poprawki. Real: wygładzanie 10 prób, NI 0,806 ± 0,295, 6/10 ≥0,85 pokrycia; składanie kwadratowej tkaniny 12 prób: Double Triangle 2/3, Double Straight 2/3, dwa pozostałe typy 0/3 (model często nie stawia odłożenia w środku tkaniny). Błędy: kalibracja/niedokładność robota ~1 cm, zły detektor rogów, złe rozumowanie GPT. Czas planowania 1 akcji: 12,46 s (składanie), 18,01 s (wygładzanie) wobec 0,02 s Foldsformer. Koszt API całego projektu ≈ 2300 USD. Każda akcja: nad cel 5 mm, chwyt, podniesienie tylko 5 mm, przeniesienie, puszczenie.
- „Language-Guided Long Horizon Manipulation…” (2509.02324, 2025) [PEŁNY częściowo]: **jedno ramię** UR5 + Robotiq 2-palcowy, mata z płyty PP 1×1 m, 12 ubrań. LLM (GPT-4o) tylko dzieli polecenie na podzadania; punkty chwytu i odłożenia daje **wytrenowana sieć** (Talk2Fold, SigLIP2) + Grounding DINO + SAM. Zadania: dwa złożenia prostokąta, trójkąt, rogi do środka, koszulka, **spodnie (TF: nogawki wzdłuż, potem na pół)**. Real: 6 prób na zadanie, średnio 88% / 84% / 68% (polecenia znane / nowe / nowe zadania); próg sukcesu IoU>0,8 względem wzoru. Sym.: spodnie TF 84% (znane polecenia). Planowanie podzadań (5 prób/zadanie): GPT-4o 100% na wszystkich 5 zadaniach; DeepSeek-V3 80–100%; Grok-3 40–100%; Doubao-1.5 20–80%.
- MetaFold (2503.08372, 2025) [ABS]: trajektorie chmury punktów z języka + model podstawowy do akcji; liczby i liczba ramion — nieczytane.

### A3. Modele językowe/wizyjne jako planer składania — co jest zmierzone
- Jest: GPT-Fabric (zero-shot GPT-4V, 1 ramię, real 4/12 złożeń kwadratu, 0 ubrań na real), 2509.02324 (GPT-4o jako planer podzadań + wytrenowany wskaźnik; real 68–88%).
- **NIE ZNALAZŁEM** pracy, w której model frontier (Claude, GPT-6, Gemini 4) bez wytrenowanego wskaźnika i bez detektora rogów, jedną akcją ramienia na wywołanie, składa prawdziwe ubranie jednym chwytakiem i podaje odsetek sukcesu. Nie znalazłem też pracy o składaniu na SO-100/SO-101 jednym ramieniem (tylko zbiory danych / dema społeczności, niezweryfikowane).
- [WNIOSEK] Wszystkie udane systemy jednoramienne mają trzy rzeczy, których nie było w teście użytkownika: (1) prymityw „pick-and-place” wykonywany przez kod (jedno wywołanie = cały ruch chwyć–unieś–przenieś–odłóż), (2) punkty chwytu z detektora/sieci zamiast liczenia pikseli przez model, (3) ubranie zaczyna **płaskie** (składanie) albo osobny etap wygładzania z dziesiątkami akcji.

### A4. Sztuczki sprzętowe (z literatury i [WNIOSEK])
- Mata o dużym tarciu i kontraście (silikon w Hoque; płyta PP w 2509.02324) — tkanina nie ślizga się za chwytakiem, łatwiej ją wyciąć z tła. [PEŁNY]
- Odkładanie „do stołu”, a nie puszczanie w powietrzu; wolny ruch z tkaniną. [PEŁNY, Hoque]
- Upuszczenie z wysokości (COM drop) jako tani sposób na rozprostowanie przy niskim pokryciu — w Hoque nie poprawiło wyniku polityki. [PEŁNY]
- Krawędź stołu / grawitacja: klasyczne prace z wieszaniem tkaniny dla rozprostowania (Maitin-Shepard 2010, Doumanoglou 2014 — cytowane w GPT-Fabric) używały **dwóch ramion** robota PR2 / dwóch ramion przemysłowych. Pomiarów „krawędź stołu jako drugie ramię” dla jednego chwytaka — NIE ZNALAZŁEM.
- Ciężarki / spinacze / klips przytrzymujący drugi koniec — NIE ZNALAZŁEM pomiarów; [WNIOSEK] to rozsądny „drugi chwytak” dla SO-101 (np. ciężarek położony przez ramię na jednym brzegu przed zagięciem).
- Cienkie szczęki / pazurek do chwytu najwyższej warstwy: Hoque używa miękkiego chwytaka próżniowego, nie płaskich szczęk; chwyt pojedynczej warstwy płaskimi szczękami z płaskiego stołu to znany problem (u użytkownika tkanina 3/8 chwytów). [WNIOSEK]

### A5. Wniosek dla zadania „bokserki”
- [WNIOSEK] Bokserki to ubranie (dwie warstwy, gumka, nogawki) — najtrudniejsza klasa. Nawet wyspecjalizowane systemy jednoramienne składają głównie kwadraty/ręczniki i zaczynają od płaskiego ułożenia. Odpowiedź modelu („jednym chwytakiem nie wyprostuję i nie przytrzymam”) jest zgodna z literaturą tylko częściowo: **wygładzanie i proste złożenia jednym chwytakiem są możliwe** (pick-and-place za rogi), ale wymagają wielu akcji (dziesiątki przy wygładzaniu) i dobrego punktu chwytu. Przy 16–19 s/krok i ~0,1 $ za krok 30 akcji wygładzania to ~9 min i ~3–5 $ na samo wygładzenie.
- Rozsądne zastępstwo: kwadratowa ściereczka/ręcznik 20–30 cm na macie o dużym tarciu, start płaski, zadanie „złóż na pół / w trójkąt” prymitywem `fold(pick_xy, place_xy)`; dopiero potem bokserki ułożone płasko przez człowieka.

## B. Taniej i szybciej: kontekst, wysiłek, kilka akcji na wywołanie

### B1. Fakty z dokumentacji Anthropic [DOK] (platform.claude.com, pobrane 9.12.2026; skill claude-api, cennik z 3.11.2026)
- Ceny za 1 mln tokenów (wejście / zapis cache 5 min / zapis cache 1 h / odczyt cache / wyjście): **Opus 5.5: 4 / 5 / 8 / 0,20 / 20 $**; **Fable 5.2: 8 / 10 / 16 / 0,20 / 40 $**. Odczyt z cache = 0,05× ceny wejścia (Opus 5.5) i 0,025× (Fable 5.2). Minimalny fragment do cache: 512 tokenów (oba modele). Cache żyje 5 min (lub 1 h) od **startu** zapytania; odczyt odświeża licznik.
- Koszt obrazu = ⌈szer./28⌉ × ⌈wys./28⌉ tokenów; oba modele są w klasie „wysokiej rozdzielczości” (do 2576 px dłuższego boku i 4784 tokenów na obraz; większe są zmniejszane). Dokumentacja: jeśli wysoka wierność nie jest potrzebna, **zmniejszać obrazy przed wysłaniem** (koszt i opóźnienie).
- Limity: maks. 600 obrazów na zapytanie; powyżej 20 obrazów w zapytaniu działa ostrzejszy limit wymiarów (bezpiecznie: każdy bok ≤3000 px). [WNIOSEK] Przy 3 kamerach i pełnej historii limit 600 obrazów kończy epizod po ~200 krokach (zadanie z płytkami miało 114 wywołań = 342 obrazy).
- Myślenie: w Opus 5.5 i Fable 5.2 nie da się go wyłączyć; jedyną kontrolą jest `effort` (low/medium/high/xhigh/max). Domyślnie: **Opus 5.5 = medium**, Fable 5.2 = high. Zalecenie dla Fable 5.2: „start with high … Reserve `max` for measuring the model’s ceiling … It runs slower and costs more than at xhigh, often for only a small gain”. Dla Opus 5.5: „Run an effort sweep on your own evals”.
- Bloki myślenia z wcześniejszych tur zostają w kontekście (preserved thinking) i przy odczycie z cache **liczą się jako tokeny wejścia** — czyli długi epizod ciągnie za sobą całe wcześniejsze rozumowanie, nie tylko obrazy.
- Usuwanie starych obrazów z rozmowy to „edycja historii”: unieważnia cache od tego miejsca i na Opus 5.5 / Fable 5.2 psuje wcześniejsze bloki myślenia (na Fable 5.2 kontrola edycji historii jest egzekwowana). Zalecana kolejność w dokumentacji: (a) **zmniejszyć obraz przy wstawianiu**, (b) zwracać obrazy w `tool_result`, bo serwerowa edycja kontekstu (`clear_tool_uses`) potrafi je potem wyczyścić bez łamania historii, (c) ewentualnie przycinać deterministycznie i rzadko (co N obrazów), nie co krok.
- Inne dźwignie: zmiana `effort` per wiadomość (beta) bez utraty cache — można podnosić wysiłek tylko w trudnych krokach (chwyt, ocena wyniku); „fast mode” (Opus 5.5: do 2,5× szybsze generowanie, 8/40 $; Fable 5.2: 16/80 $); „task budget” (model widzi budżet tokenów i się dostosowuje); „pokaż modelowi upływ czasu” — w przebiegach Anthropic kończył szybciej i taniej przy małej stracie jakości (bez liczb dla robotów).
- Ogólne krzywe wysiłku z dokumentacji (nie robotyka): praca badawcza — prawie płaskie (medium ≈ high); długie kodowanie — każdy krok w dół traci kilka punktów, a najwyższe poziomy kosztują wielokrotnie więcej przy małym zysku.

### B2. Rachunek dla ustawienia użytkownika [WNIOSEK, z wzoru DOK]
- Obrazy na krok: góra 760×1080 = 1092 tok., nadgarstek 800×500 = 522, bok 800×450 = 493 → **2107 tokenów na krok**. Po zmniejszeniu o połowę boków: 550 tokenów (~3.8× mniej).
- Pełna historia, krok 100: ~211 tys. tokenów samych obrazów. Bez cache to ~1.69 $ na wywołanie (Fable 5.2) — użytkownik płacił 0,10–0,15 $, więc cache Claude Code **działał**. Z cache: odczyt ~0.042 $ + zapis nowych obrazów ~0.021 $ na krok.
- Średnio 16,68 $ / 114 wywołań = 0,146 $/wywołanie. Przy 40 $/mln wyjścia to odpowiada ~2–3 tys. tokenów wyjścia (głównie myślenia) na krok. => **Główny koszt to myślenie (wyjście), nie obrazy**; wzrost z długością epizodu pochodzi z odczytu historii (obrazy + zachowane myślenie). Tura `max`: 34 802 tokeny wyjścia ≈ 1,39 $ (Fable 5.2) za jedną akcję.
- Czas: 16–19 s/krok, z tego model 4–8 s (mediana) → ~10 s to ruch ramienia, zdjęcia, narzut CLI. Skrócenie myślenia o połowę daje najwyżej ~2–4 s/krok; **większy zysk daje mniej wywołań** (kilka ruchów na wywołanie).

### B3. Co mówią pomiary (literatura 2026)
- **LIBERO-10 z modelami frontier (2610.30051)** [PEŁNY — sprawdzone ponownie, Tabela 1 i sek. 2.1, 3.2]: Opus 5.5 low / medium / high = **9 / 18 / 33%** (po 100 epizodów); koszt łącznie 94,2 / 156 / 180 $ → **0,94 / 1,56 / 1,80 $ na epizod**; wywołań 5 945 / 6 796 / 6 358. [WNIOSEK] Koszt na **udany** epizod: 10,5 / 8,7 / **5,5 $** — dla Opus 5.5 wyższy wysiłek jest TAŃSZY na sukces. Opus 5: 10 / 12 / 6% (wysiłek nie pomaga). Zarządzanie kontekstem w tym badaniu: każde wywołanie jest bezstanowe; pełna historia **tekstowa** (stan robota, akcje, notatki, wyniki), ale **obrazy tylko z dwóch ostatnich obserwacji** (maks. 4 obrazy, 2 kamery 256×256), starsze zastąpione krótkim tekstem. Ablacji „ile obrazów” — BRAK. Opóźnień w tabeli — nie znalazłem.
- **URAI (2609.39018, 30.09.2026)** [PEŁNY częściowo: Tab. 1–3, sek. 4]: zamiast „jeden ruch na wywołanie” model wybiera narzędzia wykonujące wielofazowe ruchy (np. chwyć–przenieś–odłóż) napisane wcześniej przez agenta programującego. RoboDojo (sym., 5 zadań × 5 epizodów, Claude Code): **Opus 5.5 natywnie 32% → z URAI 60%**, czas 17,4 → 13,4 min, tokeny wyjścia 32,3 k → 20,0 k; Fable 5.1 16% → 52%, 25,0 → 17,4 min, 52,8 k → 30,4 k; GPT-6 Astra 16% → 52%. Wywołań ruchu na epizod: Opus 5.5 21,8 → 3,5 (każde 20 s → 72 s); czas „poza ruchem” (głównie myślenie) 405 → 250 s. Wariant „jeden program z góry, bez modelu w pętli”: Opus 5.5 tylko 24% → **model w pętli między dłuższymi akcjami > program otwarty > ruch po ruchu**. Real (GPT-6 Astra, AgileX): „klocek do miski” 61,3 s, 6,3 wywołania, 443 tokeny wobec 2,5 min i 2,1 k tokenów przy bezpośrednim sterowaniu pozą (2,4× szybciej, 4,7× mniej tokenów).
- Auriga (2611.01112) [PEŁNY, z poprzednich notatek]: programy 30/30 (46,2 wywołań) vs bez programów 19/30 (66,0) vs jeden program bez pętli 20/30 (71,8); 85,4% tokenów wejścia z cache.
- EmbodiedBench (2025, z poprzednich notatek): dodanie historii obrazów nie pomagało.
- **NIE ZNALAZŁEM** pomiaru „K ostatnich obrazów” (K=1/2/5/wszystkie) dla sterowania robotem modelem frontier ani pomiaru „3–5 punktów pośrednich z kontrolą na wywołanie” w czystej postaci. Najbliższe: LIBERO-10 (K=2, działa na poziomie 33%) i URAI/Auriga (dłuższe akcje = mniej wywołań, mniej tokenów, wyższy sukces).
- Nie znalazłem też pomiarów opóźnienia per poziom wysiłku dla robotów; krzywej wysiłku dla Fable 5.2 w robotyce — NIE ZNALAZŁEM.

### B4. Wnioski dla pętli użytkownika [WNIOSEK]
1. Zamiast jednej rosnącej rozmowy: **każde wywołanie bezstanowe** (jak LIBERO-10): stały prompt systemowy + schemat (w cache) → zwięzły **tekstowy stan** (cel, plan, wykonane kroki z wynikami, zmierzone pozycje, znane błędy kalibracji, np. „wysokość maty +11–18 mm”) → obrazy tylko z bieżącego kroku (+ ewentualnie jeden poprzedni widok z góry). Koszt i czas na krok przestają rosnąć; znika problem limitu 600 obrazów i edycji historii.
2. Obrazy: widok z góry i boczny zmniejszyć o połowę (~550 zamiast 2107 tok./krok); nadgarstek w pełnej rozdzielczości tylko przy chwycie (lub wycinek wokół chwytaka).
3. Akcje: prymitywy wieloetapowe w kodzie (`pick(x,y,z,yaw)`, `place(...)`, `push(from,to)`, `fold(pick_xy, place_xy)`), każdy z własną kontrolą (prąd/pozycja chwytaka, czy coś trzyma) i raportem; model wywołuje 1 prymityw lub listę 3–5 punktów pośrednich z warunkiem przerwania. Spodziewany efekt wg URAI: ~3–6× mniej wywołań, ~1,3× krótszy epizod, ~1,6× mniej tokenów wyjścia.
4. Wysiłek: Opus 5.5 przestawić z `medium` na **`high`** (LIBERO-10: 18 → 33%, a koszt na sukces spada); Fable 5.2 zostawić na `high` (zalecenie DOK); **nie używać `max`** w pętli (375 s i 34,8 k tokenów na jedną akcję); limit czasu na wywołanie np. 120–180 s z jednym ponowieniem.

## C. Opus 5.5 vs Fable 5.2 (i inni) na testach ucieleśnionych — stan XII.2026

### C1. Źródła z OBOMA modelami (Opus 5.5 i Fable 5.2)
- **AgentRoboCritic (2611.26613)** [PEŁNY, Tab. 1 i 13] — tylko rola **krytyka** (ocena, czy akcja robota się udała), nie sterowanie: trafność wyniku / trafność typu błędu / łączna / koszt testu: **Fable 5.2 78,25 / 72,73 / 71,00 / 26,52 $**; **Opus 5.5 72,50 / 60,98 / 66,00 / 12,76 $**; GPT-6 Astra 79,25 / 80,68 / 71,25 / 26,06 $; Sonnet 5.5 56,75 / 32,58 / 50,75. Nieudane akcje błędnie uznane za udane (z 264): Fable 5.2 75 (28,4%), Opus 5.5 77 (29,2%), GPT-6 Astra 19 (7,2%). => Fable lepiej rozpoznaje typ błędu, ale oba ~3 na 10 nieudanych akcji uznają za udane.
- Innych prac z Fable 5.2 i Opus 5.5 sterującymi robotem w tych samych warunkach — **NIE ZNALAZŁEM**.

### C2. Źródła z jednym z nich (nieporównywalne między sobą)
- **WorldLeague (2611.30989, 23.11.2026)** [PEŁNY częściowo]: 60 zadań robotów w **symulacji**, 13 systemów, wspólny harness, wysiłek **medium**. **Fable 5.2: najwyższy wynik 28,58/100, 13/60 celów**; GPT-6.1 Sol 22,28 (9), GPT-6 Astra 20,06 (8), DeepSeek-V4.1-Flash 11,86. Opus 5.5 — nie badany.
- **LEAF (2611.36670, 26.11.2026)** [PEŁNY częściowo]: 40 zadań z ukrytymi pułapkami, wysiłek high, bez zewnętrznego harnessu; **Opus 5.5 (Claude Code): 47,5% za 1. podejściem, 82,5% w 3 podejściach, 4,5 mln tokenów/przebieg**; GPT-6 Astra 50,0 / 86,7%; Sonnet 5.5 26,7 / 54,2%. Fable — nie badany.
- **LIBERO-10 (2610.30051)**: Opus 5.5 9/18/33% (low/medium/high); GPT-6 Astra 28/38/44; Gemini-4 Argon 34/38/43; Fable — nie badany.
- **URAI (2609.39018)**: Opus 5.5 vs **Fable 5.1** (nie 5.2), RoboDojo sym., 5 epizodów/zadanie: natywnie 32% vs 16%, z URAI 60% vs 52%; Fable 5.1 zużywał więcej tokenów (52,8 k vs 32,3 k) i czasu (25,0 vs 17,4 min). Składanie ubrań (sym., dwa ramiona): Opus 5.5 40%, Fable 5.1 20%.
- **RoboColosseum (2611.02497)** [PEŁNY częściowo, poprzednie notatki]: Opus 5.5 najlepszy agent (+12,1 pkt postępu vs VLA), w tym na SO-101; Fable w tekście — brak (0 wystąpień).
- **AA-Robotics (Artificial Analysis)**: artificialanalysis.ai i x.com **zablokowane z tej sieci — pominięte**; z poprzednich notatek [SNIPPET]: Opus 5.5 ~48,8 vs Fable 5.1 ~46,3; Fable 5.2 ~4× więcej komend niż GPT-6.2 Astra w jednym zadaniu. news.ycombinator.com — zablokowane, pominięte.
- [WNIOSEK] Obraz: Fable 5.2 wygrywa w szerokim teście symulacyjnym (WorldLeague) i jako krytyk; Opus 5.5 ma najlepsze udokumentowane wyniki w sterowaniu ramieniem (LIBERO-10, LEAF, RoboColosseum, URAI vs Fable 5.1) i jest 2× tańszy za token. Bezpośredniego, uczciwego porównania na prawdziwym ramieniu **nie ma** — test użytkownika byłby jednym z pierwszych.

### C3. Ile prób potrzeba (rachunek, test Fishera dwustronny) [WNIOSEK]
- Przy N=10 na komórkę: 2/10 vs 7/10 → p=0.070; 1/10 vs 7/10 → p=0.020; 3/10 vs 6/10 → p=0.370. => N=10 wykrywa tylko bardzo duże różnice; wyniki typu 1/2 vs 0/5 z testu użytkownika nic nie rozstrzygają. Para (ten sam układ startowy dla obu modeli) i test McNemara dają więcej niż niezależne grupy.

## Rekomendacje na następną sesję [WNIOSEK]

### Kontekst i koszt
1. Pętla bezstanowa: każde wywołanie = stały prompt + schemat (cache) + tekstowy stan epizodu (≤1–2 tys. tokenów, aktualizowany przez kod, nie przez model) + obrazy tylko bieżącego kroku. Nie trzymać pełnej historii obrazów (koszt rośnie, limit 600 obrazów, przycinanie łamie cache i zachowane myślenie).
2. Zmniejszyć obrazy przy wstawianiu: góra i bok o połowę (~550 zamiast ~2100 tokenów/krok); pełna rozdzielczość lub wycinek tylko z nadgarstka przy chwycie.
3. Jeśli zostaje Claude Code CLI: osobne wywołanie na krok z plikiem stanu zamiast jednej długiej sesji; jeśli możliwe — bezpośrednio Messages API (kontrola `effort`, cache, `usage`, limitów czasu).
4. Logować z każdej odpowiedzi tokeny wejścia / cache / wyjścia i czas — bez tego nie da się porównać kosztu modeli.

### Wysiłek
5. Opus 5.5: `high` zamiast `medium` (LIBERO-10: 18% → 33%, koszt na sukces 8,7 → 5,5 $). Fable 5.2: `high`. `max` — nigdy w pętli sterowania; limit 120–180 s na wywołanie, 1 ponowienie.
6. Opcjonalnie: niższy wysiłek dla prostych ruchów dojazdowych, wyższy dla chwytu i oceny wyniku (zmiana per wiadomość, beta) — dopiero po porównaniu na stałym zestawie zadań.

### Akcje
7. Prymitywy w kodzie: `pick`, `place`, `push`, `fold(pick_xy, place_xy)` z kontrolą chwytu i raportem; model podaje 1 prymityw lub 3–5 punktów pośrednich z warunkiem przerwania. Narzędzie „wskaż piksel → mm” (kalibracja kamera–stół ArUco jest już w kodzie, nieużywana).

### Tkanina
8. **Nie trzymać bokserek jako zadania testowego.** Literatura jednoramienna składa głównie płaskie kwadraty (GPT-Fabric real 4/12; 2509.02324 real 68–88% z wytrenowanym wskaźnikiem), a nawet z narzędziem dwuramiennym agenci wybierali złe punkty uszczypnięcia (URAI: 3/20 i 2/20 vs człowiek 4/5). Zamiast tego: kwadratowa ściereczka 20–30 cm na macie o dużym tarciu, start płaski, „złóż na pół / w trójkąt” prymitywem `fold`; bokserki tylko jako pokaz po ≥8/10 na ściereczce, ułożone płasko przez człowieka.

### Protokół uczciwego porównania Opus 5.5 vs Fable 5.2 (małe N)
1. Ten sam sprzęt, kamery (pozycje zaznaczone na stole), rozdzielczość, prompt, schemat, prymitywy, wersja sterownika — zamrożone przed startem (zapis w pliku + hash).
2. Wysiłek: oba `high` (główna komórka); opcjonalnie druga komórka Opus `medium` vs Fable `medium`. Ten sam limit czasu na wywołanie (180 s).
3. 3 zadania o różnej trudności (np. rolka do pudełka, płytka na pole docelowe, złożenie ściereczki na pół), każde z 10 ustalonymi układami startowymi (zdjęcie-szablon na macie).
4. Projekt parowany: każdy układ startowy grają oba modele; kolejność w parze losowana monetą (zapisana przed startem); zadania przeplatane, nie blokami.
5. N = 10 par na zadanie (60 epizodów) — wykrywa tylko duże różnice (2/10 vs 7/10: p≈0,07); raportować przedziały Wilsona i McNemara, bez „podglądania” w trakcie.
6. Miary: sukces wg kryterium zapisanego z góry (ocena ze zdjęcia końcowego przez osobę nieznającą modelu), postęp częściowy 0–1, liczba wywołań, czas całkowity, mediana i p95 opóźnienia, koszt z `usage`, liczba fałszywych „zrobione”.
7. Zatrzymanie epizodu: `done`, 60 wywołań, 15 min lub 5 $ — co pierwsze; przekroczenie = porażka.
8. Awaria sprzętu (magistrala, kamera, odskok) = epizod unieważniony i powtórzony z tym samym układem; reguła ustalona z góry, decyzja przed obejrzeniem wyniku; liczbę powtórek raportować.
9. Bezpieczeństwo: człowiek przy wyłączniku; pauzy modelu „widzę człowieka” liczone osobno, nie jako porażka.
10. Przed startem 3 próby rozgrzewkowe na zadaniu spoza testu (bez liczenia), żeby wyłapać błędy pętli.

## Ograniczenia tej notatki
- ~30 wywołań narzędzi. Nie czytałem pełnych tekstów UniFolding, Foldsformer, MetaFold, RoboARCade (brak w nim Fable 5.2 i Opus 5.5 w tekście), Fast-RUA, RoboVerify.
- Liczby GPT-Fabric i 2509.02324 dotyczą starszych modeli (GPT-4V, GPT-4o) i ramion przemysłowych (UR5), nie SO-101.
- Dokumentacja Anthropic i cennik zmieniają się szybko; ceny z 3.11.2026 (skill) i strony platform.claude.com pobranej 9.12.2026.
- artificialanalysis.ai, x.com, news.ycombinator.com — zablokowane z tej sieci, pominięte.

## Źródła
- Tkanina: arXiv 2105.03655 (FlingBot), 2208.10552 (SpeedFolding), 2210.09347 (Cloth Funnels), 2311.01267 (UniFolding), 2111.05623 (FabricFlowNet), 2105.10389 (VCD), 2301.03003 (Foldsformer), 2204.10297 (one-arm garment folding, PDF), 2406.09640 (GPT-Fabric, html), 2509.02324 (LLM planner + Talk2Fold, html), 2503.08372 (MetaFold), 2501.16458 (BiFold), 2611.01190, 2611.31577, 2609.10243, 2606.27163.
- Koszt/czas: https://platform.claude.com/docs/en/build-with-claude/vision.md ; .../prompt-caching.md ; .../effort.md ; skill claude-api (shared/prompt-caching.md, cost-optimization.md, vision-coordinates.md, preserved-thinking-migration.md); arXiv 2610.30051 (LIBERO-10, html), 2609.39018 (URAI, html), 2611.01112 (Auriga).
- Porównanie: arXiv 2611.26613 (AgentRoboCritic), 2611.30989 (WorldLeague), 2611.36670 (LEAF), 2611.02497 (RoboColosseum), 2611.18562, 2611.30997 (wzmianki o Fable 5.2 jako planerze, bez porównania).
