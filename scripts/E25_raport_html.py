"""E25: raport HTML z plików logs/E25. python scripts/E25_raport_html.py → to_human/RAPORT_E25.html"""
import base64
import json
from pathlib import Path

from NOC_raport_html import CSS, p, pl, tab

A = json.loads(Path("logs/E25/analiza.json").read_text()); T = json.loads(Path("logs/E25/teksty.json").read_text()); Z = A["zadania"]
NAZ = {"klocek przesuń": "znany klocek: przesuń (kontrola)", "klocek obróć": "znany klocek: obróć (kontrola)", "klocek do siebie": "przyciągnij do siebie", "walec stojący": "walec stojący", "walec leżący": "walec leżący", "piłka": "piłka", "butelka": "butelka", "pokrętło": "pokrętło na stole", "szuflada": "szuflada na stole"}
RAM = {"obraz": "robot z kamerą", "wspolrzedne": "robot bez kamery", "wzor": "wzór bez nauki", "losowy": "losowo", "symulator": "prawdziwa fizyka"}
kom = lambda e, r: f"<td class='c' style='--v:{e[r][0]:.2f}' title='przedział 95%: {p(e[r][1])}–{p(e[r][2])}'>{p(e[r][0])}</td>" if r in e else "<td>–</td>"
wyn = "<div class='tw'><table class='cieplo'><caption>Sukces pierwszej próby. 24 życia robota, po 4 próby; ostatnia kolumna po 1 próbie na życie.</caption><tr><th></th>" + "".join(f"<th scope='col'>{n}</th>" for n in RAM.values()) + "</tr>" + "".join(f"<tr><th scope='row'>{n}</th>" + "".join(kom(Z[z], r) for r in RAM) + "</tr>" for z, n in NAZ.items()) + "</table></div>"
pp = lambda v: ("+" if v[0] > 0 else "") + f"{pl(100 * v[0])} p.p. [{pl(100 * v[1])}; {pl(100 * v[2])}]"
wie = tab(["Zadanie", "robot − wzór bez nauki", "nauka potrzebna?"], [[n, pp(Z[z]["wiedza"]), "lepiej niż wzór, nie lepiej niż losowo" if z == "szuflada" else "tak" if Z[z]["wiedza"][1] > 0 else "gorzej niż wzór" if Z[z]["wiedza"][2] < 0 else "nie wykazano"] for z, n in NAZ.items()], "Ile daje to, czego robot się nauczył. Przedziały 95%.")
img = lambda z: "data:image/jpeg;base64," + base64.b64encode(Path(f"logs/E25/ruch_{z.replace(' ', '_')}.jpg").read_bytes()).decode()
OZ = {"walec": "Walec", "piłka": "Piłka", "butelka": "Butelka", "przewrócenie": "Przewrócenie", "do siebie": "Do siebie", "podniesienie": "Podniesienie", "pokrętło": "Pokrętło", "szuflada": "Szuflada", "dwa klocki": "Dwa klocki"}
kl = "".join(f"<figure class='kl'><figcaption>{n}: znalezione w {A['ruch'][z].get('wieza', A['ruch'][z]['sukces'])} z {A['ruch'][z]['n']} układów</figcaption><img src='{img(z)}' alt='{n}: pięć klatek ruchu od startu do końca' loading='lazy'></figure>" for z, n in OZ.items())
H = f"""<!DOCTYPE html><html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Umiejętność czy tylko pchanie klocka? Audyt E25</title><style>{CSS}
.kl{{margin:14px 0}}.kl img{{width:100%;height:auto;display:block;border-radius:6px}}.kl figcaption{{margin-bottom:4px}}</style></head><body>
<h1>Umiejętność czy tylko pchanie klocka?</h1>{T["wstep"]}<section class="odp">{T["odpowiedz"]}</section>
<h2>Dziewięć czynności</h2>{T["dziewiec"]}<h2>Wyniki pilota</h2>{T["pilot"]}{wyn}<h2>Ile daje nauka, a ile nasz program</h2>{T["nauka"]}{wie}
<h2>Skąd biorą się granice</h2>{T["audyt"]}<h2>Ogólny ruch zamiast pchnięcia</h2>{T["ruch"]}{kl}<h2>Propozycja</h2>{T["propozycja"]}<h2>Czego ten pilot nie mówi</h2>{T["granice"]}</body></html>"""
Path("to_human/RAPORT_E25.html").write_text(H); print(len(H) // 1024, "KB")
