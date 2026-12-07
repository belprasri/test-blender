"""Render final stills: showcase, asset view and character turnaround."""

import math
import os

import bpy
from mathutils import Vector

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

# ---------------------------------------------------------------------------
# 1. showcase frame
# ---------------------------------------------------------------------------
scene.frame_set(250)
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.filepath = os.path.join(OUT, "showcase.png")
bpy.ops.render.render(write_still=True)
print("SHOWCASE OK")

# ---------------------------------------------------------------------------
# 2. asset view with the four cars / trees / signal
# ---------------------------------------------------------------------------
aset_cam_data = bpy.data.cameras.new("Kamera_Aset")
aset_cam_data.lens = 40.0
aset_cam = bpy.data.objects.new("Kamera_Aset", aset_cam_data)
scene.collection.objects.link(aset_cam)
aset_cam.location = (5.0, -8.0, 4.6)
aset_target = Vector((-10.0, -1.5, 1.2))
aset_cam.rotation_euler = (aset_target - aset_cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = aset_cam
scene.frame_set(72)
scene.render.filepath = os.path.join(OUT, "aset.png")
bpy.ops.render.render(write_still=True)
print("ASET OK")

# ---------------------------------------------------------------------------
# 3. character turnaround on a neutral floor
# ---------------------------------------------------------------------------
for coll_name in ("Aset", "Environment"):
    bpy.data.collections[coll_name].hide_render = True

floor_mat = bpy.data.materials.new("Lantai Turnaround")
floor_mat.use_nodes = True
bsdf = next(n for n in floor_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
bsdf.inputs["Base Color"].default_value = (0.30, 0.32, 0.35, 1.0)
bsdf.inputs["Roughness"].default_value = 0.9

floor_mesh = bpy.data.meshes.new("Lantai Turnaround")
floor_mesh.from_pydata(
    [(-4, -4, 0.115), (4, -4, 0.115), (4, 4, 0.115), (-4, 4, 0.115)],
    [],
    [(0, 1, 2, 3)],
)
floor_mesh.update()
floor = bpy.data.objects.new("Lantai Turnaround", floor_mesh)
scene.collection.objects.link(floor)
floor.data.materials.append(floor_mat)

cam_data = bpy.data.cameras.new("Kamera_Turnaround")
cam_data.type = "ORTHO"
cam_data.ortho_scale = 2.15
cam = bpy.data.objects.new("Kamera_Turnaround", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
scene.render.resolution_x = 600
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

print("DONE")
