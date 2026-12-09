# Rekurencyjne samodoskonalenie (RSI) w modelach językowych i agentach: rejestr liczb na rundę, plateau, kotwic i kosztów

Stan wiedzy: grudzień 2026 (rok każdej pracy podany; prace sprzed 2025 r. to „starsze wyniki”). Notatka badawcza: tylko literatura, nic nie uruchamiano.

**Słowniczek (raz).** *RSI, rekurencyjne samodoskonalenie* — system sam tworzy sobie dane, zadania albo zmiany we własnym kodzie, uczy się z nich i powtarza to w kolejnych **rundach** (iteracjach). *Kotwica* — zewnętrzne źródło prawdy, które mówi, czy wynik jest dobry: testy jednostkowe, wykonanie kodu, wynik gry, sprawdzarka dowodów, gotowa odpowiedź z danych, ocena człowieka albo *sędzia-model* (inny lub ten sam model językowy oceniający odpowiedzi). *Plateau* — runda, po której zysk spada do ~0 albo wynik zaczyna spadać. *pass@k* — odsetek zadań, w których co najmniej jedna z k prób jest dobra. *DPO* — douczanie na parach „lepsza/gorsza odpowiedź” bez osobnego modelu nagrody. *SWE-bench* — zestaw prawdziwych zgłoszeń błędów z GitHuba; zadanie zaliczone, gdy łatka przechodzi ukryte testy.

**Etykiety.** [PEŁNY] = czytany pełny tekst (HTML/PDF arXiv) i właściwa tabela/sekcja; [ABS] = streszczenie; [SNIPPET] = fragment z wyszukiwarki, niesprawdzony u źródła; [WNIOSEK] = moje rozumowanie; NIE ZNALAZŁEM = szukano, brak.

**Czego tu nie powtarzam** (jest we wcześniejszych notatkach projektu): przegląd sędziów w robotyce i ich trafności (`Sędzia w uczeniu robota/sedziowie_i_oplacalnosc.md`), mechanizmy uczenia bez sędziego (`uczenie_bez_sedziego.md`), opis pętli pytający–rozwiązujący jako prior art dla pomysłu J1 (`Pytania integracja i myślenie/co_juz_istnieje_pytania_pary_przenoszenie.md`, tam R-Zero/AZR/Socratic-Zero wymienione jakościowo). Tu dokładam **liczby na rundę, punkt plateau, kotwicę i koszt**.

---

## 1. Samouczenie na własnym rozumowaniu: STaR, Expert Iteration, ReST, ReST-EM (starsze wyniki, 2017–2023)

### Takeaway
Pętla „wygeneruj wiele rozwiązań → zostaw tylko te, które zewnętrzny sprawdzian uznał za dobre → douczaj → powtórz” działa, ale **większość zysku przychodzi w 1.–2. rundzie**; potem zysk na teście maleje, a przy małej puli zadań wynik zaczyna spadać (przeuczenie). Kotwicą jest zawsze **znana poprawna odpowiedź lub automatyczny sprawdzian** (testy kodu, sprawdzarka dowodów), a nie własna opinia modelu.

