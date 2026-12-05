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
function TapBy([string]$text) {
    for ($i = 1; $i -le 5; $i++) {
        $d = Dump
        if ($d) {
            $nodes = @($d.SelectNodes('//node'))
            $hits = @($nodes | Where-Object { $_.text -eq $text })
            if ($hits.Count -eq 0) { $hits = @($nodes | Where-Object { $_.text -like "*$text*" }) }
            if ($hits.Count -gt 0 -and $hits[0].bounds -match '\[(\d+),(\d+)\]\[(\d+),(\d+)\]') {
                $x = [int]((([int]$matches[1]) + ([int]$matches[3])) / 2)
                $y = [int]((([int]$matches[2]) + ([int]$matches[4])) / 2)
                & $adb -s $serial shell input tap $x $y | Out-Null
                Start-Sleep -Milliseconds 800
                return $true
            }
        }
        Start-Sleep -Milliseconds 500
    }
    Write-Host "NOT FOUND $text"
    return $false
}
function TapLast([string]$text) {
    $d = Dump
    if (-not $d) { return $false }
    $hits = @($d.SelectNodes('//node') | Where-Object { $_.text -eq $text })
    if ($hits.Count -eq 0) { return $false }
    $node = $hits[$hits.Count - 1]
    if ($node.bounds -match '\[(\d+),(\d+)\]\[(\d+),(\d+)\]') {
        $x = [int]((([int]$matches[1]) + ([int]$matches[3])) / 2)
        $y = [int]((([int]$matches[2]) + ([int]$matches[4])) / 2)
        & $adb -s $serial shell input tap $x $y | Out-Null
        Start-Sleep -Milliseconds 800
        return $true
    }
    return $false
}

& $adb -s $serial install -r 'C:\ai\holywar\gradus-0.5.0-debug.apk' 2>&1 | Select-Object -Last 1
& $adb -s $serial shell pm clear com.example.holywar | Out-Null
& $adb -s $serial shell am start -n com.example.holywar/.MainActivity | Out-Null
Start-Sleep -Seconds 9

TapBy 'Мне 18 или больше' | Out-Null
TapBy 'Темы' | Out-Null
Start-Sleep -Milliseconds 600
Write-Host ("themes top: " + (Texts).Substring(0, [Math]::Min(140, (Texts).Length)))

# вниз до «Свои»
for ($i = 0; $i -lt 8; $i++) {
    if ((Texts) -match 'Свои') { break }
    & $adb -s $serial shell input swipe 540 1800 540 700 250 | Out-Null
    Start-Sleep -Milliseconds 500
}
Write-Host ("found Свои: " + ((Texts) -match 'Свои'))
TapBy 'Свои' | Out-Null
Start-Sleep -Milliseconds 700
Write-Host ("custom theme: " + (Texts))
& $adb -s $serial exec-out screencap -p > "$out\55-custom-empty.png"

TapBy '+ карточка' | Out-Null
Start-Sleep -Milliseconds 600
Write-Host ("dialog: " + (Texts))
TapBy 'Вопрос' | Out-Null
& $adb -s $serial shell input text 'Test%s question' | Out-Null
Start-Sleep -Milliseconds 600
TapBy '+' | Out-Null
TapBy '+' | Out-Null
TapBy '+' | Out-Null
Write-Host ("dialog filled: " + (Texts))
& $adb -s $serial exec-out screencap -p > "$out\56-add-card.png"
TapBy 'Добавить' | Out-Null
Start-Sleep -Milliseconds 900
Write-Host ("after add: " + (Texts))
& $adb -s $serial exec-out screencap -p > "$out\57-card-added.png"

# перезапуск — проверяем память
& $adb -s $serial shell am force-stop com.example.holywar | Out-Null
Start-Sleep -Milliseconds 700
& $adb -s $serial shell am start -n com.example.holywar/.MainActivity | Out-Null
Start-Sleep -Seconds 6
TapBy 'Темы' | Out-Null
for ($i = 0; $i -lt 8; $i++) {
    if ((Texts) -match 'Свои') { break }
    & $adb -s $serial shell input swipe 540 1800 540 700 250 | Out-Null
    Start-Sleep -Milliseconds 500
}
TapBy 'Свои' | Out-Null
Start-Sleep -Milliseconds 700
Write-Host ("after restart: " + (Texts))
