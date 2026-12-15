# E18: wielozmysłowe dzieciństwo robota — research i projekt E18-0 (2026-12-15)

**Stan:** projekt i pilot techniczny. Pełny trening nie ruszył i czeka na Twoją decyzję. Tylko symulacja, bez ramienia i mikrofonu, 0 USD, nic nie pobrałem poza metadanymi modeli. Wykresy: `to_human/E18_PROJEKT.html`.

## W skrócie
1. **Dźwięk ma sens tylko tam, gdzie ukryta właściwość zmienia przyszły ruch.** W naszym dotychczasowym zadaniu prawie nie zmienia: masa ×0,4–3 na płaskim stole przesuwa wynik pchnięcia o ok. 1 mm, mniej niż szum kamery (1,5 mm).
2. **Zadanie, w którym jest co zyskać, istnieje:** prostokąt na stole 12°, obiekty o tym samym wyglądzie, śliskie albo szorstkie. Znajomość tarcia i masy zmniejsza tam błąd z 0,47 do 0,32 (pilot, jedno ziarno).
3. **Symulacja nie odpowie, czy prawdziwy dźwięk pomaga.** Odpowiedź zależy od tego, jak głośność tarcia rośnie z naciskiem, a tego dla naszego zestawu nie znamy. E18-0 w symulacji może tylko powiedzieć, przy jakim dźwięku warto się nim zajmować.
4. **Jest tańszy rywal:** obciążenie napędów, które serwa STS3215 już podają. Po 20 pchnięciach we wszystkich trzech przebiegach pilota mówiło o tarciu i masie więcej niż syntetyczny dźwięk. Musi być w porównaniu.

