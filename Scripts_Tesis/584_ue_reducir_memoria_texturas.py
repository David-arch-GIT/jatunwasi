# 584_ue_reducir_memoria_texturas.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: anti-cuelgue al TRANSMITIR (583: ~140 MB de texturas fijas never_stream sumadas desde el 10-nov; GPU 100 %).
#   - Fotos antiguas de los cuadros (/Game/FotosAntano, ~26 texturas never_stream de ~2K): max_texture_size 1280
#     (se ven a 1-2 m en un marco; se conserva never_stream/BC7 aprobado, solo cambia la resolucion maxima)
#   - Texturas de las 3 leyendas nuevas: max 1024 (se ven de lejos, se deshacen a <8-11 m)
#   Cartelas (texto) y album/creditos NO se tocan. Reversible: max_texture_size = 0.
#   (r.Streaming.PoolSize 512->384 se cambio a mano en Config/DefaultEngine.ini)
import unreal, json, traceback
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/584.json"
r = {"err": None, "cambiadas": []}
try:
    eal = unreal.EditorAssetLibrary
    rutas = [p for p in eal.list_assets("/Game/FotosAntano", True) if "." in p]
    rutas += [p for p in eal.list_assets("/Game/JWN/Leyendas", True) if "/Textures/" in p]
    for p in rutas:
        ad = eal.find_asset_data(p)
        if str(ad.asset_class_path.asset_name) != "Texture2D": continue
        t = unreal.load_asset(p)
        antes = t.get_editor_property("max_texture_size")
        tope = 1280 if "/FotosAntano" in p else 1024  # fotos: 1280 -> lado largo 800-1280 (con 1024 algunas caian a 425 px)
        if antes != tope and (antes > 0 or max(t.blueprint_get_size_x(), t.blueprint_get_size_y()) > tope):
            t.set_editor_property("max_texture_size", tope)
            eal.save_loaded_asset(t)
            r["cambiadas"].append([p.split(".")[0], antes, t.blueprint_get_size_x(), t.blueprint_get_size_y()])
    r["n"] = len(r["cambiadas"])
except Exception:
    r["err"] = traceback.format_exc()[:1500]
open(OUT, "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False, indent=0))

