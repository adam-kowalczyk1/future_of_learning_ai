<!--
JAK UŻYĆ: wklej wszystko poniżej linii lokalnemu agentowi (gałąź pomiary-lokalne). Decyzja użytkownika z 2026-12-12: P1, P2 później jako punkt odniesienia; jedna zmiana naraz.
-->

**E14 — pilot pytań na Macu (0 USD; żadnego AWS ani płatnych usług).** Zasada: **jedna zmiana mechanizmu naraz**, kryteria oceny zapisane przed pomiarem (dopisek do prerejestracji).

**Krok 0 — diagnoza na istniejących wagach (bez treningu, najpierw):** dla A, AL, B, C te same gry przy tym samym budżecie ruchów, cztery warianty pytania: (a) pytanie własne sieci, (b) pytanie losowe, (c) pytanie wybrane przez ucznia bayesowskiego (wysoka wartość informacji), (d) brak pytań. Sieć ZAWSZE sama wybiera rozwiązanie. Mierz: wynik, oraz **czy po odpowiedzi zmienia się faktycznie wybrana próba** (nie tylko przewidywane prawdopodobieństwo sukcesu tej samej próby). Interpretacja z góry: duża poprawa przy (c) = problem w wyborze pytań; brak poprawy = problem w wykorzystaniu odpowiedzi.

**Krok 1 — nagroda (osobno, przed P1):** obecnie zwycięstwo w 30. ruchu daje 1/30, a przegrana z 50% trafień 0,15 — przegrana może być „warta” więcej niż późne zwycięstwo. (a) Policz z logów, jak często tak się działo. (b) Nowa nagroda, w której **każde zwycięstwo jest warte więcej niż dowolna przegrana** (np. zwycięstwo 0,5 + 0,5 × szybkość, przegrana najwyżej 0,4 × odsetek trafień). Przetestuj samą zmianę nagrody, bez innych zmian.

**Krok 2 — P1a:** sieć sama wybiera, czy pytać, czy próbować (bez wymuszonej próby po 3 pytaniach), uczona z nagrody za całą grę; BEZ zakazu powtórzeń. Nagroda: ta, która wygra w kroku 1.

**Krok 3 — P1b:** jak P1a + zakaz powtarzania tego samego pytania; zakaz **resetuje się po zmianie prawa świata i przy nowej planszy** (ta sama trójka może wtedy dać inną odpowiedź).

**Krok 4 — kontrola C→C vs C→A:** z IDENTYCZNEGO zapisanego stanu C dwa warianty przy równym dodatkowym budżecie: dalsze naśladowanie Bayesa (C→C) i dalsza nauka z własnych gier (C→A). Obecne CA (20% danych Bayesa, potem własne gry) zostaje jako dodatkowy wariant, nie jako ta kontrola.

**P2** (pytanie o to, co najbardziej zmieni najlepszą próbę) — nie teraz; później jako punkt odniesienia.

**Miary w każdym kroku:** wynik i odsetek wygranych na znanych prawach i T1–T4 wobec gracza „zna prawa z treningu, ignoruje lampę” na tych samych grach; pytań na grę; odsetek powtórzeń; odsetek pytań informacyjnych; zmiana wybranej próby po odpowiedzi. 1 ziarno = sprawdzenie działania, nie tendencja. Raport krótki, po polsku, po każdym kroku albo zbiorczo; potem decyzja o biegu głównym.
