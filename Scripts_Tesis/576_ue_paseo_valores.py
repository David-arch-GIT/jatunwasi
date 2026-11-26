# 576_ue_paseo_valores.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: fija (de nuevo, 575 mostro que se perdieron) los valores por instancia del paseo de las leyendas:
#   Karisiri: Velocidad 106 cm/s (= su caminata al 60 %, pies sin patinar), Radio 300
#   Condenado: Velocidad 54 cm/s (= su caminata lenta), Radio 260
#   Duende: sin paseo (solo saluda). Marca los componentes como modificados (modify) para que la instancia los conserve.
import unreal, json, traceback
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/576.json"
VAL = {"Cria_Karisiri": (106.3, 300.0, ""), "Cria_Condenado": (53.9, 260.0, ""), "Cria_Duende": (55.0, 280.0, "SOLO_SALUDA_SIN_PASEO")}
r = {}
try:
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        lb = a.get_actor_label()
        if lb in VAL:
            # cada set_editor_property puede re-ejecutar el construction script y REEMPLAZAR el componente:
            # se vuelve a buscar el componente antes de cada cambio (la referencia anterior queda obsoleta)
            for prop, val in (("velocidad", VAL[lb][0]), ("radio_paseo", VAL[lb][1]), ("solo_si_nombre_contiene", VAL[lb][2]), ("yaw_offset_malla", -90.0)):
                pj = a.get_component_by_class(unreal.JWPaseoCriatura); pj.modify()
                pj.set_editor_property(prop, val)
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        lb = a.get_actor_label()
        if lb in VAL:
            pj = a.get_component_by_class(unreal.JWPaseoCriatura)
            r[lb] = [pj.get_editor_property("velocidad"), pj.get_editor_property("radio_paseo"), pj.get_editor_property("solo_si_nombre_contiene"), a.get_editor_property("FraccionAcerca")]
except Exception:
    r["err"] = traceback.format_exc()[:1500]
open(OUT, "w").write(json.dumps(r))

