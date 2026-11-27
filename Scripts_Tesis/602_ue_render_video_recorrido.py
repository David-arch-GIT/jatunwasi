# 602_ue_render_video_recorrido.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: renderiza LS_VideoRecorrido (script 601) con Movie Render Queue a PNG 1920x1080 30 fps en
#   Saved/VideoRecorrido/ (luego ffmpeg -> MP4). ANTES apaga Convai (script 400 convai_off, sin guardar) para no gastar
#   cuota; el render corre en PIE asincrono -> al terminar hay que correr 400 convai_on. No guarda el mapa.
import unreal, json, io, traceback
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/602.json"
r = {"err": None}
try:
    MODO_400 = "convai_off"
    PHASE = "convai_off"
    p = r"C:/UnrealProjects/JatunWasiNawpakay/Scripts_Tesis/400_ue_test_locomocion_pie.py"
    exec(compile(io.open(p, encoding="utf-8-sig").read(), p, "exec"))
    sub = unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
    q = sub.get_queue()
    for j in list(q.get_jobs()):
        q.delete_job(j)
    job = q.allocate_new_job(unreal.MoviePipelineExecutorJob)
    job.job_name = "VideoRecorrido"
    sp = json.load(open(r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/601_secuencia.json", encoding="utf-8"))["asset"]
    job.sequence = unreal.SoftObjectPath(sp + "." + sp.split("/")[-1])
    job.map = unreal.SoftObjectPath("/Game/JWN/MAP_JatunWasi_MCP_V08_HaciendaFix_CLEAN.MAP_JatunWasi_MCP_V08_HaciendaFix_CLEAN")
    cfg = job.get_configuration()
    cfg.find_or_add_setting_by_class(unreal.MoviePipelineDeferredPassBase)
    cfg.find_or_add_setting_by_class(unreal.MoviePipelineImageSequenceOutput_PNG)
    o = cfg.find_or_add_setting_by_class(unreal.MoviePipelineOutputSetting)
    o.output_directory = unreal.DirectoryPath(r"C:/UnrealProjects/JatunWasiNawpakay/Saved/VideoRecorrido")
    o.output_resolution = unreal.IntPoint(1920, 1080)
    o.file_name_format = "f_{frame_number}"
    o.zero_pad_frame_numbers = 5
    o.override_existing_output = True
    aa = cfg.find_or_add_setting_by_class(unreal.MoviePipelineAntiAliasingSetting)
    aa.spatial_sample_count = 1
    aa.temporal_sample_count = 2
    aa.override_anti_aliasing = True
    aa.anti_aliasing_method = unreal.AntiAliasingMethod.AAM_TEMPORAL_AA
    aa.engine_warm_up_count = 60
    aa.use_camera_cut_for_warm_up = False
    gs = cfg.find_or_add_setting_by_class(unreal.MoviePipelineGameOverrideSetting)
    gs.cinematic_quality_settings = False
    gs.flush_streaming_managers = True
    sub.render_queue_with_executor(unreal.MoviePipelinePIEExecutor)
    r["lanzado"] = True
except Exception:
    r["err"] = traceback.format_exc()[:2000]
open(OUT, "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False))
