# Pożyczanie wag z wielu modeli naraz (Seth Burkart, wątek na X, 2026-12-09)

Źródło: wątek https://x.com/SethBurkart/status/2130560866575847567 (zrzuty ekranu od użytkownika, 2026-12-10). Poziom dowodu: **[WĄTEK]** — brak pracy, kodu i niezależnego powtórzenia (w odpowiedziach ktoś pyta „masz pracę albo bloga?”). Opiera się na „Plato's Key” (Hazy Research, Stanford, 25.11.2026) i „Plato's Imprint” (Nick Vernij, Divergent Labs, 30.11.2026) — obu znam tylko z omówień.

## Jak działa (według wątku)
1. **Wspólna przestrzeń.** ~250 krótkich akapitów przez każdego dawcę raz; stany ukryte na końcach słów (to omija różne tokenizery). Kotwica: końcowa normalizacja modelu odniesienia (środkowe warstwy psują „attention sinks”). Jeden obrót SVD (Procrustes) na dawcę, potem dawcy wyładowani z pamięci.
2. **Bank.** Macierze 2D każdego dawcy rzutowane na kształty nowego modelu — zamrożony bank. Start: całe głowy uwagi i neurony SwiGLU układane obok siebie (nie uśredniane).
3. **Uczenie.** Każda warstwa: `W_i = W_own + g_i·Q_i·Σ_m U_m(Σ_k α_ik · s_out·D_k·s_in)` — własne wagi + ważona mieszanka macierzy dawców (suwaki α, mogą być ujemne), obrót i skala warstwy, rozciąganie osi. „Attention Is All You Need, tylko po wagach zamiast tokenów.”
4. **Składanie.** Wszystko liniowe w wagach → po treningu jedna zwykła macierz, dawcy usunięci, 0 dodatkowych parametrów i opóźnienia („exact match”).

## Liczby z wątku
- Model 15,7M, WikiText-103, 25M tokenów, **to samo ziarno we wszystkich biegach**: perpleksja testowa 36,70 (od zera) / 35,72 (5 dawców) / 35,63 (11 dawców, lr banku ×1/M); 11 dawców ze stałym lr: 40,70 (gorzej — błąd naprawiony skalowaniem lr).
- Model 100,7M: 29,74 wobec 32,55 od zera (−2,81, ok. 9%); ta sama jakość ok. 25% szybciej (czas zegarowy).
- 138,5M na 262M tokenów, 13 dawców: udział Falcon-H1-0.5B (hybryda Mamba-2) 13,75%, pozostali 4–9%.
- Plato's Key (omówienia): obrót + jedna skala, < 5000 faktów, 12 modeli bazowych 1,5–27B; mediana przeniesienia 41% wobec 55% dla własnego klucza.

## Ocena [WNIOSEK]
- **Zysk mały przy małym modelu** (15,7M: −1,07 perpleksji, ok. 3%), **jedno ziarno** — nie wiadomo, czy to ponad szum.
- **Możliwy przeciek:** test na WikiText-103 (Wikipedia), a dawcy byli uczeni na sieci z Wikipedią. Model od zera widział tylko 25M tokenów. Część zysku może być „pamięcią dawców o teście”. Uczciwy test: tekst spoza danych dawców (np. po ich dacie odcięcia).
- **Brak uczciwej klasyki:** porównanie tylko z uczeniem od zera. Brakuje: start z jednego gotowego małego modelu przyciętego do kształtu (np. „weight selection”, Xu i in. 2023), destylacji z dawcy, tego samego budżetu dodatkowych parametrów treningowych bez dawców (czy pomaga bank, czy sama reparametryzacja), atrapy (bank z losowymi macierzami o tych samych widmach).
- **Koszt z góry** w naszej mierze: trening dawców (ogromny, ale już zapłacony i darmowy w użyciu) + przejście 250 akapitów + SVD — trzeba go wpisać, nie pominąć.
- Rozkład udziałów dość płaski (4–14%) — może znaczyć mało wybiórcze mieszanie; „udział” niezdefiniowany.
- Składanie do jednej macierzy jest wiarygodne z konstrukcji (liniowość).

## Co to może dać projektowi
- **Ścieżka modeli językowych od zera** (`reports/Oszczędny trening modeli od zera.md`): bezpośredni kandydat do porównania przy równym czasie — ale tylko z tekstem testowym spoza danych dawców i z kontrolami jak wyżej.
- **Robot, szybka droga (E6/E6b):** analogia — mała sieć 30–100 Hz startuje z wag „pożyczonych” z gotowych modeli widzenia (np. DINOv3-S, Depth Anything V2 Small) i po złożeniu nie jest wolniejsza. Nasza miara: prawdziwe próby do kryterium wobec sieci od zera, wobec destylacji z tych samych modeli i wobec atrapy banku. Na razie BEZ eksperymentu — czekamy na pracę i kod.

## Pytanie użytkownika (2026-12-10): czy pożyczyć wagi z modelu skanów mózgu (UBM, Meta) do sieci robota? [WNIOSEK]
- **Brak wspólnego wejścia.** Obrót liczy się z tych samych danych puszczonych przez obu dawców (u Burkarta: ten sam tekst). UBM czyta sygnały mózgu, sieć robota — kąty stawów i obraz. Para danych musiałaby być „ten sam ruch widziany przez mózg i przez robota” (EEG/ECoG człowieka przy sięganiu + przeniesiona kinematyka) — rzadka i zaszumiona (UBM: jedyny pokaz ciągłego dekodowania ruchu to ECoG, siła chwytu r = 0,65).
- **To, co UBM dzieli ze światem robota, pochodzi z modeli maszynowych.** UBM uczono przewidywać cechy bodźców z DINOv2-L, Llama-3.2-3B i w2v-BERT. Część jego przestrzeni jest więc „echem” DINOv2. Taniej i dokładniej pożyczyć wprost z DINOv2 / DINOv3.
- **To, co w UBM jest naprawdę mózgowe** (struktura sygnałów EEG/MEG/fMRI), nie mówi nic o tarciu, masie ani własnym ciele robota.
- **Gdzie mózg ma sens:** (1) struktura połączeń inspirowana biologią (np. sieci o małej liczbie neuronów wzorowane na C. elegans, sieci ograniczone konektomem muszki — [PAM, niesprawdzone tu]); (2) UBM jako czytnik sygnałów człowieka-nauczyciela (EEG jako sędzia, E8) — odłożone.
- **Jeśli kiedyś test:** bank z UBM wobec banku z DINOv3 wobec atrapy (macierze losowe o tym samym widmie) wobec startu od zera, miara: prawdziwe próby do kryterium. Przewidywanie: UBM ≈ atrapa. Nie teraz (brak kodu Burkarta, większe UBM niewydane).
