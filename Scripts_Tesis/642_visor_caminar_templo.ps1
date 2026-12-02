# 642_visor_caminar_templo.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2) - Fecha: 2026-12-01 (noche)
# Proposito: reproducir SIN la usuaria el cuelgue de GPU al transmitir. Hallazgo 22:06: quieto en la plaza + transmision
#   = 2 x 150 s sin falla; CAMINANDO al norte (rumbo al templo) + transmision = 'GPU PAGE FAULT' a los 17 s (igual que
#   18:43, mismo tramo Y 1200-2400). Este script, con el APK Development (DIAG4, abre sin seguimiento) y la transmision del
#   celular activa, mueve al jugador por consola (am broadcast RUN -> BugItGo) por el camino plaza->templo ida y vuelta,
#   con comandos de variante opcionales (p. ej. ShowFlag.InstancedFoliage 0), y anota FALLO/PASO.
#   Uso: powershell -ExecutionPolicy Bypass -File 642_visor_caminar_templo.ps1 -Nombre base [-Cmds "cmd1;cmd2"] [-Linea "<cmdline>"] [-Vueltas 4]
param([string]$Nombre = "base", [string]$Cmds = "", [string]$Linea = "", [int]$Vueltas = 4, [double]$Paso = 60)
$A = "C:\Users\Mi PC\Desktop\JatunWasi_Proyectar_en_TV\adb.exe"
$PK = "com.jatunwasi.nawpaqay"; $ACT = "$PK/com.epicgames.unreal.GameActivity"
$B = "C:\UnrealProjects\JatunWasiNawpakay\Saved\ClaudeBackups"; $OUT = "$B\642_caminar_resultados.txt"
function Log($s) { $l = "{0} {1}" -f (Get-Date -Format HH:mm:ss), $s; Write-Host $l; [IO.File]::AppendAllText($OUT, "$l`r`n") }
function Cmd($c) { & $A shell "am broadcast -a android.intent.action.RUN -e cmd '$c'" | Out-Null }
function Fallas() { return @((& $A logcat -d -v time -s kgsl-3d0:*) | Select-String 'GPU PAGE FAULT|GPU hang detected') }
# el latido sale cada ~3 s, pero con BugItGo + WebRTC el log es muy denso: mirar las ultimas 20000 lineas
function Latido() { return @((& $A logcat -d -v time -t 20000) | Select-String 'VrCastSessionTelemetry').Count }
function Temp() { return [int][regex]::Match(((& $A shell dumpsys battery) | Out-String), 'temperature: (\d+)').Groups[1].Value / 10 }
# camino real de la usuaria (JWDIAG 22:06:11-22:06:27 y 18:43:01-18:43:14), X,Y,Z en cm
$wp = @(@(351, -688, 30), @(134, -360, 30), @(-36, 4, 30), @(-106, 386, 20), @(-73, 788, 10), @(-42, 1187, 10), @(3, 1584, 10), @(72, 1926, 10), @(121, 2324, 10), @(170, 2700, 10), @(220, 3100, 10))
$pts = New-Object System.Collections.ArrayList
for ($i = 0; $i -lt $wp.Count - 1; $i++) {
    $p1 = $wp[$i]; $p2 = $wp[$i + 1]; $d = [Math]::Sqrt([Math]::Pow($p2[0] - $p1[0], 2) + [Math]::Pow($p2[1] - $p1[1], 2)); $n = [Math]::Max(1, [int]($d / $Paso))
    $yaw = [Math]::Atan2($p2[1] - $p1[1], $p2[0] - $p1[0]) * 180 / [Math]::PI
    for ($k = 0; $k -lt $n; $k++) { $t = $k / $n; [void]$pts.Add(@([int]($p1[0] + ($p2[0] - $p1[0]) * $t), [int]($p1[1] + ($p2[1] - $p1[1]) * $t), [int]($p1[2] + ($p2[2] - $p1[2]) * $t), [int]$yaw)) }
}
& $A wait-for-device
& $A shell "touch /data/local/tmp/jw_guardian.stop" | Out-Null
& $A shell am broadcast -a com.oculus.vrpowermanager.prox_close | Out-Null
while ((Temp) -ge 47.5) { & $A shell am force-stop $PK | Out-Null; Log "[$Nombre] visor a $(Temp) C -> enfriando 90 s"; Start-Sleep 90 }
if (-not (Latido)) { Log "[$Nombre] NO hay transmision activa (inicia Meta Horizon > Transmitir) -> no pruebo"; exit 3 }
# abrir la app limpia (con -Linea si se pide) y esperar a que dibuje
& $A shell am force-stop $PK | Out-Null; Start-Sleep 3; & $A logcat -c
if ($Linea) { & $A shell am start -n $ACT -e cmdline "'$Linea'" | Out-Null } else { & $A shell am start -n $ACT | Out-Null }
$dib = $false
for ($k = 0; $k -lt 30 -and -not $dib; $k++) {
    Start-Sleep 3; $p = (((& $A shell pidof $PK) | Out-String).Trim() -split " ")[0]
    if ($p -and @((& $A logcat -d -v time -s VrApi:I) | Select-String "FPS=" | Where-Object { $_.Line -match "\(\s*$p\)" }).Count) { $dib = $true }
}
if (-not $dib) { Log "[$Nombre] la app no dibuja -> no pruebo"; exit 4 }
Start-Sleep 10
Cmd "EnableCheats"; foreach ($c in ($Cmds.Split(";") | Where-Object { $_ })) { Cmd $c; Start-Sleep 1 }
Start-Sleep 3; & $A logcat -c
$t0 = Get-Date; $res = "PASO"; $det = ""; $pasos = 0
for ($v = 1; $v -le $Vueltas -and $res -eq "PASO"; $v++) {
    $ida = @($pts); $vuelta = @($pts); [array]::Reverse($vuelta)
    foreach ($dir in 0, 1) { $tramo = if ($dir -eq 0) { $ida } else { $vuelta }
        foreach ($q in $tramo) {
            $pasos++; $yaw = $q[3]; if ($dir -eq 1) { $yaw = $yaw + 180 }
            Cmd ("BugItGo {0} {1} {2} 0 {3} 0" -f $q[0], $q[1], ($q[2] + 90), $yaw)
            if ($pasos % 4 -eq 0) {
                $f = Fallas; if ($f.Count) { $res = "FALLO"; $det = "$($f[0].Line) | jugador en $($q[0]),$($q[1])"; break }
                if (-not (((& $A shell pidof $PK) | Out-String).Trim())) { $res = "APP_CERRADA"; break }
            }
        }
        if ($res -ne "PASO") { break }
    }
    if ($res -eq "PASO" -and -not (Latido)) { $res = "SIN_TRANSMISION" }
}
$seg = [int]((Get-Date) - $t0).TotalSeconds
if ($res -ne "PASO") { ((& $A logcat -d -v threadtime) | Out-String) | Out-File "$B\642_logcat_$Nombre.txt" -Encoding utf8 }
# rendimiento DURANTE la caminata (lineas VrApi del pid de la app; el log se limpio al empezar a caminar)
$pidApp = (((& $A shell pidof $PK) | Out-String).Trim() -split " ")[0]
$vr = @((& $A logcat -d -v time -s VrApi:I) | Select-String 'FPS=(\d+)/(\d+).*?GPU%=([\d.]+)' | Where-Object { $pidApp -and $_.Line -match "\(\s*$pidApp\)" })
$fs = @($vr | ForEach-Object { [int]$_.Matches[0].Groups[1].Value }); $gs = @($vr | ForEach-Object { [double]$_.Matches[0].Groups[3].Value })
$fps = "sin muestras FPS"
if ($fs.Count) { $fps = "FPS prom {0:N0} min {1} | GPU% prom {2:N2} ({3} muestras)" -f ($fs | Measure-Object -Average).Average, ($fs | Measure-Object -Minimum).Minimum, ($gs | Measure-Object -Average).Average, $fs.Count }
Log ("==== [{0}] {1} a los {2} s ({3} pasos, {4} vueltas) | {5} | cmds: {6} | args: {7} | {8}" -f $Nombre, $res, $seg, $pasos, $Vueltas, $det, $Cmds, $Linea, $fps)
& $A shell am force-stop $PK | Out-Null
if ($res -eq "FALLO") { exit 1 } else { exit 0 }






