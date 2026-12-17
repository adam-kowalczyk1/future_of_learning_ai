# Literatura B: uczenie ruchu, sygnały błędu, przypisywanie zasługi, składanie, dzieci

Stan: 2026-12-17. Pytanie: skąd system może wiedzieć, jak poprawić próbę, skoro zamiaru nie udało mu się jeszcze nigdy zrealizować?

## 0. Jak czytać tę notatkę

**Znaczniki**
- **[PEŁNY TEKST]**: otwarto pełny tekst i wyciągnięto metody oraz wyniki. Dla artykułów z PMC/eLife robił to pomocniczy model czytający stronę według moich pytań, zwykle pierwsze ok. 100 tys. znaków (bez końcówki). Liczby trzeba sprawdzić w źródle, zanim trafią do publikacji.
- **[PEŁNY TEKST, własne czytanie]**: sam czytałem wyodrębniony tekst PDF (całość albo wskazane części).
- **[TYLKO STRESZCZENIE]**: tylko abstrakt.
- **[ŹRÓDŁO WTÓRNE]**: znane z cudzego opisu albo z wyników wyszukiwania.

DOI podaję tylko, gdy je widziałem. „Wniosek mój” oznacza interpretację, której autorzy nie zbadali.

**Słowniczek**
- *Błąd przewidywania (SPE)*: różnica między tym, co miało się zobaczyć lub poczuć, a tym, co się zobaczyło.
- *Błąd celu (TE)*: różnica między wynikiem a celem.
- *Adaptacja*: przestrojenie umiejętności, która już istnieje.
- *Uczenie od zera (de novo)*: zbudowanie nowego sterowania.
- *Model w przód*: polecenie → skutek. *Model odwrotny*: pożądany skutek → polecenie.

## 1. Najkrótsza odpowiedź

1. Nie ma jednego sygnału. Co najmniej trzy działają obok siebie: błąd przewidywania, błąd celu i nagroda. Błąd przewidywania potrafi zmieniać ruch **wbrew** celowi.
2. Kierunkowy błąd przyspiesza naukę tylko wtedy, gdy uczący się wie, w którą stronę zmiana polecenia przesuwa wynik. Przy odbiciu lustrzanym ten sam odruch poprawiania **powiększał** błąd z 2,5° do 17,8°.
3. Sama informacja „udało się / nie udało się” wystarcza w zadaniach z jedną zmienną, zwykle przy warunku przesuwanym małymi krokami. Nawet wtedy część ludzi się nie uczy (10 z 30 przy 25°).
4. Prawie cała ta literatura bada przestrajanie sięgania u ludzi, którzy sięgać umieją. O umiejętności, której nigdy nie było, mówi mało. Główna praca o uczeniu od zera wprost nie rozstrzyga, jaki sygnał nim kieruje.

## 2. Błąd przewidywania a błąd celu

**Mazzoni P, Krakauer JW (2006).** An implicit plan overrides an explicit strategy during visuomotor adaptation. *J Neurosci* 26(14):3642–3645. doi 10.1523/jneurosci.5317-05.2006, PMC6674132. **[PEŁNY TEKST]**
- Co zrobiono: 18 osób, dwie grupy; obrót obrazu o 45°. Jednej grupie podano gotową strategię: celuj w sąsiedni cel.
- Wynik: strategia od razu zniosła błąd, po czym błąd **narastał**. Nauka w pierwszych 24 ruchach: 30,4% ze strategią i 34,9% bez (p = 0,223). Efekt następczy −14,4° i −16,5° (p = 0,261).
- Ograniczenia: mała próba; brak różnicy nie dowodzi równości. Inne miary różniły się między grupami: nauka całkowita 42,3% i 70,0% (p < 0,005), początkowy efekt następczy −18,5° i −25,4° (p < 0,005). Zdanie „strategia nie miała żadnego wpływu” jest więc za mocne.

**Tseng YW, Diedrichsen J, Krakauer JW, Shadmehr R, Bastian AJ (2007).** Sensory prediction errors drive cerebellum-dependent adaptation of reaching. *J Neurophysiol* 98(1):54–62. doi 10.1152/jn.00266.2007. **[TYLKO STRESZCZENIE]**
- Zdrowi i osoby z ataksją móżdżkową; ruchy „strzałem” (bez korekty w locie) i z korektą.
- Możliwość korekty nie zmieniała adaptacji zdrowych, więc do nauki wystarczał sam błąd czuciowy. Chorzy byli podobnie upośledzeni w obu warunkach.
- Liczebności i wielkości efektów nie widziałem.

**Taylor JA, Krakauer JW, Ivry RB (2014).** Explicit and implicit contributions to learning in a sensorimotor adaptation task. *J Neurosci* 34(8):3023–3032. PMC3931506. **[PEŁNY TEKST]**
- 60 osób (4 × 15), obrót 45°, 320 prób. Uczestnicy mówili przed ruchem, gdzie celują; różnica dawała część nieświadomą.
- Część nieświadoma w pierwszych 8 próbach: 10,5° (obraz ciągły) i 2,3° (tylko wynik końcowy); w ostatnich 8: 33,9° i 26,2°.
- Interpretacja autorów: świadome celowanie korzysta z błędu celu, nieświadome przestrajanie z błędu przewidywania.
- Ograniczenia: część nieświadomą liczono przez odejmowanie. Z efektem następczym wiązała się słabo (r = 0,36; p = 0,049).

