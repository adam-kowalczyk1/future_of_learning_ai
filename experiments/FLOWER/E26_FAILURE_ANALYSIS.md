# Dlaczego robot E26 nie nauczył się podnosić

Analiza z nocy 17/18 grudnia 2026. Źródła: E26.1B (zamrożone kryteria, [raport](../../to_human/RAPORT_E26_1B.md)), pokrycie doświadczeń, analiza przyczyny napisana przed wynikami, diagnoza wyobraźni modeli i FLOWER. Oznaczenia: **[Z]** zmierzone, **[W]** wniosek, **[H]** hipoteza.

## Odpowiedź

Podnoszenie nie udaje się z powodu **łańcucha trzech braków**, a nie jednej wady modelu:

1. **Brak doświadczenia.** **[Z]** W 2000 ruchach ani razu nie było utrzymanego uniesienia, a ściskanie z jazdą w górę trwało łącznie 0,45 s.
2. **Wybór ruchów nie był skierowany na brakujące doświadczenie.** **[Z]** Ciekawość szukała niezgody modeli. Modele nie potrafiły sobie wyobrazić uniesienia: najwyżej 24 mm, ponad 10 mm tylko u 0,075% wyobrażonych ruchów. Nie mogły się więc co do niego nie zgadzać.
3. **Robot nie mógł powtórzyć próby w tej samej sytuacji.** **[Z]** Przedmiot zostawał tam, gdzie spadł, a nowy pojawiał się co 20 ruchów. **[H]** Bez powtórzeń częściowy sukces („przez chwilę uniósł”) nie może się stać punktem wyjścia do następnej próby.

Budowa modelu (składanie dotyków) **nie jest** główną przyczyną. **[Z]** Dwa modele składające wypadły gorzej, a nie lepiej. **[W]** Nie da się jej jednak całkiem oczyścić, dopóki model nie zobaczy prawdziwych uniesień.

## Lista przyczyn z polecenia

| Możliwa przyczyna | Ocena | Na czym oparta |
|---|---|---|
| brak doświadczenia | **główna** | 0 uniesień; przy dotyku boku przedmiot jechał z chwytakiem w 5% kroków w życiach i w 88% w podniesieniach **[Z]** |
| reprezentacja kontaktów | **częściowa** | obie szczęki są blisko przedmiotu, ale nacisk z przeciwnych stron widać tylko w ok. 20% kroków podnoszenia (po wynikach, eksploracyjnie) **[Z]** |
| niedostateczne pokrycie przestrzeni działań | **tak, ale to inna nazwa punktu 1** | dwustronny dotyk w 52 z 2000 ruchów **[Z]** |
| ograniczenie modelu świata | **niepotwierdzone** | składanie dotyków nie pomogło; bez danych z uniesieniami nie da się rozstrzygnąć **[Z/W]** |
| brak planowania | **nieistotne na tym etapie** | nie ma czego planować, skoro model nie przewiduje uniesienia **[W]** |
| niewłaściwy mechanizm eksploracji | **tak** | ciekawość szuka tego, czego model nie wie, a nie tego, czego robot nie umie. We FLOWER ta sama ciekawość (B2) nie osiągnęła celu w żadnym z 24 światów, a mechanizm z zamiarem w 13 **[Z]** |
| brak wykorzystania częściowych sukcesów | **tak** | robot nie pamiętał „najwyżej uniesionych” prób i nie wracał do nich **[Z]** |

## Czy robot jest aktywny, ale nie rozwija umiejętności?

**Tak, i to można zmierzyć. [Z]** Ciekawość zwiększyła liczbę zdarzeń prawie 3 razy (poruszony przedmiot w 82% ruchów zamiast 29%). Nie poprawiła ani przewidywania na egzaminie, ani żadnej umiejętności. Robot był bardzo aktywny, a nie nauczył się niczego nowego.

**Czy robot dobrze przewidywał własną porażkę? [Z]** Tak: dla każdego ruchu przewidywał, że przedmiot nie zostanie uniesiony, i prawie zawsze miał rację. Dokładnie taki przypadek opisuje [teoria](THEORY_OF_INTENTION.md), część 2: przewidywanie jest dobre, a zamiar daleko.

## Wniosek z FLOWER dla robota

We FLOWER zamiar osiągał tylko uczeń, który łączył **zamiar** (cel do pobicia), **model świata** i **niepewność** co do skutków. W trudnym trybie H, gdzie pierwszy ślad zdarza się w 0,3% losowych prób, nie osiągnął go jednak nikt w 400 próbach. Robot jest bliżej trybu H niż S.

**Transfer do robota:** sprawdzony w małym eksperymencie bez nauki modelu. Wyniki w [NIGHT_FINAL_REPORT.md](NIGHT_FINAL_REPORT.md).

## Dopisek po E26.1C i transferze (18 grudnia, 2:25)

- **Brak doświadczenia potwierdza się jako główna przyczyna.** Ten sam model, nauczony z 101 uniesieniami, które robot przeżył sam, zauważa 36% uniesień zamiast 0%. Błąd przy podnoszeniu spada o 18,6% (próg 20%, werdykt NIEROZSTRZYGNIĘTE).
- **Mechanizm eksploracji też.** Te uniesienia przyniosła reguła „zamiar + powtarzalna sytuacja”, bez żadnej nauki modelu: 5 z 16 żyć, wobec 1 z 16 w sytuacji jak w E26.
- **Częściowe sukcesy da się wykorzystać.** Robot pamiętał najwyższe chwilowe uniesienia i wracał do nich. Mój opis zamiaru (chwilowa wysokość) nagradzał jednak także podrzucanie.
