# 614_ue_perfil_gpu_vistas.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-27
# Proposito: SOLO LECTURA (no guarda nada). Coloca la camara del viewport del editor en el ojo del jugador de una
#   VISTA y dispara "ProfileGPU" (el motor escribe el arbol de tiempos de GPU por pase en el log). Luego se lee el log
#   para ver que pase cuesta mas (base opaca, translucidos, cielo/atmosfera, niebla...). Los tiempos absolutos son de
#   la RTX 4060, no del Quest; sirven para ver PROPORCIONES y comparar antes/despues.
#   VISTA = nombre en VISTAS. Salida: Saved/ClaudeBackups/614_marca.txt (marca de tiempo para ubicar el log)
import unreal, time
try: VISTA
except NameError: VISTA = "plaza"
VISTAS = {"plaza": ((391, -677, 170), (0, 90, 0)), "plaza_fuente": ((0, -1600, 170), (0, 90, 0)),
          "sendero_neblina": ((3700, 1900, 170), (-5, 60, 0)), "templo": ((0, 11000, 170), (0, 90, 0)),
          "hacienda": ((-6000, -1300, 230), (0, 180, 0)), "convento": ((7600, 4300, 170), (0, 30, 0))}
p, rr = VISTAS[VISTA]
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
ues.set_level_viewport_camera_info(unreal.Vector(*p), unreal.Rotator(roll=0.0, pitch=float(rr[0]), yaw=float(rr[1])))
w = unreal.EditorLevelLibrary.get_editor_world()
unreal.SystemLibrary.execute_console_command(w, "ProfileGPU")
open(r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/614_marca.txt", "w").write("%s %s" % (VISTA, time.time()))
