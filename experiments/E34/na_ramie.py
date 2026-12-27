"""E34 na prawdziwym SO-101, etap A: PODGLĄD BEZ SILNIKÓW. Sieć patrzy przez D415 i czyta kąty; pokazuje, gdzie widzi rysik i jaki ruch by zrobiła. Niczego nie wysyła do serw:
port otwiera `magistrala.otworz_odczyt`, którego brama przepuszcza tylko odczyty. Uruchamia człowiek w Terminalu: experiments/E34/podglad_ramie.sh
python na_ramie.py [--port PORT] [--film PLIK zamiast kamery] [--test]      zapis: logs/E34/ramie/ (zostaje lokalnie)"""
import json, os, re, subprocess, sys, threading, time
from pathlib import Path
os.environ["D415"] = "1"; REPO = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(REPO / "experiments/E34"), str(REPO / "experiments/R1")]; os.chdir(REPO)
import cv2, numpy as np, torch
import swiat2, uczen as U
from oczy import H, W
from scena import STAWY, model

SIEC = "logs/E34/d415_r2/siec_egzamin.pt"; FF = "/Users/admin/miniforge3/bin/ffmpeg"; PRZES = np.array([0, 0, 0, 0, 0, 45.0])  # kąt w symulacji = kąt ramienia + PRZES; chwytak: środek zakresu to 45° (−10…100)
V = np.radians(10.0); TAN = np.tan(np.radians(42.5 / 2)); BW, BH = 1280, 720
NAZWY = dict(zip(STAWY, ("podstawa", "bark", "lokiec", "nadgarstek", "obrot", "szczeka"))); STRONY = (("lewo", "prawo"), ("tyl", "przod"), ("gora", "dol"), ("gora", "dol"), ("-", "+"), ("zamknij", "otworz"))


def do_sieci(kl):
    """Klatka 1280×720 → 160×88 jak w symulacji (ten sam kąt widzenia w pionie; po bokach brakuje 2 px, powtarzamy brzeg)."""
    m = cv2.resize(kl, (156, H), interpolation=cv2.INTER_AREA); return cv2.copyMakeBorder(m, 0, 0, 2, 2, cv2.BORDER_REPLICATE)


