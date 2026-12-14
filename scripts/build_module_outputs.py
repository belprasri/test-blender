"""Create one clean .blend deliverable per practical module.

Modul 1 : human model (T-pose, rig, neutral studio)
Modul 2 : four cars, one tree, one pedestrian lamp (asset studio)
Modul 3 : five buildings, road, sidewalks and zebra crossing (environment)

No animation is exported here.  Each file gets a matching preview render.

Run headless:
    blender.exe -b "C:\\blender-test\\praktikum-va.blend" --python "C:\\blender-test\\scripts\\build_module_outputs.py"
"""

import math
import os

import bpy
from mathutils import Quaternion, Vector

MAIN = r"C:\blender-test\praktikum-va.blend"
ROOT = r"C:\blender-test\output"
FOLDERS = {
    1: os.path.join(ROOT, "modul-1-human-model"),
    2: os.path.join(ROOT, "modul-2-asset"),
    3: os.path.join(ROOT, "modul-3-environment"),
}
for folder in FOLDERS.values():
    os.makedirs(folder, exist_ok=True)

bpy.context.preferences.filepaths.save_version = 0


# ---------------------------------------------------------------------------
# generic helpers
# ---------------------------------------------------------------------------
def reset_main():
    bpy.ops.wm.open_mainfile(filepath=MAIN)
    bpy.context.scene.frame_set(1)


def remove_collection(name):
    coll = bpy.data.collections.get(name)
    if not coll:
        return
    for obj in list(coll.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.collections.remove(coll)


def remove_cameras():
    for obj in list(bpy.data.objects):
        if obj.type == "CAMERA":
            bpy.data.objects.remove(obj, do_unlink=True)


def purge():
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)


