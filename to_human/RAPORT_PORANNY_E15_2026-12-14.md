# Raport poranny E15 — dzieciństwo w świecie pchania (noc 13→14 grudnia 2026)

## Podsumowanie dla Ciebie (15 zdań)
1. Przez noc wykonałem pilot i pełny bieg główny E15: 24 jednostki (12 ziaren × 2 klocki), 1512 składowych, 26,3 godziny pracy procesów w 3,2 godziny zegarowe, 0 USD, bez AWS.
2. **Werdykt wg prerejestracji: NIEROZSTRZYGNIĘTE.** Ani losowe (K1), ani sterowane postępem uczenia (K3) dzieciństwo nie jest istotnie szybsze od uczenia zadaniowego od początku (K0).
3. Jedyna „przewaga” na papierze (K1 − K0 w przyroście +0,026, p_Holm 0,086) to **artefakt miary**: K1 ma niższy start (0,542 wobec 0,599), więc ma więcej miejsca na przyrost. Po kontroli startu K1 − K0 = −0,001 [−0,017; +0,017], a wynik końcowy K1 jest niższy o 0,025.
4. **Dzieciństwo daje wiedzę, nie szybkość uczenia:** po zmianie świata K0 i K3 zaczynają od 0,60 i 0,59, a uczeń od zera od 0,00; przy równym łącznym budżecie wynik końcowy K0/K3 to 0,65 wobec 0,57 u ucznia od zera (Z+).
5. Ta przewaga zależy od świata: przy stole pochylonym o 10° uczeń od zera po 2300 pchnięciach ma 0,05, a po dzieciństwie 0,60; przy innym klocku jest odwrotnie (0,56 po dzieciństwie wobec 0,80 od zera).
6. **Reguła postępu uczenia (K3) nie wygrywa z prostszą regułą K0** (losowe cele): start −0,013 [−0,031; +0,004], wynik końcowy −0,005. Przewaga LP nad losowymi pchnięciami z E9 pochodzi więc z celowości, a nie z wyboru rejonów według postępu.
7. **Nie ma dowodu na uczenie się uczenia:** w serii zadań nachylenie przyrostu to +0,032 [−0,004; +0,065] u K3, a doświadczenie z wcześniejszymi zmianami nie podnosi startu na kolejnej (u K0/K3 nawet lekko go obniża: −0,056 w zadaniu 3).
8. Przeszczep strategii: zachowane statystyki eksploracji K3 nie przyspieszają nauki ani świeżej sieci (−0,009 [−0,026; +0,008]), ani sieci po dzieciństwie (+0,007 [−0,006; +0,021]). Przenosi się wiedza w wagach, nie strategia.
9. Wiedza przenosi się też na jakościowo inny cel (obrót w miejscu: 0,75–0,82 wobec 0,04 od zera), ale to transfer wiedzy, nie meta-uczenie.
10. Kontrole zadziałały: pomieszane skutki (POM) i uczeń od zera mają start ≈ 0; zgodność wag K1 i K3 z E9 wyszła dokładnie 0.
11. Po drodze znalazłem i naprawiłem trzy błędy techniczne (liczba kroków nauki, start łańcucha, lista zmian), a pilot powtórzyłem.
12. Nie jesteśmy bliżej celu „system sam rozwija mechanizmy poznawania”: jedyny mechanizm wyboru doświadczeń (LP) jest ręczny i nic nie daje ponad prostszą regułę.
13. Wynajmowanie GPU nie ma sensu: cały E15 liczy się na Macu w godzinach, a ograniczeniem jest projekt eksperymentu, nie moc.
14. Trzy najlepsze kierunki: (1) uczona zamiast ręcznej reguła wyboru doświadczeń z uczciwym punktem odniesienia w postaci strojonej reguły stałej (E16-0/1); (2) miara szybkości niezależna od startu i świat, w którym nie da się uczyć od zera; (3) wprowadzenie mechanizmu wykorzystania odpowiedzi (pamięć epizodyczna) do E15.
15. Poniżej pełna analiza techniczna; na końcu lista decyzji do podjęcia rano.

