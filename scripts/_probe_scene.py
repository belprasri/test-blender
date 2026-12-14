import bpy
from mathutils import Vector

print("FILE", bpy.data.filepath)
for coll in bpy.data.collections:
    print("COLL", coll.name, len(coll.objects), [o.name for o in coll.objects][:16])

for name in ("Mobil_Merah", "Pohon_01", "Lampu_Meram", "Gedung_1", "Gedung_5", "Jalan", "Trotoar_1", "Zebra_00", "Karakter", "Rig_Karakter"):
    obj = bpy.data.objects.get(name)
    if not obj:
        print("MISSING", name)
        continue
    bb = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    print(
        "OBJ", name, "type", obj.type,
        "loc", tuple(round(v, 3) for v in obj.location),
        "dims", tuple(round(v, 3) for v in obj.dimensions),
        "z", (round(min(p.z for p in bb), 3), round(max(p.z for p in bb), 3)),
    )

for obj in bpy.data.objects:
    ad = obj.animation_data
    if ad and ad.action:
        print("ANIM", obj.name, ad.action.name)
print("CAMERA", bpy.context.scene.camera.name if bpy.context.scene.camera else None)
print("FRAME", bpy.context.scene.frame_current)
