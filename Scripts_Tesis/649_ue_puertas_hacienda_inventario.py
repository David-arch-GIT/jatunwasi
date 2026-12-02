# 649_ue_puertas_hacienda_inventario.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2) - Fecha: 2026-12-02
# Proposito: SOLO LECTURA. La usuaria: "en la hacienda habia puertas que no me dejaban pasar en la planta baja".
#   Lista actores/componentes cuyo nombre, etiqueta o malla sugiere puerta/porton/reja/barrera, con su posicion,
#   colision efectiva (componente) y si estan cerca de la Hacienda; y las 4 BP_PuertaProximidad (estado de hojas y Zona).
#   Escribe Saved/ClaudeBackups/649_puertas_inventario.json
import unreal, json, re
pat = re.compile(r"(puerta|door|porton|portal|gate|reja|barr|bar_|cancel|tranca|hoja|wall_door|arch)", re.I)
res = {"puertas": [], "proximidad": []}
for a in unreal.EditorLevelLibrary.get_all_level_actors():
    lab = a.get_actor_label()
    cls = a.get_class().get_name()
    loc = a.get_actor_location()
    comps = a.get_components_by_class(unreal.PrimitiveComponent)
    if "PuertaProximidad" in cls:
        info = {"actor": lab, "loc": [round(loc.x), round(loc.y), round(loc.z)], "yaw": round(a.get_actor_rotation().yaw, 1), "comps": []}
        for c in comps:
            info["comps"].append({"comp": c.get_name(), "col": str(c.get_collision_enabled()), "perfil": str(c.get_collision_profile_name()),
                                  "rot": [round(v, 1) for v in [c.get_editor_property("relative_rotation").yaw]],
                                  "gen_overlap": c.get_editor_property("generate_overlap_events")})
        res["proximidad"].append(info)
        continue
    for c in comps:
        malla = ""
        if isinstance(c, unreal.StaticMeshComponent) and c.get_editor_property("static_mesh"):
            malla = c.get_editor_property("static_mesh").get_name()
        texto = " ".join([lab, c.get_name(), malla] + [str(t) for t in a.tags])
        if not pat.search(texto):
            continue
        col = str(c.get_collision_enabled())
        o, e, r = unreal.SystemLibrary.get_component_bounds(c)
        res["puertas"].append({"actor": lab, "clase": cls, "comp": c.get_name(), "malla": malla, "loc": [round(loc.x), round(loc.y), round(loc.z)],
                               "centro": [round(o.x), round(o.y), round(o.z)], "ext": [round(e.x), round(e.y), round(e.z)],
                               "col": col, "perfil": str(c.get_collision_profile_name()), "visible": c.is_visible(),
                               "hidden_game": a.is_hidden_ed() if False else c.get_editor_property("hidden_in_game"),
                               "tags": [str(t) for t in a.tags]})
with open(r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/649_puertas_inventario.json", "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
unreal.log("=== 649 listo ===")

