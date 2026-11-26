# 579_ue_verificar_guia_controles_inicio.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: solo lectura. La usuaria pregunta si el cartel de controles esta en el inicio. Verifica el actor
#   GUIA_Controles (posicion respecto del PlayerStart, oculto en juego, tiempo de vida, material/textura) y
#   exporta la textura T_GuiaControles para comparar con guia_controles_v3.png. Pone la camara del editor en el
#   ojo del jugador en el PlayerStart mirando al cartel (para la captura).
import unreal, json, math, traceback
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/579.json"
r = {}
try:
    acts = unreal.EditorLevelLibrary.get_all_level_actors()
    ps = [a for a in acts if a.get_class().get_name() == "PlayerStart"]
    r["playerstart"] = [[round(v) for v in (a.get_actor_location().x, a.get_actor_location().y, a.get_actor_location().z, a.get_actor_rotation().yaw)] for a in ps]
    g = [a for a in acts if "GUIA_Controles" in a.get_actor_label() or "Controles" in a.get_actor_label()]
    r["guias"] = []
    for a in g:
        d = {"label": a.get_actor_label(), "clase": a.get_class().get_name(), "loc": [round(v) for v in (a.get_actor_location().x, a.get_actor_location().y, a.get_actor_location().z)],
             "yaw": round(a.get_actor_rotation().yaw, 1), "oculto_juego": a.get_editor_property("hidden"), "lifespan": a.get_editor_property("initial_life_span")}
        sm = a.get_component_by_class(unreal.StaticMeshComponent)
        if sm:
            m = sm.get_material(0); d["mat"] = m.get_path_name() if m else None; d["visible"] = sm.get_editor_property("visible")
            d["escala"] = [round(v, 2) for v in (a.get_actor_scale3d().x, a.get_actor_scale3d().y, a.get_actor_scale3d().z)]
        if ps:
            P = ps[0].get_actor_location(); L = a.get_actor_location()
            d["dist_inicio_cm"] = round(math.hypot(L.x - P.x, L.y - P.y))
        r["guias"].append(d)
    t = unreal.load_asset("/Game/JWN/UI/T_GuiaControles")
    r["textura"] = [t.blueprint_get_size_x(), t.blueprint_get_size_y()] if t else None
    ai = unreal.EditorAssetLibrary.find_asset_data("/Game/JWN/UI/T_GuiaControles")
    try:
        r["fuente_textura"] = str(t.get_editor_property("asset_import_data").get_first_filename())
    except Exception as e:
        r["fuente_err"] = str(e)[:100]
    if ps and g:
        P = ps[0].get_actor_location(); L = g[0].get_actor_location()
        cam = unreal.Vector(P.x, P.y, P.z + 140)
        unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(cam, unreal.MathLibrary.find_look_at_rotation(cam, L))
except Exception:
    r["err"] = traceback.format_exc()[:1500]
open(OUT, "w").write(json.dumps(r, ensure_ascii=False))
