"""Blockout-regressietest: bouwt Mahirs blockout opnieuw en valideert de geometrie.

Draait alleen als BLENDER naar een Blender 4.2-binary wijst (met PyYAML in Blenders Python):
  BLENDER=/pad/naar/blender python3 -m unittest tests.test_blockout -v
Zonder BLENDER wordt de test overgeslagen.
"""
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BLENDER = os.environ.get("BLENDER")
# Bekend spec-conflict (docs/MAHIR_BLOCKOUT.md §9): alleen deze checks mogen falen.
KNOWN_SPEC_CONFLICT = {"elbow_L", "elbow_R", "wrist_L", "wrist_R"}


@unittest.skipUnless(BLENDER, "BLENDER niet gezet")
class BlockoutGeometryTest(unittest.TestCase):
    def test_mahir_blockout_matches_spec(self):
        with tempfile.TemporaryDirectory() as tmp:
            blend = Path(tmp) / "mahir.blend"
            r = subprocess.run([BLENDER, "-b", "--factory-startup", "-P",
                                str(ROOT / "scripts/blender/build_mahir_blockout.py"), "--", "--out", str(blend)],
                               capture_output=True, text=True)
            self.assertIn("BLOCKOUT_SAVED", r.stdout, r.stdout[-2000:] + r.stderr[-2000:])
            subprocess.run([BLENDER, "-b", str(blend), "-P", str(ROOT / "scripts/blender/validate_mahir_geometry.py"),
                            "--", "--out", tmp], capture_output=True, text=True)
            rep = json.loads((Path(tmp) / "mahir_geometry_report.json").read_text())
            failed = {c["id"] for c in rep["checks"] if c["status"] == "FAIL"}
            self.assertEqual(failed - KNOWN_SPEC_CONFLICT, set(), f"onverwachte FAILs: {failed}")
            for c in rep["checks"]:
                if c["status"] == "PASS" and c["delta_mm"] is not None:
                    self.assertLessEqual(abs(c["delta_mm"]), c["tol_mm"])


if __name__ == "__main__":
    unittest.main()
