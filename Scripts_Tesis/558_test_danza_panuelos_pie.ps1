# 558_test_danza_panuelos_pie.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: prueba PIE (Convai APAGADO via 400) de la danza de los panuelos (557): el visitante entra al
#   salon (449 "entrar", como el final real), se muestrea el estado de FINAL_DanzaPanuelos cada ~1.2 s
#   (activacion, posiciones, escala) y se capturan 2 vistas mirando la danza. Errores del log al final.
$S = "C:/UnrealProjects/JatunWasiNawpakay/Scripts_Tesis"; $DIR = "C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups"
$API = "http://localhost:8090/api/editor"; $LOG = "C:/UnrealProjects/JatunWasiNawpakay/Saved/Logs/JatunWasiNawpakay.log"
function Run-Py($code, $out) { $o = "$DIR/$out"; if (Test-Path $o) { Remove-Item $o }; Invoke-RestMethod -Uri "$API/execute_script" -Method Post -Body (@{script=$code} | ConvertTo-Json) -ContentType "application/json" -TimeoutSec 300 | Out-Null; $k=0; while (-not (Test-Path $o) -and $k -lt 120) { Start-Sleep -Milliseconds 250; $k++ }; if (Test-Path $o) { Get-Content $o -Raw | ConvertFrom-Json } }
$leer = @"
import unreal, json
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
d = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.JWDanzaPanuelos)]
cm = unreal.GameplayStatics.get_player_camera_manager(w, 0); C = cm.get_camera_location()
open(r'$DIR/l558.json','w').write(json.dumps({'t': round(unreal.GameplayStatics.get_time_seconds(w),1), 'n': len(d), 'e': d[0].estado() if d else None, 'cam': [round(C.x), round(C.y), round(C.z)]}))
"@
$mirar = @"
import unreal, json
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0); cm = unreal.GameplayStatics.get_player_camera_manager(w, 0)
d = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.JWDanzaPanuelos)[0]
L = d.get_actor_location(); tgt = unreal.Vector(L.x, L.y, L.z + 150)
pc.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(cm.get_camera_location(), tgt))
open(r'$DIR/m558.json','w').write(json.dumps({'ok': True}))
"@
function Captura($n) { try { $r = Invoke-RestMethod -Uri "$API/capture_viewport" -Method Post -Body '{}' -ContentType "application/json" -TimeoutSec 60; [IO.File]::WriteAllBytes("$DIR/$n", [Convert]::FromBase64String($r.image_base64)) } catch {} }
$logStart = (Get-Item $LOG).Length
Run-Py "PHASE='convai_off'`nexec(open(r'$S/400_ue_test_locomocion_pie.py', encoding='utf-8-sig').read())" "test400_convai_off.json" | Out-Null
Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"start"}' -ContentType "application/json" -TimeoutSec 60 | Out-Null
$k = 0; do { Start-Sleep 1; $k++; $st = Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"status"}' -ContentType "application/json" } while (-not $st.pie_active -and $k -lt 60)
Start-Sleep 6
$M = New-Object System.Collections.ArrayList
[void]$M.Add((Run-Py $leer "l558.json"))
Run-Py "PHASE='entrar'`nexec(open(r'$S/449_ue_test_final_pie.py', encoding='utf-8-sig').read())" "test449_entrar.json" | Out-Null
for ($i = 0; $i -lt 12; $i++) { Start-Sleep -Milliseconds 900; [void]$M.Add((Run-Py $leer "l558.json")) }
Run-Py $mirar "m558.json" | Out-Null; Start-Sleep 2; Captura "cap558_danza1.png"; Start-Sleep 3; Run-Py $mirar "m558.json" | Out-Null; Start-Sleep 1; Captura "cap558_danza2.png"
[void]$M.Add((Run-Py $leer "l558.json"))
Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"stop"}' -ContentType "application/json" -TimeoutSec 30 | Out-Null
Start-Sleep 5
$on = Run-Py "PHASE='convai_on'`nexec(open(r'$S/400_ue_test_locomocion_pie.py', encoding='utf-8-sig').read())" "test400_convai_on.json"
$fs = [IO.File]::Open($LOG, 'Open', 'Read', 'ReadWrite'); $fs.Seek($logStart, 'Begin') | Out-Null; $rd = New-Object IO.StreamReader($fs); $delta = $rd.ReadToEnd(); $rd.Close()
$M | ForEach-Object { "$($_.t) | $($_.e) | cam=$($_.cam -join ',')" }
"errores juego: " + (@($delta -split "`n" | Where-Object { $_ -match "Blueprint Runtime|Accessed None" }).Count)
"convai_on: " + (($on.flags | ForEach-Object { $_ -join ':' }) -join ', ')
