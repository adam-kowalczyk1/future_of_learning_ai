# E0: analiza przyczynowa

**Teza:** wynik sondy zmienia następną decyzję modelu i ta zmiana pomaga.

| Interwencja | Co się zmienia | Zmiana decyzji M1 | Skutek |
|---|---|---|---|
| Zapis z drugiej gałęzi | tylko wynik sondy | 100%, zawsze na akcję właściwą dla podanego zapisu | trafienia spadają ze 100% do 0% |
| Tasowanie zapisów | tylko wynik sondy | zależnie od wylosowanego zapisu | trafienia spadają do 49% |
| Placebo | tylko nieistotna liczba | 0% | bez zmian |
| Ponowny pomiar tego samego świata | tylko szum pomiaru | 0% | nie wykonywałem ruchu osobno, decyzje są te same |

Wszystko **ZMIERZONE**, 512 podmian każdego rodzaju.

**Dlaczego to jest przyczynowe:** stan symulatora przed decyzją jest w obu gałęziach identyczny co do bitu, wagi są zamrożone, a polityka nie losuje. Jedyną różnicą jest podmieniona liczba. (WYPROWADZONE MATEMATYCZNIE z budowy testu)

**Placebo nie jest puste:** M0, który dostaje tę samą nieistotną liczbę, zmienia po jej podmianie 51% decyzji. Test potrafi więc wykryć wrażliwość na śmieci.

**Błędna pamięć szkodzi:** z zapisem z innego świata model myli się zawsze. Ufa mu bezwarunkowo. Nie ma żadnego mechanizmu, który rozpoznałby zły zapis.

![Interwencje](raw/fig_interventions.svg)

## Trzy poziomy zdolności

| Poziom | Stan |
|---|---|
| 1. Używa podanego zapisu doświadczenia | **pokazane** (ZMIERZONE) |
| 2. Sam zapisuje i później przywołuje | **niepokazane**: zapisuje i podaje program |
| 3. Zmienia własny sposób uczenia się | **niepokazane**: w teście nic się nie uczy |
