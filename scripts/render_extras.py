"""Render a clean asset studio sheet and a T-pose character turnaround."""

import math
import os

import bpy
from mathutils import Quaternion, Vector

OUT = r"C:\blender-test\renders"
os.makedirs(OUT, exist_ok=True)

scene = bpy.context.scene
scene.render.image_settings.media_type = "IMAGE"
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.resolution_percentage = 100
try:
    scene.eevee.taa_render_samples = 32
except Exception:
    pass


def make_mat(name, color, rough=0.9):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = rough
    return mat


# ---------------------------------------------------------------------------
# asset studio
# ---------------------------------------------------------------------------
bpy.data.collections["Environment"].hide_render = True
bpy.data.collections["Karakter"].hide_render = True

floor_mat = make_mat("Lantai Studio", (0.42, 0.43, 0.45, 1.0))
mesh = bpy.data.meshes.new("Lantai Studio")
mesh.from_pydata(
    [(-20, -15, 0.0), (20, -15, 0.0), (20, 15, 0.0), (-20, 15, 0.0)],
    [],
    [(0, 1, 2, 3)],
)
mesh.update()
floor = bpy.data.objects.new("Lantai Studio", mesh)
scene.collection.objects.link(floor)
floor.data.materials.append(floor_mat)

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
    car.hide_render = False

for i in range(1, 9):
    bpy.data.objects[f"Pohon_{i:02d}"].hide_render = True
tree = bpy.data.objects["Pohon_01"]
tree.hide_render = False
tree.location = (-9.9, 4.8, 0.0)
tree.scale = (1.25, 1.25, 1.25)

bpy.data.objects["Lampu_Meram_2"].hide_render = True
signal = bpy.data.objects["Lampu_Meram"]
signal.hide_render = False
signal.location = (0.0, 4.5, 0.0)
signal.rotation_euler = (0.0, 0.0, math.pi)

studio_cam_data = bpy.data.cameras.new("Kamera_Studio")
studio_cam_data.lens = 35.0
studio_cam = bpy.data.objects.new("Kamera_Studio", studio_cam_data)
scene.collection.objects.link(studio_cam)
studio_cam.location = (0.0, -19.0, 6.0)
studio_target = Vector((0.0, 0.0, 1.15))
studio_cam.rotation_euler = (studio_target - studio_cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = studio_cam
scene.frame_set(1)
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.filepath = os.path.join(OUT, "aset.png")
bpy.ops.render.render(write_still=True)
print("ASET STUDIO OK")

# ---------------------------------------------------------------------------
# character turnaround in T-pose
# ---------------------------------------------------------------------------
bpy.data.collections["Aset"].hide_render = True
bpy.data.collections["Karakter"].hide_render = False
floor.hide_render = True

rig = bpy.data.objects["Rig_Karakter"]
rig.data.pose_position = "POSE"
scene.frame_set(1)
rig.animation_data_clear()

ARM_REST = math.radians(48.0)
for side, angle in (("L", -ARM_REST), ("R", ARM_REST)):
    pb = rig.pose.bones[f"upper_arm.{side}"]
    rest_q = rig.data.bones[f"upper_arm.{side}"].matrix_local.to_quaternion()
    q_world = Quaternion((0.0, 1.0, 0.0), angle)
    pb.rotation_quaternion = rest_q.inverted() @ q_world @ rest_q
bpy.context.view_layer.update()

cam_data = bpy.data.cameras.new("Kamera_Turnaround")
cam_data.type = "ORTHO"
cam_data.ortho_scale = 2.2
cam = bpy.data.objects.new("Kamera_Turnaround", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
scene.render.resolution_x = 800
scene.render.resolution_y = 900
scene.frame_set(1)

CX, CY, CZ = 0.0, 5.2, 0.95
views = {
    "front": ((CX, CY - 4.0, CZ), (math.radians(90.0), 0.0, 0.0)),
    "right": ((CX + 4.0, CY, CZ), (math.radians(90.0), 0.0, math.radians(90.0))),
    "back": ((CX, CY + 4.0, CZ), (math.radians(90.0), 0.0, math.radians(180.0))),
}
for name, (location, rotation) in views.items():
    cam.location = location
    cam.rotation_euler = rotation
    scene.render.filepath = os.path.join(OUT, f"karakter_{name}.png")
    bpy.ops.render.render(write_still=True)
    print("TURNAROUND", name)

rig.data.pose_position = "POSE"
print("DONE")
