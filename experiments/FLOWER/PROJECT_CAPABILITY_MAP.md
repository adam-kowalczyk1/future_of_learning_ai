# Mapa zdolności: co w projekcie naprawdę pokazano

Stan: 17 grudnia 2026. Audyt tylko do odczytu: nic nie uruchamiałem, niczego nie zmieniałem poza tym plikiem.
Zakres: eksperymenty z robotem i uczeniem się (E0–E26, R4, Pracownia). Iteracje 1–80 o modelach językowych pomijam.

**Najkrócej:** robot nauczył się przewidywać skutki pchnięć i używa tego do osiągania nowych celów pchania, razem z planistą, którego napisaliśmy my. Nie pokazano, że sam dobiera lepsze doświadczenia, uczy się coraz szybciej ani zdobywa nowy rodzaj czynności. Uczenia się z nieudanego zamiaru nie badał wprost żaden eksperyment.

## Jak czytać

- **POTWIERDZONA**: pokazana na co najmniej 8 ziarnach, z kontrolą, w podanym wąskim zakresie.
- **CZĘŚCIOWO POTWIERDZONA**: działa tylko część zdolności albo tylko w części warunków.
- **OBALONA**: sprawdzona i nie wystąpiła w badanej postaci. Nie znaczy „niemożliwa”.
- **WYNIK NIEJEDNOZNACZNY**: pomiary nie rozstrzygają.
- **NIEPRZETESTOWANA**: nikt nie zmierzył jej wprost.

Status jest moją oceną. Formalne werdykty z prerejestracji podaję osobno, gdy się różnią. Nawiasy kwadratowe to przedziały 95%, chyba że napisano inaczej. Znak **[S]** oznacza liczbę sprawdzoną przeze mnie w surowym pliku, reszta pochodzi z raportu. Prawie wszystko to symulacja pchania jednego klocka.

---

## 1. Tabela zbiorcza

