"""Valideert het gesculpte hoofd van Mahir tegen de GELOCKTE spec v1.5.0 (hoofd, gezicht, oren, haar).

Gebruik:
  blender -b <sculpt>.blend -P scripts/blender/sculpt/validate_mahir_sculpt_head.py -- --out DIR [--tol-mm 2]

Meet de geëvalueerde mesh-vertices in wereldcoördinaten per onderdeel (`mm_part`). De huid is na de sculpt één
object (`head_skin`: hoofd + nek + oogleden + neus + lippen); maten die daardoor niet meer los meetbaar zijn
(neusbreedte, gezichtsvlak achter de neus) komen uit de meting vlak vóór het samensmelten (custom properties op de
huid) en zijn zo gemarkeerd. De zichtbare oogopening wordt gemeten op de randen van de uitgesneden huid, in het
eigen oogframe (midden van het oog, |x| < 3 mm, voorkant).
Exit code 0 = geen FAIL, 1 = minstens één FAIL.
"""

import json
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import blockout_builder as BB  # noqa: E402

S = BB.S
VALIDATOR_VERSION = "1.0.0"


def main():
    args = BB.script_args()
    tol = float(args[args.index("--tol-mm") + 1]) if "--tol-mm" in args else 2.0
    out = Path(args[args.index("--out") + 1])
    scn = bpy.context.scene
    name = scn["mm_character"]
    P = name.upper()
    spec = S.load_spec(name)
    H, E = spec["units"]["H_m"], spec["units"]["E_m"]
    lm = spec["body"]["landmarks_from_floor_m"]
    fw = spec["head"]["width_without_ears"]["m"]
    dg = bpy.context.evaluated_depsgraph_get()
    parts: dict[str, list[Vector]] = {}
    for ob in bpy.data.objects:
        if ob.type == "MESH" and "mm_part" in ob:
            ev = ob.evaluated_get(dg)
            me = ev.to_mesh()
            parts.setdefault(ob["mm_part"], []).extend(ob.matrix_world @ v.co for v in me.vertices)
            ev.to_mesh_clear()

    def pts(*prefixes):
        o = [p for k, v in parts.items() if any(k == q or k.startswith(q) for q in prefixes) for p in v]
        if not o:
            raise KeyError(prefixes)
        return o
    checks = []

    def add(cid, status, measured, expected, what, delta=None, t=None, note=""):
        checks.append({"id": cid, "status": status, "measured": measured, "expected": expected,
                       "delta_mm": delta, "tol_mm": t, "what": what, "note": note})

    def chk(cid, measured, expected, what, t=tol, note="", warn_only=False):
        d = (measured - expected) * 1000
        st = "PASS" if abs(d) <= t else ("WARNING" if warn_only else "FAIL")
        add(cid, st, round(measured, 5), round(expected, 5), what, round(d, 2), t, note)

    def rng(cid, measured, lo, hi, what, note="", scale=1.0):
        ok = lo - 1e-4 <= measured <= hi + 1e-4
        add(cid, "PASS" if ok else "FAIL", round(measured * scale, 5), f"{lo * scale:g} .. {hi * scale:g}", what, note=note)

    def info(cid, measured, what, note=""):
        add(cid, "INFO", round(measured, 5), None, what, note=note)

    skin_ob = bpy.data.objects[f"{P}_SKIN"]
    skin = pts("head_skin")
    zmax = lambda ps: max(p.z for p in ps)
    zmin = lambda ps: min(p.z for p in ps)
    xabs = lambda ps: max(abs(p.x) for p in ps)

    def slice_half_width(ob, z, y_max=None):
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        bm = bmesh.new()
        bm.from_mesh(me)
        ev.to_mesh_clear()
        bm.transform(ob.matrix_world)
        res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z),
                                     plane_no=(0, 0, 1))
        xs = [abs(e.co.x) for e in res["geom_cut"] if isinstance(e, bmesh.types.BMVert)
              and (y_max is None or e.co.y < y_max)]
        bm.free()
        return max(xs) if xs else 0.0

    # --- hoofdvorm ----------------------------------------------------------------------------
    nk = spec["head"]["neck"]
    neck_front_y = 0.04 * H - nk["width_H"] * H / 2 * 0.87          # stijl v3.5 (nek-as en diepte)
    chin_pts = [p for p in skin if abs(p.x) < 0.01 and p.y < neck_front_y - 0.006]
    chin = zmin(chin_pts)
    chk("chin", chin, lm["chin"], "laagste punt van de kin (voorkant, zonder nek)")
    chk("skull_top", zmax(skin), lm["skull_top"], "hoogste punt schedel (zonder haar)")
    chk("head_height_H", zmax(skin) - chin, H, "hoofdhoogte H")
    zs = [lm["chin"] + 0.004 + i * 0.002 for i in range(int((lm["skull_top"] - lm["chin"] - 0.008) / 0.002))]
    # breedteprofiel via vertex-banden (dichte remesh-huid, ±0.7 mm); losse doorsneden hieronder via bisect
    bins: dict[int, float] = {}
    for p in skin:
        i = round((p.z - zs[0]) / 0.002)
        if 0 <= i < len(zs) and abs(p.z - zs[i]) < 0.0007:
            bins[i] = max(bins.get(i, 0.0), abs(p.x))
    widths = [(zs[i], 2 * w) for i, w in sorted(bins.items())]
    wmax = max(w for _, w in widths)
    chk("head_width", wmax, fw, "hoofdbreedte zonder oren (breedste doorsnede huid)")
    band = [z for z, w in widths if w >= wmax - 0.001]
    zc = (min(band) + max(band)) / 2
    rng("widest_cheek_between_nose_and_eye", zc - lm["chin"], lm["nose_tip"] - lm["chin"] - 0.004,
        lm["eye_line"] - lm["chin"] + 0.004, "midden van de breedste gezichtsband boven de kin (m)")
    wm = 2 * slice_half_width(skin_ob, lm["mouth_line"])
    mn = spec["face_shape"]["lower_face_width_at_mouth_min_fw"]
    add("lower_face_width_at_mouth", "PASS" if wm >= mn * fw - 1e-4 else "FAIL", round(wm / fw, 4), f">= {mn}",
        "gezichtsbreedte op mondhoogte / fw")
    chk("chin_width", 2 * slice_half_width(skin_ob, lm["chin"] + 0.04 * H, neck_front_y),
        spec["head"]["chin_width"]["m"], "kinbreedte (doorsnede op t = 0.04, vóór de nek)")
    nose_region = [p for p in skin if lm["mouth_line"] < p.z < lm["eye_line"] and abs(p.x) < 0.03]
    tip = min(nose_region, key=lambda p: p.y)
    chk("nose_tip", tip.z, lm["nose_tip"], "hoogte neuspunt (meest voorwaartse punt van de huid)")
    chk("nose_tip_centered", tip.x, 0.0, "neuspunt op de middellijn")
    chk("nose_projection", skin_ob["mm_pre_union_face_front_y_at_nose"] - tip.y,
        spec["nose"]["projection_from_face"]["m"], "neusprojectie t.o.v. het gezichtsvlak",
        note="gezichtsvlak gemeten vlak vóór het samensmelten (neus + hoofd zijn daarna één huid)")
    chk("nose_width", skin_ob["mm_pre_union_nose_width"], spec["nose"]["width"]["m"], "neusbreedte",
        note="gemeten op de neusvorm vlak vóór het samensmelten; daarna vloeit de neus in de wangen")
    chk("head_depth", max(p.y for p in skin) - tip.y, spec["head"]["depth_nose_to_back_of_skull"]["m"],
        "diepte neuspunt -> achterhoofd")

    # --- ogen, leden, wenkbrauwen -----------------------------------------------------------------
    eL, eR = pts("eye_L"), pts("eye_R")
    chk("eye_gap", min(p.x for p in eL) - max(p.x for p in eR), spec["eyes"]["gap_between_eyes"]["E"] * E,
        "afstand tussen de ogen")
    lr = spec["eyes"]["lids_rest"]
    for s in ("L", "R"):
        eo = bpy.data.objects[f"{P}_EYE_{s}"]
        C = eo.matrix_world.translation
        e = pts(f"eye_{s}")
        chk(f"eye_line_{s}", C.z, lm["eye_line"], "midden oog = ooglijn")
        chk(f"eye_width_{s}", max(p.x for p in e) - min(p.x for p in e), E, "oogbreedte E")
        ir = eo["mm_iris_radius"]
        Rinv = Matrix.Rotation(-eo["mm_eye_yaw"], 3, "Z")
        kx = eo["mm_eye_xscale"]

        def local(p):
            q = p - C
            return Rinv @ Vector((q.x / kx, q.y, q.z))
        band = [lp for lp in (local(p) for p in skin) if abs(lp.x) < 0.003 and lp.y < 0 and abs(lp.z) < 0.035]
        up = min(lp.z for lp in band if lp.z > 0)
        lo = max(lp.z for lp in band if lp.z < 0)
        chk(f"eye_visible_opening_{s}", up - lo, spec["eyes"]["opening_height"]["E"] * E,
            "zichtbare oogopening tussen de huidranden (0.74E)")
        top_gap = up - ir
        ok = -lr["upper_iris_overlap_max"] * 2 * ir - 1e-4 <= top_gap <= lr["upper_gap_max_m"] + 1e-4
        add(f"upper_lid_rest_{s}", "PASS" if ok else "FAIL", round(top_gap, 5),
            f"-{lr['upper_iris_overlap_max']} iris .. +{lr['upper_gap_max_m']} m",
            "bovenlid-huidrand t.o.v. iris-bovenkant (rustvorm)", round(top_gap * 1000, 2))
        gap = -ir - lo
        g0, g1 = lr["lower_gap_range_m"]
        add(f"lower_lid_rest_{s}", "PASS" if g0 - 1e-4 <= gap <= g1 + 1e-4 else "FAIL", round(gap, 5),
            f"{g0}-{g1}", "onderlid-huidrand 0-2 mm onder de iris", round(gap * 1000, 2))
        if f"lash_line_{s}" in parts:
            lash = [lp for lp in (local(p) for p in parts[f"lash_line_{s}"]) if abs(lp.x) < 0.003]
            vis = min(lp.z for lp in lash) - ir
            info(f"visible_sclera_above_iris_{s}", vis, "zichtbaar wit boven de iris ná de wimperlijn (m)",
                 "wimperlijn is een apart object; de gemeten lidrand (huid) blijft spec")
        bw = pts(f"brow_{s}")
        chk(f"brow_length_{s}", max(p.x for p in bw) - min(p.x for p in bw), spec["eyes"]["brows"]["length"]["E"] * E,
            "lengte wenkbrauw")
        chk(f"brow_center_above_eye_{s}", (zmax(bw) + zmin(bw)) / 2 - lm["eye_line"],
            spec["eyes"]["brows"]["center_above_eye_line"]["E"] * E, "wenkbrauwmidden boven de ooglijn", t=3.0)

    # --- mond ------------------------------------------------------------------------------------
    mouth = pts("mouth")
    chk("mouth_line", (zmax(mouth) + zmin(mouth)) / 2, lm["mouth_line"], "midden mondlijn")
    chk("mouth_width", max(p.x for p in mouth) - min(p.x for p in mouth), spec["mouth"]["width_rest"]["m"],
        "mondbreedte in rust")

    # --- oren ------------------------------------------------------------------------------------
    ears = pts("ear_L", "ear_R")
    chk("head_width_with_ears", 2 * xabs(skin + ears), spec["head"]["width_with_ears"]["H"] * H, "hoofdbreedte met oren")
    er = S.ear_placement_m(spec)["range"]
    for s in ("L", "R"):
        e = pts(f"ear_{s}")
        chk(f"ear_height_{s}", zmax(e) - zmin(e), spec["ears"]["height"]["m"], "oorhoogte (78 mm, gelockt)")
        rng(f"ear_bottom_{s}", zmin(e) - lm["chin"], *er["bottom"], "onderkant oor boven de kin (voorlopige range)")
        rng(f"ear_top_{s}", zmax(e) - lm["chin"], *er["top"], "bovenkant oor boven de kin (voorlopige range)")
        chk(f"ear_protrusion_{s}", xabs(e) - fw / 2, spec["ears"]["protrusion_from_skull"]["m"],
            "oor steekt uit t.o.v. de schedelzijde")
    info("ear_bottom_chosen", bpy.context.scene.get("mm_ear_bottom_above_chin_m", float("nan")),
         "gekozen onderkant oor boven de kin (m)")

    # --- haar ------------------------------------------------------------------------------------
    hair = pts("hair")
    hv = spec["hair"]["volume_beyond_skull_H"]
    lo_, hi_ = S.hair_width_m(spec)
    hw = max(p.x for p in hair) - min(p.x for p in hair)
    rng("hair_width", hw, lo_ - 0.002, hi_ + 0.002, "haarbreedte binnen de visuele range (m)")
    info("hair_width_chosen", bpy.context.scene.get("mm_hair_width_m", float("nan")), "gekozen haarbreedte (m)")
    ew = max(p.x for p in ears) - min(p.x for p in ears)
    add("hair_wider_than_ears", "PASS" if hw > ew + 0.02 else "FAIL", round(hw - ew, 5), "> 0.02",
        "haar duidelijk breder dan de oren (m)")
    chk("hair_top", zmax(hair), lm["hair_top"], "hoogste punt haar")
    chk("hair_volume_top", zmax(hair) - zmax(skin), hv["top"] * H, "haarvolume boven de schedel")
    chk("hair_volume_back", max(p.y for p in hair) - max(p.y for p in skin), hv["back"] * H,
        "haarvolume achter", t=3.0)
    fl = pts("hair_forelock")
    b = spec["eyes"]["brows"]
    brow_top = lm["eye_line"] + spec["eyes"]["opening_height"]["E"] * E / 2 + b["gap_above_eye"]["E"] * E \
        + b["thickness"]["E"] * E
    chk("forelock_lowest_tip", zmin(fl), brow_top + 0.10 * H, "laagste voorlok = wenkbrauw-bovenkant + 0.10 H")
    inside = 0
    for s in ("L", "R"):
        e = pts(f"ear_{s}")
        x0, x1 = min(p.x for p in e), max(p.x for p in e)
        y0, y1 = min(p.y for p in e), max(p.y for p in e)
        z0, z1 = zmin(e), zmax(e)
        inside += sum(1 for p in hair if x0 <= p.x <= x1 and y0 <= p.y <= y1 and z0 <= p.z <= z1)
    add("ears_free_of_hair", "PASS" if inside == 0 else "FAIL", inside, 0, "haar-vertices binnen het oorvolume")

    n = {k: sum(1 for c in checks if c["status"] == k) for k in ("PASS", "WARNING", "FAIL", "INFO")}
    out.mkdir(parents=True, exist_ok=True)
    rep = {"validator_version": VALIDATOR_VERSION, "spec_version": spec["spec_version"],
           "sculpt_version": scn.get("mm_sculpt_version"), "sculpt_pass": scn.get("mm_sculpt_pass"),
           "tolerance_mm": tol, "summary": n, "checks": checks}
    (out / f"{name}_sculpt_head_geometry_report.json").write_text(json.dumps(rep, indent=2, ensure_ascii=False),
                                                                  encoding="utf-8")
    md = [f"# {name.capitalize()} sculpt head: geometrie vs spec v{spec['spec_version']}", "",
          f"Validator {VALIDATOR_VERSION}, sculpt {scn.get('mm_sculpt_version')} (pass {scn.get('mm_sculpt_pass')}), "
          f"tolerantie {tol} mm.", "",
          f"**{n['PASS']} PASS / {n['WARNING']} WARNING / {n['FAIL']} FAIL** ({n['INFO']} INFO)", "",
          "| Check | Status | Gemeten | Verwacht | Δ mm | Wat | Noot |", "|---|---|---|---|---|---|---|"]
    for c in checks:
        md.append(f"| {c['id']} | {c['status']} | {c['measured']} | {c['expected']} | "
                  f"{'' if c['delta_mm'] is None else c['delta_mm']} | {c['what']} | {c['note']} |")
    (out / f"{name}_sculpt_head_geometry_report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    for c in checks:
        if c["status"] in ("FAIL", "WARNING"):
            print(f"{c['status']} {c['id']}: {c['measured']} vs {c['expected']} ({c['delta_mm']} mm)")
    print(f"SCULPT_GEOMETRY_RESULT PASS={n['PASS']} WARNING={n['WARNING']} FAIL={n['FAIL']} INFO={n['INFO']}")
    sys.exit(1 if n["FAIL"] else 0)


if __name__ == "__main__":
    main()