---

## 1. Co dokładnie zrobiłem przez noc
- Zweryfikowałem zgodność z E9 (K1 i K3, ziarno 0: różnica wag 0, po poprawieniu liczby kroków nauki na 12 na pchnięcie), napisałem `scripts/E15.py` (+ `E15_praca.py`, `E15_analiza.py`, `E15_dodatkowe.py`, `E15_bc.py`, `E15_wybor.py`, `E15_raport_html.py`) i `tests/test_e15.py` (8 testów).
- Uzupełniłem prerejestrację (PREREG, Iteracja 108, dopiski 1–6) przed pilotem, przed biegiem głównym i po nim.
- **Pilot** (KW 100, KW 101, PR 100; ziarna rozłączne z biegiem głównym): ok. 39 minut procesu na jednostkę; powtórzony po zmianie listy zmian (stary pilot zarchiwizowany w `logs/E15/pilot_stara_lista/`).
- **Bieg główny:** ziarna 0–11 × KW, PR, 9 procesów równolegle, kolejka zrównoważona, 22:55–02:09.
- **Eksploracyjne** (zarejestrowane przed pomiarem): E15-D ciekawość, E15-E powrót A→B→A, E15-F obrót w miejscu, E15-B długość dzieciństwa, E15-C różnorodność dzieciństwa.
- **E16**: projekt teoretyczny i krytyka (`to_human/E16_PROJEKT_TEORETYCZNY.md`), bez implementacji.

## 2. Ile eksperymentów zakończyłem
Bieg główny: 24 jednostki × 63 składowe (4 modele po fazie 1, 5 ramion × 5 zadań, 5 powrotów A→B→A, 5 pomiarów obrotu, 2 ramiona ciekawości × 3, 5 wariantów przeszczepu × 3, Z+ × 3, pomiary startu). E15-B i E15-C: patrz sekcja 8b. Stan końcowy: wszystkie 24 jednostki biegu głównego kompletne.

## 3. Ile trwały obliczenia
- Bieg główny: 26,3 godziny pracy procesów, 3,2 h zegarowych, 724 800 pchnięć, 8,7 mln kroków nauki.
- Czas składowej (średnia, 9 procesów równolegle): faza 1 ok. 55 s na ramię, zadanie fazy 2 ok. 55 s (K), 70–80 s (POM, Z0, T), Z+ 115 s na zadanie (2300 pchnięć).
- Pamięć: ok. 480 MB na proces, 4,3 GB łącznie. Mac na zasilaczu, bez ostrzeżeń cieplnych.

## 4. Najważniejsze wyniki liczbowe
Sukces na 50 stałych celach (5 mm, 5°), średnio po 24 jednostkach i 3 zadaniach; w nawiasach przedziały 95% (bootstrap po jednostkach).

| ramię | start (t=0) | pole przyrostu | sukces po 300 | zapominanie świata A |
|---|---|---|---|---|
| K0 (zadaniowo od początku) | 0,599 | 0,028 | 0,648 | −0,051 |
| K1 (dzieciństwo losowe) | 0,542 | 0,054 | 0,623 | −0,018 |
| K3 (dzieciństwo wg postępu uczenia) | 0,586 | 0,037 | 0,644 | −0,060 |
| POM (kontrola negatywna) | 0,026 | 0,065 | 0,137 | +0,118 |
| Z0 (od zera, 300 pchnięć) | 0,001 | 0,259 | 0,421 | +0,339 |
| Z+ (od zera, 2300 pchnięć) | – | – | 0,569 | – |

**Porównania sparowane (pre-rejestrowane):**

| różnica | szybkość (przyrost) | start | wynik końcowy | pole pod krzywą |
|---|---|---|---|---|
| K3 − K0 | +0,009 [−0,010; +0,029] (p_Holm 0,41) | −0,013 [−0,031; +0,004] | −0,005 [−0,026; +0,017] | −0,005 [−0,019; +0,009] |
| K1 − K0 | +0,026 [+0,002; +0,051] (p_Holm 0,086) | −0,057 [−0,080; −0,033] | −0,025 [−0,047; −0,001] | −0,031 [−0,045; −0,014] |
| K3 − K1 | −0,018 [−0,039; +0,004] | +0,044 [+0,021; +0,065] | +0,020 [+0,001; +0,039] | +0,026 [+0,013; +0,038] |

