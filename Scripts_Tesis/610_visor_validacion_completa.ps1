# 610_visor_validacion_completa.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26 (noche)
# Proposito: UNA sola orden para validar en el visor, CON NUMEROS, los APK optimizados contra el estable (MARGEN):
#   por cada APK: instala, abre, mide 60 s SIN captura (FPS, Hz, GPU%, niveles CPU/GPU y MHz, temperatura) y
#   luego 60 s CON captura (scrcpy = mismo disparador que la transmision Meta) vigilando GPU hang / page fault.
#   Al final deja instalado el MEJOR APK que haya pasado (72 Hz estables sin fallas) y reaplica modo kiosco.
#   Requisitos: visor cargado, USB a esta PC, sobre la mesa con LUZ en el cuarto (si no, no hay seguimiento).
#   El visor no se mueve entre APKs -> la vista es la misma -> la comparacion es justa.
#   Uso: powershell -ExecutionPolicy Bypass -File 610_visor_validacion_completa.ps1 [-Segundos 60]
#   Resultado: Saved/ClaudeBackups/validacion_610.txt (+ logcat por APK)
param([string]$Apks = "JatunWasiNawpakay-Shipping_FINAL_1127.apk;JatunWasiNawpakay-Shipping_VENTANANUEVA_1127.apk;JatunWasiNawpakay-Shipping_OCLUSION_1127.apk;JatunWasiNawpakay-Shipping_PERFNIVEL_1126.apk;JatunWasiNawpakay-Shipping_OPT72_CIELO_1126.apk;JatunWasiNawpakay-Shipping_MARGEN_1126.apk",
      [int]$Segundos = 60, [string]$Respaldo = "JatunWasiNawpakay-Shipping_MARGEN_1126.apk")
$D = "C:\Users\Mi PC\Desktop\JatunWasi_Proyectar_en_TV"; $A = "$D\adb.exe"; $env:ADB = $A
$DIRAPK = "C:\UnrealProjects\JatunWasiNawpakay\Saved\ClaudeBackups\APKs"; $PK = "com.jatunwasi.nawpaqay"
$B = "C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups"; $OUT = "$B/validacion_610.txt"
function Log($s) { $l = "{0} {1}" -f (Get-Date -Format HH:mm:ss), $s; $l; $l | Add-Content $OUT -Encoding utf8 }
function VrApi($p) { @((& $A logcat -d -v time -s VrApi:I) | Where-Object { $_ -match "FPS=" -and $_ -match "\( *$p\)" }) }
function Resumen($ls) {
    if ($ls.Count -eq 0) { return "sin datos VrApi" }
    $f = $ls | ForEach-Object { [int][regex]::Match($_, 'FPS=(\d+)/').Groups[1].Value }
    $hz = ($ls | ForEach-Object { [regex]::Match($_, 'FPS=\d+/(\d+)').Groups[1].Value } | Group-Object | Sort-Object Count -Desc | Select-Object -First 1).Name
    $g = $ls | ForEach-Object { [double][regex]::Match($_, 'GPU%=([\d\.]+)').Groups[1].Value }
    $lv = ($ls[-1] | Select-String 'CPU\d/GPU=[\d/]+,[\d/]+MHz').Matches.Value
    $t = [regex]::Match($ls[-1], 'Temp=([\d\.]+)').Groups[1].Value
    # (bug 27-nov: "a, b, 100 * x" en la lista de -f se evaluaba como arreglo*numero -> error de formato; ahora variables)
    $fm = [math]::Round(($f | Measure-Object -Average).Average, 1); $fmin = ($f | Measure-Object -Minimum).Minimum
    $gm = [math]::Round(100 * ($g | Measure-Object -Average).Average); $gx = [math]::Round(100 * ($g | Measure-Object -Maximum).Maximum)
    $ms = [math]::Round(($ls | ForEach-Object { [double][regex]::Match($_, 'App=([\d\.]+)ms').Groups[1].Value } | Measure-Object -Average).Average, 1)
    "Hz=$hz FPS medio=$fm min=$fmin | GPU-ms=$ms (presupuesto 13.9) | GPU% medio=$gm max=$gx | niveles $lv | temp $($t)C | n=$($ls.Count)"
}

