# 571_bp_fraccion_acercamiento.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: leyendas nuevas (Tripo + Mixamo). La usuaria: "el duende nomas saluda" (no camina). En
#   BP_CriaturaViva el acercamiento por mirada desliza la malla un 25 % (literal en 4D7B7C.B y 69D17F.B) hacia
#   el visitante. Se cambia el literal por una variable de instancia "FraccionAcerca" (0.25 por defecto):
#   Karisiri/Condenado 0.25 (se acercan caminando), Duende 0 (solo gira hacia el visitante y saluda).
#   Respaldo: Saved/ClaudeBackups/BP_CriaturaViva_pre571.uasset
$API = "http://localhost:8090/api"; $BP = "/Game/JWN/Blueprints/BP_CriaturaViva"; $CLS = "BP_CriaturaViva_C"
$ROOT = "C:/UnrealProjects/JatunWasiNawpakay"; $LOG = "$ROOT/Saved/Logs/JatunWasiNawpakay.log"
Copy-Item "$ROOT/Content/JWN/Blueprints/BP_CriaturaViva.uasset" "$ROOT/Saved/ClaudeBackups/BP_CriaturaViva_pre571.uasset" -Force
function Invoke-Bp($h) {
    $h["blueprint_path"] = $BP; if (-not $h.ContainsKey("graph_name")) { $h["graph_name"] = "EventGraph" }
    $r = Invoke-RestMethod -Uri "$API/blueprints/modify" -Method Post -Body ($h | ConvertTo-Json -Depth 5) -ContentType "application/json" -TimeoutSec 180
    return $r
}
function Get-Grafo { Invoke-RestMethod -Uri "$API/blueprints/get_graph" -Method Post -Body (@{blueprint_path=$BP; graph_name="EventGraph"} | ConvertTo-Json) -ContentType "application/json" }
$g = Get-Grafo
$mA = $g.nodes | Where-Object { $_.id.StartsWith("4D7B7C") }; $mB = $g.nodes | Where-Object { $_.id.StartsWith("69D17F") }
if (-not ($mA -and $mB)) { throw "nodos de multiplicacion no encontrados" }
$ya = ($g.nodes | Where-Object { $_.title -match "FraccionAcerca" })
if (-not $ya) {
    Invoke-Bp @{operation="add_variable"; variable_name="FraccionAcerca"; variable_type="float"} | Out-Null
    $py = @'
import unreal
bp = unreal.load_asset("/Game/JWN/Blueprints/BP_CriaturaViva")
try:
    unreal.BlueprintEditorLibrary.set_blueprint_variable_instance_editable(bp, "FraccionAcerca", True)
except Exception as e:
    unreal.log_warning("571 instance_editable: %s" % e)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
cdo = unreal.get_default_object(bp.generated_class())
cdo.set_editor_property("FraccionAcerca", 0.25)
unreal.EditorAssetLibrary.save_asset("/Game/JWN/Blueprints/BP_CriaturaViva", only_if_is_dirty=False)
'@
    Invoke-RestMethod -Uri "$API/editor/execute_script" -Method Post -Body (@{script=$py} | ConvertTo-Json) -ContentType "application/json" -TimeoutSec 180 | Out-Null
    $gv = (Invoke-Bp @{operation="add_member_get"; member_class=$CLS; member_name="FraccionAcerca"; pos_x=$mA.pos_x - 250; pos_y=$mA.pos_y + 120}).node_id
    Invoke-Bp @{operation="connect_pins"; source_node_id=$gv; source_pin="FraccionAcerca"; target_node_id=$mA.id; target_pin="B"} | Out-Null
    Invoke-Bp @{operation="connect_pins"; source_node_id=$gv; source_pin="FraccionAcerca"; target_node_id=$mB.id; target_pin="B"} | Out-Null
}
$l0 = (Get-Item $LOG).Length
Invoke-Bp @{operation="compile"} | Out-Null
Start-Sleep 3
$g = Get-Grafo
foreach ($pre in "4D7B7C", "69D17F") {
    $n = $g.nodes | Where-Object { $_.id.StartsWith($pre) }; $pB = $n.pins | Where-Object { $_.name -eq "B" }
    "{0}.B enlazado a: {1}" -f $pre, (($pB.links | ForEach-Object { ($g.nodes | Where-Object { $_.id -eq $_.node_id }).title + $_.node_id.Substring(0,6) }) -join ",")
}
$fs = [IO.File]::Open($LOG, 'Open', 'Read', 'ReadWrite'); $fs.Seek($l0, 'Begin') | Out-Null; $rd = New-Object IO.StreamReader($fs); $dl = $rd.ReadToEnd(); $rd.Close()
"errores compilador: " + @($dl -split "`n" | Where-Object { $_ -match "\[Compiler\].*(Error|error)|LogBlueprint: Error|571 instance" }).Count
