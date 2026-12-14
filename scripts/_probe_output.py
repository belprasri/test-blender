import bpy

print("FILE", bpy.data.filepath)
for coll in bpy.data.collections:
    print("COLL", coll.name, len(coll.objects), [o.name for o in coll.objects])
print(
    "COUNTS",
    "mesh", sum(1 for o in bpy.data.objects if o.type == "MESH"),
    "armature", sum(1 for o in bpy.data.objects if o.type == "ARMATURE"),
    "camera", sum(1 for o in bpy.data.objects if o.type == "CAMERA"),
    "light", sum(1 for o in bpy.data.objects if o.type == "LIGHT"),
)
print("ACTIONS", [a.name for a in bpy.data.actions])
print("ANIMATED", [o.name for o in bpy.data.objects if o.animation_data and o.animation_data.action])
print("CAMERA", bpy.context.scene.camera.name if bpy.context.scene.camera else None)
print("RES", bpy.context.scene.render.resolution_x, bpy.context.scene.render.resolution_y)
print("FRAMES", bpy.context.scene.frame_start, bpy.context.scene.frame_end)
