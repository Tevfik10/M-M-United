"""Parametrische blockout-builder (Blender/bpy) voor de M&M-characters.

Bronnen, strikt gescheiden:
  GEOMETRIE  characters/<naam>/modeling_spec.yaml           (via scripts/turnaround/mm_spec.py)
  STIJL      characters/<naam>/model/blockout/<naam>_blockout_style.yaml
             (alleen vormkeuzes die NIET in de spec staan: dieptes, diktes, haarplukken)

Coördinaten: +Z omhoog, vloer Z=0, middellijn X=0, +X = linkerkant van het character,
-Y = voorkant, Y=0 = loodlijn (oor/schouder/heup/enkel). 1 BU = 1 m.
"""

from __future__ import annotations

import hashlib
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "turnaround"))
import mm_spec as S  # noqa: E402
import yaml  # noqa: E402

BUILDER_VERSION = "3.5.0"
RAD = math.radians


# ----------------------------------------------------------------------------- helpers

def style_path(name: str) -> Path:
    return S.REPO_ROOT / "characters" / name / "model" / "blockout" / f"{name}_blockout_style.yaml"


def srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_linear(h: str) -> tuple[float, float, float, float]:
    r, g, b = S.hex_to_rgb(h)
    return (srgb_to_linear(r / 255), srgb_to_linear(g / 255), srgb_to_linear(b / 255), 1.0)


def pchip(xs, ys):
    """Monotone kubische interpolatie (Fritsch-Carlson): geen overshoot tussen knopen."""
    n = len(xs)
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]
    d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [0.0] * n
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, n - 1):
        if d[i - 1] * d[i] <= 0:
            m[i] = 0.0
        else:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])

    def f(x):
        if x <= xs[0]:
            return ys[0]
        if x >= xs[-1]:
            return ys[-1]
        i = max(j for j in range(n - 1) if xs[j] <= x)
        t = (x - xs[i]) / h[i]
        t2, t3 = t * t, t * t * t
        return ((2 * t3 - 3 * t2 + 1) * ys[i] + (t3 - 2 * t2 + t) * h[i] * m[i]
                + (-2 * t3 + 3 * t2) * ys[i + 1] + (t3 - t2) * h[i] * m[i + 1])
    return f


class Scene:
    """Collecties, materialen en object-registratie."""

    def __init__(self, name: str):
        self.name = name
        self.prefix = name.upper()
        self.colls = {}
        self.mats = {}
        root = bpy.data.collections.new(f"{self.prefix}_BLOCKOUT")
        bpy.context.scene.collection.children.link(root)
        self.colls["ROOT"] = root
        for sub in ("HEAD", "FACE", "HAIR", "BODY", "ARMS", "LEGS", "SHOES"):
            c = bpy.data.collections.new(f"{self.prefix}_{sub}")
            root.children.link(c)
            self.colls[sub] = c
        for extra in ("LANDMARKS", "CAMERAS", "LIGHTS"):
            c = bpy.data.collections.new(extra)
            bpy.context.scene.collection.children.link(c)
            self.colls[extra] = c

    def material(self, key: str, hex_color: str, roughness: float = 0.6):
        if key in self.mats:
            return self.mats[key]
        m = bpy.data.materials.new(f"MAT_{self.prefix}_{key}")
        m.use_nodes = True
        bsdf = m.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Base Color"].default_value = hex_linear(hex_color)
        bsdf.inputs["Roughness"].default_value = roughness
        m.diffuse_color = hex_linear(hex_color)
        m["source_hex"] = hex_color
        self.mats[key] = m
        return m

    def obj_from_bm(self, oname, bm, mat, coll, part, location=None, smooth=True):
        me = bpy.data.meshes.new(f"{self.prefix}_{oname}")
        if location is not None:
            bmesh.ops.translate(bm, verts=bm.verts, vec=-Vector(location))
        bm.normal_update()
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = smooth
        ob = bpy.data.objects.new(f"{self.prefix}_{oname}", me)
        if location is not None:
            ob.location = Vector(location)
        self.colls[coll].objects.link(ob)
        me.materials.append(mat)
        ob["mm_part"] = part
        return ob


def bm_loft(rings, bottom=None, top=None):
    bm = bmesh.new()
    vr = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(rings[0])
    for i in range(len(vr) - 1):
        for j in range(n):
            bm.faces.new((vr[i][j], vr[i][(j + 1) % n], vr[i + 1][(j + 1) % n], vr[i + 1][j]))
    if bottom is not None:
        b = bm.verts.new(bottom)
        for j in range(n):
            bm.faces.new((vr[0][(j + 1) % n], vr[0][j], b))
    if top is not None:
        t = bm.verts.new(top)
        for j in range(n):
            bm.faces.new((vr[-1][j], vr[-1][(j + 1) % n], t))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_ellipsoid(center, radii, rot: Matrix | None = None, u=32, v=16):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=1.0)
    M = Matrix.Diagonal((*radii, 1.0))
    if rot is not None:
        M = rot.to_4x4() @ M
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector(center))
    return bm


def bm_box(mins, maxs):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    size = Vector(maxs) - Vector(mins)
    bmesh.ops.transform(bm, matrix=Matrix.Diagonal((*size, 1.0)), verts=bm.verts)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(Vector(mins) + Vector(maxs)) / 2)
    return bm


def frame_for(axis: Vector):
    """Orthonormaal frame (u, v, axis)."""
    a = axis.normalized()
    ref = Vector((0, 0, 1)) if abs(a.z) < 0.9 else Vector((1, 0, 0))
    u = a.cross(ref).normalized()
    v = a.cross(u).normalized()
    return u, v, a


def bm_capsule(p0, p1, r0, r1, seg=24, cap_rings=6, body_rings=6):
    """Afgeronde (taps toelopende) capsule; uiterste punten = p0 - r0*as en p1 + r1*as."""
    p0, p1 = Vector(p0), Vector(p1)
    u, v, a = frame_for(p1 - p0)
    L = (p1 - p0).length
    rings, centers = [], []
    for k in range(1, cap_rings + 1):              # onderste halve bol
        th = RAD(-90 + 90 * k / cap_rings)
        centers.append((p0 + a * (r0 * math.sin(th)), r0 * math.cos(th)))
    for k in range(1, body_rings):
        s = k / body_rings
        centers.append((p0 + a * (L * s), r0 + (r1 - r0) * s))
    for k in range(0, cap_rings):                   # bovenste halve bol
        th = RAD(90 * k / cap_rings)
        centers.append((p1 + a * (r1 * math.sin(th)), r1 * math.cos(th)))
    for c, r in centers:
        rings.append([c + (u * math.cos(2 * math.pi * j / seg) + v * math.sin(2 * math.pi * j / seg)) * r
                      for j in range(seg)])
    return bm_loft(rings, bottom=p0 - a * r0, top=p1 + a * r1)


def bm_tube(points, radius, seg=12):
    """Buis langs een polyline met platte eindkappen (uiterste punten = eindpunten)."""
    pts = [Vector(p) for p in points]
    rings = []
    for i, p in enumerate(pts):
        tan = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        u, v, _ = frame_for(tan)
        rings.append([p + (u * math.cos(2 * math.pi * j / seg) + v * math.sin(2 * math.pi * j / seg)) * radius
                      for j in range(seg)])
    return bm_loft(rings, bottom=pts[0], top=pts[-1])


