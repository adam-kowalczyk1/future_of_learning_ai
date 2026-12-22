"""E31: gotowe śledzenie punktów (modele zewnętrzne, zamrożone) za wspólnym interfejsem ONLINE: widzą tylko klatki do bieżącej włącznie.
  t = Model(); t.start(rgb, punkty[N, 2]); p, w = t.krok(rgb)   p [N, 2] w pikselach obrazu, w [N] własna ocena modelu 0–1 (widoczny i pewny)
Wagi i kod w modele_zewnetrzne/ (nie w repozytorium; skróty: logs/E31/modele_sha256.txt). Zaślepki zastępują dwie nieinstalowane biblioteki."""
import re
import sys
from pathlib import Path

import cv2
import numpy as np
import torch

R = Path(__file__).resolve().parents[2]
MZ = R / "modele_zewnetrzne"
sys.path[:0] = [str(R / "experiments/E31/zaslepki"), str(MZ / "kod_tapnet"), str(MZ / "kod_cotracker"), str(MZ / "kod_xfeat")]
DEV = torch.device("mps")
H, W = 480, 640
sig = torch.sigmoid


def rgb3(I): return np.repeat(I[..., None], 3, -1) if I.ndim == 2 else I


class Tapir:
    """Online BootsTAPIR (Google, Apache 2.0): jawne porównywanie wyglądu punktu ze startu z każdą nową klatką + krótka pamięć czasowa."""

    def __init__(s, roz=(256, 256)):  # tylko kwadrat: map_coordinates_2d w kodzie autorów dzieli obie osie przez wysokość
        import einops
        from tapnet.torch import tapir_model, utils
        utils.einshape = lambda eq, x, **k: einops.rearrange(x, re.sub(r"(\.\.\.|[a-z0-9])", r"\1 ", eq), **k)
        if not hasattr(utils, "m3d"):  # próbkowanie 3D daje NaN na układzie Apple → ta jedna operacja na CPU (raz na punkt startowy)
            utils.m3d = utils.map_coordinates_3d; utils.map_coordinates_3d = lambda f, c: utils.m3d(f.cpu(), c.cpu()).to(f.device)
        s.roz = roz; s.m = tapir_model.TAPIR(pyramid_level=1, use_casual_conv=True); s.m.load_state_dict(torch.load(MZ / "bootstapir/causal_bootstapir_checkpoint.pt", map_location="cpu", weights_only=True)); s.m = s.m.to(DEV).eval()

    def _x(s, I):
        I = I if isinstance(I, list) else [I]; x = torch.from_numpy(np.stack([rgb3(i) for i in I])).to(DEV).float().permute(0, 3, 1, 2)
        if s.roz != (H, W):
            x = torch.nn.functional.interpolate(x, size=s.roz, mode="bilinear", align_corners=False, antialias=False)
        return (x / 127.5 - 1).permute(0, 2, 3, 1)[None]

    @torch.no_grad()
    def start(s, I, P):
        x = s._x(I); s.sk = np.array([s.roz[1] / W, s.roz[0] / H]); q = np.c_[np.zeros(len(P)), (np.asarray(P, float) * s.sk)[:, ::-1]]; q = torch.tensor(q, dtype=torch.float32, device=DEV)[None]
        fg = s.m.get_feature_grids(x, is_training=False); s.qf = s.m.get_query_features(x, is_training=False, query_points=q, feature_grids=fg); st = s.m.construct_initial_causal_state(len(P), len(s.qf.resolutions) - 1)
        s.st = [{k: v.to(DEV) for k, v in d.items()} for d in st]; return s.krok(I)

    @torch.no_grad()
    def krok(s, I):
        x = s._x(I); fg = s.m.get_feature_grids(x, is_training=False); o = s.m.estimate_trajectories(x.shape[-3:-1], is_training=False, feature_grids=fg, query_features=s.qf, query_points_in_video=None, query_chunk_size=256, causal_context=s.st, get_causal_context=True)
        s.st = o["causal_context"]; p = o["tracks"][-1][0]; w = (1 - sig(o["occlusion"][-1][0])) * (1 - sig(o["expected_dist"][-1][0])); p, w = p.cpu().numpy().astype(float) / s.sk, w.cpu().numpy().astype(float)
        return (p[:, 0], w[:, 0]) if not isinstance(I, list) else (p.transpose(1, 0, 2), w.T)


