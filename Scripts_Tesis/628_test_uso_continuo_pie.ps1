# 628_test_uso_continuo_pie.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-30
# Proposito: "que funcione HORAS sin morir": PIE continuo de N minutos (Convai APAGADO via 400). El visitante recorre
#   en bucle plaza -> templo -> convento -> hacienda (teletransporte del pawn a cada zona, 30 s por zona), lo que
#   activa narraciones, cartelas cercanas, criaturas, sonidos y luciernagas. Cada 2 min: memoria privada del editor,
#   actores del mundo, AudioComponents vivos, componentes de audio SONANDO, UObjects y tiempo de juego.
#   Una tendencia creciente sostenida = fuga (en el visor, tras horas, = cierre por memoria).
#   Resultado: Saved/ClaudeBackups/628_resultado.json + tabla en consola.
param([int]$Minutos = 30)
$S = "C:/UnrealProjects/JatunWasiNawpakay/Scripts_Tesis"; $DIR = "C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups"
$API = "http://localhost:8090/api/editor"; $LOG = "C:/UnrealProjects/JatunWasiNawpakay/Saved/Logs/JatunWasiNawpakay.log"
function Run-Py($code, $out) { $o = "$DIR/$out"; if (Test-Path $o) { Remove-Item $o }; Invoke-RestMethod -Uri "$API/execute_script" -Method Post -Body (@{script=$code} | ConvertTo-Json) -ContentType "application/json" -TimeoutSec 300 | Out-Null; $k=0; while (-not (Test-Path $o) -and $k -lt 240) { Start-Sleep -Milliseconds 250; $k++ }; if (Test-Path $o) { Get-Content $o -Raw | ConvertFrom-Json } }
$mover = @'
import unreal, json
ZONAS = {"plaza": (391, -677, 120), "templo": (50, 9550, 120), "convento": (5950, 4250, 120), "hacienda": (-7250, -820, 120)}
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
p = unreal.GameplayStatics.get_player_pawn(w, 0)
z = ZONA
ok = p.set_actor_location(unreal.Vector(*ZONAS[z]), False, True) if p else None
open(r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/mov628.json", "w").write(json.dumps({"zona": z, "ok": bool(p)}))
'@
$cuenta = @'
import unreal, json
unreal.SystemLibrary.collect_garbage()
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
act = len(unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor)) if w else -1
auds = [a for a in unreal.ObjectIterator(unreal.AudioComponent)]
son = sum(1 for a in auds if a.get_world() == w and a.is_playing())
tot = sum(1 for _ in unreal.ObjectIterator(unreal.Object))
open(r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/cnt628.json", "w").write(json.dumps({"t": round(unreal.GameplayStatics.get_time_seconds(w), 0) if w else -1, "actores": act, "audio": len(auds), "sonando": son, "uobjects": tot}))
'@
Set-Content "$DIR/mov628.py" $mover -Encoding utf8; Set-Content "$DIR/cnt628.py" $cuenta -Encoding utf8
function Mem() { $p = Get-Process UnrealEditor | Sort-Object WorkingSet64 -Desc | Select-Object -First 1; [math]::Round($p.PrivateMemorySize64 / 1MB) }
$logStart = (Get-Item $LOG).Length
Run-Py "PHASE='convai_off'`nexec(open(r'$S/400_ue_test_locomocion_pie.py', encoding='utf-8-sig').read())" "test400_convai_off.json" | Out-Null
Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"start"}' -ContentType "application/json" -TimeoutSec 60 | Out-Null
$k = 0; do { Start-Sleep 1; $k++; $st = Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"status"}' -ContentType "application/json" } while (-not $st.pie_active -and $k -lt 60)
Start-Sleep 8
$filas = New-Object System.Collections.ArrayList
$zonas = @("plaza", "templo", "convento", "hacienda"); $iz = 0
$t0 = Get-Date; $proxMed = 0
while (((Get-Date) - $t0).TotalMinutes -lt $Minutos) {
    $min = ((Get-Date) - $t0).TotalMinutes
    if ($min -ge $proxMed) {
        $c = Run-Py "exec(open(r'$DIR/cnt628.py', encoding='utf-8-sig').read())" "cnt628.json"
        $m = Mem
        $f = [ordered]@{min = [math]::Round($min, 1); mem_mb = $m; t_juego = $c.t; actores = $c.actores; audio = $c.audio; sonando = $c.sonando; uobjects = $c.uobjects}
        [void]$filas.Add($f); "min {0,5} | mem {1} MB | t {2} | actores {3} | audio {4} (sonando {5}) | uobjects {6}" -f $f.min, $m, $c.t, $c.actores, $c.audio, $c.sonando, $c.uobjects
        $proxMed += 2
    }
    $z = $zonas[$iz % 4]; $iz++
    Run-Py "ZONA='$z'`nexec(open(r'$DIR/mov628.py', encoding='utf-8-sig').read())" "mov628.json" | Out-Null
    Start-Sleep 30
}
$st = Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"status"}' -ContentType "application/json"
"PIE sigue activo al final: $($st.pie_active)"
Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"stop"}' -ContentType "application/json" -TimeoutSec 30 | Out-Null
Start-Sleep 5
Run-Py "PHASE='convai_on'`nexec(open(r'$S/400_ue_test_locomocion_pie.py', encoding='utf-8-sig').read())" "test400_convai_on.json" | Out-Null
$fs = [IO.File]::Open($LOG, 'Open', 'Read', 'ReadWrite'); $fs.Seek($logStart, 'Begin') | Out-Null; $rd = New-Object IO.StreamReader($fs); $delta = $rd.ReadToEnd(); $rd.Close()
$err = @($delta -split "`n" | Where-Object { $_ -match "Blueprint Runtime|Accessed None|Fatal|Error: " -and $_ -notmatch "ProjectSetupTool|8090|HttpServerModule" })
"errores en el log: $($err.Count)"; $err | Select-Object -First 10
@{filas = $filas; errores = $err.Count; muestra = @($err | Select-Object -First 30)} | ConvertTo-Json -Depth 4 | Set-Content "$DIR/628_resultado.json" -Encoding utf8
