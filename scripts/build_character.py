"""Build the low-poly girl from the reference image (Modul Praktikum VA 1).

The proportions and palette are measured from low-poly-girl.jpg:
    total height ~1.75 m, head ~24% of height, bob hair, red tee, navy jeans,
    white sneakers with black collar.

Run headless:
    blender.exe -b "C:\\blender-test\\praktikum-va.blend" --python "C:\\blender-test\\scripts\\build_character.py"
"""

import math

import bmesh
import bpy
from mathutils import Vector

KARAKTER = bpy.data.collections.get("Karakter")
if KARAKTER is None:
    KARAKTER = bpy.data.collections.new("Karakter")
    bpy.context.scene.collection.children.link(KARAKTER)


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def srgb(hexstr):
    hexstr = hexstr.lstrip("#")
    r, g, b = [int(hexstr[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]

    def lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return (lin(r), lin(g), lin(b), 1.0)


def make_mat(name, hexstr, rough=0.7, metallic=0.0, spec=0.35):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = srgb(hexstr)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metallic
    try:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    except Exception:
        pass
    mat.diffuse_color = srgb(hexstr)
    return mat


def new_obj(name, verts, faces, mat=None):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    KARAKTER.objects.link(obj)
    if mat:
        obj.data.materials.append(mat)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    return obj


def ring_pts(z, rx, ry, n=12, exp=2.4, cx=0.0, cy=0.0):
    pts = []
    for i in range(n):
        t = 2.0 * math.pi * i / n
        c, s = math.cos(t), math.sin(t)
        x = rx * math.copysign(abs(c) ** (2.0 / exp), c)
        y = ry * math.copysign(abs(s) ** (2.0 / exp), s)
        pts.append((cx + x, cy + y, z))
    return pts


def tube_from_rings(name, rings, mat, cap_start=True, cap_end=True):
    n = len(rings[0])
    verts = [p for r in rings for p in r]
    faces = []
    for k in range(len(rings) - 1):
        a = k * n
        b = (k + 1) * n
        for i in range(n):
            j = (i + 1) % n
            faces.append((a + i, a + j, b + j, b + i))
    if cap_start:
        faces.append(tuple(reversed(range(n))))
    if cap_end:
        base = (len(rings) - 1) * n
        faces.append(tuple(base + i for i in range(n)))
    return new_obj(name, verts, faces, mat)


def loft_y(name, sections, mat, cap_start=True, cap_end=True):
    """Loft closed XZ cross sections along Y. sections = [(y, [(x, z), ...])]."""
    n = len(sections[0][1])
    verts = [(x, y, z) for y, pts in sections for (x, z) in pts]
    faces = []
    for k in range(len(sections) - 1):
        a = k * n
        b = (k + 1) * n
        for i in range(n):
            j = (i + 1) % n
            faces.append((a + i, a + j, b + j, b + i))
    if cap_start:
        faces.append(tuple(reversed(range(n))))
    if cap_end:
        base = (len(sections) - 1) * n
        faces.append(tuple(base + i for i in range(n)))
    return new_obj(name, verts, faces, mat)


def add_box(name, center, size, mat, rot=(0.0, 0.0, 0.0)):
    """Box with its origin at its own centre (safe to rotate)."""
    sx, sy, sz = [s / 2.0 for s in size]
    verts = [
        (-sx, -sy, -sz),
        (sx, -sy, -sz),
        (sx, sy, -sz),
        (-sx, sy, -sz),
        (-sx, -sy, sz),
        (sx, -sy, sz),
        (sx, sy, sz),
        (-sx, sy, sz),
    ]
    faces = [
        (0, 1, 2, 3),
        (4, 7, 6, 5),
        (0, 4, 5, 1),
        (1, 5, 6, 2),
        (2, 6, 7, 3),
        (3, 7, 4, 0),
    ]
    obj = new_obj(name, verts, faces, mat)
    obj.location = center
    obj.rotation_euler = rot
    return obj


def plate_y(name, cx, cz, rx, rz, depth, mat, n=10, exp=2.5, y=None):
    """Flat oval plate facing -Y (eyes)."""
    if y is None:
        y = face_front_y(cx, cz) - 0.002
    front = y - depth / 2.0
    back = y + depth / 2.0
    rings = []
    for yy in (front, back):
        pts = []
        for i in range(n):
            a = 2.0 * math.pi * i / n
            c, s = math.cos(a), math.sin(a)
            px = rx * math.copysign(abs(c) ** (2.0 / exp), c)
            pz = rz * math.copysign(abs(s) ** (2.0 / exp), s)
            pts.append((cx + px, yy, cz + pz))
        rings.append(pts)
    verts = rings[0] + rings[1]
    faces = []
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))
    faces.append(tuple(reversed(range(n))))
    faces.append(tuple(n + i for i in range(n)))
    return new_obj(name, verts, faces, mat)


