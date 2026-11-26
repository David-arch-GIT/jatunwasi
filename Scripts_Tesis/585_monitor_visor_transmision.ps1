# 585_monitor_visor_transmision.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: vigilar la app en el Quest mientras se TRANSMITE al celular/tele (cuelgues 26-nov: GPU hang / page fault con
#   memoria grafica al 100 %). Cada 5 s: proceso vivo, FPS y GPU% (VrApi), memoria grafica (meminfo Graphics / GL mtrack),
#   fallas kgsl (GPU hang/page fault) y si hay sesion de transmision (MetaCam). Uso: -Segundos 240 [-Serie ip:5555]
param([int]$Segundos = 240, [string]$Serie = "192.168.0.25:5555")
$env:ANDROID_SERIAL = $Serie  # adb por WiFi: el visor puede cargar en el enchufe de pared mientras se vigila
$PK = "com.jatunwasi.nawpaqay"; $OUT = "C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/monitor_visor_585.txt"
& adb logcat -c
"inicio $(Get-Date -Format HH:mm:ss)" | Set-Content $OUT
$t0 = Get-Date; $fallas = 0
while (((Get-Date) - $t0).TotalSeconds -lt $Segundos) {
    $pid_ = (& adb shell pidof $PK).Trim()
    $lg = & adb logcat -d -v time
    $vr = $lg | Select-String "VrApi.*FPS=" | Select-Object -Last 1
    $fps = ""; if ($vr -and $vr.Line -match "FPS=(\d+)/\d+.*Free=(\d+)MB.*Temp=([\d\.]+)C.*GPU%=([\d\.]+)") { $fps = "fps=$($matches[1]) libre=$($matches[2])MB T=$($matches[3]) gpu=$($matches[4])" }
    $k = @($lg | Select-String "GPU PAGE FAULT|GPU hang|gpu fault").Count
    $cast = @($lg | Select-String "VrCastSessionTelemetry").Count -gt 0
    $gfx = ""
    if ($pid_) { $mi = & adb shell dumpsys meminfo $PK; $g = $mi | Select-String "^\s*(Graphics|GL mtrack|TOTAL PSS):?" ; $gfx = ($g | ForEach-Object { ($_.Line -replace '\s+', ' ').Trim() }) -join " | " }
    if ($k -gt $fallas) { $fallas = $k }
    $linea = "{0} pid={1} {2} transmitiendo={3} fallasGPU={4} {5}" -f (Get-Date -Format HH:mm:ss), $pid_, $fps, $cast, $fallas, $gfx
    $linea; $linea | Add-Content $OUT
    Start-Sleep 5
}
"fin: fallas GPU = $fallas" | Tee-Object -FilePath $OUT -Append

