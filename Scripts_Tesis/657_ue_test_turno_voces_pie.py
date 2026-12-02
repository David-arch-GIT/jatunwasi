# 657_ue_test_turno_voces_pie.py
# Proyecto: Jatun Wasi (tesis VR Quest 2) - Fecha: 2026-12-02
# Proposito: PRUEBA EN PIE del turno de voces (JWGuiaComponent.cpp, JWVoces): dos narraciones lanzadas casi a la vez
#   NO deben sonar juntas: la segunda queda en pausa y sigue cuando termina la primera.
#   PHASE='iniciar': Play() de A (RELATO_convento) y 0.2 s despues B (RELATO_templo) (por cola de cuadros: dos llamadas).
#   PHASE='leer'   : estado (play_state) de ambas y de otras voces.
import unreal, json
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/657_%s.json" % PHASE
res = {"phase": PHASE, "err": None}
try:
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    if w is None:
        raise Exception("no hay mundo de juego (PIE)")
    comps = {}
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
        lab = a.get_actor_label()
        if lab in ("RELATO_convento", "RELATO_templo", "RELATO_hacienda"):
            for c in a.get_components_by_class(unreal.AudioComponent):
                comps[lab] = c
    res["encontrados"] = list(comps.keys())
    if PHASE == "iniciar_A":
        comps["RELATO_convento"].play(0.0)
    elif PHASE == "iniciar_B":
        comps["RELATO_templo"].play(0.0)
    for k, c in comps.items():
        res[k] = {"sonido": c.get_editor_property("sound").get_name() if c.get_editor_property("sound") else None,
                  "playing": c.is_playing(), "estado": str(c.get_play_state())}
except Exception as e:
    res["err"] = str(e)
open(OUT, "w").write(json.dumps(res, indent=1))
