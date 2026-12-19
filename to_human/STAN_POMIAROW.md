# Stan pomiarów — gałąź `pomiary-lokalne` (2026-12-10 01:30 UTC)

Wszystko w symulacji; żadnych komend do ramienia ani portów. p = dokładny test ze zmianą znaku po ziarnach (12 ziaren → minimum 1/4096), chyba że napisano inaczej. Szczegóły i pełne liczby: `findings.md` (sekcje 1z–1zg), raporty `to_human/RAPORT_E*.md`.


## E27 — samodzielne odkrywanie ciała (Iteracja 132, 2026-12-19 18:09)
- **Wynik:** z podaną klasą „łańcuch” robot sam znajduje kolejność przegubów i przewiduje nowe ruchy z błędem ok. 5 mm (MLP 72 mm); sięga do 7,75 z 8 celów. Eksperymenty pod zamiar nie są lepsze od działania z douczaniem (R4 ODRZUCONE). Detektor zmian ciała: fałszywe alarmy 11/12. Wszystko przy idealnym pomiarze czubka.
- **Raport:** `experiments/E27/E27_FINAL_REPORT.md`, strona `experiments/E27/E27_RESULTS.html`.
## Noc FLOWER i E26.1C (Iteracje 130–131, 2026-12-18 02:25)
- **FLOWER:** kompetencję od zera sukcesów zdobywa tylko uczeń planujący próby modelem pod zamiar (13 z 24 światów), ciekawość nie. **Robot:** 5 z 16 żyć z uniesieniami przy jednym przedmiocie. **E26.1C:** z własnymi uniesieniami model zauważa 36% uniesień (NIEROZSTRZYGNIĘTE).
- **Raport:** `experiments/FLOWER/NIGHT_FINAL_REPORT.md`.

## E26.1B — modele składające dotyki (Iteracja 129, 2026-12-17 22:17)
- **Werdykt: ODRZUCONE.** 0 z 294 uniesień zauważonych; najpewniej brak doświadczenia. Etap 2 nieuruchomiony.
- **Raport:** `to_human/RAPORT_E26_1B.md` i `.html`.

## E0 — czy wynik własnej próby zmienia decyzję (Iteracja 128, 2026-12-17 15:49)
- **Werdykt: GO** w wąskim znaczeniu. Prosty próg działa tak samo dobrze. E1 zaprojektowany, nieuruchomiony.
- **Raport:** `experiments/E0/E0_FINAL_REPORT.md`.

## E26, etap 1 — jeden model ogólnych ruchów (Iteracja 127, 2026-12-17 15:10)
- **Stan:** skończony na jednym robocie, bez werdyktu. Warunek dalszego kroku spełniony; uniesień model nie przewiduje.
- **Raport:** `to_human/RAPORT_E26_1.md`.

## E25 — umiejętność czy tylko pchanie (Iteracja 126, 2026-12-17 11:28)
- **Stan:** audyt i pilot skończone, bez werdyktu. Pełne biegi wstrzymane na polecenie użytkownika.
- **Raport:** `to_human/RAPORT_E25.md` i `.html`, projekt `to_human/E25_PROJEKT.md`.

## E23 — robot widzi kamerą (Iteracja 124, 2026-12-17 02:48)
- **Stan:** testy skończone (24/24), krzywa uczenia niepełna (8 z 12 ziaren, zatrzymana o 07:20, można wznowić). **Werdykty:** W1 POTWIERDZONE, W2 ODRZUCONE, W3 i W4 NIEROZSTRZYGNIĘTE.
- **Raport:** `to_human/RAPORT_E23.md`, zbiorczy `to_human/RAPORT_ZBIORCZY_E21_E24.html`.

## E22-0 — czy robot zna własne błędy (Iteracja 123, 2026-12-17 02:48)
- **Stan:** diagnostyka skończona (24/24), bez werdyktu. Pełny E22 (Iteracja 125) zaprojektowany, **nieuruchomiony**.
- **Raport:** `to_human/RAPORT_E22_0.md`, projekt `to_human/E22_PROJEKT.md`.

## E21 — CREATE (Iteracja 122, 2026-12-16)
- **Stan:** skończony (24/24). **Werdykt: POTWIERDZONE** w wąskim znaczeniu; równoważny stałej liczbie zmiennych, próg zadań niespełniony.
- **Raport:** `to_human/RAPORT_E21.md` / `.html`.

## E19-R — czy odkryty kontekst pomaga w nowych czynnościach (Iteracja 121, 2026-12-16 04:00)
- **Stan:** skończony (24/24). **Werdykt: POTWIERDZONE:** +0,067 [+0,019; +0,115] przy 4000 pchnięć, +0,050 [+0,023; +0,082] przy 1000.
- **Raport:** `to_human/RAPORT_E19.md` / `.html`.

## E20 — nowe czynności w nieznanych warunkach (Iteracja 120)
- **Stan:** skończony (24/24, 2026-12-16 09:07). **Werdykt: POTWIERDZONE na granicy progu:** +0,051 [+0,021; +0,084] przy 1000; drugorzędnie +0,086 [+0,055; +0,116] przy 4000. Zysk głównie w światach podobnych do znanego; prosta statystyka nie gorsza.
- **Raport:** `to_human/RAPORT_E20.md` / `.html`.

## E19 — nowe czynności bez dodatkowej nauki (Iteracja 119, 2026-12-16 03:21)
- **Stan:** skończony (24/24). **Werdykt: POTWIERDZONE:** 0,59 pierwszych prób, 0,87 w trzech; wzór 0,36, prawdziwa dynamika 0,92.
- **Raport:** `to_human/RAPORT_E19.md` / `.html`.

## E18-0 — dźwięk i obciążenie napędów (Iteracja 118, 2026-12-16 03:11)
- **Stan:** skończony (24/24). **Werdykt: 4 testy ODRZUCONE:** syntetyczny dźwięk zwiększa błąd o 4–6%; obciążenie −2,1%.
- **Raport:** `to_human/RAPORT_E18_0.md` / `.html`.

