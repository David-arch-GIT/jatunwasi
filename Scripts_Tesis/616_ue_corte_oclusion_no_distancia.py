# 616_ue_corte_oclusion_no_distancia.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-27
# Proposito: "que se dibuje solo lo que ve la camara, SIN que falten cosas". 615 mostro que r.ViewDistanceScale=0.5
#   hacia desaparecer por DISTANCIA objetos de interiores (sillas del salon de baile a 7.5 m en una sala de ~30 m,
#   cuadros/vitrinas a 5 m, cirios, faroles, bancos) -> la sala se veia vacia. Lo correcto en VR:
#   - objetos/interiores: SIN corte por distancia; los oculta la OCLUSION por hardware (paredes) y el frustum.
#   - follaje/bosque: mismo corte EFECTIVO que hoy (se reduce a la mitad el valor guardado porque la escala global
#     pasa de 0.5 a 1.0) -> el bosque cuesta lo mismo.
#   - jardines de la plaza (PCG_Garden_*): 30 m (toda la plaza).
#   - cartelas holograficas y Cube*: mismo efectivo que hoy (diseno intencional / sin clasificar).
#   MODO="capturar" ETIQUETA="antes|despues" VDS=0.5|1.0 : capturas desde vistas clave a cielo_cmp/oclu_*.png
#   MODO="aplicar": guarda originales en 616_originales.json y aplica. NO guarda el mapa.
#   MODO="revertir": restaura desde 616_originales.json.
#   El cambio de r.ViewDistanceScale 0.5->1.0 en Config/DefaultEngine.ini se hace aparte (mismo dia).
import unreal, json, os, traceback
try: MODO
except NameError: MODO = "capturar"
try: ETIQUETA
except NameError: ETIQUETA = "antes"
try: VDS
except NameError: VDS = 0.5
B = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups"
OUT = B + "/616_%s.json" % MODO
ORIG = B + "/616_originales.json"
DIR = B + "/cielo_cmp"
FOLLAJE = ("grass", "fern", "clover", "moss", "flower", "bush", "plant", "boxwood", "elderberry", "tree", "maple", "oak", "pine",
           "birch", "shrub", "foliage", "leaf", "leaves", "ivy", "hedge", "weed", "forest", "stump", "rock", "pcg", "relleno", "horiz",
           "luciernaga", "animas", "neblina", "bosque", "hacfor", "jardin", "garden", "maceta")
VISTAS = [("baile", (-6400, -1300, 600), -8, 180), ("museo_pb", (-5650, -1000, 170), -5, 185), ("plaza", (391, -677, 170), -5, 120),
          ("plaza_fuente", (0, -1700, 170), -5, 90), ("templo_nave", (0, 10600, 170), -3, 90), ("convento", (7600, 4300, 170), -3, 30)]
r = {"err": None, "modo": MODO}

def clase(lb, mesh):
    t = (lb + " " + mesh).lower()
    if lb.startswith("PCG_Garden"): return "jardin"
    if lb.startswith("Cartela") or lb.startswith("HF_Cartela") or lb.startswith("Cube"): return "igual"
    if any(k in t for k in FOLLAJE): return "follaje"
    return "objeto"

try:
    if MODO == "capturar":
        os.makedirs(DIR, exist_ok=True)
        w = unreal.EditorLevelLibrary.get_editor_world()
        unreal.SystemLibrary.execute_console_command(w, "r.ViewDistanceScale %s" % VDS)
        eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        rt = unreal.RenderingLibrary.create_render_target2d(w, 960, 540, unreal.TextureRenderTargetFormat.RTF_RGBA8)
        cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, 0))
        c = cap.capture_component2d
        c.set_editor_property("texture_target", rt)
        c.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
        c.set_editor_property("fov_angle", 100.0)
        for (n, p, pitch, yaw) in VISTAS:
            cap.set_actor_location_and_rotation(unreal.Vector(*p), unreal.Rotator(roll=0.0, pitch=float(pitch), yaw=float(yaw)), False, False)
            c.capture_scene(); c.capture_scene()
            unreal.RenderingLibrary.export_render_target(w, rt, DIR, "oclu_%s_%s.png" % (ETIQUETA, n))
        eas.destroy_actor(cap)
        r["ok"] = ETIQUETA
    elif MODO == "aplicar":
        orig = []; cnt = {"objeto": 0, "follaje": 0, "jardin": 0, "igual": 0}
        for a in unreal.EditorLevelLibrary.get_all_level_actors():
            lb = a.get_actor_label()
            for c in a.get_components_by_class(unreal.PrimitiveComponent):
                try: md = c.get_editor_property("ld_max_draw_distance") or 0
                except Exception: continue
                ism = isinstance(c, unreal.InstancedStaticMeshComponent)
                es = c.get_editor_property("instance_start_cull_distance") if ism else 0
                ee = c.get_editor_property("instance_end_cull_distance") if ism else 0
                if md <= 0 and ee <= 0: continue
                mesh = c.static_mesh.get_name() if isinstance(c, unreal.StaticMeshComponent) and c.static_mesh else ""
                k = clase(lb, mesh); cnt[k] += 1
                orig.append({"actor": lb, "comp": c.get_name(), "md": md, "es": es, "ee": ee, "clase": k})
                if k in ("follaje", "igual"):
                    nmd, nes, nee = md * 0.5, es * 0.5, ee * 0.5
                elif k == "jardin":
                    nmd, nes, nee = 0.0, 2400.0, 3000.0
                else:
                    nmd, nes, nee = 0.0, 0.0, 0.0
                c.modify()
                c.set_editor_property("ld_max_draw_distance", float(nmd))
                c.set_cull_distance(float(nmd))
                if ism:
                    c.set_editor_property("instance_start_cull_distance", int(nes))
                    c.set_editor_property("instance_end_cull_distance", int(nee))
                    c.set_cull_distances(int(nes), int(nee))
        open(ORIG, "w", encoding="utf-8").write(json.dumps(orig, ensure_ascii=False))
        r["ok"] = cnt
    elif MODO == "revertir":
        orig = json.load(open(ORIG, encoding="utf-8")); idx = {(o["actor"], o["comp"]): o for o in orig}; n = 0
        for a in unreal.EditorLevelLibrary.get_all_level_actors():
            lb = a.get_actor_label()
            for c in a.get_components_by_class(unreal.PrimitiveComponent):
                o = idx.get((lb, c.get_name()))
                if not o: continue
                c.modify()
                c.set_editor_property("ld_max_draw_distance", float(o["md"])); c.set_cull_distance(float(o["md"]))
                if isinstance(c, unreal.InstancedStaticMeshComponent):
                    c.set_editor_property("instance_start_cull_distance", int(o["es"])); c.set_editor_property("instance_end_cull_distance", int(o["ee"]))
                    c.set_cull_distances(int(o["es"]), int(o["ee"]))
                n += 1
        r["ok"] = n
except Exception:
    r["err"] = traceback.format_exc()[:2500]
open(OUT, "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False))
