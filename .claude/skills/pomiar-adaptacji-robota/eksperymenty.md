# Projekty eksperymentów E1–E5

## Spis
- E1 — wiedza o własnym ciele bez zadania a powrót do sprawności po nieprzewidzianej usterce (T27, T27b/T24, T29a)
- E2 — pętla PD przed opóźnieniem i za nim (T1, T2)
- E3 — zapis przestrzeni: XY, względny, populacja „komórek miejsca” (T30, T30b)
- E4 — różne drogi do 100% a przenoszenie na zadania podobne (T29, T28)
- E5 — dwa systemy w robocie: wolny planista + szybka polityka wobec jednego modelu (T26 w wersji robotycznej)

Projekty są punktem wyjścia; szczegóły (progi, budżety, liczby) ustalasz w `plans/<id>.json` i w prerejestracji.

## E1 — Czy wiedza o własnym ciele, zdobyta bez zadania, skraca powrót do sprawności po nieprzewidzianej usterce i na nowym zadaniu?

**Najbliższe prace (bramka nowości):** Cully i in. 2015 (mapa zachowań, 8 prób po uszkodzeniu, ale ok. 40 mln ocen w symulacji z góry i jedno zadanie); URSA arXiv 2508.19172 (5 h danych, 8 prób po uszkodzeniu, eksploracja nagradzana chodem, to samo zadanie po uszkodzeniu); Bongard i in. 2006 (modele siebie, ruchy rozróżniające; poprawny model w ok. połowie przebiegów); Chen i in. 2022 (7888 próbek; rozpoznanie usterki spośród dwóch klas). Najbliżej w świecie VLA (notatka `vla_adaptacja_i_odpornosc.md`): ReGround — model ciała z gaworzenia bez zadania przy zamrożonym VLA, π0.5 przy opóźnieniu 400 ms z 0,16 do 0,90 (tylko symulacja, budżet gaworzenia nieopisany); Self-Adaptive VLA — 46–49% odzysku po 1 nieudanej próbie i 80–84% po 6, ale tylko dla rodzajów zmian widzianych w dotrenowaniu. Brakuje: wiedza o ciele bez zadania → usterka spoza przewidzianej rodziny → NOWE zadanie → próby do kryterium wobec ucznia bez tej wiedzy.

**Ciała:** C1 — `src/sim/arm.py` (`Arm`, `ArmParams`, `tasks()`, `rollout()`; moment, opóźnienie); C2 — `src/sim/so100.py` (`So100`, `So100Params`, `explore_ctrl()`; serwa pozycyjne, opóźnienie komendy; wariant `So100Torque`).

**Zadania:** A — dojście do losowych celów w przestrzeni stawów (`tasks()`); B — nowe, nieobecne w poznawaniu ciała i w treningu L1, o innej strukturze (np. śledzenie celu przez kilka punktów pośrednich albo cele w wydzielonym, nieodwiedzanym rejonie). Odległość B od A z parametrów zadania.

**Usterki** (w symulatorze, nieznane uczniom): U1 osłabiony napęd jednego stawu (moment lub wzmocnienie serwa × 0,5); U2 zablokowany staw; U3 ciężar na końcówce; U4 opóźnienie + 3 kroki; U5 odwrócony kierunek jednego napędu. Rodzina „przewidziana” dla L5: U1 i U3.

**Uczniowie:**
| Uczeń | Rola | Opis |
|---|---|---|
| L0 | bez_mechanizmu | od zera po usterce |
| L1 | inny | mistrz zadania A na zdrowym ciele (do plateau), po usterce dostrajany do B |
| L2 | badany | model ciała z gaworzenia bez zadania (N epizodów losowych ruchów; wzorzec `src/learning/world_model.py`: `train_wm`, `adapt`, `ModelArm`), po usterce k losowych prób, potem planowanie lub trening w modelu na B |
| L3 | badany | jak L2, ale próby po usterce wybierane według niezgody zespołu modeli |
| L4 | klasyka | identyfikacja parametrów (`sysid.py` dla C1, `sysid6.identify6` dla C2) z prób po usterce + regulator lub kompensacja; dla C2 także „wyślij cel” |
| L5 | inny | losowanie fizyki w rodzinie „przewidzianej” (U1, U3) |
| L2-pom | kontrola_negatywna | L2 z pomieszanymi wejściami modelu, ta sama liczba parametrów |
Dodatkowo „usterka zerowa” (zdrowe ciało, tylko nowe zadanie B). L1, L2, L5 dostają ten sam budżet prawdziwych epizodów przed usterką.

