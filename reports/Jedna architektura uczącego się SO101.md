# Jedna architektura uczącego się SO-101: warstwy według czasu, jedna prawda z czujnika, eskalacja zamiast zgadywania

*Synteza koordynatora (2026-12-09) wszystkiego, co przeczytaliśmy i zmierzyliśmy w projekcie. To projekt do sprawdzenia, nie wynik. Tam, gdzie coś jest zmierzone, podaję skąd; reszta to [WNIOSEK].*

## Zasada w trzech zdaniach

1. **Każda warstwa robota ma swój rytm i swoje zadanie; uczenie dzieje się w wolnych warstwach, a precyzja i bezpieczeństwo w szybkich.** (E2: pętla przy silniku zmniejsza szkodę z opóźnienia 5–6×; E5: planista co 100 ms prawie bez straty, powyżej 250 ms straty rosną; test LLM: model co 16–19 s rozumie scenę, ale nie trafia w milimetry.)
2. **Do uczenia jest jedno źródło prawdy: czujnik i geometria (mm z kalibracji, prąd chwytaka, położenie klocka).** Model językowy ocenia tylko to, czego czujnik nie umie, i nigdy nie jest jedyną nagrodą. (RSI: pętle bez twardej kotwicy psują się po 1–3 rundach; CriticHack: złe stosy 20% → 69%.)
3. **„Nowa perspektywa” to eskalacja do wolniejszej, droższej warstwy, gdy tańsza przestała robić postępy** — nie losowe próbowanie dalej. (Ciekawość: postęp uczenia jako bramka; ludzie porzucają to, w czym nie robią postępu — Poli 2020, Ten 2021.)

## Warstwy według czasu

```
 L5  CZŁOWIEK      rzadko        nauczyciel (przejęcie ramieniem-liderem / ręką 1:1 z kamery),
                                 opcjonalnie sygnał błędu z EEG; nowa informacja z zewnątrz
 L4  NOC           godziny       utrwalanie bufora do wag (jak SLEEP), marzenia w modelu świata
                                 z filtrem, wzrost sieci, gra Alicja/Bob, destylacja sędziego
 L3  PLANISTA      co 4–20 s     model językowy: „co” i „w jakiej kolejności”, umowy z warunkiem
                                 końca, budzony zdarzeniami, ocena semantyczna na końcu umiejętności
 L2  UMIEJĘTNOŚĆ   1–10 Hz       modele w przód (zespół 5), wybór próby (ciekawość/postęp),
                                 wyobraźnia przed ruchem, bufor epizodu (jak Forget-Me-Not)
 L1  SZYBKA PĘTLA  30–100 Hz     „gdzie” w mm (gotowe modele + kalibracja maty), prymitywy
                                 pick/push/place z serwem wizyjnym, odruchy (trzyma/pusto, opór)
 L0  SERWO         ~1 kHz        pętla pozycji w samym serwie STS3215 — nie uczymy, nie ruszamy
```

Każda warstwa niżej działa dalej, gdy wyższa myśli (bufor przeplanowania jak w ARDY: ramię wykonuje zaplanowany kawałek, a planista liczy następny).

## Co płynie między warstwami (umowy)

- **L3 → L1, „umowa”:** który obiekt (numer z ponumerowanych kandydatów), cel w mm na stole, prymityw (pick / push / place), warunek sukcesu liczony przez kod, limit czasu i prób.
- **L1 → L3, „zdarzenie”:** zrobione / nie wyszło + powód z czujnika (pusto po zamknięciu, opór, cel poza zasięgiem) / coś nieoczekiwanego. Planista nie jest wołany co krok, tylko na zdarzenie.
- **L1 → L2, „zapis próby”:** stan, akcja, wynik z czujnika, etykieta przepisana na faktycznie osiągnięty skutek (przypisanie z perspektywy czasu — E9), znaczniki: wiek i położenie **w mm w układzie stołu**.
- **L2 → L4:** bufor wybranych epizodów (nie wszystkie — wybór po zaskoczeniu, postępie albo uwadze).
- **L4 → L1/L2:** nowe wagi wchodzą tylko przez **bramkę**: nie gorzej na stałym zbiorze walidacyjnym, którego uczony system nie widzi i nie może zmienić (E10). Archiwum wersji z powrotem do najlepszej.

