# E14 — co sieć umie sama, a co dostała ode mnie (analiza po pilocie pytań, 2026-12-13)

Mac, 0 USD. Prawie wszystko to **1 ziarno**, a P1a i B mają po 2 ziarna. Liczby traktuję jako sprawdzenie działania, nie jako tendencje. Wszystkie wyniki pochodzą z tych samych 210 gier (po 30 na warstwę), wygrane to odsetek gier.

## Najważniejsze liczby

| wariant (bez demonstracji eksperta, chyba że zaznaczono) | znane T0 | nowa wartość T1 | nowe złożenie T3a | nowa rodzina T4 | średnio 7 warstw | pytań na grę |
|---|---|---|---|---|---|---|
| A (stara nagroda) | 0,23 | 0,03 | 0,33 | 0 | 0,11 | 20 |
| A (nowa nagroda) | 0,27 | 0,03 | 0,30 | 0 | 0,12 | 20 |
| **P1a: sieć sama decyduje, czy pytać** (2 ziarna) | 0,30 / 0,47 | 0,07 / 0,03 | 0,40 / 0,50 | 0,03 / 0,03 | **0,17 / 0,18** | 12 |
| P1b: P1a + zakaz powtórzeń | 0,37 | 0,03 | 0,43 | 0,03 | 0,15 | 13 |
| AL (aliasy wartości) | 0,20 | **0,20** | 0,23 | 0 | 0,13 | 20 |
| B: losowe eksperymenty (2 ziarna) | 0,20 / 0,10 | 0,03 / 0 | 0,20 / 0,20 | 0,03 / 0 | 0,09 / 0,05 | 20 |
| *gracz znający prawa z treningu, ignorujący lampę* | *0,57* | *0,40* | *0,30* | *0,13* | *0,24* | 0 |
| *C: naśladowanie Bayesa (kontrola)* | *0,83* | *0,13* | *0,53* | *0,03* | *0,27* | 1 |
| *C→C / C→A: z wag C dalej Bayes / własne gry* | *0,67 / 0,57* | *0,27 / 0,17* | *0,53 / 0,43* | *0,03 / 0* | *0,26 / 0,21* | *1 / 16* |

**Test lampy:** wygrane na T0 przy lampie prawdziwej, przemieszanej i ukrytej.
- A: 0,27 / 0,10 / 0,13, czyli korzysta z odpowiedzi;
- **P1a: 0,30 / 0,27 / 0,30, czyli prawie nie korzysta;**
- C: 0,83 / 0,60 / 0,67.

**Krok 0, te same wagi A, zmienione tylko źródło pytań** (wygrane T0): własne 0,23, losowe 0,17, wybrane przez ucznia bayesowskiego 0,20, **bez pytań 0,30**. Tak samo jest u B (bez pytań 0,40, z własnymi 0,20). Według kryterium zapisanego z góry problem leży w wykorzystaniu odpowiedzi, nie w wyborze pytań.

## 1. Co sieć wykształciła sama
- **Model świata na znanych prawach.** Przewiduje odpowiedzi lampy i w grze z nich korzysta: A z pomieszaną lampą traci ponad połowę wygranych.
- **Lepszą grę z własnych doświadczeń.** We wszystkich biegach A wynik we własnych grach rośnie z rundy na rundę: P1a od 0,16 do 0,31 przy pierwszym ziarnie i od 0,16 do 0,28 przy drugim. Kontrola D z pomieszaną lampą tak nie rośnie.
- **Kiedy pytać.** W P1a sieć sama nauczyła się pytać rzadziej (20 → 12 pytań na grę) i przestała powtarzać pytania (24% → 2%), bez żadnego zakazu. To jedyna rzecz w tej grze, którą wcześniej narzucałem regułą, a którą sieć wypracowała sama z nagrody za całą grę.

## 2. Co dostała ode mnie (programistę)
- **Wybór próby.** Sieć proponuje kandydatki, ale wybiera spośród nich stała reguła: najwyższa własna szansa na TAK. Kandydatki z „wyobrażonych przykładów” też dołożyłem ja, po pilocie 2.
- **Kształt nagrody i sposób uczenia:** zwycięstwo kontra przegrana, ważenie ruchów wynikiem gry, rundy.
- **W starym trybie: kiedy pytać.** Reguła „pytaj o to, czego jesteś najmniej pewna” i limit 3 pytań z rzędu pochodzą ode mnie. Pętla pytań była więc głównie moją konstrukcją, a nie sieci.
- **W AL:** przemianowanie wartości i cel „przewiduj przykłady świata”.

