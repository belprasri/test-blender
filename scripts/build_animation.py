"""Rig the character and build the full crossing animation.

Run headless:
    blender.exe -b "C:\\blender-test\\praktikum-va.blend" --python "C:\\blender-test\\scripts\\build_animation.py"
"""

import math

import bpy
from mathutils import Quaternion, Vector

scene = bpy.context.scene
KARAKTER = bpy.data.collections["Karakter"]
mesh_obj = bpy.data.objects["Karakter"]
mesh = mesh_obj.data


# ---------------------------------------------------------------------------
# clean previous rig / cameras / lights
# ---------------------------------------------------------------------------
for obj in list(bpy.data.objects):
    if obj.type in {"ARMATURE", "CAMERA", "LIGHT"}:
        bpy.data.objects.remove(obj, do_unlink=True)

for action in list(bpy.data.actions):
    bpy.data.actions.remove(action)

for mod in list(mesh_obj.modifiers):
    mesh_obj.modifiers.remove(mod)
for vg in list(mesh_obj.vertex_groups):
    mesh_obj.vertex_groups.remove(vg)
mesh_obj.parent = None
mesh_obj.matrix_world.identity()


# ---------------------------------------------------------------------------
# armature
# ---------------------------------------------------------------------------
arm_data = bpy.data.armatures.new("Rig_Karakter")
rig = bpy.data.objects.new("Rig_Karakter", arm_data)
KARAKTER.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")

S = Vector((0.145, 0.0, 1.335))
W = Vector((0.600, 0.0, 1.080))
D = (W - S).normalized()
ELBOW = S + D * 0.30
WRIST = S + D * 0.52
HAND_END = S + D * 0.735

BONES = {
    "root": ((0.0, 0.0, 0.0), (0.0, 0.0, 0.20), None, False),
    "hips": ((0.0, 0.0, 0.96), (0.0, 0.0, 1.10), "root", False),
    "spine": ((0.0, 0.0, 1.10), (0.0, 0.0, 1.24), "hips", True),
    "chest": ((0.0, 0.0, 1.24), (0.0, 0.0, 1.38), "spine", True),
    "neck": ((0.0, 0.0, 1.38), (0.0, 0.0, 1.46), "chest", True),
    "head": ((0.0, 0.0, 1.46), (0.0, 0.0, 1.72), "neck", True),
    "upper_arm.L": (tuple(S), tuple(ELBOW), "chest", False),
    "forearm.L": (tuple(ELBOW), tuple(WRIST), "upper_arm.L", True),
    "hand.L": (tuple(WRIST), tuple(HAND_END), "forearm.L", True),
    "upper_arm.R": ((-S.x, S.y, S.z), (-ELBOW.x, ELBOW.y, ELBOW.z), "chest", False),
    "forearm.R": ((-ELBOW.x, ELBOW.y, ELBOW.z), (-WRIST.x, WRIST.y, WRIST.z), "upper_arm.R", True),
    "hand.R": ((-WRIST.x, WRIST.y, WRIST.z), (-HAND_END.x, HAND_END.y, HAND_END.z), "forearm.R", True),
    "thigh.L": ((0.10, 0.0, 0.96), (0.10, 0.0, 0.54), "hips", False),
    "shin.L": ((0.10, 0.0, 0.54), (0.10, 0.0, 0.10), "thigh.L", True),
    "foot.L": ((0.10, 0.0, 0.10), (0.10, -0.20, 0.04), "shin.L", True),
    "thigh.R": ((-0.10, 0.0, 0.96), (-0.10, 0.0, 0.54), "hips", False),
    "shin.R": ((-0.10, 0.0, 0.54), (-0.10, 0.0, 0.10), "thigh.R", True),
    "foot.R": ((-0.10, 0.0, 0.10), (-0.10, -0.20, 0.04), "shin.R", True),
}

for name, (head, tail, parent, connected) in BONES.items():
    bone = arm_data.edit_bones.new(name)
    bone.head = head
    bone.tail = tail
    if parent:
        bone.parent = arm_data.edit_bones[parent]
        bone.use_connect = connected
    bone.roll = 0.0

bpy.ops.object.mode_set(mode="OBJECT")
for pb in rig.pose.bones:
    pb.rotation_mode = "XYZ"
for side in ("L", "R"):
    rig.pose.bones[f"upper_arm.{side}"].rotation_mode = "QUATERNION"