## Pięć kroków pętli w tej architekturze

| Krok | Gdzie | Jak |
|---|---|---|
| 1. Wyobraź sobie | L2 (teraz) i L4 (w nocy) | ten sam model świata: w dzień krótkie przebiegi do wyboru ruchu (milisekundy), w nocy długie przebiegi do nauki |
| 2. Spróbuj | L1 | prymityw z serwem wizyjnym; jedna próba = jedna pozycja w księdze kosztów |
| 3. Porażka / sukces | L1 (czujnik), L3 (semantyka) | czujnik pierwszy; model językowy tylko na końcu umiejętności, z podanym zamierzonym wynikiem |
| 4. Jeszcze raz | L1–L2 | porażka jest przykładem dla celu, który faktycznie osiągnięto (E9, E10 wariant A) |
| 5. Nowa perspektywa | drabina eskalacji | patrz niżej |

### Drabina eskalacji (krok 5)

Każdy szczebel ma budżet prób; po jego wyczerpaniu bez postępu — szczebel wyżej:
1. L1: popraw cel o zmierzoną różnicę i powtórz (do 3 razy).
2. L2: zmień prymityw (chwyć → pchnij do krawędzi) albo region; bramka postępu wyłącza beznadziejne miejsca.
3. L3: model językowy dostaje zapis porażek i pyta „co robię źle?” — nowy plan albo nowy podział zadania.
4. L4: w nocy — jeśli błąd modelu przestał spadać, a szum świata jest mały, sieć dostaje pojemność (nowy ekspert / nowe połączenia); jeśli szum jest duży — nie rośnie, tylko omija.
5. L5: prośba do człowieka o pokaz lub przejęcie sterowania (Live Imitation / HIL-SERL); minuty człowieka idą do księgi kosztów.

## Jeden sygnał, trzy zastosowania (najważniejsze połączenie)

Zespół 5 modeli w przód z L2 przewiduje średnią i wariancję skutku. Z tych dwóch liczb robot wie trzy rzeczy naraz [WNIOSEK]:
- **Gdzie próbować w rzeczywistości (ciekawość):** tam, gdzie modele się kłócą, a przewidziany szum jest mały — tam próba czegoś uczy (E9, wariant D).
- **Gdzie wolno śnić (marzenia):** tylko tam, gdzie modele się zgadzają — sen w miejscu niepewnym uczy fikcji. Bez tej reguły marzenia się rozjeżdżają (lekcja z RSI i z kontroli „sen bez rzeczywistości”).
- **Kiedy rosnąć (wzrost):** gdy błąd przestał spadać, modele wciąż się kłócą, a przewidziany szum jest mały — to brak pojemności, nie szum. Gdy szum jest duży — to „telewizor z szumem”, rosnąć nie warto.

## Trzy piętra pamięci

| Piętro | Czas | Gdzie | Co zapisuje | Kiedy się czyści |
|---|---|---|---|---|
| Chwila | sekundy | L1 | bieżące klatki i stan | ciągle |
| Dzień | minuty–godziny | L2, bufor jak Forget-Me-Not | wybrane wspomnienia z wiekiem i położeniem w mm (np. gdzie leżała płytka, zanim nadgarstek ją zasłonił) | **dopiero po** nocnym utrwaleniu |
| Życie | dni | wagi, L4 jak SLEEP | to, co bufor uznał za ważne; nowy warunek → nowy mały ekspert zamiast nadpisywania | nigdy (tylko przez bramkę) |

## Kto wybiera następny cel — jedno miejsce, trzy wymienne strategie