def tag_part(obj, name):
    vg = obj.vertex_groups.new(name=f"PART_{name}")
    vg.add([v.index for v in obj.data.vertices], 1.0, "REPLACE")


def join_objects(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objs:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    joined = bpy.context.object
    joined.name = name
    return joined


def apply_modifier(obj, mod):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)


def add_uv_sphere(name, segments, rings, scale, location, mat):
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=segments, ring_count=rings, radius=1.0, location=location
    )
    obj = bpy.context.object
    obj.name = name
    for v in obj.data.vertices:
        v.co.x *= scale[0]
        v.co.y *= scale[1]
        v.co.z *= scale[2]
    obj.data.update()
    for coll in list(obj.users_collection):
        coll.objects.unlink(obj)
    KARAKTER.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


# ---------------------------------------------------------------------------
# clean previous character objects
# ---------------------------------------------------------------------------
for obj in list(KARAKTER.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)


# ---------------------------------------------------------------------------
# materials measured from the reference image
# ---------------------------------------------------------------------------
M_SKIN = make_mat("Kulit", "#C99672", 0.85, spec=0.20)
M_SKIN_DARK = make_mat("Kulit Gelap", "#B07E5C", 0.85, spec=0.20)
M_HAIR = make_mat("Rambut", "#523424", 0.78, spec=0.25)
M_HAIR_DARK = make_mat("Rambut Gelap", "#3A2518", 0.82, spec=0.20)
M_SHIRT = make_mat("Kaos Merah", "#96362E", 0.88, spec=0.18)
M_SHIRT_DARK = make_mat("Kaos Gelap", "#8A3129", 0.88, spec=0.18)
M_JEANS = make_mat("Jeans", "#2A3148", 0.90, spec=0.18)
M_JEANS_DARK = make_mat("Jeans Gelap", "#252B40", 0.90, spec=0.18)
M_WHITE = make_mat("Sepatu Putih", "#CFCFD1", 0.70, spec=0.25)
M_BLACK = make_mat("Sepatu Hitam", "#1C1C1E", 0.70, spec=0.25)
M_LACE = make_mat("Sepatu Laces", "#BEBEC0", 0.75, spec=0.25)
M_EYE = make_mat("Mata", "#332015", 0.92, spec=0.08)
M_MOUTH = make_mat("Mulut", "#7B4A40", 0.85, spec=0.10)
M_BROW = make_mat("Alis", "#4A2F1E", 0.88, spec=0.08)


# ---------------------------------------------------------------------------
# head
# ---------------------------------------------------------------------------
# (z, rx, ry, cy) - big stylised head, ~24% of total height
HEAD_RINGS = [
    (1.375, 0.032, 0.044, -0.004),
    (1.393, 0.058, 0.072, -0.004),
    (1.420, 0.090, 0.104, -0.003),
    (1.455, 0.114, 0.123, 0.000),
    (1.495, 0.138, 0.138, 0.003),
    (1.535, 0.146, 0.144, 0.005),
    (1.575, 0.144, 0.141, 0.008),
    (1.615, 0.134, 0.132, 0.010),
    (1.650, 0.113, 0.111, 0.012),
    (1.675, 0.074, 0.074, 0.012),
    (1.688, 0.030, 0.030, 0.012),
]
HEAD_EXP = 3.0


