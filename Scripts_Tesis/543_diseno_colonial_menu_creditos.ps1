# 543_diseno_colonial_menu_creditos.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-25
# Proposito: pedido de la usuaria: menu con diseno colonial referente al proyecto y final que se vea mejor.
#   Genera (creacion propia, System.Drawing) en Saved/ClaudeBackups/UI_Colonial:
#   - menu_fondo.png (1000x1000): madera oscura, doble marco dorado, chakanas en las esquinas, titulo
#     JATUN WASI + "Menu del recorrido" y greca escalonada andina.
#   - menu_boton_normal/hover/pulsado.png (768x180): placa de madera con borde dorado.
#   - creditos_finales.png (2048x1152): mismo texto que 527 con marco colonial, chakanas y grecas;
#     aviso "Pulsa A o el gatillo...". Respaldo del PNG anterior: creditos_finales_v2_pre543.png
Add-Type -AssemblyName System.Drawing
$DIRB = "C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups"
$DIRU = "$DIRB/UI_Colonial"; New-Item -ItemType Directory -Force $DIRU | Out-Null
$C = [System.Drawing.Color]
$cGold = $C::FromArgb(236, 194, 112); $cGoldDim = $C::FromArgb(158, 122, 66); $cCream = $C::FromArgb(246, 235, 212)
$cSoft = $C::FromArgb(218, 202, 172); $cWoodA = $C::FromArgb(46, 28, 16); $cWoodB = $C::FromArgb(20, 12, 7)
$FB = [System.Drawing.FontStyle]::Bold; $FI = [System.Drawing.FontStyle]::Italic; $FR = [System.Drawing.FontStyle]::Regular
$fmtC = New-Object System.Drawing.StringFormat; $fmtC.Alignment = 'Center'; $fmtC.LineAlignment = 'Center'
$rnd = New-Object System.Random 7

