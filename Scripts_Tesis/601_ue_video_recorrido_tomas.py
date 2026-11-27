# 601_ue_video_recorrido_tomas.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: VIDEO del recorrido (plan B de la defensa). Define las TOMAS de camara (inicio->fin, mirando a un punto)
#   siguiendo el recorrido real Plaza -> Templo -> Convento -> Hacienda -> Plaza.
#   MODO="preview": por cada toma renderiza inicio y fin con un SceneCapture2D TEMPORAL a PNG (Saved/ClaudeBackups/video_prev)
#     y lo borra al final. No guarda el mapa.
#   MODO="secuencia": crea/rehace el LevelSequence /Game/JWN/Video/LS_VideoRecorrido (asset NUEVO; camaras spawnables
#     dentro de la secuencia: NO agrega actores al mapa) con pista de cortes de camara.
import unreal, json, math, os, traceback
try:
    MODO
except NameError:
    MODO = "preview"
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/601_%s.json" % MODO
PREV = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/video_prev"
EYE = 165.0
# (nombre, inicio, fin, mirar_inicio, mirar_fin, segundos)
TOMAS = [
    ("01_plaza_general",   (2600, -3600, 700), (1700, -2600, 420), (0, -1000, 150), (0, -1000, 150), 9),
    ("02_plaza_adela",     (900, -1700, EYE), (600, -1250, EYE), (383, -950, 140), (383, -950, 150), 7),
    ("03_sendero_templo",  (0, 450, EYE), (219, 7154, EYE), (0, 3000, EYE), (0, 13000, 900), 16),
    ("04_templo_llegada",  (219, 7154, EYE), (50, 8800, EYE), (0, 13000, 900), (0, 12000, 600), 9),
    ("05_templo_nave",     (0, 10700, EYE), (0, 12700, EYE), (0, 13480, 250), (0, 13900, 220), 11),
    ("06_templo_virgen",   (250, 13350, 160), (-250, 13400, 160), (0, 13973, 170), (0, 13973, 170), 7),
    ("07_sendero_convento",(1294, 115, EYE), (5650, 2175, EYE), (3550, 1535, EYE), (8100, 4600, 600), 14),
    ("08_convento_llegada",(5650, 2175, EYE), (5900, 3500, EYE), (8100, 4600, 600), (8100, 4600, 500), 8),
    ("09_convento_dentro", (7650, 5000, EYE), (7950, 5000, EYE), (8530, 5000, 150), (8530, 5000, 150), 9),
    ("10_sendero_hacienda",(-1175, -1000, EYE), (-5605, 382, EYE), (-3000, -600, EYE), (-6800, -1300, 600), 14),
    ("11_hacienda_llegada",(-5605, 382, EYE), (-7000, -500, EYE), (-6800, -1300, 600), (-7250, -1300, 300), 9),
    ("12_sala_folklore",   (-5800, -1250, 160), (-6250, -1200, 160), (-6534, -913, 130), (-6900, -1000, 140), 9),
    ("13_sala_baile",      (-7650, -1600, 585), (-8250, -1600, 585), (-9020, -1550, 560), (-9020, -1550, 560), 9),
    ("14_plaza_final",     (600, -1500, 300), (2200, -3400, 1500), (0, -1000, 150), (0, -1000, 150), 10),
]

EXTERIOR = ('01_plaza_general', '03_sendero_templo', '04_templo_llegada', '07_sendero_convento', '08_convento_llegada', '10_sendero_hacienda', '11_hacienda_llegada', '14_plaza_final', '02_plaza_adela')

def rot_mirar(a, b):
    dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    yaw = math.degrees(math.atan2(dy, dx)); pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
    return unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw)

