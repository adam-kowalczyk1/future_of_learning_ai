# Eskalacja na większe GPU — stan na 2026-12-03 00:15

> **Aktualizacja 2026-12-03 17:45:** praca przenosi się na serwer (decyzja użytkownika). Pakiet poniżej ma tam zostać uruchomiony jako Iteracja 88 w pełnej wersji (3 seedy). Próba lokalna na jednym seedzie została przerwana po 15 000 z 30 000 kroków pierwszego ramienia i nie dała wyniku.

## Kandydat gotowy do sprawdzenia w większej skali: pułapka gotowej podpowiedzi (`deploy/prior_order/`)

**Co wyszło lokalnie.** Poprawny priorytet zliczeń n-gramów dodawany do wyjścia sieci szkodzi trwale, jeśli jest dostępny od pierwszego kroku, a pomaga, jeśli sieć dostaje go po okresie samodzielnej nauki. Różnica rośnie z długością treningu (0,068 → 0,122 → 0,140 bita/bajt po 2000 / 4000 / 6000 kroków) i z rozmiarem modelu (0,081 przy 0,44 M wag → 0,177 przy 2,8 M wag). Kontrole: liczy się kolejność, miękki start nie wystarcza, różnica tempa uczenia tego nie tłumaczy (Iteracje 59, 62, 63, 64).

**Czego laptop nie rozstrzygnie.** Czy efekt utrzymuje się przy modelu o rząd wielkości większym (25 M parametrów, 30 000 kroków). To jest pierwszy wynik tej pętli, który rośnie ze skalą zamiast maleć.

**Pakiet.** `deploy/prior_order/run.sh` + `README.md` (kryteria zapisane z góry, komenda, koszt). Szacunek: 5–9 GPU-godzin na jednym GPU klasy A100, ok. 10–20 USD — niezmierzone, z rachunku FLOPs. Test lokalny przechodzi. Ścieżka CUDA nie była uruchamiana.

**Zastrzeżenie po przeglądzie literatury (00:50) i kontroli lokalnej (01:05) — przeczytaj przed decyzją.** Opublikowane prace raportują odwrotny kierunek: NGRAMRES (2022) dołącza 5-gram do logitów od początku treningu i raportuje zysk; podobnie Cold Fusion (2018). Sprawdziłem lokalnie, czy moja „pułapka” wynika z postaci moich statystyk (Iteracja 66): nie — występuje także przy statystykach z samego rzędu 2 (różnica 0,27) i przy ograniczonym „wecie” (0,08). Rozbieżność z literaturą pozostaje niewyjaśniona; kandydaci to skala (tam tokeny i modele ponad 100 M parametrów), stała zamiast uczonej wagi priorytetu i lepsze wygładzanie. Pakiet w większej skali byłby właśnie testem pierwszego z tych wyjaśnień. To zwiększa wartość informacyjną testu, ale też ryzyko, że w skali efekt zniknie.

**Dopisane 03:50 — niższa wartość nowości.** Zjawisko ogólne jest znane w literaturze jako „okresy krytyczne” i zachłanna konkurencja ścieżek (prace 2017–2025): źródło dostępne wcześnie wypiera drugie na stałe. Mój wynik to jego instancja dla statystyk n-gramowych na wyjściu modelu językowego. Test w skali rozstrzygnąłby więc głównie sprzeczność z pracami, które dodają takie statystyki od początku i raportują zysk — to pytanie praktyczne, nie odkrycie.

**Decyzja należy do Ciebie.** Niczego nie uruchamiam poza laptopem i niczego nie wysyłam na zewnątrz. Pętla pracuje dalej lokalnie (przegląd literatury wokół tego wyniku, okno włączenia, uczone tablice na wyjściu).

## Wcześniejszy stan (2026-12-01 20:45)

**Wtedy nic nie wymagało eskalacji.** Wszystkie ówczesne biegi mieszczą się na M1 Max z dużym zapasem (największy: tablice 4×2^18, ok. 2–3 GiB; limit pracy 24 GiB).

## Kandydat rozważany i odłożony: haszowane tablice n-gramów
Lokalne testy skalowania (Iteracje 16 i 18, enwik8, po 3 seedy) nie uzasadniają większego GPU:
- zysk maleje z długością treningu: 0,45 bitu/bajt po 16,4 M tokenów → 0,24 po 41 M tokenów;
- zysk maleje z rozmiarem modelu: 0,45 dla 0,44 M wag → 0,083 dla 2,76 M wag.
Wniosek: to tani zamiennik pojemności dla bardzo małych, krótko trenowanych modeli, a nie przewaga rosnąca ze skalą. Pakietu `deploy/` nie przygotowuję. Warunek powrotu: wynik pokazujący, że zysk przestaje maleć (np. stabilizuje się przy pełnej zbieżności) albo inny rodzaj pamięci, który skaluje się lepiej.

## Decyzje
- 2026-12-01 20:52: zgoda na pobieranie danych i zależności („pobieraj co chcesz”). Pobrano: enwik8 (36 MB zip, mattmahoney.net) do `data/dl_enwik8/`; wcześniej z PyPI do `.venv`: pytest, ruff, mujoco.

## Pomiar energii — opcja dla Ciebie (nie blokuje pętli)
Wszystkie liczby energii w projekcie to model analityczny. Prawdziwy pomiar wymagałby jednego z dwóch kroków, których sam nie wykonuję:
- `sudo powermetrics` pod Twoim nadzorem (protokół zabrania mi `sudo`);
- narzędzie bez sudo czytające liczniki IOReport (np. macmon). Ze źródeł macmon (pobrane tylko do czytania, `data/dl_macmon/`) wynika, że na macOS 27 liczniki „Energy Model” potrafią się zawieszać i trzeba obejść to innymi licznikami; własna implementacja byłaby krucha, a uruchamianie obcego programu wolę zostawić Tobie.
Jeśli zainstalujesz macmon albo uruchomisz powermetrics na czas jednego biegu, dopiszę prawdziwe dżule do bilansów.
