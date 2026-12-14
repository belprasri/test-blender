import bpy
scene = bpy.context.scene
names = ["Mobil_Merah", "Mobil_Biru", "Mobil_Kuning", "Mobil_Putih"]
for frame in (1, 24, 72, 120, 250, 336, 372, 384):
    scene.frame_set(frame)
    row = []
    for n in names:
        o = bpy.data.objects[n]
        row.append(f"{n.replace('Mobil_','')}=({o.location.x:.1f},{o.location.y:.1f})")
    print("FRAME", frame, " ".join(row))
