# 654_tts_fuentes_y_nombre.ps1
# Proyecto: Jatun Wasi (tesis VR Quest 2) - Fecha: 2026-12-02
# Proposito (pedido de la usuaria 2-dic): (1) que las narraciones de escenarios y leyendas digan su FUENTE REAL;
#   (2) el nombre es SOLO "Jatun Wasi" (la bienvenida de Adela decia "Jatun Wasi Nawpa Kay"); (3) las puertas vuelven a
#   abrirse al acercarse (la bienvenida decia "sus puertas estan abiertas").
#   - NO se regraban las narraciones (incluyen indicaciones de la guia que no hay que perder): a cada WAV actual se le
#     AGREGA al final, tras 0.8 s, una frase "Fuente: ..." con la misma voz (Microsoft Sabina Desktop, Rate -1, Vol 100).
#     Fuentes = las verificadas el 30-nov (627_respaldo_fuentes.html). El Duende ya dice "segun la tradicion oral" (no se
#     encontro fuente publicada verificable; no se inventa una).
#   - A_Adela_IntroPlaza = bienvenida nueva (SSML) + 1.5 s + A_Relato_plaza (con su fuente).
#   Respaldo de los WAV anteriores: Saved/ClaudeBackups/narr_pre_fuentes_1202/. Se importan con 654_ue_importar_audio.py
Add-Type -AssemblyName System.Speech
$out = "C:/UnrealProjects/JatunWasiNawpakay/Saved/NarrWav"
$bk = "C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/narr_pre_fuentes_1202"
New-Item -ItemType Directory -Force $bk | Out-Null
function Synth($archivo, $ssml, $texto, $rate = -1) {
  $sp = New-Object System.Speech.Synthesis.SpeechSynthesizer
  $sp.SelectVoice("Microsoft Sabina Desktop"); $sp.Rate = $rate; $sp.Volume = 100
  $sp.SetOutputToWaveFile($archivo)
  if ($ssml) { $sp.SpeakSsml($ssml) } else { $sp.Speak($texto) }
  $sp.Dispose()
}
function PCM($p) {
  $b = [IO.File]::ReadAllBytes($p); $i = 12; $fmt = $null; $data = $null
  while ($i -lt $b.Length - 8) {
    $id = [Text.Encoding]::ASCII.GetString($b, $i, 4); $len = [BitConverter]::ToInt32($b, $i + 4)
    if ($id -eq "fmt ") { $fmt = $b[($i + 8)..($i + 8 + 15)] }
    if ($id -eq "data") { $data = New-Object byte[] $len; [Array]::Copy($b, $i + 8, $data, 0, $len) }
    $i += 8 + $len + ($len % 2)
  }
  return @($fmt, $data)
}
function Unir($destino, $partes, $silencioSeg) {
  $f0 = $null; $ms = New-Object IO.MemoryStream; $bps = 0
  for ($k = 0; $k -lt $partes.Count; $k++) {
    $r = PCM $partes[$k]
    if (-not $f0) { $f0 = $r[0]; $bps = [BitConverter]::ToInt32([byte[]]$f0, 8) }   # bytes por segundo del formato real
    elseif ((Compare-Object $f0 $r[0])) { throw "formatos WAV distintos: $($partes[$k])" }
    $ms.Write($r[1], 0, $r[1].Length)
    if ($k -lt $partes.Count - 1) { $n = [int]($bps * $silencioSeg); $n -= $n % 2; $z = New-Object byte[] $n; $ms.Write($z, 0, $z.Length) }
  }
  $d = $ms.ToArray(); $fs = [IO.File]::Create($destino); $w = New-Object IO.BinaryWriter($fs)
  $w.Write([Text.Encoding]::ASCII.GetBytes("RIFF")); $w.Write([int](36 + $d.Length)); $w.Write([Text.Encoding]::ASCII.GetBytes("WAVEfmt "))
  $w.Write([int]16); $w.Write([byte[]]$f0); $w.Write([Text.Encoding]::ASCII.GetBytes("data")); $w.Write([int]$d.Length); $w.Write($d); $w.Close()
}
$fuentes = [ordered]@{
  "A_Relato_plaza"      = "Fuente: la historiadora Brooke Larson, en su estudio sobre Cochabamba entre 1550 y 1900."
  "A_Relato_hacienda"   = "Fuente: la historiadora Brooke Larson, en su estudio sobre las haciendas de Cochabamba entre 1550 y 1900."
  "A_Relato_convento"   = "Fuente: la Regla de San Francisco de Asís, del año 1223."
  "A_Relato_templo"     = "Fuentes: los historiadores del arte José de Mesa y Teresa Gisbert, y las leyes bolivianas que declaran patrimonio a Urkupiña y a Santa Vera Cruz."
  "A_leyenda_karisiri"  = "Fuente: el antropólogo Gerardo Fernández Juárez, en su estudio de 2006 sobre el altiplano de Bolivia."
  "A_leyenda_condenado" = "Fuente: el estudio de Rojas Zolezzi, publicado en 2013 por el Instituto Francés de Estudios Andinos."
}
foreach ($k in $fuentes.Keys) {
  $orig = "$out/$k.wav"
  if (-not (Test-Path "$bk/$k.wav")) { Copy-Item $orig "$bk/$k.wav" }     # respaldo (una sola vez: nunca se pisa el original)
  Synth "$out/_fuente_$k.wav" $null $fuentes[$k]
  Unir $orig @("$bk/$k.wav", "$out/_fuente_$k.wav") 0.8
  "{0}: {1:N1} s -> {2:N1} s" -f $k, (((Get-Item "$bk/$k.wav").Length - 44) / 44100), (((Get-Item $orig).Length - 44) / 44100)
}
$bienvenida = @"
<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="es-ES">
Te doy la bienvenida a Jatun Wasi, que en quechua significa la casa grande.
<break time="2800ms"/>
Soy Adela Zamudio, y seré tu guía por este pueblo del valle de Cochabamba. Te mostraré su plaza, su templo, su convento y su hacienda.
<break time="700ms"/>
Puedes entrar a cada edificio: sus puertas se abren cuando te acercas. Y cuando un objeto te llame la atención, apúntale con el control derecho: se abrirá un cartel con su historia.
<break time="700ms"/>
Sígueme, y deja que cada piedra te cuente su historia.
</speak>
"@
foreach ($n in "A_Adela_IntroInstrucciones", "A_Adela_IntroPlaza") { if (-not (Test-Path "$bk/$n.wav") -and (Test-Path "$out/$n.wav")) { Copy-Item "$out/$n.wav" "$bk/$n.wav" } }
Synth "$out/A_Adela_IntroInstrucciones.wav" $bienvenida $null 1
Unir "$out/A_Adela_IntroPlaza.wav" @("$out/A_Adela_IntroInstrucciones.wav", "$out/A_Relato_plaza.wav") 1.5
"A_Adela_IntroPlaza: {0:N1} s" -f (((Get-Item "$out/A_Adela_IntroPlaza.wav").Length - 44) / 44100)
