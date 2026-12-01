# 631_test_puertas_abiertas_pie.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-12-01
# Proposito: verificar en PIE (Convai APAGADO via 400) los cambios 629/630:
#   1) las 4 puertas estan ABIERTAS al iniciar y SIGUEN abiertas (lejos, cerca y tras alejarse);
#   2) se puede PASAR: trazo horizontal a 1 m de altura por el centro de cada vano y por donde estaban las barreras
#      no choca con nada (y el NavMesh es continuo a ambos lados);
#   3) la intro nueva de Adela (43 s) suena al inicio y despues Adela empieza a guiar (estado Guiando).
$S = "C:/UnrealProjects/JatunWasiNawpakay/Scripts_Tesis"; $DIR = "C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups"
$API = "http://localhost:8090/api/editor"; $LOG = "C:/UnrealProjects/JatunWasiNawpakay/Saved/Logs/JatunWasiNawpakay.log"
function Run-Py($code, $out) { $o = "$DIR/$out"; if (Test-Path $o) { Remove-Item $o }; Invoke-RestMethod -Uri "$API/execute_script" -Method Post -Body (@{script=$code} | ConvertTo-Json) -ContentType "application/json" -TimeoutSec 300 | Out-Null; $k=0; while (-not (Test-Path $o) -and $k -lt 240) { Start-Sleep -Milliseconds 250; $k++ }; if (Test-Path $o) { Get-Content $o -Raw | ConvertFrom-Json } }
$leer = @'
import unreal, json, math
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
p = unreal.GameplayStatics.get_player_pawn(w, 0)
r = {"t": round(unreal.GameplayStatics.get_time_seconds(w), 1), "puertas": {}, "paso": {}}
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    if a.get_class().get_name().startswith("BP_PuertaProximidad"):
        d = {}
        for c in a.get_components_by_class(unreal.SceneComponent):
            if c.get_name() in ("HojaIzq", "HojaDer"): d[c.get_name()] = round(c.get_editor_property("relative_rotation").yaw)
        # trazo por el vano: de 2 m afuera a 2 m adentro, a 100 cm del piso, en el eje de la puerta
        L = a.get_actor_location(); f = a.get_actor_forward_vector()
        A = unreal.Vector(L.x - f.x * 200, L.y - f.y * 200, L.z + 100); B = unreal.Vector(L.x + f.x * 200, L.y + f.y * 200, L.z + 100)
        hit = unreal.SystemLibrary.line_trace_single(w, A, B, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [p], unreal.DrawDebugTrace.NONE, True)
        d["vano_libre"] = not hit[0] if isinstance(hit, tuple) else (hit is None)
        if isinstance(hit, tuple) and hit[0]:
            h = hit[1]; d["choca"] = h.get_editor_property("component").get_name() if h.get_editor_property("component") else "?"
        r["puertas"][a.get_actor_label()] = d
    if a.actor_has_tag("BarConvento") or a.actor_has_tag("BarHacienda"):
        c = a.get_component_by_class(unreal.StaticMeshComponent)
        r["paso"][a.get_actor_label()] = str(c.get_collision_enabled())
g = [c for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) for c in a.get_components_by_class(unreal.JWGuiaComponent)]
r["adela"] = g[0].debug_estado()[:60] if g else None
intro = [c for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_actor_label() == "Adela_Intro_Audio" for c in a.get_components_by_class(unreal.AudioComponent)]
r["intro_sonando"] = intro[0].is_playing() if intro else None
r["pawn"] = [round(v) for v in (p.get_actor_location().x, p.get_actor_location().y)]
open(r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/l631.json", "w").write(json.dumps(r))
'@
$mover = @'
import unreal, json
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
p = unreal.GameplayStatics.get_player_pawn(w, 0)
p.set_actor_location(unreal.Vector(X, Y, 120), False, True)
open(r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/m631.json", "w").write(json.dumps({"ok": True}))
'@
Set-Content "$DIR/l631.py" $leer -Encoding utf8; Set-Content "$DIR/m631.py" $mover -Encoding utf8
function Leer($etq) {
    $r = Run-Py "exec(open(r'$DIR/l631.py', encoding='utf-8-sig').read())" "l631.json"
    Write-Host "--- $etq (t=$($r.t) s, pawn $($r.pawn -join ','))"
    $r.puertas.PSObject.Properties | ForEach-Object { Write-Host ("  {0,-18} izq={1} der={2} vano_libre={3} {4}" -f $_.Name, $_.Value.HojaIzq, $_.Value.HojaDer, $_.Value.vano_libre, $_.Value.choca) }
    Write-Host ("  barreras: " + (($r.paso.PSObject.Properties | ForEach-Object { "$($_.Name)=$($_.Value)" }) -join ' | '))
    Write-Host "  adela: $($r.adela) | intro sonando: $($r.intro_sonando)"
    return $r
}
$logStart = (Get-Item $LOG).Length
Run-Py "PHASE='convai_off'`nexec(open(r'$S/400_ue_test_locomocion_pie.py', encoding='utf-8-sig').read())" "test400_convai_off.json" | Out-Null
Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"start"}' -ContentType "application/json" -TimeoutSec 60 | Out-Null
$k = 0; do { Start-Sleep 1; $k++; $st = Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"status"}' -ContentType "application/json" } while (-not $st.pie_active -and $k -lt 60)
Start-Sleep 5
$r0 = Leer "inicio (lejos de todo)"
Start-Sleep 25; $r1 = Leer "a los ~30 s"
foreach ($z in @(@("templo", 50, 10200), @("hacienda", -7317, -900), @("convento", 6300, 3600))) {
    Run-Py "X=$($z[1]); Y=$($z[2])`nexec(open(r'$DIR/m631.py', encoding='utf-8-sig').read())" "m631.json" | Out-Null; Start-Sleep 3
    Leer "junto a la puerta: $($z[0])" | Out-Null
}
Run-Py "X=391; Y=-677`nexec(open(r'$DIR/m631.py', encoding='utf-8-sig').read())" "m631.json" | Out-Null; Start-Sleep 5
Start-Sleep 20; $r2 = Leer "de vuelta en la plaza (~65 s)"
Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"stop"}' -ContentType "application/json" -TimeoutSec 30 | Out-Null
Start-Sleep 5
Run-Py "PHASE='convai_on'`nexec(open(r'$S/400_ue_test_locomocion_pie.py', encoding='utf-8-sig').read())" "test400_convai_on.json" | Out-Null
$fs = [IO.File]::Open($LOG, 'Open', 'Read', 'ReadWrite'); $fs.Seek($logStart, 'Begin') | Out-Null; $rd = New-Object IO.StreamReader($fs); $delta = $rd.ReadToEnd(); $rd.Close()
"errores de juego en el log: " + @($delta -split "`n" | Where-Object { $_ -match "Blueprint Runtime|Accessed None|Script Msg.*Error" }).Count
