"""Kinematyka nominalna SO-101 i rzutowanie obrazu na płaszczyznę stołu."""

import math

import cv2
import numpy as np

# Geometria modelu SO-101 Follower z nowym zerem, TheRobotStudio SO-ARM100.
# Przesunięcia są w metrach, kwaterniony zapisane jako [w, x, y, z].
CHAIN = (
    ("shoulder_pan", (.0388353, 0, .0624), (0, 0, -1, 0)),
    ("shoulder_lift", (-.0303992, -.0182778, -.0542), (.5, -.5, -.5, -.5)),
    ("elbow_flex", (-.11257, -.028, 0), (.707107, 0, 0, .707107)),
    ("wrist_flex", (-.1349, .0052, 0), (.707107, 0, 0, -.707107)),
    ("wrist_roll", (0, -.0611, .0181), (.0172091, -.0172091, .706897, .706897)),
)
TIP = np.array([-.0079, -.000218121, -.0981274])


def rotation(quaternion):
    w, x, y, z = np.asarray(quaternion) / np.linalg.norm(quaternion)
    return np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ])


def tool_pose(position):
    origin = np.zeros(3)
    frame = np.eye(3)
    for name, translation, orientation in CHAIN:
        half_angle = (position[name] - 2048) * math.pi / 4096
        origin += frame @ translation
        frame = frame @ rotation(orientation) @ rotation(
            (math.cos(half_angle), 0, 0, math.sin(half_angle))
        )
    return (origin + frame @ TIP) * 1000, -frame[:, 2]


def tool_xyz_mm(position):
    return tool_pose(position)[0]


def target_pose(xyz_mm, pitch_deg, seed, limits):
    """Find a bounded nominal target with a downward tool approach."""
    axes = tuple(name for name, _, _ in CHAIN)
    desired = np.asarray(xyz_mm, dtype=float)
    if desired.shape != (3,) or not np.isfinite(desired).all():
        raise ValueError("Cel XYZ musi zawierać trzy skończone liczby w mm.")
    if not 40 <= pitch_deg <= 90 or np.linalg.norm(desired[:2]) < 1:
        raise ValueError("Użyj kąta podejścia 40–90° i celu z dala od osi podstawy.")
    pitch = math.radians(pitch_deg)
    radial = desired[:2] / np.linalg.norm(desired[:2])
    tool_axis = np.r_[math.cos(pitch) * radial, -math.sin(pitch)]
    lower, upper = np.asarray([limits[axis] for axis in axes], dtype=float).T
    q_start = np.asarray([seed[axis] for axis in axes], dtype=float)
    if np.any(lower >= upper) or np.any(q_start < lower) or np.any(q_start > upper):
        raise ValueError("Początkowa pozycja jest poza zakresem obliczeń IK.")

    def residual(q):
        point, direction = tool_pose(dict(zip(axes, q)))
        return np.r_[point - desired, 70 * (direction - tool_axis)]

    best = None
    for q in (q_start.copy(), (lower + upper) / 2):
        for _ in range(90):
            error = residual(q)
            if np.linalg.norm(error[:3]) <= 2 and np.linalg.norm(error[3:]) <= 5:
                break
            jacobian = np.stack([(residual(q + shift) - residual(q - shift)) / 4
                                 for shift in np.eye(5) * 2], axis=1)
            step = np.linalg.solve(jacobian.T @ jacobian + .004 * np.eye(5), -jacobian.T @ error)
            improvement = False
            step = np.clip(step, -96, 96)
            for scale in (1, .5, .25, .125):
                proposed = np.clip(q + scale * step, lower, upper)
                if np.linalg.norm(residual(proposed)) < np.linalg.norm(error):
                    q = proposed
                    improvement = True
                    break
            if not improvement:
                break
        rounded = np.rint(q).astype(int)
        error = residual(rounded)
        if np.linalg.norm(error[:3]) <= 3 and np.linalg.norm(error[3:]) <= 6:
            travel = np.linalg.norm(rounded - q_start)
            if best is None or travel < best[0]:
                best = (travel, rounded)
    if best is None:
        raise ValueError("Model nominalny nie znalazł zadanego podejścia w podanych limitach.")
    return {axis: int(value) for axis, value in zip(axes, best[1])}


