# Sterowanie ramieniem robota przez ogólne modele językowe / wizyjno-językowe — przegląd literatury (wstępny)

Data przeglądu: 2026-12-08. Status: W TOKU (zapis przyrostowy).
Kontekst: test dwóch modeli (Claude Fable 5.2, Claude Opus 5.5) sterujących SO-101 (LeRobot, 6 serw pozycyjnych) z 3 kamerami. Wyniki testu przyjdą później. Ten plik jest niezależny od konkretnego ustawienia.

Oznaczenia głębokości: [PEŁNY] = czytany pełny tekst (lub odpowiednia tabela/sekcja), [ABS] = tylko streszczenie, [SNIPPET] = tylko fragment z wyszukiwarki.
"NIE ZNALAZŁEM" = szukałem, nie znalazłem.

Słowniczek (raz):
- VLM (vision-language model) — model językowy przyjmujący obrazy.
- VLA (vision-language-action) — model trenowany na danych robota, wypisuje akcje (np. pi0, OpenVLA). Tu NIE o nich, chyba że jako szybki kontroler.
- IK (inverse kinematics, kinematyka odwrotna) — liczy kąty stawów z zadanej pozycji końcówki (chwytaka).
- Zero-shot — bez dotrenowania na zadaniu.
- Pętla zamknięta (closed loop) — po każdym ruchu nowa obserwacja i korekta; pętla otwarta — plan wykonany "na ślepo".

(sekcje poniżej uzupełniane w toku)

---
## Notatki robocze (surowe, porządkowane na końcu)

### N1. Gemini Robotics 1.5 / Robotics-ER 1.5 tech report — arXiv 2510.03342 (wrzesień/październik 2025; STARSZE niż grudzień 2026) [PEŁNY: Tabela 1, Tabela 19-21]
- Tabela 19 (akademickie benchmarki embodied reasoning = "rozumowanie ucieleśnione": przestrzeń, wskazywanie punktów, pytania o scenę). Wybrane wiersze (GR-ER 1.5 Thinking / Gemini 2.5 Pro / GPT-5 / GPT-5-mini):
  - Point-Bench: 71.6 / 62.7 / 43.6 / 39.5
  - RefSpatial: 48.5 / 33.6 / 23.5 / 23.0
  - RoboSpatial-Pointing: 31.1 / 8.3 / 19.0 / 12.5
  - Where2Place: 59.0 / 37.0 / 37.0 / 33.5
  - BLINK: 57.8 / 69.2 / 71.3 / 66.4
  - CV-Bench: 84.3 / 85.9 / 86.1 / 85.9
  - ERQA: 54.8 / 56.0 / 59.0 / 57.3
  - EmbSpatial 78.4/78.0/81.5/78.8; MindCube 54.7/59.2/58.0/55.6; RoboSpatial-VQA 79.3/71.3/69.3/70.7; SAT 76.7/74.7/86.7/81.3; VSI-Bench 45.8/51.1/52.9/46.2
  - "Spatial average" (zadania wskazywania): 52.6 / 35.4 / 30.8 / 27.1; "QA average": 66.5 / 68.0 / 71.4 / 68.2; Overall 62.8 / 59.3 / 60.6 / 57.3
  - WNIOSEK: ogólne modele (GPT-5) są dobre w pytaniach o scenę (QA), ale wyraźnie słabsze we WSKAZYWANIU punktów w pikselach (Point-Bench 43.6 vs 71.6). To jest kluczowe dla sterowania: robot potrzebuje współrzędnych, nie opisów.
  - Claude: BRAK w tabelach (NIE ZNALAZŁEM Claude w tym raporcie).
- Tabela 21 (podzadania Point-Bench): GPT-5 Point-Bench-Spatial 35.4 vs GR-ER 1.5 71.0; Affordance 58.1 vs 70.9.
- Tabela 1 (agent = orkiestrator ER + VLA; odsetek epizodów z danym typem błędu), Gemini 2.5 Flash jako orkiestrator vs GR-ER 1.5: planowanie 25.5% vs 9%; wykrywanie sukcesu 6% vs 4%; akcja 13% vs 9%; razem 44.5% vs 22%.
- Sekcja 5: sam "Thinking VLA" do ~44% progress score; agent z GR-ER 1.5 jako orkiestratorem "frequently achieves scores near 80%"; na złożonych zadaniach GR-ER 1.5 daje "nearly double the progress score" względem Gemini 2.5 Flash jako orkiestratora.
- Opóźnienie: tylko jakościowo — "models often require long inference time making real-time usage challenging"; brak liczb w tekście.
- Nowsze: Gemini Robotics-ER 1.6 (blog DeepMind, 14.04.2026) [SNIPPET] — "significant improvement over ER 1.5 and Gemini 3.0 Flash"; tabel nie czytałem.

### N2. robot_MCP (IliaLarchenko, GitHub) — SO-ARM100/101 przez MCP [PEŁNY README; jakość dowodu: README + wideo, bez pomiarów]
- MCP (Model Context Protocol) = standard, przez który model wywołuje narzędzia (tu: ruch ramienia, zdjęcie z kamery).
- Modele w przykładach: claude-3-7-sonnet-latest (domyślny), gemini-2.5-flash, gemini-2.5-pro, gpt-4o.
- Cytat: "In my experience Claude is the best and GPT is not so good, Gemini is in between." / "Overall I didn't manage to get good results with GPT models." — opinia autora, brak liczb.
- Sterowanie w znormalizowanych jednostkach stawów LeRobot (mapowanie na stopnie w config.py; trzeba aktualizować po każdej rekalibracji). Repo zawiera kinematics.py (szczegółów README nie podaje).
- Koszt: "sends multiple agentic requests with images that use a lot of tokens".
- Problem praktyczny: aktualizacja LeRobot złamała zgodność.
- Wideo: youtu.be/EmpQQd7jRqs (nie oglądałem).
- Inne: titansage02/so101-mcp (lobehub) [SNIPPET], lerobot-mcp na PyPI (to interfejs do CLI LeRobot, nie sterowanie ramieniem) [SNIPPET].

### N3. EmbodiedBench — arXiv 2502.09560 (luty 2025; STARSZE) [PEŁNY: Tabela 3 + ablacje w tekście]
- EB-Manipulation: model wypisuje 7-wymiarową akcję [X,Y,Z,Roll,Pitch,Yaw,Gripper]; pozycja zdyskretyzowana na 100 przedziałów, orientacja na 120, chwytak 0/1. Do obrazu dodane ramki detekcji YOLO z numerami obiektów + estymacja pozy obiektów (czyli model dostaje "ściągę" o położeniu).
- Tabela 3, sukces % (Manip Avg / Base / Spatial): GPT-4o 28.9 / 39.6 / 25.0; Claude-3.5-Sonnet 25.4 / 37.5 / 22.9; Gemini-1.5-Pro 21.1 / 14.6 / 35.4; Gemini-2.0-flash 16.7 / 14.6 / 31.3; InternVL3-78B 26.3; Qwen2.5-VL-72B 16.2.
- Dla porównania nawigacja (EB-Navigation avg): GPT-4o 57.7, Claude-3.5-Sonnet 44.7. Wysokopoziomowe zadania (EB-ALFRED) — Claude-3.5-Sonnet ~64-68% wg cytatu w 2601.20334 [SNIPPET] — czyli: im niższy poziom akcji, tym gorzej.
- Ablacja: usunięcie ramek detekcji: GPT-4o 39.6% -> 27.1%; Claude-3.5-Sonnet 37.5% -> 29.2% (podzbiór base).
- Ablacja: dodanie 2 poprzednich klatek NIE pomogło — "MLLMs struggle to effectively utilize multiple image inputs" (liczby tylko na Rys. 5c).
- Rozdzielczość: 500x500 lepsza niż 300x300 i 700x700 (Rys. 5a, bez liczb w tekście).
- Wizualne przykłady w kontekście (visual ICL) lepsze od tekstowych; Claude-3.5-Sonnet +16.7 pkt.
- Analiza błędów (GPT-4o, 110 nieudanych epizodów), EB-Manipulation: błędy planowania 44% (głównie niedokładne akcje i źle oszacowana poza chwytaka), błędy percepcji 33% (złe rozpoznanie 22%). Dla kontrastu EB-ALFRED: percepcja tylko 4%.

