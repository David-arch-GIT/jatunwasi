# 615_ue_auditoria_distancias_corte.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-27
# Proposito: SOLO LECTURA. La usuaria vio la sala de la hacienda "vacia": objetos que desaparecen por DISTANCIA
#   (max draw distance / cull de instancias x r.ViewDistanceScale=0.5). Lo correcto: interiores visibles siempre y que
#   los oculte la OCLUSION (paredes), no la distancia; el corte por distancia solo para follaje/bosque exterior.
#   Lista todo componente con distancia de corte > 0: distancia efectiva hoy (x0.5), si es follaje o no, actor y
#   zona. Salida: Saved/ClaudeBackups/615.json
import unreal, json, traceback
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/615.json"
VDS = 0.5
FOLLAJE = ("grass", "fern", "clover", "moss", "flower", "bush", "plant", "boxwood", "elderberry", "tree", "maple", "oak", "pine",
           "birch", "shrub", "foliage", "leaf", "leaves", "ivy", "hedge", "weed", "forest", "stump", "rock", "pcg", "relleno", "horiz",
           "luciernaga", "animas", "neblina", "bosque", "hacfor", "jardin", "garden", "maceta")
r = {"err": None, "filas": []}
try:
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        lb = a.get_actor_label()
        if a.is_hidden_ed(): continue
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            try:
                md = c.get_editor_property("ld_max_draw_distance") or 0
            except Exception:
                md = 0
            ec = 0; n = 1
            if isinstance(c, unreal.InstancedStaticMeshComponent):
                ec = c.get_editor_property("instance_end_cull_distance") or 0; n = c.get_instance_count()
            lim = min([x for x in (md, ec) if x > 0], default=0)
            if lim <= 0: continue
            mesh = c.static_mesh.get_name() if isinstance(c, unreal.StaticMeshComponent) and c.static_mesh else c.get_class().get_name()
            txt = (lb + " " + mesh).lower()
            loc = c.get_world_location()
            r["filas"].append({"actor": lb, "comp": c.get_class().get_name(), "mesh": mesh, "n": n, "corte_cm": round(lim),
                               "efectivo_m": round(lim * VDS / 100, 1), "follaje": any(k in txt for k in FOLLAJE),
                               "pos": [round(loc.x), round(loc.y), round(loc.z)]})
    f = r["filas"]
    r["resumen"] = {"total": len(f), "no_follaje": len([x for x in f if not x["follaje"]]),
                    "no_follaje_menor_20m": len([x for x in f if not x["follaje"] and x["efectivo_m"] < 20])}
    r["filas"] = sorted(f, key=lambda x: (x["follaje"], x["efectivo_m"]))
except Exception:
    r["err"] = traceback.format_exc()[:2500]
open(OUT, "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False, indent=1))
