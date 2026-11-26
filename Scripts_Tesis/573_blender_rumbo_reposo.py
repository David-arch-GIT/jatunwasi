# 573_blender_rumbo_reposo.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: solo lectura. En UE el frente de cada leyenda se midio en la pose de REFERENCIA (T-pose) y dio
#   -7.6 (Karisiri) / +11.4 (Condenado) / -0.3 (Duende) grados. Aqui se compara, en los GLB finales (570), el rumbo
#   de la pose de referencia contra el de cada animacion (caderas y pies), para saber hacia donde mira de verdad.
#   (promedio de VECTORES, no de angulos: los angulos cerca de +-180 se promediaban mal)
import bpy, math, json
F = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/Models/leyendas_tripo/final/"
res = {}
for n in ("Karisiri", "Condenado", "Duende"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=F + n + "_Quest.glb")
    sc = bpy.context.scene
    arm = [o for o in sc.objects if o.type == "ARMATURE"][0]
    def pb(s): return [b for b in arm.pose.bones if b.name.endswith(s)][0]
    def rumbo(par):
        a, b = pb(par[0]), pb(par[1])
        v = (arm.matrix_world @ b.head) - (arm.matrix_world @ a.head)
        return v
    d = {}
    arm.data.pose_position = "REST"; bpy.context.view_layer.update()
    g = lambda v: round(math.degrees(math.atan2(v.y, v.x)), 1)
    d["ref_caderas"] = g(rumbo(("LeftUpLeg", "RightUpLeg"))); d["ref_pies"] = g(rumbo(("LeftFoot", "RightFoot")))
    arm.data.pose_position = "POSE"
    for act in bpy.data.actions:
        arm.animation_data_create(); arm.animation_data.action = act
        try:
            if act.slots: arm.animation_data.action_slot = act.slots[0]
        except Exception: pass
        f0, f1 = act.frame_range; c = []; p = []
        for i in range(8):
            sc.frame_set(int(f0 + (f1 - f0) * i / 8)); c.append(rumbo(("LeftUpLeg", "RightUpLeg"))); p.append(rumbo(("LeftFoot", "RightFoot")))
        d[act.name] = {"caderas": g(sum(c, c[0] * 0)), "pies": g(sum(p, p[0] * 0)), "caderas_min_max": [min(g(x) for x in c), max(g(x) for x in c)]}
    res[n] = d
print("RUMBO", json.dumps(res))