### N4. Fala benchmarków 2026 z modelami frontier (abstrakty z API arXiv) [ABS, chyba że zaznaczono]
- 2610.30051 "From Reasoning to Action: Benchmarking Frontier AI Models on LIBERO-10" (21.10.2026): sterowanie przez zadawanie pozy końcówki (end-effector pose) + chwytak w wywołaniach narzędzi, pętla zamknięta; 6 modeli (GPT-6 Astra, GPT-6.1 Sol, GPT-6 Luna, Claude Opus 5, Claude Opus 5.5, Gemini-4 Argon) x 3 poziomy wysiłku rozumowania, 1800 epizodów. Najlepszy GPT-6 Astra 44%, Gemini-4 Argon 43%. Dobrze: odkładanie obiektów; źle: precyzyjne układy przestrzenne, interakcje wieloetapowe. Więcej rozumowania zwykle pomaga, ale kosztuje. (Liczby Claude -> patrz pełny tekst niżej.)
- 2611.26613 AgentRoboCritic (19.11.2026): analiza na poziomie pojedynczych akcji agentów frontier sterujących "via low-level numerical actions without high-level primitives" na 12 benchmarkach. Mocne: odzyskiwanie po lokalnych błędach w pętli zamkniętej, ugruntowanie semantyczne. Słabe: chwytanie i wyrównanie (alignment), nierówne odzyskiwanie zależnie od typu błędu. Zbiór 12 844 opisanych akcji.
- 2611.01112 Auriga (31.10.2026): na RoboDojo usunięcie wykonania ramieniem podnosi sukces GPT-6 Astra z 22.5% do 76.2% => ogromna luka planowanie-wykonanie. Harness (rusztowanie) z kalibrowanymi pomiarami 3D, podglądem trajektorii przed ruchem, kontrolą tolerancji w trakcie i zatrzymaniem przy rozbieżności zamyka 68.3% luki; 57.7% sukcesu (1. miejsce RoboDojo), >2x referencyjny harness na tym samym modelu; RoboCasa365 73.2%.
- 2610.02459 OpenRUA (1.10.2026): Claude Code z Claude Opus 5, tylko terminal + ROS 2 (bez specjalnych prymitywów): 99.0% CaP-Bench, 87.0% LIBERO-PRO. Agent sam pisze programy przetwarzające surowe sensory i liczące metryczne pomiary w 96.80% epizodów; sam buduje klienty sterowania w 95.87%; pętle zamknięte (korekta ruchu wg czujników) w 50.13%.
- 2601.20334 FAEA (styczeń 2026): Claude Agent SDK bez modyfikacji; Z UPRZYWILEJOWANYM DOSTĘPEM do stanu symulatora (pozycje obiektów podane, nie z kamery!): LIBERO 84.9%, ManiSkill3 85.7%, MetaWorld 96%; z jedną rundą ludzkiej informacji zwrotnej 88.2% LIBERO.
- 2601.19510 ALRM (styczeń 2026): 56 zadań w symulacji, 10 LLM, tryby Code-as-Policy (CaP) i Tool-as-Policy (TaP); Claude-4.1-Opus najlepszy zamknięty model; średnie 93.5% (TaP) i 92.6% (CaP) [SNIPPET z wyszukiwarki; abstrakt potwierdza tylko "top closed-source"].
- 2610.34527 LLM4Robot-Bench (25.10.2026): GPT-6 Astra zero-shot, 16 zadań kontaktowych, sim i real sparowane: real L1 80.0% -> L2 (regulacja siły w kontakcie) 47.6% -> L3 (zmiana kontaktu + siła) 0.0%; sim 66.7/47.6/0.0. 10 z 16 zadań identyczne wyniki sim vs real => dopasowana symulacja jest dobrym poligonem.
- 2611.26444 Mind2Act World (19.11.2026): najlepszy agent 52.7% (Mind: decyzje z historii), 39.0% (Act: precyzyjne i szybkie wykonanie), ale tylko 12.0% gdy trzeba oba połączyć w pętli zamkniętej. "struggles with sustained contact".
- 2610.27039 Embodied Playground (EP-100), 2610.34649 RobotAgentBench, 2611.32533 Next-Manip (klasyfikator decyduje, kiedy wołać drogiego agenta, a kiedy działa tania polityka) — tylko abstrakty, bez liczb modeli.
- 2310.11604 (2023, STARE) "Language Models as Zero-Shot Trajectory Generators": GPT-4 bezpośrednio podaje gęstą sekwencję póz końcówki, mając tylko detektor+segmentację; 30 zadań real; wykrywa porażki i przeplanowuje.
- AA-Robotics v0.1 (Artificial Analysis, ~14.10.2026) [SNIPPET z x.com — x.com zablokowany/nieczytany]: model steruje ramieniem 6-osiowym ("5 joints…" + prawdopodobnie chwytak), zero-shot; GPT-6 Astra 69, GPT-6.1 Sol 65, Gemini 4 Argon 55; Claude Opus 5.5 na 4. pozycji (wynik nieznany ze snippetu).

### N5. LIBERO-10 z modelami frontier — arXiv 2610.30051 (21.10.2026) [PEŁNY: Tabela 1, 2; sekcje o interfejsie i błędach] — NAJBLIŻSZE pytaniu (jest Claude Opus 5.5)
- Tabela 1, sukces (100 epizodów na konfigurację), wysiłek rozumowania low / medium / high:
  - GPT-6 Astra 28 / 38 / 44
  - Gemini-4 Argon 34 / 38 / 43
  - GPT-6.1 Sol 24 / 30 / 33
  - Claude Opus 5.5 9 / 18 / 33
  - Claude Opus 5 10 / 12 / 6
  - GPT-6 Luna 0 / 0 / 0
  - Razem 400/1800 = 22.2%.
- Interfejs: narzędzie move_to (bezwzględna poza końcówki w metrach w układzie świata, z w górę; rotacja 6D względem startowej; chwytak 0/1), done, give_up; jedno wywołanie na turę; ruch po prostej z interpolacją 20 Hz (~11 akcji na wywołanie); sterownik OSC robota (operational space controller — sterownik, który sam liczy, jak ruszyć stawami, by końcówka poszła w zadane miejsce; czyli model NIE liczy kątów stawów). 2 kamery RGB 256x256 (zewnętrzna + na nadgarstku), BEZ głębi, 12 liczb stanu robota; pozy obiektów NIEPODANE. Limit 80 wywołań/epizod, 900 kroków sterowania.
- Tabela 2 (po wszystkich 18 konfiguracjach): łatwe odkładanie 58% / 55% / 50%; "both moka pots on stove" 12%; miska do szuflady 7%; książka do pojemnika 7%; kubek do mikrofali 1%; kubek na talerz z puddingiem 0%; dwa kubki na dwa talerze 0%.
- Koszt: Astra i Gemini ~$7–8 / epizod; Sol i Opus 5.5 ~$1.6–2.0 / epizod (autorzy; tabela kosztów ma niespójności — ostrożnie). Opóźnienia: NIE PODANO.
- Zakończenia 1400 porażek: 968 model sam przerwał (681 give_up, 287 done — czyli 287 razy ogłosił "gotowe" bez sukcesu = halucynowany sukces lub błędna ocena), 195 limit kroków, 237 limit wywołań/budżet/błędy API.
- KLUCZOWE: osiągnięte przemieszczenie to średnio ~64–72% zadanego; 21–36% ruchów pokonuje mniej niż połowę zadanej drogi (kolizje/kontakt/sterownik). Odsetek notatek "hindsight", w których model wspomina, że move_to nie dotarł do celu: Gemini-4 Argon 16%, GPT-6 Astra 42%, GPT-6.1 Sol 47%, GPT-6 Luna 56%, Claude Opus 5.5 88%, Claude Opus 5 91%. => Modele Claude częściej "utykały" na rozjeździe zadane vs osiągnięte (autorzy ostrzegają, że notatki modelu nie zawsze trafnie tłumaczą przyczyny).
- Inne trudności z notatek: weryfikacja chwytu (palce całkiem zamknięte = chybiony chwyt), punkt chwytu u góry obrazu z kamery nadgarstkowej, pokrętła kuchenki nie reagują na proste pchnięcie.
- Opus 5: więcej rozumowania NIE pomaga (12% -> 6%); Opus 5.5: pomaga (9% -> 33%).

