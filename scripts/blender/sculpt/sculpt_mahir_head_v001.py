"""Mahir sculpt v001: procedurele, reproduceerbare sculpt-pass van het hoofd (gezicht, ogen, neus, mond, oren, haar).

Gebruik (Blender 4.2 LTS):
  blender -b --factory-startup -P scripts/blender/sculpt/sculpt_mahir_head_v001.py -- [--pass 1|2|3] [--out X.blend]

Werkwijze (geen handmatige sculpt, maar een gescripte sculpt-pass op de technische base mesh v003.5):
  - de base mesh v003.5 wordt exact opnieuw opgebouwd met de blockout-builder; alleen de STIJL wordt per pass
    overschreven (characters/mahir/model/sculpt/v001/mahir_sculpt_v001.yaml). Spec v1.5.0 blijft onaangeroerd.
  - PASS 1  grote volumes: hoofd + nek + oogleden (+ neus, lippen) worden via een voxel-remesh één huid; zacht
            gemaakt; per oog wordt de ZICHTBARE opening (spec 0.74E) uit de huid gesneden in het eigen oogframe.
  - PASS 2  identiteit: neusvleugels/brug, lippen + mondlijn, donkere wimperlijn, organische oren (helix,
            antihelix, concha, tragus, lel) op 78 mm en de gekozen hoogte binnen de voorlopige spec-range.
  - PASS 3  haar: minder, dikkere clumps, samengesmolten tot één massa; drie aparte diagonale voorlokken;
            opnieuw gepind op haartop en de gekozen haarbreedte.
Het lichaam (romp, armen, benen, schoenen) wordt niet gesculpt en niet in het sculpt-bestand opgenomen.
"""

from __future__ import annotations

import copy
import hashlib
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import blockout_builder as BB  # noqa: E402

S = BB.S
yaml = BB.yaml
RAD = math.radians
NAME = "mahir"
SCULPT_SCRIPT_VERSION = "1.0.0"
SCULPT_DIR = S.REPO_ROOT / "characters" / NAME / "model" / "sculpt" / "v001"
CFG_PATH = SCULPT_DIR / "mahir_sculpt_v001.yaml"


