# 593_captura_complejidad_gpu.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: medir (no a ciegas) donde se gasta la GPU: en el visor va al 99-100 % y cualquier captura la cuelga.
#   Coloca la camara del editor en el ojo del jugador (PlayerStart) mirando a 4 rumbos y captura en modo normal y en
#   "shadercomplexity" y "quadoverdraw" (verde = barato, rojo/blanco = caro). Salida: Saved/ClaudeBackups/gpu_costo/
$API = "http://localhost:8090/api/editor"; $DIR = "C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/gpu_costo"; New-Item -ItemType Directory -Force $DIR | Out-Null
function Py($code) { Invoke-RestMethod -Uri "$API/execute_script" -Method Post -Body (@{script=$code} | ConvertTo-Json) -ContentType "application/json" -TimeoutSec 120 | Out-Null }
function Cap($n) { Start-Sleep 3; try { $r = Invoke-RestMethod -Uri "$API/capture_viewport" -Method Post -Body '{}' -ContentType "application/json" -TimeoutSec 60; [IO.File]::WriteAllBytes("$DIR/$n.png", [Convert]::FromBase64String($r.image_base64)) } catch {} }
foreach ($yaw in -100, -10, 80, 170) {
    Py @"
import unreal
ps = [a for a in unreal.EditorLevelLibrary.get_all_level_actors() if a.get_class().get_name() == 'PlayerStart'][0]
L = ps.get_actor_location()
unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(unreal.Vector(L.x, L.y, L.z + 140), unreal.Rotator(pitch=-5.0, yaw=$yaw, roll=0.0))
"@
    foreach ($vm in "lit", "shadercomplexity", "quadoverdraw") {
        Py "import unreal`nunreal.SystemLibrary.execute_console_command(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(), 'viewmode $vm')"
        Cap ("yaw{0}_{1}" -f $yaw, $vm)
    }
}
Py "import unreal`nunreal.SystemLibrary.execute_console_command(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(), 'viewmode lit')"
"ok"
