"""Strona poranna z nocy 15/16.12.2026: odpowiedzi + wykresy z plików analiz. python scripts/podsumowanie_nocy.py to_human/PODSUMOWANIE_NOCY.html
Tekst odpowiedzi: logs/noc_odpowiedzi.html. Sekcje bez pliku wyników są jawnie oznaczone jako brakujące."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E17_4_raport_html as H  # noqa: E402
from E17_3_raport_html import las  # noqa: E402
from E18_0_raport_html import KOL as K18, NAZ as N18, SC  # noqa: E402
from E19_raport_html import CSS, kontekst, slupki  # noqa: E402
from E19_wizualizacje import KOL as K19, NAZ as N19, galeria  # noqa: E402

L = lambda p: json.loads(Path(p).read_text()) if Path(p).exists() else None
BRAK = "<p class='w'><b>Brak wyników:</b> bieg nie został dokończony.</p>"


def main(wyj):
    a, e, d18, d19 = L("logs/E17/analiza_e174.json"), L("logs/E17/ewolucja_e174.json"), L("logs/E18/analiza_e180.json"), L("logs/E19/analiza_e19.json")
    P = a["A_PR"]
    h = ["<!DOCTYPE html><html lang='pl'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width'><title>Podsumowanie nocy 15/16.12.2026</title>", CSS, "</head><body><h1>Podsumowanie nocy badawczej 15/16.12.2026</h1>", Path("logs/noc_odpowiedzi.html").read_text()]
    h.append("<h2>Robot w symulacji: czynności, których nie ćwiczył</h2>")
    h.append("<p>Prawdziwe przebiegi: pierwsza konfiguracja pierwszego ziarna, bez wybierania udanych. Szary obrys: start. Zielony: cel. Czerwone: strefy zakazane. Pomarańczowe kreski: pchnięcia.</p>" + galeria(400, ("ODK1000", "HEUR", "PRAWDA")))
    if d19:
        w = lambda x: d19["prawda"]["pierwsza_proba"] if x == "PRAWDA" else d19["pierwsza_proba"][x]
        h.append("<div class='r'>" + slupki([(N19[x], w(x), K19[x]) for x in ("PRAWDA", "BOGATY", "ODK4000", "ODK1000", "MIX1000", "WIELOMIAN1000", "MIX200", "HEUR", "NIEUCZONY", "LOSOWY")], f"E19: sukces pierwszej próby ({d19['n']} ziaren)", 620, 280) + "</div>" + kontekst())
    else:
        h.append(BRAK)
    h.append("<h2>E17-4: robot sam rozpoznaje świat</h2>" + H.legenda(("BAYES", "ODKRYTY", "ENC", "EST", "POM")) + "<div class='r'>")
    h.append(H.linie({x: P["odzyskane"][x] for x in ("BAYES", "ODKRYTY", "ENC", "EST", "POM")}, "Odzyskana część przewagi modelu znającego świat", -0.2, 1, prog=(0.5,)))
    h.append(las([(H.NAZ[x], P["sukces"][f"{x}|{k}"]["minus_MIX"], H.KOL[x]) for x, k in (("ORACLE", 0), ("ODKRYTY", 5), ("ENC", 5), ("EST", 5), ("POM", 5))], "Zmiana końcowego sukcesu ustawiania klocka", -0.1, 0.1, -0.1, "lewo") + "</div>")
    h.append(H.ewolucja(e))
    h.append("<h2>E18-0: czy dodatkowe zmysły skracają poznawanie przedmiotu?</h2>")
    if d18:
        H.KOL.update(K18)
        v = [x[0] for q in ("A", "ORACLE") for x in d18["krzywe"][q]]
        h.append("<p>Błąd przewidywania na nowych przedmiotach, mniej = lepiej. " + " &nbsp; ".join(f"<b style='color:{K18[x]}'>{N18[x]}</b>" for x in ("A", "B", "E", "F", "ORACLE")) + "</p><div class='r'>")
        h += [H.linie({x: d18["krzywe"][x if x in ("A", "E", "ORACLE") else f"{x}|{s}"] for x in ("A", "B", "E", "F", "ORACLE")}, f"Dźwięk „{n}”", round(min(v) - 0.03, 2), round(max(v) + 0.03, 2), xs=(0, 1, 2, 3, 4, 5, 10, 20), xlab="interakcje z nowym przedmiotem") for s, n in SC.items()]
        h.append("</div>")
    else:
        h.append(BRAK)
    h.append("<h2>Szczegóły</h2><p>Pełne raporty leżą obok tego pliku: " + ", ".join(f"<a href='{f}'>{n}</a>" for f, n in (("RAPORT_E17_4.html", "E17-4"), ("RAPORT_E18_0.html", "E18-0"), ("RAPORT_E19.html", "E19")) if Path("to_human", f).exists()) + ". Audyt: STAN_PROJEKTU.md. Korekta: KOREKTA_E9_E17.md. Następny bieg: E20_PROJEKT.md.</p>")
    Path(wyj).write_text("".join(h) + "</body></html>")
    print("zapisano", wyj)


if __name__ == "__main__":
    main(sys.argv[1])
