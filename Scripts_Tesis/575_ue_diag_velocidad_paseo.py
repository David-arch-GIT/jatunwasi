# 575_ue_diag_velocidad_paseo.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: diagnostico. En 572 se puso PaseoJW.Velocidad por instancia (Karisiri 106, Condenado 54) y en 574 se leyo
#   de nuevo 55 (valor por defecto). Se prueba que cambio del actor/malla la resetea y se listan TODOS los PaseoJW.
import unreal, json, traceback
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/575.json"
r = {}
try:
    def actor(lb):
        return [a for a in unreal.EditorLevelLibrary.get_all_level_actors() if a.get_actor_label() == lb][0]
    def vel(a): return a.get_component_by_class(unreal.JWPaseoCriatura).get_editor_property("velocidad")
    a = actor("Cria_Karisiri"); pj = a.get_component_by_class(unreal.JWPaseoCriatura)
    r["inicial"] = [vel(a), pj.get_editor_property("radio_paseo"), pj.get_editor_property("solo_si_nombre_contiene")]
    pj.set_editor_property("velocidad", 106.3); r["tras_set"] = vel(a)
    a.set_editor_property("FraccionAcerca", 0.25); r["tras_cambio_actor"] = vel(a)
    c = a.get_component_by_class(unreal.SkeletalMeshComponent)
    c.set_editor_property("relative_rotation", unreal.Rotator(pitch=0.0, yaw=-90.0, roll=0.0)); r["tras_cambio_malla"] = vel(a)
    for lb in ("Cria_Karisiri", "Cria_Condenado", "Cria_Duende"):
        r[lb] = [(x.get_name(), x.get_editor_property("velocidad"), x.get_editor_property("radio_paseo"), x.get_editor_property("solo_si_nombre_contiene")) for x in actor(lb).get_components_by_class(unreal.JWPaseoCriatura)]
except Exception:
    r["err"] = traceback.format_exc()[:1500]
open(OUT, "w").write(json.dumps(r))

