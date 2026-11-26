# 581_ue_paseo_siempre_activo.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: la usuaria probo con SIMULATE y Karisiri/Condenado no paseaban (580 lo reprodujo: "espera" congelada).
#   Causa: UJWPaseoCriatura no calcula nada si la camara del jugador esta a mas de DistanciaActiva (4500 cm); en
#   Simulate no hay jugador y la camara queda en el origen (y en PIE fuera del NavMesh pasa igual) -> nunca pasean.
#   Se desactiva ese limite por instancia (DistanciaActiva = 1e7 cm): pasean siempre en su zona (costo minimo:
#   2 criaturas, un rayo por frame solo al caminar). Se vuelve a buscar el componente antes de cada cambio (ver 576).
import unreal, json, traceback
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/581.json"
r = {}
try:
    for lb in ("Cria_Karisiri", "Cria_Condenado"):
        a = [x for x in unreal.EditorLevelLibrary.get_all_level_actors() if x.get_actor_label() == lb][0]
        pj = a.get_component_by_class(unreal.JWPaseoCriatura); pj.modify()
        pj.set_editor_property("distancia_activa", 10000000.0)
        pj = a.get_component_by_class(unreal.JWPaseoCriatura)
        r[lb] = [pj.get_editor_property("distancia_activa"), pj.get_editor_property("velocidad"), pj.get_editor_property("radio_paseo"), pj.get_editor_property("solo_si_nombre_contiene")]
except Exception:
    r["err"] = traceback.format_exc()[:1500]
open(OUT, "w").write(json.dumps(r))