## Czego uczy Skydive
Skydive (OpenAI, 14.12.2026) to obsługa komputera, nie robot. Model dostaje ciągły obraz pulpitu i głos jako strumień tokenów dźwięku, a działa bez pętli „zrzut ekranu → akcja” ([OpenAI](https://openai.com/index/meet-skydive/)). OpenAI nie podaje budowy modelu, liczby klatek ani sposobu przeplatania akcji, więc nie ma czego kopiować. Przydatna zasada: **wszystkie zmysły i własne działania na jednej osi czasu, przetwarzane bez przerwy.** Jawnie opisanym odpowiednikiem jest Moshi: kilka strumieni wyrównanych co 80 ms ([Moshi](https://arxiv.org/html/2410.00037v2)).

## Enkodery dźwięku
| rozwiązanie | parametry | praca strumieniowa | na czym uczone | licencja wag | M1 Max 32 GB | mały robot |
|---|---|---|---|---|---|---|
| [Mimi](https://huggingface.co/kyutai/mimi) | 96,2 mln | tak, ramka 80 ms | projektowane do mowy | CC-BY 4.0 | zmieści się | wątpliwe |
| [Moshi](https://huggingface.co/kyutai/moshiko-mlx-q4) (4 bity) | 7 mld (część językowa) | tak, ok. 200 ms | mowa | CC-BY 4.0 | 5,2 GB; [Kyutai](https://kyutai.org/2024/09/18/moshi-release.html) podaje czas rzeczywisty na M3 | nie |
| [EnCodec 24 kHz](https://github.com/facebookresearch/encodec) | 23,3 mln | tak, 75 ramek/s | mowa, muzyka, AudioSet, FSD50K | kod MIT, wagi: nie znalazłem | autorzy: czas rzeczywisty na 1 rdzeniu | możliwe |
| [DAC 44 kHz](https://github.com/descriptinc/descript-audio-codec) | 76,6 mln (enkoder 22 mln) | niepotwierdzona | mowa, muzyka, dźwięki otoczenia | MIT | zmieści się | wątpliwe |
| [EAT-base](https://huggingface.co/worstchan/EAT-base_epoch30_pretrain) | 90,0 mln | nie (całe nagranie) | AudioSet | MIT | zmieści się | wątpliwe |
| [Dasheng-base](https://huggingface.co/mispeech/dasheng-base) | 85,4 mln | nie sprawdziłem | nie sprawdziłem | Apache 2.0 | zmieści się | wątpliwe |
| **log-mel + własny mały enkoder** | **0,042 mln** (cały zespół z modelem ruchu) | tak, ramka 16 ms | tylko własne pchnięcia | nasze | **0,9 ms na 2,5 s dźwięku (zmierzone)** | **tak** |

Szybkości gotowych modeli na M1 Max **nie zmierzyłem**, bo wymagałoby to pobrania wag. Oceny dla małego robota to mój wniosek z rozmiaru.

- **Kodeki nie są stworzone do naszego celu.** Uczą się odtwarzać brzmienie dla ucha, a Mimi ma ramkę 80 ms, gdy dotknięcie trwa milisekundy.
- **Dźwięki maszyn:** w konkursie [DCASE 2025](https://dcase.community/challenge2025/) zespoły używały EAT, BEATs i Dasheng. Według wyników wyszukiwania jeden z raportów wypada lepiej z EAT niż z modelami bliższymi mowie; samego raportu nie sprawdziłem.
- **Przeciw „od zera”:** w [Hearing Touch](https://arxiv.org/abs/2405.08576) enkoder uczony wcześniej na AudioSet był lepszy niż od zera. Dlatego wariant z gotowym enkoderem jest potrzebny, ale osobno: to wiedza pożyczona, nie zdobyta przez robota.

**Rekomendacja:** zacząć od log-mel i własnego enkodera. Z gotowych sprawdzić najpierw EnCodec 24 kHz (najmniejszy, strumieniowy, uczony też na dźwiękach otoczenia) i EAT.

## Skąd wziąć dźwięk
- **Symulacja sił → dźwięk.** [Clatter / PyImpact](https://alters-mit.github.io/clatter) liczy uderzenia i tarcie z masy i materiału; [DiffImpact](https://proceedings.mlr.press/v164/clarke22a.html) i [DiffSound](https://arxiv.org/html/2409.13486) odtwarzają drgania z nagrań. Clatter dostaje masę wprost, więc złamałby Twój zakaz. Napisałem własny, prostszy model.
- **Prawdziwe nagrania.** [Tilt-Bot](https://arxiv.org/abs/2007.01851): 15 000 interakcji robota z 60 przedmiotami, 4 mikrofony 44,1 kHz, obraz i ruch tacy. To najbliższy nam zbiór. [RealImpact](https://arxiv.org/abs/2306.09944): 150 000 nagrań uderzeń młotkiem w 50 przedmiotów, bez pchania. Licencji obu nie potwierdziłem.

## Najbliższe prace
- **[Same Look, Different Physics](https://arxiv.org/abs/2612.07122) (grudzień 2026):** identyczne klocki, inny środek masy i tarcie; mała sieć (< 60 tys. parametrów), zamrożone wagi, jedno próbne pchnięcie 20 mm; na prawdziwym ramieniu wystarczyły 23 interakcje dostrojenia. Bez dźwięku. **To prawie nasze E17-4, więc samego rozpoznawania kontekstu nie wolno nazywać nowością.** Autorzy uczą jednak estymator na prawdziwych wartościach z symulacji, my bez etykiet.
- **[Hearing the Slide](https://arxiv.org/abs/2506.09169):** mikrofon kontaktowy wykrywa początek poślizgu i poprawia model tarcia prawdziwego robota.
- **[SoundMimic](https://arxiv.org/abs/2612.09444) (grudzień 2026):** model świata przewidujący dźwięk z geometrii kontaktu; uczony na nagraniach człowieka, więc poza naszym celem.
- **[ManiWAV](https://arxiv.org/abs/2406.19464):** mikrofon w chwytaku poprawia zadania kontaktowe; uczenie z demonstracji ludzi.

Nie znalazłem pracy, która mierzy, **o ile własnych interakcji** dźwięk skraca rozpoznanie właściwości. Szukałem krótko, więc to nie jest dowód braku.

## E18-0: pytanie i projekt
**Pytanie:** czy dźwięk pozwala przewidzieć przyszły skutek pchnięcia nowego przedmiotu po mniejszej liczbie interakcji?

- **Świat:** prostokąt 6 × 3 cm na stole 12°, zawsze ten sam wygląd. Ukryte: tarcie (śliskie 0,23–0,27 albo szorstkie 0,50–0,70) i masa 40–300 g, niezależna od tarcia. Dodatkowo losowa faktura, która zmienia głośność i barwę niezależnie od obu. Przez nią „głośniej” nie znaczy „ciężej”.
- **Dzieciństwo:** 100 przedmiotów × 20 losowych pchnięć (2000 interakcji); drugi wariant 50 × 20 (**1000**). Test: 20 nowych przedmiotów, wagi zamrożone.
- **Ramiona:** **A** ruchy i skutki; **B** A + dźwięk; **C** dźwięk pomieszany między przedmiotami; **D** jak A, tyle parametrów co B. Dodaję **E** (A + obciążenie napędów) i **ORACLE** (prawdziwe tarcie i masa).
- **Osobny tor „wiedza pożyczona”:** B z zamrożonym EnCodec albo EAT zamiast własnego enkodera. Raportowany osobno, nie wchodzi do głównego werdyktu.
- **Miary:** błąd przyszłych pchnięć po k = 0, 1, 2, 3, 5, 10, 20; liczba pchnięć do błędu, który A osiąga po 10; liniowy odczyt tarcia z kontekstu jako opis.
- **Bramka przed porównaniem:** ORACLE musi być lepszy od A przy k = 0 o co najmniej 15% (górna granica przedziału). Bez tego nie ma czego skracać.
- **Werdykt (24 ziarna, propozycja):** POTWIERDZONE, jeśli B po k = 3 ma błąd mniejszy niż A, C i D (przedziały bez 0) **oraz** osiąga poziom A z k = 10 po najwyżej 5 pchnięciach. ODRZUCONE, jeśli górna granica zysku B wobec A przy k = 3 jest poniżej 5%. Warunki liczone osobno w obu scenariuszach dźwięku.
- **Koszt:** ok. 35–45 min na ziarno, czyli 3–4 h na 5 procesach. 0 USD.

## Model dźwięku i jego granice
Funkcja dźwięku (`src/sim/dzwiek.py`) dostaje tylko siły i prędkości z symulatora. **Nie ma dostępu do masy, tarcia ani numeru przedmiotu**, co sprawdza test. Uproszczenia:
1. Szum tarcia rośnie z prędkością do potęgi 0,75 ([pomiary](https://hal.archives-ouvertes.fr/hal-02406180)). Zależności od nacisku nie znalazłem w postaci liczby, dlatego są dwa scenariusze: „słaby” (prawie żadna) i „silny” (stały ułamek mocy tarcia).
2. Drgań samego klocka nie modeluję, bo mały lity klocek dzwoni powyżej pasma mikrofonu (oszacowanie).
3. Barwa uderzenia nie jest wiarygodna: MuJoCo liczy miękki kontakt co 2 ms.
4. Hałas serw nie zależy w modelu od obciążenia, a poziom hałasu jest założeniem. W prawdziwym SO-101 może zagłuszyć tarcie.

**Co wolno wnioskować:** jeśli B przegra nawet w scenariuszu „silnym”, dźwięk w tym zadaniu nie jest wart mikrofonu. Jeśli wygra, to argument za nagraniami, **nie** dowód, że dźwięk działa w rzeczywistości.

## Pilot techniczny (bez wniosków o dźwięku)
| przebieg | błąd bez historii (A) | ORACLE | bramka |
|---|---|---|---|
| kwadrat, tarcie 0,25–0,70 | 1,00 | 1,04 | nie |
| prostokąt, tarcie 0,25–0,70 | 0,35 | 0,39 | nie |
| **prostokąt, śliskie / szorstkie** | **0,47** | **0,32** | **tak** |

W trzecim przebiegu (jedno ziarno) błąd po 1 / 3 / 20 pchnięciach: A 0,45 / 0,41 / 0,35; B słaby 0,44 / 0,42 / 0,41; B silny 0,43 / 0,42 / 0,38; C 0,47 / 0,46–0,49 / 0,41–0,44; E 0,43 / 0,40 / 0,35. Widać tylko tyle, że tor działa, a dźwięk pomieszany przeszkadza. Przewagi B nad A nie widać.

## Czego potrzebuję od Ciebie
1. Zgody na pełny E18-0 w symulacji (3–4 h na Macu).
2. Osobno, jeśli chcesz toru „wiedza pożyczona”: zgody na pobranie wag EnCodec 24 kHz (186 MB, Hugging Face, `facebook/encodec_24khz`).
3. Osobno, jeśli chcesz prawdziwego dźwięku bez sprzętu: zgody na sprawdzenie licencji i pobranie zbioru Tilt-Bot (rozmiaru jeszcze nie znam).
