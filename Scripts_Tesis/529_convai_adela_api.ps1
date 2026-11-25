# 529_convai_adela_api.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-25
# Proposito: funciones para leer/actualizar el personaje Adela en Convai por la API REST oficial
#   (POST https://api.convai.com/character/get | character/update | character/knowledge-bank/*).
#   La clave se lee de Config/DefaultEngine.ini y NUNCA se imprime.
# Uso: . .\529_convai_adela_api.ps1 ; Get-Adela | ConvertTo-Json -Depth 6
$JW_CHAR = "13db73bc-4efa-46fc-bf87-eaf56e8329b0"
$JW_BAK  = "C:\UnrealProjects\JatunWasiNawpakay\Saved\ClaudeBackups"
function Get-ConvaiKey {
  $l = Get-Content "C:\UnrealProjects\JatunWasiNawpakay\Config\DefaultEngine.ini" | Where-Object { $_ -match '^API_Key=' } | Select-Object -First 1
  return ($l -replace '^API_Key=', '').Trim()
}
function Invoke-Convai($ruta, $cuerpo) {
  $h = @{ "CONVAI-API-KEY" = (Get-ConvaiKey) }
  $json = $cuerpo | ConvertTo-Json -Depth 8 -Compress
  $bytes = [Text.Encoding]::UTF8.GetBytes($json)
  try { Invoke-RestMethod -Uri "https://api.convai.com/$ruta" -Method Post -Headers $h -Body $bytes -ContentType "application/json; charset=utf-8" -TimeoutSec 60 }
  catch { "ERROR $ruta : " + $_.Exception.Message + " | " + $_.ErrorDetails.Message }
}
function Get-Adela { Invoke-Convai "character/get" @{ charID = $JW_CHAR } }
function Backup-Adela($etiqueta) {
  $c = Get-Adela
  $f = "$JW_BAK\convai_adela_$etiqueta`_$(Get-Date -f yyyyMMdd_HHmm).json"
  [IO.File]::WriteAllText($f, ($c | ConvertTo-Json -Depth 10), (New-Object Text.UTF8Encoding $false))
  return $f
}
function Send-ConvaiForm($ruta, [hashtable]$campos, $archivo) {
  # multipart con HttpClient (PS 5.1 no tiene -Form)
  Add-Type -AssemblyName System.Net.Http
  $cli = New-Object Net.Http.HttpClient; $cli.Timeout = [TimeSpan]::FromSeconds(120)
  $cli.DefaultRequestHeaders.Add("CONVAI-API-KEY", (Get-ConvaiKey))
  $mp = New-Object Net.Http.MultipartFormDataContent
  foreach ($k in $campos.Keys) { $sc = New-Object Net.Http.StringContent([string]$campos[$k], [Text.Encoding]::UTF8); $mp.Add($sc, $k) }
  if ($archivo) { $fc = New-Object Net.Http.ByteArrayContent(,[IO.File]::ReadAllBytes($archivo)); $fc.Headers.ContentType = [Net.Http.Headers.MediaTypeHeaderValue]::Parse("text/plain"); $mp.Add($fc, "file", [IO.Path]::GetFileName($archivo)) }
  $r = $cli.PostAsync("https://api.convai.com/$ruta", $mp).Result
  $t = $r.Content.ReadAsStringAsync().Result
  $cli.Dispose()
  return "[$([int]$r.StatusCode)] $t"
}
