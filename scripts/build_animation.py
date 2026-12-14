"""Rig the rebuilt character and build the full crossing animation.

Weights are taken from the PART_* vertex groups created by build_character.py,
so the rig follows the new proportions (shoulder 1.24, hip 0.85, knee 0.42).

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
# clean previous rig / cameras / lights / deform groups
# ---------------------------------------------------------------------------
for obj in list(bpy.data.objects):
    if obj.type in {"ARMATURE", "CAMERA", "LIGHT"}:
        bpy.data.objects.remove(obj, do_unlink=True)

for action in list(bpy.data.actions):
    bpy.data.actions.remove(action)

for mod in list(mesh_obj.modifiers):
    mesh_obj.modifiers.remove(mod)
for vg in list(mesh_obj.vertex_groups):
    if not vg.name.startswith("PART_"):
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

ARM_ANGLE = math.radians(48.0)
S = Vector((0.170, 0.0, 1.240))
D = Vector((math.cos(ARM_ANGLE), 0.0, -math.sin(ARM_ANGLE)))
ELBOW = S + D * 0.27
WRIST = S + D * 0.44
HAND_END = S + D * 0.60

HIP_X = 0.088
HIP_Z = 0.850
KNEE_Z = 0.420
ANKLE_Z = 0.105

BONES = {
    "root": ((0.0, 0.0, 0.0), (0.0, 0.0, 0.20), None, False),
    "hips": ((0.0, 0.0, 0.800), (0.0, 0.0, 0.950), "root", False),
    "spine": ((0.0, 0.0, 0.950), (0.0, 0.0, 1.100), "hips", True),
    "chest": ((0.0, 0.0, 1.100), (0.0, 0.0, 1.270), "spine", True),
    "neck": ((0.0, 0.0, 1.270), (0.0, 0.0, 1.370), "chest", True),
    "head": ((0.0, 0.0, 1.370), (0.0, 0.0, 1.700), "neck", True),
    "upper_arm.L": (tuple(S), tuple(ELBOW), "chest", False),
    "forearm.L": (tuple(ELBOW), tuple(WRIST), "upper_arm.L", True),
    "hand.L": (tuple(WRIST), tuple(HAND_END), "forearm.L", True),
    "upper_arm.R": ((-S.x, S.y, S.z), (-ELBOW.x, ELBOW.y, ELBOW.z), "chest", False),
    "forearm.R": ((-ELBOW.x, ELBOW.y, ELBOW.z), (-WRIST.x, WRIST.y, WRIST.z), "upper_arm.R", True),
    "hand.R": ((-WRIST.x, WRIST.y, WRIST.z), (-HAND_END.x, HAND_END.y, HAND_END.z), "forearm.R", True),
    "thigh.L": ((HIP_X, 0.0, HIP_Z), (HIP_X, 0.0, KNEE_Z), "hips", False),
    "shin.L": ((HIP_X, 0.0, KNEE_Z), (HIP_X, 0.0, ANKLE_Z), "thigh.L", True),
    "foot.L": ((HIP_X, 0.0, ANKLE_Z), (HIP_X, -0.160, 0.040), "shin.L", True),
    "thigh.R": ((-HIP_X, 0.0, HIP_Z), (-HIP_X, 0.0, KNEE_Z), "hips", False),
    "shin.R": ((-HIP_X, 0.0, KNEE_Z), (-HIP_X, 0.0, ANKLE_Z), "thigh.R", True),
    "foot.R": ((-HIP_X, 0.0, ANKLE_Z), (-HIP_X, -0.160, 0.040), "shin.R", True),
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
# vertex weights from PART_* tags
# ---------------------------------------------------------------------------
part_of_vertex = {}
for v in mesh.vertices:
    for ge in v.groups:
        gname = mesh_obj.vertex_groups[ge.group].name
        if gname.startswith("PART_"):
            part_of_vertex[v.index] = gname[5:]
            break

DEFORM = [
    "hips", "spine", "chest", "neck", "head",
    "upper_arm.L", "forearm.L", "hand.L",
    "upper_arm.R", "forearm.R", "hand.R",
    "thigh.L", "shin.L", "foot.L",
    "thigh.R", "shin.R", "foot.R",
]
groups = {name: mesh_obj.vertex_groups.new(name=name) for name in DEFORM}


def clamp01(value):
    return min(max(value, 0.0), 1.0)


def arm_t(co):
    return (Vector((abs(co.x), co.y, co.z)) - S).dot(D)


def part_side(part):
    return "L" if part.endswith(".L") else "R"


def weights_for(part, co):
    x, y, z = co
    if part in ("head", "face", "hair"):
        return {"head": 1.0}
    if part == "neck":
        if z < 1.300:
            return {"chest": 0.25, "neck": 0.75}
        if z < 1.360:
            return {"neck": 1.0}
        t = clamp01((z - 1.360) / 0.050)
        return {"neck": 1.0 - t, "head": t}
    if part == "torso":
        if z < 0.940:
            return {"hips": 1.0}
        if z < 1.000:
            t = (z - 0.940) / 0.060
            return {"hips": 1.0 - t, "spine": t}
        if z < 1.080:
            return {"spine": 1.0}
        if z < 1.150:
            t = (z - 1.080) / 0.070
            return {"spine": 1.0 - t, "chest": t}
        return {"chest": 1.0}
    if part == "pelvis":
        return {"hips": 1.0}
    if part.startswith("sleeve."):
        side = part_side(part)
        t = arm_t(co)
        if t < 0.020:
            return {"chest": 0.50, f"upper_arm.{side}": 0.50}
        if t < 0.060:
            u = (t - 0.020) / 0.040
            return {"chest": 0.50 * (1.0 - u), f"upper_arm.{side}": 0.50 + 0.50 * u}
        return {f"upper_arm.{side}": 1.0}
    if part.startswith("arm."):
        side = part_side(part)
        t = arm_t(co)
        if t < 0.230:
            return {f"upper_arm.{side}": 1.0}
        if t < 0.310:
            u = (t - 0.230) / 0.080
            return {f"upper_arm.{side}": 1.0 - u, f"forearm.{side}": u}
        if t < 0.410:
            return {f"forearm.{side}": 1.0}
        if t < 0.470:
            u = (t - 0.410) / 0.060
            return {f"forearm.{side}": 1.0 - u, f"hand.{side}": u}
        return {f"hand.{side}": 1.0}
    if part.startswith("hand."):
        return {f"hand.{part_side(part)}": 1.0}
    if part.startswith("leg."):
        side = part_side(part)
        if z > 0.500:
            return {f"thigh.{side}": 1.0}
        if z > 0.440:
            u = (z - 0.440) / 0.060
            return {f"thigh.{side}": u, f"shin.{side}": 1.0 - u}
        return {f"shin.{side}": 1.0}
    if part.startswith("shoe."):
        return {f"foot.{part_side(part)}": 1.0}
    return {"hips": 1.0}


missing = []
for v in mesh.vertices:
    part = part_of_vertex.get(v.index)
    if part is None:
        missing.append(v.index)
        part = "torso"
    w = weights_for(part, v.co)
    total = sum(w.values()) or 1.0
    for name, value in w.items():
        groups[name].add([v.index], value / total, "REPLACE")

mesh_obj.parent = rig
mod = mesh_obj.modifiers.new("Armature", "ARMATURE")
mod.object = rig
mod.use_vertex_groups = True

print("UNMAPPED VERTS", len(missing))
print("WEIGHT GROUPS", len(groups))


# ---------------------------------------------------------------------------
# walk cycle
# ---------------------------------------------------------------------------
rig.animation_data_create()

WALK_START = 132
WALK_END = 324
CYCLE = 24
TRAVEL_FROM = 5.2
TRAVEL_TO = -4.8
SIDEWALK_Z = 0.11
ROAD_Z = 0.02


def y_at(frame):
    t = (frame - WALK_START) / (WALK_END - WALK_START)
    return TRAVEL_FROM + (TRAVEL_TO - TRAVEL_FROM) * t


ARM_DOWN = math.radians(42.0)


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
rig.location = (0.0, TRAVEL_FROM, SIDEWALK_Z)
rig.keyframe_insert("location", frame=1)
rig.keyframe_insert("location", frame=WALK_START)

for frame in range(WALK_START, WALK_END + 1, 6):
    p = ((frame - WALK_START) / CYCLE) % 1.0
    y = y_at(frame)
    base = SIDEWALK_Z if (y > 3.5 or y < -3.5) else ROAD_Z
    bob = 0.018 * (1.0 - math.cos(4.0 * math.pi * p)) / 2.0
    rig.location = (0.0, y, base + bob)
    rig.keyframe_insert("location", frame=frame)

rig.location = (0.0, TRAVEL_TO, SIDEWALK_Z)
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

# The far-lane queue leaves to the left during the opening seconds, so the
# first shot has several moving cars instead of three parked ones.
CAR_LANE_Y = -1.8
CAR_EXIT_X = -44.0
CAR_SPEED = 0.20  # metres per frame -> 4.8 m/s at 24 fps

for car_name, start_x in (
    ("Mobil_Putih", 2.0),
    ("Mobil_Kuning", -4.0),
    ("Mobil_Biru", -10.0),
):
    obj = bpy.data.objects[car_name]
    end_frame = int(math.ceil(1.0 + (start_x - CAR_EXIT_X) / CAR_SPEED))
    obj.rotation_euler = (0.0, 0.0, math.pi)
    obj.location = (start_x, CAR_LANE_Y, 0.0)
    obj.keyframe_insert("location", frame=1)
    obj.location = (CAR_EXIT_X, CAR_LANE_Y, 0.0)
    obj.keyframe_insert("location", frame=end_frame)
    obj.animation_data.action.name = f"{car_name}_Pergi"
    car_action = obj.animation_data.action
    for layer in car_action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    if fc.data_path == "location":
                        for kp in fc.keyframe_points:
                            kp.interpolation = "LINEAR"
    print("CAR_DEPART", car_name, start_x, "->", CAR_EXIT_X, "frame", end_frame)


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
cam_data.lens = 40.0
cam = bpy.data.objects.new("Kamera_Utama", cam_data)
scene.collection.objects.link(cam)
cam.location = (8.6, -7.0, 4.6)
target = Vector((0.0, -1.0, 1.05))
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
scene.render.image_settings.media_type = "IMAGE"
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.filepath = r"C:\blender-test\renders\main_still.png"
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
scene.frame_set(250)

print("RIG", len(rig.data.bones), "bones")
print("ACTION", action.name, len(fcurves), "fcurves")
print("CAR", car.animation_data.action.name)
print("CAM", tuple(round(v, 2) for v in cam.location))

bpy.ops.wm.save_as_mainfile(filepath=r"C:\blender-test\praktikum-va.blend")
print("SAVED", bpy.data.filepath)