def bm_tube_var(points, radii, seg=16):
    """Buis langs een polyline met per punt een eigen straal; afgeronde uiteinden."""
    pts = [Vector(p) for p in points]
    rings = []
    for i, (p, r) in enumerate(zip(pts, radii)):
        tan = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        u, v, _ = frame_for(tan)
        rings.append([p + (u * math.cos(2 * math.pi * j / seg) + v * math.sin(2 * math.pi * j / seg)) * r
                      for j in range(seg)])
    t0 = (pts[1] - pts[0]).normalized()
    t1 = (pts[-1] - pts[-2]).normalized()
    return bm_loft(rings, bottom=pts[0] - t0 * radii[0] * 0.6, top=pts[-1] + t1 * radii[-1] * 0.6)


def bm_cone_curve(base, ctrl, tip, r0, seg=8, steps=10):
    """Haarpluk: kegel langs een kwadratische Bézier, tip is één punt (exact)."""
    B, C, T = Vector(base), Vector(ctrl), Vector(tip)
    rings = []
    for k in range(steps):
        s = k / steps
        P = (1 - s) ** 2 * B + 2 * s * (1 - s) * C + s * s * T
        D = (2 * (1 - s) * (C - B) + 2 * s * (T - C)).normalized()
        u, v, _ = frame_for(D)
        r = r0 * (1 - s) ** 0.85
        rings.append([P + (u * math.cos(2 * math.pi * j / seg) + v * math.sin(2 * math.pi * j / seg)) * r
                      for j in range(seg)])
    return bm_loft(rings, bottom=B, top=T)


def bm_lock(base, ctrl, tip, width, thick, nref, seg=14, steps=18, width_shape=0.55, wave=0.0, waves=1.0):
    """Brede, platte haarlok langs een kwadratische Bézier. De brede kant ligt loodrecht op nref
    (meestal de hoofdnormaal); de lok loopt taps uit naar één punt (tip exact)."""
    B, C, T = Vector(base), Vector(ctrl), Vector(tip)
    nref = Vector(nref).normalized()
    rings = []
    for k in range(steps):
        s = k / steps
        P = (1 - s) ** 2 * B + 2 * s * (1 - s) * C + s * s * T
        D = (2 * (1 - s) * (C - B) + 2 * s * (T - C)).normalized()
        side = D.cross(nref)
        if side.length < 1e-6:
            side = frame_for(D)[0]
        side.normalize()
        up = side.cross(D).normalized()
        if wave:                                   # zachte golf zijwaarts, groeit naar de tip, 0 op de tip
            P = P + side * (wave * math.sin(2 * math.pi * waves * s) * math.sin(math.pi * s))
        w = width / 2 * (1 - s ** 2.2) ** width_shape * (0.80 + 0.20 * math.sin(math.pi * min(1.0, s * 1.3)))
        th = thick / 2 * (1 - s ** 1.5) ** 0.6
        rings.append([P + side * (w * math.cos(2 * math.pi * j / seg)) + up * (th * math.sin(2 * math.pi * j / seg))
                      for j in range(seg)])
    return bm_loft(rings, bottom=B, top=T)


def scale_about(bm, origin: Vector, k: float):
    for vtx in bm.verts:
        vtx.co = origin + (vtx.co - origin) * k


# ----------------------------------------------------------------------------- geometrie