### N6. AgentRoboCritic — arXiv 2611.26613 (19.11.2026) [PEŁNY częściowo: Tabela 1, 3, sekcja o błędach]
- Polityka (sterująca): tylko GPT-6 Astra, akcje liczbowe niskiego poziomu ("6-DoF end-effector poses, joint configurations, gripper openings, or primitive motion trajectories"), wielowidokowe kamery.
- Tabela 3, sukces epizodów GPT-6 Astra: RoboDojo 22%, StationeryBench 7%, Astranomy 52%, UniVTAC 76%, OpenViTac 80%, ContactBench 1.0 48%, LIBERO-MAX 98%, Meta-World+ 98%, DexJoCo 64%, RoboWits 67%, RoboTwin 2.0 91%, YAMLab 90%. (Duży rozrzut: zależy od benchmarku/interfejsu.)
- Błędy na poziomie akcji: "Grasp" (chwyt) najczęstszy w 9 z 10 benchmarków bez dotyku; w dotykowych — "Alignment" (wyrównanie). Ok. 3/5 błędów chwytu przy zamykaniu, ~1/5 po złapaniu (wyślizg), 9.5% akcji wydanych z już pustym chwytakiem (model nie zauważył, że zgubił obiekt). Błąd "Choice" (zły wybór obiektu/celu semantycznie) tylko 0.2% => SEMANTYKA nie jest problemem, problemem jest fizyczne wykonanie.
- Odzyskiwanie: 49.8% udanych epizodów miało ≥1 lokalny błąd; epizody z 1–2 błędami kończą się sukcesem w 40.3% vs 75.1% bez błędów; 38.9% błędów naprawione w 10 akcjach, 57.7% do końca epizodu; Alignment i Effect naprawiane tylko ~1/3.
- Tabela 1 (modele jako KRYTYK — ocena, czy akcja się udała; outcome acc / failure-mode acc / overall): GPT-6 Astra 79.25 / 80.68 / 71.25; Claude Fable 5.2 78.25 / 72.73 / 71.00; GPT-6.1 Sol 74.50 / 62.12 / 69.75; fine-tuned Muse-Glimmer-30B 76.25 / 74.24 / 67.75 (30x taniej). Bez podania intencji akcji GPT-6 Astra spada do 25.25 / 25.00 / 24.50 => krytyk musi wiedzieć, CO akcja miała zrobić.
  - Wniosek dla nas: Claude Fable 5.2 jako weryfikator wyniku akcji ≈ poziom GPT-6 Astra (~78–79% trafności oceny sukcesu) — czyli ~1 na 5 ocen "czy się udało" jest błędna.

### N7. Auriga — arXiv 2611.01112 (31.10.2026) [PEŁNY częściowo: Tabela 2, Tabela 4, opis iteracji; ablacja sekcji 6.4 nieprzeczytana]
- Tylko GPT-6 Astra (high). Tabela 2 (210 epizodów): bezpośredni ruch obiektu (uprzywilejowany, bez ramienia) 76.2% SR; referencyjny harness RoboProbe 22.5%; Auriga 59.2%.
- Kolejne wersje harnessu (skumulowane, nie czysta ablacja): #0 21.5 Score (4.0% SR na 50 przypadkach diagnostycznych) -> #4 45.5 (36.2% SR) -> #9 (tolerancje etapów, sprawdzanie przeszkód) 53.4 -> #11 (jawne sterowanie ruchem) 58.8 -> #12 (zamrożony; VGGT-Omega = model rekonstrukcji 3D z obrazów, SAM 3.1 = segmentacja) 64.0 Score / 57.7% SR.
- Jakościowo o porażkach referencyjnego harnessu: model zwykle wybiera dobry obiekt i cel, ale ramię "misses a grasp by a few millimeters", gubi obiekt w locie, uderza w krawędź pojemnika; interfejs krok-po-kroku nie pokazuje trasy przed ruchem, więc kolizje widać dopiero po fakcie; kod-jako-polityka potrafi "zakończyć się normalnie", choć ruchy się nie udały (=> halucynowany sukces na poziomie programu).
- Tabela 4 (RoboDojo, Score/SR): RoboProbe (agent) 28.97/22.48; EmbodiedEvo 45.08/38.95; HexaShell-Preview 53.18/46.85; PyRUA-Lean 55.26/50.35; Auriga 64.00/57.74; dla porównania najlepsze VLA: WALL-OSS-1.0-lite 42.59/34.97; GO-3 Nano Preview (agent+WAM) 61.90/56.42. => Ten sam model, różny harness: 22.5% vs 57.7%.

### N8. AA-Robotics v0.1 (Artificial Analysis, październik/listopad 2026) [SNIPPET — artificialanalysis.ai i groundtruth.day NIEOSIĄGALNE z tej sieci (DNS zablokowany); x.com nieczytany]
- Wg snippetów: prawdziwe ramię 6-osiowe Hiwonder NexArm (NIE SO-101), 4 widoki kamer, model działa jako agent kodujący w izolowanym środowisku z interfejsem HTTP do ramienia; 8 zadań stołowych (chwytanie, nalewanie, układanie).
- Wynik (snippet z wiersza "AA-Robotics Score", kolumny nieopisane — przypisanie wnioskowane): GPT-6 Astra 69.4, GPT-6.1 Sol 64.6, Gemini 4 Argon 55.3, Claude Opus 5.5 48.8, Claude Fable 5.1 46.3.
- Późniejsza aktualizacja (snippet x.com, Guillermo Flor + cryptobriefing): GPT-6.2 Astra ~79; posprzątanie pudełka w 92 komendach ramienia, "about 75% fewer than Claude Fable 5.2" (=> Fable 5.2 ~ kilkaset komend); 668 komend w sumie na 6 zadań, najmniej z 11 modeli. Jakość: wtórne źródła, rozbieżne liczby — sprawdzić u źródła.
- AA-Robotics-Sim v0.1 (symulowany humanoid): GPT-6.2 Astra 71.0, Claude Opus 5.5 ok. 48.2 (wyliczone z "22.8 points higher" — wnioskowanie snippetu); koszt/epizod $3.90 vs $4.62.

