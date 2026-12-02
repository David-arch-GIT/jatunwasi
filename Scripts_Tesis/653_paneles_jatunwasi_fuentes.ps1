# 653_paneles_jatunwasi_fuentes.ps1
# Proyecto: Jatun Wasi (tesis VR Quest 2) - Fecha: 2026-12-02
# Proposito (pedido de la usuaria 2-dic): (1) el nombre es SOLO "Jatun Wasi" (el panel de bienvenida decia
#   "JATUN WASI NAWPA KAY"); (2) poner FUENTES REALES en los escenarios. Regenera los 5 paneles holograficos
#   (T_Panel_bienvenida/plaza/hacienda/convento/templo, 1024x520, mismo estilo: fondo azul noche, marco dorado, titulo
#   Georgia dorado) y agrega al pie de cada escenario la linea "Fuente:" con las referencias verificadas el 30-nov
#   (627_respaldo_fuentes.html). Corrige tildes (corazon->corazon con tilde, tambien). Salida: Saved/ClaudeBackups/welcome_1202/
#   Originales: Saved/ClaudeBackups/welcome/ (no se tocan). Se importan con 653_ue_importar_paneles.py
Add-Type -AssemblyName System.Drawing
$out = "C:\UnrealProjects\JatunWasiNawpakay\Saved\ClaudeBackups\welcome_1202"
New-Item -ItemType Directory -Force $out | Out-Null
$W = 1024; $H = 520
$cBorde = [System.Drawing.Color]::FromArgb(249, 0xC2, 0x9D, 0x59)
$cFondo = [System.Drawing.Color]::FromArgb(225, 0x0A, 0x0F, 0x1D)
$cLineaInt = [System.Drawing.Color]::FromArgb(231, 0x37, 0x31, 0x2C)
$cTitulo = [System.Drawing.Color]::FromArgb(255, 0xE9, 0xD6, 0xA8)
$cRaya = [System.Drawing.Color]::FromArgb(249, 0xA0, 0x83, 0x4E)
$cSub = [System.Drawing.Color]::FromArgb(255, 0xEB, 0xEE, 0xF4)
$cFuente = [System.Drawing.Color]::FromArgb(255, 0xCF, 0xC2, 0x9B)
function Panel($archivo, $titulo, $sub, $extra, $fuente) {
    $bmp = New-Object System.Drawing.Bitmap($W, $H, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.SmoothingMode = "AntiAlias"; $g.TextRenderingHint = "AntiAliasGridFit"; $g.Clear([System.Drawing.Color]::Transparent)
    # fondo y marco con CompositingMode SourceCopy (sin mezclar el fondo semitransparente sobre el dorado)
    $g.CompositingMode = [System.Drawing.Drawing2D.CompositingMode]::SourceCopy
    $g.FillRectangle((New-Object System.Drawing.SolidBrush($cBorde)), 16, 16, ($W - 32), ($H - 32))
    $g.FillRectangle((New-Object System.Drawing.SolidBrush($cFondo)), 24, 24, ($W - 48), ($H - 48))
    $g.CompositingMode = [System.Drawing.Drawing2D.CompositingMode]::SourceOver
    $g.DrawRectangle((New-Object System.Drawing.Pen($cLineaInt, 2)), 32, 32, ($W - 64), ($H - 64))
    $sf = New-Object System.Drawing.StringFormat; $sf.Alignment = "Center"; $sf.LineAlignment = "Center"
    # titulo (se achica si no cabe)
    $tam = 58
    do { $fT = New-Object System.Drawing.Font("Georgia", $tam, [System.Drawing.FontStyle]::Bold, [System.Drawing.GraphicsUnit]::Pixel); $m = $g.MeasureString($titulo, $fT); $tam -= 2 } while ($m.Width -gt ($W - 120) -and $tam -gt 30)
    $g.DrawString($titulo, $fT, (New-Object System.Drawing.SolidBrush($cTitulo)), (New-Object System.Drawing.RectangleF(40, 110, ($W - 80), 96)), $sf)
    $g.FillRectangle((New-Object System.Drawing.SolidBrush($cRaya)), 312, 204, 400, 3)
    $fS = New-Object System.Drawing.Font("Georgia", 36, [System.Drawing.FontStyle]::Italic, [System.Drawing.GraphicsUnit]::Pixel)
    $g.DrawString($sub, $fS, (New-Object System.Drawing.SolidBrush($cSub)), (New-Object System.Drawing.RectangleF(40, 240, ($W - 80), 64)), $sf)
    if ($extra) {
        $fE = New-Object System.Drawing.Font("Georgia", 30, [System.Drawing.FontStyle]::Bold, [System.Drawing.GraphicsUnit]::Pixel)
        $g.DrawString($extra, $fE, (New-Object System.Drawing.SolidBrush($cTitulo)), (New-Object System.Drawing.RectangleF(40, 350, ($W - 80), 60)), $sf)
    }
    if ($fuente) {
        # 2-3 lineas centradas al pie; la letra baja hasta que quepa en el recuadro (minimo 20 px: legible en el visor)
        $tf = 24; $caja = New-Object System.Drawing.RectangleF(70, 322, ($W - 140), 150)
        do { $fF = New-Object System.Drawing.Font("Georgia", $tf, [System.Drawing.FontStyle]::Italic, [System.Drawing.GraphicsUnit]::Pixel); $mm = $g.MeasureString($fuente, $fF, [int]$caja.Width); $tf -= 1 } while ($mm.Height -gt $caja.Height -and $tf -gt 19)
        $g.DrawString($fuente, $fF, (New-Object System.Drawing.SolidBrush($cFuente)), $caja, $sf)
    }
    $g.Dispose(); $bmp.Save("$out\$archivo", [System.Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()
    "$archivo OK"
}
$larson = "Fuente: Larson, B. (1998). Cochabamba, 1550" + [char]0x2013 + "1900: Colonialism and Agrarian Transformation in Bolivia. Duke University Press."
Panel "T_Panel_bienvenida.png" "JATUN WASI" "Bienvenido, viajero. Escucha y recorre." ("1. Templo     2. Convento     3. Hacienda") $null
Panel "T_Panel_plaza.png" "LA PLAZA COLONIAL" ("El coraz" + [char]0x00F3 + "n del pueblo.") $null $larson
Panel "T_Panel_hacienda.png" "LA HACIENDA" "La casa grande del valle." $null $larson
Panel "T_Panel_convento.png" "EL CONVENTO" ("Donde el silencio tambi" + [char]0x00E9 + "n reza.") $null ("Fuente: Francisco de As" + [char]0x00ED + "s (1223). Regla bulada de los Hermanos Menores, caps. I y II.")
Panel "T_Panel_templo.png" "EL TEMPLO" ("El coraz" + [char]0x00F3 + "n sagrado del pueblo.") $null ("Fuentes: Mesa, J. de y Gisbert, T. (1972). Escultura virreinal en Bolivia. Ley N." + [char]0x00BA + " 2536 (2003), Urkupi" + [char]0x00F1 + "a. Ley N." + [char]0x00BA + " 323 (2012), Santa Vera Cruz.")
