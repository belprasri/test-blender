"""Render test views of the rebuilt character."""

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
try:
    scene.eevee.taa_render_samples = 32
except Exception:
    pass

for coll in ("Aset", "Environment"):
    coll_obj = bpy.data.collections.get(coll)
    if coll_obj:
        coll_obj.hide_render = True

# back fill so the bob and shirt read from behind
back_data = bpy.data.lights.new("BackFill", "AREA")
back_data.energy = 260.0
back_data.size = 5.0
back = bpy.data.objects.new("BackFill", back_data)
scene.collection.objects.link(back)
back.location = (2.5, 4.5, 3.0)
back.rotation_euler = (Vector((0.0, 0.0, 1.1)) - back.location).to_track_quat("-Z", "Y").to_euler()

# neutral studio world
world = scene.world or bpy.data.worlds.new("World")
scene.world = world
world.use_nodes = True
bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
if bg:
    bg.inputs[0].default_value = (0.52, 0.55, 0.60, 1.0)
    bg.inputs[1].default_value = 0.65

# simple floor
mat = bpy.data.materials.get("Lantai Uji") or bpy.data.materials.new("Lantai Uji")
mat.use_nodes = True
bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
bsdf.inputs["Base Color"].default_value = (0.38, 0.40, 0.43, 1.0)
bsdf.inputs["Roughness"].default_value = 0.9
mesh = bpy.data.meshes.new("Lantai Uji")
mesh.from_pydata([(-3, -3, 0), (3, -3, 0), (3, 3, 0), (-3, 3, 0)], [], [(0, 1, 2, 3)])
mesh.update()
floor = bpy.data.objects.new("Lantai Uji", mesh)
scene.collection.objects.link(floor)
floor.data.materials.append(mat)

# hide old camera? create new ones
cam_data = bpy.data.cameras.new("TestCam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = 1.95
cam = bpy.data.objects.new("TestCam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
scene.render.resolution_x = 700
scene.render.resolution_y = 1000

views = {
    "new_front": ((0.0, -4.0, 0.88), (math.radians(90), 0.0, 0.0)),
    "new_right": ((4.0, 0.0, 0.88), (math.radians(90), 0.0, math.radians(90))),
    "new_back": ((0.0, 4.0, 0.88), (math.radians(90), 0.0, math.radians(180))),
}
for name, (loc, rot) in views.items():
    cam.location = loc
    cam.rotation_euler = rot
    scene.render.filepath = os.path.join(OUT, f"{name}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", name)

# 3/4 perspective
cam_data.type = "PERSP"
cam_data.lens = 55.0
cam.location = (2.4, -3.2, 1.9)
target = Vector((0.0, 0.0, 0.9))
cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.render.resolution_x = 800
scene.render.resolution_y = 1000
scene.render.filepath = os.path.join(OUT, "new_threequarter.png")
bpy.ops.render.render(write_still=True)
print("RENDERED threequarter")

# face close-up
cam_data.type = "ORTHO"
cam_data.ortho_scale = 0.48
cam.location = (0.0, -1.2, 1.515)
cam.rotation_euler = (math.radians(90), 0.0, 0.0)
scene.render.resolution_x = 800
scene.render.resolution_y = 800
scene.render.filepath = os.path.join(OUT, "new_face.png")
bpy.ops.render.render(write_still=True)
print("RENDERED face")
