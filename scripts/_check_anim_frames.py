"""Render a few key frames before committing to the full MP4."""

import os

import bpy

OUT = r"C:\blender-test\renders\checks"
os.makedirs(OUT, exist_ok=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.render.image_settings.media_type = "IMAGE"
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.resolution_x = 960
scene.render.resolution_y = 540
scene.render.resolution_percentage = 100
try:
    scene.eevee.taa_render_samples = 16
except Exception:
    pass

for frame in (1, 20, 45, 72, 100):
    scene.frame_set(frame)
    scene.render.filepath = os.path.join(OUT, f"anim_f{frame:03d}.png")
    bpy.ops.render.render(write_still=True)
    print("FRAME_OK", frame)
