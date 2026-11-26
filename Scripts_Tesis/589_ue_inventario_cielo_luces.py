# 589_ue_inventario_cielo_luces.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: solo lectura. 588 mostro SkyAtmosphere activo (el cielo visible lo tapan StarDome/ENV_HorizonMtn) y 2 SkyLight.
#   Se leen sus ajustes caros en Quest (captura en tiempo real, movilidad, intensidad, perspectiva aerea, niebla
#   volumetrica) y las nieblas de altura, para recortar GPU sin cambiar lo que se ve.
import unreal, json, traceback
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/589.json"
r = {"err": None}
def props(o, nombres):
    d = {}
    for n in nombres:
        try:
            v = o.get_editor_property(n); d[n] = str(v)[:80]
        except Exception as e:
            d[n] = "?"
    return d
try:
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        cl = a.get_class().get_name()
        if cl in ("SkyLight", "SkyAtmosphere", "ExponentialHeightFog", "VolumetricCloud", "DirectionalLight", "PostProcessVolume"):
            comps = {}
            for c in a.get_components_by_class(unreal.ActorComponent):
                cn = c.get_class().get_name()
                if cn == "SkyLightComponent":
                    comps[cn] = props(c, ["mobility", "real_time_capture", "source_type", "intensity", "visible", "cast_shadows", "lower_hemisphere_is_black", "affects_world"])
                elif cn == "SkyAtmosphereComponent":
                    comps[cn] = props(c, ["visible", "aerial_pespective_view_distance_scale", "aerial_perspective_start_depth", "height_fog_contribution", "hidden_in_game"])
                elif cn == "ExponentialHeightFogComponent":
                    comps[cn] = props(c, ["visible", "fog_density", "enable_volumetric_fog", "start_distance"])
                elif cn == "DirectionalLightComponent":
                    comps[cn] = props(c, ["mobility", "intensity", "cast_shadows", "atmosphere_sun_light", "visible", "dynamic_shadow_distance_movable_light"])
            r[a.get_actor_label()] = {"clase": cl, "hidden_game": a.get_editor_property("hidden"), "comps": comps}
except Exception:
    r["err"] = traceback.format_exc()[:1500]
open(OUT, "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False, indent=0))
