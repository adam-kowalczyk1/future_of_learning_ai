# Gdzie znika przewaga? Trzy analizy na istniejących danych (2026-12-11)

Bez nowych pomiarów: wszystko z zapisanych albo odtworzonych biegów. Odtworzone zgadzają się z zapisanymi co do liczby (E1: 36 z 36, R4: 144 z 144). Wyjątek: jedną z 48 sesji G⁺ dało się odczytać tylko częściowo. Koszt: 0 USD.

## 3. Pracownia G⁺ — zero ma dwie różne przyczyny

| Uczeń | Czy może zaproponować prawo spoza gramatyki? | Co się stało |
|---|---|---|
| M4, BAYES (wszystkie wersje), przegląd po kolei | **Nie.** Wybierają tylko z listy praw | Zero **z konstrukcji**, nic o nich nie mówi |
| Mózgi M0–M3, M23 | Nie proponują praw, tylko ruchy | – |
| Model z eliminacją hipotez | Tak | **Próbował w 34 z 36 sesji, 157 razy. Prawdziwych: 0** |
| Goły model | Tak | Żadnego konkretnego prawa; w 1 z 12 sesji podejrzewał „ograniczenie między wierszami" |

Co się stało ze 157 propozycjami modelu z eliminacją:
- **119** od razu sprzecznych z historią,
- **31** sprawdzonych próbą i obalonych,
- **5** niesprawdzonych (nie dały się zagrać albo skończył się budżet),
- **2** nieczytelne,
- **0 błędnie odrzuconych**, bo prawdziwej nie było ani jednej.

Budżet nie był przeszkodą: bez limitu zapytań padły 144 propozycje w 12 sesjach, też bez trafienia.

**Dlaczego:** model nie wychodzi myślą poza gramatykę. Co najmniej 88 ze 157 propozycji „spoza listy" to zwykłe prawa z listy zapisane w Pythonie. Prawa G⁺ polegają na porównaniu jednego wiersza z drugim, a takie były tylko 3 różne propozycje, żadna trafna.

**Dwie wady samej gry:**
- Pytanie w prawach G⁺ **zawsze daje TAK**, więc nic nie mówi. Goły model zmarnował tak 203 z 360 ruchów.
- Przy prawach „sąsiednie wiersze, kolor" (5 z 12 sesji) kod nawet po trafnej propozycji umiałby zagrać ją tylko w ok. 40% rund.

## 2. R4 — jeden model czy pięć tuż po zmianie tarcia

| | Błąd przewidywania: 1 / 5 modeli | Ta sama komenda | Błąd do celu po 5 pchnięciach: 1 / 5 modeli | Trafione cele: 1 / 5 modeli |
|---|---|---|---|---|
| Kwadrat, tarcie ×0,5 | 6,5 / 6,2 mm | 58% | 8,6 / 8,1 | 90% / 93% |
| Kwadrat, tarcie ×2 | 9,7 / 9,5 mm | 58% | 22,6 / 21,4 | 61% / 64% |
| Prostokąt, tarcie ×0,5 | 7,3 / 6,6 mm | 45% | 11,4 / **9,1** | 72% / **87%** |
| Prostokąt, tarcie ×2 | 7,4 / 6,4 mm | 45% | 11,6 / **9,4** | 72% / **86%** |

(W chwili zmiany, przed pierwszym nowym pchnięciem. Błąd do celu = milimetry + stopnie. Pogrubione: różnica pewna, p ≤ 0,01.)

- **Kwadrat: przewaga ginie w wyborze ruchu.** Pięć modeli przewiduje odrobinę lepiej, ale zwykle wybiera to samo pchnięcie i nie dochodzi do celu pewnie szybciej.
- **Prostokąt: przewaga nie ginie.** Pięć modeli wybiera trochę inne pchnięcia (mediana: 3° i 2 mm) i jest bliżej celu już od pierwszego.
- **Przewaga jest od startu, nie z nauki po zmianie.** Po 300 pchnięciach błąd przewidywania spada u wszystkich tylko o 3–6%.
- **Wybieranie ćwiczeń po rozbieżności nic nie daje:** pięć modeli na losowych ćwiczeniach wypada tak samo.

## 1. E1 — czy model ciała jest słaby przy drobnych korektach

Gaworzenie dało ok. 15 000 przykładów:

| Odległość od celu | Przykładów | Błąd, zdrowe ramię | Błąd zaraz po usterce U1 / U6 | Błąd po 16 próbach U1 / U6 |
|---|---|---|---|---|
| < 1 cm | 2 091 (14%) | 5 mm | 28 / 24 mm | 20 / **22** mm |
| 1–3 cm | 5 345 (36%) | 5 mm | 93 / 55 mm | 34 / 35 mm |
| > 3 cm | 7 564 (50%) | 6–7 mm | 164 / 25 mm | 63 / 22 mm |

(Błąd położenia końcówki przewidziany na 0,3 s naprzód. U1 = słabszy silnik, U6 = martwa strefa napędu. U2, zablokowany staw, pominąłem w tabeli: cel jest tam prawie zawsze nieosiągalny.)

- **Podejrzenie się nie potwierdza.** Przy celu przykładów jest rzeczywiście mniej, ale błąd nie jest tam większy: wszędzie ok. 5 mm.
- **Jest jednak coś obok:** te 5 mm to stała podłoga. Przy najdrobniejszych korektach samo ramię rusza się w tym czasie o ok. 4 mm, więc model myli się o więcej, niż wynosi ruch. Takich przykładów było tylko 9%.
- **Porażkę z klasyką lepiej tłumaczy usterka.** Po niej błąd przy celu rośnie z 5 do ok. 25 mm i 16 prób prawie go nie naprawia, zwłaszcza przy martwej strefie (24 → 22 mm), która psuje właśnie drobne korekty. Klasyka zna budowę usterki i dopasowuje tylko kilka liczb.

## Czego to nie mówi

- To analizy po fakcie, nie były zapisane z góry. Wskazują, gdzie szukać, ale nie są werdyktami.
- W E1 związek z porażką wobec klasyki to wniosek pośredni, nie pomiar.
- W R4 część błędu to szum, którego nikt nie przewidzi.

## Dopisek: G⁺ po naprawie (2026-12-11)

Naprawiłem obie wady gry i powtórzyłem model z eliminacją na 12 prawach G⁺ (2,67 USD).

- **Wynik: nadal 0 z 12.** Tym razem to wina modelu, nie gry.
- **Gra jest do wygrania:** uczeń, który zna listę sześciu praw G⁺, wygrywa w 5–6 ruchach na każdym z tych 12 praw.
- **Model próbował:** 309 propozycji spoza listy, żadna prawdziwa.
