# Raport poranny E15 — dzieciństwo w świecie pchania (noc 13→14 grudnia 2026)

## Podsumowanie dla Ciebie (15 zdań)
1. Przez noc wykonałem pilot i pełny bieg główny E15 (24 jednostki: 12 ziaren × 2 klocki, 1512 składowych) oraz pięć eksploracyjnych eksperymentów (D, E, F, B, C) i replikację na nowych ziarnach, za 0 USD i bez AWS.
2. **Werdykt wg prerejestracji: NIEROZSTRZYGNIĘTE** — ani losowe (K1), ani sterowane postępem uczenia (K3) dzieciństwo nie jest istotnie szybsze od uczenia zadaniowego od początku (K0): różnica szybkości K3 − K0 to +0,001 [−0,018; +0,022], K1 − K0 +0,021 [−0,006; +0,048]; replikacja na 12 nowych jednostkach (ziarna 12–17) powtórzyła ten wzorzec.
3. Nominalna przewaga K1 to artefakt miary: K1 ma niższy start (0,542 wobec 0,582), więc ma więcej miejsca na przyrost; po kontroli startu różnica to +0,002 [−0,019; +0,024].
4. **Dzieciństwo daje wiedzę, nie szybkość uczenia:** tuż po zmianie świata K0 i K3 mają sukces 0,58, uczeń od zera 0,00, a po 300 pchnięciach 0,60–0,61 wobec 0,42 u ucznia od zera i 0,57 u ucznia od zera z całym budżetem (2300 pchnięć).
5. Ta przewaga zależy od świata: przy stole pochylonym o 10° uczeń od zera ma 0,03, a po dzieciństwie 0,44–0,45; przy innym klocku jest odwrotnie (0,53–0,55 po dzieciństwie wobec 0,81 od zera).
6. Reguła postępu uczenia (K3) nie wygrywa z prostszą regułą K0 (losowe cele): start +0,002, wynik końcowy +0,010 [−0,014; +0,038], więc przewaga LP z E9 pochodzi z celowości, a nie z wyboru rejonów według postępu.
7. Nie ma dowodu na uczenie się uczenia: nachylenie przyrostu w serii (+0,039 [−0,006; +0,083] u K3) znika po kontroli startu, a doświadczenie z wcześniejszymi zmianami wręcz obniża start na kolejnej (K0/K3 w zadaniu 3: −0,136 i −0,115, oba istotne).
8. Zachowane statystyki eksploracji K3 nie przyspieszają nauki ani świeżej sieci (+0,002 [−0,014; +0,017]), ani sieci po dzieciństwie (+0,004 [−0,013; +0,021]): przenosi się wiedza w wagach, nie strategia.
9. Wiedza przenosi się też na jakościowo inny cel (obrót w miejscu: 0,75–0,81 wobec 0,04 od zera), ale to transfer wiedzy, nie meta-uczenie.
10. Kontrole zadziałały (pomieszane skutki i uczeń od zera mają start ≈ 0, zgodność wag z E9 jest dokładnie 0 dla obu klocków).
11. Po drodze znalazłem i naprawiłem cztery błędy techniczne, z czego najpoważniejszy — zły współczynnik uczenia dla klocka PR — wymusił powtórkę 12 jednostek PR (i unieważnił pierwszą analizę).
12. Nie jesteśmy bliżej celu „system sam rozwija mechanizmy poznawania”: jedyny mechanizm wyboru doświadczeń (LP) jest ręczny i nic nie daje ponad prostszą regułę.
13. Wynajem GPU nie ma sensu: cały E15 liczy się na Macu w godzinach, a ograniczeniem jest projekt eksperymentu, nie moc obliczeniowa.
14. Trzy najlepsze kierunki: uczona zamiast ręcznej reguła wyboru doświadczeń z uczciwym punktem odniesienia (E16-0/1); miara szybkości niezależna od startu i świat, w którym od zera się nie da; mechanizm wykorzystania odpowiedzi (pamięć epizodyczna) wprowadzony do E15.
15. Pełna analiza poniżej; decyzje do podjęcia rano są na końcu.

---

