# 570_blender_leyendas_quest.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: GATE Blender (model-pipeline) de las 3 leyendas nuevas de la usuaria (Tripo + rig Mixamo) antes de UE:
#   - Karisiri: malla+rig de "Dwarf Idle (1).fbx"; acciones Idle (Dwarf Idle) + Walk (Walk With Briefcase).
#   - Duende:   malla+rig de "Waving.fbx"; SOLO accion Wave (la usuaria: "el duende nomas saluda").
#   - Condenado: condenado_tripo_anim.blend (567: Idle + Walk sin aspecto de zombi).
#   Pasos: escala de objeto Mixamo 0.01 -> 1 y rotacion aplicada (sin tocar las claves de huesos), caminata
#   EN EL SITIO (se quita la deriva lineal de la cadera; la velocidad la pone UJWPaseoCriatura), velocidad
#   natural de la caminata medida (para que los pies no patinen), decimado para Quest (~14k tris), export GLB
#   solo con las acciones pedidas, miniaturas de control. Las escalas finales a tamano real se ponen en UE.
#   Salida: Saved/Models/leyendas_tripo/final/<Leyenda>_Quest.glb + _570_info.json + prev_<Leyenda>_*.png
import bpy, os, json, math, mathutils
SRC = r"C:/Users/Mi PC/Desktop/animaciones leyenda"
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/Models/leyendas_tripo/final"; os.makedirs(OUT, exist_ok=True)
COND = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/Models/condenado_tripo/final/condenado_tripo_anim.blend"
LEY = {
    "Karisiri": {"base": "Dwarf Idle (1).fbx", "acts": [("Idle", None), ("Walk", "Walk With Briefcase.fbx")], "tris": 14000},
    "Duende": {"base": "Waving.fbx", "acts": [("Wave", None)], "tris": 13000},
    "Condenado": {"blend": COND, "acts": [("Idle", None), ("Walk", None)], "tris": 14000},
}
info = {}

def curvas(act):
    try:
        return list(act.fcurves)
    except Exception:
        pass
    out = []
    for ly in act.layers:
        for st in ly.strips:
            for cb in st.channelbags:
                out += list(cb.fcurves)
    return out

def usar(arm, act):
    arm.animation_data_create(); arm.animation_data.action = act
    try:
        if act.slots: arm.animation_data.action_slot = act.slots[0]
    except Exception:
        pass

def hueso(arm, sufijo):
    for b in arm.pose.bones:
        if b.name.endswith(sufijo): return b
    return None

