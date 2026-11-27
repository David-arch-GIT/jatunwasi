# 613_ue_inspeccionar_neblina_halos.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-27
# Proposito: SOLO LECTURA. 612 encontro las superficies translucidas mas grandes del mapa: RELLENO_Neblina (30 planos
#   translucidos de neblina baja), halos TMP2/HACP (esferas translucidas), luciernagas/animas (aditivas). Cada capa
#   translucida grande se pinta entera por ojo -> sobredibujado. Se leen tamano real por instancia (cm), altura,
#   cuantas quedan cerca de cada zona, y los nodos del material (DepthFade / SceneDepth = lectura de profundidad,
#   muy cara en Quest con MSAA). Salida: Saved/ClaudeBackups/613.json
import unreal, json, traceback
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/613.json"
ACTORES = ("RELLENO_Neblina", "TMP2_Halo", "HACP_Halo", "RELLENO_Luciernagas", "RELLENO_Animas")
MEL = unreal.MaterialEditingLibrary
r = {"err": None}
try:
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        lb = a.get_actor_label()
        if lb not in ACTORES: continue
        d = {"clase": a.get_class().get_name(), "comps": []}
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            m = c.static_mesh; mb = m.get_bounds()
            e = {"mesh": m.get_name(), "mesh_ext_cm": [round(mb.box_extent.x * 2), round(mb.box_extent.y * 2), round(mb.box_extent.z * 2)],
                 "cull": c.get_editor_property("ld_max_draw_distance"), "mat": [], "inst": []}
            if isinstance(c, unreal.InstancedStaticMeshComponent):
                e["end_cull"] = c.get_editor_property("instance_end_cull_distance")
                for i in range(min(c.get_instance_count(), 40)):
                    t = c.get_instance_transform(i, True)
                    e["inst"].append([round(t.translation.x), round(t.translation.y), round(t.translation.z),
                                      round(t.scale3d.x, 2), round(t.scale3d.y, 2), round(t.scale3d.z, 2)])
            for k in range(c.get_num_materials()):
                mi = c.get_material(k)
                if not mi: continue
                b = mi.get_base_material()
                nodos = []
                try:
                    for prop in ("MP_EMISSIVE_COLOR", "MP_OPACITY", "MP_BASE_COLOR"):
                        n = MEL.get_material_property_input_node(b, getattr(unreal.MaterialProperty, prop))
                        nodos.append([prop, n.get_class().get_name() if n else None])
                except Exception as ex:
                    nodos.append(str(ex)[:100])
                usados = sorted(set(x.get_class().get_name() for x in MEL.get_used_textures(b))) if False else []
                e["mat"].append({"mi": mi.get_name(), "base": b.get_path_name(), "blend": str(b.get_editor_property("blend_mode")),
                                 "shading": str(b.get_editor_property("shading_model")), "two_sided": b.get_editor_property("two_sided"),
                                 "salidas": nodos, "instrucciones": str(MEL.get_statistics(b)) if hasattr(MEL, "get_statistics") else "?"})
            d["comps"].append(e)
        r[lb] = d
except Exception:
    r["err"] = traceback.format_exc()[:2500]
open(OUT, "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False, indent=1))