## E17-1R — korekta wniosków E9–E17 (Iteracja 116, 2026-12-15 22:25)
- **Stan:** skończony. „Szkoda uczenia na stole” to błąd symulatora. **Opis:** `to_human/KOREKTA_E9_E17.md`.

## E17-4 — kontekst odkryty bez etykiet (Iteracja 115, 2026-12-16 01:15)
- **Stan:** skończony (24 + 12). **EST i ENC ODRZUCONE, ODKRYTY POTWIERDZONE** (0,72 przewagi po 5 pchnięciach); sukces ustawiania klocka bez zmian.
- **Raport:** `to_human/RAPORT_E17_4.md` / `.html`.

## E17-3 — wspólny model, stary świat i stół 14° (Iteracja 114, 2026-12-15 08:10)
- **Stan:** skończony (24/24 z kontrolą ORACLE, 08:46); wersja pierwotna niepoliczona poza pilotem. **Decyzja B: dopiero identyfikator świata pomaga.**
- **Wynik:** wspólny model ma sukces specjalistów, ale za duży błąd predykcji (+36% i +29%); sekwencyjny zapomina stary świat (−0,123). ORACLE usuwa stratę błędu (−2% i −1%), większa sieć bez informacji nie (+35% i +28%).
- **Uwaga:** zjazdy klocka na metry w danych stołu E16–E17; wniosek „uczenie szkodzi na stole” niepewny.
- **Raport:** `to_human/RAPORT_E17_3.md` / `.html`.

## E17-2 — bramka akceptacji aktualizacji (Iteracja 113, 2026-12-15 02:15 UTC)
- **Stan:** skończony (kompletny, werdykt końcowy). **Werdykt: NIEROZSTRZYGNIĘTE; wartość dodana bramki względem ×¼: NIE.** Stół G −0,064 / −0,093 wobec ×¼ −0,038 / −0,068; losowe przerzedzenie = bramka; stary świat nie chroniony (stół 14° −0,174).
- **Raport:** `to_human/RAPORT_E17_2.md` / `.html`.

## E17-1 — potwierdzenie „tempo adaptacji ×¼” (Iteracja 112, 2026-12-14 21:05 UTC)
- **Stan:** skończony. **Werdykt: NIEROZSTRZYGNIĘTE.** Szkoda stołu zmniejszona ~4× (kandydat −0,049 / −0,045 wobec −0,223 / −0,145 standardu), ale nie usunięta (margines −0,05); korzyści zachowane; stary świat nadal cierpi przy stole 14° (−0,171); łańcuchy A = stół: deficyt startu −0,164 → −0,048.
- **Raport:** `to_human/RAPORT_E17_1.md` / `.html`; odpowiedź o interakcjach: korzyść narasta przez 100–300 pchnięć (t½ ≈ 100), szkoda stołu już po 5–10.

## E17-0 — dlaczego dalsze uczenie szkodzi na stole, a pomaga przy innym klocku (Iteracja 111, 2026-12-14 18:15 UTC)
- **Stan:** skończony (diagnostyka, bez werdyktu). Kandydat „tempo adaptacji ×¼” do niezależnego potwierdzenia (E17-1, czeka na decyzję).
- **Liczby** (`logs/E17/analiza_*.json`): stół uczenie − zamrożone −0,194; z tempem ×¼: +0,012 [−0,035; +0,060], korzyści +0,172 wobec +0,158; 5 z 6 zmian wykrywalnych w ≤ 20 pchnięciach.
- **Raport:** `to_human/RAPORT_E17_0.md` / `.html`.

## E16-1b — diagnostyka odszumionej etykiety wartości doświadczenia (Iteracja 110, 2026-12-14 12:10 UTC)
- **Stan:** skończony. **Decyzja: ZAMYKAM** (kryteria K2 i K3 niespełnione; bez dalszego strojenia).
- **Liczby** (`logs/E16b/analiza.json`): powtarzalność etykiety 0,857; Spearman przewidywania z etykietą 0,108 [0,016; 0,196]; z wartością dla zadania 0,111 [0,008; 0,219] (KW 0,22, PR 0,00); odniesienie log V 0,173.
- **Raport:** `to_human/RAPORT_E16b.md` / `.html`; projekt kolejnego kierunku bez implementacji: `to_human/E17_PROJEKT_TEORETYCZNY.md`.

## E16-0 / E16-1 — czy sieć sama wybiera doświadczenia (Iteracja 109, 2026-12-14 11:30 UTC)
- **Stan:** skończony. **Werdykt: ODRZUCONE.** E16-1 − E16-0 −0,009 [−0,021; +0,003], E16-1 − K0 −0,009 [−0,024; +0,008] (margines ±0,03); E16-0 nie bije K0 (+0,000).
- **Liczby** (`logs/E16/main_analiza.json`): sukces po 300 pchnięciach K0 0,599, E16-0 0,599, E16-1 0,590, E16-1s 0,505; nauka minus zamrożone wagi: klocek +0,218, stół 10° −0,194; seria A→B: start niższy o 0,07–0,10.
- **Zmiany po prerejestracji:** dopisek 1 (wariant etykiety, ramię E16-1s) i dopisek 2 (zakresy światów treningowych) — oba przed treningiem głównym, z danych treningowych. Raport: `to_human/RAPORT_E16.md` / `.html`.

