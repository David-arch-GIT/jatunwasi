# 564_blender_fotos_leyendas_tripo.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: la usuaria rehara las 3 leyendas en Tripo IA desde imagen (para que salgan en pose T y con
#   rig/animaciones nuevas). Renderiza fotos limpias de los modelos actuales: frente, costado, espalda y 3/4,
#   cuerpo entero, fondo transparente, iluminacion suave de 3 puntos. 1024x1024 PNG.
#   Salida: Desktop/Para_Tripo_Leyendas/Fotos/<Leyenda>_<vista>.png
#   Ejecutar: blender.exe -b --factory-startup --python 564_blender_fotos_leyendas_tripo.py
import bpy, math, os, mathutils
OUT = r"C:/Users/Mi PC/Desktop/Para_Tripo_Leyendas/Fotos"
os.makedirs(OUT, exist_ok=True)
MODELOS = {
    "Karisiri": r"C:/UnrealProjects/JatunWasiNawpakay/Saved/Models/incoming/karisiri.glb",
    "Condenado": r"C:/UnrealProjects/JatunWasiNawpakay/Saved/Models/incoming/condenado alma.glb",
    "Duende": r"C:/UnrealProjects/JatunWasiNawpakay/Saved/Models/processed/duende_APROBADO.glb",
}
VISTAS = {"frente": (0, -1), "tres_cuartos": (-0.7, -0.7), "costado": (-1, 0), "espalda": (0, 1)}

def limpiar():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def preparar_escena():
    sc = bpy.context.scene
    try:
        sc.render.engine = "BLENDER_EEVEE_NEXT"
    except Exception:
        sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x = 1024; sc.render.resolution_y = 1024
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("Mundo"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes.get("Background"); bg.inputs[0].default_value = (0.8, 0.8, 0.8, 1); bg.inputs[1].default_value = 0.6

def luz(nombre, tipo, energia, pos, tam=3.0):
    d = bpy.data.lights.new(nombre, tipo); d.energy = energia
    if tipo == "AREA": d.size = tam
    o = bpy.data.objects.new(nombre, d); bpy.context.collection.objects.link(o); o.location = pos
    dirv = mathutils.Vector((0, 0, 0.9)) - mathutils.Vector(pos)
    o.rotation_euler = dirv.to_track_quat("-Z", "Y").to_euler()

for nombre, ruta in MODELOS.items():
    limpiar(); preparar_escena()
    bpy.ops.import_scene.gltf(filepath=ruta)
    objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    # caja envolvente global
    mn = mathutils.Vector((1e9, 1e9, 1e9)); mx = mathutils.Vector((-1e9, -1e9, -1e9))
    for o in objs:
        for v in o.bound_box:
            p = o.matrix_world @ mathutils.Vector(v)
            mn = mathutils.Vector((min(mn.x, p.x), min(mn.y, p.y), min(mn.z, p.z))); mx = mathutils.Vector((max(mx.x, p.x), max(mx.y, p.y), max(mx.z, p.z)))
    alto = mx.z - mn.z; centro = (mn + mx) / 2
    # normalizar: pies en z=0, centrado en xy, alto 1.8
    esc = 1.8 / max(alto, 1e-6)
    raiz = bpy.data.objects.new("Raiz", None); bpy.context.collection.objects.link(raiz)
    for o in bpy.context.scene.objects:
        if o.parent is None and o is not raiz: o.parent = raiz
    raiz.location = (-centro.x * esc, -centro.y * esc, -mn.z * esc); raiz.scale = (esc, esc, esc)
    bpy.context.view_layer.update()
    luz("Clave", "AREA", 450, (-2.5, -3.0, 3.0)); luz("Relleno", "AREA", 200, (3.0, -2.5, 1.8)); luz("Contra", "AREA", 300, (0.5, 3.5, 3.2))
    cam_d = bpy.data.cameras.new("Cam"); cam_d.lens = 70
    cam = bpy.data.objects.new("Cam", cam_d); bpy.context.collection.objects.link(cam); bpy.context.scene.camera = cam
    for vista, (dx, dy) in VISTAS.items():
        dist = 6.2
        cam.location = (dx * dist, dy * dist, 0.95)
        dirv = mathutils.Vector((0, 0, 0.9)) - cam.location
        cam.rotation_euler = dirv.to_track_quat("-Z", "Y").to_euler()
        bpy.context.scene.render.filepath = os.path.join(OUT, "%s_%s.png" % (nombre, vista))
        bpy.ops.render.render(write_still=True)
    print("OK", nombre, "alto_original=%.3f" % alto)
