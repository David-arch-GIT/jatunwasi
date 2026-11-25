# 536_test_reja_templo_pie.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-25
# Proposito: prueba PIE (Convai APAGADO via 400) del arreglo de la reja del templo (535):
#   el visitante camina con la palanca (inyeccion por la misma via que OpenXR, UJWEntradaVR) hacia +Y
#   1) desde el atrio hacia la reja frontal (x=-400, hacia -Y): debe quedar en y > 9105 (fuera del atrio no hay NavMesh)
#   2) por la entrada en x=79 (camino de Adela): debe pasar al atrio (y > 9250)
#   3) contra la reja lateral x=-750 caminando hacia -X desde el atrio: debe quedar en x > -750
$S = "C:/UnrealProjects/JatunWasiNawpakay/Scripts_Tesis"; $DIR = "C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups"
$API = "http://localhost:8090/api/editor"; $LOG = "C:/UnrealProjects/JatunWasiNawpakay/Saved/Logs/JatunWasiNawpakay.log"
function Run-Py($code, $out) { $o = "$DIR/$out"; if (Test-Path $o) { Remove-Item $o }; Invoke-RestMethod -Uri "$API/execute_script" -Method Post -Body (@{script=$code} | ConvertTo-Json) -ContentType "application/json" -TimeoutSec 300 | Out-Null; $k=0; while (-not (Test-Path $o) -and $k -lt 120) { Start-Sleep -Milliseconds 250; $k++ }; if (Test-Path $o) { Get-Content $o -Raw | ConvertFrom-Json } }
function Colocar($x, $y, $yaw) {
  $py = @"
import unreal, json
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
p = unreal.GameplayStatics.get_player_pawn(w, 0)
pc = unreal.GameplayStatics.get_player_controller(w, 0)
q = unreal.NavigationSystemV1.project_point_to_navigation(w, unreal.Vector($x, $y, 50), None, None, unreal.Vector(80, 80, 300))
z = q.z if q else 0
p.set_actor_location(unreal.Vector($x, $y, z), False, True)
p.set_actor_rotation(unreal.Rotator(0, 0, $yaw), True)
pc.set_control_rotation(unreal.Rotator(0, 0, $yaw))
open(r"$DIR/c536.json", "w").write(json.dumps({"z": z}))
"@
  Run-Py $py "c536.json" | Out-Null
}
$estado = @"
import unreal, json
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
p = unreal.GameplayStatics.get_player_pawn(w, 0)
L = p.get_actor_location()
cm = unreal.GameplayStatics.get_player_camera_manager(w, 0)
open(r"$DIR/e536.json", "w").write(json.dumps({"pos": [round(L.x), round(L.y), round(L.z)], "yaw_cam": round(cm.get_camera_rotation().yaw)}))
"@
function Caminar($vx, $vy, $seg) {
  Run-Py "import unreal`nw = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()`np = unreal.GameplayStatics.get_player_pawn(w, 0)`nunreal.JWEntradaVR.prueba_inyectar_continuo(p, 'Mover', unreal.Vector($vx, $vy, 0), True)`nopen(r'$DIR/m536.txt','w').write('{}')" "m536.txt" | Out-Null
  Start-Sleep $seg
  Run-Py "import unreal`nw = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()`np = unreal.GameplayStatics.get_player_pawn(w, 0)`nunreal.JWEntradaVR.prueba_inyectar_continuo(p, 'Mover', unreal.Vector(0, 0, 0), False)`nopen(r'$DIR/m536.txt','w').write('{}')" "m536.txt" | Out-Null
  Start-Sleep 1
  return (Run-Py $estado "e536.json")
}
$logStart = (Get-Item $LOG).Length
Run-Py "PHASE='convai_off'`nexec(open(r'$S/400_ue_test_locomocion_pie.py', encoding='utf-8-sig').read())" "test400_convai_off.json" | Out-Null
Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"start"}' -ContentType "application/json" -TimeoutSec 60 | Out-Null
$k = 0; do { Start-Sleep 1; $k++; $st = Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"status"}' -ContentType "application/json" } while (-not $st.pie_active -and $k -lt 60)
Start-Sleep 6
$res = [ordered]@{}
Colocar -400 9450 270; Start-Sleep 2; $res.reja_frontal_inicio = Run-Py $estado "e536.json"
$res.reja_frontal = Caminar 0 1 4
Colocar 79 8800 90; Start-Sleep 2
$res.entrada = Caminar 0 1 4
Colocar -500 9500 180; Start-Sleep 2
$res.reja_lateral = Caminar 0 1 3
Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"stop"}' -ContentType "application/json" -TimeoutSec 30 | Out-Null
Start-Sleep 5
$on = Run-Py "PHASE='convai_on'`nexec(open(r'$S/400_ue_test_locomocion_pie.py', encoding='utf-8-sig').read())" "test400_convai_on.json"
$fs = [IO.File]::Open($LOG, 'Open', 'Read', 'ReadWrite'); $fs.Seek($logStart, 'Begin') | Out-Null; $rd = New-Object IO.StreamReader($fs); $delta = $rd.ReadToEnd(); $rd.Close()
$res.errores = @($delta -split "`n" | Where-Object { $_ -match "Blueprint Runtime|Accessed None|\[Compiler\]|LogPython: Error" }).Count
$res.convai_on = (($on.flags | ForEach-Object { $_ -join ':' }) -join ', ')
$res | ConvertTo-Json -Depth 4
