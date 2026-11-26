# 598_ue_mapa_prueba_vacio.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: diagnostico del cuelgue de GPU al CAPTURAR pantalla (transmision Meta / scrcpy). Crea un mapa de PRUEBA
#   NUEVO y minimo (/Game/JWN/Test/MAP_PruebaVacia): piso, luz direccional, PlayerStart; GameMode override =
#   GameModeBase (sin el pawn del proyecto, sin Convai). Si este mapa tambien se cuelga al capturar, la causa es del
#   motor/plugins/config y no del contenido. NO toca el mapa principal (se vuelve a abrir al final).
import unreal, json, traceback
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/598.json"
MAPA = "/Game/JWN/Test/MAP_PruebaVacia"
PRINCIPAL = "/Game/JWN/MAP_JatunWasi_MCP_V08_HaciendaFix_CLEAN"
r = {"err": None}
try:
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if not unreal.EditorAssetLibrary.does_asset_exist(MAPA):
        les.new_level(MAPA)
    else:
        les.load_level(MAPA)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    if not [a for a in eas.get_all_level_actors() if a.get_actor_label() == "PISO_PRUEBA"]:
        piso = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, 0))
        piso.set_actor_label("PISO_PRUEBA")
        piso.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Plane"))
        piso.set_actor_scale3d(unreal.Vector(40, 40, 1))
        luz = eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 500))
        luz.set_actor_rotation(unreal.Rotator(pitch=-50.0, yaw=30.0, roll=0.0), False)
        eas.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(0, 0, 100))
        caja = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(300, 0, 50))
        caja.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cube"))
        caja.set_actor_label("REFERENCIA_PRUEBA")
    ws = unreal.EditorLevelLibrary.get_editor_world().get_world_settings()
    ws.set_editor_property("default_game_mode", unreal.GameModeBase)
    r["guardado"] = les.save_current_level()
    r["actores"] = [a.get_actor_label() for a in eas.get_all_level_actors()]
    les.load_level(PRINCIPAL)
    r["vuelta_principal"] = unreal.EditorLevelLibrary.get_editor_world().get_name()
except Exception:
    r["err"] = traceback.format_exc()[:1500]
open(OUT, "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False))
