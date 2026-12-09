# Jak modele „tekst → ruch” (ARDY i rodzina) uczą się znaczenia słów typu „pomachaj” / „idź do przodu” i jak są trenowane (stan: grudzień 2026)

Etykiety źródeł: **[PEŁNY]** = przeczytany pełny tekst (praca, karta modelu, README); **[ABS]** = tylko streszczenie z arXiv; **[SNIPPET]** = tylko fragment z wyszukiwarki. **[WNIOSEK]** = mój wniosek, nie fakt ze źródła. **NIE ZNALAZŁEM** = szukałem i nie ma (albo źródło było niedostępne).

Niedostępne z tego środowiska: strona projektu NVIDIA (research.nvidia.com/labs/sil/projects/ardy) i strona Bones (bones.studio) — połączenie zablokowane; filmy z demonstracji ARDY — nieobejrzane. Wszystko o ARDY pochodzi z pracy (arXiv HTML), kart modeli na Hugging Face i README na GitHubie.

**Słowniczek (raz, prosto):**
- *mocap (motion capture)* — nagranie ruchu człowieka w studiu: aktor w kombinezonie z markerami, kamery zapisują położenie stawów kilkadziesiąt razy na sekundę.
- *para trening* — jeden klip ruchu + jedno zdanie, które go opisuje („a person waves with the right hand”).
- *koder tekstu (text encoder)* — gotowa sieć językowa, która zamienia zdanie w wektor liczb (tzw. *osadzenie, embedding*); zdania o podobnym sensie dostają podobne wektory.
- *tokenizer ruchu* — sieć, która ściska kawałek ruchu (np. 4 klatki) do krótkiego wektora/„słowa ruchu”; *VQ-VAE* robi z tego słownik dyskretnych kodów, *FSQ* to prostszy wariant kwantyzacji, *autoenkoder/VAE* — wersja ciągła.
- *dyfuzja* — model uczy się zamieniać szum w ruch krok po kroku („odszumianie”); *modele maskowe* (MoMask) zamiast tego zgadują zakryte „słowa ruchu”, jak w BERT.
- *classifier-free guidance (CFG)* — sztuczka: w treningu czasem ukrywa się tekst, żeby model umiał też ruch „bez polecenia”; przy generowaniu przesuwa się wynik w stronę „z poleceniem” i dalej od „bez polecenia”, co wzmacnia posłuszeństwo wobec tekstu.
- *R-precision* — miara „czy ruch pasuje do opisu”: osobny model-sędzia sprawdza, czy prawdziwy opis jest w top-3 spośród kilku/kilku tysięcy kandydatów. *FID* — jak bardzo rozkład wygenerowanych ruchów przypomina rozkład prawdziwych (niżej = lepiej).
- *autoregresyjny* — generuje ruch kawałkami, każdy kolejny na podstawie poprzednich (strumień, można zmieniać polecenie w trakcie).

---

## 1. Skąd biorą się dane: kto opisuje ruch słowami i ile tego jest

### Takeaway
Znaczenie słów bierze się wyłącznie z par „klip ruchu ↔ zdanie napisane przez człowieka”. Publiczny standard (HumanML3D) to ~28,6 h ruchu i ~45 tys. zdań od pracowników Amazon Mechanical Turk; ARDY korzysta z ~25 razy większego, komercyjnego zbioru Bones Rigplay (~700 h, >150 aktorów), w którym ludzie opisali część klipów, resztę etykiet rozpropagowano automatycznie, a LLM dopisał parafrazy.

