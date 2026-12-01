# Eskalacja na większe GPU — stan na 2026-12-01 20:45

**Obecnie nic nie wymaga eskalacji.** Wszystkie dotychczasowe biegi mieszczą się na M1 Max z dużym zapasem (największy: tablice 4×2^18, ok. 2–3 GiB; limit pracy 24 GiB).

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
