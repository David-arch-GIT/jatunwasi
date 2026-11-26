# 544_ue_menu_colonial_aplicar.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-25
# Proposito: aplicar el diseno colonial (543) al menu WBP_Menu:
#   - importa T_MC_Fondo / T_MC_Boton / T_MC_BotonHover / T_MC_BotonPulsado en /Game/JWN/UI/MenuColonial
#     (grupo UI, sin mips, sin streaming).
#   - Border_0: fondo de madera con marco y encabezado JATUN WASI; padding para que los botones queden
#     bajo el encabezado. Botones: placa de madera (normal / apuntado / pulsado). Texto crema en negrita.
#   - reimporta los creditos coloniales (454).  Respaldo: Saved/ClaudeBackups/WBP_Menu_pre544.uasset
import unreal, json
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/menu544.json"
U = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/UI_Colonial/"
DEST = "/Game/JWN/UI/MenuColonial"
r = {}
tareas = []
for n in ("T_MC_Fondo", "T_MC_Boton", "T_MC_BotonHover", "T_MC_BotonPulsado"):
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", U + n + ".png"); t.set_editor_property("destination_path", DEST)
    t.set_editor_property("destination_name", n); t.set_editor_property("automated", True)
    t.set_editor_property("replace_existing", True); t.set_editor_property("save", False)
    tareas.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tareas)
tex = {}
for n in ("T_MC_Fondo", "T_MC_Boton", "T_MC_BotonHover", "T_MC_BotonPulsado"):
    x = unreal.load_asset(DEST + "/" + n)
    x.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
    x.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    x.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)
    x.set_editor_property("never_stream", True); x.set_editor_property("srgb", True)
    unreal.EditorAssetLibrary.save_loaded_asset(x, False)
    tex[n] = x
r["texturas"] = {k: [v.blueprint_get_size_x(), v.blueprint_get_size_y()] for k, v in tex.items()}

def brocha(t, w, h):
    b = unreal.SlateBrush()
    b.set_editor_property("resource_object", t)
    b.set_editor_property("draw_as", unreal.SlateBrushDrawType.IMAGE)
    try:
        b.set_editor_property("image_size", unreal.DeprecateSlateVector2D(w, h))
    except Exception:
        pass  # se estira igual (IMAGE)
    b.set_editor_property("tint_color", unreal.SlateColor(unreal.LinearColor(1, 1, 1, 1)))
    return b

P = "/Game/XRFramework/Blueprints/WBP_Menu"
wb = unreal.load_asset(P)
base = P + ".WBP_Menu:WidgetTree."
W = lambda n: unreal.find_object(None, base + n)
b0 = W("Border_0"); b0.modify()
b0.set_editor_property("background", brocha(tex["T_MC_Fondo"], 500, 500))
b0.set_editor_property("brush_color", unreal.LinearColor(1, 1, 1, 1))
b0.set_editor_property("padding", unreal.Margin(40, 150, 40, 34))
crema = unreal.SlateColor(unreal.LinearColor(0.92, 0.83, 0.66, 1.0))
for n in ("RestartButton", "ResetOrientationButton", "ExitButton", "Btn_Plaza", "Btn_Templo", "Btn_Convento", "Btn_Hacienda", "Btn_Inicio", "PassthroughButton"):
    bt = W(n); bt.modify()
    st = bt.get_editor_property("widget_style")
    st.set_editor_property("normal", brocha(tex["T_MC_Boton"], 480, 112))
    st.set_editor_property("hovered", brocha(tex["T_MC_BotonHover"], 480, 112))
    st.set_editor_property("pressed", brocha(tex["T_MC_BotonPulsado"], 480, 112))
    st.set_editor_property("disabled", brocha(tex["T_MC_BotonPulsado"], 480, 112))
    bt.set_editor_property("widget_style", st)
    bt.set_editor_property("background_color", unreal.LinearColor(1, 1, 1, 1))
for n in ("Text_Reset", "Text_ResetOrientationButton", "Text_ExitButton"):
    tx = W(n); tx.modify()
    f = tx.get_editor_property("font")
    f.set_editor_property("size", 26); f.set_editor_property("typeface_font_name", "Bold")
    tx.set_editor_property("font", f)
    tx.set_editor_property("color_and_opacity", crema)
wb.modify()
unreal.BlueprintEditorLibrary.compile_blueprint(wb)
r["menu_guardado"] = unreal.EditorAssetLibrary.save_asset(P, only_if_is_dirty=False)
r["relectura"] = {"fondo": str(W("Border_0").get_editor_property("background").get_editor_property("resource_object")),
                  "padding": str(W("Border_0").get_editor_property("padding")),
                  "boton": str(W("RestartButton").get_editor_property("widget_style").get_editor_property("normal").get_editor_property("resource_object")),
                  "texto": W("Text_Reset").get_editor_property("font").get_editor_property("size")}
# creditos coloniales
exec(open(r"C:/UnrealProjects/JatunWasiNawpakay/Scripts_Tesis/454_ue_reimportar_creditos.py", encoding="utf-8-sig").read())
r["creditos"] = json.load(open(r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/reimport_creditos.json"))
open(OUT, "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False, indent=1))
