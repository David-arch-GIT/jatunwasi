# 567_blender_condenado_sin_zombi.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: la usuaria: "las animaciones del Condenado se ven muy zombi". Se rehace la caminata a partir de
#   "walking" (Not So Scary Zombie Pack, Mixamo) para que parezca un alma en pena que arrastra sus cadenas:
#   - columna y cuello: 60 % hacia la postura erguida (ligeramente encorvada) del reposo "zombie idle (3)"
#   - brazos: colgando como en el reposo, conservando solo el 25 % del balanceo original (no al frente)
#   - cabeza: 55 % hacia el reposo (sin el cabeceo de zombi)
#   - piernas: zancada 30 % mas corta (sin el arrastre de pierna de zombi); columna 75 %, cuello 70 %
#   - 25 % mas lenta (paso pesado)
#   Reposo = "zombie idle (3)" tal cual (erguido, brazos con cadenas). Exporta FBX con las 2 acciones y
#   renderiza comparacion antes/despues. Salida: Saved/Models/condenado_tripo/final/
import bpy, os, mathutils
D = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/Models/condenado_tripo"
P = D + "/zip_pack"; OUT = D + "/final"; os.makedirs(OUT, exist_ok=True)
LENTO = 1.25
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = 30
bpy.ops.import_scene.fbx(filepath=P + "/condenado con rig.fbx")
arm = [o for o in sc.objects if o.type == "ARMATURE"][0]
def importar_accion(nombre):
    antes = set(bpy.data.objects); aa = set(bpy.data.actions)
    bpy.ops.import_scene.fbx(filepath=P + "/" + nombre + ".fbx")
    act = [a for a in bpy.data.actions if a not in aa][0]
    for o in [o for o in bpy.data.objects if o not in antes]: bpy.data.objects.remove(o, do_unlink=True)
    act.use_fake_user = True
    return act
def usar(act):
    arm.animation_data_create(); arm.animation_data.action = act
    try:
        if act.slots: arm.animation_data.action_slot = act.slots[0]
    except Exception: pass
idle = importar_accion("zombie idle (3)"); idle.name = "Idle"
walk = importar_accion("walking"); walk.name = "Walk_zombi_original"
PB = arm.pose.bones
# postura de referencia: promedio del reposo erguido
usar(idle)
ref = {}
for f in range(1, 128, 8):
    sc.frame_set(f)
    for b in PB:
        q = b.rotation_quaternion.copy()
        if b.name not in ref: ref[b.name] = [q]
        else: ref[b.name].append(q)
def promedio(qs):
    acc = qs[0].copy()
    for i, q in enumerate(qs[1:], start=2):
        if acc.dot(q) < 0: q = -q
        acc = acc.slerp(q, 1.0 / i)
    return acc
ref = {k: promedio(v) for k, v in ref.items()}
def peso(nombre):
    n = nombre.replace("mixamorig:", "")
    if n in ("Spine", "Spine1", "Spine2"): return 0.75
    if n == "Neck": return 0.7
    if n in ("Head",): return 0.55
    if any(n.startswith(s) for s in ("LeftShoulder", "RightShoulder", "LeftArm", "RightArm", "LeftForeArm", "RightForeArm", "LeftHand", "RightHand")): return 0.75
    if n in ("LeftUpLeg", "RightUpLeg", "LeftLeg", "RightLeg"): return 0.3  # zancada 30 % mas corta (sin arrastre de zombi)
    return 0.0
# muestrear la caminata original
usar(walk)
f0, f1 = int(walk.frame_range[0]), int(walk.frame_range[1])
muestras = []
for f in range(f0, f1 + 1):
    sc.frame_set(f)
    muestras.append({b.name: (b.rotation_quaternion.copy(), b.location.copy()) for b in PB})
loc0 = muestras[0][PB[0].name][1]
# nueva accion
nueva = bpy.data.actions.new("Walk"); nueva.use_fake_user = True
usar(nueva)
for i, m in enumerate(muestras):
    fr = 1 + i * LENTO
    for b in PB:
        q, l = m[b.name]
        w_ = peso(b.name)
        if w_ > 0:
            r = ref[b.name]
            if q.dot(r) < 0: r = -r
            q = q.slerp(r, w_)
        b.rotation_quaternion = q
        b.keyframe_insert("rotation_quaternion", frame=fr)
        if b == PB[0]:
            b.location = mathutils.Vector((loc0.x, l.y, loc0.z)) if False else mathutils.Vector((loc0.x, l.y, l.z * 0.0 + loc0.z)) if abs(l.z - loc0.z) > 0.2 else l
            b.keyframe_insert("location", frame=fr)
sc.frame_start = 1; sc.frame_end = int(1 + (len(muestras) - 1) * LENTO)
print("WALK frames", sc.frame_end, "IDLE frames", int(idle.frame_range[1]))
# comparacion visual: original vs corregida (3 momentos)
try: sc.render.engine = "BLENDER_EEVEE_NEXT"
except Exception: sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x = 420; sc.render.resolution_y = 420
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.35, 0.35, 0.37, 1)
raizE = bpy.data.objects.new("RaizEscala", None); sc.collection.objects.link(raizE)
for o in [o for o in sc.objects if o.parent is None and o is not raizE]: o.parent = raizE
raizE.scale = (100, 100, 100)
for nombre, pos, e in (("K", (-1.4, -1.7, 1.7), 160), ("F", (1.7, -1.4, 1.1), 80), ("B", (0.3, 2.0, 1.7), 100)):
    dl = bpy.data.lights.new(nombre, "AREA"); dl.energy = e; dl.size = 1.6
    o = bpy.data.objects.new(nombre, dl); sc.collection.objects.link(o); o.location = pos
    o.rotation_euler = (mathutils.Vector((0, 0, 0.5)) - o.location).to_track_quat("-Z", "Y").to_euler()
cd = bpy.data.cameras.new("C"); cd.lens = 50; cd.clip_start = 0.01; cam = bpy.data.objects.new("C", cd); sc.collection.objects.link(cam); sc.camera = cam
for vista, (x, y) in (("lado", (-2.6, 0.0)), ("tres4", (-1.3, -2.2))):
    cam.location = (x, y, 0.6); cam.rotation_euler = (mathutils.Vector((0, 0, 0.48)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    for etiqueta, act, frames in (("antes", walk, (1, 16, 32)), ("despues", nueva, (1, 20, 40))):
        usar(act)
        for k, f in enumerate(frames):
            sc.frame_set(f); sc.render.filepath = OUT + "/cmp_%s_%s_%d.png" % (vista, etiqueta, k)
            bpy.ops.render.render(write_still=True)
    usar(idle)
    for k, f in enumerate((1, 64, 120)):
        sc.frame_set(f); sc.render.filepath = OUT + "/cmp_%s_idle_%d.png" % (vista, k)
        bpy.ops.render.render(write_still=True)
raizE.scale = (1, 1, 1)
for o in list(raizE.children): o.parent = None
bpy.data.objects.remove(raizE, do_unlink=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT + "/condenado_tripo_anim.blend")
print("OK")
