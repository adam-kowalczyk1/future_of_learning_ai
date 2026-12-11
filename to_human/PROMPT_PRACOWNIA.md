<!--
JAK UŻYĆ: wklej wszystko poniżej linii lokalnemu agentowi od pomiarów (gałąź pomiary-lokalne).
Kolejność: najpierw dokończ R4b (bieg główny + wersja trudniejsza b), potem ten projekt.
-->

Nowy projekt do kolejki, od początku do końca: **gra „Pracownia” — ramię odkrywa ukryte prawo i buduje odpowiedź**. Tylko symulacja: żadnych komend do ramienia ani portów szeregowych/USB, nawet jeśli ramię jest podłączone. Prawdziwe ramię (etap 5) wyłącznie za wyraźną zgodą użytkownika w rozmowie.

**Najpierw:** `git fetch origin main-h49min && git merge origin/main-h49min`. Przeczytaj w całości:
- `reports/Gra z ramieniem w symulacji.md` — projekt gry, gramatyka praw, uczniowie, miary, przewidywania P1–P7, etapy;
- `reports/Uogólnianie na nowe reguły.md` — co działa na nowe reguły, a co nie (podziały testowe, warianty „mózgu”);
- skill `pomiar-adaptacji-robota` (`SKILL.md`, `eksperymenty.md`) — pełna lista kroków obowiązuje.
Projekt gry to propozycja, nie dogmat: jeśli coś jest niewykonalne albo źle mierzy, popraw i zapisz dlaczego.

## Cel (bramka celu)
Zmierzyć, **ile prób potrzebuje uczeń, żeby odkryć prawo, którego nigdy nie widział**, i czy pomagają: (a) model językowy stawiający hipotezy, (b) mały „mózg” uczony na logach, (c) wspólny język z nauczycielem. Najtańsze znane drogi, które muszą być pobite: losowy uczeń, przegląd wszystkich praw po kolei, idealny uczeń bayesowski z wyborem akcji po zysku informacji.

## Etap 0 — wersja tekstowa, bez modelu językowego (CPU, ~0 USD)
1. Gramatyka praw G (7 rodzin: STAŁE, RÓŻNE, KOLEJNOŚĆ, LICZBA, MIEJSCE, ODWZOROWANIE, WARUNEK; spójniki I/LUB/NIE; zakres wiersz/kolumna/plansza; głębokość 1–3), sędzia w kodzie (nigdy LLM), generator plansz 3×3 z zapasem klocków (kolor, kształt, rozmiar widoczne; masa ukryta), ruch-pytanie na podkładce z kosztem 1 próby, zmiana prawa bez ostrzeżenia po 3 trafieniach z rzędu.
2. Rodzina pozagramatyczna G⁺ (np. symetria lustrzana kolumn, relacja między sąsiednimi wierszami), znana tylko generatorowi.
3. Podziały testowe, raportowane OSOBNO (według `reports/Uogólnianie na nowe reguły.md`): T0 znane prawa, nowe plansze; T1 nowe wartości atrybutu (ekstrapolacja); T2 nowe pary rodzina × atrybut × zakres; T3a nowe złożenia tej samej głębokości; T3b złożenia głębsze niż w treningu; T4 cała rodzina odłożona, w rotacji (rodzina testowa + osobna rodzina walidacyjna, trening na pozostałych 5); G⁺ (nowe dla wszystkich, także dla BAYES i WYCZERPUJĄCEGO, które znają G). Walidacja (dobór ustawień) wyłącznie na odłożonych elementach, osobno dla każdej warstwy — wynik z rozkładu treningowego tylko jako miara luki. Dla każdego prawa testowego licz **indeks pokrycia** (w ilu różnych prawach i kontekstach treningowych wystąpił każdy jego atom).
4. Testy generatora (muszą przejść przed czymkolwiek dalej): losowy uczeń osiąga kryterium z prawdopodobieństwem < 1/10 000; „ślepy” (bez przykładów) ≈ losowy; **test antyasekuracyjny** (żadne jedno wypełnienie nie spełnia więcej niż połowy praw zgodnych z przykładami — lekcja z pilota R4b, gdzie „naprawiaj wszystko naraz” wygrywał); test nowości przez kompresję dla rodzin T4 i G⁺; każda runda ma ≥ 2 poprawne wypełnienia.
5. Uczniowie: LOSOWY, WYCZERPUJĄCY, BAYES-EIG (z priorem długości opisu i priorem zmiany prawa), BAYES-MAP (asekurant, kontrola testu antyasekuracyjnego), BAYES bez priora zmiany (perseweracje, P6).
6. Policz dokładnie: wielkość przestrzeni praw na każdej głębokości i liczbę prób BAYES-EIG i WYCZERPUJĄCEGO do kryterium.
**Zatrzymaj się i zapytaj mnie po etapie 0**, z liczbami. Jeśli WYCZERPUJĄCY rozwiązuje prawa w kilku próbach za grosze, zaproponuj poszerzenie przestrzeni, zanim wydamy cokolwiek na tokeny.

