# FLOWER: wyniki

Noc 17/18 grudnia 2026. Tylko symulacja 2D, Mac, 0 USD. Liczby z `logs/FLOWER/analiza.json` (bieg główny, ziarna 0–23) i `analiza2.json` (FLOWER-2, ziarna 100–123). Przedziały 95%, bootstrap po światach. Rysunki i krzywe: [FLOWER_RYSUNKI.html](FLOWER_RYSUNKI.html).

## Odpowiedź

**Tak, uczeń, któremu na początku nigdy nie wychodzi, może się nauczyć realizować zamiar.** Udaje się to jednak tylko wtedy, gdy na podstawie własnych porażek uczy się **modelu skutków** i wybiera następną próbę, **wyobrażając sobie jej wynik i porównując go z zamiarem**.

- **Zadziałało:** w trybie S (kredkę trzeba najpierw chwycić) uczeń z modelem osiągnął zamiar w 13 z 24 światów. Żadna z 9 metod bez takiego wyboru prób nie osiągnęła go ani razu.
- **Nie zadziałało:** w trybie H (kredka trzy razy mniejsza) nie osiągnął go nikt w 400 próbach.
- **Mój błąd i poprawka:** w głównym biegu planowanie prosto do celu (D) miało błąd i w praktyce losowało. Po poprawce D jest tak samo dobre jak zwycięska metoda F. Niepewność, rekord do pobicia i „kamienie milowe” nie były potrzebne.

## Tryb S: kredkę trzeba najpierw chwycić (24 światy, 400 prób)

| Metoda | Najlepszy błąd [95%] | Sukces | Pierwszy ślad (mediana) | Próby z kreską |
|---|---|---|---|---|
| **F** porażki → oczekiwana poprawa + rzadkie skutki | **0,145** [0,099; 0,213] | **54%** | 28,5 | 46% |
| F0 bez rzadkich skutków | 0,178 [0,124; 0,242] | 38% | 25,5 | 42% |
| D prosto do celu, poprawione (osobny bieg) | 0,198 [0,149; 0,252] | 25% | – | – |
| B2 ciekawość: niezgoda modeli | 0,413 [0,379; 0,452] | 0% | 31 | 22% |
| P podcele od człowieka (odniesienie) | 0,499 [0,427; 0,572] | 0% | 40 | 42% |
| Z poprawianie najlepszej próby | 0,521 [0,428; 0,620] | 0% | 55,5 | 37% |
| G CMA-ES | 0,527 [0,464; 0,596] | 0% | 41 | 21% |
| N tylko rzadkie skutki | 0,547 [0,489; 0,603] | 0% | 42,5 | 31% |
| B ciekawość: błąd przewidywania | 0,595 [0,550; 0,640] | 0% | 40 | 4% |
| A los | 0,596 [0,561; 0,630] | 0% | 41 | 3% |
| C postęp modelu | 0,655 [0,612; 0,699] | 0% | 53,5 | 3% |
| H hindsight | 0,656 [0,625; 0,685] | 0% | 41 | 2% |
| E własne cele, postęp kompetencji | 0,659 [0,594; 0,724] | 0% | 61,5 | 13% |

W pierwszych 20 próbach (losowych dla wszystkich) sukcesu nie było w żadnym świecie. Pierwszy ślad znajdowały wszystkie metody w podobnym czasie (25–65 prób). Różnica powstaje **później**: F poprawiało swój wynik mediana 23,5 razy, los 3 razy.

## Cztery tryby: najlepszy błąd po 400 próbach

| | W: kredka w ręce | S: chwyć kredkę | L: S + skaczący listek | H: mała kredka |
|---|---|---|---|---|
| F | **0,039** (96%) | **0,145** (54%) | **0,223** (29%) | 0,577 (0%) |
| F0 | **0,038** (100%) | 0,178 (38%) | **0,217** (25%) | **0,505** (0%) |
| D poprawione | **0,036** (100%) | 0,198 (25%) | 0,227 (29%) | 0,534 (4%) |
| B2 ciekawość | 0,189 (0%) | 0,413 | 0,443 | 0,668 |
| G CMA-ES | 0,075 (83%) | 0,527 | 0,494 | 0,849 |
| Z poprawianie | 0,079 (83%) | 0,521 | 0,517 | 0,803 |
| A los | 0,179 (0%) | 0,596 | 0,598 | 0,835 |

