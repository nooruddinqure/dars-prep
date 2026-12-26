param([string]$deck, [string]$outdir = "", [string]$slides = "")
# Opens the deck in PowerPoint and reports text boxes whose real (Nastaliq) text height
# exceeds the box, plus tables that run past the footer line. Optionally exports PNGs.
#   OVER|shapeName|ratio|lines      TABLE|shapeName|bottomInches
$pp = New-Object -ComObject PowerPoint.Application
$pres = $pp.Presentations.Open($deck, $true, $false, $false)
$want = @()
if ($slides -ne "") { $want = $slides.Split(",") | ForEach-Object { [int]$_ } }
if ($outdir -ne "") { New-Item -ItemType Directory -Force $outdir | Out-Null }
$out = @()
foreach ($sl in $pres.Slides) {
  $n = $sl.SlideIndex
  foreach ($sh in $sl.Shapes) {
    if ($sh.HasTable) {
      $bottom = ($sh.Top + $sh.Height) / 72
      if ($bottom -gt 6.82) { $out += "TABLE|$($sh.Name)|$([math]::Round($bottom,3))" }
      continue
    }
    if (-not $sh.HasTextFrame) { continue }
    $tr = $sh.TextFrame2.TextRange
    if ($tr.Text.Trim().Length -eq 0) { continue }
    $bh = $tr.BoundHeight; $h = $sh.Height
    $lines = $sh.TextFrame.TextRange.Lines().Count
    # a single line may have a line pitch taller than its box; that is not visible overflow
    if (($lines -gt 1 -and $bh -gt $h + 1.5) -or ($lines -eq 1 -and $bh -gt $h * 1.7)) {
      $out += "OVER|$($sh.Name)|$([math]::Round($bh/$h,3))|$lines"
    }
  }
  if ($outdir -ne "" -and ($want.Count -eq 0 -or $want -contains $n)) {
    $sl.Export(("{0}\s_{1:D3}.png" -f $outdir, $n), "PNG", 1280, 720)
  }
}
$pres.Close()
if ($pp.Presentations.Count -eq 0) { $pp.Quit() }   # never close decks the user has open
$out
