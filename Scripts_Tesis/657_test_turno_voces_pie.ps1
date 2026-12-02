# 657_test_turno_voces_pie.ps1
# Proyecto: Jatun Wasi (tesis VR Quest 2) - Fecha: 2026-12-02
# Proposito: prueba PIE del turno de voces. Convai APAGADO (400) durante la prueba y re-encendido al final.
#   A = RELATO_convento (22 s) y 1 s despues B = RELATO_templo (30 s): durante A, B debe estar EN PAUSA; al terminar A,
#   B debe sonar. Salida 657_resumen.json + errores del log.
$S = "C:/UnrealProjects/JatunWasiNawpakay/Scripts_Tesis"
$D = "C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups"
$API = "http://localhost:8090/api/editor"
$LOG = "C:/UnrealProjects/JatunWasiNawpakay/Saved/Logs/JatunWasiNawpakay.log"
$all = [ordered]@{}
function Invoke-Py($file, $pre, $outName, $key) {
    $o = "$D/$outName"; if (Test-Path $o) { Remove-Item $o }
    $code = $pre + "`nexec(open(r'$S/$file', encoding='utf-8-sig').read())"
    Invoke-RestMethod -Uri "$API/execute_script" -Method Post -Body (@{script=$code} | ConvertTo-Json) -ContentType "application/json" -TimeoutSec 300 | Out-Null
    $k = 0; while (-not (Test-Path $o) -and $k -lt 240) { Start-Sleep -Milliseconds 500; $k++ }
    $all[$key] = if (Test-Path $o) { Get-Content $o -Raw | ConvertFrom-Json } else { "sin salida" }
}
$logStart = (Get-Item $LOG).Length
Invoke-Py "400_ue_test_locomocion_pie.py" "PHASE='convai_off'" "test400_convai_off.json" "convai_off"
Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"start"}' -ContentType "application/json" -TimeoutSec 60 | Out-Null
$k = 0; do { Start-Sleep 1; $k++; $st = Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"status"}' -ContentType "application/json" } while (-not $st.pie_active -and $k -lt 60)
Start-Sleep 70   # deja pasar la bienvenida de Adela (55.6 s) para empezar con las voces en silencio
Invoke-Py "657_ue_test_turno_voces_pie.py" "PHASE='leer'" "657_leer.json" "antes"
Invoke-Py "657_ue_test_turno_voces_pie.py" "PHASE='iniciar_A'" "657_iniciar_A.json" "A"
Start-Sleep 1
Invoke-Py "657_ue_test_turno_voces_pie.py" "PHASE='iniciar_B'" "657_iniciar_B.json" "B"
Start-Sleep 2
Invoke-Py "657_ue_test_turno_voces_pie.py" "PHASE='leer'" "657_leer.json" "a_los_3s"
Start-Sleep 12
Invoke-Py "657_ue_test_turno_voces_pie.py" "PHASE='leer'" "657_leer.json" "a_los_15s"
Start-Sleep 12
Invoke-Py "657_ue_test_turno_voces_pie.py" "PHASE='leer'" "657_leer.json" "a_los_27s"
Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"stop"}' -ContentType "application/json" -TimeoutSec 30 | Out-Null
Start-Sleep 5
Invoke-Py "400_ue_test_locomocion_pie.py" "PHASE='convai_on'" "test400_convai_on.json" "convai_on"
$fs = [IO.File]::Open($LOG, 'Open', 'Read', 'ReadWrite'); $fs.Seek($logStart, 'Begin') | Out-Null
$rd = New-Object IO.StreamReader($fs); $delta = $rd.ReadToEnd(); $rd.Close()
$all["log_errores"] = @($delta -split "`n" | Where-Object { $_ -match "Error|Accessed None|Blueprint Runtime|Ensure|Assertion" -and $_ -notmatch "LogPython|execute_script|ProjectSetupTool" } | Select-Object -First 30)
$all | ConvertTo-Json -Depth 8 -Compress | Set-Content "$D/657_resumen.json" -Encoding utf8
"OK"
