import bpy
from mathutils import Vector
for name in ("Pohon_01","Lampu_Meram","Mobil_Merah"):
    obj = bpy.data.objects[name]
    bb = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    zs = [p.z for p in bb]
    print(name, "loc", tuple(round(v,3) for v in obj.location), "minz", round(min(zs),3), "maxz", round(max(zs),3))
