# 629_ue_puertas_abiertas_sin_barreras.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-12-01
# Proposito: pedido de la usuaria tras probar con visitantes: "como estaban cerrados no pasaban".
#   1) Las 4 puertas (BP_PuertaProximidad: Templo, Hacienda, Convento A/B) quedan ABIERTAS desde el inicio y para
#      siempre: hojas a yaw -95 (izq) / +95 (der) = la misma posicion que alcanzaban al acercarse, y la esfera "Zona"
#      sin colision/overlap para que el Blueprint nunca las cierre. Variable Abrir = True.
#   2) Las barreras invisibles del recorrido guiado (BAR_Convento, BAR_Hacienda) pierden la colision: se puede entrar a
#      cualquier escenario en cualquier orden (Adela sigue guiando Templo -> Convento -> Hacienda).
#   Respaldo del mapa: Saved/ClaudeBackups/MAP_pre_puertas_abiertas_20261201.umap. NO guarda (se guarda tras el PIE).
import unreal, json, traceback
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/629_resultado.json"
res = {"err": None, "puertas": [], "barreras": []}
try:
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        if a.get_class().get_name().startswith("BP_PuertaProximidad"):
            d = {"label": a.get_actor_label()}
            for c in a.get_components_by_class(unreal.SceneComponent):
                if c.get_name() == "Zona":
                    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
                    c.set_editor_property("generate_overlap_events", False)
            # GOTCHA: set_editor_property("relative_rotation") en un componente heredado del BP se pierde (el actor se
            # reconstruye). Funciona: volver a buscar actor+componente en cada paso, c.modify() y set_relative_rotation().
            for n, y in (("HojaIzq", -95.0), ("HojaDer", 95.0)):
                ax = [x for x in unreal.EditorLevelLibrary.get_all_level_actors() if x.get_actor_label() == d["label"]][0]
                cx = [k for k in ax.get_components_by_class(unreal.SceneComponent) if k.get_name() == n][0]
                cx.modify()
                cx.set_relative_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=y), False, False)
            a = [x for x in unreal.EditorLevelLibrary.get_all_level_actors() if x.get_actor_label() == d["label"]][0]
            try:
                a.set_editor_property("Abrir", True)
            except Exception as e:
                d["abrir_err"] = str(e)[:80]
            # verificacion (se relee del actor ya modificado)
            a2 = [x for x in unreal.EditorLevelLibrary.get_all_level_actors() if x.get_actor_label() == d["label"]][0]
            for c in a2.get_components_by_class(unreal.SceneComponent):
                if c.get_name() in ("HojaIzq", "HojaDer"):
                    d[c.get_name()] = round(c.get_editor_property("relative_rotation").yaw, 1)
                if c.get_name() == "Zona":
                    d["zona_coll"] = str(c.get_collision_enabled())
            res["puertas"].append(d)
        if a.actor_has_tag("BarConvento") or a.actor_has_tag("BarHacienda"):
            for c in a.get_components_by_class(unreal.StaticMeshComponent):
                c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
            res["barreras"].append({"label": a.get_actor_label(), "coll": [str(c.get_collision_enabled()) for c in a.get_components_by_class(unreal.StaticMeshComponent)]})
    # NO se guarda aqui (regla AGENTS: guardar solo tras verificar en PIE); se guarda aparte despues de la prueba.
except Exception:
    res["err"] = traceback.format_exc()[:1500]
open(OUT, "w", encoding="utf-8").write(json.dumps(res, indent=1, ensure_ascii=False))
