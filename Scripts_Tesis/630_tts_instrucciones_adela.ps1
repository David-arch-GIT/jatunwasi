# 630_tts_instrucciones_adela.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2) - Fecha: 2026-12-01
# Proposito: pedido de la usuaria tras probar con visitantes: no sabian que (a) al APUNTAR a un objeto se abre un cartel
#   con su historia y (b) que se puede ENTRAR a los edificios. Adela lo dice ahora:
#   - A_Adela_IntroPlaza = bienvenida (SSML, con las 2 instrucciones) + 1.5 s + A_Relato_plaza.wav (sin cambios).
#   - A_Guia_Preguntas / A_Guia_Preguntas_Hacienda (en cada estacion) agregan "entra y apunta a los objetos".
#   Misma voz (Microsoft Sabina Desktop, Rate -1, Volume 100). Salida Saved/NarrWav. Respaldo de los anteriores en
#   Saved/ClaudeBackups/instrucciones_pre_1201. Se importan con 630_ue_importar_instrucciones.py
Add-Type -AssemblyName System.Speech
$out = "C:/UnrealProjects/JatunWasiNawpakay/Saved/NarrWav"
function Synth($name, $ssml, $texto, $rate = -1) {
  $sp = New-Object System.Speech.Synthesis.SpeechSynthesizer
  $sp.SelectVoice("Microsoft Sabina Desktop"); $sp.Rate = $rate; $sp.Volume = 100
  $sp.SetOutputToWaveFile("$out/$name.wav")
  if ($ssml) { $sp.SpeakSsml($ssml) } else { $sp.Speak($texto) }
  $sp.Dispose()
}
function PCM($p) {  # devuelve (formato[16 bytes fmt], datos PCM) leyendo los chunks RIFF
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
  $f0 = $null; $ms = New-Object IO.MemoryStream
  for ($k = 0; $k -lt $partes.Count; $k++) {
    $r = PCM $partes[$k]; if (-not $f0) { $f0 = $r[0] }
    $ms.Write($r[1], 0, $r[1].Length)
    if ($k -lt $partes.Count - 1) { $z = New-Object byte[] ([int](22050 * 2 * $silencioSeg)); $ms.Write($z, 0, $z.Length) }
  }
  $d = $ms.ToArray(); $fs = [IO.File]::Create($destino); $w = New-Object IO.BinaryWriter($fs)
  $w.Write([Text.Encoding]::ASCII.GetBytes("RIFF")); $w.Write([int](36 + $d.Length)); $w.Write([Text.Encoding]::ASCII.GetBytes("WAVEfmt "))
  $w.Write([int]16); $w.Write([byte[]]$f0); $w.Write([Text.Encoding]::ASCII.GetBytes("data")); $w.Write([int]$d.Length); $w.Write($d); $w.Close()
}
$bienvenida = @"
<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="es-ES">
Te doy la bienvenida a Jatun Wasi Ñawpa Kay, la casa grande de los tiempos antiguos.
<break time="2800ms"/>
Soy Adela Zamudio, y seré tu guía por este pueblo del valle de Cochabamba. Te mostraré su plaza, su templo, su convento y su hacienda.
<break time="700ms"/>
Puedes entrar a cada edificio: sus puertas están abiertas. Y cuando un objeto te llame la atención, apúntale con el control derecho: se abrirá un cartel con su historia.
<break time="700ms"/>
Sígueme, y deja que cada piedra te cuente su historia.
</speak>
"@
Synth "A_Adela_IntroInstrucciones" $bienvenida $null 1   # Rate 1 = ritmo parecido a la bienvenida original
Unir "$out/A_Adela_IntroPlaza.wav" @("$out/A_Adela_IntroInstrucciones.wav", "$out/A_Relato_plaza.wav") 1.5
Synth "A_Guia_Preguntas" $null "¿Tienes alguna pregunta? Mantén apretado el botón lateral derecho y háblame. Entra con calma y apunta a los objetos para conocer su historia; aquí te espero."
Synth "A_Guia_Preguntas_Hacienda" $null "¿Tienes alguna pregunta? Mantén apretado el botón lateral derecho y háblame. Recorre la hacienda con calma y apunta a los objetos para conocer su historia; te espero en el salón de baile, en el segundo piso."
foreach ($n in "A_Adela_IntroPlaza", "A_Guia_Preguntas", "A_Guia_Preguntas_Hacienda") { $l = (Get-Item "$out/$n.wav").Length; "{0}: {1:N1} s" -f $n, (($l - 44) / 44100) }