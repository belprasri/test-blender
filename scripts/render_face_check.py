"""Quick close-up render of the character's face (headless check)."""

import math
import os

import bpy

OUT = r"C:\blender-test\renders"
os.makedirs(OUT, exist_ok=True)

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x = 800
scene.render.resolution_y = 800
scene.render.resolution_percentage = 100
scene.render.image_settings.media_type = "IMAGE"
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"

for coll in ("Aset", "Environment"):
    coll_obj = bpy.data.collections.get(coll)
    if coll_obj:
        coll_obj.hide_render = True

cam_data = bpy.data.cameras.new("FaceCam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = 0.44
cam = bpy.data.objects.new("FaceCam", cam_data)
scene.collection.objects.link(cam)
cam.location = (0.0, 4.0, 1.665)
cam.rotation_euler = (math.radians(90.0), 0.0, 0.0)
scene.camera = cam

sun_data = bpy.data.lights.new("FaceSun", "SUN")
sun_data.energy = 3.5
sun = bpy.data.objects.new("FaceSun", sun_data)
scene.collection.objects.link(sun)
sun.rotation_euler = (math.radians(55.0), math.radians(10.0), math.radians(-35.0))

world = scene.world or bpy.data.worlds.new("World")
scene.world = world
world.use_nodes = True
bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
if bg:
    bg.inputs[0].default_value = (0.55, 0.62, 0.70, 1.0)
    bg.inputs[1].default_value = 0.7

scene.render.filepath = os.path.join(OUT, "face_check.png")
bpy.ops.render.render(write_still=True)
print("RENDERED", scene.render.filepath)
