#!/usr/bin/env python3
"""Genereert de lege, technisch exacte turnaround-templates voor Mahir en Malik.

Alle maten komen uit characters/<naam>/modeling_spec.yaml (via mm_spec.py).
Er wordt GEEN character getekend: alleen hulplijnen, linialen en constructiemarkers.

Output per character in characters/<naam>/turnaround/template/:
  <naam>_<set>_<view>_template.png   opaak: achtergrond + hulplijnen (Blender reference image)
  <naam>_<set>_<view>_guides.png     transparant (RGBA): alleen hulplijnen, als overlay op een render
  <naam>_<set>_overview.png          verkleind overzicht van de 5 views
  <naam>_turnaround_template.json    alle landmarks in px + Blender-plaatsing
  <naam>_landmarks_expected.json     verwachte landmarks per view (sjabloon voor final/)
  MANIFEST.json                      sha256 van de PIXELDATA per bestand (reproduceerbaarheid)

Gebruik:
  python3 scripts/turnaround/generate_templates.py            # genereren
  python3 scripts/turnaround/generate_templates.py --check    # opnieuw berekenen en vergelijken
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mm_spec as S  # noqa: E402

GENERATOR_VERSION = "1.3.0"
FONT_PATH = Path(__file__).resolve().parent / "fonts" / "DejaVuSans.ttf"

# Subtiele, gedempte kleuren (RGBA). Goed zichtbaar op #C8C8C8, zonder te schreeuwen.
C_STRUCT = (70, 70, 70, 255)      # vloer + middellijn
C_BODY = (84, 110, 88, 235)       # lichaamslandmarks (groen-grijs)
C_HEAD = (78, 96, 128, 235)       # hoofd/gezicht (blauw-grijs)
C_HAIR = (120, 92, 70, 220)       # haarvolume (bruin-grijs)
C_WIDTH = (112, 112, 112, 170)    # breedtes (verticale markers)
C_JOINT = (132, 72, 72, 235)      # A-pose gewrichten (rood-grijs)
C_RULER = (95, 95, 95, 200)
C_TEXT = (55, 55, 55, 255)
C_INDIC = (120, 120, 120, 190)    # indicatieve constructie

# Welke horizontale lijnen per set; (landmark, kleur, label)
BODY_LINES = [
    ("hair_top", C_HAIR, "HAIR TOP"),
    ("skull_top", C_HEAD, "SKULL TOP"),
    ("eye_line", C_HEAD, "EYE LINE"),
    ("chin", C_HEAD, "CHIN"),
    ("shoulder_line", C_BODY, "SHOULDER"),
    ("elbow", C_JOINT, "ELBOW (A-pose)"),
    ("wrist", C_JOINT, "WRIST (A-pose)"),
    ("crotch", C_BODY, "CROTCH"),
    ("knee", C_BODY, "KNEE"),
    ("ankle", C_BODY, "ANKLE"),
    ("floor", C_STRUCT, "FLOOR"),
]
HEAD_LINES = [
    ("hair_top", C_HAIR, "HAIR TOP"),
    ("skull_top", C_HEAD, "SKULL TOP"),
    ("brow_bottom", C_HEAD, "BROW (onderkant)"),
    ("eye_top", C_HEAD, "EYE TOP"),
    ("eye_line", C_HEAD, "EYE LINE"),
    ("eye_bottom", C_HEAD, "EYE BOTTOM"),
    ("nose_tip", C_HEAD, "NOSE TIP"),
    ("mouth_line", C_HEAD, "MOUTH"),
    ("chin", C_STRUCT, "CHIN"),
]


def font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_PATH), size)


def dashed_hline(d: ImageDraw.ImageDraw, x0: float, x1: float, y: float, color, width: int, dash: int, gap: int):
    x = x0
    while x < x1:
        d.line([(x, y), (min(x + dash, x1), y)], fill=color, width=width)
        x += dash + gap


def dashed_vline(d: ImageDraw.ImageDraw, x: float, y0: float, y1: float, color, width: int, dash: int, gap: int):
    y = y0
    while y < y1:
        d.line([(x, y), (x, min(y + dash, y1))], fill=color, width=width)
        y += dash + gap


def draw_rulers(d: ImageDraw.ImageDraw, g: S.SetGeometry, H_mm: float, ref_top_mm: float, fnt_small):
    """Mm-liniaal links, H-liniaal (hoofdhoogtes vanaf schedeltop) rechts."""
    W, Hc = g.canvas
    # mm-liniaal: kleine tick per 10 mm, lange tick + label per 100 mm (body) / 50 mm (head)
    major = 100 if g.set_name == "body" else 50
    mm = 0.0
    lo_mm = (g.anchor_y - Hc) / g.px_per_mm
    hi_mm = g.anchor_y / g.px_per_mm
    start = math.floor(lo_mm / 10) * 10
    mm = start
    while mm <= hi_mm:
        y = g.y(mm)
        if 0 <= y <= Hc:
            is_major = abs(mm % major) < 1e-6
            L = 22 if is_major else (12 if abs(mm % 50) < 1e-6 else 7)
            d.line([(0, y), (L, y)], fill=C_RULER, width=1)
            if is_major:
                d.text((26, y - 9), f"{int(mm)} mm", fill=C_TEXT, font=fnt_small)
        mm += 10
    # H-liniaal rechts: ticks per 0.5 H vanaf de schedeltop naar beneden
    k = 0.0
    while True:
        hm = ref_top_mm - k * H_mm
        y = g.y(hm)
        if y > Hc or y < 0 and k > 0 and hm < lo_mm:
            break
        if 0 <= y <= Hc:
            whole = abs(k - round(k)) < 1e-6
            L = 22 if whole else 11
            d.line([(W - L, y), (W, y)], fill=C_RULER, width=2 if whole else 1)
            if whole:
                label = f"{int(round(k))} H"
                tw = d.textlength(label, font=fnt_small)
                d.text((W - L - 6 - tw, y - 9), label, fill=C_TEXT, font=fnt_small)
        k += 0.5
        if k > 12:
            break


def draw_hlines(d, g: S.SetGeometry, lines, fnt, fnt_small, margin_l: int, margin_r: int):
    W, _ = g.canvas
    for key, col, label in lines:
        if key not in g.heights_mm:
            continue
        y = g.y(g.heights_mm[key])
        if not (0 <= y <= g.canvas[1]):
            continue
        width = 3 if key in ("floor", "chin") and col == C_STRUCT else 2
        if key in ("floor",) or (g.set_name == "head" and key == "chin"):
            d.line([(margin_l, y), (W - margin_r, y)], fill=col, width=width)
        else:
            dashed_hline(d, margin_l, W - margin_r, y, col, 2, 28, 10)
        mm = g.heights_mm[key]
        text = f"{label}  {mm:.0f} mm  y={y:.0f}"
        d.text((margin_l + 6, y - 24), text, fill=C_TEXT, font=fnt)


def draw_centerline(d, g: S.SetGeometry, fnt_small):
    _, Hc = g.canvas
    x = g.centerline_x
    dashed_vline(d, x, 0, Hc, C_STRUCT, 2, 40, 12)
    d.text((x + 8, 8), "CENTERLINE", fill=C_TEXT, font=fnt_small)


def vmark(d, g: S.SetGeometry, x_mm: float, y_from_mm: float, y_to_mm: float, col, label=None, fnt=None, dashed=True):
    """Verticale breedtemarker aan beide kanten van de middellijn (symmetrisch)."""
    for sgn in (-1, 1):
        x = g.x(sgn * x_mm)
        y0, y1 = sorted((g.y(y_from_mm), g.y(y_to_mm)))
        if dashed:
            dashed_vline(d, x, y0, y1, col, 2, 14, 8)
        else:
            d.line([(x, y0), (x, y1)], fill=col, width=2)
    if label and fnt:
        x = g.x(x_mm)
        d.text((x + 6, g.y(y_from_mm) - 2), label, fill=C_TEXT, font=fnt)


def draw_body_view(d, g: S.SetGeometry, view: str, fnt_small):
    lat_scale = {"front": 1.0, "back": 1.0, "three_quarter": math.cos(math.radians(45))}.get(view)
    h = g.heights_mm
    if lat_scale is not None:
        ls = lat_scale
        # hoofd, haar, schouders, heupen
        vmark(d, g, g.lateral_mm["head_half"] * ls, h["chin"], h["skull_top"], C_HEAD)
        vmark(d, g, g.lateral_mm["hair_half"] * ls, h["eye_line"], h["hair_top"], C_HAIR)
        vmark(d, g, g.lateral_mm["shoulder_half"] * ls, h["shoulder_line"] - 40, h["shoulder_line"] + 25, C_BODY)
        vmark(d, g, g.lateral_mm["hips_half"] * ls, h["crotch"] - 20, h["crotch"] + 90, C_WIDTH)
        # A-pose armconstructie (gestrekt, 45°) vanaf het schoudergewricht (spec v1.3.0, optie A);
        # het acromion is apart gemarkeerd (vierkantje) met de bovencontour van de bovenarm (stippel)
        pts = g.arm_points_mm
        order = ["shoulder_joint", "elbow", "wrist", "fingertip"]
        for sgn in (-1, 1):
            poly = [(g.x(sgn * pts[k][0] * ls), g.y(pts[k][1])) for k in order]
            for a, b in zip(poly, poly[1:]):
                d.line([a, b], fill=C_JOINT, width=2)
            for (x, y), k in zip(poly, order):
                r = 11 if k != "fingertip" else 7
                d.ellipse([x - r, y - r, x + r, y + r], outline=C_JOINT, width=3)
            ax, ay = g.x(sgn * pts["acromion"][0] * ls), g.y(pts["acromion"][1])
            d.rectangle([ax - 7, ay - 7, ax + 7, ay + 7], outline=C_BODY, width=2)
            ex, ey = poly[1]
            jx, jy = poly[0]
            # bovencontour: evenwijdig aan de armas, door het acromion, tot boven de elleboog
            steps = 24
            for i in range(0, steps, 2):
                p0 = (ax + (ex - jx) * i / steps, ay + (ey - jy) * i / steps)
                p1 = (ax + (ex - jx) * (i + 1) / steps, ay + (ey - jy) * (i + 1) / steps)
                d.line([p0, p1], fill=C_BODY, width=2)
        # label rechts bij het eerste gewricht
        x, y = g.x(pts["elbow"][0] * ls), g.y(pts["elbow"][1])
        d.text((x + 16, y - 10), "A-pose 45°", fill=C_TEXT, font=fnt_small)
    else:
        # zijaanzicht: middellijn = loodlijn door oor/schouder/enkel (plumb line)
        d.text((g.centerline_x + 8, g.y(h["shoulder_line"]) + 6), "plumb line", fill=C_TEXT, font=fnt_small)
    if view == "three_quarter":
        d.text((g.centerline_x + 8, 36), "3/4: breedtes x cos45 (indicatief)", fill=C_INDIC, font=fnt_small)


def draw_head_view(d, g: S.SetGeometry, view: str, fnt_small):
    h, L = g.heights_mm, g.lateral_mm
    lat_scale = {"front": 1.0, "back": 1.0, "three_quarter": math.cos(math.radians(45))}.get(view)
    if lat_scale is not None:
        ls = lat_scale
        vmark(d, g, L["head_half"] * ls, h["chin"], h["skull_top"], C_HEAD)
        vmark(d, g, L["hair_half"] * ls, h["eye_line"], h["hair_top"], C_HAIR)
        vmark(d, g, L["chin_half"] * ls, h["chin"] - 6, h["mouth_line"], C_WIDTH)
        if h["shoulder_line"] > (g.anchor_y - g.canvas[1]) / g.px_per_mm:
            vmark(d, g, L["neck_half"] * ls, h["shoulder_line"], h["chin"], C_WIDTH)
        # oren (spec v1.2.0, definitief): hoogte en plaatsing uit ears.placement_above_chin_m
        for sgn in (-1, 1):
            x = g.x(sgn * L["head_ears_half"] * ls)
            y0, y1 = g.y(h["ear_top"]), g.y(h["ear_bottom"])
            d.line([(x, y0), (x, y1)], fill=C_HEAD, width=2)
            d.line([(x - 12, y0), (x + 12, y0)], fill=C_HEAD, width=2)
            d.line([(x - 12, y1), (x + 12, y1)], fill=C_HEAD, width=2)
        ear_mm = h["ear_top"] - h["ear_bottom"]
        d.text((g.x(L["head_ears_half"] * ls) + 14, g.y(h["ear_top"]) - 4),
               f"EAR {ear_mm:.0f} mm" + (" (positie voorlopig)" if "placement_provisional_range_m" in g.meta_ears else ""),
               fill=C_TEXT, font=fnt_small)
    if view in ("front", "three_quarter"):
        ls = lat_scale
        # oogkaders, iris, neus- en mondbreedte
        for sgn in (-1, 1):
            xi, xo = g.x(sgn * L["eye_inner"] * ls), g.x(sgn * L["eye_outer"] * ls)
            x0, x1 = sorted((xi, xo))
            d.rectangle([x0, g.y(h["eye_top"]), x1, g.y(h["eye_bottom"])], outline=C_HEAD, width=2)
            cx, cy = g.x(sgn * L["eye_center"] * ls), g.y(h["eye_line"])
            rx, ry = L["iris_radius"] * g.px_per_mm * ls, L["iris_radius"] * g.px_per_mm
            d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=C_INDIC, width=2)
        ny = g.y(h["nose_tip"])
        for sgn in (-1, 1):
            x = g.x(sgn * L["nose_half"] * ls)
            d.line([(x, ny - 30), (x, ny + 30)], fill=C_HEAD, width=2)
            x = g.x(sgn * L["mouth_half"] * ls)
            my = g.y(h["mouth_line"])
            d.line([(x, my - 30), (x, my + 30)], fill=C_HEAD, width=2)
        if view == "three_quarter":
            d.text((g.centerline_x + 8, 36), "3/4: breedtes x cos45 (indicatief)", fill=C_INDIC, font=fnt_small)
    if view in ("left", "right"):
        # oorhoogte (definitief) als korte markering bij de middellijn
        y0, y1 = g.y(h["ear_top"]), g.y(h["ear_bottom"])
        x = g.centerline_x
        d.line([(x - 40, y0), (x + 40, y0)], fill=C_HEAD, width=2)
        d.line([(x - 40, y1), (x + 40, y1)], fill=C_HEAD, width=2)
        d.text((x + 46, y0 - 12), f"EAR {h['ear_top'] - h['ear_bottom']:.0f} mm", fill=C_TEXT, font=fnt_small)
        # hoofddiepte: maat exact, positie indicatief (gecentreerd op de middellijn)
        depth = L["head_depth"]
        for sgn in (-1, 1):
            x = g.x(sgn * depth / 2)
            dashed_vline(d, x, g.y(h["skull_top"]), g.y(h["chin"]), C_INDIC, 2, 14, 8)
        nose_side = -1 if view == "left" else 1
        xn = g.x(nose_side * depth / 2)
        label = "NOSE" if nose_side < 0 else "NOSE"
        d.text((xn + (8 if nose_side > 0 else -70), g.y(h["nose_tip"]) - 10), label, fill=C_INDIC, font=fnt_small)
        d.text((g.centerline_x + 8, 36), f"head depth {depth:.0f} mm (positie indicatief)", fill=C_INDIC,
               font=fnt_small)


def render_guides(name: str, spec: dict, set_name: str, view: str) -> Image.Image:
    g = S.geometry(spec, set_name)
    W, Hc = g.canvas
    img = Image.new("RGBA", (W, Hc), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fnt = font(20 if set_name == "body" else 24)
    fnt_small = font(18 if set_name == "body" else 20)
    fnt_title = font(30)

    H_mm = spec["units"]["H_m"] * 1000.0
    lines = BODY_LINES if set_name == "body" else HEAD_LINES
    draw_rulers(d, g, H_mm, g.heights_mm["skull_top"], fnt_small)
    draw_centerline(d, g, fnt_small)
    draw_hlines(d, g, lines, fnt, fnt_small, margin_l=110, margin_r=70)
    if set_name == "body":
        draw_body_view(d, g, view, fnt_small)
    else:
        draw_head_view(d, g, view, fnt_small)

    # titelblok onderaan
    title = (f"{name.upper()}  |  {set_name.upper()}  |  {view.upper()}  |  "
             f"{g.px_per_mm:g} px/mm  |  spec v{spec['spec_version']}  |  template v{GENERATOR_VERSION}")
    d.text((110, Hc - 44), title, fill=C_TEXT, font=fnt_title if set_name == "body" else fnt)
    return img


def compose_template(guides: Image.Image, bg_hex: str) -> Image.Image:
    bg = Image.new("RGBA", guides.size, S.hex_to_rgb(bg_hex) + (255,))
    return Image.alpha_composite(bg, guides).convert("RGB")


def pixel_sha256(img: Image.Image) -> str:
    h = hashlib.sha256()
    h.update(f"{img.mode}:{img.size[0]}x{img.size[1]}:".encode())
    h.update(img.tobytes())
    return h.hexdigest()


def overview(images: list[Image.Image], labels: list[str]) -> Image.Image:
    thumbs = [im.convert("RGB").resize((im.width // 4, im.height // 4), Image.LANCZOS) for im in images]
    W = sum(t.width for t in thumbs) + 20 * (len(thumbs) + 1)
    Hh = max(t.height for t in thumbs) + 80
    out = Image.new("RGB", (W, Hh), (236, 236, 236))
    d = ImageDraw.Draw(out)
    x = 20
    f = font(22)
    for t, lab in zip(thumbs, labels):
        out.paste(t, (x, 20))
        d.text((x, 30 + t.height), lab, fill=(40, 40, 40), font=f)
        x += t.width + 20
    return out


def build(name: str) -> dict[str, Image.Image]:
    """Bouwt alle afbeeldingen voor één character (in geheugen)."""
    spec = S.load_spec(name)
    bg = spec["turnaround"]["background_hex"]
    files: dict[str, Image.Image] = {}
    for set_name in S.SETS:
        tmpl = []
        for view in S.VIEWS:
            guides = render_guides(name, spec, set_name, view)
            template = compose_template(guides, bg)
            files[f"{name}_{set_name}_{view}_template.png"] = template
            files[f"{name}_{set_name}_{view}_guides.png"] = guides
            tmpl.append(template)
        files[f"{name}_{set_name}_overview.png"] = overview(tmpl, list(S.VIEWS))
    return files


def metadata(name: str) -> tuple[dict, dict]:
    spec = S.load_spec(name)
    meta = {
        "character": name,
        "spec_version": spec["spec_version"],
        "spec_sha256": S.spec_sha256(name),
        "generator_version": GENERATOR_VERSION,
        "background_hex": spec["turnaround"]["background_hex"],
        "views": list(S.VIEWS),
        "sets": {},
    }
    expected = {"character": name, "spec_version": spec["spec_version"],
                "note": "Verwachte landmark-y (px) per view. Kopieer naar final/<naam>_landmarks.json "
                        "en vul de GEMETEN y-waarden van de definitieve render in.",
                "sets": {}}
    for set_name in S.SETS:
        g = S.geometry(spec, set_name)
        W, Hc = g.canvas
        img_w_m, img_h_m = W / g.px_per_mm / 1000.0, Hc / g.px_per_mm / 1000.0
        anchor_world_z = 0.0 if set_name == "body" else spec["body"]["landmarks_from_floor_m"]["chin"]
        # Blender: image plane (origin in het midden) zodat anker_y op anchor_world_z valt
        center_z = anchor_world_z + (g.anchor_y - Hc / 2) / g.px_per_mm / 1000.0
        meta["sets"][set_name] = {
            "canvas_px": [W, Hc],
            "px_per_mm": g.px_per_mm,
            "anchor": "floor" if set_name == "body" else "chin",
            "anchor_y_px": g.anchor_y,
            "centerline_x_px": g.centerline_x,
            "landmarks_mm_above_anchor": {k: round(v, 2) for k, v in g.heights_mm.items()},
            "landmarks_y_px": g.landmarks_px(),
            "lateral_mm": {k: round(v, 2) for k, v in g.lateral_mm.items()},
            "arm_points_mm": {k: [round(v[0], 2), round(v[1], 2)] for k, v in g.arm_points_mm.items()},
            "blender_image_plane": {
                "size_m": [round(img_w_m, 6), round(img_h_m, 6)],
                "center_world_z_m": round(center_z, 6),
                "center_world_lateral_m": 0.0,
                "note": "front/back: plane in XZ-vlak op Y achter het model; left/right: YZ-vlak. "
                        "Orthografische camera; 1 BU = 1 m.",
            },
        }
        expected["sets"][set_name] = {}
        lm = g.landmarks_px()
        for view in S.VIEWS:
            req = S.REQUIRED_LANDMARKS[set_name][view] + S.OPTIONAL_LANDMARKS[set_name][view]
            expected["sets"][set_name][view] = {
                "file": S.image_name(name, set_name, view),
                "landmarks_y_px": {k: lm[k] for k in req},
            }
    return meta, expected


def png_bytes(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="niets schrijven; vergelijk met MANIFEST.json")
    ap.add_argument("--characters", nargs="+", default=list(S.CHARACTERS))
    args = ap.parse_args()

    ok = True
    for name in args.characters:
        out_dir = S.turnaround_dir(name) / "template"
        files = build(name)
        meta, expected = metadata(name)
        manifest = {
            "generator": "scripts/turnaround/generate_templates.py",
            "generator_version": GENERATOR_VERSION,
            "spec_version": meta["spec_version"],
            "spec_sha256": meta["spec_sha256"],
            "hash_type": "sha256 over mode + afmetingen + ruwe pixeldata (onafhankelijk van PNG-compressie)",
            "files": {fn: {"size_px": list(img.size), "mode": img.mode, "pixel_sha256": pixel_sha256(img)}
                      for fn, img in sorted(files.items())},
        }
        if args.check:
            mf = out_dir / "MANIFEST.json"
            if not mf.exists():
                print(f"[FAIL] {name}: {mf} ontbreekt")
                ok = False
                continue
            old = json.loads(mf.read_text(encoding="utf-8"))
            for fn, info in manifest["files"].items():
                disk = out_dir / fn
                disk_hash = pixel_sha256(Image.open(disk)) if disk.exists() else None
                same = old["files"].get(fn) == info and disk_hash == info["pixel_sha256"]
                print(f"[{'OK' if same else 'FAIL'}] {name}/{fn}")
                ok &= same
            if old.get("spec_sha256") != manifest["spec_sha256"]:
                print(f"[FAIL] {name}: modeling_spec.yaml gewijzigd sinds generatie")
                ok = False
            continue

        out_dir.mkdir(parents=True, exist_ok=True)
        for fn, img in files.items():
            (out_dir / fn).write_bytes(png_bytes(img))
        (out_dir / f"{name}_turnaround_template.json").write_text(
            json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        (out_dir / f"{name}_landmarks_expected.json").write_text(
            json.dumps(expected, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        (out_dir / "MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print(f"{name}: {len(files)} PNG's -> {out_dir.relative_to(S.REPO_ROOT)}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
