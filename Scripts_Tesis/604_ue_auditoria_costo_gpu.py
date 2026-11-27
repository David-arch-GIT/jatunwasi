# 604_ue_auditoria_costo_gpu.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: SOLO LECTURA. Un docente observo que la app va "al filo" (GPU ~98 % en la plaza, 8-9x sobredibujado).
#   Inventario de lo que cuesta GPU en pantalla: domos/cielo (tamano, material, blend mode), mallas translucidas,
#   follaje enmascarado (RELLENO_*, PCG, ISM/HISM: instancias, cull, material), luces dinamicas y niebla.
import unreal, json, traceback
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/604.json"
r = {"err": None, "cielo": [], "translucidos": [], "follaje": [], "luces": {}, "otros": []}

def blend(mi):
    try:
        base = mi.get_base_material() if hasattr(mi, "get_base_material") else mi
        return str(base.get_editor_property("blend_mode")).split(".")[-1], base.get_path_name()
    except Exception as e:
        return "?", str(e)[:60]

try:
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        lb = a.get_actor_label(); cls = a.get_class().get_name()
        if "Light" in cls and "Component" not in cls:
            r["luces"][cls] = r["luces"].get(cls, 0) + 1
        if cls in ("ExponentialHeightFog", "SkyAtmosphere", "VolumetricCloud", "SkyLight", "PostProcessVolume"):
            r["otros"].append([lb, cls])
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            sm = c.get_editor_property("static_mesh")
            if not sm:
                continue
            ext = a.get_actor_scale3d()
            mats = [c.get_material(i) for i in range(c.get_num_materials())]
            bms = [blend(m) for m in mats if m]
            n = c.get_instance_count() if isinstance(c, unreal.InstancedStaticMeshComponent) else 1
            grande = max(abs(ext.x), abs(ext.y), abs(ext.z)) >= 50
            info = {"actor": lb, "comp": c.get_name(), "mesh": sm.get_name(), "n": n,
                    "blend": [b[0] for b in bms], "mat": [b[1].split("/")[-1] for b in bms],
                    "cull": round(c.get_editor_property("ld_max_draw_distance")),
                    "visible": c.is_visible() and not a.is_hidden_ed()}
            if grande or any(k in lb.upper() for k in ("SKY", "DOME", "STAR", "HORIZON", "CIELO", "ENV_")):
                info["escala"] = [round(ext.x), round(ext.y), round(ext.z)]
                r["cielo"].append(info)
            elif any(b[0] in ("BLEND_TRANSLUCENT", "BLEND_ADDITIVE", "BLEND_MODULATE") for b in bms):
                r["translucidos"].append(info)
            elif n > 50 or any(b[0] == "BLEND_MASKED" for b in bms):
                r["follaje"].append(info)
    r["follaje"].sort(key=lambda x: -x["n"])
    r["follaje_total_inst"] = sum(x["n"] for x in r["follaje"])
    r["follaje"] = r["follaje"][:60]
except Exception:
    r["err"] = traceback.format_exc()[:2000]
open(OUT, "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False))
