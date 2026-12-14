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
scene.render.resolution_x = 1000
scene.render.resolution_y = 570
scene.render.resolution_percentage = 100
try:
    scene.eevee.taa_render_samples = 16
except Exception:
    pass

options = [
    ("a", (20.0, -30.0, 15.0), (0.0, 5.0, 3.2), 40.0),
    ("b", (28.0, -30.0, 19.0), (1.0, 4.5, 3.4), 35.0),
    ("c", (18.0, -34.0, 16.0), (0.0, 5.0, 3.4), 42.0),
]
for tag, loc, target, lens in options:
    data = bpy.data.cameras.new(f"Cam_{tag}")
    data.lens = lens
    cam = bpy.data.objects.new(f"Cam_{tag}", data)
    scene.collection.objects.link(cam)
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    scene.render.filepath = os.path.join(OUT, f"mod3_cam_{tag}.png")
    bpy.ops.render.render(write_still=True)
    print("OK", tag)
