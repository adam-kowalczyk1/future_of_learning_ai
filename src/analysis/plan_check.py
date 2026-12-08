"""Walidator planu eksperymentu (plan → sprawdzenie → dopiero potem prerejestracja i bieg).

Użycie:  .venv/bin/python -m src.analysis.plan_check plans/E1.json
Zwraca kod 0, gdy plan spełnia zasady skilla pomiar-adaptacji-robota, inaczej listę konkretnych błędów.
"""
from __future__ import annotations

import json
import sys

ROLE = {"bez_mechanizmu", "badany", "klasyka", "kontrola_negatywna", "jeden_model_tej_samej_wielkosci",
        "przeciety_kanal", "atrapy", "obca_struktura", "z_nauczycielem", "inny"}


def check(plan: dict) -> list[str]:
    e: list[str] = []
    need = ["id", "teza", "pytanie", "ciala", "zadanie_przed", "zadanie_po", "odleglosc_zadan", "zmiany",
            "uczniowie", "miara", "ziarna", "werdykt", "przewidywania"]
    for k in need:
        if k not in plan:
            e.append(f"brak pola '{k}' (wymagane: {', '.join(need)})")
    if e:
        return e
    if len(plan["ciala"]) < 2:
        e.append(f"'ciala' ma {len(plan['ciala'])} element(y); zasada: co najmniej 2 różne rodzaje ciał lub zadań")
    od = plan["odleglosc_zadan"]
    if not od.get("definicja"):
        e.append("'odleglosc_zadan.definicja' pusta: zdefiniuj odległość z parametrów zadania albo reprezentacji ucznia")
    if od.get("przez_liczbe_prob", False):
        e.append("odległość zadań nie może być zdefiniowana przez liczbę prób (tautologia)")
    if not plan["zmiany"]:
        e.append("'zmiany' puste: podaj usterki lub zmiany i czy każda jest 'przewidziana'")
    for z in plan["zmiany"]:
        if "przewidziana" not in z:
            e.append(f"zmiana '{z.get('nazwa', '?')}' nie ma pola 'przewidziana' (true/false)")
    roles = []
    for u in plan["uczniowie"]:
        r = u.get("rola")
        if r not in ROLE:
            e.append(f"uczeń '{u.get('nazwa', '?')}' ma rolę {r!r}; dozwolone: {', '.join(sorted(ROLE))}")
        roles.append(r)
        if "koszt_z_gory" not in u:
            e.append(f"uczeń '{u.get('nazwa', '?')}' nie ma 'koszt_z_gory' (wpisz zera, jeśli nic nie płaci)")
    for r in ("badany", "bez_mechanizmu", "klasyka", "kontrola_negatywna"):
        if r not in roles:
            e.append(f"brak ucznia o roli '{r}' (ramię obowiązkowe)")
    if plan.get("para_modeli"):
        for r in ("jeden_model_tej_samej_wielkosci", "przeciety_kanal", "atrapy"):
            if r not in roles:
                e.append(f"teza o parze modeli wymaga ucznia o roli '{r}'")
    if plan.get("struktura_pomaga") and "obca_struktura" not in roles:
        e.append("teza „struktura pomaga” wymaga ucznia o roli 'obca_struktura'")
    m = plan["miara"]
    if not m.get("kryterium"):
        e.append("'miara.kryterium' puste")
    if int(m.get("sustain", 0)) < 1:
        e.append("'miara.sustain' musi być ≥ 1")
    if int(m.get("budzet_po_zmianie", 0)) <= 0:
        e.append("'miara.budzet_po_zmianie' musi być > 0")
    s = plan["ziarna"]
    if int(s.get("glowne", 0)) < 12:
        e.append(f"'ziarna.glowne' = {s.get('glowne')}; zasada: ≥ 12 w głównym porównaniu (≥ 24 przy efektach rzędu kilku procent)")
    w = plan["werdykt"]
    for k in ("potwierdzone", "odrzucone"):
        if not w.get(k):
            e.append(f"'werdykt.{k}' pusty: progi werdyktu muszą być zapisane przed pomiarem")
    if not plan["przewidywania"]:
        e.append("'przewidywania' puste: podaj przewidywania z prawdopodobieństwami")
    for p in plan["przewidywania"]:
        pv = p.get("p")
        if not isinstance(pv, (int, float)) or not 0 <= pv <= 1:
            e.append(f"przewidywanie {p.get('tekst', '?')!r} ma p = {pv!r}; podaj liczbę z [0, 1]")
    return e


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("użycie: python -m src.analysis.plan_check <plan.json>")
        return 2
    errs = check(json.load(open(argv[1], encoding="utf-8")))
    if errs:
        print(f"PLAN NIEGOTOWY — {len(errs)} problem(y):")
        for x in errs:
            print(" -", x)
        return 1
    print("PLAN OK — można pisać prerejestrację")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
