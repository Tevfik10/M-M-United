"""Mahir head v002: art-directed pass (Fase 2B.2) op de sculpt v001-startbasis.

Gebruik:
  blender -b characters/mahir/model/sculpt/v001/mahir_sculpt_head_v001.blend \
      -P scripts/blender/sculpt/art_direct_mahir_head_v002.py -- [--out X.blend] [--only ears,hair,eyes,brows,nose,mouth]

Geen generator: alle vormen komen uit characters/mahir/model/sculpt/v002_art_directed/mahir_head_v002_art.yaml,
waarin elke contour, elk controlepunt en elke sculpt-stroke met de hand is geplaatst en per iteratie naast de hero
is beoordeeld. Het script voert die keuzes uit met gewone Blender-technieken:
  - oren: handgetekende C-contour, gelofte oorschelp (voor-/achterkant), remesh + smooth, oorwortel in de schedel;
  - haar: 14 losse clumps langs handgeplaatste paden op het hoofdoppervlak, plus een dunne haarkap eronder;
  - huid: sculpt-strokes (inflate/crease langs een pad, met falloff) voor lidplooi, oogleden, lippen, mondhoeken,
    en een gemaskeerde smooth rond de neus;
  - ogen: corneabolling; wenkbrauwen: tapse uiteinden.
Gelockte maten blijven bewaakt door validate_mahir_sculpt_head.py.
"""

from __future__ import annotations

import hashlib
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import blockout_builder as BB  # noqa: E402
import sculpt_mahir_head_v001 as SV1  # noqa: E402

S = BB.S
yaml = BB.yaml
RAD = math.radians
ART_DIR = S.REPO_ROOT / "characters" / "mahir" / "model" / "sculpt" / "v002_art_directed"
ART_PATH = ART_DIR / "mahir_head_v002_art.yaml"
SCRIPT_VERSION = "2.0.0"
mm = 0.001


def interp(table, x):
    for (x0, y0), (x1, y1) in zip(table[:-1], table[1:]):
        if x0 <= x <= x1:
            k = (x - x0) / (x1 - x0) if x1 > x0 else 0.0
            return y0 + (y1 - y0) * k
    return table[0][1] if x < table[0][0] else table[-1][1]


def smoothstep(a, b, x):
    q = min(1.0, max(0.0, (x - a) / (b - a)))
    return q * q * (3 - 2 * q)


def catmull(pts, n):
    """Catmull-Rom door alle punten (eindpunten gespiegeld); n samples."""
    P = [pts[0] * 2 - pts[1]] + list(pts) + [pts[-1] * 2 - pts[-2]]
    segs = len(pts) - 1
    out = []
    for i in range(n):
        s = i / (n - 1) * segs
        k = min(int(s), segs - 1)
        t = s - k
        p0, p1, p2, p3 = P[k], P[k + 1], P[k + 2], P[k + 3]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                          + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return out


def mesh_obj(name, bm, mat, part, coll=None):
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    ob["mm_part"] = part
    return ob