**Kim HE, Parvin DE, Ivry RB (2019).** The influence of task outcome on implicit motor learning. *eLife* 8:e39882. PMC6488295. **[PEŁNY TEKST]**
- Kursor zawsze odchylał się o stały kąt, niezależnie od ruchu. Zmieniano tylko wielkość celu, czyli to, czy kursor go „trafiał”. N = 48, 32, 24 i kontrola 12.
- Trafienie obniżało końcową adaptację o ok. 35% (dośw. 1: p = 0,016; dośw. 2: p = 0,016), a w dośw. 3 o ok. 45%. Błąd przewidywania był ten sam.
- Wniosek: czysta teza „nieświadoma adaptacja zależy wyłącznie od błędu przewidywania” jest nie do utrzymania.
- Ograniczenia: wpływ na wczesne tempo tylko graniczny (p = 0,08 i 0,06). Nie wiadomo, czy wynik zadania jest wzmocnieniem, czy osobnym błędem; modele dwóch rodzajów pasowały niemal równie dobrze po dodaniu trzeciego składnika.

**Leow LA, Marinovic W, de Rugy A, Carroll TJ (2018).** Task errors contribute to implicit aftereffects in sensorimotor adaptation. *Eur J Neurosci* 48(11):3397–3409. **[TYLKO STRESZCZENIE]**
- Cel przesuwano w trakcie ruchu tak, że błąd celu znikał. Kompensacja była wolniejsza, a efekt następczy mniejszy.

**Leow LA, Marinovic W, de Rugy A, Carroll TJ (2020).** Task errors drive memories that improve sensorimotor adaptation. *J Neurosci* 40(15):3075–3088. doi 10.1523/jneurosci.1506-19.2020, PMC7141883. **[PEŁNY TEKST]**
- 144 osoby, zaburzenie 30°. Błąd celu był zwykły, losowy albo usunięty.
- Późniejsza nauka była szybsza tylko po treningu, w którym dało się **skorygować** błąd celu: 75,1% kompensacji wobec 40,6% u nowicjuszy. Po błędach losowych 53,3% (nieistotne).
- Trening bez obrotu kursora, z samym przeskakującym celem, też wystarczył: 69,8% wobec 32,2% w pierwszych 5 cyklach.
- Ograniczenia: autorzy przyznają, że część wyników nie spełnia ścisłej definicji „oszczędności” przy ponownej nauce. Małe grupy (12).

**Hadjiosif AM, Krakauer JW, Haith AM (2021).** Did we get sensorimotor adaptation wrong? Implicit adaptation as direct policy updating rather than forward-model-based learning. *J Neurosci* 41(12):2747–2761. PMC8018745. **[PEŁNY TEKST]**
- 47 osób, trzy doświadczenia z odbiciem lustrzanym.
- Błąd **rósł** z 2,5 ± 0,2° do 17,8 ± 1,3° (p < 10⁻⁶); w powtórzeniu z 2,7° do 18,0°. Reguła poprawiania nie odwróciła znaku, choć powinna.
- Interpretacja autorów: nieświadoma adaptacja zmienia polecenie wprost, z założoną na stałe zależnością „błąd → poprawka”, a nie przez aktualizację modelu w przód.
- Ograniczenia: po wykluczeniach ok. 9–12 osób na doświadczenie; rozstrzygnięcie opiera się na symulacjach. Autorzy nie wykluczają roli modelu w przód w ocenie stanu ani na późniejszym etapie.

**Przeglądy**
- Shadmehr R, Smith MA, Krakauer JW (2010). Error correction, sensory prediction, and adaptation in motor control. *Annu Rev Neurosci*. doi 10.1146/annurev-neuro-060909-153135. **[TYLKO STRESZCZENIE]** Teza: modele w przód są stale kalibrowane błędem przewidywania. Praca Hadjiosifa i in. podważa tę tezę jako opis *uczenia się polecenia*.
- Wolpert DM, Diedrichsen J, Flanagan JR (2011). Principles of sensorimotor learning. *Nat Rev Neurosci*. doi 10.1038/nrn3112. **[TYLKO STRESZCZENIE]** Streszczenie nie podaje żadnej tezy, na której można by się oprzeć.

## 3. Nauka z samej nagrody lub „udało się / nie udało się”

**Izawa J, Shadmehr R (2011).** Learning from sensory and reward prediction errors during motor adaptation. *PLoS Comput Biol* 7(3):e1002012. doi 10.1371/journal.pcbi.1002012, PMC3053313. **[PEŁNY TEKST]**
- N = 14, 27, 11. Obrót narastał o 1° co 40 prób, do 8°. Porównano: pełny obraz, tylko punkt końcowy, tylko sukces/porażka.
- Zmiana ruchu prawie taka sama: 7,63° (obraz) i 7,49° (nagroda), p > 0,8. Przy samej nagrodzie większa zmienność i mniej trafień: 76% wobec ponad 95%.
- Co się zmieniło w głowie: odczuwane położenie ręki przesunęło się o 8,8 ± 0,6° tylko przy obrazie; przy nagrodzie bez zmiany (p = 0,8). Uogólnienie na inne kierunki było przy nagrodzie węższe (p = 0,005).
- Ograniczenia: małe grupy. Tempo narzucał powolny plan zaburzenia, więc **z równego wyniku końcowego nie wynika równa szybkość nauki**.