### N9. SO-101 i tanie ramiona — abstrakty 2026 [ABS]
- 2610.36420 SO-101 Bench (27.10.2026): symulacja (Isaac Lab, cyfrowy bliźniak prawdziwego SO-101), 4 zadania przestrzenne, 138 obiektów, 916 epizodów. Ranking polityk w symulacji = ranking na prawdziwym ramieniu (Spearman rho = 1.00), choć symulacja zawyża sukces. Najlepsze VLA ~61%. "An LLM agent that writes code and hands grasping to a learned policy scores 83.2%"; ablacja: przewaga wynika z wyboru harnessu i wyboru modelu językowego.
- 2611.02497 RoboColosseum (2.11.2026): 5 VLA + 3 agenty frontier, 4 ciała (w tym SO-101); 5 699 porównań parami w 124 miejscach; "frontier agents rival specialized VLA policies, while all systems struggle to complete open-world tasks reliably". Wg snippetu: SO-101 z akcjami = 6-D pozycje stawów, 1 kamera zewnętrzna + 1 nadgarstkowa.
- 2605.20774 VLA-REPLICA (05.2026): tani powtarzalny benchmark real dla VLA (bez LLM).

### N10. Klasyka (STARE, 2022–2024) [ABS]
- SayCan 2204.01691: LLM proponuje kroki, funkcje wartości umiejętności (affordance) "uziemiają" wybór; wymaga wytrenowanych umiejętności.
- Code as Policies 2209.07753: LLM pisze kod Pythona wołający percepcję (detektory) i prymitywy sterowania; potrafi pętle sprzężenia zwrotnego; liczby sukcesu robota w abstrakcie BRAK.
- ProgPrompt 2209.11302: plan jako program z listą dostępnych akcji/obiektów.
- Instruct2Act 2305.11176: LLM generuje program; SAM lokalizuje, CLIP klasyfikuje.
- VoxPoser 2307.05973: LLM pisze kod, który z VLM buduje mapy wartości 3D; planer liczy trajektorię 6-DoF w pętli zamkniętej.
- Zero-shot trajectory generators 2310.11604: GPT-4 sam generuje gęste pozy końcówki (z detektorem/segmentacją), 30 zadań real.
- Set-of-Mark 2310.11441: nakładanie numerowanych masek (SAM/SEEM) na obraz; GPT-4V zero-shot > dostrajane modele na RefCOCOg.
- PIVOT 2402.07872: iteracyjny wybór spośród narysowanych na obrazie strzałek-propozycji; "current performance is far from perfect".
- MOKA 2403.03174: znaczniki/punkty na obrazie -> VLM wybiera punkty chwytu/celu (punktowa reprezentacja afordancji).
- RoboPoint 2406.10721: dostrojony VLM do przewidywania punktów; +21.8% trafności przewidywania punktów vs GPT-4o i PIVOT, +30.5% sukcesu zadań.
- ReKep 2409.01652: VLM pisze ograniczenia jako funkcje Pythona na punktach kluczowych 3D (z RGB-D), solver liczy pozy w czasie rzeczywistym.
- RoboSpatial 2411.16537: modele nie rozumieją układów odniesienia (ego/świat/obiekt) — motywacja zbioru.
- Gemini Robotics 2503.20020: ER = wskazywanie, 3D bbox, korespondencja wielowidokowa, predykcja chwytu; ERQA wprowadzony tamże.
- Hi Robot 2502.19417: VLM wysokiego poziomu (decyduje następny krok, przyjmuje uwagi) + VLA niskiego poziomu.

### N11. SO-101 Bench — arXiv 2610.36420 (27.10.2026) [PEŁNY: Tabela 1, 5, 6, 9, Rys. 9, sek. 3, 5, 7] — NAJBLIŻSZE SPRZĘTOWO (SO-101), ale bez Claude
- Modele: GPT-6.1 Sol, Gemini 4 Argon, DeepSeek V4.1 Flash-1017, MiMo v2.6 Pro. Claude — BRAK.
- Wejście: 2 kamery (z góry + nadgarstek), bez uprzywilejowanego stanu symulatora; głębia nie wspomniana.
- Trzy harnessy (ablacja, 60 sparowanych epizodów, Tabela 1 / Rys. 9), GPT-6.1 Sol:
  - bezpośrednie wywołania narzędzi (ruchy końcówki przez tool calls): 35% (21/60); na zadaniach z pojemnikami 1/12 (jeden obiekt) i 0/12 (cztery obiekty) — problem z chwytaniem;
  - PyRUA-Lean (model pisze Pythona z segmentacją SAM3, lokalizacją 3D i IK): 67% (40/60);
  - PyRUA-Lean + przekazanie chwytania wyuczonej polityce Galaxea 0.5: 85% (51/60). Sama Galaxea 0.5: 53%.
  - Inne modele w trybie z przekazaniem: Gemini 4 Argon 77%, DeepSeek 65%, MiMo 55%.
  => Sam wybór interfejsu: 35% -> 67% -> 85% dla TEGO SAMEGO modelu.
- Koszt: Sol $18.44 (PyRUA-Lean) vs $14.68 (z przekazaniem); Argon $74.25; DeepSeek $1.40.
- Sim vs real (Tabela 6): Sol+Galaxea 84% sim -> 64% real; sama Galaxea 67% -> 53%. Symulacja zawyża, ale zachowuje ranking.
- Opóźnienie (Tabela 5): mediana czasu epizodu agenta 196.6 s (P95 391.8 s) vs polityka Galaxea 37.5 s (P95 116.5 s). Symulator pauzuje, a prawdziwe ramię stoi w miejscu, gdy model myśli — czyli czas myślenia jest "ukryty" w limitach kroków.
- Porażki na real (16): 7 na zadaniach z pojemnikiem (5 razy potrącony lżejszy prawdziwy pojemnik), 3 przesunięty nie-ten obiekt, 6 nie spełnione kryterium położenia (np. postawione NA obiekcie odniesienia zamiast obok). ŻADNA porażka nie wynikała ze złego wyboru obiektu.
- SO-101: kalibracja stawów prawdziwego ramienia dopasowana do kinematyki symulacji; offsety serw różnią się między egzemplarzami; luz/dokładność serw — nie omawiane.

### N12. Pozostałe dowody (abstrakty / doczytane fragmenty)
- Auriga ablacje (sek. 6.4, Tab. 6–10) [PEŁNY], GPT-6 Astra, po 50 przypadków (programy: 30):
  - pomiar przestrzenny: pełny 46/50; bez triangulacji 40/50 (85.7% pierwszych chwytów utrzymanych); bez narzędzi geometrii 30/50 (65.3% pierwszych chwytów utrzymanych);
  - kolizje: pełny 36/50; bez przeglądu prześwitu 31/50; bez zatrzymania przy rozbieżności 34/50;
  - podgląd trajektorii: pełny 42/50; bez podglądu 36/50 (4.31 nieprzejrzanych ruchów/epizod); pauza po KAŻDEJ akcji chwytaka 37/50 (13.82 pauz/epizod — za dużo kontroli też szkodzi);
  - cele w układzie kołnierza nadgarstka zamiast palców: 37/50 vs 39/50 (3.42 porażek planowania/epizod);
  - programy (30 przypadków): pełny 30/30 (46.2 wywołań modelu/epizod); bez programów 19/30 (66.0 wywołań); "code as policy" (jeden program bez pętli z modelem) 20/30 (71.8).
  - Czas (sek. 6.5): Auriga 18.8 min/epizod, 47.5 wywołań => ~24 s na wywołanie (MOJE wyliczenie); PyRUA-Lean 12.7 min, 25.7 wywołań. Tokeny wejściowe 5.63 mln/epizod (85.4% z cache).
  - Porażki RoboCasa365 (67): 23 wyczerpanie 100 zapytań, 44 model "przestał działać" na kilka tur.