Ciekawość (E9), pętla samodoskonalenia (E10) i gra Alicja/Bob (E11) to trzy odpowiedzi na to samo pytanie: **jaki cel ćwiczyć teraz**. W architekturze to jeden moduł z wymiennymi strategiami (losowo / postęp uczenia / Alicja). Porównujemy je ze sobą, nie nakładamy na siebie — inaczej nie da się powiedzieć, co zadziałało.

## Odporność na zmiany (kamera, usterka, dryf)

Zmiana świata (przestawiona kamera, cięższy klocek, zużyty serwomechanizm) najpierw trafia do L1 jako szybkie dopasowanie kilku liczb z własnego ciała (wektor kamery z kilku póz — E7; tak samo Neuralink przekalibrowuje tylko dekoder, a nie ramię). Dopiero gdy to nie wystarcza, L4 w nocy dokłada eksperta na nowy warunek. Wspomnienia w mm na stole przeżywają przestawienie kamery; w pikselach — nie.

## Jedna miara dla całości

Dla każdego dołożonego mechanizmu to samo pytanie: **ile prawdziwych prób (i minut człowieka) do kryterium po zmianie, wobec tej samej architektury bez tego mechanizmu, z kosztem z góry obok** — plus zapominanie poprzednich warunków. Każdy mechanizm dokładany pojedynczo i mierzony osobno.

## Kolejność budowy (zgodna z tym, co już jest w toku)

1. **L0–L1 bez uczenia** (druga sesja na ramieniu, `to_human/PROMPT_SO101_SESJA2.md`): kalibracja maty i dotykiem, „trzyma/pusto”, prymityw `pick(piksel)`, umowy i zdarzenia; L3 = model językowy na `high`, kontekst krótki.
2. **L2 w symulacji:** E9 (w toku: przypisanie z perspektywy czasu, ciekawość z bramką), potem E10 (pętla rund z kotwicą).
3. **Wybór celu:** E11 (Alicja/Bob) jako trzecia strategia obok losowej i postępu.
4. **L4:** E11b (noc: utrwalanie + marzenia tylko w miejscach pewnych, z bramką), E11c (wzrost tylko przy „brak pojemności”, porównanie: zapas ekspertów jak SLEEP vs prawdziwy wzrost; kontrole: mała i duża stała sieć).
5. **Ciąg zmian** (klocek A → B → C; kamera; tarcie): próby na każdą zmianę + zapominanie — test całości.
6. **Prawdziwe ramię R0–R3** za zgodą użytkownika, na końcu L5 (nauczyciel) tam, gdzie drabina stanie.

## Ryzyka

- **Za dużo części naraz** — nie da się przypisać zysku. Obrona: jeden mechanizm na raz, każdy z ablacją.
- **Sędzia, którego da się oszukać** — obrona: prawda z czujnika, zbiór walidacyjny poza zasięgiem, sprawdzenie kryterium na nagraniach (spec gaming jak w młodzieńczej symulacji Dragana).
- **Koszt obliczeń nocy** — liczyć „obliczenia na jedno zaoszczędzone prawdziwe pchnięcie”.
- **Bezpieczeństwo i sprzęt** — limity, niski moment, nikt w zasięgu, przerwy chłodzące (serwa 60–71 °C po 50–110 min ciągłej pracy).

## Skąd każda część

E2, E5, E1 i wyniki lokalne (`pomiary-lokalne`); raporty w `reports/`: „Modele językowe na SO101 po teście”, „Szybki model rozumienia otoczenia robota”, „Odporność robota na zmianę kamery”, „Ciekawość w uczeniu robota”, „Rekurencyjne samodoskonalenie AI i robotów”, „Ruch z tekstu dla ramienia SO101”, „Universal Brain Model od Meta”, „Quo vAIdis Andrzeja Dragana”; notatki: `research_notes/Pytania integracja i myślenie/forget_me_not.md`, `sen_marzenia_wzrost_sieci.md`, `ardy_nvidia.md` (w folderze szybkiego modelu), `live_imitation.md`; skill: `.claude/skills/pomiar-adaptacji-robota/eksperymenty.md` (E6–E11c, R0–R3).

