# 630_ue_importar_instrucciones.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2) - Fecha: 2026-12-01
# Proposito: reimportar las voces de 630_tts_instrucciones_adela.ps1 sobre sus assets (mismas rutas) conservando TODOS
#   los ajustes del sonido (SCL_Voz, concurrencia SC_Narracion, PlayWhenSilent, atenuacion, prioridad...).
import unreal, json, traceback
ROOT = r"C:/UnrealProjects/JatunWasiNawpakay"
SNDP = ("sound_class_object", "concurrency_set", "attenuation_settings", "volume", "pitch", "virtualization_mode",
        "loading_behavior", "priority")
ITEMS = (("A_Adela_IntroPlaza", "/Game/JWN/Audio/Relatos"), ("A_Guia_Preguntas", "/Game/JWN/Audio/Guia"),
         ("A_Guia_Preguntas_Hacienda", "/Game/JWN/Audio/Guia"))
res = {"err": None, "ok": []}
try:
    at = unreal.AssetToolsHelpers.get_asset_tools()
    for k, dest in ITEMS:
        p = dest + "/" + k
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
        res["ok"].append({"k": k, "clase": sc.get_name() if sc else None, "conc": [c.get_name() for c in snd.get_editor_property("concurrency_set")],
                          "virt": str(snd.get_editor_property("virtualization_mode")), "prio": snd.get_editor_property("priority"),
                          "dur": [d0, round(snd.get_editor_property("duration"), 1)]})
except Exception:
    res["err"] = traceback.format_exc()[:1500]
open(ROOT + "/Saved/ClaudeBackups/630_resultado.json", "w", encoding="utf-8").write(json.dumps(res, indent=1, ensure_ascii=False))