| # | Zdolność | Status | Ziarna | Najprostszy przeciwnik |
|---|---|---|---|---|
| 1 | Przewiduje skutki własnych działań | **POTWIERDZONA** (pchnięcia) | 12–24 | wzór bez nauki: słabszy przy ostrym celu, prawie równy przy prostym przesunięciu |
| 2 | Używa wyniku własnej wcześniejszej próby (przyczynowo) | **CZĘŚCIOWO POTWIERDZONA** | 8 i 24; E14: 1 | próg i zwykła średnia równie dobre |
| 3 | Wybiera pouczające próby lepiej niż losowo | **OBALONA** | 12–24 | losowe własne cele równie dobre |
| 4 | Ciekawość daje lepszą wiedzę | **OBALONA** | 12; E26: 1 | losowe pchnięcia dają nie gorszy model |
| 5 | Sam stawia sobie cele | **CZĘŚCIOWO POTWIERDZONA** | 12–18 | cele losowe równie dobre |
| 6 | Wiedza przenosi się na inną dynamikę | **CZĘŚCIOWO POTWIERDZONA** | 12–24 | nauka od zera na miejscu bywa lepsza |
| 7 | Wiedza przenosi się na inne ciało robota | **NIEPRZETESTOWANA** | – | – |
| 8 | Radzi sobie po uszkodzeniu lub zmianie | **CZĘŚCIOWO POTWIERDZONA** | 12 | dobra klasyka lepsza |
| 9 | Uogólnia na nowe przedmioty | **CZĘŚCIOWO POTWIERDZONA** | 24 (pilot) | wzór prawie równy |
| 10 | Wykonuje nowe zadania tej samej umiejętności | **POTWIERDZONA** | 24 + 24 | wzór 0,36, wielomian 0,51, robot 0,59 |
| 11 | Wykonuje nowy rodzaj czynności | **OBALONA** (obecny robot) | 24 (pilot) | losowe ruchy równie dobre przy szufladzie |
| 12 | Planuje z wyuczonym modelem | **POTWIERDZONA** (pchanie) | 24 | planista od nas |
| 13 | Zdobywa umiejętność od zera z własnych doświadczeń | **CZĘŚCIOWO POTWIERDZONA** | 12; E14, E26: 1 | wzór 0,61 i 0,32 |
| 14 | Zna wielkość własnego błędu przewidywania | **CZĘŚCIOWO POTWIERDZONA** | 24 | stała ostrożność raz lepsza |
| 15 | Zauważa różnicę między zamiarem a wynikiem | **NIEPRZETESTOWANA** | – | liczy ją nasz program |
| 16 | Zmienia strategię po powtarzanej porażce | **NIEPRZETESTOWANA** | – | – |
| 17 | Wykorzystuje częściowy sukces | **NIEPRZETESTOWANA** | – | – |
| 18 | Uczy się także z nieudanych prób (jako danych) | **CZĘŚCIOWO POTWIERDZONA** | 12 | zysk 2–4 p.p., próg 10 |
| 19 | Składa znane skutki w ciąg | **POTWIERDZONA** (do 4 pchnięć) | 24 | składa planista od nas |
| 20 | Składa znane dotyki w nowy skutek (uniesienie) | **WYNIK NIEJEDNOZNACZNY** | 1 | reguła prawie 2 razy lepsza |
| 21 | Pamięta przez życie | **CZĘŚCIOWO POTWIERDZONA** | 12–24 | zapis wszystkich danych |
| 22 | Uczy się coraz szybciej (uczenie się uczenia) | **OBALONA** (badane warianty) | 18; E14: 1–2 | – |
| 23 | Sam odkrywa brakującą ukrytą zmienną | **CZĘŚCIOWO POTWIERDZONA** | 24 | stała liczba zmiennych równie dobra |
| 24 | Rozpoznaje, że coś jest mu obce | **OBALONA** | 12–24 | – |
| 25 | Wymyśla regułę spoza podanej listy | **OBALONA** | 12 | uczeń znający listę wygrywa w 5–6 ruchach |
| 26 | Działa z obrazu kamery | **CZĘŚCIOWO POTWIERDZONA** | 24 | prosta geometria lepsza w nowym wyglądzie |
| – | **E26.1B** (wiersz 20): modele składające dotyki | **OBALONA**: 0 z 294 uniesień zauważonych, M1 +15%, M2 +5% błędu wobec M0 | 1 robot, 3 ziarna nauki | reguła z wpisanym chwytem 32,7 mm, uczone ok. 73–84 mm |
| 15′ | Zauważa różnicę zamiar–wynik i ją zmniejsza (FLOWER, świat 2D) | **POTWIERDZONA** w prostym świecie | 24 + 24 | CMA-ES i poprawianie najlepszej próby: 0% przy chwytaniu kredki |
| 17′ | Wykorzystuje częściowy sukces (FLOWER) | **POTWIERDZONA** w świecie 2D | 24 | sama informacja „udało się / nie” = los |
| 16′ | Zmienia strategię po powtarzanej porażce (FLOWER) | **NIEPOTRZEBNA** (wyjście z zastoju bez zysku) | 72 | – |
| 13′ | Robot zdobywa uniesienie z własnych prób, bez chwytu od nas | **WYNIK NIEJEDNOZNACZNY**: 5 z 16 żyć przy jednym przedmiocie, 1 z 16 jak w E26; nie przenosi na nowe przedmioty (2%) | 16 | ślepy 3 z 16 (po 1–2 przypadkowe) |

---

## 2. Szczegóły

### Wiedza o skutkach i pamięć

**1. Przewiduje skutki własnych działań: POTWIERDZONA dla pchnięć**
- Po 2000 własnych pchnięć sukces ustawiania to 0,775 (kwadrat) i 0,683 (prostokąt). Z pomieszanymi skutkami: 0,048 i 0,028. Wzór bez nauki: 0,607 i 0,322. 12 ziaren [S: `logs/E9/analysis_main.json`; `findings.md` 1zm].
- Przy luźnym celu (15 mm, 15°) wzór ma już 0,89 i 0,82, uczniowie 0,93–0,97 (`to_human/RAPORT_E9.md`).
- Ogólne ruchy chwytaka, **jeden robot**: po 0,5 s błąd 17,8 wobec 20,6 mm (przesunięcie) i 31,6 wobec 43,7 mm (przewrócenie) u reguły. Granica powtarzalności to 3,7 i 7,3 mm [S: `logs/E26/etap1/analiza.json`].
- **Nie pokazano:** przewidywania uniesień (wiersz 20) ani przewagi przy końcu zwykłego przesunięcia (31,2 wobec 30,9 mm).

