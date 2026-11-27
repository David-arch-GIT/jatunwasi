# 608_ue_cielo_unico_opaco.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: OPTIMIZACION GPU sin perder calidad. El cielo se dibuja hoy en 3 capas sobre cada pixel de cielo:
#   SkyAtmosphere + StarDome (enmascarado, T_Starfield) + ENV_HorizonMtn (TRANSLUCIDO, T_Mountains). En el visor
#   (MSAA 4x, 2 ojos) eso es sobredibujado puro. Se crea M_CieloUnico (Unlit OPACO) = lerp(cielo, montanas, alfa)
#   con estrellas y degradado de cielo dentro, se pone en ENV_HorizonMtn y StarDome se oculta en juego.
#   MODO="capturar" ETIQUETA="antes|despues": SceneCapture LDR desde 6 vistas (plaza/templo/hacienda) a PNG.
#   MODO="crear": crea/actualiza el material NUEVO /Game/JWN/Env/M_CieloUnico (no toca los materiales viejos).
#   MODO="aplicar": ENV_HorizonMtn -> M_CieloUnico, StarDome hidden (guardable). NO guarda el mapa.
#   MODO="revertir": vuelve ENV_HorizonMtn -> M_Mountains y StarDome visible.
#   Colores del degradado (lineales) en COLORES; se ajustan comparando capturas antes/despues.
import unreal, json, os, math, traceback
try: MODO
except NameError: MODO = "capturar"
try: ETIQUETA
except NameError: ETIQUETA = "antes"
try: COLORES
except NameError: COLORES = {"zenit": [0.002, 0.004, 0.012], "horiz": [0.012, 0.022, 0.05], "curva": 1.6}
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/608_%s.json" % MODO
DIR = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/cielo_cmp"
MAT = "/Game/JWN/Env/M_CieloUnico"
VISTAS = [("plaza_N", (0, -1600, 170), 0, 90), ("plaza_S", (0, -400, 170), 5, -90), ("plaza_E", (-600, -1000, 170), 8, 0),
          ("plaza_arriba", (0, -1000, 170), 45, 30), ("templo", (0, 8000, 170), 10, 90), ("hacienda", (-5000, 0, 170), 8, 200)]
MEL = unreal.MaterialEditingLibrary
r = {"err": None, "modo": MODO}

def actor(lb):
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        if a.get_actor_label() == lb: return a

