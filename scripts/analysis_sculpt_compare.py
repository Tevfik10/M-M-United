"""Vergelijkingsblad: hero-Mahir (character sheet, rechtgezet) naast sculpt-hoofdrenders.

Gebruik:
  python3 scripts/analysis_sculpt_compare.py --out X.png --title "PASS 1" RENDER1.png [RENDER2.png ...]

De hero-uitsnede is dezelfde als in de face-recalibratie (crop 531,0,771,250; -18.4 graden rechtgezet).
Renders worden op de head-canvas uitgesneden (hoofd + haar), ongeacht de renderresolutie.
"""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SHEET = ROOT / "characters" / "_reference" / "mm_character_sheet_v001.png"
TILE = 520


def hero_tile():
    im = Image.open(SHEET).convert("RGB").crop((531, 0, 771, 250))
    im = im.rotate(-18.4, resample=Image.BICUBIC, center=(120, 125), fillcolor=(200, 200, 200))
    im = im.crop((12, 0, 228, 240))
    return im.resize((int(TILE * 216 / 240), TILE), Image.LANCZOS)


def render_tile(path):
    im = Image.open(path).convert("RGB")
    s = im.width / 2400.0
    box = [int(v * s) for v in (330, 60, 2070, 2280)]
    return im.crop(box).resize((int(TILE * 1740 / 2220), TILE), Image.LANCZOS)


def font(sz):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",):
        if Path(f).exists():
            return ImageFont.truetype(f, sz)
    return ImageFont.load_default()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", default="")
    ap.add_argument("--labels", help="komma-gescheiden labels per render")
    ap.add_argument("--no-hero", action="store_true", help="alleen renders (overzichtsblad)")
    ap.add_argument("renders", nargs="+")
    a = ap.parse_args()
    tiles = ([] if a.no_hero else [hero_tile()]) + [render_tile(p) for p in a.renders]
    labels = ([] if a.no_hero else ["HERO (sheet)"]) + \
        (a.labels.split(",") if a.labels else [Path(p).stem.split("_")[-1] for p in a.renders])
    W = sum(t.width for t in tiles) + 10 * (len(tiles) + 1)
    sheet = Image.new("RGB", (W, TILE + 80), (245, 245, 245))
    d = ImageDraw.Draw(sheet)
    d.text((10, 8), a.title, fill=(20, 20, 20), font=font(22))
    x = 10
    for t, lab in zip(tiles, labels):
        sheet.paste(t, (x, 40))
        d.text((x + 4, 44 + TILE), lab, fill=(40, 40, 40), font=font(18))
        x += t.width + 10
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(a.out)
    print("WROTE", a.out)


if __name__ == "__main__":
    main()
