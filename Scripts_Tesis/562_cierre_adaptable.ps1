# 562_cierre_adaptable.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: pedido de la usuaria: que el final no sea ni muy rapido ni muy largo y que, si el visitante
#   conversa mucho con Adela, el recorrido cierre en ~2 min. El cierre pasa al C++ (UJWGuiaComponent::
#   ComprobarCierre): minimo 40 s; cierra tras 20 s sin conversacion ni voces; si conversa, campanas lejanas
#   a 1:45 y cierre a 2:00 (esperando a que Adela termine, max +20 s).
#   1) BP_GestorRecorrido: Delay A5FB48 30 s -> 9999 s (ya no decide el BP). Respaldo BP_GestorRecorrido_pre562.
#   2) GuiaJW de Adela_Convai: SonidoCampanas = SW_Campanas_Templo (referencia dura para el APK).
$API = "http://localhost:8090/api/blueprints"; $BP = "/Game/JWN/Blueprints/BP_GestorRecorrido"
Copy-Item "C:\UnrealProjects\JatunWasiNawpakay\Content\JWN\Blueprints\BP_GestorRecorrido.uasset" "C:\UnrealProjects\JatunWasiNawpakay\Saved\ClaudeBackups\BP_GestorRecorrido_pre562.uasset" -Force
$LOG = "C:\UnrealProjects\JatunWasiNawpakay\Saved\Logs\JatunWasiNawpakay.log"; $ls = (Get-Item $LOG).Length
$g = Invoke-RestMethod -Uri "$API/get_graph" -Method Post -Body (@{blueprint_path=$BP; graph_name="EventGraph"} | ConvertTo-Json) -ContentType "application/json"
$d = $g.nodes | Where-Object { $_.id.StartsWith("A5FB48") }
Invoke-RestMethod -Uri "$API/modify" -Method Post -Body (@{blueprint_path=$BP; graph_name="EventGraph"; operation="set_pin_value"; node_id=$d.id; pin_name="Duration"; value="9999.0"} | ConvertTo-Json) -ContentType "application/json" | Out-Null
Invoke-RestMethod -Uri "$API/modify" -Method Post -Body (@{blueprint_path=$BP; graph_name="EventGraph"; operation="compile"} | ConvertTo-Json) -ContentType "application/json" | Out-Null
$py = @'
import unreal, json
r = {}
ok = unreal.EditorAssetLibrary.save_asset("/Game/JWN/Blueprints/BP_GestorRecorrido", only_if_is_dirty=False); r["bp_guardado"] = ok
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    if a.get_actor_label() == "Adela_Convai":
        for c in a.get_components_by_class(unreal.JWGuiaComponent):
            c.set_editor_property("SonidoCampanas", unreal.load_asset("/Game/JWN/Audio/Noche/SW_Campanas_Templo"))
            r["campanas"] = c.get_editor_property("SonidoCampanas").get_name()
            r["tiempos"] = [c.get_editor_property(k) for k in ("CierreMinimo", "CierreSilencio", "CierreAviso", "CierreMaximo")]
open(r"C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/cierre562.json", "w").write(json.dumps(r))
'@
$o = "C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/cierre562.json"; if (Test-Path $o) { Remove-Item $o }
Invoke-RestMethod -Uri "http://localhost:8090/api/editor/execute_script" -Method Post -Body (@{script=$py} | ConvertTo-Json) -ContentType "application/json" -TimeoutSec 60 | Out-Null; Start-Sleep 2; Get-Content $o
$g2 = Invoke-RestMethod -Uri "$API/get_graph" -Method Post -Body (@{blueprint_path=$BP; graph_name="EventGraph"} | ConvertTo-Json) -ContentType "application/json"
"Delay ahora: " + (($g2.nodes | Where-Object { $_.id.StartsWith("A5FB48") }).pins | Where-Object { $_.name -eq "Duration" }).default_value
$fs = [IO.File]::Open($LOG, 'Open', 'Read', 'ReadWrite'); $fs.Seek($ls, 'Begin') | Out-Null; $t = (New-Object IO.StreamReader($fs)).ReadToEnd(); $fs.Close()
"errores compilacion: " + (@($t -split "`n" | Where-Object { $_ -match "\[Compiler\].*(Error|error)" }).Count)