def face_front_y(x, z):
    rings = HEAD_RINGS
    z = min(max(z, rings[0][0]), rings[-1][0])
    for i in range(len(rings) - 1):
        z0, rx0, ry0, cy0 = rings[i]
        z1, rx1, ry1, cy1 = rings[i + 1]
        if z0 <= z <= z1:
            t = (z - z0) / (z1 - z0)
            rx = rx0 + (rx1 - rx0) * t
            ry = ry0 + (ry1 - ry0) * t
            cy = cy0 + (cy1 - cy0) * t
            u = min(abs(x) / rx, 0.999)
            return cy - ry * (1.0 - u**HEAD_EXP) ** (1.0 / HEAD_EXP)
    return -0.13


head = tube_from_rings(
    "Kepala",
    [ring_pts(z, rx, ry, n=12, exp=HEAD_EXP, cy=cy) for z, rx, ry, cy in HEAD_RINGS],
    M_SKIN,
)
tag_part(head, "head")

neck = tube_from_rings(
    "Leher",
    [ring_pts(z, r, r, n=8, exp=2.2) for z, r in [(1.250, 0.054), (1.300, 0.048), (1.360, 0.048), (1.410, 0.051)]],
    M_SKIN,
)
tag_part(neck, "neck")


# ---------------------------------------------------------------------------
# hair: bob cap with a side-swept hairline
# ---------------------------------------------------------------------------
HAIR_PROFILE = [
    (1.300, 0.134, 0.142, 0.010),
    (1.340, 0.162, 0.168, 0.012),
    (1.400, 0.180, 0.187, 0.014),
    (1.460, 0.188, 0.195, 0.016),
    (1.520, 0.190, 0.197, 0.018),
    (1.580, 0.186, 0.193, 0.020),
    (1.640, 0.174, 0.181, 0.022),
    (1.690, 0.146, 0.153, 0.024),
    (1.730, 0.096, 0.102, 0.024),
    (1.752, 0.024, 0.026, 0.024),
]


def hair_profile(z):
    z = min(max(z, HAIR_PROFILE[0][0]), HAIR_PROFILE[-1][0])
    for i in range(len(HAIR_PROFILE) - 1):
        z0, rx0, ry0, cy0 = HAIR_PROFILE[i]
        z1, rx1, ry1, cy1 = HAIR_PROFILE[i + 1]
        if z0 <= z <= z1:
            t = (z - z0) / (z1 - z0)
            return (
                rx0 + (rx1 - rx0) * t,
                ry0 + (ry1 - ry0) * t,
                cy0 + (cy1 - cy0) * t,
            )
    return HAIR_PROFILE[-1][1:]


def hairline_z(x):
    """Hairline across the forehead: high on -X, swept down to +X."""
    pts = [
        (-0.160, 1.530),
        (-0.120, 1.595),
        (-0.080, 1.625),
        (-0.042, 1.635),
        (-0.010, 1.618),
        (0.022, 1.598),
        (0.060, 1.590),
        (0.105, 1.572),
        (0.160, 1.540),
    ]
    if x <= pts[0][0]:
        return pts[0][1]
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        if x0 <= x <= x1:
            t = (x - x0) / (x1 - x0)
            return z0 + (z1 - z0) * t
    return pts[-1][1]


def smoothstep(edge0, edge1, x):
    t = min(max((x - edge0) / (edge1 - edge0), 0.0), 1.0)
    return t * t * (3.0 - 2.0 * t)


N_HAIR = 24
HAIR_ROWS = 9
hair_verts = []
for i in range(N_HAIR):
    th = 2.0 * math.pi * i / N_HAIR
    cx_, cy_ = math.cos(th), math.sin(th)
    if cy_ < 0.0:
        s = smoothstep(0.0, 0.80, -cy_)
        bz = 1.355
        for _ in range(3):
            rx, ry, cyy = hair_profile(bz)
            bz = 1.355 * (1.0 - s) + hairline_z(rx * cx_) * s
    else:
        bz = 1.355 - 0.020 * (cy_ ** 2)
    for j in range(HAIR_ROWS):
        t = j / (HAIR_ROWS - 1)
        z = bz + (1.748 - bz) * (t ** 0.92)
        rx, ry, cyy = hair_profile(z)
        hair_verts.append((rx * cx_, cyy + ry * cy_, z))

