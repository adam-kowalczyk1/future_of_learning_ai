# Prerejestracja testów zabójczych (zapis PRZED uruchomieniem; commit git potwierdza kolejność)

## Iteracja 1 — LLM — wagi ternarne od zera przy równych bitach wnioskowania (2026-12-01)

Ewaluator (zamrożony): `experiments/lm_bench.py`, korpus `data/corpus.bin` (24 308 705 bajtów, sha256 `6332a4d907d3e0e1…`), walidacja = ostatnie 5%, 6400 stałych okien × 128 bajtów, metryka val bpb. Transformer 4 warstwy, 4 głowy, ctx 128, batch 64, AdamW lr 2e-3, kosinus po krokach, bez weight decay.

Hipoteza H1: bajtowy Transformer z wagami ternarnymi {-1,0,+1} i aktywacjami 8-bit (QAT, STE), poszerzony tak, by zajmował TYLE SAMO bitów wag co gęsty FP16 (ternary liczone po 2 bity/wagę; embeddingi, pozycje i głowica FP16 w obu), osiąga niższe val bpb.

Biegi:
| nazwa | d | wagi | kroki | po co |
|---|---|---|---|---|
| fp96_s0, fp96_s1 | 96 | FP | 2000 | gęsty baseline przy równych bitach (1,009 MB) i równych tokenach (16,4 M) |
| tern240_s0, tern240_s1 | 240 | ternary + A8 | 2000 | mechanizm (1,016 MB) |
| fp240_s0 | 240 | FP | 2000 | górna granica: te same parametry i FLOPs, 5,8× więcej bitów → „podatek ternarny” |
| fp96_flops_s0 | 96 | FP | 10870 | KONTROLA NEGATYWNA: gęsty baseline przy równych analitycznych FLOPs treningu (5,43× więcej tokenów) |

Kryteria (szum σ = rozstęp między seedami s0 i s1 tej samej konfiguracji, większy z dwóch):
- H1a (równe bity, równe tokeny): `bpb(tern240) < bpb(fp96) − 2σ`.
- H1b (równe bity, równe FLOPs treningu): `bpb(tern240) < bpb(fp96_flops) − 2σ`.
- Werdykt: POTWIERDZONE, jeśli H1a i H1b; NIEROZSTRZYGNIĘTE, jeśli H1a tak, a H1b nie (zysk pamięci wnioskowania kupiony obliczeniami treningu); ODRZUCONE, jeśli H1a nie.
- Raportowane dodatkowo: podatek ternarny `bpb(tern240) − bpb(fp240)`, czas ścienny kroku QAT vs FP, analityczny bilans energii arytmetyki na token.

Znane ograniczenia przed startem: 1–2 seedy; korpus techniczny (strony man), nie język ogólny; trening w FP32 na MPS, „FP16” dotyczy tylko zapisu wag; LR nie strojone osobno dla żadnej konfiguracji; schemat BitLinear odtworzony z pamięci.
