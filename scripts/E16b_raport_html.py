"""E16-1b: wykresy diagnostyki. python scripts/E16b_raport_html.py"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E15_raport_html as H  # noqa: E402

a = json.loads(Path("logs/E16b/analiza.json").read_text())
W = a["walidacja_wszystkie"]
se = lambda ci: (ci[1] - ci[0]) / 3.92
h = ["<html><head><meta charset='utf-8'><title>E16-1b — diagnostyka</title><style>body{font-family:sans-serif;max-width:1000px;margin:20px auto}.r{display:flex;flex-wrap:wrap;gap:12px}</style></head><body>"]
h.append(f"<h1>E16-1b: czy odszumiona etykieta wartości doświadczenia jest użyteczna?</h1><p>Decyzja wg prerejestracji (Iteracja 110): <b>{a['decyzja']}</b>; wybrana kombinacja (tylko na treningu): {a['wybrana']}; kryteria: {a['kryteria']}. Przedziały 95% po 12 światach walidacyjnych (nowe ziarna 400–405 × 2 klocki).</p><div class='r'>")
h.append(H.svg_slupki({k.replace("|", " "): (v["polowkowa"][0], se(v["polowkowa"][1]), "#1f77b4") for k, v in W.items() if k.endswith("ridge")}, "powtarzalność etykiety (zgodność połówkowa, próg 0,5)", w=520, h=260, minv=0, maxv=1))
d = {("wybrana " if k == a["wybrana"] else "") + k.replace("|", " "): (v["sp_tv"][0], se(v["sp_tv"][1]), "#ff7f0e" if k == a["wybrana"] else "#bbbbbb") for k, v in W.items() if k.endswith("ridge")}
d.update({"ref: " + k: (v[0], se(v[1]), "#2ca02c") for k, v in a["odniesienia_sp_tv"].items()})
h.append(H.svg_slupki(d, "Spearman z wartością dla zadania (próg 0,15 i ≥ najlepsze odniesienie + 0,05)", w=760, h=300, minv=-0.1, maxv=0.4))
h.append("</div></body></html>")
Path("to_human/RAPORT_E16b.html").write_text("".join(h))
print("ok")
