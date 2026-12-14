"""Render check frames from the crossing animation (headless)."""

import os

import bpy

OUT = r"C:\blender-test\renders\checks"
os.makedirs(OUT, exist_ok=True)

scene = bpy.context.scene
scene.render.resolution_x = 960
scene.render.resolution_y = 540
scene.render.resolution_percentage = 100
scene.render.image_settings.media_type = "IMAGE"
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.film_transparent = False
try:
    scene.eevee.taa_render_samples = 16
except Exception:
    pass

for frame in (60, 150, 240, 324, 340, 384):
    scene.frame_set(frame)
    scene.render.filepath = os.path.join(OUT, f"cam2_{frame:03d}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", frame)
