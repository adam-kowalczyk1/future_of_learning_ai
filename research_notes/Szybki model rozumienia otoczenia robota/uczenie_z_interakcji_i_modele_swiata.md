# Uczenie rozumienia otoczenia z własnej interakcji robota i z predykcyjnych modeli świata — rejestr metod, liczby, koszt (stan na 2026-12-09)

Notatka robocza (tylko literatura; nic nie uruchamiałem; nie zmieniałem plików projektu). Kontekst: tanie ramię SO-101, kamery: telefon z góry, USB na nadgarstku, kamerka z przodu; laptop/Mac albo jedna konsumencka karta GPU; potrzebna szybka pętla ≥10–30 Hz pod wolnym planistą LLM. Projekt już wie z symulacji (E1, `model_siebie_i_schemat_ciala.md`), że „model ciała z gaworzenia” daje lepszy start niż nauka od zera, ale przegrywa z dobrze zrobioną klasyczną regulacją.

**Oznaczenia:** [PEŁNY] = czytany pełny tekst (wybiórczo: tabele, wyniki, ograniczenia); [ABS] = tylko abstrakt (z API export.arxiv.org); [SNIPPET] = fragment z wyszukiwarki lub streszczenie wtórne; [NOTATKA] = liczba przejęta z wcześniejszej notatki projektu `research_notes/Oszczędny trening modeli od zera/robotyka_modele_swiata.md`, gdzie była sprawdzona u źródła (tam [PT]). „NIE ZNALAZŁEM” = szukałem i nie znalazłem.

**Słowniczek (raz):** *samonadzór* (self-supervision) — etykiety bierze się z samego doświadczenia (np. czy chwytak się zamknął na czymś), bez człowieka; *gaworzenie* (motor babbling) — losowe ruchy bez zadania, żeby poznać ciało/świat; *model świata* (world model) — sieć przewidująca, co się stanie po akcji; *planowanie w modelu* (MPC, CEM) — próbowanie wielu akcji „w głowie” i wybór najlepszej; *reprezentacja wizualna* (PVR) — zamrożony enkoder obrazu, na którym uczy się mała polityka; *nieznane obiekty* (unseen/novel) — obiekty nieużyte w treningu.

(Szkielet zapisany wcześnie; sekcje uzupełniane przyrostowo.)

## 1. Klasyczne samonadzorowane uczenie z interakcji (chwyty, pchnięcia, kłucie, deskryptory)

### Takeaway
W toku.

