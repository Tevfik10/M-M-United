"""Zet de hero-reference naast het hoofd in een INTERACTIEVE Blender-sessie (voor de handmatige v003-modeling).

Gebruik: open characters/mahir/model/sculpt/v002_art_directed/mahir_head_v002.blend in Blender,
Scripting-tab -> open dit bestand -> Run Script. Daarna "Save As" naar
characters/mahir/model/sculpt/v003_manual/mahir_head_v003.blend.

Wat het doet (verandert geen geometrie, namen of mm_part):
  - image-empty REF_HERO_FRONT met de rechtgezette hero, links naast het hoofd, op dezelfde schaal
    (ooglijn en kin van de hero uitgelijnd op de spec-ooglijn 0.982 m en kin 0.858 m);
  - verborgen voor renders (hide_render), zodat de bestaande render-/validatiescripts gewoon werken;
  - zet de viewport op de orthografische head-camera CAM_HEAD_FRONT als die aanwezig is.
"""

from pathlib import Path

import bpy

REPO = Path(bpy.data.filepath).resolve().parents[5] if bpy.data.filepath else Path.cwd()
IMG = REPO / "characters" / "mahir" / "model" / "sculpt" / "v003_manual" / "reference" / "mahir_hero_head_upright.png"

# in het rechtgezette hero-beeld (864 x 960 px) liggen de kin op ~0.75 en de ooglijn (irismidden) op ~0.52 van de hoogte;
# afstand kin -> ooglijn = 0.124 m (spec v1.5.0) -> hoogte van het beeld in meters
CHIN_V, EYE_V = 0.75, 0.52
CHIN_Z, EYE_Z = 0.858, 0.982


def main():
    img = bpy.data.images.load(str(IMG), check_existing=True)
    h_m = (EYE_Z - CHIN_Z) / (CHIN_V - EYE_V)
    ob = bpy.data.objects.get("REF_HERO_FRONT") or bpy.data.objects.new("REF_HERO_FRONT", None)
    if ob.name not in bpy.context.scene.collection.objects:
        bpy.context.scene.collection.objects.link(ob)
    ob.empty_display_type = "IMAGE"
    ob.data = img
    ob.empty_display_size = h_m * img.size[0] / img.size[1]      # breedte bij IMAGE-empties
    ob.empty_image_offset = (-0.5, -0.5)
    ob.rotation_euler = (1.5708, 0, 0)                              # rechtop, kijkt naar -Y (front)
    center_z = CHIN_Z + (CHIN_V - 0.5) * h_m
    ob.location = (-0.36, -0.20, center_z)                          # links naast het hoofd (vanuit front)
    ob.empty_image_side = "FRONT"
    ob.show_empty_image_perspective = False
    ob.hide_render = True
    ob.hide_select = True
    for area in bpy.context.screen.areas if bpy.context.screen else []:
        if area.type == "VIEW_3D" and "CAM_HEAD_FRONT" in bpy.data.objects:
            bpy.context.scene.camera = bpy.data.objects["CAM_HEAD_FRONT"]
            area.spaces[0].region_3d.view_perspective = "CAMERA"
    print("REF_HERO_FRONT geplaatst; hoogte beeld", round(h_m, 4), "m")


main()
