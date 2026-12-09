# Zasady nagradzania ciekawości — interpretacja (rozwinięcie na prośbę użytkownika, 2026-12-09)

Źródło liczb: `algorytmy_ciekawosci.md` (ten folder; tam etykiety [PEŁNY]/[ABS]/[SNIPPET] i linki). Tu jest moja interpretacja: co każda reguła naprawdę nagradza, co robot przez to robi, w jaką pułapkę wpada i dlaczego, i co z tego wynika dla E9 (pchanie klocka bez sędziego). Wszystko poza liczbami cytowanymi z notatek to [WNIOSEK].

## 1. Jedno pytanie pod wszystkimi regułami

Każda „ciekawość” to nagroda, którą robot liczy sam: **„po tej akcji wiem więcej niż przed nią”**. Reguły różnią się tylko tym, co uznają za „wiem więcej”:

| Reguła | Co mówi robotowi | Co mierzy | Odpowiednik u człowieka |
|---|---|---|---|
| Nowość (liczniki, RND) | „Byłem tu rzadko” | jak często odwiedzałem ten stan | dziecko woli nową zabawkę |
| Zaskoczenie (błąd przewidywania, ICM) | „Nie zgadłem” | o ile pomyliło się moje przewidywanie | zdziwienie |
| Niezgoda (zespół modeli, VIME, MAX, Plan2Explore) | „Moi wewnętrzni eksperci się kłócą” | rozrzut przewidywań kilku modeli | „nie wiem, kto ma rację — sprawdzę” |
| Postęp (IAC, SAGG-RIAC, ALP-GMM, γ-Progress) | „Tu się poprawiam” | o ile spadł mój błąd w tym rejonie w ostatnim czasie | „to mi właśnie wychodzi coraz lepiej” |
| Kompetencja / własne cele (IMGEP, goal babbling) | „Wyznaczę sobie cel i sprawdzę, czy umiem” | jak blisko celu doszedłem | zabawa „czy trafię?” |
| Wpływ (empowerment) | „Tu mam najwięcej możliwości” | ile różnych przyszłości mogę wywołać | chęć kontroli |
| Ciekawość „po ludzku” z modelu językowego (OMNI, ELLM) | „Człowiek uznałby to za ciekawe” | ocena dużego modelu | gust, kultura |

Najważniejsza różnica: **zaskoczenie i nowość nagradzają brak wiedzy, a postęp nagradza zdobywanie wiedzy.** Z tego wynikają prawie wszystkie pułapki.

## 2. Skąd się biorą pułapki: niewiedza a szum

Autorzy RND rozkładają błąd przewidywania na cztery źródła: (1) mało danych, (2) świat jest losowy, (3) model jest za prosty, (4) nauka się nie udała. **Nagradzać powinno się tylko (1)** — bo tylko tam kolejna próba czegoś uczy.

- **Zaskoczenie** nie odróżnia (1) od (2). Losowość nigdy nie da się przewidzieć, więc robot zostaje przy niej na zawsze — to jest „telewizor z szumem”. Liczby: telewizor przełączany przez agenta „drastycznie spowalnia naukę” (Burda 2018); w γ-Progress błąd przewidywania wpadał w szum w 8 z 8 zachowań.
- **Nowość** też daje się oszukać: każdy losowy stan wygląda na nowy. RND z „lepkimi akcjami” oscylował między dwoma pokojami (sami autorzy to opisują).
- **Niezgoda** w teorii odróżnia: przy czystym szumie każdy model w zespole uczy się średniej, więc przestają się kłócić. W praktyce to działa tylko, gdy zespół zdąży się zgodzić. Przy małej liczbie danych albo szumie zależnym od miejsca kłócą się dalej — w γ-Progress niezgoda wpadła w szum w 7 z 8 zachowań i dała model świata gorszy niż losowe działanie (0,62× i 0,76× losowego). Do tego TacEx (2026, [ABS]): niezgoda nagradza „chaotyczne ruchy w powietrzu”, które nic nie znaczą dla zadania.
- **Postęp** odróżnia z definicji: tam, gdzie jest szum albo czegoś się nie da, błąd nie spada — więc nie ma nagrody; tam, gdzie już umiem, błąd też nie spada — nuda. Zostaje tylko strefa „w sam raz”. Liczby: γ-Progress 0 z 8 fiksacji na szumie i model świata 7,8–13,8× lepszy niż losowo; ALP-GMM 14,9% opanowanych torów wobec 8,6% dla RIAC, gdy większość zadań jest niewykonalna.

Cena postępu: żeby wiedzieć, czy błąd spada, trzeba **kilku prób w tym samym rejonie i pamięci w czasie**. Przy małym budżecie to szum na szumie: δ-Progress (zbyt krótka pamięć) był „obojętny” w 7 z 8 zachowań. γ-Progress rozwiązał to, porównując się z mieszanką dawnych wersji modelu.

**Interpretacja:** postęp jest „dorosłą” formą ciekawości — pyta nie „czego nie wiem?”, tylko „czego mogę się nauczyć?”. To dokładnie strefa „ani za łatwo, ani za trudno” z psychologii dzieci (szczegóły w `biologia_ciekawosci.md`, gdy będzie gotowa).

## 3. Mapa pułapek: która reguła daje się złapać na co

