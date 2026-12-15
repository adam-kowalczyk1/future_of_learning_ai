"""E18: wykresy projektu (SVG). python scripts/E18_raport_html.py to_human/E18_PROJEKT.html"""
import json
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import E17_4_raport_html as H  # noqa: E402
from src.sim import dzwiek as D  # noqa: E402

pl = H.pl


def slupki(w_, tytul, hi, w=520, f=lambda v: pl(v), L=230):
    h = 40 + 28 * len(w_)
    s = [f'<svg viewBox="0 0 {w} {h}" width="{w}" role="img" aria-label="{tytul}"><text x="0" y="16" class="t">{tytul}</text>']
    for i, (n, v, c) in enumerate(w_):
        y, b = 30 + 28 * i, max(0, min(v, hi)) / hi * (w - L - 60)
        s.append(f'<text x="{L - 8}" y="{y + 14}" text-anchor="end">{n}</text><rect x="{L}" y="{y}" width="{b:.1f}" height="20" rx="3" fill="{c}"/><text x="{L + b + 6:.1f}" y="{y + 14}">{f(v)}</text>')
    return "".join(s) + "</svg>"


def spektrogram(f, tytul, w=520, h=220):
    with wave.open(str(f)) as q:
        x = np.frombuffer(q.readframes(q.getnframes()), "<i2") / 32768
    S = D.logmel(x)[::2]
    lo, hi = np.percentile(S, [5, 99.5])
    s, a, b = [f'<svg viewBox="0 0 {w} {h}" width="{w}" role="img" aria-label="{tytul}"><text x="0" y="16" class="t">{tytul}</text>'], (w - 60) / len(S), (h - 64) / S.shape[1]
    for i, r in enumerate(S):
        for j, v in enumerate(r):
            t = float(np.clip((v - lo) / (hi - lo), 0, 1))
            if t > 0.04:
                s.append(f'<rect x="{50 + a * i:.1f}" y="{h - 40 - b * (j + 1):.1f}" width="{a + 0.4:.2f}" height="{b + 0.4:.2f}" fill="#1d4ed8" opacity="{t:.2f}"/>')
    dl = len(x) / D.FS
    for t in np.arange(0, dl, 0.5):
        s.append(f'<text x="{50 + (w - 60) * t / dl:.0f}" y="{h - 24}" text-anchor="middle">{pl(t, 1)}</text>')
    return "".join(s) + f'<text x="{w / 2}" y="{h - 6}" text-anchor="middle">czas [s]</text><text x="44" y="{h - 40}" text-anchor="end">60 Hz</text><text x="44" y="36" text-anchor="end">7,6 kHz</text></svg>'


def main(wyj):
    z = json.loads(Path("logs/E18/zapas.json").read_text())
    roz = json.loads(Path("logs/E18/rozpoznanie.json").read_text())
    r = json.loads(Path("logs/E18/e180/pilot_s201.json").read_text())
    h = ["<!DOCTYPE html><html lang='pl'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width'><title>E18 — projekt</title><style>body{font:15px/1.5 system-ui,sans-serif;max-width:1080px;margin:24px auto;padding:0 16px;color:#1f2937;background:#fff}"
         "svg{max-width:100%;height:auto;font:12px system-ui,sans-serif}svg text{fill:#374151}.t{font-weight:600;font-size:13px}.siatka{stroke:#e5e7eb}.zero{stroke:#374151}.prog{stroke:#6b7280;stroke-dasharray:4 4}.r{display:flex;flex-wrap:wrap;gap:20px}.w{border:1px solid #d1d5db;background:#f9fafb;padding:12px 16px}</style></head><body><h1>E18: wielozmysłowe dzieciństwo robota</h1>"]
    h.append("<div class='w'><p><b>Projekt i pilot techniczny.</b> Pełny trening nie ruszył. Dźwięk jest syntetyczny, pilot ma jedno ziarno, więc wykresy pilota pokazują działanie toru, a nie wartość dźwięku. Opis, źródła i plan: <code>to_human/E18_PROJEKT.md</code>.</p></div>")
    h.append("<h2>Czy ukryta właściwość w ogóle zmienia ruch?</h2><p>Te same pchnięcia, klocek o tym samym wyglądzie, inna masa albo tarcie. Bez uczenia.</p><div class='r'>")
    h.append(slupki([(f"{d}°, {n.replace('x', '×').replace('.', ',')}", v["mm_mediana"], "#1d4ed8" if "tarcie" in n else "#9ca3af") for d in ("0", "12") for n, v in roz[d].items()], "Kwadrat: mediana zmiany położenia [mm]; szum kamery 1,5 mm", 8, f=lambda v: pl(v, 1)))
    h.append(slupki([(n, v, "#047857" if "0,23" in n or "0,26" in n else "#9ca3af") for n, v in z["PR"].items() if n != "szum"] + [("szum powtórzeń", z["PR"]["szum"], "#d1d5db")], "Prostokąt: ile błędu da się usunąć, znając właściwość", 1.0, L=260) + "</div>")
    H.KOL.update({"A": "#6b7280", "B słaby": "#93c5fd", "B silny": "#1d4ed8", "C silny": "#a16207", "E obciążenie": "#c2410c", "ORACLE": "#111827"})
    N = {"A": "A ruchy i skutki", "B słaby": "B + dźwięk, słaby", "B silny": "B + dźwięk, silny", "C silny": "C dźwięk pomieszany", "E obciążenie": "E + obciążenie napędów", "ORACLE": "ORACLE"}
    kl = {"B słaby": "B slaby"}
    h.append("<h2>Pilot techniczny (jedno ziarno, bez wniosków)</h2><p>" + " &nbsp; ".join(f"<b style='color:{H.KOL[a]}'>{n}</b>" for a, n in N.items()) + "</p><div class='r'>")
    h.append(H.linie({a: [[v] * 3 for v in r["ramiona"][kl.get(a, a)]["blad"]] for a in N}, "Błąd przyszłych pchnięć nowego przedmiotu", 0.28, 0.52, xlab="pchnięcia nowego przedmiotu"))
    o = r["odczyt_z_etykietami"]
    h.append(slupki([(f"{s}: {nm}", max(0, o[k]["20"][c]), col) for k, s, col in (("skutki", "skutki ruchów", "#6b7280"), ("obciążenie", "obciążenie napędów", "#c2410c"), ("dźwięk slaby", "dźwięk słaby", "#93c5fd"), ("dźwięk silny", "dźwięk silny", "#1d4ed8"), ("dźwięk pomieszany", "dźwięk pomieszany", "#a16207")) for c, nm in (("tarcie", "tarcie"), ("masa", "masa"))], "Ile sygnał mówi o właściwości (korelacja, 20 pchnięć, odczyt z etykietami)", 1.0) + "</div>")
    h.append("<h2>Syntetyczny dźwięk jednego pchnięcia</h2><p>Liczony z sił i prędkości symulatora, scenariusz „silny”.</p><div class='r'>")
    for f in sorted(Path("logs/E18/e180").glob("przyklad_*.wav"))[:2]:
        q = f.stem.split("_")
        h.append(spektrogram(f, f"tarcie {q[2].replace('tarcie', '').replace('.', ',')}, masa {q[3][:-1]} g"))
    Path(wyj).write_text("".join(h) + "</div></body></html>")
    print("zapisano", wyj)


if __name__ == "__main__":
    main(sys.argv[1])
