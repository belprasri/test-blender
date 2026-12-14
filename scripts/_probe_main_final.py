import bpy

scene = bpy.context.scene
print("FILE", bpy.data.filepath)
print("CAMERA", scene.camera.name if scene.camera else None)
print("FRAME", scene.frame_current, scene.frame_start, scene.frame_end)
print("MEDIA", scene.render.image_settings.media_type, scene.render.image_settings.file_format)
print("RES", scene.render.resolution_x, scene.render.resolution_y)
print("COLLECTIONS", [(c.name, len(c.objects)) for c in bpy.data.collections])
print("ACTIONS", [a.name for a in bpy.data.actions])
print("CAR_ACTION", bpy.data.objects["Mobil_Merah"].animation_data.action.name if bpy.data.objects["Mobil_Merah"].animation_data else None)
print("RIG_ACTION", bpy.data.objects["Rig_Karakter"].animation_data.action.name if bpy.data.objects["Rig_Karakter"].animation_data else None)