## Po recenzji (2026-12-09 18:46 UTC) — co zostaje, co odkładam

Użytkownik wkleił recenzję tej syntezy jako swój werdykt: „krok w górę jako projekt eksperymentu, krok w dół jako plan budowy całego robota naraz”. Przyjmuję ją w całości. Poprawki:

1. **„Z dwóch liczb robot wie trzy rzeczy” — za mocne; teraz to hipoteza do sprawdzenia.** Pięć modeli może się zgodnie mylić (wszystkie uczone na starej podkładce przewidują 30 mm, a klocek jedzie 8 mm). Zgoda modeli nie jest więc przepustką do marzeń, a trwała rozbieżność nie jest dowodem braku pojemności (może to być mało prób albo punkt kontaktu niewidoczny dla kamery). Test: **jak często modele były zgodne tuż przed dużym błędem fizycznym** — da się to policzyć z dzienników E9 bez nowych biegów. POPRAWKA: dzienniki nie zawierają przewidywań 5 modeli (błędnie to założyłem); agent odtwarza modele sprzed każdego pchnięcia, powtarzając deterministyczne uczenie na zapisanych pchnięciach — sprawdził, że odtworzone wagi zgadzają się z zapisanymi po 250, 500 i 2000 pchnięciach.
2. **„Jedna prawda z czujnika” może być jednym wspólnym błędem.** Ta sama kamera wskazuje cel i ocenia trafienie; prąd chwytaka rośnie i przy chwycie, i przy zakleszczeniu. Od pierwszej sesji: człowiek sprawdza losową część prób (podniesiony? przeniesiony? został na celu po otwarciu?). **Pierwsza liczba do pokazania: ile fizycznych porażek automat zaliczył jako sukces.**
3. **Robot może tylko wyglądać na uczący się.** Reguły pick/push/place, korekta o zmierzony błąd i eskalacja to praca programisty. Trzeba wskazać jedną konkretną decyzję, którą zmienia uczony model — np. po zmianie tarcia dobór długości kolejnego pchnięcia na podstawie poprzednich — i porównać z prostą korektą.
4. **Koszt przy stole.** Liczyć minuty resetowania stanowiska. Cele egzaminacyjne losowane z góry i identyczne dla wszystkich wariantów (ciekawość może omijać trudny róg w treningu, egzamin nie).
5. **Częstotliwości.** Wynik E5 (planista co 100 ms w symulacji) nie uzasadnia zakresu 4–20 s dla modelu językowego — to inne zadania. Zamiast tego zmierzyć na sprzęcie **czas od zmiany widzianej przez kamerę do faktycznej korekty ruchu**, także w najwolniejszych próbach, i ile razy pętla przetwarza tę samą klatkę.
6. **Nowość:** składniki mają precedensy (SayCan, HER, PETS, MBPO, CEE-US). Wartość to rzetelny pomiar na tanim sprzęcie, nie nowy algorytm.

**Teraz budujemy tylko:** szybką pętlę ruchu (L1), pomiar skutku z audytem człowieka i jeden mechanizm adaptacji — eksperyment R4 poniżej. **Odłożone do wyniku R4:** noc (E11b), wzrost sieci (E11c), Alicja/Bob (E11), EEG jako sędzia (przegląd literatury kończy się, ale bez budowy).

### R4 — zmiana podkładki (tarcia) przy pchaniu: prosta korekta vs jeden model vs pięć modeli

| Wariant | Po zmianie podkładki | Pytanie |
|---|---|---|
| A. Prosta korekta | koryguje kolejne pchnięcie o ostatni zmierzony błąd | ile daje sama informacja zwrotna |
| B. Jeden model | uczy się zależności polecenie → przesunięcie | czy pamięć wielu prób bije ostatnią obserwację |
| C. Pięć modeli | jak B, ale wybiera próby według rozbieżności przewidywań | czy rozbieżność oszczędza prawdziwe ruchy |

