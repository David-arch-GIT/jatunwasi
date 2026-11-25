# 535_ue_colision_reja_templo.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-25
# Proposito: observacion del tutor: la reja del atrio del templo se atraviesa. Causa (534): la malla
#   S_Modular_Iron_Fence_xdiiajjdw_lod3_Var1 (TMP_ISM_13, 35 tramos) no tiene colision SIMPLE; el
#   movimiento del visitante frena con un rayo de visibilidad (colision simple), asi que la reja no lo
#   detenia. Arreglo: agregar una caja de colision simple ajustada a la malla. Verificacion: rayos de
#   visibilidad (simple) a traves de 3 tramos de reja (deben chocar) y por la entrada (no debe chocar).
#   Respaldo del asset: Saved/ClaudeBackups/S_Modular_Iron_Fence_lod3_Var1_pre535.uasset
import unreal, json
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/col535.json"
P = "/Game/Megascans/3D_Assets/Modular_Iron_Fence_xdiiajjdw/S_Modular_Iron_Fence_xdiiajjdw_lod3_Var1"
APLICAR = globals().get("APLICAR", True)
r = {}
sm = unreal.load_asset(P)
sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
r["simples_antes"] = sub.get_simple_collision_count(sm)
if APLICAR and r["simples_antes"] == 0:
    r["idx"] = sub.add_simple_collisions(sm, unreal.ScriptCollisionShapeType.BOX)
    r["guardado"] = unreal.EditorAssetLibrary.save_asset(P, only_if_is_dirty=False)
r["simples_despues"] = sub.get_simple_collision_count(sm)

w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
def rayo(a, b):
    h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(*a), unreal.Vector(*b), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
    if not h:
        return None
    t = h.to_tuple()
    act = t[9] if len(t) > 9 else None
    return act.get_actor_label() if act else "?"
r["rayos"] = {
    "frente_x-400": rayo((-400, 9030, 60), (-400, 9180, 60)),
    "frente_x500": rayo((500, 9030, 60), (500, 9180, 60)),
    "lateral_x-750": rayo((-830, 9500, 60), (-670, 9500, 60)),
    "lateral_x850": rayo((930, 9500, 60), (770, 9500, 60)),
    "entrada_x45": rayo((45, 9030, 60), (45, 9180, 60)),
}
open(OUT, "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False, indent=1))
