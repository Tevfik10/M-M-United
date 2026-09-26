"""Bouwt het parametrische blockout van Mahir en slaat het op als .blend.

Gebruik (Blender 4.2 LTS, PyYAML geïnstalleerd in Blenders Python):
  blender -b --factory-startup -P scripts/blender/build_mahir_blockout.py
  blender -b --factory-startup -P scripts/blender/build_mahir_blockout.py -- --out /pad/x.blend

Bronnen: characters/mahir/modeling_spec.yaml (geometrie) +
         characters/mahir/model/blockout/mahir_blockout_style.yaml (artistieke vormkeuzes).
"""

import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blockout_builder as BB  # noqa: E402

NAME = "mahir"


def main():
    args = BB.script_args()
    out = Path(args[args.index("--out") + 1]) if "--out" in args else \
        BB.S.REPO_ROOT / "characters" / NAME / "model" / "blockout" / f"{NAME}_blockout.blend"
    BB.reset_scene()
    BB.Blockout(NAME).build()
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    print(f"BLOCKOUT_SAVED {out}")


if __name__ == "__main__":
    main()
