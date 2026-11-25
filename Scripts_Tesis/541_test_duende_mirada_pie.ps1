# 541_test_duende_mirada_pie.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-25
# Proposito: prueba PIE (Convai APAGADO via 400): el Duende pasea (539) y, cuando el visitante lo MIRA
#   desde el sendero a la Hacienda (sobre NavMesh, como 436), hace su acercamiento (Activado) con el paseo
#   en pausa; al terminar (14 s) el componente reancla actor/malla y retoma el paseo sin saltos.
$S = "C:/UnrealProjects/JatunWasiNawpakay/Scripts_Tesis"; $DIR = "C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups"
$API = "http://localhost:8090/api/editor"; $LOG = "C:/UnrealProjects/JatunWasiNawpakay/Saved/Logs/JatunWasiNawpakay.log"
function Run-Py($code, $out) { $o = "$DIR/$out"; if (Test-Path $o) { Remove-Item $o }; Invoke-RestMethod -Uri "$API/execute_script" -Method Post -Body (@{script=$code} | ConvertTo-Json) -ContentType "application/json" -TimeoutSec 300 | Out-Null; $k=0; while (-not (Test-Path $o) -and $k -lt 120) { Start-Sleep -Milliseconds 250; $k++ }; if (Test-Path $o) { Get-Content $o -Raw | ConvertFrom-Json } }
$mirar = @"
import unreal, json, math
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
p = unreal.GameplayStatics.get_player_pawn(w, 0)
pc = unreal.GameplayStatics.get_player_controller(w, 0)
d = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_actor_label() == 'Cria_Duende'][0]
KL = d.get_actor_location()
nav = unreal.NavigationSystemV1.project_point_to_navigation(w, unreal.Vector(-4600, 150, 20), None, None, unreal.Vector(300, 300, 300))
q = nav[0] if isinstance(nav, tuple) else nav
if q is None: q = unreal.Vector(-4600, 150, 20)
p.set_actor_location(q, False, True)
cam = unreal.Vector(q.x, q.y, q.z + 150)
dv = unreal.Vector(KL.x - cam.x, KL.y - cam.y, KL.z + 60 - cam.z)
yaw = math.degrees(math.atan2(dv.y, dv.x)) + (0 if MIRAR else 180)
pitch = math.degrees(math.atan2(dv.z, math.hypot(dv.x, dv.y))) if MIRAR else 0
p.set_actor_rotation(unreal.Rotator(0, 0, yaw), True)
pc.set_control_rotation(unreal.Rotator(0, pitch, yaw))
open(r'$DIR/m541.json','w').write(json.dumps({'pawn': [round(q.x), round(q.y), round(q.z)], 'yaw': round(yaw)}))
"@
$leer = @"
import unreal, json
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
d = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_actor_label() == 'Cria_Duende'][0]
c = d.get_components_by_class(unreal.JWPaseoCriatura)[0]
m = d.get_components_by_class(unreal.SkeletalMeshComponent)[0]
ML = m.get_world_location(); MR = m.get_world_rotation()
cm = unreal.GameplayStatics.get_player_camera_manager(w, 0); CL = cm.get_camera_location()
open(r'$DIR/l541.json','w').write(json.dumps({'t': round(unreal.GameplayStatics.get_time_seconds(w), 1), 'e': c.estado(), 'act': d.get_editor_property('Activado'), 'mt': round(d.get_editor_property('MiradaT'), 1), 'malla': [round(ML.x), round(ML.y), round(ML.z), round(MR.yaw)], 'cam': [round(CL.x), round(CL.y), round(CL.z)]}))
"@
$logStart = (Get-Item $LOG).Length
Run-Py "PHASE='convai_off'`nexec(open(r'$S/400_ue_test_locomocion_pie.py', encoding='utf-8-sig').read())" "test400_convai_off.json" | Out-Null
Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"start"}' -ContentType "application/json" -TimeoutSec 60 | Out-Null
$k = 0; do { Start-Sleep 1; $k++; $st = Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"status"}' -ContentType "application/json" } while (-not $st.pie_active -and $k -lt 60)
Start-Sleep 6
$M = New-Object System.Collections.ArrayList
$R = [ordered]@{}
$R.mirar = Run-Py ("MIRAR=True`n" + $mirar) "m541.json"
for ($i = 0; $i -lt 14; $i++) { [void]$M.Add((Run-Py $leer "l541.json")); Start-Sleep -Milliseconds 800 }
$R.no_mirar = Run-Py ("MIRAR=False`n" + $mirar) "m541.json"
for ($i = 0; $i -lt 34; $i++) { [void]$M.Add((Run-Py $leer "l541.json")); Start-Sleep -Milliseconds 800 }
Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"stop"}' -ContentType "application/json" -TimeoutSec 30 | Out-Null
Start-Sleep 5
$on = Run-Py "PHASE='convai_on'`nexec(open(r'$S/400_ue_test_locomocion_pie.py', encoding='utf-8-sig').read())" "test400_convai_on.json"
$fs = [IO.File]::Open($LOG, 'Open', 'Read', 'ReadWrite'); $fs.Seek($logStart, 'Begin') | Out-Null; $rd = New-Object IO.StreamReader($fs); $delta = $rd.ReadToEnd(); $rd.Close()
$R | ConvertTo-Json -Compress
$M | ForEach-Object { "$($_.t) | act=$($_.act) mt=$($_.mt) | malla=$($_.malla -join ',') | $($_.e) | cam=$($_.cam -join ',')" }
"errores: " + (@($delta -split "`n" | Where-Object { $_ -match "Blueprint Runtime|Accessed None|\[Compiler\]|LogPython: Error" }).Count)
"convai_on: " + (($on.flags | ForEach-Object { $_ -join ':' }) -join ', ')