**Nikooyan AA, Ahmed AA (2015).** Reward feedback accelerates motor learning. *J Neurophysiol*. doi 10.1152/jn.00032.2014. **[PEŁNY TEKST, własne czytanie części wyników]**
- Nagły obrót 30°, 450 prób; dośw. 1: 46 osób, dośw. 2: 17. Najlepsze znalezione porównanie *obrazu* z *liczbą punktów* malejącą płynnie z błędem.
- Średni błąd, same punkty i sam obraz: próby 1–50: 17,4° i 12,2°; 51–200: 10,9° i 6,8°; 201–450: 4,9° i 3,3° (wszystkie p < 0,001). Końcowy poziom podobny.
- Obraz razem z punktami: tempo 0,457 wobec 0,212 przy samym obrazie (p = 0,047).
- Ograniczenia: duże różnice między ludźmi, grupy po 5–11 osób, wynik łączenia na granicy istotności.

**Therrien AS, Wolpert DM, Bastian AJ (2016).** Effective reinforcement learning following cerebellar damage requires a balance between exploration and motor noise. *Brain*. doi 10.1093/brain/awv329, PMC4949390. **[PEŁNY TEKST]**
- 60 młodych zdrowych; 12 osób z uszkodzeniem móżdżku i 12 rówieśników. Obrót 15°, 320 prób. W wariancie „zamkniętym” próg sukcesu podążał za średnią z 10 ostatnich ruchów.
- Chorzy uczyli się z nagrody słabiej niż rówieśnicy (p = 0,026; trafienia 0,57 wobec 0,73), ale zachowywali to, czego się nauczyli. Po nauce z błędu nie zostawało im prawie nic.
- Model: liczy się *celowa* zmienność w stosunku do *szumu*, o którym układ nie wie. Chorzy mieli więcej szumu.
- Ograniczenia: 12 chorych; model nie pasował do 4 z 34 osób.

**Holland P, Codol O, Galea JM (2018).** Contribution of explicit processes to reinforcement-based motor learning. *J Neurophysiol*. doi 10.1152/jn.00901.2017, PMC6032115. **[PEŁNY TEKST]**
- Sukces/porażka, obrót rosnący o 1° co 20 prób. Przy 15° nauczyli się wszyscy (10 z 10). Przy 25° **tylko 20 z 30**; reszta odpadała średnio przy 13,0 ± 5,1° i wracała prawie do punktu wyjścia.
- U tych, którym się udało, większość efektu była świadoma. Dodatkowe zadanie umysłowe zniosło naukę u wszystkich (0 z 10; w grupie kontrolnej 6 z 10).
- Ograniczenia: brak analizy mocy; w dośw. 1 37 kobiet i 3 mężczyzn; nie da się wykluczyć roli uwagi i motywacji.

**Cashaback JGA, McGregor HR, Mohatarem A, Gribble PL (2017).** Dissociating error-based and reinforcement-based loss functions during sensorimotor learning. *PLoS Comput Biol*. doi 10.1371/journal.pcbi.1005623, PMC5550011. **[PEŁNY TEKST]**
- N = 30 i 90. Zaburzenie o skośnym rozkładzie: średnia i najczęstsza wartość leżą gdzie indziej.
- Przy obrazie błędu ludzie kompensowali **średnią** (wykładnik kary 1,99 ± 0,11, czyli prawie kwadrat błędu). Przy samym sukcesie/porażce celowali tam, gdzie **najczęściej się trafia**. Gdy były oba sygnały, wygrywał obraz błędu (p = 0,922 wobec samego błędu).
- Znaczenie: oba sygnały mogą prowadzić do **różnych** rozwiązań, nie tylko w różnym tempie.

**Cashaback JGA, Lao CK, Palidis DJ, Coltman SK, McGregor HR, Gribble PL (2019).** The gradient of the reinforcement landscape influences sensorimotor learning. *PLoS Comput Biol*. doi 10.1371/journal.pcbi.1006839, PMC6417747. **[PEŁNY TEKST]**
- 120 osób, 450 ruchów. Szansa nagrody rosła stromo albo łagodnie (22,2% i 11,1% na jednostkę zmienności); na starcie 33%.
- Stromo było szybciej (p = 0,012 wśród uczących się). Stała czasowa w dopasowanym modelu: 28 i 50 prób. Nie nauczyło się 3 z 40 i 11 z 40 osób.
- Autorzy: model wymaga, by szansa sukcesu **zmieniała się w zasięgu zwykłej zmienności ruchu**. Dalej potrzebne jest świadome szukanie. W dośw. 2 22,5% osób poszło w gorszą stronę.

## 4. Zmienność i szukanie po porażce

**Wu HG, Miyamoto YR, Gonzalez Castro LN, Ölveczky BP, Smith MA (2014).** Temporal structure of motor variability is dynamically regulated and predicts motor learning ability. *Nat Neurosci* 17:312–321. doi 10.1038/nn.3616, PMC4442489. **[PEŁNY TEKST]**
- Zmienność w kierunku ważnym dla zadania przewidywała szybszą naukę: r = 0,75 (20 osób, nagroda; 0,61 bez osoby skrajnej) i r = 0,46 (40 osób, siła zależna od prędkości). Zmienność ogólna słabiej: r = 0,43.
- Ograniczenia: autorzy sami piszą, że to korelacje, nie przyczyna. Testy jednostronne.

**He K, Liang Y, Abdollahi F, Fisher Bittmann M, Kording K, Wei K (2016).** The statistical determinants of the speed of motor learning. *PLoS Comput Biol*. PMC5015831. **[PEŁNY TEKST]**
- 4 doświadczenia po 20 osób. Większej zmienności towarzyszyła nauka wolniejsza, szybsza albo taka sama, zależnie od zadania. Korelacje r = 0,05; 0,24; 0,02; 0,28, żadna istotna.
- Zebrane 5 dawnych badań (n = 132): r = −0,058, p = 0,51.
- **To nie jest powtórzenie doświadczeń Wu i in.** Autorzy nie odtwarzali zadania z nagrodą, badali wyłącznie naukę z błędu. Podważają ogólną regułę, nie wynik Wu dla nagrody.
- Wyjaśnienie: szum czujników zwiększa zmienność i spowalnia naukę, a zmienność samego stanu zwiększa jedno i drugie.

