# 561_ue_album_creditos.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: cierre "Album de recuerdos" aprobado por la usuaria: los creditos finales pasan a ser un album
#   animado. Tras el fundido del final, el panel de creditos del pawn (CreditosFinal) muestra 5 diapositivas
#   (559) con fundidos cruzados de 1.5 s y un acercamiento lento, y termina en los creditos (543). Musica
#   propia del cierre (560) y el vals del salon se apaga (C++ UJWGuiaComponent::IniciarAlbum).
#   - importa T_Album_1..5 y SW_Musica_Creditos en /Game/JWN/Final
#   - agrega el escalar TC a MPC_Final (lo fija el C++ al aparecer los creditos)
#   - crea M_AlbumCreditos (mismos ajustes que M_CreditosFinal: unlit, translucido, sin depth test, after DOF)
#   - asigna el material a CreditosFinal de BP_XRPawn y la musica a GuiaJW de Adela_Convai
#   Respaldos: BP_XRPawn_pre561.uasset, MAP_CLEAN_pre561.umap
import unreal, json
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/album561.json"
r = {}
AT = unreal.AssetToolsHelpers.get_asset_tools(); MEL = unreal.MaterialEditingLibrary
A = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/Album/"
ts = []
for i in range(1, 6):
    t = unreal.AssetImportTask(); t.set_editor_property("filename", A + "slide_%d.png" % i); t.set_editor_property("destination_path", "/Game/JWN/Final")
    t.set_editor_property("destination_name", "T_Album_%d" % i); t.set_editor_property("automated", True); t.set_editor_property("replace_existing", True); t.set_editor_property("save", False); ts.append(t)
t = unreal.AssetImportTask(); t.set_editor_property("filename", r"C:/UnrealProjects/JatunWasiNawpakay/Saved/AudioCC0/Musica/SW_Musica_Creditos.wav"); t.set_editor_property("destination_path", "/Game/JWN/Final")
t.set_editor_property("automated", True); t.set_editor_property("replace_existing", True); t.set_editor_property("save", False); ts.append(t)
AT.import_asset_tasks(ts)
tex = []
for i in range(1, 6):
    x = unreal.load_asset("/Game/JWN/Final/T_Album_%d" % i)
    x.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE)
    x.set_editor_property("never_stream", True)
    unreal.EditorAssetLibrary.save_loaded_asset(x, False); tex.append(x)
cred = unreal.load_asset("/Game/JWN/UI/T_CreditosFinales")
mus = unreal.load_asset("/Game/JWN/Final/SW_Musica_Creditos")
mus.set_editor_property("compression_quality", 40)
mus.set_editor_property("loading_behavior", unreal.SoundWaveLoadingBehavior.LOAD_ON_DEMAND)
mus.set_editor_property("looping", False)
unreal.EditorAssetLibrary.save_loaded_asset(mus, False)
r["musica_dur"] = round(mus.get_editor_property("duration"), 1)

# MPC_Final.TC
mpc = unreal.load_asset("/Game/JWN/FX/MPC_Final")
sp = list(mpc.get_editor_property("scalar_parameters"))
if not any(str(p.get_editor_property("parameter_name")) == "TC" for p in sp):
    p = unreal.CollectionScalarParameter(); p.set_editor_property("parameter_name", "TC"); p.set_editor_property("default_value", 1000000.0)
    sp.append(p); mpc.set_editor_property("scalar_parameters", sp)
    unreal.EditorAssetLibrary.save_loaded_asset(mpc, False)
r["mpc"] = [str(p.get_editor_property("parameter_name")) for p in mpc.get_editor_property("scalar_parameters")]

# material del album
MP = "/Game/JWN/Final/M_AlbumCreditos"
if unreal.EditorAssetLibrary.does_asset_exist(MP):
    mat = unreal.load_asset(MP); MEL.delete_all_material_expressions(mat)
else:
    mat = AT.create_asset("M_AlbumCreditos", "/Game/JWN/Final", unreal.Material, unreal.MaterialFactoryNew())
mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
mat.set_editor_property("disable_depth_test", True)
mat.set_editor_property("translucency_pass", unreal.MaterialTranslucencyPass.MTP_AFTER_DOF)
def E(cls, x, y): return MEL.create_material_expression(mat, cls, x, y)
def K(v, x, y):
    c = E(unreal.MaterialExpressionConstant, x, y); c.set_editor_property("r", v); return c
