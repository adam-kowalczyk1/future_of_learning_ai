"""E28.5 część 2a–2c: czy wewnętrzna geometria ucznia W5c jest prawdziwa (wyłącznie ocena; prawda z osobnej instancji MuJoCo, uczeń jej nie widzi).
2a: ogniskowa a głębokość (f / mediana głębokości chmury wobec prawdy). 2b: kąty między kolejnymi osiami i stosunek ramię / przedramię (niezależne od skali),
  oraz kierunek każdej osi w układzie kamery. 2c: 8 startów dopasowania łańcucha: rozrzut parametrów wśród startów prawie tak dobrych jak najlepszy
  wobec rozrzutu ich przewidywań obrazu.
  python e285_geometria.py S MODELE DANE   → logs/E28/e285/geometria/s{S}.json"""
import json
import pickle
import sys
from pathlib import Path

import mujoco
import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e28b as B  # noqa: E402
import w5c as C  # noqa: E402
import w5z as Wz  # noqa: E402
from e28a import kamera_ucznia  # noqa: E402
from src.sim.so101_zmysly import KATALOG, STAWY, _model  # noqa: E402

R = Path(__file__).resolve().parents[2]; F_PRAWDA = 0.5 * B.H / np.tan(np.radians(30))


def prawda(s, em):
    """Osie przegubów (kierunek, punkt) w układzie kamery ucznia (x w prawo, y w dół, z w głąb) przy pozie odniesienia ucznia (enkodery = em) i głębokość ramienia."""
    m = _model(KATALOG); d = mujoco.MjData(m); los = np.random.default_rng(s); perm, znak = los.permutation(6), los.choice([-1.0, 1.0], 6); przes = los.uniform(-0.05, 0.05, 6)
    akt = np.array([m.actuator(n).id for n in STAWY]); qadr = np.array([m.joint(n).qposadr[0] for n in STAWY]); lo, hi = m.actuator_ctrlrange[akt].T; sr, pol = (lo + hi) / 2, (hi - lo) / 2
    class K:
        def kamera(self, nazwa, pos, quat):
            i = m.camera(nazwa).id; m.cam_pos[i], m.cam_quat[i] = pos, quat
    kamera_ucznia(K(), s, B.KAMERA); q = np.empty(6); q[perm] = sr[perm] + znak * (em - przes) * pol[perm]; d.qpos[qadr] = q; mujoco.mj_forward(m, d)
    ci = m.camera("front").id; c, Rc = d.cam_xpos[ci], d.cam_xmat[ci].reshape(3, 3); fl = np.array([1.0, -1.0, -1.0])
    jid = [m.joint(n).id for n in STAWY]; w = (d.xaxis[jid] @ Rc) * fl; p = ((d.xanchor[jid] - c) @ Rc) * fl
    r = mujoco.Renderer(m, B.H, B.W); r.update_scene(d, camera="front"); r.enable_depth_rendering(); g = r.render().copy(); r.disable_depth_rendering()
    r.enable_segmentation_rendering(); sg = r.render()[..., 0].copy(); r.close()
    ramie = {b for b in range(m.nbody) if m.body_rootid[b] == m.body("base").id}; mask = np.isin(m.geom_bodyid[np.maximum(sg, 0)], list(ramie)) & (sg >= 0)
    return dict(w=w, p=p, perm=perm, glebokosc=float(np.median(g[mask])))


def odl(p1, w1, p2, w2):
    n = np.cross(w1, w2)
    return float(np.linalg.norm(np.cross(p2 - p1, w1))) if np.linalg.norm(n) < 0.1 else float(abs((p2 - p1) @ n) / np.linalg.norm(n))


def kat(a, b):
    return float(np.degrees(np.arccos(min(1.0, abs(a @ b)))))


def geometria(w, p):
    """Wielkości niezależne od skali, w kolejności prawdziwych przegubów (0 obrót podstawy … 4 obrót nadgarstka)."""
    return dict(katy=[kat(w[i], w[i + 1]) for i in range(4)], ramie_do_przedramienia=odl(p[1], w[1], p[2], w[2]) / max(odl(p[2], w[2], p[3], w[3]), 1e-9))


def os_ucznia(L, perm):
    """Oś kanału j steruje przegubem perm[j] → w kolejności przegubów."""
    W, P = L.w.detach().numpy(), L.p.detach().numpy(); w = np.empty((6, 3)); p = np.empty((6, 3))
    for j in range(6):
        w[perm[j]] = W[j] / np.linalg.norm(W[j]); p[perm[j]] = P[j]
    return w, p


