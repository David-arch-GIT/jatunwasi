# 626_ue_importar_leyendas.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2) - Fecha: 2026-11-30
# Proposito: reimportar Saved/NarrWav/A_leyenda_*.wav (626_tts) sobre /Game/JWN/Audio/Relatos/A_leyenda_* conservando
#   todos los ajustes del sonido (clase, concurrencia, atenuacion, volumen...). No toca el mapa ni los Blueprints.
import unreal, json, traceback
ROOT = r"C:/UnrealProjects/JatunWasiNawpakay"
SNDP = ("sound_class_object", "concurrency_set", "attenuation_settings", "volume", "pitch", "virtualization_mode",
        "loading_behavior", "priority")
res = {"err": None, "ok": []}
try:
    at = unreal.AssetToolsHelpers.get_asset_tools()
    for k in ("A_leyenda_karisiri", "A_leyenda_condenado", "A_leyenda_duende"):
        p = "/Game/JWN/Audio/Relatos/" + k
        old = unreal.load_asset(p)
        s = {q: old.get_editor_property(q) for q in SNDP}
        d0 = round(old.get_editor_property("duration"), 1)
        t = unreal.AssetImportTask()
        t.set_editor_property("filename", ROOT + "/Saved/NarrWav/%s.wav" % k); t.set_editor_property("destination_path", "/Game/JWN/Audio/Relatos")
        t.set_editor_property("replace_existing", True); t.set_editor_property("replace_existing_settings", False)
        t.set_editor_property("automated", True); t.set_editor_property("save", False)
        at.import_asset_tasks([t])
        snd = unreal.load_asset(p)
        for q, v in s.items():
            try: snd.set_editor_property(q, v)
            except Exception: pass
        sc = snd.get_editor_property("sound_class_object")
        unreal.EditorAssetLibrary.save_asset(p, False)
        res["ok"].append({"k": k, "imp": list(t.get_editor_property("imported_object_paths")), "clase": sc.get_name() if sc else None,
                          "att": str(snd.get_editor_property("attenuation_settings")), "dur": [d0, round(snd.get_editor_property("duration"), 1)]})
except Exception:
    res["err"] = traceback.format_exc()[:1500]
open(ROOT + "/Saved/ClaudeBackups/626_resultado.json", "w", encoding="utf-8").write(json.dumps(res, indent=1, ensure_ascii=False))