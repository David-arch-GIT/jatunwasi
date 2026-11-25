# 540_test_duende_pasea_pie.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-25
# Proposito: prueba PIE (Convai APAGADO via 400) del paseo del Duende (539 / UJWPaseoCriatura):
#   1) visitante a 15 m SIN mirarlo: muestreo 45 s (posicion, animacion, caminando/reposo, altura del suelo)
#   2) el visitante lo mira: acercamiento del Blueprint (Activado) -> el paseo se pausa; tras 14 s retoma
#   3) Karisiri y Condenado deben seguir quietos (sin paseo). Errores del log.
$S = "C:/UnrealProjects/JatunWasiNawpakay/Scripts_Tesis"; $DIR = "C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups"
$API = "http://localhost:8090/api/editor"; $LOG = "C:/UnrealProjects/JatunWasiNawpakay/Saved/Logs/JatunWasiNawpakay.log"
function Run-Py($code, $out) { $o = "$DIR/$out"; if (Test-Path $o) { Remove-Item $o }; Invoke-RestMethod -Uri "$API/execute_script" -Method Post -Body (@{script=$code} | ConvertTo-Json) -ContentType "application/json" -TimeoutSec 300 | Out-Null; $k=0; while (-not (Test-Path $o) -and $k -lt 120) { Start-Sleep -Milliseconds 250; $k++ }; if (Test-Path $o) { Get-Content $o -Raw | ConvertFrom-Json } }
$colocar = @"
import unreal, json
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
p = unreal.GameplayStatics.get_player_pawn(w, 0)
pc = unreal.GameplayStatics.get_player_controller(w, 0)
d = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_actor_label() == 'Cria_Duende'][0]
L = d.get_actor_location()
p.set_actor_location(unreal.Vector(L.x + 1000, L.y, L.z + 60), False, True)
p.set_actor_rotation(unreal.Rotator(0, 0, YAW), True)
pc.set_control_rotation(unreal.Rotator(0, 0, YAW))
if YAW == 180:
    cm = unreal.GameplayStatics.get_player_camera_manager(w, 0)
    pc.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(cm.get_camera_location(), d.get_actor_location() + unreal.Vector(0, 0, 60)))
open(r'$DIR/c540.json','w').write(json.dumps({'ok': True}))
"@
$leer = @"
import unreal, json
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
r = {'t': round(unreal.GameplayStatics.get_time_seconds(w), 1)}
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    n = a.get_actor_label()
    if n.startswith('Cria_'):
        c = a.get_components_by_class(unreal.JWPaseoCriatura)
        m = a.get_components_by_class(unreal.SkeletalMeshComponent)[0].get_world_location()
        r[n] = {'estado': c[0].estado() if c else None, 'malla': [round(m.x), round(m.y), round(m.z)], 'act': a.get_editor_property('Activado'), 'mt': round(a.get_editor_property('MiradaT'), 1)}
cm = unreal.GameplayStatics.get_player_camera_manager(w, 0)
r['cam'] = [round(cm.get_camera_location().x), round(cm.get_camera_location().y), round(cm.get_camera_location().z), round(cm.get_camera_rotation().yaw), round(cm.get_camera_rotation().pitch)]
open(r'$DIR/l540.json','w').write(json.dumps(r))
"@
$logStart = (Get-Item $LOG).Length
Run-Py "PHASE='convai_off'`nexec(open(r'$S/400_ue_test_locomocion_pie.py', encoding='utf-8-sig').read())" "test400_convai_off.json" | Out-Null
Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"start"}' -ContentType "application/json" -TimeoutSec 60 | Out-Null
$k = 0; do { Start-Sleep 1; $k++; $st = Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"status"}' -ContentType "application/json" } while (-not $st.pie_active -and $k -lt 60)
Start-Sleep 6
Run-Py ("YAW=0`n" + $colocar) "c540.json" | Out-Null
$M = New-Object System.Collections.ArrayList
for ($i = 0; $i -lt 12; $i++) { $l = Run-Py $leer "l540.json"; [void]$M.Add($l); Start-Sleep -Milliseconds 700 }
# mirar al duende (yaw 180 = hacia -X) para disparar el acercamiento
Run-Py ("YAW=180`n" + $colocar) "c540.json" | Out-Null
for ($i = 0; $i -lt 30; $i++) { $l = Run-Py $leer "l540.json"; [void]$M.Add($l); Start-Sleep -Milliseconds 700 }
Run-Py ("YAW=0`n" + $colocar) "c540.json" | Out-Null
for ($i = 0; $i -lt 25; $i++) { $l = Run-Py $leer "l540.json"; [void]$M.Add($l); Start-Sleep -Milliseconds 700 }
Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"stop"}' -ContentType "application/json" -TimeoutSec 30 | Out-Null
Start-Sleep 5
$on = Run-Py "PHASE='convai_on'`nexec(open(r'$S/400_ue_test_locomocion_pie.py', encoding='utf-8-sig').read())" "test400_convai_on.json"
$fs = [IO.File]::Open($LOG, 'Open', 'Read', 'ReadWrite'); $fs.Seek($logStart, 'Begin') | Out-Null; $rd = New-Object IO.StreamReader($fs); $delta = $rd.ReadToEnd(); $rd.Close()
$M | ConvertTo-Json -Depth 5 | Set-Content "$DIR/test540_muestras.json" -Encoding utf8
"--- Duende (t | estado)"
$M | ForEach-Object { "$($_.t) | $($_.Cria_Duende.estado) | act=$($_.Cria_Duende.act) mt=$($_.Cria_Duende.mt) malla=$($_.Cria_Duende.malla -join ",") cam=$($_.cam -join ",")" }
"--- Karisiri/Condenado al inicio y al final"
$M[0].Cria_Karisiri.malla -join ','; $M[-1].Cria_Karisiri.malla -join ','; $M[0].Cria_Condenado.malla -join ','; $M[-1].Cria_Condenado.malla -join ','
"errores: " + (@($delta -split "`n" | Where-Object { $_ -match "Blueprint Runtime|Accessed None|\[Compiler\]|LogPython: Error" }).Count)
"convai_on: " + (($on.flags | ForEach-Object { $_ -join ':' }) -join ', ')