hair_faces = []
for i in range(N_HAIR):
    i2 = (i + 1) % N_HAIR
    for j in range(HAIR_ROWS - 1):
        a = i * HAIR_ROWS + j
        b = i2 * HAIR_ROWS + j
        hair_faces.append((a, b, b + 1, a + 1))

top_index = len(hair_verts)
hair_verts.append((0.0, 0.024, 1.754))
for i in range(N_HAIR):
    i2 = (i + 1) % N_HAIR
    a = i * HAIR_ROWS + (HAIR_ROWS - 1)
    b = i2 * HAIR_ROWS + (HAIR_ROWS - 1)
    hair_faces.append((a, b, top_index))

hair = new_obj("Rambut", hair_verts, hair_faces, M_HAIR)
sol = hair.modifiers.new("Solidify", "SOLIDIFY")
sol.thickness = 0.017
sol.offset = 0.0
apply_modifier(hair, sol)
tag_part(hair, "hair")


# ---------------------------------------------------------------------------
# face
# ---------------------------------------------------------------------------
for side, tag in ((1, "L"), (-1, "R")):
    eye = plate_y(
        f"Mata_{tag}", side * 0.060, 1.540, 0.0145, 0.0205, 0.006, M_EYE, n=12, exp=3.6
    )
    tag_part(eye, "face")

    brow = add_box(
        f"Alis_{tag}",
        (side * 0.061, face_front_y(side * 0.061, 1.578) - 0.001, 1.578),
        (0.044, 0.010, 0.0095),
        M_BROW,
        rot=(0.0, -side * 0.06, 0.0),
    )
    tag_part(brow, "face")

# nose: long subtle ridge with a small flat tip
nose = new_obj(
    "Hidung",
    [
        (-0.012, face_front_y(-0.012, 1.535) + 0.001, 1.535),
        (0.012, face_front_y(0.012, 1.535) + 0.001, 1.535),
        (-0.015, face_front_y(-0.015, 1.500) + 0.001, 1.500),
        (0.015, face_front_y(0.015, 1.500) + 0.001, 1.500),
        (0.0, face_front_y(0.0, 1.533) - 0.003, 1.533),
        (0.0, face_front_y(0.0, 1.502) - 0.0075, 1.502),
    ],
    [(0, 1, 4), (0, 4, 5, 2), (1, 3, 5, 4), (2, 5, 3), (0, 2, 3, 1)],
    M_SKIN,
)
tag_part(nose, "face")

# mouth: thin, slightly smiling line
M_XS = [-0.023, -0.013, 0.0, 0.013, 0.023]
M_ZS = [1.452, 1.4495, 1.4475, 1.4495, 1.452]
m_verts = []
for x, z in zip(M_XS, M_ZS):
    yf = face_front_y(x, z) - 0.004
    yb = yf + 0.005
    m_verts += [
        (x, yf, z + 0.0025),
        (x, yf, z - 0.0025),
        (x, yb, z + 0.0025),
        (x, yb, z - 0.0025),
    ]
m_faces = []
for i in range(4):
    a = i * 4
    b = (i + 1) * 4
    m_faces.append((a + 0, b + 0, b + 1, a + 1))
    m_faces.append((a + 2, a + 3, b + 3, b + 2))
    m_faces.append((a + 0, a + 2, b + 2, b + 0))
    m_faces.append((a + 1, b + 1, b + 3, a + 3))
m_faces.append((0, 1, 3, 2))
a = 16
m_faces.append((a + 0, a + 2, a + 3, a + 1))
mouth = new_obj("Mulut", m_verts, m_faces, M_MOUTH)
tag_part(mouth, "face")


