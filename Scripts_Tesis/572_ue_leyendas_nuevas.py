# 572_ue_leyendas_nuevas.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: integrar las 3 leyendas nuevas (Tripo + rig Mixamo, GATE Blender 570) en sus Cria_* (BP_CriaturaViva):
#   - importa <X>_Quest.glb en /Game/JWN/Leyendas/<X> (SkeletalMesh + AnimSequences + textura)
#   - MI_Ley_<X>: mismo material de disolucion (M_CriaturaDisuelve) y parametros que tenia, con la textura nueva
#   - malla, materiales, escala real (uniforme), frente alineado con el actor (medido por las caderas), pies al suelo (rayo)
#   - Karisiri / Condenado: IdleAnim + WalkAnim y PASEO (UJWPaseoCriatura habilitado, velocidad = la de su caminata,
#     para que los pies no patinen); FraccionAcerca 0.25.
#   - Duende: SOLO saluda (Wave en reposo y al ser mirado), sin paseo, FraccionAcerca 0 (solo gira hacia el visitante).
#   - LODs automaticos para Quest. NO guarda el mapa (se guarda tras PIE). Respaldo del mapa antes de tocar.
#   Salida: Saved/ClaudeBackups/leyendas_572.json
import unreal, json, math, shutil, traceback
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/leyendas_572.json"
ROOT = r"C:/UnrealProjects/JatunWasiNawpakay"
GLB = ROOT + "/Saved/Models/leyendas_tripo/final/%s_Quest.glb"
# nombre: (actor, alto cm, alto modelo cm, anims {Idle, Walk}, rate walk, vel pie m/s a rate 1, radio paseo, fraccion)
LEY = {
    "Karisiri": ("Cria_Karisiri", 180.0, 95.7, ("Idle", "Walk"), 0.6, 0.942, 300.0, 0.25),
    "Condenado": ("Cria_Condenado", 172.0, 96.3, ("Idle", "Walk"), 1.0, 0.302, 260.0, 0.25),
    "Duende": ("Cria_Duende", 105.0, 93.7, ("Wave", "Wave"), 0.75, 0.0, 0.0, 0.0),
}
res = {"err": None}
eal = unreal.EditorAssetLibrary
def actor(lb):
    return [a for a in unreal.EditorLevelLibrary.get_all_level_actors() if a.get_actor_label() == lb][0]
