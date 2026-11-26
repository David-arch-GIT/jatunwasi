# 546_ue_pisadas_pawn.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-25
# Proposito: pedido de la usuaria: pisadas segun la superficie. Agrega a BP_XRPawn el componente C++
#   UJWPisadas ("PisadasJW", plugin JWGuia) con los 20 sonidos sintetizados (545, /Game/JWN/Audio/Pisadas):
#   4 variantes x piedra / baldosa / madera / tierra / hierba. Los WAV ya importados.
#   Respaldo: Saved/ClaudeBackups/BP_XRPawn_pre546.uasset
import unreal, json
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/pisadas546.json"
P = "/Game/XRFramework/Blueprints/BP_XRPawn"
r = {}
bp = unreal.load_asset(P)
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
def comps():
    out = []
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        o = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(unreal.SubobjectDataBlueprintFunctionLibrary.get_data(h))
        if o: out.append((h, o))
    return out
cs = comps()
if not any(isinstance(o, unreal.JWPisadas) for h, o in cs):
    params = unreal.AddNewSubobjectParams(parent_handle=cs[0][0], new_class=unreal.JWPisadas, blueprint_context=bp)
    nh, fail = sds.add_new_subobject(params)
    r["fallo"] = str(fail)
    sds.rename_subobject(nh, "PisadasJW")
comp = [o for h, o in comps() if isinstance(o, unreal.JWPisadas)][0]
for sup in ("Piedra", "Baldosa", "Madera", "Tierra", "Hierba"):
    lst = [unreal.load_asset("/Game/JWN/Audio/Pisadas/SW_Pisada_%s_%d" % (sup, i)) for i in range(1, 5)]
    comp.set_editor_property(sup.lower() if False else sup, lst)
    r[sup] = len([x for x in comp.get_editor_property(sup) if x])
comp.set_editor_property("LongitudPaso", 70.0)
comp.set_editor_property("Volumen", 0.45)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
r["guardado"] = unreal.EditorAssetLibrary.save_asset(P, only_if_is_dirty=False)
r["componentes"] = [o.get_class().get_name() for h, o in comps()][-6:]
open(OUT, "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False, indent=1))
