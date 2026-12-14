import bpy

scene = bpy.context.scene
for frame in (1, 120, 121, 250, 325, 350):
    scene.frame_set(frame)
    vals = {}
    for name in ("Lampu Merah", "Lampu Hijau"):
        mat = bpy.data.materials.get(name)
        bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        vals[name] = round(bsdf.inputs["Emission Strength"].default_value, 3)
    car = bpy.data.objects["Mobil_Merah"]
    rig = bpy.data.objects["Rig_Karakter"]
    print("FRAME", frame, "EMIT", vals, "CAR_X", round(car.location.x, 2), "CHAR_Y", round(rig.location.y, 2))
print("MAIN_CAM", scene.camera.name, tuple(round(v, 2) for v in scene.camera.location))
