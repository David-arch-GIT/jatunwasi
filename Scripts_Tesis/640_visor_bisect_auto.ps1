# 640_visor_bisect_auto.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2) - Fecha: 2026-12-01
# Proposito: encontrar SOLO (sin que la usuaria use el visor) que pieza provoca la falla de GPU al transmitir.
#   1-dic 18:31 (visor real): TRANSMITIR3 + transmision del celular -> 'GPU PAGE FAULT addr=0x139500' a los 6 s (misma
#   direccion que el 26-nov = 32 bits bajos de una direccion real 0x40_0013_9500 -> el chip pierde la mitad alta).
#   Con el APK Development DIAG3 instalado: por variante (-ini / -DPCVars) abre la app, espera a que dibuje, arranca scrcpy
#   a calidad ALTA (simula la transmision: mismo camino de captura del sistema) y vigila -Segundos; anota FALLO/PASO.
#   Espera si el visor no ve (camaras a oscuras = el sistema bloquea el lanzamiento), se pausa si temp >= 44 C,
#   se detiene si bateria < 25 %. Resultados: Saved/ClaudeBackups/640_bisect_<hora>.txt
#   Uso: powershell -ExecutionPolicy Bypass -File 640_visor_bisect_auto.ps1 [-Segundos 150] [-Variantes "nom|args;..."]
#   -Disparador celular: (1-dic 19:20 MEDIDO: scrcpy a calidad alta NO dispara la falla en 150 s; la transmision de Meta
#   (MetaCam) si, en 6-80 s) -> la usuaria inicia UNA vez la transmision desde el celular (Meta Horizon) con el visor
#   sobre la mesa (DIAG4 no exige seguimiento) y el script prueba cada variante mientras la transmision sigue activa
#   (latido 'VrCastSessionTelemetry' del log). Si la transmision se corta, espera a que vuelva.
param([int]$Segundos = 150, [string]$Variantes = "", [string]$Disparador = "scrcpy")
$D = "C:\Users\Mi PC\Desktop\JatunWasi_Proyectar_en_TV"; $A = "$D\adb.exe"
$PK = "com.jatunwasi.nawpaqay"; $ACT = "$PK/com.epicgames.unreal.GameActivity"
$B = "C:\UnrealProjects\JatunWasiNawpakay\Saved\ClaudeBackups"; $OUT = "$B\640_bisect_$(Get-Date -Format MMdd_HHmm).txt"
function Log($s) { $l = "{0} {1}" -f (Get-Date -Format HH:mm:ss), $s; Write-Host $l; $l | Add-Content $OUT -Encoding utf8 }
function AppPid() { return (((& $A shell pidof $PK) | Out-String).Trim() -split " ")[0] }
function Bateria() { $b = (& $A shell dumpsys battery) | Out-String; return @([int][regex]::Match($b, 'level: (\d+)').Groups[1].Value, ([int][regex]::Match($b, 'temperature: (\d+)').Groups[1].Value / 10)) }
function Fallas() { return @((& $A logcat -d -v time) | Select-String 'GPU PAGE FAULT|GPU hang detected|gpu fault ctx') }
$cv = "-ini:Engine:[ConsoleVariables]:"
# 1-dic 20:50: orden por informacion. base (debe FALLAR) -> combo_motor (todos los ajustes de motor sospechosos a la vez:
#   si PASA, el culpable esta entre ellos) -> sin_escena (si PASA, es contenido; si FALLA, es el motor/driver base).
$combo = "${cv}r.AllowOcclusionQueries=0 ${cv}r.Vulkan.AllowSynchronization2=0 ${cv}r.PSOPrecaching=0 ${cv}r.pso.evictiontime=0 ${cv}r.Vulkan.EnableTransientResourceAllocator=0 ${cv}r.MobileMSAA=1 -DPCVars=r.Mobile.AdrenoOcclusionMode=0"
$lista = @(
    "base|",
    "combo_motor|$combo",
    "sin_escena|${cv}ShowFlag.Rendering=0",
    "sin_oclusion|${cv}r.AllowOcclusionQueries=0",
    "sin_desalojo_pso|${cv}r.pso.evictiontime=0",
    "sin_transitorios|${cv}r.Vulkan.EnableTransientResourceAllocator=0",
    "oclusion_modo0|-DPCVars=r.Mobile.AdrenoOcclusionMode=0",
    "msaa_1x|${cv}r.MobileMSAA=1",
    "sin_sync2|${cv}r.Vulkan.AllowSynchronization2=0",
    "sin_precache_pso|${cv}r.PSOPrecaching=0",
    "sin_instancias|${cv}ShowFlag.InstancedStaticMeshes=0 ${cv}ShowFlag.InstancedFoliage=0 ${cv}ShowFlag.InstancedGrass=0",
    "sin_translucidos|${cv}ShowFlag.Translucency=0",
    "sin_luces_locales|${cv}ShowFlag.PointLights=0 ${cv}ShowFlag.SpotLights=0",
    "sin_esqueletos|${cv}ShowFlag.SkeletalMeshes=0",
    "sin_estaticas|${cv}ShowFlag.StaticMeshes=0"
)
if ($Variantes) { $lista = $Variantes.Split(";") | Where-Object { $_ } }
& $A wait-for-device; & $A logcat -G 16M | Out-Null
& $A shell "touch /data/local/tmp/jw_guardian.stop" | Out-Null
& $A shell am broadcast -a com.oculus.vrpowermanager.prox_close | Out-Null
& $A shell settings put system screen_off_timeout 7200000
Log "==== 640 bisect automatico | $($lista.Count) variantes | $Segundos s c/u | disparador: $Disparador | salida $OUT"
$scrArgs = @("--no-control", "--no-audio", "--max-fps=60", "--video-bit-rate=16M", "--max-size=1920", "--window-title=JW_PRUEBA")
foreach ($v in $lista) {
    $nom, $args_ = $v.Split("|", 2)
    # bateria / calor
    $bt = Bateria
    if ($bt[0] -lt 25) { Log "bateria $($bt[0]) % -> me detengo para no apagar el visor"; break }
    while ($bt[1] -ge 44) { Log "visor a $($bt[1]) C -> enfriando 2 min"; & $A shell am force-stop $PK | Out-Null; Start-Sleep 120; $bt = Bateria }
    $intentos = 0; $dib = $null
    while (-not $dib -and $intentos -lt 20) {
        $intentos++
        Get-Process scrcpy -ErrorAction SilentlyContinue | Stop-Process -Force
        & $A shell am force-stop $PK | Out-Null; Start-Sleep 3; & $A logcat -c
        if ($args_) { & $A shell am start -n $ACT -e cmdline "'$args_'" | Out-Null } else { & $A shell am start -n $ACT | Out-Null }
        $k = 0
        while ($k -lt 20) {
            Start-Sleep 4; $k++
            $lg = & $A logcat -d -v time
            if (@($lg | Select-String 'Requires6dofModeLaunchInterceptor').Count) { break }
            $p = AppPid
            $vr = $lg | Select-String 'VrApi.*FPS=' | Where-Object { $p -and $_.Line -match "\(\s*$p\)" } | Select-Object -Last 1
            if ($vr) { $dib = [regex]::Match($vr.Line, 'FPS=\d+/\d+').Value; break }
        }
        if (-not $dib) {
            $oscuro = @((& $A logcat -d -v time -t 300) | Select-String 'Images too dark').Count
            Log "[$nom] no dibuja (intento $intentos; camaras oscuras: $oscuro) -> el visor necesita LUZ y mirar al cuarto; reintento en 60 s"
            & $A shell am force-stop $PK | Out-Null; Start-Sleep 60
        }
    }
    if (-not $dib) { Log "[$nom] no se pudo abrir en 20 intentos -> detener"; break }
    Start-Sleep 8; & $A logcat -c
    $sc = $null
    if ($Disparador -eq "scrcpy") { $sc = Start-Process "$D\scrcpy.exe" -ArgumentList $scrArgs -WorkingDirectory $D -PassThru -WindowStyle Minimized }
    else {
        # esperar el latido de la transmision del celular (MetaCam escribe 'VrCastSessionTelemetry' cada ~3 s)
        $k = 0
        while (-not @((& $A logcat -d -v time) | Select-String 'VrCastSessionTelemetry').Count) {
            $k++; if ($k % 6 -eq 1) { Log "[$nom] esperando la TRANSMISION del celular (Meta Horizon > Transmitir > este visor)" }
            Start-Sleep 10
            if ($k -ge 180) { Log "[$nom] 30 min sin transmision -> detener"; break }
        }
    }
    $t0 = Get-Date; $res = "PASO"; $det = ""; $ult = $dib; $sinCast = 0
    while (((Get-Date) - $t0).TotalSeconds -lt $Segundos) {
        Start-Sleep 5
        $f = Fallas
        if ($f.Count) { $res = "FALLO"; $det = $f[0].Line; break }
        $p = AppPid; if (-not $p) { $res = "APP_CERRADA"; break }
        if ($sc -and -not (Get-Process -Id $sc.Id -ErrorAction SilentlyContinue)) { $sc = Start-Process "$D\scrcpy.exe" -ArgumentList $scrArgs -WorkingDirectory $D -PassThru -WindowStyle Minimized; Log "[$nom] scrcpy se cerro -> reabierto" }
        if (-not $sc) {
            $lat = @((& $A logcat -d -v time -t 600) | Select-String 'VrCastSessionTelemetry').Count
            if ($lat -eq 0) { $sinCast++ } else { $sinCast = 0 }
            if ($sinCast -ge 6) { $res = "SIN_TRANSMISION"; break }
        }
    }
    $seg = [int]((Get-Date) - $t0).TotalSeconds
    Get-Process scrcpy -ErrorAction SilentlyContinue | Stop-Process -Force
    if ($res -ne "PASO") { ((& $A logcat -d -v threadtime) | Out-String) | Out-File "$B\640_logcat_${nom}.txt" -Encoding utf8 }
    $bt = Bateria
    Log ("==== [{0}] {1} a los {2} s con captura | antes {3} | bat {4}% {5}C | {6} | args: {7}" -f $nom, $res, $seg, $ult, $bt[0], $bt[1], $det, $args_)
    if ($res -eq "FALLO") {
        Start-Sleep 5
        $tormenta = @((& $A logcat -d -v time) | Select-String 'GPU PAGE FAULT|callbacks suppressed').Count
        if ($tormenta -gt 30) { Log "!!! TORMENTA de fallas de GPU: el visor necesita apagado FISICO (boton izquierdo 30 s) -> me detengo"; break }
    }
}
& $A shell am force-stop $PK | Out-Null
Log "==== fin del bisect (el guardian sigue en pausa hasta reinstalar con 632)"