& $A wait-for-device
$env:ANDROID_SERIAL = ((& $A devices) | Select-String "\tdevice$" | Select-Object -First 1).ToString().Split("`t")[0]
Log ("==== inicio | " + ((& $A shell dumpsys battery) | Select-String 'level:').Line.Trim())
& $A logcat -G 16M | Out-Null
# 27-nov: el USB de la PC no alcanza a cargar con la app corriendo (bajo de 22 % a 2 %). Exigir bateria suficiente.
$bat = [int]([regex]::Match(((& $A shell dumpsys battery) | Out-String), "level: (\d+)").Groups[1].Value)
if ($bat -lt 40) { Log "BATERIA $bat % -> cargar el visor con su cargador de pared (>= 40 %) antes de probar"; exit 1 }
# visor sobre la mesa: simular "puesto" para que la app corra (y no se apague la pantalla durante la prueba)
& $A shell am broadcast -a com.oculus.vrpowermanager.prox_close | Out-Null
& $A shell settings put system screen_off_timeout 7200000
Log ("refreshRate por adb (vacio = no forzado, se mide lo que pide la APP): '" + (& $A shell getprop debug.oculus.refreshRate) + "'")
$ganador = $null; $segundo = $null
foreach ($apk in $Apks.Split(";")) {
    if (-not (Test-Path "$DIRAPK\$apk")) { Log "$apk -> NO EXISTE"; continue }
    Get-Process scrcpy -ErrorAction SilentlyContinue | Stop-Process -Force
    & $A shell am force-stop $PK; $ins = (& $A install -r "$DIRAPK\$apk" 2>&1 | Select-Object -Last 1)
    $tApk = ((& $A shell date "+%Y-%m-%d %H:%M:%S") | Out-String).Trim()
    & $A logcat -c; & $A shell am start -n "$PK/com.epicgames.unreal.GameActivity" | Out-Null
    $p = $null; $k = 0
    while ($k -lt 30) { Start-Sleep 3; $k++; $p = ((& $A shell pidof $PK) -split " ")[0]; if ($p -and (VrApi $p).Count -ge 5) { break } }
    if (-not $p -or (VrApi $p).Count -lt 5) { Log "$apk ($ins) -> NO ARRANCA o sin seguimiento (poca luz?)"; continue }
    Start-Sleep 10; & $A logcat -c; Start-Sleep $Segundos
    $sin = Resumen (VrApi $p); $fallaSin = @((& $A logcat -d -v time) | Select-String "GPU PAGE FAULT|GPU hang").Count
    Log "$apk | SIN captura: $sin | fallas GPU: $fallaSin"
    # QUITAR/PONER el visor x5 (2026-11-27): automation_disable = sensor real (visor sobre la mesa = "quitado"),
    # prox_close = "puesto". Tras cada ciclo la app debe seguir viva y volver a dibujar (VrApi con su pid).
    $vivo = 0
    foreach ($ciclo in 1..5) {
        & $A shell am broadcast -a com.oculus.vrpowermanager.automation_disable | Out-Null; Start-Sleep 12
        & $A logcat -c; & $A shell am broadcast -a com.oculus.vrpowermanager.prox_close | Out-Null; Start-Sleep 25
        $p2 = ((& $A shell pidof $PK) -split " ")[0]
        if ($p2 -eq $p -and (VrApi $p).Count -ge 3) { $vivo++ } else { Log "$apk | QUITAR/PONER ciclo $ciclo -> NO volvio (pid '$p2')"; break }
    }
    # solo registros de ESTA prueba (desde $tApk, hora del visor) con etiqueta de cuelgue/cierre de app
    $anr = @((& $A shell dumpsys dropbox 2>$null) | Where-Object { $_ -match '^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d) (\S+)' -and $matches[1] -ge $tApk -and $matches[2] -match 'anr|crash|tombstone' }).Count
    Log "$apk | QUITAR/PONER: $vivo/5 ciclos OK | cuelgues/cierres registrados por el sistema durante la prueba: $anr"
    & $A logcat -c
    $sc = Start-Process "$D\scrcpy.exe" -ArgumentList "--no-control","--no-audio","--max-fps=20","--video-bit-rate=4M","--max-size=1024","--window-title=JW" -WorkingDirectory $D -PassThru -WindowStyle Minimized
    $t0 = Get-Date; $cap = "OK ${Segundos}s"
    while (((Get-Date) - $t0).TotalSeconds -lt $Segundos) { Start-Sleep 5; if (@((& $A logcat -d -v time) | Select-String "GPU PAGE FAULT|GPU hang").Count -gt 0) { $cap = "FALLA a los {0:N0}s" -f ((Get-Date) - $t0).TotalSeconds; break } }
    $con = Resumen (VrApi $p)
    Get-Process scrcpy -ErrorAction SilentlyContinue | Stop-Process -Force
    & $A logcat -d -v time | Out-File ("$B/logcat_610_" + $apk.Replace(".apk", ".txt")) -Encoding utf8
    Log "$apk | CON captura: $cap | $con"
    $estable = ($fallaSin -eq 0 -and $sin -match "Hz=72" -and $vivo -eq 5 -and $anr -eq 0)
    if (-not $ganador -and $estable -and $cap -like "OK*") { $ganador = $apk }   # pasa TODO (incluida la captura)
    if (-not $segundo -and $estable) { $segundo = $apk }                          # estable sin transmitir
}
if (-not $ganador -and $segundo) { $ganador = $segundo; Log "ninguno paso la captura; se deja el mas estable sin transmitir: $segundo" }
if (-not $ganador) { $ganador = $Respaldo; Log "ningun APK nuevo paso -> se deja el respaldo" }
& $A shell am force-stop $PK; $fin = (& $A install -r "$DIRAPK\$ganador" 2>&1 | Select-Object -Last 1)
& $A shell setprop debug.oculus.refreshRate 72; & $A shell am broadcast -a com.oculus.vrpowermanager.prox_close | Out-Null
& $A shell settings put system screen_off_timeout 7200000
Log "==== FINAL instalado: $ganador ($fin) + 72 Hz + modo kiosco"
