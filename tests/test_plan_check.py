import json

from src.analysis.plan_check import check


def test_example_plan_passes():
    assert check(json.load(open("plans/PRZYKLAD.json", encoding="utf-8"))) == []


def test_bad_plan_lists_specific_problems():
    plan = json.load(open("plans/PRZYKLAD.json", encoding="utf-8"))
    plan["ciala"] = plan["ciala"][:1]
    plan["uczniowie"] = [u for u in plan["uczniowie"] if u["rola"] != "klasyka"]
    plan["ziarna"]["glowne"] = 3
    plan["odleglosc_zadan"]["przez_liczbe_prob"] = True
    plan["para_modeli"] = True
    errs = "\n".join(check(plan))
    for frag in ("co najmniej 2", "'klasyka'", "≥ 12", "tautologia", "'przeciety_kanal'", "'atrapy'"):
        assert frag in errs, frag
