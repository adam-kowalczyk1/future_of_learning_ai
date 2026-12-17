"""E26.1B, pokrycie doświadczeń: czy w obu życiach były elementy potrzebne do podnoszenia? Liczone z tego samego, co widzi model (punkty przedmiotu i chwytaka, jaki byłby w powietrzu). Bez sił z symulatora.
  python scripts/E26_1B_pokrycie.py [plik egzaminu .pkl]  → logs/E26/1B/pokrycie.json"""
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import torch

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
import E26_dane as D  # noqa: E402
from src.learning import ruch_swiata as M  # noqa: E402


def opis(L, jaw):
    """Dla każdego kroku [ruch, krok]: które szczęki dotykają, czy z przeciwnych stron, czy ściskają coraz mocniej, ruch chwytaka i przedmiotu w pionie, wysokość spodu."""
    X, o = D.paczka(L, jaw), {}; n, T = X["G"].shape[0], X["G"].shape[1] - 1; w = {k: np.zeros((n, T), dtype=np.float32) for k in ("a", "b", "przeciw", "sciska", "dz_chw", "dz_p", "dol", "bok", "wcisk")}; J = X["jaw"][0]
    for t in range(T):
        p, nn_, d, _ = M.styki(X["c"][:, t], X["R"][:, t], X["P"], X["N"], X["G"][:, t]); bl = (d < 0.001) & ((X["G"][:, t] - p - d[..., None] * nn_).norm(dim=-1) < 0.006); a, b = bl & (J[:, 0] > 0.5), bl & (J[:, 1] > 0.5)
        na, nb = [(nn_ * q[..., None]).sum(1) / q.sum(1, keepdim=True).clamp(min=1) for q in (a, b)]; prz = a.any(1) & b.any(1) & ((na * nb).sum(-1) < -0.5); poziom = (na[:, 2].abs() < 0.5) & (nb[:, 2].abs() < 0.5)
        gl = torch.where(bl, -d, torch.zeros_like(d)).clamp(min=0); w["a"][:, t], w["b"][:, t], w["przeciw"][:, t] = a.any(1), b.any(1), prz & poziom; w["wcisk"][:, t] = 1e3 * torch.minimum((gl * a).amax(1), (gl * b).amax(1)); u = X["G"][:, t + 1] - X["G"][:, t]
        w["dz_chw"][:, t] = 1e3 * (u[..., 2] * bl).sum(1) / bl.sum(1).clamp(min=1); w["dz_p"][:, t] = 1e3 * (X["c"][:, t + 1, 2] - X["c"][:, t, 2]); w["dol"][:, t] = 1e3 * (X["c"][:, t, None] + X["P"] @ X["R"][:, t].transpose(1, 2))[..., 2].amin(1); w["bok"][:, t] = (bl & (nn_[..., 2].abs() < 0.5)).any(1)
    return w


def tabela(w):
    """(liczba kroków, liczba ruchów) dla każdego elementu."""
    dot = (w["a"] + w["b"]) > 0; f = {"dotyk jednej lub dwóch szczęk": dot, "dotyk obu szczęk naraz": (w["a"] * w["b"]) > 0, "obie szczęki z przeciwnych stron (bok–bok)": w["przeciw"] > 0, "ściskanie: obie wchodzą > 1 mm z przeciwnych stron": (w["przeciw"] > 0) & (w["wcisk"] > 1),
                     "dotyk boku i chwytak w górę > 1 mm/krok": dot & (w["bok"] > 0) & (w["dz_chw"] > 1), "ściskanie i chwytak w górę > 1 mm/krok": (w["przeciw"] > 0) & (w["wcisk"] > 1) & (w["dz_chw"] > 1), "dotyk i przedmiot w górę > 1 mm/krok": dot & (w["dz_p"] > 1),
                     "cały przedmiot > 3 mm nad stołem": w["dol"] > 3, "ściskanie, chwytak i przedmiot w górę, cały nad stołem": (w["przeciw"] > 0) & (w["dz_chw"] > 1) & (w["dz_p"] > 1) & (w["dol"] > 1)}
    return {k: dict(krokow=int(v.sum()), ruchow=int(v.any(1).sum())) for k, v in f.items()}


if __name__ == "__main__":
    o = {}
    for t in ("oslep", "ciekawosc"):
        Z = pickle.load(open(f"logs/E26/etap1/zycie_{t}_s144.pkl", "rb")); o[t] = tabela(opis(Z["L"], Z["jaw"]))
    if len(sys.argv) > 1:
        Z = pickle.load(open(sys.argv[1], "rb")); U = [z for z in Z["podniesienie"] if D.rodzaj(z) == "uniesiony"]; o["egzamin: udane podniesienia"] = dict(tabela(opis(U, Z["jaw"])), _ruchow=len(U))
    Path("logs/E26/1B/pokrycie.json").write_text(json.dumps(o, indent=1, ensure_ascii=False))
    for k in o["oslep"]:
        print(f"{k:60s}", {t: (v[k]["krokow"], v[k]["ruchow"]) for t, v in o.items()})
