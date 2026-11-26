# 590_ue_lods_nunca_dibujados.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: transmitir sin cuelgue SIN perder calidad. La falla (GPU PAGE FAULT determinista al transmitir) apunta a
#   una reserva de memoria grafica que falla cuando la transmision ocupa memoria. Fuente grande e INVISIBLE: mallas
#   cuyos componentes en el mapa fuerzan override_min_lod = k (p. ej. boxwood/Quixel con LOD0 de 100-400k tris) ->
#   los LOD < k NUNCA se dibujan pero igual viajan en el APK y ocupan memoria.
#   MODO='medir' (solo lectura): por malla, min override de TODOS sus componentes en el mapa, tris/vertices por LOD y
#   memoria estimada recuperable. MODO='aplicar': asset.MinLOD[Android] = ese minimo (solo si TODOS los componentes ya
#   fuerzan >= k, asi no cambia nada visible) + guarda. Requiere r.StaticMesh.StripMinLodDataDuringCooking=1 (ini).
#   Salida: Saved/ClaudeBackups/590_<modo>.json
import unreal, json, traceback
try:
    MODO
except NameError:
    MODO = "medir"
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/590_%s.json" % MODO
r = {"err": None}
try:
    usos = {}
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            m = c.get_editor_property("static_mesh")
            if not m: continue
            p = m.get_path_name()
            ov = c.get_editor_property("override_min_lod")
            k = c.get_editor_property("min_lod") if ov else 0
            fl = c.get_editor_property("forced_lod_model")  # 0 = auto, n = LOD n-1 forzado
            if fl and fl > 0: k = max(k, fl - 1)
            u = usos.setdefault(p, {"min_k": 99, "n": 0})
            u["min_k"] = min(u["min_k"], k); u["n"] += (c.get_instance_count() if isinstance(c, unreal.InstancedStaticMeshComponent) else 1)
    sel = []
    for p, u in usos.items():
        if u["min_k"] <= 0 or u["min_k"] == 99: continue
        m = unreal.load_asset(p)
        nl = m.get_num_lods()
        k = min(u["min_k"], nl - 1)
        if k <= 0: continue
        tris = [m.get_num_triangles(i) for i in range(nl)]
        verts = [m.get_num_vertices(i) for i in range(nl)]
        mb = sum(verts[i] * 36 + tris[i] * 3 * 4 for i in range(k)) / 1048576.0
        sel.append({"malla": p, "k": k, "lods": nl, "tris": tris, "mb_recuperable": round(mb, 1), "usos": u["n"]})
    sel.sort(key=lambda x: -x["mb_recuperable"])
    r["mb_total_recuperable"] = round(sum(x["mb_recuperable"] for x in sel), 1)
    r["n_mallas"] = len(sel)
    r["top"] = sel[:30]
    if MODO == "aplicar":
        hechas = []
        for x in sel:
            m = unreal.load_asset(x["malla"])
            m.modify()  # sin esto el paquete no queda "sucio" y NO se guarda (1er intento: APK identico)
            m.set_minimum_lod_for_platform("Android", x["k"])
            unreal.EditorAssetLibrary.save_asset(x["malla"].split(".")[0], only_if_is_dirty=False)
            hechas.append([x["malla"], x["k"], m.get_minimum_lod_for_platform("Android")])
        r["aplicadas"] = hechas
except Exception:
    r["err"] = traceback.format_exc()[:2000]
open(OUT, "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False, indent=0))



