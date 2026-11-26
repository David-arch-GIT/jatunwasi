# 566_blender_inspeccion_rig_condenado.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: solo lectura. Nombres de huesos, modo de rotacion, desplazamiento de la cadera (si la caminata
#   avanza o es en el lugar) y tris/materiales del Condenado de Tripo con rig Mixamo.
import bpy, mathutils
D = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/Models/condenado_tripo/zip_pack"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=D + "/condenado con rig.fbx")
sc = bpy.context.scene
arm = [o for o in sc.objects if o.type == "ARMATURE"][0]
mallas = [o for o in sc.objects if o.type == "MESH"]
print("HUESOS:", [b.name for b in arm.pose.bones])
print("MODO_ROT:", arm.pose.bones[0].rotation_mode, arm.pose.bones[5].rotation_mode)
print("TRIS:", sum(len(m.data.polygons) for m in mallas), "MATS:", [s.material.name for m in mallas for s in m.material_slots if s.material])
for nombre in ("walking", "zombie idle (3)"):
    antes = set(bpy.data.objects); aa = set(bpy.data.actions)
    bpy.ops.import_scene.fbx(filepath=D + "/" + nombre + ".fbx")
    act = [a for a in bpy.data.actions if a not in aa][0]
    for o in [o for o in bpy.data.objects if o not in antes]: bpy.data.objects.remove(o, do_unlink=True)
    arm.animation_data_create(); arm.animation_data.action = act
    try:
        if act.slots: arm.animation_data.action_slot = act.slots[0]
    except Exception: pass
    f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
    hip = arm.pose.bones[0]
    pts = []
    for f in (f0, (f0 + f1) // 2, f1):
        sc.frame_set(f); pts.append(tuple(round(v, 2) for v in hip.location))
    print("ANIM", nombre, f0, f1, "fps", sc.render.fps, "cadera_loc:", pts)
