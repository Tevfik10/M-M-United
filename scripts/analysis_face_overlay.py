#!/usr/bin/env python3
"""Face-spec recalibratie Mahir (fase 2B.0): analyse-overlay hero / expressie / v003.

Groen = gemeten op de reference; magenta (gestippeld) = waar modeling_spec.yaml (v1.4.0) het legt,
geschaald op dezelfde gemeten gezichtsbreedte (fw) en dezelfde kin. Meetwaarden zijn met de hand
afgelezen op pixelrasters (zie docs/MAHIR_FACE_SPEC_RECALIBRATION.md) en hier vastgelegd.

Gebruik: python3 scripts/analysis_face_overlay.py [--blockout PNG] [--label TEKST] [--out PNG]
Standaard: v003-blockout, uitvoer characters/mahir/analysis/mahir_face_recalibration_overlay.png
"""
from pathlib import Path

import sys

import yaml
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "turnaround"))
import mm_spec as MS  # noqa: E402
FONT = ROOT / "scripts" / "turnaround" / "fonts" / "DejaVuSans.ttf"
SHEET = ROOT / "characters" / "_reference" / "mm_character_sheet_v001.png"
V003 = ROOT / "characters" / "mahir" / "model" / "blockout" / "iterations" / "v003" / "renders" / "head" / "mahir_blockout_head_front.png"
OUT = ROOT / "characters" / "mahir" / "analysis" / "mahir_face_recalibration_overlay.png"
G, M, T = (40, 200, 60), (225, 40, 200), (30, 30, 30)
PANEL = 520            # weergavebreedte per paneel; fw wordt op 300 px geschaald
FW_DISP = 300

spec = yaml.safe_load((ROOT / "characters" / "mahir" / "modeling_spec.yaml").read_text())
H = spec["units"]["H_m"]
E = spec["units"]["E_m"]
lm = spec["body"]["landmarks_from_floor_m"]
FW = spec["head"]["width_without_ears"]["m"]
chin = lm["chin"]
brow_c = (lm["eye_line"] + spec["eyes"]["opening_height"]["E"] * E / 2
          + spec["eyes"]["brows"]["gap_above_eye"]["E"] * E + spec["eyes"]["brows"]["thickness"]["E"] * E / 2)
SPEC_UP = {  # hoogte boven de kin in m
    "ooglijn": lm["eye_line"] - chin, "neus": lm["nose_tip"] - chin, "mond": lm["mouth_line"] - chin,
    "wenkbrauw": brow_c - chin, "schedeltop": lm["skull_top"] - chin, "haartop": lm["hair_top"] - chin,
    "oor boven": spec["ears"]["placement_above_chin_m"]["top"], "oor onder": spec["ears"]["placement_above_chin_m"]["bottom"],
}
SPEC_HALF = {"haar": MS.hair_width_m(spec)[0] / 2, "gezicht": FW / 2}

# --- gemeten punten (pixels in de bronuitsnede) --------------------------------------------
SOURCES = [
    {"title": "HERO (waterpas, -18,4°)", "kind": "hero",
     "fw": (55, 187), "row_fw": 123.5, "chin": 198, "eye": 123.5,
     "eyes": [(66, 101, 110, 135), (137, 172, 110, 137)], "iris": [(89.5, 124.5, 11.5), (150, 125, 11)],
     "nose": 149, "mouth": 163, "brow": 96, "hair_top": 1.5, "hair_x": (17.5, 222.5), "ear": (137, 182)},
    {"title": "EXPRESSIE 'ZELFVERTROUWEN' (frontaal)", "kind": "zelf",
     "fw": (1025, 1081.7), "row_fw": 606.8, "chin": 637.8, "eye": 606.8,
     "eyes": [(1027.8, 1042.8, 601.7, 612.2), (1058.3, 1073.9, 600, 610)], "iris": [],
     "nose": 616.7, "mouth": 621.7, "brow": 594.7, "hair_top": 561.7, "hair_x": (1008.3, 1097.8), "ear": (610.6, 629.4)},
]


def hero_img():
    im = Image.open(SHEET).convert("RGB")
    crop = im.crop((531, 0, 771, 250))
    return crop.rotate(-18.4, resample=Image.BICUBIC, center=(120, 125), fillcolor=(236, 236, 236)), (0, 0)


def zelf_img():
    im = Image.open(SHEET).convert("RGB")
    return im.crop((990, 550, 1115, 650)), (990, 550)


def dashed(d, p0, p1, col, w=2, dash=8):
    import math
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int(L // dash))
    for i in range(0, n, 2):
        a, b = i / n, min(1, (i + 1) / n)
        d.line([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)], fill=col, width=w)


