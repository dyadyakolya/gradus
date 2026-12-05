$ErrorActionPreference = 'Continue'
$adb = "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe"
$serial = 'emulator-5554'

function Dump {
    & $adb -s $serial shell rm -f /sdcard/ui.xml | Out-Null
    & $adb -s $serial shell uiautomator dump /sdcard/ui.xml | Out-Null
    $raw = ((& $adb -s $serial shell cat /sdcard/ui.xml 2>$null) -join '')
    if (-not $raw -or $raw -notmatch '<hierarchy') { return $null }
    try { return [xml]$raw } catch { return $null }
}
function TapBy([string]$t) {
    for ($i = 0; $i -lt 6; $i++) {
        $d = Dump
        if ($d) {
            $nodes = @($d.SelectNodes('//node'))
            $h = @($nodes | Where-Object { $_.text -eq $t })
            if ($h.Count -eq 0) { $h = @($nodes | Where-Object { $_.text -like "*$t*" }) }
            if ($h.Count -gt 0 -and $h[0].bounds -match '\[(\d+),(\d+)\]\[(\d+),(\d+)\]') {
                $x = [int]((([int]$matches[1]) + ([int]$matches[3])) / 2)
                $y = [int]((([int]$matches[2]) + ([int]$matches[4])) / 2)
                & $adb -s $serial shell input tap $x $y | Out-Null
                Start-Sleep -Milliseconds 900
                return $true
            }
        }
        Start-Sleep -Milliseconds 400
    }
    Write-Host "НЕ НАЙДЕНО: '$t'"
    return $false
}

TapBy 'Мне 18 или больше' | Out-Null
Start-Sleep -Milliseconds 500
TapBy 'ВЕЧЕР' | Out-Null
Start-Sleep -Milliseconds 1200
TapBy 'Начать' | Out-Null
Start-Sleep -Milliseconds 1500

$d = Dump
if ($d) {
    Write-Host "--- тексты на карточке ---"
    ($d.SelectNodes('//node') | Where-Object { $_.text } | ForEach-Object { "  '$($_.text)'" }) -join "`n" | Write-Host
} else {
    Write-Host "dump не удался"
}
& $adb -s $serial exec-out screencap -p > 'C:\ai\holywar\store\raw\debug-card.png'
