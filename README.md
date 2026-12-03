# future_of_learning_ai

Autonomiczna pętla badawcza: jak trenować **od zera** modele językowe i sterowanie robotów taniej — mniej obliczeń i pamięci, mniej energii, mniej danych, przy lepszej jakości. Każda hipoteza ma kryteria zapisane w gicie przed pomiarem, zamrożony ewaluator, kontrolę negatywną i dokładnie jeden werdykt.

Stan na 2026-12-03: 87 zakończonych iteracji; wiersze werdyktów w `results.tsv`: 46 potwierdzonych, 23 odrzucone, 19 nierozstrzygniętych (iteracje z kilkoma hipotezami mają kilka wierszy; wiele potwierdzeń to pomiary kontrolne rzeczy znanych). Iteracja 88 została przerwana przez uśpienie i restart laptopa, bez werdyktu, i czeka na maszynę z GPU (kontener chmurowy, na którym praca trwa od 2026-12-03, ma tylko 4 rdzenie CPU). Iteracja 89 odtworzyła tam wynik 59 (różnica 0,0836 wobec 0,0808 bita/bajt). Do tej pory wszystko liczone na Apple M1 Max (32 GB); od tego miejsca praca przenosi się na serwer.

**Żaden wynik nie jest rzeczą, do której nikt wcześniej nie doszedł.** Są to dokładne pomiary mechanizmów znanych albo ich nowych przypadków, w małej skali (modele do ok. 3 M parametrów, minuty treningu, robotyka wyłącznie w symulacji).

## Najważniejsze wyniki

| Wynik | Liczby | Gdzie |
|---|---|---|
| Gotowa podpowiedź ze zliczeń n-gramów dodana do wyjścia modelu od pierwszego kroku szkodzi trwale; włączona później pomaga. Różnica rośnie z rozmiarem modelu i długością treningu | d = 96, 2000 kroków: 2,048 wobec 1,967 bita/bajt; d = 240, 6000 kroków: 1,954 wobec 1,735 | Iteracje 59–68 |
| Rusztowanie z regulatora PD wokół uczonej polityki przyspiesza start, ale poza zakresem fizyki z treningu zostawia politykę gorszą | +5,7% do +9,1% kosztu, cztery pomiary po 12 seedów | Iteracje 83–86 |
| Model n-gramowy na klasach słów, bez sieci, daje ok. 90% wyniku oficjalnego punktu odniesienia GPT-2 na teście gramatycznym BLiMP | 59,6% w ok. 45 s na procesorze wobec 66,4% (z karty modelu) | Iteracje 72–80 |
| W tej skali klasyczny kompresor bije każdą z moich sieci | PPMd: 1,562 bita/bajt w 26 s; najlepsza sieć: 1,673 po 588 s | Iteracja 54 |
| Przepis „1 warstwa + uczone tablice n-gramów + Muon” wobec małego Transformera przy równym czasie | 1,76–1,77 wobec 2,11 po 104 s | Iteracje 43–53 |

Opis dla człowieka, z ograniczeniami: [to_human/SUMMARY_LATEST.md](to_human/SUMMARY_LATEST.md).

## Co gdzie jest

| Plik / katalog | Zawartość |
|---|---|
| `MASTER_PROMPT.md` | Prompt do wklejenia następnemu agentowi, który kontynuuje pętlę na serwerze |
| `PROTOCOL.md` | Zasady pętli: wersje v1–v5 poleceń użytkownika i ustalenia lokalne |
| `research-state.yaml` | Stan maszynowy: werdykty wszystkich iteracji, lekcje (`zasady_lokalne`), następny krok |
| `findings.md` | Pełne wpisy iteracji, syntezy Pętli Zewnętrznych (1a–1w), literatura (2.x) |
| `PREREG.md` | Kryteria każdego testu zapisane przed pomiarem (commity `research(protocol): ...`) |
| `results.tsv` | Jeden wiersz na iterację |
| `DEAD_ENDS.md`, `IDEAS_QUEUE.md` | Odrzucone hipotezy z liczbami; kolejka następnych |
| `src/` | `models`, `learning`, `data`, `sim`, `eval` (zamrożony — sumy w `src/eval/FROZEN.sha256`), `kernels`, `profile` |
| `tests/` | 87 szybkich testów i 2 wolne (`pytest -m slow`) |
| `scripts/` | Uruchamianie eksperymentów; `run_iterNN.sh` odtwarza biegi danej iteracji |
| `logs/` | Surowe wyniki wszystkich biegów (JSON i logi) — źródło każdej liczby w `findings.md` |
| `deploy/prior_order/` | Pakiet testu skali „pułapki gotowej podpowiedzi” (25 M parametrów, 30 000 kroków) |
| `reports/`, `research_notes/` | Przegląd literatury z początku projektu |
| `legacy/` | Kod Iteracji 1–10 sprzed przebudowy repozytorium |

## Uruchomienie na nowej maszynie

```bash
git clone https://github.com/adam-kowalczyk1/future_of_learning_ai.git && cd future_of_learning_ai
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
bash scripts/fetch_data.sh          # pobiera publiczne dane (ok. 260 MB, ok. 1 min) i sprawdza sumy kontrolne
.venv/bin/python -m pytest          # szybkie testy, w tym nienaruszalność src/eval/
```

Na serwerze z GPU zainstaluj `torch` w wariancie CUDA pasującym do sterownika. Wszystkie skrypty mają `--device` (`cuda` / `mps` / `cpu`); **ścieżka `cuda` nie była dotąd uruchamiana** — najpierw test dymny: `SMOKE=1 DEVICE=cuda bash deploy/prior_order/run.sh`.

### Dane, których nie ma w repozytorium

Katalog `data/` jest poza gitem. `scripts/fetch_data.sh` odtwarza z sieci enwik8, korpus BabyLM 2026 Strict-Small, pary BLiMP i model ramienia SO-ARM100. Trzech rzeczy z laptopa odtworzyć się nie da (są potrzebne tylko do powtarzania starych iteracji): `data/corpus.bin`, `data/code.bin`, `data/ckpt68/`. Kopiowanie z laptopa:

```bash
rsync -av data/corpus.bin data/code.bin data/ckpt68 UŻYTKOWNIK@SERWER:ŚCIEŻKA/future_of_learning_ai/data/
```

## Zasady, które obowiązują każdego, kto to kontynuuje

- Robotyka wyłącznie w symulacji albo na logach offline; żadnych połączeń z fizycznym sprzętem.
- Bez `sudo`; nic destrukcyjnego poza katalogiem projektu; pliku z sumą w `src/eval/FROZEN.sha256` się nie zmienia (nowa miara = nowy plik).
- Kryteria testu trafiają do gita przed pomiarem; porażki zapisuje się tak samo starannie jak sukcesy.
