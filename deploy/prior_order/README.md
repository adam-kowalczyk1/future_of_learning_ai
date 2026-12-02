# Pakiet eskalacji: pułapka gotowej podpowiedzi w większej skali

Stan: przygotowany 2026-12-03 00:15, **nieuruchomiony poza laptopem** (pętla niczego nie wysyła na zewnątrz bez polecenia).

## Co i dlaczego

Lokalnie (enwik8, modele do 3 M parametrów, równa liczba kroków, po 3 seedy) poprawny priorytet zliczeń n-gramów dodawany do logitów szkodzi trwale, jeśli jest dostępny od pierwszego kroku, a pomaga, jeśli sieć dostaje go po okresie samodzielnej nauki:

| Model, kroki | Priorytet od kroku 0 | Priorytet włączany później | Różnica | Sama sieć |
|---|---|---|---|---|
| d = 96, 2000 | 2,048 | 1,967 | 0,081 | 2,123 |
| d = 96, 6000 | 1,993 | 1,853 | 0,140 | ok. 1,93 (interpolacja) |
| d = 240, 2000 | 2,035 | 1,859 | 0,177 | 1,902 |

Efekt rośnie z długością treningu i z rozmiarem modelu (Iteracje 59, 62, 63, 64 w `findings.md`). Pytanie, którego laptop nie rozstrzygnie: czy utrzymuje się przy modelu o rząd wielkości większym.

## Test

`run.sh` trenuje trzy ramiona tego samego modelu (8 warstw, d = 512, ok. 25 M parametrów w blokach, 30 000 kroków, wsad 64, okna 128 bajtów):
- **B** — sama sieć;
- **P0** — priorytet zliczeń (rzędy 2, 3, 4, 6; 2^16 wierszy) od kroku 0;
- **PA** — ten sam priorytet włączany liniowo między 30% a 50% kroków.

Kryteria zapisane z góry (val bpb po 30 000 kroków, średnia z 3 seedów):
- efekt utrzymuje się w skali: P0 − PA ≥ 0,05 z pełną separacją seedów;
- efekt znika: P0 − PA < 0,015;
- osobno: czy P0 jest gorszy od B (lokalnie: tak, o 0,04–0,13).

## Komenda

```bash
pip install -r deploy/prior_order/requirements.txt
DEVICE=cuda PY=python bash deploy/prior_order/run.sh
```

Test lokalny (ok. 1 min, sprawdzony na M1 Max 2026-12-03): `SMOKE=1 DEVICE=mps bash deploy/prior_order/run.sh`.

## Koszt `[INFERRED]`

- Obliczenia: ok. 157 M FLOPs na token treningu × 8192 tokeny na krok × 30 000 kroków ≈ 3,9e16 FLOPs na bieg; 9 biegów ≈ 3,5e17 FLOPs.
- Czas: rzędu 0,5–1 h na bieg na jednym GPU klasy A100, czyli 5–9 GPU-godzin łącznie (szacunek z FLOPs i typowego wykorzystania przy małych modelach; niezmierzone).
- Cena: przy 1,5–2 USD za GPU-godzinę ok. 10–20 USD (ceny z pamięci, nie sprawdzałem aktualnych cenników).
- Pamięć GPU: model i optymalizator poniżej 1 GB; tablice zliczeń 268 MB; korpus 100 MB.

## Zastrzeżenia

- Ścieżka `--device cuda` nie była uruchamiana (na laptopie jest tylko MPS i CPU) — `[NOT VERIFIED]`.
- Tempa uczenia (0,001 dla P0; 0,002 dla B i PA) to ekstrapolacja z d = 240; przed właściwymi biegami warto sprawdzić po dwie wartości na ramię na jednym seedzie, tak jak lokalnie.
- Okno 30–50% nie było strojone; lokalnie późniejsze okno było lepsze przy dłuższym treningu.
- To nadal model bajtowy na jednym korpusie z oknem 128; test na tokenach i dłuższym kontekście wymagałby zmian w kodzie.