## E2 — szybka pętla przy napędzie czy w komputerze (Iteracja 91)
- **Stan:** skończony.
- **Werdykt: POTWIERDZONE.** Para przy napędzie traci na opóźnieniu 0,0071 kosztu na krok wobec 0,0338 jednego modelu i 0,0429 tej samej pary w komputerze (12/12 ziaren, p = 1/4096).
- **Liczby** (`logs/E2/analysis_main.json`), nachylenie J / krok opóźnienia: PARA_przed 0,0071; PD_przed 0,0076; KLASYKA_przed 0,0078; JEDEN 0,0338; KLASYKA_za 0,0345; NN 0,0359; PD_za 0,0361; PARA_za 0,0429. Próby po zmianie opóźnienia 5 → 8: PARA_przed 24/24 od razu, JEDEN 7 od razu + 17 po 1 próbie. SO-ARM100 (tylko klasyka, `logs/E2/so100_main.json`): PD przy napędzie 0,0037 wobec 0,0228.
- **Analiza dodatkowa, niezarejestrowana** (`logs/E2/extra_klasyka_cel.json`): klasyka z celem z chwili przyłożenia, cel ruchomy: 0,0836 wobec pary 0,0807 — praktycznie remis.
- **Zmiany po prerejestracji:** test zmieniony na dokładny `sign_flip_p` (prośba użytkownika; p Monte Carlo było poniżej osiągalnego minimum). Wniosek zawężony po przeglądzie: wynik dotyczy miejsca pętli, nie dwóch uczących się modeli.

## E1 — model ciała z gaworzenia a powrót po usterce (Iteracja 92)
- **Stan:** skończony.
- **Werdykt: POTWIERDZONE** (wobec nauki od zera). L2 potrzebuje o 13,8 próby mniej niż L0 (12/12 ziaren, p = 1/4096).
- **Liczby** (`logs/E1/analysis_main.json`), osiągnęło kryterium z 12 (U1 / U2 / U6): L2 12 / 5 / 12; L3 6 / 4 / 12; L2init 3 / 1 / 1; L4 0 / 2 / 0; L0 0 / 1 / 0; L2pom 0 / 0 / 0. Start (koszt przed pierwszą próbą): L2 0,141, L0 1,686.
- **Zmiany po prerejestracji:** reguły bez zmian. Dodany test po ziarnach (usterki dzielą ziarna). Wniosek zawężony: to lepszy START, nie szybsza nauka. Przewaga nad klasyką okazała się wadą klasyki (zob. 96a).

## Dokładka 96a — E1 wobec klasyki z poprawną budową
- **Stan:** skończony.
- **Werdykt: ODRZUCONE.** Klasyka z celem z chwili przyłożenia i budową usterek (L4p) osiąga kryterium od razu w 36/36 przypadków, model ciała (L2) w 29/36; L4p lepsza we wszystkich 12 ziarnach.
- **Liczby** (`logs/E1/analysis_dok96_main.json`), koszt końcowy U1 / U2 / U6: L4p 0,106 / 0,616 / 0,081; L2 0,124 / 0,647 / 0,096; L4v (sam przesunięty cel) 30/36.
- **Zmiany po prerejestracji:** brak. Przed rejestracją: po pierwszym pilocie dodałem do L4p przesunięcie celu (stary pilot w `logs/E1/pilot_L4p_bez_przesuniecia/`) i dołożyłem L4v, żeby rozdzielić dwie przyczyny.

## E3 — zapis położenia × zmiana geometrii i napędu (Iteracja 93)
- **Stan:** skończony.
- **Werdykt: NIEROZSTRZYGNIĘTE.** Warunek o zapisie dwupiętrowym nie przeszedł: R_dwu < R_rel na słabszym silniku o 1,6 próby, p = 0,062.
- **Liczby** (`logs/E3/analysis_main.json`), mediana prób (osiągnęło / 12):
  - nowy rejon G1: KLASYKA 0 (12), R_pop 7 (8), R_dwu 7,5 (7), XY / wektor bez kryterium;
  - przesunięta baza G2: wektor 0, R_dwu 0, XY 3;
  - słabszy silnik D1: R_dwu 4 (11), KLASYKA 0/12;
  - R_pop < XY na G1: 3,5 próby, p = 0,0039.
- **Zmiany po prerejestracji:** brak w regułach. Dopisany uczeń R_rff na końcu listy (zarejestrowani bez zmian). Dodatkowo testy po ziarnach — te same wnioski.

## Dokładka 96b — E3: komórki miejsca a płynny kod bez lokalności (R_rff)
- **Stan:** skończony.
- **Werdykt: NIEROZSTRZYGNIĘTE.** Pole pod krzywą na G1: R_pop / R_rff = 0,892, p = 0,099. Zerowy strzał (miara drugorzędna): 0,026 wobec 0,042, p = 0,011.
- **Liczby** (`logs/E3/analysis_dok96_main.json`): R_rff startuje w nowym rejonie jak XY (0,0420 / 0,0421); R_rff jest dużo lepszy od kodu pomieszanego (p = 1/4096).
- **Zmiany po prerejestracji:** brak.

## E4 — kanał ciała i termometr wewnętrzny (Iteracja 95)
- **Stan:** skończony.
- **Werdykt: ODRZUCONE.** R² sondy nie przewiduje kosztu po usterce (ρ = −0,058). H_wzm jest lepszy od BEZ_wzm na U1 tylko o 2,1% (p = 0,013; próg odrzucenia < 5%).
- **Liczby** (`logs/E4/analysis_main.json`), koszt zaraz po usterce:
  - dłuższe opóźnienie U4: H_opozn 0,120 wobec H_stale 0,178 (−33%, p = 1/4096);
  - słabszy silnik U1: H_wzm 0,1378 wobec H_stale 0,1424 (p = 1/4096);
  - historia pomieszana w czasie (POM_wzm) jest tak samo dobra jak H_wzm (p = 0,10);
  - R² wzmocnienia: stałe ciało 0,158, dawka wzmocnień 0,088.
- **Zmiany po prerejestracji:** brak w regułach. Zatrzymałem 3 zdublowane biegi; ich wyniki były już zapisane przez drugiego wykonawcę.

## E5 — rzadki planista przy napędzie (Iteracja 94)
- **Stan:** skończony; werdykt był zawieszony (decyzja użytkownika), **odwieszony** po dokładce 96c (POTWIERDZONE).
- **Werdykt według progów: POTWIERDZONE.** Planista co 10 kroków: +1,1% kosztu; para / jeden model przy tej samej liczbie wywołań sieci: koszt 0,662, nachylenie 0,166 (p = 1/4096).
- **Liczby** (`logs/E5/analysis_main.json`), J w zakresie: PARA_przed_M10 0,0957; PARA_przed (M = 1) 0,0946; JEDEN_M10 0,1445; PARA_za_M10 0,1116.
- **Zmiany po prerejestracji:** zawieszenie werdyktu. Znalazłem, że prawo przy napędzie dostawało cel z zadania w każdym kroku, a jeden model nie.