## 1. Co dokładnie zrobiłem przez noc
- Sprawdziłem zgodność z E9 (K1 i K3: różnica wag 0 dla KW ziarno 0 i PR ziarno 3 po poprawkach), napisałem `scripts/E15.py` (+ `E15_praca.py`, `E15_analiza.py`, `E15_dodatkowe.py`, `E15_bc.py`, `E15_wybor.py`, `E15_tabele_md.py`, `E15_raport_html.py`) i `tests/test_e15.py` (8 testów).
- Uzupełniłem prerejestrację (PREREG, Iteracja 108, dopiski 1–8) przed pilotem, przed biegiem głównym, po nim i po powtórce PR.
- **Pilot** (KW 100, KW 101, PR 100; ziarna rozłączne z biegiem głównym), ok. 39 minut na jednostkę; powtórzony po zmianie listy zmian (stary: `logs/E15/pilot_stara_lista/`).
- **Bieg główny:** ziarna 0–11 × KW, PR, 9 procesów; KW 22:55–02:09; **PR powtórzony** 02:28–03:58 po wykryciu błędu lr (nieważne wyniki PR: `logs/E15/main_PR_zly_lr/`).
- **Eksploracyjne** (rejestrowane przed pomiarem): D ciekawość, E powrót A→B→A, F obrót w miejscu, B długość dzieciństwa, C różnorodność dzieciństwa; **E15-R replikacja** na nowych ziarnach 12–17 (12 jednostek, 05:24–06:42).
- **E16:** projekt teoretyczny i krytyka (`to_human/E16_PROJEKT_TEORETYCZNY.md`), bez implementacji.

## 2. Ile eksperymentów zakończyłem
Bieg główny: 24 jednostki × 63 składowe (4 pomiary startu, 5 ramion × 5 zadań, 5 powrotów A→B→A, 5 pomiarów obrotu, ramiona ciekawości D0 i D × 3 zadania, 5 wariantów przeszczepu × 3, Z+ × 3). E15-B i E15-C: 24 jednostki każde, patrz sekcja 8b (21 składowych na jednostkę: 5 długości × 3 zadania + 2 warianty C × 3 zadania).

## 3. Ile trwały obliczenia
- Ważny bieg główny: 29,9 godziny pracy procesów, 724 800 pchnięć, 8,7 mln kroków nauki. Nieważny pierwszy bieg PR kosztował dodatkowo ok. 13 godzin procesów.
- Zegarowo: KW 3,2 h na 9 procesach, powtórka PR 1,5 h na 12 procesach, E15-B/C ok. 2,6 h, replikacja 1,3 h na 12 procesach (ok. 15,6 h procesów).
- Czas składowej: faza 1 ok. 55–75 s na ramię, zadanie fazy 2 ok. 60–70 s (K), 80–96 s (POM, Z0, T), Z+ 122 s na zadanie (2300 pchnięć). Pamięć ok. 480 MB na proces. Mac na zasilaczu, bez ostrzeżeń cieplnych.

## 4. Najważniejsze wyniki liczbowe
Sukces na 50 stałych celach (5 mm, 5°), średnio po 24 jednostkach i 3 zadaniach niezależnych; w nawiasach przedziały 95% (bootstrap po jednostkach).

| ramię | start (t=0) | pole przyrostu | sukces po 300 | zapominanie świata A | przyrost L1 / L2 w serii |
|---|---|---|---|---|---|
| K0 (zadaniowo od początku) | 0,582 | 0,002 | 0,598 | −0,108 | 0,071 / 0,053 |
| K1 (dzieciństwo losowe) | 0,542 | 0,023 | 0,577 | −0,074 | 0,088 / 0,047 |
| K3 (dzieciństwo wg postępu uczenia) | 0,584 | 0,003 | 0,608 | −0,092 | 0,052 / 0,069 |
| POM (kontrola negatywna) | 0,026 | 0,066 | 0,130 | +0,114 | 0,043 / 0,060 |
| Z0 (od zera, 300 pchnięć) | 0,001 | 0,265 | 0,419 | +0,332 | 0,097 / 0,051 |
| Z+ (od zera, 2300 pchnięć) | – | – | **0,566** | – | – |

**Porównania sparowane (prerejestrowane; dodatni znak = pierwsze ramię lepsze):**

