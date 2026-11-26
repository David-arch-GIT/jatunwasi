# 599_visor_probar_variantes_captura.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: prueba AUTOMATICA (sin intervencion) de los APK de diagnostico frente a la captura de pantalla
#   (scrcpy reproduce el cuelgue de GPU de la transmision Meta). Requisitos: visor conectado por USB, encendido,
#   sobre la mesa con LUZ (seguimiento activo). Para cada APK: instala, abre la app, espera a que dibuje, arranca
#   scrcpy 60 s y registra si hubo GPU hang/page fault. AL FINAL reinstala SIEMPRE el APK final de la defensa.
#   Resultado: Saved/ClaudeBackups/variantes_599.txt
param([string]$Apks = "TEST_A_mapa_vacio_dev.apk;TEST_B_vacio_sin_plugins_dev.apk", [int]$Segundos = 60,
      [string]$Final = "JatunWasiNawpakay-Shipping_MARGEN_1126.apk")
$D = "C:\Users\Mi PC\Desktop\JatunWasi_Proyectar_en_TV"; $A = "$D\adb.exe"; $env:ADB = $A
$DIRAPK = "C:\UnrealProjects\JatunWasiNawpakay\Saved\ClaudeBackups\APKs"; $PK = "com.jatunwasi.nawpaqay"
$OUT = "C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/variantes_599.txt"
& $A wait-for-device; $env:ANDROID_SERIAL = ((& $A devices) | Select-String "\tdevice$" | Select-Object -First 1).ToString().Split("`t")[0]
"inicio $(Get-Date -Format HH:mm:ss) bateria=$(((& $A shell dumpsys battery) | Select-String 'level:').Line.Trim())" | Add-Content $OUT
& $A logcat -G 16M | Out-Null
foreach ($apk in $Apks.Split(";")) {
    if (-not $apk -or -not (Test-Path "$DIRAPK\$apk")) { "$apk -> NO EXISTE" | Add-Content $OUT; continue }
    Get-Process scrcpy -ErrorAction SilentlyContinue | Stop-Process -Force
    & $A shell am force-stop $PK; $ins = (& $A install -r "$DIRAPK\$apk" 2>&1 | Select-Object -Last 1)
    $res = "?"
    foreach ($intento in 1, 2) {
        & $A shell am force-stop $PK; Start-Sleep 2; & $A logcat -c
        & $A shell am start -n "$PK/com.epicgames.unreal.GameActivity" | Out-Null
        $k = 0; $corre = $false
        while ($k -lt 20) { Start-Sleep 3; $k++; $p = ((& $A shell pidof $PK) -split " ")[0]; if ($p) { $lg = & $A logcat -d -v time; if (@($lg | Select-String "D/UE.*\]\[([1-9][0-9]{2,})\]" | Where-Object { $_.Line -match "\( *$p\)" }).Count -gt 0 -or @($lg | Select-String "VrApi.*FPS=" | Where-Object { $_.Line -match "\($p\)" }).Count -gt 3) { $corre = $true; break } } }
        if (-not $corre) { $res = "NO ARRANCA (luz/seguimiento?)"; continue }
        $antes = @((& $A logcat -d -v time) | Select-String "GPU PAGE FAULT|GPU hang").Count
        if ($antes -gt 0) { $res = "FALLA SIN CAPTURA ($antes)"; break }
        $sc = Start-Process "$D\scrcpy.exe" -ArgumentList "--no-control","--no-audio","--max-fps=20","--video-bit-rate=4M","--max-size=1024","--crop=1730:974:1934:450","--window-title=JW" -WorkingDirectory $D -PassThru -WindowStyle Minimized
        $t0 = Get-Date; $res = "OK ${Segundos}s CON CAPTURA"
        while (((Get-Date) - $t0).TotalSeconds -lt $Segundos) { Start-Sleep 5; if (@((& $A logcat -d -v time) | Select-String "GPU PAGE FAULT|GPU hang").Count -gt 0) { $res = "FALLA CON CAPTURA a los {0:N0}s" -f ((Get-Date) - $t0).TotalSeconds; break } }
        Get-Process scrcpy -ErrorAction SilentlyContinue | Stop-Process -Force
        & $A logcat -d -v time | Out-File ("C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/logcat_599_" + $apk.Replace(".apk", ".txt")) -Encoding utf8
        break
    }
    $l = "{0} {1} (install: {2}) -> {3}" -f (Get-Date -Format HH:mm:ss), $apk, $ins, $res; $l; $l | Add-Content $OUT
}
# SIEMPRE dejar el APK final de la defensa instalado y configurado
& $A shell am force-stop $PK; $fin = (& $A install -r "$DIRAPK\$Final" 2>&1 | Select-Object -Last 1)
& $A shell setprop debug.oculus.refreshRate 72; & $A shell am broadcast -a com.oculus.vrpowermanager.prox_close | Out-Null; & $A shell settings put system screen_off_timeout 7200000
"final reinstalado: $Final -> $fin $(Get-Date -Format HH:mm:ss)" | Tee-Object -FilePath $OUT -Append
