# 578_test_leyendas_nuevas_pie.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: prueba PIE (Convai APAGADO via 400) de las 3 leyendas nuevas (572-576):
#   por cada una, visitante a ~14 m: (a) SIN mirarla 18 s -> Karisiri/Condenado pasean (Walk al moverse, Idle en pausa),
#   Duende quieto saludando (la mano se mueve, el actor no); (b) MIRANDOLA 12 s -> acercamiento del BP
#   (Karisiri/Condenado 25 %, Duende 0 = solo gira). Captura del PIE en cada una. Errores del log.
#   v2: el visitante se coloca proyectado al NavMesh (en v1 Condenado/Duende quedaron fuera: camara 0,0,0).
$S = "C:/UnrealProjects/JatunWasiNawpakay/Scripts_Tesis"; $DIR = "C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups"
$CAP = "$DIR/leyendas_capturas"; New-Item -ItemType Directory -Force $CAP | Out-Null
$API = "http://localhost:8090/api/editor"; $LOG = "C:/UnrealProjects/JatunWasiNawpakay/Saved/Logs/JatunWasiNawpakay.log"
function Run-Py($code, $out) { $o = "$DIR/$out"; if (Test-Path $o) { Remove-Item $o }; Invoke-RestMethod -Uri "$API/execute_script" -Method Post -Body (@{script=$code} | ConvertTo-Json) -ContentType "application/json" -TimeoutSec 300 | Out-Null; $k=0; while (-not (Test-Path $o) -and $k -lt 120) { Start-Sleep -Milliseconds 250; $k++ }; if (Test-Path $o) { Get-Content $o -Raw | ConvertFrom-Json } }
function Captura($n) { try { $r = Invoke-RestMethod -Uri "$API/capture_viewport" -Method Post -Body '{}' -ContentType "application/json" -TimeoutSec 60; [IO.File]::WriteAllBytes("$CAP/$n", [Convert]::FromBase64String($r.image_base64)) } catch {} }
$colocar = @"
import unreal, json, math
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
p = unreal.GameplayStatics.get_player_pawn(w, 0); pc = unreal.GameplayStatics.get_player_controller(w, 0)
d = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_actor_label() == CRIA][0]
L = d.get_actor_location()
# visitante SOBRE el NavMesh (fuera de el la camara reporta 0,0,0): se prueban 16 rumbos a ~DX y se proyecta al NavMesh
pos = None
for k in range(16):
    ang = math.radians(k * 22.5)
    T = unreal.Vector(L.x + math.cos(ang) * DX, L.y + math.sin(ang) * DX, L.z)
    q = unreal.NavigationSystemV1.project_point_to_navigation(w, T, None, None, unreal.Vector(500, 500, 400))
    if q and 900 < math.hypot(q.x - L.x, q.y - L.y) < 2000:
        pos = q; break
if pos is None:
    pos = unreal.NavigationSystemV1.get_random_reachable_point_in_radius(w, L, 2000.0) or unreal.Vector(L.x + DX, L.y, L.z)
DX = pos.x - L.x; DY = pos.y - L.y
if not MIRAR:
    DX, DY = -DX, -DY  # mirar hacia afuera
p.set_actor_location(unreal.Vector(pos.x, pos.y, pos.z + 100), False, True)
cm = unreal.GameplayStatics.get_player_camera_manager(w, 0)
if MIRAR:
    rot = unreal.MathLibrary.find_look_at_rotation(p.get_actor_location() + unreal.Vector(0, 0, 100), d.get_actor_location() + unreal.Vector(0, 0, 40))
else:
    rot = unreal.Rotator(pitch=0.0, yaw=math.degrees(math.atan2(-DY, -DX)), roll=0.0)
