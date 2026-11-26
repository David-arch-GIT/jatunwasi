# 586_ue_reducir_memoria_texturas_2.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: segundo recorte de memoria grafica FIJA para transmitir sin cuelgue (ver 583/584), SIN perdida visible:
#   el visor dibuja a vr.PixelDensity 0.5 (~720 px de ancho por ojo) -> una cartela que ocupa media vista se ve a
#   ~300-400 px; sus texturas de 1600x1000 sobran x4-5. Tope 1024 (-> 1024x640, aun ~2x lo visible):
#   - /Game/Cartelas/Tex/* (never_stream, se conserva: nada "aparece de golpe")
#   - album y creditos finales (/Game/JWN/Final/T_Album_*, /Game/JWN/UI/T_CreditosFinales)
#   Reversible: max_texture_size = 0. Salida: Saved/ClaudeBackups/586.json
import unreal, json, traceback
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/586.json"
r = {"err": None, "cambiadas": []}
try:
    eal = unreal.EditorAssetLibrary
    rutas = [p for p in eal.list_assets("/Game/Cartelas/Tex", True)]
    rutas += [p for p in eal.list_assets("/Game/JWN/Final", False) if "T_Album" in p]
    rutas += ["/Game/JWN/UI/T_CreditosFinales.T_CreditosFinales"]
    for p in rutas:
        ad = eal.find_asset_data(p)
        if str(ad.asset_class_path.asset_name) != "Texture2D": continue
        t = unreal.load_asset(p)
        w, h = t.blueprint_get_size_x(), t.blueprint_get_size_y()
        antes = t.get_editor_property("max_texture_size")
        if max(w, h) > 1024 and (antes == 0 or antes > 1024):
            t.set_editor_property("max_texture_size", 1024)
            eal.save_loaded_asset(t)
            r["cambiadas"].append([p.split(".")[0], antes, w, h, t.get_editor_property("never_stream")])
    r["n"] = len(r["cambiadas"])
except Exception:
    r["err"] = traceback.format_exc()[:1500]
open(OUT, "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False, indent=0))