## Dokładka 96c — E5: planista co 25 / 100 kroków i cel tylko z chwili planowania
- **Stan:** skończony (2026-12-06 16:50 UTC).
- **Werdykt: POTWIERDZONE.** Przy celu znanym tylko z chwili planowania planista co 100 ms kosztuje +1,4% wobec planisty co krok; para / jeden model 0,664 (nachylenie 0,167), p = 1/4096. Werdykt E5 odwieszony.
- **Liczby** (`logs/E5/analysis_dok96_main.json`), J w zakresie / M = 1:
  - cel tylko z chwili planowania: M10 1,014; M25 1,185; M100 3,10;
  - cel z zadania co krok: 1,011 / 1,100 / 1,265;
  - jeden model: 1,36 / 2,22 / 9,4;
  - para / jeden model: 0,664 / 0,477 / 0,295.
- **Zmiany po prerejestracji:** brak.

## E5b — trzy sposoby łączenia planisty i wykonawcy (Iteracja 97)
- **Stan:** skończony (bieg 2026-12-06 19:00 – 2026-12-07 04:40 UTC).
- **Werdykt: ODRZUCONE.** RAZEM_pelne nie bije o próg (≤ 0,90, p < 0,01) ani OSOBNO, ani RAZEM_odciete w żadnej z 4 komórek.
- **Liczby** (`logs/E5b/analysis_main.json`), J ruchomy:
  - M10: OSOBNO najlepsze (C1 0,0929, C2 0,1097);
  - M100: RAZEM_odciete najlepsze (C1 0,401, C2 0,269);
  - pary / klasyka przy M100: 0,67–0,88 (p = 1/4096);
  - kara za zamianę partnera: RAZEM_pelne 2,8–12,3, OSOBNO 1,00–1,05, RAZEM_odciete ≈ 1,00.
- **Zmiany po prerejestracji:** brak.

## E5c — liczba punktów planu rzadkiego planisty (Iteracja 98)
- **Stan:** skończony (bieg 2026-12-07 13:06 – 2026-12-08 01:17 UTC).
- **Werdykt: POTWIERDZONE.** Na obu ciałach UCZ_8 ≤ 0,80 × UCZ_1 i ≤ 0,80 × JEDEN_8 (p = 1/4096).
- **Liczby** (`logs/E5c/analysis_main.json`), J ruchomy:
  - UCZ K1 → K8: C1 0,256 → 0,137, C2 0,276 → 0,152;
  - UCZ_8 / JEDEN_8: C1 0,18, C2 0,48;
  - UCZ / KLAS (sinusoida): K1 0,58 / 0,94 (UCZ lepszy), K4–K8 1,46–2,44 (KLAS lepsza);
  - kontrola negatywna (cel nieruchomy): rozrzut 2,1% / 2,5%.
- **Zmiany po prerejestracji:** brak (zmiany po pilocie zapisane w prerejestracji).

## E6 — kamera na nadgarstku: planista co 1 s + szybka droga co klatkę (Iteracja 99)
- **Stan:** skończony (bieg 2026-12-08 06:22 – 2026-12-09 02:20 UTC, 19 h 57 min; szacunek był 15–16 h).
- **Werdykt: POTWIERDZONE.** Na obu ciałach DWIE ≤ 0,80 × PLAN i ≤ 0,80 × JEDEN (p = 1/4096, 12/12 ziaren).
- **Liczby** (`logs/E6/analysis_main_bez_obrot.json`), J ruchomy bez składnika z obróconą kamerą:
  - DWIE 0,056 (C1) / 0,034 (C2); PLAN 0,301 / 0,222; JEDEN 0,228 / 0,159; SZYBKA 0,060 / 0,033; KLAS 0,036 / 0,039;
  - DWIE / PLAN 0,185 / 0,153; DWIE / JEDEN 0,244 / 0,213 (zarejestrowane: 0,188 / 0,219 i 0,249 / 0,297);
  - sama szybka droga ≈ para w zakresie treningu; klasyka lepsza na C1 o 35%, na C2 bez różnicy;
  - kanał przecięty 2,3–3,1× gorszy od samego planisty; obiekt nieruchomy: DWIE / PLAN 0,68 / 0,51 (kontrola negatywna nie przeszła względnie).
- **Zmiany po prerejestracji:** wariant analizy bez składnika z obróconą kamerą (błąd skryptu wykryty po biegu; werdykt ten sam w obu wersjach; opis w `findings.md` 1zk i w PREREG).
- **Raport:** `to_human/RAPORT_E6.md`.

## Dokładka 99b — E6 przy parametrach bliższych prawdziwej kamerze
- **Stan:** skończona (ocena 2026-12-09 02:29–02:47 UTC, 17 min; bez uczenia).
- **Werdykt: ODRZUCONE.** Przewaga szybkiej drogi nie przetrwała dłuższego opóźnienia klatki.
- **Liczby** (`logs/E6/analysis_kamera.json`), DWIE / PLAN przy opóźnieniu klatki 20 / 40 / 60 / 80 ms:
  - C1 0,19 / 0,34 / 0,71 / 1,01; C2 0,15 / 0,63 / 1,31 / 1,77;
  - błąd DWIE rośnie też na obiekcie nieruchomym (17× i 26× przy 80 ms) — pętla traci stabilność;
  - klasyka (zna wiek klatki): ×1,8–2,0 przy 80 ms, 4–6× lepsza od DWIE;
  - sama rzadsza klatka (33/s): DWIE ×1,09 (C1), ×1,69 (C2), przewaga zostaje.
- **Zmiany po prerejestracji:** brak.
- **Raport:** `to_human/RAPORT_E6_kamera.md`.