function Nuevo($w, $h) { $b = New-Object System.Drawing.Bitmap($w, $h); $gg = [System.Drawing.Graphics]::FromImage($b); $gg.SmoothingMode = 'AntiAlias'; $gg.TextRenderingHint = 'AntiAliasGridFit'; $gg.InterpolationMode = 'HighQualityBicubic'; return @($b, $gg) }
function Madera($gg, $w, $h, $ca, $cb) {
  $rect = New-Object System.Drawing.Rectangle(0, 0, $w, $h)
  $gg.FillRectangle((New-Object System.Drawing.Drawing2D.LinearGradientBrush($rect, $ca, $cb, 90)), $rect)
  for ($i = 0; $i -lt [int]($h / 3); $i++) {
    $yy = $rnd.Next(0, $h); $al = $rnd.Next(6, 22)
    $pn = New-Object System.Drawing.Pen($C::FromArgb($al, 120, 80, 45), $rnd.Next(1, 3))
    $pts = @(); for ($xx = 0; $xx -le $w; $xx += [Math]::Max(20, [int]($w / 24))) { $pts += New-Object System.Drawing.PointF($xx, ($yy + 3 * [Math]::Sin(($xx + $i * 37) / 60.0))) }
    $gg.DrawCurve($pn, [System.Drawing.PointF[]]$pts); $pn.Dispose()
  }
  # vineta
  $gp = New-Object System.Drawing.Drawing2D.GraphicsPath; $gp.AddEllipse(-[int]($w * 0.25), -[int]($h * 0.25), [int]($w * 1.5), [int]($h * 1.5))
  $pb = New-Object System.Drawing.Drawing2D.PathGradientBrush($gp); $pb.CenterColor = $C::FromArgb(0, 0, 0, 0); $pb.SurroundColors = @($C::FromArgb(150, 0, 0, 0))
  $gg.FillRectangle($pb, 0, 0, $w, $h)
}
function Chakana($gg, $cx, $cy, $s, $col) {
  # cruz andina escalonada: 3 escalones por brazo
  $br = New-Object System.Drawing.SolidBrush($col); $q = $s / 6.0
  $gg.FillRectangle($br, [float]($cx - $q), [float]($cy - 3 * $q), [float](2 * $q), [float](6 * $q))
  $gg.FillRectangle($br, [float]($cx - 3 * $q), [float]($cy - $q), [float](6 * $q), [float](2 * $q))
  $gg.FillRectangle($br, [float]($cx - 2 * $q), [float]($cy - 2 * $q), [float](4 * $q), [float](4 * $q))
  $hole = New-Object System.Drawing.SolidBrush($C::FromArgb(30, 18, 10)); $gg.FillEllipse($hole, [float]($cx - 0.7 * $q), [float]($cy - 0.7 * $q), [float](1.4 * $q), [float](1.4 * $q))
  $br.Dispose(); $hole.Dispose()
}
function Greca($gg, $x0, $y0, $w, $h, $col) {
  # franja con escalones ascendentes/descendentes (motivo textil andino)
  $pn = New-Object System.Drawing.Pen($col, [float]([Math]::Max(2, $h / 9))); $pn.LineJoin = 'Miter'
  $gg.DrawLine($pn, $x0, $y0, $x0 + $w, $y0); $gg.DrawLine($pn, $x0, $y0 + $h, $x0 + $w, $y0 + $h)
  $u2 = $h / 4.0; $per = 8 * $u2; $n = [Math]::Floor($w / $per)
  $off = $x0 + ($w - $n * $per) / 2
  for ($k = 0; $k -lt $n; $k++) {
    $bx = $off + $k * $per; $by = $y0 + $h - $u2 * 0.5
    $pts = New-Object System.Collections.Generic.List[System.Drawing.PointF]
    $pts.Add((New-Object System.Drawing.PointF($bx, $by)))
    for ($st = 1; $st -le 3; $st++) { $pts.Add((New-Object System.Drawing.PointF(($bx + ($st - 1) * $u2), ($by - $st * $u2 * 0.9 + $u2 * 0.9)))); $pts.Add((New-Object System.Drawing.PointF(($bx + $st * $u2), ($by - $st * $u2 * 0.9 + $u2 * 0.9)))) ; $pts.Add((New-Object System.Drawing.PointF(($bx + $st * $u2), ($by - $st * $u2 * 0.9)))) }
    for ($st = 3; $st -ge 1; $st--) { $pts.Add((New-Object System.Drawing.PointF(($bx + (7 - $st) * $u2), ($by - $st * $u2 * 0.9)))); $pts.Add((New-Object System.Drawing.PointF(($bx + (7 - $st) * $u2), ($by - ($st - 1) * $u2 * 0.9)))) }
    $pts.Add((New-Object System.Drawing.PointF(($bx + 8 * $u2), $by)))
    $gg.DrawLines($pn, $pts.ToArray())
  }
  $pn.Dispose()
}
function Marco($gg, $w, $h, $m, $esc) {
  $p1 = New-Object System.Drawing.Pen($cGold, [float](6 * $esc)); $p2 = New-Object System.Drawing.Pen($cGoldDim, [float](2 * $esc))
  $gg.DrawRectangle($p1, [float]$m, [float]$m, [float]($w - 2 * $m), [float]($h - 2 * $m))
  $mi = $m + 16 * $esc; $gg.DrawRectangle($p2, [float]$mi, [float]$mi, [float]($w - 2 * $mi), [float]($h - 2 * $mi))
  $cs = 54 * $esc; $cm = $m + 24 * $esc
  foreach ($pt in @(@($cm, $cm), @(($w - $cm), $cm), @($cm, ($h - $cm)), @(($w - $cm), ($h - $cm)))) {
    $bg = New-Object System.Drawing.SolidBrush($C::FromArgb(28, 17, 9)); $gg.FillEllipse($bg, [float]($pt[0] - $cs * 0.62), [float]($pt[1] - $cs * 0.62), [float]($cs * 1.24), [float]($cs * 1.24)); $bg.Dispose()
    Chakana $gg $pt[0] $pt[1] $cs $cGold
  }
  $p1.Dispose(); $p2.Dispose()
}
function Texto($gg, $t, $font, $size, $style, $col, $x, $y, $w, $h) { $f = New-Object System.Drawing.Font($font, [float]$size, $style); $b = New-Object System.Drawing.SolidBrush($col); $gg.DrawString($t, $f, $b, (New-Object System.Drawing.RectangleF([float]$x, [float]$y, [float]$w, [float]$h)), $fmtC); $f.Dispose(); $b.Dispose() }
function Guardar($b, $gg, $n) { $b.Save("$DIRU/$n", [System.Drawing.Imaging.ImageFormat]::Png); $gg.Dispose(); $b.Dispose(); "OK $n" }

# ---------- MENU: fondo 1000x1000 (el widget mide 500x500; encabezado = 300 px aqui = 150 en el widget) ----------
$r = Nuevo 1000 1000; $bm = $r[0]; $g = $r[1]
Madera $g 1000 1000 $cWoodA $cWoodB
Marco $g 1000 1000 26 1.0
Texto $g "JATUN WASI" "Georgia" 62 $FB $cGold 0 52 1000 90
Texto $g ("Men" + [char]0x00FA + " del recorrido") "Georgia" 30 $FI $cCream 0 140 1000 50
Greca $g 120 212 760 40 $cGoldDim
Guardar $bm $g "menu_fondo.png"

