"""Leest characters/<naam>/modeling_spec.yaml en leidt alle turnaround-maten af.

Eén bron voor de template-generator én de validator: geen enkel getal in de
templates of de controles is hard-coded; alles komt uit modeling_spec.yaml.

Conventies
- Hoogtes in mm boven de vloer (body) of boven de kin (head).
- Beeld-y groeit naar beneden: y_px = anker_y - hoogte_mm * px_per_mm.
- Laterale maten (x) in mm vanaf de middellijn; positief = rechts in beeld.
"""

from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass, field
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
CHARACTERS = ("mahir", "malik")
VIEWS = ("front", "left", "right", "back", "three_quarter")
SETS = ("body", "head")


def spec_path(name: str) -> Path:
    return REPO_ROOT / "characters" / name / "modeling_spec.yaml"


def load_spec(name: str) -> dict:
    with open(spec_path(name), encoding="utf-8") as f:
        return yaml.safe_load(f)


def spec_sha256(name: str) -> str:
    return hashlib.sha256(spec_path(name).read_bytes()).hexdigest()


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


@dataclass
class SetGeometry:
    """Alle maten van één template-set (body of head) voor één character."""

    set_name: str
    canvas: tuple[int, int]            # (breedte, hoogte) px
    px_per_mm: float
    anchor_y: float                    # vloer (body) of kin (head), px
    centerline_x: float
    heights_mm: dict[str, float]       # landmark -> mm boven het anker
    lateral_mm: dict[str, float]       # halve breedtes / x-offsets vanaf de middellijn
    arm_points_mm: dict[str, tuple[float, float]] = field(default_factory=dict)  # (x, hoogte)
    meta_ears: dict = field(default_factory=dict)                               # ears-blok uit de spec (head)

    def y(self, height_mm: float) -> float:
        return self.anchor_y - height_mm * self.px_per_mm

    def x(self, lateral_mm: float) -> float:
        return self.centerline_x + lateral_mm * self.px_per_mm

    def landmarks_px(self) -> dict[str, float]:
        return {k: round(self.y(v), 1) for k, v in self.heights_mm.items()}


# Welke landmarks in een definitieve view verplicht geannoteerd moeten zijn.
REQUIRED_LANDMARKS = {
    "body": {
        "front": ["floor", "ankle", "knee", "crotch", "wrist", "elbow", "shoulder_line",
                  "chin", "eye_line", "skull_top", "hair_top"],
        "back": ["floor", "ankle", "knee", "crotch", "wrist", "elbow", "shoulder_line",
                 "skull_top", "hair_top"],
        "left": ["floor", "ankle", "knee", "crotch", "shoulder_line", "chin", "eye_line",
                 "skull_top", "hair_top"],
        "right": ["floor", "ankle", "knee", "crotch", "shoulder_line", "chin", "eye_line",
                  "skull_top", "hair_top"],
        "three_quarter": ["floor", "ankle", "knee", "crotch", "shoulder_line", "chin",
                          "eye_line", "skull_top", "hair_top"],
    },
    "head": {
        "front": ["hair_top", "skull_top", "eye_line", "nose_tip", "mouth_line", "chin"],
        "left": ["hair_top", "skull_top", "eye_line", "nose_tip", "mouth_line", "chin"],
        "right": ["hair_top", "skull_top", "eye_line", "nose_tip", "mouth_line", "chin"],
        "three_quarter": ["hair_top", "skull_top", "eye_line", "nose_tip", "mouth_line", "chin"],
        "back": ["hair_top", "skull_top"],
    },
}


# Optionele landmarks: worden gecontroleerd als ze in landmarks.json staan.
# Oren kunnen (bij Malik) deels onder het haar zitten; dan mag de annotatie ontbreken.
OPTIONAL_LANDMARKS = {
    "body": {v: [] for v in ("front", "left", "right", "back", "three_quarter")},
    "head": {"front": ["ear_top", "ear_bottom"], "back": ["ear_top", "ear_bottom"],
             "left": ["ear_top", "ear_bottom"], "right": ["ear_top", "ear_bottom"], "three_quarter": []},
}


def hair_width_m(spec: dict) -> tuple[float, float]:
    """(min, max) totale haarbreedte in m. Vanaf Mahir v1.5.0 een visuele range; daarvoor één waarde."""
    hair = spec["hair"]
    if "silhouet_width_range_m" in hair:
        lo, hi = hair["silhouet_width_range_m"]
        return float(lo), float(hi)
    w = hair["silhouet_width"]["H"] * spec["units"]["H_m"]
    return w, w


def ear_placement_m(spec: dict) -> dict:
    """Oorplaatsing boven de kin: standaard + (optioneel) voorlopige range {bottom: [lo, hi], top: [lo, hi]}."""
    ears = spec["ears"]
    std = ears["placement_above_chin_m"]
    rng = ears.get("placement_provisional_range_m",
                   {"bottom": [std["bottom"], std["bottom"]], "top": [std["top"], std["top"]]})
    return {"bottom": std["bottom"], "top": std["top"], "range": rng}


