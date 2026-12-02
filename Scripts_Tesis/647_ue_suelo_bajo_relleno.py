# 647_ue_suelo_bajo_relleno.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2) - Fecha: 2026-12-02
# Proposito: SOLO LECTURA. Para cada instancia ALTA (Z > 1500) de los ISM/HISM, mide la altura del suelo debajo
#   (trazo vertical por canal Visibility contra terreno/cerros RLV_) y calcula cuanto flota. Resume por componente.
#   Escribe Saved/ClaudeBackups/647_suelo_bajo_relleno.json
import unreal, json
world = unreal.EditorLevelLibrary.get_editor_world()
res = []
def suelo(x, y):
    s = unreal.Vector(x, y, 20000.0)
    e = unreal.Vector(x, y, -20000.0)
    hits = unreal.SystemLibrary.line_trace_multi(world, s, e, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    zs = []
    for h in hits or []:
        t = h.to_tuple()
        # (blocking, initial_overlap, time, distance, location, impact_point, normal, impact_normal, phys_mat, hit_actor, hit_component, ...)
        try:
            act = t[9]
            lab = act.get_actor_label() if act else ""
            if lab.startswith("RELLENO"):
                continue
            zs.append((t[5].z, lab))
        except Exception:
            pass
    if not zs:
        return None, ""
    zs.sort(key=lambda v: -v[0])
    return zs[0]
for a in unreal.EditorLevelLibrary.get_all_level_actors():
    try:
        comps = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
    except Exception:
        continue
    for c in comps:
        n = c.get_instance_count()
        altas = []
        for i in range(n):
            t = c.get_instance_transform(i, True)
            if t.translation.z > 1500.0:
                altas.append((i, t.translation))
        if not altas:
            continue
        flot = []
        for (i, p) in altas[:200]:
            zs, lab = suelo(p.x, p.y)
            flot.append({"i": i, "x": round(p.x), "y": round(p.y), "z": round(p.z), "suelo": (round(zs) if zs is not None else None), "sobre": lab,
                         "flota_cm": (round(p.z - zs) if zs is not None else None)})
        res.append({"actor": a.get_actor_label(), "actor_loc": [a.get_actor_location().x, a.get_actor_location().y, a.get_actor_location().z],
                    "comp": c.get_name(), "malla": c.get_editor_property("static_mesh").get_name() if c.get_editor_property("static_mesh") else None,
                    "n": n, "altas": len(altas), "muestras": flot})
with open(r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/647_suelo_bajo_relleno.json", "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
unreal.log("=== 647 listo ===")
