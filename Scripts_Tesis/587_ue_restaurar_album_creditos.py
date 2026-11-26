# 587_ue_restaurar_album_creditos.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: corrige 586: el tope 1024 reduce por mips (mitad exacta) -> el album 1280x720 bajaba a 640x360 y los
#   creditos (letra chica) a 1024x576. Ahorro minimo (~6 MB) frente a perdida visible -> se restauran (max 0).
#   Las cartelas quedan en 800x500 (2-7x lo que el visor muestra a 1.5-4.5 m).
import unreal, json
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/587.json"
eal = unreal.EditorAssetLibrary
r = {}
for p in [x for x in eal.list_assets("/Game/JWN/Final", False) if "T_Album" in x] + ["/Game/JWN/UI/T_CreditosFinales.T_CreditosFinales"]:
    t = unreal.load_asset(p)
    if t and isinstance(t, unreal.Texture2D):
        t.set_editor_property("max_texture_size", 0); eal.save_loaded_asset(t)
        r[p.split(".")[0]] = [t.get_editor_property("max_texture_size"), t.blueprint_get_size_x(), t.blueprint_get_size_y()]
open(OUT, "w").write(json.dumps(r))
