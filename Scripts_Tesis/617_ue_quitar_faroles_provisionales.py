# 617_ue_quitar_faroles_provisionales.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-27
# Proposito: la usuaria pidio QUITAR los "faroles planos" de los senderos al Convento y al Templo: 18 actores
#   provisionales hechos con primitivas del motor (Farol_CV_*/Farol_TM_*: _post = Cylinder 7x7x240 cm, _luz = Sphere
#   con M_JW_NarrationMarker). No los usa ningun Blueprint, C++ ni script (busqueda 27-nov). NO toca LC_Farol_* (farolas
#   coloniales de la plaza), NAT_Lantern_* (faroles de la hacienda) ni FINAL_FarolLuz.
#   MODO="capturar" ETIQUETA="antes|despues": 3 vistas de los senderos a cielo_cmp/farol_*.png
#   MODO="quitar": guarda transformaciones/malla/material en 617_quitados.json y borra los 18 actores. NO guarda el mapa.
#   Respaldo del mapa: Saved/ClaudeBackups/MAP_pre_quitar_faroles_20261127.umap
import unreal, json, os, re, traceback
try: MODO
except NameError: MODO = "capturar"
try: ETIQUETA
except NameError: ETIQUETA = "antes"
B = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups"
DIR = B + "/cielo_cmp"
PAT = re.compile(r"^Farol_(CV|TM)_\d+_(luz|post)$")
VISTAS = [("sendero_cv_a", (1500, 900, 170), -3, 15), ("sendero_cv_b", (4200, 1900, 170), -3, 20), ("sendero_tm", (-200, 300, 170), -3, 85)]
r = {"err": None, "modo": MODO}
try:
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    if MODO == "capturar":
        os.makedirs(DIR, exist_ok=True)
        w = unreal.EditorLevelLibrary.get_editor_world()
        rt = unreal.RenderingLibrary.create_render_target2d(w, 960, 540, unreal.TextureRenderTargetFormat.RTF_RGBA8)
        cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, 0))
        c = cap.capture_component2d
        c.set_editor_property("texture_target", rt)
        c.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
        c.set_editor_property("fov_angle", 100.0)
        for (n, p, pitch, yaw) in VISTAS:
            cap.set_actor_location_and_rotation(unreal.Vector(*p), unreal.Rotator(roll=0.0, pitch=float(pitch), yaw=float(yaw)), False, False)
            c.capture_scene(); c.capture_scene()
            unreal.RenderingLibrary.export_render_target(w, rt, DIR, "farol_%s_%s.png" % (ETIQUETA, n))
        eas.destroy_actor(cap)
        r["ok"] = ETIQUETA
    elif MODO == "quitar":
        objetivo = [a for a in unreal.EditorLevelLibrary.get_all_level_actors() if PAT.match(a.get_actor_label())]
        datos = []
        for a in objetivo:
            c = a.get_component_by_class(unreal.StaticMeshComponent)
            t = a.get_actor_transform()
            datos.append({"label": a.get_actor_label(), "mesh": c.static_mesh.get_path_name() if c and c.static_mesh else None,
                          "mat": c.get_material(0).get_path_name() if c and c.get_material(0) else None,
                          "loc": [t.translation.x, t.translation.y, t.translation.z],
                          "rot": [t.rotation.rotator().roll, t.rotation.rotator().pitch, t.rotation.rotator().yaw],
                          "scale": [t.scale3d.x, t.scale3d.y, t.scale3d.z], "folder": str(a.get_folder_path())})
        open(B + "/617_quitados.json", "w", encoding="utf-8").write(json.dumps(datos, ensure_ascii=False, indent=1))
        n = 0
        for a in objetivo:
            if eas.destroy_actor(a): n += 1
        r["ok"] = {"encontrados": len(objetivo), "borrados": n}
except Exception:
    r["err"] = traceback.format_exc()[:2000]
open(B + "/617_%s.json" % MODO, "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False))