**Post hoc (po obejrzeniu danych pośrednich; nie zmienia werdyktu):** przyrost po kontroli startu — K1 − K0 −0,001 [−0,017; +0,017], K3 − K0 +0,002 [−0,012; +0,018].

**Wiedza początkowa i wynik według rodzaju zmiany (K0 / K1 / K3 / Z0; start → po 300; Z+ po 2300):**

| zmiana | start K0 / K1 / K3 / Z0 | po 300 K0 / K1 / K3 / Z0 | Z+ po 2300 |
|---|---|---|---|
| inny klocek | 0,35 / 0,28 / 0,34 / 0,00 | 0,58 / 0,52 / 0,56 / 0,60 | 0,80 |
| stół 10° | 0,65 / 0,62 / 0,67 / 0,00 | 0,58 / 0,59 / 0,60 / 0,07 | **0,05** |
| tarcie ×2 | 0,70 / 0,64 / 0,66 / 0,00 | 0,68 / 0,66 / 0,68 / 0,44 | 0,66 |
| rozmiar ×1,3 | 0,69 / 0,62 / 0,67 / 0,00 | 0,75 / 0,72 / 0,73 / 0,57 | 0,76 |

## 5. Wykresy krzywych uczenia
`to_human/RAPORT_PORANNY_E15_2026-12-14.html` — krzywe sukcesu (oba klocki i osobno), wiedza początkowa, szybkość, seria zadań, przeszczep T0–T4, Z+, podział na rodzaje zmian, obrót w miejscu, E15-B i E15-C. Wszystkie wykresy z rzeczywistych danych (`logs/E15/main/`).

## 6. Co działa, a co nie
**Działa:** (a) dzieciństwo celowe (K0, K3) daje wiedzę o nowych światach: start 0,59–0,60, czyli więcej, niż uczeń od zera osiąga po całych 300 pchnięciach (0,42); (b) przy równym łącznym budżecie wynik końcowy K0/K3 przewyższa średnio ucznia od zera (0,64–0,65 wobec 0,57), zwłaszcza tam, gdzie od zera się nie da (stół); (c) wiedza przenosi się na cel jakościowo inny (obrót w miejscu); (d) kontrole negatywne.
**Nie działa:** (a) szybsze uczenie po dzieciństwie (po kontroli startu różnice ≈ 0, przedziały ±0,02); (b) LP nad prostszą regułą K0; (c) przeszczep statystyk eksploracji; (d) „oszczędność” przy powrocie do wcześniejszego świata (E15-E); (e) transfer między kolejnymi zmianami (wręcz lekka interferencja).

## 7. Co najbardziej mnie zaskoczyło
1. Że pozornie istotna przewaga K1 w szybkości jest wyłącznie efektem niższego startu: pre-rejestrowana miara jest wrażliwa na start (opisane w sekcji 9).
2. Że K0 (losowe cele) dorównuje K3 (cele wg postępu): „ciekawość” w tym świecie nie daje nic ponad celowość.
3. Że stół pochylony o 10° jest dla ucznia od zera nie do nauczenia w 2300 pchnięciach (0,05), a po dzieciństwie daje 0,60.
4. Że masa ×3, środek masy +8 mm i napęd 0,95 prawie nie szkodzą modelowi z dzieciństwa (spadek ≤ 0,06) i zostały odrzucone z puli zmian.
5. Że uczenie na kolejnej zmianie po adaptacji do poprzednich lekko obniża start (−0,056 w zadaniu 3), czyli interferencja zamiast transferu.

