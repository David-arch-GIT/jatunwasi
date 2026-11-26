# 574_ue_leyendas_ajuste.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: ajustes tras 572/573:
#   - el frente medido en UE (-7.6 / +11.4) era la cadera del Idle, no el cuerpo: por los pies (573) Karisiri y Duende
#     miran recto y el Condenado camina recto -> yaw relativo -90 en las 3 (misma convencion que el giro del BP,
#     sin saltos al acercarse) y PaseoJW.YawOffsetMalla = -90.
#   - el Duende: el GLB con una sola accion se importo como "Duende_Quest_Anim" -> es el saludo; Idle = Walk = saludo,
#     al 75 % de velocidad (0.57 s era un saludo muy nervioso).
#   - LODs automaticos (3) de las 3 mallas para Quest.
#   No guarda el mapa. Salida: Saved/ClaudeBackups/leyendas_574.json
import unreal, json, traceback
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/leyendas_574.json"
eal = unreal.EditorAssetLibrary
res = {"err": None}
def actor(lb):
    return [a for a in unreal.EditorLevelLibrary.get_all_level_actors() if a.get_actor_label() == lb][0]
try:
    for lb in ("Cria_Karisiri", "Cria_Condenado", "Cria_Duende"):
        a = actor(lb); c = a.get_component_by_class(unreal.SkeletalMeshComponent)
        c.set_editor_property("relative_rotation", unreal.Rotator(pitch=0.0, yaw=-90.0, roll=0.0))
        a.get_component_by_class(unreal.JWPaseoCriatura).set_editor_property("yaw_offset_malla", -90.0)
    wave = unreal.load_asset("/Game/JWN/Leyendas/Duende/Duende_Quest/SkeletalMeshes/Duende_Quest_Anim")
    wave.set_editor_property("rate_scale", 0.75); eal.save_loaded_asset(wave)
    a = actor("Cria_Duende"); c = a.get_component_by_class(unreal.SkeletalMeshComponent)
    a.set_editor_property("IdleAnim", wave); a.set_editor_property("WalkAnim", wave)
    ad = c.get_editor_property("animation_data")
    ad.set_editor_property("anim_to_play", wave); ad.set_editor_property("saved_looping", True); ad.set_editor_property("saved_playing", True)
    c.set_editor_property("animation_data", ad)
    sme = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
    res["sme_metodos"] = [m for m in dir(sme) if "lod" in m.lower()]
    for n in ("Karisiri", "Condenado", "Duende"):
        skm = unreal.load_asset("/Game/JWN/Leyendas/%s/%s_Quest/SkeletalMeshes/%s_Quest" % (n, n, n))
        d = {}
        try:
            d["antes"] = sme.get_lod_count(skm)
        except Exception as e:
            d["antes_err"] = str(e)[:120]
        try:
            d["regen"] = sme.regenerate_lod(skm, 3, False, False)
            d["despues"] = sme.get_lod_count(skm)
            eal.save_loaded_asset(skm)
        except Exception as e:
            d["regen_err"] = str(e)[:200]
        res[n] = d
    for lb in ("Cria_Karisiri", "Cria_Condenado", "Cria_Duende"):
        a = actor(lb); c = a.get_component_by_class(unreal.SkeletalMeshComponent); pj = a.get_component_by_class(unreal.JWPaseoCriatura)
        res[lb] = {"rel_yaw": c.get_editor_property("relative_rotation").yaw, "anim0": c.get_editor_property("animation_data").get_editor_property("anim_to_play").get_name(),
                   "idle": a.get_editor_property("IdleAnim").get_name(), "walk": a.get_editor_property("WalkAnim").get_name(),
                   "paseo": [pj.get_editor_property("solo_si_nombre_contiene"), pj.get_editor_property("velocidad"), pj.get_editor_property("yaw_offset_malla")],
                   "fraccion": a.get_editor_property("FraccionAcerca")}
except Exception:
    res["err"] = traceback.format_exc()[:2000]
open(OUT, "w", encoding="utf-8").write(json.dumps(res, ensure_ascii=False, indent=1))