- RoboColosseum 2611.02497 [PEŁNY częściowo]: agenci frontier = GPT-6 Astra, Claude Opus 5.5, Grok 4.7 (bez Gemini). SO-101: akcje 6-D pozycji stawów, 1 kamera zewnętrzna + 1 nadgarstkowa (Tabela 1); jak agenci korzystają z interfejsu — nieopisane w przeczytanej części. Tekst: Claude Opus 5.5 prowadzi na SO-101 w metryce DCR (wartości tylko na Rys. 3). Open Track (901 sparowanych porównań agent vs VLA): agent lepszy 394, VLA 265, remis 242; średnia przewaga agentów +5.3 pkt postępu; Claude Opus 5.5 +12.1, GPT-6 Astra +11.0, Grok 4.7 −7.5. Ogólnie: "no evaluated system exceeds 13% success in any category"; sukces spada z 30.7% (zadania łatwe 1–4) do 0.4% (trudne 9–10). Opóźnień NIE podano.
- All-Angles Bench 2504.15280 (2025, STARSZE) [ABS]: 27 MLLM (m.in. Claude-3.7-Sonnet, GPT-4o, Gemini-2.0-Flash), 6 zadań wielowidokowych; duża luka do ludzi; najsłabsze: korespondencja między widokami przy częściowym zasłonięciu i szacowanie pozy kamery.
- MindCube 2506.21458 (2025) [ABS]: VLM "near-random" w budowaniu modelu sceny z kilku widoków; trening "map-then-reason" 37.8% -> 57.8% (+RL 61.3%) — to trening, ale sugeruje rusztowanie "najpierw mapa, potem rozumowanie".
- SpatialVLM 2401.12168 (2024) [ABS]: VLM słabe w ilościowych relacjach 3D (odległości, rozmiary).
- Molmo 2409.17146 (2024) [ABS]: zbiór PixMo z danymi do wskazywania 2D; Molmo-72B > Claude 3.5 Sonnet na benchmarkach akademickich.
- ALRM 2601.19510 [ABS+SNIPPET]: Claude-4.1-Opus najlepszy zamknięty model (TaP 93.5%, CaP 92.6% wg snippetu).
- OpenRUA 2610.02459 [ABS]: Claude Opus 5 w Claude Code + ROS 2: 99.0% CaP-Bench, 87.0% LIBERO-PRO. UWAGA: inne zadania/dostęp niż LIBERO-10 (2610.30051), gdzie Opus 5 przez move_to miał 6–12% — nieporównywalne wprost, ale kierunek zgodny: tryb "pisz kod" >> tryb "podaj następną pozę".

---
# SYNTEZA

## 0. Najważniejsze (krótko)
1. Ogólne modele frontier już RZECZYWIŚCIE sterują ramionami zero-shot, ale wynik zależy bardziej od rusztowania (harnessu) niż od modelu. Ten sam GPT-6 Astra: 22.5% -> 57.7% (RoboDojo, Auriga); ten sam GPT-6.1 Sol na SO-101: 35% (bezpośrednie wywołania ruchu) -> 67% (kod + segmentacja + IK) -> 85% (+ wyuczona polityka do chwytania) (SO-101 Bench).
2. Semantyka prawie nigdy nie jest problemem (zły wybór obiektu: 0.2% błędów akcji w AgentRoboCritic; 0 z 16 realnych porażek w SO-101 Bench). Problemem jest geometria metryczna i kontakt: chwyt chybiony o milimetry, wyrównanie, potrącenia.
3. Claude na tle innych (stan 10–12.2026): LIBERO-10 z move_to — Claude Opus 5.5 33% (high) vs GPT-6 Astra 44%, Gemini-4 Argon 43%; Opus 5 tylko 6–12%. AA-Robotics (prawdziwe ramię, agent kodujący): Opus 5.5 ~48.8, Fable 5.1 ~46.3 vs GPT-6 Astra ~69.4 [SNIPPET]. RoboColosseum (w tym SO-101, prawdziwe roboty): Opus 5.5 najlepszy agent (+12.1 pkt postępu vs VLA), prowadzi na SO-101 w DCR. Claude Fable 5.2 jako krytyk (ocena, czy akcja się udała): 78.25% trafności, prawie jak GPT-6 Astra 79.25%.
4. Charakterystyczny sygnał dla Claude: w LIBERO-10 88–91% notatek "po fakcie" Claude wspomina, że ruch nie dotarł do celu (Gemini 16%, Astra 42%). Ruch osiągnięty to średnio 64–72% zadanego dla wszystkich modeli. Hipoteza: Claude gorzej kompensuje rozjazd "zadane vs osiągnięte".
5. Opóźnienie: rząd sekund–dziesiątek sekund na wywołanie (Auriga ~24 s/wywołanie wyliczone; SO-101 Bench mediana epizodu agenta 196.6 s vs 37.5 s polityki). Benchmarki symulacyjne pauzują świat podczas myślenia — na prawdziwym robocie ta przerwa jest realna.
6. Więcej rozumowania zwykle pomaga (Opus 5.5: 9% -> 18% -> 33%), ale nie zawsze (Opus 5: 10% -> 12% -> 6%).

## 1. Podejścia według poziomu interfejsu

| Poziom | Co model wypisuje | Najlepsze liczby, które znalazłem | Opóźnienie | Uwagi |
|---|---|---|---|---|
| (a) niski: stawy / delty co krok | kąty stawów lub małe przesunięcia | EmbodiedBench (2025, dyskretna poza 7D, z ramkami YOLO): GPT-4o 28.9%, Claude-3.5-Sonnet 25.4% [PEŁNY]. AgentRoboCritic: GPT-6 Astra "low-level numerical actions", 7%–98% zależnie od benchmarku (RoboDojo 22%, LIBERO-MAX 98%) [PEŁNY]. RoboColosseum SO-101: interfejs 6-D pozycji stawów; Opus 5.5 prowadzi w DCR, ale ogólnie żaden system >13% sukcesu w żadnej kategorii [PEŁNY częściowo]. | 1 wywołanie na krok, sekundy na krok | Model sam musi "w głowie" robić kinematykę; czysto stawowy interfejs bez IK — czystych pomiarów z modelami frontier NIE ZNALAZŁEM poza RoboColosseum (bez liczb w tekście). |
| (b) cele końcówki + IK / tool calls | (x,y,z, orientacja, chwytak) do narzędzia | LIBERO-10: Opus 5.5 9/18/33%, Opus 5 10/12/6%, GPT-6 Astra 28/38/44%, Gemini-4 Argon 34/38/43% [PEŁNY]. SO-101 Bench "direct tool calls" GPT-6.1 Sol 35% [PEŁNY]. Auriga referencyjny RoboProbe 22.5% [PEŁNY]. ALRM Tool-as-Policy Claude-4.1-Opus 93.5% (proste zadania sym., [SNIPPET]). | ~11 akcji 20 Hz na wywołanie (LIBERO-10); limit 80 wywołań | IK/sterownik zdejmuje kinematykę, ale nie zdejmuje problemu: skąd wziąć metryczne (x,y,z) z obrazu. |
| (c) generowanie kodu | program Pythona używający percepcji, IK, pętli | SO-101 Bench PyRUA-Lean (SAM3 + lokalizacja 3D + IK) 67% [PEŁNY]. Auriga: programy 30/30 vs bez programów 19/30 vs jednorazowy "code as policy" 20/30 [PEŁNY]. OpenRUA: Claude Opus 5 w Claude Code + ROS 2: 99.0% CaP-Bench, 87.0% LIBERO-PRO [ABS]. FAEA: Claude Agent SDK z UPRZYWILEJOWANYM stanem 84.9% LIBERO [ABS]. Klasyka: Code as Policies, ProgPrompt, Instruct2Act [ABS, bez liczb]. | mniej wywołań (Auriga 46.2 vs 66.0) | Najlepszy tryb dla Claude wg dostępnych danych. Ryzyko: program "kończy się normalnie" mimo nieudanego ruchu (Auriga). |
| (d) wyjścia przestrzenne: punkty, mapy, ograniczenia | piksel/punkt kluczowy/mapa wartości/funkcja kosztu; geometrię liczy reszta systemu | Point-Bench: GR-ER 1.5 71.6, Gemini 2.5 Pro 62.7, GPT-5 43.6; Where2Place 59.0 / 37.0 / 37.0; RoboSpatial-Pointing 31.1 / 8.3 / 19.0 (Tab. 19, 2510.03342) [PEŁNY]. RoboPoint: +21.8% trafności punktów vs GPT-4o i PIVOT, +30.5% sukcesu [ABS]. VoxPoser, MOKA, PIVOT, ReKep — [ABS], liczby sukcesu nieczytane. Claude na Point-Bench / Where2Place — NIE ZNALAZŁEM. | 1 wywołanie na punkt; PIVOT kilka iteracji | Ogólne modele dobrze odpowiadają na pytania o scenę (QA), słabo wskazują piksele. Wyspecjalizowany wskaźnik (Gemini Robotics-ER, Molmo, RoboPoint) jako narzędzie to najtańsza poprawa. |
| (e) LLM wolny planista + szybki kontroler | następny krok / podzadanie; VLA lub klasyczny kontroler wykonuje | SO-101 Bench: Sol + Galaxea 0.5 85% (real 64%) vs sama Galaxea 53% [PEŁNY]. Gemini Robotics 1.5: orkiestrator GR-ER 1.5 błędy łącznie 22% vs Gemini 2.5 Flash 44.5%; agent ~80% progress vs sama VLA ~44% [PEŁNY]. Next-Manip: klasyfikator decyduje kiedy wołać agenta [ABS]. SayCan, Hi Robot [ABS]. | szybka pętla w kontrolerze | Wymaga wytrenowanej polityki dla SO-101 (np. ACT/SmolVLA/GR00T na LeRobot) — na SO-101 po dostrojeniu GR00T N1.7 SR 82.4% (RoboColosseum Tab. 2). |

