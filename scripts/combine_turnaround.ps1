# Combine the three turnaround renders into one sheet.
# Run from anywhere: powershell -File C:\blender-test\scripts\combine_turnaround.ps1
Add-Type -AssemblyName System.Drawing

$root = 'C:\blender-test\renders'
$files = @('karakter_front.png', 'karakter_right.png', 'karakter_back.png')
$images = @()
foreach ($f in $files) {
    $images += [System.Drawing.Image]::FromFile((Join-Path $root $f))
}

$width = 0
$height = 0
foreach ($img in $images) {
    $width += $img.Width
    if ($img.Height -gt $height) { $height = $img.Height }
}

$sheet = New-Object System.Drawing.Bitmap $width, $height
$g = [System.Drawing.Graphics]::FromImage($sheet)
$g.Clear([System.Drawing.Color]::FromArgb(90, 104, 120))
$x = 0
foreach ($img in $images) {
    $g.DrawImage($img, $x, 0, $img.Width, $img.Height)
    $x += $img.Width
}

$out = Join-Path $root 'karakter_turnaround.png'
$sheet.Save($out, [System.Drawing.Imaging.ImageFormat]::Png)

$g.Dispose()
$sheet.Dispose()
foreach ($img in $images) { $img.Dispose() }
Write-Output "SAVED $out ($width x $height)"