Przed startem: tolerancja trafienia z **zmierzonej** dokładności stanowiska (kalibracja ArUco + linijka), nie z góry. Miary: próby do odzyskania skuteczności; błąd na identycznych, wcześniej wylosowanych celach testowych; minuty obsługi i resetów; wynik po powrocie na starą podkładkę; odsetek fałszywych sukcesów automatu (audyt człowieka); dla C — zgodność modeli tuż przed dużymi błędami. Najpierw w symulacji (zmiana tarcia w MuJoCo), potem na ramieniu za zgodą użytkownika. **Jeśli C wyraźnie wygra z A i B — jest powód rozwijać architekturę; jeśli A dorówna C — wniosek: tanie ramię potrzebuje przede wszystkim dobrego pomiaru i korekty.**

## Wynik testu zgodnych pomyłek (E9, analiza dodatkowa, 2026-12-09 19:27 UTC)

Źródło: `to_human/RAPORT_E9.md` na gałęzi `pomiary-lokalne` (48 biegów D0 i D, modele odtworzone przez powtórzenie uczenia; zgodność wag sprawdzona).
Dodatkowe sprawdzenie (po błędzie znalezionym w strojeniu R4, gdzie ze starych plików pchnięć model uczył się na niczym): we wszystkich 48 biegach do odtworzenia weszły wszystkie zapisane pchnięcia (razem 95 884, 1991–2000 na bieg); dwa biegi powtórzone w całości z nową blokadą dały różnicę wag 0. Liczby poniżej zostają bez zmian (`logs/E9/zgodnosc_blokada.json` na `pomiary-lokalne`).
- **Recenzja miała rację: modele często mylą się zgodnie.** 16–45% dużych błędów zdarzyło się przy niskiej rozbieżności (0,5 = rozbieżność nic nie mówi).
- **Rozbieżność ostrzega dopiero w najwyższym przedziale** (D, kwadrat: 3,8 / 4,2 / 4,6 / 5,4 / 8,7 mm średniego błędu w 5 przedziałach rozbieżności); korelacja z błędem 0,13–0,49.
- **Przewidziany przez model szum ostrzega lepiej:** pod koniec nauki korelacja z błędem 0,43–0,63.
- **Wniosek dla architektury:** reguła „śnij tam, gdzie modele się zgadzają” jest obalona w tej postaci; jeśli w ogóle, to łączyć rozbieżność z przewidzianym szumem i ze świeżym błędem na prawdziwych danych. Reguła „rośnij, gdy się kłócą” — bez dowodu. Oba pomysły zostają odłożone (E11b, E11c), R4 mierzy oba sygnały.

Główny werdykt E9: **NIEROZSTRZYGNIĘTE** — ciekawość z zabezpieczeniami +0,02 średniego sukcesu nad losowymi (p = 0,029 i 0,014; próg 0,01); wybór celów według postępu (LP) lepszy na obu klockach (p = 0,008 i 0,0002), 43% mniej pchnięć do 60% na prostokącie, 10% na kwadracie; sama niezgoda bez zabezpieczeń (D0) gorsza od losowych i częściej zrzuca klocek ze stołu (1,7×); śliski róg prawie nic nie zmienia (przewidywana interakcja z szumem — nie potwierdzona).

## Wyniki R4, E10, E6b i pilot R4b (2026-12-10)

Źródło: `to_human/STAN_POMIAROW.md`, `RAPORT_R4.md`, `RAPORT_E10.md`, `RAPORT_E6b.md`, `logs/R4b/analysis_pilot.json` na gałęzi `pomiary-lokalne`.

