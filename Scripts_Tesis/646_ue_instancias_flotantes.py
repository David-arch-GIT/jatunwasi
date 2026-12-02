# 646_ue_instancias_flotantes.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2) - Fecha: 2026-12-02
# Proposito: SOLO LECTURA. La usuaria ve "objetos flotando arriba en el cielo" con el APK TRANSMITIR5 (r.CullInstances=0:
#   la GPU ya no descarta instancias por distancia ni instancias invalidas). Lista, por componente ISM/HISM, las
#   instancias que quedan ALTAS (Z mundo > 1500 cm) o muy lejos del suelo, y las que estan fuera del mapa.
#   Ademas mide la altura del suelo bajo cada instancia alta (trazo hacia abajo) para separar "en un cerro" de "flotando".
#   Escribe Saved/ClaudeBackups/646_instancias_flotantes.json
import unreal, json
world = unreal.EditorLevelLibrary.get_editor_world()
res = {"comps": []}
def suelo_bajo(x, y, ztop):
    s = unreal.Vector(x, y, ztop + 50000.0)
    e = unreal.Vector(x, y, -50000.0)
    hit = unreal.SystemLibrary.line_trace_single(world, s, e, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
    if hit and hit.to_tuple()[0]:
        t = hit.to_tuple()
        return t[4].z if hasattr(t[4], "z") else None
    return None
for a in unreal.EditorLevelLibrary.get_all_level_actors():
    try:
        comps = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
    except Exception:
        continue
    for c in comps:
        n = c.get_instance_count()
        if n == 0:
            continue
        altas = []
        zs = []
        for i in range(n):
            t = c.get_instance_transform(i, True)
            z = t.translation.z
            zs.append(z)
            if z > 1500.0:
                altas.append((i, t.translation.x, t.translation.y, z))
        item = {"actor": a.get_actor_label(), "comp": c.get_name(),
                "malla": (c.get_editor_property("static_mesh").get_name() if c.get_editor_property("static_mesh") else None),
                "n": n, "zmin": min(zs), "zmax": max(zs), "altas": len(altas),
                "cull": [c.get_editor_property("instance_start_cull_distance"), c.get_editor_property("instance_end_cull_distance")],
                "visible": c.is_visible(), "hidden_in_game": c.get_editor_property("hidden_in_game")}
        muestra = []
        for (i, x, y, z) in altas[:6]:
            muestra.append({"i": i, "x": round(x), "y": round(y), "z": round(z)})
        item["muestra_altas"] = muestra
        res["comps"].append(item)
with open(r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/646_instancias_flotantes.json", "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
unreal.log("=== 646 listo ===")