**Pekny SE, Izawa J, Shadmehr R (2015).** Reward-dependent modulation of movement variability. *J Neurosci* 35(9):4015–4024. PMC4348194. **[PEŁNY TEKST]**
- 9 osób z chorobą Parkinsona, 8 rówieśników, 9 młodych. Po próbie bez nagrody następny ruch zmieniał się bardziej (p < 0,001), najmocniej po trzech porażkach z rzędu.
- U chorych zmienność nie zależała od szansy nagrody (p = 0,846), u zdrowych tak (p ≤ 0,002).
- Ograniczenia: bardzo małe grupy; chorzy badani tylko na lekach. Różnica zmienności po porażce była istotna wobec młodych (p = 0,015), ale **nie** wobec rówieśników (p = 0,277).

**Dhawale AK, Miyamoto YR, Smith MA, Ölveczky BP (2019).** Adaptive regulation of motor variability. *Curr Biol*. doi 10.1016/j.cub.2019.08.052, PMC7339968. **[PEŁNY TEKST]**
- 10 szczurów, ok. 3,3 mln prób. Zmienność stopniowo rośnie, gdy nagród jest mało. Pamięć wyników: stała 4,9 ± 0,8 próby. Wolniejszy proces stroi siłę tej reakcji przez ok. 5 tys. prób.
- Pominięcie naturalnych powiązań między kolejnymi ruchami zawyżało efekt o ok. 200–250%. To ostrzeżenie dla prostych analiz „co po porażce”.
- Ograniczenia: jedno jednowymiarowe zadanie; korzyść dla nauki pokazano w symulacji.

**van der Kooij K, van Mastrigt NM, Cashaback JGA (2023).** Failure induces task-irrelevant exploration during a stencil task. *Exp Brain Res*. PMC9852808. **[PEŁNY TEKST]**
- 22 osoby (plan: 27). Po porażce rosła też zmienność cechy, która na nagrodę nie wpływała (p < 0,01). Ludzie nie wiedzą, *co* zawiniło, i zmieniają także rzeczy nieistotne.
- Ograniczenia: wymiarów nie da się porównać ilościowo; polecenie mogło sugerować, że wzór ruchu jest ważny.

**van der Kooij K, Smeets JBJ, van Mastrigt NM, van Wijk BCM (2025).** The sign of exploration during reward-based motor learning is not independent from trial to trial. *Exp Brain Res* 243:117. doi 10.1007/s00221-025-07074-z. **[PEŁNY TEKST, własne czytanie głównych części]**
- 61 osób. Gdyby szukanie było czystym losowaniem, 1/3 kolejnych zmian miałaby ten sam znak. Było 0,40 i 0,41 (p < 0,001). **Ludzie nie szukają czysto losowo**: częściej idą dalej w tę samą stronę.
- Przy stałym, odległym progu nagrody żadnego celu nie rozwiązało 6 osób, przy progu podążającym za wynikiem jedna. Różnica nauki między grupami nie była jednak istotna (p = 0,15).
- Ograniczenia: związek z nauką nieistotny (rho = 0,17 i 0,32); grupy różniły się miejscem badania.

## 5. Modele w przód i odwrotne, nauka z „nieudanych” wyników

**Jordan MI, Rumelhart DE (1992).** Forward models: supervised learning with a distal teacher. *Cognitive Science* 16(3):307–354. **[ŹRÓDŁO WTÓRNE]** (pełny tekst niedostępny)
- Najpierw uczy się modelu w przód, potem przepuszcza przez niego błąd wyniku i tak poprawia sterowanie. To zamienia „wynik był za bardzo w lewo” na „zmień polecenie tak”.
- Uczenie odwrotności wprost z par (polecenie, wynik) zawodzi, gdy do jednego wyniku prowadzi wiele poleceń, a ich średnia nie jest poprawna.
- Twierdzenia, że wystarcza *niedokładny* model w przód, **nie udało się sprawdzić**. Nie należy go cytować na podstawie tej notatki.

**Rolf M, Steil JJ, Gienger M (2010).** Goal babbling permits direct learning of inverse kinematics. *IEEE Trans Auton Ment Dev* 2(3):216–229. **[TYLKO STRESZCZENIE i fragmenty]**
- Robot próbuje osiągać *cele*, a nie losuje ruchy. Każda próba, także chybiona, jest poprawnym przykładem „to polecenie daje ten wynik”. Losowe ruchy nie dawały poprawnej odwrotności. Skala: do 50 stopni swobody, wyłącznie kinematyka.
- Liczby prób i błędów nie widziałem.

**Baranes A, Oudeyer PY.** Active learning of inverse models with intrinsically motivated goal exploration in robots. arXiv:1301.4862. **[PEŁNY TEKST]** (błędy liczbowe są tylko na wykresach)
- Ramię 7, 15 i 30 stopni swobody, 200 tys. mikroruchów, 15 powtórzeń. Przy 15 i 30 stopniach wybieranie celów wygrywało z losowaniem ruchów (p = 0,002 dla 15).
- **Granice:** przy 7 stopniach losowanie ruchów bywało lepsze od losowania celów. Gdy przestrzeń celów była dużo większa od osiągalnej, nawet wersja wybierająca cele po postępie przegrywała z losowymi ruchami. Cele głównie nieosiągalne nie uczą.
- Założenia: powrót do pozycji spoczynkowej i lokalnie liczona zależność ruch → wynik.

