# 652_ue_puertas_proximidad_sin_bloqueo.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2) - Fecha: 2026-12-02
# Proposito (pedido de la usuaria 2-dic): "me gustaba cuando estaba cerrado y al acercarme se abria" + "en la hacienda
#   habia puertas que no me dejaban pasar en la planta baja" (651: las HOJAS abiertas de PUERTA_Hacienda, BlockAll, giradas
#   95 grados hacia el interior, cortaban el paso del rayo de locomocion).
#   Revierte 629 (puertas fijas abiertas) y quita el bloqueo:
#   - las 4 BP_PuertaProximidad: hojas CERRADAS (yaw 0) -> el BP las abre al entrar en la Zona (r 380) y las cierra al salir;
#   - Zona: QueryOnly + OverlapAllDynamic + eventos de overlap (como antes de 629);
#   - hojas: SIN colision y sin afectar el NavMesh -> nunca frenan al visitante (abiertas o cerradas).
#   Gotcha (629): re-buscar actor y componente en cada paso; c.modify() + set_relative_rotation(rot, False, False).
#   Respaldo del mapa: Saved/ClaudeBackups/MAP_pre_flotantes_puertas_20261202.umap
#   Escribe Saved/ClaudeBackups/652_puertas.json
import unreal, json
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/652_puertas.json"
NOMBRES = ["PUERTA_Templo", "PUERTA_Hacienda", "PUERTA_Convento_A", "PUERTA_Convento_B"]
res = {"puertas": []}

def actor(nombre):
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        if a.get_actor_label() == nombre:
            return a
    return None

def comp(a, nombre):
    for c in a.get_components_by_class(unreal.SceneComponent):
        if c.get_name() == nombre:
            return c
    return None

for n in NOMBRES:
    a = actor(n)
    if a is None:
        res["puertas"].append({"actor": n, "err": "no existe"})
        continue
    a.modify()
    for h in ("HojaIzq", "HojaDer"):
        c = comp(actor(n), h)
        c.modify()
        r = c.get_editor_property("relative_rotation")
        c.set_relative_rotation(unreal.Rotator(r.roll, r.pitch, 0.0), False, False)
        c = comp(actor(n), h)
        c.modify()
        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        c.set_editor_property("can_ever_affect_navigation", False)
    z = comp(actor(n), "Zona")
    z.modify()
    z.set_collision_profile_name("OverlapAllDynamic")
    z.set_collision_enabled(unreal.CollisionEnabled.QUERY_ONLY)
    z.set_editor_property("generate_overlap_events", True)
    # verificar
    a = actor(n)
    info = {"actor": n}
    for nm in ("HojaIzq", "HojaDer", "Zona"):
        c = comp(a, nm)
        info[nm] = {"yaw": round(c.get_editor_property("relative_rotation").yaw, 1), "col": str(c.get_collision_enabled()),
                    "perfil": str(c.get_collision_profile_name()), "overlap": c.get_editor_property("generate_overlap_events")}
    res["puertas"].append(info)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
unreal.log("=== 652 listo ===")
