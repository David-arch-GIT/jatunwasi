# 557_ue_danza_panuelos.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: cierre del recorrido (pedido de la usuaria: algo increible para el final, sin animacion de
#   personajes): DANZA DE LOS PANUELOS en la Sala de Baile. Importa T_Panuelo (556), crea M_Panuelo
#   (unlit, masked, dos caras, brillo suave, ondea como tela con WPO) y coloca un AJWDanzaPanuelos (C++)
#   en el salon, a un lado de Adela. Se activa solo cuando el visitante entra al salon.
#   Respaldo del mapa: Saved/ClaudeBackups/MAP_CLEAN_pre557.umap
import unreal, json, math
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/danza557.json"
r = {}
AT = unreal.AssetToolsHelpers.get_asset_tools()
MEL = unreal.MaterialEditingLibrary
t = unreal.AssetImportTask()
t.set_editor_property("filename", r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/UI_Colonial/panuelo.png")
t.set_editor_property("destination_path", "/Game/JWN/FX"); t.set_editor_property("destination_name", "T_Panuelo")
t.set_editor_property("automated", True); t.set_editor_property("replace_existing", True); t.set_editor_property("save", False)
AT.import_asset_tasks([t])
tex = unreal.load_asset("/Game/JWN/FX/T_Panuelo")
tex.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE)
unreal.EditorAssetLibrary.save_loaded_asset(tex, False)

MP = "/Game/JWN/FX/M_Panuelo"
if unreal.EditorAssetLibrary.does_asset_exist(MP):
    mat = unreal.load_asset(MP)
    MEL.delete_all_material_expressions(mat)
else:
    mat = AT.create_asset("M_Panuelo", "/Game/JWN/FX", unreal.Material, unreal.MaterialFactoryNew())
mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
mat.set_editor_property("two_sided", True)
def E(cls, x, y):
    return MEL.create_material_expression(mat, cls, x, y)
def K(v, x, y):
    c = E(unreal.MaterialExpressionConstant, x, y); c.set_editor_property("r", v); return c
ts = E(unreal.MaterialExpressionTextureSample, -700, 0); ts.set_editor_property("texture", tex)
brillo = K(1.8, -500, -120)
mul = E(unreal.MaterialExpressionMultiply, -350, -60)
MEL.connect_material_expressions(ts, "RGB", mul, "A"); MEL.connect_material_expressions(brillo, "", mul, "B")
MEL.connect_material_property(mul, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
MEL.connect_material_property(ts, "A", unreal.MaterialProperty.MP_OPACITY_MASK)
# ondear como tela: offset = normal * 5 * V * sin(6*tiempo + 5*U + 3*V)  (V=0 es el borde "sostenido")
tm = E(unreal.MaterialExpressionTime, -1300, 300)
tc = E(unreal.MaterialExpressionTextureCoordinate, -1300, 450)
mu = E(unreal.MaterialExpressionComponentMask, -1100, 420); mu.set_editor_property("r", True); mu.set_editor_property("g", False); mu.set_editor_property("b", False); mu.set_editor_property("a", False)
mv = E(unreal.MaterialExpressionComponentMask, -1100, 520); mv.set_editor_property("r", False); mv.set_editor_property("g", True); mv.set_editor_property("b", False); mv.set_editor_property("a", False)
MEL.connect_material_expressions(tc, "", mu, ""); MEL.connect_material_expressions(tc, "", mv, "")
a1 = E(unreal.MaterialExpressionMultiply, -950, 300); MEL.connect_material_expressions(tm, "", a1, "A"); MEL.connect_material_expressions(K(6.0, -1100, 300), "", a1, "B")
a2 = E(unreal.MaterialExpressionMultiply, -950, 420); MEL.connect_material_expressions(mu, "", a2, "A"); MEL.connect_material_expressions(K(5.0, -1100, 380), "", a2, "B")
a3 = E(unreal.MaterialExpressionMultiply, -950, 520); MEL.connect_material_expressions(mv, "", a3, "A"); MEL.connect_material_expressions(K(3.0, -1100, 600), "", a3, "B")
s1 = E(unreal.MaterialExpressionAdd, -800, 360); MEL.connect_material_expressions(a1, "", s1, "A"); MEL.connect_material_expressions(a2, "", s1, "B")
s2 = E(unreal.MaterialExpressionAdd, -700, 420); MEL.connect_material_expressions(s1, "", s2, "A"); MEL.connect_material_expressions(a3, "", s2, "B")
sn = E(unreal.MaterialExpressionSine, -600, 420); MEL.connect_material_expressions(s2, "", sn, "")
am = E(unreal.MaterialExpressionMultiply, -500, 420); MEL.connect_material_expressions(sn, "", am, "A"); MEL.connect_material_expressions(K(5.0, -600, 520), "", am, "B")
av = E(unreal.MaterialExpressionMultiply, -400, 460); MEL.connect_material_expressions(am, "", av, "A"); MEL.connect_material_expressions(mv, "", av, "B")
nw = E(unreal.MaterialExpressionVertexNormalWS, -400, 580)
wpo = E(unreal.MaterialExpressionMultiply, -250, 480); MEL.connect_material_expressions(av, "", wpo, "A"); MEL.connect_material_expressions(nw, "", wpo, "B")
MEL.connect_material_property(wpo, "", unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)
MEL.recompile_material(mat)
unreal.EditorAssetLibrary.save_asset(MP)
r["material"] = mat.get_path_name()

w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "FINAL_DanzaPanuelos":
        eas.destroy_actor(a)
q = unreal.NavigationSystemV1.project_point_to_navigation(w, unreal.Vector(-8200, -1580, 445), None, None, unreal.Vector(150, 150, 120))
q = q[0] if isinstance(q, tuple) else q
piso = q.z if q else 430.0
act = eas.spawn_actor_from_class(unreal.JWDanzaPanuelos, unreal.Vector(-8200, -1580, piso), unreal.Rotator(0, 0, 12.1))
act.set_actor_label("FINAL_DanzaPanuelos")
plane = unreal.load_asset("/Engine/BasicShapes/Plane")
for cn in ("PanueloA", "PanueloB"):
    c = act.get_editor_property(cn)
    c.set_static_mesh(plane)
    c.set_material(0, mat)
r["actor"] = act.get_path_name(); r["piso"] = piso
r["comps"] = [act.get_editor_property(cn).get_editor_property("static_mesh").get_name() for cn in ("PanueloA", "PanueloB")]
open(OUT, "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False, indent=1))
