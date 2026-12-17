# E0: nauka

**Rodzaj uczenia:** nadzorowane, na przejściach, które robot sam zebrał losowymi akcjami. To nie jest reinforcement learning. Podczas testu wagi się nie zmieniają. Zmienia się tylko zapis ostatniej próby podany na wejście, a zapisuje go i podaje nasz program.

**Co model dostał w nauce:** siłę sondy, jej zmierzony skutek, nieistotną liczbę, siłę następnego ruchu i zmierzone przesunięcie. Nie dostał tłumienia, poprawnej akcji ani niczego od oceniającego.

**Co jest zaprogramowane:** w M1 wybór akcji, której przewidywany skutek jest najbliżej celu. W M1-Q nawet to nie jest zaprogramowane: model uczy się z samego „trafiłem / nie trafiłem”.

| | |
|---|---|
| Sieć | 4–16–16–1, ta sama dla M0, M1 i M1-Q (369 wag) |
| Dane na ziarno | 32 epizody = 64 interakcje, te same dla wszystkich modeli |
| Nauka | 1500 kroków, około 1 s na jednym rdzeniu |

## Krzywa uczenia (ZMIERZONE)
Średni odsetek par z obiema poprawnymi decyzjami na osobnych parach walidacyjnych, 8 ziaren:

| Interakcje | M1, średnia | M1, najgorsze ziarno | M1-Q, średnia | M1-Q, najgorsze ziarno |
|---|---|---|---|---|
| 8 | 52% | 0% | 12% | 0% |
| 16 | 61% | 0% | 38% | 0% |
| 32 | 98% | 94% | 97% | 78% |
| 64 | 100% | 100% | 100% | 100% |
| 128 | 100% | 100% | 100% | 100% |
| 256 | 100% | 100% | 100% | 100% |

M0 ma 0% przy każdym budżecie, bo bez historii nie da się inaczej (WYPROWADZONE MATEMATYCZNIE).

![Krzywa uczenia](raw/fig_learning_curve.svg)

Surowe dane: `raw/training_transitions.csv`, `raw/learning_curve.csv`, `raw/loss.csv`.

**Nagroda w M1-Q:** 1, gdy zmierzone przesunięcie mieści się w 40 ± 4 mm. Akcje są losowe, a model nie wpływa na pomiar, więc nie ma jak oszukać nagrody. Sama nagroda zawiera jednak informację o celu.