def check_path_segment(first, last, floor_mm, base_radius_mm):
    samples = 1 + max(abs(first[axis] - last[axis]) for axis, _, _ in CHAIN) // 4
    for fraction in np.linspace(0, 1, num=max(2, samples + 1)):
        waypoint = {axis: first[axis] + fraction * (last[axis] - first[axis])
                    for axis, _, _ in CHAIN}
        x, y, z = tool_xyz_mm(waypoint)
        if z < floor_mm or math.hypot(x, y) < base_radius_mm:
            raise ValueError(f"Nominalna końcówka poza granicą. XYZ [mm] = {[round(x), round(y), round(z)]}.")


def calibrate_table(samples, image_size):
    """Fit pixel → base-frame millimetres using measured points on the tabletop."""
    points = np.asarray(samples, dtype=np.float64)
    size = np.asarray(image_size, dtype=np.float64)
    if size.shape != (2,) or np.any(size <= 0):
        raise ValueError("Podaj [szerokość, wysokość] klatki kalibracyjnej.")
    if not np.isfinite(size).all():
        raise ValueError("Wymiary klatki muszą być skończone.")
    if points.ndim != 2 or points.shape[1] != 4 or len(points) < 6 or not np.isfinite(points).all():
        raise ValueError("Podaj co najmniej sześć wierszy [u, v, x_mm, y_mm].")
    pixels, millimetres = points[:, :2], points[:, 2:]
    if (pixels < 0).any() or (pixels >= size).any():
        raise ValueError("Punkt kalibracyjny poza klatką.")
    hull = cv2.convexHull(pixels.astype(np.float32))
    if cv2.contourArea(hull) < 1000 or cv2.contourArea(cv2.convexHull(millimetres.astype(np.float32))) < 1000:
        raise ValueError("Punkty muszą obejmować użyteczny obszar blatu.")
    matrix, _ = cv2.findHomography(pixels, millimetres, method=0)
    if matrix is None:
        raise ValueError("Nie udało się obliczyć homografii.")
    errors = []
    for index in range(len(points)):
        keep = np.arange(len(points)) != index
        local, _ = cv2.findHomography(pixels[keep], millimetres[keep], method=0)
        if local is None:
            raise ValueError("Rozłóż punkty tak, żeby można było zweryfikować każdy osobnym przeliczeniem.")
        probe = cv2.perspectiveTransform(pixels[index:index + 1, None], local)[0, 0]
        errors.append(float(np.linalg.norm(probe - millimetres[index])))
    maximum = max(errors)
    if not math.isfinite(maximum) or maximum > 6:
        raise ValueError(f"Pomiary są niespójne. Maksymalny błąd kontrolny {maximum:.1f} mm.")
    return {"macierz": matrix.tolist(), "obszar": hull.reshape(-1, 2).tolist(),
            "rozmiar": image_size, "max_błąd_mm": maximum}


def pixel_to_table(calibration, u, v):
    hull = np.asarray(calibration["obszar"], dtype=np.float32)
    if not math.isfinite(u) or not math.isfinite(v) or cv2.pointPolygonTest(hull, (u, v), False) < 0:
        raise ValueError("Piksel poza obszarem kalibracji stołu.")
    matrix = np.asarray(calibration["macierz"], dtype=np.float64)
    xy = cv2.perspectiveTransform(np.array([[[u, v]]], dtype=np.float64), matrix)[0, 0]
    return xy.tolist()


def plan_table_route(source, destination, z, seed, limits, pitch):
    """Return bounded nominal poses for picking up and depositing one piece."""
    for key in ("pobranie", "odłożenie", "przejazd"):
        if type(z[key]) not in (int, float) or not math.isfinite(z[key]) or z[key] < 0:
            raise ValueError(f"Wysokość „{key}” musi być zmierzona w milimetrach.")
    if z["przejazd"] < max(z["pobranie"], z["odłożenie"]) + 20:
        raise ValueError("Przejazd wymaga co najmniej 20 mm zapasu nad chwytem i odłożeniem.")
    points = {
        "nad_pobraniem": [*source, z["przejazd"]],
        "pobranie": [*source, z["pobranie"]],
        "nad_celem": [*destination, z["przejazd"]],
        "odłożenie": [*destination, z["odłożenie"]],
    }
    poses = {}
    for name, point in points.items():
        try:
            seed = target_pose(point, pitch, seed, limits)
        except ValueError as error:
            raise ValueError(f"Nie wyznaczono pozycji „{name}”: {error}") from error
        poses[name] = seed
    return poses
