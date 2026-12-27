# Najpierw wyjmij zasilacz z gniazdka

Stan na 27.12.2026

**Przyczyna nie jest jeszcze udowodniona, a opisu takiej samej usterki nie udało się znaleźć.** Pomiary zawężają ją jednak do zasilacza i jego podłączenia: USB zrywa się dopiero po włożeniu jego wtyczki do płytki, także gdy zasilacz jest wyłączony. Zostają dwa główne podejrzenia, na razie równorzędne: **zakłócenia z sieci wchodzące przewodem zasilacza** albo **zły styk lub naprężenie złącza na płytce**. Rozdzieli je darmowy test na kilka minut. Podeprzyj ramię i wyłącz zasilacz. Sprawdź, że USB nadal się zrywa. Potem **wyjmij cały zasilacz z listwy lub gniazdka, a jego wtyczkę zostaw w płytce**, nie ruszając przewodu. Licz zerwania przez 3 minuty. Jeśli ustaną, winna jest droga przez sieć i następnym krokiem jest inny zasilacz. Jeśli nie ustaną, sprawdź wtyczkę, przewód i płytkę. Do tego czasu nie uruchamiaj ruchu ramienia.

> **Wynik testu 1, 27.12, 14:40:** zasilacz wpięty wszędzie: 72–76 zerwań na minutę (14:23–14:24). Po wyjęciu ze ściany, z wtyczką zostawioną w płytce: ostatnie zerwanie o 14:40:02, potem zero do 14:41:26. Wskazuje to na drogę przez sieć i zasilacz, a nie na luźny styk przy płytce. Spokój trwał na razie ok. 1,5 minuty, a powrót zrywania po ponownym wpięciu do sieci nie jest jeszcze sprawdzony.

## Zrywa się tylko z wtyczką zasilacza

| Układ | Wynik pomiaru |
|---|---|
| Samo USB | stabilnie |
| USB i serwa, bez zasilacza | **0 zerwań w 8 minut** |
| To samo i zasilacz wyłączony | **80–116 zerwań na minutę** |
| Zasilacz włączony | nadal zrywa, najdłużej kilka sekund spokoju |
| Zasilacz włączony, MacBook na baterii | 11–65 zerwań na minutę |

Dwa huby, kilka gniazd i więcej niż jeden kabel nie zmieniły wyniku, a kamera D415 na drugim hubie działa stabilnie. **To osłabia podejrzenie wobec Maca, huba i kabla USB.** Sam sterownik w Macu też słabo pasuje, bo bez zasilacza płytka działa.

Skoro wyłączony zasilacz szkodzi tak samo jak włączony, prąd silników, przeciążenie i spadek napięcia nie wystarczą jako wyjaśnienie. W obu stanach wspólne są przewód, wtyczka i połączenie masy, czyli wspólnego „minusa”.

## Dwa podejrzenia pasują, żadne nie ma dowodu

