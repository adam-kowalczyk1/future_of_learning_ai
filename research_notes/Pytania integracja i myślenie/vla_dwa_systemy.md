# C2. Dwa systemy w robotach: wolny model rozumujący + szybki model działający (dual-system / hierarchical VLA) — stan na 2026-12-05

Wątek C2. Cel: przenieść tezę T26 („dwa modele — jeden pyta/planuje, drugi działa — uczą się współpracy tak ściśle, że zachowują się jak jeden rozwijający się umysł, każdy uczy się, co wysłać drugiemu, zanim ten zapyta”) na roboty i VLA. Tylko literatura; nic nie uruchamiano, nie trenowano, nie symulowano.

Oznaczenia głębokości czytania:
- **[PEŁNY]** = pełny tekst HTML z arxiv.org przepuszczony przez filtr słów kluczowych (abstrakt + akapity o wynikach/ablacjach/ograniczeniach); liczby cytowane z tekstu. Liczby, które są TYLKO na wykresach/tabelach-obrazkach, oznaczam „(tylko na wykresie — nie odczytano)”.
- **[ABS]** = tylko abstrakt.
- **[SNIP]** = tylko skrót z wyszukiwarki (dla stron firmowych: „blog firmy”, bez weryfikacji).
- **[P]** = z pamięci, NIEZWERYFIKOWANE.

Punkt wyjścia z wcześniejszych wątków (nie powtarzam): w LLM pary pytający–rozwiązujący zyskują kilka punktów i zapadają się po ~3 iteracjach; nikt nie porównał pary z jednym modelem tej samej łącznej wielkości i obliczeń z kontrolami „kanał przecięty” i „placebo”; ściśle współtrenowane pary tworzą prywatne konwencje (Hanabi: obcy partner 2,52 vs własny 23,97); w mózgu pętla kora–móżdżek wysyła predykcje przed informacją zwrotną i pomaga tylko przy rzadkiej/opóźnionej informacji zwrotnej (zob. `integracja_dwoch_ucznow.md`, `co_juz_istnieje_pytania_pary_przenoszenie.md`).

---

# Karty źródeł (zapisywane przyrostowo)