p.set_actor_rotation(unreal.Rotator(pitch=0.0, yaw=rot.yaw, roll=0.0), True); pc.set_control_rotation(rot)
open(r'$DIR/c578.json','w').write(json.dumps({'ok': True}))
"@
$leer = @"
import unreal, json
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
r = {'t': round(unreal.GameplayStatics.get_time_seconds(w), 1)}
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    n = a.get_actor_label()
    if n.startswith('Cria_'):
        c = a.get_components_by_class(unreal.JWPaseoCriatura)
        sk = a.get_components_by_class(unreal.SkeletalMeshComponent)[0]
        m = sk.get_world_location(); L = a.get_actor_location()
        mano = [h for h in [str(sk.get_bone_name(i)) for i in range(sk.get_num_bones())] if h.endswith('RightHand')]
        hm = sk.get_socket_location(mano[0]) if mano else m
        r[n] = {'estado': c[0].estado() if c else None, 'actor': [round(L.x), round(L.y), round(L.z)], 'malla': [round(m.x), round(m.y), round(m.z)],
                'mano': [round(hm.x, 1), round(hm.y, 1), round(hm.z, 1)], 'yaw_malla': round(sk.get_world_rotation().yaw, 1),
                'act': a.get_editor_property('Activado'), 'mt': round(a.get_editor_property('MiradaT'), 1), 'playing': sk.is_playing()}
cm = unreal.GameplayStatics.get_player_camera_manager(w, 0)
r['cam'] = [round(cm.get_camera_location().x), round(cm.get_camera_location().y), round(cm.get_camera_location().z)]
open(r'$DIR/l578.json','w').write(json.dumps(r))
"@
$logStart = (Get-Item $LOG).Length
Run-Py "PHASE='convai_off'`nexec(open(r'$S/400_ue_test_locomocion_pie.py', encoding='utf-8-sig').read())" "test400_convai_off.json" | Out-Null
Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"start"}' -ContentType "application/json" -TimeoutSec 60 | Out-Null
$k = 0; do { Start-Sleep 1; $k++; $st = Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"status"}' -ContentType "application/json" } while (-not $st.pie_active -and $k -lt 60)
Start-Sleep 6
$TODO = @{}
foreach ($cr in @(@("Cria_Karisiri", 1400, 0), @("Cria_Condenado", 1300, 0), @("Cria_Duende", 1100, 0))) {
    $nm = $cr[0]; $M = New-Object System.Collections.ArrayList
    Run-Py ("CRIA='$nm'; DX=$($cr[1]); DY=$($cr[2]); MIRAR=False`n" + $colocar) "c578.json" | Out-Null
    for ($i = 0; $i -lt 24; $i++) { $l = Run-Py $leer "l578.json"; [void]$M.Add($l); Start-Sleep -Milliseconds 650 }
    Run-Py ("CRIA='$nm'; DX=$($cr[1]); DY=$($cr[2]); MIRAR=True`n" + $colocar) "c578.json" | Out-Null
    Start-Sleep 1; Captura "PIE_$nm.png"
    for ($i = 0; $i -lt 16; $i++) { $l = Run-Py $leer "l578.json"; [void]$M.Add($l); Start-Sleep -Milliseconds 650 }
    Captura "PIE_${nm}_mirando.png"
    $TODO[$nm] = $M
}
Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"stop"}' -ContentType "application/json" -TimeoutSec 30 | Out-Null
Start-Sleep 5
$on = Run-Py "PHASE='convai_on'`nexec(open(r'$S/400_ue_test_locomocion_pie.py', encoding='utf-8-sig').read())" "test400_convai_on.json"
$fs = [IO.File]::Open($LOG, 'Open', 'Read', 'ReadWrite'); $fs.Seek($logStart, 'Begin') | Out-Null; $rd = New-Object IO.StreamReader($fs); $delta = $rd.ReadToEnd(); $rd.Close()
$TODO | ConvertTo-Json -Depth 6 | Set-Content "$DIR/test578_muestras.json" -Encoding utf8
foreach ($nm in "Cria_Karisiri", "Cria_Condenado", "Cria_Duende") {
    "=== $nm"
    $TODO[$nm] | Select-Object -Index 0,4,8,12,16,20,23,25,30,35,39 | ForEach-Object { $x = $_.$nm; "$($_.t) | $($x.estado) | actor=$($x.actor -join ',') mano=$($x.mano -join ',') yaw=$($x.yaw_malla) act=$($x.act) mt=$($x.mt) play=$($x.playing) cam=$($_.cam -join ',')" }
}
"errores: " + (@($delta -split "`n" | Where-Object { $_ -match "Blueprint Runtime|Accessed None|\[Compiler\]|LogPython: Error|LogScript: Error" }).Count)
@($delta -split "`n" | Where-Object { $_ -match "Blueprint Runtime|Accessed None|LogScript: Error" }) | Select-Object -First 5
"convai_on: " + (($on.flags | ForEach-Object { $_ -join ':' }) -join ', ')

