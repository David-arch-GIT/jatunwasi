# 639_visor_probar_transmision.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2) - Fecha: 2026-12-01
# Proposito: prueba DECISIVA de la transmision INALAMBRICA (celular -> tele) en el visor, con veredicto claro.
#   Historial: con la transmision de Meta la app se colgaba 3/3 veces a los ~60-80 s ('kgsl ... GPU hang detected',
#   ctx_type VK); sin transmitir no. Por eso: si una version aguanta varios minutos TRANSMITIENDO sin fallas de GPU,
#   la causa quedo eliminada; si falla, se sabe en ~1-2 min y con la linea exacta.
#   -Modo final  : instala el APK (632: MD5, kiosco, 72 Hz, guardian), espera a que la usuaria empiece a transmitir
#                  desde el celular y vigila -Minutos (def. 6): app viva, dibujando (VrApi de SU pid) y fallas de GPU.
#                  Veredicto PASO / FALLO (segundo exacto y linea del kernel). Guarda logcat completo.
#   -Modo bisect : APK Development DIAG3 (acepta -ini: por am start). Con la transmision YA activa abre la app con cada
#                  variante y vigila -Minutos (def. 3). Adaptativo: base -> sin escena -> (contenido | motor). La primera
#                  variante que aguanta sin fallas senala la causa. Pausa el guardian durante la prueba y lo reactiva.
#   -Modo rapido : SIN celular, automatico (~12 min): APKs Development del 26-nov (OpenXR generico, la captura por scrcpy
#                  los colgaba en 1-5 s con la MISMA firma) -> mapa vacio (TEST_A) y luego variantes (sin escena, sin capa de
#                  profundidad, sin oclusion, sin sync2, sin luces, sin instancias...) con scrcpy como disparador, 1 min c/u.
#                  Al final reinstala la version FINAL con 632.
#   Uso: powershell -ExecutionPolicy Bypass -File 639_visor_probar_transmision.ps1 -Modo final [-Apk <apk>] [-Minutos 6] [-SinInstalar]
#        powershell -ExecutionPolicy Bypass -File 639_visor_probar_transmision.ps1 -Modo rapido [-Minutos 1]
#        powershell -ExecutionPolicy Bypass -File 639_visor_probar_transmision.ps1 -Modo bisect [-Minutos 3] [-Variantes "nombre|args;..."]
#   Salida: Saved/ClaudeBackups/639_<modo>_<hora>.txt y 639_logcat_<variante>_<hora>.txt
param([string]$Modo = "final", [string]$Apk = "", [int]$Minutos = 0, [switch]$SinInstalar, [string]$Variantes = "", [switch]$NoEsperar)
$D = "C:\Users\Mi PC\Desktop\JatunWasi_Proyectar_en_TV"; $A = "$D\adb.exe"
$PK = "com.jatunwasi.nawpaqay"; $ACT = "$PK/com.epicgames.unreal.GameActivity"
$B = "C:\UnrealProjects\JatunWasiNawpakay\Saved\ClaudeBackups"; $APKS = "$B\APKs"
$S632 = "C:\UnrealProjects\JatunWasiNawpakay\Scripts_Tesis\632_instalar_visor.ps1"
$hora = Get-Date -Format "MMdd_HHmm"; $OUT = "$B\639_${Modo}_$hora.txt"
function Log($s) { $l = "{0} {1}" -f (Get-Date -Format HH:mm:ss), $s; Write-Host $l; $l | Add-Content $OUT -Encoding utf8 }
function Epoch() { return [int][double]::Parse(((& $A shell date +%s) | Out-String).Trim()) }
function AppPid() { return (((& $A shell pidof $PK) | Out-String).Trim() -split " ")[0] }
# lineas del log desde un instante (epoch del visor); -v epoch: "1764612345.123  pid  tid  N tag: msg"
function LogDesde($ep) { return @(& $A logcat -d -v epoch -t "$ep.0" 2>$null) }
function FallasGPU($lineas) { return @($lineas | Where-Object { $_ -match 'GPU PAGE FAULT|GPU hang detected|gpu fault ctx' }) }
function Dibuja($lineas, $p) { if (-not $p) { return $null }; $v = @($lineas | Where-Object { $_ -match "VrApi" -and $_ -match "FPS=" -and $_ -match "^\s*[\d\.]+\s+$p\s" }) | Select-Object -Last 1; if ($v -and "$v" -match 'FPS=(\d+)/(\d+).*?Temp=([\d\.]+)') { return "fps $($matches[1])/$($matches[2]) temp $($matches[3])C" }; return $null }
function Transmite($lineas) { return @($lineas | Where-Object { $_ -match 'VrCastSession|CastSession|Casting' }).Count -gt 0 }

