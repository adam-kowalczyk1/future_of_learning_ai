"""Stanowisko pick-and-place dla fizycznego SO-101 z dwiema kamerami."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from dataclasses import dataclass
import json
import math
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time

JOINTS = ("shoulder_pan", "shoulder_lift", "elbow_flex",
          "wrist_flex", "wrist_roll", "gripper")
POSES = ("park", "obserwacja", "nad_pobraniem", "pobranie", "nad_celem", "odłożenie")
PERIOD = 1 / 30
MAX_STEP = 4           # Surowe jednostki enkodera na iterację.
POSITION_TOL = 8      # Około 0,7 stopnia obrotu wału wyjściowego.
MAX_TEMP_C = 55       # Próg prototypu, niezależny od ochrony serwa.
MAX_SEGMENT_TICKS = 720
GRIPPER_TORQUE_LIMIT = 150  # Jednostki promilowe SRAM Feetech.


@dataclass(frozen=True)
class Step:
    label: str
    pose: str
    gripper: str
    camera_check: str | None = None


def plan(config, command):
    words = " ".join(command.casefold().split()).rstrip(".!")
    expected = " ".join(config["polecenie"].casefold().split()).rstrip(".!")
    if words != expected:
        raise ValueError(f"Zapisane polecenie to „{config['polecenie']}”.")
    steps = [
        Step("Sprawdzenie klocka kamerą nadgarstkową", "obserwacja", "otwarty", "nadgarstek"),
        Step("Nad punktem pobrania", "nad_pobraniem", "otwarty", "przed_chwytem"),
        Step("Zejście do klocka", "pobranie", "otwarty"),
        Step("Zamknięcie chwytaka", "pobranie", "chwyt"),
        Step("Uniesienie klocka", "nad_pobraniem", "chwyt", "po_uniesieniu"),
        Step("Przejazd nad cel", "nad_celem", "chwyt"),
        Step("Zejście w miejscu odłożenia", "odłożenie", "chwyt"),
        Step("Otwarcie chwytaka", "odłożenie", "otwarty"),
        Step("Odsunięcie chwytaka", "nad_celem", "otwarty"),
        Step("Powrót do postoju", "park", "otwarty"),
    ]
    if config.get("detekcja", {}).get("tryb") == "puste-tło":
        steps.insert(5, Step("Potwierdzenie pustego pola pobrania",
                              "obserwacja", "chwyt", "puste_pobranie"))
    return steps


def inside(pose, bounds):
    return set(pose) == set(JOINTS) and all(
        type(pose[joint]) is int and bounds[joint][0] <= pose[joint] <= bounds[joint][1]
        for joint in JOINTS
    )


def distance(first, second):
    return max(abs(first[joint] - second[joint]) for joint in JOINTS)


def prepare(config, steps):
    bounds = config["limity"]
    for joint in JOINTS:
        pair = bounds[joint]
        if (not isinstance(pair, list) or len(pair) != 2 or
            not all(type(value) is int for value in pair) or not 0 <= pair[0] < pair[1] <= 4095):
            raise ValueError(f"Uzupełnij zakres roboczy osi {joint}.")
    for name in POSES:
        if not isinstance(config["pozy"][name], dict) or set(config["pozy"][name]) != set(JOINTS[:-1]):
            raise ValueError(f"Zapisz pięć osi pozycji „{name}” na stanowisku.")

    def target(name, gripper):
        return {**config["pozy"][name], "gripper": config["chwytak"][gripper]}

    park = target("park", "otwarty")
    moves = [(step, target(step.pose, step.gripper)) for step in steps]
    opening, grip = park["gripper"], config["chwytak"]["chwyt"]
    if type(opening) is not int or type(grip) is not int:
        raise ValueError("Zapisz pozycje chwytaka dla otwarcia i chwytu.")
    if abs(opening - grip) <= 2 * POSITION_TOL:
        raise ValueError("Pozycje otwarcia i chwytu muszą być rozróżnialne.")
    previous = park
    for step, pose in moves:
        if not inside(previous, bounds) or not inside(pose, bounds):
            raise ValueError(f"Poza zakresem roboczym przy kroku „{step.label}”.")
        if distance(previous, pose) > MAX_SEGMENT_TICKS:
            raise ValueError(f"Odcinek „{step.label}” jest za długi. Zbliż punkty stanowiska.")
        previous = pose
    return park, moves


@contextmanager
def robot_bus(config):
    import fcntl
    from lerobot.robots.so_follower import SO101Follower, SO101FollowerConfig

    robot = SO101Follower(SO101FollowerConfig(port=config["port"], id=config["id"]))
    bus = robot.bus
    port_name = Path(config["port"]).name.removeprefix("cu.").removeprefix("tty.")
    lock_path = Path(tempfile.gettempdir()) / f"so101-{port_name}.lock"
    with lock_path.open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise RuntimeError("Sterownik SO-101 jest już otwarty w innym procesie.") from error
        try:
            # Samo połączenie z magistralą nie wykonuje configure() ani kalibracji.
            # Obecność serw i zgodność kalibracji sprawdzają odczyty z ponowieniami,
            # bo fabryczny handshake LeRobot nie ponawia uszkodzonych pakietów.
            bus.connect(handshake=False)
            stored = [read(bus, name) for name in ("Min_Position_Limit", "Max_Position_Limit", "Homing_Offset")]
            if any((calibration.range_min, calibration.range_max, calibration.homing_offset)
                   != tuple(register[joint] for register in stored)
                   for joint, calibration in bus.calibration.items()):
                raise RuntimeError("Kalibracja serw różni się od pliku LeRobot dla tego ID.")
            yield bus
        finally:
            if bus.is_connected:
                bus.disconnect(disable_torque=False)


RETRY = 5  # Na tym stanowisku około 12% pojedynczych odczytów wraca uszkodzonych.


def read(bus, register):
    # Uszkodzone pakiety przychodzą seriami (zdarzyło się 6 z rzędu), więc po nieudanej
    # serii prób czyścimy bufor i czekamy chwilę przed następną.
    for pause in (.05, .25, None):
        try:
            return bus.sync_read(register, normalize=False, num_retry=RETRY)
        except ConnectionError:
            if pause is None:
                raise
            time.sleep(pause)
            bus.port_handler.ser.reset_input_buffer()


JUMP = 40  # Większa różnica między dwoma odczytami pod rząd (~5 ms) oznacza uszkodzony pakiet.


def position(bus):
    """Pozycja potwierdzona dwoma zgodnymi odczytami pod rząd.

    Suma kontrolna Feetech ma 8 bitów i przepuszcza część uszkodzonych pakietów. Raz odczyt
    -370° trafił jako zadanie do serwa i ramię odskoczyło do tyłu.
    """
    previous = read(bus, "Present_Position")
    for _ in range(4):
        now = read(bus, "Present_Position")
        if all(0 <= now[joint] <= 4095 and abs(now[joint] - previous[joint]) <= JUMP for joint in now):
            return now
        previous = now
    raise ConnectionError("Odczyty pozycji serw są niespójne.")


def telemetry(bus):
    measured = position(bus)
    return {
        "pozycje": measured,
        "napęd": read(bus, "Torque_Enable"),
        "temperatury_C": read(bus, "Present_Temperature"),
        "poza_kalibracją": {
            joint: {"odczyt": measured[joint], "zakres": [calibration.range_min, calibration.range_max]}
            for joint, calibration in bus.calibration.items()
            if not calibration.range_min <= measured[joint] <= calibration.range_max
        },
    }


def check_temperature(bus):
    measured = read(bus, "Present_Temperature")
    if set(measured) != set(JOINTS) or any(not 0 < value < MAX_TEMP_C for value in measured.values()):
        raise RuntimeError(f"Temperatura poza zakresem pracy: {measured}.")


def move(bus, target, bounds):
    start = position(bus)
    if not inside(start, bounds):
        raise RuntimeError("Bieżąca pozycja jest poza zakresem stanowiska.")
    delta = distance(start, target)
    count = max(1, (delta + MAX_STEP - 1) // MAX_STEP)
    next_tick = time.monotonic()
    for step in range(1, count + 1):
        setpoint = {
            joint: start[joint] + round((target[joint] - start[joint]) * step / count)
            for joint in JOINTS
        }
        next_tick = max(time.monotonic(), next_tick) + PERIOD
        bus.sync_write("Goal_Position", setpoint, normalize=False)
        time.sleep(max(0, next_tick - time.monotonic()))
        measured = position(bus)
        if not inside(measured, bounds) or distance(measured, setpoint) > 24:
            raise RuntimeError("Serwo wyszło z zakresu lub nie nadąża za zadaniem.")
        if step % 15 == 0:
            check_temperature(bus)
    deadline = time.monotonic() + 1.0
    while True:
        measured = position(bus)
        if not inside(measured, bounds):
            raise RuntimeError("Pozycja końcowa jest poza zakresem stanowiska.")
        if distance(measured, target) <= POSITION_TOL:
            return
        if time.monotonic() >= deadline:
            raise RuntimeError("Ramię nie osiągnęło pozycji. Sprawdź mechanikę i chwyt.")
        time.sleep(PERIOD)


# --- Sterowanie przez model: pojedyncze akcje zamiast nauczonej trasy. ---
AGENT_STEP = 6     # Jednostki enkodera na iterację, około 16°/s.
AGENT_LAG = 70     # Większe odstawanie osi od zadania traktujemy jak przeszkodę (~6°).
LIMIT_MARGIN = 12  # Odstęp zakresu pracy od krańców kalibracji serwa.
MAX_BIAS = 90      # Największa korekta ugięcia osi pod ciężarem (~8°).
BIAS_RATE = 3      # O tyle jednostek na krok (30 Hz) korekta dogania ugięcie w trakcie ruchu.


def to_deg(ticks):
    return round((ticks - 2048) * 360 / 4096, 1)


def to_ticks(deg):
    return round(2048 + deg * 4096 / 360)


def work_bounds(config, bus):
    """Zakres osi: wpis z konfiguracji albo kalibracja serwa z marginesem."""
    return {joint: config["limity"].get(joint) or
            [calibration.range_min + LIMIT_MARGIN, calibration.range_max - LIMIT_MARGIN]
            for joint, calibration in bus.calibration.items()}


def agent_state(config, bus):
    """Stan w jednostkach modelu: stopnie od środka serwa, mm, procent otwarcia."""
    from geometria import tool_pose

    measured = position(bus)
    bounds = work_bounds(config, bus)
    low, high = bounds["gripper"]
    tip, direction = tool_pose(measured)
    return {
        "napęd_włączony": any(read(bus, "Torque_Enable").values()),
        "osie_deg": {joint: to_deg(measured[joint]) for joint in JOINTS[:-1]},
        "zakres_osi_deg": {joint: [to_deg(value) for value in bounds[joint]] for joint in JOINTS[:-1]},
        "chwytak_pct": round(100 * (measured["gripper"] - low) / (high - low)),
        "końcówka_xyz_mm": [round(value) for value in tip.tolist()],
        "pochylenie_deg": round(math.degrees(math.asin(max(-1, min(1, -direction[2]))))),
    }


def power_on(bus):
    """Włącza napęd w bieżącym położeniu, z ograniczonym momentem chwytaka."""
    check_temperature(bus)
    if all(read(bus, "Torque_Enable").values()):
        return
    bus.sync_write("Goal_Position", position(bus), normalize=False)
    bus.write("Torque_Limit", "gripper", GRIPPER_TORQUE_LIMIT, normalize=False, num_retry=RETRY)
    bus.enable_torque(num_retry=RETRY)


def power_off(bus):
    """Wyłącza napęd i sprawdza odczytem, bo zdarzyło się, że jedna oś została włączona."""
    for _ in range(3):
        bus.disable_torque(num_retry=RETRY)
        if not any(read(bus, "Torque_Enable").values()):
            return
    raise RuntimeError("Napęd nie potwierdził wyłączenia. Sprawdź ramię.")


def steer(bus, target, bounds, floor_mm=None, stop=lambda: False):
    """Ruch do celu przyciętego do zakresu. Przeszkoda albo stop zostawia ramię w miejscu."""
    from geometria import check_path_segment, tool_xyz_mm

    measured = position(bus)
    # Serwa mają sam człon P i uginają się pod ciężarem. Różnicę między zadaniem a odczytem
    # (bias) przenosimy na kolejny ruch i dociągamy po dojeździe, żeby ramię nie opadało
    # z każdą akcją. Dla chwytaka ta różnica to siła zacisku na przedmiocie.
    bias = {joint: goal - measured[joint] for joint, goal in read(bus, "Goal_Position").items()}
    for joint in JOINTS[:-1]:
        bias[joint] = max(-MAX_BIAS, min(MAX_BIAS, bias[joint]))
    if "gripper" in target:
        bias["gripper"] = 0
    goal = {joint: min(max(int(target.get(joint, measured[joint])), bounds[joint][0]), bounds[joint][1])
            for joint in JOINTS}
    if floor_mm is not None:
        # Start poniżej granicy (ramię leży) nie blokuje ruchu w górę.
        check_path_segment(measured, goal, min(floor_mm, tool_xyz_mm(measured)[2] - 1), 0)
    count = max(1, -(-distance(measured, goal) // AGENT_STEP))
    next_tick = time.monotonic()
    for step in range(1, count + 1):
        expected = {joint: measured[joint] + round((goal[joint] - measured[joint]) * step / count)
                    for joint in JOINTS}
        bus.sync_write("Goal_Position", {joint: expected[joint] + bias[joint] for joint in JOINTS},
                       normalize=False)
        next_tick = max(time.monotonic(), next_tick) + PERIOD
        time.sleep(max(0, next_tick - time.monotonic()))
        # Chwytak pomijamy: zaciska się na przedmiocie z ograniczonym momentem.
        behind = lambda joint: abs(now[joint] - expected[joint])
        now = read(bus, "Present_Position")  # Jeden odczyt na krok, żeby nie spowalniać ruchu.
        late = max(JOINTS[:-1], key=behind)
        halted = stop()
        if halted or behind(late) > AGENT_LAG:
            # Zatrzymanie zapisuje odczyt jako zadanie, więc najpierw go potwierdzamy.
            now = position(bus)
            late = max(JOINTS[:-1], key=behind)
            if not halted and bias[late] * (goal[late] - measured[late]) < 0:
                # Korekta zebrana przy docisku (np. do maty) ciągnie przeciw ruchowi i sama
                # wygląda jak przeszkoda. Zerujemy ją raz; prawdziwa przeszkoda zatrzyma dalej.
                bias[late] = 0
                continue
        if halted or behind(late) > AGENT_LAG:
            bus.sync_write("Goal_Position", now, normalize=False)
            if halted:
                raise InterruptedError()
            raise RuntimeError(f"Oś {late} nie nadąża za zadaniem ({to_deg(now[late])}° zamiast "
                               f"{to_deg(expected[late])}°). Prawdopodobna przeszkoda, ramię zatrzymane.")
        # Ugięcie rośnie w ruchu, gdy ramię odrywa się od maty albo wyciąga dalej. Bez dociągania
        # podniesienie z maty przy wysięgu 28 cm kończyło się fałszywą „przeszkodą”.
        for joint in JOINTS[:-1]:
            nudge = max(-BIAS_RATE, min(BIAS_RATE, expected[joint] - now[joint]))
            bias[joint] = max(-MAX_BIAS, min(MAX_BIAS, bias[joint] + nudge))
        if step % 15 == 0:
            check_temperature(bus)
    for _ in range(4):
        time.sleep(.25)
        now = position(bus)
        error = {joint: goal[joint] - now[joint] for joint in JOINTS[:-1]}
        if max(map(abs, error.values())) <= 4:
            break
        for joint, value in error.items():
            bias[joint] = max(-MAX_BIAS, min(MAX_BIAS, bias[joint] + value))
        bus.sync_write("Goal_Position", {joint: goal[joint] + bias[joint] for joint in JOINTS},
                       normalize=False)


def lay_down(config, bus, stop=lambda: False):
    """Przejazd nad pozycję spoczynku, opuszczenie i wyłączenie napędu."""
    if not any(read(bus, "Torque_Enable").values()):
        return False
    full = {joint: [calibration.range_min, calibration.range_max]
            for joint, calibration in bus.calibration.items()}
    rest = config["pozy"]["spoczynek"]
    steer(bus, {**config["pozy"]["obserwacja"], "gripper": rest["gripper"]}, full,
          config["geometria"]["minimalne_z_mm"], stop)
    steer(bus, rest, full, None, stop)
    power_off(bus)
    return True


def perform(config, bus, action, args, stop=lambda: False):
    """Wykonuje jedną akcję modelu i zwraca opis wyniku."""
    from geometria import target_pose

    if action == "rest":
        lay_down(config, bus, stop)
        return "Ramię leży w pozycji spoczynku, napęd wyłączony."
    bounds = work_bounds(config, bus)
    power_on(bus)
    if action == "move_joints" and args.get("joints_deg"):
        target = {joint: to_ticks(value) for joint, value in args["joints_deg"].items()}
    elif action == "move_xyz" and args.get("xyz_mm"):
        current = position(bus)
        seed = {joint: min(max(current[joint], bounds[joint][0]), bounds[joint][1]) for joint in JOINTS[:-1]}
        # Stromego podejścia często nie da się osiągnąć daleko od podstawy: łagodzimy je co 10°.
        for pitch in range(round(args.get("pitch_deg", 70)), 39, -10):
            try:
                target = target_pose(args["xyz_mm"], pitch, seed, bounds)
                break
            except ValueError as error:
                unreachable = error
        else:
            raise unreachable
        steer(bus, target, bounds, config["geometria"]["minimalne_z_mm"], stop)
        return f"Ruch wykonany z pochyleniem {pitch}°."
    elif action == "gripper" and "gripper_pct" in args:
        low, high = bounds["gripper"]
        target = {"gripper": round(low + (high - low) * args["gripper_pct"] / 100)}
    else:
        raise ValueError(f"Akcja {action} nie ma wymaganych parametrów.")
    steer(bus, target, bounds, config["geometria"]["minimalne_z_mm"], stop)
    return "Ruch wykonany."


def validate_geometry(config, park, moves):
    from geometria import check_path_segment

    geometry = config["geometria"]
    floor = geometry["minimalne_z_mm"]
    radius = geometry["promień_podstawy_mm"]
    if any(type(value) not in (int, float) or not math.isfinite(value) for value in (floor, radius)):
        raise ValueError("Wpisz zmierzoną granicę wysokości i promień strefy podstawy.")
    if radius <= 0 or floor < 0:
        raise ValueError("Granica stołu i strefa podstawy muszą odpowiadać fizycznej geometrii.")
    if config.get("park_podparty") is not True:
        raise ValueError("Praca autonomiczna wymaga postoju, który podpiera ramię po wyłączeniu napędu.")
    previous = park
    for step, target in moves:
        check_path_segment(previous, target, floor, radius)
        if step.camera_check == "nadgarstek":
            check_path_segment(target, park, floor, radius)
        previous = target


def execute(config, park, moves, widok=None):
    validate_geometry(config, park, moves)
    bounds = config["limity"]
    with robot_bus(config) as bus:
        check_temperature(bus)
        for joint, calibration in bus.calibration.items():
            low, high = bounds[joint]
            if low <= calibration.range_min or high >= calibration.range_max:
                raise RuntimeError(f"Zakres {joint} musi mieścić się wewnątrz kalibracji serwa.")
        if any(value != 0 for value in read(bus, "Operating_Mode").values()):
            raise RuntimeError("Wszystkie serwa muszą pracować w trybie pozycyjnym.")
        if any(value != 0 for value in read(bus, "Torque_Enable").values()):
            raise RuntimeError("Napęd jest już włączony. Zakończ poprzednią sesję.")
        if bus.read("Max_Torque_Limit", "gripper", normalize=False) not in range(1, 501):
            raise RuntimeError("Sprawdź w LeRobot ograniczenie momentu chwytaka do 50%.")
        current = position(bus)
        if not inside(current, bounds) or distance(current, park) > POSITION_TOL:
            raise RuntimeError("Ustaw ramię w zapisanej pozycji park z otwartym chwytakiem.")
        initial_limit = bus.read("Torque_Limit", "gripper", normalize=False)
        if initial_limit <= 0:
            raise RuntimeError("Chwytak ma wyłączony moment w rejestrze ogranicznika.")
        cap = min(initial_limit, GRIPPER_TORQUE_LIMIT)
        bus.write("Torque_Limit", "gripper", cap, normalize=False)
        if bus.read("Torque_Limit", "gripper", normalize=False) != cap:
            raise RuntimeError("Chwytak nie potwierdził nastawionego ograniczenia momentu.")
        area_before_grasp = None
        wrist_before = None
        try:
            bus.sync_write("Goal_Position", current, normalize=False)
            bus.enable_torque()
            for step, target in moves:
                print(step.label, flush=True)
                check_temperature(bus)
                move(bus, target, bounds)
                if step.camera_check == "nadgarstek":
                    try:
                        if widok is None:
                            verify_wrist(config, bus)
                        else:
                            observation_frame(config, bus)
                    except Exception:
                        check_temperature(bus)
                        if distance(position(bus), target) <= POSITION_TOL:
                            move(bus, park, bounds)
                            bus.disable_torque(num_retry=1)
                        raise
                elif step.camera_check == "przed_chwytem":
                    if widok is None:
                        area_before_grasp = wrist_marker_area(config, bus, target)
                    else:
                        wrist_before = frame_at_pose(config, bus, target)
                elif step.camera_check == "po_uniesieniu":
                    if widok is None:
                        raised_area = wrist_marker_area(config, bus, target)
                        if area_before_grasp is None or raised_area < area_before_grasp * 1.25:
                            raise RuntimeError("Kamera nie potwierdziła uniesienia znacznika z blatu.")
                    else:
                        from wizja import zmiana_przy_szczękach
                        wrist_after = frame_at_pose(config, bus, target)
                        zmiana_przy_szczękach(wrist_before, wrist_after, config["detekcja"]["pole_przy_szczękach"])
                elif step.camera_check == "puste_pobranie":
                    if widok.klocki(camera_frame(config, "górna")):
                        raise RuntimeError("Po uniesieniu górna kamera nadal widzi obiekt w polu pracy.")
                    print("Górna kamera potwierdziła puste pole po uniesieniu.", flush=True)
            bus.disable_torque(num_retry=1)
            if any(read(bus, "Torque_Enable").values()):
                raise RuntimeError("Napęd nie potwierdził wyłączenia w pozycji park.")
        except (Exception, KeyboardInterrupt):
            # Próba zatrzymania w bieżącej pozycji. Odcięcie momentu może opuścić ramię.
            try:
                current = position(bus)
                if inside(current, bounds):
                    bus.sync_write("Goal_Position", current, normalize=False)
                else:
                    print("Pozycja poza zakresem. Sprawdź fizycznie stan ramienia.", file=sys.stderr)
            except Exception as stop_error:
                print(f"Brak potwierdzenia zatrzymania: {stop_error}", file=sys.stderr)
            raise


def camera_frame(config, view="nadgarstek", *, timeout=6):
    import cv2

    camera = config[{"nadgarstek": "kamera", "górna": "kamera_górna", "bok": "kamera_boczna"}[view]]
    if sys.platform == "darwin":
        import numpy as np

        # Use the AVFoundation device name. OpenCV and FFmpeg can enumerate cameras differently.
        try:
            result = subprocess.run(
                ["ffmpeg", "-hide_banner", "-nostdin", "-loglevel", "error",
                 "-f", "avfoundation", "-framerate", "30", "-pixel_format", "nv12",
                 "-i", f"{camera['nazwa']}:none", "-vf", "select=gte(n\\,20)", "-frames:v", "1",
                 "-f", "image2pipe", "-vcodec", "png", "pipe:1"],
                capture_output=True, timeout=timeout, check=False,
            )
        except subprocess.TimeoutExpired as error:
            raise RuntimeError(f"Kamera {camera['nazwa']} nie zwróciła obrazu w {timeout} s.") from error
        if result.returncode or not result.stdout:
            raise RuntimeError(f"Brak obrazu z {camera['nazwa']}. {result.stderr.decode(errors='replace').strip()}")
        frame = cv2.imdecode(np.frombuffer(result.stdout, dtype=np.uint8), cv2.IMREAD_COLOR)
        if frame is None:
            raise RuntimeError("FFmpeg nie zwrócił prawidłowej klatki.")
        return frame

    with_camera = cv2.VideoCapture(camera["indeks"])
    try:
        if not with_camera.isOpened():
            raise RuntimeError("Brak dostępu do kamery. Sprawdź indeks i uprawnienie systemowe.")
        with_camera.set(cv2.CAP_PROP_FRAME_WIDTH, camera["szerokość"])
        with_camera.set(cv2.CAP_PROP_FRAME_HEIGHT, camera["wysokość"])
        frame = None
        for _ in range(18):
            received, candidate = with_camera.read()
            if received and candidate is not None:
                frame = candidate
        if frame is None:
            raise RuntimeError("Kamera nie zwróciła obrazu.")
        return frame
    finally:
        with_camera.release()


def marker_report(config, frame):
    import cv2

    target = config["kamera"]["aruco_id"]
    if type(target) is not int or not 0 <= target < 50:
        raise ValueError("ID znacznika z DICT_4X4_50 musi być od 0 do 49.")
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    dictionary = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
    corners, ids, _ = cv2.aruco.ArucoDetector(dictionary).detectMarkers(gray)
    matches = [] if ids is None else [
        tag.reshape(4, 2).tolist() for tag, marker_id in zip(corners, ids.ravel())
        if int(marker_id) == target and cv2.contourArea(tag) >= 100
    ]
    return {"rozmiar": [frame.shape[1], frame.shape[0]], "narożniki": matches}


def rectangle(frame_size, area):
    if not isinstance(area, list) or len(area) != 4 or any(type(value) is not int for value in area):
        raise ValueError("Wpisz ROI jako [x, y, szerokość, wysokość] w pikselach.")
    x, y, width, height = area
    if min(x, y) < 0 or min(width, height) < 4 or x + width > frame_size[0] or y + height > frame_size[1]:
        raise ValueError("ROI nie mieści się w obrazie.")
    return x, y, x + width, y + height


def tag_zone(config, report):
    camera = config["kamera_górna"]
    size = report["rozmiar"]
    if size != [camera["szerokość"], camera["wysokość"]]:
        raise ValueError(f"Obraz ma {size[0]}×{size[1]}. Ustaw rzeczywistą rozdzielczość i ROI.")
    source = rectangle(size, camera["pobranie"])
    dest = rectangle(size, camera["cel"])
    if max(source[0], dest[0]) < min(source[2], dest[2]) and max(source[1], dest[1]) < min(source[3], dest[3]):
        raise ValueError("Pola pobrania i celu muszą być rozłączne.")
    if len(report["narożniki"]) != 1:
        return None
    corners, = report["narożniki"]
    for name, (left, top, right, bottom) in (("pobranie", source), ("cel", dest)):
        if all(left <= x < right and top <= y < bottom for x, y in corners):
            return name
    return None


def frame_at_pose(config, bus, target):
    before = position(bus)
    if distance(before, target) > POSITION_TOL:
        raise RuntimeError("Do zdjęcia przywróć zapisaną pozycję obserwacji.")
    frame = camera_frame(config)
    after = position(bus)
    if distance(after, before) > 4 or distance(after, target) > POSITION_TOL:
        raise RuntimeError("Ramię przesunęło się podczas zdjęcia.")
    return frame


def observation_frame(config, bus):
    pose = config["pozy"]["obserwacja"]
    opening = config["chwytak"]["otwarty"]
    if not isinstance(pose, dict) or set(pose) != set(JOINTS[:-1]) or type(opening) is not int:
        raise ValueError("Zapisz pozycję obserwacji i odczyt otwartego chwytaka.")
    return frame_at_pose(config, bus, {**pose, "gripper": opening})


def verify_wrist(config, bus):
    report = marker_report(config, observation_frame(config, bus))
    if len(report["narożniki"]) != 1:
        raise RuntimeError("Kamera nadgarstkowa nie potwierdziła znacznika przed pobraniem.")
    print("Kamera nadgarstkowa potwierdziła znacznik.", flush=True)


def wrist_marker_area(config, bus, target):
    import cv2
    import numpy as np

    report = marker_report(config, frame_at_pose(config, bus, target))
    if len(report["narożniki"]) != 1:
        raise RuntimeError("Kamera nadgarstkowa straciła znacznik w czasie chwytu.")
    return cv2.contourArea(np.asarray(report["narożniki"][0], dtype=np.float32))


def verify_overhead(config, expected, widok=None, wzorzec=None):
    frame = camera_frame(config, "górna")
    if widok is not None:
        expected_object = widok.jeden_w_polu(frame, config["kamera_górna"][expected])
        if wzorzec is not None and not wzorzec.wygląda_podobnie(expected_object):
            raise RuntimeError("Wygląd obiektu w miejscu odłożenia nie odpowiada pobranemu klockowi.")
        print(f"Górna kamera potwierdziła klocek w polu „{expected}”.", flush=True)
        return expected_object
    report = marker_report(config, frame)
    if tag_zone(config, report) != expected:
        moment = "po odłożeniu" if expected == "cel" else "przed pobraniem"
        raise RuntimeError(f"Kamera {moment} nie potwierdziła znacznika w polu „{expected}”.")
    print(f"Kamera górna potwierdziła znacznik w polu „{expected}”.", flush=True)


def route_from_camera(config, block, directory):
    from geometria import pixel_to_table, plan_table_route

    route = config["plan_z_kadru"]
    calibration = json.loads((directory / route["mapa"]).read_text(encoding="utf-8"))
    camera = config["kamera_górna"]
    size = [camera["szerokość"], camera["wysokość"]]
    if calibration["rozmiar"] != size:
        raise ValueError("Mapa stołu i górna kamera mają różne rozmiary.")
    left, top, right, bottom = rectangle(size, camera["cel"])
    source = pixel_to_table(calibration, block.x, block.y)
    destination = pixel_to_table(calibration, (left + right) / 2, (top + bottom) / 2)
    poses = plan_table_route(source, destination, route["wysokości_mm"], config["pozy"]["obserwacja"],
                             config["limity"], route["pitch_deg"])
    return {**config, "pozy": {**config["pozy"], **poses}}


def save_station(path, config):
    config["zatwierdzone_stanowisko"] = False
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, delete=False
    ) as stream:
        temporary = Path(stream.name)
        try:
            json.dump(config, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
            stream.close()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


def teach_position(path, config, name):
    with robot_bus(config) as bus:
        if any(read(bus, "Torque_Enable").values()):
            raise RuntimeError("Do ręcznego nauczania napęd musi być wyłączony.")
        measured = position(bus)
    if name in POSES:
        value = {joint: measured[joint] for joint in JOINTS[:-1]}
        config["pozy"][name] = value
    else:
        value = measured["gripper"]
        config["chwytak"][name] = value
    save_station(path, config)
    print(json.dumps({name: value}, ensure_ascii=False))


def teach_zone(path, config, name):
    report = marker_report(config, camera_frame(config, "górna"))
    width, height = report["rozmiar"]
    camera = config["kamera_górna"]
    if [width, height] != [camera["szerokość"], camera["wysokość"]]:
        raise ValueError(f"Oczekiwano ustawionej rozdzielczości, kamera zwróciła {width}×{height}.")
    if len(report["narożniki"]) != 1:
        raise RuntimeError("W kadrze musi być widoczny dokładnie jeden znacznik o zapisanym ID.")
    corners, = report["narożniki"]
    xs, ys = zip(*corners)
    left = max(0, math.floor(min(xs)) - 8)
    top = max(0, math.floor(min(ys)) - 8)
    right = min(width, math.ceil(max(xs)) + 9)
    bottom = min(height, math.ceil(max(ys)) + 9)
    camera[name] = [left, top, right - left, bottom - top]
    other = "cel" if name == "pobranie" else "pobranie"
    if camera[other] is not None and tag_zone(config, report) != name:
        raise RuntimeError("Pola pobrania i celu muszą być rozłączne.")
    save_station(path, config)
    print(json.dumps({name: camera[name]}, ensure_ascii=False))


def diagnose(config, widok=None, directory=Path(".")):
    with robot_bus(config) as bus:
        arm = telemetry(bus)
    findings = []
    if arm["poza_kalibracją"]:
        findings.append("Bieżąca pozycja jest poza zapisaną kalibracją serw.")
    if any(arm["napęd"].values()):
        findings.append("Napęd jest już włączony.")
    camera_reports = {}
    upper_objects = []
    for view in ("górna", "nadgarstek"):
        try:
            frame = camera_frame(config, view)
            if widok is None:
                report = marker_report(config, frame)
            else:
                report = {"rozmiar": [frame.shape[1], frame.shape[0]]}
                if view == "górna":
                    upper_objects = widok.klocki(frame)
                    report["klocki"] = [k.dane() for k in upper_objects]
            camera_reports[view] = report
        except (RuntimeError, ValueError, OSError, subprocess.SubprocessError) as error:
            camera_reports[view] = {"błąd": str(error)}
            findings.append(f"Brak obrazu: {view}.")
    if "narożniki" in camera_reports["górna"] and len(camera_reports["górna"]["narożniki"]) != 1:
        findings.append("Górny kadr nie zawiera jednego widocznego znacznika zadania.")
    if "klocki" in camera_reports["górna"] and len(camera_reports["górna"]["klocki"]) != 1:
        findings.append("W roboczym obszarze górnego kadru nie ma jednego klocka.")
    use_camera_route = config.get("plan_z_kadru") is not None
    expected_poses = ("park", "obserwacja") if use_camera_route else POSES
    missing_poses = [name for name in expected_poses if config["pozy"][name] is None]
    if missing_poses:
        findings.append(f"Nie zapisano pozycji: {', '.join(missing_poses)}.")
    try:
        if use_camera_route:
            if len(upper_objects) != 1:
                raise ValueError("Wyliczenie trasy wymaga wykrycia jednego klocka.")
            if not upper_objects[0].w_polach(config["kamera_górna"]["pobranie"]):
                raise ValueError("Wykryty klocek leży poza nauczonym polem pobrania.")
            config = route_from_camera(config, upper_objects[0], directory)
        park, moves = prepare(config, plan(config, config["polecenie"]))
        validate_geometry(config, park, moves)
        if not inside(arm["pozycje"], config["limity"]) or distance(arm["pozycje"], park) > POSITION_TOL:
            findings.append("Ramię jest poza zapisaną pozycją startową.")
        if "narożniki" in camera_reports["górna"] and tag_zone(config, camera_reports["górna"]) != "pobranie":
            findings.append("Górna kamera nie potwierdziła znacznika w polu pobrania.")
    except (ValueError, KeyError, TypeError, OSError) as error:
        findings.append(str(error))
    if config["zatwierdzone_stanowisko"] is not True:
        findings.append("Trasa stanowiska oczekuje na fizyczne sprawdzenie prześwitu.")
    print(json.dumps({"ramię": arm, "kamery": camera_reports, "do_uruchomienia": findings},
                     ensure_ascii=False, indent=2))
    return int(bool(findings))


def interrupt(_signal, _frame):
    raise KeyboardInterrupt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path("stanowisko.json"))
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("status", help="Odczyt serw bez wydawania poleceń ruchu.")
    commands.add_parser("diagnostyka", help="Sprawdzenie serw, obu kamer i konfiguracji bez ruchu.")
    commands.add_parser("geometria", help="Nominalna pozycja końcówki z bieżących odczytów.")
    calibrate = commands.add_parser("kalibruj-stół", help="Dopasowanie pikseli iPhone’a do płaszczyzny stołu.")
    calibrate.add_argument("pomiary", type=Path)
    calibrate.add_argument("wynik", type=Path)
    pixel = commands.add_parser("piksel-na-stół", help="Odczyt współrzędnych na płaszczyźnie stołu.")
    pixel.add_argument("kalibracja", type=Path)
    pixel.add_argument("u", type=float)
    pixel.add_argument("v", type=float)
    propose = commands.add_parser("proponuj-pozycję", help="Nominalna kinematyka odwrotna bez ruchu.")
    propose.add_argument("xyz_mm", type=float, nargs=3)
    propose.add_argument("--pitch", type=float, default=90)
    teach = commands.add_parser("zapisz-pozycję", help="Zapis aktualnych odczytów do konfiguracji.")
    teach.add_argument("nazwa", choices=(*POSES, "otwarty", "chwyt"))
    zone = commands.add_parser("zapisz-pole", help="Zapis pola wokół znacznika widocznego w kamerze.")
    zone.add_argument("nazwa", choices=("pobranie", "cel"))
    for name in ("plan", "sprawdz", "wykonaj"):
        action = commands.add_parser(name)
        action.add_argument("polecenie")
        if name == "wykonaj":
            action.add_argument("--ruch", action="store_true")
    capture = commands.add_parser("klatka")
    capture.add_argument("plik", type=Path)
    inspect = commands.add_parser("obraz")
    inspect.add_argument("--plik", type=Path)
    find = commands.add_parser("znajdź-klocki", help="Wykrywanie zwartego obiektu na tle maty.")
    find.add_argument("--plik", type=Path)
    find.add_argument("--mapa", type=Path)
    commands.add_parser("trasa-z-kadru", help="Wyliczenie trasy z obrazu i z mapy stołu bez ruchu.")
    for action in (capture, inspect):
        action.add_argument("--kamera", choices=("nadgarstek", "górna"), default="nadgarstek")
    args = parser.parse_args()
    try:
        config = json.loads(args.config.read_text(encoding="utf-8"))
        widok = None
        if args.action in {"diagnostyka", "znajdź-klocki", "trasa-z-kadru", "sprawdz", "wykonaj"} and config.get(
            "detekcja", {}
        ).get("tryb") == "puste-tło":
            from wizja import WidokStołu
            widok = WidokStołu(config["detekcja"], args.config.parent)
        if args.action == "status":
            with robot_bus(config) as bus:
                print(json.dumps(telemetry(bus), ensure_ascii=False, indent=2))
        elif args.action == "diagnostyka":
            return diagnose(config, widok, args.config.parent)
        elif args.action == "znajdź-klocki":
            import cv2
            from geometria import pixel_to_table

            if widok is None:
                raise ValueError("Potrzebna jest konfiguracja detekcji na pustym tle.")
            image = cv2.imread(str(args.plik)) if args.plik else camera_frame(config, "górna")
            if image is None:
                raise ValueError("Brak poprawnego pliku obrazu.")
            mapa = json.loads(args.mapa.read_text(encoding="utf-8")) if args.mapa else None
            if mapa is not None and mapa["rozmiar"] != [image.shape[1], image.shape[0]]:
                raise ValueError("Mapa stołu i klatka mają różne rozmiary.")
            results = []
            for block in widok.klocki(image):
                result = block.dane()
                if mapa is not None:
                    result["xy_mm"] = pixel_to_table(mapa, block.x, block.y)
                results.append(result)
            print(json.dumps(results, ensure_ascii=False))
        elif args.action == "trasa-z-kadru":
            if widok is None or config.get("plan_z_kadru") is None:
                raise ValueError("Planowanie z obrazu wymaga mapy stołu i włączonej detekcji na tle maty.")
            block = verify_overhead(config, "pobranie", widok)
            route = route_from_camera(config, block, args.config.parent)
            park, moves = prepare(route, plan(route, route["polecenie"]))
            validate_geometry(route, park, moves)
            print(json.dumps(route["pozy"], ensure_ascii=False, indent=2))
        elif args.action == "geometria":
            from geometria import tool_xyz_mm

            with robot_bus(config) as bus:
                coordinates = tool_xyz_mm(position(bus)).tolist()
                print(json.dumps({"nominalne_xyz_mm": [round(value, 1) for value in coordinates]}))
        elif args.action == "kalibruj-stół":
            from geometria import calibrate_table

            measured = json.loads(args.pomiary.read_text(encoding="utf-8"))
            calibration = calibrate_table(measured["punkty"], measured["rozmiar"])
            args.wynik.write_text(json.dumps(calibration, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"Maksymalny błąd kontrolny {calibration['max_błąd_mm']:.2f} mm.")
        elif args.action == "piksel-na-stół":
            from geometria import pixel_to_table

            calibration = json.loads(args.kalibracja.read_text(encoding="utf-8"))
            print(json.dumps({"xy_mm": pixel_to_table(calibration, args.u, args.v)}))
        elif args.action == "proponuj-pozycję":
            from geometria import target_pose, tool_pose

            with robot_bus(config) as bus:
                limits = {joint: [calibration.range_min + 8, calibration.range_max - 8]
                          for joint, calibration in bus.calibration.items()}
            seed = config["pozy"]["obserwacja"]
            if seed is None:
                raise ValueError("Nominalne IK potrzebuje zapisanej pozycji obserwacji.")
            axis_target = target_pose(args.xyz_mm, args.pitch, seed, limits)
            point, direction = tool_pose(axis_target)
            print(json.dumps({"nominalne_osie": axis_target, "nominalne_xyz_mm": point.tolist(),
                              "kierunek_narzędzia": direction.tolist()}, ensure_ascii=False))
        elif args.action == "zapisz-pozycję":
            teach_position(args.config, config, args.nazwa)
        elif args.action == "zapisz-pole":
            teach_zone(args.config, config, args.nazwa)
        elif args.action == "klatka":
            import cv2

            frame = camera_frame(config, args.kamera)
            if not cv2.imwrite(str(args.plik), frame):
                raise OSError("Nie udało się zapisać obrazu.")
            print(f"{args.plik} · {frame.shape[1]}×{frame.shape[0]}")
        elif args.action == "obraz":
            import cv2

            frame = cv2.imread(str(args.plik)) if args.plik else camera_frame(config, args.kamera)
            if frame is None:
                raise ValueError("Brak poprawnego pliku obrazu.")
            print(json.dumps(marker_report(config, frame), ensure_ascii=False, indent=2))
        else:
            steps = plan(config, args.polecenie)
            if args.action == "plan":
                for number, step in enumerate(steps, 1):
                    print(f"{number}. {step.label} ({step.pose})")
                return 0
            block = None
            if config.get("plan_z_kadru") is not None:
                if widok is None:
                    raise ValueError("Planowanie z obrazu wymaga włączonej detekcji na tle maty.")
                block = verify_overhead(config, "pobranie", widok)
                config = route_from_camera(config, block, args.config.parent)
            park, moves = prepare(config, steps)
            if args.action == "sprawdz":
                if block is None:
                    verify_overhead(config, "pobranie", widok)
                with robot_bus(config) as bus:
                    if widok is None:
                        verify_wrist(config, bus)
                    else:
                        observation_frame(config, bus)
                print("Pozycje, limity i położenie znacznika sprawdzone. Brak poleceń ruchu.")
                return 0
            if not args.ruch or config["zatwierdzone_stanowisko"] is not True:
                raise ValueError("Wykonanie wymaga flagi --ruch i zatwierdzonego stanowiska.")
            size = [config["kamera_górna"][axis] for axis in ("szerokość", "wysokość")]
            tag_zone(config, {"rozmiar": size, "narożniki": []})
            if widok is not None:
                wrist_size = [config["kamera"][axis] for axis in ("szerokość", "wysokość")]
                rectangle(wrist_size, config["detekcja"]["pole_przy_szczękach"])
            signal.signal(signal.SIGTERM, interrupt)
            if block is None:
                block = verify_overhead(config, "pobranie", widok)
            if widok is None:
                execute(config, park, moves)
            else:
                execute(config, park, moves, widok)
            verify_overhead(config, "cel", widok, block)
            print("Zakończono cykl w pozycji park.", flush=True)
    except KeyboardInterrupt:
        print("Przerwano. Sprawdź położenie i stan napędu ramienia.", file=sys.stderr)
        return 130
    except Exception as error:
        print(f"Błąd: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