## 2. Benchmarki porównujące ogólne modele (z wersjami; wersje zmieniają się co kilka miesięcy)

| Benchmark | Co mierzy | Modele i liczby | Claude? | Głębokość |
|---|---|---|---|---|
| Tabela 19 w Gemini Robotics 1.5 (2510.03342, X.2025) | 15 benchmarków ER (ERQA, Point-Bench, Where2Place, BLINK, RoboSpatial, VSI-Bench…) | ERQA: GPT-5 59.0, Gemini 2.5 Pro 56.0, GR-ER 1.5 54.8; Point-Bench 43.6 / 62.7 / 71.6; Overall 60.6 / 59.3 / 62.8 | NIE | [PEŁNY] |
| Gemini Robotics-ER 1.6 (blog 14.04.2026) | j.w. | "significant improvement" vs ER 1.5 i Gemini 3.0 Flash | ? | [SNIPPET] |
| EmbodiedBench (2502.09560, II.2025) | 4 środowiska; EB-Manipulation niski poziom | Manip: GPT-4o 28.9, Claude-3.5-Sonnet 25.4, Gemini-1.5-Pro 21.1 | TAK (3.5 Sonnet) | [PEŁNY] |
| All-Angles Bench (2504.15280, 2025) | rozumienie wielu widoków | luka do ludzi; słabe korespondencje i poza kamery | TAK (3.7 Sonnet), liczb nie czytałem | [ABS] |
| LIBERO-10 frontier (2610.30051, X.2026) | sterowanie end-effectorem przez tool calls, 2 kamery | Astra 44, Argon 43, Sol 33, Opus 5.5 33, Opus 5 6–12, Luna 0 | TAK | [PEŁNY] |
| AA-Robotics v0.1 (Artificial Analysis, X–XI.2026) | prawdziwe ramię Hiwonder NexArm, 4 kamery, agent kodujący, 8 zadań | Astra 69.4, Sol 64.6, Argon 55.3, Opus 5.5 48.8, Fable 5.1 46.3 (przypisanie kolumn wnioskowane); później GPT-6.2 Astra ~79 | TAK | [SNIPPET]; strona zablokowana |
| RoboColosseum (2611.02497, XI.2026) | rozproszone realne testy parami, 4 ciała w tym SO-101 | agent vs VLA: Opus 5.5 +12.1, Astra +11.0, Grok 4.7 −7.5; Opus 5.5 prowadzi na SO-101 (DCR) | TAK | [PEŁNY częściowo] |
| AgentRoboCritic (2611.26613, XI.2026) | analiza akcji + modele jako krytycy | krytyk: Astra 79.25, Fable 5.2 78.25, Sol 74.50 (outcome acc) | TAK (jako krytyk) | [PEŁNY częściowo] |
| SO-101 Bench (2610.36420, X.2026) | sym. bliźniak SO-101, zadania przestrzenne | Sol 83.2 (z polityką chwytu), Argon 77%, DeepSeek 65% (hand-off) | NIE | [PEŁNY] |
| Mind2Act World (2611.26444) | Mind / Act / połączenie | najlepszy agent 52.7 / 39.0 / 12.0 | ? | [ABS] |
| LLM4Robot-Bench (2610.34527) | kontakt i siła, sim+real | Astra real 80.0 / 47.6 / 0.0 (L1/L2/L3) | NIE | [ABS] |
| RoboDojo (wg Auriga) | leaderboard agentów i VLA | Auriga 57.74 SR; najlepsza VLA 34.97 | ? (tylko Astra w tekście) | [PEŁNY częściowo] |
| ALRM (2601.19510) | 56 zadań sym., CaP/TaP | Claude-4.1-Opus top zamknięty (93.5 / 92.6) | TAK | [ABS+SNIPPET] |
| VLABench, Where2Place / BLINK z Claude, ERQA z Claude | — | NIE ZNALAZŁEM (nie szukałem osobno VLABench) | — | — |

## 3. Znane tryby porażek (z dowodami)
- Metryczna geometria / głębia z obrazu: ogólne modele słabo wskazują piksele (Point-Bench GPT-5 43.6 vs 71.6 wyspecjalizowany); bez narzędzi geometrii Auriga 30/50 vs 46/50, utrzymane pierwsze chwyty 65.3% vs pełny; "misses a grasp by a few millimeters" (Auriga); SpatialVLM: słabe odległości/rozmiary [ABS].
- Układy odniesienia (lewo/prawo, ego vs świat vs obiekt): RoboSpatial [ABS] — modele nie rozróżniają perspektyw; RoboSpatial-Pointing GPT-5 19.0, Gemini 2.5 Pro 8.3 [PEŁNY]. Bezpośrednich pomiarów "pomyłek lewo/prawo" u Claude — NIE ZNALAZŁEM.
- Wiele kamer: dodanie historii obrazów nie pomaga (EmbodiedBench); All-Angles Bench — słaba korespondencja między widokami i poza kamery; MindCube — prawie losowo. LIBERO-10 wymaga "cross-check both camera views". Pomiarów 1 vs 2 vs 3 kamer dla modeli frontier w sterowaniu — NIE ZNALAZŁEM.
- Rozjazd "zadane vs osiągnięte": LIBERO-10 64–72% zadanego przemieszczenia; Claude 88–91% notatek o nieosiągnięciu celu.
- Chwyt i kontakt: chwyt najczęstszym błędem w 9/10 benchmarków (AgentRoboCritic), 9.5% akcji z pustym chwytakiem; LLM4Robot-Bench L3 0%; Mind2Act "struggles with sustained contact"; SO-101 Bench: bezpośrednie wywołania 0/12 na 4 obiektach; potrącanie lekkiego pojemnika (5 z 16 realnych porażek).
- Halucynowany / błędnie oceniony sukces: LIBERO-10 — 287 z 1400 porażek zakończonych "done"; Auriga — kod kończy się "normalnie" mimo nieudanego ruchu; krytycy (nawet najlepsi) mylą się w ~21–22% ocen wyniku, a bez podanej intencji trafność spada do ~25%.
- Kumulacja błędów bez pętli: epizody z 1–2 lokalnymi błędami 40.3% sukcesu vs 75.1% bez błędów; tylko 57.7% błędów naprawionych do końca epizodu; Alignment ~1/3 naprawialności (AgentRoboCritic).
- Opóźnienie i budżet: SO-101 Bench 196.6 s vs 37.5 s mediany epizodu; Auriga 18.8 min / 47.5 wywołań; 237 porażek LIBERO-10 przez limity wywołań/budżetu/błędy API; AA-Robotics: Fable 5.2 ~4x więcej komend niż GPT-6.2 Astra na zadaniu z pudełkiem [SNIPPET]. Koszt tokenów obrazów (robot_MCP).
- "Zawieszenie się" modelu: Auriga — 44 z 67 porażek RoboCasa: model przestał działać na kilka tur; LIBERO-10 — 681 razy give_up.

