# E35: ramię SO-101 kręci rysikiem (Apple Pencil 1. gen.), symulacja

Prośba użytkownika z 2026-12-26: po łapaniu ramię ma „normalnie kręcić tym Apple Pencilem w jakiś fajny, cool sposób”. Ruch ma wymyślić sieć ucząca się od zera; nie piszemy go ręcznie.

## Trzy poziomy, od najłatwiejszego
1. **Śmigło:** rysik mocno w szczękach, obraca się cały nadgarstek. Zakres stawu to ok. 320°, więc nie da się kręcić bez końca.
2. **Wahadło między szczękami:** szczęki lekko puszczają i rysik obraca się w nich od rozpędu i ciężaru. Sprawdzenie geometrii (co 10°, model z D415): swobodne są tylko dwa odcinki po ok. 90°. Dalej koniec rysika uderza w chwytak albo kamerę, więc **pełny obrót między szczękami jest niemożliwy**.
3. **Podrzut z pół obrotem:** pełne kręcenie wymaga wypuszczenia rysika. Przy locie 0,42 s trzeba ok. 2,1 m/s w górę i 430°/s obrotu; czy silniki to dadzą, jeszcze nie sprawdzono.

`animacja.py` to pokaz z ruchem wpisanym ręcznie (prośba użytkownika), bez nauki i bez sił. Nie jest wynikiem ani wzorem dla sieci.

## Sonda możliwości (`czy_mozliwe.py`, ziarno 0, 40 s, 2026-12-26)
Losowe szukanie ślepych ruchów okresowych, próby po 4 s, bez żadnej nauki. Najwięcej z rysikiem utrzymanym do końca: 120°; najwięcej przed wypadnięciem: 215°. Najlepszy ruch powtórzony na 16 różnych fizykach utrzymał rysik tylko w 12% z nich.
Wniosek: wahadło między szczękami jest w tym modelu możliwe, ale ślepy ruch jest kruchy. Kąt 215° dotyczy rysika, który zaraz potem wypadł, więc nie przeczy granicy z geometrii.

## Nauka
Nagroda za kąt obrotu rysika względem chwytaka, dopóki rysik jest trzymany; kara za upuszczenie, uderzenie w stół i szarpanie. Wiele światów naraz, losowe tarcie, masa i siła silników. Najpierw nauczyciel ze stanem z symulatora, potem ewentualnie uczeń z D415. Kryteria zapiszemy osobno, przed oceną.

## Ryzyka przeniesienia
Obrót w szczękach zależy od tarcia, luzu przekładni i bardzo lekkiego docisku, którego prawdziwe serwo może nie umieć utrzymać. Potrzebuje też ruchów dużo szybszych niż bezpieczne 10°/s z procedury R1. Prawdziwe ramię: tylko po osobnej zgodzie.