class Kamera:
    """Tylko D415, znaleziona po nazwie (nigdy kamera MacBooka). Trzyma najnowszą klatkę i jej wiek."""
    def __init__(s, film=None):
        s.kl, s.t, s.film = None, 0, film; prob = [None]
        if not film:
            w = subprocess.run([FF, "-hide_banner", "-f", "avfoundation", "-list_devices", "true", "-i", ""], capture_output=True, text=True).stderr.split("audio devices")[0]; k = re.findall(r"\[(\d+)\] (.*realsense.*rgb.*)", w, re.I)
            if not k: sys.exit("Nie widzę D415. Podłącz jej kabel USB i spróbuj jeszcze raz.")
            prob = [("1280x720", f, k[0][0]) for f in (30, 15, 10, 6)]
        for p in prob:
            we = ["-re", "-i", film] if film else ["-f", "avfoundation", "-framerate", str(p[1]), "-video_size", p[0], "-i", f"{p[2]}:none"]
            s.p = subprocess.Popen([FF, "-nostdin", "-hide_banner", "-loglevel", "error", *we, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, stderr=open("logs/E34/ramie/kamera.txt", "a"), bufsize=10 ** 7); threading.Thread(target=s._czytaj, args=(s.p,), daemon=True).start(); t = time.time()
            while s.kl is None and time.time() - t < 6 and s.p.poll() is None: time.sleep(.05)
            if s.kl is not None: time.sleep(1); return  # pierwsza sekunda bywa ciemna: kamera ustawia jasność
            s.p.kill()
        sys.exit("D415 jest, ale nie daje obrazu. Odłącz ją, podłącz i spróbuj jeszcze raz.")

    def _czytaj(s, p):
        while len(b := p.stdout.read(BW * BH * 3)) == BW * BH * 3: s.kl, s.t = np.frombuffer(b, np.uint8).reshape(BH, BW, 3), time.time()

    @property
    def koniec(s): return s.p.poll() is not None  # tylko bieżący ffmpeg; nieudana próba z inną liczbą klatek się nie liczy


class Siec:
    def __init__(s): s.u = U.nowy(torch.load(SIEC, map_location=U.URZ)["uczen"]).eval(); w = swiat2.SwiatD(1, 0, modele=[model(0, d415=True, losuj=False)], bank=20, watki=1); s.kam, s.lo, s.hi = w.kam, w.lo, w.hi; s.zeruj()
    def zeruj(s): s.h = torch.zeros((1, 1, s.u.h), device=U.URZ); s.a = np.zeros(6, np.float32)

    def krok(s, obraz, q, cel):
        """obraz 88×160×3 RGB, kąty w radianach symulacji. Zwraca ruch −1..1 i to, co sieć sądzi o rysiku."""
        c = np.concatenate([q, (cel - q) * 4, s.a, [V]]).astype(np.float32)[None]
        with torch.no_grad(): c = torch.as_tensor(c, device=U.URZ); f, z = s.u.oczy(U.T1(obraz[None]), None, c); a, p, s.h = s.u.ruch(f[:, None], c[:, None], s.h)
        s.a = a[0, 0].cpu().numpy(); z = z[0].cpu().numpy(); return s.a, dict(wek=z[:3] / 10, os=z[3:6], widzi=float(z[13]), pamiec=p[0, 0, :3].cpu().numpy() / 10)

    def piksel(s, wek):
        """Punkt względem chwytaka → miejsce na klatce 1280×720."""
        x, y, z = s.kam[1].T @ (np.asarray(wek) - s.kam[0]); return None if z > -.01 else (BW / 2 + x / -z / TAN * BH / 2, BH / 2 - y / -z / TAN * BH / 2)


def test():
    """Na klatkach z symulatora: kółko z prawdziwego położenia ma trafiać w biały rysik, a zgadnięte przez sieć ma być blisko prawdziwego."""
    s = Siec(); kl = U.Klasa(40, 7103, 2, wyg=580_000_000, bank=300, poziom=1.0, watki=2); i1, _, c = kl.widok(); w = kl.sw; wid = w.wid.copy(); r = []
    f, z = s.u.oczy(U.T1(i1), None, torch.as_tensor(c, device=U.URZ)); z = z.detach().cpu().numpy(); kl.oczy.koniec()
    for i in np.flatnonzero(wid): p, g = s.piksel(w.wek[i]), s.piksel(z[i, :3] / 10); r.append((np.linalg.norm(z[i, :3] / 10 - w.wek[i]) * 1000, np.hypot(p[0] - g[0], p[1] - g[1]) if p and g else np.nan))
    r = np.array(r); d = s.kam[1].T @ (np.array([0, 0, 0]) - s.kam[0]); print(f"rysik w kadrze {wid.mean():.2f}; sieć mówi „widzę” trafnie {((z[:, 13] > .5) == wid).mean():.2f}; błąd położenia {np.median(r[:, 0]):.0f} mm, na klatce {np.nanmedian(r[:, 1]):.0f} px z 1280; środek chwytu przed kamerą {-d[2] * 100:.0f} cm"); assert ((z[:, 13] > .5) == wid).mean() > .8 and np.median(r[:, 0]) < 60


def main():
    A = sys.argv; port = A[A.index("--port") + 1] if "--port" in A else None; film = A[A.index("--film") + 1] if "--film" in A else None; bus = None
    if port: import magistrala as M; bus, kal = M.otworz_odczyt(port), M.Kalibracja(); C = M.Czytnik(bus)
    print("Wczytuję sieć..."); k = Path("logs/E34/ramie"); k.mkdir(parents=True, exist_ok=True); s = Siec(); kam = Kamera(film); n = k / time.strftime("%m%d_%H%M%S"); wy = cv2.VideoWriter(f"{n}.mp4", cv2.VideoWriter_fourcc(*"avc1"), 10, (960, 700)); zap = open(f"{n}.jsonl", "w"); okno = "bez_okna" not in A; T = time.time(); zly = 0
    print("Silniki są wyłączone i takie zostaną. Klawisz q kończy, r czyści pamięć sieci.")
    try:
        while not kam.koniec:
            t0 = time.time(); st = np.zeros(6); st[1:] = -52, 52, 29, 0, 7  # bez płytki: poza gotowości z symulacji
            if bus:
                x = C.probka(6)
                if x is None: zly += 1; time.sleep(.05); continue
                st = kal.stopnie(x["poz"])
                if x["moment"].any(): sys.exit("UWAGA: silniki są WŁĄCZONE. Kończę podgląd; wyłącz zasilacz.")
            wiek = t0 - kam.t; ob = kam.kl
            if not film and wiek > .5: print("Obraz stoi od", round(wiek, 1), "s"); time.sleep(.3); continue
            q = np.clip(np.radians(st + PRZES), s.lo, s.hi); a, w = s.krok(do_sieci(ob), q, q); ms = (time.time() - t0) * 1000; widzi = w["widzi"] > .5; v = cv2.resize(ob, (960, 540))[:, :, ::-1].copy(); o = np.full((700, 960, 3), 25, np.uint8)
            if widzi and (p := s.piksel(w["wek"])): cv2.circle(v, (int(p[0] * .75), int(p[1] * .75)), 22, (80, 230, 90), 4)
            o[:540] = v; od = np.linalg.norm(w["wek"]) * 100; txt = lambda t, x, y, k=(255, 255, 255), g=.8: cv2.putText(o, t, (x, y), cv2.FONT_HERSHEY_SIMPLEX, g, k, 2, cv2.LINE_AA)
            txt(f"WIDZI RYSIK, {od:.0f} cm od szczek" if widzi else "NIE WIDZI RYSIKA", 16, 575, (90, 230, 120) if widzi else (90, 200, 255)); txt("SILNIKI WYLACZONE", 660, 575, (180, 180, 180), .7)
            for j, m in enumerate(STAWY): x0 = 16 + 158 * j; txt(NAZWY[m], x0, 610, (170, 170, 170), .55); txt(f"{STRONY[j][int(a[j] > 0)]} {abs(a[j]) * 100:.0f}%" if abs(a[j]) > .1 else "stoi", x0, 640, g=.6); txt(f"{st[j]:.0f} st", x0, 670, (130, 130, 130), .5)
            wy.write(o); zap.write(json.dumps(dict(t=round(t0 - T, 3), st=np.round(st, 2).tolist(), ruch=np.round(a, 3).tolist(), widzi=round(w["widzi"], 3), wek_mm=np.round(w["wek"] * 1000, 1).tolist(), wiek_ms=round(wiek * 1000), licz_ms=round(ms))) + "\n")
            if okno:
                cv2.imshow("SO-101: co widzi siec (bez silnikow)", o); z = cv2.waitKey(1) & 255
                if z == ord("q"): break
                if z == ord("r"): s.zeruj()
            time.sleep(max(0, .1 - (time.time() - t0)))
    except KeyboardInterrupt: pass
    finally:
        kam.p.kill(); wy.release(); zap.close()
        if bus: bus.ser.close()
    L = [json.loads(x) for x in open(f"{n}.jsonl")]
    if not L: sys.exit("Kamera nie dała ani jednego obrazu do sieci. Powód: logs/E34/ramie/kamera.txt")
    print(f"Zapis: {n}.mp4, {len(L)} decyzji, rysik widziany w {np.mean([x['widzi'] > .5 for x in L]):.0%}, liczenie {np.median([x['licz_ms'] for x in L]):.0f} ms, złe odczyty {zly}")


if __name__ == "__main__": test() if "--test" in sys.argv else main()
