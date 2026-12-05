<!--
JAK TEGO UŻYĆ (dla człowieka; tej ramki nie trzeba wklejać):
1. W katalogu repozytorium na swoim komputerze:  git fetch origin main-h49min && git checkout main-h49min && git pull
   (bez repozytorium: git clone https://github.com/adam-kowalczyk1/future_of_learning_ai.git && cd future_of_learning_ai && git checkout main-h49min)
2. Uruchom tam Claude Code. Skill `pomiar-adaptacji-robota` wczyta się sam z `.claude/skills/` — sprawdź poleceniem /skills.
3. Wklej wszystko poniżej linii jako pierwszą wiadomość (opcjonalnie z `/loop` na początku, jeśli agent ma pracować długo sam).
4. Inny eksperyment niż E2 (np. E1): zmień jedną linię „EKSPERYMENT”.
-->

Pracujesz w repozytorium `future_of_learning_ai` na moim komputerze. To projekt badawczy o przyszłości uczenia robotów (w tym modeli VLA). Przegląd literatury jest zrobiony i wskazał jedną lukę wspólną dla naszych tez: **nikt nie mierzy, ile prawdziwych prób potrzebuje robot po zmianie (nowe zadanie, uszkodzenie, zużycie) w porównaniu z uczniem bez danego mechanizmu, przy tym samym budżecie i z kosztem zapłaconym z góry.** Twoje zadanie: wykonać ten pomiar rzetelnie, w symulacji.

EKSPERYMENT: **E2** — czy szybka pętla licząca przed opóźnieniem (jak w serwie) daje przewagę, której nie daje ta sama pętla za opóźnieniem ani jeden model tej samej wielkości. Dwie niezależne syntezy literatury postawiły go na pierwszym miejscu: rozstrzyga, jak czytać wszystkie wcześniejsze wyniki z regulatorem, i jest pierwszym testem tezy o dwóch współpracujących modelach. Projekt jest w skillu (`eksperymenty.md`, sekcja „Kolejność” i E2). Następny w kolejce jest E1 (powrót do sprawności po usterce); kolejne eksperymenty tylko po mojej zgodzie.

**Jak pracujesz**
1. Użyj skilla `pomiar-adaptacji-robota` i idź jego listą kroków od początku do końca: bramka nowości, testy, plan w `plans/E2.json`, walidacja planu skryptem aż do „PLAN OK”, kod i testy, pilot, prerejestracja, bieg, analiza, wpisy, raport.
2. Najpierw przeczytaj: `PROTOCOL.md` (końcowe aktualizacje v5–v7), `research-state.yaml` (`zasady_lokalne`, `nastepny_krok`), w `reports/Tani trening robotów mapa i tezy.md` sekcję „Poprawki po audycie” i karty tez, `research_notes/Pytania integracja i myślenie/PLAN.md` i oba pliki `co_juz_istnieje_*.md` w tym samym katalogu.
3. Rozpoznaj sprzęt (procesor, RAM, czy działa MPS lub CUDA, wersje Pythona i torch) i zapisz go jako „Aktualizacja v8 — pomiary lokalne” w `PROTOCOL.md`. Limity: RAM ≤ 75%, pamięć karty ≤ 85%.
4. Środowisko: `python3 -m venv .venv` (jeśli go nie ma), `.venv/bin/pip install -r requirements.txt`, `bash scripts/fetch_data.sh` (potrzebny model SO-ARM100), `.venv/bin/python -m pytest -q` — wszystko musi przejść.

**Gałąź.** Pracuj na `pomiary-lokalne` utworzonej z `origin/main-h49min` i tylko tam commituj i wypychaj. Na `main-h49min` pracuje równolegle inna sesja — jej nowe notatki pobieraj przez `git fetch origin main-h49min && git merge origin/main-h49min`.

**Zatrzymaj się i zapytaj mnie:**
- po pilocie, z szacunkiem czasu całości — jeśli przekracza ok. 6 godzin, zaproponuj rdzeń opisany w `eksperymenty.md`;
- przed czymkolwiek, co wymagałoby fizycznego robota (domyślnie: tylko symulacja, żadnych komend do portów szeregowych ani USB, nawet jeśli ramię jest podłączone);
- jeśli wynik pilota podważa sens eksperymentu.

**Jak do mnie piszesz.** Po polsku, prosto, bez żargonu: co teraz liczysz, ile zostało, co wyszło. Na końcu raport według szablonu ze skilla: co sprawdzaliśmy, tabela wyników, werdykt, czego to nie mówi, co dalej. Wynik przeciw hipotezie też jest wynikiem — zapisz go tak samo starannie.
