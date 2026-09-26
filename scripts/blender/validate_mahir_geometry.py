"""Meet de blockout-geometrie rechtstreeks in Blender en vergelijkt met modeling_spec.yaml.

Gebruik:
  blender -b characters/mahir/model/blockout/mahir_blockout.blend \
      -P scripts/blender/validate_mahir_geometry.py -- [--out DIR] [--tol-mm 2]

- Meet de GEËVALUEERDE mesh-vertices in wereldcoördinaten (inclusief modifiers), per onderdeel
  (custom property `mm_part`). De landmark-empties worden NIET gebruikt: die komen uit de spec,
  en metingen daarop zouden circulair zijn.
- Verwachte waarden komen uit modeling_spec.yaml (via mm_spec.py).
- Afwijkingen worden in mm gerapporteerd. Standaardtolerantie: 2 mm; enkele afgeleide maten 3 mm.
- Schrijft ook <naam>_landmarks_measured.json: de GEMETEN landmarks in template-pixels, als
  invoer voor scripts/turnaround/validate_turnaround.py.

Exit code 0 = geen FAIL, 1 = minstens één FAIL.
"""

import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blockout_builder as BB  # noqa: E402

S = BB.S
VALIDATOR_VERSION = "2.1.0"


class Geo:
    def __init__(self):
        dg = bpy.context.evaluated_depsgraph_get()
        self.parts: dict[str, list[Vector]] = {}
        self.objs = {}
        for ob in bpy.data.objects:
            if ob.type != "MESH" or "mm_part" not in ob:
                continue
            ev = ob.evaluated_get(dg)
            me = ev.to_mesh()
            pts = [ob.matrix_world @ v.co for v in me.vertices]
            ev.to_mesh_clear()
            self.parts.setdefault(ob["mm_part"], []).extend(pts)
            self.objs[ob.name] = (ob, pts)

    def pts(self, *prefixes):
        out = []
        for k, v in self.parts.items():
            if any(k == p or k.startswith(p) for p in prefixes):
                out.extend(v)
        if not out:
            raise KeyError(f"geen geometrie voor {prefixes}")
        return out

    def all(self):
        return [p for v in self.parts.values() for p in v]


