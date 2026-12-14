"""Build Modul 2 assets and the Modul 3 street environment.

The forms follow the practical modules:
  * car: one body+cabin mesh, faces split into front/rear side windows,
    each window inset and recessed; boolean wheel arches, 12-vertex wheels
  * tree: 8-vertex tapered trunk + one sculpted low-poly ico-sphere canopy
  * pedestrian lamp: square extruded post + box housing with inset lens
  * building: 6 x 6 m, 3 floors, white perimeter bands, doors and windows
  * road: asphalt, dashed centre line, edge lines, 12-stripe zebra, tiled sidewalks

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


def make_tile_mat(name, color_a, color_b, mortar):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.88

    coord = nodes.new("ShaderNodeTexCoord")
    brick = nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.offset_frequency = 1
    brick.squash = 1.0
    brick.squash_frequency = 1
    values = {
        "Color1": srgb(color_a),
        "Color2": srgb(color_b),
        "Mortar": srgb(mortar),
        "Scale": 1.0,
        "Mortar Size": 0.018,
        "Mortar Smooth": 0.2,
        "Bias": 0.0,
        "Brick Width": 1.0,
        "Row Height": 1.0,
    }
    for key, value in values.items():
        if key in brick.inputs:
            brick.inputs[key].default_value = value

    links.new(coord.outputs["Object"], brick.inputs["Vector"])
    links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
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
    for poly in mesh.polygons:
        poly.use_smooth = False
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


def cone(name, r1, r2, depth, center, mat, coll, verts=8):
    bpy.ops.mesh.primitive_cone_add(
        vertices=verts, radius1=r1, radius2=r2, depth=depth, location=center
    )
    obj = bpy.context.object
    obj.name = name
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
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR", center="MEDIAN")
    for poly in joined.data.polygons:
        poly.use_smooth = False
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
M_ASPHALT = make_mat("Aspal", "#34363E", 0.95)
M_PAINT = make_mat("Cat Jalan", "#F2F0E6", 0.80)
M_TILE = make_tile_mat("Trotoar", "#B7B5AD", "#A9A79F", "#7B7A74")
M_CURB = make_mat("Kerb", "#D2CFC5", 0.85)
M_GRASS = make_mat("Tanah Kota", "#6F7268", 0.95)
M_TRIM = make_mat("Lis Putih", "#F1EEE4", 0.82)
M_ROOF = make_mat("Atap Gedung", "#4A4D50", 0.90)
M_DOOR = make_mat("Pintu Coklat", "#6E4328", 0.80)
M_WINDOW = make_mat("Kaca Gedung", "#12161B", 0.20, 0.10)
M_HANDLE = make_mat("Handle Pintu", "#C8A052", 0.35, 0.65)

M_BUILD_COLORS = [
    ("#E4C64B", "Kuning"),
    ("#5489BE", "Biru"),
    ("#DF8F55", "Oranye"),
    ("#87B783", "Hijau"),
    ("#AC83C0", "Ungu"),
]

M_GLASS = make_mat("Kaca Mobil", "#0A0D11", 0.20, 0.0)
M_TIRE = make_mat("Ban", "#141414", 0.90)

M_TRUNK = make_mat("Batang Pohon", "#705033", 0.90)
M_LEAF = make_mat("Daun", "#4F7D3C", 0.85)
M_POLE = make_mat("Tiang Lampu", "#B7BABC", 0.45, 0.35)
M_HOUSING = make_mat("Housing Lampu", "#2A2C2E", 0.55, 0.3)
M_BEZEL = make_mat("Bezel Lampu", "#E7E4DA", 0.55, 0.1)
M_LENS_RED = make_mat("Lampu Merah", "#3A1210", 0.30, 0.0, "#FF2015", 4.0)
M_LENS_GREEN = make_mat("Lampu Hijau", "#0E2414", 0.30, 0.0, "#20FF6A", 0.0)

BODY_COLORS = {
    "Merah": "#BE3B2F",
    "Biru": "#2F6DA1",
    "Kuning": "#DDA92F",
    "Putih": "#E9E7E1",
}


# ---------------------------------------------------------------------------
# car (Modul 2)
# ---------------------------------------------------------------------------
def build_car(name, body_hex):
    """Body + cabin in one mesh, exactly as the module builds it.

    The lower body is a box.  Its top face is extruded and scaled inward to
    form the cabin, then the side faces are split into front/rear windows by
    a B-pillar loop.  Every window face is inset (7.5 cm) and pushed inward
    (3.5 cm); the glass is just the recessed side face, not a separate panel.
    """
    body_mat = make_mat(f"Body {name}", body_hex, 0.35, 0.10)
    head_mat = make_mat("Lampu Depan Mobil", "#F4E4A0", 0.35, 0.0, "#FFF0A0", 0.8)
    tail_mat = make_mat("Lampu Belakang Mobil", "#8E1810", 0.30, 0.0, "#FF2A1A", 1.2)

    # 0..3 lower body, 4..7 body top ring, 8..11 cabin base,
    # 12..15 cabin top, 16..19 B-pillar loop (x = -0.15).
    verts = [
        (-1.95, -0.85, 0.38),
        (1.95, -0.85, 0.38),
        (1.95, 0.85, 0.38),
        (-1.95, 0.85, 0.38),
        (-1.95, -0.85, 0.90),
        (1.95, -0.85, 0.90),
        (1.95, 0.85, 0.90),
        (-1.95, 0.85, 0.90),
        (-1.05, -0.78, 0.90),
        (0.75, -0.78, 0.90),
        (0.75, 0.78, 0.90),
        (-1.05, 0.78, 0.90),
        (-0.62, -0.70, 1.43),
        (0.35, -0.70, 1.43),
        (0.35, 0.70, 1.43),
        (-0.62, 0.70, 1.43),
        (-0.15, -0.78, 0.90),
        (-0.15, -0.70, 1.43),
        (-0.15, 0.78, 0.90),
        (-0.15, 0.70, 1.43),
    ]

    faces = [
        (0, 3, 2, 1),          # bottom
        (0, 1, 5, 4),          # left lower side
        (3, 7, 6, 2),          # right lower side
        (1, 2, 6, 5),          # front
        (0, 4, 7, 3),          # rear
        (5, 6, 10, 9),         # body top, front strip
        (7, 4, 8, 11),         # body top, rear strip
        (4, 5, 9, 8),          # body top, left strip
        (6, 7, 11, 10),        # body top, right strip
        (8, 16, 17, 12),       # left rear window
        (16, 9, 13, 17),       # left front window
        (11, 18, 19, 15),      # right rear window
        (18, 10, 14, 19),      # right front window
        (9, 10, 14, 13),       # windshield
        (11, 8, 12, 15),       # rear screen
        (12, 13, 14, 15),      # roof
    ]

    body = new_obj(f"{name}_Body", verts, faces, [body_mat, M_GLASS], ASET)

    window_sets = [
        {8, 16, 17, 12},
        {16, 9, 13, 17},
        {11, 18, 19, 15},
        {18, 10, 14, 19},
        {9, 10, 14, 13},
        {11, 8, 12, 15},
    ]

    bm = bmesh.new()
    bm.from_mesh(body.data)
    bm.faces.ensure_lookup_table()
    window_faces = [f for f in bm.faces if {v.index for v in f.verts} in window_sets]
    if len(window_faces) != 6:
        raise RuntimeError(f"{name}: expected 6 window faces, found {len(window_faces)}")

    bmesh.ops.inset_individual(
        bm,
        faces=window_faces,
        thickness=0.075,
        depth=0.0,
        use_even_offset=True,
        use_interpolate=True,
    )

    # The original faces become the glass panes: dark material, pushed inward.
    # Module step: side windows move along Y, windscreen/rear screen along X.
    for face in window_faces:
        face.material_index = 1
        normal = face.normal.copy()
        axis = max(range(3), key=lambda i: abs(normal[i]))
        direction = Vector((0.0, 0.0, 0.0))
        direction[axis] = -0.035 if normal[axis] > 0 else 0.035
        for v in face.verts:
            v.co += direction

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(body.data)
    bm.free()
    body.data.update()

    # Wheel arches: boolean difference with two 16-sided cylinders.
    cutters = []
    for wx in (-1.25, 1.25):
        cutters.append(
            cylinder(
                f"{name}_Cut_{wx}", 0.37, 2.0, (wx, 0, 0.35), M_TIRE, ASET,
                verts=16, rot=(math.pi / 2, 0, 0),
            )
        )
    bpy.ops.object.select_all(action="DESELECT")
    body.select_set(True)
    bpy.context.view_layer.objects.active = body
    for cutter in cutters:
        mod = body.modifiers.new("Arch", "BOOLEAN")
        mod.operation = "DIFFERENCE"
        mod.solver = "EXACT"
        mod.object = cutter
        bpy.ops.object.modifier_apply(modifier=mod.name)
    for cutter in cutters:
        bpy.data.objects.remove(cutter, do_unlink=True)

    parts = [body]

    # Wheels: plain 12-vertex cylinders, black, as in the module.
    for wx in (-1.25, 1.25):
        for wy in (-0.74, 0.74):
            parts.append(
                cylinder(
                    f"{name}_Tire", 0.34, 0.24, (wx, wy, 0.34), M_TIRE, ASET,
                    verts=12, rot=(math.pi / 2, 0, 0),
                )
            )

    # Simple rectangular head/tail lights on the flat body faces.
    for wy in (-0.45, 0.45):
        parts.append(box(f"{name}_Head", (1.957, wy, 0.69), (0.03, 0.30, 0.17), head_mat, ASET))
        parts.append(box(f"{name}_Tail", (-1.957, wy, 0.71), (0.03, 0.28, 0.14), tail_mat, ASET))

    car = join(parts, name)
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
# tree (Modul 2): tapered 8-vertex trunk + one sculpted ico-sphere
# ---------------------------------------------------------------------------
def build_tree(name, location, scale=1.0, ground_z=0.0):
    parts = []
    parts.append(cone(f"{name}_Trunk", 0.22, 0.14, 1.90, (0, 0, 0.95), M_TRUNK, ASET, verts=8))
    canopy = ico(f"{name}_Leaf", 1.22, (0, 0, 0), M_LEAF, ASET, 2, (1.0, 0.95, 0.95))
    for v in canopy.data.vertices:
        co = v.co
        length = co.length or 1.0
        theta = math.atan2(co.y, co.x)
        phi = math.acos(max(-1.0, min(1.0, co.z / length)))
        factor = 1.0 + 0.075 * math.sin(3.0 * theta + 0.7) + 0.045 * math.cos(4.0 * phi)
        v.co = co * factor
        if v.co.z < -0.72:
            v.co.z = -0.72 + (v.co.z + 0.72) * 0.45
    canopy.location = (0.0, 0.0, 2.55)
    parts.append(canopy)
    tree = join(parts, name)
    tree.location = (location[0], location[1], ground_z)
    tree.scale = (scale, scale, scale)
    tree["modul"] = "Modul 2 - Pohon"
    return tree


TREE_GROUND = 0.13
tree_positions = [
    (-18.0, 6.45, 1.00),
    (-9.0, 6.45, 0.95),
    (9.0, 6.45, 1.05),
    (18.0, 6.45, 0.95),
    (-13.5, -6.45, 0.95),
    (-4.5, -6.45, 1.00),
    (10.5, -6.45, 0.90),
    (20.0, -6.45, 1.05),
]
for i, (tx, ty, ts) in enumerate(tree_positions, 1):
    build_tree(f"Pohon_{i:02d}", (tx, ty, 0.0), ts, TREE_GROUND)


# ---------------------------------------------------------------------------
# pedestrian lamp (Modul 2): square extruded post, box head, inset lenses
# ---------------------------------------------------------------------------
def build_signal(name, location, facing_y):
    parts = []
    parts.append(box(f"{name}_Base", (0, 0, 0.03), (0.52, 0.52, 0.06), M_POLE, ASET))
    parts.append(box(f"{name}_Pole", (0, 0, 1.19), (0.14, 0.14, 2.26), M_POLE, ASET))
    parts.append(box(f"{name}_Housing", (0, 0, 2.70), (0.46, 0.30, 0.62), M_POLE, ASET))
    parts.append(box(f"{name}_Bezel", (0, facing_y * 0.155, 2.70), (0.40, 0.035, 0.56), M_BEZEL, ASET))
    parts.append(box(f"{name}_Panel", (0, facing_y * 0.173, 2.70), (0.31, 0.020, 0.47), M_HOUSING, ASET))
    parts.append(box(f"{name}_LensRed", (0, facing_y * 0.187, 2.84), (0.24, 0.018, 0.16), M_LENS_RED, ASET))
    parts.append(box(f"{name}_LensGreen", (0, facing_y * 0.187, 2.57), (0.24, 0.018, 0.16), M_LENS_GREEN, ASET))
    sig = join(parts, name)
    sig.location = location
    sig["modul"] = "Modul 2 - Lampu Penyebrangan"
    return sig


build_signal("Lampu_Meram", (-3.2, -4.75, 0.13), 1.0)
build_signal("Lampu_Meram_2", (-2.35, 4.75, 0.13), -1.0)


# ---------------------------------------------------------------------------
# buildings (Modul 3)
# ---------------------------------------------------------------------------
def add_window(parts, name, x, z, front_y, width=1.45, height=1.75):
    parts.append(box(f"{name}_Frame", (x, front_y + 0.035, z), (width, 0.10, height), M_TRIM, ENV))
    parts.append(
        box(
            f"{name}_Glass",
            (x, front_y - 0.025, z),
            (width - 0.24, 0.03, height - 0.24),
            M_WINDOW,
            ENV,
        )
    )


def build_building(index, x, wall_hex):
    wall_mat = make_mat(f"Dinding Gedung {index}", wall_hex, 0.90)
    parts = []
    W = D = 6.0
    H = 9.0
    front_y = -D / 2.0

    # Wall block.
    parts.append(box(f"Gedung_{index}_Wall", (0, 0, H / 2.0), (W, D, H), wall_mat, ENV))

    # White floor bands around the perimeter (the "lis" from the module).
    for band_index, z in enumerate((3.0, 6.0), 1):
        parts.append(box(f"Gedung_{index}_Lis_{band_index}F", (0, front_y - 0.065, z), (W + 0.26, 0.13, 0.22), M_TRIM, ENV))
        parts.append(box(f"Gedung_{index}_Lis_{band_index}B", (0, D / 2.0 + 0.065, z), (W + 0.26, 0.13, 0.22), M_TRIM, ENV))
        parts.append(box(f"Gedung_{index}_Lis_{band_index}L", (-W / 2.0 - 0.065, 0, z), (0.13, D + 0.26, 0.22), M_TRIM, ENV))
        parts.append(box(f"Gedung_{index}_Lis_{band_index}R", (W / 2.0 + 0.065, 0, z), (0.13, D + 0.26, 0.22), M_TRIM, ENV))

    # White roof slab with a dark flat roof inset.
    parts.append(box(f"Gedung_{index}_Atap_Lis", (0, 0, H + 0.11), (W + 0.30, D + 0.30, 0.22), M_TRIM, ENV))
    parts.append(box(f"Gedung_{index}_Atap", (0, 0, H + 0.225), (W - 0.10, D - 0.10, 0.02), M_ROOF, ENV))

    # Two upper floors, two windows each.
    for floor_index, z in enumerate((4.55, 7.55), 1):
        for col, wx in enumerate((-1.55, 1.55), 1):
            add_window(parts, f"Gedung_{index}_Jendela_{floor_index}_{col}", wx, z, front_y)

    # Ground floor: one window and a brown door with a white frame.
    add_window(parts, f"Gedung_{index}_Jendela_0_1", -1.55, 1.60, front_y)
    parts.append(box(f"Gedung_{index}_Pintu_Frame", (1.55, front_y + 0.035, 1.11), (1.34, 0.10, 2.22), M_TRIM, ENV))
    parts.append(box(f"Gedung_{index}_Pintu", (1.55, front_y - 0.025, 1.07), (1.08, 0.035, 2.10), M_DOOR, ENV))
    parts.append(box(f"Gedung_{index}_Handle", (1.92, front_y - 0.055, 1.05), (0.06, 0.04, 0.10), M_HANDLE, ENV))

    building = join(parts, f"Gedung_{index}")
    building.location = (x, 10.5, 0.0)
    building["modul"] = f"Modul 3 - Gedung {index}"
    return building


for index, (hexval, _label) in enumerate(M_BUILD_COLORS, 1):
    build_building(index, (index - 3) * 6.0, hexval)


# ---------------------------------------------------------------------------
# environment: ground, road, sidewalks, markings
# ---------------------------------------------------------------------------
box("Tanah", (0, 2.0, -0.065), (120, 70, 0.11), M_GRASS, ENV)
box("Jalan", (0, 0, 0.0), (120, 8.0, 0.04), M_ASPHALT, ENV)

for side in (-1, 1):
    y = side * 5.8
    box(f"Trotoar_{side}", (0, y, 0.065), (120, 3.6, 0.13), M_TILE, ENV)
    box(f"Kerb_{side}", (0, side * 4.07, 0.075), (120, 0.16, 0.15), M_CURB, ENV)

# Zebra: 12 white bars running along the road, stacked across its width.
for i in range(12):
    y = -3.30 + i * 0.60
    box(f"Zebra_{i:02d}", (0, y, 0.031), (4.40, 0.34, 0.012), M_PAINT, ENV)

# Lane dashes along the centre line.
for i in range(-16, 17):
    x = i * 3.6
    box(f"Garis_{i:03d}", (x, 0, 0.031), (1.80, 0.10, 0.012), M_PAINT, ENV)

# Solid edge lines along both kerbs.
for side in (-1, 1):
    box(f"Garis_Tepi_{side}", (0, side * 3.72, 0.031), (120, 0.10, 0.012), M_PAINT, ENV)

# Stop line for the lane that approaches the zebra from the left.
box("Garis_Stop", (-4.95, 2.0, 0.031), (0.26, 3.20, 0.012), M_PAINT, ENV)

print("ASSETS", [o.name for o in ASET.objects])
print("ENV", len(ENV.objects), "objects")
print("CARS", [o.name for o in ASET.objects if o.name.startswith("Mobil")])
print("BUILDINGS", [o.name for o in ENV.objects if o.name.startswith("Gedung")])

bpy.context.scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=r"C:\blender-test\praktikum-va.blend")
print("SAVED", bpy.data.filepath)