**2. Używa wyniku własnej wcześniejszej próby: CZĘŚCIOWO**
- **Tak, gdy zapis podaje program.** E0: podmiana zapisu zmienia 512 z 512 decyzji, placebo 0 z 512. Obie decyzje poprawne w 100% par, z pamięcią tasowaną w 23%. 8 ziaren [S: `experiments/E0/raw/results.json`].
- **Tak, przy rozpoznawaniu świata z 5 pchnięć.** Podmiana kontekstu obniża sukces o 0,092 [0,075; 0,110] [S: `logs/E17/analiza_e174_falsyfikacja.json`]. W nowych zadaniach kontekst daje +0,050 i +0,067 (98,3%), powtórzone na świeżych 24 ziarnach (`to_human/RAPORT_E19.md`).
- **Nie w E14.** Sieci uczące się z własnych gier nie zmieniają próby pod wpływem wyniku poprzedniej: wszystkie przedziały obejmują 0. Kontrola ucząca się od eksperta zmienia: 0,069 [0,036; 0,106] na nowych prawach. Głównie 1 ziarno [S: `logs/E14/kontrfakt_proby.log`].
- **Prosty przeciwnik:** w E0 próg daje 100%. W E20 zwykła średnia błędów ma 0,623, a nasza metoda 0,603 [S: `logs/E20/analiza_e20.json`].
- **Nie pokazano:** że robot sam decyduje, co zapisać, kiedy przypomnieć i kiedy zapisowi nie ufać. Z fałszywym zapisem model E0 myli się zawsze (`experiments/E0/E0_CAUSAL_ANALYSIS.md`).

**21. Pamięta przez życie: CZĘŚCIOWO**
- Nauka jednego świata po drugim obniża sukces w starym o 0,123 [0,080; 0,166]. Nauka mieszana: 0,000 [−0,011; +0,011] [S: `logs/E17/analiza_e173.json`].
- Po powrocie na starą podkładkę pięć modeli nic nie traci (R4, 12 ziaren) [S: `logs/R4/analysis_main.json`].
- **Nie pokazano:** pamięci w sensie wyboru i przypominania. „Pamięć” to trzymanie wszystkich danych i powtarzanie ich w nauce. Test pamięci po przerwie w E21 okazał się pusty (`to_human/RAPORT_E21.md`).
- Dawny wniosek „uczenie na pochylonym stole niszczy starą wiedzę” **obalono**: −0,322 zmienia się w −0,005 po usunięciu błędnych danych (`to_human/KOREKTA_E9_E17.md`).

**23. Sam odkrywa brakującą zmienną: CZĘŚCIOWO**
- E21: błąd −7,0% [−9,1; −4,9], zbędnych zmiennych 0 z 48. Wobec stałej liczby dwóch zmiennych −0,2% [−1,4; +1,0] (98,3%) [S: `logs/E21/bieg/analiza_1000.json`].
- Zysk w zadaniach +0,038, poniżej progu 0,05. Zmiany w połowie życia robot nie wykrywa: 25% wobec 25% w kontroli (`to_human/RAPORT_E21.md`).
- Formalny werdykt: POTWIERDZONE, wąsko.

### Wybór doświadczeń

**3. Wybiera pouczające próby lepiej niż losowo: OBALONA**

| Próba | Wynik | Źródło |
|---|---|---|
| E1: wybór po niezgodzie modeli | gorszy: 22 wobec 29 z 36 osiągniętych kryteriów | `findings.md` 1za |
| E9: sama niezgoda (D0) | gorsza od losowych pchnięć: −0,085 i −0,041 | [S] `logs/E9/analysis_main.json` |
| E9: niezgoda z zabezpieczeniami (D) | +0,021 i +0,025, p 0,029 i 0,014 przy progu 0,01 | [S] tamże |
| R4: niezgoda wobec losowych ćwiczeń | kwadrat −0,0004, prostokąt +0,015 (p 0,047) | [S] `logs/R4/analysis_main.json` |
| E16: wyuczona wartość doświadczenia | −0,009 [−0,024; +0,008] wobec losowych własnych celów | [S] `logs/E16/main_analiza.json` |
| E16: wybór tego, co zaskakuje | −0,094 [−0,112; −0,076] | [S] tamże |
| E16-1b: czy wartość da się przewidzieć | zgodność 0,108, próg 0,15 | `to_human/RAPORT_E16b.md` |
| E20: 5 pchnięć diagnostycznych wobec 0 | +0,013 [−0,008; +0,035] | `to_human/RAPORT_E20.md` |
| E14: własne pytania | bez pytań 0,30, z własnymi 0,23, z losowymi 0,17; 1 ziarno | `to_human/RAPORT_E14_ANALIZA.md` |

- Formalny werdykt E9 to NIEROZSTRZYGNIĘTE, a E16 ODRZUCONE. „Obalona” opisuje cały zestaw prób, nie jeden bieg.
- **Wyjątki, w których pytania pomagają:** uczeń bayesowski znający wszystkie możliwe prawa (+0,116, 12 z 12 ziaren, `results.tsv` 105b) i model językowy z gotową listą przyczyn (+0,054 i +0,073, `to_human/RAPORT_R4b.md`). W obu listę możliwości dał człowiek.
- E16 miał część światów treningowych skażoną błędem symulatora. Bez stołu wynik też jest ujemny: −0,019 (`to_human/KOREKTA_E9_E17.md`).