# ---------- MENU: botones 768x180 ----------
function Boton($n, $fa, $fb, $borde, $grosor, $brillo) {
  $r = Nuevo 768 180; $bm = $r[0]; $g = $r[1]
  $g.Clear($C::FromArgb(0, 0, 0, 0))
  $gp = New-Object System.Drawing.Drawing2D.GraphicsPath; $rr = 26
  $gp.AddArc(8, 8, 2 * $rr, 2 * $rr, 180, 90); $gp.AddArc(760 - 2 * $rr, 8, 2 * $rr, 2 * $rr, 270, 90); $gp.AddArc(760 - 2 * $rr, 172 - 2 * $rr, 2 * $rr, 2 * $rr, 0, 90); $gp.AddArc(8, 172 - 2 * $rr, 2 * $rr, 2 * $rr, 90, 90); $gp.CloseFigure()
  $rect = New-Object System.Drawing.Rectangle(0, 0, 768, 180)
  $g.FillPath((New-Object System.Drawing.Drawing2D.LinearGradientBrush($rect, $fa, $fb, 90)), $gp)
  if ($brillo) { $pb = New-Object System.Drawing.Drawing2D.PathGradientBrush($gp); $pb.CenterColor = $C::FromArgb(90, 255, 210, 130); $pb.SurroundColors = @($C::FromArgb(0, 255, 210, 130)); $g.FillPath($pb, $gp) }
  $g.DrawPath((New-Object System.Drawing.Pen($borde, [float]$grosor)), $gp)
  $p2 = New-Object System.Drawing.Pen($C::FromArgb(150, $borde.R, $borde.G, $borde.B), 2); $g.DrawRectangle($p2, 24, 22, 720, 136)
  foreach ($cx in 64, 704) { $d = New-Object System.Drawing.SolidBrush($borde); $pts = [System.Drawing.PointF[]]@((New-Object System.Drawing.PointF($cx, 70)), (New-Object System.Drawing.PointF(($cx + 20), 90)), (New-Object System.Drawing.PointF($cx, 110)), (New-Object System.Drawing.PointF(($cx - 20), 90))); $g.FillPolygon($d, $pts); $d.Dispose() }
  Guardar $bm $g $n
}
Boton "menu_boton_normal.png" $C::FromArgb(96, 52, 28) $C::FromArgb(52, 26, 13) $cGoldDim 6 $false
Boton "menu_boton_hover.png" $C::FromArgb(150, 84, 38) $C::FromArgb(92, 46, 20) $cGold 9 $true
Boton "menu_boton_pulsado.png" $C::FromArgb(60, 30, 15) $C::FromArgb(36, 18, 9) $cGold 9 $false

# ---------- CREDITOS 2048x1152 (mismo texto que 527) ----------
$png = "$DIRB/creditos_finales.png"
if ((Test-Path $png) -and -not (Test-Path "$DIRB/creditos_finales_v2_pre543.png")) { Copy-Item $png "$DIRB/creditos_finales_v2_pre543.png" }
$r = Nuevo 2048 1152; $bm = $r[0]; $g = $r[1]
Madera $g 2048 1152 $C::FromArgb(30, 18, 10) $C::FromArgb(8, 5, 3)
Marco $g 2048 1152 50 1.6
Greca $g 560 84 928 30 $cGoldDim
Texto $g "JATUN WASI" "Georgia" 84 $FB $cGold 100 112 1848 130
Texto $g ("Experiencia de turismo cultural en realidad virtual para el patrimonio hist" + [char]0x00F3 + "rico y las tradiciones orales de Cochabamba, Bolivia") "Georgia" 30 $FI $cCream 160 235 1728 110
Greca $g 724 380 600 26 $cGoldDim
Texto $g "Postulante" "Segoe UI" 28 $FR $cSoft 100 432 1848 50
Texto $g "David Alan Fernandez Imaca" "Segoe UI" 44 $FB $cCream 100 478 1848 70
Texto $g "Tutor" "Segoe UI" 28 $FR $cSoft 100 588 1848 50
Texto $g ("Ing. Richard Jim" + [char]0x00E9 + "nez Velasco") "Segoe UI" 38 $FB $cCream 100 634 1848 64
Greca $g 724 728 600 26 $cGoldDim
Texto $g ("Universidad Privada Franz Tamayo " + [char]0x00B7 + " Facultad de Ingenier" + [char]0x00ED + "a " + [char]0x00B7 + " Carrera de Ingenier" + [char]0x00ED + "a de Sistemas") "Segoe UI" 28 $FR $cCream 100 780 1848 50
Texto $g ("Cochabamba " + [char]0x2013 + " Bolivia " + [char]0x00B7 + " 2026") "Segoe UI" 28 $FR $cSoft 100 836 1848 50
Texto $g "Gracias por tu visita" "Georgia" 52 $FI $cGold 100 905 1848 80
Texto $g ("Pulsa el bot" + [char]0x00F3 + "n A o el gatillo para volver a empezar el recorrido") "Segoe UI" 30 $FR $cSoft 100 978 1848 56
Texto $g ("Sonidos de pasos: Kenney (kenney.nl, CC0)  " + [char]0x00B7 + "  Gu" + [char]0x00ED + "a con IA: Convai") "Segoe UI" 20 $FR $cGoldDim 100 1032 1848 40
$bm.Save($png, [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bm.Dispose(); "OK creditos_finales.png"
