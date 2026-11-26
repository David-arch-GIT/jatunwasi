# 569_blender_identificar_fbx_leyendas.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: solo lectura. Identifica que personaje trae cada FBX de Mixamo de la carpeta de la usuaria
#   (malla, tris, material/imagen, huesos, frames) y renderiza una miniatura a mitad de la animacion.
#   Salida: Saved/Models/leyendas_tripo/identificar/<fbx>.png + _info.txt
import bpy, os, glob, mathutils
SRC = r"C:/Users/Mi PC/Desktop/animaciones leyenda"
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/Models/leyendas_tripo/identificar"; os.makedirs(OUT, exist_ok=True)
FBX = ["Dwarf Idle (1).fbx", "Orc Walk.fbx", "Standing W_Briefcase Idle.fbx", "Walk With Briefcase.fbx", "Waving.fbx"]
info = []
for f in FBX:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    bpy.ops.import_scene.fbx(filepath=SRC + "/" + f)
    mallas = [o for o in sc.objects if o.type == "MESH"]; arms = [o for o in sc.objects if o.type == "ARMATURE"]
    acts = list(bpy.data.actions)
    tris = sum(sum(len(p.vertices) - 2 for p in m.data.polygons) for m in mallas)
    mats = [s.material.name for m in mallas for s in m.material_slots if s.material]
    imgs = [(i.name, tuple(i.size)) for i in bpy.data.images]
    fr = [tuple(int(x) for x in a.frame_range) for a in acts]
    info.append("%s | mallas=%d tris=%d mats=%s imgs=%s huesos=%s acciones=%s" % (f, len(mallas), tris, mats, imgs, [len(a.data.bones) for a in arms], fr))
    if not mallas: continue
    raiz = bpy.data.objects.new("R", None); sc.collection.objects.link(raiz)
    for o in [o for o in sc.objects if o.parent is None and o is not raiz]: o.parent = raiz
    raiz.scale = (100, 100, 100); bpy.context.view_layer.update()
    if acts: sc.frame_set(int((acts[0].frame_range[0] + acts[0].frame_range[1]) / 2))
    mn = min((m.matrix_world @ mathutils.Vector(v)).z for m in mallas for v in m.bound_box); mx = max((m.matrix_world @ mathutils.Vector(v)).z for m in mallas for v in m.bound_box)
    alto = mx - mn
    try: sc.render.engine = "BLENDER_EEVEE_NEXT"
    except Exception: sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x = 320; sc.render.resolution_y = 320
    w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.4, 0.4, 0.42, 1)
    d = bpy.data.lights.new("K", "SUN"); d.energy = 3; o = bpy.data.objects.new("K", d); sc.collection.objects.link(o); o.rotation_euler = (0.8, 0.2, -0.6)
    cd = bpy.data.cameras.new("C"); cd.lens = 50; cd.clip_start = 0.01; cam = bpy.data.objects.new("C", cd); sc.collection.objects.link(cam); sc.camera = cam
    cam.location = (-alto * 1.2, -alto * 2.4, mn + alto * 0.6); cam.rotation_euler = (mathutils.Vector((0, 0, mn + alto * 0.5)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = OUT + "/" + f.replace(" ", "_").replace(".fbx", ".png"); bpy.ops.render.render(write_still=True)
    info[-1] += " alto=%.2f" % alto
open(OUT + "/_info.txt", "w").write("\n".join(info)); print("\n".join(info))
