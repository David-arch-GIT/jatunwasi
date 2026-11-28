# 622_test_cierre_tras_cambios_pie.ps1
# (copia de 563, caso A) 2026-11-28: verifica en PIE que el cierre del salon / creditos sigue funcionando tras cambiar
# el MPC estatico crudo de UJWGuiaComponent::ComprobarCierre por un puntero debil. Convai APAGADO via 400.
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: prueba PIE (Convai APAGADO via 400) del cierre adaptable (562):
#   A) visitante que NO conversa: cierre ~20 s despues de la ultima voz (minimo 40 s) y creditos 3.5 s despues.
#   B) visitante que conversa (microfono abierto con el agarre, inyectado): tiempos acortados en la instancia
#      con los tiempos reales: campanas a 1:45, no cierra mientras habla (hasta 2:00+20), al soltar cierra.
$S = "C:/UnrealProjects/JatunWasiNawpakay/Scripts_Tesis"; $DIR = "C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups"
$API = "http://localhost:8090/api/editor"; $LOG = "C:/UnrealProjects/JatunWasiNawpakay/Saved/Logs/JatunWasiNawpakay.log"
function Run-Py($code, $out) { $o = "$DIR/$out"; if (Test-Path $o) { Remove-Item $o }; Invoke-RestMethod -Uri "$API/execute_script" -Method Post -Body (@{script=$code} | ConvertTo-Json) -ContentType "application/json" -TimeoutSec 300 | Out-Null; $k=0; while (-not (Test-Path $o) -and $k -lt 120) { Start-Sleep -Milliseconds 250; $k++ }; if (Test-Path $o) { Get-Content $o -Raw | ConvertFrom-Json } }
$leer = @"
import unreal, json
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
g = [c for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) for c in a.get_components_by_class(unreal.JWGuiaComponent)]
p = unreal.GameplayStatics.get_player_pawn(w, 0)
vis = {c.get_name()[:13]: c.is_visible() for c in p.get_components_by_class(unreal.SceneComponent) if c.get_name().startswith(('FadeFinal', 'CreditosFinal'))}
mic = [c.get_editor_property('mute') for c in p.get_components_by_class(unreal.ActorComponent) if c.get_class().get_name() == 'ConvaiPlayerComponent']
open(r'$DIR/l563.json','w').write(json.dumps({'t': round(unreal.GameplayStatics.get_time_seconds(w),1), 'e': g[0].estado_cierre() if g else None, 'vis': vis, 'mute': mic}))
"@
$corto = @"
import unreal, json
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    for c in a.get_components_by_class(unreal.JWGuiaComponent):
        c.set_editor_property('CierreMinimo', 10.0); c.set_editor_property('CierreSilencio', 6.0); c.set_editor_property('CierreAviso', 15.0); c.set_editor_property('CierreMaximo', 25.0)
open(r'$DIR/c563.json','w').write(json.dumps({'ok': True}))
"@
function Grip($accion) { Run-Py "PHASE='$accion'`nexec(open(r'$S/538_ue_test_controles_panel.py', encoding='utf-8-sig').read())" "test538_$accion.json" | Out-Null }
function Sesion($caso) {
  Run-Py "PHASE='convai_off'`nexec(open(r'$S/400_ue_test_locomocion_pie.py', encoding='utf-8-sig').read())" "test400_convai_off.json" | Out-Null
  Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"start"}' -ContentType "application/json" -TimeoutSec 60 | Out-Null
  $k = 0; do { Start-Sleep 1; $k++; $st = Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"status"}' -ContentType "application/json" } while (-not $st.pie_active -and $k -lt 60)
  Start-Sleep 6
  # (los tiempos acortados no se aplican en PIE: B usa los tiempos reales 40/20/105/120)
  Run-Py "PHASE='entrar'`nexec(open(r'$S/449_ue_test_final_pie.py', encoding='utf-8-sig').read())" "test449_entrar.json" | Out-Null
  $M = New-Object System.Collections.ArrayList
  if ($caso -eq 'A') { for ($i = 0; $i -lt 26; $i++) { Start-Sleep 2; [void]$M.Add((Run-Py $leer "l563.json")) } }
  else {
    Start-Sleep 2; Grip "agarre_pres"
    for ($i = 0; $i -lt 62; $i++) { Start-Sleep 2; [void]$M.Add((Run-Py $leer "l563.json")) }
    Grip "agarre_solt"
    for ($i = 0; $i -lt 6; $i++) { Start-Sleep 2; [void]$M.Add((Run-Py $leer "l563.json")) }
  }
  Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"stop"}' -ContentType "application/json" -TimeoutSec 30 | Out-Null
  Start-Sleep 5
  Run-Py "PHASE='convai_on'`nexec(open(r'$S/400_ue_test_locomocion_pie.py', encoding='utf-8-sig').read())" "test400_convai_on.json" | Out-Null
  "===== CASO $caso"
  $M | ForEach-Object { "$($_.t) | $($_.e) | fade=$($_.vis.FadeFinal_GEN_) cred=$($_.vis.CreditosFinal) mute=$($_.mute -join ',')" }
}
$logStart = (Get-Item $LOG).Length
# Sesion 'A'  (verificada: cierre a los 40 s)
Sesion 'A'
$fs = [IO.File]::Open($LOG, 'Open', 'Read', 'ReadWrite'); $fs.Seek($logStart, 'Begin') | Out-Null; $rd = New-Object IO.StreamReader($fs); $delta = $rd.ReadToEnd(); $rd.Close()
$delta -split "`n" | Where-Object { $_ -match "JWGuia: (cierre|campanas|album)" } | ForEach-Object { $_.Substring([Math]::Max(0, $_.IndexOf('JWGuia'))) }
"errores juego: " + (@($delta -split "`n" | Where-Object { $_ -match "Blueprint Runtime|Accessed None" }).Count)

