"""Print metadata of the rendered MP4 using Blender's movie clip loader."""

import os

import bpy

PATH = r"C:\blender-test\renders\animasi_menyebrang.mp4"
clip = bpy.data.movieclips.load(PATH)
print("VIDEO", PATH)
print("SIZE", tuple(clip.size))
print("FRAMES", clip.frame_duration)
print("FPS", clip.fps)
print("BYTES", os.path.getsize(PATH))