for nombre, cfg in LEY.items():
    d = {}
    if "blend" in cfg:
        bpy.ops.wm.open_mainfile(filepath=cfg["blend"])
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.fbx(filepath=SRC + "/" + cfg["base"])
    sc = bpy.context.scene
    arm = [o for o in sc.objects if o.type == "ARMATURE"][0]
    malla = [o for o in sc.objects if o.type == "MESH"][0]
    d["arm_antes"] = {"scale": list(arm.scale), "rot": [round(math.degrees(v), 1) for v in arm.rotation_euler]}
    acciones = {}
    for an, fbx in cfg["acts"]:
        if "blend" in cfg:
            acciones[an] = bpy.data.actions[an]
        elif fbx is None:
            a = arm.animation_data.action; a.name = an; acciones[an] = a
        else:
            antes = set(bpy.data.objects); aa = set(bpy.data.actions)
            bpy.ops.import_scene.fbx(filepath=SRC + "/" + fbx)
            a = [x for x in bpy.data.actions if x not in aa][0]
            for o in [o for o in bpy.data.objects if o not in antes]: bpy.data.objects.remove(o, do_unlink=True)
            a.name = an; acciones[an] = a
        acciones[an].use_fake_user = True
    for a in list(bpy.data.actions):
        if a.name not in acciones: bpy.data.actions.remove(a)
    # objetos sobrantes (luces, camaras, otras mallas)
    for o in list(sc.objects):
        if o not in (arm, malla) and o.type != "EMPTY": bpy.data.objects.remove(o, do_unlink=True)
    # escala Mixamo 0.01 -> 1 (las claves de huesos estan en unidades del armature: no cambian) + aplicar rotacion
    arm.scale = (1, 1, 1)
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True); malla.select_set(True); bpy.context.view_layer.objects.active = arm
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    bpy.context.view_layer.update()
    # deriva de la cadera y velocidad natural
    hips = hueso(arm, "Hips"); pieL = hueso(arm, "LeftToeBase") or hueso(arm, "LeftFoot")
    fps = sc.render.fps
    # rumbo: cada accion debe mirar al mismo frente que la primera (la caminata del Condenado venia girada)
    upL, upR = hueso(arm, "LeftUpLeg"), hueso(arm, "RightUpLeg")
    def rumbo(act):
        usar(arm, act); f0, f1 = act.frame_range; sx = sy = 0.0
        for i in range(9):
            sc.frame_set(int(f0 + (f1 - f0) * i / 8))
            v = (arm.matrix_world @ upR.head) - (arm.matrix_world @ upL.head)
            sx += v.x; sy += v.y
        return math.atan2(sy, sx)
    ref_rumbo = rumbo(list(acciones.values())[0])
    for an, act in list(acciones.items())[1:]:
        dif = math.atan2(math.sin(ref_rumbo - rumbo(act)), math.cos(ref_rumbo - rumbo(act)))
        d["giro_" + an] = round(math.degrees(dif), 1)
        if abs(math.degrees(dif)) > 10:
            R3 = hips.bone.matrix_local.to_3x3()
            C = R3.inverted() @ mathutils.Matrix.Rotation(dif, 3, "Z") @ R3; Cq = C.to_quaternion()
            fq = {fc.array_index: fc for fc in curvas(act) if fc.data_path.endswith('"%s"].rotation_quaternion' % hips.name)}
            fl = {fc.array_index: fc for fc in curvas(act) if fc.data_path.endswith('"%s"].location' % hips.name)}
            prev = None
            for j in range(len(fq[0].keyframe_points)):
                q = mathutils.Quaternion([fq[i].keyframe_points[j].co.y for i in range(4)])
                q2 = Cq @ q
                if prev is not None and prev.dot(q2) < 0: q2.negate()
                prev = q2
                for i in range(4):
                    kp = fq[i].keyframe_points[j]; kp.co.y = q2[i]; kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
            if len(fl) == 3:
                for j in range(len(fl[0].keyframe_points)):
                    l2 = C @ mathutils.Vector([fl[i].keyframe_points[j].co.y for i in range(3)])
                    for i in range(3):
                        kp = fl[i].keyframe_points[j]; kp.co.y = l2[i]; kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
            for fc in list(fq.values()) + list(fl.values()): fc.update()
            d["giro_%s_despues" % an] = round(math.degrees(math.atan2(math.sin(ref_rumbo - rumbo(act)), math.cos(ref_rumbo - rumbo(act)))), 1)
    for an, act in acciones.items():
        usar(arm, act)
        f0, f1 = act.frame_range
        dur = (f1 - f0) / fps
        def wpos(pb, f):
            sc.frame_set(int(f), subframe=f - int(f)); return arm.matrix_world @ pb.head
        h0, h1 = wpos(hips, f0), wpos(hips, f1)
        deriva = (h1 - h0); deriva.z = 0
        dd = {"frames": [round(f0, 1), round(f1, 1)], "dur_s": round(dur, 2), "deriva_cm": round(deriva.length * 100, 1)}
        # velocidad por el pie de apoyo: el pie en el suelo retrocede respecto de la cadera a la velocidad de marcha
        n = max(12, int((f1 - f0) * 2))
        pts = []
        for i in range(n + 1):
            f = f0 + (f1 - f0) * i / n
            p = wpos(pieL, f); h = wpos(hips, f)
            pts.append((f, p.z, (p - h)))
        zmin = min(p[1] for p in pts)
        vel = []
        for i in range(1, len(pts)):
            if pts[i][1] < zmin + 0.02 and pts[i - 1][1] < zmin + 0.02:
                dv = pts[i][2] - pts[i - 1][2]; dv.z = 0
                vel.append(dv.length / ((pts[i][0] - pts[i - 1][0]) / fps))
        dd["vel_pie_ms"] = round(sum(vel) / len(vel), 3) if vel else None
        dd["vel_deriva_ms"] = round(deriva.length / dur, 3) if dur > 0 else None
        if deriva.length > 0.03:
            for fc in curvas(act):
                if fc.data_path.endswith('"%s"].location' % hips.name):
                    v0, v1 = fc.evaluate(f0), fc.evaluate(f1)
                    k = v1 - v0
                    for kp in fc.keyframe_points:
                        t = (kp.co.x - f0) / (f1 - f0)
                        kp.co.y -= k * t; kp.handle_left.y -= k * t; kp.handle_right.y -= k * t
                    fc.update()
            h0, h1 = wpos(hips, f0), wpos(hips, f1); r = h1 - h0; r.z = 0
            dd["deriva_corregida_cm"] = round(r.length * 100, 1)
        d[an] = dd
    # decimado Quest (antes del modificador Armature)
    tris0 = sum(len(p.vertices) - 2 for p in malla.data.polygons)
    bpy.ops.object.select_all(action="DESELECT"); malla.select_set(True); bpy.context.view_layer.objects.active = malla
    dm = malla.modifiers.new("Decim", "DECIMATE"); dm.ratio = min(1.0, cfg["tris"] / tris0)
    bpy.ops.object.modifier_move_to_index(modifier="Decim", index=0)
    bpy.ops.object.modifier_apply(modifier="Decim")
    tris1 = sum(len(p.vertices) - 2 for p in malla.data.polygons)
    d["tris"] = [tris0, tris1]
    d["huesos"] = len(arm.data.bones)
    # alto en reposo (primera accion, frame inicial)
    primera = list(acciones.values())[0]; usar(arm, primera); sc.frame_set(int(primera.frame_range[0]))
    dg = bpy.context.evaluated_depsgraph_get(); me = malla.evaluated_get(dg).to_mesh()
    zs = [(malla.matrix_world @ v.co).z for v in me.vertices]; d["alto_m"] = round(max(zs) - min(zs), 3); d["suelo_m"] = round(min(zs), 3)
    malla.evaluated_get(dg).to_mesh_clear()
    d["imagenes"] = [(i.name, list(i.size), bool(i.packed_file)) for i in bpy.data.images]
    # export GLB solo con las acciones pedidas
    usar(arm, primera)
    bpy.ops.object.select_all(action="DESELECT"); arm.select_set(True); malla.select_set(True)
    out = OUT + "/%s_Quest.glb" % nombre
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_animations=True,
                              export_animation_mode="ACTIONS", export_force_sampling=True, export_image_format="AUTO")
    d["glb_mb"] = round(os.path.getsize(out) / 1e6, 2)
    # miniaturas de control: 4 momentos de cada accion, vista 3/4 frontal
    try: sc.render.engine = "BLENDER_EEVEE_NEXT"
    except Exception: sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x = 300; sc.render.resolution_y = 300; sc.render.film_transparent = False
    w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.42, 0.42, 0.44, 1)
    sl = bpy.data.lights.new("K", "SUN"); sl.energy = 3; o = bpy.data.objects.new("K", sl); sc.collection.objects.link(o); o.rotation_euler = (0.8, 0.2, -0.6)
    A = d["alto_m"]
    cd = bpy.data.cameras.new("C"); cd.lens = 50; cd.clip_start = 0.01; cam = bpy.data.objects.new("C", cd); sc.collection.objects.link(cam); sc.camera = cam
    cam.location = (-A * 1.3, -A * 2.6, A * 0.6); cam.rotation_euler = (mathutils.Vector((0, 0, A * 0.5)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    pl = bpy.data.meshes.new("Piso"); pl.from_pydata([(-3, -3, 0), (3, -3, 0), (3, 3, 0), (-3, 3, 0)], [], [(0, 1, 2, 3)]); po = bpy.data.objects.new("Piso", pl); sc.collection.objects.link(po)
    for an, act in acciones.items():
        usar(arm, act); f0, f1 = act.frame_range
        for k in range(4):
            sc.frame_set(int(f0 + (f1 - f0) * k / 4)); sc.render.filepath = OUT + "/prev_%s_%s_%d.png" % (nombre, an, k)
            bpy.ops.render.render(write_still=True)
    info[nombre] = d
    print("LEY", nombre, json.dumps(d))
open(OUT + "/_570_info.json", "w").write(json.dumps(info, indent=1))
print("FIN570")