## E6b — jak uodpornić szybką drogę na opóźnienie klatki (Iteracja 100)
- **Stan:** skończony 2026-12-09 21:44 UTC (rdzeń: dwa warianty uczenia, dwa ciała, 12 ziaren; 88 godzin pracy procesów).
- **Werdykt: POTWIERDZONE.** Szybka droga uczona z losowanym opóźnieniem klatki, która dostaje też kąty stawów z chwili klatki i wiek klatki (DWIE_ZN), utrzymuje przewagę nad planistą i jedną siecią przy 20, 40, 60 i 80 ms na obu ciałach i jest lepsza od samego losowania.
- **Liczby** (`logs/E6b/analysis_main.json`), błąd przy 20 / 40 / 60 / 80 ms:
  - C1: DWIE_ZN 0,061 / 0,070 / 0,079 / 0,093; DWIE_LOS 0,084 / 0,089 / 0,105 / 0,139; sieć z E6 0,056 / 0,105 / 0,217 / 0,304; klasyka 0,036 / 0,049 / 0,060 / 0,073;
  - C2: DWIE_ZN 0,038 / 0,043 / 0,054 / 0,062; DWIE_LOS 0,052 / 0,050 / 0,055 / 0,072; sieć z E6 0,034 / 0,143 / 0,301 / 0,415; klasyka 0,039 / 0,048 / 0,057 / 0,070;
  - DWIE_ZN / PLAN 0,20–0,31 (C1), 0,17–0,26 (C2), p = 1/4096; średnia DWIE_ZN / DWIE_LOS 0,737 (p = 1/4096) i 0,865 (p = 0,0020);
  - samo losowanie też spełnia regułę przewagi (4 z 4 na obu ciałach); koszt odporności przy 20 ms: +10% / +13%;
  - klasyka lepsza na C1 o 29%, na C2 bez różnicy.
- **Niezmierzone (poza rdzeniem, tylko po zgodzie):** uczenie przy jednym opóźnieniu 60 ms; próby po zmianie opóźnienia.
- **Zmiany po prerejestracji:** brak; bieg przerwany na 47 min na polecenie użytkownika i wznowiony.
- **Raport:** `to_human/RAPORT_E6b.md`.

## E9 — pchanie klocka bez oceny „udało się”: czy ciekawość pomaga? (Iteracja 101)
- **Werdykt: NIEROZSTRZYGNIĘTE.** Uczeń, który sam wybiera pchnięcia tam, gdzie jego 5 modeli się nie zgadza (D), jest tylko trochę lepszy od losowych pchnięć: średni sukces w trakcie nauki 0,70 wobec 0,68 (kwadrat) i 0,64 wobec 0,62 (prostokąt); różnica nie przechodzi zapisanego progu pewności.
- **Najlepiej wypadł uczeń, który sam wybiera cele według własnego postępu (LP):** 0,71 i 0,68; do poziomu 60% trafień potrzebował 450 i 400 pchnięć wobec 500 i 700 przy losowych. Pewne na prostokącie, na kwadracie za mało.
- **Sama „ciekawość” bez zabezpieczeń (D0) jest gorsza od losowych pchnięć** na obu klockach (0,60 i 0,58) — także bez śliskiego rogu, więc to nie wina szumu, tylko marnowania pchnięć na skrajne ruchy.
- Wszyscy uczniowie biją regułę wpisaną ręcznie przy dokładności 5 mm (0,61 na kwadracie, 0,32 na prostokącie); przy 15 mm reguła ręczna jest prawie tak dobra (0,89 i 0,82 wobec 0,93–0,97).
- **Analiza dodatkowa (niezarejestrowana): 5 modeli często myli się zgodnie.** Od 16% do 45% dużych błędów poprzedzała niska rozbieżność modeli (0,50 = brak ostrzegania). Raport: `to_human/RAPORT_E9.md`.

## E10 — pętla „ćwicz, sprawdź, doucz, przyjmij tylko, jeśli nie gorzej” (Iteracja 102)
- **Werdykt: NIEROZSTRZYGNIĘTE.** Pętla pomaga, ale głównie w pierwszej rundzie. Trafienia (5 mm i 5°) po rundach 0 / 1 / 2 / 3: kwadrat 0,50 → 0,74 → 0,78 → 0,79; prostokąt 0,57 → 0,70 → 0,74 → 0,75. Trzecia runda prawie nic nie daje. Do ucznia po 10 000 pchnięć (0,85 i 0,84) zostaje 6 i 8 punktów procentowych.
- **Sama pętla nie jest lepsza od prostszej wersji.** Gdy te same ćwiczenia zbiera cały czas wersja początkowa (D), wynik jest prawie taki sam: 0,78 i 0,75. Od losowej zabawy (0,73 i 0,70) pętla jest lepsza o 5–6 punktów — liczy się ćwiczenie do celów, nie to, kto zbiera.
- **Porażki są przydatne, ale mniej, niż zakładał próg:** uczenie tylko z prób udanych daje 0,77 i 0,72, czyli o 2–4 punkty mniej (próg był 10).
- **Omylny sędzia nie szkodzi:** gdy sędzia uznaje też część „prawie udanych” prób, wynik nie jest gorszy (0,79 i 0,75).
- **Bramka „przyjmij tylko, jeśli nie gorzej” działa jak bezpiecznik:** przy pomieszanych danych zatrzymała robota na poziomie startu (bez niej spadłby do 0,15 i 0,11). Przy zwykłych danych nie poprawiła wyniku ani razu. Raport: `to_human/RAPORT_E10.md`.

