<!--
JAK UŻYĆ: wklej wszystko poniżej linii lokalnemu agentowi (gałąź pomiary-lokalne). Źródło: recenzja pilota E14 z 2026-12-12.
-->

**E14 — poprawki przed biegiem głównym (nic nie wynajmujemy, dopóki to nie jest zrobione).** Tylko symulacja / wersja tekstowa, Mac, 0 USD.

1. **Kontrola pozytywna T4:** sieć uczona wprost na rodzinie T4. Jeśli ~0 — T4 do zmiany, zanim cokolwiek wynajmiemy.
2. **Test lampy na już wytrenowanych modelach (bez ponownego treningu):** każdy model gra trzy razy te same gry: A1 prawdziwe odpowiedzi lampy, A2 przemieszane odpowiedzi lampy, A3 lampa ukryta (prawdziwy sędzia nadal ocenia). To odpowiada wprost, czy model w grze KORZYSTA z odpowiedzi świata. Spadek A1 → A2/A3 = korzysta.
3. **Popraw kontrolę D:** `pomieszaj()` miesza odpowiedzi lampy PO obliczeniu wag treningowych z prawdziwych wyników — część informacji o sukcesie zostaje. Mieszaj przed liczeniem wag (i wszystkiego, co od nich zależy), dodaj test, który to pilnuje, i przelicz D. W raporcie pilota złagodź wniosek z D.
4. **Diagnoza pętli pytań:** A i AL na T4 zużywają średnio ~23 pytania na grę (AL: limit w 29 z 30 gier), a odsetek pytań informacyjnych (wg ucznia bayesowskiego) mają NIŻSZY niż losowe B (20% wobec 27%). Sprawdź: jaki jest rozkład pytań, czy sieć powtarza podobne pytania, czy pytanie w ogóle zmienia jej następną próbę (różnica rozkładu akcji przed/po odpowiedzi). Zaproponuj poprawkę dopiero po diagnozie i napisz mi ją przed wdrożeniem.
5. **Statystyka i prerejestracja (E14.json, E14_analiza.py):**
   - brak istotności = NIEROZSTRZYGNIĘTE, nigdy ODRZUCONE (odrzucenie tylko przy zapisanym z góry progu równoważności);
   - wszyscy gracze odniesienia (w tym „zna prawa z treningu, ignoruje lampę”) na TYCH SAMYCH grach i planszach co ramiona;
   - bootstrap sparowany po ziarnach (losujemy ziarna, a dla każdego wszystkie wielkości puli razem), nie pojedyncze wyniki;
   - nie jedna odłożona rodzina T4 — rotacja: każda z „osobnych” rodzin (KOLEJNOSC, LICZBA, MIEJSCE) po kolei jako odłożona;
   - obok liczby ruchów raportuj **odsetek wygranych gier** w każdej warstwie;
   - główne kryterium krzywej: krzywa A (i AL) po wielkości puli poprawia się SZYBCIEJ niż krzywa B (interakcja ramię × pula), a nie tylko spada;
   - zapisz wprost: przy stałym budżecie 240 tys. ruchów pula 10 daje ~24 tys. ruchów na świat, pula 856 ~280 — dodaj wariant ze stałym budżetem NA ŚWIAT dla co najmniej jednego ramienia albo opisz to jako ograniczenie;
   - negatywny wynik opisz jako ograniczenie tej architektury, sposobu treningu i budżetu — nie jako zamknięcie pytania.
6. **Zapis stanu treningu co ~15 min i wznawianie** (wymóg przed wynajmem).
7. **Kod pod CUDA:** jawny wybór urządzenia (`cuda` gdy dostępne), test jednej komórki. Na wynajętej maszynie najpierw krótki pomiar wydajności (jedna komórka), dopiero potem cena całości i pytanie do mnie.

Potem raport (krótki, po polsku) i dopiero wtedy decyzja o wynajmie. Nic płatnego bez mojego „tak”.
