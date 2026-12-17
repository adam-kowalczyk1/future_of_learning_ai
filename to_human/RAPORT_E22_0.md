# E22, diagnostyka: czy robot wie, kiedy się pomyli, i co mu to daje? (17.12.2026)

**Status:** rozpoznanie na modelach i zadaniach z E21, które już widzieliśmy. To **nie** jest potwierdzenie. 24 życia robota na świat, dwa światy, tylko symulacja, 0 USD. Robot dostaje tu położenie z szumem, a nie widzi.

## Najkrócej
1. **Robot dobrze wie, jak bardzo się pomyli.** Korelacja oceny z prawdziwym błędem: 0,62. Wystarcza do tego pamięć własnych 1000 pchnięć.
2. **Sama ta wiedza nie gwarantuje lepszego działania.** W jednym układzie pogorszyła wynik, w drugim poprawiła.
3. **Robot nie wie, w którą stronę się pomyli.** Tu wynik jest zerowy.
4. **Nie wiadomo jeszcze, czy pomaga samowiedza, czy zwykła ostrożność.** To ma rozstrzygnąć pełny bieg E22.

## Jakość oceny własnego błędu
| pytanie | wynik |
|---|---|
| Zgodność oceny z prawdziwym błędem na wybranych ruchach | pamięć pomyłek 0,62; niepewność modelu 0,28; odległość od znanych pchnięć 0,21 |
| Obszar, który miał objąć 50 / 80 / 95% błędów | objął 51 / 79 / 95% |
| Przewidywanie wejścia w strefę zakazaną | 0,863 wobec 0,836 przy stałej ocenie: mała poprawa |
| Przewidywanie porażki całego zadania | 0,57–0,58, czyli prawie rzut monetą |

## Jakość decyzji opartych na tej ocenie
**Układ pierwszy: robot wybiera z 48 zróżnicowanych ruchów.** Sukces:

| obecny | stała ostrożność | własna ocena błędu | prawdziwa wielkość błędu | prawdziwy skutek |
|---|---|---|---|---|
| 0,433 | 0,517 | **0,453** | 0,692 | 0,877 |

Własna ocena przegrała ze stałą ostrożnością o 0,065 [0,028; 0,101]. Robot unikał ryzyka tak długo, aż kończyły mu się ruchy: 41% prób wobec 18%.

**Układ drugi: robot wybiera z 16 ruchów, które sam uznał za najlepsze.** Sukces:

| czego robot używa | sukces | różnica wobec obecnego |
|---|---|---|
| obecny planista | 0,448 | – |
| prosta statystyka (średnia dawna pomyłka) | 0,495 | +0,047 [+0,003; +0,090] |
| **ocena wielkości błędu** | **0,597** | **+0,149 [+0,115; +0,182]** |
| ocena kierunku błędu | 0,450 | +0,002 [−0,033; +0,036] |
| ranking wyuczony z własnych pomyłek | 0,543 | +0,095 [+0,059; +0,134] |
| *prawdziwa wielkość błędu (robot jej nie ma)* | 0,722 | +0,274 [+0,236; +0,314] |
| *prawdziwa strona błędu (robot jej nie ma)* | 0,696 | +0,248 [+0,210; +0,288] |
| *prawdziwy skutek pierwszego ruchu (robot go nie ma)* | 0,830 | +0,382 [+0,352; +0,413] |
| *sprawdzenie wszystkich 16 propozycji w symulatorze* | 0,712 | +0,264 [+0,222; +0,307] |

## Trzy możliwości, o które pytałeś
| możliwość | czy warto | czy robot umie to dziś |
|---|---|---|
| Lepsza ocena **wielkości** błędu | tak | tak, odzyskuje około połowy możliwego zysku |
| Znajomość **kierunku** błędu | tak | nie, z 1000 pchnięć nie nauczył się niczego |
| Lepszy **ranking** propozycji | tak | częściowo; słabszy od oceny wielkości |

## Czego ten wynik nie pokazuje
- **W drugim układzie zabrakło stałej ostrożności.** Nie wiemy więc, ile z +0,149 daje samowiedza, a ile samo bycie ostrożnym. To luka w mojej diagnostyce. Pełny bieg E22 ma takie porównanie z tych samych 16 ruchów, i to z dostrojoną stałą.
- Porównań jest wiele, a przedziały nie mają na to poprawki. Wyniki z dolną granicą blisko zera (prosta statystyka, ranking wobec prostej statystyki) są niepewne.
- Nawet prawdziwy skutek pierwszego ruchu nie daje 100%. Reszta porażek wynika z dalszych ruchów.

## Koszt
| wybór na podstawie | czas decyzji (mediana / 95%) | wiedza trzymana w pamięci | szczyt RAM programu | nauka |
|---|---|---|---|---|
| obecny planista | 46 / 52 ms | 0,09 MB | 465 MB | – |
| prosta statystyka | 48 / 54 ms | 0,14 MB | 504 MB | 0,1 s |
| ocena wielkości błędu | 73 / 81 ms | 8,1 MB | 523 MB | 0,1 s |
| ocena kierunku błędu | 42 / 52 ms | 0,14 MB | 463 MB | 0,1 s |
| ranking z własnych pomyłek | 50 / 56 ms | 8,2 MB | 546 MB | 11 s |

Ok. 235 MB z podanego RAM zajmuje sam Python z bibliotekami. Pomiar: jedno życie, 40 decyzji, jeden rdzeń; obok przez chwilę działała krótka analiza E23. Różnice kilku milisekund nic nie znaczą.

Dane: `logs/E22/diagnoza/analiza.json`, `logs/E22/wybor/analiza.json`. Kryteria: `PREREG.md`, Iteracja 123. Plan pełnego biegu: [E22_PROJEKT.md](E22_PROJEKT.md), **nieuruchomiony**.
