# 645_visor_probar_guardian_app.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2) - Fecha: 2026-12-02
# Proposito: probar en el visor las 2 funciones que ahora viven DENTRO del APK (JWGuardianApp_UPL.xml +
#   JWRendimientoXRModule.cpp) y que antes ponia la PC por adb (se perdian al reiniciar el visor):
#   A) "no dormirse al quitarlo": la app envia com.oculus.vrpowermanager.prox_close al abrirse/reanudarse.
#      Prueba: se restaura el sensor normal (automation_disable), se abre la app con el visor sobre la mesa (sensor "lejos")
#      y se comprueba que el visor sigue DESPIERTO y la app dibujando 60 s despues.
#   B) guardian dentro del APK: con APK Development, jw.SimularCongelamiento 45 bloquea el juego; se espera que la app se
#      reinicie sola (proceso nuevo) y vuelva a dibujar.
#   Uso: powershell -ExecutionPolicy Bypass -File 645_visor_probar_guardian_app.ps1 [-Serie 192.168.0.25:5555]
param([string]$Serie = "")
$A = "C:\Users\Mi PC\Desktop\JatunWasi_Proyectar_en_TV\adb.exe"
$PK = "com.jatunwasi.nawpaqay"; $ACT = "$PK/com.epicgames.unreal.GameActivity"
$OUT = "C:\UnrealProjects\JatunWasiNawpakay\Saved\ClaudeBackups\645_guardian_app_resultados.txt"
function Log($s) { $l = "{0} {1}" -f (Get-Date -Format HH:mm:ss), $s; Write-Host $l; [IO.File]::AppendAllText($OUT, "$l`r`n") }
if ($Serie) { $env:ANDROID_SERIAL = $Serie } else {
    $lista = (& $A devices) | Out-String
    $usb = [regex]::Match($lista, '(?m)^(1WMH\w+)\s+device').Groups[1].Value
    if ($usb) { $env:ANDROID_SERIAL = $usb } else { $env:ANDROID_SERIAL = "192.168.0.25:5555"; & $A connect 192.168.0.25:5555 | Out-Null }
}
function AppPid() { return (((& $A shell pidof $PK) | Out-String).Trim() -split " ")[0] }
function Despierto() { return @((& $A shell dumpsys power) | Select-String 'mWakefulness=Awake').Count -gt 0 }
function Dibuja($p) { if (-not $p) { return $false }; return @((& $A logcat -d -v time -s VrApi:I -t 400) | Select-String "FPS=" | Where-Object { $_.Line -match "\(\s*$p\)" }).Count -gt 0 }
Log "==== 645 prueba del guardian y no-dormir DENTRO del APK (serie $env:ANDROID_SERIAL)"
& $A shell "touch /data/local/tmp/jw_guardian.stop" | Out-Null   # que el guardian de la PC (621) no interfiera
Start-Sleep 12

# ---- A) no dormirse al quitarlo ----
& $A shell am force-stop $PK | Out-Null
& $A shell am broadcast -a com.oculus.vrpowermanager.automation_disable | Out-Null   # sensor de proximidad normal
Log "A) sensor de proximidad restaurado (automation_disable); visor sobre la mesa -> deberia dormirse solo"
Start-Sleep 25
$dormido = -not (Despierto)
Log "A) sin la app, 25 s despues: visor $(if ($dormido) { 'DORMIDO (control OK)' } else { 'despierto (el sensor quiza ve algo; control no concluyente)' })"
& $A shell input keyevent KEYCODE_WAKEUP | Out-Null; Start-Sleep 2
& $A logcat -c
& $A shell am start -n $ACT | Out-Null
Start-Sleep 8
$prox = @((& $A logcat -d -v time) | Select-String 'JWGuardian.*prox_close').Count
Log "A) app abierta; linea 'pedido al visor: no dormirse' en el log: $prox"
Start-Sleep 60
$p = AppPid; $d = Despierto; $dib = Dibuja $p
Log ("A) 68 s despues de abrir la app (visor sobre la mesa): visor {0}, app {1}" -f $(if ($d) { 'DESPIERTO' } else { 'DORMIDO' }), $(if ($dib) { "dibujando (pid $p)" } else { "SIN dibujar (pid $p)" }))
$okA = $d -and $dib

# ---- B) guardian dentro del APK ----
$p1 = AppPid
& $A logcat -c
& $A shell "am broadcast -a android.intent.action.RUN -e cmd 'jw.SimularCongelamiento 45'" | Out-Null
Log "B) congelamiento simulado de 45 s en el pid $p1; el guardian de la app debe reiniciarla a los ~25 s"
$okB = $false
for ($k = 0; $k -lt 24 -and -not $okB; $k++) {
    Start-Sleep 5
    $p2 = AppPid
    if ($p2 -and $p2 -ne $p1 -and (Dibuja $p2)) { $okB = $true }
}
$lg = (& $A logcat -d -v time) | Select-String 'JW guardian|JWGuardian'
$lg | Select-Object -First 6 | ForEach-Object { Log ("   " + $_.Line.Substring(0, [Math]::Min(170, $_.Line.Length))) }
Log ("B) resultado: {0} (pid antes {1}, ahora {2})" -f $(if ($okB) { 'REINICIADA SOLA Y DIBUJANDO' } else { 'NO se reinicio' }), $p1, (AppPid))
Log ("==== 645 RESUMEN: no-dormir {0} | guardian {1}" -f $(if ($okA) { 'OK' } else { 'FALLO' }), $(if ($okB) { 'OK' } else { 'FALLO' }))
