# E30: dlaczego serwo wygrywało i co zmienia lepsze użycie modelu

22.12.2026. Kryteria zapisane przed egzaminem: [E30_PREREGISTRATION.md](E30_PREREGISTRATION.md), commit `ede249ec`. 24 roboty (212–235), tylko symulacja, bez treningu nowych sieci. Koszt 0 USD, ok. 3,7 h (20:48–0:30).

## Krótko

- **Model nie był głupszy od serwa, był źle podłączony.** W domu trafia dwa razy częściej (6,0 wobec 3,0 na 40 ruchów). Po zmianie napędów przegrywał, bo „widział” 23,5 px ruchu przy zerowej komendzie.
- **Najlepszy układ to model jako podpowiedź, poprawiana po każdym ruchu regułą serwa.** Po zmianach bije samo serwo o 0,9 celu [0,25; 1,5].
- **Śledzenia punktu nie udało się poprawić na tyle, żeby przestało przeszkadzać.** Robot umie rozpoznać, że mógł zgubić punkt, ale sama ta wiedza nie daje więcej trafień.
- **Największym ograniczeniem jest teraz widzenie.** Z własnym śledzeniem najlepsze układy trafiają ok. 2 razy na 40 ruchów, a z idealnym pomiarem 4,6. Po zmianie kamery własne śledzenie prawie zawsze zawodzi.

## 1. Werdykty

Różnice w celach na 40 ruchów, mediana par po robocie, przedziały 99,6%.

| Teza | Wynik | Werdykt |
|---|---|---|
| D1: zapominanie jest potrzebne | +1,0 [0,5; 1,5] | **POTWIERDZONE** |
| D2: same jednostki lokalne nie gorsze od pełnego serwa | −0,25 [−0,75; 0,25] | **NIEROZSTRZYGNIĘTE** |
| D3: wspólna suma jest potrzebna | +2,4 [2,0; 3,0] | **POTWIERDZONE** |
| D4: patrzenie jest potrzebne | +3,25 [2,6; 3,75] | **POTWIERDZONE** |
| D5: kotwica naprawia model po zmianie napędów | +4,0 [2,75; 5,5] | **POTWIERDZONE** |
| D6: model z kotwicą i uczeniem bije serwo | +0,9 [0,25; 1,5] | **POTWIERDZONE** |
| T1: samoocena śledzenia pomaga serwu | 0,0 [−0,33; 0,33] | **ODRZUCONE** |
| T2: poprawiony model i samoocena biją stare serwo, oba z własnym śledzeniem | +1,0 [0,33; 1,5] | **POTWIERDZONE** |
| T3: samoocena zmniejsza liczbę fałszywych „trafiłem” | 11% → 6%, różnica 5 pkt [0; 14] | **NIEROZSTRZYGNIĘTE** |
| C1: stały błąd modelu po zmianie napędów > 10 px | 23,5 px [17,9; 28,3] | **POTWIERDZONE** |
| C2: kotwica usuwa co najmniej połowę błędu małego kroku | zostaje 20% [13%; 27%] | **POTWIERDZONE** |
| C3: po zmianie kamery w ≥ 50% póz krok z modelu może oddalać od celu | 83% póz [73%; 89%] | **POTWIERDZONE** |

„Kotwica” oznacza, że używam tylko różnicy dwóch przewidywań modelu, więc zerowy ruch daje zerowe przesunięcie.

## 2. Śledzenie punktu

**Pilotaż, 196 ruchów dwóch robotów.** Stare śledzenie trafia w 5 px w 68% ruchów. Osiem innych metod: 53–70%. Kamera 90 klatek/s: 69–70%. Szukanie punktu w zapamiętanym widoku: bez zysku. Punkt zsuwa się po krawędziach, gdy chwytak obraca się w głąb obrazu, a sąsiednie punkty należą do innych części ramienia albo tła.

**Egzamin, pomiary po ruchach wariantów z samooceną.** Błąd narasta przez cały cel:

