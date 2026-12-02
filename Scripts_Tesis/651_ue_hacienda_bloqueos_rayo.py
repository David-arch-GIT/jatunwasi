# 651_ue_hacienda_bloqueos_rayo.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2) - Fecha: 2026-12-02
# Proposito: SOLO LECTURA. La locomocion (BP_XRPawn) avanza solo si un LineTrace por canal Visibility de 45 cm hacia
#   adelante a +60 cm NO choca y el destino proyecta al NavMesh. Un objeto con colision que no corta el NavMesh (p. ej.
#   props con can_ever_affect_navigation=False, hojas de puerta, cajas invisibles) frena al visitante aunque el piso sea
#   caminable -> "puertas que no me dejaban pasar". Se recorre una grilla de 40 cm sobre el NavMesh de la planta baja de
#   la Hacienda y entre puntos vecinos (ambos sobre NavMesh) se traza a +60 cm: se cuentan los ACTORES que bloquean.
#   Escribe Saved/ClaudeBackups/651_hacienda_bloqueos.json
import unreal, json
world = unreal.EditorLevelLibrary.get_editor_world()
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/651_hacienda_bloqueos.json"
X0, X1, Y0, Y1 = -9300.0, -5200.0, -2600.0, -300.0
PASO = 40.0
nav = {}
x = X0
while x <= X1:
    y = Y0
    while y <= Y1:
        q = unreal.NavigationSystemV1.project_point_to_navigation(world, unreal.Vector(x, y, 150.0), None, None, unreal.Vector(15, 15, 140))
        if q is not None and q.z < 320.0:
            nav[(round(x), round(y))] = q
        y += PASO
    x += PASO
bloq = {}
ejemplos = {}
for (kx, ky), q in nav.items():
    for dx, dy in ((PASO, 0), (0, PASO), (PASO, PASO), (PASO, -PASO)):
        k2 = (round(kx + dx), round(ky + dy))
        if k2 not in nav:
            continue
        q2 = nav[k2]
        s = unreal.Vector(q.x, q.y, q.z + 60.0)
        e = unreal.Vector(q2.x, q2.y, q2.z + 60.0)
        hit = unreal.SystemLibrary.line_trace_single(world, s, e, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
        t = hit.to_tuple() if hit else None
        if t and t[0]:
            act = t[9]
            comp = t[10]
            lab = act.get_actor_label() if act else "?"
            key = lab + " | " + (comp.get_name() if comp else "?")
            bloq[key] = bloq.get(key, 0) + 1
            if key not in ejemplos:
                ejemplos[key] = [round(t[5].x), round(t[5].y), round(t[5].z)]
lista = sorted(bloq.items(), key=lambda kv: -kv[1])
res = {"puntos_nav": len(nav), "bloqueos": [{"actor_comp": k, "veces": v, "ej": ejemplos[k]} for k, v in lista]}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
unreal.log("=== 651 listo: %d puntos nav, %d actores bloquean ===" % (len(nav), len(lista)))
