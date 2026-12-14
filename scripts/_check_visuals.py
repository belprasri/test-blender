import math
import os

import bpy
from mathutils import Vector

OUT = r"C:\blender-test\renders\checks"
os.makedirs(OUT, exist_ok=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.render.image_settings.media_type = "IMAGE"
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.resolution_percentage = 100
scene.render.resolution_x = 1100
scene.render.resolution_y = 620
try:
    scene.eevee.taa_render_samples = 24
except Exception:
    pass

cam = bpy.data.objects["Kamera_Utama"]
scene.camera = cam
scene.frame_set(250)
scene.render.filepath = os.path.join(OUT, "env_main.png")
bpy.ops.render.render(write_still=True)
print("OK env_main")

cam_data = bpy.data.cameras.new("Kamera_Check_Aerial")
cam_data.lens = 40.0
aerial = bpy.data.objects.new("Kamera_Check_Aerial", cam_data)
scene.collection.objects.link(aerial)
aerial.location = (26.0, -26.0, 17.0)
target = Vector((0.0, 4.5, 3.0))
aerial.rotation_euler = (target - aerial.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = aerial
scene.render.filepath = os.path.join(OUT, "env_aerial.png")
bpy.ops.render.render(write_still=True)
print("OK env_aerial")

facade_data = bpy.data.cameras.new("Kamera_Check_Facade")
facade_data.lens = 50.0
facade = bpy.data.objects.new("Kamera_Check_Facade", facade_data)
scene.collection.objects.link(facade)
facade.location = (5.0, -7.0, 3.0)
target = Vector((0.0, 10.0, 3.0))
facade.rotation_euler = (target - facade.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = facade
scene.render.filepath = os.path.join(OUT, "env_facade.png")
bpy.ops.render.render(write_still=True)
print("OK env_facade")

# studio asset check
bpy.data.collections["Environment"].hide_render = True
bpy.data.collections["Karakter"].hide_render = True

floor_mat = bpy.data.materials.get("Lantai Check") or bpy.data.materials.new("Lantai Check")
floor_mat.use_nodes = True
bsdf = next(n for n in floor_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
bsdf.inputs["Base Color"].default_value = (0.35, 0.37, 0.40, 1.0)
bsdf.inputs["Roughness"].default_value = 0.9
mesh = bpy.data.meshes.new("Lantai Check")
mesh.from_pydata([(-20, -15, 0.0), (20, -15, 0.0), (20, 15, 0.0), (-20, 15, 0.0)], [], [(0, 1, 2, 3)])
mesh.update()
floor = bpy.data.objects.new("Lantai Check", mesh)
scene.collection.objects.link(floor)
floor.data.materials.append(floor_mat)

for name, x in [("Mobil_Merah", -7.2), ("Mobil_Biru", -2.4), ("Mobil_Kuning", 2.4), ("Mobil_Putih", 7.2)]:
    car = bpy.data.objects[name]
    car.animation_data_clear()
    car.location = (x, 0.0, 0.0)
    car.rotation_euler = (0.0, 0.0, math.radians(-22.0))
    car.hide_render = False
for i in range(2, 9):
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
scene.frame_set(1)

studio_data = bpy.data.cameras.new("Kamera_Check_Studio")
studio_data.lens = 35.0
studio = bpy.data.objects.new("Kamera_Check_Studio", studio_data)
scene.collection.objects.link(studio)
studio.location = (0.0, -19.0, 6.0)
target = Vector((0.0, 0.0, 1.15))
studio.rotation_euler = (target - studio.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = studio
scene.render.filepath = os.path.join(OUT, "assets_studio.png")
bpy.ops.render.render(write_still=True)
print("OK assets_studio")
