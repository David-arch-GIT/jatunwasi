# 538_test_controles_panel_pie.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-25
# Proposito: orquesta la prueba PIE de todos los controles del panel v3 (538_ue_test_controles_panel.py y
#   501 para mover / boton A / moneda). Convai APAGADO durante la prueba (400) y ENCENDIDO al final.
$S = "C:/UnrealProjects/JatunWasiNawpakay/Scripts_Tesis"; $DIR = "C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups"
$API = "http://localhost:8090/api/editor"; $LOG = "C:/UnrealProjects/JatunWasiNawpakay/Saved/Logs/JatunWasiNawpakay.log"
function Run-Py($code, $out) { $o = "$DIR/$out"; if (Test-Path $o) { Remove-Item $o }; Invoke-RestMethod -Uri "$API/execute_script" -Method Post -Body (@{script=$code} | ConvertTo-Json) -ContentType "application/json" -TimeoutSec 300 | Out-Null; $k=0; while (-not (Test-Path $o) -and $k -lt 120) { Start-Sleep -Milliseconds 250; $k++ }; if (Test-Path $o) { Get-Content $o -Raw | ConvertFrom-Json } }
function T538($ph) { Run-Py "PHASE='$ph'`nexec(open(r'$S/538_ue_test_controles_panel.py', encoding='utf-8-sig').read())" "test538_$ph.json" }
function T501($ph, $vx=0, $vy=0) { Run-Py "PHASE='$ph'`nVX=$vx`nVY=$vy`nexec(open(r'$S/501_ue_test_entrada_inyectada_pie.py', encoding='utf-8-sig').read())" "test501_$ph.json" }
function Captura($nombre) { try { $r = Invoke-RestMethod -Uri "$API/capture_viewport" -Method Post -Body '{}' -ContentType "application/json" -TimeoutSec 60; [IO.File]::WriteAllBytes("$DIR/$nombre", [Convert]::FromBase64String($r.image_base64)) } catch {} }
$logStart = (Get-Item $LOG).Length
Run-Py "PHASE='convai_off'`nexec(open(r'$S/400_ue_test_locomocion_pie.py', encoding='utf-8-sig').read())" "test400_convai_off.json" | Out-Null
Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"start"}' -ContentType "application/json" -TimeoutSec 60 | Out-Null
$k = 0; do { Start-Sleep 1; $k++; $st = Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"status"}' -ContentType "application/json" } while (-not $st.pie_active -and $k -lt 60)
Start-Sleep 8
$R = [ordered]@{}
$R.inicio = T538 "leer"
# GIRAR (palanca izquierda)
T538 "girar" | Out-Null; Start-Sleep 1; $R.girar = T538 "leer"
# MOVERTE (palanca derecha)
$a = $R.girar.pawn; T501 "mover_cont" 0 1 | Out-Null; Start-Sleep 2; T501 "mover_stop" | Out-Null; Start-Sleep 1; $b = (T538 "leer").pawn
$R.mover_cm = [math]::Round([math]::Sqrt([math]::Pow($b[0]-$a[0],2)+[math]::Pow($b[1]-$a[1],2)))
# SONIDO AMBIENTE (boton A) x2
$R.a_1 = (T501 "boton_a_vec").AmbienteApagado; Start-Sleep 1; $R.a_1 = (T538 "leer").AmbienteApagado
T501 "boton_a_vec" | Out-Null; Start-Sleep 1; $R.a_2 = (T538 "leer").AmbienteApagado
# HABLAR CON ADELA (agarre derecho) -> microfono abierto mientras se mantiene
$R.mic_antes = (T538 "leer").mic_mute
T538 "agarre_pres" | Out-Null; Start-Sleep 0.5; $R.mic_agarre = (T538 "leer").mic_mute
T538 "agarre_solt" | Out-Null; Start-Sleep 1; $R.mic_soltar = (T538 "leer").mic_mute
# MENU (boton B)
T538 "menu_toggle" | Out-Null; Start-Sleep 2
$R.menu_abierto = T538 "menu_leer"
$R.menu_apuntar = T538 "menu_apuntar"; Start-Sleep 1
Captura "cap538_menu.png"
$R.menu_centrar = T538 "menu_centrar"; Start-Sleep 1
T538 "menu_toggle" | Out-Null; Start-Sleep 2; $R.menu_cerrado = (T538 "leer").menus
# LANZAR MONEDA (gatillo derecho al pozo)
T501 "pozo_apuntar" | Out-Null; Start-Sleep 1; T501 "gatillo_vec" | Out-Null; Start-Sleep 0.3; $R.moneda = T501 "estado"; Start-Sleep 2; $R.moneda_despues = T501 "estado"
# REINICIAR desde el menu
T538 "menu_toggle" | Out-Null; Start-Sleep 2; $R.antes_reiniciar = T538 "leer"
T538 "menu_reiniciar" | Out-Null; Start-Sleep 10
$k=0; do { $d = T538 "leer"; Start-Sleep 1; $k++ } while (($null -eq $d) -and $k -lt 20); $R.tras_reiniciar = $d
Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"stop"}' -ContentType "application/json" -TimeoutSec 30 | Out-Null
Start-Sleep 5
$on = Run-Py "PHASE='convai_on'`nexec(open(r'$S/400_ue_test_locomocion_pie.py', encoding='utf-8-sig').read())" "test400_convai_on.json"
$fs = [IO.File]::Open($LOG, 'Open', 'Read', 'ReadWrite'); $fs.Seek($logStart, 'Begin') | Out-Null; $rd = New-Object IO.StreamReader($fs); $delta = $rd.ReadToEnd(); $rd.Close()
$R.errores = @($delta -split "`n" | Where-Object { $_ -match "Blueprint Runtime|Accessed None|\[Compiler\]|LogPython: Error|Script Stack" } | Select-Object -First 8)
$R.convai_on = (($on.flags | ForEach-Object { $_ -join ':' }) -join ', ')
$R | ConvertTo-Json -Depth 5
