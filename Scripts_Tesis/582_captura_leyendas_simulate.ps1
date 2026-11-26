# 582_captura_leyendas_simulate.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: prueba visual en SIMULATE (como la usuaria) tras 581: camara del editor a ~12 m de cada leyenda,
#   3 capturas separadas 0.8 s (se ve si camina / saluda). Convai apagado (400) y encendido al final.
#   v2: la camara se coloca en el editor ANTES de cada Simulate (durante Simulate el script no la movia).
$S = "C:/UnrealProjects/JatunWasiNawpakay/Scripts_Tesis"; $DIR = "C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups"; $CAP = "$DIR/leyendas_capturas"
$API = "http://localhost:8090/api/editor"
function Run-Py($code, $out) { $o = "$DIR/$out"; if (Test-Path $o) { Remove-Item $o }; Invoke-RestMethod -Uri "$API/execute_script" -Method Post -Body (@{script=$code} | ConvertTo-Json) -ContentType "application/json" -TimeoutSec 300 | Out-Null; $k=0; while (-not (Test-Path $o) -and $k -lt 120) { Start-Sleep -Milliseconds 250; $k++ }; if (Test-Path $o) { Get-Content $o -Raw | ConvertFrom-Json } }
Run-Py "PHASE='convai_off'`nexec(open(r'$S/400_ue_test_locomocion_pie.py', encoding='utf-8-sig').read())" "test400_convai_off.json" | Out-Null
foreach ($cr in @(@("Cria_Karisiri", 1250, 100), @("Cria_Condenado", 1100, 95), @("Cria_Duende", 950, 60))) {
    $lb = $cr[0]
    $py = @"
import unreal, math, json
a = [x for x in unreal.EditorLevelLibrary.get_all_level_actors() if x.get_actor_label() == '$lb'][0]
L = a.get_component_by_class(unreal.SkeletalMeshComponent).get_world_location()
yaw = a.get_actor_rotation().yaw + 20.0
cam = unreal.Vector(L.x + math.cos(math.radians(yaw)) * $($cr[1]), L.y + math.sin(math.radians(yaw)) * $($cr[1]), L.z + 170.0)
unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(cam, unreal.MathLibrary.find_look_at_rotation(cam, unreal.Vector(L.x, L.y, L.z + $($cr[2]))))
open(r'$DIR/c582.json','w').write(json.dumps({'ok': True}))
"@
    Run-Py $py "c582.json" | Out-Null
    Start-Sleep 1
    Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"start","simulate":true}' -ContentType "application/json" -TimeoutSec 60 | Out-Null
    Start-Sleep 8
    for ($i = 0; $i -lt 3; $i++) { try { $r = Invoke-RestMethod -Uri "$API/capture_viewport" -Method Post -Body '{}' -ContentType "application/json" -TimeoutSec 60; [IO.File]::WriteAllBytes("$CAP/SIM_${lb}_$i.png", [Convert]::FromBase64String($r.image_base64)) } catch {}; Start-Sleep -Milliseconds 800 }
    Invoke-RestMethod -Uri "$API/pie_control" -Method Post -Body '{"operation":"stop"}' -ContentType "application/json" -TimeoutSec 30 | Out-Null
    Start-Sleep 5
}
$on = Run-Py "PHASE='convai_on'`nexec(open(r'$S/400_ue_test_locomocion_pie.py', encoding='utf-8-sig').read())" "test400_convai_on.json"
"convai_on: " + (($on.flags | ForEach-Object { $_ -join ':' }) -join ', ')
Add-Type -AssemblyName System.Drawing
$hoja = New-Object System.Drawing.Bitmap(1200, 1200); $gh = [System.Drawing.Graphics]::FromImage($hoja); $gh.Clear([System.Drawing.Color]::Black); $fnt = New-Object System.Drawing.Font("Segoe UI",11,[System.Drawing.FontStyle]::Bold)
$fila = 0
foreach ($lb in "Cria_Karisiri", "Cria_Condenado", "Cria_Duende") {
    for ($i = 0; $i -lt 3; $i++) {
        $ruta = "$CAP/SIM_${lb}_$i.png"; if (-not (Test-Path $ruta)) { continue }
        $bmp = [System.Drawing.Bitmap]::FromFile($ruta)
        $rs = New-Object System.Drawing.Rectangle(([int]($bmp.Width*0.35)), ([int]($bmp.Height*0.2)), ([int]($bmp.Width*0.3)), ([int]($bmp.Height*0.6)))
        $rd = New-Object System.Drawing.Rectangle(([int]$i*400), ([int]$fila*400), 395, 395)
        $gh.DrawImage($bmp, $rd, $rs, [System.Drawing.GraphicsUnit]::Pixel); $bmp.Dispose()
    }
    $gh.DrawString($lb, $fnt, [System.Drawing.Brushes]::Yellow, 4, ([int]$fila*400 + 4)); $fila++
}
$hoja.Save("$CAP/_hoja_simulate.png"); $gh.Dispose(); $hoja.Dispose()
