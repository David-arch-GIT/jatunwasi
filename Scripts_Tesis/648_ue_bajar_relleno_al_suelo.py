# 648_ue_bajar_relleno_al_suelo.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2) - Fecha: 2026-12-02
# Proposito: la usuaria vio "objetos flotando arriba en el cielo". Causa (647): las 512 instancias de RELLENO_Campos
#   (arboles, arbustos, pasto, rocas, pircas, cardones) estaban ~30 m (3000 cm) por ENCIMA del suelo. Antes no se veian
#   porque su distancia de culling por instancia (17-30 m) las ocultaba desde el sendero; con r.CullInstances=0 (arreglo
#   del cuelgue al transmitir) se dibujan todas -> flotaban. Este script baja cada instancia a la altura del suelo real
#   bajo ella (terreno Ground_* o cerros RLV_*), con un leve hundimiento para que no "pisen en el aire".
#   Conserva X, Y, rotacion y escala. Respaldo del mapa: Saved/ClaudeBackups/MAP_pre_flotantes_puertas_20261202.umap
#   DRY = True solo calcula. Escribe Saved/ClaudeBackups/648_bajar_relleno.json
import unreal, json
try:
    DRY
except NameError:
    DRY = True
world = unreal.EditorLevelLibrary.get_editor_world()
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/648_bajar_relleno.json"
HUNDIR = {"Oak": 15.0, "Maple": 15.0, "Cactus": 8.0, "Bush": 6.0, "Grass": 4.0, "Rock": 12.0, "Stone_Fence": 3.0}
res = {"dry": DRY, "comps": [], "sin_suelo": 0}

def suelo(x, y):
    hits = unreal.SystemLibrary.line_trace_multi(world, unreal.Vector(x, y, 20000.0), unreal.Vector(x, y, -20000.0),
                                                 unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    mejor = None
    for h in hits or []:
        t = h.to_tuple()
        act = t[9]
        lab = act.get_actor_label() if act else ""
        if lab.startswith("Ground") or lab.startswith("RLV_"):
            z = t[5].z
            if mejor is None or z > mejor[0]:
                mejor = (z, lab)
    return mejor

actor = None
for a in unreal.EditorLevelLibrary.get_all_level_actors():
    if a.get_actor_label() == "RELLENO_Campos":
        actor = a
        break
if actor is None:
    res["err"] = "no existe RELLENO_Campos"
else:
    if not DRY:
        actor.modify()
    for c in actor.get_components_by_class(unreal.InstancedStaticMeshComponent):
        sm = c.get_editor_property("static_mesh")
        nombre = sm.get_name() if sm else ""
        hundir = 5.0
        for k, v in HUNDIR.items():
            if k in nombre:
                hundir = v
        n = c.get_instance_count()
        nuevos = []
        movs = []
        for i in range(n):
            t = c.get_instance_transform(i, True)
            p = t.translation
            s = suelo(p.x, p.y)
            if s is None:
                # sin terreno detectado (camino/otra superficie): misma bajada medida en el resto (~3005 cm sobre el suelo)
                res["sin_suelo"] += 1
                zn = p.z - 3005.0 - hundir
            else:
                zn = s[0] - hundir
            movs.append(p.z - zn)
            t2 = unreal.Transform(unreal.Vector(p.x, p.y, zn), t.rotation.rotator(), t.scale3d)
            nuevos.append(t2)
        if not DRY:
            c.modify()
            ok = c.batch_update_instances_transforms(0, nuevos, True, True, True)
        res["comps"].append({"comp": c.get_name(), "malla": nombre, "n": n,
                             "bajada_cm_min": (round(min(movs)) if movs else None), "bajada_cm_max": (round(max(movs)) if movs else None)})
    if not DRY:
        actor.post_edit_change()
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
unreal.log("=== 648 listo (DRY=%s) ===" % DRY)
