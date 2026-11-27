# 600_ue_inventario_recorrido_video.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: SOLO LECTURA. Para grabar el VIDEO del recorrido (plan B de la defensa: no se puede transmitir el visor).
#   Lee posiciones de luces-sendero RUTA_*, estrellas BEACON_*, puntos RELATO_*, PlayerStart, Adela, santos,
#   vitrinas y sala de baile para armar la ruta de camara. No modifica nada.
import unreal, json, traceback
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/600.json"
r = {"err": None, "act": {}}
try:
    keys = ("RUTA_", "BEACON_", "RELATO_", "PlayerStart", "Adela", "ADELA", "Santo", "SANTO", "Vitrina", "VITRINA",
            "Baile", "BAILE", "Final", "FINAL", "Fuente", "FUENTE", "Cartela", "Creditos", "App3D", "Leyenda", "LEY_",
            "PATH_", "GestorRecorrido", "Altar", "ALTAR", "Cuadro", "FN_Cuadro")
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        lb = a.get_actor_label()
        if any(k in lb for k in keys) or a.get_class().get_name() == "PlayerStart":
            l = a.get_actor_location(); rt = a.get_actor_rotation()
            r["act"][lb] = [round(l.x), round(l.y), round(l.z), round(rt.yaw)]
    r["n"] = len(r["act"])
except Exception:
    r["err"] = traceback.format_exc()[:1500]
open(OUT, "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False))
