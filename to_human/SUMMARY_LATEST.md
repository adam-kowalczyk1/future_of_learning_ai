# Podsumowanie dla człowieka — stan na 2026-12-01 23:25

**W 30 sekund:** po ok. 4,5 h zakończonych jest 19 iteracji i trzy Pętle Zewnętrzne. Dwa mechanizmy są potwierdzone, ale oba doszły do swoich granic: tablice n-gramów pomagają tylko bardzo małym modelom językowym, a model świata w robotyce działa na ramieniu 2-członowym sterowanym momentem, lecz przegrywa na modelu SO-ARM100 z regulatorem w serwie. Nic nie wymaga większego GPU. Dwa testy liczą się w tle.

## Potwierdzone — i ich granice

| Mechanizm | Gdzie działa (zmierzone) | Gdzie przestaje (zmierzone) |
|---|---|---|
| **Robotyka: model świata + polityka uczona w wyobraźni**, 50 epizodów (150 s ruchu) | Ramię 2-członowe sterowane momentem, opóźnienie 50 ms: błąd 0,102 rad wobec 0,136–0,139 dla najlepszego PID. Pięć sprawdzeń: świeże seedy, 7 zaburzeń obiektu, okno historii, nieidealności serwa, MuJoCo. | SO-ARM100 (6 stawów) z pozycyjnym interfejsem serw: 0,139 wobec 0,104 dla zwykłego wysłania celu — dwie próby, obie odrzucone. Tam nie ma zapasu ponad odruch. |
| **Robotyka: PID strojony wewnątrz modelu świata** | 50 epizodów danych daje PID tak dobry jak 55 000 epizodów strojenia (0,142 wobec 0,139). | Jakość ograniczona klasą PID. |
| **LLM: haszowane tablice n-gramów w małym Transformerze** | Model 0,44 M wag, przy tych samych obliczeniach i tokenach: 1,664 wobec 2,045 bitu/bajt (strony man), 2,003 wobec 2,454 (enwik8). Po 4 bitach na liczbę tablice zajmują 14 MB. | Zysk maleje z długością treningu (0,45 → 0,24 przy 2,5× dłuższym) i z rozmiarem modelu (0,45 → 0,083 przy 6× większym). Nie chroni przed zapominaniem. |

## Odrzucone albo nierozstrzygnięte
- Wagi ternarne przy tej samej liczbie bitów (1): lepsze przy równych tokenach, gorsze przy równych obliczeniach treningu.
- Uczenie przez samo zliczanie (3, 4): przegrywa jakością albo pamięcią.
- Uczenie ciągłe przez tablice (10, 15): wspólne tablice zapominają +0,35 bitu/bajt; osobna strona tablic na domenę nie zapomina, ale uczy się gorzej niż osobny model od zera.
- Kwantyzacja tablic (8): 4 bity bez straty; „więcej wierszy przy mniejszej liczbie bitów” poniżej progu.
- Tablice przy większym modelu (18): zysk 0,083, poniżej progu 0,10.

## Błędy własne, które wyłapały kontrole
- Walidacja stron man zawierała 31% okien z dosłownymi powtórzeniami treningu; wynik LLM to przetrwał, ewaluator podaje teraz obie liczby.
- „PID-oracle” nie jest optimum klasy PID — strojenie w modelu znalazło lepszy.
- Kryterium szumu w Iteracji 2 było wadliwe; rozstrzygnęła replikacja.
- Moja diagnoza porażki na SO-ARM100 („model nie widział celu”) była nietrafna: poprawka nie zmieniła wyniku (0,1393 wobec 0,1390).

## Co się liczy teraz
- **Iteracja 19:** SO-ARM100 sterowany momentem (bez regulatora w serwie) — czy mechanizm działa przy 6 stawach tam, gdzie jest zapas ponad odruch.
- **Iteracja 20:** optymalizator Muon kontra AdamW przy równych tokenach na enwik8 (implementacja według pobranego źródła).

## Ograniczenia całości
- Robotyka: wyłącznie symulacja; nic nie było uruchamiane na fizycznym robocie.
- LLM: modele do ~3 M parametrów, najwyżej 43% jednego przejścia po enwik8; liczby nieporównywalne z tablicami wyników z literatury (inny podział, kontekst 128 bajtów).
- Energia: wyłącznie model analityczny; żadnego pomiaru dżuli.

## Pobrane za Twoją zgodą (każde do osobnego katalogu w `data/`)
enwik8 (mattmahoney.net); model SO-ARM100 z mujoco_menagerie; repozytorium KellerJordan/Muon; z PyPI do `.venv`: pytest, ruff, mujoco.

## Gdzie co jest
`findings.md` (wpisy iteracji, trzy Pętle Zewnętrzne), `results.tsv`, `DEAD_ENDS.md`, `IDEAS_QUEUE.md`, `PREREG.md` (kryteria zapisane przed każdym testem), `src/`, `tests/` (43 testy szybkie + 2 wolne), `scripts/`, `reports/` (raport z literatury), `to_human/SCALING_ESCALATION.md`.