**4. Ciekawość daje lepszą wiedzę: OBALONA**
- E9: żaden „ciekawy” uczeń nie ma lepszego modelu niż losowy (np. kwadrat: losowy 5,30 mm, pozostali 5,59–5,82 mm) (`findings.md` 1zm).
- E26, **jeden robot**: ciekawość poruszyła przedmiot w 819 z 1000 ruchów zamiast 288. Model nie jest lepszy: po 0,5 s +1,3 mm [0,0; 2,8], na końcu przesunięcia **+4,6 mm gorzej** [2,1; 7,2], przy nieruszonym przedmiocie +6,3 mm gorzej [4,9; 7,7] [S: `logs/E26/etap1/analiza.json`].
- Nie wszędzie jest gorszy. Przy ręcznie zadanych chwytach, które nie ruszyły przedmiotu, model z ciekawości myli się o 6,3 mm mniej [4,2; 8,6], a przy chwytach przewracających o 3,3 mm więcej [1,6; 5,0] [S].
- Zastrzeżenie: główny egzamin E26 to ruchy losowe, czyli podobne do życia na oślep. Sprzyja to robotowi bez ciekawości.

**5. Sam stawia sobie cele: CZĘŚCIOWO**
- E9, uczeń LP wybiera cele tam, gdzie robi postępy i jeszcze nie umie. Wobec losowych **pchnięć**: +0,029 (p 0,008) i +0,065 (p 0,0002) [S]. Przy luźnym celu (kwadrat) przewagi nie ma: −0,009 [S].
- Wobec losowych **celów** przewaga znika. E15, sukces końcowy: +0,003 [−0,017; +0,024], 36 jednostek [S: `logs/E15/main+rep_analiza.json`].
- Wniosek: pomaga samo ćwiczenie do celu, a nie mądry wybór celu.
- **Nie pokazano:** wymyślania rodzaju celu. Cel to zawsze położenie i kąt klocka w jednym z 16 rejonów, które wyznaczyliśmy my (`scripts/E9.py`).

**22. Uczy się coraz szybciej: OBALONA w badanych wariantach**
- E15, tempo nauki po dzieciństwie wobec braku dzieciństwa: −0,003 [−0,018; +0,012], 18 ziaren × 2 klocki [S]. Formalny werdykt biegu głównego: NIEROZSTRZYGNIĘTE. Efekt większy niż ok. 0,02 jest jednak mało prawdopodobny.
- Zapamiętana strategia eksploracji nie pomaga świeżej sieci: +0,002 [−0,014; +0,017] (`findings.md` 1zz-h).
- E21: pierwsza odkryta zmienna nie przyspiesza następnej, +34 pchnięcia [−42; +112] (`to_human/RAPORT_E21.md`).
- E14: sieć uczy się rzadziej pytać (20 → 12 pytań), ale nie korzysta z odpowiedzi. 1–2 ziarna. Krzywej „więcej światów, szybsza nauka” nie zmierzono (`to_human/RAPORT_E14_ANALIZA.md`).

### Przenoszenie wiedzy

**6. Na inną dynamikę: CZĘŚCIOWO**
- Tuż po zmianie świata robot z doświadczeniem ma 0,58, a bez niego 0,00 (E15) [S: `logs/E15/main+rep_analiza.json`].
- Na nowym klocku to samo doświadczenie **przeszkadza**. Po 300 pchnięciach robot po dzieciństwie ma 0,55, uczony od zera 0,60, uczony od zera na 2300 pchnięciach 0,81 [S: `logs/E15/main/`].
- E20, nowe światy: 0,603 ze zmienną, 0,552 bez niej, 0,748 uczony na miejscu, 0,863 z prawdziwą fizyką [S]. Zysk +0,051 jest na granicy progu 0,05, a bez świata „masa ×3” wynosi +0,033 [−0,001; +0,070] (`to_human/RAPORT_E20.md`).

**7. Na inne ciało robota: NIEPRZETESTOWANA**
- Każde ramię uczono osobno. Uszkodzenia i słabszy napęd to zmiany tego samego ciała.

