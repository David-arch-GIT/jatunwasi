# 607_ue_grafo_materiales_cielo.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: SOLO LECTURA. Recorre el grafo de M_Stars_Sky y M_Mountains desde sus salidas (emisivo/opacidad/mascara)
#   y vuelca cada nodo con sus propiedades (texturas, constantes, coordenadas) para replicarlos en un domo opaco.
import unreal, json, traceback
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/607.json"
MEL = unreal.MaterialEditingLibrary
r = {"err": None}
PROPS = ("texture", "constant", "r", "g", "b", "a", "parameter_name", "default_value", "coordinate_index", "u_tiling", "v_tiling",
         "exponent", "const_a", "const_b", "speed_x", "speed_y", "sampler_type", "period", "time", "mask_r", "mask_g", "mask_b", "mask_a",
         "input_name", "code", "output_type", "world_position_shader_offset", "min", "max", "alpha", "use_alpha")

def vol(e):
    x = {"cls": e.get_class().get_name()}
    for p in PROPS:
        try:
            v = e.get_editor_property(p)
            x[p] = v.get_path_name() if hasattr(v, "get_path_name") else str(v)
        except Exception:
            pass
    return x

def recorrer(mat, e, vistos, salida):
    if e is None or e.get_name() in vistos:
        return
    d = vol(e)
    ins = MEL.get_inputs_for_material_expression(mat, e)
    d["entradas"] = [i.get_name() if i else None for i in ins]
    try:
        d["nombres_entrada"] = [str(n) for n in MEL.get_material_expression_input_names(e)]
    except Exception:
        pass
    vistos[e.get_name()] = d
    for i in ins:
        recorrer(mat, i, vistos, salida)

try:
    for path in ("/Game/JWN/Lighting/M_Stars_Sky.M_Stars_Sky", "/Game/JWN/Env/M_Mountains.M_Mountains"):
        mat = unreal.load_asset(path)
        vistos = {}
        salidas = {}
        for prop in ("MP_EMISSIVE_COLOR", "MP_OPACITY", "MP_OPACITY_MASK"):
            n = MEL.get_material_property_input_node(mat, getattr(unreal.MaterialProperty, prop))
            salidas[prop] = n.get_name() if n else None
            recorrer(mat, n, vistos, prop)
        r[path] = {"salidas": salidas, "nodos": vistos}
except Exception:
    r["err"] = traceback.format_exc()[:2000]
open(OUT, "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False, indent=1))