## 4. Co pomaga (z liczbami)
| Interwencja | Efekt | Źródło |
|---|---|---|
| Ramki detekcji z numerami (marki) | GPT-4o 27.1 -> 39.6%; Claude-3.5-Sonnet 29.2 -> 37.5% | EmbodiedBench [PEŁNY] |
| Narzędzia geometrii 3D / triangulacja | bez narzędzi geometrii 30/50; bez samej triangulacji 40/50; pełny 46/50 | Auriga Tab. 6 [PEŁNY] |
| Kod + SAM3 + lokalizacja 3D + IK zamiast ruchów przez tool calls | 35% -> 67% | SO-101 Bench [PEŁNY] |
| Oddanie chwytania wyuczonej polityce | 67% -> 85% (sim), 64% real | SO-101 Bench [PEŁNY] |
| Wieloetapowe programy w pętli z modelem (nie jednorazowy kod) | 19-20/30 -> 30/30, mniej wywołań | Auriga Tab. 10 [PEŁNY] |
| Podgląd trajektorii przed ruchem | 36/50 -> 42/50 | Auriga Tab. 8 [PEŁNY] |
| Przegląd prześwitu / stop przy rozbieżności | 31 -> 36 / 34 -> 36 (na 50) | Auriga Tab. 7 [PEŁNY] |
| Cel w układzie palców, nie kołnierza | 37 -> 39 /50 | Auriga Tab. 9 [PEŁNY] |
| Krytyk z podaną intencją akcji | trafność 24.5% -> 71.25% (overall) | AgentRoboCritic Tab. 1 [PEŁNY] |
| Specjalizowany orkiestrator ER zamiast ogólnego | łączne błędy 44.5% -> 22% | GR 1.5 Tab. 1 [PEŁNY] |
| Wyższy wysiłek rozumowania | Opus 5.5 9 -> 33%; Astra 28 -> 44%; Opus 5 bez poprawy | LIBERO-10 [PEŁNY] |
| Wizualne przykłady w kontekście | Claude-3.5-Sonnet +16.7 pkt | EmbodiedBench [PEŁNY] |
| Wyspecjalizowany model wskazujący (zamiast ogólnego VLM) | +21.8% trafności, +30.5% sukcesu | RoboPoint [ABS] |
| Uprzywilejowany stan (pozycje obiektów podane) | 22.5% -> 76.2% (Astra); FAEA 84.9% LIBERO | Auriga, FAEA — pokazuje sufit, gdy percepcja jest rozwiązana |
| Historia obrazów (2 poprzednie klatki) | brak poprawy | EmbodiedBench |
| Zbyt częste pauzy kontrolne | 42 -> 37 /50 | Auriga |
| Siatki/osie na obrazie, Set-of-Mark w sterowaniu ramieniem, liczby | NIE ZNALAZŁEM konkretnych liczb dla sterowania (SoM tylko dla groundingu RefCOCOg; PIVOT/MOKA liczby nieczytane) | — |

## 5. Tanie ramiona (SO-100/101, Koch, LeRobot), MCP
- Artykuły: SO-101 Bench (2610.36420) — sym. bliźniak SO-101, LLM-agenty (bez Claude), ranking sim = ranking real [PEŁNY]; RoboColosseum (2611.02497) — Claude Opus 5.5 na prawdziwych SO-101, prowadzi w DCR [PEŁNY częściowo]; VLA-REPLICA (2605.20774) — tani benchmark realny, ale tylko VLA [ABS].
- Kod / hobby: IliaLarchenko/robot_MCP (MCP dla SO-ARM100/101; Claude 3.7 Sonnet "the best", GPT "not so good"; opinia bez liczb; wideo) [README]; titansage02/so101-mcp (Claude Desktop, nagrywanie/odtwarzanie) [SNIPPET]; lerobot-mcp (PyPI, interfejs do CLI LeRobot, nie sterowanie) [SNIPPET].
- Benchmark przemysłowy: AA-Robotics v0.1 — NIE SO-101, tylko Hiwonder NexArm (6 osi), 4 kamery, agent kodujący przez HTTP [SNIPPET].
- Koch: NIE ZNALAZŁEM raportów LLM sterujących Koch. Dokumentacji LeRobot nie czytałem w tym przebiegu.
- Zablokowane / nieczytane: x.com (tylko snippety), artificialanalysis.ai (DNS zablokowany), groundtruth.day (DNS zablokowany); news.ycombinator.com nie próbowałem.

## 6. Hipotezy: co prawdopodobnie ograniczało frontier LLM sterujący SO-101 z 3 kamerami + najtańszy test
(Test w symulacji = MuJoCo z modelem SO-ARM100/SO-101 — np. MuJoCo Menagerie lub model z LeRobot; istnienia konkretnego pliku w tym przebiegu NIE SPRAWDZAŁEM. Alternatywa: bliźniak Isaac Lab z SO-101 Bench, jeśli kod opublikowany — nie sprawdzałem.)

H1. Zbyt niski interfejs (kąty serw / znormalizowane jednostki LeRobot zamiast celów w metrach przez IK).
- Dowody: SO-101 Bench 35% -> 67% -> 85% przy zmianie interfejsu dla tego samego modelu; Auriga 22.5% -> 57.7%; EmbodiedBench: niski poziom ~25–29% vs wysoki (EB-ALFRED, Claude-3.5-Sonnet) ~64–68% [SNIPPET, cytat z 2601.20334]; robot_MCP: jednostki znormalizowane LeRobot, mapowanie na stopnie zmienia się po rekalibracji.
- Najtańszy test: w MuJoCo to samo zadanie (podnieś kostkę, połóż na znaczniku), 3 warianty narzędzi: (A) delty stawów, (B) move_to(x,y,z,chwytak) przez IK, (C) pisanie kodu z IK + detektorem; po 10–20 epizodów na wariant i model. Mierzyć sukces i liczbę wywołań.

H2. Brak metrycznej lokalizacji 3D z obrazów RGB (głębia z monokularu, piksele -> układ robota).
- Dowody: Point-Bench ogólne modele 43.6–62.7 vs 71.6 wyspecjalizowany; Auriga bez narzędzi geometrii 30/50 vs 46/50; dominacja błędów chwytu "o milimetry"; Claude na benchmarkach wskazywania — brak danych (NIE ZNALAZŁEM).
- Najtańszy test (bez ruchu robota): w symulacji wygenerować 50 scen, z 3 kamer poprosić model o (x,y,z) obiektu w układzie bazy; porównać z prawdą (błąd w mm). Druga gałąź: model podaje tylko piksel, a narzędzie liczy promień kamery ∩ płaszczyzna stołu (skalibrowana kamera). Na realnym SO-101: te same pytania na statycznych zdjęciach z linijką.

