# 555_ue_carteles_pregunta_adela.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-25
# Proposito: pedido de la usuaria: carteles pequenos "Preguntale a Adela" (como hablarle con el agarre)
#   junto a Adela en la plaza y en sus 3 estaciones (templo, convento, hacienda; rutas_finales.json).
#   Cada cartel: plano 70x35 cm, material unlit (se ve de noche), sin colision ni sombra, al lado de Adela
#   del lado contrario al camino, a 1.4 m de altura, mirando hacia donde la ve llegar el visitante.
#   Tambien reimporta los creditos coloniales con el credito de Kenney (543 -> 454).
#   Respaldo del mapa: Saved/ClaudeBackups/MAP_CLEAN_pre555.umap
import unreal, json, math
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/carteles555.json"
r = {"carteles": {}}
AT = unreal.AssetToolsHelpers.get_asset_tools()
t = unreal.AssetImportTask()
t.set_editor_property("filename", r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/UI_Colonial/cartel_pregunta_adela.png")
t.set_editor_property("destination_path", "/Game/JWN/UI"); t.set_editor_property("destination_name", "T_CartelPreguntaAdela")
t.set_editor_property("automated", True); t.set_editor_property("replace_existing", True); t.set_editor_property("save", False)
AT.import_asset_tasks([t])
tex = unreal.load_asset("/Game/JWN/UI/T_CartelPreguntaAdela")
tex.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE)
tex.set_editor_property("never_stream", True)
unreal.EditorAssetLibrary.save_loaded_asset(tex, False)
MP = "/Game/JWN/UI/M_CartelPreguntaAdela"
if not unreal.EditorAssetLibrary.does_asset_exist(MP):
    mat = AT.create_asset("M_CartelPreguntaAdela", "/Game/JWN/UI", unreal.Material, unreal.MaterialFactoryNew())
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    ts = unreal.MaterialEditingLibrary.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -380, 0)
    ts.set_editor_property("texture", tex)
    unreal.MaterialEditingLibrary.connect_material_property(ts, "RGB", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    unreal.MaterialEditingLibrary.recompile_material(mat)
    unreal.EditorAssetLibrary.save_asset(MP)
mat = unreal.load_asset(MP)

w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith("AYUDA_PreguntaAdela_"):
        eas.destroy_actor(a)
est = json.load(open(r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/rutas_finales.json"))["estaciones"]
SITIOS = {"plaza": {"pos": [383, -950, 22], "camino": [383, -850, 22], "yaw": 0.0}}
for k in ("templo", "convento", "hacienda"):
    SITIOS[k] = {"pos": est[k]["pos"], "camino": est[k]["camino"], "yaw": est[k]["yaw_llegada"]}
plane = unreal.load_asset("/Engine/BasicShapes/Plane")
for k, s in SITIOS.items():
    P = s["pos"]; Cm = s["camino"]
    ax, ay = P[0] - Cm[0], P[1] - Cm[1]; m = math.hypot(ax, ay) or 1.0
    ax, ay = ax / m, ay / m
    q = unreal.NavigationSystemV1.project_point_to_navigation(w, unreal.Vector(P[0], P[1], P[2]), None, None, unreal.Vector(200, 200, 300))
    q = q[0] if isinstance(q, tuple) else q
    zs = q.z if q else P[2]
    loc = unreal.Vector(P[0] + ax * 85, P[1] + ay * 85, zs + 140)
    yr = math.radians(s["yaw"]); n = unreal.Vector(math.cos(yr), math.sin(yr), 0)
    rot = unreal.MathLibrary.make_rot_from_zy(n, unreal.Vector(0, 0, -1))
    # comprobar que no quede dentro de un muro: rayo desde Adela (a 1.4 m) hasta el cartel
    h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(P[0], P[1], zs + 140), loc, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    choque = None
    if h:
        tt = h.to_tuple(); choque = tt[9].get_actor_label() if tt[9] else "?"
    act = unreal.EditorLevelLibrary.spawn_actor_from_object(plane, loc, rot)
    act.set_actor_label("AYUDA_PreguntaAdela_" + k)
    act.set_actor_scale3d(unreal.Vector(0.7, 0.35, 1.0))
    smc = act.get_component_by_class(unreal.StaticMeshComponent)
    smc.set_material(0, mat)
    smc.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    smc.set_editor_property("cast_shadow", False)
    smc.set_editor_property("can_ever_affect_navigation", False)
    r["carteles"][k] = {"loc": [round(loc.x), round(loc.y), round(loc.z)], "yaw_mira": s["yaw"], "choque_desde_adela": choque}
exec(open(r"C:/UnrealProjects/JatunWasiNawpakay/Scripts_Tesis/454_ue_reimportar_creditos.py", encoding="utf-8-sig").read())
r["creditos"] = json.load(open(r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/reimport_creditos.json"))
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/carteles555.json"
open(OUT, "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False, indent=1))