**8. Po uszkodzeniu lub zmianie: CZĘŚCIOWO**
- E1: model ciała osiąga kryterium w 29 z 36 przypadków, od zera 1 z 36. Klasyka z poprawną budową usterek: **36 z 36, bez żadnej próby** (`findings.md` 1za, 1ze).
- E1 i R4 pokazują lepszy start, nie szybszą naukę. W R4 pięć modeli było lepszych już przed zmianą (`to_human/RAPORT_R4.md`).
- E4: historia przetasowana w czasie działa tak samo, więc robot nie „czyta” swojego ciała (`findings.md` 1zf).
- Douczanie pomaga przy innym klocku (+0,218) i słabszym napędzie (+0,130), nie przy tarciu (−0,001) (`to_human/RAPORT_E16.md`).

**9. Na nowe przedmioty: CZĘŚCIOWO** (E25, pilot na 24 robotach z E23) [S: `logs/E25/analiza.json`]

| Zadanie | Robot | Wzór bez nauki | Losowo |
|---|---|---|---|
| walec stojący | 0,98 | 0,95 | 0,03 |
| piłka | 0,99 | 0,95 | 0,05 |
| walec leżący | 0,99 | 0,92 | 0,02 |
| do siebie | 0,96 | 0,82 | 0,05 |
| obrót klocka | 0,70 | 0,50 | 0,00 |
| pokrętło | 0,79 | **0,94** | 0,71 |
| szuflada | 0,27 | 0,07 | 0,23 |
| butelka | 0,01 | 0,00 | 0,00 |

Liczby dotyczą robota z gotowymi współrzędnymi. Z kamery pokrętło ma 0,86, a szuflady nie mierzono.

**10. Nowe zadania tej samej umiejętności: POTWIERDZONA**
- E19: 0,587 [0,560; 0,615] pierwszych prób, 0,870 w trzech. Wzór 0,364, wielomian 0,510, model niewytrenowany 0,001 [S: `logs/E19/analiza_e19.json`].
- **Nie pokazano:** nowego rodzaju ruchu. Cel, zakazy, obrys klocka i planistę dał człowiek.

**11. Nowy rodzaj czynności: OBALONA dla obecnego robota**
- Butelka 0,01, szuflada nie lepiej niż losowo: +0,04 [−0,08; +0,15] (`to_human/RAPORT_E25.md`).
- Przewrócenia, podniesienia i układania nie da się nawet zlecić: robot nie ma takiego ruchu, obserwacji ani celu.
- Z prawdziwą fizyką i ogólnym torem chwytaka planista znalazł ruch dla 7 z 9 czynności. To górna granica, nie wynik robota.

**26. Działa z kamery: CZĘŚCIOWO**
- Znany wygląd: 0,512 wobec 0,495 z zaszumionymi współrzędnymi. Nowy wygląd: dobre odczyty 0,508, prosta geometria 0,635 [S: `logs/E23/bieg/analiza.json`].
- Sukces całego robota w nowym wyglądzie spada z 0,540 do 0,292 (`to_human/RAPORT_E23.md`).
- E9–E22 **nie mają kamery**: robot dostaje położenie z symulatora z szumem (`to_human/AUDYT_WIDZENIA.md`).

### Planowanie i umiejętności

**12 i 19. Planuje z modelem i składa skutki w ciąg: POTWIERDZONE**
- Plan 4 pchnięć zamiast 1: sukces 0,587 wobec 0,283. Przy wzorze: 0,364 wobec 0,086 [S: `logs/E19/analiza_e19.json`].
- Obie części są potrzebne, ale planistę napisaliśmy my.
- **Nie pokazano:** planowania z modelem ogólnych ruchów (E26). Pełne E22 i E24 nie ruszyły (`research-state.yaml`).

**13. Zdobywa umiejętność od zera: CZĘŚCIOWO**
- **Tak dla pchania:** niewytrenowany uczeń ma 0,002, po 2000 własnych pchnięć 0,775 (`findings.md` 1zm). Sam ruch pchania dostał jednak gotowy.
- **Nie, gdy początkowy sukces jest zerowy i ruchu nie podano:**
  - E26: robot ani razu nie uniósł i nie utrzymał przedmiotu. Z ciekawości oderwał go od stołu w 8 z 1000 ruchów, zawsze na chwilę. Jeden robot (`to_human/RAPORT_E26_1.md`).
  - E25: na oślep 2 uniesienia na 10 000 ruchów [S].
  - E14, rodzina T4: własna nauka daje 0,01, naśladowanie eksperta 0,21. Jedno ziarno (`to_human/RAPORT_E14_POPRAWKI.md`).