def starty(D, ns, seed, kol, M0):
    """2c: te same 8 startów co w W5z (te same generatory), zapis każdego. → parametry i przewidywania torów dopasowania."""
    U = np.where((D["LP"] < C.LAMPA_PX)[:, :, None, None], D["U"], np.nan); D2 = dict(U=U, E=D["E"]); em = D2["E"][:ns].reshape(-1, 6).mean(0); Tr = B.tory(D2, ns, em)
    dol, gora, do_dop, jedn = Wz.etykiety(Tr, kol); r = np.random.default_rng([seed, 21]); idx = r.permutation(np.flatnonzero(do_dop.numpy()))[:4000]; S = Wz._sub(Tr, torch.tensor(idx)); kS = dol[idx]; wyn = []
    for st in range(8):
        L = B.Lan(kol, torch.Generator().manual_seed(1000 * seed + st)); ld = torch.nn.Parameter(torch.zeros(len(idx)))
        try:
            Wz._lbfgs(L, ld, S, kS, 300)
        except RuntimeError:
            continue
        with torch.no_grad():
            P = L.przewiduj(S["u0"], ld.exp(), S["e0"], S["Et"], kS); q = float(B._strata(P, S["Ut"], S["wa"]).median())
        wyn.append((q, L, P.numpy(), float(ld.exp().median())))
    return wyn


def robot(s, modele, dane):
    M = pickle.load(open(R / modele, "rb")); M = M["M"]["W5c"] if "W5c" in M["M"] else M["M"]["W5c_wyr"]; L = M["L"]; Z = np.load(R / dane); D = {q: Z[q] for q in ("U", "E", "LP")} if "LP" in Z.files else None
    T = prawda(s, M["em"]); wl, pl = os_ucznia(L, T["perm"]); gu, gt = geometria(wl, pl), geometria(T["w"], T["p"])
    with torch.no_grad():
        zu = float(L.ruch(M["Xr"], torch.zeros(len(M["Xr"]), 6), M["k"])[:, 2].median())
    f = float(L.lf.exp()); o = dict(robot=s, ogniskowa=f, ogniskowa_prawda=F_PRAWDA, log_f=float(np.log(f / F_PRAWDA)), f_do_Z_uczen=f / zu, f_do_Z_prawda=F_PRAWDA / T["glebokosc"],
                                    log_f_do_Z=float(np.log((f / zu) / (F_PRAWDA / T["glebokosc"]))), katy_uczen=gu["katy"], katy_prawda=gt["katy"],
                                    blad_katow=[abs(a - b) for a, b in zip(gu["katy"], gt["katy"])], stosunek_uczen=gu["ramie_do_przedramienia"], stosunek_prawda=gt["ramie_do_przedramienia"],
                                    log_blad_stosunku=float(np.log(gu["ramie_do_przedramienia"] / gt["ramie_do_przedramienia"])), kierunek_osi_blad=[kat(wl[i], T["w"][i]) for i in range(5)])
    if D is not None:
        kol = M["info"]["kolejnosc"]; W8 = starty(D, 200, s, kol, M); q0 = min(x[0] for x in W8); bl = [x for x in W8 if x[0] <= 1.1 * q0]; Pb = min(W8, key=lambda x: x[0])[2]
        o["starty"] = [dict(strata=x[0], ogniskowa=float(x[1].lf.exp()), stosunek=geometria(*os_ucznia(x[1], T["perm"]))["ramie_do_przedramienia"], katy=geometria(*os_ucznia(x[1], T["perm"]))["katy"],
                            rozn_przewidywan_px=float(np.median(np.linalg.norm(x[2] - Pb, axis=-1))), glebokosc_mediana=x[3]) for x in W8]
        o["prawie_najlepsze"] = len(bl)
    out = R / "logs/E28/e285/geometria"; out.mkdir(parents=True, exist_ok=True); (out / f"s{s}.json").write_text(json.dumps(o, ensure_ascii=False, indent=1))
    print(s, "f", round(f), "log_f", round(o["log_f"], 2), "log_f/Z", round(o["log_f_do_Z"], 2), "stosunek", round(gu["ramie_do_przedramienia"], 2), "/", round(gt["ramie_do_przedramienia"], 2),
          "katy", [round(x) for x in o["blad_katow"]], "kierunki", [round(x) for x in o["kierunek_osi_blad"]], flush=True)


if __name__ == "__main__":
    robot(int(sys.argv[1]), sys.argv[2], sys.argv[3])