- **R4 (zmiana tarcia): POTWIERDZONE według reguły, ale przewaga nie dotyczy adaptacji.** Pięć modeli ma wyższy średni sukces po zmianie (0,67 wobec 0,61–0,62 na kwadracie; 0,73 wobec 0,59–0,60 na prostokącie), bo było lepsze już przed zmianą. Względem własnego poziomu sprzed zmiany różnicy na prostokącie nie ma, na kwadracie jest mała i niepewna. Wybór ćwiczeń po rozbieżności nie bije losowych ćwiczeń, a wybór po przewidzianym szumie jest na kwadracie gorszy. Prosta korekta o ostatni błąd prawie nic nie daje. Przy tarciu ×2 na kwadracie nikt nie wraca do formy w 300 pchnięć. **Wniosek dla architektury [WNIOSEK]:** zespół modeli warto mieć jako lepszy model, nie jako mechanizm ciekawości ani szybkiego powrotu do formy (spójne z E9).
- **E10 (pętla ćwicz–sprawdź–doucz–przyjmij): NIEROZSTRZYGNIĘTE.** Zysk prawie cały w pierwszej rundzie (kwadrat 0,50 → 0,74 → 0,78 → 0,79); ta sama ilość ćwiczeń do celów zbierana przez wersję początkową daje to samo. Bramka „przyjmij tylko, jeśli nie gorzej” działa jako bezpiecznik (przy zepsutych danych chroni przed spadkiem do 0,15), przy zwykłych danych niczego nie poprawia. Omylny sędzia nie szkodzi.
- **E6b (spóźniona klatka): POTWIERDZONE.** Sieć szybkiej drogi uczona z losowanym opóźnieniem klatki, z kątami ramienia z chwili klatki i wiekiem klatki, trzyma przewagę nad planistą i jedną siecią w całym zakresie 20–80 ms (17–31% błędu planisty). Samo losowanie opóźnienia też wystarcza; znaczniki to dodatek. Klasyka nadal wygrywa na prostym ramieniu (o 29%), na SO-100 jest równa. Dla sprzętu brakuje pomiaru opóźnienia kamery OV9281.
- **Pilot R4b (2 ziarna, model claude-haiku-5-5 — sprawdzenie działania, nie wynik).** Pole pod krzywą sukcesu po zmianie, kwadrat / prostokąt: IDENT 0,76 / 0,67; H 0,74 / 0,63; C_PIEC 0,73 / 0,66; BAYES 0,73 / 0,60; A_KOREKTA 0,58 / 0,38. Trafne rozpoznanie przyczyny: BAYES 7/8 i 6/8, H 3/8 i 6/8. Zbędne naprawy częste u H (62% epizodów na kwadracie) i u IDENT (75–88%, bo IDENT „naprawia” wszystko naraz). Warunek zatrzymania (BAYES ≥ 90%) nie zaszedł: 13/16.
- **Dodatek R4 (2026-12-10): sufit podkładki.** Na kwadracie przy tarciu ×2 uczeń od zera na nowej podkładce (2000 losowych pchnięć) trafia 0,45 (pięć modeli) i 0,41 (jeden), mniej niż modele ze starej podkładki bez żadnej nauki po zmianie (0,53). „Brak powrotu do formy” w R4 to więc niższy sufit tej podkładki dla tej metody, nie nieudana adaptacja; stare dane pomagają. Lekcja do miar: „odzyskanie = 0,9 × poziom sprzed zmiany” bywa nieosiągalne z przyczyn fizycznych — główną miarą powinno być pole pod krzywą, a poziom odniesienia trzeba mierzyć na nowym świecie.

## R4b i Pracownia (2026-12-10, z gałęzi `pomiary-lokalne`)

