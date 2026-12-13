"""E14, kierunek 3: każdy model oceniany przy koszcie pytania 1, 0,5 i 0 (te same 210 gier, limit 60 interakcji, budżet 30 ruchów).
  python scripts/E14_koszt_ocena.py logs/E14/<model>.pt …  → logs/E14/koszt_<model>_k<koszt>.json (format jak wyniki biegu: warstwy, gry)"""
import json
import sys
from pathlib import Path

import torch

sys.path[:0] = [str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parent)]
import E14  # noqa: E402
from src.learning import mozg as Z  # noqa: E402

if __name__ == "__main__":
    dev = E14.urzadzenie()
    if dev == "mps":
        torch.mps.set_per_process_memory_fraction(0.5)
    h, _ = E14.pula_N(2, 0, 0)
    for f in sys.argv[1:]:
        z = torch.load(f, weights_only=False)
        u = z["ust"]
        m = Z.Mozg(d=u["d"], warstw=u["warstw"], glow=u["glow"])
        m.load_state_dict(z["stan"])
        m = m.to(dev).eval()
        tryb = json.loads(Path(f).with_suffix(".json").read_text()).get("tryb", "stary")
        for k in (1.0, 0.5, 0.0):
            o = E14.OUT / f"koszt_{Path(f).stem}_k{str(k).replace('.', '')}.json"
            if o.exists():
                continue
            w, g = E14.ocena(m, 2, h, 30, dev, tryb, k)
            o.write_text(json.dumps(dict(model=Path(f).stem, koszt=k, warstwy=w, gry=g), default=lambda v: v.item() if hasattr(v, "item") else str(v)))
            print(Path(f).stem, "koszt", k, {q: (round(v["z_kryterium"], 2), round(v["pytan"], 1)) for q, v in w.items()}, flush=True)