H3. Kłopot z fuzją 3 kamer i układami odniesienia (lewo/prawo, który widok co pokazuje).
- Dowody: All-Angles Bench (słaba korespondencja i poza kamery, z Claude-3.7 w teście); EmbodiedBench — więcej obrazów nie pomaga; MindCube ~losowo; RoboSpatial — mylenie perspektyw.
- Najtańszy test: w teście H2 ablacja 1 / 2 / 3 kamery + wariant z narysowanymi osiami układu robota i podpisem kamery na obrazie; plus 30 pytań "czy obiekt A jest na lewo od B z perspektywy robota" — pomiar spójności między widokami.

H4. Rozjazd "zadane vs osiągnięte" (serwa pozycyjne pod obciążeniem, grawitacja, luz, kolizje) i model tego nie koryguje.
- Dowody: LIBERO-10: osiągane 64–72% zadanego ruchu; Claude Opus 5/5.5 wspomina nieosiągnięcie celu w 88–91% notatek (Gemini 16%); SO-101 Bench — offsety serw różnią się między egzemplarzami.
- Najtańszy test: (1) bez LLM — na realnym SO-101 wysłać 20 losowych póz i odczytać pozycje z enkoderów serw (błąd na staw); (2) w sim — dodać do odpowiedzi narzędzia "zadane vs osiągnięte" i sprawdzić, czy sukces rośnie; porównać z włączonym sztucznym błędem śledzenia.

H5. Chwyt i kontakt: brak czucia siły, chwytak binarny/otwarta pętla, brak weryfikacji chwytu.
- Dowody: chwyt najczęstszym błędem (AgentRoboCritic), 9.5% akcji z pustym chwytakiem; SO-101 Bench bezpośrednie wywołania 0/12 na 4 obiektach; LLM4Robot-Bench 0% na L3; oddanie chwytu polityce +18 pkt.
- Najtańszy test: w sim porównać chwyt planowany przez LLM vs skryptowy prymityw grasp(obiekt) (z detekcją); logować odsetek utrzymanych chwytów. Na real: dodać do narzędzia odczyt pozycji/prądu serwa chwytaka ("zamknięty na pustym") i zmierzyć, ile chybionych chwytów model wykrywa.

H6. Brak zamkniętej weryfikacji + halucynowany sukces.
- Dowody: LIBERO-10 — 287/1400 porażek zakończonych "done"; Auriga — kod kończy się "normalnie" po nieudanym ruchu; najlepsze modele jako krytycy ~78–79% trafności, bez intencji ~25%.
- Najtańszy test: w sim zestawić każde "gotowe" z prawdą (odsetek fałszywych sukcesów); potem dodać obowiązkowe sprawdzenie: osobne wywołanie krytyka z deklarowaną intencją i obrazami przed/po (+ odczyt stanu chwytaka). Porównać odsetek fałszywych sukcesów i końcowy sukces.

H7. Opóźnienie, liczba kroków i budżet (sekundy-dziesiątki sekund na wywołanie, 3 obrazy na wywołanie, małe kroki).
- Dowody: SO-101 Bench 196.6 s vs 37.5 s; Auriga ~24 s/wywołanie (wyliczone), 47.5 wywołań; LIBERO-10: 237 porażek przez limity/budżet; AA-Robotics: Fable 5.2 ~4x więcej komend niż GPT-6.2 Astra [SNIPPET]; robot_MCP: obrazy drogo w tokenach.
- Najtańszy test: z istniejących logów testu (gdy przyjdą) policzyć: czas na wywołanie, liczba wywołań do sukcesu/porażki, rozmiar kroku. W sim porównać politykę "małe kroki" vs "duże ruchy + weryfikacja" przy stałym budżecie wywołań; sprawdzić, czy zmniejszenie obrazów (np. 512 px, 1–2 kamery) zmienia sukces.

H8. Ustawienia modelu: poziom rozumowania/myślenia i różnice między wersjami.
- Dowody: Opus 5.5 9% -> 18% -> 33% wraz z wysiłkiem; Opus 5 nie korzysta (12% -> 6%); w AA-Robotics Opus 5.5 ~48.8 vs Fable 5.1 ~46.3 [SNIPPET]; Fable 5.2 dobry krytyk (78.25%).
- Najtańszy test: w sim to samo zadanie przy 2–3 ustawieniach budżetu myślenia dla obu modeli (Fable 5.2, Opus 5.5), 10 epizodów każde; zapisać sukces, koszt, czas.

Kolejność najtańszych kroków: H2/H3 (statyczne zdjęcia, zero ruchu) -> H4(1) (enkodery, bez LLM) -> H1/H6/H8 w MuJoCo -> H5/H7 na realnym ramieniu dopiero po poprawkach.

## 7. Ograniczenia tego przeglądu
- ~30 wywołań; wiele źródeł 2026 tylko w części [PEŁNY częściowo] lub [ABS]. Liczby AA-Robotics tylko ze snippetów (rozbieżne między źródłami).
- Nazwy modeli w źródłach (GPT-6 Astra, Gemini-4 Argon, Claude Opus 5.5, Fable 5.x) to wersje z X–XII.2026; wyniki starzeją się w ciągu miesięcy.
- Nie czytałem: VLABench, liczb sukcesu PIVOT/MOKA/VoxPoser/ReKep, dokumentacji LeRobot, wideo robot_MCP, ERQA z Claude.

## Źródła (linki)
- https://arxiv.org/abs/2510.03342 (Gemini Robotics 1.5) ; https://arxiv.org/abs/2503.20020 (Gemini Robotics)
- https://arxiv.org/abs/2502.09560 (EmbodiedBench)
- https://arxiv.org/abs/2610.30051 (LIBERO-10 frontier) ; https://arxiv.org/abs/2611.26613 (AgentRoboCritic) ; https://arxiv.org/abs/2611.01112 (Auriga)
- https://arxiv.org/abs/2610.36420 (SO-101 Bench) ; https://arxiv.org/abs/2611.02497 (RoboColosseum) ; https://arxiv.org/abs/2610.02459 (OpenRUA)
- https://arxiv.org/abs/2601.20334 (FAEA) ; https://arxiv.org/abs/2601.19510 (ALRM) ; https://arxiv.org/abs/2610.34527 (LLM4Robot-Bench) ; https://arxiv.org/abs/2611.26444 (Mind2Act World) ; https://arxiv.org/abs/2610.27039 ; https://arxiv.org/abs/2610.34649 ; https://arxiv.org/abs/2611.32533 ; https://arxiv.org/abs/2605.20774
- https://arxiv.org/abs/2504.15280 (All-Angles) ; https://arxiv.org/abs/2506.21458 (MindCube) ; https://arxiv.org/abs/2401.12168 (SpatialVLM) ; https://arxiv.org/abs/2409.17146 (Molmo) ; https://arxiv.org/abs/2411.16537 (RoboSpatial)
- Klasyka: 2204.01691, 2209.07753, 2209.11302, 2305.11176, 2307.05973, 2310.11604, 2310.11441, 2402.07872, 2403.03174, 2406.10721, 2409.01652, 2502.19417
- https://github.com/IliaLarchenko/robot_MCP ; https://lobehub.com/en/mcp/titansage02-so101-mcp ; https://pypi.org/project/lerobot-mcp/
- AA-Robotics (zablokowane, tylko snippety): https://artificialanalysis.ai/articles/aa-robotics ; https://cryptobriefing.com/gpt-6-2-astra-tops-aa-robotics-benchmark/
- Gemini Robotics-ER 1.6 (snippet): https://deepmind.google/blog/gemini-robotics-er-1-6
