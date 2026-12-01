# Podsumowanie dla człowieka — stan na 2026-12-02 00:45

**W 30 sekund:** po ok. 5 h zakończone są 22 iteracje i trzy Pętle Zewnętrzne. Ostatnia godzina przyniosła dwie korekty moich własnych wyników: punkty odniesienia były niedostrojone — tempo uczenia w testach językowych i wzmocnienia PID w robotyce. Po korekcie potwierdzone mechanizmy nadal dają zysk, ale wyraźnie mniejszy, niż raportowałem wcześniej; doszedł trzeci potwierdzony: optymalizator Muon. Pełna tabela korekt jest w `findings.md`, sekcja 1d.

## Korekta 1 — robotyka (audyt zakończony)
Kontrole PID strojone losowym przeszukiwaniem były słabsze niż PID dobrany zwykłą siatką.

| Ramię 2-członowe, sterowanie momentem | Błąd J [rad] |
|---|---|
| Polityka z modelu świata, 50 epizodów | ok. 0,102 (0,1014–0,1049 w 8 seedach) |
| Najlepszy PID po audycie | 0,131 (wcześniej podawałem 0,139) |
| Najlepszy PD + kompensacja grawitacji z prawdziwego modelu | 0,104 (wcześniej podawałem 0,112) |

- **Utrzymane:** polityka bije najlepszy PID bez modelu — o 22%, nie 26%; także na 8 z 8 zaburzonych obiektów.
- **Nieutrzymane:** „polityka bije PD z kompensacją grawitacji z prawdziwego modelu” — to remis (0,102 wobec 0,104); przy zmienionym opóźnieniu klasyczny regulator jest lepszy.
- **SO-ARM100, 6 stawów, sterowanie momentem (Iteracja 19):** polityka 0,113; dobrze nastrojony prosty PD 0,116; PD z kompensacją grawitacji 0,107. Czyli uczenie działa, ale tylko dorównuje porządnemu PD. Werdykt NIEROZSTRZYGNIĘTE.
- **SO-ARM100 z regulatorem w serwie (Iteracje 17, 17b):** ODRZUCONE — uczenie gorsze niż wysłanie celu wprost (0,139 wobec 0,104).

Uczciwe sformułowanie: z 50 epizodów, bez znajomości modelu obiektu, powstaje regulator tak dobry jak dobrze nastrojony klasyczny z pełną wiedzą o grawitacji. To zysk w danych i wiedzy wstępnej, nie w jakości ponad klasykę.

## Korekta 2 — modele językowe (audyt zakończony)
Punkt odniesienia w dotychczasowych testach miał tempo uczenia 2e-3; optimum to 0,016. Po strojeniu każdej strony osobno (enwik8, 16,4 M tokenów, 3 seedy, optimum wewnątrz siatki):

| Wariant małego modelu | Bity na bajt | Zysk |
|---|---|---|
| Punkt odniesienia (AdamW) | 2,123 | — |
| + tablice n-gramów | 1,906 | 0,217 (wcześniej podawałem 0,45) |
| Muon zamiast AdamW | 2,022 | 0,100; ten sam poziom przy 1,58× mniejszej liczbie tokenów |

- **Tablice n-gramów: utrzymane**, ale z o połowę mniejszym zyskiem. Zdanie „zamykają 98% luki do modelu o 5,4× większych obliczeniach” jest nieważne.
- **Muon: potwierdzony** dopiero po strojeniu obu stron (zgodnie z literaturą, która podaje ok. 1,4× w małej skali).
- **Do powtórzenia przy dostrojonym tempie:** jak zysk tablic zmienia się z długością treningu i rozmiarem modelu (Iteracje 16 i 18 mają teraz status hipotezy).
- W toku: czy zyski Muona i tablic się sumują (Iteracja 24).

## Pozostałe werdykty (bez zmian)
- Wagi ternarne przy tej samej liczbie bitów (1): przesunięcie kosztu, nie zysk. Uwaga: też mierzone przy niedostrojonym tempie uczenia.
- Uczenie przez samo zliczanie (3, 4), uczenie ciągłe przez tablice (10, 15): ODRZUCONE.
- Kwantyzacja tablic do 4 bitów (8): bez straty jakości.

## Czego nauczyły te korekty
Od teraz każdy punkt odniesienia stroję do optimum leżącego wewnątrz siatki, zanim cokolwiek potwierdzę: tempo uczenia narzędziem `scripts/lr_bracket.py`, wzmocnienia regulatorów siatką. Zapisałem to w stanie pętli i w pamięci projektu.

## Ograniczenia całości
- Robotyka: wyłącznie symulacja; nic nie było uruchamiane na fizycznym robocie.
- LLM: modele do ~3 M parametrów, wczesna faza uczenia; liczby na enwik8 nieporównywalne z literaturą.
- Energia: wyłącznie model analityczny; żadnego pomiaru dżuli.

## Gdzie co jest
`findings.md` (wpisy iteracji; korekty w Iteracjach 19, 20, 22), `results.tsv`, `DEAD_ENDS.md`, `IDEAS_QUEUE.md`, `PREREG.md`, `src/`, `tests/` (43 testy szybkie + 2 wolne), `scripts/`, `reports/`, `to_human/SCALING_ESCALATION.md`.