# ---------------------------------------------------------------------------
# torso / shirt
# ---------------------------------------------------------------------------
TORSO_RINGS = [
    (0.842, 0.189, 0.124),
    (0.860, 0.184, 0.119),
    (0.900, 0.178, 0.114),
    (0.960, 0.170, 0.108),
    (1.020, 0.163, 0.103),
    (1.100, 0.169, 0.107),
    (1.170, 0.179, 0.114),
    (1.225, 0.181, 0.115),
    (1.245, 0.172, 0.109),
    (1.265, 0.150, 0.100),
    (1.282, 0.112, 0.086),
    (1.292, 0.082, 0.070),
]
torso = tube_from_rings(
    "Badan",
    [ring_pts(z, rx, ry, n=12, exp=2.6) for z, rx, ry in TORSO_RINGS],
    M_SHIRT,
)
tag_part(torso, "torso")

# small shoulder caps blend the sleeve tops into the torso
for side in (1, -1):
    shoulder = add_uv_sphere(
        f"Bahu_{'L' if side > 0 else 'R'}",
        10,
        6,
        (0.065, 0.068, 0.040),
        (side * 0.158, 0.0, 1.225),
        M_SHIRT,
    )
    tag_part(shoulder, "torso")

collar = tube_from_rings(
    "Kerah",
    [ring_pts(z, rx, ry, n=12, exp=2.6) for z, rx, ry in [(1.284, 0.096, 0.080), (1.301, 0.089, 0.074)]],
    M_SHIRT_DARK,
    cap_start=False,
    cap_end=False,
)
tag_part(collar, "torso")


# ---------------------------------------------------------------------------
# arms, sleeves, hands
# ---------------------------------------------------------------------------
ARM_ANGLE = math.radians(48.0)
S = Vector((0.170, 0.0, 1.240))
D = Vector((math.cos(ARM_ANGLE), 0.0, -math.sin(ARM_ANGLE)))
U = Vector((0.0, 1.0, 0.0))
V = D.cross(U).normalized()


def arm_ring(side, t, rv, ru, n=8, exp=2.5):
    pts = []
    for i in range(n):
        a = 2.0 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        v = rv * math.copysign(abs(c) ** (2.0 / exp), c)
        u = ru * math.copysign(abs(s) ** (2.0 / exp), s)
        p = S + D * t + V * v + U * u
        pts.append((p.x * side, p.y, p.z))
    return pts


for side in (1, -1):
    suffix = "L" if side > 0 else "R"
    sleeve = tube_from_rings(
        f"Lengan_Baju_{suffix}",
        [
            arm_ring(side, 0.000, 0.034, 0.050),
            arm_ring(side, 0.035, 0.052, 0.058),
            arm_ring(side, 0.090, 0.062, 0.064),
            arm_ring(side, 0.160, 0.060, 0.061),
            arm_ring(side, 0.180, 0.062, 0.063),
        ],
        M_SHIRT,
        cap_start=False,
    )
    tag_part(sleeve, f"sleeve.{suffix}")

    arm = tube_from_rings(
        f"Lengan_Kulit_{suffix}",
        [
            arm_ring(side, 0.100, 0.050, 0.049),
            arm_ring(side, 0.160, 0.048, 0.047),
            arm_ring(side, 0.250, 0.045, 0.044),
            arm_ring(side, 0.320, 0.041, 0.040),
            arm_ring(side, 0.400, 0.037, 0.036),
            arm_ring(side, 0.440, 0.034, 0.033),
        ],
        M_SKIN,
    )
    tag_part(arm, f"arm.{suffix}")

    # palm
    palm_rings = [
        arm_ring(side, 0.440, 0.026, 0.011, n=8, exp=3.0),
        arm_ring(side, 0.470, 0.032, 0.012, n=8, exp=3.0),
        arm_ring(side, 0.510, 0.034, 0.012, n=8, exp=3.0),
        arm_ring(side, 0.540, 0.032, 0.011, n=8, exp=3.0),
    ]
    palm = tube_from_rings(f"Tangan_Palm_{suffix}", palm_rings, M_SKIN)

    # four fingers
    finger_data = [
        (-0.021, 0.058, 0.0105),
        (-0.007, 0.070, 0.0110),
        (0.007, 0.066, 0.0105),
        (0.021, 0.054, 0.0095),
    ]
    hand_parts = [palm]
    for fi, (v_off, length, width) in enumerate(finger_data):
        splay = v_off * 0.16
        fdir = (D + V * splay).normalized()
        base = S + D * 0.532 + V * v_off
        rings = []
        for t, w in [(0.0, width), (length * 0.55, width * 0.92), (length, width * 0.64)]:
            pts = []
            for i in range(6):
                a = 2.0 * math.pi * i / 6
                c, s = math.cos(a), math.sin(a)
                v = w * math.copysign(abs(c) ** (2.0 / 3.0), c)
                u = 0.0070 * math.copysign(abs(s) ** (2.0 / 3.0), s)
                p = base + fdir * t + V * v + U * u
                pts.append((p.x * side, p.y, p.z))
            rings.append(pts)
        hand_parts.append(
            tube_from_rings(f"Jari_{suffix}_{fi}", rings, M_SKIN)
        )

    # thumb on the inner side
    tb = S + D * 0.485 - V * 0.030 - U * 0.002
    td = (D * 0.35 - V * 0.90 - U * 0.18).normalized()
    tv = td.cross(U).normalized()
    thumb_rings = []
    for t, r in [(0.0, 0.013), (0.024, 0.012), (0.046, 0.008)]:
        pts = []
        for i in range(6):
            a = 2.0 * math.pi * i / 6
            p = tb + td * t + tv * (r * math.cos(a)) + U * (r * 0.85 * math.sin(a))
            pts.append((p.x * side, p.y, p.z))
        thumb_rings.append(pts)
    hand_parts.append(tube_from_rings(f"Ibu_Jari_{suffix}", thumb_rings, M_SKIN))

    hand = join_objects(hand_parts, f"Tangan_{suffix}")
    tag_part(hand, f"hand.{suffix}")