# ---------------------------------------------------------------------------
# vertex weights by mesh island
# ---------------------------------------------------------------------------
mat_names = [m.name for m in mesh.materials]
vert_mat = {}
for poly in mesh.polygons:
    for vi in poly.vertices:
        vert_mat[vi] = mat_names[poly.material_index]

# connected components
parent_uf = list(range(len(mesh.vertices)))


def find(a):
    while parent_uf[a] != a:
        parent_uf[a] = parent_uf[parent_uf[a]]
        a = parent_uf[a]
    return a


def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb:
        parent_uf[rb] = ra


for edge in mesh.edges:
    union(edge.vertices[0], edge.vertices[1])

islands = {}
for v in mesh.vertices:
    islands.setdefault(find(v.index), []).append(v.index)

print("ISLANDS", len(islands))

DEFORM = [
    "hips", "spine", "chest", "neck", "head",
    "upper_arm.L", "forearm.L", "hand.L",
    "upper_arm.R", "forearm.R", "hand.R",
    "thigh.L", "shin.L", "foot.L",
    "thigh.R", "shin.R", "foot.R",
]
groups = {name: mesh_obj.vertex_groups.new(name=name) for name in DEFORM}


def arm_t(co):
    return (Vector((abs(co.x), co.y, co.z)) - S).dot(D)


def weights_for_vertex(i, co, mats, cx):
    x, y, z = co
    side = "L" if cx >= 0 else "R"
    w = {}
    if "Jeans" in mats:
        if z > 0.60:
            w[f"thigh.{side}"] = 1.0
        elif z > 0.48:
            t = (z - 0.48) / 0.12
            w[f"thigh.{side}"] = t
            w[f"shin.{side}"] = 1.0 - t
        else:
            w[f"shin.{side}"] = 1.0
    elif "Sepatu Hitam" in mats or "Sepatu Putih" in mats:
        w[f"foot.{side}"] = 1.0
    elif mats & {"Rambut", "Mata", "Alis", "Mulut", "Kulit Gelap"}:
        w["head"] = 1.0
    elif "Kaos Merah" in mats and "Kulit" in mats:
        t = arm_t(co)
        if t < 0.27:
            w[f"upper_arm.{side}"] = 1.0
        elif t < 0.33:
            u = (t - 0.27) / 0.06
            w[f"upper_arm.{side}"] = 1.0 - u
            w[f"forearm.{side}"] = u
        elif t < 0.50:
            w[f"forearm.{side}"] = 1.0
        elif t < 0.56:
            u = (t - 0.50) / 0.06
            w[f"forearm.{side}"] = 1.0 - u
            w[f"hand.{side}"] = u
        else:
            w[f"hand.{side}"] = 1.0
    elif "Kaos Merah" in mats:
        if 0.94 < z < 1.00:
            w["hips"] = 1.0
        elif z < 1.06:
            w["hips"] = 1.0
        elif z < 1.12:
            u = (z - 1.06) / 0.06
            w["hips"] = 1.0 - u
            w["spine"] = u
        elif z < 1.26:
            w["spine"] = 1.0
        elif z < 1.34:
            u = (z - 1.26) / 0.08
            w["spine"] = 1.0 - u
            w["chest"] = u
        else:
            w["chest"] = 1.0
    elif "Kulit" in mats:
        if z > 1.45:
            w["head"] = 1.0
        elif abs(cx) < 0.10 and z < 1.47:
            if z < 1.37:
                w["neck"] = 0.5
                w["chest"] = 0.5
            else:
                w["neck"] = 1.0
        elif abs(cx) > 0.40:
            w[f"hand.{side}"] = 1.0
        else:
            w["head"] = 1.0
    else:
        w["chest"] = 1.0
    return w


for root, idxs in islands.items():
    coords = [mesh.vertices[i].co for i in idxs]
    cx = sum(c.x for c in coords) / len(coords)
    mats = {vert_mat.get(i, "") for i in idxs}
    for i in idxs:
        w = weights_for_vertex(i, mesh.vertices[i].co, mats, cx)
        total = sum(w.values()) or 1.0
        for name, value in w.items():
            groups[name].add([i], value / total, "REPLACE")

mesh_obj.parent = rig
mod = mesh_obj.modifiers.new("Armature", "ARMATURE")
mod.object = rig
mod.use_vertex_groups = True


