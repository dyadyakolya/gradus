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
function Step($text, $expect) {
    for ($i = 1; $i -le 4; $i++) {
        TapText $text | Out-Null
        Start-Sleep -Milliseconds 800
        if ((Texts) -match [regex]::Escape($expect)) { Write-Host ("OK   {0}" -f $text); return $true }
    }
    Write-Host ("FAIL {0}" -f $text); return $false
}

& $adb -s $serial shell am start -n com.example.holywar/.MainActivity | Out-Null
Start-Sleep -Seconds 5
$t = Texts
Write-Host ("start: " + $t)
if ($t -match 'ГРАДУС') { Step 'Начать вечер' 'Кто за столом' | Out-Null }
if ((Texts) -match 'Кто за столом') { Step 'Дальше' 'Как играем' | Out-Null }
if ((Texts) -match 'Как играем') { Step 'Начать' 'РАЗОГРЕВ' | Out-Null }
Step 'Начать' 'Передать Игроку' | Out-Null
for ($i = 0; $i -lt 12; $i++) {
    if ((Texts) -match 'Передать Игроку') { break }
    TapText 'Дальше' | Out-Null
}
Step 'Передать Игроку 1' 'ОТВЕТЬ' | Out-Null
Write-Host ("input: " + (Texts))
& $adb -s $serial exec-out screencap -p > "$out\15-input-new.png"
TapText '+' | Out-Null
TapText '+' | Out-Null
Write-Host ("after ++: " + (Texts))
& $adb -s $serial exec-out screencap -p > "$out\16-input-plus.png"
Write-Host ("shot: " + (Get-Item "$out\16-input-plus.png").Length)
