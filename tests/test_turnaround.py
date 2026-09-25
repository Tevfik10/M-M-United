"""Tests voor de turnaround-templates en -validator.

Draait met de standaardbibliotheek:  python3 -m unittest tests.test_turnaround -v

De validator wordt getest met een SYNTHETISCHE testpop: grijze geometrische vormen,
exact op de spec-maten, alleen in een tijdelijke map. Dit is geen tekening van Mahir of
Malik en wordt nooit in de repo opgeslagen.
"""

from __future__ import annotations

import json
import math
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "turnaround"))
import generate_templates as G  # noqa: E402
import mm_spec as S  # noqa: E402
import validate_turnaround as V  # noqa: E402

FG = (90, 90, 90)


def mannequin(spec: dict, set_name: str, view: str) -> Image.Image:
    g = S.geometry(spec, set_name)
    bg = S.hex_to_rgb(spec["turnaround"]["background_hex"])
    im = Image.new("RGB", g.canvas, bg)
    d = ImageDraw.Draw(im)
    h, L = g.heights_mm, g.lateral_mm
    ls = {"front": 1.0, "back": 1.0, "three_quarter": math.cos(math.radians(45))}.get(view, 0.8)
    cx = g.centerline_x

    def ell(half_w_mm, top_mm, bot_mm):
        d.ellipse([cx - half_w_mm * ls * g.px_per_mm, g.y(top_mm), cx + half_w_mm * ls * g.px_per_mm, g.y(bot_mm)],
                  fill=FG)

    # haar + hoofd; bovenkant exact op hair_top
    ell(L["hair_half"], h["hair_top"], h["eye_line"])
    ell(L["head_half"], h["skull_top"], h["chin"])
    if set_name == "head":
        nh = L["neck_half"] * ls * g.px_per_mm
        d.rectangle([cx - nh, g.y(h["chin"] + 20), cx + nh, g.canvas[1] - 60], fill=FG)
        return im
    sh, hp = L["shoulder_half"] * ls * g.px_per_mm, L["hips_half"] * ls * g.px_per_mm
    d.rectangle([cx - 0.3 * sh, g.y(h["chin"] + 10), cx + 0.3 * sh, g.y(h["shoulder_line"])], fill=FG)
    d.polygon([(cx - sh, g.y(h["shoulder_line"])), (cx + sh, g.y(h["shoulder_line"])),
               (cx + hp, g.y(h["crotch"])), (cx - hp, g.y(h["crotch"]))], fill=FG)
    gap = 0.12 * hp
    d.rectangle([cx - hp, g.y(h["crotch"]), cx - gap, g.anchor_y], fill=FG)
    d.rectangle([cx + gap, g.y(h["crotch"]), cx + hp, g.anchor_y], fill=FG)
    if view in ("front", "back", "three_quarter"):
        p = g.arm_points_mm
        for sgn in (-1, 1):
            pts = [(cx + sgn * p[k][0] * ls * g.px_per_mm, g.y(p[k][1])) for k in ("acromion", "elbow", "wrist", "fingertip")]
            d.line(pts, fill=FG, width=40)
    return im


def write_fixture(root: Path, names=S.CHARACTERS) -> None:
    for name in names:
        spec = S.load_spec(name)
        out = root / name
        out.mkdir(parents=True, exist_ok=True)
        for set_name in S.SETS:
            for view in S.VIEWS:
                mannequin(spec, set_name, view).save(out / S.image_name(name, set_name, view))
        _, expected = G.metadata(name)
        (out / f"{name}_landmarks.json").write_text(json.dumps(expected), encoding="utf-8")


def run(root: Path, reports: Path, *names):
    args = ["--final-root", str(root), "--report-root", str(reports)]
    if names:
        args += ["--characters", *names]
    code = V.main(args)
    return code


def load_report(reports: Path, subject: str) -> dict:
    p = reports / subject / f"{subject}_validation_report.json" if subject in S.CHARACTERS \
        else reports / f"{subject}_validation_report.json"
    return json.loads(p.read_text(encoding="utf-8"))