W nawiasach: odsetek światów z sukcesem (błąd < 0,10). W trybie W prosta metoda klasyczna (G, Z) też dochodzi do celu, ale wolniej: mediana do sukcesu 270 i 208 prób wobec 30 u F.

## Kryteria zapisane przed biegiem

| Nr | Teza | Werdykt | Liczby |
|---|---|---|---|
| K1 | Da się zdobyć kompetencję od zera sukcesów | **POTWIERDZONE** | F: sukces w 54% [33; 75], F − A = −0,451 [−0,51; −0,38] |
| K2 | Treść porażek działa przyczynowo | **POTWIERDZONE** | wyniki przetasowane między próbami: F −0,449 [−0,51; −0,37] wobec pełnych, czyli na poziomie losu; Z −0,18 [−0,24; −0,11] |
| K3 | Model daje coś ponad pamięć prób | **POTWIERDZONE** | F − Z = −0,376, F − G = −0,382 |
| K4 | Sama ciekawość nie wystarcza | **POTWIERDZONE** | F − B2 = −0,268 [−0,33; −0,19]; B i C na poziomie losu |
| K5 | Gdy błąd widać od razu, klasyka wystarcza | **NIEROZSTRZYGNIĘTE** | G gorsze od F o 0,036 [0,028; 0,045], granica 0,03 w przedziale |
| K6 | Liczy się widoczność etapu pośredniego | **POTWIERDZONE** | zasłonięta kredka: F gorsze o 0,352 [0,27; 0,43] |
| K7 | Wyjście z zastoju przez rzadkie skutki pomaga | **NIEROZSTRZYGNIĘTE** | F − F0 = +0,015 [−0,047; 0,078] (S, L, H razem) |

Wszystkie główne p < 0,0001, poprawka Holma niczego nie zmienia.

## FLOWER-2: co właściwie działa (nowe ziarna 100–123, tryb S)

| Reguła wyboru próby | Najlepszy błąd | Sukces |
|---|---|---|
| FO najśmielszy z 5 modeli | 0,149 | 46% |
| FT losowy jeden z 5 modeli | **0,136** | 42% |
| F0 oczekiwana poprawa | 0,187 | 21% |
| D prosto do celu, bez niepewności | 0,196 | 17% |
| F1 oczekiwana poprawa z uśrednionego modelu | 0,291 | 0% |
| BG ciekawość skierowana na zamiar | 0,296 | 0% |
| B2 ciekawość ogólna | 0,406 | 0% |
| Z / G / A | 0,409 / 0,462 / 0,552 | 0% |
| F0, model i spis tylko z 5 ostatnich prób | **0,109** | 42% |
| F0 bez prób z pustą kartką | 0,131 | 58% |

| Nr | Teza | Werdykt | Liczby |
|---|---|---|---|
| M1 | Niepewność jest konieczna | **NIEROZSTRZYGNIĘTE**, raczej nie | D − F0 = +0,009 [−0,043; 0,062]; F1 gorsze, ale z innego powodu (opis niżej) |
| M2 | Rekord do pobicia jest konieczny | **ODRZUCONE** | FT − F0 = −0,051 [−0,105; 0,002] |
| M3 | Wystarczy ciekawość skierowana na zamiar | **NIEROZSTRZYGNIĘTE** | BG lepsze od B2 o 0,111, ale gorsze od F0 o 0,108 |
| M4 | Całkowite porażki (pusta kartka) też uczą | **ODRZUCONE** | bez nich F0 nie gorsze: −0,056 [−0,112; 0,008] |

