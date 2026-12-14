"""Render the crossing animation to MP4.

Usage:
    blender.exe -b praktikum-va.blend --python render_animation.py -- --start 1 --end 10 --out test.mp4
"""

import argparse
import os
import sys

import bpy

argv = sys.argv
argv = argv[argv.index("--") + 1 :] if "--" in argv else []
parser = argparse.ArgumentParser()
parser.add_argument("--start", type=int, default=1)
parser.add_argument("--end", type=int, default=384)
parser.add_argument("--out", default=r"C:\blender-test\renders\animasi_menyebrang.mp4")
args = parser.parse_args(argv)

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.frame_start = args.start
scene.frame_end = args.end
scene.render.image_settings.media_type = "VIDEO"
scene.render.image_settings.file_format = "FFMPEG"
scene.render.image_settings.color_mode = "RGB"
scene.render.ffmpeg.format = "MPEG4"
scene.render.ffmpeg.codec = "H264"
scene.render.ffmpeg.constant_rate_factor = "MEDIUM"
scene.render.ffmpeg.ffmpeg_preset = "GOOD"
try:
    scene.render.ffmpeg.audio_codec = "NONE"
except Exception:
    pass
scene.render.filepath = args.out
try:
    scene.eevee.taa_render_samples = 24
except Exception:
    pass

os.makedirs(os.path.dirname(args.out), exist_ok=True)
print("RENDERING", args.start, "to", args.end, "->", args.out)
bpy.ops.render.render(animation=True)
print("ANIMATION DONE", args.out)
