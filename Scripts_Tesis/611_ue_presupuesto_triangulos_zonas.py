# 611_ue_presupuesto_triangulos_zonas.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-27
# Proposito: SOLO LECTURA. Medir ANTES de subir al visor que dibuja el visor en cada zona, con las mismas reglas del
#   motor: distancia de dibujo (max draw / cull de instancias x r.ViewDistanceScale), LOD elegido por tamano en
#   pantalla (x r.StaticMeshLODDistanceScale) y min LOD forzado. Por zona (ojo del jugador): triangulos dentro del
#   alcance (360 grados = cota superior; en la vista del visor ~1/3), cuantos objetos/instancias, cuanto es follaje
#   ENMASCARADO (alpha-test: lo mas caro en Quest porque rompe el early-Z del Adreno) y los 20 que mas cuestan.
#   Presupuesto Meta Quest 2 de referencia: ~750k-1M triangulos por cuadro y ~200 llamadas de dibujo.
#   No modifica nada. Salida: Saved/ClaudeBackups/611.json
import unreal, json, math, traceback
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/611_vds%s.json" % VDS
try: VDS
except NameError: VDS = 1.0   # r.ViewDistanceScale (DefaultEngine.ini; era 0.5 hasta el 27-nov)
LODS = 1.5     # r.StaticMeshLODDistanceScale
SCREEN_MULT = 1.0  # ~ FOV del Quest 2 (proyeccion ~1 en el eje mayor)
ZONAS = {"plaza_inicio": (391, -677, 170), "plaza_centro": (0, -1000, 170), "templo": (0, 12000, 170),
         "convento": (8100, 4600, 170), "hacienda": (-6800, -1300, 230)}
ANILLOS = [500, 1000, 2000, 3500, 5000, 8000, 12000, 20000, 40000, 100000]
r = {"err": None, "zonas": {}}
cache = {}

def info_malla(m):
    k = m.get_path_name()
    if k in cache: return cache[k]
    nl = m.get_num_lods()
    tris = [m.get_num_triangles(i) for i in range(nl)]
    try: ss = list(unreal.EditorStaticMeshLibrary.get_lod_screen_sizes(m))
    except Exception: ss = [1.0 / (2 ** i) for i in range(nl)]
    rad = m.get_bounds().sphere_radius
    masked = False; transl = False
    for s in m.get_editor_property("static_materials"):
        mi = s.material_interface
        if not mi: continue
        try:
            b = mi.get_base_material() if hasattr(mi, "get_base_material") else mi
            bm = b.get_editor_property("blend_mode")
            if bm == unreal.BlendMode.BLEND_MASKED: masked = True
            if bm in (unreal.BlendMode.BLEND_TRANSLUCENT, unreal.BlendMode.BLEND_ADDITIVE): transl = True
        except Exception: pass
    cache[k] = (tris, ss, rad, masked, transl)
    return cache[k]

def lod_para(ss_list, rad, dist, minlod):
    s = SCREEN_MULT * rad / max(dist * LODS, 1.0)
    li = 0
    for i in range(1, len(ss_list)):
        if ss_list[i] >= s: li = i
    return max(li, minlod)

try:
    comps = []
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        if a.is_hidden_ed() or a.get_editor_property("hidden"): continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if not c.is_visible() or c.get_editor_property("hidden_in_game"): continue
            m = c.static_mesh
            if not m: continue
            comps.append((a.get_actor_label(), c, m))
    r["componentes"] = len(comps)
    for zn, p in ZONAS.items():
        P = unreal.Vector(*p)
        tot = 0; tot_mask = 0; objs = 0; inst = 0; por = {}
        for (lb, c, m) in comps:
            tris, ss, rad, masked, transl = info_malla(m)
            minlod = c.get_editor_property("min_lod") if c.get_editor_property("override_min_lod") else 0
            cull = c.get_editor_property("ld_max_draw_distance") or 0
            if isinstance(c, unreal.InstancedStaticMeshComponent):
                n = c.get_instance_count()
                if n == 0: continue
                ec = c.get_editor_property("instance_end_cull_distance") or 0
                lim = min([x for x in (cull, ec) if x > 0], default=0) * VDS
                prev = 0; t = 0; k = 0
                for R in ANILLOS:
                    if lim and R > lim + 2000: break
                    cnt = len(c.get_instances_overlapping_sphere(P, float(R if not lim else min(R, lim)), True))
                    ring = cnt - prev; prev = cnt
                    if ring > 0:
                        d = R * 0.75
                        li = min(lod_para(ss, rad, d, minlod), len(tris) - 1)
                        t += ring * tris[li]; k += ring
                    if lim and R >= lim: break
                if k == 0: continue
                inst += k; objs += 1
            else:
                o = c.bounds.origin if hasattr(c, "bounds") else c.get_world_location()
                d = max(0.0, (o - P).length() - c.bounds.sphere_radius) if hasattr(c, "bounds") else (c.get_world_location() - P).length()
                if cull and d > cull * VDS: continue
                li = min(lod_para(ss, rad * max(c.get_world_scale().x, 0.01), max(d, 1.0), minlod), len(tris) - 1)
                t = tris[li]; k = 1; objs += 1
            tot += t
            if masked: tot_mask += t
            key = m.get_name()
            e = por.setdefault(key, {"tris": 0, "inst": 0, "mask": masked, "transl": transl, "actor": lb, "lod_tris": tris[:4]})
            e["tris"] += t; e["inst"] += k
        top = sorted(por.items(), key=lambda kv: -kv[1]["tris"])[:20]
        r["zonas"][zn] = {"tris_360": tot, "tris_vista_aprox": int(tot / 3), "tris_enmascarado": tot_mask, "componentes_dibujados": objs,
                          "instancias": inst, "top": [[k, v] for k, v in top]}
except Exception:
    r["err"] = traceback.format_exc()[:2500]
open(OUT, "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False, indent=1))
