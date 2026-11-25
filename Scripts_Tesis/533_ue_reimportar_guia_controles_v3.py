# 533_ue_reimportar_guia_controles_v3.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-25
# Proposito: reemplaza la textura del panel de controles de la plaza (T_GuiaControles) con
#   guia_controles_v3.png (sin teletransporte, controles actuales). Conserva los ajustes de la textura
#   anterior (compresion, mips, LOD group, streaming) y guarda solo ese asset.
import unreal, json
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/reimp533.json"
PNG = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/guia_controles_v3.png"
P = "/Game/JWN/UI/T_GuiaControles"
PROPS = ["compression_settings", "mip_gen_settings", "lod_group", "never_stream", "srgb", "filter", "max_texture_size"]
r = {}
t = unreal.load_asset(P)
antes = {k: str(t.get_editor_property(k)) for k in PROPS}
vals = {k: t.get_editor_property(k) for k in PROPS}
r["antes"] = antes
task = unreal.AssetImportTask()
task.set_editor_property("filename", PNG)
task.set_editor_property("destination_path", "/Game/JWN/UI")
task.set_editor_property("destination_name", "T_GuiaControles")
task.set_editor_property("replace_existing", True)
task.set_editor_property("replace_existing_settings", False)
task.set_editor_property("automated", True)
task.set_editor_property("save", False)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
r["importados"] = [str(x) for x in task.get_editor_property("imported_object_paths")]
t = unreal.load_asset(P)
for k, v in vals.items():
    try:
        t.set_editor_property(k, v)
    except Exception as e:
        r.setdefault("err", []).append(k + ": " + str(e))
r["despues"] = {k: str(t.get_editor_property(k)) for k in PROPS}
r["tam"] = [t.blueprint_get_size_x(), t.blueprint_get_size_y()]
r["guardado"] = unreal.EditorAssetLibrary.save_asset(P, only_if_is_dirty=False)
open(OUT, "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False, indent=1))
