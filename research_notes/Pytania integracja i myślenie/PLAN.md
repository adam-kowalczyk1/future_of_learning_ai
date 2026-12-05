# Plan rundy: pytania, integracja i myślenie (rozpoczęta 2026-12-05 12:26 UTC)

Polecenie użytkownika (2026-12-05, dosłownie): „To szukaj dalej stawiaj tezy dawaj pomysły i szukaj nowych rozwiązań łącz kropki może inspiruj się przyrodą szukaj też sposobów na ścisłą integrację i jakieś myślenie na razie czytaj pracuj długo przyszłościowo planuj swoje kroki pros agentów o pomoc w czytaniu literatury podsumowywaniu jej i szukaniu nie spójności”.
Kontekst: cel v5 — szukana jest ZASADA uczenia o szerokim zastosowaniu; kandydat użytkownika: uczenie się zadawania sobie coraz lepszych pytań przez dwa współpracujące modele, które mają działać jak jeden rozwijający się umysł (tezy T24–T26 w `reports/Tani trening robotów mapa i tezy.md`).

Zasady tej rundy: tylko literatura i tezy, żadnych symulacji ani eksperymentów; czytanie w porcjach po 4–5 wątków (9 naraz wyczerpało limit użycia w kilkanaście minut); każdy wątek zapisuje notatki na bieżąco i ma sekcję „Niespójności i sprzeczności”.

## Runda A — w toku
| Wątek | Plik | Pytanie |
|---|---|---|
| A1 Audyt niespójności | audyt_niespojnosci_rundy_1_2.md | Gdzie 14 notatek i raport przeczą sobie nawzajem albo źródłom; co trzeba sprawdzić ponownie |
| A2 Weryfikacja u źródła | weryfikacja_kluczowych_twierdzen.md | Czy kilkanaście twierdzeń, na których stoją tezy T1, T2, T7, T24–T26, jest w pracach tak, jak zapisaliśmy |
| A3 Uczenie się pytań | pytania_i_projektowanie_eksperymentow.md | Kto już uczy maszyny zadawać pytania i projektować eksperymenty; co wiadomo o pytaniach u ludzi; gdzie to się psuje |
| A4 Dwa modele jak jeden | integracja_dwoch_ucznow.md | Komunikacja i współadaptacja dwóch uczących się systemów; mózg (półkule, pętle móżdżek–kora, przestrzeń robocza); po czym poznać, że para działa jak jedna całość |
| A5 Przyroda: integracja i zbiorowe rozwiązywanie problemów | przyroda_integracja_zbiorowa.md | Wielkie przejścia ewolucyjne (jak dwa organizmy stają się jednym), ośmiornica, pszczoły, śluzowiec, układ odpornościowy, bakterie |

## Runda B — po rundzie A
- B1 Myślenie: planowanie, wyobraźnia, „powtórki” hipokampa w przyrodzie; wyobraźnia i obliczenia w czasie działania w uczeniu maszynowym; kiedy myślenie zastępuje próby.
- B2 Odkrywanie i łączenie kropek: jak ludzie znajdują dobre pytania i analogie (silne wnioskowanie, rozumowanie przez analogię), co wiadomo o generowaniu pomysłów badawczych przez modele i gdzie te twierdzenia się nie zgadzają.
- B3 Łączenie kropek między wszystkimi notatkami: nowe tezy z połączeń między wątkami + drugi audyt niespójności (także nowych notatek).

## Na końcu
Raport rundy: `reports/Pytania integracja i myślenie.md` — mapa, słownik, tezy z bramką nowości i testem zabójczym, lista niespójności i poprawek do raportu z rundy 1–2. Tezy czekają na decyzję użytkownika; nic nie jest uruchamiane bez niej.

