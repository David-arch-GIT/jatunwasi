# 580_test_leyendas_simulate.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: la usuaria probo con SIMULATE (sin jugador) y ve las leyendas quietas. Se reproduce: Convai apagado (400),
#   Simulate 30 s, muestreo del estado del paseo (UJWPaseoCriatura.Estado), posicion, animacion y mano de cada Cria_*.
$S = "C:/UnrealProjects/JatunWasiNawpakay/Scripts_Tesis"; $DIR = "C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups"
$API = "http://localhost:8090/api/editor"; $LOG = "C:/UnrealProjects/JatunWasiNawpakay/Saved/Logs/JatunWasiNawpakay.log"
function Run-Py($code, $out) { $o = "$DIR/$out"; if (Test-Path $o) { Remove-Item $o }; Invoke-RestMethod -Uri "$API/execute_script" -Method Post -Body (@{script=$code} | ConvertTo-Json) -ContentType "application/json" -TimeoutSec 300 | Out-Null; $k=0; while (-not (Test-Path $o) -and $k -lt 120) { Start-Sleep -Milliseconds 250; $k++ }; if (Test-Path $o) { Get-Content $o -Raw | ConvertFrom-Json } }
$leer = @"
import unreal, json
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
r = {'t': round(unreal.GameplayStatics.get_time_seconds(w), 1) if w else None, 'mundo': w.get_name() if w else None}
if w:
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
        n = a.get_actor_label()
        if n.startswith('Cria_'):
            c = a.get_components_by_class(unreal.JWPaseoCriatura)
            sk = a.get_components_by_class(unreal.SkeletalMeshComponent)[0]
            L = a.get_actor_location()
            mano = [h for h in [str(sk.get_bone_name(i)) for i in range(sk.get_num_bones())] if h.endswith('RightHand')]
            hm = sk.get_socket_location(mano[0]) if mano else L
            r[n] = {'estado': c[0].estado() if c else None, 'actor': [round(L.x), round(L.y)], 'mano': [round(hm.x, 1), round(hm.y, 1), round(hm.z, 1)],
                    'tick': c[0].is_component_tick_enabled() if c else None, 'playing': sk.is_playing(), 'mesh': sk.get_editor_property('skeletal_mesh_asset').get_name()}
open(r'$DIR/l580.json','w').write(json.dumps(r))
"@
$logStart = (Get-Item $LOG).Length
Run-Py "PHASE='convai_off'`nexec(open(r'$S/400_ue_test_locomocion_pie.py', encoding='utf-8-sig').read())" "test400_convai_off.json" | Out-Null
Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"start","simulate":true}' -ContentType "application/json" -TimeoutSec 60 | Out-Null
$k = 0; do { Start-Sleep 1; $k++; $st = Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"status"}' -ContentType "application/json" } while (-not $st.pie_active -and $k -lt 60)
"estado sesion: " + ($st | ConvertTo-Json -Compress)
Start-Sleep 3
$M = New-Object System.Collections.ArrayList
for ($i = 0; $i -lt 30; $i++) { $l = Run-Py $leer "l580.json"; [void]$M.Add($l); Start-Sleep -Milliseconds 800 }
Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"stop"}' -ContentType "application/json" -TimeoutSec 30 | Out-Null
Start-Sleep 5
$on = Run-Py "PHASE='convai_on'`nexec(open(r'$S/400_ue_test_locomocion_pie.py', encoding='utf-8-sig').read())" "test400_convai_on.json"
$fs = [IO.File]::Open($LOG, 'Open', 'Read', 'ReadWrite'); $fs.Seek($logStart, 'Begin') | Out-Null; $rd = New-Object IO.StreamReader($fs); $delta = $rd.ReadToEnd(); $rd.Close()
$M | ConvertTo-Json -Depth 5 | Set-Content "$DIR/test580_muestras.json" -Encoding utf8
"mundo: " + $M[0].mundo
foreach ($nm in "Cria_Karisiri", "Cria_Condenado", "Cria_Duende") {
    "=== $nm (malla " + $M[0].$nm.mesh + ")"
    $M | Select-Object -Index 0,5,10,15,20,25,29 | ForEach-Object { $x = $_.$nm; "$($_.t) | $($x.estado) | actor=$($x.actor -join ';') mano=$($x.mano -join ';') tick=$($x.tick) play=$($x.playing)" }
}
"errores: " + (@($delta -split "`n" | Where-Object { $_ -match "Blueprint Runtime|Accessed None|LogScript: Error" }).Count)
@($delta -split "`n" | Where-Object { $_ -match "Blueprint Runtime|Accessed None|LogScript: Error" }) | Select-Object -First 3
"convai_on: " + (($on.flags | ForEach-Object { $_ -join ':' }) -join ', ')
