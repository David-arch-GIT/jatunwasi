# 532_guia_controles_v3.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2) - Fecha: 2026-11-25
# Proposito: observacion del tutor: el panel de controles mencionaba el teletransporte, que ya no se usa.
#   Version 3 (base: 415): se quita el teletransporte y se agregan los controles actuales, verificados en
#   IMC_Default / IMC_Menu (script 531): gatillo = elegir en el menu; gatillo derecho = moneda al pozo;
#   agarre derecho = hablar con Adela; A o gatillo en los creditos = volver a empezar.
#   Respaldo del PNG anterior: Saved/ClaudeBackups/guia_controles_v2_respaldo_2511.png
Add-Type -AssemblyName System.Drawing
$W=1700; $H=1020
$bmp=New-Object System.Drawing.Bitmap($W,$H); $g=[System.Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode='AntiAlias'; $g.TextRenderingHint='ClearTypeGridFit'; $g.InterpolationMode='HighQualityBicubic'
$rf=New-Object System.Drawing.Rectangle(0,0,$W,$H)
$g.FillRectangle((New-Object System.Drawing.Drawing2D.LinearGradientBrush($rf,[System.Drawing.Color]::FromArgb(30,21,13),[System.Drawing.Color]::FromArgb(9,6,4),90)),$rf)
$gold=[System.Drawing.Color]::FromArgb(240,201,128); $goldDim=[System.Drawing.Color]::FromArgb(150,122,74); $cream=[System.Drawing.Color]::FromArgb(245,233,208)
$B=[System.Drawing.FontStyle]::Bold; $I=[System.Drawing.FontStyle]::Italic; $Rg=[System.Drawing.FontStyle]::Regular
$brGold=New-Object System.Drawing.SolidBrush($gold); $brCream=New-Object System.Drawing.SolidBrush($cream)
$penLine=New-Object System.Drawing.Pen($goldDim,2.5)
$penG=New-Object System.Drawing.Pen($gold,4); $penG.StartCap='Round'; $penG.EndCap='Round'
$penRing=New-Object System.Drawing.Pen($gold,5)
$le=New-Object System.Drawing.StringFormat; $le.Alignment='Near'
$re=New-Object System.Drawing.StringFormat; $re.Alignment='Far'
$ce=New-Object System.Drawing.StringFormat; $ce.Alignment='Center'
function RRect($x,$y,$w,$h,$r){ $p=New-Object System.Drawing.Drawing2D.GraphicsPath; $d=2*$r
  $p.AddArc($x,$y,$d,$d,180,90);$p.AddArc(($x+$w-$d),$y,$d,$d,270,90);$p.AddArc(($x+$w-$d),($y+$h-$d),$d,$d,0,90);$p.AddArc($x,($y+$h-$d),$d,$d,90,90);$p.CloseFigure();return $p }
$g.DrawRectangle($penLine,35,35,($W-70),($H-70))
$g.DrawString("CONTROLES",(New-Object System.Drawing.Font("Georgia",42,$B)),$brGold,(New-Object System.Drawing.RectangleF(0,52,$W,58)),$ce)
$g.DrawString("Sigue a Adela y explora la Cochabamba de anta"+[char]0x00F1+"o",(New-Object System.Drawing.Font("Georgia",21,$I)),$brCream,(New-Object System.Drawing.RectangleF(0,118,$W,32)),$ce)

# --- foto real de frente ---
$S=1.7; $PX=425; $PY=150
$photo=[System.Drawing.Image]::FromFile("C:\UnrealProjects\JatunWasiNawpakay\Saved\ClaudeBackups\control_frente.png")
$g.DrawImage($photo,$PX,$PY,[int](500*$S),[int](345*$S)); $photo.Dispose()
function PX2([int]$ox,[int]$oy){ return @([int]($PX+$ox*$S),[int]($PY+$oy*$S)) }
$Lstick=PX2 77 110; $Ltrig=PX2 133 192
$Rstick=PX2 417 112; $Rb=PX2 370 113; $Rtrig=PX2 357 197; $Ra=PX2 382 132; $Rtop=PX2 395 30
function Ring($p,$r){ $g.DrawEllipse($penRing,($p[0]-$r),($p[1]-$r),(2*$r),(2*$r)) }
Ring $Lstick 30; Ring $Ltrig 24; Ring $Rstick 30; Ring $Rb 20; Ring $Ra 18; Ring $Rtrig 24

$fT=New-Object System.Drawing.Font("Segoe UI",23,$B)
$fBd=New-Object System.Drawing.Font("Segoe UI",17,$Rg)
function CalloutL($from,$ty,$title,$body){
  $ex=430; $ey=$ty+16
  if ($from) { $g.DrawLine($penG,$from[0],$from[1],$ex,$ey); $g.FillEllipse($brGold,($from[0]-6),($from[1]-6),12,12) }
  $g.DrawString($title,$fT,$brGold,(New-Object System.Drawing.RectangleF(55,($ty-4),380,42)),$le)
  $g.DrawString($body,$fBd,$brCream,(New-Object System.Drawing.RectangleF(55,($ty+32),380,150)),$le)
}
function CalloutR($from,$ty,$title,$body){
  $ex=1270; $ey=$ty+16
  $g.DrawLine($penG,$from[0],$from[1],$ex,$ey); $g.FillEllipse($brGold,($from[0]-6),($from[1]-6),12,12)
  $g.DrawString($title,$fT,$brGold,(New-Object System.Drawing.RectangleF(1265,($ty-4),380,42)),$re)
  $g.DrawString($body,$fBd,$brCream,(New-Object System.Drawing.RectangleF(1265,($ty+32),380,112)),$re)
}
$a=[char]0x00E1; $e=[char]0x00E9; $o=[char]0x00F3; $um=[char]0x00FA; $UMAY=[char]0x00DA  # ojo: PowerShell no distingue $u de $U
# IZQUIERDO
CalloutL $Lstick 250 "GIRAR" "Palanca izquierda: gira tu vista."
CalloutL $Ltrig 450 "ELEGIR EN EL MEN$UMAY" ("Con el men$um abierto, apunta con el rayo y presiona el gatillo de atr$a"+"s.")
CalloutL $null 640 "HABLAR CON ADELA" ("Mant$e"+"n apretado el bot$o"+"n lateral (agarre) del control derecho mientras hablas. Su$e"+"ltalo y Adela responde.")
# DERECHO
CalloutR $Rtop 130 "VER CONTENIDO" ("Apunta con el control derecho a una cartela y se abre.")
CalloutR $Rstick 262 "MOVERTE" ("Palanca derecha: camina en cualquier direcci$o"+"n.")
CalloutR $Rb 394 ("MEN$UMAY") ("Bot$o"+"n B derecho: abre y cierra el men$um.")
CalloutR $Rtrig 526 "LANZAR UNA MONEDA" ("Gatillo derecho: apunta al pozo de los deseos y lanza una moneda.")
CalloutR $Ra 680 "SONIDO AMBIENTE" ("Bot$o"+"n A derecho: apaga o vuelve a encender el sonido de ambiente.")

# --- banda inferior (2 lineas) ---
$g.FillPath((New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(60,40,20))),(RRect 330 880 1040 96 14))
$g.DrawPath($penLine,(RRect 330 880 1040 96 14))
$g.DrawString(("AL FINAL: cuando aparezcan los cr$e"+"ditos, presiona A o el gatillo para volver a empezar."),(New-Object System.Drawing.Font("Segoe UI",17,$B)),$brGold,(New-Object System.Drawing.RectangleF(340,893,1020,30)),$ce)
$g.DrawString("En VR ves tus MANOS, pero sostienes los controles reales: usa estos botones.",(New-Object System.Drawing.Font("Segoe UI",16,$Rg)),$brCream,(New-Object System.Drawing.RectangleF(340,933,1020,28)),$ce)

$out="C:\UnrealProjects\JatunWasiNawpakay\Saved\ClaudeBackups\guia_controles_v3.png"
$bmp.Save($out,[System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose();$bmp.Dispose(); "OK -> $out"
