$ErrorActionPreference = 'Continue'
$adb = "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe"
$serial = 'emulator-5554'
$pkg = 'ru.gradus.party'

function Dump {
    & $adb -s $serial shell rm -f /sdcard/ui.xml | Out-Null
    & $adb -s $serial shell uiautomator dump /sdcard/ui.xml | Out-Null
    $raw = ((& $adb -s $serial shell cat /sdcard/ui.xml 2>$null) -join '')
    if (-not $raw -or $raw -notmatch '<hierarchy') { return $null }
    try { return [xml]$raw } catch { return $null }
}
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
    Write-Host "не найдено: '$t'"
    return $false
}

& $adb -s $serial uninstall $pkg 2>&1 | Out-Null
& $adb -s $serial install -r 'C:\ai\holywar\android\app\build\outputs\apk\debug\app-debug.apk' 2>&1 | Select-Object -Last 1
& $adb -s $serial shell pm clear $pkg | Out-Null
& $adb -s $serial logcat -c
& $adb -s $serial shell am start -n "$pkg/.MainActivity" | Out-Null
Start-Sleep -Seconds 8

TapBy 'Мне 18 или больше' | Out-Null
TapBy 'ШКАЛА' | Out-Null
Start-Sleep -Milliseconds 1200
for ($p = 1; $p -le 4; $p++) {
    TapBy 'Готово' | Out-Null
    if ($p -lt 4) { TapBy 'Я Игрок' | Out-Null }
}
Start-Sleep -Milliseconds 800

# минимум минут — 1
TapBy '−' | Out-Null
Start-Sleep -Milliseconds 400
& $adb -s $serial exec-out screencap -p > 'C:\ai\holywar\shots\75-timer-set.png'

TapBy '▶' | Out-Null
Write-Host 'таймер запущен, ждём 66 секунд...'
Start-Sleep -Seconds 66

& $adb -s $serial exec-out screencap -p > 'C:\ai\holywar\shots\76-timer-done.png'
$log = (& $adb -s $serial logcat -d -s Gradus) -join "`n"
Write-Host '--- logcat ---'
Write-Host $log