## 8. Obalone i nieobalone hipotezy
- **Obalone/niepotwierdzone:** K3 − K0 > 0 (p_Holm 0,41); przeszczep reguły K3 do świeżej sieci przyspiesza (T1 − T0 +0,003, T2 − T1 −0,009); szybkość rośnie z numerem zadania (nachylenie K3 +0,032 [−0,004; +0,065] — niejednoznaczne); Z+ najlepsze na tarciu ×2 (Z+ 0,66 wobec 0,66–0,68).
- **Potwierdzone:** POM nie lepsze od Z0 (POM 0,137 wobec Z0 0,421); K3 ma wyższy start niż K1 (+0,044 [+0,021; +0,065]).
- **Eksploracyjne (zarejestrowane przed pomiarem):** E15-D — D0 (niepewność bez zabezpieczeń) ma niższy start niż K3 (−0,066 [−0,087; −0,045]), D bliżej K3; kolejność K3 > K1 > D0 w wyniku końcowym jak przewidywałem, ale D0 − K1 nie jest wyraźnie ujemne (−0,023 [−0,050; +0,006]). E15-E — start po powrocie do świata A nie jest wyższy niż za pierwszym razem (K arms +0,01 [CI obejmuje 0]); brak „oszczędności”. E15-F — K0, K1, K3 ≫ Z0 (0,75–0,82 wobec 0,04); K3 − K1 +0,026 [−0,005; +0,058]; K0 przewyższa K3 o 0,043 [+0,015; +0,073].
<!--BC-->

## 9. Błędy metodologiczne, które nadal mogą występować
1. **Miara szybkości wrażliwa na start** (przyrost ponad własny start): wiersze z niższym startem mają większy przyrost. Dlatego dodałem analizę post hoc z kontrolą startu i wynik końcowy; prerejestrowany werdykt zachowałem bez zmian. Efekt sufitu: w 92 z 216 niezależnych składowych K0/K1/K3 start jest już ≥ Z+ (głównie stół).
2. **Szum oceny:** 50 celów na ocenę, błąd standardowy sukcesu ok. 0,07 na pojedynczej ocenie; tłumi go średnia po 24 jednostkach i 3 zadaniach, ale start t=0 jest szumny i wchodzi do przyrostu.
3. **Lista zmian wybrana na podstawie 3 jednostek pilota** (spadek sukcesu zerowego K1); cztery zmiany, cztery rodzaje; wynik nie uogólnia się na zmiany o innym charakterze.
4. **Zmiana „inny klocek”** daje uczniowi nową symetrię klocka (widoczna geometria), więc nie jest w pełni „ukrytym parametrem”.
5. **Ten sam reguła ćwiczeń w fazie 2 dla wszystkich** (losowy cel, przewidywany koszt), więc nie badamy strategii zdobywania wiedzy po zmianie, tylko to, co przynosi dzieciństwo.
6. **Zgodność z E9** sprawdzona tylko dla ziarna 0 KW (K1, K3); K1 i POM dla ziaren 0–11 czytane z zapisanych wag E9.
7. Jedna architektura (5 małych sieci), jeden budżet (2000 + 300), jeden świat; wniosek negatywny dotyczy tej metody, nie samej idei dzieciństwa.
8. Porównania eksploracyjne bez korekty wielokrotnych porównań.

## 10. Czy dzieciństwo przyspiesza późniejsze uczenie?
**Nie w znaczeniu szybkości uczenia** (po kontroli startu różnice K − K0 ≈ 0 w przedziale ±0,02; werdykt NIEROZSTRZYGNIĘTE, bliżej „brak efektu” niż „efekt”). **Tak w znaczeniu wiedzy:** celowe dzieciństwo daje wyższy start i przy części światów wyższy wynik przy równym budżecie, ale w innych (inny klocek) szkodzi w porównaniu z uczeniem od zera.

## 11. Czy mamy dowody na uczenie się uczenia?
**Nie.** Trzy niezależne sprawdziany: (a) przeszczep statystyk eksploracji nie przyspiesza nauki (−0,009 [−0,026; +0,008] i +0,007 [−0,006; +0,021]); (b) nachylenie przyrostu w serii zadań nie jest wyraźnie dodatnie (K3 +0,032 [−0,004; +0,065], K0 +0,023, K1 +0,004); (c) doświadczenie z poprzednimi zmianami nie podnosi startu na następnej (K0/K3 w zadaniu 3: −0,056 [−0,100; −0,013] i −0,057 [−0,104; −0,008]). Wiedza (wagi) się przenosi, strategia nie.