def failed_ids(report: dict) -> set[str]:
    return {c["id"] for c in report["checks"] if c["status"] == "FAIL"}


class SpecTests(unittest.TestCase):
    def test_height_ratio_is_087(self):
        m, k = S.load_spec("mahir"), S.load_spec("malik")
        r = k["body"]["height_to_skull_top"]["m"] / m["body"]["height_to_skull_top"]["m"]
        self.assertAlmostEqual(r, 0.87, delta=0.01)

    def test_segments_sum(self):
        for n in S.CHARACTERS:
            s = S.load_spec(n)
            self.assertAlmostEqual(sum(s["body"]["segments_top_down_H"].values()),
                                   s["body"]["height_to_skull_top"]["H"], places=6)

    def test_same_canvas_both_characters(self):
        a, b = S.load_spec("mahir")["turnaround"], S.load_spec("malik")["turnaround"]
        self.assertEqual(a["body"], b["body"])
        self.assertEqual(a["head"], b["head"])

    def test_min_2048px_and_inside_canvas(self):
        for n in S.CHARACTERS:
            g = S.body_geometry(S.load_spec(n))
            lm = g.landmarks_px()
            self.assertGreaterEqual(g.anchor_y - lm["hair_top"], 2048)
            self.assertGreater(lm["hair_top"], 0)
            fx = g.x(g.arm_points_mm["fingertip"][0])
            self.assertLess(fx, g.canvas[0])