## Etap 1 — model językowy i nauczyciel (tekst)
- LLM GOŁY (opis gry + historia) i **LLM + ELIMINACJA** (badany): model proponuje hipotezy jako wykonywalne predykaty w składni gramatyki, kod je eliminuje na całej historii, akcja po przybliżonym zysku informacji nad ocalałymi; na G⁺ model może proponować predykaty spoza G.
- Kanał nauczyciela: brak / pokaz / słownik znaczący / słownik z bezsensownymi aliasami losowanymi w każdej sesji / swobodny tekst / wiadomości przemieszane (kontrola negatywna). Sesja = prawo A, potem prawo B; miara = różnica różnic (B − A) względem ucznia bez kanału; do tego CIC (wpływ wiadomości na akcje) i wariant, w którym nauczyciel nie widzi jednego atrybutu.
- Model: zacznij od claude-haiku-5-5 (jak w R4b), identyfikator zapisany w każdym wyniku, wymuszony schemat JSON, pamięć podręczna odpowiedzi, przy każdym wywołaniu tokeny, USD, sekundy. **Zapisuj pełny tekst hipotez i przewidywań przy każdej próbie — nie odtwarzaj ich potem.**
- Pilot na 2 ziarnach → szacunek kosztu → **zapytaj mnie przed biegiem głównym, jeśli > 20 USD albo > 6 h**, z propozycją rdzenia.

## Etap 2 — MuJoCo z gotowymi ruchami (CPU)
- Scena: plansza z gniazdami, zapas, podkładka pytań, przyciski „Gotowe” i „?”, lampa (zmiana koloru geomu). Ciała: SO-101 (MJCF z MuJoCo Playground, sprawdź licencję) i SO-ARM100 z `src/sim/so100.py`.
- Ruchy wyłącznie jako prymitywy: `pick`, `place`, `probe`, `weigh`, `press`. Dwa tryby: **idealny chwytak** (weld, 100% wykonania — tryb główny) i **realny chwyt** (kontakt — tryb wtórny, mierzy udział błędów wykonania, P7).
- **To samo API co wersja tekstowa** (`OBS`/`ACT`/`EFF`/`LAMP`/`HYP`/`MSG`): uczeń przechodzi bez zmian. W logu osobno plansza zamierzona i osiągnięta (błąd rozumowania vs wykonania).
- Druga rodzina zadań (wymóg ≥ 2): wariant „Lampa przyczyn” (1–3 klocki na płycie czujnika, lampa według ukrytego prawa przyczynowego: cecha, koniunkcja, dysjunkcja, próg sumy mas, kolejność).

## Etap 3 — wspólne logi i „mózg”
- Wspólny format logów (tabela w raporcie gry; baza LeRobot v3 Parquet + flagi RLDS + kolumny `obs_text`, `act_text`, `intended_state`, `achieved_state`, `eff_text`, `outcome`, `is_question`, `hyp_text`, `pred_outcome`, `pred_prob`, `msg`, koszty). Ukryte etykiety (prawo, rodzina, przyczyna) w osobnym katalogu `hidden/`, nigdy na wejściu mózgu. Konwerter E9, R4, R4b do tego formatu (bez nowych biegów).
- Dane: miliony epizodów z wersji tekstowej (graczy LOSOWEGO i BAYES-EIG) TYLKO z rodzin treningowych.
- Warianty mózgu (transformer 5–25 mln parametrów, trening na Macu/MPS; **wynajem GPU tylko po mojej zgodzie**):
  - M0 — zwykły: przewiduje następny token zdań zdarzeń;
  - M1 — M0 + cel pomocniczy „nazwij rodzinę i parametry prawa” (w PGM pomógł na nowych parach, nie na ekstrapolacji);
  - M2 — meta-uczony w stylu MLC (Lake i Baroni 2023) na epizodach z losowymi gramatykami i **losowymi aliasami wartości**, żeby uczył się uczyć, a nie zapamiętywał rodziny;
  - M3 — wejście jako tokeny obiektów z atrybutami + współdzielony moduł reguły;
  - M4 — mózg proponuje hipotezy-programy, kod je sprawdza na historii (szukanie + weryfikacja), opcjonalnie uczenie w czasie testu — raportuj koszt na próbę;
  - kontrola negatywna — mózg uczony na logach z przemieszanymi lampami (przewaga musi zniknąć).
  Rdzeń porównania: układ 2×2 (meta-uczenie tak/nie × tokeny obiektów tak/nie); M1 i M4 obok. Dodatkowo **eksperyment dawki pokrycia**: ta sama liczba epizodów, różna liczba różnych praw w treningu.
