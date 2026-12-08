"""Statystyki epizodów z historia.jsonl panelu SO-101 (zdarzenia: user, observation, assistant, movement, error, system).

Użycie: python analiza_historii.py historia.jsonl > statystyki.json
Opóźnienie wywołania modelu = czas od zdarzenia „observation” (kadry gotowe) do następnego „assistant”
(odpowiedź sparsowana); znaczniki mają rozdzielczość 1 s. Model i tryb myślenia nie są zapisane w historii.
"""
import json, re, statistics, sys
from datetime import datetime

events = [json.loads(line) for line in open(sys.argv[1], encoding="utf-8")]
when = lambda e: datetime.fromisoformat(e["time"])
starts = [i for i, e in enumerate(events) if e["kind"] == "user"]
WAIT = re.compile(r"czekam|wstrzymuj|nie ruszam")
IMAGE = re.compile(r"rozmy|rozmaz|nie przyszedł|zabrakło obrazu|czarny")
out = []
for a, b in zip(starts, starts[1:] + [len(events)]):
    run = events[a:b]
    # Odpowiedź modelu w pętli zadania stoi zaraz po obserwacji; inne (np. test połączenia po zatrzymaniu) pomijam.
    replies = [e for i, e in enumerate(run) if e["kind"] == "assistant" and run[i - 1]["kind"] == "observation"]
    latency = [(when(e) - when(run[i - 1])).total_seconds() for i, e in enumerate(run) if e in replies]
    observing = [(when(e) - when(run[i - 1])).total_seconds() for i, e in enumerate(run)
                 if e["kind"] == "observation" and i]
    stopped = next((e for e in run if e["kind"] == "system" and "zatrzymania" in e["message"]), None)
    moves = [json.loads(e["message"].split(" → ")[0])["akcja"] for e in run if e["kind"] == "movement"]
    last = stopped or (replies[-1] if replies else run[0])
    out.append({
        "start": run[0]["time"], "polecenie": run[0]["message"][:120],
        "czas_s": (when(last) - when(run[0])).total_seconds(),
        "wywołania_modelu": len(replies),
        "ruchy_wykonane": {name: moves.count(name) for name in sorted(set(moves))},
        "ruchy_odrzucone_przez_kontroler": sum(e["kind"] == "error" and e["message"].startswith("{") for e in run),
        "zatrzymane_ręcznie": stopped is not None,
        "kadr_wspomniany_w_turach": {name: sum(word in e["message"].lower() for e in replies)
                                     for name, word in (("z góry", "z góry"), ("z boku", "z boku"), ("z nadgarstka", "nadgarst"))},
        "opóźnienie_modelu_s": latency and {"mediana": statistics.median(latency), "maks": max(latency),
                                           "średnia": round(statistics.mean(latency), 1)},
        "obserwacja_s_mediana": observing and statistics.median(observing),
        "tury_czekania_na_ludzi_lub_obraz": sum(bool(WAIT.search(e["message"].lower())) for e in replies),
        "tury_z_problemem_obrazu": sum(bool(IMAGE.search(e["message"].lower())) for e in replies),
    })
json.dump(out, sys.stdout, ensure_ascii=False, indent=1)
