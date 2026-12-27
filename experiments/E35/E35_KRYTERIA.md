# E35 — kryteria sprawdzianu nauczyciela z dwoma palcami
Zapisane 2026-12-27 02:17, w trakcie nauki `t_H` (kontrola w 20. minucie: 75% na 64 fizykach kontrolnych), przed sprawdzianem.

**Nauczyciel:** końcowa waga `logs/E35/t_H/siec.pt` (po KONIEC), twarde gładkie palce (`TWARDE=1`), oba palce ruszają się, dłoń przesuwa się poziomo do 10 mm i się nie obraca.
**Próba:** nowa fizyka (tarcie, opór styku, siła palców, masa, kierunek ciężaru), start z bezruchu w losowym nachyleniu, 10 s. **Zaliczona:** rysik nie wypadł i w ostatnich 5 s zrobił średnio co najmniej 1 obr/s przy nachyleniu ponad ok. 12° (ta sama definicja obrotu co w nauce). 512 prób, ziarno 8100, raz.

| Sprawdzian | Próg |
|---|---|
| T1: kręci do końca | co najmniej 80% |
| Kontrola: sieć nie dostaje położenia rysika (zera) | najwyżej połowa T1 |
| Miękkie palce (bez `TWARDE`), prędkość, ślizg, ruch dłoni | podawane, bez progu |

Jedno ziarno nauki: „działa / nie działa”, bez porównań wariantów. Sprawdzian nie mówi nic o prawdziwym ramieniu.

## Wynik pierwszego sprawdzianu i drugi (zapisane 2026-12-27 02:57, przed dalszą nauką)
Pierwszy (`t_H`, ziarno 8100): T1 **77,7%** (74,1–81,3), próg 80%, **niezaliczony**; bez położenia rysika 0,0%; miękkie palce 0,0%. Wynik zostaje.
- **Drugi, dwa ruchome palce:** `t_H2` = dalsza nauka `t_H` z dyskontem 0,99 zamiast 0,98 (na 5 s trzyma 94%, na 10 s 78%, czyli sieć patrzy za krótko w przód), 45 min. Te same progi, ziarno 8200, raz, końcowa waga.
- **Ruchy jak w SO-101 (RD, chwyt 10 mm):** te same progi, ziarno 8300, raz, dla jednej sieci wybranej na ziarnach roboczych (970, 960) spośród `rd_10b` i dalszej ewolucji (ziarna 4 i 5).

## Wynik drugiego sprawdzianu: dwa ruchome palce (`t_H2`, ziarno 8200, 2026-12-27 ok. 03:43)
| Sprawdzian | Wynik (95%) | Próg | |
|---|---|---|---|
| T1: kręci do końca 10 s | 85,9% (82,9–88,9), 512 prób | 80% | **zaliczony** |
| Bez położenia rysika | 0,0% | najwyżej połowa T1 | zaliczony |
| Miękkie palce | 0,0% (trzyma, ale nie kręci) | bez progu | |

W zaliczonych próbach mediana 1,75 obr/s, ślizg 8,5 mm; dłoń oddala się od środka najwyżej 14,3 mm (po skosie). Odsetki policzone drugi raz z plików npz: zgodne. Jedno ziarno nauki, tylko symulacja, stan rysika znany z symulatora, twarde i gładkie palce. Pierwszy wynik (77,7%, niezaliczony) zostaje.

## Ruchy jak w SO-101 z opóźnieniem ramienia (RG) (zapisane 2026-12-27 05:37, przed sprawdzianem)
Zastępuje zapowiedziany sprawdzian RD (ziarno 8300 niewykorzystane): RG jest bliżej prawdziwego ramienia, więc trudniejsze.
- Kandydaci: sieci RG (chwyt 16 i 21 mm), małe i duże, z biegów do 27.12 ok. 06:30. Wybór jednej: największy odsetek T1 na 256 próbach roboczych (ziarno 970).
- Sprawdzian: ziarno **8400**, raz, 512 prób po 10 s z bezruchu, twarde palce. T1 (nie wypadł i ≥1 obr/s w ostatnich 5 s) **≥80%**; bez położenia rysika najwyżej połowa T1. Raportuję też samo trzymanie i miękkie palce.
- Jeśli na próbach roboczych żaden kandydat nie dojdzie do 75%, sprawdzianu nie robię i zapisuję „jeszcze nie gotowe”.

**2026-12-27 06:24, wybór na ziarnie 970 (256 prób po 10 s):** najlepsza `rg21d` 45,3% (39,2–51,4), pozostałe 17–31%; małe sieci 38–40% na swoich próbach kontrolnych. Nikt nie doszedł do 75%, więc zgodnie z zasadą sprawdzianu na ziarnie 8400 **nie zrobiono: jeszcze nie gotowe**. Ziarno 8400 pozostaje niewykorzystane.
