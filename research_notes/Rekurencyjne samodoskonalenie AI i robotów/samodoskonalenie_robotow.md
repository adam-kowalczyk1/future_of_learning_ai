# Pętle samodoskonalenia robotów i modeli robotycznych — rejestr rund, godzin, ludzi i kotwic (stan: grudzień 2026)

Status: W TOKU (9.12.2026) — zapis przyrostowy.

Etykiety: [PEŁNY] = czytany pełny tekst (właściwe sekcje/tabele); [ABS] = tylko abstrakt; [SNIPPET] = fragment z wyszukiwarki lub strony; [WNIOSEK] = moje rozumowanie; [PROPOZYCJA] = plan, nie wynik. „NIE ZNALAZŁEM” = szukałem i nie znalazłem.

Nie powtarzam pojedynczych liczb z `Sędzia w uczeniu robota/sedziowie_i_oplacalnosc.md` (SOAR 0,33→0,65, Self-Improving EFM 45→75% vs 8× danych 45→60%, RoboReward, Robometer, VLAC 30→90%) ani z `Ciekawość w uczeniu robota/ciekawosc_na_prawdziwych_robotach.md` (MEDAL++, RoboFuME, AutoRT, AutoEval, PlayWorld — skala zbierania). Tu dodaję **dynamikę wielu rund**: ile rund, co kotwiczy pętlę, gdzie się zatrzymuje.

Słowniczek (raz): **pętla samodoskonalenia** = model zbiera własne próby → coś je ocenia (kotwica) → model jest douczany na ocenionych danych → powtórka. **Runda / iteracja** = jeden pełny obrót tej pętli. **Kotwica** = źródło prawdy, które nie pochodzi od samego ucznia (człowiek, sędzia uczony na etykietach ludzi, sygnał z fizyki/czujników, symulator). **Plateau** = miejsce, gdzie kolejne rundy przestają dawać zysk. **Przeoptymalizowanie** = dalsze rundy pogarszają wynik.

## Notatki robocze (do scalenia)

### RoboCat (DeepMind, arXiv 2306.11706, TMLR 12/2023) [PEŁNY — sekcje 2.1.2, 2.2, 5.3, 7, dodatki B, F.2] — wynik z 2023 r.
- Pętla: (1) 100–1000 demonstracji teleoperacji nowego zadania; (2) douczenie generalisty → specjalista; (3) specjalista zbiera autonomicznie dużo epizodów; (4) „hindsight relabelling” (cel = to, co osiągnięto) + **wyuczone modele nagrody** (detektory sukcesu) wybierają udane trajektorie; (5) nowy zbiór = stary ∪ demonstracje ∪ dane własne → trenuje się od nowa tokenizer VQ-GAN i nowego generalistę.
- **Liczba rund: jedna.** Podpis Rys. 1: „Our experiments demonstrate one successful iteration of this process”.
- Kotwica: detektory sukcesu ResNet-18 na 3 kamerach, uczone na etykietach z crowdsourcingu (annotator zaznacza moment przejścia „nierozwiązane → rozwiązane”; epizod 1200 kroków zwykle < 5 adnotacji). **Trafność ok. 90%** — dlatego **nie używano ich do raportowania wyniku**; wynik końcowy liczony ręcznie, wzrokowo (dod. F.2.1).
- Resety: „policy pools” — polityki zadań, których stany końcowe są startowymi innych zadań (wkładanie ↔ wyjmowanie), wybierane na podstawie stanu ocenianego przez model nagrody.
- Skala danych własnych (Tab. 8, prawdziwe roboty, sukcesy/porażki agenta): Sawyer — marchew 3195/6438, ogórek 4052/5676, papryka 2217/7122, ziemniak 2768/7102, układanie 4159/3853, wieża 4718/7776, **odwrócona piramida 1081/11155**; Panda — jabłko 8117/6058, banan 4556/6352, brzoskwinia 2409/11125, truskawka 195/2171. Czyli wśród danych własnych **porażki zwykle przeważają** (piramida: 9% sukcesów).
- Wynik: mały model 364M „samodoskonalony” > model z samymi 500 demonstracjami na **wszystkich 4** zadaniach (jabłko, banan, brzoskwinia, układanie) — liczby tylko na Rys. 10 (nieodczytane z tekstu). Pełny generalista ≈ lub > specjaliści zbierający dane (Rys. 11).
- Człowiek: autorzy piszą wprost: „the self-improvement capabilities of RoboCat are **not autonomous** … data collection is started and stopped by humans and uses frozen versions of RoboCat”. Udział człowieka: demonstracje (Tab. 8: np. jabłko 1956 udanych teleoperacji), adnotacje do detektorów, ręczne ocenianie wyniku.

### Self-Improving Embodied Foundation Models (Google DeepMind, arXiv 2509.15155, 2025) [PEŁNY częściowo — do 100 tys. z 128 tys. znaków]
- Kotwica: model własny przewiduje „ile kroków do celu” (d); nagroda r = d(o_t) − d(o_{t+1}); sukces = d ≤ s (s = „bardzo mała liczba kroków”, wartości nie podano w czytanej części). RL: REINFORCE, γ = 0,9, 16 aktualizacji na pętlę zbierania (dod. A.3).
- **Rundy:** algorytm jest iteracyjny (Alg. 1, zbieraj → aktualizuj → zbieraj), trening przerywano, „gdy sukces wydaje się osiągać plateau” (sek. 4.1.1); **liczby rund nie podano**. Sek. 6: „pushing Self-Improvement beyond its performance peak **can degrade success rates**” — potrzebne lepsze kryteria stopu / regularyzacja.
- Prawdziwy LanguageTable (Rys. 5): przy 20% lub 80% danych imitacyjnych sukces **ok. 62–63% → ok. 87–88%** przy ok. **3% dodatkowych epizodów**. Real2Sim: **ok. 22% → ok. 59%** przy ok. 3% epizodów domeny docelowej (= BC na 80% danych). **BananaTable** (nowe obiekty, brak bananów w danych): **ok. 63% → ok. 85% w ok. 8 h na 2 stanowiskach**.
- Człowiek: **jeden operator pilnował całej floty** stanowisk LanguageTable (3–4 stanowiska na przebieg); resetował stanowisko, gdy klocek spadł albo gdy przez 5 min nie był przetasowany; przebieg real ok. **20 h**.
- Niespójność wewnątrz pracy: wstęp mówi „+10% czasu robota”, sek. 4.1.1 — „< 2% dodatkowych epizodów”.
- Ograniczenia autorów: stany porażki spoza danych (model nagrody ich nie zna), w Aloha warunek sukcesu niewidoczny z kamer (dodano stałą do nagrody), REINFORCE bez ponownego użycia danych.
