"""Prototype a Modul-2 car with recessed window faces on one body mesh."""

import math

import bmesh
import bpy
from mathutils import Vector

# ---------------------------------------------------------------------------
# scene reset
# ---------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.render.image_settings.media_type = "IMAGE"
scene.render.image_settings.file_format = "PNG"
scene.render.resolution_x = 1100
scene.render.resolution_y = 700
scene.render.resolution_percentage = 100
scene.render.film_transparent = False
try:
    scene.eevee.taa_render_samples = 32
except Exception:
    pass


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


def box(name, center, size, mat, coll):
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
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def cylinder(name, radius, depth, center, mat, coll, verts=12, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=verts, radius=radius, depth=depth, location=center, rotation=rot
    )
    obj = bpy.context.object
    obj.name = name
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


COLL = bpy.data.collections.new("Aset")
scene.collection.children.link(COLL)


# ---------------------------------------------------------------------------
# car body + cabin as one mesh, then inset the six window faces
# ---------------------------------------------------------------------------
def build_car(name, body_hex):
    body_mat = make_mat(f"Body {name}", body_hex, 0.35, 0.10)
    glass_mat = make_mat("Kaca Mobil", "#151A20", 0.20, 0.10)
    head_mat = make_mat("Lampu Depan Mobil", "#FFF4C8", 0.30, 0.0, "#FFF0B0", 2.5)
    tail_mat = make_mat("Lampu Belakang Mobil", "#8E1810", 0.30, 0.0, "#FF2A1A", 2.0)
    tire_mat = make_mat("Ban Mobil", "#141414", 0.92)

    # 0..3 bottom body, 4..7 top outer body, 8..11 cabin hole
    # 12..15 cabin top, 16..19 B-pillar split vertices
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
        # lower body
        (0, 3, 2, 1),          # bottom
        (0, 1, 5, 4),          # left side (y-)
        (3, 7, 6, 2),          # right side (y+)
        (1, 2, 6, 5),          # front
        (0, 4, 7, 3),          # rear
        # body top ring around the cabin hole
        (5, 6, 10, 9),         # front strip
        (7, 4, 8, 11),         # rear strip
        (4, 5, 9, 8),          # left strip
        (6, 7, 11, 10),        # right strip
        # cabin: left side split into rear/front windows
        (8, 16, 17, 12),
        (16, 9, 13, 17),
        # cabin: right side split into rear/front windows
        (11, 18, 19, 15),
        (18, 10, 14, 19),
        # windshield, rear window, roof
        (9, 10, 14, 13),
        (11, 8, 12, 15),
        (12, 13, 14, 15),
    ]

    mesh = bpy.data.meshes.new(f"{name}_Body")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(f"{name}_Body", mesh)
    COLL.objects.link(obj)
    obj.data.materials.append(body_mat)
    obj.data.materials.append(glass_mat)

    window_sets = [
        {8, 16, 17, 12},
        {16, 9, 13, 17},
        {11, 18, 19, 15},
        {18, 10, 14, 19},
        {9, 10, 14, 13},
        {11, 8, 12, 15},
    ]

    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.faces.ensure_lookup_table()
    window_faces = []
    for face in bm.faces:
        if {v.index for v in face.verts} in window_sets:
            window_faces.append(face)
    print("WINDOW FACES FOUND", len(window_faces))

    result = bmesh.ops.inset_individual(
        bm,
        faces=window_faces,
        thickness=0.075,
        depth=0.0,
        use_even_offset=True,
        use_interpolate=True,
    )
    print("INSET NEW FACES", len(result["faces"]))

    # Original faces become the inner window panes.  Push them into the cabin.
    for face in window_faces:
        face.material_index = 1
        normal = face.normal.copy()
        for v in face.verts:
            v.co += normal * -0.035

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()

    # Wheel arch boolean cutters.
    cutters = []
    for wx in (-1.25, 1.25):
        cutter = cylinder(
            f"{name}_Cut_{wx}", 0.37, 2.0, (wx, 0, 0.35),
            make_mat("CutHelper", "#000000"), COLL, verts=16,
            rot=(math.pi / 2, 0, 0),
        )
        cutters.append(cutter)

    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    for cutter in cutters:
        mod = obj.modifiers.new("Arch", "BOOLEAN")
        mod.operation = "DIFFERENCE"
        mod.solver = "EXACT"
        mod.object = cutter
        bpy.ops.object.modifier_apply(modifier=mod.name)
    for cutter in cutters:
        bpy.data.objects.remove(cutter, do_unlink=True)

    parts = [obj]
    for wx in (-1.25, 1.25):
        for wy in (-0.83, 0.83):
            parts.append(
                cylinder(
                    f"{name}_Wheel", 0.34, 0.26, (wx, wy, 0.34),
                    tire_mat, COLL, verts=12, rot=(math.pi / 2, 0, 0),
                )
            )

    for wy in (-0.45, 0.45):
        parts.append(box(f"{name}_Head", (1.962, wy, 0.69), (0.035, 0.30, 0.17), head_mat, COLL))
        parts.append(box(f"{name}_Tail", (-1.962, wy, 0.71), (0.035, 0.28, 0.14), tail_mat, COLL))

    car = join(parts, name)
    car["modul"] = "Modul 2 - Mobil"
    return car


car = build_car("Mobil_Prototipe", "#BE3B2F")
car.location = (0, 0, 0)
bb = [car.matrix_world @ Vector(c) for c in car.bound_box]
print("DIMS", tuple(round(v, 3) for v in car.dimensions), "MINZ", round(min(p.z for p in bb), 3))
print("VERTS", len(car.data.vertices), "FACES", len(car.data.polygons))

# ---------------------------------------------------------------------------
# studio
# ---------------------------------------------------------------------------
floor_mat = make_mat("Lantai", "#6C6F73", 0.9)
floor_mesh = bpy.data.meshes.new("Lantai")
floor_mesh.from_pydata([(-20, -20, 0), (20, -20, 0), (20, 20, 0), (-20, 20, 0)], [], [(0, 1, 2, 3)])
floor_mesh.update()
floor = bpy.data.objects.new("Lantai", floor_mesh)
scene.collection.objects.link(floor)
floor.data.materials.append(floor_mat)

sun_data = bpy.data.lights.new("Sun", "SUN")
sun_data.energy = 3.0
sun_data.angle = math.radians(8)
sun = bpy.data.objects.new("Sun", sun_data)
scene.collection.objects.link(sun)
sun.rotation_euler = (math.radians(50), 0, math.radians(35))

fill_data = bpy.data.lights.new("Fill", "AREA")
fill_data.energy = 500
fill_data.size = 6
fill = bpy.data.objects.new("Fill", fill_data)
scene.collection.objects.link(fill)
fill.location = (-5, -6, 5)
fill.rotation_euler = (Vector((0, 0, 1)) - fill.location).to_track_quat("-Z", "Y").to_euler()

world = bpy.data.worlds.new("World")
scene.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.55, 0.65, 0.78, 1.0)
bg.inputs[1].default_value = 0.7

cam_data = bpy.data.cameras.new("Cam")
cam_data.lens = 55
cam = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam)
cam.location = (6.0, -8.0, 3.6)
cam.rotation_euler = (Vector((0, 0, 0.72)) - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam
scene.render.filepath = r"C:\blender-test\renders\checks\car_tutorial_proto.png"
bpy.ops.render.render(write_still=True)
print("RENDERED")
