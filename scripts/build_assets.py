"""Build Modul 2 assets and the street environment.

Run headless:
    blender.exe -b "C:\\blender-test\\praktikum-va.blend" --python "C:\\blender-test\\scripts\\build_assets.py"
"""

import math

import bmesh
import bpy
from mathutils import Vector

ASET = bpy.data.collections["Aset"]
ENV = bpy.data.collections["Environment"]


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def srgb(hexstr):
    hexstr = hexstr.lstrip("#")
    r, g, b = [int(hexstr[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]

    def lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return (lin(r), lin(g), lin(b), 1.0)


def make_mat(name, hexstr, rough=0.7, metallic=0.0, emit=None, emit_strength=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    color = srgb(hexstr)
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metallic
    if emit is not None:
        bsdf.inputs["Emission Color"].default_value = srgb(emit)
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    mat.diffuse_color = color
    return mat


def new_obj(name, verts, faces, mats, coll, mat_index=None):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    for mat in mats:
        obj.data.materials.append(mat)
    if mat_index:
        for poly, idx in zip(obj.data.polygons, mat_index):
            poly.material_index = idx
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    return obj


def box(name, center, size, mat, coll, rot=(0, 0, 0)):
    cx, cy, cz = center
    sx, sy, sz = [s / 2.0 for s in size]
    verts = [
        (cx - sx, cy - sy, cz - sz),
        (cx + sx, cy - sy, cz - sz),
        (cx + sx, cy + sy, cz - sz),
        (cx - sx, cy + sy, cz - sz),
        (cx - sx, cy - sy, cz + sz),
        (cx + sx, cy - sy, cz + sz),
        (cx + sx, cy + sy, cz + sz),
        (cx - sx, cy + sy, cz + sz),
    ]
    faces = [
        (0, 1, 2, 3),
        (4, 7, 6, 5),
        (0, 4, 5, 1),
        (1, 5, 6, 2),
        (2, 6, 7, 3),
        (3, 7, 4, 0),
    ]
    obj = new_obj(name, verts, faces, [mat], coll)
    obj.rotation_euler = rot
    return obj


def cylinder(name, radius, depth, center, mat, coll, verts=12, rot=(0, 0, 0), scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=verts, radius=radius, depth=depth, location=center, rotation=rot
    )
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    coll.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def ico(name, radius, center, mat, coll, subdiv=1, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdiv, radius=radius, location=center)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    coll.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objs:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    joined = bpy.context.object
    joined.name = name
    return joined


def clear_collection(coll):
    for obj in list(coll.objects):
        bpy.data.objects.remove(obj, do_unlink=True)


clear_collection(ASET)
clear_collection(ENV)
bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)


# ---------------------------------------------------------------------------
# materials
# ---------------------------------------------------------------------------
M_ASPHALT = make_mat("Aspal", "#33343A", 0.95)
M_SIDEWALK = make_mat("Trotoar", "#9C9A92", 0.90)
M_CURB = make_mat("Kerb", "#B5B2A8", 0.85)
M_PAINT = make_mat("Cat Jalan", "#E9E7DC", 0.80)
M_GRASS = make_mat("Rumput", "#6E7F5C", 0.95)
M_BUILD_A = make_mat("Gedung A", "#9A8E7C", 0.90)
M_BUILD_B = make_mat("Gedung B", "#7E8A96", 0.90)
M_BUILD_C = make_mat("Gedung C", "#A98D7B", 0.90)
M_ROOF = make_mat("Atap", "#55504A", 0.90)

M_GLASS = make_mat("Kaca Mobil", "#18222E", 0.15, 0.35)
M_TIRE = make_mat("Ban", "#161616", 0.90)
M_RIM = make_mat("Velg", "#9DA0A3", 0.35, 0.75)
M_BUMPER = make_mat("Bumper", "#3A3B3D", 0.65, 0.2)
M_HEADLIGHT = make_mat("Lampu Depan", "#FFF6C8", 0.25, 0.0, "#FFF0A0", 3.0)
M_TAILLIGHT = make_mat("Lampu Belakang", "#8E1B12", 0.30, 0.0, "#FF2A1A", 2.0)
M_PLATE = make_mat("Plat Nomor", "#EDEDE5", 0.60)

M_TRUNK = make_mat("Batang Pohon", "#6B4A2F", 0.90)
M_LEAF_A = make_mat("Daun A", "#4F7A3A", 0.85)
M_LEAF_B = make_mat("Daun B", "#5E8C44", 0.85)
M_POLE = make_mat("Tiang Lampu", "#6E7276", 0.45, 0.6)
M_HOUSING = make_mat("Housing Lampu", "#24262A", 0.55, 0.3)
M_LENS_OFF = make_mat("Lensa Gelap", "#2A1414", 0.40)
M_LENS_RED = make_mat("Lampu Merah", "#3A1210", 0.30, 0.0, "#FF2015", 4.0)
M_LENS_GREEN = make_mat("Lampu Hijau", "#0E2414", 0.30, 0.0, "#20FF6A", 0.0)

BODY_COLORS = {
    "Merah": "#C0392B",
    "Biru": "#2E6FA3",
    "Kuning": "#DFA92B",
    "Putih": "#E9E7E1",
}


# ---------------------------------------------------------------------------
# car
# ---------------------------------------------------------------------------
def build_car(name, body_hex):
    body_mat = make_mat(f"Body {name}", body_hex, 0.32, 0.15)
    parts = []

    # main body with wheel arches cut out
    body = box(f"{name}_Body", (0, 0, 0.66), (4.10, 1.72, 0.56), body_mat, ASET)
    cutters = []
    for wx in (-1.32, 1.32):
        cutter = cylinder(
            f"{name}_Cut_{wx}", 0.37, 2.0, (wx, 0, 0.33), M_TIRE, ASET,
            verts=12, rot=(math.pi / 2, 0, 0),
        )
        cutters.append(cutter)
    bpy.context.view_layer.objects.active = body
    for cutter in cutters:
        mod = body.modifiers.new("Arch", "BOOLEAN")
        mod.operation = "DIFFERENCE"
        mod.object = cutter
        bpy.ops.object.modifier_apply(modifier=mod.name)
    for cutter in cutters:
        bpy.data.objects.remove(cutter, do_unlink=True)
    parts.append(body)

    # cabin: sloped windshield + rear window, glass sides, painted roof
    xb0, xb1 = -1.20, 0.92
    xt0, xt1 = -0.72, 0.44
    yb, yt = 0.80, 0.68
    zb, zt = 0.94, 1.38
    verts = [
        (xb0, -yb, zb), (xb1, -yb, zb), (xb1, yb, zb), (xb0, yb, zb),
        (xt0, -yt, zt), (xt1, -yt, zt), (xt1, yt, zt), (xt0, yt, zt),
    ]
    faces = [
        (0, 1, 5, 4),  # windshield
        (2, 3, 7, 6),  # rear window
        (1, 2, 6, 5),  # right glass
        (3, 0, 4, 7),  # left glass
        (4, 5, 6, 7),  # roof
    ]
    cabin = new_obj(
        f"{name}_Cabin", verts, faces, [M_GLASS, body_mat], ASET,
        mat_index=[0, 0, 0, 0, 1],
    )
    parts.append(cabin)

    # wheels + rims
    for wx in (-1.32, 1.32):
        for wy in (-0.80, 0.80):
            wheel = cylinder(
                f"{name}_Tire", 0.32, 0.24, (wx, wy, 0.32), M_TIRE, ASET,
                verts=12, rot=(math.pi / 2, 0, 0),
            )
            rim = cylinder(
                f"{name}_Rim", 0.15, 0.255, (wx, wy, 0.32), M_RIM, ASET,
                verts=12, rot=(math.pi / 2, 0, 0),
            )
            parts.extend([wheel, rim])

    # bumpers, grille, lights, plates
    parts.append(box(f"{name}_BumperF", (2.02, 0, 0.45), (0.16, 1.76, 0.20), M_BUMPER, ASET))
    parts.append(box(f"{name}_BumperR", (-2.02, 0, 0.45), (0.16, 1.76, 0.20), M_BUMPER, ASET))
    parts.append(box(f"{name}_Grille", (2.055, 0, 0.64), (0.05, 0.62, 0.12), M_BUMPER, ASET))
    for wy in (-0.56, 0.56):
        parts.append(box(f"{name}_Head", (2.055, wy, 0.79), (0.06, 0.30, 0.15), M_HEADLIGHT, ASET))
        parts.append(box(f"{name}_Tail", (-2.055, wy, 0.81), (0.06, 0.34, 0.13), M_TAILLIGHT, ASET))
    parts.append(box(f"{name}_PlateF", (2.09, 0, 0.50), (0.03, 0.38, 0.10), M_PLATE, ASET))
    parts.append(box(f"{name}_PlateR", (-2.09, 0, 0.52), (0.03, 0.38, 0.10), M_PLATE, ASET))

    car = join(parts, name)
    for poly in car.data.polygons:
        poly.use_smooth = False
    car["modul"] = "Modul 2 - Mobil"
    return car


cars = {}
for label, hexval in BODY_COLORS.items():
    cars[label] = build_car(f"Mobil_{label}", hexval)

cars["Merah"].location = (-32.0, 1.8, 0.0)
cars["Biru"].location = (-9.0, -1.8, 0.0)
cars["Biru"].rotation_euler = (0, 0, math.pi)
cars["Kuning"].location = (-15.5, -1.8, 0.0)
cars["Kuning"].rotation_euler = (0, 0, math.pi)
cars["Putih"].location = (-22.0, -1.8, 0.0)
cars["Putih"].rotation_euler = (0, 0, math.pi)


# ---------------------------------------------------------------------------
# tree
# ---------------------------------------------------------------------------
def build_tree(name, location, scale=1.0):
    parts = []
    parts.append(cylinder(f"{name}_Trunk", 0.20, 2.2, (0, 0, 1.1), M_TRUNK, ASET, verts=8, scale=(1, 1, 1)))
    parts.append(ico(f"{name}_LeafA", 1.05, (0, 0, 2.75), M_LEAF_A, ASET, 1, (1.0, 1.0, 0.9)))
    parts.append(ico(f"{name}_LeafB", 0.80, (0.55, -0.25, 3.10), M_LEAF_B, ASET, 1, (1.0, 1.0, 0.85)))
    parts.append(ico(f"{name}_LeafC", 0.72, (-0.50, 0.30, 3.05), M_LEAF_A, ASET, 1, (1.0, 1.0, 0.9)))
    tree = join(parts, name)
    tree.location = location
    tree.scale = (scale, scale, scale)
    tree["modul"] = "Modul 2 - Pohon"
    return tree


tree_positions = [
    (-14.0, 4.7, 1.0),
    (-6.0, 4.7, 0.9),
    (6.0, 4.7, 1.05),
    (14.0, 4.7, 0.95),
    (-11.0, -4.7, 0.95),
    (-3.0, -4.7, 1.0),
    (18.0, -4.7, 0.9),
    (24.0, -4.7, 1.05),
]
for i, (tx, ty, ts) in enumerate(tree_positions, 1):
    build_tree(f"Pohon_{i:02d}", (tx, ty, 0.0), ts)


# ---------------------------------------------------------------------------
# pedestrian light
# ---------------------------------------------------------------------------
def build_signal(name, location, facing_y):
    parts = []
    parts.append(cylinder(f"{name}_Base", 0.13, 0.16, (0, 0, 0.08), M_HOUSING, ASET, verts=10))
    parts.append(cylinder(f"{name}_Pole", 0.055, 2.25, (0, 0, 1.15), M_POLE, ASET, verts=10))
    parts.append(box(f"{name}_Housing", (0, 0, 2.62), (0.34, 0.28, 0.82), M_HOUSING, ASET))
    front = facing_y * 0.155
    parts.append(cylinder(f"{name}_LensRed", 0.105, 0.03, (0, front, 2.80), M_LENS_RED, ASET, verts=12, rot=(math.pi / 2, 0, 0)))
    parts.append(cylinder(f"{name}_LensGreen", 0.105, 0.03, (0, front, 2.48), M_LENS_GREEN, ASET, verts=12, rot=(math.pi / 2, 0, 0)))
    sig = join(parts, name)
    sig.location = location
    sig["modul"] = "Modul 2 - Lampu Penyebrangan"
    return sig


build_signal("Lampu_Meram", (2.35, -4.35, 0.12), 1.0)
build_signal("Lampu_Meram_2", (-2.35, 4.35, 0.12), -1.0)


# ---------------------------------------------------------------------------
# environment: ground, road, sidewalks, markings
# ---------------------------------------------------------------------------
ground = box("Tanah", (0, 0, -0.06), (90, 60, 0.10), M_GRASS, ENV)
road = box("Jalan", (0, 0, 0.0), (80, 7.0, 0.04), M_ASPHALT, ENV)

for side in (-1, 1):
    y = side * 4.75
    box(f"Trotoar_{side}", (0, y, 0.055), (80, 2.5, 0.11), M_SIDEWALK, ENV)
    box(f"Kerb_{side}", (0, side * 3.56, 0.06), (80, 0.14, 0.12), M_CURB, ENV)

# zebra crossing: stripes long in X, repeating along Y
for i in range(-3, 4):
    y = i * 1.0
    box(f"Zebra_{i}", (0, y, 0.035), (3.0, 0.50, 0.012), M_PAINT, ENV)

# lane dashes along the centre line
for i in range(-19, 20):
    x = i * 4.0
    box(f"Garis_{i}", (x, 0, 0.035), (1.6, 0.12, 0.012), M_PAINT, ENV)

# stop line for the near lane
box("Garis_Stop", (-2.35, 1.8, 0.035), (0.28, 3.1, 0.012), M_PAINT, ENV)

# simple low-poly buildings behind both sidewalks
buildings = [
    ("Gedung_1", (-18, 11.5, 0), (10, 6, 8.0), M_BUILD_A),
    ("Gedung_2", (-6, 12.0, 0), (8, 7, 6.0), M_BUILD_B),
    ("Gedung_3", (6, 11.0, 0), (9, 6, 9.0), M_BUILD_C),
    ("Gedung_4", (18, 12.5, 0), (10, 7, 7.0), M_BUILD_A),
    ("Gedung_5", (-14, -16.0, 0), (12, 6, 7.0), M_BUILD_C),
    ("Gedung_6", (2, -17.0, 0), (10, 7, 8.5), M_BUILD_B),
    ("Gedung_7", (16, -16.0, 0), (9, 6, 6.0), M_BUILD_C),
]
for bname, (bx, by, bz), (sx, sy, sz), mat in buildings:
    b = box(bname, (bx, by, bz + sz / 2), (sx, sy, sz), mat, ENV)
    box(f"{bname}_Atap", (bx, by, bz + sz + 0.15), (sx + 0.3, sy + 0.3, 0.3), M_ROOF, ENV)

print("ASSETS", [o.name for o in ASET.objects])
print("ENV", len(ENV.objects), "objects")
print("CARS", [o.name for o in ASET.objects if o.name.startswith("Mobil")])

bpy.ops.wm.save_as_mainfile(filepath=r"C:\blender-test\praktikum-va.blend")
print("SAVED", bpy.data.filepath)
