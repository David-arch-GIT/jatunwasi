# 597_ue_inspeccionar_scenecapture.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: solo lectura. 596 encontro un SceneCapture2D en el mapa (RT_VRSpectator de la plantilla VR). Se leen
#   sus ajustes (captura cada frame, al moverse, render target, tamano, oculto, padre) y quien usa RT_VRSpectator.
import unreal, json, traceback
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/597.json"
r = {"err": None}
try:
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        for c in a.get_components_by_class(unreal.SceneCaptureComponent2D):
            d = {"actor": a.get_actor_label(), "clase": a.get_class().get_name(), "loc": str(a.get_actor_location())}
            for n in ("capture_every_frame", "capture_on_movement", "always_persist_rendering_state", "capture_source", "primitive_render_mode", "fov_angle", "auto_activate", "is_active", "hidden_in_game"):
                try: d[n] = str(c.get_editor_property(n))
                except Exception as e: d[n] = "?"
            rt = c.get_editor_property("texture_target")
            d["rt"] = rt.get_path_name() if rt else None
            if rt:
                d["rt_size"] = [rt.get_editor_property("size_x"), rt.get_editor_property("size_y")]
            r[a.get_actor_label()] = d
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    opt = unreal.AssetRegistryDependencyOptions(include_soft_package_references=True, include_hard_package_references=True, include_searchable_names=False, include_soft_management_references=False, include_hard_management_references=False)
    r["usan_RT_VRSpectator"] = [str(x) for x in (ar.get_referencers("/Game/VRSpectator/RT_VRSpectator", opt) or [])]
    r["contenido_VRSpectator"] = [str(x) for x in unreal.EditorAssetLibrary.list_assets("/Game/VRSpectator", True)]
except Exception:
    r["err"] = traceback.format_exc()[:1500]
open(OUT, "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False, indent=0))