def panel(src, off, m, font, small):
    fw_px = m["fw"][1] - m["fw"][0]
    k = FW_DISP / fw_px
    cx = (m["fw"][0] + m["fw"][1]) / 2
    img = src.resize((int(src.width * k), int(src.height * k)), Image.LANCZOS)
    P = Image.new("RGB", (PANEL, 640), (236, 236, 236))
    ox = PANEL / 2 - (cx - off[0]) * k
    oy = 470 - (m["chin"] - off[1]) * k
    P.paste(img, (int(ox), int(oy)))
    d = ImageDraw.Draw(P)
    X = lambda x: ox + (x - off[0]) * k
    Y = lambda y: oy + (y - off[1]) * k
    s = fw_px / FW                                         # px per m in de bron
    # gemeten (groen)
    d.line([(X(m["fw"][0]), Y(m["row_fw"])), (X(m["fw"][1]), Y(m["row_fw"]))], fill=G, width=3)
    for key, lab in (("eye", "oog"), ("nose", "neus"), ("mouth", "mond"), ("brow", "wenkbr."), ("chin", "kin")):
        y = Y(m[key])
        d.line([(PANEL / 2 - 175, y), (PANEL / 2 + 175, y)], fill=G, width=2)
        d.text((PANEL / 2 + 180, y - 8), lab, fill=G, font=small)
    for (x0, x1, y0, y1) in m["eyes"]:
        d.rectangle([X(x0), Y(y0), X(x1), Y(y1)], outline=G, width=2)
    for (ix, iy, r) in m["iris"]:
        d.ellipse([X(ix - r), Y(iy - r), X(ix + r), Y(iy + r)], outline=G, width=2)
    d.line([(X(m["hair_x"][0]), Y(m["hair_top"]) + 6), (X(m["hair_x"][1]), Y(m["hair_top"]) + 6)], fill=G, width=2)
    # spec (magenta, gestippeld), geschaald op fw en kin
    for lab, up in SPEC_UP.items():
        y = Y(m["chin"] - up * s)
        dashed(d, (PANEL / 2 - 175, y), (PANEL / 2 + 175, y), M, 2)
        d.text((8, y - 8), lab, fill=M, font=small)
    for lab, half in SPEC_HALF.items():
        for sg in (-1, 1):
            x = X(cx + sg * half * s)
            dashed(d, (x, Y(m["chin"] - SPEC_UP["ooglijn"] * s) - 40), (x, Y(m["chin"] - SPEC_UP["ooglijn"] * s) + 40), M, 2, 6)
    d.text((10, 8), m["title"], fill=T, font=font)
    eye_fw = (m["chin"] - m["eye"]) / fw_px
    d.text((10, 590), f"kin->oog: {eye_fw:.2f} fw gemeten | spec {SPEC_UP['ooglijn'] / FW:.2f} fw", fill=T, font=small)
    d.text((10, 612), f"kin->mond: {(m['chin'] - m['mouth']) / fw_px:.2f} fw | spec {SPEC_UP['mond'] / FW:.2f} fw", fill=T, font=small)
    return P


def v003_panel(font, small):
    im = Image.open(BLOCKOUT).convert("RGB")
    ppm = 6000.0                                        # 6 px/mm
    fw_px = FW * ppm
    k = FW_DISP / fw_px
    img = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    P = Image.new("RGB", (PANEL, 640), (236, 236, 236))
    ox = PANEL / 2 - 1200 * k
    oy = 470 - 2150 * k
    P.paste(img, (int(ox), int(oy)))
    d = ImageDraw.Draw(P)
    for lab, up in SPEC_UP.items():
        y = oy + (2150 - up * ppm) * k
        dashed(d, (PANEL / 2 - 175, y), (PANEL / 2 + 175, y), M, 2)
        d.text((8, y - 8), lab, fill=M, font=small)
    d.text((10, 8), LABEL, fill=T, font=font)
    return P


def main():
    global BLOCKOUT, LABEL, OUT
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--blockout", type=Path, default=V003)
    ap.add_argument("--label", default=f"BLOCKOUT v003 (spec v1.4.0)")
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args()
    BLOCKOUT, LABEL, OUT = a.blockout, a.label, a.out
    font = ImageFont.truetype(str(FONT), 18)
    small = ImageFont.truetype(str(FONT), 14)
    h, ho = hero_img()
    z, zo = zelf_img()
    panels = [panel(h, ho, SOURCES[0], font, small), panel(z, zo, SOURCES[1], font, small), v003_panel(font, small)]
    out = Image.new("RGB", (PANEL * 3 + 40, 720), (250, 250, 250))
    for i, p in enumerate(panels):
        out.paste(p, (10 + i * (PANEL + 10), 60))
    d = ImageDraw.Draw(out)
    d.text((10, 10), f"MAHIR · FACE SPEC RECALIBRATION · groen = gemeten · magenta = spec v{spec['spec_version']}, "
                     "geschaald op dezelfde gezichtsbreedte (fw) en kin", fill=T, font=font)
    out.save(OUT)
    print(f"OVERLAY {OUT} {out.size}")


if __name__ == "__main__":
    main()