**20. Składa znane dotyki w uniesienie: WYNIK NIEJEDNOZNACZNY**
- Model 67,0 mm, reguła 35,4 mm, „nic się nie rusza” 64,3 mm [S: `logs/E26/etap1/analiza.json`].
- Jeden robot i nierozstrzygnięta przyczyna: brak doświadczenia albo budowa sieci. Reguła ma chwyt wpisany przez nas (`PREREG.md`, Iteracja 129).
- **E26.1B (dopisane 18.12, 1:50):** ODRZUCONE; najpewniej brak doświadczenia. Szczegóły: `to_human/RAPORT_E26_1B.md`. Noc FLOWER: `experiments/FLOWER/NIGHT_FINAL_REPORT.md`.

### Porażka, zamiar i samowiedza

**14. Zna wielkość własnego błędu: CZĘŚCIOWO** (E22-0, rozpoznanie na znanych światach) [S: `logs/E22/`]
- Zgodność oceny z prawdziwym błędem: 0,62 [0,61; 0,64].
- Kierunku błędu nie zna: zysk +0,002 [−0,033; +0,036]. Porażkę całej próby przewiduje prawie losowo: 0,58.
- W jednym układzie ta wiedza pogorszyła wynik wobec stałej ostrożności (−0,065), w drugim poprawiła go wobec zwykłego planisty (+0,149). W drugim zabrakło porównania ze stałą ostrożnością.

**15. Zauważa różnicę między zamiarem a wynikiem: NIEPRZETESTOWANA**
- Odległość od celu liczy po każdym pchnięciu nasz program, a planista planuje od nowa. Robot nie ma osobnego sygnału „chciałem tego, wyszło co innego” i nie uczy się z niego.
- Nauka używa różnicy **przewidywanie – wynik**, nie **zamiar – wynik**. Uczeń LP z E9 zapisuje, czy osiągnął własny cel, ale używa tego tylko do losowania następnego rejonu.

**16. Zmienia strategię po powtarzanej porażce: NIEPRZETESTOWANA**
- E19: druga i trzecia próba dodają razem 0,283, ale wzór, który niczego nie pamięta, zyskuje tyle samo: 0,281 [S]. Powtórzenie to głównie nowa szansa.
- Kontekst przeniesiony między próbami daje w trzech próbach +0,08 wobec +0,05 w pierwszej (`to_human/RAPORT_E19.md`). Zmienia się ocena świata, nie strategia.

**17. Wykorzystuje częściowy sukces: NIEPRZETESTOWANA**
- E10: dodanie prób „prawie udanych” daje +0,016 (p 0,06) i +0,037 (p 0,013) [S: `logs/E10/dodatkowe_main.json`]. To większy zbiór danych, nie mechanizm. Losowo dobrane dodatkowe próby dają podobnie (`findings.md` 1zo).
- W E26 nikt nie sprawdził, czy chwilowe uniesienia mogłyby skierować dalszą naukę.

**18. Uczy się z nieudanych prób: CZĘŚCIOWO**
- E10: nauka na wszystkich próbach zamiast tylko udanych daje +0,021 (p 0,026) i +0,038 (p 0,004) [S]. Próg wynosił 0,10.
- Uczeń „tylko udane” miał mniej danych (ok. 830–844 wobec 1150), więc nie wiadomo, ile daje treść porażek, a ile ich liczba.

**24. Rozpoznaje, że coś jest mu obce: OBALONA**
- E23: zgięty chwytak i przesunięte zero serwa robot przypisuje kamerze w 96–100%. „Nie wiem” mówi w 31% i 4% (`to_human/RAPORT_E23.md`).
- R4b: przyczynę spoza listy model językowy zgłasza w 17% przypadków. Klasyka zgłasza ją w 96%, ale także w 73% przypadków, gdy przyczyna jest na liście (`to_human/RAPORT_R4b_KONCOWY.md`).

**25. Wymyśla regułę spoza listy: OBALONA** (model językowy)
- 0 z 12 praw przy grze do wygrania, 309 propozycji, żadna prawdziwa (`findings.md` 1zx).

---

## 3. Czy zmienialiśmy głównie środowisko?

**W dużej części tak.** Od E9 do E23 zmieniały się tarcie, stół, klocek, zmysły i wygląd. Bez zmian zostały: ruch (pchnięcie z trzech liczb), postać celu, planista i sposób uczenia (dopasuj model skutków). E26 zmienił ruch i model, ale nie mechanizm uczenia.

**Nie był to czas stracony.** E19 i E19-R dały powtórzony zysk. E17-1R wykrył błąd symulatora, który tworzył fałszywe wnioski z E15–E17. E25 nazwał ograniczenie do jednej umiejętności.