## R4 — po zmianie tarcia podkładki: pięć modeli czy prosta korekta? (Iteracja 103)
- **Werdykt według zapisanej reguły: POTWIERDZONE.** Po zmianie tarcia uczeń z pięcioma modelami trafia częściej niż zamrożony model z korektą i niż jeden model: średni sukces po zmianie 0,67 wobec 0,61 i 0,62 (kwadrat) oraz 0,73 wobec 0,59 i 0,60 (prostokąt).
- **Ważne zastrzeżenie:** pięć modeli jest lepszych już przed zmianą (prostokąt 0,74 wobec 0,60). Gdy liczyć względem własnego poziomu sprzed zmiany, na prostokącie różnicy nie ma, a na kwadracie jest mała i niepewna. To przewaga lepszego modelu, a nie szybszego powrotu do formy.
- **Przy tarciu ×2 na kwadracie nikt nie wrócił do formy w 300 pchnięć** (pięć modeli: 0,79 przed, 0,53 zaraz po, 0,54 po 300 pchnięciach).
- **Dokładka (2026-12-10 06:09 UTC): to sufit tej podkładki, nie brak czasu.** Uczeń uczony od zera na nowej podkładce (2000 pchnięć) trafia w 0,45 celów (pięć modeli) i 0,41 (jeden) — mniej niż uczniowie R4 po 300 pchnięciach (0,54 i 0,52). Na podkładce o tarciu ×2 ta metoda po prostu trafia rzadziej; stare dane pomagają tam bardziej niż nauka od zera.
- **Sposób wyboru pchnięć ćwiczebnych nie ma znaczenia.** Wybór po rozbieżności modeli nie bije losowych ćwiczeń; wybór po przewidzianym szumie jest na kwadracie gorszy od obu o 2,5 punktu procentowego.
- Prosta korekta o ostatni błąd prawie nic nie daje. Kontrola z pomieszanymi skutkami jest wyraźnie gorsza, czyli uczenie po zmianie korzysta z prawdziwych danych. Raport: `to_human/RAPORT_R4.md`.

## R4b — ukryta przyczyna zmiany: model językowy z hipotezami czy klasyczna diagnoza? (Iteracja 104, 2026-12-10 11:07 UTC)
- **Werdykt 1: ODRZUCONE.** Robot, któremu model językowy pisze hipotezy, nie jest lepszy od klasycznej diagnozy: średni sukces po zmianie 0,68 wobec 0,69 (kwadrat) i 0,66 wobec 0,66 (prostokąt).
- **Werdykt 2: NIEROZSTRZYGNIĘTE.** Diagnoza wobec douczania bez diagnozy: +0,06 (kwadrat) i +0,04 (prostokąt) — tuż przy progu 0,05.
- **Pytania ruchem pomagają.** Ten sam model językowy bez ruchów-pytań jest gorszy o 0,05 i 0,07 i częściej naprawia nie to, co trzeba (62% i 92% epizodów wobec 35% i 44%).
- **Diagnoza opłaca się tylko przy błędzie kamery** (0,6 wobec 0,3). Przy tarciu, napędzie i opóźnieniu douczanie bez diagnozy jest równie dobre.
- Trafne rozpoznanie przyczyny: klasyczna diagnoza 39 i 45 z 48 epizodów, model językowy 32 i 32.
- Koszt modelu językowego: 11,25 USD, 5 h 25 min. Klasyczna diagnoza: 0 USD, ok. 30 minut. Raport: `to_human/RAPORT_R4b.md`.

## Pracownia, etap 0 — gra z ukrytym prawem, wersja tekstowa (Iteracja 105, 2026-12-10 08:24 UTC)
- **Gra w tej postaci jest za łatwa.** Uczeń znający gramatykę praw osiąga kryterium średnio w 3,7 próby (minimum to 3), a zwykły przegląd praw po kolei w 3,8. Asekurant bez pytań jest identyczny z uczniem bayesowskim; pytania nic nie dają.
- **Zapas zdradza prawo.** „Ślepy" uczeń, który widzi tylko zapas, trafia w 29% prób wobec 1,1% losowego. Test losowego ucznia przechodzi, test ślepego i test antyasekuracyjny nie.
- Prawa spoza gramatyki uczniowie osiągają w ponad połowie sesji — przez ten sam przeciek.
- Przestrzeń: 22 997 grywalnych praw do głębokości 2; głębokość 3 (76 mln zapisów) policzona, nie rozegrana.
- **Czeka na decyzję:** poprawić grę (wersja 0b) przed etapem 1 z modelem językowym. Raport: `to_human/RAPORT_PRACOWNIA_E0.md`.

## Pracownia, wersja 0b — gra po poprawkach (Iteracja 105b, 2026-12-10 10:17 UTC)
- **Gra teraz coś mierzy.** Uczeń z pytaniami: pole 0,87 / 0,59 / 0,47 na głębokości 1 / 2 / 3; asekurant bez pytań 0,89 / 0,35 / 0,35; przegląd po kolei 0,85 / 0,39 / 0,33.
- **Pytania pomagają:** +0,12 pola, w każdym z 12 ziaren. Wiedza o zmianie prawa: +0,13 na drugim prawie.
- Przegląd po kolei kończy w 5 ruchach tylko w 14% sesji na prawach głębokości 2–3. Prawa spoza gramatyki: nikt nie doszedł do kryterium.
- Test losowego ucznia nie przechodzi dla 1 prawa ze 177 (1,2 na 10 000) — próg grywalności do zaostrzenia.
- Przestrzeń: 3 052 130 grywalnych praw do głębokości 3.
- **Czeka na decyzję:** etap 1 (model językowy i nauczyciel). Raport: `to_human/RAPORT_PRACOWNIA_E0b.md`.

