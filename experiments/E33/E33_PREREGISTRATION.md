# E33: czy robot umie policzyć, gdzie jest jego punkt, gdy zasłania go ramię

Zapisane 24.12.2026 przed policzeniem czegokolwiek tą metodą na robotach 236–247. Tylko zapisy E31, bez symulatora, bez uczenia sieci, 0 USD.

## Dane

- **Strojenie:** 4 życia robotów 198, 199, 212, 213 (uczeń C, `logs/E31/pilot/petla2`).
- **Test:** 24 życia ucznia C, roboty 236–247, dwa zestawy celów (`logs/E31/egzP`, `egzP2`). Te zapisy znam z E31 i E32, także częstość zasłonięć, ale nie z tej metody.
- Metoda widzi enkodery i położenie punktu tylko w pozach, w których był widoczny. Prawdziwe położenie zasłoniętego punktu służy wyłącznie do oceny. Każde przewidywanie używa tylko przeszłości.

## Metoda (`e33.py`, zamrożona)

Punkt jest przyczepiony do sztywnej części ciała, więc ma 3 stałe liczby w układzie tej części. Do tego 6 liczb kamery na świat. Dopasowanie po każdej widzianej pozie.

- **G0:** model ciała z dzieciństwa bez zmian.
- **G1 (badana):** po każdym okresie robot doszlifowuje model ciała na widzianych pozach z całego dotychczasowego życia. Przeguby, których w dzieciństwie nie poznał (skala poniżej 0,5), traktuje jak nieznane.
- **C:** przewidywanie ucznia z E31, zapisane w trakcie jego życia. Zna prawdziwe położenie punktu tuż przed ruchem.

**Uproszczenie na korzyść G0 i G1:** wiedzą, kiedy świat się zmienił.

## Tezy

Jednostką jest robot (mediana po jego pozach z obu zestawów). Bootstrap mediany po robotach, rng(0), 10 000, przedział 99%.

| Teza | Treść | Szansa |
|---|---|---|
| **H1 (główna)** | punkt zasłonięty po co najmniej 3 widzianych pozach: mediana błędu ≤ 10 px | 0,3 |
| H2 | przy pierwszym zasłonięciu G1 myli się mniej niż C | 0,95 |
| H3 | doszlifowanie modelu ciała pomaga: G1 lepsze od G0 na wszystkich zasłoniętych pozach | 0,85 |

- **H1:** POTWIERDZONE, gdy cały przedział ≤ 10 px; ODRZUCONE, gdy cały > 10 px; inaczej NIEROZSTRZYGNIĘTE. Próg pochodzi z raportu E32. Liczą się roboty z co najmniej 5 takimi pozami.
- **H2, H3:** iloraz błędów. POTWIERDZONE, gdy przedział < 1 i mediana ≤ 0,9; ODRZUCONE, gdy cały > 0,9; inaczej NIEROZSTRZYGNIĘTE.

**Tylko opisowo:** wszystkie zasłonięte pozy, podział według liczby widzianych póz i okresu życia, oraz ta sama metoda na prawdziwych pomiarach BootsTAPIR (6 robotów, `egzW`, pozy o pewności ≥ 0,5).

## Co pokazało strojenie (bez wartości dowodowej)

- G1: 11,7 px po ≥ 3 widzianych pozach (84 przypadki), 15,9 px dla wszystkich 300 zasłoniętych. Przy pierwszym zasłonięciu 15,2 px wobec 53,3 px u C.
- W późniejszych okresach życia błąd maleje.
- Trzy zestawy ustawień dały podobne wyniki; zostały domyślne.
- Z dopasowania używającego całego życia naraz (z przyszłością) wychodzi 4–15 px: to przybliżona granica metody.