# ---------------------------------------------------------------------------
# walk cycle
# ---------------------------------------------------------------------------
rig.animation_data_create()

WALK_START = 132
WALK_END = 324
CYCLE = 24
TRAVEL_FROM = 5.2
TRAVEL_TO = -4.8
TOTAL_DIST = TRAVEL_FROM - TRAVEL_TO


def y_at(frame):
    t = (frame - WALK_START) / (WALK_END - WALK_START)
    return TRAVEL_FROM + (TRAVEL_TO - TRAVEL_FROM) * t


ARM_DOWN = math.radians(65.0)


def set_arm_pose(side, swing_deg):
    pb = rig.pose.bones[f"upper_arm.{side}"]
    rest_q = rig.data.bones[f"upper_arm.{side}"].matrix_local.to_quaternion()
    sign = 1.0 if side == "L" else -1.0
    q_down = Quaternion((0.0, 1.0, 0.0), ARM_DOWN * sign)
    q_swing = Quaternion((1.0, 0.0, 0.0), math.radians(swing_deg))
    q_world = q_swing @ q_down
    pb.rotation_quaternion = rest_q.inverted() @ q_world @ rest_q


def set_pose(p):
    two_pi = 2.0 * math.pi
    swing = math.radians(24.0) * math.cos(two_pi * p)
    rig.pose.bones["thigh.L"].rotation_euler = (-swing, 0.0, 0.0)
    rig.pose.bones["thigh.R"].rotation_euler = (swing, 0.0, 0.0)

    def knee(pp):
        return math.radians(6.0) + math.radians(44.0) * max(0.0, math.sin(two_pi * pp))

    rig.pose.bones["shin.L"].rotation_euler = (knee(p - 0.5), 0.0, 0.0)
    rig.pose.bones["shin.R"].rotation_euler = (knee(p), 0.0, 0.0)

    arm_swing = 17.0 * math.cos(two_pi * p)
    set_arm_pose("L", arm_swing)
    set_arm_pose("R", -arm_swing)

    rig.pose.bones["spine"].rotation_euler = (math.radians(4.0), math.radians(3.0) * math.sin(two_pi * p), 0.0)
    rig.pose.bones["chest"].rotation_euler = (0.0, -math.radians(2.0) * math.sin(two_pi * p), 0.0)
    rig.pose.bones["head"].rotation_euler = (0.0, 0.0, 0.0)


def rest_pose():
    for pb in rig.pose.bones:
        if pb.rotation_mode == "QUATERNION":
            pb.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
        else:
            pb.rotation_euler = (0.0, 0.0, 0.0)
    set_arm_pose("L", 0.0)
    set_arm_pose("R", 0.0)


def key_pose(pb, frame):
    if pb.rotation_mode == "QUATERNION":
        pb.keyframe_insert("rotation_quaternion", frame=frame)
    else:
        pb.keyframe_insert("rotation_euler", frame=frame)


# rest before walking
rest_pose()
for pb in rig.pose.bones:
    key_pose(pb, 1)

# hold the rest pose until just before stepping off
rest_pose()
for pb in rig.pose.bones:
    key_pose(pb, 126)

# walk keys
for frame in range(WALK_START, WALK_END + 1, 6):
    p = ((frame - WALK_START) / CYCLE) % 1.0
    set_pose(p)
    for name in ("thigh.L", "thigh.R", "shin.L", "shin.R", "upper_arm.L", "upper_arm.R", "spine", "chest"):
        key_pose(rig.pose.bones[name], frame)

# settle after walking
rest_pose()
for pb in rig.pose.bones:
    key_pose(pb, 340)
    key_pose(pb, 384)

# armature object travel + bob
rig.location = (0.0, TRAVEL_FROM, 0.12)
rig.keyframe_insert("location", frame=1)
rig.keyframe_insert("location", frame=WALK_START)

for frame in range(WALK_START, WALK_END + 1, 6):
    p = ((frame - WALK_START) / CYCLE) % 1.0
    y = y_at(frame)
    base = 0.12 if (y > 3.5 or y < -3.5) else 0.0
    bob = 0.018 * (1.0 - math.cos(4.0 * math.pi * p)) / 2.0
    rig.location = (0.0, y, base + bob)
    rig.keyframe_insert("location", frame=frame)

