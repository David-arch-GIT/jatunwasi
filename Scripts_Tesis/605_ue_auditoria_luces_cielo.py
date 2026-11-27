# 605_ue_auditoria_luces_cielo.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: SOLO LECTURA (complemento de 604). Movilidad/radio/sombras de las 50 luces, estado de SkyAtmosphere,
#   VolumetricCloud, niebla, SkyLights y domos (StarDome / ENV_HorizonMtn), e instancias reales del bosque PCG.
import unreal, json, traceback
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/605.json"
r = {"err": None, "luces": [], "cielo": [], "pcg": {}}
try:
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        lb = a.get_actor_label(); cls = a.get_class().get_name()
        for c in a.get_components_by_class(unreal.LightComponent):
            d = {"actor": lb, "cls": c.get_class().get_name(), "mob": str(c.get_editor_property("mobility")).split(".")[-1],
                 "vis": c.is_visible(), "sombra": c.get_editor_property("cast_shadows"),
                 "int": round(c.get_editor_property("intensity"), 2), "maxdist": round(c.get_editor_property("max_draw_distance"))}
            try: d["radio"] = round(c.get_editor_property("attenuation_radius"))
            except Exception: pass
            l = a.get_actor_location(); d["loc"] = [round(l.x), round(l.y), round(l.z)]
            r["luces"].append(d)
        if cls in ("SkyAtmosphere", "VolumetricCloud", "ExponentialHeightFog", "SkyLight") or lb in ("StarDome", "ENV_HorizonMtn"):
            comps = []
            for c in a.get_components_by_class(unreal.ActorComponent):
                e = {"c": c.get_class().get_name()}
                for p in ("visible", "hidden_in_game", "mobility", "real_time_capture", "fog_density", "volumetric_fog", "cast_shadows"):
                    try: e[p] = str(c.get_editor_property(p))
                    except Exception: pass
                comps.append(e)
            r["cielo"].append({"actor": lb, "cls": cls, "hidden_ed": a.is_hidden_ed(), "hidden_game": a.get_editor_property("hidden"), "comps": comps})
        if lb.startswith("PCG_") or lb.startswith("RELLENO_") or lb.startswith("HORIZ_") or lb.startswith("HACFOR_"):
            n = 0; masked = 0
            for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
                k = c.get_instance_count(); n += k
                mats = [c.get_material(i) for i in range(c.get_num_materials())]
                if any(m and "Foliage" in m.get_name() or (m and "Impostor" in m.get_name()) for m in mats): masked += k
            r["pcg"][lb] = [n, masked]
except Exception:
    r["err"] = traceback.format_exc()[:2000]
open(OUT, "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False))
