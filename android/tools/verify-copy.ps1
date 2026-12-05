$ErrorActionPreference = 'Continue'
$adb = "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe"
$serial = 'emulator-5554'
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

& $adb -s $serial install -r 'C:\ai\holywar\gradus-0.1.3-debug.apk' 2>&1 | Select-Object -Last 1
& $adb -s $serial shell pm clear com.example.holywar | Out-Null
& $adb -s $serial shell am start -n com.example.holywar/.MainActivity | Out-Null
Start-Sleep -Seconds 7
TapText 'Мне 18 или больше' | Out-Null
Start-Sleep -Milliseconds 600
Write-Host ("intro: " + (Texts))
TapText 'Понятно' | Out-Null
Start-Sleep -Milliseconds 400
foreach ($x in @('Начать вечер', 'Дальше', 'Начать', 'Начать')) { TapText $x | Out-Null; Start-Sleep -Milliseconds 600 }
for ($i = 0; $i -lt 15; $i++) {
    $t = Texts
    if ($t -match 'ПРОЧИТАЙТЕ ВСЛУХ') { break }
    if ($t -match 'Дальше') { TapText 'Дальше' | Out-Null; continue }
    if ($t -match 'РАЗОГРЕВ') { TapText 'Начать' | Out-Null; continue }
    Start-Sleep -Seconds 1
}
Write-Host ("input: " + (Texts))
for ($p = 1; $p -le 4; $p++) {
    TapText 'Готово' | Out-Null
    if ($p -lt 4) { TapText "Я Игрок $($p+1)" | Out-Null }
    Start-Sleep -Milliseconds 400
}
Write-Host ("reveal: " + (Texts))