# ---------------------------------------------------------------------------
# jeans: two tapered legs + waistband
# ---------------------------------------------------------------------------
LEG_DATA = [
    (0.850, 0.094, 0.104, 0.086, 0.000),
    (0.800, 0.094, 0.106, 0.087, 0.000),
    (0.760, 0.093, 0.104, 0.088, -0.001),
    (0.720, 0.090, 0.101, 0.089, -0.002),
    (0.680, 0.086, 0.098, 0.089, -0.003),
    (0.600, 0.081, 0.093, 0.090, -0.005),
    (0.520, 0.074, 0.086, 0.089, -0.007),
    (0.460, 0.067, 0.079, 0.088, -0.008),
    (0.420, 0.062, 0.074, 0.088, -0.006),
    (0.380, 0.058, 0.070, 0.088, 0.000),
    (0.320, 0.054, 0.067, 0.089, 0.004),
    (0.260, 0.049, 0.060, 0.090, 0.003),
    (0.200, 0.043, 0.052, 0.090, 0.001),
    (0.140, 0.036, 0.045, 0.090, 0.000),
    (0.105, 0.036, 0.044, 0.090, 0.000),
]
for side in (1, -1):
    suffix = "L" if side > 0 else "R"
    rings = []
    for z, rx, ry, cx, cy in LEG_DATA:
        rings.append(ring_pts(z, rx, ry, n=8, exp=2.4, cx=side * cx, cy=cy))
    leg = tube_from_rings(f"Jeans_Kaki_{suffix}", rings, M_JEANS)
    tag_part(leg, f"leg.{suffix}")

waist = tube_from_rings(
    "Jeans_Waistband",
    [ring_pts(z, rx, ry, n=12, exp=2.5) for z, rx, ry in [(0.805, 0.182, 0.117), (0.846, 0.183, 0.118)]],
    M_JEANS_DARK,
    cap_start=True,
    cap_end=True,
)
tag_part(waist, "pelvis")

# fly seam
fly = add_box(
    "Jeans_Fly",
    (0.0, -0.110, 0.780),
    (0.004, 0.004, 0.050),
    M_JEANS_DARK,
)
tag_part(fly, "pelvis")

# back pockets
for side in (1, -1):
    pocket = add_box(
        f"Jeans_Pocket_{'L' if side > 0 else 'R'}",
        (side * 0.064, 0.106, 0.790),
        (0.050, 0.003, 0.034),
        M_JEANS_DARK,
    )
    tag_part(pocket, f"leg.{'L' if side > 0 else 'R'}")