def r3(v): return [round(v.x, 1), round(v.y, 1), round(v.z, 1)]
try:
    shutil.copy2(ROOT + "/Content/JWN/MAP_JatunWasi_MCP_V08_HaciendaFix_CLEAN.umap", ROOT + "/Saved/ClaudeBackups/MAP_CLEAN_pre572.umap")
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    for nombre, (lb, alto, alto_mod, (an_idle, an_walk), rate, vpie, radio, frac) in LEY.items():
        d = {}
        a = actor(lb)
        comp = a.get_component_by_class(unreal.SkeletalMeshComponent)
        old_mat = comp.get_materials()[0]
        d["antes"] = {"mesh": comp.get_editor_property("skeletal_mesh_asset").get_path_name(), "mat": old_mat.get_path_name(),
                      "rel_loc": r3(comp.get_editor_property("relative_location")), "rel_rot_yaw": round(comp.get_editor_property("relative_rotation").yaw, 1),
                      "rel_scale": r3(comp.get_editor_property("relative_scale3d")), "actor_loc": r3(a.get_actor_location()), "actor_yaw": round(a.get_actor_rotation().yaw, 1)}
        # 1) importar
        dest = "/Game/JWN/Leyendas/" + nombre
        if not eal.does_directory_exist(dest) or not [p for p in eal.list_assets(dest, True) if "SkeletalMesh" in str(unreal.EditorAssetLibrary.find_asset_data(p).asset_class_path.asset_name)]:
            t = unreal.AssetImportTask()
            t.set_editor_property("filename", GLB % nombre); t.set_editor_property("destination_path", dest)
            t.set_editor_property("automated", True); t.set_editor_property("save", True); t.set_editor_property("replace_existing", True)
            tools.import_asset_tasks([t])
        assets = {}
        for p in eal.list_assets(dest, True):
            ad = eal.find_asset_data(p); assets[p] = str(ad.asset_class_path.asset_name)
        d["assets"] = assets
        skm = unreal.load_asset([p for p, c in assets.items() if c == "SkeletalMesh"][0])
        anims = {p.split(".")[-1]: unreal.load_asset(p) for p, c in assets.items() if c == "AnimSequence"}
        def anim(suf):
            for k, v in anims.items():
                if k.endswith("_" + suf) or k == suf or k.endswith(suf): return v
            return None
        aI, aW = anim(an_idle), anim(an_walk)
        d["anims"] = {k: round(v.get_play_length(), 2) for k, v in anims.items()}
        tex = None
        for p, c in assets.items():
            if c == "Texture2D" and "basecolor" in p.lower() and not p.lower().endswith("001"):
                tex = unreal.load_asset(p); break
        d["tex"] = tex.get_path_name() if tex else None
        # 2) material de disolucion con la textura nueva
        mi_path = dest + "/MI_Ley_" + nombre
        mi = unreal.load_asset(mi_path) if eal.does_asset_exist(mi_path) else tools.create_asset("MI_Ley_" + nombre, dest, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mel = unreal.MaterialEditingLibrary
        parent = old_mat.get_editor_property("parent") if isinstance(old_mat, unreal.MaterialInstance) else old_mat
        mel.set_material_instance_parent(mi, parent)
        if isinstance(old_mat, unreal.MaterialInstance):
            for sp in old_mat.get_editor_property("scalar_parameter_values"):
                mel.set_material_instance_scalar_parameter_value(mi, sp.parameter_info.name, sp.parameter_value)
            for vp in old_mat.get_editor_property("vector_parameter_values"):
                mel.set_material_instance_vector_parameter_value(mi, vp.parameter_info.name, vp.parameter_value)
        if tex: mel.set_material_instance_texture_parameter_value(mi, "BaseColorTexture", tex)
        mel.update_material_instance(mi); eal.save_loaded_asset(mi)
        d["mi"] = {"parent": parent.get_path_name(), "params": [str(sp.parameter_info.name) + "=" + str(round(sp.parameter_value, 2)) for sp in mi.get_editor_property("scalar_parameter_values")]}
        # 3) LODs Quest
        try:
            sme = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
            if skm.get_editor_property("lod_info") is None or len(skm.get_editor_property("lod_info")) < 3:
                sme.regenerate_lod(skm, 3, False, False)
                eal.save_loaded_asset(skm)
            d["lods"] = len(skm.get_editor_property("lod_info"))
        except Exception as e:
            d["lods_err"] = str(e)[:200]
        # 4) asignar malla, material, animaciones
        comp.set_skeletal_mesh_asset(skm)
        comp.set_editor_property("override_materials", [mi])
        comp.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
        anda = comp.get_editor_property("animation_data")
        anda.set_editor_property("anim_to_play", aI); anda.set_editor_property("saved_looping", True); anda.set_editor_property("saved_playing", True)
        comp.set_editor_property("animation_data", anda)
        a.set_editor_property("IdleAnim", aI); a.set_editor_property("WalkAnim", aW)
        if aW and rate != 1.0: aW.set_editor_property("rate_scale", rate); eal.save_loaded_asset(aW)
        s = alto / alto_mod
        comp.set_editor_property("relative_scale3d", unreal.Vector(s, s, s))
        # 5) frente: con yaw relativo -90 (convencion del BP) medir hacia donde mira la malla (caderas en pose de referencia)
        rl = comp.get_editor_property("relative_location")
        comp.set_editor_property("relative_rotation", unreal.Rotator(pitch=0.0, yaw=-90.0, roll=0.0))
        huesos = [str(comp.get_bone_name(i)) for i in range(comp.get_num_bones())]
        bl = [h for h in huesos if h.endswith("LeftUpLeg")][0]; br = [h for h in huesos if h.endswith("RightUpLeg")][0]
        pL = comp.get_socket_location(bl); pR = comp.get_socket_location(br)
        v = pR - pL
        fwd_yaw = math.degrees(math.atan2(-v.x, v.y))  # UE: mirando +X la derecha queda en +Y
        delta = (a.get_actor_rotation().yaw - fwd_yaw + 540.0) % 360.0 - 180.0
        rel_yaw = -90.0 + delta
        if abs(delta) > 2: comp.set_editor_property("relative_rotation", unreal.Rotator(pitch=0.0, yaw=rel_yaw, roll=0.0))
        d["frente"] = {"fwd_malla_yaw_con_-90": round(fwd_yaw, 1), "actor_yaw": round(a.get_actor_rotation().yaw, 1), "rel_yaw": round(rel_yaw, 1)}
        # 6) pies al suelo
        L = a.get_actor_location()
        ign = [x for x in unreal.EditorLevelLibrary.get_all_level_actors() if x.get_actor_label().startswith(("Cria_", "MALEZA_", "Trig_", "Snd_App"))]
        hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(L.x, L.y, L.z + 150), unreal.Vector(L.x, L.y, L.z - 600),
                                                     unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ign, unreal.DrawDebugTrace.NONE, True)
        if hit:
            tp = hit.to_tuple(); gz = tp[5].z
            d["suelo"] = {"z": round(gz, 1), "actor": tp[9].get_actor_label() if tp[9] else None}
        else:
            gz = L.z + rl.z  # sin rayo: conservar la base anterior
            d["suelo"] = {"z": None}
        comp.set_editor_property("relative_location", unreal.Vector(rl.x, rl.y, gz - 2.0 - L.z))
        # 7) paseo y acercamiento
        pj = a.get_component_by_class(unreal.JWPaseoCriatura)
        if radio > 0:
            pj.set_editor_property("solo_si_nombre_contiene", "")
            pj.set_editor_property("velocidad", round(vpie * s * 100.0 * rate, 1))
            pj.set_editor_property("radio_paseo", radio)
        else:
            pj.set_editor_property("solo_si_nombre_contiene", "SOLO_SALUDA_SIN_PASEO")
        pj.set_editor_property("yaw_offset_malla", rel_yaw if abs(delta) > 2 else -90.0)
        a.set_editor_property("FraccionAcerca", frac)
        d["despues"] = {"mesh": comp.get_editor_property("skeletal_mesh_asset").get_path_name(), "mat": comp.get_materials()[0].get_path_name(),
                        "rel_loc": r3(comp.get_editor_property("relative_location")), "rel_yaw": round(comp.get_editor_property("relative_rotation").yaw, 1),
                        "escala": round(s, 3), "idle": aI.get_name() if aI else None, "walk": aW.get_name() if aW else None,
                        "paseo": [pj.get_editor_property("solo_si_nombre_contiene"), pj.get_editor_property("velocidad"), pj.get_editor_property("radio_paseo"), pj.get_editor_property("yaw_offset_malla")],
                        "fraccion": a.get_editor_property("FraccionAcerca")}
        try:
            pie = [comp.get_socket_location(h).z for h in huesos if h.endswith(("LeftToeBase", "RightToeBase", "LeftFoot", "Head"))]
            d["despues"]["z_pies_cabeza"] = [round(min(pie), 1), round(max(pie), 1)]
        except Exception as e:
            d["despues"]["z_err"] = str(e)[:100]
        res[nombre] = d
except Exception:
    res["err"] = traceback.format_exc()[:2000]
open(OUT, "w", encoding="utf-8").write(json.dumps(res, ensure_ascii=False, indent=1))
