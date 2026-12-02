# 654_ue_importar_audio_y_paneles.py
# Proyecto: Jatun Wasi (tesis VR Quest 2) - Fecha: 2026-12-02
# Proposito: reimportar sobre sus MISMOS assets (no se crean ni borran assets):
#   - voces de 654_tts_fuentes_y_nombre.ps1 (relatos y leyendas con su fuente al final; bienvenida "Jatun Wasi"),
#     conservando todos los ajustes del sonido (clase, concurrencia, atenuacion, prioridad...);
#   - paneles de 653_paneles_jatunwasi_fuentes.ps1 (T_Panel_*), conservando los ajustes de la textura.
#   Respaldo de los uasset previos en Saved/ClaudeBackups/uasset_pre_fuentes_1202/ (copia de archivos antes de importar).
import unreal, json, traceback, shutil, os
ROOT = r"C:/UnrealProjects/JatunWasiNawpakay"
BK = ROOT + "/Saved/ClaudeBackups/uasset_pre_fuentes_1202"
os.makedirs(BK, exist_ok=True)
SNDP = ("sound_class_object", "concurrency_set", "attenuation_settings", "volume", "pitch", "virtualization_mode",
        "loading_behavior", "priority")
TEXP = ("compression_settings", "lod_group", "mip_gen_settings", "never_stream", "srgb", "max_texture_size", "filter", "address_x", "address_y")
AUD = [("A_Relato_plaza", "/Game/JWN/Audio/Relatos"), ("A_Relato_hacienda", "/Game/JWN/Audio/Relatos"),
       ("A_Relato_convento", "/Game/JWN/Audio/Relatos"), ("A_Relato_templo", "/Game/JWN/Audio/Relatos"),
       ("A_leyenda_karisiri", "/Game/JWN/Audio/Relatos"), ("A_leyenda_condenado", "/Game/JWN/Audio/Relatos"),
       ("A_Adela_IntroPlaza", "/Game/JWN/Audio/Relatos")]
TEX = [("T_Panel_" + k, "/Game/JWN/UI/Paneles") for k in ("bienvenida", "plaza", "hacienda", "convento", "templo")]
res = {"err": None, "audio": [], "tex": []}

def respaldar(p):
    f = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir()) + p.replace("/Game/", "") + ".uasset"
    if os.path.exists(f) and not os.path.exists(BK + "/" + os.path.basename(f)):
        shutil.copy2(f, BK + "/" + os.path.basename(f))

try:
    at = unreal.AssetToolsHelpers.get_asset_tools()
    for k, dest in AUD:
        p = dest + "/" + k
        respaldar(p)
        old = unreal.load_asset(p)
        s = {q: old.get_editor_property(q) for q in SNDP}
        d0 = round(old.get_editor_property("duration"), 1)
        t = unreal.AssetImportTask()
        t.set_editor_property("filename", ROOT + "/Saved/NarrWav/%s.wav" % k); t.set_editor_property("destination_path", dest)
        t.set_editor_property("replace_existing", True); t.set_editor_property("replace_existing_settings", False)
        t.set_editor_property("automated", True); t.set_editor_property("save", False)
        at.import_asset_tasks([t])
        snd = unreal.load_asset(p)
        for q, v in s.items():
            try: snd.set_editor_property(q, v)
            except Exception: pass
        unreal.EditorAssetLibrary.save_asset(p, False)
        sc = snd.get_editor_property("sound_class_object")
        res["audio"].append({"k": k, "dur": [d0, round(snd.get_editor_property("duration"), 1)], "clase": sc.get_name() if sc else None})
    for k, dest in TEX:
        p = dest + "/" + k
        respaldar(p)
        old = unreal.load_asset(p)
        s = {}
        for q in TEXP:
            try: s[q] = old.get_editor_property(q)
            except Exception: pass
        t = unreal.AssetImportTask()
        t.set_editor_property("filename", ROOT + "/Saved/ClaudeBackups/welcome_1202/%s.png" % k); t.set_editor_property("destination_path", dest)
        t.set_editor_property("replace_existing", True); t.set_editor_property("replace_existing_settings", False)
        t.set_editor_property("automated", True); t.set_editor_property("save", False)
        at.import_asset_tasks([t])
        tx = unreal.load_asset(p)
        for q, v in s.items():
            try: tx.set_editor_property(q, v)
            except Exception: pass
        unreal.EditorAssetLibrary.save_asset(p, False)
        res["tex"].append({"k": k, "tam": [tx.blueprint_get_size_x(), tx.blueprint_get_size_y()], "comp": str(tx.get_editor_property("compression_settings"))})
except Exception:
    res["err"] = traceback.format_exc()[:1500]
open(ROOT + "/Saved/ClaudeBackups/654_resultado.json", "w", encoding="utf-8").write(json.dumps(res, indent=1, ensure_ascii=False))
unreal.log("=== 654 importar listo ===")
