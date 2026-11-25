# 537_ue_menu_sin_teletransporte.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-25
# Proposito: observacion del tutor/usuaria: el menu (boton B) permitia teletransportarse (Plaza, Templo,
#   Convento, Hacienda, Volver al inicio = SetActorLocation). Se OCULTAN esos 5 botones y el de
#   Passthrough (no hay BP_Passthrough en el mapa: no hacia nada). Quedan, con texto en espanol:
#   Reiniciar recorrido (OpenLevel del mapa), Centrar vista (ResetOrientationAndPosition) y Salir.
#   Respaldo: Saved/ClaudeBackups/WBP_Menu_pre537.uasset
import unreal, json
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/menu537.json"
P = "/Game/XRFramework/Blueprints/WBP_Menu"
wb = unreal.load_asset(P)
base = "/Game/XRFramework/Blueprints/WBP_Menu.WBP_Menu:WidgetTree."
def W(n):
    return unreal.find_object(None, base + n)
r = {"ocultos": [], "textos": {}}
for n in ("Btn_Plaza", "Btn_Templo", "Btn_Convento", "Btn_Hacienda", "Btn_Inicio", "PassthroughButton"):
    w = W(n)
    w.modify()
    w.set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    r["ocultos"].append([n, str(w.get_editor_property("visibility"))])
for n, t in (("Text_Reset", "Reiniciar recorrido"), ("Text_ResetOrientationButton", "Centrar vista"), ("Text_ExitButton", "Salir")):
    w = W(n)
    w.modify()
    w.set_editor_property("text", t)
    r["textos"][n] = str(w.get_editor_property("text"))
wb.modify()
unreal.BlueprintEditorLibrary.compile_blueprint(wb)
r["guardado"] = unreal.EditorAssetLibrary.save_asset(P, only_if_is_dirty=False)
# relectura desde el asset guardado
r["relectura"] = {n: str(W(n).get_editor_property("visibility")) for n in ("Btn_Plaza", "RestartButton", "ExitButton", "ResetOrientationButton")}
open(OUT, "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False, indent=1))