class Blockout:
    def __init__(self, name: str, style: dict | None = None):
        self.name = name
        self.spec = S.load_spec(name)
        self.style = style if style is not None else yaml.safe_load(style_path(name).read_text(encoding="utf-8"))
        sp, st = self.spec, self.style
        self.H = sp["units"]["H_m"]
        self.E = sp["units"]["E_m"]
        lm = sp["body"]["landmarks_from_floor_m"]
        self.lm = dict(lm)
        self.chin = lm["chin"]
        self.head_half = sp["head"]["width_without_ears"]["m"] / 2
        self.chin_half = sp["head"]["chin_width"]["m"] / 2
        self.axis_y = st["head"]["axis_y_H"] * self.H
        self._head_profiles()
        self.sc = Scene(name)
        c = sp["colors"]
        clothing_top = next(v for k, v in c.items() if k.startswith(("jacket_red", "hoodie")))
        self.m = {
            "skin": self.sc.material("SKIN", c["skin"]["albedo"]),
            "mannequin": self.sc.material("MANNEQUIN", st["mannequin_color"], 0.7),
            "hair": self.sc.material("HAIR", c["hair"]["base"], 0.5),
            "brow": self.sc.material("BROW", c["brows"]),
            "sclera": self.sc.material("SCLERA", c["sclera"], 0.3),
            "iris": self.sc.material("IRIS", c["iris"]["main"], 0.3),
            "pupil": self.sc.material("PUPIL", c["pupil"], 0.3),
            "lips": self.sc.material("LIPS", c["lips"]),
            "shoe": self.sc.material("SHOE", c["shoe_white"], 0.5),
            "sole": self.sc.material("SOLE", c["outsole"], 0.7),
        }
        self.primary_hex = clothing_top["albedo"] if isinstance(clothing_top, dict) else clothing_top
        self.objs: dict[str, bpy.types.Object] = {}

    # ---- hoofdprofiel: t=0 kin, t=1 schedeltop ------------------------------------------
    def _head_profiles(self):
        st, H = self.style["head"], self.H
        knots = [(t, (self.chin_half / self.head_half) if v == "chin" else v) for t, v in st["width_knots"]]
        self._w = pchip([k[0] for k in knots], [k[1] * self.head_half for k in knots])
        self._yf = pchip([k[0] for k in st["front_knots"]], [k[1] * H for k in st["front_knots"]])
        bk = st["back_knots"]
        # achterkant schalen zodat neuspunt -> achterhoofd exact de spec-diepte is
        t_nose = self.spec["nose"]["tip_above_chin"]["m"] / H
        nose_tip_y = self._yf(t_nose) - self.spec["nose"]["projection_from_face"]["m"]
        depth = self.spec["head"]["depth_nose_to_back_of_skull"]["m"]
        back_max = depth + nose_tip_y          # t.o.v. hoofdas
        self._yb = pchip([k[0] for k in bk], [k[1] * back_max for k in bk])
        self.dome = st["dome_start_t"]
        self.front_n = st.get("front_superellipse_n", 2.0)
        E = self.spec["units"]["E_m"]
        ex = self.spec["eyes"]["gap_between_eyes"]["E"] * E / 2 + E / 2
        t_eye = (self.spec["body"]["landmarks_from_floor_m"]["eye_line"] - self.spec["body"]["landmarks_from_floor_m"]["chin"]) / H
        self.bumps = []
        for b in st.get("face_volumes", []):          # x/t mogen 'eye' zijn: exact op de spec-oogpositie
            self.bumps.append({"x": ex if b["x_H"] == "eye" else b["x_H"] * H,
                               "t": t_eye if b["t"] == "eye" else b["t"],
                               "sx": b["sx_H"] * H, "st": b["st"], "amount": b["amount_H"] * H})
        # achterkant opnieuw schalen mét de gezichtsvolumes, zodat neus -> achterhoofd exact de spec is
        face0 = self.face_y(0, t_nose) - self.axis_y
        back_max = depth + face0 - self.spec["nose"]["projection_from_face"]["m"]
        self._yb = pchip([k[0] for k in bk], [k[1] * back_max for k in bk])
        self.t_nose = t_nose

    def dome_k(self, t):
        if t <= self.dome:
            return 1.0
        q = min(1.0, (t - self.dome) / (1 - self.dome))
        return math.sqrt(max(0.0, 1 - q * q))

    def head_ring_params(self, t):
        k = self.dome_k(t)
        tt = min(t, self.dome)
        return self._w(tt) * k, self._yf(tt) * k, self._yb(tt) * k

    def head_point(self, t, a, bumps=True):
        """Punt op het hoofdoppervlak; a in radialen (0 = +X, pi/2 = voor, 3pi/2 = achter).

        bumps=True voegt de stijl-volumes van het gezicht toe (wangen, oogkassen, kaak). Die zijn
        begrensd: nooit breder dan de spec-hoofdbreedte en niet onder t=0.07 (kinbreedte blijft exact)."""
        w, yf, yb = self.head_ring_params(t)
        mid = (yf + yb) / 2
        s, c = math.sin(a), math.cos(a)
        if s >= 0:                                   # voorkant: superellips (vlakker gezicht)
            e = 2.0 / self.front_n
            x = w * math.copysign(abs(c) ** e, c)
            y = mid + (yf - mid) * abs(s) ** e
        else:
            x = w * c
            y = mid - (yb - mid) * s
        if bumps and s > 0 and self.bumps:
            gate = min(1.0, max(0.0, (t - 0.07) / 0.05))
            gate = gate * gate * (3 - 2 * gate)
            amt = 0.0
            for b in self.bumps:
                for sx in ((1, -1) if b["x"] > 0 else (1,)):
                    dx = (x - sx * b["x"]) / b["sx"]
                    dt = (t - b["t"]) / b["st"]
                    amt += b["amount"] * math.exp(-(dx * dx + dt * dt))
            if amt:
                d = Vector((x, y - mid, 0.0))
                if d.length > 1e-9:
                    d.normalize()
                    x += d.x * amt * gate
                    y += d.y * amt * gate
                x = max(-self.head_half * 0.999, min(self.head_half * 0.999, x))
        return Vector((x, self.axis_y + y, self.chin + t * self.H))

    def _a_of_x(self, x, t):
        w = self.head_ring_params(t)[0]
        q = min(1.0, abs(x) / w) if w > 0 else 1.0
        c = q ** (self.front_n / 2.0)                # inverse van x = w * |cos a|^(2/n)
        a = math.acos(min(1.0, c))
        return a if x >= 0 else math.pi - a

    def face_y(self, x, t, bumps=True):
        """Y van de voorkant van het gezicht op breedte x en hoogte t (met of zonder stijl-volumes)."""
        if not bumps:
            w, yf, yb = self.head_ring_params(t)
            mid = (yf + yb) / 2
            q = max(0.0, 1 - abs(x / w) ** self.front_n) if w > 0 else 0.0
            return self.axis_y + mid + (yf - mid) * q ** (1.0 / self.front_n)
        return self.head_point(t, self._a_of_x(x, t)).y

    def head_normal(self, t, a):
        if t >= 0.995:
            return Vector((0, 0, 1))
        e = 1e-3
        pa = self.head_point(t, a + e) - self.head_point(t, a - e)
        pt = self.head_point(min(t + e, 1), a) - self.head_point(max(t - e, 0), a)
        n = pa.cross(pt).normalized()
        c = Vector((0, self.axis_y, self.chin + 0.5 * self.H))
        if n.dot(self.head_point(t, a) - c) < 0:
            n = -n
        return n

    def t_of_z(self, z):
        return (z - self.chin) / self.H

    # ---- onderdelen ------------------------------------------------------------------------
    def build_head(self):
        ts = [0.0, 0.01, 0.02, 0.03, 0.04] + [0.04 + 0.96 * i / 44 for i in range(1, 44)] + [0.985, 0.995]
        ts = sorted(set(round(t, 5) for t in ts))
        seg = 64
        rings = [[self.head_point(t, 2 * math.pi * j / seg) for j in range(seg)] for t in ts]
        bottom = Vector((0, self.axis_y + sum(self.head_ring_params(0)[1:]) / 2, self.chin))
        top = Vector((0, self.axis_y, self.chin + self.H))
        self.objs["HEAD"] = self.sc.obj_from_bm("HEAD", bm_loft(rings, bottom, top), self.m["skin"], "HEAD", "head")

    def build_face(self):
        sp, st, H, E = self.spec, self.style["head"], self.H, self.E
        eyes = sp["eyes"]
        z_eye = self.lm["eye_line"]
        t_eye = self.t_of_z(z_eye)
        ex = eyes["gap_between_eyes"]["E"] * E / 2 + E / 2
        half_open = eyes["opening_height"]["E"] * E / 2          # zichtbare opening (spec v1.4.0)
        half_ball = st["eyeball_height_E"] * E / 2                 # oogbol-hoogte (stijl; ligt achter de leden)
        ed = st["eye_depth_H"] * H
        for side, sgn in (("L", 1), ("R", -1)):
            x = sgn * ex
            h = 1e-4
            slope = (self.face_y(abs(x) + h, t_eye, False) - self.face_y(abs(x) - h, t_eye, False)) / (2 * h)
            n = Vector((sgn * slope, -1.0, 0.0)).normalized()         # naar buiten gerichte normaal (XY)
            rot = Matrix.Rotation(math.atan2(n.x, -n.y), 3, "Z")
            Sp = Vector((x, self.face_y(abs(x), t_eye, False), z_eye))   # oppervlak zónder oogkas
            C = Sp - n * (ed - st["eye_protrude_H"] * H)
            ir = eyes["iris_diameter"]["E"] * E / 2
            pr = ir * eyes["pupil_diameter"]["iris"]
            lid = st["lids"]
            # spec v1.5.0 (rustvorm): iris gecentreerd op de ooglijn; lidranden op +/- de halve zichtbare opening
            # (0.74E). Speling boven en onder de iris = (opening - iris) / 2 = 1.8 mm.
            up_edge = half_open
            lo_edge = -half_open
            # gebogen lidranden (volgen de ronding van het oog): hoogste/laagste punt in het midden,
            # naar de ooghoeken toe; buitenooghoek iets hoger dan de binnenooghoek (spec: shape)
            c_in, c_out = lid["canthus_inner_H"] * H, lid["canthus_outer_H"] * H
            pw = lid["edge_power"]

            def edge(xl, upper):
                q = min(1.0, abs(xl) / (E / 2))
                outer = (xl * sgn) > 0                                  # lokaal +x = buitenkant voor L
                cz = c_out if outer else c_in
                base = up_edge if upper else lo_edge
                return base + (cz - base) * q ** pw

            def lid_bm(scale, upper):
                bm = bm_ellipsoid((0, 0, 0), (E / 2 * scale[0], ed * scale[1], half_ball * scale[2]), None, 64, 32)
                for vv in bm.verts:
                    e_ = edge(vv.co.x, upper)
                    vv.co.z = max(vv.co.z, e_) if upper else min(vv.co.z, e_)
                bmesh.ops.transform(bm, matrix=rot.to_4x4(), verts=bm.verts)
                return bm

            parts = {
                "EYE": (bm_ellipsoid((0, 0, 0), (E / 2, ed, half_ball), rot), C, "sclera", f"eye_{side}"),
                "IRIS": (bm_ellipsoid((0, 0, 0), (ir, 0.002, ir), rot), C + n * (ed - 0.0012), "iris", f"iris_{side}"),
                "PUPIL": (bm_ellipsoid((0, 0, 0), (pr, 0.0012, pr), rot), C + n * (ed + 0.0004), "pupil", f"pupil_{side}"),
                "LID_UPPER": (lid_bm(lid["upper_scale"], True), C, "skin", f"lid_upper_{side}"),
                "LID_LOWER": (lid_bm(lid["lower_scale"], False), C, "skin", f"lid_lower_{side}"),
            }
            # geprojecteerde (front-view) oogbreedte exact E, gecentreerd op x = +/- ex (spec)
            exs = [v.co.x for v in parts["EYE"][0].verts]
            k = E / (max(exs) - min(exs))
            dx = x - (C.x + k * (max(exs) + min(exs)) / 2)
            C = C + Vector((dx, 0, 0))
            for key, (bm, pos, mat, part) in parts.items():
                for vv in bm.verts:
                    vv.co.x *= k
                bmesh.ops.translate(bm, verts=bm.verts, vec=Vector((C.x + (pos.x + dx - C.x) * k, pos.y, pos.z)))
                ob = self.sc.obj_from_bm(f"{key}_{side}", bm, self.m[mat], "FACE", part,
                                         location=(C.x, C.y, C.z) if key == "EYE" else None)
                self.objs[f"{key}_{side}"] = ob
            eyeob = self.objs[f"EYE_{side}"]
            eyeob["mm_iris_radius"] = ir
            eyeob["mm_eye_yaw"] = math.atan2(n.x, -n.y)          # lokaal oogframe voor de validator
            eyeob["mm_eye_xscale"] = k
            eyeob["mm_upper_lid_edge_z"] = C.z + up_edge
            eyeob["mm_lower_lid_edge_z"] = C.z + lo_edge
            # wenkbrauw: dikte/lengte/afstand uit de spec, binnenkant 8 graden omlaag
            b = eyes["brows"]
            thick, length = b["thickness"]["E"] * E, b["length"]["E"] * E
            zc = z_eye + half_open + b["gap_above_eye"]["E"] * E + thick / 2
            tilt = math.tan(RAD(8)) * length / 2
            bs = st["brow_shape"]
            pts, radii = [], []
            N = 17
            for i in range(N):
                u = -0.5 + i / (N - 1)                   # -0.5 = binnenkant, +0.5 = buitenkant
                px = x + sgn * u * length
                pz = zc + u * 2 * tilt + bs["arch_H"] * H * (1 - (2 * u) ** 2)
                # dikte: maximaal (spec) aan de binnenkant, taps naar buiten
                rr = thick / 2 * (1.0 - (1.0 - bs["outer_ratio"]) * max(0.0, (u + 0.5 - bs["full_until"])
                                                                       / (1.0 - bs["full_until"])) ** 1.3)
                pts.append((px, self.face_y(abs(px), self.t_of_z(pz)) - rr + 0.002, pz))
                radii.append(rr)
            bm = bm_tube_var(pts, radii)
            k = length / (max(v.co.x for v in bm.verts) - min(v.co.x for v in bm.verts))
            for vv in bm.verts:                          # lengte exact de spec-lengte
                vv.co.x = x + (vv.co.x - x) * k
            self.sc.obj_from_bm(f"BROW_{side}", bm, self.m["brow"], "FACE", f"brow_{side}")
            # wangen (stijl, optioneel)
            ch = st.get("cheeks")
            if not ch:
                continue
            cx = sgn * ch["x_E"] * E
            ct = ch["t"]
            cyy = self.face_y(abs(cx), ct) + ch["radii_H"][1] * H - ch["protrude_H"] * H
            self.sc.obj_from_bm(f"CHEEK_{side}", bm_ellipsoid((cx, cyy, self.chin + ct * H),
                                [r * H for r in ch["radii_H"]]), self.m["skin"], "FACE", f"cheek_{side}")
        # neus: breedte, hoogte neuspunt en projectie exact uit de spec; vorm (knop, brug, vleugels) = stijl
        n = sp["nose"]
        ns = st["nose"]
        z_n = self.lm["nose_tip"]
        face0 = self.face_y(0, self.t_nose)
        tip_y = face0 - n["projection_from_face"]["m"]
        nw = n["width"]["m"] / 2
        up = Matrix.Rotation(RAD(-ns["upturn_deg"]), 3, "X")
        tip = bm_ellipsoid((0, 0, 0), [r * H for r in ns["tip_radii_H"]], up, 40, 20)
        wings = [] if not ns.get("wing_radii_H") else \
            [bm_ellipsoid((sg * (nw - ns["wing_radii_H"][0] * H), 0, 0), [r * H for r in ns["wing_radii_H"]],
                          None, 24, 12) for sg in (1, -1)]
        bridge = bm_ellipsoid((0, 0, 0), [r * H for r in ns["bridge_radii_H"]], Matrix.Rotation(RAD(ns["bridge_tilt_deg"]), 3, "X"), 32, 16)
        # plaatsing: tip-voorkant exact op (0, tip_y, z_n); vleugels iets lager/achter; brug erboven, ingebed
        def place(bm, target_front_y, target_z, ref="front"):
            vfront = min(bm.verts, key=lambda v: v.co.y)
            bmesh.ops.translate(bm, verts=bm.verts, vec=Vector((0, target_front_y - vfront.co.y, target_z - vfront.co.z)))
        place(tip, tip_y, z_n)
        for wb in wings:
            vfront = min(wb.verts, key=lambda v: v.co.y)
            dy = (tip_y + ns["wing_back_H"] * H) - vfront.co.y
            bmesh.ops.translate(wb, verts=wb.verts, vec=Vector((0, dy, z_n - ns["wing_drop_H"] * H)))
        vb = min(bridge.verts, key=lambda v: v.co.y)
        bmesh.ops.translate(bridge, verts=bridge.verts,
                            vec=Vector((0, (tip_y + ns["bridge_back_H"] * H) - vb.co.y, z_n + ns["bridge_rise_H"] * H - vb.co.z)))
        merged = bmesh.new()
        me_tmp = bpy.data.meshes.new("tmp_nose")
        for part_bm in [tip] + wings + [bridge]:
            part_bm.to_mesh(me_tmp)
            merged.from_mesh(me_tmp)
            part_bm.free()
        bpy.data.meshes.remove(me_tmp)
        # breedte exact de spec-breedte
        xs = [v.co.x for v in merged.verts]
        kx = (2 * nw) / (max(xs) - min(xs))
        for vv in merged.verts:
            vv.co.x *= kx
        # neuspunt = meest voorwaartse punt: exact op hoogte z_n en projectie tip_y
        vf = min(merged.verts, key=lambda v: v.co.y)
        bmesh.ops.translate(merged, verts=merged.verts, vec=Vector((0, tip_y - vf.co.y, z_n - vf.co.z)))
        self.objs["NOSE"] = self.sc.obj_from_bm("NOSE", merged, self.m["skin"], "FACE", "nose")
        # mond: gesloten neutrale lijn, breedte uit de spec
        mw = sp["mouth"]["width_rest"]["m"]
        z_m = self.lm["mouth_line"]
        t_m = self.t_of_z(z_m)
        mr = st["mouth_radius_H"] * H
        lift = st.get("mouth_corner_lift_H", 0.0) * H
        pts = [(x, self.face_y(abs(x), t_m) + 0.0015, z_m + lift * (2 * x / mw) ** 4)
               for x in [mw * (-0.5 + i / 16) for i in range(17)]]
        bm = bm_tube(pts, mr)
        k = (mw / 2) / max(abs(vv.co.x) for vv in bm.verts)   # buiseinden exact op de spec-breedte
        for vv in bm.verts:
            vv.co.x *= k
        self.objs["MOUTH"] = self.sc.obj_from_bm("MOUTH", bm, self.m["lips"], "FACE", "mouth")
        # oren: hoogte + plaatsing + uitsteekhoek uit de spec; buitenkant op width_with_ears/2
        ears = sp["ears"]
        pl = ears["placement_above_chin_m"]
        z0, z1 = self.chin + pl["bottom"], self.chin + pl["top"]
        eh = (z1 - z0) / 2
        es = st["ear"]
        outer = sp["head"]["width_with_ears"]["H"] * H / 2
        ang = RAD(float(str(ears["angle_from_head"]).replace("deg", "")))
        for side, sgn in (("L", 1), ("R", -1)):
            rot = Matrix.Rotation(sgn * ang, 3, "Z")
            bm = bm_ellipsoid((0, 0, 0), (es["thickness_H"] * H / 2, es["width_H"] * H / 2, eh), rot)
            xs = [vv.co.x * sgn for vv in bm.verts]
            dx = outer - max(xs)
            bmesh.ops.translate(bm, verts=bm.verts, vec=Vector((sgn * dx, es["y_H"] * H, (z0 + z1) / 2)))
            self.objs[f"EAR_{side}"] = self.sc.obj_from_bm(f"EAR_{side}", bm, self.m["skin"], "FACE", f"ear_{side}")
            inner = min(vv.co.x * sgn for vv in self.objs[f"EAR_{side}"].data.vertices)
            rr = [r * H for r in es["root_radii_H"]]
            rx = (inner + self.head_ring_params(self.t_of_z((z0 + z1) / 2))[0]) / 2
            self.sc.obj_from_bm(f"EAR_ROOT_{side}", bm_ellipsoid((sgn * rx, es["y_H"] * H, (z0 + z1) / 2), rr),
                                self.m["skin"], "FACE", f"ear_root_{side}")

    def build_hair(self):
        st, H = self.style["hair"], self.H
        sp = self.spec
        hair_top = self.lm["hair_top"]
        hair_lo, hair_hi = S.hair_width_m(sp)                     # v1.5.0: visuele range
        hair_half = (hair_lo + st.get("width_in_range", 0.0) * (hair_hi - hair_lo)) / 2
        vol = sp["hair"]["volume_beyond_skull_H"]

        def ang_interp(a_deg, front, side, back):
            # 90 = voor, 0/180 = zij, 270 = achter; cosinus-overgangen
            a = a_deg % 360
            if 0 <= a <= 180:
                k = math.sin(RAD(a))              # 0 zij -> 1 voor
                return side + (front - side) * k
            k = (-math.sin(RAD(a))) ** 2.5        # 0 zij -> 1 achter; pas ná het oor naar de nek zakken
            return side + (back - side) * k

        def t_min(a_deg):
            return ang_interp(a_deg, st["front_hairline_t"], st["side_hairline_t"], st["back_nape_t"])

        def thick(a_deg, t, t0):
            # slaapvolume absoluut t.o.v. de spec-hoofdbreedte (niet t.o.v. de optisch smallere schedel)
            w_here = self.head_ring_params(min(t, self.dome))[0]
            temple = vol["temples_each_side"] * H + max(0.0, self.head_half - w_here)
            mid = ang_interp(a_deg, st["front_thickness_H"] * H, temple, vol["back"] * H)
            edge = ang_interp(a_deg, st["edge_thickness_front_H"] * H, vol["above_ears"] * H, vol["nape"] * H)
            q = min(1.0, max(0.0, (t - t0) / st["edge_blend_t"]))
            q = q * q * (3 - 2 * q)
            base = edge + (mid - edge) * q
            topw = max(0.0, (t - 0.62) / 0.38) ** 2
            return base + (st["top_thickness_H"] * H - base) * topw

        seg, rows = 72, 28
        grid = []
        for i in range(rows):
            row = []
            for j in range(seg):
                a_deg = 360 * j / seg
                t0 = t_min(a_deg)
                t = t0 + (0.995 - t0) * (i / (rows - 1)) ** 0.9
                P = self.head_point(t, RAD(a_deg))
                row.append(P + self.head_normal(t, RAD(a_deg)) * thick(a_deg, t, t0))
            grid.append(row)
        top = Vector((0, self.axis_y, self.chin + H + st["top_thickness_H"] * H))
        bm = bm_loft(grid, None, top)
        cap = self.sc.obj_from_bm("HAIR_CAP", bm, self.m["hair"], "HAIR", "hair_cap")
        mod = cap.modifiers.new("shell", "SOLIDIFY")
        mod.thickness = st["shell_thickness_H"] * H
        mod.offset = -1.0
        self.objs["HAIR_CAP"] = cap

        def surf(a_deg, t, sink=0.4):
            t0 = t_min(a_deg)
            P = self.head_point(t, RAD(a_deg))
            N = self.head_normal(t, RAD(a_deg))
            return P + N * thick(a_deg, t, t0) * (1 - sink), N

        self.head_back_y = max(v.co.y for v in self.objs["HEAD"].data.vertices)
        def fit(bm, B, pin, d):
            """Pins en grenzen: haartop, haarbreedte en haarvolume achter uit de spec."""
            back_lim = self.head_back_y + vol["back"] * H
            if pin == "hair_top":
                mz = max(v.co.z for v in bm.verts)
                scale_about(bm, B, (hair_top - B.z) / (mz - B.z))
            elif pin == "hair_width":
                sgn = 1 if d.x > 0 else -1
                mx = max(v.co.x * sgn for v in bm.verts)
                scale_about(bm, B, (hair_half - B.x * sgn) / (mx - B.x * sgn))
            for _ in range(3):
                my = max(v.co.y for v in bm.verts)
                if my > back_lim and B.y < back_lim:
                    scale_about(bm, B, (back_lim - B.y) / (my - B.y))
                if pin != "hair_top":
                    mz = max(v.co.z for v in bm.verts)
                    if mz > hair_top - 0.002:
                        scale_about(bm, B, (hair_top - 0.002 - B.z) / (mz - B.z))
                if pin != "hair_width":
                    mx = max(abs(v.co.x) for v in bm.verts)
                    if mx > hair_half - 0.002:
                        scale_about(bm, B, (hair_half - 0.002 - abs(B.x)) / (mx - abs(B.x)))

        # haarstroming (v2): rijen overlappende brede lokken die samen het buitenoppervlak vormen.
        # Richting per positie: voorkant omhoog/naar achteren, zijkant naar achteren, achterkant omlaag.
        import random
        fl_st = st["flow"]
        rng = random.Random(fl_st["seed"])
        for ri, row in enumerate(fl_st["rows"]):
            a0, a1 = row.get("a_range", [0, 360])
            n = row["n"]
            for k in range(n):
                span = (a1 - a0) % 360 or 360
                a_deg = (a0 + span * (k + 0.5 + rng.uniform(-0.25, 0.25)) / n) % 360
                tt = row["t"] + rng.uniform(-0.02, 0.02)
                if tt < t_min(a_deg) + 0.03:
                    continue
                B, N = surf(a_deg, tt, sink=0.5)
                # stromingsrichting: gewogen tussen "naar achteren/omhoog" en "naar beneden" (achterkant)
                back = -math.sin(RAD(a_deg))                    # 1 = achterkant, -1 = voorkant
                g = max(0.0, back) ** 1.5
                flow = Vector((0, 1.0, fl_st["up"])) * (1 - g) + Vector((0, 0.45, -1.0)) * g
                flow = flow + Vector((math.cos(RAD(a_deg)) * fl_st["outward"], 0, 0))
                flow = (flow - N * flow.dot(N)).normalized()      # langs het oppervlak
                flow.rotate(Matrix.Rotation(RAD(rng.uniform(-18, 18)), 3, N))
                L = row["len"] * H * rng.uniform(0.85, 1.15)
                T = B + flow * L + N * row.get("tip_lift_H", 0.03) * H
                Cc = B + flow * L * 0.5 + N * row.get("lift_H", 0.045) * H
                bm = bm_lock(B, Cc, T, row["w"] * H * rng.uniform(0.9, 1.1), row["th"] * H, N,
                             width_shape=row.get("width_shape", 0.55),
                             wave=row.get("wave_H", 0.0) * H * rng.uniform(-1, 1), waves=row.get("waves", 1.0))
                fit(bm, B, None, flow)
                self.sc.obj_from_bm(f"HAIR_FLOW_{ri}_{k:02d}", bm, self.m["hair"], "HAIR", "hair_lock")

        # accentlokken: enkele duidelijk opstaande plukken (hero) en de pins op haartop/haarbreedte
        for lk in st["locks"]:
            B, N = surf(lk["a"], lk["t"], sink=0.55)
            d = Vector(lk["dir"]).normalized()
            T = B + d * lk["len"] * H
            Cc = B + d * lk["len"] * H * 0.5 + N * lk.get("lift_H", 0.03) * H + Vector(lk.get("bend", (0, 0, 0)))
            bm = bm_lock(B, Cc, T, lk["w"] * H, lk["th"] * H, N, width_shape=lk.get("width_shape", 0.55),
                         wave=lk.get("wave_H", 0.0) * H, waves=lk.get("waves", 1.0))
            fit(bm, B, lk.get("pin"), d)
            self.sc.obj_from_bm(f"HAIR_LOCK_{lk['id']}", bm, self.m["hair"], "HAIR", "hair_lock")

        # voorlokken: breed, over het voorhoofd naar Mahirs rechterkant (-X);
        # laagste tip exact op wenkbrauw-bovenkant + 0.10 H (spec-anker)
        eyes = sp["eyes"]
        E = self.E
        brow_top = (self.lm["eye_line"] + eyes["opening_height"]["E"] * E / 2
                    + eyes["brows"]["gap_above_eye"]["E"] * E + eyes["brows"]["thickness"]["E"] * E)
        for fl in st["forelocks"]:
            B, N = surf(fl["a"], fl["t"], sink=0.3)
            tz = brow_top + fl["tip_above_brow_H"] * H
            tx = fl["tip_x_H"] * H
            ty = self.face_y(abs(tx), self.t_of_z(tz)) - 0.005
            T = Vector((tx, ty, tz))
            mid = (B + T) / 2
            my_ = self.face_y(abs(mid.x), self.t_of_z(mid.z)) - fl.get("lift_H", 0.06) * H
            Cc = Vector((mid.x, min(mid.y, my_), mid.z))
            nref = Vector((0, -1, 0.35))
            bm = bm_lock(B, Cc, T, fl["w"] * H, fl["th"] * H, nref, width_shape=fl.get("width_shape", 0.4),
                         wave=fl.get("wave_H", 0.0) * H, waves=fl.get("waves", 1.0))
            # nergens lager dan het spec-anker (wenkbrauw-bovenkant + 0.10 H)
            floor_z = brow_top + 0.10 * H
            mz = min(v.co.z for v in bm.verts)
            if mz < floor_z:
                scale_about(bm, B, (B.z - floor_z) / (B.z - mz))
            self.sc.obj_from_bm(f"HAIR_FORELOCK_{fl['id']}", bm, self.m["hair"], "HAIR", "hair_forelock")
        self.brow_top = brow_top

    def build_neck_torso(self):
        sp, st, H = self.spec, self.style, self.H
        nk = st["neck"]
        nw = sp["head"]["neck"]["width_H"] * H / 2
        nd = nw * nk["depth_ratio"]
        z0 = self.lm["shoulder_line"] - 0.02
        z1 = self.chin + nk["top_t"] * H
        ny = nk["y_H"] * H
        seg = 32
        ring = lambda z: [Vector((nw * math.cos(2 * math.pi * j / seg), ny + nd * math.sin(2 * math.pi * j / seg), z))
                          for j in range(seg)]
        self.sc.obj_from_bm("NECK", bm_loft([ring(z0), ring(z1)], Vector((0, ny, z0)), Vector((0, ny, z1))),
                            self.m["skin"], "BODY", "neck")
        # romp
        crotch, sh = self.lm["crotch"], self.lm["shoulder_line"]
        hips_half = sp["shoulders"]["hips"]["m"] / 2
        waist_half = sp["shoulders"]["waist"]["H"] * H / 2
        rows = []
        for zf, w, yf, yb in st["torso"]["knots"]:
            ww = hips_half if w == "hips" else waist_half if w == "waist" else w * H
            rows.append((crotch + zf * (sh - crotch), ww, yf * H, yb * H))
        zs = [r[0] for r in rows]
        fw, ff, fb = pchip(zs, [r[1] for r in rows]), pchip(zs, [r[2] for r in rows]), pchip(zs, [r[3] for r in rows])
        zlist = sorted(set(zs + [crotch + (zs[-1] - crotch) * i / 44 for i in range(45)]))
        seg = 48
        rings = []
        for z in zlist[1:-1]:
            w, yf, yb = fw(z), ff(z), fb(z)
            ring = []
            for j in range(seg):
                a = 2 * math.pi * j / seg
                s = math.sin(a)
                y = yf * s if s >= 0 else -yb * s      # voor: yf < 0; achter: yb > 0
                ring.append(Vector((w * math.cos(a), y, z)))
            rings.append(ring)
        z_top = rows[-1][0]                      # bovenste knoop (nekbasis) mag iets boven de schouderlijn liggen
        torso = self.sc.obj_from_bm("TORSO", bm_loft(rings, Vector((0, 0, crotch)), Vector((0, 0, z_top))),
                                    self.m["mannequin"], "BODY", "torso")
        self.objs["TORSO"] = torso
        # deltoïden: buitenkant exact op het acromion (schouderbreedte), bovenkant op de schouderlijn
        rd = st["torso"]["deltoid_radius_H"] * H
        ax = sp["shoulders"]["body_acromion_to_acromion"]["m"] / 2
        for side, sgn in (("L", 1), ("R", -1)):
            c = (sgn * (ax - rd), 0, sh - rd)
            self.objs[f"DELTOID_{side}"] = self.sc.obj_from_bm(
                f"DELTOID_{side}", bm_ellipsoid(c, (rd, rd, rd)), self.m["mannequin"], "BODY", f"deltoid_{side}",
                location=c)

    def build_arms(self):
        sp, st, H = self.spec, self.style["arm"], self.H
        limbs = sp["limbs"]
        ang = RAD(sp["turnaround"]["arm_pose"]["angle_below_horizontal_deg"])
        bend = RAD(sp["turnaround"]["arm_pose"]["elbow_bend_deg_ignored"])
        # Schoudergewricht (spec v1.3.0, optie A): gewrichtscentrum en armstraal komen uit de spec,
        # via dezelfde afleiding als de templates (mm_spec.body_geometry).
        r_root = sp["turnaround"]["arm_pose"]["shoulder_joint"]["arm_radius_at_shoulder"]["m"]
        jx_mm, jz_mm = S.body_geometry(sp).arm_points_mm["shoulder_joint"]
        self.arm_joints = {}
        for side, sgn in (("L", 1), ("R", -1)):
            d = Vector((sgn * math.cos(ang), 0, -math.sin(ang)))
            J = Vector((sgn * jx_mm / 1000.0, 0, jz_mm / 1000.0))
            E_ = J + d * limbs["upper_arm"]["m"]
            f = (d * math.cos(bend) + Vector((0, -1, 0)) * math.sin(bend)).normalized()
            W = E_ + f * limbs["forearm"]["m"]
            self.arm_joints[side] = {"shoulder_joint": J, "elbow": E_, "wrist": W, "hand_dir": f}
            re, rw = st["elbow_radius_H"] * H, st["wrist_radius_H"] * H
            self.sc.obj_from_bm(f"SHOULDER_JOINT_{side}", bm_ellipsoid(J, (r_root,) * 3), self.m["mannequin"],
                                "ARMS", f"shoulder_joint_{side}", location=J)
            self.sc.obj_from_bm(f"UPPERARM_{side}", bm_capsule(J, E_, r_root, re), self.m["mannequin"], "ARMS",
                                f"upperarm_{side}")
            self.objs[f"ELBOW_{side}"] = self.sc.obj_from_bm(
                f"ELBOW_{side}", bm_ellipsoid(E_, (re,) * 3), self.m["mannequin"], "ARMS", f"elbow_{side}", location=E_)
            self.sc.obj_from_bm(f"FOREARM_{side}", bm_capsule(E_, W, re * 0.97, st["forearm_wrist_radius_H"] * H),
                                self.m["mannequin"], "ARMS", f"forearm_{side}")
            self.objs[f"WRIST_{side}"] = self.sc.obj_from_bm(
                f"WRIST_{side}", bm_ellipsoid(W, (rw,) * 3), self.m["skin"], "ARMS", f"wrist_{side}", location=W)
            self._build_hand(side, sgn, W, f)

    def _build_hand(self, side, sgn, W, f):
        sp, st, H = self.spec, self.style["arm"], self.H
        hl = sp["hands"]["length_wrist_to_middle_fingertip"]["m"]
        pw = sp["hands"]["palm_width"]["m"]
        ratio = float(str(sp["hands"]["palm_to_finger_ratio"]).split("/")[0]) / 100
        palm_len = hl * ratio
        wv = Vector((0, -1, 0))
        wv = (wv - f * wv.dot(f)).normalized()                 # breedte-as, duimkant naar voren
        n = f.cross(wv).normalized()
        if n.dot(Vector((-sgn, 0, -1))) < 0:
            n = -n                                             # handpalm naar de dij
        R = Matrix((wv, n, f)).transposed()                    # lokale x=breedte, y=dikte, z=lengte
        wrist = self.objs[f"WRIST_{side}"]
        wrist["mm_hand_dir"] = list(f)
        wrist["mm_hand_width_axis"] = list(wv)
        th = st["palm_thickness_H"] * H
        bm = bm_box((-pw / 2, -th / 2, 0), (pw / 2, th / 2, palm_len))
        bmesh.ops.transform(bm, matrix=R.to_4x4(), verts=bm.verts)
        bmesh.ops.translate(bm, verts=bm.verts, vec=W)
        palm = self.sc.obj_from_bm(f"HAND_PALM_{side}", bm, self.m["skin"], "ARMS", f"hand_{side}", smooth=False)
        bev = palm.modifiers.new("bevel", "BEVEL")
        bev.width = min(pw, th) * 0.35
        bev.segments = 4
        rf = st["finger_radius_H"] * H
        mid_len = hl - palm_len
        offs = {"index": 0.375, "middle": 0.125, "ring": -0.125, "pinky": -0.375}
        for fname, rel in st["finger_lengths_rel"].items():
            base = W + f * palm_len + wv * (offs[fname] * pw)
            L = mid_len * rel
            p1 = base + f * (L - rf * 0.92)                     # tip (p1 + r1) exact op palm_len + L
            self.sc.obj_from_bm(f"FINGER_{fname.upper()}_{side}", bm_capsule(base, p1, rf, rf * 0.92),
                                self.m["skin"], "ARMS", f"hand_{side}")
        tb = st["thumb"]
        tdir = (f * math.cos(RAD(tb["spread_deg"])) + wv * math.sin(RAD(tb["spread_deg"]))).normalized()
        t0 = W + f * (palm_len * tb["start_rel"]) + wv * (pw / 2)
        self.sc.obj_from_bm(f"THUMB_{side}", bm_capsule(t0, t0 + tdir * tb["length_H"] * H,
                                                         tb["radius_H"] * H, tb["radius_H"] * H * 0.9),
                            self.m["skin"], "ARMS", f"hand_{side}")

    def build_legs_shoes(self):
        sp, st, H = self.spec, self.style, self.H
        lg, sh_st = st["leg"], st["shoe"]
        xl = lg["center_x_H"] * H
        crotch, knee, ankle = self.lm["crotch"], self.lm["knee"], self.lm["ankle"]
        top = crotch + lg["thigh_top_z_frac"] * crotch
        rt, rk, rs, ra = (lg["thigh_radius_H"] * H, lg["knee_radius_H"] * H, lg["shin_radius_H"] * H,
                          lg["ankle_radius_H"] * H)
        shoe = sp["shoes"]
        sl, sw, shh = shoe["length_outsole"]["m"], shoe["width_ball"]["m"], shoe["height_incl_collar"]["m"]
        sole_t = shoe["sole_thickness"]["m"]
        heel = sh_st["heel_behind_ankle_H"] * H
        for side, sgn in (("L", 1), ("R", -1)):
            x = sgn * xl
            self.sc.obj_from_bm(f"THIGH_{side}", bm_capsule((x, 0, top), (x, 0, knee), rt, rk), self.m["mannequin"],
                                "LEGS", f"thigh_{side}")
            self.objs[f"KNEE_{side}"] = self.sc.obj_from_bm(
                f"KNEE_{side}", bm_ellipsoid((x, 0, knee), (rk,) * 3), self.m["mannequin"], "LEGS", f"knee_{side}",
                location=(x, 0, knee))
            self.sc.obj_from_bm(f"SHIN_{side}", bm_capsule((x, 0, knee), (x, 0, ankle), rs, ra), self.m["mannequin"],
                                "LEGS", f"shin_{side}")
            self.objs[f"ANKLE_{side}"] = self.sc.obj_from_bm(
                f"ANKLE_{side}", bm_ellipsoid((x, 0, ankle), (ra,) * 3), self.m["skin"], "LEGS", f"ankle_{side}",
                location=(x, 0, ankle))
            # schoen: lengte, breedte, hoogte en zooldikte exact uit de spec
            y_back, y_front = heel, heel - sl
            sole = self.sc.obj_from_bm(f"SHOE_SOLE_{side}", bm_box((x - sw / 2, y_front, 0), (x + sw / 2, y_back, sole_t)),
                                       self.m["sole"], "SHOES", f"shoe_{side}", smooth=False)
            bev = sole.modifiers.new("bevel", "BEVEL")
            bev.width = sh_st["sole_bevel_H"] * H
            bev.segments = 3
            ur = sh_st["upper_radii_rel"]
            bm = bm_ellipsoid((x, (y_front + y_back) / 2 - 0.03 * sl, sole_t), (sw * ur[0], sl * ur[1], shh * ur[2]))
            for vv in bm.verts:                                # onderste helft plat op de zool (niet door de vloer)
                vv.co.z = max(vv.co.z, sole_t * 0.5)
            self.sc.obj_from_bm(f"SHOE_UPPER_{side}", bm, self.m["shoe"], "SHOES", f"shoe_{side}")
            cr = sh_st["collar_radii_H"]
            seg = 32
            ring = lambda z: [Vector((x + cr[0] * H * math.cos(2 * math.pi * j / seg),
                                      cr[1] * H * 0.3 + cr[1] * H * math.sin(2 * math.pi * j / seg), z))
                              for j in range(seg)]
            self.sc.obj_from_bm(f"SHOE_COLLAR_{side}",
                                bm_loft([ring(sole_t), ring(shh)], Vector((x, cr[1] * H * 0.3, sole_t)),
                                        Vector((x, cr[1] * H * 0.3, shh))),
                                self.m["shoe"], "SHOES", f"shoe_{side}")

    # ---- landmarks (uit de spec, NIET uit de mesh) --------------------------------------
    def build_landmarks(self):
        g = S.body_geometry(self.spec)
        hg = S.head_geometry(self.spec)
        mm = lambda v: v / 1000.0
        xl = self.style["leg"]["center_x_H"] * self.H
        ex = self.spec["eyes"]["gap_between_eyes"]["E"] * self.E / 2 + self.E / 2
        ear_x = self.spec["head"]["width_with_ears"]["H"] * self.H / 2
        pts = {
            "LM_FLOOR": (0, 0, 0),
            "LM_CROTCH": (0, 0, mm(g.heights_mm["crotch"])),
            "LM_CHIN": (0, 0, self.chin),
            "LM_MOUTH": (0, 0, mm(g.heights_mm["mouth_line"])),
            "LM_NOSE_TIP": (0, 0, mm(g.heights_mm["nose_tip"])),
            "LM_EYE_LINE": (0, 0, mm(g.heights_mm["eye_line"])),
            "LM_SKULL_TOP": (0, 0, mm(g.heights_mm["skull_top"])),
            "LM_HAIR_TOP": (0, 0, mm(g.heights_mm["hair_top"])),
        }
        for side, sgn in (("L", 1), ("R", -1)):
            pts[f"LM_ANKLE_{side}"] = (sgn * xl, 0, mm(g.heights_mm["ankle"]))
            pts[f"LM_KNEE_{side}"] = (sgn * xl, 0, mm(g.heights_mm["knee"]))
            for k, lab in (("acromion", "SHOULDER"), ("elbow", "ELBOW"), ("wrist", "WRIST"), ("fingertip", "FINGERTIP")):
                x_mm, z_mm = g.arm_points_mm[k]
                pts[f"LM_{lab}_{side}"] = (sgn * mm(x_mm), 0, mm(z_mm))
            pts[f"LM_EYE_{side}"] = (sgn * ex, 0, mm(g.heights_mm["eye_line"]))
            pts[f"LM_EAR_TOP_{side}"] = (sgn * ear_x, 0, self.chin + mm(hg.heights_mm["ear_top"]))
            pts[f"LM_EAR_BOTTOM_{side}"] = (sgn * ear_x, 0, self.chin + mm(hg.heights_mm["ear_bottom"]))
        for n_, p in pts.items():
            e = bpy.data.objects.new(n_, None)
            e.empty_display_type = "PLAIN_AXES"
            e.empty_display_size = 0.02
            e.location = p
            e.hide_render = True
            e["mm_source"] = "modeling_spec.yaml"
            self.sc.colls["LANDMARKS"].objects.link(e)

    # ---- camera's en licht ----------------------------------------------------------------
    def build_cameras_lights(self):
        tr = self.spec["turnaround"]
        views = {"FRONT": 0, "THREE_QUARTER": 45, "LEFT": 90, "BACK": 180, "RIGHT": 270}
        D = 6.0
        for set_name, prefix in (("body", "CAM_"), ("head", "CAM_HEAD_")):
            g = S.geometry(self.spec, set_name)
            W, Hc = g.canvas
            anchor_z = 0.0 if set_name == "body" else self.chin
            cz = anchor_z + (g.anchor_y - Hc / 2) / g.px_per_mm / 1000.0
            for vname, deg in views.items():
                cam = bpy.data.cameras.new(f"{prefix}{vname}")
                cam.type = "ORTHO"
                cam.sensor_fit = "VERTICAL"
                cam.ortho_scale = Hc / g.px_per_mm / 1000.0
                cam.clip_start, cam.clip_end = 0.1, 20.0
                ob = bpy.data.objects.new(f"{prefix}{vname}", cam)
                th = RAD(deg)
                ob.location = (D * math.sin(th), -D * math.cos(th), cz)
                ob.rotation_euler = (RAD(90), 0, th)      # horizontaal, geen tilt
                ob["mm_set"] = set_name
                ob["mm_view"] = vname.lower()
                ob["mm_resolution"] = [W, Hc]
                self.sc.colls["CAMERAS"].objects.link(ob)
        sun = bpy.data.lights.new("KEY", "SUN")
        sun.energy = 2.2
        sun.angle = RAD(25)
        ob = bpy.data.objects.new("LIGHT_KEY", sun)
        ob.rotation_euler = (RAD(55), 0, RAD(-35))
        self.sc.colls["LIGHTS"].objects.link(ob)
        w = bpy.context.scene.world or bpy.data.worlds.new("World")
        bpy.context.scene.world = w
        w.use_nodes = True
        bg = w.node_tree.nodes["Background"]
        bg.inputs["Color"].default_value = (1, 1, 1, 1)
        bg.inputs["Strength"].default_value = 0.55

    def build(self):
        self.build_head()
        self.build_face()
        self.build_hair()
        self.build_neck_torso()
        self.build_arms()
        self.build_legs_shoes()
        self.build_landmarks()
        self.build_cameras_lights()
        scn = bpy.context.scene
        scn.unit_settings.system = "METRIC"
        scn.unit_settings.scale_length = 1.0
        scn["mm_character"] = self.name
        scn["mm_spec_version"] = self.spec["spec_version"]
        scn["mm_spec_sha256"] = S.spec_sha256(self.name)
        scn["mm_style_version"] = self.style["style_version"]
        scn["mm_style_sha256"] = hashlib.sha256(style_path(self.name).read_bytes()).hexdigest()
        scn["mm_builder_version"] = BUILDER_VERSION
        scn["mm_coordinate_system"] = ("+Z omhoog, vloer Z=0, middellijn X=0, +X = linkerkant character, "
                                       "-Y = voorkant, Y=0 = loodlijn; 1 BU = 1 m")
        return self


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def script_args() -> list[str]:
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
