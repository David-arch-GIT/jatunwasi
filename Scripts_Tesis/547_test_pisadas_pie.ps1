# 547_test_pisadas_pie.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-25
# Proposito: prueba PIE (Convai APAGADO via 400) de las pisadas por superficie (546):
#   1) superficie detectada en puntos del recorrido (proyectados al NavMesh = donde pisa el visitante)
#   2) caminar con la palanca (inyeccion) por la plaza, el sendero y la hacienda: los pasos deben sonar.
$S = "C:/UnrealProjects/JatunWasiNawpakay/Scripts_Tesis"; $DIR = "C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups"
$API = "http://localhost:8090/api/editor"; $LOG = "C:/UnrealProjects/JatunWasiNawpakay/Saved/Logs/JatunWasiNawpakay.log"
function Run-Py($code, $out) { $o = "$DIR/$out"; if (Test-Path $o) { Remove-Item $o }; Invoke-RestMethod -Uri "$API/execute_script" -Method Post -Body (@{script=$code} | ConvertTo-Json) -ContentType "application/json" -TimeoutSec 300 | Out-Null; $k=0; while (-not (Test-Path $o) -and $k -lt 120) { Start-Sleep -Milliseconds 250; $k++ }; if (Test-Path $o) { Get-Content $o -Raw | ConvertFrom-Json } }
$sup = @"
import unreal, json
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
p = unreal.GameplayStatics.get_player_pawn(w, 0)
c = p.get_components_by_class(unreal.JWPisadas)[0]
PTS = {'plaza_centro': (383, -950, 30), 'plaza_camino': (0, 494, 20), 'sendero_templo': (171, 3192, 10), 'atrio_templo': (50, 9550, 10),
       'nave_templo': (0, 11500, 10), 'presbiterio': (0, 13000, 30), 'sendero_convento': (3325, 1311, 10), 'convento_claustro': (6300, 5000, 20),
       'convento_galeria': (5950, 4250, 24), 'sendero_hacienda': (-4940, 0, 10), 'hacienda_entrada': (-7250, -820, 60), 'hacienda_patio': (-7000, -2500, 60),
       'hacienda_galeria': (-7600, -2700, 60), 'hacienda_cuarto': (-6350, -1450, 60), 'hacienda_salon_2p': (-8375, -1600, 445), 'bosque': (-3000, 3000, 40)}
r = {}
for n, (x, y, z) in PTS.items():
    q = unreal.NavigationSystemV1.project_point_to_navigation(w, unreal.Vector(x, y, z), None, None, unreal.Vector(150, 150, 200))
    q = q[0] if isinstance(q, tuple) else q
    pt = q if q is not None else unreal.Vector(x, y, z)
    r[n] = [('nav' if q is not None else 'sin-nav'), round(pt.z), c.superficie_en(pt)]
r['estado'] = c.estado()
open(r'$DIR/s547.json','w').write(json.dumps(r))
"@
$colocar = @"
import unreal, json
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
p = unreal.GameplayStatics.get_player_pawn(w, 0); pc = unreal.GameplayStatics.get_player_controller(w, 0)
q = unreal.NavigationSystemV1.project_point_to_navigation(w, unreal.Vector(X, Y, Z), None, None, unreal.Vector(150, 150, 300))
q = q[0] if isinstance(q, tuple) else q
p.set_actor_location(q, False, True); p.set_actor_rotation(unreal.Rotator(0, 0, YAW), True); pc.set_control_rotation(unreal.Rotator(0, 0, YAW))
c = p.get_components_by_class(unreal.JWPisadas)[0]
open(r'$DIR/c547.json','w').write(json.dumps({'estado': c.estado()}))
"@
$est = "import unreal, json`nw = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()`np = unreal.GameplayStatics.get_player_pawn(w, 0)`nc = p.get_components_by_class(unreal.JWPisadas)[0]`nL = p.get_actor_location()`nopen(r'$DIR/e547.json','w').write(json.dumps({'estado': c.estado(), 'pawn': [round(L.x), round(L.y), round(L.z)]}))"
function Caminar($seg) {
  Run-Py "PHASE='mover_cont'`nVX=0`nVY=1`nexec(open(r'$S/501_ue_test_entrada_inyectada_pie.py', encoding='utf-8-sig').read())" "test501_mover_cont.json" | Out-Null
  Start-Sleep $seg
  Run-Py "PHASE='mover_stop'`nVX=0`nVY=0`nexec(open(r'$S/501_ue_test_entrada_inyectada_pie.py', encoding='utf-8-sig').read())" "test501_mover_stop.json" | Out-Null
  Start-Sleep 1
  Run-Py $est "e547.json"
}
$logStart = (Get-Item $LOG).Length
Run-Py "PHASE='convai_off'`nexec(open(r'$S/400_ue_test_locomocion_pie.py', encoding='utf-8-sig').read())" "test400_convai_off.json" | Out-Null
Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"start"}' -ContentType "application/json" -TimeoutSec 60 | Out-Null
$k = 0; do { Start-Sleep 1; $k++; $st = Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"status"}' -ContentType "application/json" } while (-not $st.pie_active -and $k -lt 60)
Start-Sleep 8
$R = [ordered]@{}
$R.superficies = Run-Py $sup "s547.json"
Run-Py ("X=383`nY=-950`nZ=30`nYAW=90`n" + $colocar) "c547.json" | Out-Null; Start-Sleep 1; $R.camina_plaza = Caminar 3
Run-Py ("X=171`nY=2600`nZ=10`nYAW=90`n" + $colocar) "c547.json" | Out-Null; Start-Sleep 1; $R.camina_sendero = Caminar 3
Run-Py ("X=-8375`nY=-1700`nZ=445`nYAW=90`n" + $colocar) "c547.json" | Out-Null; Start-Sleep 1; $R.camina_salon = Caminar 2
Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"stop"}' -ContentType "application/json" -TimeoutSec 30 | Out-Null
Start-Sleep 5
$on = Run-Py "PHASE='convai_on'`nexec(open(r'$S/400_ue_test_locomocion_pie.py', encoding='utf-8-sig').read())" "test400_convai_on.json"
$fs = [IO.File]::Open($LOG, 'Open', 'Read', 'ReadWrite'); $fs.Seek($logStart, 'Begin') | Out-Null; $rd = New-Object IO.StreamReader($fs); $delta = $rd.ReadToEnd(); $rd.Close()
$R.superficies.PSObject.Properties | ForEach-Object { "$($_.Name): $($_.Value -join ' | ')" }
"plaza:   $($R.camina_plaza.estado) $($R.camina_plaza.pawn -join ',')"
"sendero: $($R.camina_sendero.estado) $($R.camina_sendero.pawn -join ',')"
"salon:   $($R.camina_salon.estado) $($R.camina_salon.pawn -join ',')"
"errores: " + (@($delta -split "`n" | Where-Object { $_ -match "Blueprint Runtime|Accessed None|\[Compiler\]|LogPython: Error" }).Count)
"convai_on: " + (($on.flags | ForEach-Object { $_ -join ':' }) -join ', ')
