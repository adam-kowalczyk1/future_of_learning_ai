# Podsumowanie dla człowieka — stan na 2026-12-02 04:45

**W 30 sekund:** po ok. 8 h zakończonych jest 30 iteracji i pięć Pętli Zewnętrznych. Dwa najmocniejsze wyniki mają tę samą budowę: to, czego zwykły model uczy się tysiącami kroków gradientu, da się dostarczyć dużo taniej. W modelach językowych tablice n-gramów pozwalają trenować 5× krócej albo użyć ok. 20× mniejszego modelu przy tej samej jakości. W robotyce (tylko symulacja) jedno rozwiązanie układu równań z 2–10 epizodów zastępuje sieć uczoną z 50. Oba wyniki dotyczą bardzo małej skali i mają wyraźne granice, opisane niżej.

## Modele językowe (enwik8, mały model, 3 seedy, każda strona strojona osobno)

| Wariant | Tokeny treningu | Obliczenia na token | Bity na bajt |
|---|---|---|---|
| Punkt odniesienia: 4 warstwy, AdamW | 16,4 M | 1× | 2,123 |
| Muon + tablice n-gramów, 4 warstwy | 16,4 M | 1× | 1,819 |
| To samo, trening 5× krótszy | 3,3 M | 1× | 2,029 |
| 1 warstwa + tablice + Muon | 16,4 M | 3,5× mniej | 1,858 |
| 1 wąska warstwa (szerokość 32) + tablice | 16,4 M | 20× mniej | 1,950 |
| Bez żadnej warstwy uwagi, same tablice | 16,4 M | 23× mniej | 2,080 |

- **KOREKTA z 04:45 — energia to nie obliczenia.** Wcześniej pisałem, że energia spada proporcjonalnie do obliczeń. To było błędne dla treningu: zwykły optymalizator w każdym kroku przepisuje całe tablice (705 MB na krok wobec 14 MB w punkcie odniesienia). W modelu analitycznym projektu trening z tablicami zużywa przez to na token 1,5–5,5× WIĘCEJ energii, a 5× krótszy trening nie daje żadnej oszczędności energii (56,5 J wobec 51,6 J). Oszczędność (ok. 3×) pojawia się dopiero, gdy aktualizowane są tylko użyte wiersze tablic — to sprawdza Iteracja 37. Przy używaniu modelu oszczędność energii jest, ale mniejsza niż obliczeń (np. 11× zamiast 20×). To model, nie pomiar; szczegóły: `findings.md`, sekcja 1g.
- **Co to znaczy:** tę samą jakość można mieć przy 5× mniejszej liczbie tokenów albo przy ok. 20× mniejszych obliczeniach na token (trening i używanie modelu).
- **Koszt:** pamięć. Model rośnie z 1 MB do 5–14 MB (tablice skwantowane do 4 bitów tracą 0,003 bitu/bajt).
- **Najważniejsze zastrzeżenie:** model bez żadnej warstwy uwagi bije punkt odniesienia. To znaczy, że przy tak krótkim treningu zwykły Transformer nie nauczył się jeszcze nawet statystyk kilku sąsiednich bajtów. Wszystkie mnożniki powyżej są liczone względem tak niedouczonego modelu.
- **Mechanizm nie jest nowy.** Prace z 2026 r. (czytałem streszczenia) opisują tablice n-gramów w dużych modelach i podają tam zysk rzędu 1,5–1,9× obliczeń, nie 5–20×.
- **Większy model:** przy 5× większym modelu tablice dały tylko 0,017 bitu/bajt (Iteracja 26, ODRZUCONE), ale test miał wadę — wspólne tempo uczenia dla pnia i tablic. Poprawiona wersja czeka w kolejce.

## Robotyka (wyłącznie symulacja, ramię 2-członowe)

| Regulator | Prawdziwe epizody | Obiekt nominalny | Z nieidealnościami serwa |
|---|---|---|---|
| Identyfikacja równań ruchu + PD z kompensacją | 2–10 | 0,107 | 0,120 |
| Strojenie PD bezpośrednio na obiekcie | tysiące | 0,107 | 0,123 |
| Polityka z sieci-modelu świata | 50 | 0,102 | 0,112 |

- Identyfikacja to jedno rozwiązanie układu równań (ok. 15 ms) zamiast ok. 300 s uczenia sieci.
- Polityka z sieci pozostaje lepsza o 5–6%. Trwa test, czy tę samą politykę da się wyuczyć w zidentyfikowanym symulatorze z 10 epizodów; pierwsze trzy seedy na obiekcie nominalnym dają 0,102.
- Ramię o 6 stawach (SO-ARM100): sieć-polityka remisuje z prostym PD z nauczoną kompensacją (Iteracja 25, NIEROZSTRZYGNIĘTE); przy zwykłym interfejsie pozycyjnym serw uczenie jest gorsze niż wysłanie celu wprost (ODRZUCONE).
- Zastrzeżenie: obiekt nominalny leży dokładnie w założonej klasie modeli; obiektu o innej budowie nie testowałem.

## Odrzucone
- Uczenie przez samo zliczanie n-gramów zamiast sieci (3, 4); uczenie ciągłe przez tablice (10, 15).
- Tablice przy większym modelu ze wspólnym tempem uczenia (26) — do powtórzenia w poprawionej postaci.

## Korekty własnych wyników
Dwukrotnie okazało się, że moje punkty odniesienia były niedostrojone (tempo uczenia; wzmocnienia PID). Po poprawce zysk tablic spadł z 0,45 do 0,217 bitu/bajt, a przewaga uczenia nad klasyką z modelem w robotyce okazała się remisem. Od tego czasu nic nie potwierdzam, dopóki optimum punktu odniesienia nie leży wewnątrz siatki strojenia. Szczegóły: `findings.md`, sekcja 1d.

## W toku
- Iteracja 29: jak zysk zmienia się z długością treningu (do 41 M tokenów).
- Iteracja 31: tablice zliczone jednym przebiegiem po danych zamiast uczonych.
- Iteracja 32: tablice przy większym modelu z osobnym tempem uczenia.
- Iteracja 34: polityka uczona w zidentyfikowanym symulatorze.
- Iteracja 35: czy model z jedną warstwą wygrywa także przy dłuższym treningu.

## Ograniczenia całości
- Robotyka: wyłącznie symulacja; nic nie było uruchamiane na fizycznym robocie.
- LLM: modele do ~3 M parametrów, do 41 M tokenów; liczby na enwik8 nieporównywalne z literaturą (okna 128 bajtów).
- Energia: wyłącznie model analityczny; żadnego pomiaru dżuli (pomiar wymaga `sudo`, opcje w `to_human/SCALING_ESCALATION.md`).
- Czasy kroków: biegi szły równolegle, więc czasów nie podaję jako pomiaru.

## Gdzie co jest
`findings.md` (wpisy iteracji; syntezy w sekcjach 1e i 1f; literatura 2026 w 2.6), `results.tsv`, `DEAD_ENDS.md`, `IDEAS_QUEUE.md`, `PREREG.md`, `src/`, `tests/` (54 szybkie + 2 wolne), `scripts/`, `reports/`, `to_human/SCALING_ESCALATION.md`.