def main():
    args = BB.script_args()
    tol_mm = float(args[args.index("--tol-mm") + 1]) if "--tol-mm" in args else 2.0
    scene = bpy.context.scene
    name = scene["mm_character"]
    P = name.upper()
    out = Path(args[args.index("--out") + 1]) if "--out" in args else \
        S.REPO_ROOT / "characters" / name / "model" / "blockout" / "validation"
    spec = S.load_spec(name)
    H, E = spec["units"]["H_m"], spec["units"]["E_m"]
    lm = spec["body"]["landmarks_from_floor_m"]
    g = Geo()
    checks = []

    def chk(cid, measured, expected, tol=tol_mm, what="", note="", warn_only=False):
        d = (measured - expected) * 1000.0
        bad = "WARNING" if warn_only else "FAIL"
        checks.append({"id": cid, "status": "PASS" if abs(d) <= tol else bad, "measured_m": round(measured, 5),
                       "expected_m": round(expected, 5), "delta_mm": round(d, 2), "tol_mm": tol,
                       "what": what, "note": note})

    def info(cid, value, what, note=""):
        checks.append({"id": cid, "status": "INFO", "measured_m": round(value, 5), "expected_m": None,
                       "delta_mm": None, "tol_mm": None, "what": what, "note": note})

    def slice_half_width(obj_name, z):
        """Halve breedte (max |x|) van de doorsnede van een mesh op exacte hoogte z (bmesh bisect)."""
        ob = bpy.data.objects[obj_name]
        dg = bpy.context.evaluated_depsgraph_get()
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        bm = bmesh.new()
        bm.from_mesh(me)
        ev.to_mesh_clear()
        bm.transform(ob.matrix_world)
        res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                                     plane_co=(0, 0, z), plane_no=(0, 0, 1))
        xs = [abs(e.co.x) for e in res["geom_cut"] if isinstance(e, bmesh.types.BMVert)]
        bm.free()
        return max(xs) if xs else 0.0

    zmax = lambda ps: max(p.z for p in ps)
    zmin = lambda ps: min(p.z for p in ps)
    xabs = lambda ps: max(abs(p.x) for p in ps)
    loc = lambda n: bpy.data.objects[f"{P}_{n}"].matrix_world.translation.copy()

    # --- totale lengte, vloer, hoofd --------------------------------------------------------
    allp = g.all()
    chk("floor", zmin(allp), 0.0, what="laagste punt model (schoenzolen) op Z=0")
    chk("total_height_hair_top", zmax(allp), lm["hair_top"], what="hoogste punt model = haartop")
    hair = g.pts("hair_")
    head = g.pts("head")
    chk("hair_top", zmax(hair), lm["hair_top"], what="hoogste punt haar")
    chk("skull_top", zmax(head), lm["skull_top"], what="hoogste punt schedel (zonder haar)")
    chk("chin", zmin(head), lm["chin"], what="laagste punt hoofd = kin")
    chk("head_height_H", zmax(head) - zmin(head), H, what="hoofdhoogte H = schedeltop - kin")
    chk("height_to_skull_top", zmax(head), spec["body"]["height_to_skull_top"]["m"], what="lengte tot schedeltop")
    chk("head_width", 2 * xabs(head), spec["head"]["width_without_ears"]["m"], what="hoofdbreedte zonder oren")
    ears = g.pts("ear_L", "ear_R")
    chk("head_width_with_ears", 2 * xabs(head + ears), spec["head"]["width_with_ears"]["H"] * H,
        what="hoofdbreedte met oren")
    nose = g.pts("nose")
    chk("head_depth", max(p.y for p in head) - min(p.y for p in nose), spec["head"]["depth_nose_to_back_of_skull"]["m"],
        what="diepte neuspunt -> achterhoofd")

    # --- gezicht ---------------------------------------------------------------------------
    pl = spec["ears"]["placement_above_chin_m"]
    for s in ("L", "R"):
        e = g.pts(f"ear_{s}")
        chk(f"ear_height_{s}", zmax(e) - zmin(e), spec["ears"]["height"]["m"], what="oorhoogte (78 mm gelockt)")
        rng = S.ear_placement_m(spec)["range"]
        for key, zval in (("bottom", zmin(e)), ("top", zmax(e))):
            lo_, hi_ = rng[key]
            above = zval - lm["chin"]
            ok = lo_ - tol_mm / 1000 <= above <= hi_ + tol_mm / 1000
            checks.append({"id": f"ear_{key}_{s}", "status": "PASS" if ok else "FAIL", "measured_m": round(above, 5),
                           "expected_m": f"{lo_}-{hi_}", "delta_mm": None, "tol_mm": tol_mm,
                           "what": f"{'onder' if key == 'bottom' else 'boven'}kant oor boven de kin, binnen de "
                                   f"(voorlopige) range", "note": "v1.5.0: oorpositie voorlopig, hoogte 78 mm definitief"})
        chk(f"ear_protrusion_{s}", xabs(e) - spec["head"]["width_without_ears"]["m"] / 2,
            spec["ears"]["protrusion_from_skull"]["m"], what="oor steekt uit t.o.v. schedelzijde")
        eye = g.pts(f"eye_{s}")
        chk(f"eye_line_{s}", loc(f"EYE_{s}").z, lm["eye_line"], what="midden oog = ooglijn")
        chk(f"eye_width_{s}", max(p.x for p in eye) - min(p.x for p in eye), E, what="oogbreedte E")
        info(f"eyeball_height_{s}", zmax(eye) - zmin(eye), "oogbolhoogte (stijl, achter de oogleden)",
             "de gelockte oogopening is de ZICHTBARE opening tussen de leden (spec v1.4.0)")
    eL, eR = g.pts("eye_L"), g.pts("eye_R")
    chk("eye_gap", min(p.x for p in eL) - max(p.x for p in eR), spec["eyes"]["gap_between_eyes"]["E"] * E,
        what="afstand tussen de ogen (binnenhoeken)")
    # oogleden (spec: bovenlid bedekt ±10% van de iris; onderlid raakt de iris net niet)
    for s in ("L", "R"):
        eo = bpy.data.objects[f"{P}_EYE_{s}"]
        ir, cz = eo["mm_iris_radius"], eo.matrix_world.translation.z
        # lidranden gemeten in het midden van het oog, in het EIGEN oogframe (het oog volgt de kromming van
        # het gezicht) en alleen aan de voorkant; de rand is gebogen naar de ooghoeken
        C = eo.matrix_world.translation
        yaw, kx = eo["mm_eye_yaw"], eo["mm_eye_xscale"]
        Rinv = Matrix.Rotation(-yaw, 3, "Z")

        def local(p):
            q = p - C
            return Rinv @ Vector((q.x / kx, q.y, q.z))

        def mid_front(ps):
            out = []
            for p in ps:
                l = local(p)
                if abs(l.x) < 0.003 and l.y < 0:
                    out.append(p)
            return out
        up = mid_front(g.pts(f"lid_upper_{s}"))
        lo = mid_front(g.pts(f"lid_lower_{s}"))
        up_edge, lo_edge = zmin(up), zmax(lo)
        lr = spec["eyes"]["lids_rest"]
        top_gap = up_edge - (cz + ir)                 # > 0: spleet boven de iris; < 0: overlap
        ok_up = -lr["upper_iris_overlap_max"] * 2 * ir - 1e-4 <= top_gap <= lr["upper_gap_max_m"] + 1e-4
        checks.append({"id": f"upper_lid_rest_{s}", "status": "PASS" if ok_up else "FAIL",
                       "measured_m": round(top_gap, 5), "expected_m": f"-{lr['upper_iris_overlap_max']} iris .. +{lr['upper_gap_max_m']} m",
                       "delta_mm": round(top_gap * 1000, 2), "tol_mm": None,
                       "what": "bovenlid t.o.v. iris-bovenkant (rustvorm: raakt, max 5% overlap, max 2 mm spleet)", "note": ""})
        gap = (cz - ir) - lo_edge
        g0, g1 = lr["lower_gap_range_m"]
        checks.append({"id": f"lower_lid_rest_{s}", "status": "PASS" if g0 - 1e-4 <= gap <= g1 + 1e-4 else "FAIL",
                       "measured_m": round(gap, 5), "expected_m": f"{g0}-{g1}", "delta_mm": round(gap * 1000, 2),
                       "tol_mm": None, "what": "onderlid 0-2 mm onder de iris", "note": ""})
        chk(f"eye_visible_opening_{s}", up_edge - lo_edge, spec["eyes"]["opening_height"]["E"] * E,
            what="zichtbare oogopening tussen de oogleden (spec v1.5.0: 0.74E)")
    # wenkbrauwen: lengte uit de spec
    for s in ("L", "R"):
        bw = g.pts(f"brow_{s}")
        chk(f"brow_length_{s}", max(p.x for p in bw) - min(p.x for p in bw), spec["eyes"]["brows"]["length"]["E"] * E,
            what="lengte wenkbrauw")
    # wenkbrauwmidden t.o.v. de ooglijn (invariant sinds v1.0)
    bcx = spec["eyes"]["brows"].get("center_above_eye_line")
    if bcx:
        for s in ("L", "R"):
            bw = g.pts(f"brow_{s}")
            chk(f"brow_center_above_eye_{s}", (zmax(bw) + zmin(bw)) / 2 - lm["eye_line"], bcx["E"] * E, tol=3.0,
                what="wenkbrauwmidden boven de ooglijn (0.79E; met 8 graden kanteling en boog, tol 3 mm)")
    # onderste gezicht (v1.5.0): breedte op mondhoogte en breedste wangvolume tussen neus en oog
    fs = spec["face_shape"]
    fw = spec["head"]["width_without_ears"]["m"]
    if "lower_face_width_at_mouth_min_fw" in fs:
        zm = lm["mouth_line"]
        wm = 2 * slice_half_width(f"{P}_HEAD", zm)
        mn = fs["lower_face_width_at_mouth_min_fw"]
        checks.append({"id": "lower_face_width_at_mouth", "status": "PASS" if wm >= mn * fw - 1e-4 else "FAIL",
                       "measured_m": round(wm / fw, 4), "expected_m": f">= {mn}", "delta_mm": None, "tol_mm": None,
                       "what": "gezichtsbreedte op mondhoogte als fractie van fw", "note": ""})
        zs = [lm["chin"] + i * 0.002 for i in range(int((lm["skull_top"] - lm["chin"]) / 0.002))]
        widths = [(z, 2 * slice_half_width(f"{P}_HEAD", z)) for z in zs]
        wmax = max(w for _, w in widths)
        band = [z for z, w in widths if w >= wmax - 0.001]
        zc = (min(band) + max(band)) / 2
        ok = lm["nose_tip"] - 0.004 <= zc <= lm["eye_line"] + 0.004
        checks.append({"id": "widest_cheek_between_nose_and_eye", "status": "PASS" if ok else "FAIL",
                       "measured_m": round(zc - lm["chin"], 4),
                       "expected_m": f"{round(lm['nose_tip'] - lm['chin'], 3)}-{round(lm['eye_line'] - lm['chin'], 3)}",
                       "delta_mm": None, "tol_mm": None,
                       "what": "midden van de breedste gezichtsband (boven de kin) tussen neus- en ooghoogte", "note": ""})
    # kinbreedte: harde grens, gemeten op t = 0.04 (knoop van de builder)
    zc = lm["chin"] + 0.04 * H
    band = [p for p in head if abs(p.z - zc) < 0.0015]
    chk("chin_width", 2 * xabs(band), spec["head"]["chin_width"]["m"], what="kinbreedte (vlak boven de kin)")
    tip = min(nose, key=lambda p: p.y)
    face_front = min((p.y for p in head if abs(p.x) < 0.004 and abs(p.z - tip.z) < 0.006), default=tip.y)
    chk("nose_projection", face_front - tip.y, spec["nose"]["projection_from_face"]["m"],
        what="neusprojectie t.o.v. het gezicht")
    chk("nose_tip", tip.z, lm["nose_tip"], what="hoogte neuspunt (meest voorwaartse punt)")
    chk("nose_width", max(p.x for p in nose) - min(p.x for p in nose), spec["nose"]["width"]["m"], what="neusbreedte")
    mouth = g.pts("mouth")
    chk("mouth_line", (zmax(mouth) + zmin(mouth)) / 2, lm["mouth_line"], what="midden mondlijn")
    chk("mouth_width", max(p.x for p in mouth) - min(p.x for p in mouth), spec["mouth"]["width_rest"]["m"],
        what="mondbreedte in rust")

    # --- haar ------------------------------------------------------------------------------
    hv = spec["hair"]["volume_beyond_skull_H"]
    hw_lo, hw_hi = S.hair_width_m(spec)
    hw = 2 * xabs(hair)
    checks.append({"id": "hair_width", "status": "PASS" if hw_lo - 0.002 <= hw <= hw_hi + 0.002 else "FAIL",
                   "measured_m": round(hw, 5), "expected_m": f"{hw_lo}-{hw_hi}", "delta_mm": None, "tol_mm": 2.0,
                   "what": "breedste punt haar, binnen de visuele range (v1.5.0)", "note": ""})
    ears_w = 2 * xabs(ears)
    checks.append({"id": "hair_wider_than_ears", "status": "PASS" if hw > ears_w + 0.02 else "FAIL",
                   "measured_m": round(hw - ears_w, 5), "expected_m": "> 0.02", "delta_mm": None, "tol_mm": None,
                   "what": "haar duidelijk breder dan de oren (>= 20 mm)", "note": ""})
    chk("hair_volume_top", zmax(hair) - zmax(head), hv["top"] * H, what="haarvolume boven de schedel")
    chk("hair_volume_back", max(p.y for p in hair) - max(p.y for p in head), hv["back"] * H, tol=3.0,
        what="haarvolume achter")
    cap = g.pts("hair_cap")
    chk("hair_volume_temples", xabs(cap) - spec["head"]["width_without_ears"]["m"] / 2, hv["temples_each_side"] * H,
        tol=3.0, what="haarvolume slapen (haarkap, zonder plukken)")
    locks = g.pts("hair_forelock")
    brow = spec["eyes"]["brows"]
    brow_top = lm["eye_line"] + spec["eyes"]["opening_height"]["E"] * E / 2 + brow["gap_above_eye"]["E"] * E \
        + brow["thickness"]["E"] * E
    chk("forelock_lowest_tip", zmin(locks), brow_top + 0.10 * H, what="laagste voorlok = wenkbrauw + 0.10 H")
    # oren vrij: geen haar in het volume van het oor
    ear_box = [(min(p.x for p in g.pts(f"ear_{s}")), max(p.x for p in g.pts(f"ear_{s}")),
                min(p.y for p in g.pts(f"ear_{s}")), max(p.y for p in g.pts(f"ear_{s}")),
                zmin(g.pts(f"ear_{s}")), zmax(g.pts(f"ear_{s}"))) for s in ("L", "R")]
    inside = sum(1 for p in hair for (x0, x1, y0, y1, z0, z1) in ear_box
                 if x0 <= p.x <= x1 and y0 <= p.y <= y1 and z0 <= p.z <= z1)
    checks.append({"id": "ears_free_of_hair", "status": "PASS" if inside == 0 else "FAIL", "measured_m": inside,
                   "expected_m": 0, "delta_mm": None, "tol_mm": None,
                   "what": "aantal haar-vertices binnen het volume van de oren", "note": ""})

    # --- romp ------------------------------------------------------------------------------
    delt = g.pts("deltoid_")
    torso = g.pts("torso")
    chk("shoulder_line", zmax(delt), lm["shoulder_line"], what="schouderlijn = bovenkant schouders (acromion)")
    chk("shoulder_width", 2 * xabs(torso + delt), spec["shoulders"]["body_acromion_to_acromion"]["m"],
        what="schouderbreedte acromion-acromion (romp + deltoïden, zonder armen)")
    info("torso_top_neck_base", zmax(torso), "hoogste punt romp (nekbasis/trapezius)",
         "stijlkeuze: iets boven de schouderlijn, niet in de spec")
    chk("neck_length", zmin(head) - zmax(delt), spec["head"]["neck"]["length_visible_H"] * H,
        what="kin -> schouderlijn")
    neck = g.pts("neck")
    chk("neck_width", max(p.x for p in neck) - min(p.x for p in neck), spec["head"]["neck"]["width_H"] * H,
        what="nekbreedte")
    chk("crotch", zmin(torso), lm["crotch"], what="laagste punt romp = kruis")
    crotch = lm["crotch"]
    band = [p for p in torso if crotch + 0.02 <= p.z <= crotch + 0.12]
    chk("hips_width", 2 * xabs(band), spec["shoulders"]["hips"]["m"], what="heupbreedte")
    slices = []
    for i in range(13):
        z = 0.50 + i * 0.01
        s = [p for p in torso if abs(p.z - z) < 0.004]
        if s:
            slices.append(2 * xabs(s))
    chk("waist_width", min(slices), spec["shoulders"]["waist"]["H"] * H, tol=3.0, what="taillebreedte (smalste punt)")

    # --- armen -----------------------------------------------------------------------------
    gb = S.body_geometry(spec)
    for s, sgn in (("L", 1), ("R", -1)):
        J, El, W = loc(f"SHOULDER_JOINT_{s}"), loc(f"ELBOW_{s}"), loc(f"WRIST_{s}")
        chk(f"upper_arm_{s}", (El - J).length, spec["limbs"]["upper_arm"]["m"], what="bovenarm gewricht -> elleboog")
        chk(f"forearm_{s}", (W - El).length, spec["limbs"]["forearm"]["m"], what="onderarm elleboog -> pols")
        ang = math.degrees(math.atan2(J.z - El.z, abs(El.x - J.x)))
        checks.append({"id": f"arm_angle_{s}", "status": "PASS" if abs(ang - 45) <= 0.5 else "FAIL",
                       "measured_m": round(ang, 2), "expected_m": 45.0, "delta_mm": None, "tol_mm": None,
                       "what": "bovenarm, graden onder de horizontaal", "note": "eenheid: graden"})
        jx, jz = gb.arm_points_mm["shoulder_joint"]
        chk(f"shoulder_joint_{s}_z", J.z, jz / 1000, what="schoudergewricht: één armstraal onder de schouderlijn (v1.3.0)")
        chk(f"shoulder_joint_{s}_x", abs(J.x), jx / 1000, what="schoudergewricht: bovencontour arm door het acromion")
        chk(f"elbow_{s}", El.z, gb.arm_points_mm["elbow"][1] / 1000, what="elleboog-hoogte (spec-constructie v1.3.0)")
        chk(f"wrist_{s}", W.z, gb.arm_points_mm["wrist"][1] / 1000, what="pols-hoogte (spec-constructie v1.3.0)",
            note="model heeft 10 graden elleboogbuiging (spec), constructie is gestrekt: verschil < 2 mm")
        wrist = bpy.data.objects[f"{P}_WRIST_{s}"]
        f = Vector(wrist["mm_hand_dir"])
        wv = Vector(wrist["mm_hand_width_axis"])
        hand = g.pts(f"hand_{s}")
        chk(f"hand_length_{s}", max((p - W).dot(f) for p in hand), spec["hands"]["length_wrist_to_middle_fingertip"]["m"],
            what="hand: pols -> middelvingertop")
        palm = g.objs[f"{P}_HAND_PALM_{s}"][1]
        chk(f"palm_width_{s}", max((p - W).dot(wv) for p in palm) - min((p - W).dot(wv) for p in palm),
            spec["hands"]["palm_width"]["m"], what="handpalmbreedte (palm-object, zonder duim)")

    # --- benen en schoenen --------------------------------------------------------------------
    for s in ("L", "R"):
        chk(f"knee_{s}", loc(f"KNEE_{s}").z, lm["knee"], what="midden kniegewricht")
        chk(f"ankle_{s}", loc(f"ANKLE_{s}").z, lm["ankle"], what="midden enkelgewricht (65 mm)")
        sh = g.pts(f"shoe_{s}")
        chk(f"shoe_length_{s}", max(p.y for p in sh) - min(p.y for p in sh), spec["shoes"]["length_outsole"]["m"],
            what="schoenlengte")
        chk(f"shoe_width_{s}", max(p.x for p in sh) - min(p.x for p in sh), spec["shoes"]["width_ball"]["m"],
            what="schoenbreedte")
        chk(f"shoe_height_{s}", zmax(sh), spec["shoes"]["height_incl_collar"]["m"], what="schoenhoogte incl. kraag")
        sole = g.objs[f"{P}_SHOE_SOLE_{s}"][1]
        chk(f"sole_thickness_{s}", zmax(sole) - zmin(sole), spec["shoes"]["sole_thickness"]["m"], what="zooldikte")

    # --- symmetrie (lichaam, zonder haar) ------------------------------------------------------
    worst = 0.0
    for oname, (ob, pts) in g.objs.items():
        if not oname.endswith("_L") or oname.startswith(f"{P}_HAIR"):
            continue
        rn = oname[:-2] + "_R"
        if rn not in g.objs:
            continue
        a, b = pts, g.objs[rn][1]
        bbl = (max(p.x for p in a), min(p.x for p in a), max(p.y for p in a), min(p.y for p in a), zmax(a), zmin(a))
        bbr = (-min(p.x for p in b), -max(p.x for p in b), max(p.y for p in b), min(p.y for p in b), zmax(b), zmin(b))
        worst = max(worst, max(abs(u - v) for u, v in zip(bbl, bbr)))
    chk("symmetry_L_R", worst, 0.0, tol=0.5, what="grootste verschil bounding box links vs gespiegeld rechts")

    # --- rapport ---------------------------------------------------------------------------
    out.mkdir(parents=True, exist_ok=True)
    counts = {s: sum(c["status"] == s for c in checks) for s in ("PASS", "WARNING", "FAIL", "INFO")}
    report = {"character": name, "validator_version": VALIDATOR_VERSION, "tolerance_mm_default": tol_mm,
              "spec_version": spec["spec_version"], "spec_sha256": S.spec_sha256(name),
              "style_version": scene.get("mm_style_version"), "builder_version": scene.get("mm_builder_version"),
              "result": "FAIL" if counts["FAIL"] else "PASS", "counts": counts, "checks": checks}
    (out / f"{name}_geometry_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n",
                                                      encoding="utf-8")
    lines = [f"# Geometrie-validatie blockout: {name}", "",
             f"- Resultaat: **{report['result']}** · PASS {counts['PASS']} · WARNING {counts['WARNING']} · FAIL {counts['FAIL']} · INFO {counts['INFO']}",
             f"- Spec v{spec['spec_version']} · style v{report['style_version']} · builder v{report['builder_version']} "
             f"· standaardtolerantie {tol_mm} mm", "",
             "| Status | Check | Gemeten | Spec | Δ mm | Tol mm | Omschrijving |", "|---|---|---|---|---|---|---|"]
    order = {"FAIL": 0, "WARNING": 1, "INFO": 2, "PASS": 3}
    for c in sorted(checks, key=lambda c: order[c["status"]]):
        lines.append(f"| {c['status']} | `{c['id']}` | {c['measured_m']} | {'' if c['expected_m'] is None else c['expected_m']} "
                     f"| {'' if c['delta_mm'] is None else c['delta_mm']} | {'' if c['tol_mm'] is None else c['tol_mm']} "
                     f"| {c['what']}{' — ' + c['note'] if c['note'] else ''} |")
    (out / f"{name}_geometry_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # --- gemeten landmarks -> template-pixels (invoer voor de turnaround-validator) ------------
    meas = {
        "floor": zmin(allp), "ankle": loc("ANKLE_L").z, "knee": loc("KNEE_L").z, "crotch": zmin(torso),
        "wrist": loc("WRIST_L").z, "elbow": loc("ELBOW_L").z, "shoulder_line": zmax(delt), "chin": zmin(head),
        "eye_line": loc("EYE_L").z, "nose_tip": tip.z, "mouth_line": (zmax(mouth) + zmin(mouth)) / 2,
        "skull_top": zmax(head), "hair_top": zmax(hair),
        "ear_top": zmax(g.pts("ear_L")), "ear_bottom": zmin(g.pts("ear_L")),
    }
    lmj = {"character": name, "spec_version": spec["spec_version"],
           "note": "GEMETEN op de blockout-mesh (validate_mahir_geometry.py), omgerekend naar template-pixels. "
                   "Orthografische camera's zonder tilt: dezelfde y in elke view.",
           "sets": {}}
    for set_name in S.SETS:
        gg = S.geometry(spec, set_name)
        anchor_z = 0.0 if set_name == "body" else lm["chin"]
        lmj["sets"][set_name] = {}
        for view in S.VIEWS:
            keys = S.REQUIRED_LANDMARKS[set_name][view] + S.OPTIONAL_LANDMARKS[set_name][view]
            lmj["sets"][set_name][view] = {
                "file": S.image_name(name, set_name, view),
                "landmarks_y_px": {k: round(gg.anchor_y - (meas[k] - anchor_z) * 1000 * gg.px_per_mm, 1) for k in keys}}
    (out / f"{name}_landmarks_measured.json").write_text(json.dumps(lmj, indent=2) + "\n", encoding="utf-8")
    print(f"GEOMETRY_RESULT {report['result']} {counts}")
    for c in checks:
        if c["status"] in ("FAIL", "WARNING"):
            print(f"  {c['status']} {c['id']}: gemeten {c['measured_m']} spec {c['expected_m']} delta {c['delta_mm']} mm")
    sys.exit(1 if counts["FAIL"] else 0)


if __name__ == "__main__":
    main()