- **R4b, werdykt 1: ODRZUCONE** — model językowy z hipotezami (claude-haiku-5-5) nie jest lepszy od klasycznej diagnozy: 0,68 wobec 0,69 (kwadrat), 0,66 wobec 0,66 (prostokąt). Klasyczna diagnoza rozpoznaje przyczynę trafniej (39 i 45 z 48 epizodów wobec 32 i 32), za 0 USD i ok. 30 min wobec 11,25 USD i 5 h 25 min. **Werdykt 2 (czy diagnoza w ogóle pomaga): NIEROZSTRZYGNIĘTE** (+0,06 i +0,04 przy progu 0,05). **Ruch-pytanie pomaga:** ten sam model bez pytań gorszy o 0,05–0,07 i częściej naprawia nie to (62% i 92% epizodów wobec 35% i 44%). Diagnoza opłaca się tylko przy błędzie kamery (0,6 wobec 0,3). Wniosek [WNIOSEK]: w warstwie diagnozy zostaje klasyka; model językowy — dopiero przy przyczynach spoza listy (wersja b, w toku).
- **Pracownia, etap 0:** pierwsza wersja była za łatwa (uczeń znający gramatykę 3,7 próby przy minimum 3) i zapas klocków zdradzał prawo („ślepy” 29% wobec 1,1%). **Wersja 0b** po poprawkach mierzy: uczeń z pytaniami 0,87 / 0,59 / 0,47 pola na głębokości 1 / 2 / 3 wobec asekuranta 0,89 / 0,35 / 0,35; pytania +0,12 pola w każdym z 12 ziaren; prawa spoza gramatyki — nikt nie doszedł do kryterium. 3 052 130 grywalnych praw do głębokości 3. Etap 1 (model językowy, nauczyciel) przygotowany.
- **R4b, wersja (b) — stół pochylony o 10° jako przyczyna spoza listy: ODRZUCONE, ale słabo** (2026-12-10). Pętla z kamerą prawie sama wyrównuje pochylenie (bez diagnozy −0,05 i −0,02), więc test nie rozróżnia uczniów: 0,77–0,78 / 0,67–0,70 u wszystkich. Nikt nie rozpoznał przyczyny spoza listy: model językowy powiedział „żadna z listy” w 1 i 7 z 24 epizodów, BAYES prawie zawsze — także przy przyczynach z listy (źle skalibrowany próg). Koszt 3,74 USD. **Wniosek dla architektury [WNIOSEK]:** dobra pętla sprzężenia zwrotnego pochłania wiele nieznanych zmian bez diagnozy; test „tworzenia hipotez” przenosi się do Pracowni (warstwa G⁺), gdzie nic poza rozumowaniem nie pomaga.
- **Pracownia, etap 1 (rdzeń, 12 ziaren, claude-haiku-5-5): oba werdykty NIEROZSTRZYGNIĘTE** (2026-12-10). Wynik 0–1, pierwsze / drugie prawo: BAYES 0,61 / 0,61; model + eliminacja + słownik 0,38 / 0,41; model + eliminacja 0,33 / 0,36; + przemieszane 0,30 / 0,29; model goły 0,28 / 0,14 (goły wyraźnie słabnie po zmianie prawa). Słownik nauczyciela nie przyspieszył nauki drugiego prawa. Prawa spoza gramatyki (G⁺): nikt ani jednego. **Zastrzeżenie od agenta:** model z eliminacją miał limit 15 zapytań na prawo i 53% jego ruchów było na oślep — wynik dotyczy okrojonej wersji. Koszt 35,80 USD, 5 h 19 min.
- **Pracownia, etap 3 — pilot mózgów (2026-12-11, jeden układ, jeden trening na wariant; bez wniosków).** M4 (mózg proponuje prawa, kod sprawdza) najwyżej na T0–T3a (0,80 / 0,77 / 0,65 / 0,77), ale ten sam rachunek BEZ sieci (tylko częstości praw z treningu) prawie mu dorównuje (0,76 / 0,56 / 0,71 / 0,74); na nowej rodzinie T4 M4 szkodzi (0,23 wobec 0,42 bez sieci i 0,58 BAYES). Mózgi grające same (M0–M3, M23) są blisko gracza, który nie patrzy na lampę — także na T0 (0,39–0,49 wobec 0,29), czyli prawdopodobnie nie nauczyły się nawet gry na znanych prawach. G⁺: wszyscy 0.
- **Analizy „gdzie znika przewaga” (2026-12-11, po fakcie, 0 USD).** (1) **Pracownia G⁺:** zero M4 i BAYES jest z konstrukcji (wybierają z listy); model z eliminacją zaproponował 157 praw w 34 z 36 sesji — żadne prawdziwe, ponad połowa to prawa z listy zapisane inaczej; nic nie odrzucono błędnie, budżet nie przeszkadzał. Wady gry: pytanie w G⁺ zawsze daje TAK, a części praw G⁺ kod nie umiałby zagrać nawet po trafnej propozycji. (2) **R4:** na kwadracie pięć modeli przewiduje minimalnie lepiej, ale wybiera zwykle TO SAMO pchnięcie — przewaga ginie w wyborze ruchu (zgodne z hipotezą E13: dokładność bez zmiany decyzji nic nie daje); na prostokącie przewaga zostaje od pierwszego pchnięcia (86–87% wobec 72% celów). (3) **E1:** przykładów bliżej celu niż 1 cm mniej (14%), ale błąd modelu tam taki sam (~5 mm); po usterce błąd przy celu rośnie do ~25 mm i 16 prób go prawie nie naprawia — model ciała adaptuje się za wolno, klasyka szybko identyfikuje kilka parametrów [WNIOSEK: kandydat „model z kilkoma jawnymi pokrętłami” — sieć + parametry wzmocnienia i martwej strefy strojone po usterce].
- **Zmiana kierunku (2026-12-11, decyzja użytkownika):** jedno pytanie główne — czy mała sieć sama odkrywa nieznaną zasadę i uczy się uczyć (E14); reszta zamrożona. **M0 długi trening (12 000 kroków):** na znanych prawach 0,67 (≈ BAYES 0,65), na nowej rodzinie T4 0,01 — wcześniejsza słabość na T0 była niedouczeniem, brak przeniesienia na nowe rodziny został. **Pilot E14 (1 ziarno, po dwóch poprawkach wspólnych dla wszystkich ramion):** A (własne eksperymenty) uczy się z własnych gier na 10 prawach 0,05 → 0,19, kontrola D (pomieszana lampa) nie rośnie; C (naśladowanie Bayesa) 0,58 na 10 prawach; na T4 i G⁺ wszystkie ramiona 0.
- **E14, kontrola pozytywna T4 (2026-12-12, ramię C):** sieć uczona wprost na rodzinie T4 ma na nieznanych jej prawach tej rodziny pole 0,21, wobec 0,03 przy zwykłej puli bez T4 — rodzina jest wyuczalna, więc zero na T4 w E14 oznacza brak przeniesienia, a nie zadanie poza zasięgiem sieci. Sufit jest jednak niski (uczeń bayesowski na T4: 0,59). Kontrola dla ramienia A w toku.
- **E14, pilot pytań (2026-12-13, 1–2 ziarna).** Nowa nagroda prawie nic nie zmienia (0,11 → 0,12). **P1a** (sieć sama decyduje, czy pytać): 0,17 i 0,18 wygranych wobec 0,09 i 0,05 u B (dwa ziarna), pytań 12 zamiast 20, powtórzeń prawie 0 — bez zakazu. Ale test lampy: P1a na znanych prawach 0,30 z prawdziwą, 0,27 z przemieszaną, 0,30 z ukrytą lampą — **poprawa wzięła się z rzadszego pytania, nie z lepszego eksperymentowania**. Diagnoza: pytania wybrane przez Bayesa nie pomagają sieci, granie bez pytań wychodzi lepiej → problem w WYKORZYSTANIU odpowiedzi, nie w wyborze pytań. C→C 0,26, C→A 0,21, gracz ignorujący lampę 0,24. [WNIOSEK] Brakuje trwałego stanu „moje przypuszczenie o prawie”, który odpowiedź zmienia — uczeń bayesowski ma go jawnie, sieć nie.
