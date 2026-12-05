$ErrorActionPreference = 'Continue'
$adb = "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe"
$serial = 'emulator-5554'
$out = 'C:\ai\holywar\shots'
function Dump {
    & $adb -s $serial shell uiautomator dump /sdcard/ui.xml | Out-Null
    $raw = ((& $adb -s $serial shell cat /sdcard/ui.xml) -join '')
    if (-not $raw -or $raw -notmatch '<hierarchy') { return $null }
    try { return [xml]$raw } catch { return $null }
}
function Texts { $d = Dump; if (-not $d) { return '' }; return (($d.SelectNodes('//node') | Where-Object { $_.text } | ForEach-Object { $_.text }) -join ' | ') }
function TapNode([string]$text) {
    for ($i = 1; $i -le 5; $i++) {
        $d = Dump
        if ($d) {
            $all = @($d.SelectNodes('//node') | Where-Object { $_.text })
            $hits = @($all | Where-Object { $_.text -eq $text })
            if ($hits.Count -eq 0) { $hits = @($all | Where-Object { $_.text -like "*$text*" }) }
            if ($hits.Count -gt 0 -and $hits[0].bounds -match '\[(\d+),(\d+)\]\[(\d+),(\d+)\]') {
                $x = [int]((([int]$matches[1]) + ([int]$matches[3])) / 2)
                $y = [int]((([int]$matches[2]) + ([int]$matches[4])) / 2)
                & $adb -s $serial shell input tap $x $y | Out-Null
                Start-Sleep -Milliseconds 700
                return $true
            }
        }
        Start-Sleep -Milliseconds 500
    }
    Write-Host "NOT FOUND $text"
    return $false
}

& $adb -s $serial install -r 'C:\ai\holywar\gradus-0.4.0-debug.apk' 2>&1 | Select-Object -Last 1
& $adb -s $serial shell pm clear com.example.holywar | Out-Null
& $adb -s $serial shell am start -n com.example.holywar/.MainActivity | Out-Null
Start-Sleep -Seconds 9

TapNode 'Мне 18 или больше' | Out-Null
TapNode 'Темы' | Out-Null
Start-Sleep -Milliseconds 800
Write-Host ("themes screen: " + (Texts).Substring(0, [Math]::Min(120, (Texts).Length)))
& $adb -s $serial exec-out screencap -p > "$out\45-themes-checked.png"

# выключаем все темы прокруткой списка
$off = 0
for ($pass = 0; $pass -lt 16; $pass++) {
    $d = Dump
    if (-not $d) { continue }
    $checked = @($d.SelectNodes('//node') | Where-Object { $_.checkable -eq 'true' -and $_.checked -eq 'true' })
    foreach ($c in $checked) {
        if ($c.bounds -match '\[(\d+),(\d+)\]\[(\d+),(\d+)\]') {
            $x = [int]((([int]$matches[1]) + ([int]$matches[3])) / 2)
            $y = [int]((([int]$matches[2]) + ([int]$matches[4])) / 2)
            & $adb -s $serial shell input tap $x $y | Out-Null
            $off++
            Start-Sleep -Milliseconds 220
        }
    }
    & $adb -s $serial shell input swipe 540 1800 540 900 250 | Out-Null
    Start-Sleep -Milliseconds 400
}
Write-Host "toggled off: $off"
& $adb -s $serial exec-out screencap -p > "$out\46-themes-off.png"

# домой и пробуем стартовать
TapNode '‹' | Out-Null
Start-Sleep -Milliseconds 500
TapNode 'КРУГ' | Out-Null
Start-Sleep -Milliseconds 1200
Write-Host ("start with all off: " + (Texts))
& $adb -s $serial exec-out screencap -p > "$out\47-no-cards.png"

# перезапуск: состояние должно сохраниться
& $adb -s $serial shell am force-stop com.example.holywar | Out-Null
Start-Sleep -Milliseconds 800
& $adb -s $serial shell am start -n com.example.holywar/.MainActivity | Out-Null
Start-Sleep -Seconds 6
TapNode 'КРУГ' | Out-Null
Start-Sleep -Milliseconds 1200
Write-Host ("after restart: " + (Texts))