class TemplateTests(unittest.TestCase):
    def test_templates_match_manifest(self):
        """De gecommitte templates zijn exact reproduceerbaar uit script + spec."""
        r = subprocess.run([sys.executable, str(ROOT / "scripts/turnaround/generate_templates.py"), "--check"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_committed_template_dimensions(self):
        for n in S.CHARACTERS:
            spec = S.load_spec(n)
            d = S.turnaround_dir(n) / "template"
            for set_name in S.SETS:
                size = tuple(spec["turnaround"][set_name]["canvas_px"])
                for view in S.VIEWS:
                    for kind, mode in (("template", "RGB"), ("guides", "RGBA")):
                        im = Image.open(d / f"{n}_{set_name}_{view}_{kind}.png")
                        self.assertEqual((im.size, im.mode), (size, mode), im.filename)


class ValidatorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.final = self.tmp / "final"
        self.reports = self.tmp / "reports"
        write_fixture(self.final)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_correct_turnaround_passes(self):
        self.assertEqual(run(self.final, self.reports), 0)
        for n in S.CHARACTERS:
            self.assertEqual(load_report(self.reports, n)["result"], "PASS")
        self.assertEqual(load_report(self.reports, "mahir_malik")["result"], "PASS")

    def test_missing_file_fails(self):
        (self.final / "mahir" / "mahir_body_back.png").unlink()
        self.assertEqual(run(self.final, self.reports, "mahir"), 1)
        self.assertIn("body.back.file", failed_ids(load_report(self.reports, "mahir")))

    def test_wrong_canvas_fails(self):
        p = self.final / "mahir" / "mahir_head_front.png"
        Image.open(p).resize((2048, 2048)).save(p)
        run(self.final, self.reports, "mahir")
        self.assertIn("head.front.canvas", failed_ids(load_report(self.reports, "mahir")))

    def test_character_not_on_floor_fails(self):
        p = self.final / "malik" / "malik_body_left.png"
        im = Image.open(p)
        bg = S.hex_to_rgb(S.load_spec("malik")["turnaround"]["background_hex"])
        shifted = Image.new("RGB", im.size, bg)
        shifted.paste(im.crop((0, 60, im.width, im.height)), (0, 0))   # 60 px omhoog = zwevend
        shifted.save(p)
        run(self.final, self.reports, "malik")
        ids = failed_ids(load_report(self.reports, "malik"))
        self.assertIn("body.left.floor", ids)
        self.assertIn("body.left.hair_top", ids)

    def test_off_center_front_fails(self):
        p = self.final / "mahir" / "mahir_body_front.png"
        im = Image.open(p)
        ImageChops.offset(im, 40, 0).save(p)   # 40 px = 16 mm > 6 mm tolerantie
        run(self.final, self.reports, "mahir")
        self.assertIn("body.front.centerline", failed_ids(load_report(self.reports, "mahir")))

    def test_left_right_misaligned_fails(self):
        p = self.final / "mahir" / "mahir_body_right.png"
        ImageChops.offset(Image.open(p), 0, -40).save(p)
        run(self.final, self.reports, "mahir")
        ids = failed_ids(load_report(self.reports, "mahir"))
        self.assertIn("body.left_right.top", ids)

    def test_wrong_height_ratio_fails(self):
        # Malik even groot geannoteerd als Mahir -> landmarks én verhouding falen
        lm_p = self.final / "malik" / "malik_landmarks.json"
        lm = json.loads(lm_p.read_text())
        mahir_front = json.loads((self.final / "mahir" / "mahir_landmarks.json").read_text())
        lm["sets"]["body"]["front"]["landmarks_y_px"]["skull_top"] = \
            mahir_front["sets"]["body"]["front"]["landmarks_y_px"]["skull_top"]
        lm_p.write_text(json.dumps(lm))
        self.assertEqual(run(self.final, self.reports), 1)
        self.assertIn("ratio.skull_top", failed_ids(load_report(self.reports, "mahir_malik")))
        self.assertIn("body.front.lm.skull_top", failed_ids(load_report(self.reports, "malik")))

    def test_head_height_checked(self):
        lm_p = self.final / "mahir" / "mahir_landmarks.json"
        lm = json.loads(lm_p.read_text())
        lm["sets"]["head"]["front"]["landmarks_y_px"]["chin"] += 60   # hoofd 10 mm te lang
        lm_p.write_text(json.dumps(lm))
        run(self.final, self.reports, "mahir")
        ids = failed_ids(load_report(self.reports, "mahir"))
        self.assertIn("head.front.head_height", ids)
        self.assertIn("head.front.lm.chin", ids)

    def test_ear_height_checked(self):
        lm_p = self.final / "mahir" / "mahir_landmarks.json"
        lm = json.loads(lm_p.read_text())
        lm["sets"]["head"]["front"]["landmarks_y_px"]["ear_top"] += 60   # oor 10 mm te kort
        lm_p.write_text(json.dumps(lm))
        run(self.final, self.reports, "mahir")
        self.assertIn("head.front.lm.ear_top", failed_ids(load_report(self.reports, "mahir")))

    def test_ear_optional_when_hidden(self):
        lm_p = self.final / "malik" / "malik_landmarks.json"
        lm = json.loads(lm_p.read_text())
        del lm["sets"]["head"]["front"]["landmarks_y_px"]["ear_top"]   # onder de krullen
        lm_p.write_text(json.dumps(lm))
        self.assertEqual(run(self.final, self.reports, "malik"), 0)

    def test_ear_spec_values(self):
        for n, mm in (("mahir", 78), ("malik", 61)):
            g = S.head_geometry(S.load_spec(n))
            self.assertAlmostEqual(g.heights_mm["ear_top"] - g.heights_mm["ear_bottom"], mm, places=6)

    def test_guides_left_in_render_fail_background(self):
        """Een template (met lijnen/tekst) mag niet als final worden ingeleverd."""
        spec = S.load_spec("mahir")
        tmpl = G.compose_template(G.render_guides("mahir", spec, "body", "front"),
                                  spec["turnaround"]["background_hex"])
        tmpl.save(self.final / "mahir" / "mahir_body_front.png")
        run(self.final, self.reports, "mahir")
        self.assertTrue(any(i.startswith("body.front.") for i in failed_ids(load_report(self.reports, "mahir"))))


if __name__ == "__main__":
    unittest.main()