## Commity od ostatniego raportu (`git log --oneline 49d4022..HEAD`, przed tym commitem)
```
2828d2d research(protocol): Iteracja 96c — dokładka E5
ad2917a Iteracja 96b (dokładka E3): NIEROZSTRZYGNIĘTE
10105cc Iteracja 95 (E4): ODRZUCONE
ee894dc Iteracja 96a (dokładka E1): ODRZUCONE
319a9ca E5 (dokładka 96c): wybór lr nowych uczniów
109bcd2 Iteracja 93 (E3): NIEROZSTRZYGNIĘTE
0e8ac36 Podgląd: SO-ARM100 w MuJoCo
9ce81b7 research(protocol): Iteracja 96b
0080b85 Analizy: dokładka E5 (96c) pod nazwą scripts/E5_dok96_analyze.py
f1e3cf2 E5b: kod, testy, szczegóły planu przed pilotem
2000147 E5b: plan (PLAN OK)
945c945 Raporty według uwag użytkownika (E1, E2, E5)
42dae27 Merge origin/main-h49min
d45391a / 96c23b0 / 49df342 / 1b078d3 / 0700c3a  (notatki z main-h49min, w tym projekt E5b)
946016c research(protocol): Iteracja 96a
1ced04d Dokładki po przeglądzie (kod, plany, analizy)
ab7c555 Korekta po przeglądzie (E1, E2, E5)
1f37298 Iteracja 94 (E5): POTWIERDZONE
```

## Błędy i problemy
- **Test zależny od czasu.** `tests/test_lm.py::test_time_budget_stops_on_measured_time_and_anneals_by_time` nie przechodzi przy pełnym obciążeniu procesora (4 kroki w 0,6 s zamiast > 5). Pozostałe 111 testów przechodzi.
- **Wada klasyki** (`E2.Classic`): celowała w cel sprzed opóźnienia. Dotyczy E1, E2 i E4 (w E4 tylko ramię odniesienia). Klasyka w E1 i E3 nie miała osobnego wzmocnienia stawu.
- **Skrypty uruchomieniowe zmienione w trakcie biegu.** `run_E3.sh` i `run_E4.sh` zgłosiły błąd składni po kroku analizy. Analizy policzyły się; powtórzyłem je ręcznie, werdykty te same.
- **Podwójne liczenie.** Dwóch wykonawców biegu liczyło czasem ten sam element. Wyniki są te same, strata tylko na czasie.
- **Pomyłki w raportowaniu:** postęp E3 liczony razem z plikami pilota (zawyżony, poprawiony); godziny w części wpisów szacowane zamiast z zegara (poprawione).
- **Kolizja nazw:** nadpisałem plik analizy 96c; przywróciłem go z gita pod nową nazwą.
- **Błąd analizy E6:** do głównej miary wpadł jeden pomiar z obróconą kamerą (wzorzec nazw kluczy). Wykryty po biegu, ujawniony, policzone obie wersje.
- **Szacunki czasu E6 za niskie:** bieg trwał 20 h zamiast 15–16 h (9 procesów naraz liczy wolniej niż 4 w pilocie; komputer bywał zajęty innymi zadaniami). W połowie nocy podałem też za późną godzinę końca (8–9 UTC), bo liczyłem z chwilowego, wolnego tempa.
- **Dławienie przez macOS:** procesy z aplikacji są dławione, gdy okno jest schowane, więc biegi idą przez launchd z ProcessType Interactive.

