import bpy
scene = bpy.context.scene
scene.render.image_settings.media_type = "IMAGE"
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.filepath = r"C:\blender-test\renders\main_still.png"
scene.frame_set(250)
bpy.ops.wm.save_as_mainfile(filepath=r"C:\blender-test\praktikum-va.blend")
print("RENDER_MODE", scene.render.image_settings.media_type, scene.render.image_settings.file_format)
print("FRAME_RANGE", scene.frame_start, scene.frame_end, "AT", scene.frame_current)