**Werfel J, Xie X, Seung HS (2005).** Learning curves for stochastic gradient descent in linear feedforward networks. *Neural Comput*. doi 10.1162/089976605774320539. **[TYLKO STRESZCZENIE]**
- Teoria: gdy zamiast kierunku błędu jest tylko jedna liczba, nauka przez losowe zaburzanie wyjść jest wolniejsza tyle razy, **ile jest wyjść**. Zaburzanie wag: dodatkowo tyle razy, ile jest wejść.
- Dotyczy sieci liniowych przy najlepszym kroku; autorzy zaznaczają, że to nie jest prawo ogólne.

## 6. Nauka od zera

**Yang CS, Cowan NJ, Haith AM (2021).** De novo learning versus adaptation of continuous control in a manual tracking task. *eLife* 10:e62578. PMC8266385. **[PEŁNY TEKST]**
- 20 osób: obrót 90° albo odbicie lustrzane, 450 ruchów między pomiarami w jednej sesji; potem 20 osób prawie bez ćwiczenia punkt–punkt.
- Obrót: kompensacja 72,5°, efekt następczy 32,4°, czyli część to przestrojenie. Odbicie: **brak efektu następczego** (p = 0,21), poprawa tylko w wolnych ruchach. Autorzy: powstaje nowe sterowanie.
- **Autorzy nie ustalają, jaki sygnał błędu tym kieruje.** Wymieniają możliwości (modele w przód i odwrotny, nagroda), ale ich nie sprawdzają.
- Ograniczenia: 10 osób na grupę; mniejszą naukę w drugim badaniu może tłumaczyć krótszy kontakt z zadaniem.

**Haith AM, Yang CS, Pakpoor J, Kita K (2022).** De novo motor learning of a bimanual control task over multiple days of practice. *J Neurophysiol*. doi 10.1152/jn.00474.2021. **[TYLKO STRESZCZENIE]**
- Ludzie **znali regułę** sterowania, a mimo to początkowo sobie nie radzili. Po 4 dniach byli blisko zwykłego kursora, z małą trwałą różnicą. Wiedza, co zrobić, nie daje od razu umiejętności.

**Krakauer JW, Hadjiosif AM, Xu J, Wong AL, Haith AM (2019).** Motor learning. *Compr Physiol* 9:613–663. doi 10.1002/cphy.c170043. **[ŹRÓDŁO WTÓRNE]**
- Rozdziela wybór celu, wybór działania i wykonanie. Adaptacja i uczenie kolejności to wąskie wycinki uczenia ruchu.

**Wzmacnianie błędu** **[ŹRÓDŁO WTÓRNE]**: wyniki mieszane, zależne od poziomu ucznia i trudności zadania. Nie otworzyłem tych prac, więc nie opieram na nich wniosków.

**Znajomość wyniku:** McKay i in. (2022), metaanaliza rzadszej informacji zwrotnej, *Psychology of Sport and Exercise*. **[TYLKO STRESZCZENIE]** Rzadsza informacja **nie** dawała istotnej korzyści w żadnym momencie, niepewność była duża. Osobna metaanaliza z rejestracją: g = 0,06 od razu i 0,21 później, różnica nieistotna (p = 0,47). Podręcznikowa zasada „rzadsza informacja lepiej uczy” nie ma mocnych podstaw.

## 7. Przypisywanie zasługi i winy

**McDougle SD, Boggess MJ, Crossley MJ, Parvin D, Ivry RB, Taylor JA (2016).** Credit assignment in movement-dependent reinforcement learning. *PNAS* 113(24):6797–6802. doi 10.1073/pnas.1523669113. **[PEŁNY TEKST, własne czytanie głównej części]**
- Wybór z dwóch opcji klawiszem, ruchem bez obrazu albo ruchem z widocznym chybieniem (po 20 osób). Wypłaty ustalone z góry i równe.
- Klawisz: wybór bezpieczny. Ruch z widocznym chybieniem: wybór ryzykowny, czyli odwrotnie (F(2,57) = 30,1; p < 0,001). Ruch bez obrazu: pośrodku.
- Interpretacja: widoczny błąd wykonania przenosi winę z *wyboru* na *wykonanie*, więc wartość opcji prawie nie spada. Wielkość chybienia nie miała znaczenia dla wyboru, liczył się sam fakt.
- Ruch jednocześnie poprawiał się według kierunku błędu (średnia waga −0,43 na następną próbę).
- Powiedzenie ludziom, że nie mają wpływu na wynik, nic nie zmieniło (p = 0,51).
- Ograniczenia: wynik z móżdżkiem jest słaby (10 na grupę, interakcja p = 0,23, istotne tylko zaplanowane porównanie). Badano wybór z dwóch opcji, a nie przypisanie winy *fragmentowi* długiego ruchu.

Luka: nie znalazłem tu dobrego badania na ludziach o tym, który **moment** lub która **część** złożonego, nieudanego ruchu dostaje poprawkę.

## 8. Dzieci

