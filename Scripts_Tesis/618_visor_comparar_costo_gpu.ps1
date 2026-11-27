# 618_visor_comparar_costo_gpu.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-27
# Proposito: medir en el VISOR el costo real de GPU de varios APK en la MISMA vista (visor quieto sobre la mesa,
#   modo "puesto" por prox_close). Por APK: instala, abre, espera, toma 15 s de VrApi del pid de la app.
#   Resumen: Hz, FPS, ms de GPU por cuadro (App=), GPU%, niveles/MHz, temperatura. Lineas crudas en 618_<apk>.txt
param([string]$Apks = "JatunWasiNawpakay-Shipping_FINAL_1127.apk;JatunWasiNawpakay-Shipping_PERFNIVEL_1126.apk;JatunWasiNawpakay-Shipping_MARGEN_1126.apk",
      [int]$Espera = 40)
$A = "C:\Users\Mi PC\Desktop\JatunWasi_Proyectar_en_TV\adb.exe"; $PK = "com.jatunwasi.nawpaqay"
$DIR = "C:\UnrealProjects\JatunWasiNawpakay\Saved\ClaudeBackups\APKs"; $B = "C:\UnrealProjects\JatunWasiNawpakay\Saved\ClaudeBackups"
foreach ($apk in $Apks.Split(";")) {
    & $A shell am force-stop $PK
    $ins = (& $A install -r "$DIR\$apk" 2>&1 | Select-Object -Last 1)
    & $A shell am broadcast -a com.oculus.vrpowermanager.prox_close | Out-Null
    & $A logcat -c
    & $A shell am start -n "$PK/com.epicgames.unreal.GameActivity" | Out-Null
    Start-Sleep $Espera
    $p = ((& $A shell pidof $PK) -split " ")[0]
    $ls = @(& $A logcat -d -v time -s VrApi:I | Where-Object { $_ -match "FPS=" -and $_ -match "\( *$p\)" } | Select-Object -Last 15)
    $ls | Set-Content ("$B\618_" + $apk.Replace(".apk", ".txt"))
    if ($ls.Count -eq 0) { "$apk ($ins) -> sin datos (pid '$p')"; continue }
    $fps = ($ls | ForEach-Object { [int][regex]::Match($_, 'FPS=(\d+)/').Groups[1].Value } | Measure-Object -Average).Average
    $hz = [regex]::Match($ls[-1], 'FPS=\d+/(\d+)').Groups[1].Value
    $ms = ($ls | ForEach-Object { [double][regex]::Match($_, 'App=([\d\.]+)ms').Groups[1].Value } | Measure-Object -Average).Average
    $gp = 100 * ($ls | ForEach-Object { [double][regex]::Match($_, 'GPU%=([\d\.]+)').Groups[1].Value } | Measure-Object -Average).Average
    $lv = [regex]::Match($ls[-1], 'CPU4/GPU=[\d/]+,[\d/]+MHz').Value
    $tp = [regex]::Match($ls[-1], 'Temp=([\d\.]+)').Groups[1].Value
    "$apk | Hz=$hz FPS=$([math]::Round($fps,1)) GPU-ms=$([math]::Round($ms,1)) GPU%=$([math]::Round($gp)) $lv temp=$tp"
}
