# 637_ue_inventario_riesgos_gpu.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2) - Fecha: 2026-12-01
# Proposito: inventario (SOLO LECTURA, no modifica nada) de lo que en el mapa usa la GPU de forma especial y podria
#   estar detras del cuelgue de GPU al transmitir: particulas Niagara por GPU (computo + dibujo indirecto), capturas
#   de escena, widgets 3D (UMG a textura cada cuadro), video (MediaPlayer), luces dinamicas (bucle de luces en el
#   sombreador), capas estereo, mallas instanciadas enormes, decals.
# Uso (editor abierto): py exec(open(r'C:/UnrealProjects/JatunWasiNawpakay/Scripts_Tesis/637_ue_inventario_riesgos_gpu.py').read())
# Salida: Saved/ClaudeBackups/637_inventario_gpu.json
import unreal, json, traceback

OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/637_inventario_gpu.json"
r = {"err": None, "niagara": [], "scene_capture": [], "widgets": [], "media": [], "luces": {}, "stereo_layers": [],
     "ism_grandes": [], "decals": 0, "skel_visibles": 0, "landscape": 0, "post_process": 0}
try:
    sistemas_vistos = {}
    luces = {}
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        etiqueta = a.get_actor_label()
        try:
            oculto = a.is_hidden_ed() or a.get_editor_property("hidden")
        except Exception:
            oculto = False
        for c in a.get_components_by_class(unreal.ActorComponent):
            cls = c.get_class().get_name()
            if cls == "NiagaraComponent":
                s = c.get_editor_property("asset")
                d = {"actor": etiqueta, "sistema": s.get_path_name() if s else None,
                     "auto_activate": c.get_editor_property("auto_activate"), "visible": c.is_visible() and not oculto}
                if s and s.get_path_name() not in sistemas_vistos:
                    em = []
                    try:
                        for h in s.get_editor_property("emitter_handles"):
                            info = {"nombre": str(h.get_editor_property("name")), "activo": h.get_editor_property("is_enabled")}
                            try:
                                inst = h.get_editor_property("instance")
                                ed = inst.get_editor_property("emitter") if inst else None
                            except Exception:
                                ed = None
                            info["sim"] = "?"
                            for prop in ("sim_target",):
                                try:
                                    if ed is not None:
                                        info["sim"] = str(ed.get_editor_property(prop))
                                except Exception as e:
                                    info["sim"] = "?" + str(e)[:60]
                            em.append(info)
                    except Exception as e:
                        em = ["?" + str(e)[:120]]
                    sistemas_vistos[s.get_path_name()] = em
                d["emisores"] = sistemas_vistos.get(s.get_path_name()) if s else None
                r["niagara"].append(d)
            elif cls in ("SceneCaptureComponent2D", "SceneCaptureComponentCube", "PlanarReflectionComponent"):
                d = {"actor": etiqueta, "clase": cls, "visible": not oculto}
                for p in ("capture_every_frame", "capture_on_movement", "always_persist_rendering_state"):
                    try: d[p] = c.get_editor_property(p)
                    except Exception: pass
                try:
                    tr = c.get_editor_property("texture_target")
                    d["rt"] = tr.get_path_name() if tr else None
                except Exception: pass
                r["scene_capture"].append(d)
            elif cls == "WidgetComponent":
                d = {"actor": etiqueta, "visible": c.is_visible() and not oculto}
                for p in ("space", "manually_redraw", "redraw_time", "draw_size", "widget_class", "tick_when_offscreen"):
                    try:
                        v = c.get_editor_property(p)
                        d[p] = v.get_path_name() if hasattr(v, "get_path_name") else str(v)
                    except Exception: pass
                r["widgets"].append(d)
            elif cls in ("MediaSoundComponent",) or "Media" in cls:
                r["media"].append({"actor": etiqueta, "clase": cls})
            elif cls in ("PointLightComponent", "SpotLightComponent", "RectLightComponent", "DirectionalLightComponent", "SkyLightComponent"):
                mov = str(c.get_editor_property("mobility")).split(".")[-1]
                vis = c.is_visible() and not oculto
                k = cls + "/" + mov + ("/visible" if vis else "/oculta")
                luces[k] = luces.get(k, 0) + 1
            elif cls == "StereoLayerComponent" or "StereoLayer" in cls:
                r["stereo_layers"].append({"actor": etiqueta, "clase": cls})
            elif cls in ("InstancedStaticMeshComponent", "HierarchicalInstancedStaticMeshComponent"):
                n = c.get_instance_count()
                if n >= 2000:
                    m = c.get_editor_property("static_mesh")
                    r["ism_grandes"].append({"actor": etiqueta, "n": n, "malla": m.get_name() if m else None})
            elif cls == "DecalComponent":
                r["decals"] += 1
            elif cls in ("SkeletalMeshComponent", "PoseableMeshComponent"):
                if c.is_visible() and not oculto:
                    r["skel_visibles"] += 1
            elif cls in ("LandscapeComponent",):
                r["landscape"] += 1
            elif cls == "PostProcessComponent":
                r["post_process"] += 1
        if a.get_class().get_name() in ("PostProcessVolume",):
            r["post_process"] += 1
    r["luces"] = luces
    r["ism_grandes"].sort(key=lambda x: -x["n"])
    r["ism_grandes"] = r["ism_grandes"][:25]
    # Assets de video en el proyecto (aunque no esten en el mapa)
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    for clase in ("MediaPlayer", "FileMediaSource", "MediaTexture"):
        try:
            lst = ar.get_assets_by_class(unreal.TopLevelAssetPath("/Script/MediaAssets", clase))
            r["media"].append({"assets_" + clase: [str(x.package_name) for x in lst][:15]})
        except Exception as e:
            r["media"].append({"assets_" + clase: "?" + str(e)[:80]})
except Exception:
    r["err"] = traceback.format_exc()[:2000]
open(OUT, "w", encoding="utf-8").write(json.dumps(r, indent=1, ensure_ascii=False))
