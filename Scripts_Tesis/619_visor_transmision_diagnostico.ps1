# 619_visor_transmision_diagnostico.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-27
# Proposito: la transmision del visor al CELULAR (app Meta Horizon -> tele) se corto a los ~40 s. Saber POR QUE
#   (la app murio / la GPU fallo / solo se cayo la transmision por WiFi) y vigilar una transmision real.
#   -Modo evidencia : lee lo que el sistema registro del corte anterior (dropbox anr/crash/tombstone de la app,
#                     buffer crash de logcat, GPU PAGE FAULT / hang, media_projection) -> 619_evidencia.txt
#   -Modo vigilar   : la usuaria transmite desde el celular con el visor PUESTO; cada 10 s registra si la app sigue
#                     viva, FPS/Hz, ms de GPU, GPU%, temperatura, bateria, si hay transmision activa (media_projection)
#                     y cualquier falla GPU. -Minutos N (def. 20). -> 619_vigilar.txt
#   -Modo wifi      : deja adb por WiFi (para vigilar sin cable mientras la usuaria se pone el visor).
#   Uso: powershell -ExecutionPolicy Bypass -File 619_visor_transmision_diagnostico.ps1 -Modo evidencia|vigilar|wifi [-Minutos 20]
param([string]$Modo = "evidencia", [int]$Minutos = 20)
$A = "C:\Users\Mi PC\Desktop\JatunWasi_Proyectar_en_TV\adb.exe"; $PK = "com.jatunwasi.nawpaqay"
$B = "C:\UnrealProjects\JatunWasiNawpakay\Saved\ClaudeBackups"
function Log($f, $s) { $l = "{0} {1}" -f (Get-Date -Format HH:mm:ss), $s; $l; $l | Add-Content "$B\$f" -Encoding utf8 }
& $A wait-for-device

if ($Modo -eq "wifi") {
    $ip = [regex]::Match(((& $A shell ip -f inet addr show wlan0) | Out-String), 'inet (\d+\.\d+\.\d+\.\d+)').Groups[1].Value
    if (-not $ip) { "El visor no tiene WiFi conectado"; exit 1 }
    & $A tcpip 5555 | Out-Null; Start-Sleep 4; & $A connect "${ip}:5555"
    "adb por WiFi: ${ip}:5555 (ya puedes desconectar el cable)"; exit 0
}

if ($Modo -eq "evidencia") {
    $f = "619_evidencia.txt"; Set-Content "$B\$f" "" -Encoding utf8
    Log $f ("bateria: " + ((& $A shell dumpsys battery) | Select-String 'level:').Line.Trim() + " | encendido hace: " + (& $A shell uptime))
    Log $f ("app viva ahora (pid): '" + (& $A shell pidof $PK) + "'")
    Log $f "--- dropbox (cuelgues/cierres registrados por el sistema; sobreviven al reinicio) ---"
    (& $A shell dumpsys dropbox 2>$null) | Where-Object { $_ -match '^\d{4}-\d\d-\d\d \d\d:\d\d:\d\d (\S*(anr|crash|tombstone|watchdog|kernel|SYSTEM_TOMBSTONE)\S*)' } | Select-Object -Last 25 | ForEach-Object { Log $f $_ }
    Log $f "--- detalle de los ultimos registros de la app ---"
    foreach ($tag in "data_app_crash","data_app_anr","data_app_native_crash","SYSTEM_TOMBSTONE") {
        $d = (& $A shell dumpsys dropbox --print $tag 2>$null) | Out-String
        if ($d -match $PK) { Log $f "[$tag]"; ($d -split "`n" | Select-Object -Last 60) | ForEach-Object { Log $f $_.TrimEnd() } }
    }
    Log $f "--- logcat (crash / GPU / proyeccion) ---"
    (& $A logcat -d -b crash) | Select-Object -Last 40 | ForEach-Object { Log $f $_ }
    (& $A logcat -d -v time) | Select-String "GPU PAGE FAULT|GPU hang|kgsl.*fault|MediaProjection|Cast|casting|$PK.*(died|Died|crash)|lowmemorykiller|onTrimMemory|thermal" | Select-Object -Last 60 | ForEach-Object { Log $f $_.Line }
    Log $f "--- registro del GUARDIAN (621) ---"
    & $A pull /sdcard/JatunWasi_guardian.log "$B\619_guardian.log" 2>&1 | Out-Null
    if (Test-Path "$B\619_guardian.log") { Get-Content "$B\619_guardian.log" -Tail 80 | ForEach-Object { Log $f $_ } } else { Log $f "(sin registro del guardian)" }
    Log $f "--- transmision activa ahora ---"
    (& $A shell dumpsys media_projection) | Select-Object -First 15 | ForEach-Object { Log $f $_ }
    exit 0
}

if ($Modo -eq "vigilar") {
    $f = "619_vigilar.txt"; Log $f "==== VIGILAR $Minutos min | transmite desde el celular con el visor PUESTO"
    & $A logcat -G 16M | Out-Null; & $A logcat -c
    $p0 = ((& $A shell pidof $PK) -split " ")[0]; Log $f "pid inicial: '$p0'"
    $t0 = Get-Date
    while (((Get-Date) - $t0).TotalMinutes -lt $Minutos) {
        Start-Sleep 10
        $p = ((& $A shell pidof $PK) -split " ")[0]
        $v = @((& $A logcat -d -v time -s VrApi:I) | Where-Object { $_ -match "FPS=" } | Select-Object -Last 1)
        $fps = [regex]::Match("$v", 'FPS=(\d+/\d+)').Groups[1].Value; $ms = [regex]::Match("$v", 'App=([\d\.]+)ms').Groups[1].Value
        $gp = [regex]::Match("$v", 'GPU%=([\d\.]+)').Groups[1].Value; $tp = [regex]::Match("$v", 'Temp=([\d\.]+)').Groups[1].Value
        $asw = [regex]::Match("$v", '(SW|ASW|Spacewarp)[^,]*').Value
        $proj = if (((& $A shell dumpsys media_projection) | Out-String) -match 'mProjectionGrant=null|null projection|No projection') { "NO" } else { "si" }
        $bat = [regex]::Match(((& $A shell dumpsys battery) | Out-String), 'level: (\d+)').Groups[1].Value
        $fal = @((& $A logcat -d -v time) | Select-String "GPU PAGE FAULT|GPU hang").Count
        $min = [math]::Round(((Get-Date) - $t0).TotalMinutes, 1)
        Log $f "t=${min}min app=$(if ($p) {'VIVA'} else {'MUERTA'}) pid=$p FPS=$fps GPU-ms=$ms GPU%=$gp temp=$tp bat=$bat% transmision=$proj $asw fallasGPU=$fal"
        if (-not $p -or ($p0 -and $p -ne $p0)) { Log $f "!!! la app murio o se reinicio -> guardando logcat"; break }
        if ($fal -gt 0) { Log $f "!!! falla GPU detectada"; break }
    }
    & $A logcat -d -v time | Out-File "$B\619_logcat_vigilar.txt" -Encoding utf8
    Log $f "==== fin (logcat completo en 619_logcat_vigilar.txt)"
}