| różnica | szybkość (przyrost) | p_Holm | start | wynik końcowy | pole pod krzywą | zadanie 3 serii (L2) |
|---|---|---|---|---|---|---|
| K3 − K0 | +0,001 [−0,018; +0,022] | 0,92 | +0,002 [−0,015; +0,017] | +0,010 [−0,014; +0,038] | +0,003 [−0,012; +0,019] | +0,016 [−0,047; +0,075] |
| K1 − K0 | +0,021 [−0,006; +0,048] | 0,26 | −0,040 [−0,064; −0,018] | −0,021 [−0,053; +0,011] | −0,019 [−0,038; −0,000] | −0,007 [−0,054; +0,037] |
| K3 − K1 | −0,020 [−0,041; +0,004] | 0,95 | +0,042 [+0,020; +0,062] | +0,031 [+0,006; +0,059] | +0,022 [+0,012; +0,032] | +0,022 [−0,036; +0,082] |

**Post hoc (po obejrzeniu danych pośrednich; nie zmienia werdyktu):** przyrost z kontrolą startu (ANCOVA, bootstrap po jednostkach): K1 − K0 +0,002 [−0,019; +0,024], K3 − K0 +0,002 [−0,014; +0,018]. Wynik w obu blokach osobno jest zgodny: KW K3 − K0 +0,005, PR −0,002; K1 − K0 w starcie KW −0,037 [−0,073; −0,003], PR −0,043 [−0,073; −0,016].

**Według rodzaju zmiany** (start → po 300 pchnięciach; Z+ po 2300):

| zmiana | start K0 / K1 / K3 / Z0 | po 300 K0 / K1 / K3 / Z0 | Z+ po 2300 |
|---|---|---|---|
| inny klocek | 0,34 / 0,28 / 0,37 / 0,00 | 0,53 / 0,53 / 0,55 / 0,60 | **0,81** |
| stół 10° | 0,63 / 0,62 / 0,64 / 0,00 | 0,45 / 0,41 / 0,44 / 0,06 | **0,03** |
| tarcie ×2 | 0,67 / 0,64 / 0,67 / 0,00 | 0,68 / 0,66 / 0,70 / 0,45 | 0,67 |
| rozmiar ×1,3 | 0,69 / 0,62 / 0,66 / 0,00 | 0,73 / 0,71 / 0,73 / 0,57 | 0,76 |

**Przeszczep strategii** (reguła eksploracji, 300 pchnięć; start / przyrost / wynik): T0 (świeża, losowe pchnięcia) 0,001 / 0,266 / 0,364; T1 (świeża + K3 puste) 0,001 / 0,258 / 0,394; T2 (świeża + statystyki z dzieciństwa) 0,001 / 0,259 / 0,402; T3 (po dzieciństwie + puste) 0,584 / 0,004 / 0,588; T4 (po dzieciństwie + statystyki) 0,584 / 0,008 / 0,607. Kontrasty w przyroście: statystyki T2 − T1 +0,002 [−0,014; +0,017]; T4 − T3 +0,004 [−0,013; +0,021]; wzmacnianie (T4 − T3) − (T2 − T1) +0,003 [−0,023; +0,025]. „Wagi” T3 − T1 = −0,254 [−0,288; −0,220] w przyroście to wyłącznie artefakt startu; w wyniku końcowym sieć po dzieciństwie ma 0,59–0,61 wobec 0,39–0,40 świeżej.

**Seria zadań (nachylenie przyrostu od numeru zadania):** K0 +0,034 [−0,018; +0,083], K1 +0,016 [−0,034; +0,064], K3 +0,039 [−0,006; +0,083], POM −0,003, Z0 −0,117 [−0,154; −0,081] (u Z0 malejące, bo pierwsze zadanie daje najwięcej).
**Transfer między zmianami** (start na kolejnym zadaniu po adaptacji do poprzednich minus start niezależny): K0 −0,064 (zad. 2) i −0,136 [−0,231; −0,053] (zad. 3); K1 −0,061 i −0,072 [−0,147; −0,006]; K3 −0,077 [−0,161; −0,006] i −0,115 [−0,197; −0,041]. Doświadczenie z poprzednimi zmianami obniża start na kolejnej — interferencja.

