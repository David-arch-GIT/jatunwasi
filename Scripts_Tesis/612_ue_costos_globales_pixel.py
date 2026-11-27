# 612_ue_costos_globales_pixel.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-27
# Proposito: SOLO LECTURA. 611 mostro que los triangulos NO son el problema (~150-170k en vista, presupuesto ~1M).
#   Con resolucion 0.5 y MSAA 2x la GPU igual va al tope -> se buscan costos que se pagan en TODA la pantalla o
#   en cada cuadro: SkyAtmosphere (LUTs por cuadro + perspectiva aerea en cada pixel), SkyLight con captura en tiempo
#   real, sombras dinamicas (direccional/CSM, puntuales), niebla volumetrica, luces movibles y su radio, translucidos
#   y aditivos (luciernagas), post-proceso, capturas de escena. No modifica nada. Salida: Saved/ClaudeBackups/612.json
import unreal, json, traceback
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/612.json"
r = {"err": None, "skylights": [], "direccionales": [], "atmosfera": [], "niebla": [], "luces_sombra": [], "pp": [], "capturas": [],
     "translucidos": []}

def g(o, p):
    try:
        v = o.get_editor_property(p)
        return v if isinstance(v, (bool, int, float, str)) else str(v)
    except Exception:
        return "?"

try:
    nmov = 0
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        lb = a.get_actor_label(); oculto = bool(a.is_hidden_ed() or g(a, "hidden") is True)
        for c in a.get_components_by_class(unreal.SkyLightComponent):
            r["skylights"].append({"a": lb, "oculto": oculto, "vis": c.is_visible(), "real_time_capture": g(c, "real_time_capture"), "mobility": g(c, "mobility"),
                                   "cast_shadows": g(c, "cast_shadows"), "source": g(c, "source_type"), "intensity": g(c, "intensity")})
        for c in a.get_components_by_class(unreal.DirectionalLightComponent):
            r["direccionales"].append({"a": lb, "oculto": oculto, "vis": c.is_visible(), "mobility": g(c, "mobility"), "cast_shadows": g(c, "cast_shadows"),
                                       "dyn_shadow_distance": g(c, "dynamic_shadow_distance_movable_light"), "csm": g(c, "dynamic_shadow_cascades"),
                                       "atmosphere_sun": g(c, "atmosphere_sun_light"), "intensity": g(c, "intensity")})
        for c in a.get_components_by_class(unreal.SkyAtmosphereComponent):
            r["atmosfera"].append({"a": lb, "oculto": oculto, "vis": c.is_visible(), "aerial_scale": g(c, "aerial_perspective_view_distance_scale")})
        for c in a.get_components_by_class(unreal.ExponentialHeightFogComponent):
            r["niebla"].append({"a": lb, "oculto": oculto, "vis": c.is_visible(), "volumetric": g(c, "volumetric_fog"), "density": g(c, "fog_density")})
        for c in a.get_components_by_class(unreal.LocalLightComponent):
            if g(c, "mobility") == str(unreal.ComponentMobility.MOVABLE) or "MOVABLE" in str(g(c, "mobility")):
                nmov += 1
            if c.is_visible() and g(c, "cast_shadows") is True and "STATIC" not in str(g(c, "mobility")):
                r["luces_sombra"].append({"a": lb, "mob": g(c, "mobility"), "radio": g(c, "attenuation_radius")})
        if isinstance(a, unreal.PostProcessVolume):
            s = a.settings
            r["pp"].append({"a": lb, "unbound": g(a, "unbound"), "enabled": g(a, "enabled"), "bloom": g(s, "bloom_intensity") if g(s, "override_bloom_intensity") is True else "-"})
        for c in a.get_components_by_class(unreal.SceneCaptureComponent):
            r["capturas"].append({"a": lb, "every_frame": g(c, "capture_every_frame"), "on_move": g(c, "capture_on_movement"), "vis": c.is_visible()})
        if not oculto:
            for c in a.get_components_by_class(unreal.StaticMeshComponent):
                m = c.static_mesh
                if not m or not c.is_visible(): continue
                for i in range(c.get_num_materials()):
                    mi = c.get_material(i)
                    if not mi: continue
                    try:
                        b = mi.get_base_material(); bm = b.get_editor_property("blend_mode")
                    except Exception: continue
                    if bm in (unreal.BlendMode.BLEND_TRANSLUCENT, unreal.BlendMode.BLEND_ADDITIVE):
                        n = c.get_instance_count() if isinstance(c, unreal.InstancedStaticMeshComponent) else 1
                        b0 = unreal.SystemLibrary.get_component_bounds(c)
                        r["translucidos"].append({"a": lb, "mesh": m.get_name(), "mat": mi.get_name(), "blend": str(bm), "n": n,
                                                  "radio_cm": round(b0[2])})
    r["luces_movibles"] = nmov
    r["translucidos"] = sorted(r["translucidos"], key=lambda x: -x["n"] * x["radio_cm"])[:40]
except Exception:
    r["err"] = traceback.format_exc()[:2500]
open(OUT, "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False, indent=1))

