# 539_ue_duende_pasea.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-25
# Proposito: pedido de la usuaria: "el duende se queda quieto". Agrega a BP_CriaturaViva el componente C++
#   UJWPaseoCriatura ("PaseoJW", plugin JWGuia): la criatura cuyo nombre contiene "Duende" pasea por su
#   zona del bosque (sin NavMesh: rayos + relieve), con WalkAnim al caminar e IdleAnim en reposo, y se
#   pausa durante el acercamiento al visitante (Activado). Las demas leyendas no cambian.
#   Respaldo: Saved/ClaudeBackups/BP_CriaturaViva_pre539.uasset
import unreal, json
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/duende539.json"
P = "/Game/JWN/Blueprints/BP_CriaturaViva"
r = {}
bp = unreal.load_asset(P)
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
hs = sds.k2_gather_subobject_data_for_blueprint(bp)
ya = []
for h in hs:
    o = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(unreal.SubobjectDataBlueprintFunctionLibrary.get_data(h))
    if o: ya.append(o.get_class().get_name())
r["componentes_antes"] = ya
if "JWPaseoCriatura" not in ya:
    params = unreal.AddNewSubobjectParams(parent_handle=hs[0], new_class=unreal.JWPaseoCriatura, blueprint_context=bp)
    nh, fail = sds.add_new_subobject(params)
    r["fallo"] = str(fail)
    sds.rename_subobject(nh, "PaseoJW")
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    r["guardado"] = unreal.EditorAssetLibrary.save_asset(P, only_if_is_dirty=False)
hs = sds.k2_gather_subobject_data_for_blueprint(bp)
r["componentes_despues"] = [unreal.SubobjectDataBlueprintFunctionLibrary.get_object(unreal.SubobjectDataBlueprintFunctionLibrary.get_data(h)).get_class().get_name() for h in hs if unreal.SubobjectDataBlueprintFunctionLibrary.get_object(unreal.SubobjectDataBlueprintFunctionLibrary.get_data(h))]
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
r["criaturas"] = {}
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    if a.get_actor_label().startswith("Cria_"):
        m = a.get_components_by_class(unreal.SkeletalMeshComponent)
        L = a.get_actor_location()
        d = {"loc": [round(L.x), round(L.y), round(L.z)], "yaw": round(a.get_actor_rotation().yaw, 1),
             "paseo": len(a.get_components_by_class(unreal.JWPaseoCriatura))}
        if m:
            d["malla_rel_rot"] = [round(v, 1) for v in (m[0].get_editor_property("relative_rotation").roll, m[0].get_editor_property("relative_rotation").pitch, m[0].get_editor_property("relative_rotation").yaw)]
            d["malla_rel_loc"] = [round(v) for v in (m[0].get_editor_property("relative_location").x, m[0].get_editor_property("relative_location").y, m[0].get_editor_property("relative_location").z)]
        for k in ("WalkAnim", "IdleAnim"):
            v = a.get_editor_property(k)
            d[k] = v.get_name() if v else None
        r["criaturas"][a.get_actor_label()] = d
open(OUT, "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False, indent=1))
