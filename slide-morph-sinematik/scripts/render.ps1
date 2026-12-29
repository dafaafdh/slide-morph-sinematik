param([Parameter(Mandatory)][string]$Pptx, [Parameter(Mandatory)][string]$Keluar, [int[]]$Nomor, [switch]$Video)
# Merender slide dengan PowerPoint asli (Windows). -Nomor 3,7 hanya slide itu. -Video membuat gerak.mp4 untuk memeriksa transisi.
$ErrorActionPreference = 'Stop'
$Pptx = (Resolve-Path -LiteralPath $Pptx).Path; New-Item -ItemType Directory -Force $Keluar | Out-Null; $Keluar = (Resolve-Path -LiteralPath $Keluar).Path
$sudah = Get-Process POWERPNT -ErrorAction SilentlyContinue
$a = New-Object -ComObject PowerPoint.Application
$d = $a.Presentations.Open($Pptx, -1, 0, 0)
try {
  if (-not $Nomor -and -not $Video) { $Nomor = 1..$d.Slides.Count }
  foreach ($n in $Nomor) { $d.Slides.Item($n).Export((Join-Path $Keluar "Slide$n.png"), 'PNG', 1280, 720) }
  if ($Nomor) { "$($Nomor.Count) slide dirender ke $Keluar" }
  if ($Video) {
    $d.CreateVideo((Join-Path $Keluar 'gerak.mp4'), $false, 2, 720, 30, 65)
    while ($d.CreateVideoStatus -in 1, 2) { Start-Sleep -Milliseconds 700 }
    "video: $(if ($d.CreateVideoStatus -eq 3) { 'selesai' } else { 'GAGAL' })"
  }
} finally { $d.Close(); if (-not $sudah) { $a.Quit() } }