| Eksperyment | Co się zmieniło | Co zostało nierozwiązane |
|---|---|---|
| E1–E6 (ramię) | usterki, zapis położenia, opóźnienie, kamera | uczeń nie wygrywa z dobrze zbudowaną klasyką |
| E9 | pchanie bez sędziego, ciekawość | ciekawość nie daje lepszego modelu |
| E10 | pętla ćwicz–sprawdź–doucz | to, kto zbiera dane, nie ma znaczenia; zysk kończy się po 2 rundach |
| R4, R4b | nowe tarcie, ukryta przyczyna, model językowy | lepszy start, nie szybsza nauka; klasyka równie dobra |
| Pracownia, E14 | gra w odkrywanie praw | sieć nie używa odpowiedzi ani wyniku własnej próby |
| E15 | dzieciństwo przed zmianą świata | wiedza tak, szybsze uczenie nie |
| E16, E16-1b | uczony wybór doświadczeń | nie lepszy niż losowe cele |
| E17-0, -1, -2 | tempo nauki, bramka | badały głównie błąd symulatora |
| E17-3, E17-4 | dwa światy, kontekst | lepsze przewidywanie bez lepszego sukcesu |
| E18-0 | dźwięk i obciążenie napędów | dźwięk szkodzi (+4–6% błędu) |
| E19, E20 | nowe cele, nowe światy | ta sama umiejętność; zwykła średnia równie dobra |
| E21 | robot sam dodaje zmienne | równoważne stałej liczbie; zadania poniżej progu |
| E22-0 | ocena własnego błędu | wie, jak bardzo się myli, nie wie, w którą stronę |
| E23 | kamera | nowy wygląd; nie wie, czego nie zna |
| E25 | nowe przedmioty i czynności | żadnego nowego rodzaju czynności |
| E26, etap 1 | ogólny ruch i jeden model | zero utrzymanych uniesień; ciekawość tego nie zmieniła |
| **E26.1B** | budowa modelu, te same dane | uniesienia nadal nieprzewidywane (ODRZUCONE) |
| **FLOWER i transfer** | reguła wyboru prób: zamiar + model zamiast ciekawości; powtarzalna sytuacja | w 2D rozwiązane, na robocie częściowo |
| E0 | najprostszy test przyczynowy | zapis podaje program, próg wystarcza |

## 4. Powtarzające się wzorce

1. **Prosta metoda jest równie dobra albo lepsza.** Tak było w E0 (próg), E1 (klasyka), E5c i E6 (klasyka), R4b (diagnoza), E14 (gracz ignorujący odpowiedzi), E17-2 (losowe odrzucanie), E20 (średnia), E21 (stała liczba), E23 (geometria) i częściowo E25 (wzór).
   **Wyjątki:** ostry cel w E9, zakazy w E19, obrót i „do siebie” w E25, pierwsze 0,5 s w E26.
2. **Kontrola losowa zabiera przewagę mechanizmowi, nie samej nauce.** Pomieszane skutki niszczą wynik (E9, E10, R4), więc uczenie jest prawdziwe. Przewaga konkretnego pomysłu znika jednak przy losowym odpowiedniku: ćwiczenia w R4, bramka w E17-2, historia w E4, cele w E15.
3. **Ciekawość zwiększa aktywność, nie wiedzę** (E9, E16, E26).
4. **Lepszy start bywa mylony z szybszą nauką** (E1, E3, R4, E15).
5. **Lepsze przewidywanie nie musi poprawiać działania** (E17-3, E17-4, E21). Poprawia tam, gdzie błędu nie da się naprawić następnym ruchem (E19).
6. **Cel, sędziego i postać ruchu daje człowiek.** Lista dziesięciu rzeczy liczonych za robota: `to_human/AUDYT_WIDZENIA.md`, rozdział 3.
7. **Kompetencja prawie nigdy nie steruje eksploracją.** Wyjątek to LP w E9 i E15: postęp × brak kompetencji we własnych celach. Nie wygrał z losowymi celami, ale działał tylko w pchaniu, gdzie losowe cele i tak są osiągalne. Tam, gdzie początkowy sukces jest zerowy, nie sprawdzono go wcale. E26 używał samej niezgody modeli.

## 5. Jeden najbardziej konsekwentnie nierozwiązany problem

**Robot nie potrafi tak pokierować własnym doświadczeniem, żeby nauczyć się więcej niż przy losowych próbach.** Próbowano tego w E1, E9, R4, E14, E15, E16 i E26. Jedyny wyraźny zysk (LP wobec losowych pchnięć w E9) zniknął, gdy w E15 porównano go z losowymi celami. Najostrzej widać to, gdy sukcesu na początku nie ma: uniesienie w E26 i rodzina T4 w E14.