rig.location = (0.0, TRAVEL_TO, 0.12)
rig.keyframe_insert("location", frame=WALK_END)
rig.keyframe_insert("location", frame=340)
rig.keyframe_insert("location", frame=384)

# linear travel, smooth bob
action = rig.animation_data.action
action.name = "Jalan_Menyebrang"
fcurves = [
    fc
    for layer in action.layers
    for strip in layer.strips
    for bag in strip.channelbags
    for fc in bag.fcurves
]
for fc in fcurves:
    if fc.data_path == "location" and fc.array_index == 1:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"


# ---------------------------------------------------------------------------
# car animation
# ---------------------------------------------------------------------------
car = bpy.data.objects["Mobil_Merah"]
car.location = (-32.0, 1.8, 0.0)
car.keyframe_insert("location", frame=1)
car.location = (-4.4, 1.8, 0.0)
car.keyframe_insert("location", frame=72)
car.keyframe_insert("location", frame=336)
car.location = (32.0, 1.8, 0.0)
car.keyframe_insert("location", frame=372)
car.keyframe_insert("location", frame=384)
car.animation_data.action.name = "Mobil_Melintas"


# ---------------------------------------------------------------------------
# pedestrian light animation
# ---------------------------------------------------------------------------
def key_emission(mat_name, strength, frame):
    mat = bpy.data.materials[mat_name]
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    inp = bsdf.inputs["Emission Strength"]
    inp.default_value = strength
    inp.keyframe_insert("default_value", frame=frame)


for frame, red, green in [
    (1, 4.0, 0.0),
    (120, 4.0, 0.0),
    (121, 0.0, 4.0),
    (324, 0.0, 4.0),
    (325, 4.0, 0.0),
]:
    key_emission("Lampu Merah", red, frame)
    key_emission("Lampu Hijau", green, frame)


# ---------------------------------------------------------------------------
# camera + lights + world
# ---------------------------------------------------------------------------
cam_data = bpy.data.cameras.new("Kamera_Utama")
cam_data.lens = 36.0
cam = bpy.data.objects.new("Kamera_Utama", cam_data)
scene.collection.objects.link(cam)
cam.location = (11.0, -9.0, 6.2)
target = Vector((0.0, 0.8, 1.15))
cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam

sun_data = bpy.data.lights.new("Matahari", "SUN")
sun_data.energy = 2.6
sun_data.angle = math.radians(10.0)
sun = bpy.data.objects.new("Matahari", sun_data)
scene.collection.objects.link(sun)
sun.rotation_euler = (math.radians(52.0), 0.0, math.radians(38.0))

fill_data = bpy.data.lights.new("Fill", "AREA")
fill_data.energy = 600.0
fill_data.size = 9.0
fill = bpy.data.objects.new("Fill", fill_data)
scene.collection.objects.link(fill)
fill.location = (-7.0, -8.0, 8.0)
fill.rotation_euler = (Vector((0.0, 0.0, 1.0)) - fill.location).to_track_quat("-Z", "Y").to_euler()

world = scene.world or bpy.data.worlds.new("World")
scene.world = world
world.use_nodes = True
bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
if bg:
    bg.inputs[0].default_value = (0.52, 0.66, 0.82, 1.0)
    bg.inputs[1].default_value = 0.75


# ---------------------------------------------------------------------------
# render settings
# ---------------------------------------------------------------------------
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 384
scene.render.image_settings.media_type = "VIDEO"
scene.render.image_settings.file_format = "FFMPEG"
scene.render.ffmpeg.format = "MPEG4"
scene.render.ffmpeg.codec = "H264"
scene.render.ffmpeg.constant_rate_factor = "MEDIUM"
scene.render.filepath = r"C:\blender-test\renders\animasi_menyebrang.mp4"
try:
    scene.eevee.taa_render_samples = 24
except Exception as exc:
    print("eevee samples:", exc)
try:
    scene.render.ffmpeg.audio_codec = "NONE"
except Exception:
    pass

scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"
scene.view_settings.exposure = 0.0
scene.frame_set(1)

print("RIG", len(rig.data.bones), "bones")
print("ISLANDS", len(islands))
print("ACTION", action.name, len(fcurves), "fcurves")
print("CAR", car.animation_data.action.name)
print("CAM", tuple(round(v, 2) for v in cam.location))

bpy.ops.wm.save_as_mainfile(filepath=r"C:\blender-test\praktikum-va.blend")
print("SAVED", bpy.data.filepath)