| Zgoda komisji metod | Mediana błędu | Pomiary ≤ 5 px |
|---|---|---|
| poniżej 1 | 18,8 px | 10% |
| 1–2 | 7,8 px | 33% |
| 2–3 | 5,0 px | 50% |
| 3 i więcej | 3,8 px | 58% |

W pilotażu, dla pojedynczego ruchu, wysoka zgoda oznaczała 87–96% dobrych pomiarów. W pętli tylko 58%, bo **komisja ocenia ostatni ruch, a nie błąd zebrany wcześniej.**

**Średnia liczba celów na 40 ruchów, te same cele:**

| Wariant | Dom | Kamera | Napędy | Razem |
|---|---|---|---|---|
| Serwo, stare śledzenie | 1,6 | 0,5 | 1,0 | 1,0 |
| Serwo, samoocena | 1,8 | 0,3 | 0,9 | 1,0 |
| Model + uczenie, stare śledzenie | 2,4 | 0,8 | 1,7 | 1,6 |
| Model + uczenie, komisja | 3,2 | 0,7 | 2,4 | 2,1 |
| Model + uczenie, komisja i samoocena | 3,2 | 0,8 | 1,9 | 2,0 |
| *Serwo, idealny pomiar (po fakcie)* | 3,9 | 2,3 | 3,5 | 3,3 |
| *Model + uczenie, idealny pomiar (po fakcie)* | 6,1 | 2,8 | 4,8 | 4,6 |

- Zysk w T2 pochodzi z modelu, nie z samooceny: wersja bez samooceny wypada tak samo (−0,3 [−0,7; 0,7]).
- Samo widzenie zabiera ok. 2,7 celu [2,0; 3,3] najlepszemu układowi. Te dwa wiersze z idealnym pomiarem policzyłem **po obejrzeniu wyników**, więc nie są częścią egzaminu.

## 3. Która operacja daje serwu przewagę

Tabela wszystkich 10 wariantów i wnioski są w [JEDNOSTKA.md](../../research_notes/jednostka/JEDNOSTKA.md), część 7.

1. Patrzenie po każdym ruchu: bez niego 0 celów.
2. Wspólna suma przewidywań: bez niej zwykle 0–0,5 celu.
3. Uczenie w trakcie i zapominanie: ważne głównie po zmianie kamery.
4. Osobne ruchy próbne: wyraźnego zysku nie widać, zwykłe działanie też uczy (opisowo).

## 4. Ograniczenia i błędy

- **Błąd mojego projektu w E29:** poprawka w wariancie „model + serwo” była liniowa w ruchu, więc nie mogła usunąć stałego błędu. Werdykty E29 zostają, ale nie należy z nich wnioskować, że łączenie modelu z serwem nie działa.
- Roboty i ich zmiany są te same co w E29, świeże są cele i pozy. Pomysł kotwicy powstał po obejrzeniu E29, więc potwierdzenie na całkiem nowych robotach byłoby mocniejsze.
- W części D i C pomiar punktu był idealny. W części T robot dostawał tylko prawdziwe położenie początkowe punktu dla każdego celu, dalej śledził sam.
- Po samej zmianie kamery przewagi modelu nad serwem nie wykazano: +0,25 [−0,5; 1,0].
- Dwa ustawienia pilotażu nie ruszyły przez błąd w kolejce i nie zostały powtórzone.

## 5. Kontrola

- 240 z 240 biegów D, 24 z 24 C, 120 z 120 T. W każdym okresie D i T dokładnie 40 ruchów, zero niezgodności.
- Drugi program (`sprawdzenie_e30.py`) policzył trafienia od nowa z odległości końcowych: mediany sześciu tez D oraz T1 i T2 zgodne, przedziały różnią się najwyżej o 0,25.
- Skróty zamrożonego kodu zgodne po egzaminie.

Dane: `logs/E30/analiza.json`, `sprawdzenie.txt`, `egzC_opis.json`, `po_fakcie.json`.
