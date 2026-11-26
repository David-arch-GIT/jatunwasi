# 556_panuelo_textura.ps1
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: textura del panuelo blanco para la danza de cierre (AJWDanzaPanuelos): tela blanca calida con
#   borde de encaje festoneado (alfa recortado), calado fino y un pequeno bordado de flor en una esquina.
#   Salida: Saved/ClaudeBackups/UI_Colonial/panuelo.png (512x512, con alfa). Creacion propia.
Add-Type -AssemblyName System.Drawing
$W = 512
$bm = New-Object System.Drawing.Bitmap($W, $W, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
$g = [System.Drawing.Graphics]::FromImage($bm); $g.SmoothingMode = 'AntiAlias'; $g.Clear([System.Drawing.Color]::FromArgb(0, 0, 0, 0))
$C = [System.Drawing.Color]
# cuerpo de tela (festones en los 4 bordes)
$gp = New-Object System.Drawing.Drawing2D.GraphicsPath
$m = 34; $n = 12; $paso = ($W - 2 * $m) / $n
$pts = New-Object System.Collections.Generic.List[System.Drawing.PointF]
for ($i = 0; $i -le $n; $i++) { $pts.Add((New-Object System.Drawing.PointF(($m + $i * $paso), ($m - 10 * [math]::Abs([math]::Sin($i * [math]::PI / 1)) )))) }
$gp.AddRectangle((New-Object System.Drawing.Rectangle($m, $m, ($W - 2 * $m), ($W - 2 * $m))))
for ($i = 0; $i -lt $n; $i++) { $x = $m + $i * $paso; $gp.AddEllipse([float]$x, [float]($m - 14), [float]$paso, 28); $gp.AddEllipse([float]$x, [float]($W - $m - 14), [float]$paso, 28); $gp.AddEllipse([float]($m - 14), [float]$x, 28, [float]$paso); $gp.AddEllipse([float]($W - $m - 14), [float]$x, 28, [float]$paso) }
$gp.FillMode = 'Winding'
$g.FillPath((New-Object System.Drawing.SolidBrush($C::FromArgb(255, 250, 246, 236))), $gp)
# sombreado suave de pliegues
for ($k = 0; $k -lt 6; $k++) { $x = 60 + $k * 75; $br = New-Object System.Drawing.Drawing2D.LinearGradientBrush((New-Object System.Drawing.Rectangle($x, 0, 40, $W)), $C::FromArgb(0, 200, 190, 170), $C::FromArgb(40, 200, 190, 170), 0); $g.FillRectangle($br, $x, $m, 40, ($W - 2 * $m)) }
# calado del encaje: anillo de agujeritos
$hole = New-Object System.Drawing.SolidBrush($C::FromArgb(0, 0, 0, 0))
$g.CompositingMode = 'SourceCopy'
for ($i = 0; $i -lt 40; $i++) { $t = $m + 18 + $i * (($W - 2 * $m - 36) / 39); foreach ($pos in @(@($t, ($m + 18)), @($t, ($W - $m - 18)), @(($m + 18), $t), @(($W - $m - 18), $t))) { $g.FillEllipse($hole, [float]($pos[0] - 3), [float]($pos[1] - 3), 6, 6) } }
$g.CompositingMode = 'SourceOver'
# linea de costura
$pc = New-Object System.Drawing.Pen($C::FromArgb(160, 210, 196, 160), 2); $pc.DashStyle = 'Dash'; $g.DrawRectangle($pc, ($m + 34), ($m + 34), ($W - 2 * $m - 68), ($W - 2 * $m - 68))
# bordado de flor en una esquina
$cx = $W - $m - 78; $cy = $W - $m - 78
foreach ($a in 0..5) { $r = [math]::PI * 2 * $a / 6; $px = $cx + 16 * [math]::Cos($r); $py = $cy + 16 * [math]::Sin($r); $g.FillEllipse((New-Object System.Drawing.SolidBrush($C::FromArgb(255, 214, 90, 110))), [float]($px - 9), [float]($py - 9), 18, 18) }
$g.FillEllipse((New-Object System.Drawing.SolidBrush($C::FromArgb(255, 236, 190, 90))), [float]($cx - 8), [float]($cy - 8), 16, 16)
$g.DrawLine((New-Object System.Drawing.Pen($C::FromArgb(255, 90, 150, 80), 3)), [float]$cx, [float]($cy + 18), [float]($cx - 22), [float]($cy + 40))
$g.FillEllipse((New-Object System.Drawing.SolidBrush($C::FromArgb(255, 90, 150, 80))), [float]($cx - 30), [float]($cy + 26), 16, 9)
$out = "C:/UnrealProjects/JatunWasiNawpakay/Saved/ClaudeBackups/UI_Colonial/panuelo.png"
$bm.Save($out, [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bm.Dispose(); "OK $out"
