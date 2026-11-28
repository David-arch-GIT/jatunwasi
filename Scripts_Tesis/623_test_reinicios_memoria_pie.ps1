# 623_test_reinicios_memoria_pie.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-28
# Proposito: "que funcione HORAS sin morir": en una exposicion el recorrido se reinicia muchas veces (creditos + boton A
#   -> OpenLevel). Si cada reinicio dejara memoria u objetos sin liberar, tras horas el visor se quedaria sin memoria.
#   PIE (Convai APAGADO via 400): N ciclos de 449 "entrar" al salon -> creditos -> boton A inyectado -> mapa recargado.
#   Tras cada ciclo: memoria privada del editor (MB), actores del mundo de juego, AudioComponents vivos y UObjects
#   totales. Una tendencia creciente ciclo tras ciclo = fuga. Resultado: Saved/ClaudeBackups/623_resultado.json
param([int]$Ciclos = 8)
$S = "C:/UnrealProjects/JatunWasiNawpakay/Scripts_Tesis"; $DIR = "C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups"
$API = "http://localhost:8090/api/editor"; $LOG = "C:/UnrealProjects/JatunWasiNawpakay/Saved/Logs/JatunWasiNawpakay.log"
function Run-Py($code, $out) { $o = "$DIR/$out"; if (Test-Path $o) { Remove-Item $o }; Invoke-RestMethod -Uri "$API/execute_script" -Method Post -Body (@{script=$code} | ConvertTo-Json) -ContentType "application/json" -TimeoutSec 300 | Out-Null; $k=0; while (-not (Test-Path $o) -and $k -lt 240) { Start-Sleep -Milliseconds 250; $k++ }; if (Test-Path $o) { Get-Content $o -Raw | ConvertFrom-Json } }
$estado = @'
import unreal, json
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
p = unreal.GameplayStatics.get_player_pawn(w, 0) if w else None
cred = [c for c in p.get_components_by_class(unreal.SceneComponent) if c.get_name().startswith("CreditosFinal")] if p else []
open(r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/est623.json", "w").write(json.dumps({"t": round(unreal.GameplayStatics.get_time_seconds(w), 1) if w else -1, "creditos": cred[0].is_visible() if cred else None}))
'@
$cuenta = @'
import unreal, json
unreal.SystemLibrary.collect_garbage()
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
act = len(unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor)) if w else -1
aud = sum(1 for _ in unreal.ObjectIterator(unreal.AudioComponent))
mid = sum(1 for _ in unreal.ObjectIterator(unreal.MaterialInstanceDynamic))
wld = sum(1 for _ in unreal.ObjectIterator(unreal.World))
tot = sum(1 for _ in unreal.ObjectIterator(unreal.Object))
open(r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/cnt623.json", "w").write(json.dumps({"actores": act, "audio": aud, "mid": mid, "mundos": wld, "uobjects": tot}))
'@
Set-Content "$DIR/est623.py" $estado -Encoding utf8; Set-Content "$DIR/cnt623.py" $cuenta -Encoding utf8
$inyA = "import unreal`nw = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()`np = unreal.GameplayStatics.get_player_pawn(w, 0)`nok = unreal.JWEntradaVR.prueba_inyectar(p, 'BotonA', unreal.Vector(1, 0, 0))`nopen(r'$DIR/iny623.txt','w').write(str(ok))"
function Mem() { $p = Get-Process UnrealEditor | Sort-Object WorkingSet64 -Desc | Select-Object -First 1; [math]::Round($p.PrivateMemorySize64 / 1MB) }
$logStart = (Get-Item $LOG).Length
Run-Py "PHASE='convai_off'`nexec(open(r'$S/400_ue_test_locomocion_pie.py', encoding='utf-8-sig').read())" "test400_convai_off.json" | Out-Null
Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"start"}' -ContentType "application/json" -TimeoutSec 60 | Out-Null
$k = 0; do { Start-Sleep 1; $k++; $st = Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"status"}' -ContentType "application/json" } while (-not $st.pie_active -and $k -lt 60)
Start-Sleep 8
$filas = New-Object System.Collections.ArrayList
$c0 = Run-Py "exec(open(r'$DIR/cnt623.py', encoding='utf-8-sig').read())" "cnt623.json"
[void]$filas.Add([ordered]@{ciclo = 0; mem_mb = (Mem); actores = $c0.actores; audio = $c0.audio; mid = $c0.mid; mundos = $c0.mundos; uobjects = $c0.uobjects; reinicio = "-"})
"ciclo 0: mem=$((Mem)) MB actores=$($c0.actores) audio=$($c0.audio) mid=$($c0.mid) mundos=$($c0.mundos) uobjects=$($c0.uobjects)"
for ($i = 1; $i -le $Ciclos; $i++) {
    Run-Py "PHASE='entrar'`nexec(open(r'$S/449_ue_test_final_pie.py', encoding='utf-8-sig').read())" "test449_entrar.json" | Out-Null
    $k = 0; do { Start-Sleep 1; $k++; $e = Run-Py "exec(open(r'$DIR/est623.py', encoding='utf-8-sig').read())" "est623.json" } while (-not $e.creditos -and $k -lt 90)
    Start-Sleep 6
    $tAntes = $e.t
    Run-Py $inyA "iny623.txt" | Out-Null
    Start-Sleep 12
    $d = Run-Py "exec(open(r'$DIR/est623.py', encoding='utf-8-sig').read())" "est623.json"
    $reinicio = if ($d -and $d.t -lt $tAntes) { "OK (t $tAntes -> $($d.t))" } else { "NO (t=$($d.t))" }
    $c = Run-Py "exec(open(r'$DIR/cnt623.py', encoding='utf-8-sig').read())" "cnt623.json"
    $m = Mem
    [void]$filas.Add([ordered]@{ciclo = $i; mem_mb = $m; actores = $c.actores; audio = $c.audio; mid = $c.mid; mundos = $c.mundos; uobjects = $c.uobjects; reinicio = $reinicio})
    "ciclo ${i}: reinicio $reinicio | mem=$m MB actores=$($c.actores) audio=$($c.audio) mid=$($c.mid) mundos=$($c.mundos) uobjects=$($c.uobjects)"
}
Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"stop"}' -ContentType "application/json" -TimeoutSec 30 | Out-Null
Start-Sleep 5
Run-Py "PHASE='convai_on'`nexec(open(r'$S/400_ue_test_locomocion_pie.py', encoding='utf-8-sig').read())" "test400_convai_on.json" | Out-Null
$fs = [IO.File]::Open($LOG, 'Open', 'Read', 'ReadWrite'); $fs.Seek($logStart, 'Begin') | Out-Null; $rd = New-Object IO.StreamReader($fs); $delta = $rd.ReadToEnd(); $rd.Close()
$err = @($delta -split "`n" | Where-Object { $_ -match "Blueprint Runtime|Accessed None|Error: |Fatal|ensure" })
"errores en el log durante la prueba: $($err.Count)"; $err | Select-Object -First 15
@{filas = $filas; errores = $err.Count; muestra_errores = @($err | Select-Object -First 30)} | ConvertTo-Json -Depth 4 | Set-Content "$DIR/623_resultado.json" -Encoding utf8