## Pomysł użytkownika dopisany 2026-12-05 12:31 UTC — kandydat T27: „mapa własnych ruchów”
Użytkownik: robot w symulacji startuje z jednym neuronem, dostaje wolną rękę i nagrodę za każdy ruch inny niż dotychczasowe, żeby zbudował wiedzę — mapę własnych ruchów i zakresów.
Najbliższe znane prace (z pamięci koordynatora i z notatek rund 1–2, do sprawdzenia w rundzie B): novelty search; MAP-Elites / quality-diversity i „Robots that can adapt like animals” (mapa ok. 13 000 zachowań, potem 8 prób po uszkodzeniu, ale koszt mapy 40 mln ewaluacji w symulacji — notatka bio_zwierzeta); motor babbling i goal babbling (IMGEP, SAGG-RIAC); DIAYN i odkrywanie umiejętności bez nagrody; roboty budujące model własnego ciała; G2P (1–5 min babblingu) i ReGround (ok. 50 s).
Do rozstrzygnięcia przed kartą tezy: (1) „inny ruch” w jakiej przestrzeni — komend czy skutków (pozycja, prędkość, opóźnienie); (2) mapa nie musi siedzieć w sieci — może być archiwum; wtedy „jeden neuron, który rośnie” dotyczy tylko uogólniania między punktami mapy; (3) kinematykę SO-101 znamy z CAD, więc wartość mapy leży w dynamice (szybkość, opóźnienie, luz, obciążenie); (4) nagroda za różność wpada w pułapkę szumu (luz i szum czujnika wyglądają jak „nowe”), więc lepszym kandydatem jest nagroda za postęp mapy (learning progress) — co łączy T27 z T25 i T26.
Szkic testu (nie uruchamiać bez decyzji): przy tej samej liczbie ruchów porównać budowanie mapy z nagrodą za różność, z nagrodą za postęp mapy, losowe gaworzenie ruchowe i goal babbling; miary: błąd pierwszej próby dojścia do nowych celów i nowych torów, wykrycie zmiany dynamiki (zużyte serwo, obciążenie) z rozjazdu mapy; kontrole: świat bez luzu, mapa z kinematyki CAD bez żadnej nauki.

### Doprecyzowanie użytkownika (2026-12-05 12:35 UTC): T27 to „robot poznaje własne ciało — wie, kim jest”
Chodzi o model samego siebie (self-model, w neuronauce: schemat ciała), a nie o mapę różnych ruchów jako cel. Pytanie badawcze: czy robot, który najpierw nauczy się własnego ciała, potem uczy się każdego zadania taniej, i czy sam zauważa, kiedy jego ciało się zmienia (zużycie, uszkodzenie, trzymane narzędzie).
Sąsiedztwo do sprawdzenia w rundzie B (z pamięci koordynatora, niezweryfikowane): Bongard, Zykov i Lipson 2006 „Resilient machines through continuous self-modeling” (robot sam dobierał ruchy, które najbardziej różnicowały konkurujące modele własnego ciała — to wprost pomysł T24 sprzed 20 lat); Kwiatkowski i Lipson 2019 „Task-agnostic self-modeling machines”; Chen i in. 2022 „Full-body visual self-modeling of robot morphologies”. Neuronauka: schemat ciała i jego rozszerzanie o narzędzia (Iriki i in. 1996), złudzenie gumowej ręki (Botvinick i Cohen 1998), poczucie sprawstwa i model porównawczy (przewidywanie skutków własnego ruchu), wykrywanie u niemowląt, co jest „mną” po idealnej i natychmiastowej zależności ruch → skutek (Watson).
Nowy wątek B4 w rundzie B: „Model samego siebie — robotyka i neuronauka schematu ciała”.

