import bpy
scene = bpy.data.scenes.new("Probe")
se = scene.sequence_editor_create()
print("SEQ_ATTRS", [a for a in dir(se) if "seq" in a.lower() or "strip" in a.lower()])