**Hill NM, Tripp HM, Wolpert DM, Malone LA, Bastian AJ (2025).** Age-dependent predictors of effective reinforcement motor learning across childhood. *eLife* 13:RP101036. doi 10.7554/elife.101036, PMC12393884. **[PEŁNY TEKST]**
- 298 dzieci (3–17 lat) i 87 dorosłych; 100 prób nauki z sukcesu/porażki.
- Młodsze uczyły się gorzej (R² = 0,256; p < 0,001). Z wiekiem **szukanie po porażce rosło prawie czterokrotnie**, a szum ruchu malał o ok. 40%.
- Ułatwienie zadania (osobne cele zamiast ciągłych, pewna zamiast losowej nagrody) pomagało niezależnie od siebie (oba p < 0,001). W najłatwiejszej wersji najmłodsze dzieci uczyły się podobnie jak dorośli.
- U dzieci 3–5 lat w najtrudniejszym wariancie tylko 43% lepiej opisywał model z szukaniem po porażce niż sam szum; w najłatwiejszym 86%.
- Ograniczenia: głównie badanie przez internet, różne urządzenia, przekrój wieku zamiast śledzenia tych samych dzieci.

**Giron AP, Ciranka S, Schulz E, van den Bos W, Ruggeri A, Meder B, Wu CM (2023).** Developmental changes in exploration resemble stochastic optimization. *Nat Hum Behav* 7:1955–1967. doi 10.1038/s41562-023-01662-1, PMC10663152. **[PEŁNY TEKST]**
- 281 osób, 5–55 lat, wybieranie pól na siatce 8 × 8, 25 wyborów w rundzie. To **wybieranie, nie ruch**.
- Wyniki rosły z wiekiem (r = 0,51). Losowość i pociąg do niepewności szybko malały do ok. 8–9 lat, uogólnianie rosło do ok. 13.
- Autorzy: to **nie** jest proste „stygnięcie”; zmienia się kilka rzeczy naraz i poprawia się zarówno szukanie, jak i korzystanie. Żaden z badanych algorytmów nie był wiarygodnie lepszy od dorosłych (p = 0,675 i 0,447).
- Ograniczenia: przekrój wieku, jedno zadanie, połączone trzy zbiory. Podobieństwo przebiegu nie dowodzi, że mózg wykonuje taki algorytm.

**Gopnik A i in. (2017).** Changes in cognitive flexibility and hypothesis search across human life history from childhood to adolescence to adulthood. *PNAS* 114(30):7892–7899. doi 10.1073/pnas.1700811114, PMC5544286. **[PEŁNY TEKST]**
- Nietypowa reguła przyczynowa („potrzebne dwa klocki naraz”). Przyjęło ją: 4 lata 0,92; 6–7 lat 0,56; 9–11 lat 0,60; 12–14 lat 0,28; dorośli 0,25.
- Ograniczenia: dane 4-latków i dorosłych pochodzą z wcześniejszej pracy. Wynik może oznaczać słabsze wcześniejsze przekonania dzieci, niekoniecznie lepsze szukanie. W zadaniu społecznym wzór był inny.

**Ruitenberg MFL, Koppelmans V, Seidler RD, Schomaker J (2023).** Developmental and age differences in visuomotor adaptation across the lifespan. *Psychol Res* 87(6):1710–1717. doi 10.1007/s00426-022-01784-7, PMC10366290. **[PEŁNY TEKST]**
- 253 osoby, 8–70 lat, obrót 45°. Wczesna adaptacja najszybsza ok. 35. roku życia, wolniejsza u młodszych i starszych (R² = 0,09). Późna bez różnic.
- Ograniczenia: tylko 40 prób; bez podziału na część świadomą i nieświadomą.

Prac Cluffa i Konczaka o dzieciach nie otworzyłem.

## 9. Składanie umiejętności z części

**Lake BM, Salakhutdinov R, Tenenbaum JB (2015).** Human-level concept learning through probabilistic program induction. *Science* 350:1332–1338. doi 10.1126/science.aab3050. **[PEŁNY TEKST, własne czytanie części wyników]**
- Rozpoznanie nowego znaku po jednym przykładzie. Błąd: ludzie 4,5% (N = 40), model 3,3%, sieć splotowa 13,5%.
- Bez uczenia się z wcześniejszych alfabetów 11,0%, bez składania z części 14,0%. Po 5 zamiast 30 alfabetów nadal 4,3% i 4,0%.
- Ograniczenia: pojęcie pociągnięcia pióra i relacji wbudowano, a model uczył się z nagranych ruchów ludzi. To **nie** jest nauka z porażek.

**Ellis K i in. (2021), DreamCoder.** Czytana wersja arXiv:2006.08381. **[PEŁNY TEKST, własne czytanie wyników]**
- Na przemian: rozwiązywanie zadań, wyciąganie wspólnych części do biblioteki, ćwiczenie na wymyślonych zadaniach. Edycja tekstu: 3,7% rozwiązanych przed nauką, 79,6% po.
- W rysowaniu i budowaniu wież prawie 100%; żadna wersja bez któregoś składnika nie przekroczyła 60%. Prawa fizyki: 93% z 60.
- Koszt: zwykle ok. doby na 20–100 procesorach. Odtworzenie podstaw programowania z minimalnego zestawu: ok. 5 dni na 64 procesorach.
- Ograniczenia: biblioteka rośnie z zadań **rozwiązanych**. Wniosek mój: gdy na starcie nie da się rozwiązać niczego, nie ma z czego jej budować. Potrzebne są łatwiejsze zadania albo ćwiczenie na własnych wytworach, gdzie rozwiązanie jest znane z konstrukcji.

