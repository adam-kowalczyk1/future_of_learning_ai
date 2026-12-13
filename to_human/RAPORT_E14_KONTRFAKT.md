# E14 — test kontrfaktyczny odpowiedzi (2026-12-13)

**Pytanie:** czy sieć zmienia swoją próbę zgodnie z odpowiedzią na pytanie?

**Jak:** biorę parę praw, które zgadzają się z przykładem, ale różnie odpowiadają na jedno pytanie. Sieć dostaje odpowiedź jednego albo drugiego prawa. **Δ** = o ile częściej jej próba pasuje do prawa zgodnego z otrzymaną odpowiedzią niż do drugiego. Δ = 0 znaczy, że odpowiedź nic nie zmienia. Bez treningu, istniejące wagi, 60 par na warstwę, ok. 5 minut na Macu. Kryteria zapisałem przed pomiarem (PREREG, Iteracja 107q).

| model | Δ na prawach z treningu (T0) | Δ na nowych prawach (T1, T3a, T4) | jak często próba w ogóle trafia |
|---|---|---|---|
| A (stara nagroda) | −0,04 [−0,09; 0,01] | −0,01 [−0,02; 0,01] | 5–14% |
| A (nowa nagroda) | −0,03 [−0,08; 0,03] | 0,00 [−0,02; 0,02] | 0–14% |
| P1a | 0,03 [−0,02; 0,08] | 0,00 [−0,02; 0,02] | 1–17% |
| P1b | −0,01 [−0,06; 0,04] | 0,01 [−0,01; 0,03] | 0–19% |
| AL | 0,02 [−0,03; 0,07] | 0,02 [−0,01; 0,04] | 4–15% |
| B (losowe) | −0,03 [−0,07; 0,02] | 0,00 [−0,02; 0,02] | 1–9% |
| *C (naśladowanie Bayesa, kontrola)* | *0,05 [−0,03; 0,13]* | *0,03 [−0,01; 0,07]* | *3–20%* |
| *C→A* | *−0,01 [−0,06; 0,04]* | *0,00 [−0,03; 0,03]* | *3–13%* |

W nawiasach przedział 95%.

## Co z tego wynika
- **Żaden model nie zmienia próby zgodnie z jedną odpowiedzią na pytanie:** wszystkie przedziały obejmują zero. Dotyczy to także kontroli C, więc **test ma małą moc**. Próby trafiają rzadko (zwykle 5–20%), a po jednym przykładzie i jednym pytaniu zgodnych praw zostaje bardzo wiele. Jedyny przedział powyżej zera to C na samej warstwie T1 (0,075 [0,017; 0,142]). Przy wielu porównaniach to może być przypadek.
- **Przewidywania:** wszystkie cztery się nie sprawdziły. Nie ma Δ > 0 u C ani u A na T0, nie ma go na nowych prawach u żadnego modelu bez demonstracji, a P1a nie wypada gorzej od A.
- **Jak to pogodzić z testem lampy** (A traci ponad połowę wygranych przy przemieszanej lampie)? [HIPOTEZA] Test lampy miesza wszystkie odpowiedzi w grze, także wyniki prób. A może korzystać głównie z wyniku własnej próby („trafiłam, więc graj podobnie”), a nie z odpowiedzi na pytania. To pasowałoby do tego, że granie bez pytań wychodziło lepiej.

## Wniosek dla głównego pytania
Na razie żaden wariant uczący się bez demonstracji nie pokazał, że **odpowiedź na własne pytanie zmienia jego wiedzę o prawie**. Uczy się grać lepiej, ale nie przez lepsze eksperymentowanie. To ograniczenie tej architektury, sposobu treningu i budżetu, a nie zamknięcie pytania.

Pliki: `logs/E14/kontrfakt.json`, `logs/E14/kontrfakt.log`, skrypt `scripts/E14_kontrfakt.py`.
