# 542_ue_auditar_pisos_y_menu.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-25
# Proposito: solo lectura, para dos pedidos de la usuaria:
#   1) pisadas segun la superficie: que malla/material hay bajo los pies en puntos del recorrido
#      (rayo hacia abajo, colision compleja + material por cara).
#   2) menu colonial: estructura de WBP_Menu (orden de botones, brush/padding/estilos/fuentes) y DrawSize.
import unreal, json
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/audit542.json"
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
r = {"pisos": {}, "menu": {}}
PUNTOS = {
    "plaza_centro": (383, -950), "plaza_borde": (0, 494), "sendero_templo": (171, 3192), "sendero_templo2": (-152, 5529),
    "atrio_templo": (50, 9550), "nave_templo": (0, 11500), "presbiterio": (0, 13200),
    "sendero_convento": (3325, 1311), "convento_puerta": (6175, 2375), "convento_claustro": (6300, 5000), "convento_patio": (6500, 5600),
    "sendero_hacienda": (-1748, -893), "sendero_hacienda2": (-4940, 0), "hacienda_entrada": (-7250, -820),
    "hacienda_patio": (-7000, -2500), "hacienda_galeria": (-7600, -2700), "hacienda_folklore": (-7700, -3300),
    "hacienda_salon_2p": (-8375, -1600), "bosque": (-3000, 3000), "campo": (2500, -4000),
}
def mat_info(h):
    t = h.to_tuple()
    comp = t[10] if len(t) > 10 else None
    face = t[15] if len(t) > 15 else -1
    act = t[9] if len(t) > 9 else None
    d = {"actor": act.get_actor_label() if act else None, "comp": comp.get_name() if comp else None, "z": round(t[5].z) if len(t) > 5 else None}
    if comp and isinstance(comp, unreal.StaticMeshComponent):
        sm = comp.get_editor_property("static_mesh")
        d["mesh"] = sm.get_name() if sm else None
        try:
            m, sec = comp.get_material_from_collision_face_index(face)
            d["mat_cara"] = m.get_name() if m else None
        except Exception as e:
            d["mat_cara"] = "x:" + str(e)[:40]
        try:
            d["mat0"] = comp.get_material(0).get_name()
        except Exception:
            pass
    pm = t[8] if len(t) > 8 else None
    d["physmat"] = pm.get_name() if pm else None
    return d
for n, (x, y) in PUNTOS.items():
    zs = [600, 300] if "2p" not in n else [700]
    hit = None
    for z0 in zs:
        h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, z0), unreal.Vector(x, y, -500), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
        if h:
            hit = h; break
    r["pisos"][n] = mat_info(hit) if hit else None

base = "/Game/XRFramework/Blueprints/WBP_Menu.WBP_Menu:WidgetTree."
unreal.load_asset("/Game/XRFramework/Blueprints/WBP_Menu")
vb = unreal.find_object(None, base + "VerticalBox_48")
r["menu"]["orden"] = [vb.get_child_at(i).get_name() for i in range(vb.get_children_count())]
b0 = unreal.find_object(None, base + "Border_0")
br = b0.get_editor_property("background")
r["menu"]["border"] = {"tint": str(br.get_editor_property("tint_color").get_editor_property("specified_color")), "draw_as": str(br.get_editor_property("draw_as")), "img": str(br.get_editor_property("resource_object")), "padding": str(b0.get_editor_property("padding")), "brush_color": str(b0.get_editor_property("brush_color"))}
bt = unreal.find_object(None, base + "RestartButton")
st = bt.get_editor_property("widget_style")
nb = st.get_editor_property("normal")
r["menu"]["boton"] = {"normal_tint": str(nb.get_editor_property("tint_color").get_editor_property("specified_color")), "draw_as": str(nb.get_editor_property("draw_as")), "img": str(nb.get_editor_property("resource_object")), "size": str(nb.get_editor_property("image_size")), "bg": str(bt.get_editor_property("background_color")), "slot": str(bt.get_editor_property("slot"))}
try:
    sl = bt.get_editor_property("slot")
    r["menu"]["boton_slot"] = {"padding": str(sl.get_editor_property("padding")), "size": str(sl.get_editor_property("size")), "halign": str(sl.get_editor_property("horizontal_alignment"))}
except Exception as e:
    r["menu"]["boton_slot"] = str(e)[:80]
tx = unreal.find_object(None, base + "Text_Reset")
f = tx.get_editor_property("font")
r["menu"]["texto"] = {"font": str(f.get_editor_property("font_object")), "size": f.get_editor_property("size"), "typeface": str(f.get_editor_property("typeface_font_name")), "color": str(tx.get_editor_property("color_and_opacity").get_editor_property("specified_color"))}
cls = unreal.load_object(None, "/Game/XRFramework/Blueprints/BP_Menu.BP_Menu_C")
cdo = unreal.get_default_object(cls)
for c in cdo.get_components_by_class(unreal.WidgetComponent):
    r["menu"]["draw_size"] = str(c.get_editor_property("draw_size")); r["menu"]["wc_scale"] = str(c.get_editor_property("relative_scale3d"))
open(OUT, "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False, indent=1))
