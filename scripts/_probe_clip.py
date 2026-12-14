import bpy
clip = bpy.data.movieclips.load(r"C:\blender-test\renders\animasi_menyebrang.mp4")
print("CLIP_SIZE", clip.size[0], clip.size[1])
print("CLIP_FRAMES", clip.frame_duration)
print("CLIP_FPS", clip.fps)
