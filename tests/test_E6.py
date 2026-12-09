"""E6: kinematyka kamery zgodna z MuJoCo, projekcja i jej odwrotność, detektor, równy budżet JEDEN, świeżość klatek
(nic z przyszłości) i opóźnienie wiadomości do napędu."""
import importlib.util
from pathlib import Path

import mujoco
import torch

spec = importlib.util.spec_from_file_location("E6", Path(__file__).resolve().parents[1] / "scripts" / "E6.py")
E = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E)
B1, B2 = E.E5b.BodyC1(), E.E5b.BodyC2()


def test_c2_kinematics_matches_mujoco_and_projection_inverts_on_table():
    cam, m = E.cam_of(B2), B2.sim.m
    d, q = mujoco.MjData(m), B2.lo + (B2.hi - B2.lo) * torch.rand(4, 6, generator=torch.Generator().manual_seed(0))
    p, R = cam.frame(q)
    for i in range(4):
        d.qpos[:] = q[i].double().numpy()
        mujoco.mj_kinematics(m, d)
        assert abs(d.xpos[6] - p[i].numpy()).max() < 1e-5 and abs(d.xmat[6].reshape(3, 3) - R[i].numpy()).max() < 1e-5
    q0, obj = E.tasks_e6(B2, 8, 1)
    assert cam.project(q0, cam.tool(q0)).abs().max() < 1e-3  # punkt narzędzia w środku obrazu
    assert (cam.unproject(q0, cam.project(q0, obj(0))) - obj(0)).abs().max() < 1e-4  # obiekt na stole wraca z obrazu


def test_c1_projection_ik_and_detector():
    cam = E.cam_of(B1)
    q = B1.lo + (B1.hi - B1.lo) * torch.rand(5, 2, generator=torch.Generator().manual_seed(2))
    uv = torch.tensor([[3.0, -2.0]]).repeat(5, 1)
    assert (cam.project(q, cam.unproject(q, uv)) - uv).abs().max() < 1e-4
    assert (cam.tool(cam.ik(cam.tool(q), q + 0.05, B1.lo, B1.hi)) - cam.tool(q)).abs().max() < 1e-5
    k, f = E.detect(E.render(torch.tensor([[2.3, -4.1], [40.0, 0.0]])))
    assert (k[0] - torch.tensor([2.3, -4.1])).abs().max() < 0.3 and f.tolist() == [1.0, 0.0]


def test_one_model_same_size_and_same_compute_per_second():
    for b in (B1, B2):
        w, Mj, P = E.jeden_shape(b)
        assert abs(P["JEDEN"] - P["PLAN"] - P["SZYBKA"]) / P["JEDEN"] < 0.01
        assert abs(P["JEDEN"] / Mj - (P["PLAN"] / E.M + P["SZYBKA"] / E.FR)) / (P["JEDEN"] / Mj) < 0.02
        assert E.n_params(E.make("JEDEN", b, 0)) == P["JEDEN"]


def test_no_frame_from_future_and_messages_delayed():
    """Szybka droga w chwili t widzi tylko klatkę z t − LAT lub starszą; napęd daje 0, zanim dotrze pierwsza wiadomość."""
    q0, obj = E.tasks_e6(B1, 2, 3, kind="static")
    cam, seen, torques = E.cam_of(B1), [], []
    jump = 40
    moved = lambda t: obj(t) + (0.03 if t >= jump else 0.0)  # obiekt nieruchomy skacze o 3 cm (ok. 4 px) w chwili 40

    class Spy:
        kind, Mp = "SZYBKA", None

        def fast(s, k1, k0, f1, f0, q, dq, qr):
            seen.append(k1.clone())
            return torch.zeros_like(q)

    plant = B1.plant(B1.world(5))

    def p(q, dq, u):
        torques.append(u.clone())
        return plant(q, dq, u)

    with torch.no_grad():
        E.rollout(Spy(), B1, p, q0, torch.zeros_like(q0), moved, 60, 5, (10.0, 0.5, B1.gravity(), B1.umax))
    calls = [t for t in range(60) if (t - E.LAT) % E.FR == 0]
    changed = [t for t, k_prev, k in zip(calls[1:], seen, seen[1:]) if (k - k_prev).abs().max() > 2.0]
    assert changed and min(changed) >= jump + E.LAT
    assert all(torques[t].abs().sum() == 0 for t in range(5)) and torques[5].abs().sum() > 0


def test_other_camera_rate_no_future_frame_and_clip_from_existing_frames(monkeypatch):
    """Klatka co 3 kroki, opóźnienie 6: szybka droga i planista widzą tylko klatki z t − LAT lub starsze, a klip planisty
    składa się z istniejących klatek, najbliższych odstępowi 100 ms."""
    monkeypatch.setattr(E, "FR", 3)
    monkeypatch.setattr(E, "LAT", 6)
    q0, obj = E.tasks_e6(B1, 2, 3, kind="static")
    seen, clips, jump = [], [], 40
    moved = lambda t: obj(t) + (0.03 if t >= jump else 0.0)

    class Spy:
        kind, Mp = "DWIE", 50

        def plan(s, q, dq, imgs, kps, found):
            clips.append(kps.clone())
            return q[:, None, :].repeat(1, E.K, 1)

        def fast(s, k1, k0, f1, f0, q, dq, qr):
            seen.append(k1.clone())
            return torch.zeros_like(q)

    with torch.no_grad():
        E.rollout(Spy(), B1, B1.plant(B1.world(5)), q0, torch.zeros_like(q0), moved, 60, 5, (10.0, 0.5, B1.gravity(), B1.umax))
    calls = [t for t in range(60) if (t - 6) % 3 == 0]
    changed = [t for t, k_prev, k in zip(calls[1:], seen, seen[1:]) if (k - k_prev).abs().max() > 2.0]
    assert changed and min(changed) == 48  # skok w 40 → pierwsza klatka po skoku z chwili 42, dostępna w 48
    assert len(clips) == 2 and clips[0].shape[1] == E.CLIP
    assert (clips[0][:, 0] - clips[0][:, -1]).abs().max() < 2.0  # t = 0: same klatki sprzed epizodu
    assert (clips[1][:, 0] - clips[1][:, 1]).abs().max() > 2.0   # t = 50: najnowsza (42) po skoku, poprzednia (33) przed
