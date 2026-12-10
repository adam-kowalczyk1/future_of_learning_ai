"""R4, odtworzenie wag po zmianie tarcia: porównuje powtórzone biegi (tag „odtw”) z zapisanymi (tag „main”) i — tylko gdy WSZYSTKIE pola poza czasami są identyczne —
przemianowuje wagi odtw_…_po.pt na main_…_po.pt. Użycie: .venv/bin/python scripts/R4_odtworz.py  → logs/R4/odtworzenie.json"""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "logs" / "R4"
CZASY = ("czas_s",)  # czas zegarowy; czas_symulacji_* ma się zgadzać


if __name__ == "__main__":
    wyn = dict(zgodne=0, rozne={}, brak=[])
    for u in ("B_JEDEN", "C_PIEC", "C_LOS", "C_SZUM", "POMIESZANE"):
        for m in sorted(OUT.glob(f"main_*_{u}_s*.json")):
            rdzen = m.stem[len("main_"):]
            o, w = OUT / f"odtw_{rdzen}.json", OUT / f"odtw_{rdzen}_po.pt"
            if not o.exists() or not (w.exists() or (OUT / f"main_{rdzen}_po.pt").exists()):
                wyn["brak"].append(rdzen)
                continue
            a, b = json.loads(m.read_text()), json.loads(o.read_text())
            zle = [k for k in sorted(a.keys() | b.keys()) if k not in CZASY and json.dumps(a.get(k)) != json.dumps(b.get(k))]  # przez tekst, żeby NaN = NaN
            if zle:
                wyn["rozne"][rdzen] = {k: (a.get(k), b.get(k)) if k in ("przed", "po", "powrot") else "różne" for k in zle}
            else:
                wyn["zgodne"] += 1
                if w.exists():
                    w.replace(OUT / f"main_{rdzen}_po.pt")
    (OUT / "odtworzenie.json").write_text(json.dumps(wyn, ensure_ascii=False, indent=1))
    print("zgodne", wyn["zgodne"], "różne", len(wyn["rozne"]), "brak", len(wyn["brak"]), list(wyn["rozne"])[:3], wyn["brak"][:3])
