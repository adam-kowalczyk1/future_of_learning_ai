# Podsumowanie dla człowieka — stan na 2026-12-02 00:15

**W 30 sekund:** po ok. 5 h zakończone są 22 iteracje i trzy Pętle Zewnętrzne. Ostatnia godzina przyniosła dwie korekty moich własnych wyników: punkty odniesienia były niedostrojone — tempo uczenia w testach językowych i wzmocnienia PID w robotyce. Po korekcie oba potwierdzone mechanizmy nadal dają zysk, ale wyraźnie mniejszy, niż raportowałem wcześniej. Audyt tempa uczenia jeszcze się liczy.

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

## Korekta 2 — modele językowe (audyt w toku)
- Punkt odniesienia w dotychczasowych testach miał tempo uczenia 2e-3. Optimum to 0,016; dostrojony mały model ma na enwik8 2,12 bitu/bajt zamiast 2,45.
- Model z tablicami n-gramów po strojeniu ma ok. 1,90 (strojenie jeszcze trwa). Zysk tablic to więc ok. 0,22–0,23 zamiast 0,45 — nadal wyraźny, ale o połowę mniejszy.
- Muon kontra AdamW: przy niedomkniętych siatkach Muon wygrywa o 0,154 i potrzebuje 1,77× mniej tokenów; rozstrzygnie strojenie obu stron.
- Wcześniejsze wnioski, które nie zależą od tej korekty: zysk tablic maleje z długością treningu i z rozmiarem modelu; tablice nie chronią przed zapominaniem.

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
