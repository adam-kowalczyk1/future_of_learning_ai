# Analiza testu użytkownika: Opus 5.5 i Fable 5.2 sterują SO-101 (2026-12-08)

Źródło: raport agenta użytkownika, gałąź `raport-llm-so101`, plik `to_human/RAPORT_LLM_SO101.md` (+ `llm_so101/historia.jsonl`, `statystyki.json`, kod, 12 klatek). Etykiety raportu: [H] dziennik, [S] transkrypt sesji, [K] kod, [W] wrażenie. Poniżej tylko streszczenie i przypisanie do hipotez z `research_notes/Sterowanie ramieniem przez modele językowe/literatura_ogolna.md` (H1–H8).

## Układ (skrót)
- SO-101 follower, 6× STS3215, bez lidera; LeRobot tylko jako sterownik magistrali; 30 Hz interpolacja; ~15,8°/s; chwytak 15% momentu; zatrzymanie przy oporze; kompensacja ugięcia.
- Kamery: iPhone z góry (wycinek 760×1080 → model), nadgarstek 800×500, „z boku” (MacBook na końcu maty) 800×450; JPEG 78; bez nakładek; jedna klatka na krok. Epizody A–G: 2 kamery; H–Q: 3.
- Interfejs: JSON wymuszony schematem; akcje `move_xyz` (mm w układzie podstawy + pochylenie; IK modelu nominalnego, błąd 1–3 cm), `move_joints`, `gripper`, `look`, `rest`, `done`. Bez narzędzi, bez detektora, bez kalibracji kamera–stół (funkcje ArUco w kodzie nieużywane). Model sam przelicza piksele na mm.
- Pętla: jedno wywołanie = jedna akcja; cała historia z obrazami w kontekście; Claude Code CLI (subskrypcja), Opus `medium`, Fable `high`/`max`.

## Wyniki (małe mianowniki, warunki niekontrolowane)
- Opus 5.5 (medium, 2 kamery): rolka przeniesiona 1/1 (z 2 prób, 1 przerwana przez magistralę); płytki — chwyt 0/5, napis 0/4 prób (żadna nie skończyła się z winy modelu).
- Fable 5.2 (high, 3 kamery, podpowiedź „pchaj”): napis OPUS 1/2 (32 min, 114 wywołań, 94 ruchy, 16,68 $ wg cennika API); bokserki 0/5 (tkanina: chwyt 3/8).
- Tempo 16–19 s na krok (3–4 kroki/min); mediana opóźnienia wywołania 4–8 s (high/medium), maks. 115 s; `max`: 375 s pierwsza tura → przekroczenie limitu, 0 akcji.
- Koszt na wywołanie 0,10–0,15 $ i rośnie z długością epizodu (pełna historia obrazów w kontekście).
- 0 błędów formatu na 260 odpowiedzi; 0 przypadków fałszywego „zrobione”; 0 pomyłek obiektu; 0 pomyłek lewo/prawo (niesystematycznie).
- Sprzęt i sterownik: błędy magistrali, odskok ramienia po uszkodzonym odczycie (naprawione podwójnym odczytem), czarny obraz kamery, utrata kamer pod obciążeniem komputera.
- Bezpieczeństwo ludzi: brak czujnika; model sam wstrzymywał ruch, gdy widział człowieka lub dziecko (17 z 66 tur w Q to czekanie).

## Przypisanie do hipotez H1–H8 [WNIOSEK]
| Hipoteza | Stan po teście |
|---|---|
| H1 interfejs za niski | częściowo: był `move_xyz` z IK (dobrze), ale przeliczenie piksel → mm robił model; brak narzędzia „wskaż piksel” |
| H2 brak metrycznego 3D z obrazu | **potwierdzona jako główne wąskie gardło** (błędy głębi ~2,5 cm, wysokości maty, skali piksel → mm; zasłanianie przez nadgarstek przy chwycie) |
| H3 łączenie 3 kamer, lewo/prawo | nie zaobserwowano; trzecia kamera stała się głównym źródłem wysokości (wzmianki 28/114 tur) |
| H4 rozjazd zadane vs osiągnięte | tak: model nominalny 1–3 cm, wysokość maty 11–18 mm zamiast 0, ugięcie serw |
| H5 chwyt i kontakt | **potwierdzona**: płaska płytka 0/5, tkanina 3/8; zamknięcie szczęk to jeden krok bez korekty |
| H6 fałszywe „zrobione” | nie zaobserwowano (zgodne z literaturą: Claude często sam zgłasza niedojście) |
| H7 czas i budżet | koszt i czas tak (3–4 kroki/min, 5–17 $ na zadanie); zadań dynamicznych nie było |
| H8 tryb myślenia i wersja | niekontrolowane; `max` niepraktyczny przy limicie 300 s; Opus tylko `medium` (literatura: Opus 5.5 na LIBERO-10 9% → 33% od low do high) |

## Porównanie modeli
Z tych danych nie da się powiedzieć, który model steruje lepiej (zgodnie z raportem): różne kamery, tryb myślenia, podpowiedzi, granica blatu, wersja sterownika, zadania. Potrzebny test w identycznych warunkach.
