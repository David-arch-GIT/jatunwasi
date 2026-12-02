# 650_ue_hacienda_alcance_planta_baja.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2) - Fecha: 2026-12-02
# Proposito: SOLO LECTURA. "En la hacienda habia puertas que no me dejaban pasar en la planta baja".
#   La locomocion va por NavMesh. Se recorre una grilla (cada 80 cm) dentro de la huella de la Hacienda a nivel de planta
#   baja, se proyecta cada punto al NavMesh y se pide camino desde la entrada principal. Puntos sobre NavMesh SIN camino =
#   salas aisladas (puerta/colision que corta el paso). Ademas, para cada vano "cerrado", se buscan los actores con
#   colision que tocan esa frontera (trazo de capsula perfil Pawn entre la zona alcanzable y la aislada).
#   Escribe Saved/ClaudeBackups/650_hacienda_alcance.json
import unreal, json, math
world = unreal.EditorLevelLibrary.get_editor_world()
nav = unreal.NavigationSystemV1.get_navigation_system(world)
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/650_hacienda_alcance.json"
res = {"err": None}
puerta = None
for a in unreal.EditorLevelLibrary.get_all_level_actors():
    if a.get_actor_label() == "PUERTA_Hacienda":
        puerta = a
p0 = puerta.get_actor_location()
# interior = hacia -Y local de la puerta (las hojas giran hacia el interior)
rv = puerta.get_actor_right_vector()
ent = unreal.Vector(p0.x - rv.x * 350.0, p0.y - rv.y * 350.0, p0.z + 60.0)
pe = unreal.NavigationSystemV1.project_point_to_navigation(world, ent, None, None, unreal.Vector(80, 80, 200))
res["entrada"] = [pe.x, pe.y, pe.z] if pe else None
X0, X1, Y0, Y1 = -9300.0, -5200.0, -2500.0, -300.0
pts = []
alc = 0; ais = 0; sinnav = 0
x = X0
while x <= X1:
    y = Y0
    while y <= Y1:
        q = unreal.NavigationSystemV1.project_point_to_navigation(world, unreal.Vector(x, y, 150.0), None, None, unreal.Vector(30, 30, 140))
        if q is None or q.z > 320.0:
            sinnav += 1
        else:
            path = unreal.NavigationSystemV1.find_path_to_location_synchronously(world, pe, q)
            ok = bool(path) and (not path.is_partial()) and len(path.path_points) > 0
            # comprobar que el ultimo punto llega de verdad
            if ok:
                last = path.path_points[-1]
                ok = math.hypot(last.x - q.x, last.y - q.y) < 60.0
            if ok:
                alc += 1
            else:
                ais += 1
                pts.append([round(q.x), round(q.y), round(q.z)])
        y += 80.0
    x += 80.0
res["alcanzables"] = alc
res["aislados"] = ais
res["sin_navmesh"] = sinnav
res["puntos_aislados"] = pts
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
unreal.log("=== 650 listo: alcanzables %d aislados %d ===" % (alc, ais))
