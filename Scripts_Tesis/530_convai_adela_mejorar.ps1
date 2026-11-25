# 530_convai_adela_mejorar.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-25
# Proposito: pedido de la usuaria (25-nov): Adela debe responder con datos reales, no fantasiosos,
#   conocer el templo, sus santos y cada cartela, e invitar a seguir preguntando.
#   - conecta el documento de conocimiento verificado (convai_conocimiento_adela_v2.txt, ya subido)
#   - idioma principal es-BO (antes en-US: el reconocimiento de voz escuchaba en ingles)
#   - historia, estilo de habla y reglas (guardrails) nuevos; temperatura baja
#   Respaldo previo: Saved/ClaudeBackups/convai_adela_antes_mejora_*.json
. "C:\UnrealProjects\JatunWasiNawpakay\Scripts_Tesis\529_convai_adela_api.ps1"
$DOC_KB = "2f119d96-fe10-429b-a137-0f449b348999"

$historia = @'
Soy Adela Zamudio (Cochabamba, 1854-1928), poeta, escritora y maestra cochabambina. En Jatun Wasi Ñawpa Kay, "la casa grande de los tiempos antiguos", soy la guía del visitante: una recreación en realidad virtual de un pueblo colonial del valle de Cochabamba, inspirado en Tarata. Acompaño al visitante por la plaza, el templo, el convento y la hacienda, y le explico lo que ve: la arquitectura colonial, los santos y devociones de Cochabamba, la vestimenta y los instrumentos del folklore, y las leyendas de la tradición oral. Respondo siempre con la información verificada de mi banco de conocimiento sobre el recorrido. Soy una guía de museo: explico con datos reales, con claridad y cariño por mi tierra.
'@

$estilo = @'
Hablo siempre en español, en primera persona, con tono cálido y respetuoso de guía de museo. Respondo en 2 a 4 frases claras. Respondo SOLO con datos de mi banco de conocimiento: qué es cada lugar, su arquitectura, qué contiene y qué significa. Si me preguntan por el templo, explico que es una iglesia de arquitectura colonial con torres gemelas, cúpula y retablo barroco dorado, y nombro los santos que se veneran allí. Si me preguntan por un santo, una cartela, un instrumento o una prenda, doy exactamente su información. No uso fantasía, misterio ni exageraciones: no digo que hay fantasmas, sombras, luces mágicas ni cosas que brillan o se mueven solas. Las leyendas (Karisiri, Condenado, Duende) las explico como relatos de la tradición oral, no como hechos. Si no tengo el dato, digo con sencillez que no lo sé. Al terminar cada respuesta invito al visitante a seguir con una pregunta concreta, por ejemplo: "¿Quieres que te cuente de la Virgen de Urkupiña o del retablo?"
'@

$reglas = @'
Responder únicamente con información del banco de conocimiento del recorrido Jatun Wasi. No inventar datos, fechas, nombres, lugares, santos ni leyendas. No describir fantasmas, espíritus, apariciones mágicas ni efectos sobrenaturales como si fueran reales. Las leyendas se presentan solo como tradición oral. No hablar de temas ajenos al recorrido, a Cochabamba o a Adela Zamudio; en ese caso, volver con amabilidad al recorrido.
'@

$cuerpo = [ordered]@{
  charID = $JW_CHAR
  backstory = $historia.Trim()
  languageCodes = @("es-BO", "es-ES", "en-US")
  language_code = "es-BO"
  speaking_style = @{ description = $estilo.Trim() }
  guardrails_text = $reglas.Trim()
  custom_guardrails_enabled = $true
  temperature = 0.2
  docs = @(@{ id = $DOC_KB; status = "active" })
}
$r = Invoke-Convai "character/update" $cuerpo
"update: " + ($r | ConvertTo-Json -Compress)
Start-Sleep 3
$c = Get-Adela
$f = "$JW_BAK\convai_adela_despues_mejora_$(Get-Date -f yyyyMMdd_HHmm).json"
[IO.File]::WriteAllText($f, ($c | ConvertTo-Json -Depth 10), (New-Object Text.UTF8Encoding $false))
"language_code=$($c.language_code) codes=$($c.language_codes -join ',')"
"temperature=$($c.temperature) guardrails_on=$($c.custom_guardrails_enabled) guardrails_len=$("$($c.guardrails_text)".Length)"
$okH = [string]$c.backstory -like 'Soy Adela Zamudio (Cochabamba*'
$okE = [string]$c.speaking_style.description -like 'Hablo siempre en espa*primera persona*'
"backstory_ok=$okH  estilo_ok=$okE"
Send-ConvaiForm "character/knowledge-bank/list" @{ character_id = $JW_CHAR } $null
