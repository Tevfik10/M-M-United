#!/usr/bin/env python3
"""Maakt een overview-sheet van de blockout-renders (body + head) voor menselijke beoordeling.

Gebruik: python3 scripts/blender/make_blockout_overview.py [--name mahir]
Leest    characters/<naam>/model/blockout/renders/{<naam>_blockout_<view>.png, head/...}
Schrijft characters/<naam>/model/blockout/renders/<naam>_blockout_overview.png
"""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
FONT = ROOT / "scripts" / "turnaround" / "fonts" / "DejaVuSans.ttf"
VIEWS = ["front", "left", "right", "back", "three_quarter"]
LABELS = {"front": "FRONT 0°", "left": "LEFT 90°", "right": "RIGHT 270°", "back": "BACK 180°",
          "three_quarter": "3/4 45°"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="mahir")
    ap.add_argument("--dir", type=Path, default=None, help="iteratiemap met renders/ en validation/")
    a = ap.parse_args()
    d = a.dir or ROOT / "characters" / a.name / "model" / "blockout"
    r = d / "renders"
    body = [Image.open(r / f"{a.name}_blockout_{v}.png").convert("RGB") for v in VIEWS]
    head = [Image.open(r / "head" / f"{a.name}_blockout_head_{v}.png").convert("RGB") for v in VIEWS]
    bw, bh = body[0].width // 4, body[0].height // 4          # 600 x 800
    hs = bw                                                    # head 600 x 600
    pad, top = 20, 110
    W = pad + len(VIEWS) * (bw + pad)
    H = top + bh + 60 + hs + 60 + 40
    out = Image.new("RGB", (W, H), (236, 236, 236))
    dr = ImageDraw.Draw(out)
    f_big, f = ImageFont.truetype(str(FONT), 40), ImageFont.truetype(str(FONT), 24)
    rep = d / "validation" / f"{a.name}_geometry_report.json"
    status = ""
    if rep.exists():
        j = json.loads(rep.read_text())
        status = (f"geometrie: {j['result']} (PASS {j['counts']['PASS']} / WARNING {j['counts'].get('WARNING', 0)} / "
                  f"FAIL {j['counts']['FAIL']})  ·  "
                  f"spec v{j['spec_version']}  ·  style v{j['style_version']}")
    dr.text((pad, 20), f"{a.name.upper()} · PARAMETRISCH BLOCKOUT {d.name if d.name.startswith('v') else ''} (geen definitief model)",
            fill=(30, 30, 30), font=f_big)
    dr.text((pad, 72), status + "  ·  orthografisch, 2,5 px/mm (body), 6 px/mm (head), hier op 25%",
            fill=(70, 70, 70), font=f)
    for i, (b, hd, v) in enumerate(zip(body, head, VIEWS)):
        x = pad + i * (bw + pad)
        out.paste(b.resize((bw, bh), Image.LANCZOS), (x, top))
        dr.text((x, top + bh + 12), LABELS[v], fill=(40, 40, 40), font=f)
        out.paste(hd.resize((hs, hs), Image.LANCZOS), (x, top + bh + 60))
        dr.text((x, top + bh + 60 + hs + 12), "HEAD " + LABELS[v], fill=(40, 40, 40), font=f)
    p = r / f"{a.name}_blockout_overview.png"
    out.save(p, optimize=True)
    print(f"OVERVIEW {p} {out.size}")


if __name__ == "__main__":
    main()
