# 559_album_recuerdos_diapositivas.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: cierre alternativo (la usuaria descarto la danza de panuelos): "album de recuerdos" del recorrido.
#   Compone 5 diapositivas 1280x720 con marco colonial (madera, dorado, chakanas) usando capturas propias de
#   la escena (Saved/ClaudeBackups/Album/raw_*.png) + leyenda; la ultima invita a visitar Cochabamba.
#   Salida: Saved/ClaudeBackups/Album/slide_1..5.png y album_preview.png
Add-Type -AssemblyName System.Drawing
$DIRA = "C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/Album"
$C = [System.Drawing.Color]
$cGold = $C::FromArgb(236, 194, 112); $cGoldDim = $C::FromArgb(158, 122, 66); $cCream = $C::FromArgb(246, 235, 212)
$W = 1280; $H = 720
function Chakana($g, $cx, $cy, $s) { $br = New-Object System.Drawing.SolidBrush($cGold); $q = $s / 6.0
  $g.FillRectangle($br, [float]($cx - $q), [float]($cy - 3 * $q), [float](2 * $q), [float](6 * $q)); $g.FillRectangle($br, [float]($cx - 3 * $q), [float]($cy - $q), [float](6 * $q), [float](2 * $q)); $g.FillRectangle($br, [float]($cx - 2 * $q), [float]($cy - 2 * $q), [float](4 * $q), [float](4 * $q))
  $h = New-Object System.Drawing.SolidBrush($C::FromArgb(30, 18, 10)); $g.FillEllipse($h, [float]($cx - 0.7 * $q), [float]($cy - 0.7 * $q), [float](1.4 * $q), [float](1.4 * $q)) }
function Base() {
  $bm = New-Object System.Drawing.Bitmap($W, $H); $g = [System.Drawing.Graphics]::FromImage($bm); $g.SmoothingMode = 'AntiAlias'; $g.TextRenderingHint = 'AntiAliasGridFit'; $g.InterpolationMode = 'HighQualityBicubic'
  $rect = New-Object System.Drawing.Rectangle(0, 0, $W, $H)
  $g.FillRectangle((New-Object System.Drawing.Drawing2D.LinearGradientBrush($rect, $C::FromArgb(46, 28, 16), $C::FromArgb(18, 11, 6), 90)), $rect)
  $g.DrawRectangle((New-Object System.Drawing.Pen($cGold, 8)), 16, 16, $W - 32, $H - 32); $g.DrawRectangle((New-Object System.Drawing.Pen($cGoldDim, 2)), 34, 34, $W - 68, $H - 68)
  foreach ($p in @(@(46, 46), @(($W - 46), 46), @(46, ($H - 46)), @(($W - 46), ($H - 46)))) { Chakana $g $p[0] $p[1] 40 }
  return @($bm, $g)
}
$fmt = New-Object System.Drawing.StringFormat; $fmt.Alignment = 'Center'; $fmt.LineAlignment = 'Center'
function T($g, $t, $font, $size, $style, $col, $x, $y, $w, $h) { $f = New-Object System.Drawing.Font($font, [float]$size, $style); $b = New-Object System.Drawing.SolidBrush($col); $g.DrawString($t, $f, $b, (New-Object System.Drawing.RectangleF([float]$x, [float]$y, [float]$w, [float]$h)), $fmt); $f.Dispose(); $b.Dispose() }
$FB = [System.Drawing.FontStyle]::Bold; $FI = [System.Drawing.FontStyle]::Italic; $FRg = [System.Drawing.FontStyle]::Regular  # ojo: PowerShell no distingue mayusculas ($d/$D, $r/$R)
$e = [char]0x00E9; $o = [char]0x00F3; $a = [char]0x00E1; $ii = [char]0x00ED
$diapos = @(
  @("raw_plaza.png", "LA PLAZA", ("El coraz" + $o + "n del pueblo colonial")),
  @("raw_templo.png", "EL TEMPLO", ("Fe, arte barroco y los santos de Cochabamba")),
  @("raw_convento.png", "EL CONVENTO", ("El silencio franciscano del claustro")),
  @("raw_hacienda0.png", "LA HACIENDA", ("Trabajo, folklore y el baile del sal" + $o + "n"))
)
$n = 1
foreach ($dia in $diapos) {
  $res = Base; $bm = $res[0]; $g = $res[1]
  $im = [System.Drawing.Image]::FromFile("$DIRA/" + $dia[0])
  $px = 90; $py = 70; $pw = $W - 180; $ph = 470
  $sr = [math]::Min($im.Width / $pw, $im.Height / $ph); $sw = $pw * $sr; $sh = $ph * $sr; $sx = ($im.Width - $sw) / 2; $sy = ($im.Height - $sh) / 2
  $g.DrawImage($im, (New-Object System.Drawing.RectangleF($px, $py, $pw, $ph)), (New-Object System.Drawing.RectangleF([float]$sx, [float]$sy, [float]$sw, [float]$sh)), [System.Drawing.GraphicsUnit]::Pixel); $im.Dispose()
  $g.DrawRectangle((New-Object System.Drawing.Pen($cGold, 4)), $px - 4, $py - 4, $pw + 8, $ph + 8)
  T $g $dia[1] "Georgia" 40 $FB $cGold 0 560 $W 60
  T $g $dia[2] "Georgia" 24 $FI $cCream 0 616 $W 40
  $bm.Save("$DIRA/slide_$n.png", [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bm.Dispose(); $n++
}
# diapositiva final: invitacion a Cochabamba
$res = Base; $bm = $res[0]; $g = $res[1]
T $g "COCHABAMBA TE ESPERA" "Georgia" 46 $FB $cGold 0 90 $W 70
$g.DrawLine((New-Object System.Drawing.Pen($cGoldDim, 2)), 440, 170, 840, 170)
T $g ("Lo que viste en Jatun Wasi existe de verdad. Vis" + $ii + "talo:") "Georgia" 24 $FI $cCream 0 190 $W 40
$lugares = @(
  ("Tarata " + [char]0x00B7 + " San Severino y el Convento de San Jos" + $e),
  ("Quillacollo " + [char]0x00B7 + " la Virgen de Urkupi" + [char]0x00F1 + "a"),
  ("Santa Vera Cruz " + [char]0x00B7 + " la fiesta del Tatala"),
  ("Cuchumuela " + [char]0x00B7 + " el Ni" + [char]0x00F1 + "o Sikimira"),
  ("Aiquile " + [char]0x00B7 + " la capital del charango"),
  ("Huayculi " + [char]0x00B7 + " la cer" + $a + "mica del valle")
)
$y = 255; foreach ($l in $lugares) { T $g $l "Segoe UI" 26 $FRg $cCream 0 $y $W 46; $y += 56 }
T $g ("Gracias por recorrer la casa grande de los tiempos antiguos") "Georgia" 22 $FI $cGold 0 600 $W 40
$bm.Save("$DIRA/slide_5.png", [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bm.Dispose()
# vista previa
$pv = New-Object System.Drawing.Bitmap(1280, 1080); $gp = [System.Drawing.Graphics]::FromImage($pv); $gp.Clear($C::Black)
for ($k = 1; $k -le 5; $k++) { $im = [System.Drawing.Image]::FromFile("$DIRA/slide_$k.png"); $col = ($k - 1) % 2; $row = [math]::Floor(($k - 1) / 2); $gp.DrawImage($im, $col * 640, $row * 360, 640, 360); $im.Dispose() }
$pv.Save("$DIRA/album_preview.png"); $gp.Dispose(); $pv.Dispose(); "OK"
