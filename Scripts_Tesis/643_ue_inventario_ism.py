# 643_ue_inventario_ism.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2) - Fecha: 2026-12-01 (noche)
# Proposito: SOLO LECTURA. En el visor, caminando al templo + transmitiendo, la GPU falla (GPU PAGE FAULT); con
#   ShowFlag.InstancedStaticMeshes/InstancedFoliage 0 la misma caminata PASA. Inventario de todos los componentes
#   instanciados (ISM/HISM, PCG, foliage) del nivel: actor, clase, malla, n de instancias, LODs, materiales, WPO,
#   distancias de culling, y si quedan cerca del camino plaza->templo (X -600..800, Y -900..3300).
#   Escribe Saved/ClaudeBackups/643_inventario_ism.json
import unreal, json
world = unreal.EditorLevelLibrary.get_editor_world()
res = {"mapa": world.get_path_name(), "comps": []}
actors = unreal.EditorLevelLibrary.get_all_level_actors()
n = 0
for a in actors:
    try:
        comps = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
    except Exception:
        continue
    for c in comps:
        n += 1
        if n > 5000:
            break
        try:
            sm = c.get_editor_property("static_mesh")
            cnt = c.get_instance_count()
            mats = []
            for i in range(c.get_num_materials()):
                m = c.get_material(i)
                mats.append(m.get_path_name() if m else None)
            b = c.bounds if hasattr(c, "bounds") else None
            org, ext = a.get_actor_bounds(False)
            # caja del componente (aprox con todos sus instancias)
            cb = c.get_editor_property("bounds") if False else None
            lods = sm.get_num_lods() if sm else 0
            tris = sm.get_num_triangles(0) if sm else 0
            verts = sm.get_num_vertices(0) if sm else 0
            try:
                cmin = c.get_editor_property("instance_start_cull_distance")
                cmax = c.get_editor_property("instance_end_cull_distance")
            except Exception:
                cmin = cmax = None
            res["comps"].append({
                "actor": a.get_actor_label(), "actor_clase": a.get_class().get_name(), "comp": c.get_name(),
                "comp_clase": c.get_class().get_name(), "malla": sm.get_path_name() if sm else None,
                "instancias": cnt, "lods": lods, "tris_lod0": tris, "verts_lod0": verts, "materiales": mats,
                "cull": [cmin, cmax], "visible": c.is_visible(),
                "actor_centro": [org.x, org.y, org.z], "actor_ext": [ext.x, ext.y, ext.z],
                "movilidad": str(c.get_editor_property("mobility")),
            })
        except Exception as e:
            res["comps"].append({"actor": a.get_actor_label(), "comp": c.get_name(), "error": str(e)})
res["total_comps"] = n
with open(r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/643_inventario_ism.json", "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
unreal.log("=== 643 inventario ISM listo: %d componentes ===" % n)
