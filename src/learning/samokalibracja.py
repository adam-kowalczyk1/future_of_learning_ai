"""E23: czy przestawiło się oko, czy zmieniło ramię? Robot porównuje, gdzie na zdjęciu widzi własną końcówkę, z tym, gdzie widział ją w dzieciństwie przy tych samych zadanych pozycjach.
Od programisty: kinematyka własnego ramienia, kalibracja kamery z montażu, lista pozycji. Z własnego doświadczenia: wygląd końcówki (wycinki z własnych zdjęć). Nie używa klocka ani stanu z symulatora; kosztuje ruchy ramienia, nie pchnięcia.
Dopasowuje 7 liczb: ustawienie kamery (6) i drogę napędu (1), metodą Gaussa–Newtona na przesunięciach końcówki w pikselach. W pozycji HOME wpływ napędu znika, a wpływ kamery nie: stąd rozróżnienie."""
import cv2
import mujoco
import numpy as np

from src.sim import pchanie as P

R_ = 14  # połowa wycinka [piksele]


def _pozycje(kam):
    """Zadane pozycje końcówki nad stołem [m] (wysoko nad klockiem) i pozycja spoczynkowa."""
    return [None] + [np.array([x, y, 0.075]) for x, y in ((-0.09, -0.24), (0.09, -0.24), (-0.10, -0.16), (0.10, -0.16), (0.0, -0.27), (-0.05, -0.20), (0.05, -0.20), (-0.11, -0.20), (0.11, -0.20))]


