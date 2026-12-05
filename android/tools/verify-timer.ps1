$ErrorActionPreference = 'Continue'
$adb = "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe"
$serial = 'emulator-5554'
$out = 'C:\ai\holywar\shots'
function Dump {
    & $adb -s $serial shell rm -f /sdcard/ui.xml | Out-Null
    & $adb -s $serial shell uiautomator dump /sdcard/ui.xml | Out-Null
    $raw = ((& $adb -s $serial shell cat /sdcard/ui.xml 2>$null) -join '')
    if (-not $raw -or $raw -notmatch '<hierarchy') { return $null }
    try { return [xml]$raw } catch { return $null }
}
function Texts { $d = Dump; if (-not $d) { return '' }; return (($d.SelectNodes('//node') | Where-Object { $_.text } | ForEach-Object { $_.text }) -join ' | ') }
function TapBy([string]$t) {
    for ($i = 0; $i -lt 5; $i++) {
        $d = Dump
        if ($d) {
            $nodes = @($d.SelectNodes('//node'))
            $h = @($nodes | Where-Object { $_.text -eq $t })
            if ($h.Count -eq 0) { $h = @($nodes | Where-Object { $_.text -like "*$t*" }) }
            if ($h.Count -gt 0 -and $h[0].bounds -match '\[(\d+),(\d+)\]\[(\d+),(\d+)\]') {
                $x = [int]((([int]$matches[1]) + ([int]$matches[3])) / 2)
                $y = [int]((([int]$matches[2]) + ([int]$matches[4])) / 2)
                & $adb -s $serial shell input tap $x $y | Out-Null
                Start-Sleep -Milliseconds 700
                return $true
            }
        }
        Start-Sleep -Milliseconds 400
    }
    Write-Host "NF '$t'"
    return $false
}

& $adb -s $serial install -r 'C:\ai\holywar\gradus-0.6.0-debug.apk' 2>&1 | Select-Object -Last 1
& $adb -s $serial shell pm clear com.example.holywar | Out-Null
& $adb -s $serial shell am start -n com.example.holywar/.MainActivity | Out-Null
Start-Sleep -Seconds 9

TapBy 'Мне 18 или больше' | Out-Null
TapBy 'ШКАЛА' | Out-Null
Start-Sleep -Milliseconds 1200
for ($p = 1; $p -le 4; $p++) {
    TapBy 'Готово' | Out-Null
    if ($p -lt 4) { TapBy 'Я Игрок' | Out-Null }
}
Start-Sleep -Milliseconds 800
Write-Host ("reveal: " + (Texts))
& $adb -s $serial exec-out screencap -p > "$out\64-timer.png"

TapBy '▶' | Out-Null
Start-Sleep -Seconds 3
Write-Host ("after 3s run: " + (Texts))

TapBy '−' | Out-Null
Start-Sleep -Milliseconds 500
Write-Host ("after minus: " + (Texts))
& $adb -s $serial exec-out screencap -p > "$out\65-timer-1min.png"

TapBy '↺' | Out-Null
Start-Sleep -Milliseconds 500
Write-Host ("after reset: " + (Texts))
