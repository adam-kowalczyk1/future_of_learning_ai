# Pracownia, etap 1 — powtórka bez limitu zapytań (Iteracja 106b, 2026-12-10)

**Co sprawdzaliśmy:** w etapie 1 model z eliminacją hipotez mógł zapytać model językowy najwyżej 15 razy na prawo i przez to często strzelał na oślep. Czy bez tego limitu gra lepiej? Te same prawa z warstw T0, T4 i G⁺, 12 ziaren, 36 sesji.

## Werdykt: POTWIERDZONE — limit zaniżał wynik

Bez limitu model dostaje 0,35 zamiast 0,27 (różnica +0,083, p = 0,028). Zdobył 9 praw, których z limitem nie odkrył, a stracił 1 (z 60).

## Ruchy na oślep

| | Z limitem | Bez limitu |
|---|---|---|
| Wszystkie ruchy na oślep | 986 z 1705 (58%) | **756 z 1564 (48%)** |
| – na prawach z gramatyki | 56% | 45% |
| – na prawach G⁺ | 66% | 59% |

Spadły mniej, niż się spodziewałem. Reszta nie jest już skutkiem limitu na prawo: model pyta dwa razy w jednym ruchu i za każdym razem podaje tylko hipotezy sprzeczne z tym, co już widział.

## Prawa G⁺ odkryte

**0 z 12**, tak samo jak z limitem. Model próbował: w 9 z 12 sesji miał własne hipotezy spoza gramatyki, ale żadna nie była prawdziwym prawem.

## Porównanie z wersją z limitem

Wynik 0–1, wyżej = szybciej odkryte prawo:

| Prawo | Z limitem | Bez limitu | Goły model | Bayesowski |
|---|---|---|---|---|
| T0, pierwsze | 0,30 | 0,30 | 0,29 | 0,63 |
| T4, pierwsze | 0,25 | 0,31 | 0,28 | 0,63 |
| G⁺, pierwsze | 0 | 0 | 0 | 0 |
| drugie prawo (po T0 / T4 / G⁺) | 0,22 / 0,14 / 0,43 | 0,38 / 0,24 / 0,51 | 0,11 / 0,12 / 0,16 | 0,64 / 0,60 / 0,63 |
| **średnio na prawach z gramatyki** | **0,27** | **0,35** | 0,19 | 0,63 |
| zapytań na prawo | 12 | 21 | 26 | 0 |

- **Zysk jest prawie cały na drugim prawie.** Na pierwszym model bez limitu wciąż prawie nie różni się od gołego (0,30 wobec 0,28).
- **Uczeń bayesowski jest nadal prawie dwa razy lepszy** i nic nie kosztuje.

Koszt: 4,08 USD z dozwolonych 13, ok. godziny. Po drodze bieg raz się wywrócił na błędnej hipotezie modelu; poprawiłem i wznowiłem, bez utraty wyników.

## Czego to nie mówi

- Werdykt pierwszy z etapu 1 (eliminacja wobec gołego modelu) zostaje NIEROZSTRZYGNIĘTY: tu były tylko 3 warstwy z 7.
- To nadal jeden mały model w trybie oszczędnym.
- Został limit dwóch zapytań na jeden ruch; bez niego model bez pomysłu pytałby w nieskończoność.

## Co dalej

Dalej etap 2. W etapie 3 „mózg" proponujący hipotezy (M4) nie powinien strzelać na oślep: gdy skończą mu się pomysły, niech przegląda gramatykę po kolei.
