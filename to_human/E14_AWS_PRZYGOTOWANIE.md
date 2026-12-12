# E14 na AWS — przygotowanie (nic płatnego nie jest uruchomione)

**Stan:** AWS CLI v2 (2.43.7) zainstalowane w katalogu domowym, bez uprawnień administratora; polecenie `aws login` jest dostępne. Skrypty w `scripts/aws/`. Żadna maszyna, dysk ani alarm nie zostały utworzone.

## Koszt (us-east-1, g6.8xlarge: 1× NVIDIA L4 24 GB, 32 vCPU, 128 GB RAM)

| pozycja | stawka | na godzinę |
|---|---|---|
| maszyna (Linux, On-Demand, cena od Ciebie) | 2,0144 USD/h | 2,0144 |
| dysk gp3 100 GB | ok. 0,08 USD za GB-miesiąc | ok. 0,011 |
| publiczny adres IPv4 | 0,005 USD/h | 0,005 |
| wysyłka wyników z AWS | ok. 1 GB, mieści się w darmowym limicie | ok. 0 |
| **razem** | | **ok. 2,03 USD/h** |

- **Pomiar skalowania:** bezpiecznik 2 h, czyli najwyżej ok. 4,10 USD (spodziewane ok. 1 h, ok. 2 USD).
- **Bieg główny:** bezpiecznik 36 h, czyli najwyżej ok. 73 USD.
- **Razem najwyżej ok. 77 USD**, w budżecie 80 USD. Jeśli pomiar pokaże, że bieg główny nie zmieści się w 36 h, zaproponuję mniejszy rdzeń zamiast podnosić limit.

## Bezpieczniki
1. **Wyłączenie po czasie:** przy starcie maszyna planuje własne wyłączenie (`shutdown -h +LIMIT`). Jest uruchamiana z ustawieniem „wyłączenie = usunięcie” (`instance-initiated-shutdown-behavior terminate`), a dysk ma `DeleteOnTermination`, więc po czasie znika maszyna i dysk.
2. **Ręczne usunięcie:** `scripts/aws/uruchom.sh usun ID`.
3. **Skrypt startowy** odmawia działania bez `POTWIERDZONE=tak`.
4. **Dostęp:** tylko SSH z Twojego adresu IP, klucz `~/.ssh/e14.pem`.
5. **Alarm budżetu (proponuję, nie utworzyłem):** AWS Budgets na 60 i 80 USD z powiadomieniem mailowym. Pierwsze dwa budżety są darmowe. To trwała zmiana na koncie, więc utworzę go tylko po Twoim „tak”.

## Co musisz zrobić Ty
1. **Zalogować się tymczasowo** w terminalu: `aws login` (logowanie przez przeglądarkę, tymczasowe dane) albo przez IAM Identity Center (`aws configure sso`). Ja żadnych kluczy nie wpisuję ani nie tworzę.
2. **Poprosić o limit:** w konsoli AWS → Service Quotas → EC2 → „Running On-Demand G and VT instances” = co najmniej 32 vCPU w us-east-1. Nowe konta mają tu zwykle 0.
3. **Uwaga na Free Plan:** konta na planie darmowym mogą mieć ograniczony dostęp do maszyn z kartą graficzną. Jeśli AWS będzie wymagał przejścia na Paid Plan, zatrzymam się i zapytam; sam niczego nie zmienię.

## Pomiar skalowania (`scripts/aws/bench_skalowanie.py`)
Komórka pomiarowa = ramię A, wszystkie prawa, 1/10 pełnego budżetu (24 tys. ruchów, 800 kroków nauki). Kolejno 1, 4 i 8 komórek liczonych naraz; co 5 s zapis obciążenia procesora, RAM, karty i pamięci karty. Wynik w `logs/E14/aws_bench.json`: czas komórki i liczba komórek na godzinę przy każdej równoległości. Z tego policzę czas i koszt biegu głównego.

**Czego nie sprawdziłem:** pomiar zadziałał na Macu tylko do startu komórki. Do końca nie doszedł, bo Mac był w pełni obciążony innymi zadaniami. Nazwę obrazu maszyny (Deep Learning AMI z PyTorch) w `uruchom.sh` trzeba potwierdzić po zalogowaniu poleceniem `aws ssm get-parameters-by-path --path /aws/service/deeplearning/ami/x86_64`.
