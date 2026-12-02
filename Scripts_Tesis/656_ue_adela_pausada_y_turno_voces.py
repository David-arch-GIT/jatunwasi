# 656_ue_adela_pausada_y_turno_voces.py
# Proyecto: Jatun Wasi (tesis VR Quest 2) - Fecha: 2026-12-02
# Proposito: Adela camina a paso de dama (vel_base 150->105, vel_max 300->140; anim natural 112.7 cm/s) y SC_Narracion
#   pasa de max 1 StopLowestPriority (cortaba voces) a max 8 StopOldest: el turno de voces en C++ (JWGuiaComponent.cpp)
#   pausa y encola las voces para que nunca se superpongan ni se corten.
import unreal, json
res = {}
# velocidades de Adela (instancia Adela_Convai)
for a in unreal.EditorLevelLibrary.get_all_level_actors():
    if a.get_actor_label() == "Adela_Convai":
        for c in a.get_components_by_class(unreal.ActorComponent):
            if c.get_class().get_name() == "JWGuiaComponent":
                a.modify(); c.modify()
                res["antes"] = [c.get_editor_property("vel_base"), c.get_editor_property("vel_max")]
                c.set_editor_property("vel_base", 105.0)
                c.set_editor_property("vel_max", 140.0)
                res["despues"] = [c.get_editor_property("vel_base"), c.get_editor_property("vel_max")]
# concurrencia de narraciones: el turno de voces (C++) pausa/encola; el motor no debe cortar antes
reg = unreal.AssetRegistryHelpers.get_asset_registry()
for d in reg.get_assets_by_class(unreal.TopLevelAssetPath("/Script/Engine", "SoundConcurrency")):
    if str(d.asset_name) == "SC_Narracion":
        p = str(d.package_name)
        sc = unreal.load_asset(p)
        s = sc.get_editor_property("concurrency")
        res["sc_path"] = p
        res["sc_antes"] = [s.get_editor_property("max_count"), str(s.get_editor_property("resolution_rule")), s.get_editor_property("enable_max_count_platform_scaling")]
        s.set_editor_property("max_count", 8)
        s.set_editor_property("resolution_rule", unreal.MaxConcurrentResolutionRule.STOP_OLDEST)
        s.set_editor_property("enable_max_count_platform_scaling", False)
        sc.set_editor_property("concurrency", s)
        unreal.EditorAssetLibrary.save_asset(p, False)
        s2 = sc.get_editor_property("concurrency")
        res["sc_despues"] = [s2.get_editor_property("max_count"), str(s2.get_editor_property("resolution_rule"))]
open(r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/656_resultado.json", "w").write(json.dumps(res, indent=1))