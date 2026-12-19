"""E28, pilotaż techniczny integracji SO-101 (bez treningu).
1) Porównanie SO-ARM100 (nasz model, Menagerie trs_so_arm100) z SO-101 (Menagerie robotstudio_so101 ze sceny LeRobot):
   geometria niezależna od zera stawów, napędy, odpowiedź na skok, ugięcie pod grawitacją. Analiza uprzywilejowana.
2) Sześć testów interfejsu ucznia; maska ramienia z segmentacji służy TYLKO do oceny.
3) Pełny przykład danych przekazanych uczniowi.
Wyniki: logs/E28/integracja/."""
import hashlib
import json
import sys
import time
from pathlib import Path

import mujoco
import numpy as np
from PIL import Image

KORZEN = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KORZEN))
from src.sim.so101_zmysly import KATALOG, STAWY, Swiat, _model  # noqa: E402

OUT = KORZEN / "logs/E28/integracja"
PROG = 10  # piksel zmieniony, gdy któryś kanał różni się o > 10 poziomów


def geometria(m, stawy, koniec):
    d = mujoco.MjData(m)
    mujoco.mj_forward(m, d)
    j = [m.joint(n).id for n in stawy]
    kotw, osie = d.xanchor[j], d.xaxis[j]
    odl = [float(np.linalg.norm(kotw[i + 1] - kotw[i])) for i in range(len(j) - 1)]
    kat = [float(np.degrees(np.arccos(np.clip(abs(osie[i] @ osie[i + 1]), 0, 1)))) for i in range(len(j) - 1)]
    return {"odl_kotwic_mm": [round(1000 * x, 1) for x in odl], "kat_osi_deg": [round(x, 1) for x in kat],
            "zgiecie_nadgarstka_do_czubka_mm": round(1000 * float(np.linalg.norm(koniec(m, d) - kotw[3])), 1),
            "masa_ramienia_kg": round(float(m.body_subtreemass[m.jnt_bodyid[j[0]]]), 3)}


def naped(m, stawy):
    a = [m.actuator(n).id for n in stawy]
    j = [m.joint(n).id for n in stawy]
    return {"kp": m.actuator_gainprm[a, 0].round(2).tolist(), "kv": (-m.actuator_biasprm[a, 2]).round(3).tolist(),
            "sila_max": m.actuator_forcerange[a, 1].round(2).tolist(), "armatura": m.dof_armature[m.jnt_dofadr[j]].round(3).tolist(),
            "tlumienie": m.dof_damping[m.jnt_dofadr[j]].round(3).tolist(), "tarcie": m.dof_frictionloss[m.jnt_dofadr[j]].round(3).tolist(),
            "zakres_rad": m.jnt_range[j].round(3).tolist(), "timestep": m.opt.timestep}


def skok(m, stawy, q0, ktory, delta=0.3, T=2.0):
    """Skok komendy o delta [rad] na jednym stawie z pozy q0; reszta trzyma q0. Czas do 90%, przeregulowanie, błąd ustalony."""
    d = mujoco.MjData(m)
    a = [m.actuator(n).id for n in stawy]
    qa = [m.joint(n).qposadr[0] for n in stawy]
    d.qpos[qa] = d.ctrl[a] = q0
    for _ in range(int(1.0 / m.opt.timestep)):  # ustalenie
        mujoco.mj_step(m, d)
    start = d.qpos[qa[ktory]]
    d.ctrl[a[ktory]] = q0[ktory] + delta
    tr, ys = [], []
    for k in range(int(T / m.opt.timestep)):
        mujoco.mj_step(m, d)
        ys.append(d.qpos[qa[ktory]] - start)
    ys = np.array(ys)
    t90 = float(np.argmax(ys >= 0.9 * delta) * m.opt.timestep) if np.any(ys >= 0.9 * delta) else None
    return {"t90_ms": None if t90 is None else round(1000 * t90, 1), "przeregulowanie_pct": round(100 * (ys.max() / delta - 1), 1),
            "blad_ustalony_po_skoku_mrad": round(1000 * float(q0[ktory] + delta - d.qpos[qa[ktory]]), 2),
            "ugiecie_przed_skokiem_mrad": round(1000 * float(q0[ktory] - start), 2)}