## 5. Wykresy krzywych uczenia
`to_human/RAPORT_PORANNY_E15_2026-12-14.html` — krzywe sukcesu (oba klocki i osobno), wiedza początkowa i szybkość, wykres „start a przyrost” (pokazuje artefakt miary), seria zadań, przeszczep T0–T4, Z+, podział na rodzaje zmian, obrót w miejscu, E15-B i E15-C. Wszystkie z rzeczywistych danych (`logs/E15/main/`).

## 6. Co działa, a co nie
**Działa:** (a) celowe dzieciństwo (K0, K3) daje wiedzę o nowych światach: start 0,58, czyli więcej, niż uczeń od zera osiąga po całych 300 pchnięciach (0,42); (b) przy równym łącznym budżecie K0/K3 (0,60–0,61) lekko przewyższa ucznia od zera (0,57), głównie dzięki światu, którego od zera nie da się nauczyć (stół 0,44 wobec 0,03); (c) wiedza przenosi się na cel jakościowo inny (obrót w miejscu); (d) kontrole negatywne.
**Nie działa:** (a) szybsze uczenie po dzieciństwie (po kontroli startu różnice ≈ 0 ± 0,02); (b) LP ponad prostszą regułę K0; (c) przeszczep statystyk eksploracji; (d) „oszczędność” przy powrocie do wcześniejszego świata; (e) transfer między kolejnymi zmianami (zamiast niego interferencja); (f) po adaptacji do nowego świata model traci na świecie wyjściowym 7–11 punktów (zapominanie).

## 7. Co najbardziej mnie zaskoczyło
1. Że pre-rejestrowana miara szybkości premiuje niski start i bez kontroli startu mogłaby dać fałszywe „potwierdzenie” (w danych pośrednich K1 − K0 miało p_Holm 0,015).
2. Że K0 (losowe cele) dorównuje K3 (cele wg postępu): w tym świecie „ciekawość” nic nie daje ponad celowość.
3. Że stół pochylony o 10° jest dla ucznia od zera nie do nauczenia w 2300 pchnięciach (0,03), a nawet po dzieciństwie praktyka na nim obniża wynik z 0,63 do 0,44.
4. Że doświadczenie z poprzednimi zmianami **szkodzi** następnym (interferencja), zamiast pomagać.
5. Że masa ×3, środek masy +8 mm i napęd 0,95 prawie nie szkodzą modelowi z dzieciństwa (spadek ≤ 0,06) i zostały odrzucone z puli zmian.
6. Że zły współczynnik uczenia dla jednego klocka ukrywał się za „działającym” kodem — wykryło go dopiero dodatkowe sprawdzenie zgodności z E9 na drugim klocku.

## 8. Hipotezy obalone i nieobalone
- **Niepotwierdzone / obalone:** K3 − K0 > 0 (p_Holm 0,92); przeszczep reguły K3 do świeżej sieci przyspiesza (T1 − T0 −0,008; T2 − T1 +0,002); szybkość rośnie z numerem zadania (nachylenie K3 +0,039 [−0,006; +0,083] — niejednoznaczne); Z+ najlepsze na tarciu ×2 (Z+ 0,67 wobec K 0,66–0,70); „oszczędność” po powrocie do świata (E15-E: start ABA − pierwsze uczenie K0 −0,034, K1 −0,023, K3 −0,057 [−0,113; −0,005]; przyrost ABA − N0 +0,03, przedziały obejmują 0).
- **Potwierdzone:** POM nie lepsze od Z0 (POM 0,130, Z0 0,419 po 300); K3 ma wyższy start niż K1 (+0,042 [+0,020; +0,062]) i wyższy wynik końcowy (+0,031 [+0,006; +0,059]).
- **Eksploracyjne:** E15-D — K3 > D0 w starcie (+0,064 [+0,041; +0,089]) i końcu (0,608 wobec 0,588), D0 − K1 nie jest wyraźnie ujemne (−0,023 [−0,050; +0,006]); D (z zabezpieczeniami) dorównuje K3 w starcie (+0,009 [−0,008; +0,027]) — zgodne z E9 (niezgoda bez zabezpieczeń marnuje ruchy). E15-F — K0 0,811, K1 0,754, K3 0,755 ≫ Z0 0,043; K3 − K1 +0,001 [−0,032; +0,036]; K0 przewyższa K3 o 0,056 [+0,027; +0,087] — losowe cele przygotowują do nowego celu nieco lepiej niż cele wg postępu.

