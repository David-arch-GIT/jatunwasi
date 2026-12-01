# 641_esperar_transmision_y_probar.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2) - Fecha: 2026-12-01
# Proposito: que la usuaria pueda descansar. Por adb WiFi (el visor puede estar en su cargador de pared), espera a que
#   haya bateria suficiente (>= -BateriaMin, def. 45 %) y a que ella INICIE la transmision desde el celular (latido
#   'VrCastSessionTelemetry' de MetaCam). Entonces corre 640 en modo celular (APK DIAG4 sin requisito de seguimiento:
#   el visor puede quedar sobre la mesa) y deja el resultado en Saved/ClaudeBackups/640_bisect_*.txt.
#   Uso: powershell -ExecutionPolicy Bypass -File 641_esperar_transmision_y_probar.ps1 [-Ip 192.168.0.25] [-BateriaMin 45]
param([string]$Ip = "192.168.0.25", [int]$BateriaMin = 45, [int]$Segundos = 150)
$D = "C:\Users\Mi PC\Desktop\JatunWasi_Proyectar_en_TV"; $A = "$D\adb.exe"
$B = "C:\UnrealProjects\JatunWasiNawpakay\Saved\ClaudeBackups"; $OUT = "$B\641_espera_$(Get-Date -Format MMdd_HHmm).txt"
function Log($s) { $l = "{0} {1}" -f (Get-Date -Format HH:mm:ss), $s; Write-Host $l; $l | Add-Content $OUT -Encoding utf8 }
Log "==== 641 esperando el visor (USB o WiFi $Ip), bateria >= $BateriaMin % y la transmision del celular"
$n = 0
while ($true) {
    $n++
    # preferir el cable USB (serie del visor); si no esta, adb por WiFi
    $lista = (& $A devices) | Out-String
    $usb = [regex]::Match($lista, '(?m)^(1WMH\w+)\s+device').Groups[1].Value
    if ($usb) { $env:ANDROID_SERIAL = $usb } else { $env:ANDROID_SERIAL = "${Ip}:5555" }
    $est = ((& $A get-state) 2>&1 | Out-String).Trim()
    if ($est -ne "device") { if (-not $usb) { & $A connect "${Ip}:5555" | Out-Null }; Start-Sleep 20; if ($n % 15 -eq 1) { Log "visor no conectado (ni USB ni WiFi) -> sigo esperando" }; continue }
    if ($n % 15 -eq 1) { & $A shell am broadcast -a com.oculus.vrpowermanager.prox_close | Out-Null; & $A shell settings put system screen_off_timeout 7200000 | Out-Null }   # que no se duerma sobre la mesa
    $b = (& $A shell dumpsys battery) | Out-String
    $bat = [int][regex]::Match($b, 'level: (\d+)').Groups[1].Value; $tmp = [int][regex]::Match($b, 'temperature: (\d+)').Groups[1].Value / 10
    $cast = @((& $A logcat -d -v time -t 800) | Select-String 'VrCastSessionTelemetry').Count
    if ($n % 15 -eq 1) { Log "bateria $bat % | $tmp C | transmision: $(if ($cast) { 'SI' } else { 'no' })" }
    if ($bat -ge $BateriaMin -and $tmp -lt 42 -and $cast) { Log "condiciones OK -> empiezo el bisect con la transmision real"; break }
    Start-Sleep 20
}
& powershell -ExecutionPolicy Bypass -File "C:\UnrealProjects\JatunWasiNawpakay\Scripts_Tesis\640_visor_bisect_auto.ps1" -Segundos $Segundos -Disparador celular
Log "==== 641 termino (ver 640_bisect_*.txt)"
