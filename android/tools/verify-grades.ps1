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
function Texts {
    $d = Dump
    if (-not $d) { return '' }
    return (($d.SelectNodes('//node') | Where-Object { $_.text } | ForEach-Object { $_.text }) -join ' | ')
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
                Start-Sleep -Milliseconds 700
                return $true
            }
        }
        Start-Sleep -Milliseconds 350
    }
    Write-Host "НЕ НАЙДЕНО: '$t'"
    return $false
}
function Grade {
    $t = Texts
    if ($t -match 'градус ([^|]+)') { return $Matches[1].Trim() }
    return "?"
}

& $adb -s $serial shell pm clear $pkg | Out-Null
& $adb -s $serial shell am start -n "$pkg/.MainActivity" | Out-Null
Start-Sleep -Seconds 8

TapBy 'Мне 18 или больше' | Out-Null
TapBy 'ВЕЧЕР' | Out-Null
Start-Sleep -Milliseconds 1200

$phase = 1
Write-Host ("фаза {0}: градус {1}" -f $phase, (Grade))
TapBy 'Начать' | Out-Null

foreach ($n in @(5, 8, 6)) {
    for ($i = 0; $i -lt $n; $i++) { TapBy 'Пропустить вопрос' | Out-Null }
    Start-Sleep -Milliseconds 900
    $phase++
    Write-Host ("фаза {0}: градус {1}" -f $phase, (Grade))
    TapBy 'Начать' | Out-Null
    Start-Sleep -Milliseconds 900
    if ($phase -eq 4) {
        $t = Texts
        Write-Host ("   карточка в фазе 4: " + ($t.Substring(0, [Math]::Min(160, $t.Length))))
    }
}
Write-Host 'готово'