## 8b. Eksploracyjne E15-B i E15-C (24 jednostki każde; zarejestrowane przed pomiarem, bez korekty wielokrotnych porównań)
**E15-B — długość dzieciństwa przy równym łącznym budżecie 2300 pchnięć na zadanie** (c = część budżetu na dzieciństwo K3; c = 0% to uczeń od zera z pełnym budżetem na zadaniu):

| c | wiedza początkowa (t=0) | wynik końcowy przy równym budżecie | przyrost w 300 pchnięciach |
|---|---|---|---|
| 0% | 0,004 | 0,559 [0,519; 0,604] | 0,262 |
| 10% | 0,411 | 0,564 [0,521; 0,608] | 0,066 |
| 25% | 0,519 | 0,594 [0,559; 0,629] | 0,032 |
| 50% | 0,550 | **0,610** [0,575; 0,643] | 0,024 |
| 75% | 0,584 | 0,591 [0,552; 0,628] | 0,003 |

Różnice wyniku końcowego względem c = 0% (sparowane po jednostce): 10% +0,005 [−0,022; +0,033]; 25% +0,035 [+0,001; +0,071]; **50% +0,051 [+0,015; +0,089]**; 75% +0,032 [−0,011; +0,076]. Słaby odwrócony „U” z maksimum przy ok. połowie budżetu, ale przedziały się nakładają. **Zależy od świata** (wynik końcowy przy c = 0 / 10 / 25 / 50 / 75%): stół 0,05 / 0,16 / 0,25 / 0,33 / 0,37 (im dłuższe dzieciństwo, tym lepiej), inny klocek 0,77 / 0,75 / 0,71 / 0,67 / 0,60 (im dłuższe, tym gorzej), rozmiar 0,76 / 0,74 / 0,77 / 0,77 / 0,72, tarcie ×2 0,66 / 0,61 / 0,65 / 0,67 / 0,67. Uśredniona „optymalna długość” to więc kompromis między światami, a nie własność dzieciństwa. Przewidywania: maksimum wewnątrz zakresu — częściowo tak (c = 50%); c = 75% gorsze od c = 0 — nie; wiedza początkowa rośnie z c — tak.

**E15-C — różnorodność dzieciństwa** (start / przyrost po 300 pchnięciach): stabilny świat (K3) 0,584 / +0,003; różne światy 0,569 [0,550; 0,590] / +0,003; stopniowa trudność 0,581 [0,550; 0,612] / −0,001. **Brak różnicy** — ani wyższy start, ani szybsze uczenie. Według zmiany (start → po 300): inny klocek stabilny 0,37 → 0,55, różne 0,35 → 0,58, trudność 0,37 → 0,54; stół 0,64 → 0,44, 0,61 → 0,42, 0,66 → 0,43; tarcie ×2 0,67 → 0,70, 0,67 → 0,65, 0,66 → 0,65. Przewidywania: różne światy lepsze niż stabilny na innej fizyce — nie; stopniowa trudność lepsza na tarciu ×2 — nie.


## 8c. Replikacja E15-R (ziarna 12–17 × KW, PR; 12 jednostek; zarejestrowana przed pomiarem; pomocnicza, werdykt E15 się nie zmienia)
- **Wzorzec się powtórzył.** Replikacja osobno: K3 − K0 szybkość −0,013 [−0,030; +0,005], start +0,003; K1 − K0 szybkość +0,040 [+0,015; +0,064] (p_Holm 0,026) przy starcie −0,052; po kontroli startu K1 − K0 +0,018 [−0,007; +0,044]. Przewidywanie (0,8) „wzorzec się powtarza” — tak.
- **Wynik łączny, eksploracyjny** (36 jednostek, ziarna 0–17; dołożenie danych po obejrzeniu wyniku nie jest potwierdzeniem): K3 − K0 szybkość **−0,003 [−0,018; +0,012]** (mieści się w ±0,02: nie wykryto efektu większego niż 0,02), start +0,002 [−0,011; +0,014], wynik końcowy +0,003 [−0,017; +0,024]; K1 − K0 szybkość +0,027 [+0,006; +0,048] (p_Holm 0,024), ale start −0,044 [−0,062; −0,027], a po kontroli startu +0,007 [−0,009; +0,025]; K3 − K1 −0,031 w szybkości, +0,046 w starcie.
- **Nachylenie przyrostu w serii zadań** (łącznie): K0 +0,039 [−0,002; +0,080], K1 +0,024, **K3 +0,053 [+0,014; +0,090]**, ale z kontrolą startu K3 +0,002 [−0,030; +0,034], K0 +0,001, K1 −0,002 — rosnący przyrost wynika z malejącego startu (interferencja), nie z przyspieszenia uczenia.
- **Jedna niespójność do sprawdzenia:** przeszczep statystyk na sieci po dzieciństwie (T4 − T3) w ziarnach 0–11 +0,004 [−0,013; +0,021], w ziarnach 12–17 +0,037 [+0,019; +0,056], łącznie +0,015 [+0,001; +0,029]; dla świeżej sieci (T2 − T1) −0,001 [−0,013; +0,011]. Możliwy mały efekt zachowanych statystyk tylko tam, gdzie sieć ma już wiedzę — wymaga osobnego, zarejestrowanego sprawdzenia.

