# 534_ue_auditar_reja_templo.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-25
# Proposito: observacion del tutor: "la reja del templo se atraviesa". Solo lectura: lista los actores
#   de reja/verja/baranda en la zona del templo con su malla, colision (perfil, complejidad, si la malla
#   tiene colision simple) y si afectan la navegacion, para decidir el arreglo.
import unreal, json
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/audit534.json"
KEYS = ("reja", "verja", "fence", "gate", "rail", "baranda", "barand", "grill", "iron", "fierro", "portón", "porton", "railing", "balaus")
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
res = []
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    lab = a.get_actor_label()
    comps = a.get_components_by_class(unreal.StaticMeshComponent)
    meshes = []
    hit = any(k in lab.lower() for k in KEYS)
    for c in comps:
        sm = c.get_editor_property("static_mesh")
        mn = sm.get_name() if sm else ""
        if any(k in mn.lower() for k in KEYS):
            hit = True
        meshes.append(c)
    if not hit:
        continue
    L = a.get_actor_location()
    info = {"actor": lab, "clase": a.get_class().get_name(), "pos": [round(L.x), round(L.y), round(L.z)], "comps": []}
    for c in meshes[:6]:
        sm = c.get_editor_property("static_mesh")
        d = {"comp": c.get_name(), "mesh": sm.get_path_name() if sm else None,
             "perfil": str(c.get_collision_profile_name()), "col": str(c.get_collision_enabled()),
             "nav": c.get_editor_property("can_ever_affect_navigation")}
        if sm:
            bs = sm.get_editor_property("body_setup")
            if bs:
                agg = bs.get_editor_property("agg_geom")
                d["simple"] = len(agg.get_editor_property("box_elems")) + len(agg.get_editor_property("convex_elems")) + len(agg.get_editor_property("sphyl_elems")) + len(agg.get_editor_property("sphere_elems"))
                d["complejidad"] = str(bs.get_editor_property("collision_trace_flag"))
            b = sm.get_bounding_box()
            d["bbox"] = [round(b.max.x - b.min.x), round(b.max.y - b.min.y), round(b.max.z - b.min.z)]
        if isinstance(c, unreal.InstancedStaticMeshComponent):
            d["instancias"] = c.get_instance_count()
        info["comps"].append(d)
    res.append(info)
open(OUT, "w", encoding="utf-8").write(json.dumps(res, ensure_ascii=False, indent=1))
