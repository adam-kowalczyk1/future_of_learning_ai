# Raport E16-1b — diagnostyka odszumionej etykiety wartości doświadczenia (2026-12-14)

Wykresy: `to_human/RAPORT_E16b.html`. Dane: `logs/E16b/diag/*.npz` (36 światów × 4 migawki × 16 kandydatów × 8 powtórek), analiza: `logs/E16b/analiza.json`. Prerejestracja: PREREG, Iteracja 110 (kryteria zapisane i zacommitowane przed pomiarem). Dotychczasowych światów ani ziaren testowych E16 **nie użyłem do żadnej decyzji** (trening: ziarna 200–211; walidacja: nowe ziarna 400–405, oba klocki). Projekt kolejnego kierunku: `to_human/E17_PROJEKT_TEORETYCZNY.md`.

## Decyzja: ZAMYKAM wariant (zgodnie z regułą z prerejestracji, bez dalszego strojenia)
Wybrana wyłącznie na treningu kombinacja: etykieta A1 (spadek błędu po bloku 5 pchnięć, średnia 4 powtórek aktualizacji) + ridge. Wyniki na światach walidacyjnych (12 jednostek):

| kryterium | wynik | próg | |
|---|---|---|---|
| K1 powtarzalność etykiety | **0,857** | ≥ 0,5 | spełnione |
| K2 przewidywalność (Spearman z etykietą z niezależnych powtórek) | **0,108 [0,016; 0,196]**, R² 0,029 | ≥ 0,15 | **niespełnione** |
| K3 uporządkowanie wg wartości dla zadania | Spearman **0,111 [0,008; 0,219]**; najlepsze proste odniesienie (log niezgody V) 0,173 | ≥ 0,15 i ≥ odniesienie + 0,05; top-1 +0,40 | **niespełnione** |
| K4 spójność klocków | KW 0,22, PR 0,00 (z TV); oba dodatnie z etykietą | oba dodatnie | spełnione |

## Co to znaczy
1. **Szum był do usunięcia — i został usunięty.** Powtarzanie aktualizacji na tych samych doświadczeniach daje etykietę zgodną sama ze sobą na 0,76–0,86 (A0 bez powtórek 0,68, a wcześniej w E16 sygnału nie było wcale). Prawda dla zadania (TV) też jest powtarzalna (0,85), więc porównanie z nią jest wiarygodne.
2. **Ale etykiety nie da się przewidzieć z tego, co system widzi o kandydacie.** Wiarygodna wartość doświadczenia istnieje (kandydaci różnią się powtarzalnie), lecz 18 cech opisujących pchnięcie (cechy geometryczne, przewidywany skutek, niezgoda, szum, koszt, nowość, kontekst) wyjaśnia z niej zaledwie Spearman ≈ 0,1. Sieć (MLP) jest gorsza od ridge (R² silnie ujemne). Trening: LOO Spearman 0,01–0,09.
3. **Efekt jest wyraźnie zależny od klocka:** na KW Spearman z TV 0,22, na PR 0,00. Taka niestabilność jest dokładnie tym, czego K4 miało pilnować — tu K4 przeszło tylko dlatego, że chodziło o znak względem etykiety.
4. **Nic nie bije prostego odniesienia:** log przewidywanego szumu (V) sam daje 0,173, nasz wybór 0,111; strojona reguła E16-0 −0,03, koszt +0,04, nowość +0,02. Dłuższy horyzont (A2: 0,165) i etykieta zadaniowa (A3: 0,164 [0,051; 0,282]) są eksploracyjnie lepsze, ale (a) nie zostały wybrane na treningu, (b) i tak nie przekraczają odniesienia V + 0,05, (c) na PR ≈ 0,04–0,05. Nie wolno ich teraz przełączać — to byłoby strojenie po wyniku.
5. **Wniosek [INFERRED]:** w tym układzie wartość doświadczenia zależy od szczegółów pchnięcia, których zbiór cech nie opisuje (region przestrzeni, dokładne położenie względem krawędzi/osi). Zamknięcie dotyczy tej konstrukcji (jedno pchnięcie jako jednostka doświadczenia, 18 cech, ridge/MLP, 300-pchnięciowy budżet), nie ogólnej możliwości uczenia wyboru doświadczeń.

## Co zostaje otwarte
- Mamy teraz **sprawdzoną maszynerię klonów i powtórek** (taniej: 10 minut na Macu dla 36 światów), która mierzy wartość dowolnej decyzji kontrfaktycznie na własnym doświadczeniu. Można ją wykorzystać do pytania z projektu E17 (kiedy aktualizować / zachować / adaptować tymczasowo), gdzie sygnały decyzji są bogatsze niż cechy jednego pchnięcia.
- Ograniczenie: TV to wartość dla przewidywania skutków w pchnięciach zadaniowych, nie sukces na 50 celach; ten związek nie był mierzony.

## Projekt kolejnego kierunku (bez implementacji): `to_human/E17_PROJEKT_TEORETYCZNY.md`
Najważniejsze: (1) zapas dla bramki „kiedy aktualizować” z danych E16 to realnie ok. +3 pp (górna granica ok. +5 pp) i wymaga znajomości typu świata; (2) przy stole 10° uczenie szkodzi także przy pchnięciach losowych i **psuje też stary świat** (−0,30), a w skanie treningowym podnosi błąd modelu w nowym świecie — to nie jest zwykłe „zapominanie”; (3) siedem konkurencyjnych wyjaśnień (zapominanie, sprzeczne dane przy braku zmiennej kontekstowej, przeuczenie, wykorzystywanie błędów modelu przez planistę, niewrażliwość zadania, zanieczyszczony bufor w A→B, zapadnięcie różnorodności zespołu) i sześć eksperymentów, które je rozróżniają, z kryteriami zatrzymania. Jeśli przyczyną okaże się zwykła optymalizacja, poprawką jest parametr, nie nowy mechanizm.

## Koszt i uczciwość
0 USD; zbieranie danych ok. 10 minut na 10 procesach; testy kontroli dodatniej i ujemnej potoku analizy (dane syntetyczne) przeszły (`tests/test_e16b.py`). Przewidywania z prerejestracji: K1 spełnione (0,6 — trafione), K2 (0,25 — nie), K3 (0,15 — nie), KONTYNUUJ (0,10 — nie).
