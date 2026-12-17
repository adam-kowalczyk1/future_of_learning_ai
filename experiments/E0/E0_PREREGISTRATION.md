# E0: prerejestracja

Zapisana przed właściwym testem. Zamrożone pliki i ich skróty: `FROZEN.sha256`. `run.py final` nie ruszy, jeśli cokolwiek się zmieni, i nie nadpisze wyników.

**Pytanie:** czy wynik własnej próby przyczynowo zmienia następną decyzję wyuczonego modelu i czy to poprawia skuteczność?

## Środowisko
MuJoCo, suwak 1D: masa 0,1 kg, tłumienie 1 albo 4 N·s/m, siła 1,6u N przez 0,1 s, etap 2 s, krok 1 ms, ogranicznik ±250 mm, granica bezpieczeństwa 200 mm. Cel 40 ± 4 mm, sonda u = 0,50, akcje 0,25; 0,50; 1,00. Start ±5 mm, szum pomiaru 1 mm. Trafienie liczone z prawdziwego przesunięcia.

## Modele
- **C0** losowa, **C1** stała (1,00), **C2** wzór fizyczny, **C3** próg 50 mm.
- **M1:** sieć 4–16–16–1 od zera. Wejście: siła sondy, jej zmierzony skutek, nieistotna liczba, następna siła. Przewiduje przesunięcie. Wybór: akcja o przewidywaniu najbliższym celu (ta część jest zaprogramowana).
- **M0:** ta sama sieć, dane i budżet, ale skutek sondy zastąpiony zerem.
- **M1-Q (drugorzędny):** ta sama sieć przewiduje trafienie 0/1 i wybiera największe.
- **M1-S** tasowany zapis, **M1-CF** zapis z drugiej gałęzi, **M1-P** inna nieistotna liczba. Bez ponownej nauki.

## Nauka
32 epizody na ziarno = **64 interakcje**: losowy świat, sonda, losowa akcja. Uczenie nadzorowane na własnych przejściach, 1500 kroków AdamW, lr 0,01. To nie jest RL. Wagi w teście są zamrożone. Budżet wybrany regułą z pilotażu: najmniejszy, przy którym każde ziarno ma ≥ 95% par (16), razy dwa.

## Test
Ziarna **0–7**, po 32 pary, po 2 gałęzie fizyczne: 256 par, 512 przypadków na wariant. Osobne strumienie losowe dla nauki, walidacji i testu. Wszystkie ziarna i próby wchodzą do wyniku.

**Statystyka:** bootstrap hierarchiczny (ziarna, potem pary; 10 000; te same losowania dla wszystkich wariantów). Dodatkowo dolna granica Cloppera–Pearsona dla odsetka ziaren spełniających próg 80%.

## Kryteria (dla M1)
1. Co najmniej 80% par z obiema poprawnymi decyzjami.
2. Przewaga trafień nad M1-S co najmniej 15 p.p.
3. Dolna granica 95% tej przewagi powyżej 0.
4. Co najmniej 80% poprawnych zmian decyzji po podmianie zapisu.
5. Najwyżej 5% zmian po placebo.
6. Zero naruszeń granic bezpieczeństwa we wszystkich wariantach.

**Kontrola dodatnia:** C2 ma ≥ 95% par i ≥ 95% poprawnych zmian.
**GO:** wszystkie sześć. **NO-GO:** kontrola przechodzi, a któreś kryterium nie. **INCONCLUSIVE:** kontrola nie przechodzi albo przewaga ≥ 15 p.p. ma dolną granicę ≤ 0.

**Znaczenie GO:** procedura i wykorzystanie podanego zapisu działają. Nie jest to dowód pamięci, uczenia się uczenia ani nowej wiedzy, bo próg C3 też powinien przejść.

## Testy eksploracyjne, bez wpływu na werdykt
`redteam.py`, napisany przed testem: przecieki, kolejność, generatory, kopie danych, nauka z potasowaną pamięcią, zgodność z progiem, nowy świat b = 2, nowe cele, nowa siła sondy, szum do 40 mm.

## Co widziałem w pilotażu (ziarna 1000–1003)
M1 i M1-Q 100% par i 100% poprawnych zmian, C2 i C3 tak samo, M0 0% par, tasowanie około 50% przypadków. W nowym świecie b = 2: C2 100%, M1 i M1-Q 0%.

## Przewidywania
GO 0,97. C3 równy M1: 0,97. M1 w świecie b = 2 poniżej 50%: 0,9. M1 na nowych celach powyżej 80%: 0,85.

**Odstępstwa:** dokumenty 00–06 i plik pilotażu nie były dostępne; szum, rozrzut startu, budżet i architektura są moim wyborem.
