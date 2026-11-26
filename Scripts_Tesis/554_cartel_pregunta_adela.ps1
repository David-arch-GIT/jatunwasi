# 554_cartel_pregunta_adela.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-25
# Proposito: pedido de la usuaria: cartel pequeno junto a Adela que explique como hablarle (para el jurado).
#   Genera Saved/ClaudeBackups/UI_Colonial/cartel_pregunta_adela.png (1024x512), mismo estilo colonial que el
#   menu (madera, marco dorado, chakanas, greca). Lo coloca 555 (UE).
Add-Type -AssemblyName System.Drawing
$U = "C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/UI_Colonial"
$C = [System.Drawing.Color]
$cGold = $C::FromArgb(236, 194, 112); $cGoldDim = $C::FromArgb(158, 122, 66); $cCream = $C::FromArgb(246, 235, 212)
$W = 1024; $H = 512
$bm = New-Object System.Drawing.Bitmap($W, $H); $g = [System.Drawing.Graphics]::FromImage($bm)
$g.SmoothingMode = 'AntiAlias'; $g.TextRenderingHint = 'AntiAliasGridFit'
$rect = New-Object System.Drawing.Rectangle(0, 0, $W, $H)
$g.FillRectangle((New-Object System.Drawing.Drawing2D.LinearGradientBrush($rect, $C::FromArgb(48, 29, 16), $C::FromArgb(22, 13, 7), 90)), $rect)
$rnd = New-Object System.Random 3
for ($i = 0; $i -lt 120; $i++) { $yy = $rnd.Next(0, $H); $pn = New-Object System.Drawing.Pen($C::FromArgb($rnd.Next(6, 20), 120, 80, 45), 1); $g.DrawLine($pn, 0, $yy, $W, $yy + $rnd.Next(-3, 4)); $pn.Dispose() }
$p1 = New-Object System.Drawing.Pen($cGold, 6); $p2 = New-Object System.Drawing.Pen($cGoldDim, 2)
$g.DrawRectangle($p1, 18, 18, $W - 36, $H - 36); $g.DrawRectangle($p2, 32, 32, $W - 64, $H - 64)
function Chakana($cx, $cy, $s) { $br = New-Object System.Drawing.SolidBrush($cGold); $q = $s / 6.0
  $g.FillRectangle($br, [float]($cx - $q), [float]($cy - 3 * $q), [float](2 * $q), [float](6 * $q)); $g.FillRectangle($br, [float]($cx - 3 * $q), [float]($cy - $q), [float](6 * $q), [float](2 * $q)); $g.FillRectangle($br, [float]($cx - 2 * $q), [float]($cy - 2 * $q), [float](4 * $q), [float](4 * $q))
  $h = New-Object System.Drawing.SolidBrush($C::FromArgb(30, 18, 10)); $g.FillEllipse($h, [float]($cx - 0.7 * $q), [float]($cy - 0.7 * $q), [float](1.4 * $q), [float](1.4 * $q)) }
foreach ($pt in @(@(60, 60), @(($W - 60), 60), @(60, ($H - 60)), @(($W - 60), ($H - 60)))) { Chakana $pt[0] $pt[1] 40 }
$fm = New-Object System.Drawing.StringFormat; $fm.Alignment = 'Center'; $fm.LineAlignment = 'Center'
function T($t, $font, $size, $style, $col, $y, $h) { $f = New-Object System.Drawing.Font($font, [float]$size, $style); $b = New-Object System.Drawing.SolidBrush($col); $g.DrawString($t, $f, $b, (New-Object System.Drawing.RectangleF(90, [float]$y, ($W - 180), [float]$h)), $fm); $f.Dispose(); $b.Dispose() }
T ("PREG" + [char]0x00DA + "NTALE A ADELA") "Georgia" 40 ([System.Drawing.FontStyle]::Bold) $cGold 60 70
$pg = New-Object System.Drawing.Pen($cGoldDim, 2); $g.DrawLine($pg, 300, 140, 724, 140)
T ("Mant" + [char]0x00E9 + "n apretado el bot" + [char]0x00F3 + "n lateral (agarre) del control derecho y habla. Su" + [char]0x00E9 + "ltalo y Adela te responde.") "Segoe UI" 24 ([System.Drawing.FontStyle]::Bold) $cCream 160 130
T ("Preg" + [char]0x00FA + "ntale por el templo y sus santos, el convento, la hacienda, el folklore o las leyendas.") "Segoe UI" 21 ([System.Drawing.FontStyle]::Italic) $cGold 300 110
$out = "$U/cartel_pregunta_adela.png"; $bm.Save($out, [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bm.Dispose(); "OK $out"
