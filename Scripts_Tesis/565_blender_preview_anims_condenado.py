# 565_blender_preview_anims_condenado.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: la usuaria rehizo el Condenado en Tripo (rig Mixamo) con animaciones del "Not So Scary Zombie Pack"
#   y se ven "muy zombi". Vista previa: aplica cada animacion candidata al personaje y renderiza 3 momentos
#   (3/4 frontal) para elegir y corregir. Salida: Saved/Models/condenado_tripo/preview/<anim>_<k>.png
#   Ejecutar: blender.exe -b --factory-startup --python 565_blender_preview_anims_condenado.py
import bpy, os, math, mathutils
D = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/Models/condenado_tripo"
P = D + "/zip_pack"
OUT = D + "/preview"; os.makedirs(OUT, exist_ok=True)
CAND = ["walking", "walking (2)", "zombie idle", "zombie idle (2)", "zombie idle (3)", "zombie idle (4)", "zombie scratch idle", "zombie stumbling", "zombie agonizing"]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
try: sc.render.engine = "BLENDER_EEVEE_NEXT"
except Exception: sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x = 420; sc.render.resolution_y = 420; sc.render.film_transparent = False
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.35, 0.35, 0.37, 1)
bpy.ops.import_scene.fbx(filepath=P + "/condenado con rig.fbx")
arm = [o for o in sc.objects if o.type == "ARMATURE"][0]
meshes = [o for o in sc.objects if o.type == "MESH"]
# Mixamo exporta en cm con escala 0.01: un padre x100 deja la figura en metros sin tocar la animacion
raizE = bpy.data.objects.new("RaizEscala", None); sc.collection.objects.link(raizE)
for o in [o for o in sc.objects if o.parent is None and o is not raizE]: o.parent = raizE
raizE.scale = (100, 100, 100); bpy.context.view_layer.update()
# altura del personaje para encuadrar
mn = min((o.matrix_world @ mathutils.Vector(v)).z for o in meshes for v in o.bound_box); mx = max((o.matrix_world @ mathutils.Vector(v)).z for o in meshes for v in o.bound_box)
alto = mx - mn
for nombre, pos, e in (("K", (-2.5, -3, 3), 500), ("F", (3, -2.5, 2), 250), ("B", (0.5, 3.5, 3), 300)):
    d = bpy.data.lights.new(nombre, "AREA"); d.energy = e * (alto / 1.8) ** 2; d.size = 3 * alto / 1.8
    o = bpy.data.objects.new(nombre, d); sc.collection.objects.link(o); o.location = [c * alto / 1.8 for c in pos]
    o.rotation_euler = (mathutils.Vector((0, 0, alto / 2)) - o.location).to_track_quat("-Z", "Y").to_euler()
cd = bpy.data.cameras.new("C"); cd.lens = 50; cd.clip_start = 0.01; cam = bpy.data.objects.new("C", cd); sc.collection.objects.link(cam); sc.camera = cam
info = ["alto=%.2f mn=%.2f arm=%s escala=%s" % (alto, mn, arm.name, tuple(round(s, 3) for s in arm.scale))]
for c in CAND:
    antes = set(bpy.data.objects); acts_antes = set(bpy.data.actions)
    bpy.ops.import_scene.fbx(filepath=P + "/" + c + ".fbx")
    nuevos = [o for o in bpy.data.objects if o not in antes]
    acts = [a for a in bpy.data.actions if a not in acts_antes]
    if not acts:
        info.append("%s: sin accion" % c); continue
    act = acts[0]; act.name = "ANIM_" + c
    if arm.animation_data is None: arm.animation_data_create()
    arm.animation_data.action = act
    try:
        if act.slots: arm.animation_data.action_slot = act.slots[0]
    except Exception: pass
    for o in nuevos: bpy.data.objects.remove(o, do_unlink=True)
    f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
    info.append("%s: frames %d-%d" % (c, f0, f1))
    for k, fr in enumerate((f0, f0 + (f1 - f0) // 3, f0 + 2 * (f1 - f0) // 3)):
        sc.frame_set(fr)
        hips = arm.matrix_world @ arm.pose.bones[0].head
        cam.location = (hips.x - 0.55 * alto * 2.2, hips.y - 0.8 * alto * 2.2, mn + alto * 0.55)
        cam.rotation_euler = (mathutils.Vector((hips.x, hips.y, mn + alto * 0.5)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = OUT + "/%s_%d.png" % (c.replace(" ", "_").replace("(", "").replace(")", ""), k)
        bpy.ops.render.render(write_still=True)
open(OUT + "/_info.txt", "w").write("\n".join(info)); print("\n".join(info))
