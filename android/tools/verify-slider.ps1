$ErrorActionPreference = 'Continue'
$adb = "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe"
$serial = 'emulator-5554'
$out = 'C:\ai\holywar\shots'
function Texts {
    & $adb -s $serial shell uiautomator dump /sdcard/ui.xml | Out-Null
    $raw = ((& $adb -s $serial shell cat /sdcard/ui.xml) -join '')
    if (-not $raw) { return '' }
    try { [xml]$doc = $raw } catch { return '' }
    return (($doc.SelectNodes('//node') | Where-Object { $_.text } | ForEach-Object { $_.text }) -join ' | ')
}
function TapText($text) {
    & $adb -s $serial shell uiautomator dump /sdcard/ui.xml | Out-Null
    $raw = ((& $adb -s $serial shell cat /sdcard/ui.xml) -join '')
    try { [xml]$doc = $raw } catch { return $false }
    $all = $doc.SelectNodes('//node') | Where-Object { $_.text }
    $node = $all | Where-Object { $_.text -eq $text } | Select-Object -First 1
    if (-not $node) { $node = $all | Where-Object { $_.text -like "*$text*" } | Select-Object -First 1 }
    if (-not $node) { return $false }
    if ($node.bounds -match '\[(\d+),(\d+)\]\[(\d+),(\d+)\]') {
        $x = [int]((([int]$matches[1]) + ([int]$matches[3])) / 2)
        $y = [int]((([int]$matches[2]) + ([int]$matches[4])) / 2)
        & $adb -s $serial shell input tap $x $y | Out-Null
        Start-Sleep -Milliseconds 900
        return $true
    }
    return $false
}

& $adb -s $serial shell pm clear com.example.holywar | Out-Null
& $adb -s $serial shell am start -n com.example.holywar/.MainActivity | Out-Null
Start-Sleep -Seconds 6
foreach ($t in @('Мне 18 или больше', 'Понятно', 'Начать вечер', 'Дальше', 'Начать', 'Начать')) {
    TapText $t | Out-Null
    Start-Sleep -Milliseconds 500
}

for ($i = 0; $i -lt 12; $i++) {
    $t = Texts
    if ($t -match 'ОТВЕТЬ') { Write-Host ("input found at step {0}" -f $i); break }
    if ($t -match 'Дальше') { TapText 'Дальше' | Out-Null; continue }
    if ($t -match 'РАЗОГРЕВ') { TapText 'Начать' | Out-Null; continue }
    Write-Host ("waiting: " + $t)
    Start-Sleep -Seconds 1
}

Write-Host ("input: " + (Texts))
& $adb -s $serial exec-out screencap -p > "$out\19-slider.png"
TapText '+' | Out-Null
& $adb -s $serial shell input swipe 200 1444 700 1444 350
Start-Sleep -Milliseconds 600
Write-Host ("after + and swipe: " + (Texts))
& $adb -s $serial exec-out screencap -p > "$out\20-slider-moved.png"
Write-Host ("shot: " + (Get-Item "$out\20-slider-moved.png").Length)