# ---------------------------------------------------------------------------
# sneakers
# ---------------------------------------------------------------------------
SHOE_SECTIONS = [
    (0.072, 0.036, 0.022, 0.098),
    (0.058, 0.050, 0.022, 0.112),
    (0.030, 0.057, 0.022, 0.118),
    (0.000, 0.060, 0.022, 0.113),
    (-0.038, 0.062, 0.022, 0.102),
    (-0.078, 0.061, 0.022, 0.089),
    (-0.118, 0.057, 0.022, 0.082),
    (-0.158, 0.050, 0.022, 0.076),
    (-0.184, 0.036, 0.022, 0.070),
]


def shoe_upper_section(xc, hw, z0, top):
    return [
        (xc - hw * 0.86, z0),
        (xc + hw * 0.86, z0),
        (xc + hw, z0 + 0.012),
        (xc + hw * 0.97, z0 + (top - z0) * 0.72),
        (xc + hw * 0.55, top),
        (xc - hw * 0.55, top),
        (xc - hw * 0.97, z0 + (top - z0) * 0.72),
        (xc - hw, z0 + 0.012),
    ]


def shoe_sole_section(xc, hw):
    return [
        (xc - hw, 0.0),
        (xc + hw, 0.0),
        (xc + hw, 0.024),
        (xc - hw, 0.024),
    ]


for side in (1, -1):
    suffix = "L" if side > 0 else "R"
    xc = side * 0.090
    parts = []

    upper = loft_y(
        f"Sepatu_Upper_{suffix}",
        [(y, shoe_upper_section(xc, hw, z0, top)) for y, hw, z0, top in SHOE_SECTIONS],
        M_WHITE,
    )
    upper.data.materials.append(M_BLACK)
    for poly in upper.data.polygons:
        c = poly.center
        if abs(c.x - xc) < 0.040 and -0.100 < c.y < 0.028 and c.z > 0.088:
            poly.material_index = 1
    parts.append(upper)

    sole = loft_y(
        f"Sepatu_Sole_{suffix}",
        [(y, shoe_sole_section(xc, hw * 1.03)) for y, hw, z0, top in SHOE_SECTIONS],
        M_BLACK,
    )
    parts.append(sole)

    collar = tube_from_rings(
        f"Sepatu_Collar_{suffix}",
        [
            ring_pts(z, 0.046, 0.050, n=8, exp=2.2, cx=xc, cy=0.012)
            for z in (0.106, 0.124)
        ],
        M_BLACK,
    )
    parts.append(collar)

    tongue = add_box(
        f"Sepatu_Tongue_{suffix}",
        (xc, -0.050, 0.104),
        (0.040, 0.012, 0.038),
        M_BLACK,
        rot=(math.radians(-18.0), 0.0, 0.0),
    )
    parts.append(tongue)

    heel = add_box(
        f"Sepatu_Heel_{suffix}",
        (xc, 0.070, 0.095),
        (0.028, 0.010, 0.032),
        M_BLACK,
    )
    parts.append(heel)

    shoe = join_objects(parts, f"Sepatu_{suffix}")
    tag_part(shoe, f"shoe.{suffix}")


# ---------------------------------------------------------------------------
# join, flat shade, origin
# ---------------------------------------------------------------------------
all_parts = [obj for obj in KARAKTER.objects if obj.type == "MESH"]
character = join_objects(all_parts, "Karakter")
for poly in character.data.polygons:
    poly.use_smooth = False

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.select_all(action="DESELECT")
character.select_set(True)
bpy.context.view_layer.objects.active = character
bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
character["tinggi"] = 1.75
character["sumber"] = "Modul Praktikum VA 1"

print("CHARACTER", len(character.data.vertices), "verts", len(character.data.polygons), "faces")
print("DIM", tuple(round(v, 3) for v in character.dimensions))
print("MATERIALS", [m.name for m in character.data.materials])
print("PARTS", sorted(g.name for g in character.vertex_groups))

bpy.ops.wm.save_as_mainfile(filepath=r"C:\blender-test\praktikum-va.blend")
print("SAVED", bpy.data.filepath)