### Cited Findings
- Pinto & Gupta 2015/2016 [ABS]: 50 tys. punktów danych z **700 h** prób chwytu robota (40× więcej niż wcześniejsze prace); CNN jako 18-drożna klasyfikacja binarna nad wycinkami obrazu (18 kątów); wieloetapowe zbieranie „trudnych negatywów”; „state-of-the-art” w uogólnianiu na nieznane obiekty — [arXiv 1509.06825](https://arxiv.org/abs/1509.06825)
- Levine i in. 2016 [ABS]: **ponad 800 tys. prób chwytu w ciągu 2 miesięcy, 6–14 manipulatorów naraz**, różne położenia kamer; sieć przewiduje prawdopodobieństwo sukcesu ruchu chwytaka z jednej kamery, bez kalibracji; serwowanie w czasie rzeczywistym, chwyta nowe obiekty — [arXiv 1603.02199](https://arxiv.org/abs/1603.02199)
- QT-Opt 2018 [ABS]: **ponad 580 tys. prawdziwych prób chwytu**, Q-funkcja z ponad 1,2 mln parametrów, **96% sukcesu na nieznanych obiektach**, tylko RGB z kamery „zza ramienia”; samo uczy się ponownych chwytów, sondowania obiektu, przesuwania przed chwytem — [arXiv 1806.10293](https://arxiv.org/abs/1806.10293)
- Agrawal i in. 2016 „Learning to Poke by Poking” [ABS]: **ponad 400 h doświadczenia, ponad 100 tys. pchnięć** różnych obiektów; wspólny model w przód i odwrotny z obrazów — [arXiv 1606.07419](https://arxiv.org/abs/1606.07419)
- Zeng i in. 2018 VPG (pchanie + chwytanie) [ABS]: dwie sieci w pełni konwolucyjne, Q-learning, nagroda tylko z udanych chwytów; „po zaledwie kilku godzinach treningu” lepsze od wariantów bazowych; uogólnia na nowe obiekty — [arXiv 1803.09956](https://arxiv.org/abs/1803.09956)
- Dense Object Nets (Florence i in. 2018) [ABS]: gęste deskryptory obiektów z samonadzoru (zgodność pikseli z rekonstrukcji 3D), trening „ok. 20 minut” na obiekt/zbiór, także obiekty niesztywne; chwyt konkretnego punktu na zdeformowanym obiekcie; przenoszenie chwytu w obrębie klasy — [arXiv 1806.08756](https://arxiv.org/abs/1806.08756)
- Gupta i in. 2018 „Robot Learning in Homes” [ABS]: tani manipulator mobilny **poniżej 3 tys. USD**; 28 tys. chwytów w kilku domach; dane z tanich robotów mają zaszumione etykiety (błędy wykonania i kalibracji) — model szumu jako zmiennej ukrytej daje +10%; model z danych domowych +43,7% względem modelu z laboratorium na nowych obiektach w nieznanych domach — [arXiv 1807.07049](https://arxiv.org/abs/1807.07049)
- TossingBot (Zeng i in. 2019) [ABS]: chwytanie i rzucanie dowolnych obiektów, 500+ podniesień/h, 85% celności rzutu; uogólnia na nowe obiekty — [arXiv 1903.11239](https://arxiv.org/abs/1903.11239)
- Visual Foresight (Ebert i in. 2018) [ABS]: model przewidujący przyszłe obrazy, trenowany na danych zbieranych **autonomicznie i ciągle** przez robota bawiącego się setkami obiektów bez nadzoru; planowanie (visual MPC) uogólnia na nigdy niewidziane obiekty sztywne i odkształcalne — [arXiv 1812.00568](https://arxiv.org/abs/1812.00568)
- RoboNet (Dasari i in. 2019) [ABS]: 15 mln klatek z 7 platform; pretrening na RoboNet + dostrojenie na nowym robocie (Franka/Kuka) bije trening na jednym robocie, który używa 4–20× więcej danych — [arXiv 1910.11215](https://arxiv.org/abs/1910.11215)

### Inferences
- (w toku)

### Gaps
- (w toku)

## 2. Nowoczesne predykcyjne modele świata (V-JEPA 2-AC, DINO-WM, Cosmos, Genie, TD-MPC2, DreamerV3)

### Takeaway
W toku.

### Cited Findings
- V-JEPA 2 [ABS]: enkoder bez akcji na ponad 1 mln h wideo z internetu; V-JEPA 2-AC po-trenowany na **mniej niż 62 h** nieoznaczonego wideo robota z DROID; zero-shot na ramionach Franka w 2 laboratoriach, pick-and-place z celem w postaci obrazu, bez danych z tych środowisk i bez nagrody — [arXiv 2506.09985](https://arxiv.org/abs/2506.09985)
- Genie [ABS]: 11 mld parametrów; tokenizator wideo + autoregresyjna dynamika + model ukrytych akcji, trenowany bez etykiet akcji z wideo internetowego — [arXiv 2402.15391](https://arxiv.org/abs/2402.15391)

### Inferences
- (w toku)

### Gaps
- (w toku)

## 3. Uczenie z dużego nieoznaczonego wideo ludzi/robotów (R3M, VIP, Voltron, MVP, VC-1, HRP, LAPA, Gen2Act) — zyski i uczciwe wyniki negatywne

### Takeaway
W toku.

### Cited Findings
- (w toku)

### Inferences
- (w toku)

### Gaps
- (w toku)

## 4. Tanie wersje wykonalne na jednym ramieniu klasy SO-101 (godziny gaworzenia/pchania, bezpieczne autonomiczne zbieranie, raporty 2025–2026)

### Takeaway
W toku.

### Cited Findings
- (w toku)

### Inferences
- (w toku)

### Gaps
- (w toku)

## 5. Ocena końcowa: co realne dla jednej osoby z jednym SO-101 i jednym komputerem

### Takeaway
W toku.

### Cited Findings
- (w toku)

### Inferences
- (w toku)

### Gaps
- (w toku)