def bin_(cls, a, b, x, y, ao="", bo=""):
    n = E(cls, x, y); MEL.connect_material_expressions(a, ao, n, "A"); MEL.connect_material_expressions(b, bo, n, "B"); return n
def sat(a, x, y):
    n = E(unreal.MaterialExpressionSaturate, x, y); MEL.connect_material_expressions(a, "", n, ""); return n
# t = Time - TC
tm = E(unreal.MaterialExpressionTime, -2200, 0)
pc = E(unreal.MaterialExpressionCollectionParameter, -2200, 120); pc.set_editor_property("collection", mpc); pc.set_editor_property("parameter_name", "TC")
t = bin_(unreal.MaterialExpressionSubtract, tm, pc, -2000, 60)
# UV con acercamiento lento solo para las diapositivas: 0.5 + (uv-0.5)*(1-0.06*sat(t/30))
uv = E(unreal.MaterialExpressionTextureCoordinate, -2200, 300)
c05 = E(unreal.MaterialExpressionConstant2Vector, -2200, 420); c05.set_editor_property("r", 0.5); c05.set_editor_property("g", 0.5)
uvc = bin_(unreal.MaterialExpressionSubtract, uv, c05, -2000, 320)
z = sat(bin_(unreal.MaterialExpressionDivide, t, K(30.0, -2100, 220), -1950, 200), -1850, 200)
zs = bin_(unreal.MaterialExpressionSubtract, K(1.0, -1850, 280), bin_(unreal.MaterialExpressionMultiply, z, K(0.06, -1850, 340), -1750, 260), -1650, 260)
uvz = bin_(unreal.MaterialExpressionAdd, bin_(unreal.MaterialExpressionMultiply, uvc, zs, -1550, 320), c05, -1450, 320)
def muestra(tx, y, usar_uvz=True):
    s = E(unreal.MaterialExpressionTextureSample, -1250, y); s.set_editor_property("texture", tx)
    MEL.connect_material_expressions(uvz if usar_uvz else uv, "", s, "UVs"); return s
col = muestra(tex[0], 0)
TR = 1.5; DUR = 6.0
fuentes = [(tex[i], True) for i in range(1, 5)] + [(cred, False)]
for k, (tx, z_) in enumerate(fuentes, start=1):
    s = muestra(tx, 200 * k, z_)
    inicio = DUR * k - TR
    a = sat(bin_(unreal.MaterialExpressionDivide, bin_(unreal.MaterialExpressionSubtract, t, K(inicio, -1100, 200 * k + 60), -1000, 200 * k + 40), K(TR, -1000, 200 * k + 120), -900, 200 * k + 60), -800, 200 * k + 60)
    l = E(unreal.MaterialExpressionLinearInterpolate, -650, 200 * k)
    MEL.connect_material_expressions(col, "RGB" if k == 1 else "", l, "A"); MEL.connect_material_expressions(s, "RGB", l, "B"); MEL.connect_material_expressions(a, "", l, "Alpha")
    col = l
fade = sat(bin_(unreal.MaterialExpressionDivide, t, K(1.5, -700, -160), -600, -140), -500, -140)
MEL.connect_material_property(col, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
MEL.connect_material_property(fade, "", unreal.MaterialProperty.MP_OPACITY)
MEL.recompile_material(mat)
unreal.EditorAssetLibrary.save_asset(MP)
r["material"] = mat.get_path_name()

# asignar al panel de creditos del pawn
bp = unreal.load_asset("/Game/XRFramework/Blueprints/BP_XRPawn")
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
for h in sds.k2_gather_subobject_data_for_blueprint(bp):
    o = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(unreal.SubobjectDataBlueprintFunctionLibrary.get_data(h))
    if o and o.get_name().startswith("CreditosFinal"):
        o.set_material(0, mat); r["creditos_mat"] = o.get_material(0).get_path_name()
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
r["bp_guardado"] = unreal.EditorAssetLibrary.save_asset("/Game/XRFramework/Blueprints/BP_XRPawn", only_if_is_dirty=False)

# musica en la guia (referencia dura -> se cocina en el APK)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    if a.get_actor_label() == "Adela_Convai":
        for c in a.get_components_by_class(unreal.JWGuiaComponent):
            c.set_editor_property("MusicaCreditos", mus); c.set_editor_property("VolumenMusicaCreditos", 0.6)
            r["guia_musica"] = c.get_editor_property("MusicaCreditos").get_name()
open(OUT, "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False, indent=1))