class TapirO(Tapir):
    """TAPIR z odświeżanym wzorcem: ten sam punkt śledzony dwa razy naraz, wzorcem ze startu (bez dryfu) i wzorcem pobranym z ostatniej klatki, w której model był pewny (≥ ODSW).
    Wynik: wzorzec startowy, gdy jego pewność ≥ 0,5; inaczej ten pewniejszy. Klatka po klatce, bez przyszłości. Zwraca jeden punkt."""
    ODSW = 0.7

    def start(s, I, P):
        P = np.asarray(P, float)[:1]; super().start(I, np.vstack([P, P])); return P, np.ones(1)

    @torch.no_grad()
    def krok(s, I):
        if isinstance(I, list):
            o = [s.krok(i) for i in I]; return np.stack([x[0] for x in o]), np.stack([x[1] for x in o])
        x = s._x(I); fg = s.m.get_feature_grids(x, is_training=False); o = s.m.estimate_trajectories(x.shape[-3:-1], is_training=False, feature_grids=fg, query_features=s.qf, query_points_in_video=None, query_chunk_size=256, causal_context=s.st, get_causal_context=True)
        s.st = o["causal_context"]; q = o["tracks"][-1][0, :, 0]; w = ((1 - sig(o["occlusion"][-1][0, :, 0])) * (1 - sig(o["expected_dist"][-1][0, :, 0]))).cpu().numpy().astype(float); p = q.cpu().numpy().astype(float); i = 0 if w[0] >= 0.5 else int(w.argmax())
        if w[i] >= s.ODSW:
            n = s.m.get_query_features(x, is_training=False, query_points=torch.tensor([[[0.0, p[i, 1], p[i, 0]]]], dtype=torch.float32, device=DEV), feature_grids=fg)
            for a in ("lowres", "hires"):
                for c, d in zip(getattr(s.qf, a), getattr(n, a)):
                    c[:, 1] = d[:, 0]
            for d in s.st:
                for k in d:
                    d[k] = d[k].clone(); d[k][:, 1] = 0
        return p[i:i + 1] / s.sk, w[i:i + 1]


class TapNext:
    """TAPNext++ 256 (Google, Apache 2.0): sieć rekurencyjna, punkty to żetony; uczona także na ponowne odnajdywanie."""

    def __init__(s, pol=False):
        from tapnet.tapnextpp.votsp2026.model import TAPNextPP
        s.t = TAPNextPP.from_checkpoint(MZ / "tapnextpp/tapnextpp_ckpt.pt", device="cpu"); s.t._model = s.t._model.to(DEV); s.t.device = DEV; s.pol = pol

    @torch.no_grad()
    def _f(s, I, q):
        from tapnet.tapnextpp.votsp2026 import utils as U
        from tapnet.tapnext.tapnext_torch_utils import tracker_certainty
        n = len(I) if isinstance(I, list) else 0; x = torch.cat([U.preprocess_frame(rgb3(i)[..., ::-1], DEV, 256) for i in (I if n else [I])], 1); Q = None if q is None else U.make_query_tensor(U.display_to_model(np.asarray(q, np.float32), H, W, 256), DEV)
        with torch.amp.autocast("mps", dtype=torch.float16, enabled=s.pol):
            tr, tl, vl, s.st = s.t._model(video=x, query_points=Q, state=None if q is not None else s.st)
        c = tracker_certainty(tr.transpose(1, 2).float(), tl.transpose(1, 2).float(), 8)
        if n:
            return np.stack([U.model_to_display(q[:, ::-1].copy(), H, W, 256).astype(float) for q in tr[0].float().cpu().numpy()]), (sig(vl.float())[0, ..., 0] * c[0, ..., 0].T).cpu().numpy().astype(float)
        w = (sig(vl.float())[0, 0, :, 0] * c[0, :, 0, 0]).cpu().numpy().astype(float)
        return U.model_to_display(tr[0, 0].float().cpu().numpy()[:, ::-1].copy(), H, W, 256).astype(float), w

    def start(s, I, P): return s._f(I, P)

    def krok(s, I):  # paczki klatek na MPS dają błędne tory (na CPU paczka = klatka po klatce), więc zawsze po jednej
        if not isinstance(I, list): return s._f(I, None)
        o = [s._f(i, None) for i in I]; return np.stack([x[0] for x in o]), np.stack([x[1] for x in o])


