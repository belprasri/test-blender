import bpy
print("FILE", bpy.data.filepath)
car = bpy.data.objects["Mobil_Merah"]
print("DIMS", tuple(round(v, 3) for v in car.dimensions), "VERTS", len(car.data.vertices), "FACES", len(car.data.polygons))
print("MATS", [m.name if m else None for m in car.data.materials])
counts = {}
for poly in car.data.polygons:
    name = car.data.materials[poly.material_index].name
    counts[name] = counts.get(name, 0) + 1
print("FACE_MATS", counts)
print("ACTIONS", [a.name for a in bpy.data.actions])
print("ANIMATED", [o.name for o in bpy.data.objects if o.animation_data and o.animation_data.action])
