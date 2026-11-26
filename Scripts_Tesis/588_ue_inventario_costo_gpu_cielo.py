# 588_ue_inventario_costo_gpu_cielo.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: solo lectura. Cuelgue al TRANSMITIR = GPU al limite (93-98 %, 24-nov: 98 % en fragmentos, sobredibujado
#   8-9x por domo de montanas translucido, StarDome enmascarado y vegetacion enmascarada RELLENO_*/PCG). Inventario de
#   esos elementos: material (blend), escala, cuantos y distancias de cull, para elegir recortes de GPU sin perdida visible.
import unreal, json, traceback
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/588.json"
r = {"err": None}
try:
    acts = unreal.EditorLevelLibrary.get_all_level_actors()
    def blend(m):
        try:
            b = m.get_base_material() if hasattr(m, "get_base_material") else m
            return [b.get_name(), str(b.get_editor_property("blend_mode")).split(".")[-1], str(b.get_editor_property("shading_model")).split(".")[-1], b.get_editor_property("two_sided")]
        except Exception as e:
            return str(e)[:60]
    cielo = []
    for a in acts:
        lb = a.get_actor_label()
        if any(k in lb for k in ("Horizon", "Star", "Dome", "Domo", "Sky", "Cielo", "Luna", "Moon")):
            d = {"label": lb, "clase": a.get_class().get_name(), "hidden": a.is_hidden_ed()}
            for c in a.get_components_by_class(unreal.StaticMeshComponent):
                d.setdefault("comps", []).append({"mesh": c.get_editor_property("static_mesh").get_name() if c.get_editor_property("static_mesh") else None,
                    "mats": [blend(m) for m in c.get_materials() if m], "esc": round(a.get_actor_scale3d().x, 1), "visible": c.get_editor_property("visible"),
                    "hidden_game": a.get_editor_property("hidden")})
            cielo.append(d)
    r["cielo"] = cielo
    rell = {}
    for a in acts:
        lb = a.get_actor_label()
        if lb.startswith("RELLENO") or "PCG" in lb:
            for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
                k = lb + "|" + (c.get_editor_property("static_mesh").get_name() if c.get_editor_property("static_mesh") else "?")
                mats = c.get_materials()
                rell[k] = [c.get_instance_count(), c.get_editor_property("instance_end_cull_distance"), blend(mats[0]) if mats else None]
    r["relleno_pcg"] = dict(sorted(rell.items(), key=lambda kv: -kv[1][0])[:40])
except Exception:
    r["err"] = traceback.format_exc()[:1500]
open(OUT, "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False, indent=0))
