# 603_ue_render_video_legacy.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: el plugin Movie Render Queue no esta activo en el proyecto -> se usa la captura integrada de Sequencer
#   (AutomatedLevelSequenceCapture, "Render Movie"). Renderiza la secuencia del 601 a JPG 1920x1080 30 fps en
#   Saved/VideoRecorrido/. Convai ya apagado por 400 convai_off (sin guardar); al terminar correr 400 convai_on.
import unreal, json, traceback
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/603.json"
r = {"err": None}
try:
    sp = json.load(open(r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/601_secuencia.json", encoding="utf-8"))["asset"]
    cap = unreal.AutomatedLevelSequenceCapture()
    cap.level_sequence_asset = unreal.SoftObjectPath(sp + "." + sp.split("/")[-1])
    s = cap.settings
    s.output_directory = unreal.DirectoryPath(r"C:/UnrealProjects/JatunWasiNawpakay/Saved/VideoRecorrido")
    s.output_format = "f_{frame}"
    s.resolution = unreal.CaptureResolution(1920, 1080)
    s.overwrite_existing = True
    s.zero_pad_frame_numbers = 5
    s.use_custom_frame_rate = True
    s.custom_frame_rate = unreal.FrameRate(30, 1)
    cap.settings = s
    try:
        cap.warm_up_frame_count = 60
        cap.delay_before_warm_up = 2.0
    except Exception as e:
        r["warm"] = str(e)
    cap.set_image_capture_protocol_type(unreal.ImageSequenceProtocol_JPG)
    unreal.SequencerTools.render_movie(cap, unreal.OnRenderMovieStopped())
    r["lanzado"] = sp
except Exception:
    r["err"] = traceback.format_exc()[:2000]
open(OUT, "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False))