**Tian LY, Ellis K, Kryven M, Tenenbaum JB (2020).** Learning abstract structure for drawing by efficient motor program induction. arXiv:2008.03519. **[PEŁNY TEKST, własne czytanie głównej części]**
- 104 osoby (2 wykluczone), 15–20 minut, dwa zestawy ćwiczebne, wspólny test, bez oceny wyników.
- Ludzie przejęli sposób składania rysunku ze swojego zestawu i przenieśli go na nowe oraz obrócone rysunki. Model bez nauki nie rozwiązał testu; po nauce mylił się o 1,9 i 0,35 kreski na 11,6.
- Najlepiej pasował model łączący składanie **i** koszt ruchu, ale nie wyjaśniał całej zmienności ludzi.
- Ograniczenia: wszyscy umieli rysować linie i koła. Zmienił się *porządek* znanych ruchów, nie powstała nowa umiejętność ruchowa.

**Rule JS, Tenenbaum JB, Piantadosi ST (2020).** The child as hacker. *Trends Cogn Sci*. doi 10.1016/j.tics.2020.07.005, PMC7673661. **[TYLKO STRESZCZENIE]**
- Propozycja, nie eksperyment: dziecko ulepsza swój „kod” wieloma sposobami i dla wielu celów, nie jednym lokalnym szukaniem.

## 10. Aktywne wnioskowanie

**Gershman SJ (2019).** What does the free energy principle tell us about the brain? arXiv:1901.07945. **[PEŁNY TEKST, własne czytanie całości]**
- Zasada mówi, że mózg zmniejsza „zaskoczenie”, a działanie służy i celowi, i zdobywaniu wiedzy.
- Bez dodatkowych założeń jej przewidywania są **nieodróżnialne** od zwykłego wnioskowania bayesowskiego. Kodowanie predykcyjne nie wynika z niej samej, tylko z kilku dodatkowych wyborów.
- Cenienie informacji wynika też ze zwykłej teorii decyzji, więc nie jest odrębnym przewidywaniem. Różnice pojawiają się tylko w szczególnych warunkach (np. unikanie zmiennych wyników).
- Gershman nie twierdzi, że zasada jest fałszywa. Twierdzi, że **sprawdzać można konkretne modele, nie samą zasadę**.

Prac Fristona nie czytałem bezpośrednio. Dla nas: odwołanie się do tej zasady niczego nie rozstrzyga; trzeba podać konkretny model i przewidywanie, którego nie daje zwykły model z celem i niepewnością.

## 11. Odpowiedzi na pytania

### (i) Jaki sygnał napędza poprawę, gdy cel nigdy nie jest w pełni osiągnięty?

- **Błąd przewidywania** działa bez sukcesu, ale poprawia zgodność ruchu z oczekiwaniem, nie realizację celu. U Mazzoniego i Krakauera oddalał od celu.
- **Błąd celu** napędza świadome celowanie (Taylor) i pamięć ułatwiającą późniejszą naukę (Leow 2020). Warunkiem było to, że błąd dawało się skorygować.
- **Nagroda** działa, jeśli sukces czasem się zdarza albo próg podąża za wynikiem.
- Chybienie samo coś zmienia: adaptacja była o ok. 35% większa, gdy kursor nie trafiał (Kim).
- Wniosek mój: przy celu nigdy nieosiągniętym użyteczne pozostają dwie rzeczy: *co faktycznie wyszło* (przykład do modelu, jak w próbowaniu celów) i *w którą stronę oraz jak daleko od celu*. Samo „nie” nie wystarcza.

### (ii) Ile informacji niesie nieudana próba?

| Sygnał | Co mówi porażka | Dane o szybkości |
|---|---|---|
| Kierunek i wielkość błędu | gdzie wyszło względem celu | obrót 30°, próby 1–50: średni błąd 12,2° (Nikooyan) |
| Jedna liczba (punkty) | jak daleko, bez kierunku | te same próby: 17,4°; później 10,9° wobec 6,8°; na końcu podobnie |
| Sukces/porażka | najwyżej 1 bit | stała 28 lub 50 prób zależnie od stromości (Cashaback 2019); przy 25° nie nauczyło się 10 z 30 (Holland) |
| Zawsze porażka | nic nowego ponad „nie tutaj” | przy odległym stałym progu 6 osób nie rozwiązało nic, przy podążającym 1 (van der Kooij 2025) |

- Wierszy **nie wolno dzielić przez siebie**: zadania, zaburzenia i miary są różne. Bezpośrednio porównano tylko dwa pierwsze.
- Rachunek mój: informacja z wyniku tak/nie zależy od szansy sukcesu p. Dla p = 0,5 to 1 bit, 0,33: 0,92, 0,05: 0,29, 0,01: 0,08, dla 0: zero. Dlatego pomagają próg podążający za wynikiem i łatwiejsze cele.
- Różnica w jednej zmiennej jest umiarkowana (błąd większy ok. 1,4–1,6 raza). Teoria (Werfel) mówi, że rośnie z liczbą niezależnie sterowanych wielkości. **Nie znalazłem pomiaru tego u ludzi w zadaniu o wielu wymiarach.**
- Kierunek błędu jest wart tyle, ile znajomość zależności „zmiana polecenia → zmiana wyniku”. Przy złym znaku szkodzi (Hadjiosif).

### (iii) Ile wcześniejszej wiedzy potrzebują ludzie?

- Dużo, i w badaniach jest ona prawie zawsze ukryta: dorośli od lat sięgają, rysują i rozumieją polecenie. „Nauka z 20 przykładów” to zwykle nowe złożenie starych części.
- Wcześniejsza wiedza da się zmierzyć w modelu: jej usunięcie podnosiło błąd z 3,3% do 11,0%, a usunięcie składania do 14,0% (Lake). Pięć alfabetów wystarczało prawie tak jak trzydzieści.
- Wiedza o regule nie wystarcza: sterowanie oburącz wymagało dni mimo znajomości zasady (Haith 2022).
- Dobrze dobrana postać zadania częściowo zastępuje dojrzałość: w najłatwiejszym wariancie małe dzieci dorównywały dorosłym (Hill).
- Nikt z czytanych autorów nie podaje „ile” w jednostkach, które dałoby się przenieść na robota.

