$ErrorActionPreference = 'Continue'
$adb = "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe"
$serial = 'emulator-5554'
$pkg = 'ru.gradus.party'
$out = 'C:\ai\holywar\store\raw'

New-Item -ItemType Directory -Force -Path $out | Out-Null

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
                Start-Sleep -Milliseconds 800
                return $true
            }
        }
        Start-Sleep -Milliseconds 400
    }
    Write-Host "НЕ НАЙДЕНО: '$t'"
    return $false
}
function Shot([string]$name) {
    & $adb -s $serial exec-out screencap -p > (Join-Path $out "$name.png")
    Write-Host "снято: $name"
}

& $adb -s $serial shell pm clear $pkg | Out-Null
& $adb -s $serial shell am start -n "$pkg/.MainActivity" | Out-Null
Start-Sleep -Seconds 8

TapBy 'Мне 18 или больше' | Out-Null
Start-Sleep -Milliseconds 600
Shot '00-home'

TapBy 'ВЕЧЕР' | Out-Null
Start-Sleep -Milliseconds 1200
Shot '01-phase-1'

TapBy 'Начать' | Out-Null
Start-Sleep -Milliseconds 1200
Shot '02-warm'

TapBy 'Пропустить вопрос' | Out-Null
Start-Sleep -Milliseconds 1000
TapBy 'Начать' | Out-Null
Start-Sleep -Milliseconds 1200
Shot '03-hot'

TapBy 'Пропустить вопрос' | Out-Null
Start-Sleep -Milliseconds 1000
TapBy 'Начать' | Out-Null
Start-Sleep -Milliseconds 1200
Shot '04-personal'

TapBy 'Пропустить вопрос' | Out-Null
Start-Sleep -Milliseconds 1000
TapBy 'Начать' | Out-Null
Start-Sleep -Milliseconds 1200
Shot '05-last'

TapBy 'Пропустить вопрос' | Out-Null
Start-Sleep -Milliseconds 1500
Shot '06-final'

TapBy 'Домой' | Out-Null
Start-Sleep -Milliseconds 900
TapBy 'Темы' | Out-Null
Start-Sleep -Milliseconds 1200
Shot '07-themes'

# темы
$d = Dump
if ($d) { Write-Host ("на экране: " + (($d.SelectNodes('//node') | Where-Object { $_.text } | ForEach-Object { $_.text }) -join ' | ')) }
Write-Host 'готово'
