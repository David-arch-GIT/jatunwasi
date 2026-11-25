# 538_ue_test_controles_panel.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-25
# Proposito: pedido de la usuaria: "verifica que haga lo que dicen los controles". Prueba PIE (Convai
#   APAGADO via 400) de CADA control del panel v3, inyectando en las acciones de Enhanced Input (misma via
#   que OpenXR en el Quest, UJWEntradaVR.PruebaInyectar con ruta completa):
#   PHASE "leer" | "girar" | "agarre_pres" | "agarre_solt" | "menu_toggle" | "menu_leer" | "menu_apuntar"
#         | "menu_centrar" | "menu_reiniciar"
import unreal, json, traceback
try:
    PHASE
except NameError:
    PHASE = "leer"
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/test538_%s.json" % PHASE
A = "/Game/XRFramework/Input/Actions/"
res = {"phase": PHASE, "err": None}
try:
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
    def iny(nombre, v=(1.0, 0.0, 0.0)):
        return unreal.JWEntradaVR.prueba_inyectar(pawn, A + nombre + "." + nombre, unreal.Vector(*v))
    def menus():
        return [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_class().get_name().startswith("BP_Menu")]
    def widget_menu():
        m = menus()
        if not m:
            return None
        wc = m[0].get_components_by_class(unreal.WidgetComponent)[0]
        return wc, wc.get_user_widget_object()
    if PHASE == "girar":
        res["ok_iny"] = iny("IA_Turn", (1.0, 0.0, 0.0))
    elif PHASE == "agarre_pres":
        res["ok_iny"] = iny("IA_Grab_Right_Pressed", (1.0, 0.0, 0.0))
    elif PHASE == "agarre_solt":
        res["ok_iny"] = iny("IA_Grab_Right_Released", (1.0, 0.0, 0.0))
    elif PHASE == "menu_toggle":
        res["ok_iny"] = iny("IA_Menu_Toggle_Right", (1.0, 0.0, 0.0))
    elif PHASE == "menu_leer":
        wm = widget_menu()
        if wm:
            wc, uw = wm
            vis = {}
            for n in ("Btn_Plaza", "Btn_Templo", "Btn_Convento", "Btn_Hacienda", "Btn_Inicio", "PassthroughButton", "RestartButton", "ResetOrientationButton", "ExitButton"):
                try:
                    vis[n] = str(uw.get_editor_property(n).get_visibility())
                except Exception as e:
                    vis[n] = "?" + str(e)[:60]
            res["botones"] = vis
            txt = {}
            for n in ("Text_Reset", "Text_ResetOrientationButton", "Text_ExitButton"):
                try:
                    txt[n] = str(uw.get_editor_property(n).get_text())
                except Exception as e:
                    txt[n] = "?" + str(e)[:60]
            res["textos"] = txt
            L = wc.get_world_location(); res["menu_pos"] = [round(L.x), round(L.y), round(L.z)]
    elif PHASE == "menu_apuntar":
        wm = widget_menu()
        wc, uw = wm
        aim = [c for c in pawn.get_components_by_class(unreal.SceneComponent) if c.get_name().startswith("MotionControllerRightAim")][0]
        aim.set_world_rotation(unreal.MathLibrary.find_look_at_rotation(aim.get_world_location(), wc.get_world_location()), False, False)
        wics = [c for c in pawn.get_components_by_class(unreal.WidgetInteractionComponent)]
        res["wic"] = []
        for c in wics:
            res["wic"].append([c.get_name(), c.is_over_hit_test_visible_widget(), c.is_over_interactable_widget()])
    elif PHASE == "menu_centrar":
        wm = widget_menu(); wc, uw = wm
        uw.get_editor_property("ResetOrientationButton").on_clicked.broadcast()
        res["ok"] = True
    elif PHASE == "menu_reiniciar":
        wm = widget_menu(); wc, uw = wm
        uw.get_editor_property("RestartButton").on_clicked.broadcast()
        res["ok"] = True
    # estado comun
    L = pawn.get_actor_location(); res["pawn"] = [round(L.x), round(L.y), round(L.z)]
    res["yaw_pawn"] = round(pawn.get_actor_rotation().yaw, 1)
    res["t"] = round(unreal.GameplayStatics.get_time_seconds(w), 1)
    res["menus"] = len(menus())
    for c in pawn.get_components_by_class(unreal.ActorComponent):
        if c.get_class().get_name() == "ConvaiPlayerComponent":
            res["mic_mute"] = c.get_editor_property("mute")
    for k in ("AmbienteApagado",):
        try: res[k] = pawn.get_editor_property(k)
        except Exception: res[k] = "?"
except Exception:
    res["err"] = traceback.format_exc()[:1500]
open(OUT, "w").write(json.dumps(res))