& $A wait-for-device
& $A logcat -G 16M 2>$null | Out-Null
$bat = [regex]::Match(((& $A shell dumpsys battery) | Out-String), 'level: (\d+)').Groups[1].Value
Log "==== 639 modo $Modo | bateria $bat % | salida $OUT"
if ($bat -and [int]$bat -lt 35) { Log "BATERIA BAJA ($bat %): carga el visor antes (con < 35 % la prueba no es fiable y el visor se calienta mas)"; exit 2 }

# Vigila una corrida. Devuelve @(resultado, segundos, detalle).
function Vigilar($nombre, $min, $esperarTransmision) {
    $ep0 = Epoch
    if ($esperarTransmision) {
        Log "ESPERANDO TRANSMISION: ponte el visor y en el celular abre Meta Horizon > Transmitir > este visor (acepta en el visor si lo pide)."
        $k = 0
        while ($true) {
            Start-Sleep 5; $k++
            $lg = LogDesde ($ep0 - 2); $p = AppPid
            if (Transmite $lg) { Log "transmision detectada"; break }
            if ($k % 6 -eq 0) { Log "... sigo esperando la transmision ($([int]($k*5/60)) min) | app: $(if ($p) { 'abierta' } else { 'NO abierta' })" }
            if ($k -ge 120) { return @("SIN_TRANSMISION", 0, "no se detecto transmision en 10 min") }
        }
    }
    # esperar a que la app dibuje (max 3 min: incluye carga del mapa)
    $k = 0; $dib = $null
    while (-not $dib -and $k -lt 36) { Start-Sleep 5; $k++; $p = AppPid; $lg = LogDesde ((Epoch) - 8); $dib = Dibuja $lg $p; $f = FallasGPU (LogDesde $ep0); if ($f.Count) { return @("FALLO", 0, "falla de GPU antes de dibujar: $($f[0])") } }
    if (-not $dib) { return @("NO_DIBUJA", 0, "la app no llego a dibujar (visor sin seguimiento/sin poner, o cierre)") }
    $p0 = AppPid; $t0 = Get-Date; Log "[$nombre] la app dibuja ($dib) pid $p0 -> vigilando $min min transmitiendo"
    $ultimo = $dib
    while (((Get-Date) - $t0).TotalMinutes -lt $min) {
        Start-Sleep 5
        $seg = [int]((Get-Date) - $t0).TotalSeconds
        $lgTodo = LogDesde $ep0
        $f = FallasGPU $lgTodo
        if ($f.Count) {
            ($lgTodo | Out-String) | Out-File "$B\639_logcat_${nombre}_$hora.txt" -Encoding utf8
            if ($f.Count -gt 40) { Log "!!! TORMENTA de fallas de GPU ($($f.Count) lineas): el visor puede quedar congelado -> apagalo FISICAMENTE (boton de encendido, lado IZQUIERDO, 30 s)" }
            return @("FALLO", $seg, $f[0])
        }
        $p = AppPid
        if (-not $p) { ($lgTodo | Out-String) | Out-File "$B\639_logcat_${nombre}_$hora.txt" -Encoding utf8; return @("APP_CERRADA", $seg, "la app se cerro sin falla de GPU registrada") }
        if ($p -ne $p0) { return @("APP_REINICIADA", $seg, "pid cambio $p0 -> $p (guardian o cierre)") }
        $d = Dibuja (LogDesde ((Epoch) - 8)) $p; if ($d) { $ultimo = $d }
        $tx = if (Transmite (LogDesde ((Epoch) - 20))) { "transmitiendo" } else { "transmision?" }
        if ($seg % 30 -lt 5) { Log "[$nombre] t=${seg}s app viva | $ultimo | $tx" }
    }
    return @("PASO", [int]((Get-Date) - $t0).TotalSeconds, "0 fallas de GPU | ultimo: $ultimo")
}

