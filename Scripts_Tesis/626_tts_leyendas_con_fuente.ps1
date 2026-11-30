# 626_tts_leyendas_con_fuente.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2) - Fecha: 2026-11-30
# Proposito: rehacer las 3 narraciones de leyendas para que digan SOLO lo que respaldan las fuentes:
#   karisiri -> Fernandez Juarez (2006) (creencia del altiplano boliviano: extrae grasa); condenado -> Rojas Zolezzi
#   (2013) (alma castigada por no cumplir las normas de su comunidad); duende -> tradicion oral (sin fuente academica).
#   Misma voz que todas las narraciones (Microsoft Sabina Desktop, Rate -1, Volume 100). Salida: Saved/NarrWav.
#   Respaldo de las anteriores: Saved/ClaudeBackups/leyendas_pre_fuentes_1130. Se importan con 626_ue_importar_leyendas.py
Add-Type -AssemblyName System.Speech
$out = "C:/UnrealProjects/JatunWasiNawpakay/Saved/NarrWav"
$leyendas = [ordered]@{
  "A_leyenda_karisiri"  = "El Karisiri. En los Andes de Bolivia se cuenta de un ser que, de noche, extrae la grasa de los caminantes descuidados que duermen solos. Es una creencia que todavía hoy se relata en el altiplano."
  "A_leyenda_condenado" = "El Condenado. La tradición andina habla del alma de quien, en vida, no respetó las normas de su comunidad: como castigo, no halla descanso y vaga penando en este mundo. Su historia nos recuerda el valor del perdón y la memoria."
  "A_leyenda_duende"    = "El Duende. Según la tradición oral, es un ser pequeño y travieso de las casonas y huertos del valle. Los abuelos cuentan que juega bromas, y que a veces guía y a veces confunde a los viajeros."
}
foreach ($k in $leyendas.Keys) {
  $sp = New-Object System.Speech.Synthesis.SpeechSynthesizer
  $sp.SelectVoice("Microsoft Sabina Desktop"); $sp.Rate = -1; $sp.Volume = 100
  $sp.SetOutputToWaveFile("$out/$k.wav"); $sp.Speak($leyendas[$k]); $sp.Dispose()
  "$k " + [math]::Round((Get-Item "$out/$k.wav").Length / 1KB) + " KB"
}