### Cited Findings
- **HumanML3D**: 14 616 ruchów, 44 970 opisów, 5 371 różnych słów, łącznie 28,59 h; średnio 7,1 s na klip i 12 słów na opis; każdy klip ma 3–4 jednozdaniowe opisy z Amazon Mechanical Turk; 20 kl./s, klipy 2–10 s [PEŁNY] — [HumanML3D README](https://raw.githubusercontent.com/EricGuo5513/HumanML3D/main/README.md)
- Ruchy HumanML3D pochodzą ze zbiorów AMASS i HumanAct12; zbiór podwaja się przez lustrzane odbicie ruchu i podmianę słów („left”→„right”, „clockwise”→„counterclockwise”); annotator mógł opisać tylko fragment zbyt złożonego ruchu (znaczniki czasu początku/końca) [PEŁNY] — [HumanML3D README](https://raw.githubusercontent.com/EricGuo5513/HumanML3D/main/README.md)
- Starszy KIT-ML: 3 911 ruchów i 6 278 opisów [PEŁNY] — [HumanML3D README](https://raw.githubusercontent.com/EricGuo5513/HumanML3D/main/README.md)
- **Bones Rigplay** (w pracy ARDY): ~700 h studyjnego mocapu z opisami tekstowymi, >150 uczestników, „tysiące odrębnych zachowań”, każde w wykonaniu wielu aktorów i wielu ujęć; kategorie: chodzenie/bieganie, czynności codzienne, gesty, walka, w różnych stylach; klipy surowe 1–180 s, przycięte do ≤10 s, 20 kl./s, szkielet 27 stawów [PEŁNY] — [ARDY, sek. 5.1](https://arxiv.org/html/2607.08741v1)
- „Aby poprawić uogólnianie, używamy LLM do generowania różnorodnych parafraz oryginalnych etykiet” [PEŁNY] — [ARDY, sek. 5.1](https://arxiv.org/html/2607.08741v1); karta modelu: 630 h w treningu, tekst „poniżej miliarda tokenów”, etykiety „hybrydowe: automatyczne/ludzkie” [PEŁNY] — [karta HF ARDY-Core](https://huggingface.co/nvidia/ARDY-Core-RP-20FPS-Horizon40)
- Publiczny podzbiór **BONES-SEED** (288 h): 142 220 ruchów, 352 703 opisanych odcinków czasu; tylko 37 943 unikalne opisy odcinków napisali ludzie, 314 760 przeniesiono automatycznie z ruchów tej samej kategorii (dopasowanie w czasie metodą DTW). Procedura: ludzie opisują podzbiór → etykiety propagowane do reszty klipów tego samego typu akcji [PEŁNY] — [SEED-Timeline-Annotations](https://huggingface.co/datasets/nvidia/SEED-Timeline-Annotations); 288 h SEED vs 700 h pełnego Rigplay [PEŁNY] — [Kimodo README](https://raw.githubusercontent.com/nv-tlabs/kimodo/main/README.md)

### Inferences
- [WNIOSEK] „Rozumienie” słowa jest dokładnie tak bogate jak różnorodność par: jeśli w danych jest 50 aktorów machających na 50 sposobów i opisy „waves”, „waving hello”, „greets by waving”, model kojarzy ten obszar znaczeń z tym obszarem ruchów. Słowa, których nikt nie użył do opisu żadnego klipu, model zna tylko „z drugiej ręki” — przez podobieństwo w koderze tekstu (sekcja 4).
- [WNIOSEK] Propagacja etykiet w SEED znaczy, że wiele klipów ma *identyczny* opis — stąd w teście „Repetition” (sekcja 5) teksty były już widziane w treningu.

### Gaps
- Dokładna procedura opisywania pełnego Rigplay (ilu annotatorów, czy po angielsku, ile parafraz LLM na klip, który LLM) — NIE ZNALAZŁEM (strona bones.studio niedostępna; praca podaje tylko jedno zdanie).
- Rozbieżność 700 h (praca, Kimodo) vs 630 h (karta) wyjaśnia się podziałem 630 h trening + 70 h test (karta) — zgodne z ~315 tys./35 tys. klipów (praca).

---

## 2. Przepis treningowy ARDY — krok po kroku, z liczbami

### Takeaway
Trzy klocki: (1) gotowy, zamrożony koder tekstu LLM2Vec zbudowany na Llama-3-8B-Instruct; (2) tokenizer ruchu trenowany osobno: 4 mln kroków na 1× A100 80 GB; (3) dwuetapowy transformer dyfuzyjny (~156–157 mln parametrów): 1 mln kroków, batch 512, na 4× A100 80 GB. Liczby z polecenia potwierdzone w pracy.

### Cited Findings
- Koder tekstu: „For text encoding, we use LLM2Vec … an embedding model trained on top of Llama-3-8B-Instruct” [PEŁNY] — [ARDY, sek. 3.5](https://arxiv.org/html/2607.08741v1); wymaga dostępu do bramkowanego repo Llama 3; ~14 GB VRAM w bfloat16 (możliwy tryb CPU) [PEŁNY] — [ARDY GitHub README](https://github.com/nv-tlabs/ardy)
- LLM2Vec = przerobienie modelu-dekodera (LLM) na koder: atencja dwukierunkowa + „maskowane przewidywanie następnego tokenu” + nienadzorowane uczenie kontrastowe; oceniany na **angielskich** zadaniach [ABS] — [LLM2Vec, arXiv 2404.05961](https://arxiv.org/abs/2404.05961)
- Parametry: 192 mln = odszumiacz 157 mln + tokenizer 36 mln, „text encoder not included” [PEŁNY] — [karta HF](https://huggingface.co/nvidia/ARDY-Core-RP-20FPS-Horizon40)
- Tokenizer: koder i dekoder = transformery 8 warstw, wymiar 512, uwaga przyczynowa; łata 4 klatki; klipy 1–10 s; strata rekonstrukcji + kara za ślizganie stóp (waga 0,01); porównane warianty: autoenkoder, VAE, FSQ (domyślnie 64 poziomy × 128 wymiarów); AdamAtan2, **4 mln kroków, batch 128, 1× NVIDIA A100-SXM4-80GB** [PEŁNY] — [ARDY, sek. 3.5 i 5.3](https://arxiv.org/html/2607.08741v1)
- Odszumiacz: osobny transformer dla toru miednicy („root”) i dla reszty ciała, każdy 8 warstw, 8 głów, wymiar 1024; DDPM; straty: na tokenach (smooth L1), na zdekodowanym ciele, „celu” (trafienie w ograniczenia) i zgodności z kinematyką prostą; brak dropoutu; losowy obrót wokół osi pionowej; **batch 512, 4× A100-SXM4-80GB, 1 mln kroków**; 10 kroków dyfuzji domyślnie, 4 kroki „akceptowalne” [PEŁNY] — [ARDY, sek. 3.5](https://arxiv.org/html/2607.08741v1)
- CFG: „we randomly drop the text prompts and spatial constraints with a 10% probability” [PEŁNY] — [ARDY, sek. 3.5](https://arxiv.org/html/2607.08741v1)
- Ograniczenia w treningu losowane z prawdziwego ruchu (punkty i trajektorie 2D miednicy, pozy całego ciała, bloki póz, punkty dłoni/stóp, kontakty stóp) — model uczy się jednocześnie „co” (tekst) i „gdzie/kiedy” (ograniczenia) [PEŁNY] — [ARDY, sek. 3.5](https://arxiv.org/html/2607.08741v1)
- Inferencja: okno 40 klatek (2 s przy 20 kl./s); średnio 33 ms (4 kroki) / 63 ms (10 kroków) na RTX 4090; historia i przyszłe ograniczenia do 8 s [PEŁNY] — [ARDY, sek. 4](https://arxiv.org/html/2607.08741v1)
- Krótkie okno psuje rozumienie tekstu: przy oknie 4 klatek „model często nie reaguje na polecenia tekstowe”; dłuższe okno konsekwentnie poprawia FID i R-precision [PEŁNY] — [ARDY, sek. 5.3](https://arxiv.org/html/2607.08741v1)
- Warianty: szkielet „Core” (27 stawów, 20 kl./s), Unitree G1 (34 stawy, 25 kl./s), od 15.10.2026 także SOMA (30 kl./s, okno 60) [PEŁNY] — [ARDY GitHub README](https://github.com/nv-tlabs/ardy)

### Inferences
- [WNIOSEK] Rachunek mocy: 4 GPU × 1 mln kroków dla odszumiacza + 1 GPU × 4 mln kroków dla tokenizera — to skala „jedno laboratorium, kilka dni–tygodni na A100”, nie skala dużych modeli językowych. Najdroższy element „rozumienia języka” (Llama-3-8B) **nie był trenowany** — przyszedł gotowy.
- [WNIOSEK] Wartości skali CFG użytej w ARDY nie podano w pracy; siostrzany Kimodo pozwala ustawić osobne wagi CFG dla tekstu i dla ograniczeń [PEŁNY] — [Kimodo README](https://raw.githubusercontent.com/nv-tlabs/kimodo/main/README.md).

### Gaps
- Łączny czas treningu w godzinach GPU dla ARDY — NIE ZNALAZŁEM (podano tylko kroki i liczbę GPU).
- Skala CFG ARDY przy generowaniu — NIE ZNALAZŁEM.

---

## 3. Rodzina modeli: kto czym czyta tekst, jak koduje ruch i ile go to kosztowało

### Takeaway
Linia rozwoju: MDM/MotionDiffuse (2022, dyfuzja na surowych pozach + CLIP) → T2M-GPT/MoMask/MotionGPT (słownik „słów ruchu” z VQ-VAE + transformer, CLIP lub T5) → MotionLCM/CAMDM/DiP (szybkie, kilka kroków, czas rzeczywisty) → ARDY (autoregresyjna dyfuzja w przestrzeni ukrytej + LLM2Vec + ~700 h danych). Koder tekstu zmieniał się od CLIP (uczonego na parach obraz–tekst) przez DistilBERT i T5 do osadzeń z LLM. Prawie wszystkie stosują CFG z 10% wyrzucania tekstu.

### Cited Findings
| Model | Ruch reprezentowany jako | Koder tekstu | Trening (dane, sprzęt, kroki) | Źródło |
|---|---|---|---|---|
| **MDM** (2022) | surowe pozy, dyfuzja (1000 kroków), transformer | zamrożony **CLIP ViT-B/32** | HumanML3D; **1× RTX 2080 Ti, ~3 dni**, batch 64, 500 tys. kroków; CFG: tekst usuwany w 10% próbek, skala s=2,5 | [PEŁNY] [arXiv 2209.14916](https://arxiv.org/abs/2209.14916) |
| **MotionDiffuse** (2022) | surowe pozy, dyfuzja 1000 kroków | CLIP ViT-B/32 + 4 dodatkowe warstwy transformera | **8× V100**, batch 1024, 100 tys. iteracji (HumanML3D); bez wstępnie wytrenowanego CLIP „poważny spadek wyników” | [PEŁNY] [arXiv 2208.15001](https://arxiv.org/abs/2208.15001) |
| **T2M-GPT** (2023) | VQ-VAE (dyskretne kody) + GPT | (nie sprawdzałem w pełnym tekście) | FID 0,116 vs 0,630 MotionDiffuse; autorzy: „rozmiar zbioru jest ograniczeniem” | [ABS] [arXiv 2301.06052](https://arxiv.org/abs/2301.06052) |
| **MoMask** (2023) | resztkowy VQ (6 warstw, słownik 512×512) + transformer maskowy (6 warstw, 384) | **CLIP** | batch 512 (VQ) / 64 (transformer); CFG: 10% bez warunku, skala 4 i 5; 10 iteracji odsłaniania; HumanML3D: FID 0,045, R-precision top-3 0,807 | [PEŁNY] [arXiv 2312.00063](https://arxiv.org/abs/2312.00063) |
| **MotionGPT** (2023) | VQ (512×512) — ruch jako „język obcy” | **T5** (12+12 warstw, d=768) — wspólny model dla tekstu i ruchu | tokenizer 150 tys. it., pre-trening 300 tys. + strojenie instrukcjami 300 tys.; **8× V100** | [PEŁNY] [arXiv 2306.14795](https://arxiv.org/abs/2306.14795) |
| **MotionLCM** (2024) | ukryta przestrzeń (z MLD), destylacja do 1–kilku kroków + ControlNet | (dziedziczy z MLD; nie sprawdzałem) | 96 tys. it. batch 256 + ControlNet 192 tys. it.; **1× RTX 4090**; ~30 ms na ruch | [PEŁNY] [arXiv 2404.19759](https://arxiv.org/abs/2404.19759) |
| **CAMDM** (2024) | autoregresyjna dyfuzja, krótkie okno | **brak wolnego tekstu** — etykiety stylu, prędkość, kierunek, trajektoria; CFG na historii ruchu | sterowanie postacią w czasie rzeczywistym | [PEŁNY] [arXiv 2404.15121](https://arxiv.org/abs/2404.15121) |
| **DiP** (w CLoSD, 2024) | autoregresyjna dyfuzja: 20 klatek historii → 40 nowych, 10 kroków | zamrożony **DistilBERT** | HumanML3D, framework MDM, 600 tys. kroków na **1× RTX 3090** (użyty checkpoint 200 tys.); 3 500 kl./s; CFG 7,5 / 2,5 / 5 | [PEŁNY] [arXiv 2410.03441](https://arxiv.org/abs/2410.03441) |
| **TMR** (2023, sędzia/wyszukiwarka) | koder ruchu + koder tekstu w jednej przestrzeni (kontrastowo) | DistilBERT na wejściu; MPNet do filtrowania „fałszywych negatywów” | mediana rangi 54 → 19 | [PEŁNY] [arXiv 2305.00976](https://arxiv.org/abs/2305.00976) |
| **ARDY** (2026) | hybryda: jawny tor miednicy + ukryte tokeny ciała (łata 4 klatki), autoregresyjna dyfuzja 4–10 kroków | **LLM2Vec / Llama-3-8B-Instruct** | ~630 h Rigplay; tokenizer 4 mln kroków 1× A100; odszumiacz 1 mln kroków 4× A100 | [PEŁNY] [arXiv 2607.08741](https://arxiv.org/html/2607.08741v1) |

- W CLoSD tor ruchu z DiP śledzi w symulatorze fizyki osobna polityka RL (PHC): 62 tys. epok PPO + 4 tys. epok dostrajania w pętli, 3 072 równoległe środowiska na 1× A100 (Isaac Gym) [PEŁNY] — [CLoSD, sek. 5.1](https://arxiv.org/html/2410.03441v1)
- Kimodo (siostrzany model NVIDIA, dyfuzja offline) trenowany na tych samych 700 h; ~17 GB VRAM „głównie przez model osadzeń tekstu” [PEŁNY] — [Kimodo README](https://raw.githubusercontent.com/nv-tlabs/kimodo/main/README.md)

### Inferences
- [WNIOSEK] Najtańszy działający punkt odniesienia to MDM/DiP: ~28 h danych, jedna karta klasy konsumenckiej (2080 Ti / 3090), kilka dni. To skala osiągalna dla małego projektu, jeśli ma się pary „ruch ↔ zdanie”.
- [WNIOSEK] Trend: coraz większy, gotowy koder tekstu (CLIP → DistilBERT/T5 → Llama-3 8 mld przez LLM2Vec) przy względnie małej sieci ruchu (~150 mln). „Znajomość języka” kupuje się gotową, a dane ruchu trzeba zebrać samemu.

### Gaps
- Koder tekstu T2M-GPT i MotionLCM — nie zweryfikowałem w pełnym tekście.
- Sprzęt i czas treningu MoMask — NIE ZNALAZŁEM w przeczytanym tekście.

---

## 4. Skąd model wie, że „wave” to machanie (mechanizm)

### Takeaway
Nie ma tu żadnej „definicji” machania. Są trzy rzeczy: (1) setki/tysiące przykładów, w których zdanie z „wave” stoi obok klipu z machaniem; (2) gotowy koder tekstu, który daje zdaniom o podobnym sensie podobne wektory („wave hello” ≈ „waves his hand”); (3) trening „odszumiania” uwarunkowany tym wektorem, plus CFG, które przy generowaniu wzmacnia różnicę między „ruch dla tego zdania” a „dowolny ruch”.

### Cited Findings
- Warunkowanie: MDM koduje polecenie przez CLIP do wektora c i uczy się zarówno p(ruch | c), jak i p(ruch) — w 10% próbek c = ∅; przy generowaniu: G_s = G(∅) + s·(G(c) − G(∅)); skala s reguluje kompromis „różnorodność vs wierność opisowi”, optimum ~2,5 na HumanML3D [PEŁNY] — [MDM, sek. 4 i rys. 4b](https://arxiv.org/abs/2209.14916)
- ARDY robi to samo: 10% losowego wyrzucania tekstu i ograniczeń w treningu, żeby umożliwić CFG [PEŁNY] — [ARDY, sek. 3.5](https://arxiv.org/html/2607.08741v1)
- Wartość gotowego kodera: MotionDiffuse bez wstępnie wytrenowanego CLIP — „poważny spadek wyników, co pokazuje konieczność wytrenowanego modelu językowego” [PEŁNY] — [MotionDiffuse, Tab. 3](https://arxiv.org/abs/2208.15001)
- Dlaczego zwykły koder językowy nie wystarcza do *rozróżniania* ruchów: opisy ruchów są do siebie bardzo podobne — średnie podobieństwo kosinusowe między opisami z KIT wynosi 0,71 wobec 0,56 dla losowych podpisów obrazów (LAION); te same ruchy mają różne opisy („person walks”/„human walks”), a podobne teksty — różne ruchy („walk backwards”/„walk forwards”) [PEŁNY] — [TMR, sek. 1](https://arxiv.org/abs/2305.00976)
- Rozwiązanie TMR: uczenie kontrastowe (InfoNCE) — w partii N par każdy ruch ma być bliżej swojego opisu niż N−1 cudzych; pary o bardzo podobnych tekstach (wg MPNet, powyżej progu) usuwa się z negatywów, by nie karać „walks” vs „walking” [PEŁNY] — [TMR, sek. 3.2–3.3](https://arxiv.org/abs/2305.00976)
- ARDY nie używa TMR do generowania, ale używa sędziego opartego na TMR (trenowanego na Rigplay) do mierzenia, czy ruch pasuje do tekstu [PEŁNY] — [ARDY, sek. 5.1](https://arxiv.org/html/2607.08741v1)

### Inferences
- [WNIOSEK] „Rozumienie” = statystyczne skojarzenie obszaru w przestrzeni znaczeń zdań z obszarem w przestrzeni ruchów. Model nie wie, *po co* się macha ani że to powitanie — wie, że po zdaniach z tej okolicy znaczeniowej odszumianie ma iść w stronę ruchów ręki w górze z oscylacją, bo tak było w danych.
- [WNIOSEK] Parafrazy LLM w Rigplay mają nauczyć model, że różne sformułowania tego samego mają dać ten sam ruch — czyli „rozciągnąć” etykietę na sąsiadujące zdania, zanim użytkownik ich użyje.
- [WNIOSEK] Polskie „pomachaj”: LLM2Vec oceniano na angielskim, a opisy w pracach są angielskie; NIE ZNALAZŁEM testu ARDY z poleceniami po polsku. Bezpiecznie: najpierw przetłumaczyć polecenie na angielskie zdanie w stylu danych („A person waves with the right hand.”).

### Gaps
- Skala CFG w ARDY i wpływ CFG na rozumienie tekstu w ARDY — NIE ZNALAZŁEM.
- Czy ARDY rozumie polecenia nieangielskie — NIE ZNALAZŁEM.

---

## 5. Polecenia nigdy niewidziane w treningu: ile model traci (liczby)

### Takeaway
ARDY jest mierzony na kategoriach ruchu, których *w ogóle* nie było w treningu. Na tym teście dopasowanie ruchu do tekstu (top-3 R-precision) wynosi 65,47% wobec 76,56% dla prawdziwych nagrań — model osiąga ~86% „sufitu” wyznaczonego przez prawdziwe dane. W nowszym benchmarku (SOMA) 77,86% vs 88,55% dla nowych kategorii. Czyli uogólnia, ale wyraźnie gorzej niż prawdziwy ruch.

### Cited Findings
- Podział Rigplay: klipy grupowane wg typu akcji (np. „eating_apple_right”), grupy rozłączne między treningiem a testem (~90/10) → „test zawiera kategorie ruchu w całości niewidziane w treningu” [PEŁNY] — [ARDY, sek. 5.1](https://arxiv.org/html/2607.08741v1)
- Wyniki (tylko tekst, test z niewidzianymi kategoriami, R-precision top-3 liczona na ~5 tys. próbek): **prawdziwe dane 76,56%**, **ARDY 65,47%**, FID 0,027; wariant z jawną reprezentacją (bez tokenizera) 53,90% [PEŁNY] — [ARDY, Tab. 2](https://arxiv.org/html/2607.08741v1)
- Benchmark Kimodo/BONES-SEED, dwa testy: „Content” = nowe treści (np. niewidziane kategorie akcji); „Repetition” = kategorie znane, ale klipy odłożone, przy czym **teksty poleceń były już widziane w treningu** [PEŁNY] — [Kimodo benchmark results](https://raw.githubusercontent.com/nv-tlabs/kimodo/main/docs/source/benchmark/results.md)
- ARDY-SOMA-RP-30FPS-Horizon60 (R@3, „Overview”): Content **77,86** vs prawda 88,55; Repetition **80,50** vs prawda 93,91. Kimodo-SOMA-RP-ArdyRep-v1.2: 82,12 / 85,76 [PEŁNY] — [ARDY GitHub README, „Text-Following Evaluation”](https://github.com/nv-tlabs/ardy)
- Kimodo trenowany tylko na publicznym SEED: Content 81,13 vs 89,09; Repetition 91,05 vs 94,03 [PEŁNY] — [Kimodo benchmark results](https://raw.githubusercontent.com/nv-tlabs/kimodo/main/docs/source/benchmark/results.md)
- Uogólnianie wyszukiwania przez podobieństwo: TMR na zapytanie „Someone is swimming” (dokładnie takiego zdania nie było, ale słowo „swim” było) znajduje ruchy pływania w top-3, a dwa kolejne to „ciało równolegle do ziemi”; „handstand” → top-1 poprawny, dalej „cartwheel” (podobna poza) [PEŁNY] — [TMR, rys. 3](https://arxiv.org/abs/2305.00976)

### Inferences
- [WNIOSEK] Uogólnianie działa „po sąsiedzku”: nowe polecenie trafia w pobliże znanych zdań w przestrzeni kodera tekstu i dostaje ruch z pobliża znanych ruchów. Im dalej od wszystkiego, co było w danych, tym bardziej wynik to „najbliższy znany ruch” albo mieszanka.
- [WNIOSEK] Różnica Content vs Repetition dla Kimodo (8 pkt vs 3 pkt straty do prawdy) pokazuje koszt nowości; dla ARDY-SOMA ta różnica w tej tabeli nie wychodzi (10,7 vs 13,4 pkt) — wyniki nie dają prostego obrazu i nie należy z nich wyciągać mocnych wniosków.

### Gaps
- Wyniki dla pojedynczych rzadkich czasowników (np. „wave” vs „juggle”) — NIE ZNALAZŁEM; publikowane są tylko średnie.

---

## 6. Metryki (R-precision, FID) i dlaczego „się nasyciły”

### Takeaway
Na HumanML3D najlepsze modele mają wyższą R-precision niż prawdziwe nagrania (MoMask 0,807 vs prawdziwe 0,797; MaskControl 0,760 vs 0,739 w tabeli ARDY) — znak, że miara mierzy „czy ruch trafia w to, co rozpoznaje sędzia”, a nie „czy jest prawdziwy i dobry”. ARDY dlatego przeszedł na większy zbiór, mocniejszego sędziego (TMR na Rigplay) i trudniejszy test (wybór spośród ~5 tys. opisów zamiast 32).

### Cited Findings
- R-precision w standardzie HumanML3D liczona w partiach po 32 opisy; ARDY liczy ją na ~5 tys. unikalnych próbek, co „znacząco zwiększa trudność” [PEŁNY] — [ARDY, sek. 5.1](https://arxiv.org/html/2607.08741v1)
- HumanML3D jest „nasycony, na co wskazują metody osiągające wyższą R-precision niż prawdziwe dane” [PEŁNY] — [ARDY, sek. 5.1](https://arxiv.org/html/2607.08741v1)
- MoMask: top-3 R-precision **0,807**, FID 0,045 [PEŁNY] — [MoMask, Tab. 1](https://arxiv.org/abs/2312.00063); prawdziwe ruchy w tym samym protokole: top-3 **0,797** [PEŁNY] — [MotionGPT, tabela porównania text-to-motion na HumanML3D, wiersz „Real”](https://arxiv.org/abs/2306.14795)
- Tabela ARDY (HumanML3D, z celami dla stawów): prawdziwe dane 0,739 / 0,732 (dwa retargetingi), MaskControl **0,760**, ARDY 0,729 [PEŁNY] — [ARDY, Tab. 4](https://arxiv.org/html/2607.08741v1)
- Autoregresyjnie: ARDY 0,690 / 0,684 (cel w oknie / poza oknem) vs DiP 0,609 / 0,599; prawdziwe dane 0,711; w badaniu z ludźmi (240 porównań) ARDY wybierany w 65,8% (jakość) i 67,5% (zgodność z opisem), DiP 9,2% (jakość) [PEŁNY] — [ARDY, Tab. 5–6](https://arxiv.org/html/2607.08741v1)
- Już w 2022 MDM był preferowany przez ludzi nad prawdziwym ruchem w 42,3% przypadków (KIT) [PEŁNY] — [MDM, rys. 4a](https://arxiv.org/abs/2209.14916)
- Metryki statystyczne mogą być dobre przy błędach typu ślizganie stóp, „pływanie” nad podłogą, przenikanie ciała [PEŁNY, fragment] — [T2MBench, sek. 2](https://arxiv.org/html/2602.13751)
- Karta ARDY wymienia metryki: dokładność ograniczeń, jakość (ślizganie stóp, FID, podobieństwo w przestrzeni ukrytej), posłuszeństwo tekstowi (R-precision) [PEŁNY] — [karta HF](https://huggingface.co/nvidia/ARDY-Core-RP-20FPS-Horizon40)

### Inferences
- [WNIOSEK] R-precision i FID mierzą zgodność z gustem *innej sieci* uczonej na tych samych danych. Dobre wyniki nie dowodzą rozumienia języka poza zakresem danych — stąd potrzeba testów na nowych kategoriach (sekcja 5) i ocen ludzkich.

### Gaps
- Brak publicznych wyników ARDY na benchmarku OOD typu T2MBench — NIE ZNALAZŁEM.

---

## 7. Typowe porażki: rzadkie czasowniki, złożone polecenia, „latanie”

### Takeaway
Źródła potwierdzają: model nie zawsze słucha tekstu, zna tylko typy ruchów z danych (najlepiej: chodzenie, gesty, walka, taniec, czynności codzienne), nie zrobi ruchów kreskówkowych ani niefizycznych, a modele tekst→ruch ogólnie słabo radzą sobie z poleceniami spoza rozkładu danych. Konkretnego twierdzenia, że „flying” zapada się w najbliższy znany ruch, nie znalazłem w źródle pierwotnym — ale jest zgodne z kartą ARDY i z mechanizmem z sekcji 5.

### Cited Findings
- Karta ARDY: „ruch nie zawsze podąża za poleceniem tekstowym, a model nie wie, jak wykonać pewne typy akcji (najlepszy w lokomocji, gestach, walce, tańcu i czynnościach codziennych)… nie może tworzyć ruchów kreskówkowych ani fizycznie nieprawdopodobnych… nie jest świadomy obiektów w scenie” [PEŁNY] — [karta HF](https://huggingface.co/nvidia/ARDY-Core-RP-20FPS-Horizon40)
- ARDY jest „czysto kinematyczny”: bez fizyki, możliwe ślizganie stóp i drgania [PEŁNY] — [ARDY, sek. 7](https://arxiv.org/html/2607.08741v1)
- T2MBench (2026): 1 025 poleceń spoza rozkładu, 4 kategorie (Dynamics, Complexity, Interaction, Accuracy), 14 modeli; „większość modeli nie osiąga dobrych wyników w ocenie dokładności szczegółów” [ABS] — [arXiv 2602.13751](https://arxiv.org/abs/2602.13751)
- RMD (2024): generowanie ruchu „ograniczone różnorodnością i skalą zbiorów”, słabe na danych OOD; poprawa przez wyszukiwanie ruchów z bazy i składanie części ciała z pomocą LLM, bez treningu [ABS] — [arXiv 2412.04343](https://arxiv.org/abs/2412.04343)
- Badanie międzyzbiorowe: istnieją uprzedzenia zbiorów (HumanML3D, KIT, BABEL); augmentacje tekstu „częściowo zmniejszają lukę, ale ona zostaje” [ABS] — [arXiv 2405.16909](https://arxiv.org/abs/2405.16909)
- TMR: dane ruch–tekst są „skrajnie małe” (np. 23 tys. ruchów w HumanML3D vs 400 mln obrazów w zbiorach obraz–tekst), więc uogólnianie na ruchy „z życia” jest ograniczone [PEŁNY] — [TMR, sek. 4.6](https://arxiv.org/abs/2305.00976); T2M-GPT: „rozmiar zbioru jest ograniczeniem” [ABS] — [arXiv 2301.06052](https://arxiv.org/abs/2301.06052)
- Złożone/sekwencyjne polecenia: MotionDiffuse deklaruje sterowanie częściami ciała i zmienne w czasie polecenia [ABS] — [arXiv 2208.15001](https://arxiv.org/abs/2208.15001); ARDY przyjmuje zmianę polecenia w locie (oś czasu poleceń w demie) [PEŁNY] — [ARDY, sek. 4](https://arxiv.org/html/2607.08741v1)

### Inferences
- [WNIOSEK] „Fly like a bird”: ludzie w mocapie nie latają, więc zdanie trafi w pobliże „arms spread / flapping / running” i model wygeneruje coś z tej okolicy (np. machanie rozpostartymi rękami podczas biegu) — nigdy oderwanie od ziemi, bo karta wprost wyklucza ruchy niefizyczne. To przewidywanie, nie wynik testu.
- [WNIOSEK] Polecenia złożone („pomachaj lewą ręką, potem obróć się o 180°”) w ARDY najpewniej trzeba podawać jako dwa kolejne polecenia na osi czasu + ewentualnie ograniczenie kierunku, zamiast jednego długiego zdania.

### Gaps
- Pierwotne źródło twierdzenia o „flying” (wg zlecenia: twierdzenie osób trzecich) — NIE ZNALAZŁEM; x.com, YouTube i HN niedostępne.
- Liczby dla złożonych poleceń w ARDY — NIE ZNALAZŁEM.

---

## 8. Czy ARDY widzi otoczenie? I jak powstają dema z „przeszkodami”

### Takeaway
Nie widzi. Wejścia ARDY to tekst, ograniczenia kinematyczne (punkty/ścieżki miednicy, pozy kluczowe, pozycje i obroty pojedynczych stawów) i historia ruchu. Karta: „model nie jest świadomy obiektów w scenie”. Jeśli postać omija przeszkodę lub przeskakuje klocek, to dlatego, że ktoś (człowiek myszką albo osobny program) ustawił punkty trasy/pozy i polecenie „jump” — nie dlatego, że model zobaczył klocek.

### Cited Findings
- Wejścia: „Text, Other: Pose Constraints, History Poses”; historia max 8 s; wyjście: sekwencja póz (przesunięcie miednicy + obroty stawów) max 8 s [PEŁNY] — [karta HF](https://huggingface.co/nvidia/ARDY-Core-RP-20FPS-Horizon40)
- „The model is not aware of objects in the scene around a character.” [PEŁNY] — [karta HF](https://huggingface.co/nvidia/ARDY-Core-RP-20FPS-Horizon40)
- Demo: ścieżka z kliknięć myszy (interpolacja liniowa między punktami + wygładzenie) albo prędkość z klawiatury zamieniana na trajektorię miednicy; ograniczenia widoczne na czerwono w scenie 3D [PEŁNY] — [ARDY, sek. 4.2](https://arxiv.org/html/2607.08741v1)
- Zakładka IO demo ma opcję „Scene – Load a scene file and adjust mesh transform/translation” (wczytanie siatki sceny do podglądu); w opisie integracji modelu do kroku generowania wchodzą tylko osadzenia tekstu i ograniczenia (`motion_mask`/`observed_motion`) [PEŁNY] — [ARDY GitHub README](https://github.com/nv-tlabs/ardy)
- Kontrprzykład z tej samej rodziny — CLoSD: „świadomość otoczenia” pochodzi z symulatora fizyki i polityki RL śledzącej ruch (sprzężenie zwrotne), a cele (np. punkt siedzenia na sofie, obiekt do uderzenia) i przejścia między zadaniami ustala zaprogramowana maszyna stanów; „jumping” to tam styl lokomocji do celu podany tekstem [PEŁNY] — [CLoSD, sek. 4.4 i 5.2](https://arxiv.org/html/2410.03441v1)

### Inferences
- [WNIOSEK] Przeskok nad klockiem w ARDY wymagałby: (a) wykrycia klocka przez coś innego (kamera + detektor albo ręczne ustawienie), (b) zaplanowania punktów trasy i np. pozy kluczowej „stopy nad klockiem” w odpowiedniej chwili, (c) polecenia „A person jumps over an obstacle”. ARDY zrobi z tego płynny, ludzki ruch, ale nie sprawdzi, czy noga zahaczy o klocek, bo klocka nie zna.

### Gaps
- Czy którekolwiek oficjalne demo ARDY pokazuje omijanie przeszkód/przeskakiwanie obiektów i jak je zrobiono — NIE ZNALAZŁEM (strona projektu i filmy niedostępne; w pracy brak takiego przykładu).

---

## 9. Co z tego wynika dla taniego ramienia SO-101 [WNIOSEK — krótko, bez powtarzania wcześniejszej notatki]

### Takeaway
Przepis jest przenośny w zasadzie (pary „ruch ↔ zdanie” + gotowy koder tekstu + mały generator z CFG), ale nie ma gotowych setek godzin opisanych ruchów ramienia; najtańsza wersja to skala MDM/DiP (dziesiątki godzin, jedna karta), a „dostosowanie do otoczenia” musi zapewnić osobny moduł widzenia.

### Cited Findings
- Punkt odniesienia kosztu: MDM — 28,59 h danych HumanML3D, 1× RTX 2080 Ti, ~3 dni [PEŁNY] — [MDM](https://arxiv.org/abs/2209.14916), [HumanML3D README](https://raw.githubusercontent.com/EricGuo5513/HumanML3D/main/README.md); DiP — 1× RTX 3090, 600 tys. kroków [PEŁNY] — [CLoSD](https://arxiv.org/html/2410.03441v1)
- Pretrenowany koder tekstu jest kluczowy (spadek bez CLIP) [PEŁNY] — [MotionDiffuse](https://arxiv.org/abs/2208.15001)

### Inferences
- [WNIOSEK] Dla SO-101 „pomachaj” = sekwencja kątów kilku przegubów ramienia. Zbiór: nagrać przez teleoperację (ramię lidera) np. kilkaset krótkich gestów, każdy opisać 2–3 zdaniami, dopisać parafrazy LLM, koder tekstu zamrożony (np. mały koder zdań lub CLIP), generator dyfuzyjny/flow ~kilka–kilkadziesiąt mln parametrów, CFG z 10% wyrzucania tekstu. Polecenia po polsku tłumaczyć przed kodowaniem albo opisywać dane po polsku i użyć wielojęzycznego kodera.
- [WNIOSEK] Takie ramię „zrozumie” tylko gesty z puli nagrań i ich bliskie warianty; nowe słowa dostaną najbliższy znany gest.
- [WNIOSEK] „Przeskocz klocek” dla ramienia = „omiń klocek”: potrzebna kamera i coś, co zamienia obraz na punkty trasy (detektor + planer albo model wizja-język-akcja), a generator ruchu tylko wypełnia ruch między nimi.

### Gaps
- Gotowy publiczny zbiór „ruch ramienia SO-101 ↔ opis gestu” — nie szukałem w tym wątku (poza zakresem).

---

## 10. Wyjaśnienie prostymi słowami: skąd model wie, że „pomachaj” to pomachaj, i czy ARDY widzi otoczenie

### Takeaway
1. Model nie ma w sobie definicji machania — nauczył się go z setek tysięcy par „nagranie ruchu aktora + zdanie, które ktoś napisał, oglądając to nagranie” (ARDY: ~315 tys. klipów, ~630 h treningu, >150 aktorów).
2. Zdania zamienia na liczby gotowy „czytnik tekstu” zbudowany na dużym modelu językowym (Llama-3-8B, przez LLM2Vec), który już wcześniej nauczył się, że „wave”, „waving hello” i „greets with a hand” znaczą podobnie.
3. Właściwa sieć ruchu (~157 mln parametrów) uczy się zamieniać szum w ruch tak, żeby wynik pasował do tych liczb; trenowano ją 1 mln kroków na 4 kartach A100, a „kompresor ruchu” 4 mln kroków na jednej A100.
4. W 10% przykładów treningowych ukrywa się zdanie, więc model umie też ruch „bez polecenia”; przy generowaniu porównuje „ruch dla tego zdania” z „ruchem dla niczego” i wzmacnia różnicę — to sprawia, że naprawdę macha, a nie np. stoi.
5. LLM dopisał do danych parafrazy opisów, żeby inne sformułowania tego samego polecenia też trafiały w machanie.
6. Na zupełnie nowych kategoriach ruchu (nieobecnych w treningu) ARDY dopasowuje ruch do opisu w 65,5% przypadków wobec 76,6% dla prawdziwych nagrań — czyli uogólnia, ale tylko „po sąsiedzku”: nowe słowo dostaje ruch podobny do znanych.
7. Słowo bez sensownego odpowiednika w danych (np. „lataj”) dostanie najbliższy znany, fizycznie możliwy ruch — karta modelu mówi wprost, że ruchów niefizycznych i kreskówkowych nie zrobi (to przewidywanie zgodne z kartą; pierwotnego testu „flying” nie znalazłem).
8. Po polsku: opisy treningowe i testy czytnika tekstu są angielskie, więc „pomachaj” najbezpieczniej przetłumaczyć na „A person waves” przed podaniem modelowi (testu z poleceniami po polsku nie znalazłem).
9. ARDY nie widzi otoczenia: dostaje tylko tekst, punkty/ścieżki/pozy do trafienia i ostatnie sekundy własnego ruchu; karta modelu: „model nie jest świadomy obiektów w scenie”.
10. Jeśli na filmie postać obchodzi przeszkodę lub nad czymś skacze, to człowiek (myszką) albo osobny program ustawił trasę i pozy, a ARDY tylko wypełnił je płynnym ruchem; oficjalnego dema z przeskakiwaniem przeszkody nie znalazłem.
11. Dla ramienia SO-101 da się powtórzyć ten przepis w małej skali (dziesiątki godzin nagranych i opisanych gestów, jedna karta graficzna, jak MDM), ale do reagowania na klocek przed robotem potrzebna jest kamera i osobny moduł, który z obrazu zrobi punkty trasy.

### Cited Findings
- Punkty 1, 3, 4, 5, 6: [ARDY, sek. 3.5 i 5.1, Tab. 2](https://arxiv.org/html/2607.08741v1); punkt 2: [ARDY, sek. 3.5](https://arxiv.org/html/2607.08741v1), [LLM2Vec](https://arxiv.org/abs/2404.05961); punkty 7, 9: [karta HF](https://huggingface.co/nvidia/ARDY-Core-RP-20FPS-Horizon40); punkt 10: [ARDY, sek. 4.2](https://arxiv.org/html/2607.08741v1); punkt 11: [MDM](https://arxiv.org/abs/2209.14916)

### Inferences
- Punkty 7, 8, 10 (część „jak zrobiono demo”) i 11 to [WNIOSEK] oparte na cytowanych faktach.

### Gaps
- Strona projektu ARDY i filmy (możliwe dema z przeszkodami) — niedostępne stąd; do sprawdzenia ręcznie w przeglądarce.