F1 przegrywa, bo uśredniony obrazek z pięciu modeli jest rozmyty i prawie nigdy nie bije rekordu. Wybór zamienia się wtedy w losowanie.

**Dłużej (1500 prób, 12 światów):** D 0,100 (58% sukcesów), F0 0,121 (50%), Z 0,218 (8%), G 0,211 (0%), B2 0,328, A 0,481. Metody bez modelu poprawiają się dalej, ale model oszczędza około czterech razy więcej prób: D po 400 próbach ≈ Z i G po 1500.

## Nowy cel i nowe ciało (tryb S, 100 prób na nowy rysunek)

| Pamięć z wcześniejszego życia | Najlepszy błąd | Zysk wobec startu od zera |
|---|---|---|
| od zera | 0,479 | – |
| życie F (inny cel) | **0,201** | −0,278 [−0,37; −0,18] |
| życie B2 (ciekawość, bez celu) | **0,216** | −0,264 [−0,35; −0,18] |
| życie A (los) | 0,325 | −0,154 [−0,23; −0,08] |
| życie F, wyniki przetasowane | 0,393 | −0,086 [−0,16; −0,00] |
| **inne ciało**: od zera | 0,557 | – |
| inne ciało, pamięć życia F | 0,403 | −0,154 [−0,27; −0,03] |
| inne ciało, pamięć przetasowana | 0,577 | +0,019 [−0,11; 0,14] |

**Ciekawość daje wiedzę, której można potem użyć.** Doświadczenie z ciekawości pomaga przy nowym celu tak samo jak doświadczenie zdobyte przy innym celu. Ciekawość sama nie osiąga jednak zamiaru.

## Wiedza i kompetencja to różne rzeczy

Błąd przewidywania ruchów, które rysują (mniej = lepiej): B2 0,31; F 0,87; A 1,20; Z 2,07. **Ciekawość daje najlepszą wiedzę i żadnej kompetencji. Uczeń F wie mniej, a umie najwięcej.**

## Ograniczenia

- Świat 2D z prostą fizyką; wynik w żaden sposób nie przenosi się sam na robota.
- Opis stanu (ręka, kredka, listek) i miarę rysunku dał człowiek.
- Główne porównania mają po 24 światy; przy różnicach rzędu 0,03 to za mało (K5, K7).
- Hipoteza o modelu lokalnym powstała po fakcie i została sprawdzona osobnym testem (niżej).

## FLOWER-3: model lokalny (ziarna 200–223, zapisane przed wynikiem)

Model i spis prób tylko z ostatnich K prób. Najlepszy błąd po 400 próbach (sukces):

| | K = 5 | K = 20 | K = 80 | wszystkie |
|---|---|---|---|---|
| S, D | **0,118** (54%) | 0,160 (29%) | 0,183 (33%) | 0,232 (17%) |
| S, F0 | **0,115** (50%) | 0,134 (46%) | 0,129 (38%) | 0,199 (21%) |
| H, D | 0,477 (0%) | 0,389 (8%) | 0,360 (4%) | 0,416 (0%) |
| H, F0 | 0,486 (8%) | 0,426 (8%) | 0,464 (0%) | 0,488 (4%) |

- **L1 POTWIERDZONE:** w S okno 5 lepsze od pełnej pamięci: D −0,114 [−0,164; −0,066], F0 −0,084 [−0,129; −0,043].
- **L2 ODRZUCONE:** w H różnica obejmuje zero (+0,061 i −0,002).
- **L3 NIEROZSTRZYGNIĘTE:** dla D kolejność 5 ≤ 20 ≤ 80 ≤ wszystkie, dla F0 nie.

**Znaczenie:** gdy pierwszy częściowy sukces już jest, model **lokalny** (to, co ruch zmienia tu i teraz) wystarcza i jest lepszy niż próba opisania całego świata. Model lokalny nie pomaga jednak znaleźć pierwszego częściowego sukcesu (tryb H). Wiedza o świecie nie jest więc warunkiem zdobycia umiejętności, przynajmniej w tym świecie.
