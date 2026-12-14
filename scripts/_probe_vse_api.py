import bpy
scene = bpy.context.scene
scene.sequence_editor_create()
se = scene.sequence_editor
print("SE_ATTRS", [a for a in dir(se) if a in ("sequences", "strips", "new_movie") or "strip" in a.lower() or "sequence" in a.lower()])