### Drugie doprecyzowanie użytkownika (2026-12-05 12:36 UTC): miarą T27 jest szybka adaptacja po uszkodzeniu
Użytkownik: znajomość własnego ciała ma służyć temu, żeby po uszkodzeniu (np. „urwana noga”) robot doszedł do siebie w jak najmniejszej liczbie ruchów.
Trzy znane drogi (do sprawdzenia w B4): (1) mapa wielu sposobów wykonania zadania zbudowana wcześniej, po uszkodzeniu próby z mapy — Cully i in. 2015: 8 [3; 16] prób (66 s), ale mapa kosztowała 40 mln ewaluacji w symulacji i dotyczyła jednego zadania (chodu); (2) model własnego ciała z kilkoma hipotezami, ruchy-pytania rozróżniające hipotezy, potem planowanie w modelu — Bongard, Zykov i Lipson 2006; (3) szybka poprawka na wolnej bazie (T13).
Czego nie wiemy i co jest pytaniem projektu: czy wiedza o ciele zdobyta BEZ zadania (swobodna eksploracja) daje szybką adaptację do uszkodzeń, których nikt nie przewidział, i do zadań, których nie było podczas eksploracji; ile kosztuje ta wiedza wobec mapy Cully’ego.
Szkic testu (symulacja, nie uruchamiać bez decyzji): faza 1 — swobodna eksploracja z budżetem N ruchów; faza 2 — uszkodzenie (zablokowany staw, osłabiony silnik, krótszy człon, usunięta noga, dodatkowy ciężar); faza 3 — liczba prawdziwych prób do odzyskania 80% wyniku. Ramiona: od zera bez modelu siebie; mapa Cully’ego; model siebie + ruchy-pytania + planowanie w modelu; model siebie + losowe ruchy-pytania. Kontrola: uszkodzenie spoza rodziny hipotez (czy robot zauważa, że jego model siebie nie pasuje). Na SO-101 „urwaną nogę” da się zasymulować programowo i bezpiecznie: ograniczenie zakresu lub momentu jednego serwa, dodatkowy ciężar.

## Cel nadrzędny doprecyzowany przez użytkownika (2026-12-05 12:37 UTC): mało prób i przełożenie na coś innego
Użytkownik: ograniczyć uczenie maszynowe — robot w kilku próbach (liczba 6 podana „wizjonersko”, nie jako próg) ma ogarnąć coś nowego, i to nie przez powtórzenie, tylko przez przełożenie tego, co umie, na inne zadanie.
Kandydat T28 (zasada łącząca T24–T27, sformułowanie koordynatora): liczba prób potrzebnych do nowego zadania jest równa temu, czego robot jeszcze nie wie o tym zadaniu. Jeśli wiedza ogólna (model własnego ciała — T27, co pamiętać — T25, elementy ruchu, które da się składać) jest oddzielona od tej części, która jest nowa, a próby są pytaniami zamiast powtórzeń (T24, T26), to zadanie bliskie znanym wymaga kilku prób, a zadanie bez wspólnej struktury — tyle co od zera.
Przewidywanie do obalenia: krzywa „liczba prób do opanowania nowego zadania” rośnie z odległością nowego zadania od znanych; uczeń z rozdzieloną wiedzą ma tę krzywą wyraźnie niżej dla zadań bliskich i średnich, a przy zadaniach bez wspólnej struktury przewaga znika. Ostrzeżenie z badań nad ludźmi (do sprawdzenia): dalekie przenoszenie jest u ludzi rzadkie — treningi szachowe, muzyczne i pamięci roboczej prawie nie przenoszą się na odległe umiejętności.
Szkic testu (symulacja, nie uruchamiać bez decyzji): ćwiczenie zbioru liter → nowe litery (bliskie) → proste rysunki (średnie) → inne zadanie ruchowe, np. przesunięcie przedmiotu (dalekie); miara: liczba prób do kryterium. Ramiona: od zera, naśladowanie jednego pokazu, uczeń uczony „jak się uczyć” (meta-uczenie), uczeń z modelem ciała + składanymi elementami ruchu + próbami-pytaniami. Kontrola: zadania o losowej, niezwiązanej strukturze.
Nowy wątek B5 rundy B: „Kilka prób na nowe zadanie: przenoszenie i składanie umiejętności u ludzi i robotów” (one-shot imitation, meta-uczenie, prymitywy ruchowe i ich składanie, uczenie przez analogię, dane o bliskim i dalekim przenoszeniu u ludzi).