## 9. Błędy metodologiczne, które nadal mogą występować
1. **Miara szybkości wrażliwa na start** (przyrost ponad własny start): ramię z niższym startem ma większy przyrost. Dlatego dodałem analizę post hoc z kontrolą startu i wynik końcowy; prerejestrowany werdykt zachowałem. Efekt sufitu: w 86 z 216 niezależnych składowych K0/K1/K3 start jest już ≥ Z+ (głównie stół).
2. **Szum oceny:** 50 celów na ocenę, błąd standardowy ok. 0,07 na pojedynczej ocenie; tłumi go średnia po 24 jednostkach i 3 zadaniach, ale start t=0 jest szumny i wchodzi do przyrostu.
3. **Lista zmian wybrana na podstawie 3 jednostek pilota** (spadek sukcesu zerowego K1; jedna jednostka PR pilota liczona z błędnym lr; po poprawce ten sam rdzeń czterech zmian); cztery zmiany, cztery rodzaje; wniosek nie uogólnia się na zmiany o innym charakterze.
4. **Zmiana „inny klocek”** daje uczniowi nową symetrię klocka (widoczna geometria), więc nie jest w pełni „ukrytym parametrem”.
5. **Ta sama reguła ćwiczeń w fazie 2 dla wszystkich** (losowy cel, przewidywany koszt), więc badamy tylko to, co przynosi dzieciństwo, a nie strategię zdobywania wiedzy po zmianie.
6. **Błąd wykryty po pierwszym biegu:** zły lr dla PR. Powtórka policzona od zera, ale wyniki KW i PR powstały w dwóch przebiegach z tym samym kodem poza poprawką lr; zgodność K1/K3 z E9 sprawdzona dla KW ziarno 0 i PR ziarno 3.
7. Jedna architektura (5 małych sieci), jeden budżet (2000 + 300), jeden świat; wniosek negatywny dotyczy tej metody, nie samej idei dzieciństwa.
8. Porównania eksploracyjne bez korekty wielokrotnych porównań; dane pośrednie oglądałem w trakcie biegu (bez zmian planu); wynik łączny z replikacją jest eksploracyjny (opcjonalne dokładanie danych).

## 10. Czy dzieciństwo przyspiesza późniejsze uczenie?
**Nie w znaczeniu szybkości uczenia** (po kontroli startu różnice K − K0 ≈ 0 ± 0,02; werdykt NIEROZSTRZYGNIĘTE, bliżej „brak efektu” niż „efekt”). **Tak w znaczeniu wiedzy:** celowe dzieciństwo daje wysoki start i przy części światów (stół) znacznie wyższy wynik przy równym budżecie, ale w innych (inny klocek) szkodzi w porównaniu z uczeniem od zera.

## 11. Czy mamy dowody na uczenie się uczenia?
**Nie.** Trzy niezależne sprawdziany: (a) przeszczep statystyk eksploracji nie przyspiesza nauki (+0,002 [−0,014; +0,017]; +0,004 [−0,013; +0,021]); (b) nachylenie przyrostu w serii zadań nie jest wyraźnie dodatnie (K3 +0,039 [−0,006; +0,083], K0 +0,034, K1 +0,016), a w danych łącznych (36 jednostek) po kontroli startu wynosi ≈ 0 (K3 +0,002 [−0,030; +0,034]); (c) doświadczenie z poprzednimi zmianami nie podnosi startu na następnej, tylko go obniża (K0/K3 w zadaniu 3: −0,136 [−0,231; −0,053] i −0,115 [−0,197; −0,041]). Przenosi się wiedza (wagi), strategia nie.

