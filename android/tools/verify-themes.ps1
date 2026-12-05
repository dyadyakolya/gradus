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
function Texts {
    $d = Dump
    if (-not $d) { return '' }
    return (($d.SelectNodes('//node') | Where-Object { $_.text } | ForEach-Object { $_.text }) -join ' | ')
}
function TapNode([string]$text, [bool]$last = $false) {
    for ($i = 1; $i -le 6; $i++) {
        $d = Dump
        if ($d) {
            $all = @($d.SelectNodes('//node') | Where-Object { $_.text })
            $hits = @($all | Where-Object { $_.text -eq $text })
            if ($hits.Count -eq 0) { $hits = @($all | Where-Object { $_.text -like "*$text*" }) }
            if ($hits.Count -gt 0) {
                $node = if ($last) { $hits[$hits.Count - 1] } else { $hits[0] }
                if ($node.bounds -match '\[(\d+),(\d+)\]\[(\d+),(\d+)\]') {
                    $x = [int]((([int]$matches[1]) + ([int]$matches[3])) / 2)
                    $y = [int]((([int]$matches[2]) + ([int]$matches[4])) / 2)
                    & $adb -s $serial shell input tap $x $y | Out-Null
                    Start-Sleep -Milliseconds 900
                    return $true
                }
            }
        }
        Start-Sleep -Milliseconds 700
    }
    Write-Host "NOT FOUND: $text"
    return $false
}
function TypeText([string]$s) {
    & $adb -s $serial shell input text ($s -replace ' ', '%s') | Out-Null
    Start-Sleep -Milliseconds 600
}

& $adb -s $serial install -r 'C:\ai\holywar\gradus-0.3.0-debug.apk' 2>&1 | Select-Object -Last 1
& $adb -s $serial shell pm clear com.example.holywar | Out-Null
& $adb -s $serial shell am start -n com.example.holywar/.MainActivity | Out-Null
Start-Sleep -Seconds 12

Write-Host ("home: " + (Texts))
TapNode 'Мне 18 или больше' | Out-Null
TapNode 'Темы' | Out-Null
Write-Host ("themes: " + (Texts))

TapNode 'Путешествия' | Out-Null
Write-Host ("detail: " + (Texts))
& $adb -s $serial exec-out screencap -p > "$out\37-theme-detail.png"

TapNode '‹' | Out-Null
Start-Sleep -Milliseconds 500
TapNode '+ тема' | Out-Null
Write-Host ("dialog: " + (Texts))
TapNode 'Название' | Out-Null
TypeText 'Test theme'
TapNode 'Вопросы' | Out-Null
TypeText 'Question one'
TapNode 'Добавить' | Out-Null
Start-Sleep -Milliseconds 800
Write-Host ("after add: " + (Texts))
& $adb -s $serial exec-out screencap -p > "$out\38-added.png"

TapNode 'Test theme' | Out-Null
Write-Host ("custom detail: " + (Texts))
TapNode 'Удалить' | Out-Null
Start-Sleep -Milliseconds 600
Write-Host ("confirm: " + (Texts))
TapNode 'Удалить' $true | Out-Null
Start-Sleep -Milliseconds 900
Write-Host ("after delete: " + (Texts))
& $adb -s $serial exec-out screencap -p > "$out\39-deleted.png"
