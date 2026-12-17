# E0: raport końcowy

**Werdykt: GO**, w wąskim znaczeniu. Mały uczony model naprawdę zmienia decyzję pod wpływem wyniku własnej próby, i to go ratuje przed porażką. Prosty próg robi jednak dokładnie to samo. Zweryfikowaliśmy procedurę, a nie nową zdolność.

**Brakujące materiały:** dokumenty `00`–`06` i `E0_pilot_ODE.zip` nie dotarły. Pracowałem na podstawie polecenia, a pilotaż przeliczyłem od nowa.

| | Trafienia | Obie decyzje w parze poprawne |
|---|---|---|
| Uczony model z historią (M1) | 100% | 100% |
| Ten sam model, pamięć tasowana | 49% | 23% |
| Ten sam model, zapis z innego świata | 0% | 0% |
| Najlepsza stała akcja | 50% | 0% |
| Prosty próg | 100% | 100% |
| Wzór fizyczny | 100% | 100% |

## Odpowiedzi

1. **Czego model się nauczył?** Że po małym przesunięciu sondy trzeba pchnąć mocno, a po dużym słabo. Wystarczyły 64 własne interakcje. **ZMIERZONE**
2. **Czego nie udowodniliśmy?** Samodzielnego zapamiętywania, rozpoznawania złej pamięci, uczenia się uczenia ani działania poza znanymi światami. **WNIOSEK**
3. **Czy doświadczenie przyczynowo zmieniło decyzję?** Tak. Podmiana samego zapisu zmieniła 512 z 512 decyzji, a placebo 0 z 512. **ZMIERZONE**
4. **Czy zmiana poprawiła wynik?** Tak: 100% trafień zamiast najwyżej 50% bez historii. **ZMIERZONE**, granica 50% **WYPROWADZONA MATEMATYCZNIE**
5. **Czy klasyczna automatyka robi to równie dobrze?** Tak, a w nowych światach lepiej: 100% wobec 12% przy tłumieniu 2. **ZMIERZONE**
6. **Czy model sam zapamiętuje?** Nie ma na to dowodów. Używa zapisu, który podaje mu program. **ZMIERZONE** (z budowy eksperymentu)
7. **Nowa wiedza czy sprawdzenie infrastruktury?** Sprawdzenie infrastruktury. Pożyteczna obserwacja: 256 epizodów w dwóch światach dało 18% w trzecim, a 256 epizodów w wielu światach 100%. Jest zgodna z tym, co wiadomo o uczeniu maszynowym. **WNIOSEK**
8. **Czy to przybliża nas do rozwijającego się mózgu?** Tylko pośrednio: mamy test, który odróżnia używanie doświadczenia od udawania. Sama zdolność jest elementarna. **WNIOSEK**
9. **Co uprościć albo porzucić?** Porzucić zadania z dwoma ukrytymi światami i stałym celem, bo wystarcza im próg. Nie powiększać sieci. Do każdego przyszłego eksperymentu z pamięcią dodawać podmianę zapisu, placebo, prosty próg i nieznany świat. **WNIOSEK**
10. **Jeden następny eksperyment?** E1: czy model nauczy się, kiedy pamięć jest nieaktualna i kiedy opłaca się zmierzyć od nowa. **HIPOTEZA**, że to właściwy krok

## Ograniczenia

- Jeden wymiar, idealna fizyka, szum tylko w pomiarze. **ZMIERZONE**
- 8 niezależnych ziaren: wynik 8 na 8 pozwala twierdzić tylko, że próg zalicza co najmniej 69% tak uczonych modeli. **WYPROWADZONE MATEMATYCZNIE**
- Przeniesienie na SO-101 lub inne zadania: **NIEZWERYFIKOWANE**
- Zgodność z dokumentami 00–06: **NIEZWERYFIKOWANE**

## Pliki

[Audyt](E0_METHODOLOGICAL_AUDIT.md) · [Prerejestracja](E0_PREREGISTRATION.md) · [Środowisko](E0_ENVIRONMENT_VALIDATION.md) · [Nauka](E0_TRAINING_REPORT.md) · [Wyniki](E0_RESULTS.md) · [Przyczynowość](E0_CAUSAL_ANALYSIS.md) · [Próby obalenia](E0_RED_TEAM.md) · [Werdykt](E0_GO_NO_GO.md) · [Następny eksperyment](E0_NEXT_EXPERIMENT.md) · [Odtworzenie](README.md)