def new_floor(name, size, z, color):
    mat = bpy.data.materials.get(f"{name} Mat") or bpy.data.materials.new(f"{name} Mat")
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = 0.90

    mesh = bpy.data.meshes.new(name)
    s = size / 2.0
    mesh.from_pydata([(-s, -s, z), (s, -s, z), (s, s, z), (-s, s, z)], [], [(0, 1, 2, 3)])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def add_camera(name, location, target, resolution, lens=50.0, ortho=None):
    cam_data = bpy.data.cameras.new(name)
    if ortho is not None:
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = ortho
    else:
        cam_data.lens = lens
    cam = bpy.data.objects.new(name, cam_data)
    bpy.context.scene.collection.objects.link(cam)
    cam.location = location
    cam.rotation_euler = (Vector(target) - Vector(location)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam
    bpy.context.scene.render.resolution_x = resolution[0]
    bpy.context.scene.render.resolution_y = resolution[1]
    return cam


def configure_render(preview_path, samples=32):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.image_settings.media_type = "IMAGE"
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.frame_start = 1
    scene.frame_end = 1
    scene.frame_set(1)
    scene.render.filepath = preview_path
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    try:
        scene.eevee.taa_render_samples = samples
    except Exception:
        pass


def clear_all_actions():
    for obj in bpy.data.objects:
        if obj.animation_data:
            obj.animation_data_clear()
    for action in list(bpy.data.actions):
        bpy.data.actions.remove(action)
    for mat in bpy.data.materials:
        if mat.node_tree and mat.node_tree.animation_data:
            mat.node_tree.animation_data_clear()


def tpose(rig):
    for pb in rig.pose.bones:
        if pb.rotation_mode == "QUATERNION":
            pb.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
        else:
            pb.rotation_euler = (0.0, 0.0, 0.0)
    arm_rest = math.radians(48.0)
    for side, angle in (("L", -arm_rest), ("R", arm_rest)):
        pb = rig.pose.bones[f"upper_arm.{side}"]
        rest_q = rig.data.bones[f"upper_arm.{side}"].matrix_local.to_quaternion()
        q_world = Quaternion((0.0, 1.0, 0.0), angle)
        pb.rotation_quaternion = rest_q.inverted() @ q_world @ rest_q
    bpy.context.view_layer.update()


# ---------------------------------------------------------------------------
# Modul 1 - human model
# ---------------------------------------------------------------------------
reset_main()
remove_collection("Aset")
remove_collection("Environment")
remove_collection("Referensi")
remove_cameras()
clear_all_actions()
purge()

rig = bpy.data.objects["Rig_Karakter"]
rig.location = (0.0, 0.0, 0.0)
rig.data.pose_position = "POSE"
tpose(rig)

new_floor("Lantai_Modul_1", 100.0, -0.005, (0.32, 0.34, 0.37, 1.0))
add_camera(
    "Kamera_Modul_1",
    (2.75, -3.55, 1.10),
    (0.0, 0.0, 0.92),
    (1000, 1250),
    ortho=2.30,
)

out1 = os.path.join(FOLDERS[1], "Modul_1_Human_Model.blend")
preview1 = os.path.join(FOLDERS[1], "preview_modul_1.png")
configure_render(preview1)
bpy.ops.wm.save_as_mainfile(filepath=out1, copy=True)
bpy.ops.render.render(write_still=True)
print("MODUL1", out1)


# ---------------------------------------------------------------------------
# Modul 2 - asset studio
# ---------------------------------------------------------------------------
reset_main()
remove_collection("Environment")
remove_collection("Karakter")
remove_collection("Referensi")
remove_cameras()
purge()

for i in range(2, 9):
    obj = bpy.data.objects.get(f"Pohon_{i:02d}")
    if obj:
        bpy.data.objects.remove(obj, do_unlink=True)
extra_signal = bpy.data.objects.get("Lampu_Meram_2")
if extra_signal:
    bpy.data.objects.remove(extra_signal, do_unlink=True)

for name, x in [
    ("Mobil_Merah", -7.2),
    ("Mobil_Biru", -2.4),
    ("Mobil_Kuning", 2.4),
    ("Mobil_Putih", 7.2),
]:
    car = bpy.data.objects[name]
    car.animation_data_clear()
    car.location = (x, 0.0, 0.0)
    car.rotation_euler = (0.0, 0.0, math.radians(-22.0))

tree = bpy.data.objects["Pohon_01"]
tree.location = (-9.9, 4.8, 0.0)
tree.scale = (1.25, 1.25, 1.25)
signal = bpy.data.objects["Lampu_Meram"]
signal.location = (0.0, 4.5, 0.0)
signal.rotation_euler = (0.0, 0.0, math.pi)
clear_all_actions()
purge()

new_floor("Lantai_Modul_2", 60.0, -0.005, (0.32, 0.34, 0.37, 1.0))
add_camera(
    "Kamera_Modul_2",
    (0.0, -19.0, 6.0),
    (0.0, 0.0, 1.15),
    (1280, 720),
    lens=35.0,
)

out2 = os.path.join(FOLDERS[2], "Modul_2_Asset.blend")
preview2 = os.path.join(FOLDERS[2], "preview_modul_2.png")
configure_render(preview2)
bpy.ops.wm.save_as_mainfile(filepath=out2, copy=True)
bpy.ops.render.render(write_still=True)
print("MODUL2", out2)


# ---------------------------------------------------------------------------
# Modul 3 - environment
# ---------------------------------------------------------------------------
reset_main()
remove_collection("Karakter")
remove_collection("Aset")
remove_collection("Referensi")
remove_cameras()
stop_line = bpy.data.objects.get("Garis_Stop")
if stop_line:
    bpy.data.objects.remove(stop_line, do_unlink=True)
clear_all_actions()
purge()

add_camera(
    "Kamera_Modul_3",
    (20.0, -30.0, 15.0),
    (0.0, 5.0, 3.2),
    (1400, 800),
    lens=40.0,
)

out3 = os.path.join(FOLDERS[3], "Modul_3_Environment.blend")
preview3 = os.path.join(FOLDERS[3], "preview_modul_3.png")
configure_render(preview3)
bpy.ops.wm.save_as_mainfile(filepath=out3, copy=True)
bpy.ops.render.render(write_still=True)
print("MODUL3", out3)

print("DONE")