class Art:
    def __init__(self):
        self.a = yaml.safe_load(ART_PATH.read_text(encoding="utf-8"))
        self.sv = SV1.Sculpt(3)                       # alleen stijl/spec + oogframe-hulpfuncties (bouwt niets)
        self.spec = S.load_spec("mahir")
        self.sv.spec, self.sv.H, self.sv.E, self.sv.P = self.spec, self.spec["units"]["H_m"], \
            self.spec["units"]["E_m"], "MAHIR"
        self.H, self.E = self.sv.H, self.sv.E
        self.lm = self.spec["body"]["landmarks_from_floor_m"]
        self.skin = bpy.data.objects["MAHIR_SKIN"]
        self.sv.skin = self.skin
        self.c = Vector(self.a["head_center_m"])
        self.log = []

    def mat(self, key):
        return bpy.data.materials[f"MAT_MAHIR_{key}"]

    def coll(self, key):
        return bpy.data.collections[f"MAHIR_{key}"]

    def bvh(self):
        return BVHTree.FromObject(self.skin, bpy.context.evaluated_depsgraph_get())

    # ---- hoofdoppervlak in bolcoördinaten ----------------------------------------------------
    def surf(self, bvh, az, el, lift_mm=0.0):
        d = Vector((math.sin(RAD(az)) * math.cos(RAD(el)), -math.cos(RAD(az)) * math.cos(RAD(el)), math.sin(RAD(el))))
        hit = bvh.ray_cast(self.c + d * 0.5, -d)
        p = hit[0] if hit[0] is not None else self.c + d * 0.11
        return p + d * lift_mm * mm, d

    # ---- sculpt-strokes op de huid -------------------------------------------------------------
    def stroke(self, pts, radius_mm, amount_mm, taper=True):
        """Inflate (+) of crease (-) langs een pad over de huid; zachte falloff, max-waarde per vertex."""
        me = self.skin.data
        if not hasattr(self, "_kd") or self._kd_n != len(me.vertices):
            self._kd = KDTree(len(me.vertices))
            for i, v in enumerate(me.vertices):
                self._kd.insert(v.co, i)
            self._kd.balance()
            self._kd_n = len(me.vertices)
        r = radius_mm * mm
        dense = []
        for p0, p1 in zip(pts[:-1], pts[1:]):
            n = max(1, int((p1 - p0).length / (r / 4)))
            dense += [p0.lerp(p1, i / n) for i in range(n)]
        dense.append(pts[-1])
        disp = {}
        for i, p in enumerate(dense):
            s = i / max(1, len(dense) - 1)
            a = amount_mm * mm * (math.sin(math.pi * s) ** 0.6 if taper else 1.0)
            for _, idx, d in self._kd.find_range(p, r):
                w = (1 - (d / r) ** 2) ** 2
                if abs(a * w) > abs(disp.get(idx, 0.0)):
                    disp[idx] = a * w
        for idx, dv in disp.items():
            v = me.vertices[idx]
            v.co += v.normal * dv
        me.update()

    def eye_surface_path(self, bvh, side, dz_mm, span, n=21, upper=True):
        pts = []
        E = self.E
        for i in range(n):
            xl = (-0.5 + i / (n - 1)) * E * span
            z = self.sv.lid_edge(side, xl, upper) + dz_mm * mm
            o = self.sv.eye_to_world(side, (xl, -0.10, z))
            d = (self.sv.eye_to_world(side, (xl, 1.0, z)) - o).normalized()
            hit = bvh.ray_cast(o, d)
            if hit[0] is not None:
                pts.append(hit[0])
        return pts

    # ---- 1. oren -------------------------------------------------------------------------------
    def build_ears(self):
        ea = self.a["ears"]
        sp, H = self.spec, self.H
        height = sp["ears"]["height"]["m"]
        outer = sp["head"]["width_with_ears"]["H"] * H / 2
        ang = RAD(float(str(sp["ears"]["angle_from_head"]).replace("deg", "")))
        rng = S.ear_placement_m(sp)["range"]
        bottom = ea["bottom_above_chin_m"]
        assert rng["bottom"][0] <= bottom <= rng["bottom"][1]
        assert rng["top"][0] - 1e-9 <= bottom + height <= rng["top"][1] + 1e-9
        z0 = self.lm["chin"] + bottom
        ol = [Vector((u, v, rim)) for u, v, rim in ea["outline"]]
        # gesloten, gladde contour
        P = ol + ol[:3]
        samples = []
        N = 120
        seg = len(ol)
        ext = [ol[-1]] + ol + [ol[0], ol[1]]
        for i in range(N):
            s = i / N * seg
            k = int(s)
            t = s - k
            p0, p1, p2, p3 = ext[k], ext[k + 1], ext[k + 2], ext[k + 3]
            samples.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                                  + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
        del P
        cc = Vector((ea["concha_center"][0], ea["concha_center"][1], 0))
        R = 22
        for side, sgn in (("L", 1), ("R", -1)):
            old = bpy.data.objects.get(f"MAHIR_EAR_{side}")
            if old:
                bpy.data.objects.remove(old, do_unlink=True)
            w_ax = Vector((sgn * math.cos(ang), -math.sin(ang), 0))
            u_ax = Vector((sgn * math.sin(ang), math.cos(ang), 0))
            v_ax = Vector((0, 0, 1))

            def W(u, v, w):
                return u_ax * (u * mm) + v_ax * (v * mm) + w_ax * (w * mm)
            bm = bmesh.new()
            front, back = [], []
            for j in range(R + 1):
                r = j / R
                fr, bk = [], []
                for sm in samples:
                    u = cc.x + (sm.x - cc.x) * r
                    v = cc.y + (sm.y - cc.y) * r
                    rim = sm.z
                    wf = interp(ea["front_profile"], r) * rim + interp(ea["flat_profile"], r) * (1 - rim)
                    if ea.get("antihelix_back_only") and 0.55 < r < 0.8 and sm.x < cc.x:
                        wf = min(wf, interp(ea["flat_profile"], r))       # geen antihelix aan de voorkant
                    wb = ea["back_w_mm"] * (1 - r ** 6) + wf * r ** 6 if r < 1 else wf
                    cup = ea["cup_mm"] * max(0.0, (u - cc.x) / 26.0) ** 2
                    fr.append(bm.verts.new(W(u, v, wf + cup)))
                    bk.append(bm.verts.new(W(u, v, min(wb, wf - 1.2 * (1 - r ** 4)) + cup)))
                front.append(fr)
                back.append(bk)
            n = len(samples)
            for rows, flip in ((front, False), (back, True)):
                for j in range(R):
                    for i in range(n):
                        q = (rows[j][i], rows[j][(i + 1) % n], rows[j + 1][(i + 1) % n], rows[j + 1][i])
                        bm.faces.new(tuple(reversed(q)) if flip else q)
            for i in range(n):                                 # rand dichtnaaien
                bm.faces.new((front[R][i], front[R][(i + 1) % n], back[R][(i + 1) % n], back[R][i]))
            bmesh.ops.remove_doubles(bm, verts=front[0] + back[0], dist=1e-6)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            tg = ea["tragus"]
            M = Matrix((u_ax, v_ax, w_ax)).transposed()
            t_bm = BB.bm_ellipsoid((0, 0, 0), [x * mm for x in tg["radii"]], None, 24, 12)
            bmesh.ops.transform(t_bm, matrix=M.to_4x4(), verts=t_bm.verts)
            bmesh.ops.translate(t_bm, verts=t_bm.verts, vec=W(tg["u"], tg["v"], tg["w"]))
            rt = ea["root"]
            r_bm = BB.bm_ellipsoid(W(rt["u"], rt["v"], rt["w"]) + Vector((-sgn * rt["inward_mm"] * mm, 0, 0)),
                                   [x * mm for x in rt["radii"]], None, 32, 24)
            me_tmp = bpy.data.meshes.new("tmp")
            for extra in (t_bm, r_bm):
                extra.to_mesh(me_tmp)
                bm.from_mesh(me_tmp)
                extra.free()
            bpy.data.meshes.remove(me_tmp)
            ear = mesh_obj(f"MAHIR_EAR_{side}", bm, self.mat("SKIN"), f"ear_{side}", self.coll("FACE"))
            SV1.remesh(ear, ea["voxel_mm"])
            SV1.smooth(ear, 0.5, ea["smooth_iterations"])
            SV1.set_material(ear, self.mat("SKIN"))
            vs = ear.data.vertices
            zlo, zhi = min(v.co.z for v in vs), max(v.co.z for v in vs)
            kz = height / (zhi - zlo)
            ymid = (min(v.co.y for v in vs) + max(v.co.y for v in vs)) / 2
            xo = max(v.co.x * sgn for v in vs)
            for v in vs:
                v.co.z = z0 + (v.co.z - zlo) * kz
                v.co.x += sgn * (outer - xo)
                v.co.y += ea["y_m"] - ymid
            ear.data.update()
        bpy.context.scene["mm_ear_bottom_above_chin_m"] = bottom
        self.log.append(f"oren: onderkant {bottom} m boven de kin, 78 mm")

    # ---- 2. haar -------------------------------------------------------------------------------
    def build_hair(self):
        ha = self.a["hair"]
        for ob in list(bpy.data.objects):
            if ob.type == "MESH" and str(ob.get("mm_part", "")).startswith("hair"):
                bpy.data.objects.remove(ob, do_unlink=True)
        bvh = self.bvh()
        hair_mat = self.mat("HAIR")
        coll = self.coll("HAIR")
        # haarkap: gelofte schil over het hoofd vanaf een schone haarlijn (az/el-raster, via raycast op de huid)
        cap = ha["cap"]
        naz, nel = 90, 26
        rings = []
        for i in range(nel):
            row = []
            for j in range(naz):
                az = 360 * j / naz
                el0 = interp(cap["hairline_el"], az)
                q = i / (nel - 1)
                el = el0 + (88 - el0) * q ** 0.85
                k = smoothstep(el0, el0 + cap["edge_blend_deg"], el)
                top = smoothstep(55, 85, el)
                th = interp(cap["thickness_mm"], az) * (1 - top) + cap["top_mm"] * top
                row.append(self.surf(bvh, az, el, 1.0 + (th - 1.0) * k)[0])
            rings.append(row)
        topp = self.surf(bvh, 0, 90, cap["top_mm"])[0]
        cbm = BB.bm_loft(rings, None, topp)
        capob = mesh_obj("MAHIR_HAIR_CAP", cbm, hair_mat, "hair_cap", coll)
        m = capob.modifiers.new("shell", "SOLIDIFY")
        m.thickness = 4.0 * mm
        m.offset = -1.0
        SV1.apply_mod(capob, m)
        sub = capob.modifiers.new("sub", "SUBSURF")
        sub.levels = 1
        SV1.apply_mod(capob, sub)
        # clumps
        objs = [capob]
        for cl in ha["clumps"]:
            ctrl = [self.surf(bvh, az, el, lift)[0] for az, el, lift in cl["pts"]]
            path = catmull(ctrl, 30)
            n = len(path)
            seg = 18
            rings = []
            for i, p in enumerate(path):
                s = i / (n - 1)
                T = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
                Rr = (p - self.c).normalized()
                side = T.cross(Rr)
                if side.length < 1e-6:
                    side = BB.frame_for(T)[0]
                side.normalize()
                side.rotate(Matrix.Rotation(RAD(cl.get("twist", 0.0) * s), 3, T))
                up = side.cross(T).normalized()
                w = cl["w"] * mm / 2 * (0.78 + 0.22 * math.sin(math.pi * min(1.0, s * 1.5))) * (1 - s ** 2.0) ** 0.65
                th = cl["th"] * mm / 2 * (1 - s ** 1.7) ** 0.6
                ring = []
                for j in range(seg):
                    t = 2 * math.pi * j / seg
                    ct, st = math.cos(t), math.sin(t)
                    ring.append(p + side * (w * ct) + up * (th * math.copysign(abs(st) ** 0.75, st)))
                rings.append(ring)
            tip = path[-1] + (path[-1] - path[-2]) * 0.5
            cbm = BB.bm_loft(rings[:-1], bottom=path[0], top=tip)
            ob = mesh_obj(f"MAHIR_HAIR_{cl['group'].upper()}_{cl['id']}", cbm, hair_mat,
                          "hair_forelock" if cl["group"] == "front" else "hair_clump", coll)
            ob["mm_hair_group"] = cl["group"]
            sub = ob.modifiers.new("sub", "SUBSURF")
            sub.levels = 1
            SV1.apply_mod(ob, sub)
            objs.append(ob)
        self.pin_hair(objs)
        self.log.append(f"haar: {len(ha['clumps'])} clumps + kap")

    def pin_hair(self, objs):
        """Guardrails: haartop exact, breedte op de gekozen waarde, laagste voorlok op het spec-anker."""
        ha = self.a["hair"]
        lm, H, E = self.lm, self.H, self.E
        skull_top, hair_top = lm["skull_top"], lm["hair_top"]
        hh = self.spec["head"]["width_without_ears"]["m"] / 2
        target = ha["width_m"]
        lo, hi = S.hair_width_m(self.spec)
        assert lo <= target <= hi
        allv = [v for o in objs for v in o.data.vertices]
        g = (hair_top - skull_top) / (max(v.co.z for v in allv) - skull_top)
        xp = max(v.co.x for v in allv)
        xn = -min(v.co.x for v in allv)
        fp, fn = (target / 2 - hh) / (xp - hh), (target / 2 - hh) / (xn - hh)
        for o in objs:
            for v in o.data.vertices:
                if v.co.z > skull_top:
                    v.co.z = skull_top + (v.co.z - skull_top) * g
                if v.co.x > hh:
                    v.co.x = hh + (v.co.x - hh) * fp
                elif v.co.x < -hh:
                    v.co.x = -hh - (-v.co.x - hh) * fn
            o.data.update()
        b = self.spec["eyes"]["brows"]
        brow_top = lm["eye_line"] + self.spec["eyes"]["opening_height"]["E"] * E / 2 + b["gap_above_eye"]["E"] * E \
            + b["thickness"]["E"] * E
        anchor = brow_top + 0.10 * H
        fl = [o for o in objs if o["mm_part"] == "hair_forelock"]
        zmin = min(v.co.z for o in fl for v in o.data.vertices)
        dz = anchor - zmin                               # hele voorlokken schuiven (klein), vorm blijft
        for o in fl:
            for v in o.data.vertices:
                v.co.z += dz
            o.data.update()
        self.log.append(f"haar-pins: z x{g:.3f}, x+ x{fp:.3f}, x- x{fn:.3f}, voorlokken dz {dz * 1000:+.1f} mm")
        bpy.context.scene["mm_hair_width_m"] = target

    # ---- 3. ogen -------------------------------------------------------------------------------
    def build_eyes(self):
        ey = self.a["eyes"]
        E, H = self.E, self.H
        st = self.sv.style["head"]
        ed = st["eye_depth_H"] * H
        hb = st["eyeball_height_E"] * E / 2
        ir = self.spec["eyes"]["iris_diameter"]["E"] * E / 2
        co = ey["cornea"]
        glass = bpy.data.materials.get("MAT_MAHIR_CORNEA") or bpy.data.materials.new("MAT_MAHIR_CORNEA")
        glass.use_nodes = True
        bs = glass.node_tree.nodes["Principled BSDF"]
        bs.inputs["Transmission Weight"].default_value = 1.0
        bs.inputs["Roughness"].default_value = 0.03
        bs.inputs["IOR"].default_value = 1.376
        rc = ir * co["radius_iris"]
        for side in ("L", "R"):
            old = bpy.data.objects.get(f"MAHIR_CORNEA_{side}")
            if old:
                bpy.data.objects.remove(old, do_unlink=True)
            bm = bmesh.new()
            nr, nt = 14, 72
            rows = []
            for i in range(nr + 1):
                r = rc * i / nr
                row = []
                for j in range(nt):
                    t = 2 * math.pi * j / nt
                    x, z = r * math.cos(t), r * math.sin(t)
                    q = max(0.0, 1 - (x / (E / 2)) ** 2 - (z / hb) ** 2)
                    y = -(ed + co["offset_mm"] * mm) * math.sqrt(q) - co["bulge_mm"] * mm * (1 - (r / rc) ** 2) ** 1.5
                    row.append(bm.verts.new(self.sv.eye_to_world(side, (x, y, z))))
                rows.append(row)
            for a_, b_ in zip(rows[:-1], rows[1:]):
                for j in range(nt):
                    bm.faces.new((a_[j], b_[j], b_[(j + 1) % nt], a_[(j + 1) % nt]))
            bmesh.ops.remove_doubles(bm, verts=rows[0], dist=1e-7)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            mesh_obj(f"MAHIR_CORNEA_{side}", bm, glass, f"cornea_{side}", self.coll("FACE"))
        # sculpt-strokes rond de ogen
        bvh = self.bvh()
        for side in ("L", "R"):
            for key, upper in (("lid_crease", True), ("upper_lid", True), ("lower_lid", False),
                               ("lower_crease", False)):
                s = ey["strokes"][key]
                pts = self.eye_surface_path(bvh, side, s["dz_mm"], s["span"], upper=upper)
                if len(pts) > 2:
                    self.stroke(pts, s["radius_mm"], s["amount_mm"])
        # wimperlijn: buitenste helft iets dikker
        for side in ("L", "R"):
            lash = bpy.data.objects[f"MAHIR_LASH_LINE_{side}"]
            eo = bpy.data.objects[f"MAHIR_EYE_{side}"]
            C = eo.matrix_world.translation
            sgn = 1 if side == "L" else -1
            lz = [v.co for v in lash.data.vertices]
            cz = sum((p.z for p in lz)) / len(lz)
            for v in lash.data.vertices:
                out = max(0.0, (v.co.x - C.x) * sgn / (E / 2))
                if v.co.z > cz:                        # alleen omhoog dikker: de lidrand-meting blijft gelijk
                    v.co.z = cz + (v.co.z - cz) * (1 + (ey["lash_outer_boost"] - 1) * out)
            lash.data.update()
        self.log.append("ogen: cornea, lidplooi, boven-/onderlid, wimperlijn")

    # ---- 4. wenkbrauwen ------------------------------------------------------------------------
    def build_brows(self):
        br = self.a["brows"]
        E = self.E
        b = self.spec["eyes"]["brows"]
        thick, length = b["thickness"]["E"] * E, b["length"]["E"] * E
        bvh = self.bvh()
        for side, sgn in (("L", 1), ("R", -1)):
            ob = bpy.data.objects[f"MAHIR_BROW_{side}"]
            vs = [ob.matrix_world @ v.co for v in ob.data.vertices]
            x0, x1 = min(p.x for p in vs), max(p.x for p in vs)
            inner, outer_ = (x0, x1) if sgn > 0 else (x1, x0)
            N = 24
            pts, radii = [], []
            for i in range(N):
                u = i / (N - 1)
                x = inner + (outer_ - inner) * u
                band = [p for p in vs if abs(p.x - x) < 0.0025]
                zc = (max(p.z for p in band) + min(p.z for p in band)) / 2
                hit = bvh.ray_cast(Vector((x, -0.5, zc)), Vector((0, 1, 0)))
                y = hit[0].y if hit[0] is not None else min(p.y for p in band)
                r = thick / 2 * interp(br["profile"], u)
                pts.append(Vector((x, y - r * br["depth_scale"] * 0.6, zc)))
                radii.append(r)
            bpy.data.objects.remove(ob, do_unlink=True)
            bm = BB.bm_tube_var(pts, radii, seg=18)
            xs = [v.co.x for v in bm.verts]
            k = length / (max(xs) - min(xs))
            xm = (max(xs) + min(xs)) / 2
            for v in bm.verts:
                v.co.x = xm + (v.co.x - xm) * k
            for v in bm.verts:                          # platter tegen het voorhoofd
                hit = bvh.ray_cast(Vector((v.co.x, -0.5, v.co.z)), Vector((0, 1, 0)))
                if hit[0] is not None:
                    v.co.y = hit[0].y + (v.co.y - hit[0].y) * br["depth_scale"] - 0.0006
            mesh_obj(f"MAHIR_BROW_{side}", bm, self.mat("BROW"), f"brow_{side}", self.coll("FACE"))
        self.log.append("wenkbrauwen: taps aan beide uiteinden")

    # ---- 5. neus -------------------------------------------------------------------------------
    def soften_nose(self):
        na = self.a["nose"]
        me = self.skin.data
        vs = me.vertices
        nose_region = [v for v in vs if self.lm["mouth_line"] < v.co.z < self.lm["eye_line"] and abs(v.co.x) < 0.03]
        tip = min(nose_region, key=lambda v: v.co.y).co.copy()
        base = Vector((0, tip.y + 0.022, tip.z + 0.004))
        R, keep = na["smooth_radius_mm"] * mm, na["keep_tip_radius_mm"] * mm
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        w = {}
        for v in bm.verts:
            d = (v.co - base).length
            if d < R and (v.co - tip).length > keep and v.co.y < base.y + 0.01:
                w[v.index] = (1 - d / R) ** 1.5 * smoothstep(keep, keep * 1.8, (v.co - tip).length)
        for _ in range(na["smooth_iterations"]):
            new = {}
            for i, wt in w.items():
                v = bm.verts[i]
                nb = [e.other_vert(v).co for e in v.link_edges]
                if nb:
                    avg = sum(nb, Vector()) / len(nb)
                    new[i] = v.co.lerp(avg, 0.5 * wt)
            for i, co in new.items():
                bm.verts[i].co = co
        bm.to_mesh(me)
        bm.free()
        me.update()
        self._kd_n = -1
        # zachte groef langs de neusvleugels
        ac = na["alar_crease"]
        nw = self.spec["nose"]["width"]["m"] / 2
        bvh = self.bvh()
        for sgn in (1, -1):
            pts = []
            for i in range(9):
                a = RAD(-70 + 140 * i / 8)
                x = sgn * (nw * 0.95 + 0.002) * math.cos(a) ** 0.5 if abs(a) < math.pi / 2 else 0
                z = tip.z + 0.004 + 0.009 * math.sin(a)
                hit = bvh.ray_cast(Vector((x, -0.5, z)), Vector((0, 1, 0)))
                if hit[0] is not None:
                    pts.append(hit[0])
            if len(pts) > 2:
                self.stroke(pts, ac["radius_mm"], ac["amount_mm"])
        self.log.append("neus: overgang naar de wangen verzacht, neusvleugelgroef")

    # ---- 6. mond -------------------------------------------------------------------------------
    def shape_mouth(self):
        ms = self.a["mouth"]["strokes"]
        mw = self.spec["mouth"]["width_rest"]["m"]
        z_m = self.lm["mouth_line"]
        bvh = self.bvh()

        def path(dz, hw, n=15, bow=0.0):
            pts = []
            for i in range(n):
                x = (-1 + 2 * i / (n - 1)) * hw * mw
                z = z_m + dz * mm + bow * mm * math.cos(math.pi * x / (hw * mw * 2)) ** 2
                hit = bvh.ray_cast(Vector((x, -0.5, z)), Vector((0, 1, 0)))
                if hit[0] is not None:
                    pts.append(hit[0])
            return pts
        s = ms["upper_lip"]
        self.stroke(path(s["dz_mm"], s["half_width_mw"], bow=0.6), s["radius_mm"], s["amount_mm"])
        s = ms["lower_lip"]
        self.stroke(path(s["dz_mm"], s["half_width_mw"]), s["radius_mm"], s["amount_mm"])
        s = ms["chin_crease"]
        self.stroke(path(s["dz_mm"], s["half_width_mw"]), s["radius_mm"], s["amount_mm"])
        s = ms["corners"]
        for sgn in (1, -1):
            x = sgn * mw / 2
            hit = bvh.ray_cast(Vector((x, -0.5, z_m + s["dz_mm"] * mm)), Vector((0, 1, 0)))
            if hit[0] is not None:
                self.stroke([hit[0] - Vector((sgn * 0.002, 0, 0)), hit[0] + Vector((sgn * 0.002, 0, 0))],
                            s["radius_mm"], s["amount_mm"], taper=False)
        # mondlijn opnieuw op de gesculpte huid (breedte exact de spec)
        old = bpy.data.objects["MAHIR_MOUTH"]
        mat = old.data.materials[0]
        bpy.data.objects.remove(old, do_unlink=True)
        bvh = self.bvh()
        r = self.a["mouth"]["line_radius_mm"] * mm
        lift = self.sv.style["head"]["mouth_corner_lift_H"] * self.H
        pts, radii = [], []
        for i in range(25):
            x = mw * (-0.5 + i / 24)
            z = z_m + lift * (2 * x / mw) ** 4
            hit = bvh.ray_cast(Vector((x, -0.5, z)), Vector((0, 1, 0)))
            pts.append(Vector((x, hit[0].y + r * 0.35 if hit[0] is not None else -0.12, z)))
            radii.append(r * (0.5 + 0.5 * (1 - (2 * i / 24 - 1) ** 2)))
        bm = BB.bm_tube_var(pts, radii, seg=12)
        k = (mw / 2) / max(abs(v.co.x) for v in bm.verts)
        for v in bm.verts:
            v.co.x *= k
        mesh_obj("MAHIR_MOUTH", bm, mat, "mouth", self.coll("FACE"))
        self.log.append("mond: boven-/onderlip, mondhoeken, kinplooi; 90 mm behouden")

    def run(self, only=None):
        steps = [("ears", self.build_ears), ("nose", self.soften_nose), ("mouth", self.shape_mouth),
                 ("eyes", self.build_eyes), ("brows", self.build_brows), ("hair", self.build_hair)]
        for key, fn in steps:
            if only is None or key in only:
                fn()
        scn = bpy.context.scene
        scn["mm_sculpt_version"] = "v002_art_directed"
        scn["mm_sculpt_pass"] = "2B.2"
        scn["mm_art_version"] = self.a["art_version"]
        scn["mm_art_script_version"] = SCRIPT_VERSION
        scn["mm_art_sha256"] = hashlib.sha256(ART_PATH.read_bytes()).hexdigest()
        for line in self.log:
            print("ART", line)


def main():
    args = BB.script_args()
    out = Path(args[args.index("--out") + 1]) if "--out" in args else ART_DIR / "mahir_head_v002.blend"
    only = set(args[args.index("--only") + 1].split(",")) if "--only" in args else None
    Art().run(only)
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    print(f"ART_SAVED {out}")


if __name__ == "__main__":
    main()