class CoTr:
    """CoTracker3 online (Meta, CC-BY-NC: tylko niekomercyjnie). Okno 16 klatek przesuwane co 8; wynik dla bieżącej klatki potrzebny od razu, więc okno liczone
    jest po każdej klatce na ostatnich 16 klatkach, z torem z poprzedniego okna jako startem (bez przyszłości)."""

    def __init__(s, co=8):
        from cotracker.predictor import CoTrackerOnlinePredictor
        s.m = CoTrackerOnlinePredictor(checkpoint=str(MZ / "cotracker3/scaled_online.pth")).to(DEV).eval(); s.co = co

    def start(s, I, P):
        s.F, s.n, s.P0 = [I], 0, np.asarray(P, float); s.p, s.w = s.P0.copy(), np.ones(len(P)); q = torch.tensor(np.c_[np.zeros(len(P)), s.P0], dtype=torch.float32, device=DEV)[None]
        s.m(torch.zeros(1, 1, 3, H, W, device=DEV), is_first_step=True, queries=q, add_support_grid=False); return s.p, s.w

    @torch.no_grad()
    def _okno(s, G):
        v = torch.from_numpy(np.stack([rgb3(g) for g in G])).to(DEV).float().permute(0, 3, 1, 2); v = torch.nn.functional.interpolate(v, tuple(s.m.interp_shape), mode="bilinear", align_corners=True)[None]
        t, v, c, _ = s.m.model(video=v, queries=s.m.queries, iters=6, is_online=True); h, w = s.m.interp_shape; return t[0].cpu().numpy().astype(float) * [(W - 1) / (w - 1), (H - 1) / (h - 1)], (v * c)[0].cpu().numpy().astype(float)

    def krok(s, I):
        s.F.append(I); s.n += 1
        if len(s.F) == 16:
            t, v = s._okno(s.F); s.p, s.w = t[-1], v[-1]; s.F = s.F[8:]
        return s.p, s.w

    def koniec_ruchu(s):
        """Stan w bieżącej klatce między oknami: okno dopełnione powtórzoną ostatnią klatką (robot stoi), bez zmiany stanu modelu."""
        n = len(s.F)
        if n == 8 and s.n:
            return s.p, s.w
        m = s.m.model; naz = ("online_ind", "online_track_feat", "online_track_support", "online_coords_predicted", "online_vis_predicted", "online_conf_predicted")
        kop = {k: [None if y is None else y.clone() for y in x] if isinstance(x := getattr(m, k), list) else x.clone() if torch.is_tensor(x) else x for k in naz}; t, v = s._okno(s.F + [s.F[-1]] * (16 - n))
        for k, x in kop.items():
            setattr(m, k, x)
        return t[-(16 - n) - 1], v[-(16 - n) - 1]


MODELE = dict(tapir=Tapir, tapir512=lambda: Tapir((512, 512)), tapiro512=lambda: TapirO((512, 512)), tapnext=TapNext, cotr=CoTr)


class XF:
    """XFeat (Apache 2.0): ponowne odnajdywanie. Pary punktów charakterystycznych klatka startowa ↔ bieżąca, z nich lokalne podobieństwo (RANSAC) wokół badanego punktu; bez pamięci toru, więc bez dryfu."""

    def __init__(s):
        import modules.xfeat as X
        s.m = X.XFeat(weights=torch.load(MZ / "xfeat/xfeat.pt", map_location="cpu", weights_only=True), top_k=2048, detection_threshold=0.01)

    def _c(s, I): return s.m.detectAndCompute(torch.from_numpy(rgb3(I).copy()).float().permute(2, 0, 1)[None] / 255, top_k=2048)[0]

    def start(s, I, u): s.a, s.u = s._c(I), np.asarray(u, float)

    def krok(s, I, r=70):
        """Zwraca położenie i liczbę zgodnych par (0 = nie odnaleziono)."""
        b = s._c(I); i, j = s.m.match(s.a["descriptors"], b["descriptors"], min_cossim=0.75); A, C = s.a["keypoints"][i].numpy(), b["keypoints"][j].numpy(); m = np.linalg.norm(A - s.u, axis=1) < r
        if m.sum() < 4:
            return s.u.copy(), 0
        M, q = cv2.estimateAffinePartial2D(A[m], C[m], method=cv2.RANSAC, ransacReprojThreshold=3.0)
        return (s.u.copy(), 0) if M is None else (M[:, :2] @ s.u + M[:, 2], int(q.sum()))