class Wzorzec:
    def __init__(s, kam, ktora, w, droga0=0.85):
        """kam: kamera w ustawieniu z montażu; w: świat potrzebny tylko do kinematyki własnego ramienia i do zrobienia zdjęcia. droga0: zwykła droga napędu zdrowego ramienia (zmierzona przy montażu)."""
        if ktora != "gora":
            raise NotImplementedError("końcówka ma stałe miejsce w kadrze kamery na nadgarstku, więc tą metodą zmierzymy tylko chwyt kamery")
        s.q, s.px, s.wyc, s.ram, s.g0, s.w = [], [], [], [], droga0, w
        s.d = mujoco.MjData(w.m)
        w.reset(np.array([0, -5.0, 0]))
        for p in _pozycje(ktora):
            q = P.HOME.copy() if p is None else w.ik(p, P.HOME)[0]
            q = np.r_[q[:5], w.zamkniete]
            px = kam.rzut_kal(s._koncowka(q, 0.0)); ob = s._szary(kam.zdjecie(w, q))
            if not (R_ + 2 < px[0] < kam.rozm[1] - R_ - 2 and R_ + 2 < px[1] < kam.rozm[0] - R_ - 2):
                continue
            s.q.append(q); s.px.append(px)
            s.ram.append(cv2.getRectSubPix(cv2.erode(kam.maska_ramienia(kam._naprawde(q)).astype(np.uint8) * 255, np.ones((2, 2))), (2 * R_ + 1, 2 * R_ + 1), tuple(map(float, px))).astype(np.float32) / 255)
            s.wyc.append(cv2.getRectSubPix(ob, (2 * R_ + 1, 2 * R_ + 1), tuple(map(float, px))))
        s.kal0 = kam.kal

    def _koncowka(s, q, naped):
        """Gdzie powinna być końcówka przy zadanych kątach q, gdy napęd wykonuje (1 + naped) zwykłej drogi."""
        s.d.qpos[:5], s.d.qpos[5] = P.HOME[:5] + s.g0 * (1 + naped) * (q[:5] - P.HOME[:5]), q[5]
        mujoco.mj_kinematics(s.w.m, s.d)
        return s.w._tip(s.d).copy()

    @staticmethod
    def _kal(kal, v):
        c, R, f = kal
        return c + 1e-3 * v[:3], R @ cv2.Rodrigues(np.radians(0.1 * v[3:6]))[0], f

    def _przew(s, kam, v):
        """Przesunięcie końcówki na obrazie dla v = [kamera mm ×3, kamera 0,1° ×3, napęd 0,01]."""
        st, kam.kal = kam.kal, s._kal(s.kal0, v)
        o = np.array([kam.rzut_kal(s._koncowka(q, 0.01 * v[6])) for q in s.q]) - s.px
        kam.kal = st
        return o

    @staticmethod
    def _szary(x):
        g = cv2.cvtColor(x, cv2.COLOR_RGB2GRAY).astype(np.float32)
        return cv2.GaussianBlur(g, (0, 0), 0.8)

    def zmierz(s, kam, w):
        """→ przesunięcia końcówki [n, 2] w pikselach i pewność dopasowania [n]."""
        D, pw, z = [], [], 22
        for q, px, wy, ra in zip(s.q, s.px, s.wyc, s.ram):
            ob = cv2.copyMakeBorder(s._szary(kam.zdjecie(w, q)), z + R_, z + R_, z + R_, z + R_, cv2.BORDER_REPLICATE)
            ok = cv2.getRectSubPix(ob, (2 * (R_ + z) + 1, 2 * (R_ + z) + 1), (float(px[0] + z + R_), float(px[1] + z + R_)))
            r = np.nan_to_num(cv2.matchTemplate(ok, wy, cv2.TM_CCOEFF_NORMED, mask=ra), nan=-1, posinf=-1, neginf=-1); _, v, _, (i, j) = cv2.minMaxLoc(r)
            sub = lambda a, b, c: 0.0 if a - 2 * b + c == 0 else 0.5 * (a - c) / (a - 2 * b + c)
            dx = sub(r[j, i - 1], v, r[j, i + 1]) if 0 < i < r.shape[1] - 1 else 0.0; dy = sub(r[j - 1, i], v, r[j + 1, i]) if 0 < j < r.shape[0] - 1 else 0.0
            D.append([i - z + dx, j - z + dy]); pw.append(v)
        return np.array(D), np.array(pw)

    def ocen(s, kam, w):
        """→ dict(kamera [3 mm, 3 stopnie], naped, px_dom: ruch końcówki w HOME, pewnosc, reszta_px)"""
        D, pw = s.zmierz(kam, w); ok = pw > 0.75
        pri = np.diag(1 / np.array([4, 4, 4, 5, 5, 5, 20.0]) ** 2) * 0.15 ** 2  # słaba podpowiedź: zwykłe przestawienia to kilka mm i 0,5°, napęd do 20%
        for _ in range(5):  # pozycje niezgodne z resztą (np. klocek tuż przy końcówce) odpadają po kolei
            if ok.sum() < 4:
                return None
            v = np.zeros(7)
            for _ in range(4):
                h = s._przew(kam, v); J = np.stack([s._przew(kam, v + np.eye(7)[i]) - h for i in range(7)], -1)
                A = J[ok].reshape(-1, 7)
                v = v + np.linalg.solve(A.T @ A + pri, A.T @ (D - h)[ok].ravel() - pri @ v)
            e = np.linalg.norm(s._przew(kam, v) - D, axis=1); r = e[ok]; e[~ok] = -1
            if e.max() < 0.6:
                break
            ok[int(np.argmax(e))] = False
        return dict(kamera=np.r_[v[:3], 0.1 * v[3:6]], naped=float(0.01 * v[6]), dom_px=float(np.linalg.norm(D[0])) if ok[0] else np.nan, pewnosc=float(pw[ok].mean()), pozycji=int(ok.sum()), reszta_px=float(np.sqrt((r ** 2).mean())), D=D)

    def popraw(s, kam, w):
        """Nowa kalibracja w miejsce starej: robot poprawia tylko własną wiedzę o kamerze."""
        st = w.d.qpos.copy(), w.d.qvel.copy()
        o = s.ocen(kam, w)
        w.d.qpos[:], w.d.qvel[:] = st
        if o is None:
            return None
        kam.kal = s._kal(s.kal0, np.r_[o["kamera"][:3], 10 * o["kamera"][3:], 0])
        q = np.array([[x, y, 0.0] for x in (-0.1, 0.1) for y in (-0.24, -0.15)])
        kam.H_kal = cv2.findHomography(kam.rzut_kal(q), q[:, :2])[0]
        return o
