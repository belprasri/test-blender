"""Extract a few frames from the finished MP4 through the VSE."""

import os

import bpy

PATH = r"C:\blender-test\renders\animasi_menyebrang.mp4"
OUT = r"C:\blender-test\renders\checks"
os.makedirs(OUT, exist_ok=True)

scene = bpy.context.scene
scene.sequence_editor_create()
strip = scene.sequence_editor.strips.new_movie("Animasi", PATH, channel=1, frame_start=1)
print("STRIP_FRAMES", strip.frame_final_duration)

scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.image_settings.media_type = "IMAGE"
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"

for frame in (1, 20, 45, 120, 250, 384):
    scene.frame_set(frame)
    scene.render.filepath = os.path.join(OUT, f"video_f{frame:03d}.png")
    bpy.ops.render.render(write_still=True)
    print("EXTRACTED", frame)
