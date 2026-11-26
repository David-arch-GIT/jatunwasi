# 577_captura_leyendas_editor.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: fase leyendas nuevas (AGENTS.md: captura de viewport por fase). Coloca la camara del editor frente a
#   cada Cria_* (3/4 frontal, a la altura de los ojos de un visitante) y captura. Distancia > "Far" del material de
#   disolucion (M_CriaturaDisuelve: a menos de 8-11 m la criatura se deshace en brasas, por diseno). Tambien vuelca el estado
#   de la malla (asset, material, escala, base) de cada una. Salida: Saved/ClaudeBackups/leyendas_capturas/
$API = "http://localhost:8090/api/editor"; $DIR = "C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/leyendas_capturas"
New-Item -ItemType Directory -Force $DIR | Out-Null
foreach ($cr in @(@("Cria_Karisiri", 1300), @("Cria_Condenado", 1150), @("Cria_Duende", 1000))) {
    $lb = $cr[0]; $dist = $cr[1]
    $py = @"
import unreal, math, json
a = [x for x in unreal.EditorLevelLibrary.get_all_level_actors() if x.get_actor_label() == '$lb'][0]
c = a.get_component_by_class(unreal.SkeletalMeshComponent)
L = c.get_world_location(); yaw = a.get_actor_rotation().yaw + 30.0
cam = unreal.Vector(L.x + math.cos(math.radians(yaw)) * $dist, L.y + math.sin(math.radians(yaw)) * $dist, L.z + 165.0)
alto = 80.0 if 'Duende' in '$lb' else 100.0
mira = unreal.Vector(L.x, L.y, L.z + alto)
rot = unreal.MathLibrary.find_look_at_rotation(cam, mira)
unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(cam, rot)
d = {'mesh': c.get_editor_property('skeletal_mesh_asset').get_name(), 'mat': c.get_materials()[0].get_name(), 'escala': c.get_editor_property('relative_scale3d').x,
     'base_mundo': [round(L.x), round(L.y), round(L.z)], 'oculto_juego': a.is_hidden_ed()}
open('$DIR/$lb.json', 'w').write(json.dumps(d))
"@
    Invoke-RestMethod -Uri "$API/execute_script" -Method Post -Body (@{script=$py} | ConvertTo-Json) -ContentType "application/json" -TimeoutSec 60 | Out-Null
    Start-Sleep 3
    $r = Invoke-RestMethod -Uri "$API/capture_viewport" -Method Post -Body '{}' -ContentType "application/json" -TimeoutSec 60
    [IO.File]::WriteAllBytes("$DIR/$lb.png", [Convert]::FromBase64String($r.image_base64))
    "$lb " + (Get-Content "$DIR/$lb.json" -Raw)
}