### (iv) Czy potrzebny jest pełny model świata?

- **Nie ma na to dowodu, a kilka wyników temu przeczy.** Z samej nagrody ludzie zmieniali ruch bez zmiany przewidywań o położeniu ręki (Izawa). Nieświadoma adaptacja wygląda raczej na bezpośrednią poprawkę polecenia (Hadjiosif).
- Potrzebna jest jednak **lokalna** wiedza: w którą stronę zmiana polecenia przesuwa wynik. Bez niej kierunkowego błędu nie da się użyć.
- Cena braku modelu: węższe uogólnienie (Izawa), wolniejsza nauka (Nikooyan), częstsze niepowodzenia (Holland).
- Wniosek mój: rozsądny punkt wyjścia to model lokalny, dokładny tam, gdzie próbujemy, i poprawiany każdą próbą. To hipoteza, nie wynik z literatury.

### (v) Czego naprawdę nie wiadomo?

1. Jaki sygnał kieruje budowaniem **nowej** umiejętności.
2. Jak ludzie ustalają, która część lub który moment długiego nieudanego ruchu zawinił.
3. Jak szybkość nauki z kierunku, liczby i tak/nie zmienia się z liczbą wymiarów u ludzi.
4. Skąd bierze się poprawny znak zależności „polecenie → wynik” w nowej sytuacji i po ilu próbach się odwraca.
5. Czy szukanie po porażce **powoduje** lepszą naukę. Wu i Pekny mają głównie korelacje.
6. Czy u dzieci szukanie w ruchu naprawdę rośnie z wiekiem, czy to skutek rozumienia zadania, pamięci lub motywacji.
7. Jak powstają same elementy, z których potem się składa. Modele składania dostają je na starcie.

## 12. Dowody przeciw prostej opowieści

Prosta opowieść: „porażka daje błąd, błąd poprawia model świata, lepszy model prowadzi do celu; dzieci dużo szukają, więc szybko się uczą”.

1. **Poprawianie błędu może oddalać od celu** (Mazzoni i Krakauer 2006).
2. **Błąd z kierunkiem może szkodzić**: 2,5° → 17,8° (Hadjiosif i in. 2021).
3. **Nauka nie musi zmieniać przewidywań** (Izawa i Shadmehr 2011).
4. **Błąd przewidywania nie wystarcza do trwałej korzyści**; trzeba było korygować błąd celu (Leow i in. 2020).
5. **Nieświadoma adaptacja nie jest obojętna na sukces** (Kim i in. 2019), wbrew wcześniejszemu czystemu podziałowi.
6. **Nauka z nagrody bywa głównie świadoma i krucha**: drugie zadanie zniosło ją zupełnie (Holland i in. 2018).
7. **Większa zmienność nie oznacza ogólnie szybszej nauki**: r = −0,058 w 5 badaniach (He i in. 2016). Ale to nie było powtórzenie zadania z nagrodą.
8. **Szukanie nie jest czysto losowe** (van der Kooij i in. 2025) i obejmuje cechy nieistotne (2023).
9. **Małe dzieci szukały w ruchu mniej, nie więcej** (Hill i in. 2025), odwrotnie niż w wybieraniu pól (Giron i in. 2023). Autorzy tłumaczą to rolą szumu ruchu i budową zadania. Nie ma jednej „dziecięcej skłonności do szukania”.
10. **Próbowanie celów nie zawsze wygrywa z losowym ruchem**: przegrywa, gdy większość celów jest nieosiągalna (Baranes i Oudeyer).
11. **Różne sygnały prowadzą do różnych rozwiązań** (Cashaback i in. 2017).
12. **Rzadsza informacja o wyniku nie ma potwierdzonej przewagi** (McKay i in. 2022, tylko streszczenie).

## 13. Co z tego wynika dla doświadczenia (wnioski moje)

- Porównywać przy **tym samym budżecie prób** cztery sygnały: kierunek błędu, odległość, tak/nie ze stałym progiem, tak/nie z progiem podążającym. Robić to przy kilku liczbach wymiarów; tej luki literatura nie wypełnia.
- Dodać próbę z **odwróconym znakiem** działania. Odróżnia ucznia, który zna lokalną zależność, od ucznia z poprawką wpisaną na stałe.
- Zapisywać osobno błąd przewidywania i błąd celu. Mogą iść w przeciwne strony.
- Każdą nieudaną próbę zapisywać jako poprawny przykład tego, co faktycznie wyszło.
- Punkt odniesienia musi zawierać ucznia bez modelu świata i prostą poprawkę lokalną.
- Podawać, ile osób lub ziaren **w ogóle się nie nauczyło**, a nie samą średnią.
- Przy „co po porażce” uwzględnić naturalne powiązania między próbami (Dhawale: zawyżenie 200–250%).

## 14. Na czym ta notatka stoi słabo

- Tylko streszczenia: Tseng 2007, Leow 2018, Shadmehr 2010, Wolpert 2011, Haith 2022, Rolf 2010, Werfel 2005, Rule 2020, McKay 2022.
- Źródła wtórne: Jordan i Rumelhart 1992, Krakauer 2019, wzmacnianie błędu, prace Fristona.
- Nieprzeczytane: prace Cluffa i Konczaka o dzieciach.
- Większość badań ruchu ma 8–20 osób w grupie, zdrowych młodych dorosłych i jedno zadanie sięgania.
