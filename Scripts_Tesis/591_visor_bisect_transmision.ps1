# 591_visor_bisect_transmision.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: encontrar QUE ajuste provoca el GPU PAGE FAULT al TRANSMITIR (Meta casting). Requiere el APK Development
#   instalado, el visor PUESTO y la transmision ACTIVA. Por cada prueba: cierra la app, la abre con la linea de
#   comandos de esa prueba (am start -e cmdline, solo en Development), vigila N s y anota fallas kgsl + ultimas lineas UE.
#   Uso: -Pruebas "nombre=args;nombre2=args2" -Segundos 60
param([string]$Pruebas = "base=", [int]$Segundos = 60)
$PK = "com.jatunwasi.nawpaqay"; $ACT = "$PK/com.epicgames.unreal.GameActivity"
$OUT = "C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/bisect_591.txt"
$env:ANDROID_SERIAL = ((& adb devices) | Select-String "\tdevice$" | Select-Object -First 1).ToString().Split("`t")[0]
foreach ($par in $Pruebas.Split(";")) {
    if (-not $par) { continue }
    $nom, $args_ = $par.Split("=", 2)
    & adb shell am force-stop $PK; Start-Sleep 2; & adb logcat -c
    if ($args_) { & adb shell am start -n $ACT -e cmdline "'$args_'" | Out-Null } else { & adb shell am start -n $ACT | Out-Null }
    $t0 = Get-Date; $res = "OK"; $fps = ""
    while (((Get-Date) - $t0).TotalSeconds -lt $Segundos) {
        Start-Sleep 5
        $lg = & adb logcat -d -v time
        $p = (& adb shell pidof $PK)
        $vr = $lg | Select-String "VrApi.*FPS=" | Where-Object { $p -and $_.Line -match "\($p\)" } | Select-Object -Last 1
        if ($vr -and $vr.Line -match "FPS=(\d+)/.*GPU%=([\d\.]+)") { $fps = "fps=$($matches[1]) gpu=$($matches[2])" }
        if (@($lg | Select-String "GPU PAGE FAULT|GPU hang").Count -gt 0) { $res = "FALLA a los {0:N0}s" -f ((Get-Date) - $t0).TotalSeconds; break }
        if (-not $p -and ((Get-Date) - $t0).TotalSeconds -gt 25) { $res = "APP NO CORRE"; break }
    }
    $cast = @($lg | Select-String "HardwareVideoEncoder|XrRuntimeCaptureManager|VrCastSession").Count
    $ue = ($lg | Select-String " UE  |UE      " | Select-Object -Last 4 | ForEach-Object { $_.Line.Substring(0, [Math]::Min(150, $_.Line.Length)) }) -join " || "
    $linea = "{0} [{1}] args='{2}' -> {3} {4} transmision_lineas={5}" -f (Get-Date -Format HH:mm:ss), $nom, $args_, $res, $fps, $cast
    $linea; $linea | Add-Content $OUT; ("    UE: " + $ue) | Add-Content $OUT
}
& adb shell am force-stop $PK
