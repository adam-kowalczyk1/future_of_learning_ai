# E34: ramię SO-101 łapie biały rysik z obrazu kamer (symulacja)

## Etap 1: dwie kamery (nieruchoma kolorowa i czarno-biała na nadgarstku)

Sprawdzian 2026-12-26 17:53–18:02, raz, na końcowej wadze `logs/E34/ruch3/siec_egzamin.pt`, po 1000 nowych prób na warunek, ziarno 5000. Progi zapisane przed pierwszą oceną ucznia (`E34_KRYTERIA.md`, commit 9bf87432).

| Sprawdzian | Wynik (95%) | Próg | |
|---|---|---|---|
| S1 blisko | 68,3% (65,4–71,2) | 50% | zaliczony |
| S2 gdziekolwiek w zasięgu | 75,8% (73,1–78,5) | 80% | **niezaliczony** |
| S3 dłoń do 5 cm/s | 74,1% (71,4–76,8) | 60% | zaliczony |
| S4 rysik znika na 0,5–2 s | 71,6% (68,8–74,4) | 50% | zaliczony |
| Zasłonięte obrazy | 0,0% (0 z 1000) | najwyżej połowa S2 | zaliczony: sieć naprawdę patrzy |
| 20°/s (bez progu, warunek gotowości) | 71,2% (68,4–74,0) | działa | działa |

**Wniosek: sieć łapie, ale główny próg S2 nie jest spełniony.** W S2: 13,5% prób kończy uderzenie w dłoń (zawsze zanim dłoń puści rysik), 5,3% upuszczenie, 5,4% brak chwytu w 12 s. Odsetki policzone drugi raz, osobno, z plików npz: zgodne.

Ograniczenia: jedno ziarno nauki, tylko symulacja; w S2 było 4 „wybuchy” fizyki na 1000 prób, liczone jako niezaliczone. Kamery z etapu 1 nie są docelowe.
Wcześniejsze nieudane podejście: `uczen1` (1–2%, oczy i ruch uczone naraz, za mało kroków). Przebieg: `budzet.md`.

## Etap 2: jedyna kamera D415 na nadgarstku (w toku)

Ustawienie dopasowane do prawdziwej klatki z ramienia; szczegóły w `E34_PROJEKT.md`.