### Cited Findings
- **STaR** (Zelikman i in., 2022, GPT-J 6B) [PEŁNY, Tab. 1, Tab. 2, §3.1, §4.3]. Pętla: model pisze uzasadnienie i odpowiedź; zostają tylko przykłady z **poprawną odpowiedzią końcową** (kotwica = klucz odpowiedzi ze zbioru danych); dla błędnych model dostaje poprawną odpowiedź jako podpowiedź i pisze uzasadnienie „wstecz” (*racjonalizacja*). Każda runda douczana **od nowa z modelu bazowego** („to avoid overfitting”), liczba kroków rośnie o 20% na rundę; pętla trwa „until the performance plateaus”. Wyniki: CommonsenseQA **72,5%** (bez racjonalizacji 68,8%; GPT-J douczony na samych odpowiedziach 60,0%; few-shot CoT GPT-J 36,6%) — porównywalnie z GPT-3 douczonym, 30× większym (73,0%). GSM8K: **10,7%** (5,8% douczony bezpośrednio; 3,1% few-shot CoT), przy użyciu tylko 28,7% zbioru treningowego. Arytmetyka: po **16 rundach 89,5%** (bazowa linia na 10 000 przykładach: 76,3%); racjonalizacja powodowała przeuczenie na dodawaniu 1-cyfrowym. — [arXiv 2203.14465](https://arxiv.org/abs/2203.14465)
- **Expert Iteration w dowodzeniu twierdzeń** (Polu i in., OpenAI, 2022; model 774M, Lean) [PEŁNY, Tab. 2, §6–7]. Kotwica: **sprawdzarka dowodów Lean** (dowód albo się kompiluje, albo nie). 8 rund (θ1 → θ9). mathlib-valid pass@1: **56,3% → 62,6%**; miniF2F-test pass@1 **25,9% → 29,6%**, pass@64 **33,6% → 36,6%** (miniF2F-valid pass@64 41,2% → 47,3%). Z ręcznie przygotowanego „programu nauczania” 327 twierdzeń zamknięto 100 — autorzy: „lack of density” zadań, czyli pętla utknęła, bo zabrakło zadań o pośredniej trudności. Koszt pełnej pętli: **ok. 2000 dni A100**; jedno pełne wyszukiwanie dowodu ≈ 0,1 h A100. Ograniczenie: nie łańcuchuje więcej niż 2–3 nietrywialnych kroków. — [arXiv 2202.01344](https://arxiv.org/abs/2202.01344)
- **ReST** (Gulcehre i in., DeepMind, 2023, tłumaczenie maszynowe) [PEŁNY częściowo, §1–3]. Kroki *Grow* (generuj) i *Improve* (filtruj progiem nagrody, douczaj; próg rośnie w kolejnych krokach Improve). Kotwica: **wyuczony model nagrody** (z preferencji ludzi) — więc wynik mierzy się też oceną ludzi; autorzy uzasadniają rozdzielenie Grow/Improve m.in. mniejszą podatnością na hakowanie nagrody. Każda nowa polityka douczana od modelu bazowego, bo „LLMs overfit to small datasets quickly”. — [arXiv 2308.08998](https://arxiv.org/abs/2308.08998)
- **ReST-EM** (Singh i in., DeepMind, 2023, PaLM 2-S*/L) [PEŁNY, §5.1, Rys. 2–4, 6]. Kotwica: **binarna nagroda** — poprawna odpowiedź (MATH) albo przejście testów (APPS). 32 (MATH) / 64 (APPS) próbek na zadanie na rundę, maks. 10 poprawnych na zadanie w zbiorze. Wynik na rundę: MATH (PaLM 2-L) **41,0% w 2. rundzie, 41,9% w 3.**; jedna runda z 3× większą liczbą próbek daje tylko 40,3% — więc kolejne rundy coś dodają, ale mało. Plateau: „for MATH, test performance improvements are small after the first iteration, and for APPS, we observe a **regression in performance in the 2nd iteration**”; wynik na zbiorze treningowym rośnie liniowo, testowy nie — przeuczenie na małej puli zadań (APPS ma ~1/3 zadań MATH). Dane własne modelu biją dane ludzkie (SFT na rozwiązaniach ludzi) nawet przy równej liczbie przykładów. — [arXiv 2312.06585](https://arxiv.org/abs/2312.06585)

### Inferences
- [WNIOSEK] Wzór dla robota: rundy ograniczone pulą zadań. Gdy pula zadań się nie powiększa, druga–trzecia runda przestaje pomagać lub szkodzi (ReST-EM/APPS). Polu: pętla stanęła, gdy zabrakło zadań „trochę za trudnych”. Generator nowych zadań jest więc równie ważny jak sędzia.
- [WNIOSEK] Trik „douczaj każdą rundę od modelu bazowego, nie od poprzedniej rundy” (STaR, ReST, ReST-EM) to tania ochrona przed dryfem.

### Gaps
- Dokładnych wartości bazowych i per-runda dla APPS/HumanEval w ReST-EM nie ma w tekście (tylko na wykresach) — nie przepisuję z wykresu.
- Expert Iteration oryginalne (Anthony i in., 2017, gra Hex) — nie czytałem; tu reprezentuje je Polu 2022.

---

## 2. Model jako własny sędzia lub własny przeciwnik: Self-Rewarding LM, SPIN (2024)

### Takeaway
Bez zewnętrznej kotwicy w pętli zyski są realne, ale **szybko maleją** (SPIN: +2,66 → +1,32 → +0,85 → +0,19 pkt) i są częściowo „kupione” dłuższymi odpowiedziami (Self-Rewarding: długość 1092 → 2552 znaków). Pułapem jest jakość danych startowych od ludzi (SPIN udowadnia to wprost) albo jakość sędziego.

### Cited Findings
- **Self-Rewarding Language Models** (Yuan i in., Meta, 2024; Llama 2 70B) [PEŁNY, Tab. 1, 2, 4, §6]. Model sam pisze odpowiedzi i sam je ocenia (LLM-as-a-Judge, skala addytywna 5 pkt), pary lepsza/gorsza idą do DPO. Dane: AIFT(M1) = **3 964 par** (trenuje M2), AIFT(M2) = **6 942 par** (trenuje M3); nowe prompty generuje stały Llama 2-Chat 70B. Wyniki na rundę (AlpacaEval 2.0, odsetek wygranych z GPT-4 Turbo, sędzia GPT-4): **M1 9,94% → M2 15,38% → M3 20,44%** (+5,44, +5,06 pkt). MT-Bench: **6,78 → 7,25** (/10); w matematyce, kodzie i rozumowaniu zyski mniejsze. Trafność sędziego (zgodność par z oceną ludzi): SFT **65,1% → M1 78,7% → M2 80,4% → M3 81,7%** — rośnie, ale coraz wolniej (+1,7, +1,3 pkt). Średnia długość odpowiedzi: **1092 → 1552 → 2552** — autorzy przyznają, że to może tłumaczyć część zysku. Liczba rund: **tylko 3**, plateau nie zbadano („understanding the limits of iterative training” — §6); możliwość hakowania nagrody zgłoszona jako otwarta. Kotwica: brak zewnętrznej w treningu (tylko dane startowe od ludzi: Open Assistant); ocena końcowa przez GPT-4 i ludzi. — [arXiv 2401.10020](https://arxiv.org/abs/2401.10020)
- **SPIN, Self-Play Fine-Tuning** (Chen i in., UCLA, 2024; zephyr-7b-sft-full, Mistral-7B) [PEŁNY, Tab. 3 (Open LLM), Tab. 2 (czas), §6]. „Gra” z poprzednią wersją siebie: nowa wersja uczy się odróżniać odpowiedzi ludzkie (UltraChat200k) od odpowiedzi swojej poprzedniczki. 50 tys. promptów; zbiór syntetyczny 50k w rundzie 0, 100k w rundach 1–3; 2 epoki na rundę. Średnia Open LLM Leaderboard: **58,14 → 60,80 (+2,66) → 62,12 (+1,32) → 62,97 (+0,85) → 63,16 (+0,19)** — plateau po 4 rundach (0–3); autorzy: „the degree of improvement gradually approaches zero”. MT-Bench 5,94 → 6,78. Dłuższe trenowanie w rundzie 0 nie dorównuje rundzie 1. Pułap: teoretycznie optimum osiągane, gdy rozkład modelu = rozkład danych ludzkich — „inherently imposes a **ceiling**”. Koszt: 8×A100 80 GB; na rundę **1,45 h generowania + 4,32 h (runda 0) / 8,64 h (rundy 1–3) treningu**. Kotwica: **stały zbiór ludzkich odpowiedzi** (nie sędzia). — [arXiv 2401.01335](https://arxiv.org/abs/2401.01335)

### Inferences
- [WNIOSEK] SPIN to czysty przykład geometrycznie malejącego zysku (każda runda ≈ 50–65% poprzedniej, ostatnia ≈ 20%). Gdy kotwicą jest stały zbiór demonstracji, model może najwyżej „dogonić” demonstracje — nie przeskoczyć ich. Dla robota: samo naśladowanie własnych lepszych prób względem stałego zbioru demonstracji ma pułap równy demonstracjom.
- [WNIOSEK] Self-Rewarding: sędzia poprawia się razem z modelem, ale wolniej niż odpowiedzi rosną w długości — to sygnał ostrzegawczy „sędzia nagradza cechę powierzchowną”.

### Gaps
- Brak publicznego wyniku Self-Rewarding dla >3 rund w oryginalnej pracy (NIE ZNALAZŁEM w samej pracy; prace naśladowcze nie czytane).