| Pułapka | Nowość | Zaskoczenie | Niezgoda | Postęp | Własne cele |
|---|---|---|---|---|---|
| Szum (losowe tarcie, drżenie kamery) | wpada | wpada | zależy (zespół musi się zgodzić) | odporny | zależy od wyboru celów |
| Rejon nieosiągalny (klocek poza zasięgiem) | wpada | wpada | wpada | odporny (sam rezygnuje) | odporny, jeśli z postępem |
| Rzecz już opanowana | odporny | odporny | odporny | odporny | odporny |
| Rzadki, ale ważny skutek (obrót, krawędź) | dobrze | dobrze | najlepiej | wolno (mało prób) | dobrze (cele wymuszają) |
| Ruch w powietrzu bez kontaktu | wpada | wpada | wpada (TacEx) | odporny | odporny |
| Oderwanie / wykolejenie (Go-Explore) | wpada | wpada | wpada przy uczeniu polityki | mniej | mniej |

Wniosek: **żadna pojedyncza reguła nie jest bez wad.** Najrozsądniejsze jest połączenie: niezgoda do wskazania, gdzie mało wiem, + postęp jako bramka, która wyłącza rejony, gdzie się nie poprawiam.

## 4. Pięć rzeczy ważniejszych niż sama reguła

1. **Gdzie liczymy niewiedzę.** Ten sam algorytm w pikselach wpada w szum, a w cechach, na które robot ma wpływ, nie (ICM: 40% obrazu zastąpione szumem — w cechach z modelu odwrotnego „przeważnie się udaje”, w pikselach się gubi). Dla E9: przewidujemy **tylko ruch klocka** (Δx, Δy, Δθ), nie obraz ani ramię.
2. **W jakiej przestrzeni losujemy.** Losowanie celów („chcę klocek tu”) zamiast losowania ruchów daje sam z siebie ogromny zysk: IMGEP, Magnet Tool — losowe ruchy 0%, losowe cele 11%, cele po obiektach 36%, cele po obiektach wg postępu 61% pokrycia. W E9 jest jeden obiekt, więc zysk z podziału po obiektach odpada, ale losowanie celów zamiast ruchów zostaje.
3. **Ciekawość daje dane, nie umiejętność.** Zyski są wielkie tylko tam, gdzie losowe działanie prawie nic nie znajduje (Montezuma 2 → 15 pokoi; kontakt z obiektem 17% → 67% na Sawyerze). Jeśli pchnięcie zaczyna się zawsze przy klocku, losowe pchnięcia i tak go dotykają — **przewaga ciekawości w E9 może być mała** i to też będzie ważny wynik.
4. **Ciekawość jako pytanie, nie jako nagroda do uczenia polityki.** Nagroda ciekawości maleje, gdy robot się uczy — polityka uczona metodą prób i błędów goni ruchomy cel, a przy tym traci drogę do ciekawych miejsc (oderwanie) albo nie umie tam wrócić (wykolejenie). Najprostsze wyjaśnienie zapaści do 1% na Sawyerze (nie potwierdzone przez autorów): REINFORCE + ruchomy cel + szum kamery. W E9 robot nie musi uczyć polityki ciekawości: przed każdym pchnięciem ocenia 256–1024 kandydatów i wybiera najlepszego. To jest zadawanie pytań, jak w eksperymencie Bongarda (2006): następny ruch tam, gdzie kandydackie modele siebie najbardziej się nie zgadzają. To jest też Twój pomysł „ruchu-pytania” (T24).
5. **Domieszka przypadku.** 20–30% pchnięć losowych chroni przed zawężeniem danych i daje uczciwy punkt odniesienia.

## 5. Co z tego wynika dla E9 (doprecyzowanie projektu)

- **L — losowe pchnięcia** (tylko osiągalne): punkt odniesienia.
- **D — niezgoda z bramką postępu:** 5 małych modeli przewidujących średnią i wariancję ruchu klocka; wynik kandydata = rozrzut średnich − przewidziana wariancja (odjęcie szumu); 20–30% losowych; rejon wyłączany na 50 pchnięć, jeśli błąd w nim przestał spadać; odrzucanie pchnięć kończących się < 3 cm od krawędzi.
- **G — własne cele z postępem:** robot losuje cel (x, y, θ) z rejonów, w których najszybciej się poprawia, 20% celów równomiernie; to używa odległości od celu przy wyborze celów (sędzia geometryczny poziomu 1) — zapisać w prerejestracji.
- **Ramię kontrolne „telewizor z szumem”** (tylko symulacja): róg stołu z losowym tarciem. Mierzymy, ile pchnięć każda reguła tam marnuje. Przewidywanie: L ≈ udział powierzchni rogu; D bez bramki — wyraźnie więcej; D z bramką — blisko L.
- **Ramię „skąd zysk”:** L i D z pchnięciami zaczynanymi gdziekolwiek na stole. Przewidywanie: tu D wyraźnie wygrywa, bo szuka kontaktu.
- **Przewidywana kolejność** (wpisać z prawdopodobieństwami przed biegiem): błąd modelu na odłożonych pchnięciach D < G < L; pokrycie stołu G > D > L; pchnięcia do kryterium G ≈ D < L, różnica najwyżej ok. 1,5×.

## 6. Czego te reguły nie dają (granica „zamiłowania do nauki”)

Wszystkie powyższe reguły działają w przestrzeni, którą ktoś wcześniej ustalił (tu: położenie klocka). Żadna nie każe robotowi samemu wymyślić **nowej przestrzeni** do poznawania ani długiego celu „po co”. Model językowy (OMNI, ELLM) częściowo to zastępuje — proponuje zadania „ciekawe po ludzku” — ale kosztem dziesiątek godzin GPU i bez liczb na prawdziwych ramionach. To jest ta część ludzkiej ciekawości, której maszynom dziś brakuje.
