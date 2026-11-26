# 595_bisect_captura_scrcpy.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: encontrar el ajuste que provoca el cuelgue de GPU al CAPTURAR la pantalla (Meta casting y scrcpy lo
#   reproducen). APK Development instalado (acepta -ini: por am start -e cmdline). Visor apoyado con seguimiento activo.
#   Por variante: abre la app con esos ajustes, espera a que dibuje, arranca scrcpy (disparador), vigila 60 s.
#   v2: con poca luz el visor no publica VrApi -> se detecta que la app corre por el contador de frames de UE.
#   Uso: -Variantes "nombre|args;..."  Salida: Saved/ClaudeBackups/bisect_595.txt
param([string]$Variantes = "base|", [int]$Segundos = 60)
$D = "C:\Users\Mi PC\Desktop\JatunWasi_Proyectar_en_TV"; $A = "$D\adb.exe"; $env:ADB = $A; $env:ANDROID_SERIAL = "1WMHHA46L12204"
$PK = "com.jatunwasi.nawpaqay"; $OUT = "C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/bisect_595.txt"
function AppFps($lg, $p) { $ue = $lg | Select-String "D/UE.*\]\[(\d+)\]" | Where-Object { $p -and $_.Line -match "\( *$p\)" } | Select-Object -Last 1; if ($ue -and $ue.Line -match "\]\[(\d+)\]" -and [int]$matches[1] -gt 60) { $fr = "frame=$($matches[1])" } else { $fr = $null } $vr = $lg | Select-String "VrApi.*FPS=" | Where-Object { $p -and $_.Line -match "\($p\)" } | Select-Object -Last 1; if ($vr -and $vr.Line -match "FPS=(\d+)/.*GPU%=([\d\.]+)") { return "fps=$($matches[1]) gpu=$($matches[2])" }; return $fr }
foreach ($v in $Variantes.Split(";")) {
    if (-not $v) { continue }
    $nom, $args_ = $v.Split("|", 2)
    Get-Process scrcpy -ErrorAction SilentlyContinue | Stop-Process -Force
    & $A shell am force-stop $PK; Start-Sleep 2; & $A logcat -c
    if ($args_) { & $A shell am start -n "$PK/com.epicgames.unreal.GameActivity" -e cmdline "'$args_'" | Out-Null } else { & $A shell am start -n "$PK/com.epicgames.unreal.GameActivity" | Out-Null }
    $k = 0; $dibuja = $null
    while ($k -lt 20) { Start-Sleep 3; $k++; $p = ((& $A shell pidof $PK) -split " ")[0]; $lg = & $A logcat -d -v time; $dibuja = AppFps $lg $p; if ($dibuja) { break } }
    if (-not $dibuja) { $l = "{0} [{1}] '{2}' -> NO DIBUJA (bloqueo de lanzamiento o crash)" -f (Get-Date -Format HH:mm:ss), $nom, $args_; $l; $l | Add-Content $OUT; continue }
    Start-Sleep 8
    $sc = Start-Process "$D\scrcpy.exe" -ArgumentList "--no-control","--no-audio","--max-fps=20","--video-bit-rate=4M","--max-size=1024","--crop=1730:974:1934:450","--window-title=JW" -WorkingDirectory $D -PassThru -WindowStyle Minimized
    $t0 = Get-Date; $res = "OK ${Segundos}s"; $ult = ""
    while (((Get-Date) - $t0).TotalSeconds -lt $Segundos) {
        Start-Sleep 5
        $lg = & $A logcat -d -v time; $p = ((& $A shell pidof $PK) -split " ")[0]
        if (@($lg | Select-String "GPU PAGE FAULT|GPU hang").Count -gt 0) { $res = "FALLA GPU a los {0:N0}s" -f ((Get-Date) - $t0).TotalSeconds; break }
        $f = AppFps $lg $p; if ($f) { $ult = $f }
    }
    Get-Process scrcpy -ErrorAction SilentlyContinue | Stop-Process -Force
    $l = "{0} [{1}] '{2}' -> {3} | antes: {4} | ultimo: {5}" -f (Get-Date -Format HH:mm:ss), $nom, $args_, $res, $dibuja, $ult
    $l; $l | Add-Content $OUT
}
& $A shell am force-stop $PK

