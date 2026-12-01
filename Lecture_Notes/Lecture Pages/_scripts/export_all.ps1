# Export every deck in Lecture_Notes to slides_all\<deck number>_s_###.png (works on copies).
$ln = "C:\Users\fbw4vt\OneDrive - University of Virginia\COMM Semester 3\1. Accounting Analytics\Lecture_Notes"
$outRoot = "C:\Users\fbw4vt\AppData\Local\Temp\claude\7e4783c1883f887b\b596ec4b-b61c-4e73-b49b-f50fa5b158c9\scratchpad\slides_all"
New-Item -ItemType Directory -Force $outRoot | Out-Null
$app = New-Object -ComObject PowerPoint.Application
foreach ($deck in Get-ChildItem -LiteralPath $ln -Filter "*.pptx") {
    $num = $deck.Name.Substring(0, 1)
    $copyPath = Join-Path $outRoot ("copy_" + $num + ".pptx")
    Copy-Item -LiteralPath $deck.FullName -Destination $copyPath -Force
    $pres = $app.Presentations.Open($copyPath, $true, $false, $false)
    for ($i = 1; $i -le $pres.Slides.Count; $i++) {
        $pres.Slides.Item($i).Export((Join-Path $outRoot ("d{0}_s_{1:D3}.png" -f $num, $i)), "PNG", 1920, 1080)
    }
    "$($deck.Name) $($pres.Slides.Count)"
    $pres.Close()
    Remove-Item -LiteralPath $copyPath -Force
}
