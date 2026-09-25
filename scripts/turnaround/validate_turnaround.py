#!/usr/bin/env python3
"""Valideert een definitieve turnaround van Mahir en/of Malik tegen modeling_spec.yaml.

Verwacht per character in characters/<naam>/turnaround/final/:
  <naam>_body_<view>.png    5 views, schone render (GEEN hulplijnen), achtergrond #C8C8C8
  <naam>_head_<view>.png    5 views
  <naam>_landmarks.json     gemeten landmark-y (px) per view; sjabloon:
                            template/<naam>_landmarks_expected.json

Twee soorten controles:
  A. automatisch uit de pixels (silhouet t.o.v. de achtergrond):
     canvas, achtergrond, vloer, haartop/totale hoogte, middellijn, links/rechts, kruis (waarschuwing)
  B. uit de geannoteerde landmarks (ogen, kin, schedel e.d. zijn niet betrouwbaar automatisch
     te detecteren): elke landmark tegen de spec, hoofdhoogte, consistentie tussen views,
     en de controle of de annotatie klopt met het gemeten silhouet.
  C. tussen characters: lengteverhouding Malik/Mahir.

Alle toleranties komen uit de sectie `tolerances` van modeling_spec.yaml.

Gebruik:
  python3 scripts/turnaround/validate_turnaround.py                  # beide characters + verhouding
  python3 scripts/turnaround/validate_turnaround.py --characters mahir
  python3 scripts/turnaround/validate_turnaround.py --final-root /pad  # <pad>/<naam>/ i.p.v. final/
Exit code: 0 = geen FAIL, 1 = minstens één FAIL.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mm_spec as S  # noqa: E402

VALIDATOR_VERSION = "1.1.0"
FG_THRESHOLD = 12          # max. kanaalverschil met de achtergrond waarboven een pixel "character" is
MIN_ROW_PIXELS = 3         # ruisfilter: een rij/kolom telt pas mee vanaf zoveel voorgrondpixels


@dataclass
class Check:
    id: str
    status: str            # PASS / FAIL / WARN / SKIP
    detail: str
    measured: float | str | None = None
    expected: float | str | None = None
    tolerance: float | str | None = None


class Report:
    def __init__(self, name: str):
        self.name = name
        self.checks: list[Check] = []

    def add(self, id, ok, detail, measured=None, expected=None, tolerance=None, warn_only=False):
        status = "PASS" if ok else ("WARN" if warn_only else "FAIL")
        self.checks.append(Check(id, status, detail, _r(measured), _r(expected), _r(tolerance)))
        return ok

    def skip(self, id, detail):
        self.checks.append(Check(id, "SKIP", detail))

    def fail(self, id, detail):
        self.checks.append(Check(id, "FAIL", detail))

    @property
    def n_fail(self):
        return sum(c.status == "FAIL" for c in self.checks)


def _r(v):
    return round(float(v), 2) if isinstance(v, (int, float, np.floating, np.integer)) else v


# --------------------------------------------------------------------------- pixels

def load_mask(path: Path, bg_rgb):
    im = Image.open(path)
    info = {"mode": im.mode, "size": im.size}
    if im.mode == "RGBA":
        a = np.asarray(im)[..., 3]
        info["alpha_opaque"] = bool((a == 255).all())
    rgb = np.asarray(im.convert("RGB")).astype(np.int16)
    diff = np.abs(rgb - np.array(bg_rgb, dtype=np.int16)).max(axis=2)
    return rgb, diff > FG_THRESHOLD, info


def bbox(mask):
    rows = np.where(mask.sum(axis=1) >= MIN_ROW_PIXELS)[0]
    cols = np.where(mask.sum(axis=0) >= MIN_ROW_PIXELS)[0]
    if len(rows) == 0 or len(cols) == 0:
        return None
    return int(cols[0]), int(rows[0]), int(cols[-1]), int(rows[-1])   # x0, top, x1, bottom


def corner_bg(rgb, size=40):
    h, w, _ = rgb.shape
    patches = [rgb[:size, :size], rgb[:size, w - size:], rgb[h - size:, :size], rgb[h - size:, w - size:]]
    return [np.median(p.reshape(-1, 3), axis=0) for p in patches]


def iou(a, b):
    inter = np.logical_and(a, b).sum()
    union = np.logical_or(a, b).sum()
    return float(inter / union) if union else 0.0


def mirror_about(mask, cx):
    """Spiegelt een masker horizontaal om kolom cx (canvasbreedte blijft gelijk)."""
    w = mask.shape[1]
    out = np.zeros_like(mask)
    xs = np.arange(w)
    src = np.round(2 * cx - xs).astype(int)
    valid = (src >= 0) & (src < w)
    out[:, xs[valid]] = mask[:, src[valid]]
    return out


def crotch_from_centerline(mask, cx, floor_y, band=3):
    """Front/back: vanaf de vloer omhoog langs de middellijn; eerste voorgrond = kruis."""
    col = mask[:, int(cx) - band: int(cx) + band + 1].any(axis=1)
    y = int(floor_y) - 1
    if col[y]:
        return None           # benen raken elkaar op de vloer: niet meetbaar
    while y > 0 and not col[y]:
        y -= 1
    return y


# --------------------------------------------------------------------------- per character

def validate_character(name: str, final_dir: Path) -> tuple[Report, dict]:
    spec = S.load_spec(name)
    tol = spec["tolerances"]
    bg = S.hex_to_rgb(spec["turnaround"]["background_hex"])
    rep = Report(name)
    summary: dict = {"silhouette": {}, "landmarks": {}}

    lm_path = final_dir / f"{name}_landmarks.json"
    annotations = None
    if lm_path.exists():
        try:
            annotations = json.loads(lm_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            rep.fail("landmarks.json", f"{lm_path.name} is geen geldige JSON: {e}")
    else:
        rep.fail("landmarks.json", f"{lm_path.name} ontbreekt in {final_dir}")

    for set_name in S.SETS:
        g = S.geometry(spec, set_name)
        ppm = g.px_per_mm
        lm_tol_px = (tol["body_landmark_mm"] if set_name == "body" else tol["head_landmark_mm"]) * ppm
        expected = g.landmarks_px()
        masks = {}

        for view in S.VIEWS:
            cid = f"{set_name}.{view}"
            path = final_dir / S.image_name(name, set_name, view)
            if not path.exists():
                rep.fail(f"{cid}.file", f"{path.name} ontbreekt")
                continue
            rgb, mask, info = load_mask(path, bg)

            # 1. canvas
            rep.add(f"{cid}.canvas", tuple(info["size"]) == tuple(g.canvas),
                    "canvasafmetingen", f"{info['size'][0]}x{info['size'][1]}",
                    f"{g.canvas[0]}x{g.canvas[1]}", "exact")
            if info["mode"] not in ("RGB", "RGBA") or not info.get("alpha_opaque", True):
                rep.fail(f"{cid}.mode", f"mode {info['mode']}: verwacht RGB (of volledig opake RGBA)")
            if tuple(info["size"]) != tuple(g.canvas):
                continue

            # 2. achtergrond
            dev = max(float(np.abs(c - np.array(bg)).max()) for c in corner_bg(rgb))
            rep.add(f"{cid}.background", dev <= tol["background_rgb"],
                    f"hoeken = {spec['turnaround']['background_hex']}", dev, 0, tol["background_rgb"])

            bb = bbox(mask)
            if bb is None:
                rep.fail(f"{cid}.silhouette", "geen character gevonden (alles is achtergrond)")
                continue
            x0, top, x1, bottom = bb
            masks[view] = mask
            summary["silhouette"][cid] = {"top": top, "bottom": bottom, "x0": x0, "x1": x1}

            # 3. haartop (hoogste pixel) en 4. vloer / totale hoogte
            if set_name == "body":
                rep.add(f"{cid}.floor", abs(bottom - g.anchor_y) <= lm_tol_px,
                        "laagste pixel op de vloerlijn", bottom, g.anchor_y, lm_tol_px)
                total_px = bottom - top
                exp_total = g.anchor_y - expected["hair_top"]
                rep.add(f"{cid}.total_height", abs(total_px - exp_total) <= exp_total * tol["total_height_pct"] / 100,
                        "totale lengte vloer -> haartop (px)", total_px, exp_total,
                        f"{tol['total_height_pct']}%")
            rep.add(f"{cid}.hair_top", abs(top - expected["hair_top"]) <= lm_tol_px,
                    "hoogste pixel = haartop", top, expected["hair_top"], lm_tol_px)

            # 5. middellijn (front/back): bbox-midden van de rijen onder de schouder (body)
            #    of tussen ooglijn en kin (head); haar en asymmetrische lokken tellen niet mee
            if view in ("front", "back"):
                if set_name == "body":
                    r0, r1 = int(expected["shoulder_line"]), int(g.anchor_y)
                else:
                    r0, r1 = int(expected["eye_line"]), int(expected["chin"])
                sub = bbox(mask[r0:r1])
                if sub:
                    cx = (sub[0] + sub[2]) / 2
                    ctol = tol["centerline_mm"] * ppm
                    rep.add(f"{cid}.centerline", abs(cx - g.centerline_x) <= ctol,
                            "silhouet gecentreerd op de middellijn", cx, g.centerline_x, ctol)

            # 6. kruis automatisch (alleen body front/back): waarschuwing, geen FAIL
            if set_name == "body" and view in ("front", "back"):
                cy = crotch_from_centerline(mask, g.centerline_x, bottom)
                if cy is None:
                    rep.skip(f"{cid}.crotch_auto", "benen sluiten aan bij de vloer; kruis niet automatisch meetbaar")
                else:
                    rep.add(f"{cid}.crotch_auto", abs(cy - expected["crotch"]) <= 2 * lm_tol_px,
                            "kruis via middellijn-gat (ruime broeken kunnen afwijken)",
                            cy, expected["crotch"], 2 * lm_tol_px, warn_only=True)

        # 7. links/rechts
        if "left" in masks and "right" in masks:
            sl, sr = summary["silhouette"][f"{set_name}.left"], summary["silhouette"][f"{set_name}.right"]
            hl, hr = sl["bottom"] - sl["top"], sr["bottom"] - sr["top"]
            rep.add(f"{set_name}.left_right.height", abs(hl - hr) <= max(hl, hr) * tol["left_right_height_pct"] / 100,
                    "left en right even hoog", abs(hl - hr), 0, f"{tol['left_right_height_pct']}%")
            rep.add(f"{set_name}.left_right.top", abs(sl["top"] - sr["top"]) <= lm_tol_px,
                    "left en right: zelfde haartop", abs(sl["top"] - sr["top"]), 0, lm_tol_px)
            m_iou = iou(masks["left"], mirror_about(masks["right"], g.centerline_x))
            rep.add(f"{set_name}.left_right.mirror_iou", m_iou >= tol["left_right_mirror_iou_min"],
                    "right gespiegeld om de middellijn valt samen met left (IoU)",
                    m_iou, f">= {tol['left_right_mirror_iou_min']}", None)
        else:
            rep.skip(f"{set_name}.left_right", "left en/of right ontbreekt")

        # 8. consistentie tussen views (silhouet): haartop en vloer
        present = [v for v in S.VIEWS if f"{set_name}.{v}" in summary["silhouette"]]
        if len(present) >= 2:
            xtol = tol["cross_view_mm"] * ppm
            tops = [summary["silhouette"][f"{set_name}.{v}"]["top"] for v in present]
            rep.add(f"{set_name}.cross_view.hair_top", max(tops) - min(tops) <= xtol,
                    f"haartop gelijk in {len(present)} views", max(tops) - min(tops), 0, xtol)
            if set_name == "body":
                bots = [summary["silhouette"][f"body.{v}"]["bottom"] for v in present]
                rep.add("body.cross_view.floor", max(bots) - min(bots) <= xtol,
                        f"vloer gelijk in {len(present)} views", max(bots) - min(bots), 0, xtol)

        # 9. geannoteerde landmarks
        if annotations is None:
            continue
        set_ann = annotations.get("sets", {}).get(set_name, {})
        per_view_values: dict[str, dict[str, float]] = {}
        for view in S.VIEWS:
            cid = f"{set_name}.{view}"
            ann = set_ann.get(view, {}).get("landmarks_y_px")
            if ann is None:
                rep.fail(f"{cid}.landmarks", "geen landmarks_y_px voor deze view in landmarks.json")
                continue
            per_view_values[view] = ann
            for key in S.REQUIRED_LANDMARKS[set_name][view]:
                if key not in ann:
                    rep.fail(f"{cid}.lm.{key}", f"landmark '{key}' ontbreekt")
                    continue
                rep.add(f"{cid}.lm.{key}", abs(ann[key] - expected[key]) <= lm_tol_px,
                        f"{key} volgens spec", ann[key], expected[key], lm_tol_px)
            for key in S.OPTIONAL_LANDMARKS[set_name][view]:
                if key not in ann:
                    rep.skip(f"{cid}.lm.{key}", f"optionele landmark '{key}' niet geannoteerd")
                    continue
                rep.add(f"{cid}.lm.{key}", abs(ann[key] - expected[key]) <= lm_tol_px,
                        f"{key} volgens spec", ann[key], expected[key], lm_tol_px)
            # hoofdhoogte (schedeltop -> kin)
            if "skull_top" in ann and "chin" in ann:
                hh = ann["chin"] - ann["skull_top"]
                exp_hh = spec["units"]["H_m"] * 1000.0 * ppm
                rep.add(f"{cid}.head_height", abs(hh - exp_hh) <= exp_hh * tol["head_height_pct"] / 100,
                        "hoofdhoogte H (kin - schedeltop)", hh, exp_hh, f"{tol['head_height_pct']}%")
            # annotatie moet kloppen met het gemeten silhouet
            sil = summary["silhouette"].get(cid)
            if sil and "hair_top" in ann:
                rep.add(f"{cid}.lm_vs_silhouette.hair_top", abs(ann["hair_top"] - sil["top"]) <= lm_tol_px,
                        "geannoteerde haartop = hoogste pixel", ann["hair_top"], sil["top"], lm_tol_px)
            if sil and set_name == "body" and "floor" in ann:
                rep.add(f"{cid}.lm_vs_silhouette.floor", abs(ann["floor"] - sil["bottom"]) <= lm_tol_px,
                        "geannoteerde vloer = laagste pixel", ann["floor"], sil["bottom"], lm_tol_px)

        xtol = tol["cross_view_mm"] * ppm
        keys = sorted({k for v in per_view_values.values() for k in v})
        for key in keys:
            vals = [v[key] for v in per_view_values.values() if key in v]
            if len(vals) >= 2:
                rep.add(f"{set_name}.cross_view.lm.{key}", max(vals) - min(vals) <= xtol,
                        f"{key} gelijk in {len(vals)} views", max(vals) - min(vals), 0, xtol)
        summary["landmarks"][set_name] = per_view_values

    return rep, summary


def validate_ratio(summaries: dict) -> Report:
    rep = Report("mahir_malik")
    specs = {n: S.load_spec(n) for n in S.CHARACTERS}
    target = specs["malik"]["tolerances"]["height_ratio_malik_mahir"]
    floors = {n: S.body_geometry(specs[n]).anchor_y for n in S.CHARACTERS}

    # a) uit de annotaties: vloer -> schedeltop (dat is de gelockte 0.87)
    try:
        h = {}
        for n in S.CHARACTERS:
            ann = summaries[n]["landmarks"]["body"]["front"]
            h[n] = ann["floor"] - ann["skull_top"]
        ratio = h["malik"] / h["mahir"]
        rep.add("ratio.skull_top", abs(ratio - target["target"]) <= target["abs"],
                "Malik/Mahir, vloer -> schedeltop (body front, annotatie)", ratio, target["target"], target["abs"])
    except (KeyError, TypeError):
        rep.skip("ratio.skull_top", "body-front-annotaties van beide characters nodig")

    # b) uit de pixels: vloer -> haartop, vergeleken met wat de spec daarvoor voorschrijft
    try:
        sil = {n: summaries[n]["silhouette"]["body.front"] for n in S.CHARACTERS}
        meas = (sil["malik"]["bottom"] - sil["malik"]["top"]) / (sil["mahir"]["bottom"] - sil["mahir"]["top"])
        exp = {n: floors[n] - S.body_geometry(specs[n]).landmarks_px()["hair_top"] for n in S.CHARACTERS}
        exp_ratio = exp["malik"] / exp["mahir"]
        rep.add("ratio.hair_top", abs(meas - exp_ratio) <= target["abs"],
                "Malik/Mahir, vloer -> haartop (body front, silhouet)", meas, exp_ratio, target["abs"])
    except (KeyError, TypeError, ZeroDivisionError):
        rep.skip("ratio.hair_top", "body-front-renders van beide characters nodig")
    return rep


# --------------------------------------------------------------------------- output

def write_reports(rep: Report, out_dir: Path, extra: dict | None = None):
    out_dir.mkdir(parents=True, exist_ok=True)
    counts = {s: sum(c.status == s for c in rep.checks) for s in ("PASS", "FAIL", "WARN", "SKIP")}
    data = {
        "subject": rep.name,
        "validator_version": VALIDATOR_VERSION,
        "timestamp_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "result": "FAIL" if counts["FAIL"] else "PASS",
        "counts": counts,
        "checks": [asdict(c) for c in rep.checks],
    }
    if extra:
        data.update(extra)
    (out_dir / f"{rep.name}_validation_report.json").write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    lines = [f"# Turnaround-validatie: {rep.name}", "",
             f"- Resultaat: **{data['result']}**",
             f"- PASS {counts['PASS']} · FAIL {counts['FAIL']} · WARN {counts['WARN']} · SKIP {counts['SKIP']}",
             f"- Validator v{VALIDATOR_VERSION}, {data['timestamp_utc']}", "",
             "| Status | Check | Gemeten | Verwacht | Tolerantie | Omschrijving |",
             "|---|---|---|---|---|---|"]
    order = {"FAIL": 0, "WARN": 1, "SKIP": 2, "PASS": 3}
    for c in sorted(rep.checks, key=lambda c: order[c.status]):
        lines.append(f"| {c.status} | `{c.id}` | {c.measured if c.measured is not None else ''} | "
                     f"{c.expected if c.expected is not None else ''} | "
                     f"{c.tolerance if c.tolerance is not None else ''} | {c.detail} |")
    (out_dir / f"{rep.name}_validation_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--characters", nargs="+", default=list(S.CHARACTERS), choices=S.CHARACTERS)
    ap.add_argument("--final-root", type=Path, default=None,
                    help="map met <naam>/ submappen (standaard: characters/<naam>/turnaround/final)")
    ap.add_argument("--report-root", type=Path, default=None,
                    help="map voor rapporten (standaard: characters/<naam>/turnaround/validation)")
    args = ap.parse_args(argv)

    summaries, any_fail = {}, False
    for name in args.characters:
        final_dir = (args.final_root / name) if args.final_root else S.turnaround_dir(name) / "final"
        rep_dir = (args.report_root / name) if args.report_root else S.turnaround_dir(name) / "validation"
        rep, summary = validate_character(name, final_dir)
        summaries[name] = summary
        write_reports(rep, rep_dir, {"final_dir": str(final_dir), "spec_version": S.load_spec(name)["spec_version"]})
        any_fail |= rep.n_fail > 0
        c = {s: sum(x.status == s for x in rep.checks) for s in ("PASS", "FAIL", "WARN", "SKIP")}
        print(f"{name}: {'FAIL' if rep.n_fail else 'PASS'}  ({c})  -> {rep_dir}")

    if set(args.characters) == set(S.CHARACTERS):
        rr = validate_ratio(summaries)
        rep_dir = args.report_root if args.report_root else S.REPO_ROOT / "characters" / "_shared" / "turnaround_validation"
        write_reports(rr, rep_dir)
        any_fail |= rr.n_fail > 0
        c = {s: sum(x.status == s for x in rr.checks) for s in ("PASS", "FAIL", "WARN", "SKIP")}
        print(f"mahir/malik ratio: {'FAIL' if rr.n_fail else 'PASS'}  ({c})  -> {rep_dir}")
    return 1 if any_fail else 0


if __name__ == "__main__":
    sys.exit(main())