try:
    if MODO == "capturar":
        os.makedirs(DIR, exist_ok=True)
        eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        world = unreal.EditorLevelLibrary.get_editor_world()
        rt = unreal.RenderingLibrary.create_render_target2d(world, 640, 360, unreal.TextureRenderTargetFormat.RTF_RGBA8)
        cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, 0))
        c = cap.capture_component2d
        c.set_editor_property("texture_target", rt)
        c.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
        c.set_editor_property("fov_angle", 90.0)
        for (n, p, pitch, yaw) in VISTAS:
            cap.set_actor_location_and_rotation(unreal.Vector(*p), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw), False, False)
            c.capture_scene()
            unreal.RenderingLibrary.export_render_target(world, rt, DIR, "%s_%s.png" % (ETIQUETA, n))
        eas.destroy_actor(cap)
        r["ok"] = ETIQUETA
    elif MODO == "crear":
        if unreal.EditorAssetLibrary.does_asset_exist(MAT):
            m = unreal.load_asset(MAT)
            MEL.delete_all_material_expressions(m)
        else:
            m = unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_CieloUnico", "/Game/JWN/Env", unreal.Material, unreal.MaterialFactoryNew())
        m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_OPAQUE)
        m.set_editor_property("two_sided", True)
        X = -1400
        def nodo(cls, x, y):
            return MEL.create_material_expression(m, cls, x, y)
        tm = nodo(unreal.MaterialExpressionTextureSample, X, 0); tm.set_editor_property("texture", unreal.load_asset("/Game/JWN/Env/T_Mountains"))
        ts = nodo(unreal.MaterialExpressionTextureSample, X, 300); ts.set_editor_property("texture", unreal.load_asset("/Game/JWN/Lighting/T_Starfield"))
        uv = nodo(unreal.MaterialExpressionTextureCoordinate, X - 300, 600)
        v = nodo(unreal.MaterialExpressionComponentMask, X, 600); v.set_editor_property("r", False); v.set_editor_property("g", True)
        MEL.connect_material_expressions(uv, "", v, "")
        # t = saturate(V*2) : 0 en el cenit, 1 en el horizonte (V=0.5)
        v2 = nodo(unreal.MaterialExpressionMultiply, X + 250, 600); v2.set_editor_property("const_b", 2.0)
        MEL.connect_material_expressions(v, "", v2, "A")
        sat = nodo(unreal.MaterialExpressionSaturate, X + 450, 600); MEL.connect_material_expressions(v2, "", sat, "")
        pw = nodo(unreal.MaterialExpressionPower, X + 650, 600); pw.set_editor_property("const_exponent", float(COLORES["curva"]))
        MEL.connect_material_expressions(sat, "", pw, "Base")
        cz = nodo(unreal.MaterialExpressionVectorParameter, X + 450, 800); cz.set_editor_property("parameter_name", "CieloZenit")
        cz.set_editor_property("default_value", unreal.LinearColor(*COLORES["zenit"], 1.0))
        ch = nodo(unreal.MaterialExpressionVectorParameter, X + 450, 1000); ch.set_editor_property("parameter_name", "CieloHorizonte")
        ch.set_editor_property("default_value", unreal.LinearColor(*COLORES["horiz"], 1.0))
        grad = nodo(unreal.MaterialExpressionLinearInterpolate, X + 900, 700)
        MEL.connect_material_expressions(cz, "", grad, "A"); MEL.connect_material_expressions(ch, "", grad, "B"); MEL.connect_material_expressions(pw, "", grad, "Alpha")
        # estrellas = RGB*1.6 donde R > 0.08 (igual que el clip del material enmascarado)
        cond = nodo(unreal.MaterialExpressionIf, X + 300, 300); cond.set_editor_property("const_b", 0.08)
        MEL.connect_material_expressions(ts, "R", cond, "A")
        uno = nodo(unreal.MaterialExpressionConstant, X + 100, 450); uno.set_editor_property("r", 1.0)
        cero = nodo(unreal.MaterialExpressionConstant, X + 100, 520); cero.set_editor_property("r", 0.0)
        MEL.connect_material_expressions(uno, "", cond, "A > B"); MEL.connect_material_expressions(cero, "", cond, "A == B"); MEL.connect_material_expressions(cero, "", cond, "A < B")
        est = nodo(unreal.MaterialExpressionMultiply, X + 550, 250); est.set_editor_property("const_b", 1.6)
        MEL.connect_material_expressions(ts, "RGB", est, "A")
        estm = nodo(unreal.MaterialExpressionMultiply, X + 750, 300)
        MEL.connect_material_expressions(est, "", estm, "A"); MEL.connect_material_expressions(cond, "", estm, "B")
        cielo = nodo(unreal.MaterialExpressionAdd, X + 1100, 500)
        MEL.connect_material_expressions(grad, "", cielo, "A"); MEL.connect_material_expressions(estm, "", cielo, "B")
        fin = nodo(unreal.MaterialExpressionLinearInterpolate, X + 1300, 200)
        MEL.connect_material_expressions(cielo, "", fin, "A"); MEL.connect_material_expressions(tm, "RGB", fin, "B"); MEL.connect_material_expressions(tm, "A", fin, "Alpha")
        MEL.connect_material_property(fin, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
        MEL.recompile_material(m)
        unreal.EditorAssetLibrary.save_asset(MAT, only_if_is_dirty=False)
        r["ok"] = MAT
    elif MODO == "aplicar":
        h = actor("ENV_HorizonMtn"); s = actor("StarDome")
        h.static_mesh_component.set_material(0, unreal.load_asset(MAT))
        s.set_editor_property("hidden", True)
        s.set_is_temporarily_hidden_in_editor(True)
        r["ok"] = [h.static_mesh_component.get_material(0).get_name(), s.get_editor_property("hidden")]
    elif MODO == "revertir":
        h = actor("ENV_HorizonMtn"); s = actor("StarDome")
        h.static_mesh_component.set_material(0, unreal.load_asset("/Game/JWN/Env/M_Mountains"))
        s.set_editor_property("hidden", False)
        s.set_is_temporarily_hidden_in_editor(False)
        r["ok"] = [h.static_mesh_component.get_material(0).get_name(), s.get_editor_property("hidden")]
except Exception:
    r["err"] = traceback.format_exc()[:2000]
open(OUT, "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False))
