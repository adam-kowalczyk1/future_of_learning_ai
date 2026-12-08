"""Lokalny panel przeglądarkowy SO-101. Start: python panel.py."""
from __future__ import annotations

import argparse
import atexit
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import threading
import time
from urllib.parse import urlsplit
from typing import Literal

import cv2
from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response
from pydantic import BaseModel, Field
import uvicorn

import claude_bridge
import so101
from geometria import tool_xyz_mm
from wizja import wycinek

ROOT = Path(__file__).resolve().parent
UI = ROOT / "panel"
VIEWS = {"górna": "iPhone z góry", "nadgarstek": "Kamera nadgarstkowa", "bok": "Kamera z boku"}
OPTIONAL = {"bok"}  # Kamera pomocnicza: jej brak nie blokuje ruchu.
IDLE_REST_S = 180   # Po tylu sekundach bez polecenia ramię samo się odkłada.


def jpg(frame, max_width=1050):
    width = frame.shape[1]
    if width > max_width:
        height = round(frame.shape[0] * max_width / width)
        frame = cv2.resize(frame, (max_width, height), interpolation=cv2.INTER_AREA)
    ok, encoded = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 78])
    if not ok:
        raise RuntimeError("Nie udało się zakodować obrazu.")
    return encoded.tobytes()


def timestamp():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def model_frames(config, frames):
    """Kadry dla modelu: wycinek biurka z góry oraz pełne widoki z nadgarstka i z boku."""
    pictures = []
    if "górna" in frames:
        area = config["kamera_górna"].get("kadr_modelu")
        top = wycinek(frames["górna"], area) if area else frames["górna"]
        pictures.append((VIEWS["górna"], jpg(top, 800)))
    for view in ("nadgarstek", "bok"):
        if view in frames:
            pictures.append((VIEWS[view], jpg(frames[view], 800)))
    return pictures