def porownanie():
    so100 = mujoco.MjModel.from_xml_path(str(KORZEN / "data/dl_menagerie/repo/trs_so_arm100/so_arm100.xml"))
    so101 = mujoco.MjModel.from_xml_path(str(KATALOG / "robotstudio_so101/so101.xml"))  # samo ramię, bez stołu i klocków (jak SO-ARM100)
    s100 = ("Rotation", "Pitch", "Elbow", "Wrist_Pitch", "Wrist_Roll", "Jaw")
    w = {}
    czubek100 = lambda m, d: d.xpos[m.body("Fixed_Jaw").id] + d.xmat[m.body("Fixed_Jaw").id].reshape(3, 3) @ np.array([0.0115, -0.100, 0.0])  # jak E27 cialo.py
    czubek101 = lambda m, d: d.site_xpos[m.site("gripperframe").id]
    for nazwa, m, st, kon in (("SO-ARM100", so100, s100, czubek100), ("SO-101", so101, STAWY, czubek101)):
        g = geometria(m, st[:5], kon)
        n = naped(m, st)
        # poza „ramię poziomo”: znaleziona przeszukaniem barku, tak by łokieć był najdalej od osi pionowej
        mid = m.jnt_range[[m.joint(x).id for x in st]].mean(1)
        q0 = mid.copy()
        d = mujoco.MjData(m)
        qa = [m.joint(x).qposadr[0] for x in st]
        best = None
        for b in np.linspace(*m.jnt_range[m.joint(st[1]).id], 61):
            q0[1] = b
            q0[2] = mid[2]
            d.qpos[qa] = q0
            mujoco.mj_forward(m, d)
            r = np.linalg.norm(d.xanchor[m.joint(st[2]).id][:2] - d.xanchor[m.joint(st[0]).id][:2])
            if best is None or r > best[0]:
                best = (r, b)
        q0[1] = best[1]
        w[nazwa] = {"geometria": g, "naped": n,
                    "skok_lokiec": skok(m, st, q0, 2), "skok_bark": skok(m, st, q0, 1),
                    "poza_testowa_rad": q0.round(3).tolist()}
    return w


def zmiana(a, b):
    return np.abs(a.astype(int) - b.astype(int)).max(-1) > PROG


def zapisz(nazwa, a, b, maska_ab):
    zm = zmiana(a, b)
    vis = b.copy()
    vis[zm & ~maska_ab] = (255, 0, 255)  # zmiana poza ramieniem: fiolet
    vis[zm & maska_ab] = (255, 255, 0)  # zmiana na ramieniu: żółty
    Image.fromarray(np.concatenate([a, b, vis], 1)).save(OUT / f"{nazwa}.png")


def testy(w):
    z = w.zmysly
    sig = 0.002
    o = z.krok(z.obserwuj()["komenda"], 30)  # ustalenie pozy startowej (1 s)
    kom = o["komenda"].copy()
    wyn = {}

    def stan():
        o = z.obserwuj()
        return o, w.prawda()

    def ocena(nazwa, o1, p1, o2, p2, oczek):
        zm = zmiana(o1["rgb"][0], o2["rgb"][0])
        maska = p1["maska_ramienia"] | p2["maska_ramienia"]
        r = {"zmienione_px_pct": round(100 * zm.mean(), 2), "zmienione_poza_ramieniem_pct_zmian": round(100 * (zm & ~maska).sum() / max(zm.sum(), 1), 1),
             "zmienione_poza_ramieniem_px": int((zm & ~maska).sum()),
             "max_zmiana_enkodera": round(float(np.abs(o2["enkodery"] - o1["enkodery"]).max()), 4),
             "zmiana_q_prawdziwa_mrad": round(1000 * float(np.abs(p2["q"] - p1["q"]).max()), 2),
             "kostki_przesuniete_mm": round(1000 * float(np.linalg.norm(p2["kostki"] - p1["kostki"], axis=1)[1:].max()), 1),
             "srednia_jasnosc": [round(float(o1["rgb"][0].mean()), 1), round(float(o2["rgb"][0].mean()), 1)]}
        r["zaliczony"] = bool(oczek(r))
        wyn[nazwa] = r
        zapisz(nazwa, o1["rgb"][0], o2["rgb"][0], maska)

    # 1. ta sama poza, kamera przesunięta o (3, -2, 2) cm
    o1, p1 = stan()
    w.kamera(nazwa="front", pos=(0.53, -0.02, 0.22))
    o2, p2 = stan()
    ocena("1_kamera_przesunieta", o1, p1, o2, p2,
          lambda r: r["max_zmiana_enkodera"] < 6 * sig * 1.5 and r["zmiana_q_prawdziwa_mrad"] < 0.01 and r["zmienione_px_pct"] > 20)
    w.kamera(nazwa="front", pos=(0.5, 0, 0.2))
    # 2. ta sama poza, kamera obrócona o 6° wokół osi pionowej świata (położenie bez zmian)
    import mujoco as mj
    xa = np.array([0, 1, 0.0]); ya = np.array([-0.493, 0, 0.87]); ya /= np.linalg.norm(ya); za = np.cross(xa, ya)
    R = np.stack([xa, ya, za], 1)
    th = np.radians(6)
    Rz = np.array([[np.cos(th), -np.sin(th), 0], [np.sin(th), np.cos(th), 0], [0, 0, 1]])
    qa, qb = np.zeros(4), np.zeros(4)
    mj.mju_mat2Quat(qa, R.reshape(-1))
    mj.mju_mat2Quat(qb, (Rz @ R).reshape(-1))
    o1, p1 = stan()
    w.kamera(nazwa="front", quat=qb)
    o2, p2 = stan()
    ocena("2_kamera_obrocona", o1, p1, o2, p2,
          lambda r: r["max_zmiana_enkodera"] < 6 * sig * 1.5 and r["zmiana_q_prawdziwa_mrad"] < 0.01 and r["zmienione_px_pct"] > 20)
    w.kamera(nazwa="front", quat=qa)
    # 3. ta sama kamera, inna poza: komenda ucznia +0,25 w każdym kanale, 1 s
    o1, p1 = stan()
    z.krok(np.clip(kom + 0.25, -1, 1), 30)
    o2, p2 = stan()
    ocena("3_poza_zmieniona", o1, p1, o2, p2,
          lambda r: r["max_zmiana_enkodera"] > 0.1 and r["zmienione_poza_ramieniem_pct_zmian"] < 50)
    z.krok(kom, 30)
    # 4. robot trzyma komendę, czerwony klocek krąży po stole (promień 6 cm, okres 4 s)
    w.przedmiot(srodek=(0.30, -0.12), promien=0.06, okres=4.0)
    z.krok(kom, 3)
    o1, p1 = stan()
    z.krok(kom, 30)
    o2, p2 = stan()
    w.przedmiot()
    ocena("4_przedmiot_sie_rusza", o1, p1, o2, p2,
          lambda r: r["max_zmiana_enkodera"] < 6 * sig * 1.5 and r["zmiana_q_prawdziwa_mrad"] < 1 and r["zmienione_poza_ramieniem_pct_zmian"] > 90)
    # 5. robot nieruchomy, zmienia się oświetlenie (lampa z cieniem jaśniej i z innej strony, słabsza lampa czołowa)
    o1, p1 = stan()
    w.swiatlo(i=1, diffuse=(0.6, 0.55, 0.45), dir=(0.3, 0.5, -1.0), headlight=(0.2, 0.2, 0.2))
    o2, p2 = stan()
    ocena("5_oswietlenie", o1, p1, o2, p2,
          lambda r: r["max_zmiana_enkodera"] < 6 * sig * 1.5 and r["zmiana_q_prawdziwa_mrad"] < 0.01 and r["zmienione_px_pct"] > 20)
    w.swiatlo(i=1, diffuse=(0.25, 0.25, 0.25), dir=(-0.3, 0.5, -1.0), headlight=(0.35, 0.35, 0.35))
    # 6. ruch robota a cień: ten sam ruch z cieniami i bez (wszystkie lampy bez cieni), zmiany poza ramieniem
    cien = {}
    for z_cieniem in (True, False):
        w.cienie(z_cieniem)
        z.krok(kom, 30)
        o1, p1 = stan()
        z.krok(np.clip(kom - 0.3, -1, 1), 30)
        o2, p2 = stan()
        nazwa = "6_cien" if z_cieniem else "6_cien_kontrola_bez_lampy"
        ocena(nazwa, o1, p1, o2, p2, lambda r: True)
        cien[z_cieniem] = wyn[nazwa]["zmienione_poza_ramieniem_px"]
    w.cienie(True)
    wyn["6_cien"]["zaliczony"] = bool(cien[True] > 200 and cien[True] > 3 * cien[False])
    wyn["6_cien"]["poza_ramieniem_px_z_cieniem_vs_bez"] = [cien[True], cien[False]]
    del wyn["6_cien_kontrola_bez_lampy"]["zaliczony"]
    return wyn