## S1. Helix (Figure AI) — blog firmy, 2025-02 — https://figure.ai/news/helix — **[SNIP]**
- Część wolna (System 2, „S2”): VLM, który „distills all semantic task-relevant information into a single continuous latent vector”; wektor jest rzutowany do przestrzeni tokenów S1 i łączony z cechami wizualnymi S1 (skrót z wyszukiwarki strony Figure).
- Część szybka (S1): wizualno-ruchowa polityka, 200 Hz (strona Figure, wg skrótu). S2 działa jako proces w tle, odświeża wspólny wektor; S1 czyta najnowszą obserwację + najświeższy wektor.
- Trening: wspólny — „gradients from S1 flow back into S2” przez ten wektor (wg skrótu strony Figure). Czyli łącze jest UCZONE end-to-end, ale ma stałą (pojedynczy wektor) formę.
- Częstotliwość S2: 7–9 Hz — tylko źródło wtórne [SNIP]; rozmiary 7B (S2) i 80M (S1) — tylko Analytics Vidhya [SNIP], nie potwierdzone na stronie Figure w skrócie.
- Helix 02 (https://figure.ai/news/helix-02, blog firmy, [SNIP]): dochodzi „System 0” 1 kHz (równowaga, koordynacja całego ciała); S1 wysyła cele dla całego ciała. Czyli hierarchia trzech prędkości.
- Ograniczenia: brak publikacji naukowej, brak ablacji łącza, brak porównania z jednym modelem tej samej wielkości. Wszystko z bloga firmy.

## S2. GR00T N1 / N1.5 / N1.6 / N1.7 (NVIDIA) — arXiv 2503.14734 (2025) + strony NVIDIA — **[SNIP]** dla wersji N1.6/N1.7, N1 patrz niżej
- N1 (wg skrótu z pracy): System 2 = VLM, 10 Hz na NVIDIA L40; System 1 = diffusion transformer, akcje 120 Hz w pętli zamkniętej.
- N1.6 (grudzień 2025, strona NVIDIA research + model card HF, [SNIP]): bazowy VLM to wewnętrzny wariant Cosmos-2B; akcje jako „state-relative action chunks”; flow matching transformer.
- N1.7 (strona „LLM info” NVIDIA, datowana sierpień 2026, [SNIP], jedno źródło firmowe, nie potwierdzone): System 2 = Cosmos-Reason2-2B, zamienia obraz+język na „high-level action tokens”; System 1 = 32-warstwowy diffusion transformer. Nie znalazłem „GR00T N2”.
- Ograniczenia: dane firmowe; brak ablacji „dwa systemy vs jeden model równej wielkości”.

## S3. OneTwoVLA: A Unified Vision-Language-Action Model with Adaptive Reasoning — 2025, arXiv 2505.11917 — https://arxiv.org/abs/2505.11917 — **[PEŁNY]**
- Teza autorów: rozdzielone systemy cierpią na „limited mutual understanding of capabilities between systems and latency issues”; System 2 „may produce intermediate contents that System One cannot execute” (powołują Hi Robot).
- Jeden model sam przełącza się między trybem „rozumuj” (w krytycznych momentach: koniec podzadania, wykryty błąd, potrzeba danych od człowieka) a „działaj” (na podstawie ostatniego rozumowania). Treść rozumowania: opis sceny, plan, krótkie podsumowanie historii (postęp), następny krok.
- Wynik: na zadaniach długohoryzontowych lepszy od flat VLA o 30% i od dual-system o 24% (20 prób na zadanie).
- KLUCZOWE dla kontroli: baseline „dual-system” = **Gemini 2.5 Pro** (nietrenowany, promptowany) jako System 2 + π0 fine-tuned na komendy atomowe jako System 1, wywoływany co stały interwał („always reasoning”). Czyli porównanie NIE jest przy równej wielkości (System 2 jest dużo większy i niedostrojony do danych robota) — przewaga może wynikać z dostrojenia, nie z „jedności”.
- Opóźnienie: przykład porażki dual-system — „System Two only alerts that the oil bottle is not grasped after the robot has already reached the pouring pose”, robot w stanie poza rozkładem, odzysk trudny. Dual-system też „frequently loses context during interaction”.
- Ograniczenia: baseline z innym (większym, niedostrojonym) modelem wysokiego poziomu; mało prób (20/zadanie, 10 interakcji); brak przecięcia kanału, brak placebo.

## S4. Fast-in-Slow (FiS-VLA): A Dual-System Foundation Model Unifying Fast Manipulation within Slow Reasoning — 2025, arXiv 2506.01953 — https://arxiv.org/abs/2506.01953 — **[PEŁNY]**
- Architektura: System 1 = ostatnie bloki transformera tego samego VLM (Prismatic), który jako całość jest Systemem 2 („partially sharing parameters”). S2 przetwarza obraz 2D + język → ukryte cechy (latent) warunkujące S1; S1 dostaje dodatkowo chmurę punktów 3D, obrazy, stan robota i generuje akcje dyfuzją.
- Częstotliwość: stosunek S2:S1 = 1:4; 117,7 Hz sterowania na RTX 4090 przy action chunk = 8. Nie uruchamiają dwóch systemów równolegle na dwóch GPU („unlike the implementation in Helix”).
- Trening: wspólny („dual-aware co-training”): dyfuzyjna strata akcji dla S1 + autoregresyjna strata dla S2 (żeby nie zapomniał rozumowania); podczas treningu „asynchronous sampling” — S1 uczy się czytać latent z WCZEŚNIEJSZYCH kroków (trening na nieświeżość).
- Wyniki: +8% (symulacja, RLBench) i +11% (real) średniej skuteczności nad poprzednim SOTA. Ablacje: liczba współdzielonych bloków 1→8 — poprawa, nasycenie przy 2 blokach; stosunek częstotliwości 1:1…1:8 — najlepszy 1:4; usunięcie straty S2 w treningu: 69% → 62%. Uogólnienie na nowe obiekty: spadek 19% (FiS) vs 38% (baseline) na AlphaBot.
- Ograniczenia (autorzy): stałe (statyczne) współdzielenie parametrów i stała częstotliwość współpracy; brak porównania z OSOBNYM System 1 tej samej łącznej wielkości (porównania z innymi modelami — CogACT, π0 itd.).

## S5. LCB: From LLMs to Actions: Latent Codes as Bridges in Hierarchical Robot Control — 2024 (IROS 2024 [P]), arXiv 2405.04798 — https://arxiv.org/abs/2405.04798 — **[PEŁNY]**
- Problem nazwany wprost: „Hierarchical control for robotics has long been plagued by the need to have a well defined interface layer”. Język jako łącze ma wady: nie wszystko da się opisać słowami (np. taniec); fine-tuning end-to-end przez język grozi „domain shift and catastrophic forgetting”.
- Łącze: LLM (LLaVA) generuje tekst + specjalny token <ACT>; osadzenie ostatniej warstwy tego tokena = ukryty cel dla polityki niskiego poziomu (pre-trained LangTable / 3D Diffuser Actor). Trening end-to-end przez latent; osobny token „nie niszczy” zdolności językowych LLM. Pętle LLM i polityki mogą działać asynchronicznie.
- Porównania łącza (Language Table, CALVIN): LangTable sam; + LLaVA frozen (łącze językowe); + GPT-4V (łącze językowe, prompt + Set-of-Marks); + LLaVA fine-tuned na dokładne komendy (łącze językowe); LCB (łącze ukryte). LCB „considerably outperforms baselines that leverage LLMs to sequence low-level skills using pure language as the interface layer” na zadaniach długohoryzontowych i rozumowania; na CALVIN (trening ABC → test D, instrukcje wzbogacone GPT-4) „significantly surpasses all baselines”. Konkretne liczby — w tabelach/wykresach (nie odczytano).
- Uwaga: LLaVA fine-tuned na język działa dobrze, ale „no longer is able to maintain a chat like interface” — czyli dostrojenie łącza językowego niszczy inne zdolności modelu wysokiego poziomu.
- Ograniczenia: tylko symulacja; brak porównania z jednym modelem tej samej wielkości; brak kontroli „latent przecięty/losowy”.

## S6. Hi Robot: Open-Ended Instruction Following with Hierarchical Vision-Language-Action Models — 2025 (ICML 2025 [P]), arXiv 2502.19417 — https://arxiv.org/abs/2502.19417 — **[PEŁNY]**
- Część wolna: VLM (PaliGemma-3B) wydaje komendy atomowe w języku („grasp the cup”) + odpowiedzi słowne do użytkownika. Część szybka: π0 (PaliGemma-3B + flow matching „action expert”). Oba modele „nearly identical architectures”.
- Częstotliwość: niski poziom — action chunks wysoka częstotliwość; wysoki poziom uruchamiany ponownie „when one second has elapsed, or when a new interaction with the user takes place” (~1 Hz).
- Trening: OSOBNO. Wysoki poziom trenowany na danych teleoperacji pociętych na umiejętności 1–3 s + syntetyczne polecenia/wtrącenia wygenerowane dużym VLM. Autorzy: „The training process decouples the high-level and low-level models, and they are not aware of one another’s capabilities except through the training examples. Coupling these two layers more directly, e.g. by allowing the high-level policy to be more aware of how successfully the low-level policy completes each command, would be an exciting direction for future work.” — to jest wprost luka „sygnał zwrotny z dołu do góry”.
- Wyniki: >40% wyższa „instruction accuracy” niż GPT-4o jako wysoki poziom (ten sam niski poziom); lepszy od flat VLA. Ablacja hierarchii: „Flat VLA with synthetic data” (sam niski poziom trenowany na tych samych syntetycznych danych) gorszy — „often reverts to clearing all items or fails to handle partial instructions”. Liczby na wykresach (nie odczytano).
- KLUCZOWE dla kontroli: hierarchia = 2 × 3B (≈2× parametrów i więcej obliczeń w czasie działania) vs flat = 1 × 3B. Porównanie NIE jest przy równej wielkości. Autorzy sami piszą: „the separation of roles at the model level is not fundamental to this design: a natural step for future work is to combine both systems into one model” (co zrobiło π0.5).
- Ograniczenia: prompt engineering przy danych syntetycznych; osobny model wysokiego poziomu na każde zadanie.

## S7. π0.5: a Vision-Language-Action Model with Open-World Generalization — 2025 (Physical Intelligence; CoRL 2025 [P]), arXiv 2504.16054 — https://arxiv.org/abs/2504.16054 — **[PEŁNY]**
- JEDEN model robi oba poziomy: najpierw tekstowe podzadanie („pick up the plate”), potem action chunk warunkowany podzadaniem (flow matching, action expert); sterowanie 50 Hz z action chunking. Wysoki poziom widzi 4 kamery, niski — kamery na nadgarstkach i przednią.
- Trening: pre-training dyskretnymi tokenami (FAST) 280k kroków na mieszance: dane mobilnych manipulatorów, inne roboty, cross-embodiment, przewidywanie podzadań (HL), web data (WD); post-training 80k kroków + verbal instructions (VI — „language demonstrations”: ekspert steruje robotem, wybierając podzadania).
- NAJWAŻNIEJSZA ABLACJA ŁĄCZA (ten sam model = ta sama wielkość): pełny model (jawne HL w czasie działania) najlepszy, lepszy nawet od „human HL” (człowiek-wyrocznia jako wysoki poziom). Drugi: „implicit HL” — BEZ wnioskowania wysokiego poziomu w czasie działania, ale z danymi HL w treningu. Autorzy: „a significant portion of that benefit is already obtained simply by including subtask prediction data in the training mixture”. „no HL” (bez danych HL) — znacznie gorzej. GPT-4 jako wysoki poziom — gorzej. VI (ok. 11% przykładów HL) — krytyczne. Liczby na wykresie Fig. 13 (nie odczytano).
- Interpretacja dla T26: większość zysku z „rozmowy” dwóch poziomów pochodzi z tego, czego model nauczył się, ucząc się przewidywać podzadania (wspólna reprezentacja), a nie z samego przesyłania komunikatu w czasie działania.
- Ograniczenia (autorzy): „in some cases the high-level sub-task inference is easily distracted (e.g., closing and opening a drawer multiple times while putting away items)”; proste polecenia; 10 prób na zadanie.

## S8. RoboDual: Towards Synergistic, Generalized, and Efficient Dual-System for Robotic Manipulation — 2024, arXiv 2410.08001 — https://arxiv.org/abs/2410.08001 — **[PEŁNY]**
- Część wolna („generalist”): OpenVLA 7B; wysyła DWA rodzaje informacji: ukryte reprezentacje (task i action latents, rzutowane liniowo, jako keys/values w cross-attention) + zdyskretyzowane akcje (konkatenowane z zaszumionymi akcjami specjalisty).
- Część szybka („specialist”): DiT 20M parametrów trenowany od zera, warunkowany wyjściem generalisty + własne wejścia (propriocepcja, dodatkowe sensory).
- Częstotliwość: generalista wytwarza jedną akcję, potem 8 szybkich kroków specjalisty (0,035 s); całość 15 Hz na A5000 vs OpenVLA sam 3,9 Hz (sterownik 20 Hz). Autorzy: opóźnienie to „a primary factor contributing to the performance degradation of OpenVLA”.
- Trening: OSOBNO (generalista wstępnie wytrenowany, specjalista dokładany); „does not require end-to-end optimization of decoupled policies”.
- Wyniki: CALVIN ABC→D średnia długość 3,27 → 3,66; +13,2% na 5 kolejnych zadaniach; +26,7% real vs OpenVLA. Quasi-kontrola obliczeń treningu: 20M + 8 GPU-godzin specjalisty daje +17%, a „several days of additional training on the VLA alone” +10%; generalista sam stabilizuje się na 3,27 po ~1400 GPU-h. Ablacje źródeł warunkowania (latent vs dyskretne akcje) — tylko na wykresie Fig. 6a (nie odczytano).
- Ograniczenia: porównanie obliczeń dotyczy treningu, nie wielkości; brak jednego modelu 7B+20M trenowanego tak samo; brak placebo.

## S9. GR00T N1: An Open Foundation Model for Generalist Humanoid Robots — 2025, NVIDIA, arXiv 2503.14734 — https://arxiv.org/abs/2503.14734 — **[PEŁNY]**
- „dual-system compositional architecture, inspired by human cognitive processing (Kahneman, 2011)”. System 2 = VLM Eagle-2, 10 Hz na NVIDIA L40; System 1 = diffusion transformer (DiT, flow matching) z cross-attention do tokenów VLM, akcje „at a higher frequency (120Hz)”.
- Co wysyła część wolna: ukryte osadzenia (embeddings) z ŚRODKOWEJ warstwy LLM — „using middle-layer instead of final-layer LLM embeddings resulted in both faster inference speed and higher downstream policy success rate”; dla GR00T-N1-2B — 12. warstwa. Czyli łącze = ciąg tokenów latentnych, nie język.
- Trening: „Both modules are tightly coupled and jointly trained end-to-end”, ALE: „we keep the language component of the VL backbone frozen and fine-tune the rest of the model” (pre-training i fine-tuning). Więc „wspólny trening” to w praktyce: zamrożony LLM, uczone łącze i System 1 (+ ew. wizja).
- Ograniczenia: brak porównania z jednym modelem bez podziału; brak ablacji „przecięty latent”.

## S10. HAMSTER: Hierarchical Action Models for Open-World Robot Manipulation — 2025 (ICLR 2025 [P]), arXiv 2502.05485 — https://arxiv.org/abs/2502.05485 — **[PEŁNY]**
- Część wolna: VLM VILA-1.5-13B fine-tuned na danych „off-domain” (770k zadań wskazywania punktów z RoboPoint, 320k ścieżek 2D z symulacji RLBench, 110k ścieżek z Bridge/DROID) przewiduje zgrubną ŚCIEŻKĘ 2D końcówki chwytaka w obrazie + stan chwytaka. Część szybka: polityka 3D (RVT-2 / 3D Diffuser Actor) z chmurą punktów i propriocepcją, warunkowana narysowaną ścieżką.
- Częstotliwość: VLM wołany RAZ na początku zadania („The high-level VLM is called once to generate the 2D path”) — praktycznie otwarta pętla na wysokim poziomie.
- Trening: OSOBNO (łącze stałe, czytelne dla człowieka; zaleta: VLM uczy się z danych bez akcji robota).
- Wynik: średnio +20 pkt proc. skuteczności nad OpenVLA (7B) w 7 osiach uogólnienia (= 50% względnie). Gotowe VLM bez fine-tuningu słabo przewidują ścieżki zero-shot.
- Porażki (Appendix E): „Since trajectories are generated at the beginning of a task, significant environmental changes during execution can lead to failure. The model lacks the ability to dynamically adjust the trajectory”; „The low-level action model is not explicitly constrained to strictly follow the predicted trajectory. As a result, it may deviate, interacting with the wrong object” — czyli bezpośrednio odnotowane IGNOROWANIE komunikatu przez niski poziom.
- Kontrola wielkości: 13B + polityka 3D vs OpenVLA 7B — nierówne. Brak placebo (np. losowa ścieżka).

## S11. RT-H: Action Hierarchies Using Language — 2024 (RSS 2024 [P]), arXiv 2403.01823 — https://arxiv.org/abs/2403.01823 — **[PEŁNY]**
- JEDEN model (PaLI-X 55B, jak RT-2) z dwoma zapytaniami: (1) „language motion query” → drobny ruch w języku („move arm forward”, „rotate arm right”); (2) „action query” → tokeny akcji warunkowane zadaniem, obrazem i ruchem językowym. Język ruchów etykietowany automatycznie z propriocepcji.
- Wynik: +15% średnio nad RT-2 (8 zadań, lepiej w 6/8). Korekty człowieka na poziomie ruchów językowych → „near perfect success rates”; dostrajanie na korektach > IWR o 50%. Korekty uczą TYLKO zapytanie wysokiego poziomu (niski poziom już umie wykonać ruch).
- ABLACJE ŁĄCZA (ważne): RT-H-OneHot (te same kategorie ruchu, ale jako etykiety klas zamiast słów) — „drops performance significantly”; RT-H-Cluster (klastry K-means akcji zamiast języka) — „minor drop”; RT-H-Joint (jedno zapytanie zamiast dwóch) — wariant. Wniosek: liczy się nie tylko podział na dwa kroki, ale SEMANTYKA wiadomości (słowa, które wstępnie wytrenowany model rozumie). To najbliższe „placebo-podobnej” kontroli, jaką znalazłem (zachowana informacja kategorii, usunięte znaczenie).
- Ograniczenia: bardzo duży model (55B), ~kilka Hz [P]; jeden model, więc „para” jest wirtualna (dwa zapytania).

## S12. DuoCore-FS: Asynchronous Fast-Slow Vision-Language-Action Policies for Whole-Body Robotic Manipulation — 2025-12, arXiv 2512.20188 — https://arxiv.org/abs/2512.20188 — **[PEŁNY]**
- Część wolna: duży VLM, 1–3 Hz; zapisuje do „bridge buffer” osadzenia instrukcji + „learnable fusion queries” (latent). Część szybka: dyfuzyjna polityka w stylu „Pi0-small”, 25–30 Hz, czyta NAJNOWSZY stan bufora.
- Łącze uczone: „the parameters of the fusion queries are trained through the fast system’s action-generation objective” — czyli zapytania łącza uczą się z potrzeb części szybkiej (gradient z dołu w górę przez łącze).
- Trening: etap 1 — sam VLM; etap 2 — wspólnie end-to-end z „cross-timescale sampling” (część szybka dostaje obserwację przesuniętą w czasie względem części wolnej — symulacja opóźnienia w treningu, żeby usunąć „train–inference mismatch”).
- Krytyka konkurencji: DP-VLA, HiRT, RoboDual, G0-VLA, π0.5 — części działają synchronicznie; FiS-VLA i OpenHelix — asynchronicznie, ale ze stałym stosunkiem; Helix i LCB — koncepcyjnie równoległe, ale bez kodu.
- Wyniki: część wolna sama (DuoCore-FS-slow) 70% vs 20% (baseline [6] = π0) na „pick up the cup” poza rozkładem, ale słabsza na drobnych podzadaniach; język: 42,9% vs 14,3% (π0). Mała liczba prób; brak porównania z jednym modelem tej samej łącznej wielkości.

## S13. Knowledge Insulating Vision-Language-Action Models: Train Fast, Run Fast, Generalize Better — 2025 (Physical Intelligence; NeurIPS 2025 [P]), arXiv 2505.23705 — https://arxiv.org/abs/2505.23705 — **[PEŁNY]**
- Dotyczy DOKŁADNIE pytania „jak ściśle trenować dwie części”: backbone VLM (część „wolna”) i action expert (część „szybka”) w jednym modelu π0/π0.5.
- Wynik negatywny dla ścisłego sprzężenia gradientowego: „naive training with such a randomly initialized action expert harms the models’ ability to follow language commands (presumably due to gradient interference)”. Przykład: π0 „ignores the command and grasps a piece of trash instead”. „Allowing gradients from the action expert to the backbone (joint-training or π0) harms language following.”
- Rozwiązanie: stop-gradient z action expert do backbone; backbone uczy się na dyskretnych akcjach (FAST) + danych VLM; action expert uczy się flow matching na ciągłych akcjach; obie części komunikują się tylko przez attention.
- Druga skrajność też zła: zamrożony backbone — „insufficient for training highly performant policies … (0% performance)”.
- Szybkość: action expert pozwala na 10 Hz vs 1,3 Hz autoregresyjne VLA.
- Wniosek dla T26: najlepsze było sprzężenie ASYMETRYCZNE — część szybka czyta reprezentacje wolnej, ale nie modyfikuje jej gradientem. To kłóci się z Helix („gradients from S1 flow back into S2”) i z LCB/DuoCore (łącze uczone gradientem z dołu).

## S14. Real-Time Execution of Action Chunking Flow Policies (RTC) — 2025 (Physical Intelligence; NeurIPS 2025 [P]), arXiv 2506.07339 — https://arxiv.org/abs/2506.07339 — **[PEŁNY]** (abstrakt + wstęp)
- Problem opóźnienia: π0.5 (3B) na RTX 4090 spędza 46 ms na samym KV cache; synchroniczne wnioskowanie daje pauzy, naiwne asynchroniczne — skoki przyspieszenia poza rozkładem na granicach chunków; temporal ensembling (uśrednianie) „may only make matters worse”.
- Metoda: generuj następny chunk podczas wykonywania obecnego; „freezing” akcji, które i tak się wykonają, i „inpainting” reszty; bez ponownego treningu.
- Wyniki: działa przy opóźnieniach >300 ms (>30% horyzontu predykcji), np. zapalanie zapałki; ten sam ruch 20% szybciej niż synchronicznie; benchmark 12 dynamicznych zadań w Kinetix + 6 zadań bimanualnych.
- Znaczenie: to rozwiązanie opóźnienia W OBRĘBIE jednej polityki (nie między dwoma systemami), ale pokazuje skalę problemu „nieświeżego planu”.

## S15. VLA-OS: Structuring and Dissecting Planning Representations and Paradigms in Vision-Language-Action Models — 2025 (NeurIPS 2025 [P]), arXiv 2506.17561 — https://arxiv.org/abs/2506.17561 — **[PEŁNY]**
- NAJBLIŻSZE KONTROLOWANEMU PORÓWNANIU, jakie znalazłem: ta sama rodzina backbone (Qwen2.5 0,5B/1,5B/3B/7B z własnym VLM-izowaniem na LLaVA 1.5), trzy paradygmaty: ActionOnly-VLA (jeden model, bez planu), Integrated-VLA (jeden model planuje i działa; plan jawny „-E” albo ukryty „-I”), Hierarchical-VLA (dwa modele „not connected by backward gradients”). „To minimize the effects of different numbers of parameters … we restrict the number of parameters of all heads to about [ułamek] of the VLM.” Trzy rodzaje planu: język, „visual reasoning” (lokalizacje/ścieżki), „image foresight” (obraz-cel).
- Wyniki (cytaty „Finding”): F2 — w Integrated-VLA „implicit planning can yield a positive performance gain, whereas explicit planning incurs a significant performance degradation when trained from scratch”. F3/F9 — plany wizualne lepsze od językowych (np. 5,75 vs 2,0 i 4,35 vs 2,5 w rankingu z Tab. 2), szybsze, tańsze, „easier for low-level policy to follow”. F4 — przy wielu reprezentacjach naraz Hierarchical > Integrated. F5 — Integrated i Hierarchical > ActionOnly, „with their performances largely comparable”. F7 — Hierarchical „best generalization”. F8 — Hierarchical lepszy w planowaniu. F13 — paradygmaty z planowaniem: większy forward transfer, ale SZYBSZE zapominanie. Fig. 1: Hierarchical „generally better … while it incurs larger training and inference costs”.
- Jakościowo: przy TYCH SAMYCH błędach planu VLA-OS-H „can correct the behavior while VLA-OS-I-E cannot” — niski poziom w hierarchii częściowo ignoruje błędny komunikat (odporność), co jest korzystne, ale to też dowód, że niski poziom nie jest ściśle posłuszny.
- Ograniczenie kluczowe dla T26: hierarchia przegrywa/wygrywa przy WIĘKSZYM koszcie treningu i wnioskowania — porównanie nie jest przy równym compute. Dwa modele połączone tylko w przód (bez gradientu). Brak placebo i przecięcia kanału. Głównie LIBERO (symulacja) + kilka zadań real.

## S16. What Matters in Orchestrating Robot Policies: A Systematic Study of Hierarchical VLA Agents — 2026, arXiv 2606.10267 — https://arxiv.org/abs/2606.10267 — **[PEŁNY]**
- Hierarchia: VLM (rodzina Gemini 2.5 Lite/Flash/Pro, z „thinking” lub bez) wydaje polecenia językowe niskopoziomowej VLA (option framework: VLM = wybór opcji, VLA = polityka wewnątrz opcji). Badanie jednego składnika naraz przy reszcie stałej.
- Wnioski autorów: „while a naive Hi-VLA can improve over flat VLA, carefully chosen hierarchical designs yield substantially larger gains”; liczą się „termination rules, suitable memory mechanisms, and observation representations” jako „high-leverage mechanisms for connecting planning with control”.
- Rozmiar: dla VLM „model size … seems to matter much less, where smaller reasoning-based models can work as well as larger models” (ważniejsze „thinking”); dla VLA odwrotnie — „low-level VLAs benefit significantly from increased size, likely due to the improved instruction following”. Utrata „steerability” VLA po fine-tuningu w symulacji (model GROD) → duży spadek.
- SYGNAŁ Z DOŁU (termination): trzy warunki oddania kontroli: stały horyzont, „Success Detection” (osobny detektor, w ich implementacji VLM z uprzywilejowanym stanem symulatora), „VLM Termination” (VLM z góry przewiduje czas wykonania). Detektor sukcesu najlepszy i odporny na umiarkowany błąd; przewidywanie czasu z góry NAJGORSZE („stochastic nature of the low-level VLA … hard to accurately predict execution length in advance”). Stały horyzont 4–8 s — rozsądny kompromis kosztu.
- Obserwacja: dodanie tekstowego opisu sceny (bbox, uprzywilejowane dane) mocno pomaga, bo „VLMs tend to ignore image inputs as task becomes harder”.
- Pamięć: w zadaniach w pełni obserwowalnych pamięć wewnątrz epizodu mało daje; wiedza między epizodami — dużo.
- Ograniczenia: VLM nietrenowany (promptowany), więc to nie jest para współtrenowana; detektor sukcesu uprzywilejowany; brak porównania z jednym modelem tej samej wielkości.

## S17. CycleVLA: Proactive Self-Correcting Vision-Language-Action Models via Subtask Backtracking and Minimum Bayes Risk Decoding — 2026-01, arXiv 2601.02295 — https://arxiv.org/abs/2601.02295 — **[PEŁNY]** (wstęp, metoda, ograniczenia; tabele nie odczytane)
- NAJBLIŻSZY przykład KOMUNIKACJI Z DOŁU DO GÓRY: VLA (część szybka) dostaje 2 dodatkowe wymiary akcji: sygnał „stop” (koniec podzadania) i „progress” (postęp w krokach 0,1). Gdy przewidywany postęp przekroczy próg, uruchamia zapytanie do VLM (część wolna, zero-shot), który decyduje: przejść dalej albo cofnąć się („backtrack”) do najwcześniejszego podzadania przywracającego warunki wstępne. Potem ponowna próba z MBR decoding (konsensus wielu próbek).
- Motywacja: porażki częste na przejściach między podzadaniami; postęp blisko końca pozwala przewidzieć porażkę „before it fully manifests” — to jest dokładnie „sygnał przed pytaniem” z T26, ale sygnał jest NADZOROWANY (etykiety postępu z segmentacji demonstracji przez LLM), a nie wyłoniony we współtreningu.
- Wyniki: 91% średniej skuteczności (1 precyzyjne + 2 długohoryzontowe zadania, real); poprawia 80% porażek przy ręcznie wstrzykniętych zakłóceniach. Ablacje komponentów w Tab. VI (nie odczytano).
- Ograniczenia (autorzy): zakłada odwracalność stanu; MBR wymaga wielu przebiegów (wolniej).

## S18. Gemini Robotics 1.5 — 2025-09, Google DeepMind, arXiv 2510.03342 + blog — https://arxiv.org/abs/2510.03342 — **[SNIP]**
- Dwa modele: Gemini Robotics-ER 1.5 (rozumowanie ucieleśnione, „orchestrates … like a high-level brain”, woła narzędzia cyfrowe, tworzy wieloetapowe plany) wydaje polecenia w języku naturalnym dla każdego kroku modelowi VLA Gemini Robotics 1.5. Dodatkowo sam VLA „interleaves actions with a multi-level internal reasoning process in natural language” („thinking VLA”); raport: włączenie trybu myślenia daje „sizable improvement in the progress score on multi-step tasks” (bez liczb w skrócie).
- Ograniczenia: tylko skrót z wyszukiwarki i blog firmy; brak informacji o porównaniu z jednym modelem równej wielkości.

## S19. OpenHelix: A Short Survey, Empirical Analysis, and Open-Source Dual-System VLA Model for Robotic Manipulation — 2025-05, arXiv 2505.03912 — https://arxiv.org/abs/2505.03912 — **[PEŁNY]**
- Przegląd + ablacje rdzenia dual-system na CALVIN ABC→D. Wolna część: MLLM (LLaVA) z tokenem <ACT>, latent z ostatniej warstwy; szybka: wstępnie wytrenowana polityka 3D (3D Diffuser Actor). Tabela porównawcza cudzych układów: LCB (S2 LoRA, S1 fine-tune), DP-VLA (S2 OpenVLA ZAMROŻONY, S1 od zera), HiRT (S2 InstructBLIP LoRA, S1 od zera), RoboDual (S2 OpenVLA LoRA, S1 od zera), GR00T N1 (zamrożony LM).
- Wyniki ablacji (cytaty): „If both are unfrozen and trained simultaneously, the model training will collapse” (bez wstępnego dopasowania projektora); „without prior projector pre-alignment, connecting upstream and downstream models based on frozen, fine-tuning and prompt tuning approaches directly fails”. Fine-tuning MLLM bez straty CLIP „easy to disrupt the small model’s already-trained attention mechanisms”. Najlepsze: polityka wstępnie wytrenowana + „prompt tuning” (uczony tylko token <ACT>/lm-head, reszta MLLM zamrożona) — uogólnienie językowe „far exceeds that of fine-tuning and frozen approaches”.
- KLUCZOWE DLA T26 (negatywne): „the current training method does not effectively leverage the visual reasoning capabilities of the MLLM. Instead, the MLLM merely transmits the semantics of the instructions to the low-level policy.” Fig. 5 — po ręcznym przesunięciu klocka w kroku 3 najbliższe słowa latentu nie odzwierciedlają zmiany sceny. Autorzy: asynchroniczność może być „merely a pseudo-requirement”, jeśli cechy z góry i tak nie niosą informacji o scenie. Wariant „MLLM bez obrazu (czysty LLM)” wypada dużo gorzej (więc obraz czymś pomaga), a dodanie pomocniczej straty (przewiduj pozycję/rotację z latentu) wyraźnie podnosi skuteczność — kanał trzeba ZMUSIĆ do niesienia informacji o działaniu.
- Ograniczenia: tylko CALVIN; konkretne liczby w tabelach (nie odczytano); test asynchroniczności to opóźnienie 10 kroków / 1 vs 60 kroków polityki na jedno wnioskowanie MLLM.

## S20. When Vision Overrides Language: Evaluating and Mitigating Counterfactual Failures in VLAs (LIBERO-CF) — 2026-02, arXiv 2602.17659 — https://arxiv.org/abs/2602.17659 — **[ABS]** (z HTML: abstrakt i wstęp)
- VLA przy poleceniach bez silnego nadzoru w danej scenie „act based on vision shortcuts induced by dataset biases, repeatedly executing well-learned behaviors and selecting objects frequently seen during training regardless of language intent”. Benchmark LIBERO-CF: alternatywne, wykonalne polecenia w tych samych układach scen; porażki „prevalent” we wszystkich badanych SOTA VLA. Naprawa CAG (dwie gałęzie: zwykła polityka + polityka bez języka, jak classifier-free guidance): TF-CAG +9,7% grounding językowy, +3,6% sukces.
- Pokrewne [SNIP]: „linguistic blindness” (arXiv 2603.06001; π0, π0.5, OpenVLA-OFT priorytetyzują obraz nad semantyką polecenia); LangGap (arXiv 2603.00592; VLA „largely ignore language instructions”, <2% poleceń językowo unikalnych w danych); „Counterfactual Instruction Grounding” (NeurIPS 2026, poster; wrażliwość na polecenie znika po wąskim fine-tuningu).
- Znaczenie: część szybka, której komunikat od części wolnej to POLECENIE JĘZYKOWE (Hi Robot, π0.5, Gemini Robotics, Hi-VLA), dziedziczy tę wadę — może ignorować komunikat. To mierzalna wersja „niski poziom ignoruje wysoki”.

## S21. HiRT: Enhancing Robotic Control with Hierarchical Robot Transformers — 2024, arXiv 2410.05273 (CoRL 2024 [P]) — https://arxiv.org/abs/2410.05273 — **[ABS]**
- VLM (InstructBLIP, LoRA wg OpenHelix) „at low frequencies to capture temporarily invariant features”, szybka polityka wizualna warunkowana wolno odświeżanymi cechami. Statyczne zadania: 2× częstotliwość przy porównywalnej skuteczności; nowe zadania dynamiczne (real): 48% → 75%.

## S22. DP-VLA: A Dual Process VLA: Efficient Robotic Manipulation Leveraging VLM — 2024, arXiv 2410.15549 — https://arxiv.org/abs/2410.15549 — **[ABS]**
- „Large System 2 Model” (OpenVLA, zamrożony wg OpenHelix) + „Small System 1 Model” (transformer od zera); RoboCasa: szybsze wnioskowanie i wyższa skuteczność. Brak liczb w abstrakcie.

## S23. DexVLA: Vision-Language Model with Plug-In Diffusion Expert for General Robot Control — 2025, arXiv 2502.05855 — https://arxiv.org/abs/2502.05855 — **[ABS]**
- VLM + dyfuzyjny „action expert” 1B parametrów, wstępnie trenowany OSOBNO na danych wielu ciał; trzystopniowy „embodiment curriculum” (pre-training eksperta → dopasowanie VLA do ciała → post-training). Część wolna generuje rozumowanie/podzadania [P — z pamięci: „sub-step reasoning” w języku; niezweryfikowane].

## S24. Hume: Introducing System-2 Thinking in Visual-Language-Action Model — 2025, arXiv 2505.21432 — https://arxiv.org/abs/2505.21432 — **[ABS]**
- System 2: VLA z „value-query head” — próbkuje wiele kandydatów akcji i wybiera wg oszacowanej wartości stan-akcja (test-time „thinking” jako selekcja); System 1: lekka polityka „cascaded action denoising” startująca od wybranej akcji; S2 niska częstotliwość, S1 asynchronicznie. Komunikat z góry = wybrany kandydat akcji (nie język, nie latent celu).

## S25. LoHoVLA: A Unified Vision-Language-Action Model for Long-Horizon Embodied Tasks — 2025, arXiv 2506.00411 — https://arxiv.org/abs/2506.00411 — **[ABS]** + [SNIP]
- Jeden VLM (PaliGemma-3B wg skrótu) generuje tokeny języka (podzadania) i akcji; „hierarchical closed-loop control mechanism” korygujący błędy obu poziomów. Ravens, 20 zadań × 1000 demonstracji. Abstrakt: hierarchiczne architektury „can suffer from coordination issues”; wg skrótu wyszukiwarki LoHoVLA „significantly surpasses both hierarchical and standard VLA approaches” — nie sprawdziłem, czy baseline hierarchiczny ma ten sam backbone.

## S26. Nowsze (2026) warianty — **[ABS]**
- LaST0 (arXiv 2601.05248): dual-system jako Mixture-of-Transformers; „reasoning expert” robi LATENTNY łańcuch myśli (przyszła dynamika wizualna, struktura 3D, propriocepcja) w niskiej częstotliwości, „acting expert” — wysoka częstotliwość. Motywacja: rozumowanie w języku to „representational bottleneck” dla niewysławialnych cech fizycznych.
- StreamVLA (arXiv 2602.01100): jeden backbone; „Lock-and-Gated” — wolne myślenie (tekstowe podzadanie + wyobrażony obraz stanu ukończenia) uruchamiane TYLKO przy wykrytym przejściu podzadania; pomija autoregresyjne dekodowanie w 72% kroków. Obraz-cel jako „time-invariant goal anchor”.
- NeuroVLA (arXiv 2601.14628): „cortical vision-language planner” + rekurencyjna „cerebellar modulation” + impulsowy (spiking) „spinal controller” na FPGA; moduł móżdżkowy zmniejsza średni jerk o 75,6%; odzysk po kolizji 54,8% vs 0,0% dla badanych VLA; rdzeń 2,19 ms, 0,87 mJ/wnioskowanie.
- SaiVLA-0 (arXiv 2603.08124): „Cerebrum (zamrożony) – Pons (adapter) – Cerebellum (szybki dekoder)”; modułowość: zmiana mózgu → tylko Pons, zmiana robota → tylko Cerebellum; „concept-and-protocol paper with preliminary evidence”.

## S27. Fast Plans, Faithful Actions: Closing the Planning–Execution Gap in Hierarchical Vision-Language-Action Models — 2026, arXiv 2609.30833 — https://arxiv.org/abs/2609.30833 — **[PEŁNY]**
- Hierarchia wyprowadzona z π0.5: planer PaliGemma (Gemma-2B) przewiduje punkty pośrednie (waypoints: konfiguracja, chwytak, czas trwania); wykonawca = osobny „300M-parameter Gemma action expert” (flow matching), który widzi też obraz i język przez K/V. LIBERO + robot dwuramienny Rokae (30 Hz).
- Dwa wymogi łącza nazwane wprost: R1 „the plan must be generated in time”, R2 „the plan must genuinely contribute to behavior”. W bazowej wersji NIE spełnione oba: plan 7 punktów = 57 szeregowych przejść backbone; na robocie generowanie planu dłuższe niż wykonanie odcinka — ramiona czekają 71% czasu.
- TEST „PRZECIĘTEGO KANAŁU” W PRAKTYCE: „sensitivity” = zmiana akcji po interwencji w sam waypoint (reszta wejść stała) względem zmiany od ponownego losowania szumu; „utility” = sparowana zmiana skuteczności po WYMAZANIU planu w teście. Wynik bazowy: „standard suffix-token conditioning leaves the spatial target endpoint almost ineffective” — czułość na punkt końcowy 0,6%. Przyczyna: „displacement-integrator shortcut” (wykonawca omija komunikat, bo obraz+język wystarczają). Po NGM (normalized goal modulation) + „anti-shortcut training”: czułość 42,6%, wymazanie punktu końcowego obniża sukces o 7,4 pkt; LIBERO-Long 91,0% → 96,2%, średnia 4 zestawów 95,85% → 98,45%. Block-AR: 57 → 8 przejść, 1094 ms → 125 ms na plan, udział czasu ruchu 29% → 66%, sukces w granicach 1,4 pkt od pełnego dekodowania.
- Ograniczenia (autorzy): jedna hierarchia; „Each model variant was trained only once”; real: 3 zadania × 20 prób.

## S28. Leap-VLA: High-Rate Robot Control from a Low-Rate VLM Backbone — 2026-10, arXiv 2611.01011 (Leapmotor) — https://arxiv.org/abs/2611.01011 — **[PEŁNY]** (abstrakt + spis treści; tabele nie odczytane)
- Teza: „scene semantics evolve at roughly 1 Hz while reactive control requires 20–50 Hz”. VLM = „low-frequency semantic anchor” z cache’owanym kontekstem; flow-matching action expert w wysokiej częstotliwości + świeży, szybki strumień wizualny (mały enkoder pretrenowany na wideo robotów: rekonstrukcja, optical flow, głębia). WIEK cache τ warunkuje eksperta przez adaptive layer norm.
- ZMIERZONY KOSZT OPÓŹNIENIA CZĘŚCI WOLNEJ: polityka trenowana synchronicznie, a wdrożona z odświeżaniem semantyki co 2 s: LIBERO-Spatial 97,5% → 61,4%. „Staleness-aware training” (wiek cache losowany z prawdziwej historii epizodu + uszkadzanie pikseli rosnące z wiekiem): 95,5% przy 2 s, 95,9% przy 1 s; średnio 4 zestawy: 95,2% (1 s) i 94,5% (2 s) vs 96,3% kotwica dopasowana częstotliwościowo. „Soft-nudge” (wersja RTC bez autograd) — 97,1%.
- Druga wada: „under an instruction–scene mismatch the policy keeps manipulating the scene” — dodano bramkę werdyktu (chain-of-thought) trenowaną na negatywnych epizodach.
- Uwaga: to JEDEN model (wspólna uwaga), a nie dwa — ale z dwiema pętlami czasowymi.

## S29. Źródła tylko ze skrótów wyszukiwarki — **[SNIP]**
- „When to Re-Plan: Subgoal Persistence in Hierarchical Latent Reasoning” — ICML 2026 (https://icml.cc/virtual/2026/69380) — tylko tytuł; dotyczy tego, kiedy wolna część powinna odświeżać podcel.
- Ankieta „Towards Agentic Robots: Model, Data, Environment, and Harness” (arXiv 2610.20442): wg skrótu „termination rules and VLA steerability matter as much as planner size” (powtarza S16).
- „Libra-VLA” — wg wtórnego bloga (Substack „Slow Token, Fast Action”, https://atomsfrontier.substack.com/p/slow-token-fast-action) wydajność ma kształt odwróconego U względem ziarnistości podziału akcji między systemy; NIE zweryfikowane w pracy.
- Krytyka etykiety Kahnemana — tylko nieformalne źródła (wiki/Substack/LessWrong), np. https://github-wiki-see.page/m/Heungwoo/research/wiki/Review-System-0-1-2: „Kahneman never claimed these are literal brain modules”; robotyka dodaje „System 0” pod spodem i odwraca kolejność. Nie znalazłem recenzowanej krytyki.
- π0.6 / π*0.6 (Physical Intelligence, koniec 2025) — nie sprawdzałem w tej rundzie [P: istnieje, z RL „Recap”; szczegóły niezweryfikowane].

---

# Synteza według pytań kluczowych

## P1. Jak zbudowane są VLA z dwoma systemami (2024–2026): co wysyła część wolna, jak często, czy łącze jest uczone, jak trenowane

### Takeaway
Istnieją trzy rodziny: (a) dwa osobne modele połączone stałym, czytelnym łączem (język: Hi Robot, Gemini Robotics 1.5, Hi-VLA; ścieżka 2D: HAMSTER; waypointy: FPFA), trenowane osobno; (b) dwa moduły połączone UCZONYM latentem, trenowane wspólnie lub z częściowo zamrożoną częścią wolną (Helix, GR00T N1, LCB, RoboDual, OpenHelix, HiRT, DP-VLA, DuoCore-FS); (c) jeden model z dwoma trybami/pętlami (π0.5, RT-H, OneTwoVLA, FiS-VLA, LoHoVLA, StreamVLA, LaST0, Leap-VLA). Typowe częstotliwości: część wolna 1–10 Hz, szybka 15–200 Hz (Helix 02 dodaje 1 kHz).

### Cited Findings
- Helix: S2 kompresuje znaczenie zadania do „a single continuous latent vector”; S1 200 Hz; gradienty z S1 płyną do S2 (blog firmy) — [Figure](https://figure.ai/news/helix) [SNIP]; Helix 02 dodaje „System 0” 1 kHz — [Figure](https://figure.ai/news/helix-02) [SNIP].
- GR00T N1: VLM 10 Hz, DiT 120 Hz; latent ze środkowej (12.) warstwy LLM lepszy i szybszy niż z ostatniej; „jointly trained end-to-end”, ale część językowa zamrożona — [arXiv 2503.14734](https://arxiv.org/abs/2503.14734) [PEŁNY].
- Hi Robot: komendy atomowe w języku, wysoki poziom ponownie co 1 s lub po wtrąceniu użytkownika; dwa modele 3B trenowane osobno — [arXiv 2502.19417](https://arxiv.org/abs/2502.19417) [PEŁNY].
- π0.5: ten sam model najpierw przewiduje tekstowe podzadanie, potem action chunk; 50 Hz — [arXiv 2504.16054](https://arxiv.org/abs/2504.16054) [PEŁNY].
- RT-H: jeden PaLI-X 55B, pośrednie „language motions” — [arXiv 2403.01823](https://arxiv.org/abs/2403.01823) [PEŁNY].
- HAMSTER: VLM 13B rysuje ścieżkę 2D RAZ na zadanie; polityka 3D — [arXiv 2502.05485](https://arxiv.org/abs/2502.05485) [PEŁNY].
- RoboDual: OpenVLA 7B wysyła latenty zadania i akcji + dyskretne akcje do DiT 20M; 15 Hz vs 3,9 Hz — [arXiv 2410.08001](https://arxiv.org/abs/2410.08001) [PEŁNY].
- LCB: token <ACT> z LLaVA jako latentny cel; end-to-end — [arXiv 2405.04798](https://arxiv.org/abs/2405.04798) [PEŁNY].
- FiS-VLA: S1 = ostatnie bloki tego samego VLM; stosunek 1:4; 117,7 Hz — [arXiv 2506.01953](https://arxiv.org/abs/2506.01953) [PEŁNY].
- DuoCore-FS: bufor-most, wolna 1–3 Hz, szybka 25–30 Hz; „fusion queries” uczone stratą części szybkiej; „cross-timescale sampling” — [arXiv 2512.20188](https://arxiv.org/abs/2512.20188) [PEŁNY].
- GR00T N1.7: System 2 Cosmos-Reason2-2B wysyła „high-level action tokens”, System 1 32-warstwowy DiT — [NVIDIA](https://developer.nvidia.com/isaac/gr00t/llm-info.md) [SNIP, strona firmy].
- Hume: część wolna wybiera kandydata akcji wg głowy wartości — [arXiv 2505.21432](https://arxiv.org/abs/2505.21432) [ABS].

### Inferences
- „Wspólny trening” w praktyce prawie zawsze oznacza ASYMETRIĘ: część wolna zamrożona, LoRA, prompt tuning albo stop-gradient; pełne, symetryczne współuczenie jest rzadkie i bywa niestabilne (S13, S19). To odwrotność obrazu „dwóch uczniów uczących się razem”.
- Łącze jest prawie zawsze ZDEFINIOWANE Z GÓRY co do formy (wektor, tokeny, język, ścieżka); uczy się co najwyżej treść. Nigdzie nie znalazłem łącza, którego szerokość/częstotliwość/moment wysłania byłyby uczone (wyjątek częściowy: OneTwoVLA i StreamVLA uczą się, KIEDY rozumować; CycleVLA — kiedy wywołać planera).

### Gaps
- Helix: brak publikacji; częstotliwość S2 i rozmiary tylko ze źródeł wtórnych. GR00T N1.6/N1.7 — tylko strony firmowe. DexVLA, Hume, LoHoVLA — tylko abstrakty.

## P2. Kontrola centralna: czy para bije jeden model tej samej wielkości i obliczeń; co pokazują ablacje łącza; czy dół wysyła coś do góry

### Takeaway
Nie znalazłem ANI JEDNEJ pracy, która porównuje dwusystemowy VLA z jednym modelem o tej samej łącznej liczbie parametrów i tym samym budżecie obliczeń (trening + wnioskowanie), z kontrolami „kanał przecięty” i „placebo”. Najbliżej są: VLA-OS (ta sama rodzina backbone, głowice ograniczone, ale hierarchia droższa), π0.5 (ten sam model: jawne HL vs „implicit HL”) i FPFA (wymazanie planu = przecięty kanał). Ablacje łącza pokazują coś niewygodnego dla T26: komunikat od części wolnej bywa prawie ignorowany (czułość 0,6%), a duża część zysku pochodzi z uczenia na nadzorze pośrednim, nie z przesyłania wiadomości w czasie działania.

### Cited Findings
- π0.5: jawne HL najlepsze; „implicit HL” (bez komunikatu w czasie działania, ale z danymi podzadań w treningu) drugie — „a significant portion of that benefit is already obtained simply by including subtask prediction data in the training mixture” — [arXiv 2504.16054](https://arxiv.org/abs/2504.16054) [PEŁNY].
- VLA-OS: Integrated i Hierarchical > ActionOnly, „largely comparable” między sobą; Hierarchical najlepiej uogólnia, ale „incurs larger training and inference costs”; w modelu zintegrowanym jawne planowanie od zera szkodzi, ukryte pomaga — [arXiv 2506.17561](https://arxiv.org/abs/2506.17561) [PEŁNY].
- FPFA: czułość wykonawcy na punkt końcowy planu 0,6% → 42,6% po NGM; wymazanie planu −7,4 pkt — [arXiv 2609.30833](https://arxiv.org/abs/2609.30833) [PEŁNY].
- OpenHelix: „the MLLM merely transmits the semantics of the instructions to the low-level policy”; pomocnicza strata zmuszająca latent do przewidywania akcji znacznie podnosi sukces — [arXiv 2505.03912](https://arxiv.org/abs/2505.03912) [PEŁNY].
- RT-H: zamiana słów na etykiety klas (OneHot) „drops performance significantly”; klastry K-means — „minor drop” — [arXiv 2403.01823](https://arxiv.org/abs/2403.01823) [PEŁNY].
- LCB: latent > łącze czysto językowe (Language Table, CALVIN) — [arXiv 2405.04798](https://arxiv.org/abs/2405.04798) [PEŁNY]; VLA-OS: plany wizualne > językowe, łatwiejsze do wykonania — [arXiv 2506.17561](https://arxiv.org/abs/2506.17561) [PEŁNY].
- Hi Robot: hierarchia (2×3B) > flat (1×3B) na tych samych danych syntetycznych — porównanie przy NIERÓWNEJ wielkości — [arXiv 2502.19417](https://arxiv.org/abs/2502.19417) [PEŁNY].
- OneTwoVLA: jeden model > dual-system o 24% — ale dual-system używał Gemini 2.5 Pro bez dostrojenia — [arXiv 2505.11917](https://arxiv.org/abs/2505.11917) [PEŁNY].
- RoboDual: dołożenie 20M + 8 GPU-h daje +17%, a „several days” dodatkowego treningu samego VLA +10% (kontrola obliczeń treningu, nie wielkości) — [arXiv 2410.08001](https://arxiv.org/abs/2410.08001) [PEŁNY].
- Komunikacja z dołu: CycleVLA — VLA emituje „stop” i „progress”, które wyzwalają VLM-planera (nadzorowane, nie wyłonione) — [arXiv 2601.02295](https://arxiv.org/abs/2601.02295) [PEŁNY]; Hi-VLA — sygnał zakończenia z detektora sukcesu najlepszy, przewidywanie czasu z góry najgorsze — [arXiv 2606.10267](https://arxiv.org/abs/2606.10267) [PEŁNY]; OneTwoVLA — jeden model sam wchodzi w tryb rozumowania przy wykryciu błędu — [arXiv 2505.11917](https://arxiv.org/abs/2505.11917) [PEŁNY]; Hi Robot (autorzy) — brak sprzężenia zwrotnego to otwarty kierunek — [arXiv 2502.19417](https://arxiv.org/abs/2502.19417) [PEŁNY].

### Inferences
- Wynik π0.5 („implicit HL”) i VLA-OS (F2) są robotycznym odpowiednikiem kontroli „jeden model tej samej wielkości + ten sam nadzór pośredni”: przewaga komunikatu w czasie działania istnieje, ale jest mniejsza niż przewaga samego nadzoru. To przemawia przeciw mocnej wersji T26 („para jako jeden umysł”) i za słabszą („nadzór pośredni kształtuje wspólną reprezentację”).
- FPFA i OpenHelix pokazują, że bez wymuszenia (anti-shortcut, strata pomocnicza) część szybka uczy się OMIJAĆ komunikat — to robotyczna wersja zdegenerowanego protokołu z wątku A4.
- Komunikacja z dołu do góry istnieje tylko jako NADZOROWANY sygnał (stop/progress/success), nigdy jako wyuczony, proaktywny kanał; T26 („każdy uczy się, co wysłać, zanim drugi zapyta”) nie ma w robotyce bezpośredniego testu.

### Gaps
- Brak kontroli placebo (np. latent z innego epizodu z tym samym poleceniem). FPFA ma interwencję + wymazanie, ale nie porównuje z jednym modelem tej samej wielkości. Liczby z wykresów (π0.5 Fig. 13, Hi Robot Fig. 5/8, RoboDual Fig. 6a, LCB) nie zostały odczytane.

## P3. Opóźnienie i asynchroniczność

### Takeaway
Opóźnienie części wolnej jest realnym kosztem tylko wtedy, gdy część szybka nie była trenowana na nieświeżych komunikatach: Leap-VLA mierzy spadek 97,5% → 61,4% przy odświeżaniu co 2 s, a trening „świadomy wieku” przywraca 95,5%. Standardowe rozwiązania: trening z losowym opóźnieniem (FiS „asynchronous sampling”, DuoCore „cross-timescale sampling”, Leap-VLA „cache age”), wnioskowanie wyzwalane zdarzeniem (Hi Robot, OneTwoVLA, StreamVLA, CycleVLA) i RTC w obrębie polityki.

### Cited Findings
- Leap-VLA: 97,5% → 61,4% (sync-trained, 2 s); 95,5%/95,9% po treningu z wiekiem; średnio 95,2% (1 s), 94,5% (2 s) vs 96,3% — [arXiv 2611.01011](https://arxiv.org/abs/2611.01011) [PEŁNY].
- FiS-VLA: stosunek 1:4 najlepszy w przedziale 1:1–1:8 — [arXiv 2506.01953](https://arxiv.org/abs/2506.01953) [PEŁNY].
- OneTwoVLA: dual-system „only alerts that the oil bottle is not grasped after the robot has already reached the pouring pose” — [arXiv 2505.11917](https://arxiv.org/abs/2505.11917) [PEŁNY].
- FPFA: ramiona czekają 71% czasu na plan; Block-AR: 1094 → 125 ms — [arXiv 2609.30833](https://arxiv.org/abs/2609.30833) [PEŁNY].
- RTC: odporność na opóźnienia >300 ms (>30% horyzontu), 20% szybciej niż synchronicznie — [arXiv 2506.07339](https://arxiv.org/abs/2506.07339) [PEŁNY].
- HiRT: zadania dynamiczne 48% → 75% przy wolnym VLM — [arXiv 2410.05273](https://arxiv.org/abs/2410.05273) [ABS]; RoboDual: OpenVLA 3,9 Hz przy sterowniku 20 Hz jako główna przyczyna porażek — [arXiv 2410.08001](https://arxiv.org/abs/2410.08001) [PEŁNY].
- Hi-VLA: stały horyzont 4–8 s bez dużej straty; przewidywanie czasu wykonania z góry najgorsze — [arXiv 2606.10267](https://arxiv.org/abs/2606.10267) [PEŁNY].
- OpenHelix: asynchroniczność może być „pseudo-requirement”, jeśli latent i tak nie niesie informacji o scenie — [arXiv 2505.03912](https://arxiv.org/abs/2505.03912) [PEŁNY].

### Inferences
- Wiek komunikatu jako jawne wejście (Leap-VLA) to inżynierska wersja „predykcji przed informacją zwrotną”: część szybka uczy się, jak bardzo ufać staremu komunikatowi. Brakuje wersji, w której część wolna wysyła PREDYKCJĘ na chwilę odbioru (kompensacja opóźnienia po stronie nadawcy, wzór móżdżku).
- Spadek po opóźnieniu jest dowodem, że komunikat jest UŻYWANY (inaczej nieświeżość by nie szkodziła) — to tani pośredni test „czy kanał coś niesie”.

### Gaps
- Brak krzywej „sukces vs opóźnienie części wolnej” dla par współtrenowanych vs jednego modelu tej samej wielkości. Zadania LIBERO są quasi-statyczne (RTC to podkreśla), więc koszt opóźnienia jest tam zaniżony.

## P4. Analogie z człowiekiem: Kahneman, kora–móżdżek, kora–jądra podstawy

### Takeaway
Analogia Kahnemana jest w VLA prawie wyłącznie ETYKIETĄ na podział „duży wolny model / mały szybki model”; żadna przeczytana praca nie testuje przewidywań teorii dwóch procesów (np. konflikt/nadpisanie intuicji przez namysł). Analogia z móżdżkiem pojawia się w 2026 (NeuroVLA, SaiVLA-0) i jest bliżej mechanizmu (szybka korekta propriocepcyjna), ale nie testuje warunku z wątku A4 (pomoc tylko przy rzadkiej/opóźnionej informacji zwrotnej). Jąder podstawy w VLA nie znalazłem.

### Cited Findings
- GR00T N1 „inspired by human cognitive processing (Kahneman, 2011)” — [arXiv 2503.14734](https://arxiv.org/abs/2503.14734) [PEŁNY]; FiS-VLA cytuje Kahnemana i „neuroscientific research on dual-process cognition” jako motywację — [arXiv 2506.01953](https://arxiv.org/abs/2506.01953) [PEŁNY]; OneTwoVLA: podejścia „draw inspiration from Kahneman’s dual-system framework” — [arXiv 2505.11917](https://arxiv.org/abs/2505.11917) [PEŁNY]; DP-VLA „inspired by dual-process theory” — [arXiv 2410.15549](https://arxiv.org/abs/2410.15549) [ABS].
- OpenHelix przytacza opis Systemu 1 jako „fast, automatic … relies on heuristics … systematic mistakes” — [arXiv 2505.03912](https://arxiv.org/abs/2505.03912) [PEŁNY] — ale w VLA System 1 to sterownik ruchu, nie heurystyczny sąd.
- NeuroVLA: kora (planer VL) + rekurencyjny moduł móżdżkowy + impulsowy rdzeń kręgowy; jerk −75,6%, odzysk po kolizji 54,8% vs 0,0% — [arXiv 2601.14628](https://arxiv.org/abs/2601.14628) [ABS]; SaiVLA-0 „Cerebrum–Pons–Cerebellum” — [arXiv 2603.08124](https://arxiv.org/abs/2603.08124) [ABS].
- Nieformalna krytyka: Kahneman nie twierdził, że to moduły mózgu; robotyka odwraca znaczenie, dodając „System 0” — [wiki](https://github-wiki-see.page/m/Heungwoo/research/wiki/Review-System-0-1-2) [SNIP].

### Inferences
- Jeśli T26 ma czerpać z biologii, lepszym wzorem niż Kahneman jest pętla kora–móżdżek (predykcja przed sprzężeniem zwrotnym, uczenie z błędu), bo daje TESTOWALNE przewidywanie: korzyść z kanału rośnie z opóźnieniem/rzadkością informacji zwrotnej i maleje po konsolidacji.

### Gaps
- Nie szukałem w PubMed prac neuro krytykujących przenoszenie dual-process na sterowanie ruchem; nie znalazłem VLA z analogią jąder podstawy (wybór działania/bramkowanie) — choć „Lock-and-Gated” w StreamVLA i bramki terminacji to funkcjonalne odpowiedniki.

## P5. Tryby porażek: ignorowanie komunikatu, dryf polecenia, rozjazd reprezentacji, odzysk po błędzie

### Takeaway
Wszystkie pięć trybów jest udokumentowanych: (1) niski poziom ignoruje komunikat (FPFA 0,6% czułości; HAMSTER — odchylenie od ścieżki; LIBERO-CF — obraz wygrywa z językiem); (2) dryf/rozproszenie planu (π0.5: otwieranie i zamykanie szuflady wiele razy; dual-system „loses context” w OneTwoVLA); (3) rozjazd kompetencji (wysoki poziom proponuje to, czego niski nie wykona — Hi Robot/OneTwoVLA); (4) niestabilność łączenia (OpenHelix: bez wstępnego dopasowania projektora — „directly fails”, wspólne odmrożenie — „collapse”; KI: gradient z dołu niszczy rozumienie języka); (5) słaby odzysk przy otwartej pętli lub opóźnieniu (HAMSTER, OneTwoVLA) — naprawiany przez sygnał z dołu (CycleVLA 80% porażek poprawionych).

### Cited Findings
- FPFA „displacement-integrator shortcut”, czułość 0,6% — [arXiv 2609.30833](https://arxiv.org/abs/2609.30833) [PEŁNY].
- HAMSTER: „The low-level action model is not explicitly constrained to strictly follow the predicted trajectory … may deviate” — [arXiv 2502.05485](https://arxiv.org/abs/2502.05485) [PEŁNY].
- LIBERO-CF: VLA wykonują dobrze wyuczone zachowania „regardless of language intent” — [arXiv 2602.17659](https://arxiv.org/abs/2602.17659) [ABS].
- KI: π0 „ignores the command and grasps a piece of trash instead”; gradient z action expert „harms language following” — [arXiv 2505.23705](https://arxiv.org/abs/2505.23705) [PEŁNY].
- π0.5: „high-level sub-task inference is easily distracted” — [arXiv 2504.16054](https://arxiv.org/abs/2504.16054) [PEŁNY].
- Hi Robot: modele „not aware of one another’s capabilities except through the training examples” — [arXiv 2502.19417](https://arxiv.org/abs/2502.19417) [PEŁNY].
- OpenHelix: kolaps przy wspólnym odmrożeniu; latent nie odzwierciedla przesunięcia klocka — [arXiv 2505.03912](https://arxiv.org/abs/2505.03912) [PEŁNY].
- Leap-VLA: przy niezgodności polecenia ze sceną polityka „keeps manipulating the scene” — [arXiv 2611.01011](https://arxiv.org/abs/2611.01011) [PEŁNY].
- Hi-VLA: utrata „steerability” VLA po fine-tuningu w symulacji → duży spadek całego systemu — [arXiv 2606.10267](https://arxiv.org/abs/2606.10267) [PEŁNY].
- CycleVLA: 80% porażek poprawionych przy wstrzykniętych zakłóceniach — [arXiv 2601.02295](https://arxiv.org/abs/2601.02295) [PEŁNY].

### Inferences
- Ignorowanie komunikatu i niestabilność wspólnego treningu to dwa końce tej samej osi sprzężenia: za słabe → kanał omijany; za silne (pełny gradient) → kolaps lub zniszczenie części wolnej. Prywatne konwencje (Hanabi z A4) leżą prawdopodobnie przy silnym końcu — ale nikt w VLA nie testował zamiany partnera z innego ziarna.

### Gaps
- Brak pomiaru „cross-play” w VLA (część wolna z jednego treningu + szybka z innego). Brak ilościowych danych o dryfie poleceń na długich epizodach.

---

# Tabela: system → co wysyła część wolna → częstotliwość obu części → jak trenowane → czy porównano z jednym modelem tej samej wielkości → co pokazały ablacje łącza

| System (źródło, głębokość) | Co wysyła część wolna | Częstotliwość: wolna / szybka | Jak trenowane | Porównanie z jednym modelem tej samej wielkości? | Co pokazały ablacje łącza |
|---|---|---|---|---|---|
| Helix (S1, SNIP) | jeden ciągły wektor latentny | S2 ~7–9 Hz (źródło wtórne) / S1 200 Hz; Helix 02: + System 0 1 kHz | razem, gradient z S1 do S2 (blog) | nie | brak publicznych ablacji |
| GR00T N1 (S9, PEŁNY) | tokeny latentne ze środkowej (12.) warstwy VLM | 10 Hz / 120 Hz | „jointly end-to-end”, ale LM zamrożony | nie | warstwa środkowa > ostatnia (szybciej i lepiej) |
| GR00T N1.7 (S2, SNIP) | „high-level action tokens” | b.d. | b.d. | nie | b.d. |
| Hi Robot (S6, PEŁNY) | komenda atomowa w języku + odpowiedź do człowieka | ~1 Hz lub przy wtrąceniu / action chunks (wysoka) | osobno; 2 × PaliGemma-3B | NIE (para 2×3B vs flat 1×3B) | hierarchia > flat na tych samych danych; własny wysoki poziom > GPT-4o (>40% instruction accuracy) |
| π0.5 (S7, PEŁNY) | tekstowe podzadanie (ten sam model) | podzadanie co krok inferencji / 50 Hz | jeden model, razem | TAK pośrednio (ten sam model: jawne HL vs implicit HL vs no HL) | jawne HL najlepsze; implicit HL (tylko nadzór) drugie — „significant portion” zysku; no HL wyraźnie gorzej; GPT-4 gorzej |
| RT-H (S11, PEŁNY) | „language motion” (ten sam model, 2 zapytania) | b.d. (55B) | jeden model, razem | częściowo (RT-2 ta sama wielkość, bez hierarchii: RT-H +15%) | słowa → etykiety klas (OneHot): duży spadek; K-means: mały spadek |
| HAMSTER (S10, PEŁNY) | ścieżka 2D + stan chwytaka | raz na zadanie / ciągła | osobno | nie (13B+3D vs OpenVLA 7B) | ścieżka pomaga (+20 pkt vs OpenVLA); niski poziom bywa niewierny ścieżce |
| RoboDual (S8, PEŁNY) | latenty zadania i akcji + dyskretne akcje | OpenVLA 1 akcja / 8 kroków specjalisty; całość 15 Hz | osobno (generalista pretrenowany, specjalista 20M od zera) | nie (kontrola compute treningu: +17% vs +10%) | znaczenie źródeł warunkowania — tylko na wykresie |
| LCB (S5, PEŁNY) | osadzenie tokena <ACT> | asynchronicznie (b.d.) | end-to-end przez latent (LoRA) | nie | latent > czysto językowe łącze (Language Table, CALVIN) |
| OpenHelix (S19, PEŁNY) | osadzenie <ACT> (+ opcjonalna strata pomocnicza) | 1 vs 60 kroków polityki na wnioskowanie MLLM | MLLM prompt tuning, projektor wstępnie dopasowany, polityka fine-tune | nie | wspólne odmrożenie → kolaps; bez pre-alignment → porażka; latent niesie głównie semantykę polecenia; strata pomocnicza pomaga |
| HiRT (S21, ABS) | cechy VLM (MAP pooling) | niska / wysoka (2× częstotliwość) | VLM LoRA, polityka od zera | nie | dynamiczne 48% → 75% |
| DP-VLA (S22, ABS) | latent z enkodera OpenVLA | niska / wysoka | S2 zamrożony, S1 od zera | nie | b.d. |
| DexVLA (S23, ABS) | (rozumowanie/podzadania [P]) | b.d. | ekspert 1B pretrenowany osobno, potem dopasowanie | nie | b.d. |
| Hume (S24, ABS) | wybrany (wg wartości) kandydat akcji | niska / asynchronicznie wysoka | b.d. | nie | b.d. |
| OneTwoVLA (S3, PEŁNY) | jeden model: rozumowanie w języku tylko w krytycznych momentach | adaptacyjnie / ciągle | jeden model, razem + dane VL | NIE (dual-system = Gemini 2.5 Pro + π0) | jeden model > dual-system o 24%, > flat o 30% |
| FiS-VLA (S4, PEŁNY) | latent z VLM do ostatnich bloków tego samego VLM | 1:4; 117,7 Hz | razem (strata dyfuzji + AR) z asynchronicznym próbkowaniem | nie | 2 współdzielone bloki wystarczają; 1:4 najlepsze; bez straty S2: 69% → 62% |
| DuoCore-FS (S12, PEŁNY) | osadzenia instrukcji + „fusion queries” w buforze | 1–3 Hz / 25–30 Hz | etap 1 VLM, etap 2 razem z cross-timescale sampling | nie | b.d. (brak ablacji łącza w przeczytanych fragmentach) |
| π0.5 + KI (S13, PEŁNY) | reprezentacje backbone przez attention | b.d. / action expert 10 Hz vs AR 1,3 Hz | jeden model, STOP-GRADIENT z eksperta do backbone | n/d (to jeden model) | pełny gradient szkodzi rozumieniu języka; zamrożenie → 0% |
| VLA-OS (S15, PEŁNY) | plan językowy / wizualny / obraz-cel | b.d. | Hierarchical: dwa modele bez gradientu; Integrated: jeden | NAJBLIŻEJ (ta sama rodzina, głowice ograniczone), ale koszt nierówny | wizualne > językowe; Integrated ≈ Hierarchical > ActionOnly; Hierarchical lepiej uogólnia, droższy, szybciej zapomina |
| Hi-VLA study (S16, PEŁNY) | polecenie językowe; oddanie kontroli przez warunek terminacji | stały horyzont 4–8 s / ciągła | VLM promptowany (Gemini), VLA osobno | nie | terminacja przez detektor sukcesu najlepsza, przewidywanie czasu z góry najgorsze; „thinking” > rozmiar VLM; rozmiar VLA ważny |
| CycleVLA (S17, PEŁNY) | (z DOŁU) stop + progress → wyzwala VLM | przy progu postępu / ciągła | VLA fine-tune; VLM zero-shot | nie | 91% sukcesu; 80% porażek naprawionych; ablacje w tabeli (nie odczytano) |
| Gemini Robotics 1.5 (S18, SNIP) | polecenie językowe na krok (+ myślenie wewnątrz VLA) | b.d. | osobne modele | nie (wg skrótu) | „thinking” poprawia progress score |
| LaST0 (S26, ABS) | latentny łańcuch myśli (przyszła dynamika, 3D, propriocepcja) | niska / wysoka | jeden MoT | b.d. | b.d. |
| StreamVLA (S26, ABS) | tekst podzadania + obraz stanu ukończenia (tylko przy przejściu) | wyzwalane; 72% kroków bez AR / ciągła | jeden backbone | b.d. | b.d. |
| Fast Plans, Faithful Actions (S27, PEŁNY) | waypointy (konfiguracja, chwytak, czas) | plan 125 ms (po Block-AR) / 30 Hz | planer 2B + ekspert 300M, LoRA | nie | bazowo czułość 0,6% (komunikat ignorowany); po NGM 42,6%, wymazanie −7,4 pkt |
| Leap-VLA (S28, PEŁNY) | cache kontekstu VLM + jego wiek τ | 0,5–1 Hz / 20–50 Hz | jeden model, trening z losowym wiekiem cache | n/d | bez treningu na wiek: 97,5% → 61,4% (2 s); z treningiem 95,5% |
| NeuroVLA (S26, ABS) | intencja z planera VL → moduł móżdżkowy → rdzeń impulsowy | niska / 2,19 ms rdzeń | b.d. | nie | moduł móżdżkowy: jerk −75,6% |

(b.d. = brak danych w przeczytanym materiale; n/d = nie dotyczy.)

---

# Słowa kluczowe i nazwy zjawisk
- **dual-system VLA / System 1 – System 2 / fast–slow VLA / hierarchical VLA (Hi-VLA) / ActionOnly vs Integrated vs Hierarchical VLA** (VLA-OS) — nazwy architektur.
- **System 0** (Helix 02) — trzecia, najszybsza warstwa (1 kHz, równowaga ciała).
- **latent bridge / latent codes as bridges / <ACT> token / fusion queries / bridge buffer / semantic anchor + cache age τ** — uczone łącza latentne.
- **language motions / action hierarchy** (RT-H); **verbal instructions (VI) / language demonstrations** (π0.5); **implicit HL vs explicit HL** (π0.5) — nadzór pośredni bez komunikatu w czasie działania.
- **knowledge insulation / stop-gradient / gradient interference** (KI) — asymetryczne sprzężenie części.
- **projector pre-alignment / prompt tuning** (OpenHelix); **training collapse** przy wspólnym odmrożeniu.
- **plan underuse / planning–execution gap / displacement-integrator shortcut / anti-shortcut training / normalized goal modulation / sensitivity & utility under plan intervention** (FPFA) — kanał omijany i jak to zmierzyć.
- **counterfactual failures / vision overrides language / linguistic blindness / LangGap / steerability** — część szybka ignoruje polecenie.
- **staleness / cache age / staleness-aware training / asynchronous sampling / cross-timescale sampling / real-time chunking (RTC) / soft-nudge / inpainting** — opóźnienie części wolnej.
- **termination condition / success detection / option framework / stop & progress signals / subtask backtracking / proactive self-correction** — sygnał z dołu do góry.
- **adaptive reasoning / Lock-and-Gated / completion-state gating** — wolna część wywoływana zdarzeniem.
- **value-guided thinking / test-time scaling / MBR decoding** — „myślenie” jako selekcja kandydatów.
- **cortical planner – cerebellar modulation – spinal controller / Cerebrum–Pons–Cerebellum** — analogie neuro 2026.

# Wyniki negatywne i spory
1. **Kanał bywa omijany.** FPFA: czułość wykonawcy na planowany punkt końcowy 0,6% w standardowym π0.5-podobnym układzie; OpenHelix: latent „merely transmits the semantics of the instructions”; HAMSTER: niski poziom odchodzi od ścieżki. Para „wygląda” na współpracującą, a komunikat jest prawie dekoracją, dopóki nie wymusi się zależności (NGM, strata pomocnicza).
2. **Zysk w dużej mierze z nadzoru, nie z rozmowy.** π0.5: „implicit HL” drugie po pełnym modelu; VLA-OS F2: ukryte planowanie pomaga, jawne od zera szkodzi.
3. **Ścisłe sprzężenie gradientowe szkodzi.** KI: gradient z action expert psuje rozumienie języka; OpenHelix: wspólne odmrożenie → kolaps. Spór z Helix i GR00T („jointly trained end-to-end”) — ale GR00T w praktyce zamraża LM.
4. **Hierarchia jest droższa.** VLA-OS: lepsza generalizacja za cenę większego kosztu treningu i wnioskowania oraz szybszego zapominania (F13); żadna przewaga nie została pokazana przy równym compute.
5. **Opóźnienie niszczy parę wytrenowaną synchronicznie.** Leap-VLA: 97,5% → 61,4% przy 2 s; FPFA: ramiona czekają 71% czasu.
6. **Przewidywanie „z góry” gorsze od sygnału „z dołu”.** Hi-VLA: VLM przewidujący czas wykonania — najgorszy warunek terminacji.
7. **Spór unified vs dual.** OneTwoVLA, LoHoVLA, FiS-VLA: jeden model lepszy; Hi Robot, VLA-OS, HAMSTER: hierarchia lepsza. Każda strona porównuje z baseline’em o innej wielkości, innych danych lub innym (często niedostrojonym) modelu wysokiego poziomu.
8. **Rozmiar części wolnej mało ważny.** Hi-VLA: „smaller reasoning-based models can work as well as larger models”; rozmiar części szybkiej ważny (posłuszeństwo).

# Niespójności i sprzeczności
1. **Kierunek gradientu:** Helix — gradienty z S1 do S2 (blog) vs KI — stop-gradient lepszy vs GR00T — „jointly end-to-end”, ale LM zamrożony vs DuoCore/LCB — łącze uczone stratą części szybkiej. Możliwe pogodzenie: uczy się ŁĄCZE (tokeny zapytań, projektor) z dołu, ale nie rdzeń części wolnej. Nikt nie testował tego wprost na tych samych danych.
2. **Język vs latent vs obraz:** LCB i LaST0 — latent lepszy od języka; RT-H — semantyka słów ważna (OneHot gorszy); VLA-OS — plany wizualne lepsze od językowych; Hi-VLA i π0.5 — język działa dobrze przy dobrym nadzorze/terminacji. Różne zadania i rozmiary — brak wspólnej osi porównania.
3. **Czy asynchroniczność jest potrzebna:** FiS (1:4 optimum), HiRT (+27 pkt w dynamice), Leap-VLA (duży koszt nieświeżości) vs OpenHelix („pseudo-requirement”, bo latent i tak nie niesie sceny). Pogodzenie: koszt nieświeżości zależy od tego, czy kanał niesie informację o scenie — co samo jest testem kanału.
4. **Liczby Helix:** S2 „7–9 Hz” i rozmiary 7B/80M tylko ze źródeł wtórnych; strona Figure (wg skrótu) podaje 200 Hz dla S1 i nie podaje S2 w przeczytanym fragmencie.
5. **„Jeden model” to nie to samo co „ta sama wielkość”:** OneTwoVLA porównuje jeden model 3B [P: π0-bazowy] z parą (Gemini 2.5 Pro + π0) — para jest WIĘKSZA, a i tak przegrywa; Hi Robot porównuje parę 2×3B z jednym 3B — para jest WIĘKSZA i wygrywa. Wnioski autorów są przeciwne, ale żadne porównanie nie kontroluje wielkości.
6. **Hi-VLA vs OneTwoVLA o wielkości części wolnej:** Hi-VLA — rozmiar VLM mało ważny; OneTwoVLA/LCB pokazują, że duży, niedostrojony model (Gemini 2.5 Pro, GPT-4V/GPT-4o) przegrywa z mniejszym dostrojonym — spójne ze sobą (ważniejsze dostrojenie/„thinking” niż rozmiar), ale sprzeczne z intuicją „większy System 2 = lepiej”.
7. **Dane z 2026 (Hi-VLA, FPFA, Leap-VLA, CycleVLA, StreamVLA)** to preprinty; FPFA trenował każdy wariant raz („cannot estimate the variability across training runs”).

# Luki i kandydaci na tezy

Zapytania użyte w tej rundzie (WebSearch, dosłownie): „Figure Helix System 2 System 1 latent vector Hz humanoid VLA”; „dual-system VLA 2026 arXiv slow reasoning fast action”; „GR00T N1.6 OR "GR00T N2" dual system architecture”; „hierarchical versus unified VLA ablation same backbone LoHoVLA long-horizon”; „VLA low-level policy reports failure progress to high-level planner bidirectional feedback 2025”; „Gemini Robotics 1.5 embodied reasoning orchestrator VLA thinking before acting”; „OpenHelix dual-system VLA empirical analysis prompt tuning latent token arXiv 2505.03912”; „VLA models ignore language instruction study blind to language counterfactual instructions 2025”; „cerebellum inspired robot VLA fast slow "cerebellum" vision-language-action”; „dual-system VLA compared single model same parameter count compute-matched ablation hierarchical robot policy”; „high-level planner latency stale subgoal effect success rate robot hierarchical VLM replanning frequency ablation”; „"System 1" "System 2" robotics analogy critique Kahneman label misleading VLA”. Pobrania pełnych tekstów: arxiv.org/html/{2505.11917, 2506.01953, 2405.04798, 2502.19417, 2504.16054, 2410.08001, 2503.14734, 2502.05485, 2403.01823, 2512.20188, 2505.23705, 2506.07339, 2506.17561, 2606.10267, 2601.02295, 2505.03912, 2602.17659, 2609.30833, 2611.01011}; abstrakty: arxiv.org/abs/{2505.21432, 2502.05855, 2410.05273, 2410.15549, 2506.00411, 2601.05248, 2602.01100, 2601.14628, 2603.08124, 2510.03342} (API export.arxiv.org zwróciło pusty wynik — to nie dowód braku).

Wspólne kontrole dla KAŻDEGO testu pary (wymóg): (K1) jeden model o tej samej łącznej liczbie parametrów i tym samym budżecie FLOP treningu + wnioskowania; (K2) kanał przecięty (komunikat = stały wektor zerowy / pusty tekst, także w treningu albo tylko w teście — zapisać z góry); (K3) wiadomości-placebo (komunikat z innego epizodu z tym samym poleceniem albo przetasowany w czasie — zachowuje rozkład, niszczy treść). Środowiska tanie, dwa różne rodzaje zadań/ciał: np. LIBERO (ramię Franka, długie zadania stołowe) + ManiSkill3 lub RoboCasa (inne ramię / mobilny manipulator), a do dynamiki Kinetix (2D, zadania dynamiczne z RTC) lub MuJoCo/Isaac (czworonóg z poleceniem celu). Małe modele (np. 2 × 50M vs 1 × 100M), BC z demonstracji skryptowych, ≥5 ziaren.

### L1. Kanał-ozdobnik: bez wymuszenia część szybka omija komunikat
- Rozumowanie: FPFA (czułość 0,6%), OpenHelix (latent = semantyka polecenia), HAMSTER (odejście od ścieżki), LIBERO-CF (obraz wygrywa z językiem). Jeśli komunikat jest omijany, „para” nie jest parą — a T26 zakłada, że treść komunikatu niesie wynik.
- Zapytania: FPFA (arXiv 2609.30833), OpenHelix (2505.03912), zapytanie 8 i 11 z listy wyżej.
- Teza: w parze współtrenowanej end-to-end bez straty pomocniczej spadek sukcesu po K3 (placebo) wynosi < 3 pkt i nie różni się od K2 (przecięcie); z anti-shortcut/stratą pomocniczą spadek po K3 ≥ 10 pkt.
- Tani test (1 linia): LIBERO-Long + ManiSkill3 PickCube/StackCube na innym ramieniu, para 2×50M vs K1 100M, K2, K3, ± strata pomocnicza, 5 ziaren; obalenie, jeśli bez straty pomocniczej K3 obniża sukces o ≥ 10 pkt.

### L2. Nadzór pośredni zamiast rozmowy („implicit HL” wygrywa z parą)
- Rozumowanie: π0.5 (implicit HL drugie, „significant portion” zysku), VLA-OS F2 i F5 (Integrated ≈ Hierarchical). Jeśli zysk to głównie nadzór, jeden model z tą samą stratą pośrednią dorówna parze.
- Zapytania: π0.5 (2504.16054), VLA-OS (2506.17561), zapytanie 4.
- Teza: jeden model tej samej wielkości i compute, trenowany z tą samą stratą przewidywania podzadań (bez komunikatu w czasie działania), osiąga ≥ 75% przewagi pary nad modelem bez nadzoru pośredniego; przewaga pary pozostaje tylko przy zmianie polecenia w trakcie epizodu.
- Tani test (1 linia): LIBERO-Long + RoboCasa (mobilny manipulator), warunki: para, K1 bez straty, K1 + strata podzadań, K2, K3, ± zmiana polecenia w połowie epizodu; obalenie, jeśli (para − K1+strata) > ½ (para − K1).

### L3. Sygnał z dołu („skończyłem / nie jestem pewien”) wart więcej niż szerszy kanał z góry — i tylko przy opóźnionej/rzadkiej informacji
- Rozumowanie: Hi-VLA (detektor sukcesu najlepszy, przewidywanie czasu z góry najgorsze), CycleVLA (stop/progress wyzwala planera, 80% porażek naprawionych), OneTwoVLA (rozumowanie przy wykrytym błędzie); wzór móżdżku z A4: korzyść tylko przy rzadkiej/opóźnionej informacji zwrotnej. W żadnej pracy sygnał z dołu nie jest WYUCZONY — jest nadzorowany.
- Zapytania: 2606.10267, 2601.02295, zapytanie 5.
- Teza: wyuczony (bez etykiet postępu) kanał 1–4 wymiarów z części szybkiej do wolnej, wysyłany bez pytania, podnosi sukces bardziej niż 4-krotne poszerzenie kanału z góry, ale tylko gdy część wolna odświeża się rzadko (≥ 1 s) i czas wykonania podzadań jest stochastyczny; przy odświeżaniu co krok różnica znika.
- Tani test (1 linia): Kinetix (zadania dynamiczne) + LIBERO-Long, siatka odświeżania {co krok, 1 s, 2 s} × {kanał w górę wyuczony, kanał w dół ×4}, + K1, K2 (przecięty kanał w górę), K3 (kanał w górę przetasowany w czasie); obalenie, jeśli zysk z kanału w górę nie zależy od częstotliwości odświeżania.

### L4. Asymetria gradientu: ścisłe sprzężenie daje prywatną konwencję i słabą przenośność
- Rozumowanie: KI (stop-gradient lepszy dla języka), OpenHelix (wspólne odmrożenie → kolaps), Helix (pełne sprzężenie deklarowane); z A4: Hanabi — obcy partner 2,52 vs własny 23,97. W VLA nikt nie mierzył cross-play.
- Zapytania: 2505.23705, 2505.03912, blog Helix (zapytanie 1).
- Teza: para z pełnym gradientem z części szybkiej do wolnej ma wyższy wynik z własnym partnerem niż para ze stop-gradientem, ale traci ≥ 2× więcej po zamianie części wolnej na wytrenowaną z innego ziarna (cross-play).
- Tani test (1 linia): 5 ziaren × {pełny gradient, stop-gradient} na LIBERO + czworonogu w MuJoCo z poleceniem kierunku, macierz cross-play 5×5, + K1, K2, K3; obalenie, jeśli spadek cross-play nie różni się między warunkami (paired bootstrap).

### L5. „Wyślij, zanim zapytają”: część wolna wysyłająca predykcję na chwilę odbioru
- Rozumowanie: Leap-VLA warunkuje część szybką wiekiem komunikatu (kompensacja po stronie ODBIORCY) i zamyka lukę nieświeżości; FiS/DuoCore trenują na opóźnieniu; nikt nie kompensuje po stronie NADAWCY (wzór móżdżku: predykcja przed informacją zwrotną). To robotyczna wersja centralnego elementu T26.
- Zapytania: 2611.01011, 2506.01953, 2512.20188, zapytanie 11; z A4 — Boven 2023 (kora–móżdżek).
- Teza: część wolna trenowana, by wysyłać komunikat o stanie przewidywanym na chwilę odbioru (t + τ), daje wyższy sukces niż wysyłanie stanu bieżącego przy tym samym τ; różnica rośnie z τ i znika przy τ ≈ 0, a po przecięciu kanału (K2) obie wersje spadają do tego samego poziomu.
- Tani test (1 linia): Kinetix + ManiSkill3 z ruchomym celem (np. przenośnik), τ ∈ {0; 0,5; 2 s}, {komunikat bieżący, komunikat predykcyjny, komunikat bieżący + wiek τ jak Leap-VLA}, + K1 (jeden model działający w tempie wolnym z RTC), K2, K3; obalenie, jeśli przewaga predykcji nie rośnie z τ.

### L6. Kompromis integracja ↔ przenośność: latent wygrywa u siebie, język w obcym świecie
- Rozumowanie: LCB, LaST0 (latent lepszy na ćwiczonych zadaniach), RT-H (semantyka słów pomaga), VLA-OS (plany wizualne łatwiejsze do wykonania i wolniej zapominane), A4 L1/L5 (wąski/czytelny kanał lepszy dla przenośności).
- Zapytania: 2405.04798, 2403.01823, 2506.17561, 2601.05248.
- Teza: para z łączem latentnym bije parę z łączem językowym na ćwiczonych zadaniach, ale przegrywa (a) przy zamianie partnera z innego ziarna i (b) przy nowych poleceniach/obiektach.
- Tani test (1 linia): LIBERO (ćwiczone vs LIBERO-CF-podobne nowe polecenia) + Language Table/CALVIN-podobne środowisko 2D, {latent, język, ścieżka 2D}, cross-play 3 ziaren, + K1, K2, K3; obalenie, jeśli łącze latentne wygrywa także w cross-play i na nowych poleceniach.

### Inne luki (bez tez)
- Brak jakiegokolwiek pomiaru „synergii” (O-information z A4) między stanami części wolnej i szybkiej w VLA.
- Nie przeczytałem: π0.6/π*0.6, pełnego tekstu Gemini Robotics 1.5, DexVLA, Hume, LoHoVLA (czy baseline hierarchiczny ma ten sam backbone), „When to Re-Plan” (ICML 2026), Libra-VLA, Agentic Robot (arXiv 2505.23450), VINE (arXiv 2512.03913), LITEN (arXiv 2510.19752).
- Liczby z wykresów: π0.5 Fig. 13, Hi Robot Fig. 5/8, RoboDual Fig. 6a, LCB Tab. I/II, OpenHelix Tab. 7, CycleVLA Tab. VI — nieodczytane; do ewentualnego doczytania z PDF.

## Podsumowanie głębokości czytania
- **[PEŁNY] (18):** OneTwoVLA, FiS-VLA, LCB, Hi Robot, π0.5, RoboDual, GR00T N1, HAMSTER, RT-H, DuoCore-FS, Knowledge Insulation, RTC (abstrakt + wstęp), VLA-OS, Hi-VLA study (2606.10267), CycleVLA, OpenHelix, Fast Plans Faithful Actions, Leap-VLA (abstrakt + spis treści). Wszystkie przez filtr słów kluczowych, nie w całości; liczby z tabel-obrazków nieodczytane.
- **[ABS] (11):** LIBERO-CF (abstrakt + wstęp z HTML), HiRT, DP-VLA, DexVLA, Hume, LoHoVLA, LaST0, StreamVLA, NeuroVLA, SaiVLA-0, Gemini Robotics 1.5 (abstrakt; szczegóły z bloga [SNIP]).
- **[SNIP] (~10):** Helix, Helix 02, GR00T N1.6, GR00T N1.7, Analytics Vidhya (rozmiary Helix), linguistic blindness (2603.06001), LangGap (2603.00592), Counterfactual Instruction Grounding (NeurIPS 2026), When to Re-Plan (ICML 2026), Agentic Robots survey (2610.20442), Libra-VLA (blog), krytyka etykiety Kahnemana (wiki).
- **[P] (oznaczone w tekście):** venue części prac (IROS/ICML/RSS/ICLR/CoRL/NeurIPS), DexVLA „sub-step reasoning”, π0.6 Recap, OneTwoVLA baza π0, RT-H częstotliwość.