**Zakłócenia przez przewód zasilacza.** *Udokumentowane:* wyłącznik listwy może odcinać tylko jeden z dwóch przewodów, więc „wyłączony” nie zawsze znaczy „odłączony od sieci” ([pomiar autora bloga](https://blog.jgc.org/2026/01/the-european-schuko-socket-bothers-me.html)). Zasilacze mają też kondensatory, które przepuszczają mały prąd z sieci na stronę wyjścia ([EEVblog](https://www.eevblog.com/forum/beginners/usb-power-supply-sparks-usb-shieldground-to-mains-earth-via-y-cap/)). Różnice potencjału masy mogą powodować błędy danych USB ([Texas Instruments](https://ti.com/lit/pdf/slla601)). *Wniosek, nie fakt:* taka droga może działać także tutaj. Zwykły prąd upływu jest na to zbyt słaby, potrzebne byłyby szybkie zakłócenia albo dodatkowo zły styk.

**Styk lub naprężenie.** *Wniosek:* wtyczka albo sztywny przewód może naciskać na płytkę i ruszać pękniętym lutem albo gniazdem USB. Pasuje to do obu stanów zasilacza i do tego, że 24.12 ramię działało. Nikt tego jeszcze nie sprawdził.

**Cofanie prądu do USB jest mało prawdopodobne, jeśli to płytka Waveshare.** Na jej schemacie USB i zasilanie serw rozdzielają diody, a masa jest wspólna ([schemat](https://files.waveshare.com/wiki/Bus-Servo-Adapter-%28A%29/Bus%20Servo%20Adapter%20%28A%29-Sch.pdf)). Marka płytki nie jest jednak znana, a kopia lub uszkodzona płytka może zachowywać się inaczej.

Najbliższe opisane przypadki różnią się od tego jednym: tam zasilanie było włączone. W sterowniku ODrive USB zrywało się przez złe prowadzenie masy. Pomogła zmiana połączenia masy, a izolator USB nie pomógł ([wątek ODrive](https://discourse.odriverobotics.com/t/usb-reliability-when-in-axis-state-closed-loop-control/3607)). W płytce RAMPS winne było zasilanie z dwóch źródeł naraz ([forum V1E](https://forum.v1e.com/t/solved-arduino-disconnects-when-12v-plugged-in/10042)). Reddit i Discord nie zostały przeszukane.

## Rób testy po kolei, od darmowych

**Zasady bezpieczeństwa na każdy test:**

- Zasilacz serw ma dawać **6–6,5 V. Nigdy 12 V i nigdy powyżej 7,4 V.** Wersja serw 7,4 V ma u Waveshare zakres 4–7,4 V ([Waveshare](https://docs.waveshare.com/ST3215_Servo)). Niektóre sklepy podają więcej, ale trzymaj się niższej granicy.
- **Nie otwieraj zasilacza** i nie mierz niczego w gniazdku.
- **Podeprzyj ramię** przed każdą zmianą zasilania, bo może opaść. Moment serw ma być wyłączony.
- Jeśli zasilacz brzęczy, pachnie spalenizną, jest gorący lub pęknięty albo metal „mrowi”, odłącz go od sieci i już go nie używaj.

| Krok | Co zrobić | Co oznacza wynik |
|---|---|---|
| **1** | Test z początku raportu. Potem włóż zasilacz z powrotem do sieci i sprawdź, czy zrywanie wraca | Ustaje i wraca: droga przez sieć, idź do 3. Ustaje i nie wraca: możliwe, że poruszył się styk, idź do 2. Nie ustaje: idź do 2 |
| **2** | Odłącz USB i zasilacz od sieci. Obejrzyj gniazda, poszukaj luźnych przewodów i wtyczki, która się chwieje. Włóż wtyczki ponownie i podeprzyj przewód, żeby nie ciągnął płytki | Poprawa: styk lub naprężenie. Bez zmian: idź do 3 |
| **3** | Podłącz inny, markowy zasilacz 6 V. Jeśli 24.12 działał inny niż teraz, zacznij od tamtego | Stabilnie: wymień stary zasilacz. Nadal zrywa: idź do 4 |
| **4** | Podłącz płytkę prosto do MacBooka na baterii, bez innych urządzeń, także bez kamer | Stabilnie: droga przez inne urządzenie. Nadal zrywa: idź do 5 |
| **5** | Wypróbuj drugą płytkę tego samego typu | Stabilnie: stara płytka jest uszkodzona |

**Przed krokiem 3 zmierz nowy zasilacz**, zanim dotknie płytki: miernik na napięcie stałe, czerwona sonda w środku wtyczki, czarna na zewnątrz. Wynik ma być 6–6,5 V **bez znaku minus**. Na schemacie Waveshare okrągłe gniazdo nie ma zabezpieczenia przed odwrotną biegunowością, więc pomyłka może zniszczyć płytkę i serwa. Przy innej płytce najpierw sprawdź oznaczenie biegunów. Wtyczka dla Waveshare to 5,5 × 2,1 mm ([dokumentacja](https://docs.waveshare.com/Bus_Servo_Adapter_A)).

**Izolatora USB na razie nie kupuj.** Może pomóc przy problemie z masą, ale nie naprawi styku ani wadliwego zasilacza.

## Kiedy uznać sprawę za naprawioną

Naprawa jest potwierdzona, gdy układ, który wcześniej zawodził, wytrzyma **10 minut bez zerwania** przy wyłączonym i kolejne 10 przy włączonym zasilaczu, z wyłączonym momentem. Dopiero potem wróć do ruchu według zwykłej procedury. To ważne, bo we wcześniejszej próbie na tym ramieniu serwa trzymały moment także po wyjęciu kabla USB. Zerwane USB nie jest więc wyłącznikiem.

Test 1 zyska na wartości, jeśli zapiszesz też trzy brakujące informacje: **napis na płytce, etykietę zasilacza i sposób jego wyłączania** (listwa, przycisk czy wyjęcie z gniazdka). Wystarczą zdjęcia. Trzeba też ustalić, czy to ten sam zasilacz co 24.12.

## Źródła

Pomiary pochodzą z testów z 27.12.2026, a uwaga o momencie z lokalnego pliku `experiments/R1/PROCEDURA.md`.

- [Schemat Waveshare Bus Servo Adapter (A)](https://files.waveshare.com/wiki/Bus-Servo-Adapter-%28A%29/Bus%20Servo%20Adapter%20%28A%29-Sch.pdf): diody, wspólna masa, gniazdo zasilania
- [Waveshare: płytka](https://docs.waveshare.com/Bus_Servo_Adapter_A) i [Waveshare: serwa](https://docs.waveshare.com/ST3215_Servo): złącze i zakres napięć
- [Texas Instruments SLLA601](https://ti.com/lit/pdf/slla601): masa i błędy USB
- [jgc.org](https://blog.jgc.org/2026/01/the-european-schuko-socket-bothers-me.html): listwa odcinająca jeden przewód
- [EEVblog](https://www.eevblog.com/forum/beginners/usb-power-supply-sparks-usb-shieldground-to-mains-earth-via-y-cap/): prąd upływu w zasilaczach (dyskusja na forum)
- [ODrive](https://discourse.odriverobotics.com/t/usb-reliability-when-in-axis-state-closed-loop-control/3607) i [V1E](https://forum.v1e.com/t/solved-arduino-disconnects-when-12v-plugged-in/10042): podobne, ale nie takie same przypadki (relacje użytkowników)
