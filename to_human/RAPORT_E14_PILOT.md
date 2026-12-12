# E14 „uczenie się uczenia” — pilot (2026-12-12, noc)

**Krótko:** po dwóch poprawkach sieć ucząca się z własnych eksperymentów (A) zaczyna się uczyć. Na nowych rodzinach praw (T4) i na G⁺ wszystkie ramiona mają jednak 0. Jedno ziarno, więc to sprawdzenie działania, a nie tendencja.

## Co nie działało i co poprawiłem
1. **Pilot 1:** sieci A i B prawie tylko pytały (29–30 pytań na 30 ruchów), więc nie miały z czego się uczyć. **Poprawka:** po 3 pytaniach z rzędu sieć robi próbę, tę, którą sama uważa za najlepszą. Gra bez kryterium dostaje małą nagrodę za trafione próby.
2. **Pilot 2:** próby A i B nie trafiały nawet na prawach z treningu (1 trafienie na 169). **Poprawka:** sieć uczy się przewidywać przykłady, które pokazuje świat, i składa próby z dwóch wyobrażonych przykładów.

Obie poprawki działają tak samo dla wszystkich ramion.

## Pilot 3 (1 ziarno, 60 tys. ruchów, 2000 kroków nauki)

Pole (0–1, wyżej = lepiej) na grach z zamrożonymi wagami, po 30 gier na warstwę:

| ramię | pula | znane (T0) | nowa wartość (T1) | nowe złożenie (T3a) | **nowa rodzina (T4)** | G⁺ | pytania na 30 ruchów |
|---|---|---|---|---|---|---|---|
| A własne eksperymenty | 10 praw | 0,10 | 0 | 0 | **0** | 0 | 20 |
| B losowe | 10 praw | 0,11 | 0,02 | 0 | **0** | 0 | 18 |
| C naśladowanie Bayesa | 10 praw | 0,58 | 0,03 | 0 | **0** | 0 | 0 |
| D jak A, lampa pomieszana | 10 praw | 0,03 | 0 | 0 | **0** | 0 | 6 |
| A | wszystkie 856 | 0,00 | 0,02 | 0,05 | **0** | 0 | 23 |
| B | wszystkie 856 | 0,04 | 0,02 | 0,13 | **0** | 0 | 22 |
| C | wszystkie 856 | 0,33 | 0,11 | 0,31 | **0** | 0 | 1 |
| D | wszystkie 856 | 0,00 | 0 | 0,03 | **0** | 0 | 18 |

**Uczenie we własnych grach (pole w kolejnych rundach treningu):**
- A, 10 praw: 0,05 → 0,06 → 0,11 → 0,19
- A, 856 praw: 0,03 → 0,05 → 0,06 → 0,07
- D, 856 praw (kontrola): 0,08 → 0,03 → 0,03 → 0,02

Tylko A poprawia się z rundy na rundę, czyli uczy się z własnych doświadczeń. W ocenie to jeszcze nie widać.

**Ruchy informacyjne** (czy wynik ruchu był niepewny dla ucznia znającego całą gramatykę): A i B ok. 20% ruchów, C 1–12%. A i B pytają dużo, C prawie wcale.

## Czas
Na jedną komórkę (ramię × pula × ziarno): B 6 min, C 7–8 min, A 21 min, D 31–34 min. Razem ok. 66 min na komplet 4 ramion.
- **Pełny bieg** (7 wielkości puli × 12 ziaren × 4 ramiona): ok. 92 h na Macu.
- **Rdzeń** (pule 1, 10, 100, 856): ok. 53 h.

Przy tym budżecie wszystko na T4 wynosi 0, więc bieg główny mierzyłby pewnie same zera. Nawet C przy 856 prawach ma na znanych prawach tylko 0,33, a M0 trenowany dłużej miał 0,67.

Pliki: `logs/E14/` (pilot 3), `logs/E14/pilot1/`, `logs/E14/pilot2/`; kod `scripts/E14.py`, plan `plans/E14.json`.
