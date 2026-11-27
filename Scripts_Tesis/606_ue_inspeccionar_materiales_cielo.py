# 606_ue_inspeccionar_materiales_cielo.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: SOLO LECTURA. Lee los grafos de M_Stars_Sky (StarDome, enmascarado) y M_Mountains (ENV_HorizonMtn,
#   translucido) + transformaciones de ambos domos, para fusionarlos en UN domo opaco (mismo aspecto, sin sobredibujado).
import unreal, json, traceback
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/606.json"
r = {"err": None}
MEL = unreal.MaterialEditingLibrary
try:
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        if a.get_actor_label() in ("StarDome", "ENV_HorizonMtn"):
            c = a.static_mesh_component
            m = c.get_material(0)
            l = a.get_actor_location(); s = a.get_actor_scale3d(); rt = a.get_actor_rotation()
            d = {"loc": [l.x, l.y, l.z], "esc": [s.x, s.y, s.z], "rot": [rt.pitch, rt.yaw, rt.roll], "mat": m.get_path_name(),
                 "translucency_sort": c.get_editor_property("translucency_sort_priority")}
            base = m.get_base_material() if hasattr(m, "get_base_material") else m
            d["base"] = base.get_path_name()
            for p in ("blend_mode", "shading_model", "two_sided", "opacity_mask_clip_value", "is_sky", "disable_depth_test", "use_emissive_for_dynamic_area_lighting"):
                try: d[p] = str(base.get_editor_property(p))
                except Exception: pass
            if isinstance(m, unreal.MaterialInstanceConstant):
                d["params_s"] = [[p.parameter_info.name, p.parameter_value] for p in m.get_editor_property("scalar_parameter_values")]
                d["params_t"] = [[p.parameter_info.name, p.parameter_value.get_path_name() if p.parameter_value else None] for p in m.get_editor_property("texture_parameter_values")]
                d["params_v"] = [[p.parameter_info.name, str(p.parameter_value)] for p in m.get_editor_property("vector_parameter_values")]
            exprs = []
            try:
                for e in unreal.MaterialEditingLibrary.get_material_expressions(base) if hasattr(MEL, "get_material_expressions") else []:
                    x = {"cls": e.get_class().get_name(), "name": e.get_name()}
                    for p in ("texture", "constant", "r", "g", "b", "a", "parameter_name", "default_value", "coordinate_index", "u_tiling", "v_tiling", "exponent", "const_a", "const_b", "speed_x", "speed_y"):
                        try:
                            v = e.get_editor_property(p)
                            x[p] = v.get_path_name() if hasattr(v, "get_path_name") else str(v)
                        except Exception: pass
                    exprs.append(x)
            except Exception as ex:
                exprs.append(str(ex)[:200])
            d["exprs"] = exprs
            # conexiones a las salidas del material
            outs = {}
            for prop in ("MP_EMISSIVE_COLOR", "MP_OPACITY", "MP_OPACITY_MASK", "MP_BASE_COLOR"):
                try:
                    n = MEL.get_material_property_input_node(base, getattr(unreal.MaterialProperty, prop))
                    outs[prop] = n.get_name() if n else None
                except Exception as ex:
                    outs[prop] = "?" + str(ex)[:80]
            d["salidas"] = outs
            r[a.get_actor_label()] = d
except Exception:
    r["err"] = traceback.format_exc()[:2000]
open(OUT, "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False, indent=1))
