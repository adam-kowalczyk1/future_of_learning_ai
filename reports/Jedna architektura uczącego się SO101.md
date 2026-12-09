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