## Co liczę teraz i co dalej
- **Teraz (2026-12-11 08:21 UTC):** trzy analizy „gdzie znika przewaga” gotowe: `to_human/RAPORT_GDZIE_ZNIKA_PRZEWAGA.md`. Na decyzję czeka zakres biegu głównego mózgów (14–49 h) i poprawka praw G⁺.
- **Teraz (2026-12-11 07:32 UTC) — Pracownia, etap 3: pilot mózgów skończony, bieg główny czeka na decyzję o czasie (14–49 h na Macu, 0 USD).** Jeden układ z siedmiu, jeden trening na wariant — bez wniosków. Mózgi grające same (M0–M3) nie radzą sobie z nowymi prawami. Mózg proponujący prawa, które sprawdza kod (M4), gra najlepiej na znanych rodzinach (0,60–0,80), ale zwykły rachunek z tym samym nastawieniem, bez sieci, dorównuje mu za darmo, a na nowej rodzinie M4 jest gorszy od zwykłego przeglądu. Spoza gramatyki nikt nic nie odkrył.
- **Teraz (2026-12-10 22:58 UTC) — Pracownia, etap 2 zbudowany i sprawdzony (pilot, 2 ziarna, bez wniosków):** ramię w MuJoCo gra w obie gry; z idealnym chwytakiem wynik jest identyczny z wersją tekstową (90 z 90 sesji). Z prawdziwym chwytem ramię nie podnosi 6–9% klocków w Pracowni i traci ok. jedną trzecią ruchów; w Lampie przyczyn prawie nic. Testy generatora obu gier przechodzą. Następny krok: etap 3 (mózgi M0–M4).
- **Teraz (2026-12-10 22:37 UTC):** (1) **Powtórka modelu z eliminacją bez limitu skończona** — limit rzeczywiście zaniżał wynik (0,27 → 0,35), ale praw spoza gramatyki nadal 0 z 12. Raport: `to_human/RAPORT_PRACOWNIA_E1b.md`. (2) **Etap 2 zbudowany** (MuJoCo i Lampa przyczyn), pilot liczy się.
- **Teraz (2026-12-10 21:16 UTC):** (1) **Pracownia, etap 1 skończony — oba werdykty NIEROZSTRZYGNIĘTE.** Model z eliminacją hipotez 0,33, goły 0,28, uczeń bayesowski 0,61; na prawach spoza gramatyki nikt ani razu. Raport: `to_human/RAPORT_PRACOWNIA_E1.md`. (2) **Odtwarzanie wag R4 po zmianie tarcia** liczy się (240 biegów, na zasilaczu).
- **Teraz (2026-12-10 18:48 UTC):** (1) **R4b, wersja (b), skończona — ODRZUCONE**, z zastrzeżeniem: pochylony stół prawie nie szkodzi, więc ten świat nie rozróżnia uczniów. Raport końcowy R4b: `to_human/RAPORT_R4b_KONCOWY.md`; **R4b zamknięte** decyzją użytkownika, bez dodatku z kilkoma przyczynami. (2) **Pracownia, etap 1:** rdzeń z modelem językowym liczy się (ok. 34 USD, koniec ok. 22:00 czasu lokalnego). T3a łatwiejsze niż T0 to przypadek losowania (150 nowych par praw: 0,633 i 0,630).
- **Teraz (2026-12-10 13:41 UTC) — Pracownia, etap 1:** prerejestracja zapisana, darmowi uczniowie (bez modelu językowego) policzeni na 12 ziarnach w siedmiu warstwach. Uczeń bayesowski ma podobny wynik na T0–T4 (pole 0,60–0,74), niższy na T3b (0,47) i zero na G⁺. Nauczyciel pomaga mu wyraźnie (pokaz +0,26, słownik +0,13), aliasy nic nie dają, wiadomości przemieszane szkodzą (−0,10). Część z modelem językowym czeka na decyzję o koszcie.
- **Teraz (2026-12-10 12:49 UTC) — Pracownia, etap 1, czeka na decyzję o koszcie:** do gry dołożone warstwy nowości T0, T1, T2, T3a, T3b, T4 (rodzina odkładana w rotacji po 7) i G⁺, każda raportowana osobno, z indeksem pokrycia; na ziarno 7 praw zamiast 4. Pilot nowego układu przeszedł (1,11 USD). Bieg główny: rdzeń 4 warunków ok. 40 USD i ok. 5 h; 2 warunki ok. 23 USD i ok. 3 h. Wymagania etapu 3 (mózgi M0–M4 i kontrola na pomieszanych lampach) zapisane w `IDEAS_QUEUE.md`. **R4b, wersja (b):** drugie darmowe rozpoznanie (przesunięty środek masy, inny rozmiar, inna masa klocka) też nie znalazło przyczyny, która wyraźnie szkodzi — proponuję zamknąć R4b na biegu głównym.
- **Teraz (2026-12-10 12:26 UTC) — dwie decyzje czekają na użytkownika:** (1) **Pracownia, etap 1:** pilot skończony (56 sesji z modelem, 6,17 USD); bieg główny w pełnym układzie to ok. 35 USD i ok. 6 h, rdzeń ok. 23 USD i ok. 4 h — pytanie o zakres. Po pilocie naprawiony przeciek: przykład w opisie dla modelu zdradzał jedno z praw spoza gramatyki. (2) **R4b, wersja (b):** pilot i darmowe rozpoznanie pokazują, że stół pochylony o 10–20° prawie nie obniża skuteczności (pętla z kamerą to wyrównuje), więc ta wersja nie odróżni uczniów — pytanie, co zamiast.
- **Teraz (2026-12-10 11:07 UTC):** (1) **R4b skończony** — werdykt 1 ODRZUCONE, werdykt 2 NIEROZSTRZYGNIĘTE (sekcja wyżej); następna jest wersja (b) ze stołem pochylonym o 10°. (2) **Pracownia, etap 1:** kod i testy gotowe, próg grywalności zaostrzony do 0,012 (test losowego ucznia przechodzi dla 173 praw), trwa strojenie ucznia z modelem językowym; potem pilot na 2 ziarnach i pytanie o rdzeń, jeśli koszt przekroczy 20 USD albo 6 h.
- **Teraz (2026-12-10 02:50 UTC):** (1) **R4 skończony — POTWIERDZONE według reguły, z zastrzeżeniem** (sekcja wyżej). (2) **E10 skończony — NIEROZSTRZYGNIĘTE.** (3) **R4b:** uczniowie klasyczni dostrojeni i po pilocie (działa; rozpoznawanie przyczyny przez ucznia z rachunkiem prawdopodobieństwa trafne w 13 z 16 epizodów pilota — to tylko sprawdzenie działania); kod wersji trudniejszej gotowy; trwa mały pilot uczniów z modelem językowym, żeby zmierzyć czas i koszt → potem pytanie do użytkownika, na jakim modelu i w jakim zakresie puścić bieg główny. (4) E9: osobny pomiar czasu wyboru pchnięcia zrobiony.
- **R4 w symulacji** (polecenie użytkownika po recenzji architektury): zmiana tarcia podkładki przy pchaniu; prosta korekta o ostatni błąd wobec jednego modelu wobec pięciu modeli; pełna lista kroków (plan, kod, testy, pilot, prerejestracja, bieg, raport). SmolVLA, EEG, E11b, E11c — nie teraz.
- **Po werdykcie R4: R4b** (polecenie użytkownika 2026-12-09) — ukryta przyczyna zmiany losowana z czterech (tarcie, błąd kalibracji kamery, niedojazd napędu, niewinne opóźnienie); uczniowie bez diagnozy (A, C), diagnoza klasyczna (BAYES, IDENT) i dialog z hipotezami modelu językowego (H i jego kontrole), pytania także po sukcesie. Pilot z kosztem modelu → pytanie do użytkownika przed biegiem głównym.
- **Dalej:** zadanie, w którym planista jest potrzebny (obiekt znika z kadru), E8 (uczenie z poprawkami nauczyciela). Dla sprzętu: pomiar opóźnienia toru kamery OV9281 (z Terminala użytkownika).

## E15 — dzieciństwo w świecie pchania (Iteracja 108) — 2026-12-14 04:23 UTC
- **Stan:** skończony (bieg główny 24 jednostki; pierwszy bieg PR nieważny — zły lr — powtórzony).
- **Werdykt: NIEROZSTRZYGNIĘTE.** Szybkość K3 − K0 +0,001 [−0,018; +0,022] (p_Holm 0,92), K1 − K0 +0,021 [−0,006; +0,048] (p_Holm 0,26); po kontroli startu ≈ 0.
- **Liczby** (`logs/E15/main_analiza.json`): start K0 0,582 / K1 0,542 / K3 0,584 / Z0 0,001; po 300 pchnięciach 0,598 / 0,577 / 0,608 / 0,419; Z+ 0,566; stół: K 0,44 wobec Z+ 0,03; przeszczep statystyk T2 − T1 +0,002, T4 − T3 +0,004.
- **Zmiany po prerejestracji:** dopiski 1–8 (definicje, zmiany świata, lr dla PR). Raport: `to_human/RAPORT_PORANNY_E15_2026-12-14.md`.