r = {"err": None, "modo": MODO}
try:
    if MODO == "preview":
        os.makedirs(PREV, exist_ok=True)
        eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        world = unreal.EditorLevelLibrary.get_editor_world()
        rt = unreal.RenderingLibrary.create_render_target2d(world, 640, 360, unreal.TextureRenderTargetFormat.RTF_RGBA8)
        cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, 0))
        c = cap.capture_component2d
        c.set_editor_property("texture_target", rt)
        c.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
        c.set_editor_property("fov_angle", 75.0)
        hechos = []
        for (n, a, b, la, lb, s) in TOMAS:
            for tag, p, l in (("a", a, la), ("b", b, lb)):
                cap.set_actor_location_and_rotation(unreal.Vector(*p), rot_mirar(p, l), False, False)
                c.capture_scene()
                unreal.RenderingLibrary.export_render_target(world, rt, PREV, "%s_%s.png" % (n, tag))
                hechos.append("%s_%s" % (n, tag))
        eas.destroy_actor(cap)
        r["hechos"] = hechos
    elif MODO == "secuencia":
        FPS = 30
        import time
        nombre = "LS_VideoRecorrido_" + time.strftime("%H%M%S")   # nombre nuevo cada vez: borrar assets dispara un ensure/dialogo
        path = "/Game/JWN/Video/" + nombre
        seq = unreal.AssetToolsHelpers.get_asset_tools().create_asset(nombre, "/Game/JWN/Video", unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
        seq.set_display_rate(unreal.FrameRate(FPS, 1))
        total = sum(t[5] for t in TOMAS) * FPS
        seq.set_playback_start(0); seq.set_playback_end(total)
        cut_track = seq.add_track(unreal.MovieSceneCameraCutTrack)
        f0 = 0
        for (n, a, b, la, lb, s) in TOMAS:
            f1 = f0 + s * FPS
            cam = seq.add_spawnable_from_class(unreal.CineCameraActor)
            cam.set_display_name("CAM_" + n)
            # ajustes de lente: 24mm, sin desenfoque, sin limitar aspecto
            tmpl = cam.get_object_template()
            cc = tmpl.get_cine_camera_component() or tmpl.get_editor_property("camera_component") or tmpl.get_component_by_class(unreal.CineCameraComponent)
            cc.set_editor_property("current_focal_length", 20.0)
            fs = cc.get_editor_property("focus_settings"); fs.set_editor_property("focus_method", unreal.CameraFocusMethod.DISABLE); cc.set_editor_property("focus_settings", fs)
            cc.set_editor_property("constrain_aspect_ratio", False)
            pps = cc.get_editor_property("post_process_settings")
            pps.set_editor_property("override_auto_exposure_bias", True)
            pps.set_editor_property("auto_exposure_bias", 2.5 if n in EXTERIOR else 0.7)
            cc.set_editor_property("post_process_settings", pps)
            tr = cam.add_track(unreal.MovieScene3DTransformTrack)
            sec = tr.add_section(); sec.set_range(0, total)
            ch = sec.get_all_channels()
            ra, rb = rot_mirar(a, la), rot_mirar(b, lb)
            if rb.yaw - ra.yaw > 180: rb = unreal.Rotator(roll=0.0, pitch=rb.pitch, yaw=rb.yaw - 360)
            if ra.yaw - rb.yaw > 180: rb = unreal.Rotator(roll=0.0, pitch=rb.pitch, yaw=rb.yaw + 360)
            vals_a = [a[0], a[1], a[2], 0.0, ra.pitch, ra.yaw]
            vals_b = [b[0], b[1], b[2], 0.0, rb.pitch, rb.yaw]
            for i in range(6):
                ch[i].add_key(unreal.FrameNumber(f0), vals_a[i], 0.0, unreal.MovieSceneTimeUnit.DISPLAY_RATE, unreal.MovieSceneKeyInterpolation.AUTO)
                ch[i].add_key(unreal.FrameNumber(f1), vals_b[i], 0.0, unreal.MovieSceneTimeUnit.DISPLAY_RATE, unreal.MovieSceneKeyInterpolation.AUTO)
            cs = cut_track.add_section(); cs.set_range(f0, f1)
            bid = unreal.MovieSceneObjectBindingID();
            cs.set_camera_binding_id(seq.get_binding_id(cam) if hasattr(seq, "get_binding_id") else cam.get_binding_id())
            f0 = f1
        unreal.EditorAssetLibrary.save_asset(path, only_if_is_dirty=False)
        r["frames"] = total; r["seg"] = total / FPS; r["asset"] = path
except Exception:
    r["err"] = traceback.format_exc()[:2000]
open(OUT, "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False))