- Kontrole: „ta sama plansza, inne prawo” (mózg musi zmienić akcję — inaczej czyta prawo ze sceny, nie z przykładów); poprawne odpowiedzi alternatywne liczone jako trafienie (sędzia sprawdza prawo, nie wzorzec).
- Sondy w stylu MetaOthello: czy z aktywacji da się odczytać, które prawo obowiązuje, i czy mózg trzyma kilka hipotez, dopóki dane ich nie rozróżnią.
- W teście wagi mózgu zamrożone (bez uczenia w czasie testu) — osobno raportuj wariant z uczeniem w czasie testu, jeśli go dodasz.

## Etap 4 — bieg główny
≥ 12 ziaren (24, jeśli efekty są rzędu kilku procent), obie rodziny zadań, tryb idealny jako główny; pary po ziarnie (te same prawa i plansze dla wszystkich uczniów), `sign_flip_p` i bootstrap mediany. Prerejestracja w `PREREG.md` PRZED pierwszym wynikiem, z przewidywaniami P1–P7 z raportu gry (z prawdopodobieństwami) i dodatkowo:
- przewidywania U1–U11 z `reports/Uogólnianie na nowe reguły.md` (każde z warunkiem obalenia), w szczególności: M2 osiąga ≥ 0,8 wyniku znormalizowanego na T2 i T3a, ale nie na T3b i T4; tylko szukanie z weryfikacją (M4, LLM + ELIMINACJA) przechodzi T4, przy co najmniej 10× wyższym koszcie; na G⁺ wszystkie mózgi cenzurowane; żaden uczeń nie pobija BAYES-EIG na G. Progi ustal po etapie 0 i pilocie.

**Miary:** główna — próby do kryterium (3 trafienia z rzędu na świeżych planszach; budżet 30; brak kryterium = wynik cenzurowany) osobno na T0, T1, T2, T3a, T3b, T4 i G⁺; współgłówna — pole pod krzywą skumulowanego sukcesu; dalej: wynik znormalizowany między losowym a BAYES-EIG, bity na akcję, odsetek pytań falsyfikujących, perseweracje po zmianie prawa, odzyskanie prawa (równoważność `HYP` z prawdą na całej przestrzeni), pętle powtórzeń, błąd wykonania vs rozumowania, koszt (USD, sekundy, kroki symulacji, godziny trenowania; koszt z góry generowania danych i treningu mózgu osobno). Nowe miary w nowym pliku — `src/eval/` jest zamrożone.

## Etap 5 — prawdziwe ramię
NIE uruchamiaj. Przygotuj tylko listę tego, co byłoby potrzebne (klocki z drukarki 3D, plansza z gniazdami, minuty resetu jako koszt), i czekaj na wyraźną zgodę użytkownika.

## Zatrzymaj się i zapytaj mnie
Po etapie 0 (z liczbami); przed biegiem głównym z modelem językowym (> 20 USD albo > 6 h); przed wynajmem GPU albo czymkolwiek płatnym; przed czymkolwiek poza symulacją; jeśli którykolwiek test generatora nie przechodzi i nie umiesz go naprawić bez zmiany projektu.

## Raporty
Po każdym etapie krótki status w `to_human/STAN_POMIAROW.md`; po etapie 0 i po biegu głównym raport po polsku według szablonu skilla (`to_human/RAPORT_PRACOWNIA_E0.md`, `to_human/RAPORT_PRACOWNIA.md`). Wynik „mózg nie uogólnia” albo „model językowy nie pomaga” zapisz tak samo starannie jak każdy inny.
