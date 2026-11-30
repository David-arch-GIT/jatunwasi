# 625_ue_reimportar_cartelas_fuente.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-30
# Proposito: reimportar las 20 cartelas regeneradas por 624 (PNG con linea "Fuente:" y WAV con el texto corregido)
#   SOBRE los assets existentes /Game/Cartelas/Tex/<file> y /Game/Cartelas/Audio/<file>, conservando TODOS sus ajustes
#   (textura: compresion/mips/grupo/streaming/srgb; sonido: clase SC_Narracion, concurrencia SCL_Voz, atenuacion...).
#   Los MI_Cart_* y los actores del mapa siguen apuntando al mismo asset (misma ruta) -> no se toca el mapa.
#   Respaldo de los .uasset originales en Saved/ClaudeBackups/cartelas_uasset_pre_fuentes_1130/.
import unreal, json, os, shutil, traceback
ROOT = r"C:/UnrealProjects/JatunWasiNawpakay"
OUT = ROOT + "/Saved/ClaudeBackups/625_resultado.json"
BK = ROOT + "/Saved/ClaudeBackups/cartelas_uasset_pre_fuentes_1130"
TEXP = ("compression_settings", "mip_gen_settings", "lod_group", "never_stream", "srgb", "max_texture_size", "filter",
        "address_x", "address_y", "compression_quality")
SNDP = ("sound_class_object", "concurrency_set", "attenuation_settings", "volume", "pitch", "virtualization_mode",
        "loading_behavior", "priority")
res = {"err": None, "ok": [], "fallos": []}
try:
    os.makedirs(BK, exist_ok=True)
    items = json.loads(open(ROOT + "/Scripts_Tesis/cartelas.json", encoding="utf-8").read())
    at = unreal.AssetToolsHelpers.get_asset_tools()
    def importar(src, dest):
        t = unreal.AssetImportTask()
        t.set_editor_property("filename", src); t.set_editor_property("destination_path", dest)
        t.set_editor_property("replace_existing", True); t.set_editor_property("replace_existing_settings", False)
        t.set_editor_property("automated", True); t.set_editor_property("save", False)
        at.import_asset_tasks([t])
        return list(t.get_editor_property("imported_object_paths"))
    for it in items:
        f = it["file"]
        fila = {"file": f}
        try:
            for sub in ("Tex", "Audio"):
                u = ROOT + "/Content/Cartelas/%s/%s.uasset" % (sub, f)
                b = BK + "/%s_%s.uasset" % (sub, f)
                if os.path.exists(u) and not os.path.exists(b): shutil.copy2(u, b)  # conserva el ORIGINAL de la 1a corrida
            # --- textura
            tp = "/Game/Cartelas/Tex/" + f
            told = unreal.load_asset(tp)
            tset = {p: told.get_editor_property(p) for p in TEXP}
            fila["tex_imp"] = importar(ROOT + "/Content/Cartelas/Tex/%s.png" % f, "/Game/Cartelas/Tex")
            tex = unreal.load_asset(tp)
            for p, v in tset.items():
                try: tex.set_editor_property(p, v)
                except Exception as e: fila.setdefault("avisos", []).append("tex %s: %s" % (p, str(e)[:50]))
            fila["tex_dim"] = [tex.blueprint_get_size_x(), tex.blueprint_get_size_y()]
            # --- sonido
            sp = "/Game/Cartelas/Audio/" + f
            sold = unreal.load_asset(sp)
            sset = {p: sold.get_editor_property(p) for p in SNDP}
            dur0 = round(sold.get_editor_property("duration"), 1)
            fila["snd_imp"] = importar(ROOT + "/Content/Cartelas/Audio/%s.wav" % f, "/Game/Cartelas/Audio")
            snd = unreal.load_asset(sp)
            for p, v in sset.items():
                try: snd.set_editor_property(p, v)
                except Exception as e: fila.setdefault("avisos", []).append("snd %s: %s" % (p, str(e)[:50]))
            sc = snd.get_editor_property("sound_class_object")
            fila["snd"] = {"clase": sc.get_name() if sc else None,
                           "conc": [c.get_name() for c in snd.get_editor_property("concurrency_set")],
                           "dur_antes": dur0, "dur_ahora": round(snd.get_editor_property("duration"), 1)}
            # --- el MI sigue apuntando a la textura
            mi = unreal.load_asset("/Game/Cartelas/Tex/MI_Cart_" + f)
            tmi = unreal.MaterialEditingLibrary.get_material_instance_texture_parameter_value(mi, "Cartela") if mi else None
            fila["mi_tex"] = tmi.get_path_name() if tmi else None
            for pth in (tp, sp):
                unreal.EditorAssetLibrary.save_asset(pth, False)
            res["ok"].append(fila)
        except Exception:
            fila["err"] = traceback.format_exc()[-600:]
            res["fallos"].append(fila)
except Exception:
    res["err"] = traceback.format_exc()[:1500]
open(OUT, "w", encoding="utf-8").write(json.dumps(res, indent=1, ensure_ascii=False))