**Miara:** próby po usterce do kryterium na zadaniu B (np. J ≤ 1,25 × J najlepszego ucznia na zdrowym ciele, sustain 3, budżet 50); dodatkowo: czy i po ilu próbach uczeń wykrył i nazwał usterkę (L2–L4).

**Przewidywania (wpisz prawdopodobieństwa):** P1 — L2 < L0 na U2, U4, U5; P2 — L3 < L2; P3 — L5 dobre na U1 i U3, słabe na U2, U4, U5; P4 — L4 bardzo dobre na U1, U3, U4, U5, słabe na U2; P5 — L1 zaczyna po usterce gorzej niż L2. Ryzyko z góry: L2 może przegrać z L4 (lokalne zmiany szkodzą modelom świata) — to ważny wynik.

**Rdzeń, jeśli całość za długa:** C1 i C2; U1, U2, U5; L0, L2, L3, L4; 12 ziaren.

## E2 — Pętla PD przed opóźnieniem i za nim (T1, T2)

Ta sama para (K_P, K_D) liczona na świeżym stanie (jak wewnątrz serwa) i na stanie opóźnionym (jak dotąd w `src/sim/arm.py`); uczniowie: sama sieć, PD + sieć, sam PD; siatka opóźnienie × tarcie lepkie. Najpierw liniowy model jednego stawu na papierze: granica τ ≈ (K_D + b)/K_P (dla K_P = 4,0, K_D = 0,2, b = 0,09: ok. 7,3 kroku). Przewidywanie: rusztowanie przegrywa poza zakresem tylko w wariancie „za opóźnieniem”. Kontrola negatywna: opóźnienie zerowe.

## E3 — Zapis przestrzeni (T30, T30b)

Ten sam uczeń z wejściem: XY bezwzględne; wektor do celu względem chwytaka; populacja „komórek miejsca”. Uczy się w jednym rejonie i skali; test: nowe położenia, skale, obroty. Kontrole: populacja z pomieszanym przyporządkowaniem (te same liczby, zniszczony sens przestrzenny); zadanie wymagające dokładnego położenia bezwzględnego (tam zapis względny może przegrać). Literatura: zapis względny do celu 83,1% wobec 0% dla współrzędnych świata (arXiv 2410.12124) — E3 dodaje populację i rozdziela położenie, skalę i obrót.

## E4 — Różne drogi do 100% a przenoszenie (T29, T28)

Drogi do plateau na zadaniu A: poprawka między powtórzeniami, naśladowanie, uczenie ze wzmocnieniem, model ciała + planowanie; każda także z odmianami zadania A (tempo, rozmiar, położenie). Potem pięć zadań podobnych, ale innych, w ustalonych odległościach; miara: próby do kryterium na każdym i łączny budżet. Pułapka: ziarna różnią się przenoszeniem przy tym samym wyniku na A — porównuj drogi przy rozrzucie ziaren.

## E5 — Dwa systemy w robocie (T26)

Wolny planista (niska częstotliwość, wysyła podcel lub wektor) + szybka polityka; wobec jednego modelu tej samej łącznej wielkości i budżetu, pary z przeciętym kanałem i pary z wiadomościami-atrapami; wariant, w którym szybka polityka może odsyłać planiście sygnał (postęp, niepewność). Miara: próby do kryterium na nowym zadaniu i po zmianie dynamiki. Literatura: przy równym budżecie jeden agent zwykle dorównuje wielu (modele językowe) — przewiduj ostrożnie. Z notatki `vla_dwa_systemy.md`: nikt nie porównał robota dwusystemowego z jednym modelem tej samej wielkości z kontrolami kanału i atrap; szybka część często ignoruje wiadomość (czułość wykonawcy na plan 0,6%, po wymuszeniu 42,6%; arXiv 2609.30833); pełne sprzężenie gradientów szkodzi, odcięcie gradientu pomaga (arXiv 2505.23705); polityka trenowana synchronicznie spada z 97,5% do 61,4% przy odświeżaniu planu co 2 s, a z wiekiem wiadomości na wejściu wraca do 95,5% (arXiv 2611.01011). Kontrola obowiązkowa: wymazanie wiadomości w czasie testu.
