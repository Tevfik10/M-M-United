"""Rendert de orthografische hoofd-views van een sculpt-.blend met de vaste head-camera's (zelfde rig als de blockout).

Gebruik:
  blender -b <sculpt>.blend -P scripts/blender/sculpt/render_sculpt_head.py -- --out DIR [--prefix NAAM]
      [--views front three_quarter left right back] [--percent 50] [--samples 16] [--clay]

--clay rendert alles in één neutraal grijs materiaal (identiteitstest zonder kleur).
"""

import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import blockout_builder as BB  # noqa: E402
import render_blockout as RB  # noqa: E402


def main():
    args = BB.script_args()

    def arg(flag, default=None):
        return args[args.index(flag) + 1] if flag in args else default

    def arg_list(flag):
        out = []
        for a in args[args.index(flag) + 1:]:
            if a.startswith("--"):
                break
            out.append(a)
        return out
    scene = bpy.context.scene
    name = scene["mm_character"]
    spec = BB.S.load_spec(name)
    out = Path(arg("--out"))
    prefix = arg("--prefix", f"{name}_sculpt_head")
    views = arg_list("--views") if "--views" in args else list(RB.VIEWS)
    RB.setup_render(scene, spec["turnaround"]["background_hex"], int(arg("--samples", 16)))
    g = BB.S.geometry(spec, "head")
    scene.render.resolution_x, scene.render.resolution_y = g.canvas
    scene.render.resolution_percentage = int(arg("--percent", 100))
    if "--clay" in args:
        clay = bpy.data.materials.new("MAT_CLAY")
        clay.use_nodes = True
        b = clay.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = BB.hex_linear("#B4B4B4")
        b.inputs["Roughness"].default_value = 0.55
        for ob in bpy.data.objects:
            if ob.type == "MESH":
                ob.data.materials.clear()
                ob.data.materials.append(clay)
    out.mkdir(parents=True, exist_ok=True)
    for view in views:
        scene.camera = bpy.data.objects["CAM_HEAD_" + RB.VIEWS[view]]
        path = out / f"{prefix}_{view}.png"
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED {path}")


if __name__ == "__main__":
    main()
