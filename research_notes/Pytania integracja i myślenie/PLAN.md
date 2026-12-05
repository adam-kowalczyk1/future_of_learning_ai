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
