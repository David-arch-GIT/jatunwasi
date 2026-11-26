# 568_blender_exportar_condenado_final.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: exporta el Condenado nuevo (Tripo + rig Mixamo) con SOLO las 2 animaciones corregidas (567):
#   "Idle" (zombie idle 3, erguido con cadenas) y "Walk" (caminata sin zombi). GLB autocontenido para UE.
#   Entrada: Saved/Models/condenado_tripo/final/condenado_tripo_anim.blend
#   Salida:  Saved/Models/condenado_tripo/final/Condenado_Tripo_Idle_Walk.glb (+ copia en el Escritorio)
import bpy, shutil
F = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/Models/condenado_tripo/final"
bpy.ops.wm.open_mainfile(filepath=F + "/condenado_tripo_anim.blend")
for a in list(bpy.data.actions):
    if a.name not in ("Idle", "Walk"):
        bpy.data.actions.remove(a)
arm = [o for o in bpy.context.scene.objects if o.type == "ARMATURE"][0]
arm.animation_data.action = bpy.data.actions["Idle"]
for o in bpy.context.scene.objects:
    o.select_set(o.type in ("ARMATURE", "MESH"))
out = F + "/Condenado_Tripo_Idle_Walk.glb"
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_animations=True,
                          export_animation_mode="ACTIONS", export_force_sampling=True, export_image_format="AUTO")
shutil.copy(out, r"C:/Users/Mi PC/Desktop/animaciones leyenda/Condenado_ARREGLADO_Idle_Walk.glb")
print("OK", [a.name for a in bpy.data.actions])
