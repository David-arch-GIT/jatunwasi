# 594_prueba_estabilidad_scrcpy.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: prueba de ESTABILIDAD medida antes de la defensa: app abierta + copia de pantalla con scrcpy (la carpeta
#   portable de la laptop, mismos ajustes livianos) durante N minutos. Cada 15 s: FPS y GPU% de la app (VrApi),
#   temperatura y bateria, fallas kgsl (GPU hang / page fault). Resumen final: GPU maxima/media, FPS min/medio, fallas.
#   Requiere el visor PUESTO (si no, el sistema no deja abrir la app). Uso: -Minutos 10 [-SinScrcpy]
param([int]$Minutos = 10, [switch]$SinScrcpy)
$ADB = "C:\Users\Mi PC\Desktop\JatunWasi_Proyectar_en_TV\adb.exe"; $PK = "com.jatunwasi.nawpaqay"
$OUT = "C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/estabilidad_594.txt"
$env:ANDROID_SERIAL = ((& $ADB devices) | Select-String "\tdevice$" | Select-Object -First 1).ToString().Split("`t")[0]
& $ADB shell am force-stop $PK; Start-Sleep 2; & $ADB logcat -c
# v2: la usuaria abre la app desde la Biblioteca con el visor puesto; se espera hasta 5 min a que exista el proceso
$k = 0; while (-not (& $ADB shell pidof $PK) -and $k -lt 100) { Start-Sleep 3; $k++ }; "app abierta tras $($k*3) s"; Start-Sleep 10
$sc = $null
if (-not $SinScrcpy) {
    $sc = Start-Process "C:\Users\Mi PC\Desktop\JatunWasi_Proyectar_en_TV\scrcpy.exe" -ArgumentList "--no-control","--no-audio","--max-fps=20","--video-bit-rate=4M","--max-size=1024","--crop=1730:974:1934:450","--window-title=JW prueba" -PassThru -WorkingDirectory "C:\Users\Mi PC\Desktop\JatunWasi_Proyectar_en_TV"
}
"inicio $(Get-Date -Format HH:mm:ss) scrcpy=$(-not $SinScrcpy)" | Set-Content $OUT
$t0 = Get-Date; $gpus = @(); $fpss = @(); $fallas = 0
while (((Get-Date) - $t0).TotalMinutes -lt $Minutos) {
    Start-Sleep 15
    $p = (& $ADB shell pidof $PK); $lg = & $ADB logcat -d -v time
    $fallas = @($lg | Select-String "GPU PAGE FAULT|GPU hang").Count
    $vr = $lg | Select-String "VrApi.*FPS=" | Where-Object { $p -and $_.Line -match "\($p\)" } | Select-Object -Last 1
    $fps = $null; $gpu = $null
    if ($vr -and $vr.Line -match "FPS=(\d+)/.*GPU%=([\d\.]+)") { $fps = [int]$matches[1]; $gpu = [double]$matches[2]; $fpss += $fps; $gpus += $gpu }
    $bat = ((& $ADB shell dumpsys battery) | Select-String "level:|temperature:" | ForEach-Object { ($_.Line -split ":")[1].Trim() }) -join "/"
    $vivo = [bool]$p; $scv = if ($sc) { -not $sc.HasExited } else { "-" }
    $l = "{0} app={1} fps={2} gpu={3} bat/temp={4} scrcpy={5} fallasGPU={6}" -f (Get-Date -Format HH:mm:ss), $vivo, $fps, $gpu, $bat, $scv, $fallas
    $l; $l | Add-Content $OUT
    if ($fallas -gt 0 -or -not $vivo) { break }
}
if ($sc -and -not $sc.HasExited) { $sc | Stop-Process -Force }
$res = "RESUMEN: minutos={0:N1} fallasGPU={1} GPU max={2} media={3:N2} FPS min={4} medio={5:N1}" -f ((Get-Date) - $t0).TotalMinutes, $fallas, ($gpus | Measure-Object -Maximum).Maximum, ($gpus | Measure-Object -Average).Average, ($fpss | Measure-Object -Minimum).Minimum, ($fpss | Measure-Object -Average).Average
$res; $res | Add-Content $OUT

