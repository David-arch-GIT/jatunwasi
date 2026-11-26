# 583_ue_inventario_memoria_texturas.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: solo lectura. Al TRANSMITIR al celular el visor se colgo 2 veces (logcat: GPU hang / GPU page fault,
#   memoria grafica de la app 888/889 MiB = 100 %). El 10-nov la misma causa se resolvio con r.Streaming.PoolSize 512;
#   desde entonces se agregaron texturas (album, creditos, menu, cuadros, leyendas). Inventario de las texturas que
#   alcanza el mapa (+ BP_XRPawn): tamano, never_stream (fuera del pool = siempre residentes), grupo LOD, max size,
#   peso estimado en Quest (ASTC ~1 byte/px con mips). Salida: Saved/ClaudeBackups/583_texturas.json
import unreal, json, traceback
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/583_texturas.json"
RAICES = ["/Game/JWN/MAP_JatunWasi_MCP_V08_HaciendaFix_CLEAN", "/Game/XRFramework/Blueprints/BP_XRPawn"]
r = {"err": None}
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    opt = unreal.AssetRegistryDependencyOptions(include_soft_package_references=True, include_hard_package_references=True,
                                                include_searchable_names=False, include_soft_management_references=False, include_hard_management_references=False)
    vistos = set(); pila = list(RAICES)
    while pila:
        p = pila.pop()
        if p in vistos or p.startswith("/Script") or p.startswith("/Engine"): continue
        vistos.add(p)
        deps = ar.get_dependencies(p, opt) or []
        for d in deps:
            d = str(d)
            if d not in vistos: pila.append(d)
    texs = []
    for p in vistos:
        datos = ar.get_assets_by_package_name(p)
        for ad in datos:
            if str(ad.asset_class_path.asset_name) not in ("Texture2D",): continue
            t = unreal.load_asset(str(ad.package_name) + "." + str(ad.asset_name))
            if not t: continue
            w, h = t.blueprint_get_size_x(), t.blueprint_get_size_y()
            ns = t.get_editor_property("never_stream")
            mx = t.get_editor_property("max_texture_size")
            lg = str(t.get_editor_property("lod_group")).split(".")[-1].split(":")[0]
            mips = str(t.get_editor_property("mip_gen_settings")).split(".")[-1].split(":")[0]
            ew, eh = w, h
            if mx and mx > 0:
                while max(ew, eh) > mx: ew //= 2; eh //= 2
            sin_mips = "NOMIPMAPS" in mips.upper() or "UI" in lg.upper()
            mb = ew * eh * 1.0 * (1.0 if sin_mips else 1.33) / 1048576.0
            texs.append({"t": str(ad.package_name), "wh": [w, h], "efectivo": [ew, eh], "never_stream": ns, "lod": lg, "mips": mips, "max": mx, "mb": round(mb, 2)})
    texs.sort(key=lambda x: -x["mb"])
    r["n_texturas"] = len(texs)
    r["mb_total"] = round(sum(x["mb"] for x in texs), 1)
    r["mb_residentes_fijas"] = round(sum(x["mb"] for x in texs if x["never_stream"] or "UI" in x["lod"].upper()), 1)
    r["fijas"] = [x for x in texs if x["never_stream"] or "UI" in x["lod"].upper()][:40]
    r["top"] = texs[:40]
except Exception:
    r["err"] = traceback.format_exc()[:2000]
open(OUT, "w").write(json.dumps(r, ensure_ascii=False, indent=0))