## 3. Odkrywa czy zapamiętuje?
**Głównie zapamiętuje i przekłada znane części.** Na nowych prawach każdy wariant uczący się sam jest słabszy od gracza, który zna tylko prawa z treningu i w ogóle nie patrzy na lampę, z jednym wyjątkiem. Na T1 ma 0,03–0,20 wobec 0,40, na T4 0–0,03 wobec 0,13. Wyjątek to nowe złożenie znanych części (T3a): P1a 0,40 / 0,50 wobec 0,30. Kontrola pozytywna mówi to samo: na rodzinie T4 C się uczy (0,21 na nowych prawach), a A nie rusza nawet na prawach, na których trenowała. Pojedynczy wyjątek to AL na nowej wartości: 0,20 wobec 0,03 u A, więc aliasy mogły pomóc oderwać się od konkretnych kolorów i kształtów.

## 4. Czy doświadczenie zmienia sposób zdobywania wiedzy?
**W treningu tak, w obrębie jednej gry słabo.** W treningu P1a zmieniła strategię: mniej pytań i brak powtórzeń. Poprawa wzięła się jednak z tego, że **mniej pyta i lepiej zgaduje z przykładów**, a nie z lepszego eksperymentowania. Test lampy u P1a prawie nic nie zmienia, a granie bez pytań było lepsze już u A. W jednej grze odpowiedź zmienia wybraną próbę tylko w 12–33% pytań (B 12%, A 23%, AL 33%, C 28%). Krzywej „więcej poznanych światów → szybciej na kolejnym” jeszcze nie mierzyłem, bo była tylko pula 856.

## 5. Czego brakuje do samodzielnych pojęć, hipotez i mechanizmów uczenia
1. **Trwałego śladu odpowiedzi.** Sieć nie ma stanu „moje obecne przypuszczenie o prawie”, który odpowiedź by zmieniała. Odpowiedź tylko lekko przesuwa ocenę prób.
2. **Przypisania zasługi pytaniu.** Nagroda za całą grę rzadko nagradza pojedyncze dobre pytanie, więc najtańszą strategią okazało się pytać mniej.
3. **Pierwszych sukcesów w trudnej rodzinie.** Na T4 sieć zaczyna od losowych danych i nigdy nie trafia, więc nie ma się z czego uczyć. Bez demonstracji nie wystartuje.
4. **Nacisku na pojęcia ogólne zamiast konkretnych wartości.** Aliasy (AL) są jedyną wskazówką, że to pomaga (T1 0,20).
5. **Pamięci między grami.** Uczenie ciągłe jeszcze nie było mierzone.

## Propozycja: jeden minimalny eksperyment (bez nowych modułów, bez treningu, ok. 1 h na Macu)
**Test kontrfaktyczny odpowiedzi.** Biorę pary praw, które zgadzają się z pokazanym przykładem, ale dają różną odpowiedź na jedno pytanie q. Sieć dostaje historię „przykład, q, odpowiedź”, raz zgodną z pierwszym prawem, raz z drugim, i wybiera próbę. Mierzę, jak często jej próba jest poprawna według prawa zgodnego z odpowiedzią, a jak często według drugiego.
- Robię to na prawach z treningu i na nowych (T1, T3a, T4), dla A, P1a, AL, B i C jako kontroli.
- **Jak czytać wynik:**
  - nie lepiej niż przypadek → odpowiedzi nie są używane, czyli brakuje mechanizmu z punktu 1;
  - lepiej tylko na prawach z treningu → zapamiętywanie;
  - lepiej także na nowych → zaczątek odkrywania;
  - A lepsze od B → to własne doświadczenie nauczyło korzystać z odpowiedzi.

Pliki: `logs/E14/` (`*_n2*`, `*_zC*`, `*_s1_*`, `diag0_*`, `lampa_*`, `pytania_diagnoza_noc.json`, `nagroda_krok1a.json`); prerejestracja: PREREG, Iteracja 107p.
