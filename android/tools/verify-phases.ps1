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

& $adb -s $serial uninstall $pkg | Out-Null
& $adb -s $serial install -r 'C:\ai\holywar\dist\gradus-1.0.0-release.apk' 2>&1 | Select-Object -Last 1
& $adb -s $serial shell pm clear $pkg | Out-Null
& $adb -s $serial shell am start -n "$pkg/.MainActivity" | Out-Null
Start-Sleep -Seconds 8

TapBy 'Мне 18 или больше' | Out-Null
TapBy 'ВЕЧЕР' | Out-Null
Start-Sleep -Milliseconds 1200

Write-Host "фаза 1: $(Texts)"
TapBy 'Начать' | Out-Null

foreach ($n in @(5, 8, 6, 2)) {
    for ($i = 0; $i -lt $n; $i++) { TapBy 'Пропустить вопрос' | Out-Null }
    Start-Sleep -Milliseconds 800
    $t = Texts
    if ($t -match 'ФАЗА') {
        Write-Host "после $n пропусков -> экран фазы: $($t.Substring(0, [Math]::Min(90, $t.Length)))"
        TapBy 'Начать' | Out-Null
        Start-Sleep -Milliseconds 700
        Write-Host "   карточка: $((Texts).Substring(0, [Math]::Min(120, (Texts).Length)))"
    } else {
        Write-Host "после $n пропусков -> $($t.Substring(0, [Math]::Min(120, $t.Length)))"
    }
}
Write-Host 'конец'