# ----------------------------------------------------------------------------- helpers
def deep_merge(base: dict, over: dict) -> dict:
    out = copy.deepcopy(base)
    for k, v in (over or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = deep_merge(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out


def ctx(ob, extra=None):
    sel = [ob] + list(extra or [])
    return bpy.context.temp_override(object=ob, active_object=ob, selected_objects=sel,
                                     selected_editable_objects=sel)


def apply_mod(ob, mod):
    with ctx(ob):
        bpy.ops.object.modifier_apply(modifier=mod.name)


def apply_all_mods(ob):
    for m in list(ob.modifiers):
        apply_mod(ob, m)


def join(objs, name):
    main = objs[0]
    for o in objs:
        apply_all_mods(o)
    with ctx(main, objs[1:]):
        bpy.ops.object.join()
    main.name = name
    main.data.name = name
    return main


def remesh(ob, voxel_mm):
    m = ob.modifiers.new("remesh", "REMESH")
    m.mode = "VOXEL"
    m.voxel_size = voxel_mm / 1000.0
    m.adaptivity = 0.0
    m.use_smooth_shade = True
    apply_mod(ob, m)


def smooth(ob, factor, iterations):
    if iterations <= 0:
        return
    m = ob.modifiers.new("smooth", "SMOOTH")
    m.factor = factor
    m.iterations = iterations
    apply_mod(ob, m)


def boolean(ob, cutter, op="DIFFERENCE"):
    m = ob.modifiers.new("bool", "BOOLEAN")
    m.operation = op
    m.solver = "EXACT"
    m.object = cutter
    apply_mod(ob, m)


def set_material(ob, mat):
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    for p in ob.data.polygons:
        p.material_index = 0
        p.use_smooth = True


def world_verts(ob):
    return [ob.matrix_world @ v.co for v in ob.data.vertices]


def delete(ob):
    bpy.data.objects.remove(ob, do_unlink=True)


def bm_to_obj(bo, name, bm, mat, coll, part):
    return bo.sc.obj_from_bm(name, bm, mat, coll, part)


# ----------------------------------------------------------------------------- sculpt
class Sculpt:
    def __init__(self, upto: int):
        self.upto = upto
        self.cfg = yaml.safe_load(CFG_PATH.read_text(encoding="utf-8"))
        base = yaml.safe_load(BB.style_path(NAME).read_text(encoding="utf-8"))
        assert base["style_version"] == self.cfg["base_style_version"], "base mesh-stijl is niet v3.5.0"
        style = base
        for p in range(1, upto + 1):
            style = deep_merge(style, self.cfg[f"pass{p}"].get("style_override", {}))
        self.style = style
        self.log: list[str] = []

    # ---- 0. base mesh -----------------------------------------------------------------------
    def build_base(self):
        BB.reset_scene()
        self.bo = BB.Blockout(NAME, self.style).build()
        bo = self.bo
        self.P = bo.sc.prefix
        # alleen hoofd + nek: het lichaam valt buiten deze fase en wordt niet meegenomen
        for key in ("BODY", "ARMS", "LEGS", "SHOES"):
            for ob in list(bo.sc.colls[key].objects):
                if ob.name != f"{self.P}_NECK":
                    delete(ob)
        # landmarks van het lichaam die niet bij het hoofd horen blijven (verborgen) staan als referentie
        self.spec, self.H, self.E = bo.spec, bo.H, bo.E

    def obj(self, key):
        return bpy.data.objects[f"{self.P}_{key}"]

    # ---- eye frame -----------------------------------------------------------------------------
    def eye_frame(self, side):
        eo = self.obj(f"EYE_{side}")
        C = eo.matrix_world.translation.copy()
        R = Matrix.Rotation(eo["mm_eye_yaw"], 3, "Z")
        k = eo["mm_eye_xscale"]
        return C, R, k

    def eye_to_world(self, side, p):
        C, R, k = self.eye_frame(side)
        q = R @ Vector(p)
        return C + Vector((q.x * k, q.y, q.z))

    def lid_edge(self, side, xl, upper):
        """Lidrand in het lokale oogframe (identiek aan de builder, spec v1.5.0)."""
        st, H, E = self.style["head"], self.H, self.E
        sgn = 1 if side == "L" else -1
        half_open = self.spec["eyes"]["opening_height"]["E"] * E / 2
        lid = st["lids"]
        c_in, c_out = lid["canthus_inner_H"] * H, lid["canthus_outer_H"] * H
        q = min(1.0, abs(xl) / (E / 2))
        cz = c_out if (xl * sgn) > 0 else c_in
        base = half_open if upper else -half_open
        return base + (cz - base) * q ** lid["edge_power"]

    # ---- PASS 1 ------------------------------------------------------------------------------
    def pre_union_metrics(self):
        """Maten die na het samensmelten niet meer los te meten zijn (neusbreedte, gezichtsvlak bij de neus)."""
        nose = world_verts(self.obj("NOSE"))
        head = world_verts(self.obj("HEAD"))
        tip = min(nose, key=lambda p: p.y)
        face_front = min((p.y for p in head if abs(p.x) < 0.004 and abs(p.z - tip.z) < 0.006), default=tip.y)
        self.pre = {"nose_width": max(p.x for p in nose) - min(p.x for p in nose),
                    "face_front_y_at_nose": face_front, "nose_tip_y": tip.y, "nose_tip_z": tip.z}

    def add_lips(self):
        c = self.cfg["pass2"]["lips"]
        bo, sp = self.bo, self.spec
        mw = sp["mouth"]["width_rest"]["m"]
        z_m = bo.lm["mouth_line"]
        fy = bo.face_y(0, bo.t_of_z(z_m))
        up, lo = c["upper"], c["lower"]
        mm = 0.001
        parts = []
        for key, d, dz in (("LIP_UPPER", up, up["above_mm"] * mm), ("LIP_LOWER", lo, -lo["below_mm"] * mm)):
            radii = (d["width_mw"] * mw / 2, d["depth_mm"] * mm, d["height_mm"] * mm)
            cy = fy + d["depth_mm"] * mm - d["forward_mm"] * mm
            ob = bm_to_obj(bo, key, BB.bm_ellipsoid((0, cy, z_m + dz), radii, None, 48, 24),
                           bo.m["skin"], "FACE", key.lower())
            parts.append(ob)
        return parts

    def build_skin(self):
        c1 = self.cfg["pass1"]
        self.pre_union_metrics()
        parts = [self.obj(k) for k in ("HEAD", "NECK", "NOSE", "LID_UPPER_L", "LID_LOWER_L",
                                       "LID_UPPER_R", "LID_LOWER_R")]
        if self.upto >= 2:
            parts += self.add_lips()
        for key in ("HEAD", "NECK"):
            m = self.obj(key).modifiers.new("sub", "SUBSURF")
            m.levels = c1["skin"].get("pre_subdiv", 0)
            apply_mod(self.obj(key), m)
        skin = join(parts, f"{self.P}_SKIN")
        skin["mm_part"] = "head_skin"
        sk = c1["skin"]
        remesh(skin, sk["voxel_mm"])
        smooth(skin, sk["smooth"]["factor"], sk["smooth"]["iterations"])
        self.cut_apertures(skin)
        remesh(skin, sk["post_cut_voxel_mm"])
        smooth(skin, sk["post_cut_smooth"]["factor"], sk["post_cut_smooth"]["iterations"])
        set_material(skin, self.bo.m["skin"])
        for k, v in self.pre.items():
            skin[f"mm_pre_union_{k}"] = v
        self.skin = skin
        self.log.append(f"skin: {len(skin.data.polygons)} faces")

    def aperture_bm(self, side):
        ap = self.cfg["pass1"]["aperture"]
        E = self.E
        ed = self.style["head"]["eye_depth_H"] * self.H
        in_up = ap.get("inset_upper_mm", 0.0) / 1000.0
        in_lo = ap.get("inset_lower_mm", 0.0) / 1000.0
        N = 40
        prof = []
        for i in range(N + 1):                       # bovenrand van binnen naar buiten (lokaal -x -> +x)
            xl = -E / 2 * math.cos(math.pi * i / N)
            prof.append((xl, self.lid_edge(side, xl, True) - in_up))
        for i in range(N - 1, 0, -1):                # onderrand terug
            xl = -E / 2 * math.cos(math.pi * i / N)
            prof.append((xl, self.lid_edge(side, xl, False) + in_lo))
        bm = bmesh.new()
        loops = []
        for depth, sc in ap["loops"]:
            ring = []
            for xl, z in prof:
                ring.append(bm.verts.new(self.eye_to_world(side, (xl * sc, depth * ed, z * sc))))
            loops.append(ring)
        n = len(prof)
        for a, b in zip(loops[:-1], loops[1:]):
            for j in range(n):
                bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))
        bm.faces.new(loops[0])
        bm.faces.new(list(reversed(loops[-1])))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return bm

    def cut_apertures(self, skin):
        cutters = []
        for side in ("L", "R"):
            me = bpy.data.meshes.new(f"CUT_{side}")
            self.aperture_bm(side).to_mesh(me)
            ob = bpy.data.objects.new(f"CUT_{side}", me)
            bpy.context.scene.collection.objects.link(ob)
            cutters.append(ob)
        cut = join(cutters, "CUT_EYES")
        boolean(skin, cut)
        delete(cut)

    # ---- PASS 2 ------------------------------------------------------------------------------
    def build_lash_lines(self):
        c = self.cfg["pass2"]["lash_line"]
        E, H = self.E, self.H
        ed = self.style["head"]["eye_depth_H"] * H
        half_ball = self.style["head"]["eyeball_height_E"] * E / 2
        mat = self.bo.sc.material("LASH", c["color"], 0.45)
        mm = 0.001
        bvh = BVHTree.FromObject(self.skin, bpy.context.evaluated_depsgraph_get())
        for side in ("L", "R"):
            sgn = 1 if side == "L" else -1
            pts, radii = [], []
            N = 25
            for i in range(N):
                u = -0.5 + i / (N - 1)                # -0.5 binnen, +0.5 buiten (in wereldrichting)
                xl = sgn * u * E * c["span"]
                z = self.lid_edge(side, xl, True) - c["drop_mm"] * mm
                q = 1 - (xl / (E / 2)) ** 2 - (z / half_ball) ** 2
                y = -ed * math.sqrt(max(0.0, q))
                # voorkant van de lidrand: huid net boven de rand, van voren (lokale -y) geraakt
                o = self.eye_to_world(side, (xl, -0.08, z + c["drop_mm"] * mm + c["rim_probe_mm"] * mm))
                d = self.eye_to_world(side, (xl, 1.0, z + c["drop_mm"] * mm + c["rim_probe_mm"] * mm)) - o
                hit = bvh.ray_cast(o, d.normalized())
                if hit[0] is not None:
                    C0, R0, k0 = self.eye_frame(side)
                    qh = R0.inverted() @ Vector(((hit[0].x - C0.x) / k0, hit[0].y - C0.y, hit[0].z - C0.z))
                    y = min(y, qh.y + c["rim_back_mm"] * mm)
                r = c["radius_end_mm"] * mm + (c["radius_mid_mm"] - c["radius_end_mm"]) * mm * \
                    (1 - (2 * abs(u)) ** 2.2) ** 0.8
                # buitenkant iets voller (hero: dikke bovenwimperlijn, accent naar buiten)
                r *= 1.0 + 0.25 * max(0.0, u)
                pts.append((xl, min(y, -0.004), z))
                radii.append(r)
            fx, fz = c["outer_flick_mm"]
            last = Vector(pts[-1])
            pts.append((last.x + sgn * fx * mm, last.y + 0.6 * mm, last.z + fz * mm))
            radii.append(c["radius_end_mm"] * mm * 1.2)
            wp = [self.eye_to_world(side, p) for p in pts]
            bm = BB.bm_tube_var(wp, radii, seg=12)
            bm_to_obj(self.bo, f"LASH_LINE_{side}", bm, mat, "FACE", f"lash_line_{side}")

    def rebuild_irises(self):
        """Iris, limbusring en pupil als dunne kap die de bolling van de oogbol volgt (geen platte schijf).
        Irisdiameter 0.68E en pupil uit de spec blijven exact; alleen de vorm verandert."""
        c = self.cfg["pass2"]["iris"]
        E, H, sp = self.E, self.H, self.spec
        ed = self.style["head"]["eye_depth_H"] * H
        hb = self.style["head"]["eyeball_height_E"] * E / 2
        ir = sp["eyes"]["iris_diameter"]["E"] * E / 2
        pr = ir * sp["eyes"]["pupil_diameter"]["iris"]
        mm = 0.001
        limbus = self.bo.sc.material("IRIS_LIMBUS", c["limbus_color"], 0.3)

        def cap(side, r0, r1, off):
            bm = bmesh.new()
            nr, nt = 16, 96
            rows = []
            for i in range(nr + 1):
                r = r0 + (r1 - r0) * i / nr
                row = []
                for j in range(nt):
                    th = 2 * math.pi * j / nt
                    x, z = r * math.cos(th), r * math.sin(th)
                    q = max(0.0, 1 - (x / (E / 2)) ** 2 - (z / hb) ** 2)
                    y = -(ed + off) * math.sqrt(q)
                    row.append(bm.verts.new(self.eye_to_world(side, (x, y, z))))
                rows.append(row)
            for a, b in zip(rows[:-1], rows[1:]):
                for j in range(nt):
                    bm.faces.new((a[j], b[j], b[(j + 1) % nt], a[(j + 1) % nt]))
            if r0 == 0:
                bmesh.ops.remove_doubles(bm, verts=rows[0], dist=1e-7)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            return bm
        for side in ("L", "R"):
            delete(self.obj(f"IRIS_{side}"))
            delete(self.obj(f"PUPIL_{side}"))
            bm_to_obj(self.bo, f"IRIS_{side}", cap(side, 0.0, ir * c["limbus_start"], c["iris_offset_mm"] * mm),
                      self.bo.m["iris"], "FACE", f"iris_{side}")
            bm_to_obj(self.bo, f"IRIS_LIMBUS_{side}", cap(side, ir * c["limbus_start"] * 0.98, ir,
                                                          c["iris_offset_mm"] * mm), limbus, "FACE", f"iris_{side}")
            bm_to_obj(self.bo, f"PUPIL_{side}", cap(side, 0.0, pr, c["pupil_offset_mm"] * mm),
                      self.bo.m["pupil"], "FACE", f"pupil_{side}")

    def flatten_brows(self):
        k = self.cfg["pass2"]["brows"]["depth_scale"]
        bo = self.bo
        for side in ("L", "R"):
            ob = self.obj(f"BROW_{side}")
            for v in ob.data.vertices:
                p = ob.matrix_world @ v.co
                fy = bo.face_y(abs(p.x), bo.t_of_z(p.z))
                v.co.y = fy + (p.y - fy) * k - ob.matrix_world.translation.y
            ob.data.update()

    def rebuild_mouth(self):
        """Mondlijn in de plooi tussen de lippen; breedte exact de spec-breedte."""
        bo, sp, st = self.bo, self.spec, self.style["head"]
        delete(self.obj("MOUTH"))
        mw = sp["mouth"]["width_rest"]["m"]
        z_m = bo.lm["mouth_line"]
        mr = st["mouth_radius_H"] * self.H
        lift = st["mouth_corner_lift_H"] * self.H
        bvh = BVHTree.FromObject(self.skin, bpy.context.evaluated_depsgraph_get())
        pts = []
        for i in range(25):
            x = mw * (-0.5 + i / 24)
            z = z_m + lift * (2 * x / mw) ** 4
            hit = bvh.ray_cast(Vector((x, -1.0, z)), Vector((0, 1, 0)))
            y = hit[0].y if hit[0] is not None else bo.face_y(abs(x), bo.t_of_z(z))
            pts.append((x, y + mr * 0.25, z))
        bm = BB.bm_tube_var(pts, [mr * (0.55 + 0.45 * (1 - (2 * (i / 24) - 1) ** 2)) for i in range(25)], seg=12)
        xs = [v.co.x for v in bm.verts]
        k = (mw / 2) / max(abs(x) for x in xs)
        for v in bm.verts:
            v.co.x *= k
        mat = bo.sc.material("MOUTH_LINE", "#7A3B2E", 0.5)
        bm_to_obj(bo, "MOUTH", bm, mat, "FACE", "mouth")

    def build_ears(self):
        c = self.cfg["pass2"]["ears"]
        bo, sp, H = self.bo, self.spec, self.H
        for side in ("L", "R"):
            for key in (f"EAR_{side}", f"EAR_ROOT_{side}"):
                delete(self.obj(key))
        mm = 0.001
        height = sp["ears"]["height"]["m"]
        outer = sp["head"]["width_with_ears"]["H"] * H / 2
        ang = RAD(float(str(sp["ears"]["angle_from_head"]).replace("deg", "")))
        rng = S.ear_placement_m(sp)["range"]
        bottom = c["bottom_above_chin_m"]
        assert rng["bottom"][0] <= bottom <= rng["bottom"][1], "oor-onderkant buiten de voorlopige spec-range"
        assert rng["top"][0] <= bottom + height <= rng["top"][1] + 1e-9, "oor-bovenkant buiten de voorlopige range"
        z0 = bo.chin + bottom
        pl, hx, ah, lb, tg = (c[k] for k in ("plate", "helix", "antihelix", "lobe", "tragus"))
        for side, sgn in (("L", 1), ("R", -1)):
            w_ax = Vector((sgn * math.cos(ang), -math.sin(ang), 0))     # buitenkant van de oorschelp
            u_ax = Vector((sgn * math.sin(ang), math.cos(ang), 0))      # naar achteren (en naar buiten)
            v_ax = Vector((0, 0, 1))

            def W(u, v, w):
                return u_ax * (u * mm) + v_ax * (v * mm) + w_ax * (w * mm)
            M = Matrix((u_ax, v_ax, w_ax)).transposed()                # lokaal (u, v, w) -> wereld
            parts = []
            # oorschelp (plaat), bovenaan iets breder, naar de lel smaller
            bm = BB.bm_ellipsoid((0, 0, 0), (pl["half_width_mm"] * mm, pl["half_height_mm"] * mm,
                                             pl["half_thick_mm"] * mm), None, 48, 32)
            for vv in bm.verts:
                vv.co.x *= pl["top_widen"] if vv.co.y > 0 else pl["bottom_narrow"] + (1 - pl["bottom_narrow"]) * \
                    max(0.0, 1 + vv.co.y / (pl["half_height_mm"] * mm))
            bmesh.ops.transform(bm, matrix=M.to_4x4(), verts=bm.verts)
            parts.append(bm)

            def arc(a_u, a_v, th0, th1, r0, r1, lift, cu=0.0, cv=0.0, n=40):
                pts, rr = [], []
                for i in range(n):
                    s = i / (n - 1)
                    th = RAD(th0 + (th1 - th0) * s)
                    pts.append(W(cu + a_u * math.cos(th), cv + a_v * math.sin(th), lift))
                    rr.append((r0 + (r1 - r0) * min(1.0, s * 3)) * mm)
                return BB.bm_tube_var(pts, rr, seg=16)
            # helix: rand van voor-boven, over de top, langs de achterkant naar de lel (u>0 = achter)
            parts.append(arc(hx["a_u_mm"], hx["a_v_mm"], hx["theta"][0], hx["theta"][1], hx["front_radius_mm"],
                             hx["radius_mm"], hx["lift_mm"]))
            parts.append(arc(ah["a_u_mm"], ah["a_v_mm"], ah["theta"][0], ah["theta"][1], ah["radius_mm"] * 0.7,
                             ah["radius_mm"], ah["lift_mm"], ah["center_u_mm"], ah["center_v_mm"], 30))
            for d in (lb, tg):
                bm = BB.bm_ellipsoid((0, 0, 0), [r * mm for r in d["radii_mm"]], None, 32, 16)
                bmesh.ops.transform(bm, matrix=M.to_4x4(), verts=bm.verts)
                bmesh.ops.translate(bm, verts=bm.verts, vec=W(d["u_mm"], d["v_mm"], d.get("lift_mm", 0.0)))
                parts.append(bm)
            # oorwortel: verticale web langs de voorrand van de oorschelp, tot in de schedel (geen steel/paddenstoel)
            rt = c["root"]
            ctr = W(rt["u_mm"], rt["v_mm"], rt["w_mm"]) + Vector((-sgn * rt["inward_mm"] * mm, 0, 0))
            parts.append(BB.bm_ellipsoid(ctr, [r * mm for r in rt["radii_mm"]], None, 32, 24))
            me_tmp = bpy.data.meshes.new("tmp_ear")
            merged = bmesh.new()
            for b in parts:
                b.to_mesh(me_tmp)
                merged.from_mesh(me_tmp)
                b.free()
            bpy.data.meshes.remove(me_tmp)
            ear = bm_to_obj(bo, f"EAR_{side}", merged, bo.m["skin"], "FACE", f"ear_{side}")
            remesh(ear, c["voxel_mm"])
            # concha + cymba: komvormen in de oorschelp (de antihelix blijft ertussen staan)
            for key in ("concha", "cymba"):
                co = c[key]
                cb = BB.bm_ellipsoid((0, 0, 0), [r * mm for r in co["radii_mm"]], None, 40, 20)
                bmesh.ops.transform(cb, matrix=M.to_4x4(), verts=cb.verts)
                bmesh.ops.translate(cb, verts=cb.verts, vec=W(co["u_mm"], co["v_mm"], co["lift_mm"]))
                me = bpy.data.meshes.new("CONCHA")
                cb.to_mesh(me)
                cob = bpy.data.objects.new("CONCHA", me)
                bpy.context.scene.collection.objects.link(cob)
                boolean(ear, cob)
                delete(cob)
            remesh(ear, c["voxel_mm"])
            smooth(ear, c["smooth"]["factor"], c["smooth"]["iterations"])
            set_material(ear, bo.m["skin"])
            # pins: hoogte exact 78 mm, onderkant op de gekozen hoogte, buitenkant op width_with_ears/2
            vs = ear.data.vertices
            zlo, zhi = min(v.co.z for v in vs), max(v.co.z for v in vs)
            kz = height / (zhi - zlo)
            ymid = (min(v.co.y for v in vs) + max(v.co.y for v in vs)) / 2
            xo = max(v.co.x * sgn for v in vs)
            for v in vs:
                v.co.z = z0 + (v.co.z - zlo) * kz
                v.co.x += sgn * (outer - xo)
                v.co.y += c["y_H"] * H - ymid
            ear.data.update()
            ear["mm_ear_bottom_above_chin_m"] = bottom
        self.log.append(f"ears: bottom {bottom} m, top {bottom + height:.3f} m boven de kin")

    # ---- PASS 3 ------------------------------------------------------------------------------
    def build_hair_mass(self):
        c = self.cfg["pass3"]["mass"]
        bo, sp, H = self.bo, self.spec, self.H
        hair_objs = [o for o in bo.sc.colls["HAIR"].objects if o.type == "MESH"]
        fore = [o for o in hair_objs if o["mm_part"] == "hair_forelock"]
        mass = [o for o in hair_objs if o not in fore]
        hm = join(mass, f"{self.P}_HAIR_MASS")
        hm["mm_part"] = "hair_mass"
        remesh(hm, c["voxel_mm"])
        smooth(hm, c["smooth"]["factor"], c["smooth"]["iterations"])
        for f in fore:
            m = f.modifiers.new("sub", "SUBSURF")
            m.levels = c["forelock_subdiv"]
            apply_mod(f, m)
        self.pin_hair([hm] + fore)
        for o in [hm] + fore:
            set_material(o, bo.m["hair"])

    def pin_hair(self, objs):
        """Na het samensmelten: haartop exact de spec, haarbreedte exact de gekozen waarde (binnen de range)."""
        bo, sp, H = self.bo, self.spec, self.H
        hair_top = bo.lm["hair_top"]
        skull_top = bo.lm["skull_top"]
        lo, hi = S.hair_width_m(sp)
        target = lo + self.style["hair"]["width_in_range"] * (hi - lo)
        allv = [v for o in objs for v in o.data.vertices]
        zmax = max(v.co.z for v in allv)
        g = (hair_top - skull_top) / (zmax - skull_top)
        hh = bo.head_half
        xp = max(v.co.x for v in allv)
        xn = -min(v.co.x for v in allv)
        fp = (target / 2 - hh) / (xp - hh)
        fn = (target / 2 - hh) / (xn - hh)
        for o in objs:
            for v in o.data.vertices:
                if v.co.z > skull_top:
                    v.co.z = skull_top + (v.co.z - skull_top) * g
                if v.co.x > hh:
                    v.co.x = hh + (v.co.x - hh) * fp
                elif v.co.x < -hh:
                    v.co.x = -hh - (-v.co.x - hh) * fn
            o.data.update()
        self.hair_width = target
        self.log.append(f"hair: breedte {target:.3f} m, top {hair_top} m (correcties z {g:.4f}, x+ {fp:.4f}, x- {fn:.4f})")

    # ---- opslag -------------------------------------------------------------------------------
    def reduce_density(self):
        """Dichte remesh-meshes verlichten (collapse-decimate) voor een hanteerbaar .blend in git.
        Gebeurt vóór de validatie: alle gerapporteerde maten gelden voor de opgeslagen mesh."""
        d = self.cfg.get("storage", {}).get("decimate", {})
        for ob in list(bpy.data.objects):
            if ob.type != "MESH" or "mm_part" not in ob:
                continue
            part = ob["mm_part"]
            key = "skin" if part == "head_skin" else "hair" if part == "hair_mass" else \
                "ears" if part in ("ear_L", "ear_R") and self.upto >= 2 else None   # alleen de remesh-oren
            if key and d.get(key, 1.0) < 1.0:
                n0 = len(ob.data.polygons)
                m = ob.modifiers.new("dec", "DECIMATE")
                m.decimate_type = "COLLAPSE"
                m.ratio = d[key]
                m.use_symmetry = False
                apply_mod(ob, m)
                self.log.append(f"decimate {ob.name}: {n0} -> {len(ob.data.polygons)} faces")

    # ---- run --------------------------------------------------------------------------------
    def run(self):
        self.build_base()
        self.build_skin()
        if self.upto >= 2:
            self.build_lash_lines()
            self.rebuild_irises()
            self.flatten_brows()
            self.rebuild_mouth()
            self.build_ears()
        if self.upto >= 3:
            self.build_hair_mass()
        self.reduce_density()
        scn = bpy.context.scene
        scn["mm_sculpt_version"] = self.cfg["sculpt_version"]
        scn["mm_sculpt_pass"] = self.upto
        scn["mm_sculpt_script_version"] = SCULPT_SCRIPT_VERSION
        scn["mm_sculpt_cfg_sha256"] = hashlib.sha256(CFG_PATH.read_bytes()).hexdigest()
        scn["mm_sculpt_base_mesh"] = self.cfg["base_mesh"]
        scn["mm_ear_bottom_above_chin_m"] = self.cfg["pass2"]["ears"]["bottom_above_chin_m"]
        lo, hi = S.hair_width_m(self.spec)
        scn["mm_hair_width_m"] = lo + self.style["hair"]["width_in_range"] * (hi - lo)
        for line in self.log:
            print("SCULPT", line)
        return self


def main():
    args = BB.script_args()
    upto = int(args[args.index("--pass") + 1]) if "--pass" in args else 3
    out = Path(args[args.index("--out") + 1]) if "--out" in args else SCULPT_DIR / "mahir_sculpt_head_v001.blend"
    Sculpt(upto).run()
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0      # geen .blend1-backups
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    print(f"SCULPT_SAVED {out}")


if __name__ == "__main__":
    main()