## 12. Co system wykształcił samodzielnie
- Model w przód skutku pchnięcia (5 sieci) uczony tylko ze skutków własnych pchnięć; przenosi się częściowo na nowe fizyki (start 0,54–0,60 wobec 0,81 na świecie wyjściowym) i na cel „obrót w miejscu”.
- W K3: statystyki, w których rejonach jego cele się udają — ale sposób ich użycia zaprojektowałem ja.
- Brak czegokolwiek, co byłoby samodzielnie wymyślonym mechanizmem poznawania.

## 13. Co dostarczył programista
Reguła LP (rejony, miara postępu, 20% losowych), reguła „cel” (losowy cel, 512 kandydatów, szum), podział na 16 rejonów, architektura 5 sieci 2×64, budżety (2000 + 300 pchnięć, 12 kroków na pchnięcie), kryterium sukcesu (5 mm, 5°), lista i harmonogram zmian, definicje pomiarów, rozkład zadań testowych.

## 14. Czy jesteśmy bliżej pierwotnego celu?
**Nie w sensie mechanizmu.** Dowiedzieliśmy się, że (1) ręczna reguła „ciekawości” nie przewyższa prostszej, (2) przeniesienie strategii nie działa tu, (3) dzieciństwo działa jako zasób wiedzy. Jedyny krok naprzód to jasna odpowiedź negatywna i uściślona miara.

## 15. Czy warto już wynajmować GPU?
**Nie.** Cały bieg główny (26 godzin procesu) zmieścił się w 3,2 godziny na Macu, a ograniczeniem jest to, co mierzymy, nie moc obliczeniowa. GPU miałoby sens dopiero przy uczonej eksploracji na setkach światów (E16-1/2), a i wtedy na początek wystarczy Mac.

## 16. Trzy najlepsze kierunki dalszego rozwoju
1. **E16-0/1: strojona reguła stała kontra uczona głowa „wartości doświadczenia”** w świecie pchania. Uczciwy punkt odniesienia (K0) już mamy; pytanie, czy uczona wersja go pobije na nowych zmianach.
2. **Lepsza miara szybkości i świat, w którym szybkość jest mierzalna:** przyrost przy równych startach (np. warianty z celowo osłabionym startem) i zmiany, których uczeń od zera nie nauczy się (jak stół), z rozszerzoną pulą rodzajów zmian.
3. **Mechanizm wykorzystania odpowiedzi w E15:** pamięć epizodyczna/hipotezy, bo E14 pokazał, że sieć nie korzysta z pojedynczych wyników; dopiero z nim uczona eksploracja ma sens.

## 17. Decyzje do podjęcia rano
1. Czy uznajemy pre-rejestrowaną miarę szybkości za wadliwą i rejestrujemy nową (przyrost przy równym starcie albo pole pod krzywą) dla następnych eksperymentów? (Rekomenduję: tak; werdykt E15 zostaje bez zmian.)
2. Który kierunek z sekcji 16 wybieramy?
3. Czy kontynuować „dzieciństwo” w tym świecie, skoro spodziewam się niewielkich efektów, czy przenieść pytanie do świata, w którym eksploracja nie jest tożsama z celowością?
4. AWS/GPU nadal zamrożone? (Rekomenduję: tak.)
5. Czy odmrażamy E11P albo któryś z zamrożonych elementów? (Rekomenduję: nie, dopóki nie ma działającej uczonej eksploracji.)

Pliki: `logs/E15/main*/`, `logs/E15/main_analiza.json`, `logs/E15/main_dodatkowe.json`, `logs/E15/main_transfer_lancuch.json`, `plans/E15.json`, PREREG Iteracja 108, `to_human/E15_PROJEKT.md`, `to_human/E16_PROJEKT_TEORETYCZNY.md`.
