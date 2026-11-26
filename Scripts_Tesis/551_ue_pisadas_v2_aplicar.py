# 551_ue_pisadas_v2_aplicar.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-25
# Proposito: pisadas naturales v2 (pedido de la usuaria): reimporta los 40 WAV de 549 (8 por superficie,
#   reemplaza 1-4 y agrega 5-8) y actualiza el componente PisadasJW de BP_XRPawn: 8 variantes, paso cada
#   95 cm (+-7 %), volumen 0.32, tono +-3.5 % y diferencia pie izquierdo/derecho 2.5 %.
#   Respaldo: Saved/ClaudeBackups/BP_XRPawn_pre551.uasset
import unreal, json, glob
VOL = globals().get("VOL", 0.32)  # 552 (v3) usa 0.24
CARPETA = globals().get("CARPETA", r"C:/UnrealProjects/JatunWasiNawpakay/Saved/SynthAudio/Pisadas")  # 553: grabaciones reales CC0
NV = globals().get("NV", 8)
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/pisadas551.json"
r = {}
ts = []
for f in sorted(glob.glob(CARPETA + "/SW_Pisada_*.wav")):
    t = unreal.AssetImportTask(); t.set_editor_property("filename", f); t.set_editor_property("destination_path", "/Game/JWN/Audio/Pisadas")
    t.set_editor_property("automated", True); t.set_editor_property("replace_existing", True); t.set_editor_property("save", True); ts.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(ts)
r["importados"] = len(ts)
P = "/Game/XRFramework/Blueprints/BP_XRPawn"
bp = unreal.load_asset(P)
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
comp = None
for h in sds.k2_gather_subobject_data_for_blueprint(bp):
    o = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(unreal.SubobjectDataBlueprintFunctionLibrary.get_data(h))
    if isinstance(o, unreal.JWPisadas): comp = o
for sup in ("Piedra", "Baldosa", "Madera", "Tierra", "Hierba"):
    comp.set_editor_property(sup, [unreal.load_asset("/Game/JWN/Audio/Pisadas/SW_Pisada_%s_%d" % (sup, i)) for i in range(1, NV + 1)])
comp.set_editor_property("LongitudPaso", 95.0); comp.set_editor_property("VariacionPaso", 0.07)
comp.set_editor_property("Volumen", VOL); comp.set_editor_property("VariacionTono", 0.035); comp.set_editor_property("DiferenciaPies", 0.025)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
r["guardado"] = unreal.EditorAssetLibrary.save_asset(P, only_if_is_dirty=False)
r["valores"] = {k: comp.get_editor_property(k) for k in ("LongitudPaso", "VariacionPaso", "Volumen", "VariacionTono", "DiferenciaPies")}
r["variantes"] = {s: len([x for x in comp.get_editor_property(s) if x]) for s in ("Piedra", "Baldosa", "Madera", "Tierra", "Hierba")}
open(OUT, "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False, indent=1))
