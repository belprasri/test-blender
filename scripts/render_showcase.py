"""Render the main showcase still at the crossing moment (no video export)."""

import os

import bpy

OUT = r"C:\blender-test\renders"
os.makedirs(OUT, exist_ok=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.render.image_settings.media_type = "IMAGE"
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.frame_set(250)
scene.render.filepath = os.path.join(OUT, "showcase.png")
try:
    scene.eevee.taa_render_samples = 32
except Exception:
    pass
bpy.ops.render.render(write_still=True)
print("SHOWCASE", scene.camera.name, "frame", scene.frame_current)