def przyklad(w):
    z = w.zmysly
    wyslane = np.array([0.1, -0.2, 0.0, 0.3, -0.1, 0.05], np.float32)
    t = time.time()
    o = z.krok(wyslane, 1)
    dt = time.time() - t
    Image.fromarray(o["rgb"][0]).save(OUT / "przyklad_rgb.png")
    np.savez(OUT / "przyklad_obserwacja.npz", rgb0=o["rgb"][0], enkodery=o["enkodery"], komenda=o["komenda"], czas=o["czas"])
    return {"wiadomosc_ucznia": ["krok", wyslane.tolist(), 1],
            "odpowiedz": {"rgb": [{"ksztalt": list(x.shape), "typ": str(x.dtype), "sha256": hashlib.sha256(x.tobytes()).hexdigest(),
                                   "plik_bezstratny": "przyklad_rgb.png", "piksel_0_0": x[0, 0].tolist(), "piksel_srodek": x[x.shape[0] // 2, x.shape[1] // 2].tolist()} for x in o["rgb"]],
                          "enkodery": o["enkodery"].tolist(), "komenda": o["komenda"].tolist(), "czas": o["czas"]},
            "klucze": sorted(o), "czas_kroku_ms": round(1000 * dt, 1)}


def tempo(w, n=100):
    z = w.zmysly
    t = time.time()
    for _ in range(n):
        z.krok(np.zeros(6))
    return round(n / (time.time() - t), 1)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    wynik = {"so101_commit": (KATALOG / "SHA.txt").read_text().strip(), "mujoco": mujoco.__version__}
    wynik["porownanie"] = porownanie()
    w = Swiat(robot=0)
    try:
        wynik["przyklad"] = przyklad(w)
        wynik["testy"] = testy(w)
        wynik["krokow_na_s_240x320"] = tempo(w)
    finally:
        w.zamknij()
    (OUT / "wynik.json").write_text(json.dumps(wynik, indent=1, ensure_ascii=False))
    print(json.dumps(wynik, indent=1, ensure_ascii=False))