## 12. Co system wykształcił samodzielnie
- Model w przód skutku pchnięcia (5 sieci) uczony wyłącznie ze skutków własnych pchnięć; przenosi się częściowo na nowe fizyki (start 0,54–0,58 wobec 0,76–0,79 na świecie wyjściowym) i na cel „obrót w miejscu”.
- W K3: statystyki, w których rejonach jego cele się udają — ale sposób ich użycia zaprojektowałem ja.
- Nic, co byłoby samodzielnie wymyślonym mechanizmem poznawania.

## 13. Co dostarczył programista
Regułę LP (rejony, miara postępu, 20% losowych), regułę „cel” (losowy cel, 512 kandydatów, szum), podział na 16 rejonów, architekturę 5 sieci 2×64, budżety (2000 + 300 pchnięć, 12 kroków na pchnięcie), kryterium sukcesu (5 mm, 5°), listę i harmonogram zmian, definicje pomiarów, rozkład zadań testowych.

## 14. Czy jesteśmy bliżej pierwotnego celu?
**Nie w sensie mechanizmu.** Dowiedzieliśmy się, że (1) ręczna reguła „ciekawości” nie przewyższa prostszej, (2) przeniesienie strategii nie działa tu, (3) dzieciństwo działa jako zasób wiedzy, a doświadczenie z jednej zmiany bywa szkodliwe dla następnej. Zysk: jasna odpowiedź negatywna, uściślona miara i wykryte pułapki.

## 15. Czy warto już wynajmować GPU?
**Nie.** Ważny bieg główny (29,9 godziny procesu) zmieścił się w 3–5 godzinach na Macu, a ograniczeniem jest to, co mierzymy, nie moc obliczeniowa. GPU miałoby sens dopiero przy uczonej eksploracji na setkach światów (E16-1/2), a i wtedy na początek wystarczy Mac.

## 16. Trzy najlepsze kierunki dalszego rozwoju
1. **E16-0/1: strojona reguła stała kontra uczona głowa „wartości doświadczenia”** w świecie pchania. Punkt odniesienia (K0) już mamy; pytanie, czy uczona wersja go pobije na nowych zmianach.
2. **Lepsza miara szybkości i świat, w którym szybkość jest mierzalna:** przyrost przy równych startach i zmiany, których uczeń od zera nie nauczy się (jak stół), z szerszą pulą rodzajów zmian oraz badaniem interferencji (dlaczego adaptacja do jednej zmiany szkodzi następnej).
3. **Mechanizm wykorzystania odpowiedzi w E15:** pamięć epizodyczna / hipotezy, bo E14 pokazał, że sieć nie korzysta z pojedynczych wyników; dopiero z nim uczona eksploracja ma sens.

## 17. Decyzje do podjęcia rano
1. Czy uznajemy pre-rejestrowaną miarę szybkości za wadliwą i rejestrujemy nową (przyrost przy równym starcie albo pole pod krzywą) dla następnych eksperymentów? (Rekomenduję: tak; werdykt E15 zostaje.)
2. Który kierunek z sekcji 16 wybieramy?
3. Czy kontynuować „dzieciństwo” w tym świecie, skoro efekty są małe i zależą od świata, czy przenieść pytanie do świata, w którym eksploracja nie jest tożsama z celowością?
4. AWS/GPU nadal zamrożone? (Rekomenduję: tak.)
5. Czy odmrażamy E11P albo inny zamrożony element? (Rekomenduję: nie, dopóki nie ma działającej uczonej eksploracji.)

Pliki: `logs/E15/main/`, `logs/E15/main_analiza.json`, `logs/E15/main_dodatkowe.json`, `logs/E15/main_transfer_lancuch.json`, `logs/E15/bc/`, `logs/E15/main_PR_zly_lr/` (nieważne), `plans/E15.json`, PREREG Iteracja 108, `to_human/E15_PROJEKT.md`, `to_human/E16_PROJEKT_TEORETYCZNY.md`.
