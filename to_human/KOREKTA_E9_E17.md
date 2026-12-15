# Korekta wniosków E9–E17: zjazdy klocka (2026-12-15)

**Co się stało.** W symulatorze jest łata o losowym, czasem prawie zerowym tarciu. Na pochylonym stole klocek zjeżdżał z niej po nieskończonym blacie na dziesiątki metrów. Takie „skutki” stanowiły ok. 4–5% pchnięć na stołach i wchodziły do nauki jako zwykłe przykłady.

**Dowód przyczynowy (E17-1R, Iteracja 116).** Te same 24 pary co w E17-1, ten sam kod (bez filtra odtwarza stare wyniki co do liczby), zmienione tylko przejścia > 0,15 m:

| standardowe uczenie, 300 pchnięć | pierwotne dane | zjazdy obcięte | zjazdy pominięte |
|---|---|---|---|
| stoły 14° i 7°: sukces − zamrożone | −0,184 [−0,250; −0,119] | +0,032 [+0,012; +0,050] | +0,007 [−0,011; +0,027] |
| stary świat: sukces − zamrożone | −0,322 [−0,420; −0,230] | −0,005 [−0,028; +0,022] | −0,007 [−0,031; +0,019] |

Zapisane z góry kryterium „zjazdy wyjaśniają większość szkody” jest spełnione w obu wariantach. **Uczenie na stole nie szkodzi i nie niszczy starej wiedzy**, gdy dane są poprawne (połowa każdego wsadu to stare dane).

## Status wcześniejszych wniosków
| badanie | wniosek | status po korekcie | podstawa |
|---|---|---|---|
| E9, E10, R4 | ciekawość i pętla samodoskonalenia prawie nic nie wnoszą; 5 sieci lepsze od 1 | **potwierdzone** | stół poziomy, brak zjazdów (audyt danych: maks. 0,17 m) |
| R4b (b), stół 10° | hipotezy LLM nie lepsze od klasyki | **potwierdzone** | łata wyłączona |
| E15, teza główna | celowe dzieciństwo nie przyspiesza nauki (K3 − K0) | **potwierdzone** | bez stołu +0,017 [−0,010; +0,045] |
| E15, dzieciństwo + 300 pchnięć dorównuje nauce od zera na 2300 | było +0,031 | **podważone, znak odwrócony** | bez stołu −0,098 [−0,123; −0,074]; na innym klocku nawet przy równych 300 pchnięciach −0,067 [−0,111; −0,023] |
| E15, „stołu nie da się nauczyć od zera” | sukces ok. 0,03 | **podważone** | artefakt; specjalista stołu w E17-3 ma 0,62 |
| E15-B, połowa budżetu na dzieciństwo pomaga | +0,051 | **podważone** | zysk brał się ze stołu; wg audytu bez stołu −0,027 [−0,045; −0,009] |
| E16 | wyuczony wybór doświadczeń nie działa | **potwierdzone dla światów bez stołu** | bez stołu E16-1 − E16-0 −0,019 [−0,034; −0,003]; ok. ¼ światów treningowych była skażona, więc powrót do kierunku wymaga replikacji |
| E16-1b | etykieta nieprzewidywalna | **potwierdzone z zastrzeżeniem** | część etykiet skażona |
| E16, E17-0/1/2 | **uczenie szkodzi na stole i niszczy starą wiedzę** | **obalone** | E17-1R: −0,184 → +0,032 / +0,007; stary świat −0,322 → −0,005 / −0,007 |
| E17-0 | tempo ×¼ jako lekarstwo | **podważone** | na poprawionych danych standard nie szkodzi; ×¼ i standard podobne (+0,038 i +0,032) |
| E17-0, X4 | wykrywanie stołu z własnych błędów | **wymaga replikacji** | zjazdy ułatwiały wykrycie; inne zmiany nieskażone |
| E17-0 (X5), E17-1, E17-2 | łańcuchy A→B: stół psuje start następnego świata | **podważone** | ta sama przyczyna; łańcuchów nie powtórzyłem |
| E17-1 | korzyści na klocku, napędzie, tarciu i rozmiarze | **potwierdzone** | światy bez zjazdów |
| E17-2 | bramka = losowe przerzedzenie | **potwierdzone poza stołem**; jej ocena na stole bez znaczenia | problem, który miała leczyć, nie istniał |
| E17-3 | wspólny model potrzebuje kontekstu | **potwierdzone** | E17-4 w świecie bez łaty i bez obcinania: ORACLE −53% błędu wobec MIX |

Wiersze „bez stołu” to przeliczenia po fakcie z zapisanych wyników, nie nowe eksperymenty.

## Zabezpieczenie na przyszłość
- **Kontrola danych:** `src/sim/kontrola_danych.py` sprawdza każde zebrane przejścia: ruch dłuższy niż stół, klocek poruszający się sam, pojedyncze przykłady sterujące nauką, powtórzone skutki, wartości nieskończone, zły układ kierunków. E20 zatrzyma się, jeśli dane nie przejdą.
- **Testy:** `tests/test_kontrola_danych.py` odtwarza błąd (stół 14° + łata) i wymaga, żeby został wykryty; poprawne światy muszą przejść.
- **Przegląd wstecz:** `scripts/audyt_danych.py` → `logs/audyt_danych.json`, ponad 1,4 mln zapisanych przejść. Naruszenia są wyłącznie na stołach z łatą, w celowo pomieszanych danych kontrolnych E9 i przy 16° (klocek blisko samoczynnego zsuwania). E15 i R4 nie zapisały skutków, więc oceniam je z konstrukcji świata.
- **Nic nie usunąłem.** Błąd da się odtworzyć: stare wyniki w `logs/E17/e171/`, poprawione w `logs/E17/e171r/`, polecenie `scripts/E17_1R.py zgodnosc`.

## Lekcja
Przez trzy eksperymenty (E17-0, E17-1, E17-2) szukałem mechanizmu dla zjawiska, które tworzyły 4% złych przykładów. Wystarczyło jedno spojrzenie na największe wartości w danych. Teraz robi to automat.
