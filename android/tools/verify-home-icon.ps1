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
function TapBy([string]$text, [string]$desc = '') {
    for ($i = 1; $i -le 5; $i++) {
        $d = Dump
        if ($d) {
            $nodes = @($d.SelectNodes('//node'))
            $hits = @($nodes | Where-Object { $_.text -eq $text -and $text -ne '' })
            if ($desc -ne '') { $hits = @($nodes | Where-Object { $_.'content-desc' -eq $desc }) }
            if ($hits.Count -eq 0 -and $text -ne '') { $hits = @($nodes | Where-Object { $_.text -like "*$text*" }) }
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
    Write-Host "NOT FOUND text='$text' desc='$desc'"
    return $false
}

& $adb -s $serial install -r 'C:\ai\holywar\gradus-0.4.1-debug.apk' 2>&1 | Select-Object -Last 1
& $adb -s $serial shell am start -n com.example.holywar/.MainActivity | Out-Null
Start-Sleep -Seconds 8

Write-Host ("home screen: " + (Texts).Substring(0, [Math]::Min(160, (Texts).Length)))
TapBy 'КРУГ' | Out-Null
Start-Sleep -Milliseconds 1200
Write-Host ("session: " + (Texts).Substring(0, [Math]::Min(200, (Texts).Length)))
& $adb -s $serial exec-out screencap -p > "$out\50-home-icon.png"

$d = Dump
$descNodes = @($d.SelectNodes('//node') | Where-Object { $_.'content-desc' -ne '' })
Write-Host ("content-desc nodes: " + (($descNodes | ForEach-Object { $_.'content-desc' }) -join ', '))

TapBy '' 'Домой' | Out-Null
Start-Sleep -Milliseconds 700
Write-Host ("after icon: " + (Texts))
& $adb -s $serial exec-out screencap -p > "$out\51-home-confirm.png"

TapBy 'Выйти' | Out-Null
Start-Sleep -Milliseconds 900
Write-Host ("after exit: " + (Texts).Substring(0, [Math]::Min(160, (Texts).Length)))
& $adb -s $serial exec-out screencap -p > "$out\52-back-home.png"
