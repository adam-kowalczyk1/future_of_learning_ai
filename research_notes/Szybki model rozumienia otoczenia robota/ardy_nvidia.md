# ARDY (NVIDIA, 2026) — generowanie ruchu w czasie rzeczywistym; co z tego dla SO-101 (2026-12-09)

Źródła: karta modelu https://huggingface.co/nvidia/ARDY-Core-RP-20FPS-Horizon40 i https://huggingface.co/nvidia/ARDY-G1-RP-25FPS-Horizon52 [PEŁNY]; praca arXiv 2607.08741 (ACM TOG 45(4), SIGGRAPH 2026) — HTML https://arxiv.org/html/2607.08741v1 [PEŁNY, fragmenty]. Film użytkownika: miniatura „NVIDIA ARDY Realtime AI Animation”.

## Co to jest
- Autoregresyjny model dyfuzyjny ruchu człowieka: generuje kolejne fragmenty ruchu (okno 2 s = 40 klatek przy 20 kl./s), przyjmuje w trakcie nowe polecenia tekstowe i ograniczenia: ścieżka/punkty miednicy, pozy kluczowe całego ciała, pozycje i obroty pojedynczych stawów (np. dłoni) daleko w przyszłość [PEŁNY].
- 192 mln parametrów (odszumiacz 157 mln + tokenizer ruchu 36 mln; bez kodera tekstu) [PEŁNY, karta].
- Dane: 630 h motion capture (Bones Rigplay 1, > 150 osób), opisy tekstowe rozszerzone parafrazami z LLM; test: 70 h z kategoriami niewidzianymi w treningu [PEŁNY, karta i praca].
- Szybkość: średnio **33 ms** na wygenerowanie okna przy 4 krokach dyfuzji i **63 ms** przy 10 krokach, RTX 4090 [PEŁNY, praca, sek. 4]. Sprzęt wg karty: tylko NVIDIA (Ampere/Hopper/Blackwell), Linux.
- Wersja dla robota: szkielet Unitree G1 (34 stawy, 25 kl./s) [PEŁNY, karta].

## Jak działa (trzy pomysły)
1. **Reprezentacja hybrydowa:** to, co ma być precyzyjne (tor miednicy), zapisane jawnie w liczbach; reszta ciała ściśnięta przez tokenizer do małego wektora. Precyzja tam, gdzie trzeba, oszczędność gdzie indziej [PEŁNY].
2. **Dwuetapowy odszumiacz-transformer:** najpierw tor miednicy, potem ciało; warunkowany tekstem, historią (do 8 s) i ograniczeniami; 10% losowego pomijania tekstu/ograniczeń w treningu (classifier-free guidance) [PEŁNY].
3. **Strumień z buforem przeplanowania:** odtwarzane są już wygenerowane klatki, a w tym czasie liczy się następny kawałek; nowe polecenie uruchamia przeplanowanie, a bufor ukrywa opóźnienie modelu („latency-aware replanning”) [PEŁNY].
- Ograniczenie wg autorów: model czysto kinematyczny, bez fizyki — ślizganie stóp, drgania; do robota potrzebny osobny regulator śledzący; praca nie opisuje własnego — BeyondMimic, SONIC, ResMimic cytuje tylko jako prace pokrewne [PEŁNY; poprawka 2026-12-09 po `Ruch z tekstu dla ramienia SO101/ruch_dopasowany_do_otoczenia.md`].

## Co z tego dla SO-101 [WNIOSEK]
- ARDY nie widzi otoczenia (wejście: tekst, ograniczenia, historia ruchu) — do chwytania sam nie pomoże; brakujące ogniwo w naszym teście to percepcja i kontakt, nie generowanie ruchu.
- Trzy pomysły do przeniesienia od razu: (a) bufor przeplanowania — w teście użytkownika ramię stało, gdy model językowy myślał 4–8 s; strumień z buforem pozwala wykonywać zaplanowany kawałek w trakcie myślenia (to wynik E5: planista co ~100 ms prawie bez straty, bo pętla przy silniku działa dalej); (b) hybryda: położenie chwytaka w mm jawnie (z kalibracji), reszta stawów z IK/modelu; (c) ograniczenie „końcówka w punkcie X w chwili t” = dokładnie „gdzie” z szybkiej warstwy percepcji.
- Tani pokaz: tekst → ARDY (ruch człowieka) → przeniesienie ruchu prawej ręki na 5 osi SO-101 → ramię „macha”, „wskazuje”, „tańczy”. Wymaga GPU NVIDIA (wynajem lub demo w przeglądarce), limitów prędkości i zakresu; to animacja, nie manipulacja.
- Własny „ARDY dla ramienia”: dane z LeRobot (tysiące epizodów SO-100/101 z opisem zadania — POPRAWKA 2026-12-09: to prawie wyłącznie manipulacja; gestów SO-100/101 na Hugging Face jest tylko ok. 260 epizodów ≈ 52 min, zob. `Ruch z tekstu dla ramienia SO101/ruch_z_tekstu_dla_ramion.md`) → mały generator trajektorii stawów z tekstu i ograniczeń końcówki. Dla 6-osiowego ramienia klasyczne IK + płynna interpolacja spełnia ograniczenia tanio; generator ma sens dla stylu/naturalności, nie dla trafności. Do sprawdzenia w symulacji przed jakimkolwiek treningiem.
