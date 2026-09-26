"""Rendert de orthografische blockout-views (body + head) vanuit de vaste camera-rig.

Gebruik:
  blender -b <naam>_blockout.blend -P scripts/blender/render_blockout.py -- [--preview] [--out DIR] [--sets body head]

- Cycles CPU (werkt zonder GPU), Standard view transform, geen DoF, geen perspectief.
- Achtergrond wordt via de compositor exact op turnaround.background_hex (#C8C8C8) gezet.
- Resolutie en framing komen uit modeling_spec.yaml -> turnaround (identiek aan de templates),
  dus 1 px op de body-render = 1 px op het template.
- Uitvoer: <out>/<naam>_blockout_<view>.png (body) en <out>/head/<naam>_blockout_head_<view>.png
"""

import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blockout_builder as BB  # noqa: E402

VIEWS = {"front": "FRONT", "left": "LEFT", "right": "RIGHT", "back": "BACK", "three_quarter": "THREE_QUARTER"}


def setup_render(scene, bg_hex: str, samples: int):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = False
    scene.cycles.use_denoising = True
    scene.cycles.seed = 0
    scene.render.film_transparent = True
    scene.render.dither_intensity = 0.0
    scene.render.use_motion_blur = False
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0
    scene.display_settings.display_device = "sRGB"
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8"
    scene.render.image_settings.compression = 90
    # compositor: render (premultiplied) over een vlakke achtergrondkleur
    scene.use_nodes = True
    nt = scene.node_tree
    nt.nodes.clear()
    rl = nt.nodes.new("CompositorNodeRLayers")
    rgb = nt.nodes.new("CompositorNodeRGB")
    rgb.outputs[0].default_value = BB.hex_linear(bg_hex)
    over = nt.nodes.new("CompositorNodeAlphaOver")
    comp = nt.nodes.new("CompositorNodeComposite")
    nt.links.new(rgb.outputs[0], over.inputs[1])
    nt.links.new(rl.outputs["Image"], over.inputs[2])
    nt.links.new(over.outputs[0], comp.inputs["Image"])


def main():
    args = BB.script_args()
    scene = bpy.context.scene
    name = scene["mm_character"]
    spec = BB.S.load_spec(name)
    preview = "--preview" in args
    out = Path(args[args.index("--out") + 1]) if "--out" in args else \
        BB.S.REPO_ROOT / "characters" / name / "model" / "blockout" / "renders"
    sets = ["body", "head"]
    def arg_list(flag):
        """Waarden na een vlag, tot de volgende vlag."""
        out = []
        for a in args[args.index(flag) + 1:]:
            if a.startswith("--"):
                break
            out.append(a)
        return out

    if "--sets" in args:
        sets = arg_list("--sets")
    setup_render(scene, spec["turnaround"]["background_hex"], 8 if preview else 16)
    for set_name in sets:
        g = BB.S.geometry(spec, set_name)
        W, Hc = g.canvas
        scene.render.resolution_x, scene.render.resolution_y = W, Hc
        scene.render.resolution_percentage = 25 if preview else 100
        only = arg_list("--views") if "--views" in args else None
        for view, cam_key in VIEWS.items():
            if only and view not in only:
                continue
            cam = bpy.data.objects[("CAM_" if set_name == "body" else "CAM_HEAD_") + cam_key]
            scene.camera = cam
            if set_name == "body":
                path = out / f"{name}_blockout_{view}.png"
            else:
                path = out / "head" / f"{name}_blockout_head_{view}.png"
            path.parent.mkdir(parents=True, exist_ok=True)
            scene.render.filepath = str(path)
            bpy.ops.render.render(write_still=True)
            print(f"RENDERED {path}")


if __name__ == "__main__":
    main()
