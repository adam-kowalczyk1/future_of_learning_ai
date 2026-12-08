# Live Imitation (Stanford IRIS, 2026) — wpis od użytkownika (2026-12-08 19:12 UTC)

Link użytkownika: https://x.com/aneeshers/status/2130012198521167876 (Aneesh Muppidi). x.com, news.ycombinator.com i aneeshers.github.io są zablokowane w sieci tej sesji; arXiv nie zwraca tej pracy (zapytanie po tytule i autorze, 2026-12-08). Wszystko poniżej to [SNIPPET] z wyszukiwarki, streszczającej stronę projektu (https://aneeshers.github.io/live-imitation/), README (https://github.com/Aneeshers/live-imitation) i omówienie i10x — NIESPRAWDZONE u źródła.

- Metoda: polityka uczona od losowych wag w trakcie działania robota; operator pokazuje i przejmuje sterowanie, gdy robot błądzi (reguła danych jak HG-DAgger — uczenie na krokach człowieka z udanych epizodów); robot używa najnowszych wag przy każdym zapytaniu, także w środku epizodu; polityka dyfuzyjna; opcjonalnie RL. Po 10 udanych pokazach ustala normalizację i zaczyna uczenie.
- Wyniki (autorów): 9 zadań dwuręcznych na prawdziwym robocie; 7 z nich 88–100% sukcesu w 17–40 min od włączenia robota; 2 najtrudniejsze 63–69% w ciągu godziny; nalewanie wina 100% po 22 min.
- Porównania: Online HG-DAgger, EXPO-FT, HIL-SERL na 4 zadaniach; wg omówienia linie bazowe najpierw zbierały 30 pokazów i trenowały offline — to nie jest równy budżet.
- Ograniczenia (wg omówienia): człowiek dalej potrzebny cały czas; każdy wynik z 16 prób oceny (16/16 to przedział ufności mniej więcej 80–100%); jedno stanowisko, jedno zadanie na sesję.

Znaczenie dla projektu [WNIOSEK]: najbliższa praca do naszej miary na prawdziwym robocie, ale mierzy czas do nauki NOWEGO zadania od zera, a nie powrót po zmianie ani przenoszenie na zadanie podobne. Koszt to czas człowieka — do rejestru kosztów trzeba liczyć minuty i liczbę przejęć sterowania. Przy SO-100 z ramieniem-liderem to naturalny sposób na pierwsze uczenie na prawdziwym ramieniu.
