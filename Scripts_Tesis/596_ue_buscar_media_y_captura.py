# 596_ue_buscar_media_y_captura.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: solo lectura. La captura de pantalla del visor (Meta casting / scrcpy) cuelga la GPU de la app a los 5 s,
#   independientemente de MSAA/PSO/densidad/multiview/FFR (595). Hipotesis: la app usa recursos que la captura
#   reclama (codec de video por hardware, SceneCapture/render targets grandes, WebBrowser, MediaPlayer, camaras
#   de passthrough). Inventario de esos tipos de actores/componentes/assets en el mapa y sus dependencias.
import unreal, json, traceback
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/596.json"
r = {"err": None}
try:
    comps = {}
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        for c in a.get_components_by_class(unreal.ActorComponent):
            cn = c.get_class().get_name()
            if any(k in cn for k in ("SceneCapture", "Media", "WebBrowser", "Widget", "Stereo", "Passthrough", "Camera", "Video", "Audio2", "Niagara", "Planar")):
                comps.setdefault(cn, []).append(a.get_actor_label())
    r["componentes"] = {k: [len(v), v[:6]] for k, v in comps.items()}
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    tipos = {}
    for cls in ("MediaPlayer", "FileMediaSource", "MediaTexture", "StreamMediaSource", "TextureRenderTarget2D", "CanvasRenderTarget2D", "WebBrowserAsset"):
        try:
            datos = ar.get_assets_by_class(unreal.TopLevelAssetPath("/Script/MediaAssets" if "Media" in cls else "/Script/Engine", cls))
            tipos[cls] = [str(d.package_name) for d in datos][:10]
        except Exception as e:
            tipos[cls] = str(e)[:80]
    r["assets"] = tipos
except Exception:
    r["err"] = traceback.format_exc()[:1500]
open(OUT, "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False, indent=0))