if ($Modo -eq "final") {
    if (-not $Apk) { $Apk = "$APKS\JatunWasiNawpakay-Shipping_TRANSMITIR3_1201.apk" }
    if ($Minutos -le 0) { $Minutos = 6 }
    if (-not $SinInstalar) {
        Log "instalando $(Split-Path $Apk -Leaf) con 632 (MD5, kiosco, 72 Hz, guardian)"
        & powershell -ExecutionPolicy Bypass -File $S632 -Apk $Apk -Adb $A
        if ($LASTEXITCODE -ne 0) { Log "la instalacion fallo -> detener"; exit 1 }
    } else { & $A shell am start -n $ACT | Out-Null }
    $r = Vigilar "final" $Minutos (-not $NoEsperar)
    Log "==== VEREDICTO: $($r[0]) | $($r[1]) s | $($r[2])"
    if ($r[0] -eq "PASO") { Log "La app aguanto $Minutos min TRANSMITIENDO sin fallas de GPU (antes fallaba a los ~60-80 s)." }
    exit 0
}

if ($Modo -eq "bisect") {
    if ($Minutos -le 0) { $Minutos = 3 }
    if (-not $Apk) { $Apk = "$APKS\JatunWasiNawpakay-Development_DIAG3_1201.apk" }
    if (-not $SinInstalar) {
        Log "instalando $(Split-Path $Apk -Leaf) (Development) con 632"
        & powershell -ExecutionPolicy Bypass -File $S632 -Apk $Apk -Adb $A
        if ($LASTEXITCODE -ne 0) { Log "la instalacion fallo -> detener"; exit 1 }
    }
    & $A shell "touch /data/local/tmp/jw_guardian.stop" | Out-Null; Log "guardian en pausa durante el bisect (se reactiva al final)"
    $cv = "-ini:Engine:[ConsoleVariables]:"
    $etapas = [ordered]@{
        "base"       = "";
        "sin_escena" = "${cv}ShowFlag.Rendering=0"
    }
    $contenido = [ordered]@{
        "sin_oclusion"     = "${cv}r.AllowOcclusionQueries=0";
        "sin_precache_pso" = "${cv}r.PSOPrecaching=0";
        "sin_instancias"   = "${cv}ShowFlag.InstancedStaticMeshes=0 ${cv}ShowFlag.InstancedFoliage=0 ${cv}ShowFlag.InstancedGrass=0";
        "sin_translucidos" = "${cv}ShowFlag.Translucency=0";
        "sin_luces_locales"= "${cv}ShowFlag.PointLights=0 ${cv}ShowFlag.SpotLights=0";
        "sin_esqueletos"   = "${cv}ShowFlag.SkeletalMeshes=0"
    }
    $motor = [ordered]@{
        "msaa_1x"      = "${cv}r.MobileMSAA=1";
        "sin_hostquery"= "${cv}r.Vulkan.AllowHostQueryReset=0";
        "sin_rhithread"= "${cv}r.Vulkan.RHIThread=0"
    }
    if ($Variantes) { $etapas = [ordered]@{}; foreach ($v in $Variantes.Split(";")) { if ($v) { $n, $a = $v.Split("|", 2); $etapas[$n] = $a } }; $contenido = [ordered]@{}; $motor = [ordered]@{} }
    $primero = $true
    function Correr($nom, $args_) {
        & $A shell am force-stop $PK | Out-Null; Start-Sleep 3
        if ($args_) { & $A shell am start -n $ACT -e cmdline "'$args_'" | Out-Null } else { & $A shell am start -n $ACT | Out-Null }
        $r = Vigilar $nom $Minutos ($script:primero -and -not $NoEsperar); $script:primero = $false
        Log ("==== [{0}] {1} | {2} s | {3} | args: {4}" -f $nom, $r[0], $r[1], $r[2], $args_)
        return $r[0]
    }
    $res = @{}
    foreach ($n in $etapas.Keys) { $res[$n] = Correr $n $etapas[$n]; if ($res[$n] -eq "SIN_TRANSMISION") { break } }
    if ($res["base"] -eq "PASO") { Log "CONCLUSION: la configuracion TRANSMITIR3 (sin mapa de foveacion, proyeccion estandar) YA NO falla -> usar el APK Shipping TRANSMITIR3." }
    elseif ($res.ContainsKey("sin_escena")) {
        $siguiente = if ($res["sin_escena"] -eq "PASO") { Log "Sin dibujar la escena NO falla -> la causa esta en el CONTENIDO. Probando por clases."; $contenido } else { Log "Falla aun sin escena -> la causa es de MOTOR/visor. Probando ajustes de motor."; $motor }
        foreach ($n in $siguiente.Keys) { $res[$n] = Correr $n $siguiente[$n]; if ($res[$n] -eq "PASO") { Log "CONCLUSION: con '$n' NO falla -> esa es la pieza a corregir."; break } }
    }
    & $A shell am force-stop $PK | Out-Null
    & $A shell "rm -f /data/local/tmp/jw_guardian.stop" | Out-Null
    Log "==== fin del bisect. Reactiva el guardian reinstalando con el .bat FINAL (o corre 632)."
    exit 0
}
if ($Modo -eq "rapido") {
    # Bisect RAPIDO y automatico (sin celular): con los APK Development del 26-nov (OpenXR generico) la captura por scrcpy
    # colgaba la GPU en 1-5 s SIEMPRE, con la MISMA firma kgsl que hoy -> disparador rapido. 1) mapa VACIO (TEST_A):
    # si tambien cuelga, no es el contenido. 2) DIAG_1126 con cada variante: la que NO cuelga en -Minutos (def. 1) senala
    # la causa. Al final reinstala la version FINAL con 632 (guardian incluido). Visor con luz (seguimiento) o puesto.
    if ($Minutos -le 0) { $Minutos = 1 }
    $cv = "-ini:Engine:[ConsoleVariables]:"
    $plan = @(
        @("TEST_A_mapa_vacio_dev.apk", "vacio_base", ""),
        @("JatunWasiNawpakay-Development_DIAG_1126.apk", "base", ""),
        @("", "sin_escena", "${cv}ShowFlag.Rendering=0"),
        @("", "sin_capa_profundidad", "${cv}xr.OpenXRAllowDepthLayer=0"),
        @("", "sin_oclusion", "${cv}r.AllowOcclusionQueries=0"),
        # el perfil Oculus_Quest2 pone AdrenoOcclusionMode=1 (pase de oclusion aparte que RECARGA la profundidad resuelta);
        # los cvars del perfil solo se pisan con -DPCVars (prioridad de perfil), no con -ini:[ConsoleVariables]
        @("", "oclusion_modo0", "-DPCVars=r.Mobile.AdrenoOcclusionMode=0"),
        @("", "sin_desalojo_pso", "${cv}r.pso.evictiontime=0"),
        @("", "sin_sync2", "${cv}r.Vulkan.AllowSynchronization2=0"),
        @("", "sin_hostquery", "${cv}r.Vulkan.AllowHostQueryReset=0"),
        @("", "sin_luces_locales", "${cv}ShowFlag.PointLights=0 ${cv}ShowFlag.SpotLights=0"),
        @("", "sin_instancias", "${cv}ShowFlag.InstancedStaticMeshes=0 ${cv}ShowFlag.InstancedFoliage=0 ${cv}ShowFlag.InstancedGrass=0"),
        @("", "sin_estaticas", "${cv}ShowFlag.StaticMeshes=0"),
        @("", "sin_translucidos", "${cv}ShowFlag.Translucency=0"),
        @("", "sin_esqueletos", "${cv}ShowFlag.SkeletalMeshes=0")
    )
    $scr = { Start-Process "$D\scrcpy.exe" -ArgumentList "--no-control","--no-audio","--max-fps=20","--video-bit-rate=4M","--max-size=1024","--crop=1730:974:1934:450","--window-title=JW" -WorkingDirectory $D -PassThru -WindowStyle Minimized }
    foreach ($paso in $plan) {
        $apkN, $nom, $args_ = $paso
        if ($apkN) {
            Log "instalando $apkN"
            & $A shell am force-stop $PK | Out-Null
            $r = (& $A install -r "$APKS\$apkN" 2>&1 | Out-String)
            if ($r -notmatch 'Success') { & $A uninstall $PK | Out-Null; $r = (& $A install "$APKS\$apkN" 2>&1 | Out-String) }
            if ($r -notmatch 'Success') { Log "no se pudo instalar $apkN -> detener"; break }
            & $A shell "touch /data/local/tmp/jw_guardian.stop" | Out-Null
        }
        Get-Process scrcpy -ErrorAction SilentlyContinue | Stop-Process -Force
        & $A shell am force-stop $PK | Out-Null; Start-Sleep 3; & $A logcat -c
        $ep0 = Epoch
        if ($args_) { & $A shell am start -n $ACT -e cmdline "'$args_'" | Out-Null } else { & $A shell am start -n $ACT | Out-Null }
        # esperar a que dibuje: VrApi de su pid o contador de cuadros de UE > 60 (con poca luz no hay VrApi)
        $k = 0; $dib = $null
        while (-not $dib -and $k -lt 30) {
            Start-Sleep 3; $k++; $p = AppPid; $lg = LogDesde $ep0
            $dib = Dibuja $lg $p
            if (-not $dib) { $u = @($lg | Where-Object { $p -and $_ -match "^\s*[\d\.]+\s+$p\s" -and $_ -match '\]\[\s*(\d+)\]' }) | Select-Object -Last 1; if ($u -and "$u" -match '\]\[\s*(\d+)\]' -and [int]$matches[1] -gt 60) { $dib = "cuadro UE $($matches[1])" } }
        }
        if (-not $dib) { Log "==== [$nom] NO DIBUJA (sin seguimiento: pon el visor con luz) | args: $args_"; continue }
        Start-Sleep 6
        $sc = & $scr; $t0 = Get-Date; $res = "PASO"; $det = ""
        while (((Get-Date) - $t0).TotalMinutes -lt $Minutos) {
            Start-Sleep 4
            $f = FallasGPU (LogDesde $ep0)
            if ($f.Count) { $res = "FALLO"; $det = $f[0]; break }
            if (-not (AppPid)) { $res = "APP_CERRADA"; break }
        }
        $seg = [int]((Get-Date) - $t0).TotalSeconds
        Get-Process scrcpy -ErrorAction SilentlyContinue | Stop-Process -Force
        if ($res -ne "PASO") { (LogDesde $ep0 | Out-String) | Out-File "$B\639_logcat_rapido_${nom}_$hora.txt" -Encoding utf8 }
        Log ("==== [{0}] {1} a los {2} s con captura | antes: {3} | {4} | args: {5}" -f $nom, $res, $seg, $dib, $det, $args_)
        if ($res -eq "FALLO" -and (FallasGPU (LogDesde $ep0)).Count -gt 40) { Log "!!! TORMENTA de fallas: si el visor queda congelado, apagalo FISICO (boton izquierdo 30 s) y detengo aqui"; break }
    }
    & $A shell am force-stop $PK | Out-Null
    Log "reinstalando la version FINAL (632, con guardian)"
    & $A shell "rm -f /data/local/tmp/jw_guardian.stop" | Out-Null
    & powershell -ExecutionPolicy Bypass -File $S632 -Apk "$APKS\JatunWasiNawpakay-Shipping_TRANSMITIR_1201.apk" -Adb $A
    Log "==== fin del modo rapido: la primera variante con PASO (si base FALLO) senala la causa"
    exit 0
}
Log "Modo desconocido: $Modo (usa final, bisect o rapido)"; exit 2