def body_geometry(spec: dict) -> SetGeometry:
    t = spec["turnaround"]["body"]
    H = spec["units"]["H_m"] * 1000.0
    lm = spec["body"]["landmarks_from_floor_m"]
    heights = {k: v * 1000.0 for k, v in lm.items()}
    heights["floor"] = 0.0

    # A-pose-armconstructie (spec v1.3.0, optie A): gestrekte arm vanaf het SCHOUDERGEWRICHT,
    # 45° onder de horizontaal. Het gewricht ligt één armstraal r onder de schouderlijn en zo, dat de
    # bovencontour van de bovenarm door het acromion loopt: dx = r (1 - cos a) / sin a.
    ap = spec["turnaround"]["arm_pose"]
    ang = math.radians(ap["angle_below_horizontal_deg"])
    limbs = spec["limbs"]
    shoulder_half = spec["shoulders"]["body_acromion_to_acromion"]["m"] * 1000.0 / 2
    sy = heights["shoulder_line"]
    pts = {"acromion": (shoulder_half, sy)}
    sj = ap.get("shoulder_joint")
    if sj:
        r = sj["arm_radius_at_shoulder"]["m"] * 1000.0
        jx, jz = shoulder_half - r * (1 - math.cos(ang)) / math.sin(ang), sy - r
    else:                                   # oude constructie (spec < 1.3.0): pivot op het acromion
        jx, jz = shoulder_half, sy
    pts["shoulder_joint"] = (jx, jz)
    heights["shoulder_joint"] = jz
    x, yh = jx, jz
    for seg, name in (("upper_arm", "elbow"), ("forearm", "wrist"), ("hand", "fingertip")):
        L = limbs[seg]["m"] * 1000.0
        x += L * math.cos(ang)
        yh -= L * math.sin(ang)
        pts[name] = (x, yh)
    heights["elbow"] = pts["elbow"][1]
    heights["wrist"] = pts["wrist"][1]
    heights["fingertip"] = pts["fingertip"][1]

    lateral = {
        "shoulder_half": shoulder_half,
        "shoulder_clothed_half": _m(spec["shoulders"], ("with_jacket", "with_hoodie")) / 2,
        "hips_half": spec["shoulders"]["hips"]["m"] * 1000.0 / 2,
        "head_half": spec["head"]["width_without_ears"]["m"] * 1000.0 / 2,
        "head_ears_half": spec["head"]["width_with_ears"]["H"] * H / 2,
        "hair_half": hair_width_m(spec)[0] * 1000.0 / 2,
        "hair_half_max": hair_width_m(spec)[1] * 1000.0 / 2,
    }
    return SetGeometry("body", tuple(t["canvas_px"]), t["px_per_mm"], t["floor_y_px"],
                       t["centerline_x_px"], heights, lateral, pts)


def head_geometry(spec: dict) -> SetGeometry:
    t = spec["turnaround"]["head"]
    H = spec["units"]["H_m"] * 1000.0
    E = spec["units"]["E_m"] * 1000.0
    lm = spec["body"]["landmarks_from_floor_m"]
    chin = lm["chin"] * 1000.0
    eyes = spec["eyes"]
    eye_line = eyes["eye_line_above_chin"]["m"] * 1000.0
    eye_half_open = eyes["opening_height"]["E"] * E / 2
    heights = {
        "chin": 0.0,
        "mouth_line": spec["mouth"]["center_above_chin"]["m"] * 1000.0,
        "nose_tip": spec["nose"]["tip_above_chin"]["m"] * 1000.0,
        "eye_line": eye_line,
        "eye_top": eye_line + eye_half_open,
        "eye_bottom": eye_line - eye_half_open,
        "brow_bottom": eye_line + eye_half_open + eyes["brows"]["gap_above_eye"]["E"] * E,
        "skull_top": H,
        "hair_top": lm["hair_top"] * 1000.0 - chin,
        "shoulder_line": lm["shoulder_line"] * 1000.0 - chin,  # negatief: onder de kin
    }
    # Oren (spec v1.2.0): numerieke plaatsing; hoogte = top - bottom = ears.height
    ear = ear_placement_m(spec)
    heights["ear_bottom"] = ear["bottom"] * 1000.0
    heights["ear_top"] = ear["top"] * 1000.0

    eye_gap = eyes["gap_between_eyes"]["E"] * E
    lateral = {
        "head_half": spec["head"]["width_without_ears"]["m"] * 1000.0 / 2,
        "head_ears_half": spec["head"]["width_with_ears"]["H"] * H / 2,
        "hair_half": hair_width_m(spec)[0] * 1000.0 / 2,
        "hair_half_max": hair_width_m(spec)[1] * 1000.0 / 2,
        "chin_half": spec["head"]["chin_width"]["m"] * 1000.0 / 2,
        "eye_inner": eye_gap / 2,
        "eye_outer": eye_gap / 2 + E,
        "eye_center": eye_gap / 2 + E / 2,
        "iris_radius": eyes["iris_diameter"]["E"] * E / 2,
        "eye_half_open": eye_half_open,
        "nose_half": spec["nose"]["width"]["m"] * 1000.0 / 2,
        "mouth_half": spec["mouth"]["width_rest"]["m"] * 1000.0 / 2,
        "head_depth": spec["head"]["depth_nose_to_back_of_skull"]["m"] * 1000.0,
        "neck_half": spec["head"]["neck"]["width_H"] * H / 2,
    }
    return SetGeometry("head", tuple(t["canvas_px"]), t["px_per_mm"], t["chin_y_px"],
                       t["centerline_x_px"], heights, lateral, meta_ears=spec["ears"])


def geometry(spec: dict, set_name: str) -> SetGeometry:
    return body_geometry(spec) if set_name == "body" else head_geometry(spec)


def _m(block: dict, keys: tuple[str, ...]) -> float:
    for k in keys:
        if k in block:
            return block[k]["m"] * 1000.0
    raise KeyError(keys)


def image_name(name: str, set_name: str, view: str) -> str:
    return f"{name}_{set_name}_{view}.png"


def turnaround_dir(name: str) -> Path:
    return REPO_ROOT / "characters" / name / "turnaround"