### Które eksperymenty dotyczyły uczenia się z nieudanych zamiarów?

**Wprost: żaden.** Najbliżej były:

| Eksperyment | Co zrobiono z porażką | Czego zabrakło |
|---|---|---|
| E9 i E15 (LP) | nieosiągnięty własny cel wpływa na wybór następnego | robot nie pyta, dlaczego się nie udało, i nie zmienia sposobu |
| E10 (wszystkie próby czy tylko udane) | nieudane próby są zwykłymi danymi | zamiar nie jest zapisany ani używany |
| E22-0 (ranking z własnych pomyłek) | pomyłki zmieniają wybór ruchu: +0,095 [+0,059; +0,134] [S] | to błąd przewidywania; wagi modelu się nie zmieniają |
| E14 (test wyniku próby) | sprawdzono, czy porażka zmienia następną próbę | odpowiedź: nie, poza kontrolą uczoną od eksperta |
| R4 (korekta o ostatni błąd) | poprawia następny ruch | prawie nic nie daje (`to_human/RAPORT_R4.md`) |
| R4b | szuka przyczyny po pogorszeniu | przyczyny z gotowej listy |

Nie zmierzono więc: czy zapis „chciałem X, wyszło Y” uczy więcej niż samo „wyszło Y”, czy robot zmienia sposób po kilku takich samych porażkach i czy prawie udana próba kieruje następną.

---

## 6. Sprzeczności i nieścisłości w źródłach

1. **E26, ciekawość.** `RAPORT_E26_1.md` podaje pogorszenie o 1,3 mm, czyli wynik po 0,5 s. Surowy plik zawiera też wynik końcowy, **+4,6 mm [2,1; 7,2]**, którego raport nie omawia. Model z życia na oślep ma na końcu przesunięcia 26,7 mm, reguła 31,0 mm. Zdanie „zysk znika do końca ruchu” dotyczy więc tylko modelu z ciekawości. Różnicy 26,7 wobec 31,0 nie testowano statystycznie.
2. **E15, korekta.** `KOREKTA_E9_E17.md` podaje dla „dzieciństwa” −0,098 i −0,067. Po przeliczeniu z `logs/E15/main/` to liczby dla **K0**, czyli celów losowych od początku. Dla celowego dzieciństwa (K3) wychodzi −0,081 [−0,106; −0,054] i −0,044 [−0,082; −0,007]. Znak i wniosek bez zmian.
3. **E14, korzystanie z odpowiedzi.** `RAPORT_E14_POPRAWKI.md` pisze, że sieci A i AL korzystają z odpowiedzi (test lampy). Późniejsze testy kontrfaktyczne tego nie pokazują (`findings.md` 1zz-e, 1zz-f). Test odpowiedzi miał małą moc; w teście wyniku próby kontrola zadziałała.
4. **E14, plik z danymi.** `findings.md` 1zz-f wskazuje `logs/E14/kontrfakt_proby.json`, ale plik zawiera dziś tylko trzy modele P1a z późniejszego biegu. Pełne wyniki ośmiu modeli są w `kontrfakt_proby.log`. Prawdopodobnie plik nadpisano.
5. **E1.** Raport i Iteracja 92 mówią POTWIERDZONE. Dokładka 96a odrzuca przewagę nad klasyką. Obowiązuje dokładka.
6. **E9 wobec E15.** `findings.md` 1zm uznaje wybór celów według postępu za najpewniejszy zysk. E15 pokazuje, że zysk daje samo ćwiczenie do celu.
7. **Liczba pchnięć do rozpoznania świata.** E17-4 mówi o 2–3. W E20 przy 1000 pchnięciach dzieciństwa dalsze obserwacje nie poprawiają przewidywania (`to_human/STAN_PROJEKTU.md`).
8. **Formalne POTWIERDZONE o małej treści:** E20 (+0,051 przy progu 0,05), E21 (równoważne stałej liczbie), R4 (przewaga istniała przed zmianą), E0 (próg wystarcza).

## 7. Granice tego audytu

- Surowe pliki sprawdzałem wybiórczo, tylko tam, gdzie stoi [S]. `findings.md` czytałem od Iteracji 91, wcześniejsze części tylko pobieżnie.
- E7, E8, E11, E12 i E24 nie mają wyników w `logs/`. E13 to tylko rozpoznanie na 2 ziarnach.
- Wyniki E14 i E26 opierają się na 1–2 ziarnach. Nie wolno z nich wnioskować o tendencji.
- E26.1B i FLOWER dopisane po wynikach (18.12): wiersze z primem (′) pochodzą z tej nocy.
