"""Tests voor de sculpt-configuratie van Mahir v001 (zonder Blender).

Draait met:  python3 -m unittest tests.test_sculpt -v

Bewaakt dat de sculpt-parameters binnen de GELOCKTE spec v1.5.0 blijven: de gekozen oorpositie en haarbreedte
liggen binnen de voorlopige ranges, en de sculpt-overrides raken geen spec-waarden.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "turnaround"))
import mm_spec as S  # noqa: E402

CFG = ROOT / "characters" / "mahir" / "model" / "sculpt" / "v001" / "mahir_sculpt_v001.yaml"
STYLE = ROOT / "characters" / "mahir" / "model" / "blockout" / "mahir_blockout_style.yaml"


class SculptConfigTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg = yaml.safe_load(CFG.read_text(encoding="utf-8"))
        cls.spec = S.load_spec("mahir")
        cls.style = yaml.safe_load(STYLE.read_text(encoding="utf-8"))

    def test_spec_version_locked(self):
        self.assertEqual(self.spec["spec_version"], "1.5.0")
        self.assertEqual(self.cfg["base_style_version"], self.style["style_version"])

    def test_ear_position_within_provisional_range(self):
        rng = S.ear_placement_m(self.spec)["range"]
        bottom = self.cfg["pass2"]["ears"]["bottom_above_chin_m"]
        top = bottom + self.spec["ears"]["height"]["m"]
        self.assertTrue(rng["bottom"][0] <= bottom <= rng["bottom"][1])
        self.assertTrue(rng["top"][0] <= top <= rng["top"][1] + 1e-9)

    def test_hair_width_within_range(self):
        lo, hi = S.hair_width_m(self.spec)
        k = self.cfg["pass3"]["style_override"]["hair"]["width_in_range"]
        self.assertTrue(0.0 <= k <= 1.0)
        self.assertTrue(lo <= lo + k * (hi - lo) <= hi)

    def test_overrides_only_touch_style_keys(self):
        """Overrides mogen alleen bestaande stijl-secties aanpassen (head/hair), nooit spec-secties."""
        spec_only = {"body", "eyes", "nose", "mouth", "ears", "units", "face_shape", "colors"}
        for p in (1, 2, 3):
            ov = self.cfg[f"pass{p}"].get("style_override", {})
            for top in ov:
                self.assertIn(top, self.style, f"pass{p}: onbekende stijl-sectie {top}")
                self.assertNotIn(top, spec_only)

    def test_three_forelocks(self):
        fl = self.cfg["pass3"]["style_override"]["hair"]["forelocks"]
        self.assertTrue(2 <= len(fl) <= 3, "brief: 2-3 duidelijke diagonale voorlokken")
        self.assertTrue(all(f["tip_x_H"] <= 0 for f in fl), "voorlokken naar Mahirs rechterkant (-X)")


if __name__ == "__main__":
    unittest.main()
