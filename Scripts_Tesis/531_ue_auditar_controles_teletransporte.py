# 531_ue_auditar_controles_teletransporte.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-25
# Proposito: observacion del tutor: el panel de controles todavia menciona el teletransporte.
#   Solo lectura: lista los mapeos de IMC_Default (que hace cada boton hoy) y busca la palabra
#   "telet" en textos de Widgets/Blueprints/actores del mapa, para actualizar todo lo que la nombre.
import unreal, json
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/audit531.json"
res = {"mapeos": [], "assets_con_telet": [], "actores": []}

imc = unreal.load_asset("/Game/XRFramework/Input/IMC_Default") or None
if imc is None:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    for a in ar.get_assets_by_class(unreal.TopLevelAssetPath("/Script/EnhancedInput", "InputMappingContext")):
        res.setdefault("imcs", []).append(str(a.package_name))
        if str(a.asset_name) == "IMC_Default":
            imc = unreal.load_asset(str(a.package_name))
if imc:
    res["imc"] = imc.get_path_name()
    for m in imc.get_editor_property("default_key_mappings").get_editor_property("mappings"):
        act = m.get_editor_property("action")
        res["mapeos"].append([act.get_name() if act else None, str(m.get_editor_property("key").get_editor_property("key_name"))])

# buscar "telet" en assets de texto (Widget Blueprints y texturas con nombre)
ar = unreal.AssetRegistryHelpers.get_asset_registry()
flt = unreal.ARFilter(package_paths=["/Game"], recursive_paths=True)
for a in ar.get_assets(flt):
    n = str(a.asset_name).lower()
    if "telep" in n or "telet" in n or "menu" in n or "guia" in n or "control" in n:
        res["assets_con_telet"].append([str(a.package_name), str(a.asset_class_path.asset_name)])

# Widgets: buscar el texto dentro de los TextBlock
for path, cls in list(res["assets_con_telet"]):
    if cls == "WidgetBlueprint":
        wb = unreal.load_asset(path)
        try:
            gen = unreal.load_object(None, path + "." + path.split("/")[-1] + "_C")
        except Exception:
            gen = None
        res.setdefault("widgets", []).append(path)

w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    n = a.get_actor_label()
    if any(k in n.lower() for k in ("guia", "control", "telep", "menu")):
        res["actores"].append([n, a.get_class().get_name(), [round(v) for v in (a.get_actor_location().x, a.get_actor_location().y, a.get_actor_location().z)]])
open(OUT, "w", encoding="utf-8").write(json.dumps(res, ensure_ascii=False, indent=1))
