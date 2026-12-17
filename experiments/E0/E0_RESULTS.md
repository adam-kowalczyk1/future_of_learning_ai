# E0: wyniki właściwego testu

8 ziaren, 256 par, 512 fizycznych przypadków na wariant. Protokół zamrożony w commicie `4d09828d`. Wszystko **ZMIERZONE**. Przedziały 95%: bootstrap po ziarnach i parach.

| Wariant | Trafienia | Pary z obiema poprawnymi decyzjami |
|---|---|---|
| C0 losowa | 29,7% [24,6; 35,0] | 8,2% [3,9; 12,9] |
| C1 stała | 50% | 0% |
| C2 wzór fizyczny | 100% | 100% |
| C3 prosty próg | 100% | 100% |
| M0 uczony, bez historii | 21,3% [14,3; 28,3] | 0% |
| **M1 uczony, z historią** | **100%** | **100%** |
| M1-S ta sama sieć, pamięć tasowana | 49,2% [43,9; 54,5] | 22,7% [14,8; 30,5] |
| M1-CF zapis z drugiego świata | 0% | 0% |
| M1-P placebo | 100% | 100% |
| M1-Q uczony z trafień | 100% | 100% |

**Każde z 8 ziaren** M1 i M1-Q ma 100% par. C2 i C3 także.

## Kryteria

| Kryterium | Próg | Wynik | |
|---|---|---|---|
| Pary z obiema poprawnymi decyzjami | ≥ 80% | 100% | ✓ |
| Przewaga nad pamięcią tasowaną | ≥ 15 p.p. | 50,8 p.p. | ✓ |
| Dolna granica tej przewagi | > 0 | 45,5 p.p. | ✓ |
| Poprawna zmiana po podmianie zapisu | ≥ 80% | 100% (512 z 512) | ✓ |
| Zmiana po placebo | ≤ 5% | 0% (0 z 512) | ✓ |
| Naruszenia bezpieczeństwa | 0 | 0 | ✓ |
| Kontrola dodatnia C2 | ≥ 95% | 100% | ✓ |

**Uczciwa niepewność:** 100% nie oznacza pewności. Niezależnych jednostek jest 8, więc z 95% pewnością wiemy tylko, że próg 80% zalicza co najmniej 69% tak uczonych modeli.

M0 wypada gorzej niż stała akcja, dlatego przewagę nad brakiem historii liczę wobec C1: +50 p.p.

![Pary](raw/fig_pairs.svg)

![Przypadki](raw/fig_cases.svg)

Surowe dane: `raw/decisions.csv`, `raw/interventions.csv`, `raw/results.json`.