class Station:
    def __init__(self, path, history=None):
        self.path = path.resolve()
        self.lock = threading.RLock()
        self.sensors = threading.Lock()
        self.frames = {}
        self.previews = {}
        self.camera_status = {}
        self.robot = None
        self.last_observation = None
        self.blockers = ["Oczekuję na pierwszy odczyt stanowiska."]
        self.phase = "idle"
        self.model_id = claude_bridge.MODEL  # Model wybrany w ostatnim poleceniu.
        # Limity konta z ostatniej odpowiedzi CLI i koszt po cenniku API: bieżące zadanie i od startu panelu.
        self.usage = {"limits": {}, "task_usd": None, "total_usd": 0.0}
        self.model = {"status": "unchecked", "name": self.model_id}
        self.events = []
        self.evidence = {}
        self.version = 0
        # Historia rozmowy przeżywa restart panelu (zdjęcia nie).
        # ponytail: plik tylko rośnie, około 1 kB na zdarzenie; przyciąć albo rotować, gdy zacznie przeszkadzać.
        self.history = history
        if history is not None and history.exists():
            self.events = [json.loads(line) for line in history.read_text(encoding="utf-8").splitlines()[-70:]]
            self.version = self.events[-1]["id"] if self.events else 0
        self.child = None
        self.cancel = threading.Event()
        self.scanning = False
        self.lapse = None        # Trwające nagranie: katalog klatek, proces ffmpeg, czas startu.
        self.lapse_video = None  # Ostatni złożony film.
        # Panel uruchomiony przy włączonym napędzie też odkłada ramię po bezczynności.
        self.idle = threading.Timer(IDLE_REST_S, self.rest, kwargs={"quiet": True})
        self.idle.daemon = True
        self.idle.start()

    def config(self):
        return json.loads(self.path.read_text(encoding="utf-8"))

    def event(self, kind, message, pictures=None):
        with self.lock:
            self.version += 1
            event = {"id": self.version, "time": timestamp(), "kind": kind, "message": message}
            if pictures:
                self.evidence[self.version] = {view: img for view, img in pictures}
                event["images"] = [{"name": view, "url": f"/api/evidence/{self.version}/{index}"}
                                   for index, (view, _) in enumerate(pictures)]
                if len(self.evidence) > 8:
                    old = min(self.evidence)
                    del self.evidence[old]
                    source = next((entry for entry in self.events if entry["id"] == old), None)
                    if source is not None:
                        source.pop("images", None)
            self.events = [*self.events[-69:], event]
            if self.history is not None:
                with self.history.open("a", encoding="utf-8") as log:
                    log.write(json.dumps({k: v for k, v in event.items() if k != "images"}, ensure_ascii=False) + "\n")

    def snapshot(self):
        with self.lock:
            return {"phase": self.phase, "model": dict(self.model), "events": list(self.events),
                    "robot": self.robot, "blockers": list(self.blockers), "cameras": dict(self.camera_status),
                    "observed": self.last_observation, "usage": dict(self.usage),
                    "timelapse": {"recording": self.lapse is not None,
                                  "seconds": round(time.monotonic() - self.lapse["start"]) if self.lapse else 0,
                                  "video": self.lapse_video.name if self.lapse_video else None},
                    "scanning": self.scanning, "version": self.version}

    def refresh(self):
        with self.lock:
            if self.scanning or self.phase == "motion":
                return False
            self.scanning = True
        threading.Thread(target=self.refresh_task, daemon=True).start()
        return True

    def refresh_task(self):
        try:
            self.observe()
        except (ValueError, KeyError, OSError, RuntimeError) as error:
            self.event("error", str(error))
        finally:
            with self.lock:
                self.scanning = False

    def observe(self):
        config = self.config()
        frames = {}
        cameras = {}
        blockers = []
        with self.sensors:
            try:
                with so101.robot_bus(config) as bus:
                    robot = so101.telemetry(bus)
                    robot["dla_modelu"] = so101.agent_state(config, bus)
            except Exception:
                robot = None
                blockers.append("Brak bieżącego odczytu z portu SO‑101.")
            else:
                if max(robot["temperatury_C"].values()) >= so101.MAX_TEMP_C:
                    blockers.append("Temperatura przekracza zakres roboczy prototypu.")
            views = [view for view in VIEWS if view != "bok" or config.get("kamera_boczna")]
            with ThreadPoolExecutor(len(views)) as pool:
                shots = {view: pool.submit(so101.camera_frame, config, view,
                                           timeout=12 if view == "górna" else 7) for view in views}
            for view, shot in shots.items():
                try:
                    frames[view] = shot.result()
                    cameras[view] = {"ok": True, "time": timestamp()}
                except (OSError, RuntimeError, subprocess.SubprocessError) as error:
                    cameras[view] = {"ok": False, "error": str(error)[:150]}
                    if view not in OPTIONAL:
                        blockers.append(f"Brak aktualnego obrazu: {VIEWS[view]}.")
        with self.lock:
            self.frames = frames
            for view, state in cameras.items():
                if not state["ok"] and view in self.previews:
                    state["last_good"] = self.camera_status[view].get("time") or self.camera_status[view].get("last_good")
            self.previews.update({name: jpg(frame) for name, frame in frames.items()})
            self.camera_status = cameras
            self.robot = robot
            if self.robot is not None:
                self.robot["nominalne_xyz_mm"] = [round(x) for x in tool_xyz_mm(robot["pozycje"]).tolist()]
            self.blockers = blockers
            self.last_observation = timestamp()
            self.version += 1
        return config

    def subprocess(self, args, *, timeout, on_line):
        with self.lock:
            if self.cancel.is_set():
                raise InterruptedError()
            child = subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                     stderr=subprocess.STDOUT, text=True, cwd=ROOT)
            self.child = child
        watchdog = threading.Timer(timeout, child.terminate)
        watchdog.start()
        try:
            for line in child.stdout:
                on_line(line.rstrip("\n"))
            code = child.wait(timeout=25)
        finally:
            watchdog.cancel()
            with self.lock:
                self.child = None
        if self.cancel.is_set():
            raise InterruptedError()
        return code

    def submit(self, prompt, execute, *, probe=False, effort="medium", model=claude_bridge.MODEL):
        with self.lock:
            if self.phase != "idle":
                return False
            if self.idle is not None:
                self.idle.cancel()
            self.cancel.clear()
            self.phase = "model"
            self.model_id = model
            self.model = {"status": "checking", "name": model}
        threading.Thread(target=self.run, args=(prompt, execute, probe, effort, model), daemon=True).start()
        return True

    def stop(self):
        with self.lock:
            if self.phase == "idle":
                return False
            self.cancel.set()
            self.phase = "stopping"
            if self.child is not None and self.child.poll() is None:
                self.child.terminate()
        self.event("system", "Wysłano polecenie zatrzymania sesji.")
        return True

    def login(self):
        with self.lock:
            if self.phase != "idle":
                return False
            self.cancel.clear()
            self.phase = "login"
            self.model = {"status": "checking", "name": self.model_id}
        threading.Thread(target=self.login_task, daemon=True).start()
        return True

    def login_task(self):
        def capture_link(line):
            candidate = re.search(r"https://claude\.ai/oauth/authorize\?[A-Za-z0-9._~%&=+/-]+", line)
            if candidate:
                with self.lock:
                    self.model["login_url"] = candidate.group(0)
        try:
            self.event("system", "Claude Code otwiera okno ponownego logowania.")
            code = self.subprocess([claude_bridge.executable(), "auth", "login", "--claudeai"],
                                   timeout=180, on_line=capture_link)
            if code:
                raise claude_bridge.ClaudeFailure("Logowanie Claude Code nie zostało zakończone.",
                                                  "login_required")
        except (claude_bridge.ClaudeFailure, InterruptedError, RuntimeError, OSError) as error:
            with self.lock:
                self.phase = "idle"
                self.model = {"status": "login_required", "name": self.model_id}
            self.event("error", str(error) or "Przerwano logowanie.")
            return
        with self.lock:
            self.model.pop("login_url", None)
            self.phase = "model"
        self.run("Potwierdź gotowość integracji jednym zdaniem.", False, True)

    def run(self, prompt, run_motion, probe, effort="medium", model=claude_bridge.MODEL):
        session = None
        filming = False
        try:
            if not probe:
                self.event("user", prompt)
                # Każde zadanie z ruchem dostaje własny film poklatkowy, chyba że nagranie już trwa.
                filming = run_motion and self.timelapse(True, prompt)
            session = claude_bridge.Session("low" if probe else effort, model)
            with self.lock:
                self.child = session.child
                self.usage["task_usd"] = None
            text = f"Polecenie użytkownika:\n{prompt}"
            while True:  # Bez limitu akcji: zadanie kończy model (done), przycisk Zatrzymaj albo błąd.
                config, facts, frames = None, {}, []
                if not probe:
                    config = self.observe()
                    with self.lock:
                        facts = {"ramię": self.robot and self.robot["dla_modelu"], "ruch_dozwolony": run_motion,
                                 "przeszkody": self.blockers, "stanowisko": config.get("opis_stanowiska")}
                        frames = model_frames(config, self.frames)
                    if frames:
                        self.event("observation", "Obserwacja stanowiska", frames)
                with self.lock:
                    # Panel pokazuje „Myśli” z licznikiem, żeby długa tura nie wyglądała jak brak połączenia.
                    self.model = {**self.model, "status": "thinking", "since": time.time(),
                                  "limit_s": session.timeout}
                decision = session.ask(text, facts, frames)
                if self.cancel.is_set():
                    raise InterruptedError()
                with self.lock:
                    if decision.cost_usd is not None:
                        self.usage["total_usd"] += decision.cost_usd - (self.usage["task_usd"] or 0)
                        self.usage["task_usd"] = decision.cost_usd
                    self.usage["limits"] = decision.limits or self.usage["limits"]
                    self.model = {"status": "ready", "name": decision.model,
                                  "input_tokens": decision.input_tokens, "output_tokens": decision.output_tokens}
                self.event("assistant", decision.reply)
                if probe or decision.action == "done":
                    break
                text = "Wynik ostatniej akcji: " + self.act(config, decision, run_motion)
        except claude_bridge.ClaudeFailure as error:
            with self.lock:
                self.model = {"status": "unchecked" if self.cancel.is_set() else error.code,
                              "name": self.model_id}
            self.event("system" if self.cancel.is_set() else "error",
                       "Przerwano sesję." if self.cancel.is_set() else str(error))
        except InterruptedError:
            with self.lock:
                if self.model["status"] in ("checking", "thinking"):
                    self.model["status"] = "unchecked"
            self.event("system", "Przerwano sesję. Jeśli napęd jest włączony, ramię trzyma pozycję.")
        except (KeyError, ValueError, OSError, RuntimeError, cv2.error) as error:
            with self.lock:
                if self.model["status"] in ("checking", "thinking"):
                    self.model["status"] = "model_error"
            self.event("error", str(error))
        finally:
            if session is not None:
                session.close()
            if filming:
                self.timelapse(False)
            with self.lock:
                self.child = None
                self.phase = "idle"
                if not probe:
                    self.idle = threading.Timer(IDLE_REST_S, self.rest, kwargs={"quiet": True})
                    self.idle.daemon = True
                    self.idle.start()

    def act(self, config, decision, allowed):
        """Wykonuje akcję modelu. Zwrócony tekst wraca do modelu jako wynik."""
        if decision.action == "look":
            return "Nowa obserwacja w załączeniu."
        if not allowed:
            return "Ruch nie jest dozwolony w tej sesji. Opisz plan i zakończ akcją done."
        if self.blockers and decision.action != "rest":
            return "Kontroler wstrzymał ruch. " + self.blockers[0]
        order = json.dumps({"akcja": decision.action, **decision.args}, ensure_ascii=False)
        with self.lock:
            self.phase = "motion"
        try:
            with self.sensors, so101.robot_bus(config) as bus:
                result = so101.perform(config, bus, decision.action, decision.args, self.cancel.is_set)
        except InterruptedError:
            raise
        except (KeyError, ValueError, OSError, RuntimeError) as error:
            self.event("error", f"{order} → {error}")
            return f"Błąd: {error}"
        finally:
            with self.lock:
                if self.phase == "motion":
                    self.phase = "model"
        self.event("movement", f"{order} → {result}")
        return result

    def timelapse(self, on, label=""):
        """Film poklatkowy z górnej kamery, jak tryb „Poklatkowe” w iPhonie: 2 klatki/s, odtwarzanie 30 kl./s."""
        with self.lock:
            if on == (self.lapse is not None):
                return False
            if on:
                config = self.config()
                # Klatki zbierają się w katalogu roboczym projektu; do katalogu docelowego trafia tylko film.
                root = self.path.parent / "timelapse"
                name = (datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + re.sub(r"\W+", "-", label)[:40]).strip("-")
                folder = root / name
                folder.mkdir(parents=True)
                video = Path(config.get("katalog_timelapse") or root).expanduser() / f"SO101-{name}.mp4"
                # Jeden ffmpeg na całe nagranie zapisuje klatki prosto na dysk.
                # ponytail: około 0,3 MB/s na dysku do końca nagrania; wielogodzinne
                # nagrania wymagałyby przerzedzania klatek w locie, jak robi to iPhone.
                recorder = subprocess.Popen(
                    ["ffmpeg", "-hide_banner", "-nostdin", "-loglevel", "error", "-f", "avfoundation",
                     "-framerate", "30", "-pixel_format", "nv12", "-i", f"{config['kamera_górna']['nazwa']}:none",
                     "-vf", "fps=2,scale=1280:-2", "-q:v", "4", str(folder / "%06d.jpg")],
                    stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                atexit.register(recorder.kill)
                self.lapse = {"dir": folder, "video": video, "recorder": recorder, "start": time.monotonic()}
            else:
                lapse, self.lapse = self.lapse, None
                threading.Thread(target=self.lapse_build, args=(lapse,), daemon=True).start()
        return True

    def lapse_build(self, lapse):
        lapse["recorder"].terminate()
        try:
            lapse["recorder"].wait(5)
        except subprocess.TimeoutExpired:
            # Gdy iPhone przestaje dawać obraz, ffmpeg wisi i ignoruje SIGTERM.
            lapse["recorder"].kill()
            lapse["recorder"].wait()
        frames = len(list(lapse["dir"].glob("*.jpg")))
        if frames < 2:
            self.event("error", "Timelapse przerwany: górna kamera nie dała klatek.")
            return
        video = lapse["video"]
        # iPhone przerzedza klatki, żeby film nie przekraczał około 40 s. Tu to samo przy składaniu.
        skip = -(-frames // 1200)
        thin = ["-vf", f"select=not(mod(n\\,{skip})),setpts=N/(30*TB)"] if skip > 1 else []
        try:
            video.parent.mkdir(parents=True, exist_ok=True)
            done = subprocess.run(
                ["ffmpeg", "-hide_banner", "-nostdin", "-loglevel", "error", "-y", "-framerate", "30",
                 "-i", str(lapse["dir"] / "%06d.jpg"), *thin, "-c:v", "libx264",
                 "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(video)],
                capture_output=True, text=True, timeout=900)
        except (OSError, subprocess.SubprocessError) as error:
            self.event("error", f"Nie udało się złożyć timelapse: {error}")
            return
        if done.returncode:
            self.event("error", f"Nie udało się złożyć timelapse: {done.stderr.strip()[-200:]}")
            return
        shutil.rmtree(lapse["dir"])
        with self.lock:
            self.lapse_video = video
        self.event("system", f"Timelapse gotowy: {frames} klatek, plik {video}.")

    def rest(self, quiet=False):
        """Odłożenie ramienia z przycisku albo po bezczynności."""
        with self.lock:
            if self.phase != "idle":
                return False
            self.cancel.clear()
            self.phase = "motion"
        threading.Thread(target=self.rest_task, args=(quiet,), daemon=True).start()
        return True

    def rest_task(self, quiet):
        try:
            with self.sensors, so101.robot_bus(self.config()) as bus:
                moved = so101.lay_down(self.config(), bus, self.cancel.is_set)
            if moved or not quiet:
                self.event("system", "Ramię odłożone, napęd wyłączony." if moved else "Napęd był już wyłączony.")
        except InterruptedError:
            self.event("system", "Przerwano odkładanie. Ramię trzyma pozycję.")
        except (KeyError, ValueError, OSError, RuntimeError) as error:
            self.event("error", f"Odkładanie nie powiodło się: {error}")
        finally:
            with self.lock:
                self.phase = "idle"


class Lapse(BaseModel):
    on: bool


class Prompt(BaseModel):
    prompt: str = Field(min_length=1, max_length=1200)
    execute: bool = False
    effort: Literal["low", "medium", "high", "xhigh", "max"] = "medium"
    model: Literal["claude-opus-5-5", "claude-fable-5-2"] = claude_bridge.MODEL


class Probe(BaseModel):
    model: Literal["claude-opus-5-5", "claude-fable-5-2"] = claude_bridge.MODEL


def make_app(station):
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    secret = secrets.token_urlsafe(24)

    @app.middleware("http")
    async def local_only(request: Request, next_handler):
        host = urlsplit("//" + request.headers.get("host", "")).hostname
        if host not in ("localhost", "127.0.0.1"):
            return JSONResponse({"error": "Panel nasłuchuje tylko lokalnie."}, status_code=403)
        if request.headers.get("sec-fetch-site") == "cross-site":
            return JSONResponse({"error": "Żądanie spoza panelu."}, status_code=403)
        if request.method == "POST":
            origin = request.headers.get("origin")
            if ((origin and urlsplit(origin).netloc != request.headers.get("host")) or
                    not secrets.compare_digest(request.headers.get("x-panel-session", ""), secret)):
                return JSONResponse({"error": "Odśwież kartę panelu."}, status_code=403)
        response = await next_handler(request)
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; img-src 'self' blob: data:; style-src 'self'; "
            "script-src 'self'; base-uri 'none'; frame-ancestors 'none'"
        )
        return response

    @app.get("/")
    def home():
        return HTMLResponse((UI / "index.html").read_text(encoding="utf-8").replace("__PANEL_TOKEN__", secret))

    @app.get("/assets/{name}")
    def resources(name: str):
        if name not in {"panel.css", "panel.js"}:
            return Response(status_code=404)
        return FileResponse(UI / name)

    @app.get("/api/state")
    def state():
        return station.snapshot()

    @app.get("/api/frame/{view}")
    def frame(view: str):
        with station.lock:
            data = station.previews.get(view)
        return Response(data, media_type="image/jpeg") if data else Response(status_code=404)

    @app.get("/api/evidence/{event_id}/{index}")
    def evidence(event_id: int, index: int):
        with station.lock:
            images = list(station.evidence.get(event_id, {}).values())
            data = images[index] if 0 <= index < len(images) else None
        return Response(data, media_type="image/jpeg") if data else Response(status_code=404)

    @app.post("/api/refresh")
    def refresh():
        return {"started": station.refresh()}

    @app.post("/api/model")
    def probe(body: Probe | None = None):
        started = station.submit("Test połączenia. Potwierdź gotowość jednym zdaniem.", False, probe=True,
                                 model=(body or Probe()).model)
        return JSONResponse({"started": started}, status_code=202 if started else 409)

    @app.post("/api/login")
    def login():
        started = station.login()
        return JSONResponse({"started": started}, status_code=202 if started else 409)

    @app.post("/api/prompt")
    def submit(body: Prompt):
        if not body.prompt.strip():
            return JSONResponse({"error": "Wpisz polecenie."}, status_code=422)
        started = station.submit(body.prompt.strip(), body.execute, effort=body.effort, model=body.model)
        return JSONResponse({"started": started}, status_code=202 if started else 409)

    @app.post("/api/timelapse")
    def timelapse(body: Lapse):
        return {"changed": station.timelapse(body.on)}

    @app.get("/api/timelapse/{name}")
    def timelapse_video(name: str):
        with station.lock:
            video = station.lapse_video
        if video is None or name != video.name:
            return Response(status_code=404)
        return FileResponse(video, media_type="video/mp4")

    @app.post("/api/rest")
    def rest():
        started = station.rest()
        return JSONResponse({"started": started}, status_code=202 if started else 409)

    @app.post("/api/stop")
    def stop():
        return {"stopped": station.stop()}

    return app


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=ROOT / "stanowisko.json")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    if shutil.which("caffeinate"):
        # macOS: ekran i komputer nie zasypiają, dopóki działa panel (kamera MacBooka, nagrywanie, ruch ramienia).
        subprocess.Popen(["caffeinate", "-dis", "-w", str(os.getpid())])
    uvicorn.run(make_app(Station(args.config, args.config.parent / "historia.jsonl")), host="127.0.0.1", port=args.port, access_log=False)
