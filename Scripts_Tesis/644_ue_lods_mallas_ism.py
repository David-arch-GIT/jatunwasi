# 644_ue_lods_mallas_ism.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2) - Fecha: 2026-12-01 (noche)
# Proposito: SOLO LECTURA. Para cada malla usada por componentes ISM/HISM del nivel: numero de LODs, triangulos por LOD
#   y screen size por LOD, + instancias totales. Sirve para elegir un LOD FIJO por grupo (con r.CullInstances=0 la GPU
#   ya no elige el LOD por instancia y dibujaria todos los LODs a la vez).
#   Escribe Saved/ClaudeBackups/644_lods_mallas_ism.json
import unreal, json
res = {}
for a in unreal.EditorLevelLibrary.get_all_level_actors():
    try:
        comps = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
    except Exception:
        continue
    for c in comps:
        sm = c.get_editor_property("static_mesh")
        if not sm:
            continue
        k = sm.get_path_name()
        if k not in res:
            lods = []
            for i in range(sm.get_num_lods()):
                lods.append({"tris": sm.get_num_triangles(i), "verts": sm.get_num_vertices(i)})
            try:
                ss = [float(x) for x in unreal.EditorStaticMeshLibrary.get_lod_screen_sizes(sm)]
            except Exception as e:
                ss = str(e)
            res[k] = {"lods": lods, "screen": ss, "instancias": 0, "actores": []}
        res[k]["instancias"] += c.get_instance_count()
        lab = a.get_actor_label()
        if lab not in res[k]["actores"]:
            res[k]["actores"].append(lab)
with open(r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/644_lods_mallas_ism.json", "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
unreal.log("=== 644 listo: %d mallas ===" % len(res))
