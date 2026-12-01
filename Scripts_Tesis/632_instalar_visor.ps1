# 632_instalar_visor.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2) - Fecha: 2026-12-01
# Proposito: instalacion a prueba de errores para la defensa (lo llaman los .bat del Escritorio):
#   1) espera el visor por USB y muestra la bateria (aviso si < 40 %);
#   2) instala el APK; si el visor tiene una version con OTRA firma o un problema de version (p. ej. la del canal Alfa
#      de la Store, de agosto), la desinstala y vuelve a instalar la correcta;
#   3) VERIFICA que el APK instalado es identico al correcto (MD5) -> "VERSION CORRECTA INSTALADA";
#   4) ajustes anti-cuelgue (72 Hz, no dormirse al quitarlo, pantalla 2 h) y GUARDIAN 621 (verifica que corre);
#   5) abre la app.
#   Uso: powershell -ExecutionPolicy Bypass -File 632_instalar_visor.ps1 -Apk <ruta.apk> [-Adb <ruta adb>]
param([Parameter(Mandatory = $true)][string]$Apk, [string]$Adb = "C:\Users\Mi PC\Desktop\JatunWasi_Proyectar_en_TV\adb.exe",
      [string]$Guardian = "C:\UnrealProjects\JatunWasiNawpakay\Scripts_Tesis\621_visor_guardian_app.sh")
$PK = "com.jatunwasi.nawpaqay"
function Paso($t) { Write-Host ""; Write-Host "== $t" -ForegroundColor Cyan }
function Bien($t) { Write-Host "   OK: $t" -ForegroundColor Green }
function Mal($t) { Write-Host "   PROBLEMA: $t" -ForegroundColor Red }
if (-not (Test-Path $Apk)) { Mal "no existe el APK $Apk"; exit 2 }

Paso "Esperando el visor por USB (encendido, desbloqueado, 'Permitir depuracion USB' aceptado)"
& $Adb wait-for-device
$bat = [regex]::Match(((& $Adb shell dumpsys battery) | Out-String), 'level: (\d+)').Groups[1].Value
if ($bat -and [int]$bat -lt 40) { Mal "bateria $bat % -> carga el visor con el cargador de pared antes de presentar" } else { Bien "bateria $bat %" }

Paso "Instalando JatunWasi (1-2 minutos)"
& $Adb shell am force-stop $PK | Out-Null
$r = (& $Adb install -r "$Apk" 2>&1 | Out-String)
if ($r -notmatch 'Success') {
    Write-Host "   la instalacion directa no se pudo: $(($r -split "`n" | Where-Object { $_ -match 'INSTALL_|Failure|error' } | Select-Object -First 1))"
    Write-Host "   (normal si el visor tenia otra version, p. ej. la del canal Alfa) -> se quita la anterior y se instala la correcta"
    & $Adb uninstall $PK | Out-Null
    $r = (& $Adb install "$Apk" 2>&1 | Out-String)
}
if ($r -match 'Success') { Bien "app instalada" } else { Mal "no se pudo instalar: $r"; exit 1 }

Paso "Verificando que es EXACTAMENTE la version correcta"
$local = (Get-FileHash $Apk -Algorithm MD5).Hash.ToLower()
$ruta = ((& $Adb shell pm path $PK) | Out-String).Trim() -replace '^package:', '' -split "`n" | Select-Object -First 1
$remoto = ((& $Adb shell md5sum "$($ruta.Trim())") | Out-String).Trim().Split(' ')[0].ToLower()
if ($local -eq $remoto) { Bien "VERSION CORRECTA INSTALADA ($(Split-Path $Apk -Leaf))" } else { Mal "el APK del visor no coincide (local $local / visor $remoto)"; exit 1 }

Paso "Ajustes anti-cuelgue (se pierden si reinicias el visor: vuelve a ejecutar este instalador)"
& $Adb shell setprop debug.oculus.refreshRate 72
& $Adb shell am broadcast -a com.oculus.vrpowermanager.prox_close | Out-Null
& $Adb shell settings put system screen_off_timeout 7200000
Bien "72 Hz, no se duerme al quitarlo, pantalla 2 h"

Paso "Guardian (reabre JatunWasi si se cierra por error o se congela)"
& $Adb shell "if [ -f /data/local/tmp/jw_guardian.pid ]; then kill `$(cat /data/local/tmp/jw_guardian.pid) 2>/dev/null; fi" | Out-Null
& $Adb push "$Guardian" /data/local/tmp/jw_guardian.sh | Out-Null
& $Adb shell "rm -f /data/local/tmp/jw_guardian.stop; if command -v setsid > /dev/null; then setsid nohup sh /data/local/tmp/jw_guardian.sh > /dev/null 2>&1 < /dev/null & else nohup sh /data/local/tmp/jw_guardian.sh > /dev/null 2>&1 < /dev/null & fi"
Start-Sleep 3
$g = ((& $Adb shell "if kill -0 `$(cat /data/local/tmp/jw_guardian.pid) 2>/dev/null; then echo ACTIVO; else echo NO; fi") | Out-String).Trim()
if ($g -eq "ACTIVO") { Bien "GUARDIAN ACTIVO" } else { Mal "el guardian no arranco (la app funciona igual, pero sin reapertura automatica)" }

Paso "Abriendo JatunWasi"
& $Adb shell am start -n "$PK/com.epicgames.unreal.GameActivity" | Out-Null
Start-Sleep 8
if (((& $Adb shell pidof $PK) | Out-String).Trim()) { Bien "JatunWasi abierta: ponte el visor" } else { Mal "no se abrio sola: abrela desde la Biblioteca > Fuentes desconocidas" }
Write-Host ""
Write-Host "LISTO. Para presentar: visor con cargador de pared; las cartelas deben mostrar 'Fuente:' al pie." -ForegroundColor Yellow
