# E14, kierunek 3 — koszt pytania 1 / 0,5 / 0 (2026-12-13)

**Werdykt wg prerejestracji (Iteracja 107s): sukces NIE.** Tańsze pytanie sprawia, że sieć pyta więcej, ale jej pytania są mniej informacyjne, z odpowiedzi nadal nie korzysta, a na nowych prawach nie wygrywa więcej. 1 ziarno, więc to sprawdzenie działania, nie tendencja.

Ten sam uczeń P1a (sam decyduje, czy pytać), ten sam budżet: 240 tys. interakcji i 8000 kroków nauki. Gra ma limit 60 interakcji. Każdy model grał przy każdym koszcie te same 210 gier.

| uczony przy koszcie | gra przy koszcie | pytań na grę | pytania informacyjne* | wygrane T0 | **wygrane na nowych prawach** |
|---|---|---|---|---|---|
| 1 | 1 | 12,4 | 35% | 0,30 | **0,17** |
| 1 | 0 | 20,8 | 27% | 0,40 | 0,16 |
| 0,5 | 1 | 13,1 | 34% | 0,40 | 0,13 |
| 0,5 | 0,5 | 16,9 | 30% | 0,43 | 0,14 |
| 0 | 1 | 12,5 | 34% | 0,37 | 0,16 |
| 0 | 0 | 21,4 | 25% | 0,40 | 0,18 |

\* odsetek pytań, których wynik był niepewny dla ucznia bayesowskiego znającego całą gramatykę.

**Wykorzystanie odpowiedzi** (testy kontrfaktyczne, Δ na nowych prawach): koszt 1: 0,00; koszt 0,5: −0,01; koszt 0: 0,00. Wszystkie przedziały obejmują zero, także dla wyników prób.

## Co z tego wynika
- **Mniejszy koszt to więcej pytań:** 12 przy koszcie 1, ok. 21 przy koszcie 0. Każde kolejne pytanie jest jednak średnio mniej informacyjne (35% → 25%), a odpowiedzi nadal nie zmieniają prób. Zgodnie z Twoim zastrzeżeniem samo zwiększenie liczby pytań nie jest sukcesem.
- **Na nowych prawach** żaden model uczony przy tańszym pytaniu nie jest lepszy od uczonego przy koszcie 1 (0,13–0,16 wobec 0,17 przy koszcie 1).
- **Czego nie umiem wyjaśnić:** na znanych prawach wszystkie modele wygrywają więcej, gdy w ocenie pytania są darmowe (0,30 → 0,40 u tego samego modelu). Prób jest tyle samo, odpowiedzi nie są wykorzystywane, więc to nie wiedza z pytań. Możliwe, że dłuższa historia zmienia zachowanie sieci w inny sposób. [NIE SPRAWDZONE]
- **Uczenie z własnych gier działa przy każdym koszcie:** pole rośnie z rundą, przy koszcie 0 z 0,20 do 0,35.

## Przewidywania (z góry → wynik)
- więcej pytań przy koszcie 0 — 0,85 → **tak**;
- Δ dla pytań > 0 — 0,2 → **nie**;
- wygrane na nowych prawach lepsze o ≥ 0,03 — 0,2 → **nie**;
- pytania bardziej informacyjne przy koszcie 0 — 0,4 → **nie** (mniej).

## Ograniczenia
- 1 ziarno.
- Sieć liczy zdarzenia w grze najwyżej do 63, a zapisy w treningu są obcinane do 320 znaków. Długie gry przy tanich pytaniach są dla niej częściowo nowym terenem.
- Trzy razy zabrakło pamięci karty. Poprawiłem to (mniejsze paczki) i wznowiłem z zapisanego stanu. Wyniki są pełne.

## Wniosek dla głównego pytania
Tańsze pytania nie nauczyły sieci korzystać z odpowiedzi. Brak wykorzystania odpowiedzi nie bierze się więc z ekonomii gry. Wygląda na ograniczenie tej budowy sieci albo sposobu uczenia, czyli tego, co w analizie nazwałem brakiem stanu przypuszczenia. Dlatego test dzieciństwa w tej samej sieci ma moim zdaniem małą szansę coś pokazać w Pracowni.

Pliki: `logs/E14/koszt_*.json`, `logs/E14/koszt_kontrfakt_*.json`, `logs/E14/r2_A_N0_s0_b240k_n2_p1a_k0*`.
